#!/usr/bin/env python3
"""What Podman keeps on the disk that nothing uses any more: images, networks, volumes.

Every update leaves the previous image behind. `podman image prune -a` would clear
them, and also the image of every service that is installed but stopped — pulled
again at its next start. So "unused" here means what no container uses AND no
installed unit asks for: the `Image=` of every Quadlet file on the host decides.

    python3 resources.py                       # what could go, and how much
    python3 resources.py --json                # the same, for the store
    python3 resources.py prune images --apply  # remove them (dry-run without --apply)
    python3 resources.py --selftest

Networks and volumes are only listed when nothing — no container, no Quadlet
file — refers to them. A volume holds data, so pruning volumes asks for its name
typed (or --confirmed, which the store passes after asking the person).
"""

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PODMAN = os.environ.get("QH_PODMAN", "podman")     # tests point it at a stand-in
KINDS = ("images", "networks", "volumes")


# -- what the units ask for ------------------------------------------------------

def quadlet_files(home, suffix):
    base = Path(home) / ".config/containers/systemd"
    return sorted(base.rglob(f"*{suffix}")) if base.is_dir() else []


def directive(texto, chave):
    """The values of `chave=` in a unit's text (the last assignment wins for a scalar; all are returned)."""
    return [m.group(1).strip() for m in re.finditer(rf"^{chave}\s*=\s*(.+)$", texto, re.M)]


def normalize(ref):
    """`neosmemo/memos:0.31` -> `docker.io/neosmemo/memos:0.31`, the way Podman names it."""
    ref = ref.strip()
    primeiro = ref.split("/", 1)[0]
    if "/" not in ref:
        return "docker.io/library/" + ref
    if "." in primeiro or ":" in primeiro or primeiro == "localhost":
        return ref
    return "docker.io/" + ref


def wanted_images(home):
    """(names, digests) every installed unit asks for in `Image=`."""
    nomes, digests = set(), set()
    # The units, and their drop-ins: the version of an app that follows its project's releases is pinned in a drop-in
    # (`<unit>.container.d/10-image.conf`), and the panel's own `Image=` goes in `50-store.conf`. Reading only the units would
    # take the image an app really runs, and will pull again at its next start, for an unused one, and delete it.
    base = Path(home) / ".config/containers/systemd"
    ajustes = sorted(base.rglob("*.container.d/*.conf")) if base.is_dir() else []
    for f in quadlet_files(home, ".container") + quadlet_files(home, ".image") + ajustes:
        for ref in directive(f.read_text(errors="replace"), "Image"):
            if ref.endswith(".image") or ref.endswith(".build"):
                continue                    # a reference to another Quadlet file, not a name
            if "@sha256:" in ref:
                digests.add("sha256:" + ref.split("@sha256:", 1)[1])
            nomes.add(normalize(ref.split("@")[0]))
    return nomes, digests


def declared(home, suffix, chave, prefixo):
    """Names a `.network`/`.volume` Quadlet file creates: its own key, else `systemd-<stem>`."""
    saida = set()
    for f in quadlet_files(home, suffix):
        explicito = directive(f.read_text(errors="replace"), chave)
        saida.add(explicito[-1] if explicito else prefixo + f.stem)
    return saida


# -- podman ------------------------------------------------------------------------

# The reads the panel repeats (images, ps -a, volumes, networks) go to the user's Podman API socket when there is one: the same
# answer as the CLI with no process to start (~50 ms each). Anything else, and any failure, is the CLI as before. A read only: the
# panel never mounts this socket in a container, and never writes through it.
API_VERSION = "v5.0.0"
API_PATHS = {("images",): "/images/json", ("ps", "-a"): "/containers/json?all=true", ("volume", "ls"): "/volumes/json",
             ("network", "ls"): "/networks/json",
             ("volume", "ls", "--filter", "dangling=true"): "/volumes/json?filters=%7B%22dangling%22%3A%5B%22true%22%5D%7D"}


