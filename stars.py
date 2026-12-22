#!/usr/bin/env python3
"""The GitHub stars of each app, kept in `stars.json` (the store's "Popular").

The panel never asks GitHub: the numbers are a file in the repository, read like the rest of the catalog. This script refreshes
it. It reads each app's `source` (a github.com address in `app.json`), asks for the repository's star count and writes
`{"at": "YYYY-MM-DD", "stars": {app: n}, "history": {"YYYY-MM-DD": {app: n}}}`. An app it cannot read this time keeps the number it
had. The `history` keeps the snapshots it replaced, at most one a week and none older than 90 days: the store's "Trending" is how many stars
each app gained since the oldest snapshot within the last 30 days.

    python3 stars.py            # dry run: what would change
    python3 stars.py --apply    # write stars.json
    python3 stars.py --selftest

With GITHUB_TOKEN set it uses the API (one call a repository, 5,000 an hour); without it, the repository's public page, which has the
count in its data (the API gives 60 an hour without a token, fewer than the apps here).
"""

import datetime
import json
import os
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILE = ROOT / "stars.json"
UA = "quadlet-homelab-stars"
REPO = re.compile(r"^https?://(?:www\.)?github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?(?:[/#?].*)?$")
PAGE = re.compile(r'"stargazerCount":(\d+)')


def repos(apps_dir):
    """{app folder: "owner/repo"} for the apps whose `source` is a GitHub repository."""
    saida = {}
    for f in sorted(Path(apps_dir).glob("*/app.json")):
        try:
            fonte = json.loads(f.read_text()).get("source") or ""
        except (OSError, ValueError):
            continue
        m = REPO.match(fonte)
        if m:
            saida[f.parent.name] = f"{m[1]}/{m[2]}"
    return saida


