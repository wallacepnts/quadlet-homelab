#!/usr/bin/env python3
"""A small QR Code encoder: byte mode, error correction level M, versions 1 to 10. Stdlib only.

It exists for one thing: the panel shows the `otpauth://` link of a two-factor account as a QR code a
phone can scan, and a dependency for that would be the first one the project has. `matrix(text)` gives
the modules as a list of rows of booleans (True = dark), without the quiet zone.

    python3 qrmini.py "text"     # prints the code as text blocks
    python3 qrmini.py --selftest # checks it against `qrencode` when that is installed
"""

import sys

# level M, per version: (error correction codewords per block, [(blocks, data codewords per block), ...])
_M = {1: (10, [(1, 16)]), 2: (16, [(1, 28)]), 3: (26, [(1, 44)]), 4: (18, [(2, 32)]), 5: (24, [(2, 43)]),
      6: (16, [(4, 27)]), 7: (18, [(4, 31)]), 8: (22, [(2, 38), (2, 39)]), 9: (22, [(3, 36), (2, 37)]),
      10: (26, [(4, 43), (1, 44)])}
_ALIGN = {1: [], 2: [6, 18], 3: [6, 22], 4: [6, 26], 5: [6, 30], 6: [6, 34], 7: [6, 22, 38], 8: [6, 24, 42],
          9: [6, 26, 46], 10: [6, 28, 50]}

_EXP, _LOG = [0] * 512, [0] * 256
_x = 1
for _i in range(255):
    _EXP[_i], _LOG[_x] = _x, _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _EXP[_i] = _EXP[_i - 255]


def _mul(a, b):
    return 0 if a == 0 or b == 0 else _EXP[_LOG[a] + _LOG[b]]


def _rs(data, n):
    """The `n` error correction codewords of `data` (Reed-Solomon over GF(256), polynomial 0x11D)."""
    gen = [1]
    for i in range(n):
        nxt = [0] * (len(gen) + 1)
        for j, c in enumerate(gen):
            nxt[j] ^= c
            nxt[j + 1] ^= _mul(c, _EXP[i])
        gen = nxt
    rest = list(data) + [0] * n
    for i in range(len(data)):
        c = rest[i]
        if c:
            for j in range(1, len(gen)):
                rest[i + j] ^= _mul(gen[j], c)
    return rest[len(data):]


def _bch(value, poly, bits_poly, bits_total):
    v = value << bits_total
    top = bits_poly
    for i in range(bits_total + bits_poly - 1 - 0, bits_total - 1, -1):
        if v >> i & 1:
            v ^= poly << (i - bits_total)
    return (value << bits_total) | (v & ((1 << bits_total) - 1))


def _format_bits(mask):
    data = (0b00 << 3) | mask                       # level M is 00
    rem = data << 10
    for i in range(14, 9, -1):
        if rem >> i & 1:
            rem ^= 0x537 << (i - 10)
    return ((data << 10) | rem) ^ 0x5412


def _version_bits(version):
    rem = version << 12
    for i in range(17, 11, -1):
        if rem >> i & 1:
            rem ^= 0x1F25 << (i - 12)
    return (version << 12) | rem