def api_socket():
    """The Podman socket of this user, or None (a stand-in `QH_PODMAN`, the switch `QH_NO_PODMAN_SOCKET`, or no socket)."""
    if PODMAN != "podman" or "QH_PODMAN" in os.environ or os.environ.get("QH_NO_PODMAN_SOCKET"):
        return None
    caminho = Path(os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{os.getuid()}") / "podman/podman.sock"
    return str(caminho) if caminho.is_socket() else None


def elapsed(segundos):
    s = max(int(segundos), 0)
    for limite, nome in ((60, "second"), (3600, "minute"), (86400, "hour"), (10**9, "day")):
        if s < limite:
            n = s // {"second": 1, "minute": 60, "hour": 3600, "day": 86400}[nome]
            return f"{n} {nome}{'' if n == 1 else 's'}"
    return f"{s // 86400} days"


def status_text(c, agora):
    """What `podman ps` writes in its STATUS column ("Up 5 minutes (healthy)", "Exited (1) 2 hours ago"), from the API's fields."""
    estado = c.get("State") or ""
    if estado == "running":
        desde = c.get("StartedAt") or 0
        sonda = c.get("Status") or ""
        return f"Up {elapsed(agora - desde)}" + (f" ({sonda})" if sonda in ("healthy", "unhealthy", "starting") else "") if desde > 0 else "Up"
    if estado in ("exited", "stopped"):
        fim = c.get("ExitedAt") or 0
        return f"Exited ({c.get('ExitCode', 0)}) {elapsed(agora - fim)} ago" if fim > 0 else f"Exited ({c.get('ExitCode', 0)})"
    return estado.capitalize() or (c.get("Status") or "")


def api_connection(sock, timeout):
    """An HTTP connection over the Podman socket; `timeout` None waits for as long as it takes (the event stream)."""
    import http.client
    import socket as _socket

    class Unix(http.client.HTTPConnection):
        def connect(self):
            self.sock = _socket.socket(_socket.AF_UNIX)
            self.sock.settimeout(self.timeout)
            self.sock.connect(sock)
    return Unix("localhost", timeout=timeout)


def api_json(args):
    """The answer of the API for `args` in the shape the CLI gives, or None when this one is not asked that way or fails."""
    caminho, sock = API_PATHS.get(tuple(args)), api_socket()
    if not caminho or not sock:
        return None
    import http.client
    try:
        c = api_connection(sock, 10)
        c.request("GET", f"/{API_VERSION}/libpod{caminho}")
        r = c.getresponse()
        corpo = r.read()
        c.close()
        if r.status != 200:
            return None
        dados = json.loads(corpo or "[]") or []
    except (OSError, ValueError, http.client.HTTPException):
        return None
    if not isinstance(dados, list):
        return None
    if tuple(args) == ("ps", "-a"):              # the API's Status is only the probe's word; the CLI's is the sentence the page shows
        agora = time.time()
        for c in dados:
            if isinstance(c, dict):
                c["Status"] = status_text(c, agora)
    if tuple(args) == ("images",):               # the CLI's field for the date, an ISO string
        for im in dados:
            if isinstance(im, dict) and "CreatedAt" not in im and isinstance(im.get("Created"), int):
                im["CreatedAt"] = datetime.datetime.fromtimestamp(im["Created"], datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return dados


def podman_json(*args):
    via_api = api_json(args)
    if via_api is not None:
        return via_api
    r = subprocess.run([PODMAN, *args, "--format", "json"], capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip() or f"podman {' '.join(args)} failed")
    return json.loads(r.stdout or "[]") or []


def survey(home):
    """What is unused, with sizes: {images: [...], networks: [...], volumes: [...], reclaimable: bytes}."""
    nomes, digests = wanted_images(home)
    # One image can come back once per tag, and it has to be judged as ONE: in use under any of its
    # names means in use, and its size counts once.
    por_id = {}
    for im in podman_json("images"):
        g = por_id.setdefault(im["Id"], {"im": im, "names": [], "refs": set(), "dig": set(), "uso": 0})
        g["names"] += [n for n in (im.get("Names") or []) if n not in g["names"]]
        g["refs"] |= {normalize(n) for n in (im.get("Names") or [])}
        g["dig"] |= {d.split("@")[-1] for d in (im.get("RepoDigests") or [])} | ({im["Digest"]} if im.get("Digest") else set())
        g["uso"] = max(g["uso"], im.get("Containers", 0))
    imagens = []
    for iid, g in por_id.items():
        if g["uso"] or g["refs"] & nomes or g["dig"] & digests:
            continue
        imagens.append({"id": iid, "name": (g["names"] or ["<none>"])[0], "tags": len(g["names"]),
                        "size": g["im"].get("Size", 0), "created": g["im"].get("Created", 0)})
    imagens.sort(key=lambda x: -x["size"])

    containers = podman_json("ps", "-a")
    em_uso = {n for c in containers for n in (c.get("Networks") or [])}
    mantidas = declared(home, ".network", "NetworkName", "systemd-") | {"podman"}
    redes = [{"name": n["name"]} for n in podman_json("network", "ls")
             if n["name"] not in em_uso and n["name"] not in mantidas]

    # Podman's own word for "no container, running or not, mounts it"; a Quadlet-declared one is kept.
    vol_decl = declared(home, ".volume", "VolumeName", "systemd-")
    volumes = [{"name": v["Name"]} for v in podman_json("volume", "ls", "--filter", "dangling=true")
               if v["Name"] not in vol_decl]
    return {"images": imagens, "networks": redes, "volumes": volumes,
            "reclaimable": sum(i["size"] for i in imagens)}


def human(n):
    for u in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or u == "TB":
            return f"{n:.0f} {u}" if u == "B" else f"{n:.1f} {u}"
        n /= 1024


def prune(kind, home, apply):
    """Removes what `survey` found, one by one (a failure on one does not stop the rest). Returns (done, failed)."""
    achado = survey(home)[kind]
    comando = {"images": "rmi", "networks": ("network", "rm"), "volumes": ("volume", "rm")}[kind]
    comando = (comando,) if isinstance(comando, str) else comando
    feitos = falhas = 0
    for item in achado:
        alvo = item["id"] if kind == "images" else item["name"]
        rotulo = item["name"] + (f" (+{item['tags'] - 1} tags)" if kind == "images" and item.get("tags", 1) > 1 else "") \
            + (f"  ({human(item['size'])})" if kind == "images" else "")
        if not apply:
            print(f"  would remove {rotulo}")
            continue
        if kind == "images":
            # An image with several tags is not removed by ID without --force, and --force also kills
            # containers made from it. None may exist (the survey said so a moment ago): ask once more.
            vivo = subprocess.run([PODMAN, "ps", "-a", "-q", "--filter", f"ancestor={alvo}"], capture_output=True, text=True)
            if vivo.stdout.strip():
                falhas += 1
                print(f"  kept {rotulo}: a container uses it now")
                continue
            r = subprocess.run([PODMAN, "rmi", "--force", alvo], capture_output=True, text=True)
        else:
            r = subprocess.run([PODMAN, *comando, alvo], capture_output=True, text=True)
        if r.returncode == 0:
            feitos += 1
            print(f"  removed {rotulo}")
        else:
            falhas += 1
            print(f"  kept {rotulo}: {(r.stderr.strip().splitlines() or ['?'])[-1]}")
    if apply:
        print(f"\nremoved {feitos}" + (f", kept {falhas} (still referenced by something)" if falhas else ""))
    elif not achado:
        print(f"  no unused {kind}.")
    return feitos, falhas


# -- command line --------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("action", nargs="?", choices=("list", "prune"), default="list")
    ap.add_argument("kind", nargs="?", choices=KINDS)
    ap.add_argument("--apply", action="store_true", help="do it (the default is to show)")
    ap.add_argument("--confirmed", action="store_true", help="skip the typed confirmation for volumes")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--prefix", help="sandbox home")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    home = Path(a.prefix) if a.prefix else Path.home()
    try:
        if a.action == "list":
            r = survey(home)
            if a.json:
                print(json.dumps(r))
                return 0
            print(f"images no unit or container uses: {len(r['images'])}, up to {human(r['reclaimable'])}")
            for i in r["images"][:15]:
                print(f"  {human(i['size']):>9}  {i['name']}")
            print(f"networks: {len(r['networks'])}   volumes: {len(r['volumes'])}")
            return 0
        if not a.kind:
            ap.error("prune what? " + ", ".join(KINDS))
        if a.kind == "volumes" and a.apply and not a.confirmed:
            # A volume is data: the name typed, the way qh asks for a restore.
            if input("type `volumes` to delete the unused volumes: ").strip() != "volumes":
                print("cancelled.")
                return 1
        prune(a.kind, home, a.apply)
        if not a.apply:
            print("\nnothing was removed. repeat with --apply")
        return 0
    except (RuntimeError, OSError, subprocess.TimeoutExpired, json.JSONDecodeError) as e:
        print(f"podman: {e}")
        return 1


# -- selftest --------------------------------------------------------------------------

def selftest():
    assert normalize("neosmemo/memos:0.31") == "docker.io/neosmemo/memos:0.31"
    assert normalize("nginx:1.29") == "docker.io/library/nginx:1.29"
    assert normalize("ghcr.io/a/b:1") == "ghcr.io/a/b:1" and normalize("localhost/x:1") == "localhost/x:1"
    with tempfile.TemporaryDirectory() as t:
        d = Path(t, ".config/containers/systemd/app")
        d.mkdir(parents=True)
        (d / "a.container").write_text("[Container]\nImage=ghcr.io/a/b:1.0\n")
        (d / "c.container").write_text("[Container]\nImage=docker.io/x/y:2@sha256:abc\n")
        (d / "a-net.network").write_text("[Network]\nNetworkName=a-net\n")
        (d / "z.network").write_text("[Network]\n")
        (d / "kept.volume").write_text("[Volume]\n")
        n, g = wanted_images(t)
        assert n == {"ghcr.io/a/b:1.0", "docker.io/x/y:2"} and g == {"sha256:abc"}, (n, g)
        # the version pinned in a drop-in is wanted too (an app of the project's own releases keeps its `Image=` untagged)
        (d / "c.container.d").mkdir()
        (d / "c.container.d" / "10-image.conf").write_text("[Container]\nImage=lscr.io/linuxserver/lidarr:3.1.6\n")
        (d / "c.container.d" / "50-store.conf").write_text("[Container]\nImage=ghcr.io/o/p:9\n")
        n, g = wanted_images(t)
        assert {"lscr.io/linuxserver/lidarr:3.1.6", "ghcr.io/o/p:9"} <= n, n
        for f in (d / "c.container.d").iterdir():
            f.unlink()
        (d / "c.container.d").rmdir()
        assert declared(t, ".network", "NetworkName", "systemd-") == {"a-net", "systemd-z"}

        # a stand-in podman: images (one used by a unit, one by a container, one by digest, two free),
        # networks and volumes
        falso = Path(t, "podman")
        falso.write_text("""#!/bin/sh
case "$*" in
  "images --format json") echo '[
    {"Id":"i1","Names":["ghcr.io/a/b:1.0"],"Size":100,"Containers":0},
    {"Id":"i2","Names":["ghcr.io/a/b:0.9"],"Size":300,"Containers":0},
    {"Id":"i3","Names":["docker.io/q/r:1"],"Size":50,"Containers":1},
    {"Id":"i4","Names":["docker.io/x/y:old"],"Size":70,"Containers":0,"RepoDigests":["docker.io/x/y@sha256:abc"]},
    {"Id":"i5","Names":[],"Size":20,"Containers":0},
    {"Id":"i2","Names":["ghcr.io/a/b:0.9-alt"],"Size":300,"Containers":0},
    {"Id":"i6","Names":["ghcr.io/a/b:1.0-twin"],"Size":40,"Containers":0},
    {"Id":"i6","Names":["docker.io/z/z:1"],"Size":40,"Containers":2}]';;
  "ps -a -q --filter ancestor=i2"|"ps -a -q --filter ancestor=i5") ;;
  "ps -a --format json") echo '[{"Networks":["used-net"],"Mounts":["/data"]}]';;
  "network ls --format json") echo '[{"name":"podman"},{"name":"a-net"},{"name":"systemd-z"},{"name":"used-net"},{"name":"stray"}]';;
  "volume ls --filter dangling=true --format json") echo '[{"Name":"vol-free"},{"Name":"systemd-kept"}]';;
  "rmi --force i2"|"rmi --force i5"|"network rm stray"|"volume rm vol-free") echo gone;;
  *) echo "unexpected: $*" >&2; exit 1;;
esac
""")
        falso.chmod(0o755)
        global PODMAN
        PODMAN = str(falso)
        r = survey(t)
        assert [i["id"] for i in r["images"]] == ["i2", "i5"], "the unit's image, the container's and the digest-pinned one stay; a tag listed twice is one image"
        assert r["reclaimable"] == 320, "and its size counts once"
        assert r["images"][0]["tags"] == 2
        assert [x["name"] for x in r["networks"]] == ["stray"], "the default, the declared and the used one stay"
        assert [x["name"] for x in r["volumes"]] == ["vol-free"], "a declared volume stays"
        assert prune("images", t, False) == (0, 0) and prune("images", t, True) == (2, 0)
        assert prune("networks", t, True) == (1, 0) and prune("volumes", t, True) == (1, 0)
    # the Podman API socket: a stand-in server on a unix socket answers like the real one; the sentence of `ps` is rebuilt
    import http.server
    import socketserver
    import threading
    with tempfile.TemporaryDirectory() as d:
        sock = os.path.join(d, "podman/podman.sock")
        os.makedirs(os.path.dirname(sock))
        respostas = {"/v5.0.0/libpod/containers/json?all=true": [
            {"Id": "a", "Names": ["x"], "State": "running", "Status": "healthy", "StartedAt": int(time.time()) - 125},
            {"Id": "b", "Names": ["y"], "State": "exited", "ExitCode": 3, "ExitedAt": int(time.time()) - 7300, "Status": ""}],
            "/v5.0.0/libpod/images/json": [{"Id": "i", "Names": ["n:1"], "Created": 1796982395}]}

        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                corpo = json.dumps(respostas.get(self.path, [])).encode()
                self.send_response(200 if self.path in respostas else 404)
                self.send_header("Content-Length", str(len(corpo)))
                self.end_headers()
                self.wfile.write(corpo)

            def log_message(self, *a):
                pass

        class U(socketserver.ThreadingUnixStreamServer):
            def get_request(self):
                c, _ = super().get_request()
                return c, ("local", 0)
        srv = U(sock, H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        antes, podman_antes = os.environ.get("XDG_RUNTIME_DIR"), globals()["PODMAN"]
        os.environ["XDG_RUNTIME_DIR"] = d
        os.environ.pop("QH_PODMAN", None)
        globals()["PODMAN"] = "podman"
        try:
            ps = api_json(("ps", "-a"))
            assert [c["Status"] for c in ps] == ["Up 2 minutes (healthy)", "Exited (3) 2 hours ago"], ps
            assert api_json(("images",))[0]["CreatedAt"].endswith("Z"), "the date the CLI writes"
            assert api_json(("volume", "ls")) is None, "an answer that is not a 200 is left to the CLI"
            assert api_json(("info",)) is None, "what the API is not asked is the CLI's"
            os.environ["QH_NO_PODMAN_SOCKET"] = "1"
            assert api_json(("ps", "-a")) is None, "the switch turns it off"
            del os.environ["QH_NO_PODMAN_SOCKET"]
        finally:
            srv.shutdown()
            globals()["PODMAN"] = podman_antes
            if antes is None:
                del os.environ["XDG_RUNTIME_DIR"]
            else:
                os.environ["XDG_RUNTIME_DIR"] = antes
    print("resources selftest: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
