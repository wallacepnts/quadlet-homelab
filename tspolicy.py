#!/usr/bin/env python3
"""The tailnet policy file, edited for Tailscale Services (`qh --services on|off --policy`).

Services are defined and approved in the policy: a `grants` line per Service and an `autoApprovers.services` entry. This
module puts those lines between two marker comments and takes them out again, and touches nothing else of the file:

    1. read the policy as HuJSON (comments kept) with its ETag       GET  /tailnet/-/acl   (scope policy_file:read)
    2. cut the marked blocks, insert the new ones                    text only, `patch()`
    3. show the difference (dry-run stops here)                      `diff()`
    4. save the old text as a backup, ask Tailscale to validate      POST /acl/validate
    5. write it back with `If-Match: <ETag>`, so a change made in the admin meanwhile is not overwritten
                                                                     POST /tailnet/-/acl    (scope policy_file)

The OAuth client comes from `QH_TS_CLIENT_ID` / `QH_TS_CLIENT_SECRET` (a trust credential with `policy_file`; the
secret is never printed or stored here). `QH_TS_API` changes the base URL, which the selftest points at a fake server.

    python3 tspolicy.py --selftest
"""

import difflib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.tailscale.com"
MARK = "qh:services"
_BLOCO = re.compile(r"[ \t]*// %s (\w+) begin[^\n]*\n.*?[ \t]*// %s \1 end[^\n]*\n?" % (MARK, MARK), re.S)


class PolicyError(Exception):
    pass


def _fecha(texto, i):
    """The index of the bracket that closes the one at `i`, skipping strings and comments; -1 if it never closes."""
    par = {"{": "}", "[": "]"}
    pilha, n = [], len(texto)
    while i < n:
        c = texto[i]
        if c == '"':
            i += 1
            while i < n and texto[i] != '"':
                i += 2 if texto[i] == "\\" else 1
        elif texto.startswith("//", i):
            i = texto.find("\n", i)
            if i < 0:
                return -1
        elif texto.startswith("/*", i):
            i = texto.find("*/", i)
            if i < 0:
                return -1
            i += 1
        elif c in par:
            pilha.append(par[c])
        elif c in "}]":
            if not pilha or pilha.pop() != c:
                return -1
            if not pilha:
                return i
        i += 1
    return -1


def _bloco(nome, linhas, recuo):
    corpo = "".join(f"{recuo}{l}\n" for l in linhas)
    return f"{recuo}// {MARK} {nome} begin (written by qh --services; edit outside these lines)\n{corpo}{recuo}// {MARK} {nome} end\n"


def grants_lines(entries):
    return ['{"src": ["autogroup:member"], "dst": ["svc:%s"], "ip": ["tcp:443"]},' % e["name"] for e in entries]


def approver_lines(entries, tag):
    return ['"svc:%s": ["%s"],' % (e["name"], tag) for e in entries]


def strip(texto):
    """The policy without the blocks qh wrote."""
    return _BLOCO.sub("", texto)


def _inserir(texto, padrao, nome, linhas, abre, fecha_, no_fim_de=None):
    """Insert the block right after the opening of the object/array `padrao` names; create the key at the top when absent."""
    ini, fim = (0, len(texto)) if no_fim_de is None else no_fim_de
    m = re.compile(padrao).search(texto, ini, fim)
    if m:
        pos = texto.index("\n", m.end()) + 1 if "\n" in texto[m.end():fim] else m.end()
        if pos == m.end():                       # opened and closed on one line: break it open
            texto = texto[:m.end()] + "\n" + texto[m.end():]
            pos = m.end() + 1
        ini_linha = texto.rfind("\n", 0, m.start()) + 1
        recuo = re.match(r"[ \t]*", texto[ini_linha:]).group() + "    "
        return texto[:pos] + _bloco(nome, linhas, recuo) + texto[pos:]
    return None