def _codewords(data, version):
    ec, blocks = _M[version]
    total = sum(n * k for n, k in blocks)
    bits = [0, 1, 0, 0]                              # byte mode
    count_bits = 8 if version < 10 else 16
    bits += [(len(data) >> i) & 1 for i in range(count_bits - 1, -1, -1)]
    for b in data:
        bits += [(b >> i) & 1 for i in range(7, -1, -1)]
    cap = total * 8
    bits += [0] * min(4, cap - len(bits))
    bits += [0] * (-len(bits) % 8)
    words = [int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits), 8)]
    pad = [0xEC, 0x11]
    while len(words) < total:
        words.append(pad[(len(words) - len(bits) // 8) % 2])
    out, pos = [], 0
    for n, k in blocks:
        for _ in range(n):
            blk = words[pos:pos + k]
            pos += k
            out.append((blk, _rs(blk, ec)))
    inter = []
    for i in range(max(len(b) for b, _ in out)):
        for b, _ in out:
            if i < len(b):
                inter.append(b[i])
    for i in range(ec):
        for _, e in out:
            inter.append(e[i])
    return inter


def _build(version, words):
    n = version * 4 + 17
    m = [[None] * n for _ in range(n)]
    fn = [[False] * n for _ in range(n)]

    def put(r, c, v, f=True):
        m[r][c] = v
        fn[r][c] = f

    def finder(r, c):
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                rr, cc = r + dr, c + dc
                if 0 <= rr < n and 0 <= cc < n:
                    dark = 0 <= dr <= 6 and 0 <= dc <= 6 and (dr in (0, 6) or dc in (0, 6) or (2 <= dr <= 4 and 2 <= dc <= 4))
                    put(rr, cc, dark)
    finder(0, 0); finder(0, n - 7); finder(n - 7, 0)
    for i in range(8, n - 8):
        put(6, i, i % 2 == 0); put(i, 6, i % 2 == 0)
    pos = _ALIGN[version]
    for r in pos:
        for c in pos:
            if (r, c) in ((6, 6), (6, pos[-1]), (pos[-1], 6)):      # the three that would sit on a finder (the others may sit on the timing line)
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    put(r + dr, c + dc, max(abs(dr), abs(dc)) != 1)
    put(n - 8, 8, True)                              # the dark module
    for i in range(15):                              # reserve the format areas
        for r, c in ((i, 8) if i < 6 else (7, 8) if i == 6 else (8, 8) if i == 7 else (8, 7) if i == 8 else (8, 14 - i),
                     (8, n - 1 - i) if i < 8 else (n - 15 + i, 8)):
            put(r, c, False)
    put(n - 8, 8, True)
    if version >= 7:
        v = _version_bits(version)
        for i in range(18):
            a, b = i // 3, n - 11 + i % 3
            put(a, b, bool(v >> i & 1)); put(b, a, bool(v >> i & 1))
    bits = [(w >> i) & 1 for w in words for i in range(7, -1, -1)]
    i, up, c = 0, True, n - 1
    while c > 0:
        if c == 6:
            c -= 1
        rows = range(n - 1, -1, -1) if up else range(n)
        for r in rows:
            for cc in (c, c - 1):
                if not fn[r][cc]:
                    m[r][cc] = bool(bits[i]) if i < len(bits) else False
                    i += 1
        up = not up
        c -= 2
    return m, fn


_MASKS = [lambda r, c: (r + c) % 2 == 0, lambda r, c: r % 2 == 0, lambda r, c: c % 3 == 0, lambda r, c: (r + c) % 3 == 0,
          lambda r, c: (r // 2 + c // 3) % 2 == 0, lambda r, c: (r * c) % 2 + (r * c) % 3 == 0,
          lambda r, c: ((r * c) % 2 + (r * c) % 3) % 2 == 0, lambda r, c: ((r + c) % 2 + (r * c) % 3) % 2 == 0]


def _apply(m, fn, mask, version):
    n = len(m)
    out = [row[:] for row in m]
    for r in range(n):
        for c in range(n):
            if not fn[r][c] and _MASKS[mask](r, c):
                out[r][c] = not out[r][c]
    f = _format_bits(mask)
    for i in range(15):
        bit = bool(f >> i & 1)
        # first copy, around the top-left finder (x is the column, y the row)
        if i < 6: out[i][8] = bit
        elif i == 6: out[7][8] = bit
        elif i == 7: out[8][8] = bit
        elif i == 8: out[8][7] = bit
        else: out[8][14 - i] = bit
        # second copy, split between the other two finders
        if i < 8: out[8][n - 1 - i] = bit
        else: out[n - 15 + i][8] = bit
    out[n - 8][8] = True
    return out


def _penalty(m):
    n = len(m)
    p = 0
    for grid in (m, [list(col) for col in zip(*m)]):
        for row in grid:
            run = 1
            for i in range(1, n):
                if row[i] == row[i - 1]:
                    run += 1
                else:
                    if run >= 5: p += run - 2
                    run = 1
            if run >= 5: p += run - 2
            s = "".join("1" if x else "0" for x in row)
            i = s.find("1011101")                    # a finder-like 1:1:3:1:1, with four light modules on a side
            while i != -1:
                if s[max(0, i - 4):i] == "0000" and i >= 4 or s[i + 7:i + 11] == "0000" and i + 11 <= n:
                    p += 40
                i = s.find("1011101", i + 1)
    for r in range(n - 1):
        for c in range(n - 1):
            if m[r][c] == m[r][c + 1] == m[r + 1][c] == m[r + 1][c + 1]:
                p += 3
    dark = sum(x for row in m for x in row)
    p += (abs(dark * 100 // (n * n) - 50) // 5) * 10
    return p


def matrix(text):
    data = text.encode()
    for version in range(1, 11):
        total = sum(n * k for n, k in _M[version][1])
        head = 4 + (8 if version < 10 else 16)
        if head + len(data) * 8 <= total * 8:
            break
    else:
        raise ValueError("too long for a QR code of up to version 10")
    m, fn = _build(version, _codewords(data, version))
    best = min((_apply(m, fn, k, version) for k in range(8)), key=_penalty)
    return best


def selftest():
    import shutil
    import subprocess
    exe = shutil.which("qrencode")
    amostras = ["a", "otpauth://totp/qh%20store:ana?secret=JBSWY3DPEHPK3PXP&issuer=qh%20store",
                "otpauth://totp/qh%20store:" + "u" * 32 + "?secret=" + "A" * 32 + "&issuer=qh%20store", "x" * 120, "x" * 170, "Ç ã é ü 1234567890"]
    for t in amostras:
        m = matrix(t)
        assert len(m) == len(m[0]) and (len(m) - 17) % 4 == 0
        if exe:
            ref = subprocess.run([exe, "-8", "-t", "ASCII", "-m", "0", "-l", "M", "-o", "-", t], capture_output=True, text=True).stdout.splitlines()
            ref = [[ch == "#" for ch in linha[0::2]] for linha in ref]
            n = len(ref)
            ver = (n - 17) // 4
            base, fn = _build(ver, _codewords(t.encode(), ver))
            # the data, the codewords, the patterns and the format bits must equal the reference under one of the 8 masks
            # (which of the equally valid masks wins is a tie-break between two penalty implementations, and decoders read all 8)
            assert any(_apply(base, fn, k, ver) == ref for k in range(8)), f"differs from qrencode for {t[:30]!r}"
            assert len(m) == n, "the same version"
    print("qrmini selftest: ok" + ("" if exe else " (qrencode not installed: not compared)"))


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        for row in matrix(" ".join(sys.argv[1:]) or "qh"):
            print("".join("██" if x else "  " for x in row))
