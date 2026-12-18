#!/usr/bin/env python3
"""The GitHub stars of each app, kept in `stars.json` (the store's "Popular").

The panel never asks GitHub: the numbers are a file in the repository, read like the rest of the catalog. This script refreshes
it. It reads each app's `source` (a github.com address in `app.json`), asks for the repository's star count and writes
`{"at": "YYYY-MM-DD", "stars": {app: n}}`. An app it cannot read this time keeps the number it had.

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


def dump(estrelas, hoje):
    linhas = ",\n".join(f"    {json.dumps(k)}: {v}" for k, v in estrelas.items())
    return f'{{\n  "at": "{hoje}",\n  "stars": {{\n{linhas}\n  }}\n}}\n'


def main(argv):
    antes = load()
    token = os.environ.get("GITHUB_TOKEN")
    novo, falhas = refresh(repos(ROOT / "apps"), antes, lambda r: fetch(r, token))
    mudou = {a: (antes.get(a), n) for a, n in novo.items() if antes.get(a) != n}
    print(f"{len(novo)} apps with stars, {len(mudou)} changed, {len(falhas)} not read" + ("" if "--apply" in argv else "  (dry run: add --apply)"))
    for a in falhas:
        print(f"  not read: {a}")
    if not novo:
        return 1
    if "--apply" in argv:
        FILE.write_text(dump(novo, datetime.date.today().isoformat()))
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
        (Path(d) / "s.json").write_text(texto)
        assert load(Path(d) / "s.json") == novo and load(Path(d) / "nada.json") == {}
    assert PAGE.search('x"stargazerCount":7164,"watcherCount":103')[1] == "7164"
    print("stars selftest: ok")
    return 0


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else main(sys.argv[1:]))
