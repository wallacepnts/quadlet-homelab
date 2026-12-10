#!/usr/bin/env python3
"""Links the arr apps that are installed, through their own APIs (`qh --arr-link`): only what is missing, nothing overwritten.

After installing Sonarr, Radarr, Lidarr, Prowlarr and qBittorrent each one still has to be told about the others. This does the
part that has one right answer, and only adds:

    folders      /data/torrents and /data/media/{tv,movies,music} (one tree, so a finished download is a hardlink, not a copy)
    root folder  the library folder of each of Sonarr, Radarr and Lidarr, when it has none
    Prowlarr     each installed Sonarr/Radarr/Lidarr as an application (full sync), when Prowlarr has none of that kind
    downloads    qBittorrent as the download client of each, when it has none and the sign-in is given, and its default save
                 path set to /data/torrents (it says /downloads, which the arr apps do not have: their health check flags it)
                 (QH_QBIT_USER and QH_QBIT_PASS: qBittorrent makes a new temporary password on every start until you set one)

Indexers stay yours to choose. Each app's API key is read from its own `config.xml`; the apps reach each other by container name,
the host reaches them on the published port. What touches the world goes through `ctx`, so the selftest runs against fakes.

    python3 arrlink.py --selftest
"""

import json
import re
import sys
import urllib.error
import urllib.request

# app -> (published port on the host, container port, API version, where its library lives under /data, qBittorrent category)
APPS = {
    "sonarr": (8989, 8989, "v3", "/data/media/tv", "tv-sonarr"),
    "radarr": (7878, 7878, "v3", "/data/media/movies", "radarr"),
    "lidarr": (8686, 8686, "v1", "/data/media/music", "lidarr"),
}
PROWLARR = (9696, 9696, "v1")
QBIT = ("qbittorrent", 8169)
FOLDERS = ["/data/torrents", "/data/usenet", "/data/media/tv", "/data/media/movies", "/data/media/music"]
KEY = re.compile(r"<ApiKey>([^<]+)</ApiKey>")


class LinkError(Exception):
    pass


def api_key(config_xml):
    m = KEY.search(config_xml or "")
    return m.group(1) if m else None