def patch(texto, entries, tag):
    """The policy text with the Services blocks cut and, if there are entries, written again. Everything else is kept."""
    limpo = strip(texto)
    if not entries:
        return limpo
    abre = limpo.find("{")
    if abre < 0:
        raise PolicyError("the policy is not an object")
    # grants
    novo = _inserir(limpo, r'"grants"\s*:\s*\[', "grants", grants_lines(entries), "[", "]")
    if novo is None:
        cria = ['"grants": ['] + ["    " + l for l in grants_lines(entries)] + ["],"]
        novo = limpo[:abre + 1] + "\n" + _bloco("grants", cria, "    ").rstrip("\n") + limpo[abre + 1:]
    limpo = novo
    if not tag:
        return limpo
    # autoApprovers.services
    aa = re.search(r'"autoApprovers"\s*:\s*\{', limpo)
    linhas = approver_lines(entries, tag)
    if aa:
        fim = _fecha(limpo, aa.end() - 1)
        if fim < 0:
            raise PolicyError("autoApprovers does not close")
        novo = _inserir(limpo, r'"services"\s*:\s*\{', "approvers", linhas, "{", "}", (aa.end(), fim))
        if novo is None:
            cria = ['"services": {'] + ["    " + l for l in linhas] + ["},"]
            novo = limpo[:aa.end()] + "\n" + _bloco("approvers", cria, "        ").rstrip("\n") + limpo[aa.end():]
        limpo = novo
    else:
        abre = limpo.find("{")
        cria = ['"autoApprovers": {', '    "services": {'] + ["        " + l for l in linhas] + ["    },", "},"]
        limpo = limpo[:abre + 1] + "\n" + _bloco("approvers", cria, "    ").rstrip("\n") + limpo[abre + 1:]
    return limpo


def diff(antes, depois):
    return "".join(difflib.unified_diff(antes.splitlines(True), depois.splitlines(True), "policy (now)", "policy (after)", n=2))