def fetch(repo, token=None):
    """The star count of one repository, or None when it could not be read."""
    try:
        if token:
            req = urllib.request.Request(f"https://api.github.com/repos/{repo}", headers={
                "User-Agent": UA, "Accept": "application/vnd.github+json", "Authorization": f"Bearer {token}"})
            with urllib.request.urlopen(req, timeout=20) as r:
                n = json.loads(r.read()).get("stargazers_count")
            return n if isinstance(n, int) else None
        req = urllib.request.Request(f"https://github.com/{repo}", headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"})
        with urllib.request.urlopen(req, timeout=20) as r:
            m = PAGE.search(r.read(2_000_000).decode("utf-8", "replace"))
        return int(m[1]) if m else None
    except (OSError, ValueError):
        return None


def load(path=FILE):
    try:
        d = json.loads(Path(path).read_text())
        return {k: v for k, v in d.get("stars", {}).items() if isinstance(v, int)}
    except (OSError, ValueError, AttributeError):
        return {}


WINDOW = 30         # days the trend looks back
KEEP = 90           # days a snapshot is kept
GAP = 7             # days between two kept snapshots


def read(path=FILE):
    """(date of the current snapshot, {app: n}, {date: {app: n}}) from the file; (None, {}, {}) when there is none."""
    try:
        d = json.loads(Path(path).read_text())
        ok = lambda m: {k: v for k, v in (m or {}).items() if isinstance(v, int)}
        return d.get("at"), ok(d.get("stars")), {k: ok(v) for k, v in (d.get("history") or {}).items()}
    except (OSError, ValueError, AttributeError):
        return None, {}, {}


def deltas(path=FILE):
    """({app: stars gained}, date it counts from): the current snapshot against the oldest one within the last WINDOW days that is at least
    two days back. ({}, None) when the file has no such snapshot yet."""
    at, atual, hist = read(path)
    if not at:
        return {}, None
    try:
        hoje = datetime.date.fromisoformat(at)
        datas = [(datetime.date.fromisoformat(k), k) for k in hist]
    except ValueError:
        return {}, None
    candidatas = sorted(d for d in datas if 2 <= (hoje - d[0]).days <= WINDOW)
    if not candidatas:
        return {}, None
    base = hist[candidatas[0][1]]
    return {a: n - base[a] for a, n in atual.items() if a in base}, candidatas[0][1]


def rolled(hist, at, estrelas, hoje):
    """The history after the snapshot `at` (`estrelas`) is replaced by one of `hoje`: it is kept when a week has passed since the newest kept
    one, and what is older than KEEP days goes."""
    novo = dict(hist)
    if at and at != hoje:
        d_at = datetime.date.fromisoformat(at)
        ultimo = max((datetime.date.fromisoformat(k) for k in novo), default=None)
        if ultimo is None or (d_at - ultimo).days >= GAP:
            novo[at] = estrelas
    corte = datetime.date.fromisoformat(hoje) - datetime.timedelta(days=KEEP)
    return {k: v for k, v in sorted(novo.items()) if datetime.date.fromisoformat(k) >= corte}


def refresh(mapa, antes, ler):
    """(new stars, failed apps): what `ler(repo)` answers, the old number where it answered nothing. One read per repository."""
    unicos = sorted(set(mapa.values()))
    with ThreadPoolExecutor(4) as ex:
        lidos = dict(zip(unicos, ex.map(ler, unicos)))
    novo, falhas = {}, []
    for app, repo in mapa.items():
        n = lidos.get(repo)
        if n is None:
            falhas.append(app)
            n = antes.get(app)
        if n is not None:
            novo[app] = n
    return dict(sorted(novo.items())), falhas


def _bloco(estrelas, recuo):
    return ",\n".join(f'{recuo}{json.dumps(k)}: {v}' for k, v in estrelas.items())


def dump(estrelas, hoje, historia=None):
    texto = f'{{\n  "at": "{hoje}",\n  "stars": {{\n{_bloco(estrelas, "    ")}\n  }}'
    if historia:
        blocos = ",\n".join(f'    "{d}": {{\n{_bloco(m, "      ")}\n    }}' for d, m in sorted(historia.items()))
        texto += f',\n  "history": {{\n{blocos}\n  }}'
    return texto + "\n}\n"


def main(argv):
    antes = load()
    at, _, hist = read()
    token = os.environ.get("GITHUB_TOKEN")
    novo, falhas = refresh(repos(ROOT / "apps"), antes, lambda r: fetch(r, token))
    mudou = {a: (antes.get(a), n) for a, n in novo.items() if antes.get(a) != n}
    print(f"{len(novo)} apps with stars, {len(mudou)} changed, {len(falhas)} not read" + ("" if "--apply" in argv else "  (dry run: add --apply)"))
    for a in falhas:
        print(f"  not read: {a}")
    if not novo:
        return 1
    if "--apply" in argv:
        hoje = datetime.date.today().isoformat()
        FILE.write_text(dump(novo, hoje, rolled(hist, at, antes, hoje)))
    return 0


def selftest():
    import tempfile
    assert REPO.match("https://github.com/immich-app/immich")[2] == "immich"
    assert REPO.match("https://github.com/a/b.git")[2] == "b" and REPO.match("https://github.com/a/b/tree/main/x")[2] == "b"
    assert not REPO.match("https://gitlab.com/a/b") and not REPO.match("https://github.com/a")
    with tempfile.TemporaryDirectory() as d:
        for nome, fonte in (("um", "https://github.com/o/um"), ("dois", "https://github.com/o/dois"), ("tres", "https://github.com/o/um"),
                            ("gl", "https://gitlab.com/o/gl")):
            (Path(d) / nome).mkdir()
            (Path(d) / nome / "app.json").write_text(json.dumps({"source": fonte}))
        mapa = repos(d)
        assert mapa == {"dois": "o/dois", "tres": "o/um", "um": "o/um"}, mapa
        chamadas = []
        novo, falhas = refresh(mapa, {"dois": 7}, lambda r: chamadas.append(r) or ({"o/um": 1500}.get(r)))
        assert novo == {"dois": 7, "tres": 1500, "um": 1500} and falhas == ["dois"] and sorted(chamadas) == ["o/dois", "o/um"], (novo, falhas, chamadas)
        texto = dump(novo, "2026-12-17")
        assert json.loads(texto) == {"at": "2026-12-17", "stars": novo}
        # the trend: the current snapshot against the oldest one in the last 30 days (at least two days back)
        hist = {"2026-11-01": {"um": 1}, "2026-12-01": {"um": 1000, "dois": 5}, "2026-12-16": {"um": 1400}}
        (Path(d) / "t.json").write_text(dump({"um": 1500, "dois": 9, "novo": 3}, "2026-12-17", hist))
        assert deltas(Path(d) / "t.json") == ({"um": 500, "dois": 4}, "2026-12-01"), deltas(Path(d) / "t.json")
        assert deltas(Path(d) / "s.json") == ({}, None), "no snapshot behind it, no trend"
        r = rolled({"2026-12-01": {"um": 1}}, "2026-12-05", {"um": 2}, "2026-12-12")
        assert list(r) == ["2026-12-01"], "a snapshot a few days after the last one is not kept"
        r = rolled({"2026-12-01": {"um": 1}}, "2026-12-09", {"um": 2}, "2026-12-16")
        assert list(r) == ["2026-12-01", "2026-12-09"] and rolled({"2026-01-01": {"um": 1}}, None, {}, "2026-12-16") == {}, "a week keeps it, 90 days drop it"
        (Path(d) / "s.json").write_text(texto)
        assert load(Path(d) / "s.json") == novo and load(Path(d) / "nada.json") == {}
    assert PAGE.search('x"stargazerCount":7164,"watcherCount":103')[1] == "7164"
    print("stars selftest: ok")
    return 0


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else main(sys.argv[1:]))