class Api:
    """One app's API on the host."""

    def __init__(self, base, versao, chave):
        self.base, self.v, self.chave = base.rstrip("/"), versao, chave

    def call(self, metodo, caminho, corpo=None):
        dados = json.dumps(corpo).encode() if corpo is not None else None
        req = urllib.request.Request(f"{self.base}/api/{self.v}{caminho}", data=dados, method=metodo,
                                     headers={"X-Api-Key": self.chave, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                texto = r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            detalhe = e.read().decode("utf-8", "replace")[:300]
            raise LinkError(f"{metodo} {caminho}: HTTP {e.code} {detalhe}") from None
        except OSError as e:
            raise LinkError(f"{metodo} {caminho}: {e}") from None
        return json.loads(texto) if texto.strip() else None


def _set(schema, **valores):
    """A copy of an API schema entry with its fields set by name."""
    item = json.loads(json.dumps(schema))
    for f in item["fields"]:
        if f["name"] in valores:
            f["value"] = valores[f["name"]]
    return item


def plan(ctx):
    """([(description, callable)], [notice]). Reads what exists now, so a dry-run already shows the real differences.

    ctx: installed() -> [app], key(app) -> str, url(app) -> base on the host, mkdir(path) -> None, qbit() -> (user, pass) or None."""
    passos, avisos = [], []
    instalados = [a for a in ("sonarr", "radarr", "lidarr", "prowlarr", "qbittorrent") if a in ctx["installed"]()]
    arr = [a for a in APPS if a in instalados]
    if not arr and "prowlarr" not in instalados:
        return [], ["No Sonarr, Radarr, Lidarr or Prowlarr is installed."]
    apis = {}
    for a in arr + (["prowlarr"] if "prowlarr" in instalados else []):
        chave = ctx["key"](a)
        if not chave:
            avisos.append(f"{a}: no API key yet (start it once, so it writes config.xml); left out.")
            continue
        apis[a] = Api(ctx["url"](a), PROWLARR[2] if a == "prowlarr" else APPS[a][2], chave)
    cred, q = (ctx["qbit"]() if "qbittorrent" in instalados else None), None
    if cred:
        try:
            q = Qbit(ctx["url"]("qbittorrent"), *cred)
        except LinkError as e:
            avisos.append(str(e))
            cred = None
    if arr:
        passos.append(("folders under the media root: " + ", ".join(FOLDERS), lambda: [ctx["mkdir"](p) for p in FOLDERS]))
    for a in arr:
        if a not in apis:
            continue
        api = apis[a]
        try:
            if not api.call("GET", "/rootfolder"):
                passos.append((f"{a}: root folder {APPS[a][3]}", lambda api=api, a=a: _root(api, a)))
            if "qbittorrent" in instalados:
                if api.call("GET", "/downloadclient"):
                    pass
                elif not cred:
                    avisos.append(f"{a}: qBittorrent is not its download client yet; give QH_QBIT_USER and QH_QBIT_PASS "
                                  "(set a password in qBittorrent first) and run this again.")
                else:
                    passos.append((f"{a}: qBittorrent as the download client", lambda api=api, a=a, c=cred: _client(api, a, c)))
        except LinkError as e:
            avisos.append(f"{a}: {e}")
    if q and arr:
        try:
            if q.prefs().get("save_path", "").rstrip("/") != "/data/torrents":
                passos.append(("qbittorrent: default save path /data/torrents (where the arr apps look for it)",
                               lambda q=q: q.set_prefs({"save_path": "/data/torrents"})))
        except LinkError as e:
            avisos.append(str(e))
    if "prowlarr" in apis:
        pw = apis["prowlarr"]
        try:
            existentes = {x.get("implementation") for x in (pw.call("GET", "/applications") or [])}
        except LinkError as e:
            avisos.append(f"prowlarr: {e}")
            existentes = None
        if existentes is not None:
            for a in arr:
                if a in apis and a.capitalize() not in existentes:
                    passos.append((f"prowlarr: {a} as an application", lambda a=a: _application(pw, a, apis[a], ctx)))
    return passos, avisos


class Qbit:
    """qBittorrent's WebUI API (v2): a session cookie, preferences as JSON."""

    def __init__(self, base, usuario, senha):
        import http.cookiejar
        import urllib.parse
        self.base, self._p = base.rstrip("/"), urllib.parse
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
        corpo = urllib.parse.urlencode({"username": usuario, "password": senha}).encode()
        # older versions answer "Ok." / "Fails." with 200, newer ones 204 / 401: a refusal is anything but a clean answer
        try:
            r = self._req("/api/v2/auth/login", corpo)
        except LinkError:
            r = "Fails."
        if r.strip() == "Fails.":
            raise LinkError("qbittorrent: the sign-in was refused (user or password)")
        try:
            self.prefs()
        except (LinkError, ValueError):
            raise LinkError("qbittorrent: the sign-in was refused (user or password)") from None

    def _req(self, caminho, dados=None):
        req = urllib.request.Request(self.base + caminho, data=dados, headers={"Referer": self.base})
        try:
            with self.op.open(req, timeout=20) as r:
                return r.read().decode("utf-8", "replace")
        except (urllib.error.HTTPError, OSError) as e:
            raise LinkError(f"qbittorrent {caminho}: {e}") from None

    def prefs(self):
        return json.loads(self._req("/api/v2/app/preferences"))

    def set_prefs(self, valores):
        self._req("/api/v2/app/setPreferences", self._p.urlencode({"json": json.dumps(valores)}).encode())


def _root(api, a):
    pasta = APPS[a][3]
    corpo = {"path": pasta}
    if a == "lidarr":
        qp, mp = api.call("GET", "/qualityprofile"), api.call("GET", "/metadataprofile")
        corpo.update({"name": "Music", "defaultQualityProfileId": qp[0]["id"], "defaultMetadataProfileId": mp[0]["id"],
                      "defaultMonitorOption": "all", "defaultNewItemMonitorOption": "all", "defaultTags": []})
    api.call("POST", "/rootfolder", corpo)


def _client(api, a, cred):
    esquema = next((x for x in api.call("GET", "/downloadclient/schema") if x["implementation"] == "QBittorrent"), None)
    if not esquema:
        raise LinkError(f"{a}: this version has no qBittorrent client")
    host, porta = QBIT
    categoria = {"sonarr": "tvCategory", "radarr": "movieCategory", "lidarr": "musicCategory"}[a]
    item = _set(esquema, host=host, port=porta, username=cred[0], password=cred[1], **{categoria: APPS[a][4]})
    item["name"] = "qBittorrent"
    item["enable"] = True
    api.call("POST", "/downloadclient", item)


def _application(pw, a, api, ctx):
    esquema = next((x for x in pw.call("GET", "/applications/schema") if x["implementation"] == a.capitalize()), None)
    if not esquema:
        raise LinkError(f"prowlarr: this version has no {a} application")
    interno = ctx.get("internal", lambda n, p: f"http://{n}:{p}")
    item = _set(esquema, prowlarrUrl=interno("prowlarr", PROWLARR[1]), baseUrl=interno(a, APPS[a][1]), apiKey=api.chave)
    item["name"] = a.capitalize()
    item["syncLevel"] = "fullSync"
    item["enable"] = True
    pw.call("POST", "/applications", item)


def selftest():
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer
    estado = {"save": "/downloads", "root": {"sonarr": [], "lidarr": []}, "clients": {"sonarr": []}, "apps": [], "posts": []}

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _j(self, obj, st=200):
            corpo = json.dumps(obj).encode()
            self.send_response(st)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)

        def _quem(self):
            return {"S": "sonarr", "L": "lidarr", "P": "prowlarr"}.get(self.headers.get("X-Api-Key", "?")[0])

        def do_GET(self):
            q, p = self._quem(), self.path
            if p == "/api/v2/app/preferences":
                return self._j({"save_path": estado["save"]}) if "SID=ok" in (self.headers.get("Cookie") or "") else self._j({}, 403)
            if q is None:
                return self._j({}, 401)
            if p.endswith("/rootfolder"):
                return self._j(estado["root"][q])
            if p.endswith("/downloadclient"):
                return self._j(estado["clients"].get(q, []))
            if p.endswith("/downloadclient/schema"):
                return self._j([{"implementation": "QBittorrent", "fields": [{"name": n, "value": None} for n in
                                ("host", "port", "username", "password", "tvCategory", "musicCategory")]}])
            if p.endswith("/applications"):
                return self._j(estado["apps"])
            if p.endswith("/applications/schema"):
                return self._j([{"implementation": i, "fields": [{"name": n, "value": None} for n in ("prowlarrUrl", "baseUrl", "apiKey")]}
                                for i in ("Sonarr", "Radarr", "Lidarr")])
            if p.endswith("/qualityprofile") or p.endswith("/metadataprofile"):
                return self._j([{"id": 7}])
            self._j({}, 404)

        def do_POST(self):
            q = self._quem()
            if self.path.startswith("/api/v2/"):
                import urllib.parse
                dados = urllib.parse.parse_qs(self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode())
                if self.path.endswith("/auth/login"):
                    ok = dados.get("password") == ["segredo"]
                    self.send_response(204 if ok else 401)
                    if ok:
                        self.send_header("Set-Cookie", "SID=ok; path=/")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                estado["save"] = json.loads(dados["json"][0])["save_path"]
                return self._j({})
            corpo = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
            estado["posts"].append((q, self.path, corpo))
            if self.path.endswith("/rootfolder"):
                estado["root"][q].append(corpo)
            elif self.path.endswith("/downloadclient"):
                estado["clients"].setdefault(q, []).append(corpo)
            elif self.path.endswith("/applications"):
                estado["apps"].append({"implementation": corpo["name"]})
            self._j({})

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_port}"
    criadas = []
    ctx = {"installed": lambda: ["sonarr", "lidarr", "prowlarr", "qbittorrent"],
           "key": lambda a: {"sonarr": "S1", "lidarr": "L1", "prowlarr": "P1"}[a], "url": lambda a: base,
           "mkdir": criadas.append, "qbit": lambda: None}
    passos, avisos = plan(ctx)
    nomes = [d for d, _ in passos]
    assert any(n.startswith("folders") for n in nomes) and "sonarr: root folder /data/media/tv" in nomes, nomes
    assert "prowlarr: sonarr as an application" in nomes and "prowlarr: lidarr as an application" in nomes
    assert not any("qBittorrent" in n for n in nomes) and sum("QH_QBIT_USER" in a for a in avisos) == 2, avisos
    assert not estado["posts"], "planning writes nothing"
    for _, fn in passos:
        fn()
    assert criadas == FOLDERS
    lid = estado["root"]["lidarr"][0]
    assert lid["path"] == "/data/media/music" and lid["defaultQualityProfileId"] == 7 and lid["defaultMetadataProfileId"] == 7
    app = next(c for q, p, c in estado["posts"] if p.endswith("/applications") and c["name"] == "Sonarr")
    campos = {f["name"]: f["value"] for f in app["fields"]}
    assert campos == {"prowlarrUrl": "http://prowlarr:9696", "baseUrl": "http://sonarr:8989", "apiKey": "S1"} and app["syncLevel"] == "fullSync"
    # run again: everything exists, nothing is added (the folders step is the only one that repeats, and it is `mkdir -p`)
    passos2, _ = plan(ctx)
    assert [d for d, _ in passos2 if not d.startswith("folders")] == [], passos2
    # with the qBittorrent sign-in the client is added, and an existing client is left alone
    ctx["qbit"] = lambda: ("admin", "segredo")
    passos3, avisos3 = plan(ctx)
    assert [d for d, _ in passos3 if "qBittorrent" in d] == ["sonarr: qBittorrent as the download client", "lidarr: qBittorrent as the download client"], passos3
    for d, fn in passos3:
        if "qBittorrent" in d:
            fn()
    assert any("qbittorrent: default save path" in d for d, _ in passos3)
    for d, fn in passos3:
        if d.startswith("qbittorrent"):
            fn()
    assert estado["save"] == "/data/torrents" and not any(d.startswith("qbittorrent") for d, _ in plan(ctx)[0])
    ctx["qbit"] = lambda: ("admin", "errada")
    errado, av5 = plan(ctx)
    assert any("sign-in was refused" in a for a in av5) and not any("qBittorrent as" in d for d, _ in errado), "a wrong password adds no client"
    ctx["qbit"] = lambda: ("admin", "segredo")
    cli = estado["clients"]["lidarr"][0]
    assert plan(ctx)[0] and not [d for d, _ in plan(ctx)[0] if "qBittorrent" in d], "a client that exists is left alone"
    assert {f["name"]: f["value"] for f in cli["fields"]}["host"] == "qbittorrent" and cli["name"] == "qBittorrent"
    # a key that is not there is said, and a wrong key (401) is an error line, not a crash
    ctx["key"] = lambda a: None if a == "lidarr" else {"sonarr": "X", "prowlarr": "P1"}[a]
    _, avisos4 = plan(ctx)
    assert any("lidarr: no API key" in a for a in avisos4) and any(a.startswith("sonarr:") and "401" in a for a in avisos4), avisos4
    assert api_key("<Config><ApiKey>abc123</ApiKey></Config>") == "abc123" and api_key("") is None
    srv.shutdown()
    print("arrlink selftest: ok")
    return 0


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else print(__doc__) or 0)