class Client:
    def __init__(self, cid, segredo, base=None):
        self.cid, self.segredo = cid, segredo
        self.base = (base or os.environ.get("QH_TS_API") or API).rstrip("/")
        self._tok = None

    @classmethod
    def from_env(cls):
        cid, seg = os.environ.get("QH_TS_CLIENT_ID", ""), os.environ.get("QH_TS_CLIENT_SECRET", "")
        return cls(cid, seg) if cid and seg else None

    def _req(self, metodo, caminho, corpo=None, cab=None, form=None):
        dados = urllib.parse.urlencode(form).encode() if form is not None else (corpo.encode() if isinstance(corpo, str) else corpo)
        h = dict(cab or {})
        if self._tok:
            h["Authorization"] = "Bearer " + self._tok
        req = urllib.request.Request(self.base + caminho, data=dados, method=metodo, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status, r.read().decode("utf-8", "replace"), r.headers
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace"), e.headers
        except OSError as e:
            raise PolicyError(f"cannot reach {self.base}: {e}") from None

    def token(self):
        if not self._tok:
            st, corpo, _ = self._req("POST", "/api/v2/oauth/token", form={"client_id": self.cid, "client_secret": self.segredo,
                                                                          "grant_type": "client_credentials"})
            if st != 200:
                raise PolicyError(f"the OAuth client was refused (HTTP {st})")
            try:
                self._tok = json.loads(corpo)["access_token"]
            except (ValueError, KeyError):
                raise PolicyError("the token answer has no access_token") from None
        return self._tok

    def get(self):
        """(text, etag) of the policy as HuJSON."""
        self.token()
        st, corpo, h = self._req("GET", "/api/v2/tailnet/-/acl", cab={"Accept": "application/hujson"})
        if st == 403:
            raise PolicyError("the credential cannot read the policy file (it needs the policy_file or policy_file:read scope)")
        if st != 200:
            raise PolicyError(f"reading the policy failed (HTTP {st}): {corpo.strip()[:200]}")
        etag = h.get("ETag") or ""
        if not etag:
            raise PolicyError("the answer has no ETag: not writing without it")
        return corpo, etag

    def validate(self, texto):
        self.token()
        st, corpo, _ = self._req("POST", "/api/v2/tailnet/-/acl/validate", corpo=texto, cab={"Content-Type": "application/hujson"})
        if st != 200:
            raise PolicyError(f"Tailscale refused the new policy (HTTP {st}): {corpo.strip()[:300]}")
        try:
            r = json.loads(corpo) if corpo.strip() else {}
        except ValueError:
            r = {}
        if isinstance(r, dict) and r.get("data"):
            raise PolicyError("the policy fails its own tests: " + json.dumps(r["data"])[:300])

    def put(self, texto, etag):
        self.token()
        st, corpo, _ = self._req("POST", "/api/v2/tailnet/-/acl", corpo=texto, cab={"Content-Type": "application/hujson", "If-Match": etag})
        if st == 412:
            raise PolicyError("the policy changed in the admin while this ran: nothing written, run it again")
        if st == 403:
            raise PolicyError("the credential cannot write the policy file (it needs the policy_file scope)")
        if st != 200:
            raise PolicyError(f"writing the policy failed (HTTP {st}): {corpo.strip()[:300]}")


def approve(cliente, nome, node_id):
    """Approve this host as a host of `svc:<nome>` (the policy's autoApprovers did not match it): needs the `services` and
    `devices:core` scopes. Approving an approved host changes nothing."""
    cliente.token()
    st, corpo, _ = cliente._req("POST", f"/api/v2/tailnet/-/services/svc:{nome}/device/{node_id}/approved",
                                corpo=json.dumps({"approved": True}), cab={"Content-Type": "application/json"})
    if st == 404:
        raise PolicyError(f"svc:{nome}: the host is not listed for it yet (is the Service defined, and `tailscale serve` run?)")
    if st == 403:
        raise PolicyError("the credential cannot approve hosts (it needs the services and devices:core scopes)")
    if st != 200:
        raise PolicyError(f"approving svc:{nome} failed (HTTP {st}): {corpo.strip()[:200]}")


def backup(texto, pasta):
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    arq = pasta / time.strftime("policy-%Y%m%d-%H%M%S.hujson")
    arq.write_text(texto)
    arq.chmod(0o600)
    return arq


def plan(entries, tag, cliente, pasta_backup, on=True):
    """(diff text, apply callable). Reading the policy happens here, so a dry-run already shows the real difference."""
    antes, etag = cliente.get()
    depois = patch(antes, entries if on else [], tag)
    texto = diff(antes, depois)

    def aplicar():
        if antes == depois:
            return "unchanged"
        arq = backup(antes, pasta_backup)
        cliente.validate(depois)
        cliente.put(depois, etag)
        return str(arq)
    return texto, aplicar


def selftest():
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer
    ents = [{"name": "memos", "port": 5230}, {"name": "gitea", "port": 3000}]
    base = '{\n    // my rules\n    "grants": [\n        {"src": ["*"], "dst": ["*"], "ip": ["*"]},\n    ],\n    "tagOwners": {"tag:srv": ["autogroup:admin"]},\n}\n'
    a = patch(base, ents, "tag:srv")
    assert "// my rules" in a and 'svc:memos' in a and a.count("begin") == 2 and a.count("end") == 2, a
    assert '"autoApprovers"' in a and '"svc:gitea": ["tag:srv"]' in a
    assert patch(a, ents, "tag:srv") == a, "applying twice changes nothing"
    assert patch(a, [], "tag:srv") == base, "off gives the original back, byte for byte"
    # autoApprovers already there, with and without a services key
    b = '{\n  "grants": [],\n  "autoApprovers": {\n    "routes": {"10.0.0.0/8": ["tag:srv"]},\n  },\n}\n'
    pb = patch(b, ents[:1], "tag:srv")
    assert pb.count('"autoApprovers"') == 1 and '"svc:memos"' in pb and patch(pb, [], "x") == b
    c = '{\n  "grants": [],\n  "autoApprovers": {\n    "services": {\n      "svc:old": ["tag:srv"],\n    },\n  },\n}\n'
    pc = patch(c, ents[:1], "tag:srv")
    assert pc.count('"services"') == 1 and '"svc:old"' in pc and patch(pc, [], "x") == c
    # no grants key at all; no tag means no autoApprovers
    d = '{\n  "acls": [{"action": "accept", "src": ["*"], "dst": ["*:*"]}],\n}\n'
    pd = patch(d, ents, "")
    assert '"grants"' in pd and "autoApprovers" not in pd and patch(pd, [], "") == d
    # a one-line empty array is broken open
    assert patch('{"grants": []}', ents[:1], "") .count("svc:memos") == 1

    estado = {"texto": base, "etag": '"v1"', "puts": [], "validou": 0, "recusa": None}

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _r(self, st, corpo="", cab=None):
            self.send_response(st)
            for k, v in (cab or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(corpo.encode())

        def do_POST(self):
            n = int(self.headers.get("Content-Length") or 0)
            corpo = self.rfile.read(n).decode()
            if self.path == "/api/v2/oauth/token":
                ok = "client_id=id1" in corpo and "client_secret=sec1" in corpo
                return self._r(200, '{"access_token": "T"}') if ok else self._r(401)
            if self.headers.get("Authorization") != "Bearer T":
                return self._r(401)
            if self.path.endswith("/acl/validate"):
                estado["validou"] += 1
                return self._r(400, '{"message": "bad"}') if estado["recusa"] else self._r(200, "{}")
            if "/device/" in self.path and self.path.endswith("/approved"):
                estado.setdefault("aprov", []).append((self.path, corpo))
                return self._r(404) if "/svc:nope/" in self.path else self._r(200, "{}")
            if self.headers.get("If-Match") != estado["etag"]:
                return self._r(412)
            estado["puts"].append(corpo)
            self._r(200, "{}")

        def do_GET(self):
            if self.headers.get("Authorization") != "Bearer T" or "hujson" not in (self.headers.get("Accept") or ""):
                return self._r(401)
            self._r(200, estado["texto"], {"ETag": estado["etag"]})

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    import tempfile
    base_url = f"http://127.0.0.1:{srv.server_port}"
    with tempfile.TemporaryDirectory() as tmp:
        cl = Client("id1", "sec1", base_url)
        texto, aplicar = plan(ents, "tag:srv", cl, tmp)
        assert "+        {" in texto and not estado["puts"], "dry-run shows the diff and writes nothing"
        arq = aplicar()
        assert len(estado["puts"]) == 1 and estado["validou"] == 1 and Path(arq).read_text() == base
        assert oct(Path(arq).stat().st_mode & 0o777) == "0o600"
        assert estado["puts"][0] == patch(base, ents, "tag:srv")
        # someone changed the policy meanwhile: 412, nothing written
        t2, ap2 = plan(ents, "tag:srv", cl, tmp)
        estado["etag"] = '"v2"'
        try:
            ap2()
            raise AssertionError("a stale ETag has to fail")
        except PolicyError as e:
            assert "changed in the admin" in str(e)
        assert len(estado["puts"]) == 1
        # refused by validate: not written
        estado["recusa"] = True
        t3, ap3 = plan(ents, "tag:srv", cl, tmp)
        try:
            ap3()
            raise AssertionError("a refused policy must not be written")
        except PolicyError as e:
            assert "refused" in str(e)
        assert len(estado["puts"]) == 1
        # approving the host: the path carries the Service and the node id, the body says approved
        approve(cl, "memos", "nABC123CNTRL")
        assert estado["aprov"][-1] == ("/api/v2/tailnet/-/services/svc:memos/device/nABC123CNTRL/approved", '{"approved": true}')
        try:
            approve(cl, "nope", "nABC123CNTRL")
            raise AssertionError("an unknown Service has to fail")
        except PolicyError as e:
            assert "not listed" in str(e)
        # wrong secret
        try:
            Client("id1", "nope", base_url).get()
            raise AssertionError("a wrong secret has to fail")
        except PolicyError as e:
            assert "refused" in str(e) and "nope" not in str(e)
    srv.shutdown()
    print("tspolicy selftest: ok")
    return 0


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else print(__doc__) or 0)
