#!/usr/bin/env python3
"""Links the arr apps that are installed, through their own APIs (`qh --arr-link`): only what is missing or still at its default.

After installing Sonarr, Radarr, Lidarr, Prowlarr, Bazarr and qBittorrent each one still has to be told about the others. This does
the part that has one right answer:

    folders      /data/torrents/{tv,movies,music} and /data/media/{tv,movies,music} (one tree, so an import is a hardlink)
    root folder  the library folder of each of Sonarr, Radarr and Lidarr, when it has none
    naming       renaming on, with the TRaSH Guides scheme (Lidarr keeps its own formats), only while naming is factory default
    hardlinks    "use hardlinks instead of copy" on, when off
    downloads    qBittorrent as the download client of each, when it has none; default save path /data/torrents (it says
                 /downloads, which the arr apps do not have); one category per app, each with its folder. Needs qBittorrent's sign-in
                 (QH_QBIT_USER and QH_QBIT_PASS: it makes a new temporary password on every start until you set one)
    Prowlarr     each installed Sonarr/Radarr/Lidarr as an application (full sync), when Prowlarr has none of that kind
    Bazarr       Sonarr and Radarr connected, when Bazarr uses neither yet

Indexers, quality and subtitle languages stay yours to choose. Each app's API key is read from its own config file; the apps reach
each other by container name, the host reaches them on the published port. What touches the world goes through `ctx`, so the
selftest runs against fakes.

    python3 arrlink.py --selftest
"""

import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

# app -> (published port on the host, container port, API version, where its library lives under /data, qBittorrent category)
APPS = {
    "sonarr": (8989, 8989, "v3", "/data/media/tv", "tv-sonarr"),
    "radarr": (7878, 7878, "v3", "/data/media/movies", "radarr"),
    "lidarr": (8686, 8686, "v1", "/data/media/music", "lidarr"),
}
PROWLARR = (9696, 9696, "v1")
QBIT = ("qbittorrent", 8169)
BAZARR = ("bazarr", 6767)
# qBittorrent category -> save path
CATEGORIES = {"tv-sonarr": "/data/torrents/tv", "radarr": "/data/torrents/movies", "lidarr": "/data/torrents/music"}
FOLDERS = ["/data/torrents", *CATEGORIES.values(), "/data/usenet", "/data/media/tv", "/data/media/movies", "/data/media/music"]
KEY = re.compile(r"<ApiKey>([^<]+)</ApiKey>")
BAZARR_KEY = re.compile(r"^auth:\n(?:[ \t].*\n)*?[ \t]+apikey:[ \t]*['\"]?([0-9a-fA-F]+)", re.M)
# app -> (the switch that turns renaming on, {field: factory format}, {field: what replaces it})
# The replacements are the TRaSH Guides' recommended formats (docs/json/<app>/naming in TRaSH-Guides/Guides).
_TRASH_TAIL = ("{[Custom Formats]}{[Quality Full]}{[Mediainfo AudioCodec}{ Mediainfo AudioChannels]}"
               "{[MediaInfo VideoDynamicRangeType]}{[Mediainfo VideoCodec]}{-Release Group}")
NAMING = {
    "sonarr": ("renameEpisodes",
               {"standardEpisodeFormat": "{Series Title} - S{season:00}E{episode:00} - {Episode Title} {Quality Full}",
                "dailyEpisodeFormat": "{Series Title} - {Air-Date} - {Episode Title} {Quality Full}",
                "animeEpisodeFormat": "{Series Title} - S{season:00}E{episode:00} - {Episode Title} {Quality Full}",
                "seriesFolderFormat": "{Series Title}", "seasonFolderFormat": "Season {season}"},
               {"standardEpisodeFormat": "{Series CleanTitleWithoutYear} {(Series Year)} - S{season:00}E{episode:00} - "
                                         "{Episode CleanTitle:90} " + _TRASH_TAIL,
                "dailyEpisodeFormat": "{Series CleanTitleWithoutYear} {(Series Year)} - {Air-Date} - {Episode CleanTitle:90} " + _TRASH_TAIL,
                "animeEpisodeFormat": "{Series CleanTitleWithoutYear} {(Series Year)} - S{season:00}E{episode:00} - {absolute:000} - "
                                      "{Episode CleanTitle:90} {[Custom Formats]}{[Quality Full]}{[Mediainfo AudioCodec}"
                                      "{ Mediainfo AudioChannels]}{MediaInfo AudioLanguages}{[MediaInfo VideoDynamicRangeType]}"
                                      "[{Mediainfo VideoCodec }{MediaInfo VideoBitDepth}bit]{-Release Group}",
                "seriesFolderFormat": "{Series CleanTitleWithoutYear} {(Series Year)}", "seasonFolderFormat": "Season {season:00}"}),
    "radarr": ("renameMovies",
               {"standardMovieFormat": "{Movie Title} ({Release Year}) {Quality Full}",
                "movieFolderFormat": "{Movie Title} ({Release Year})"},
               {"standardMovieFormat": "{Movie CleanTitle} {(Release Year)} - {{Edition Tags}} {[MediaInfo 3D]}" + _TRASH_TAIL,
                "movieFolderFormat": "{Movie CleanTitle} ({Release Year})"}),
    "lidarr": ("renameTracks",
               {"standardTrackFormat": "{Album Title} ({Release Year})/{Artist Name} - {Album Title} - {track:00} - {Track Title}",
                "artistFolderFormat": "{Artist Name}"}, {}),
}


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


def bazarr_key(config_yaml):
    m = BAZARR_KEY.search(config_yaml or "")
    return m.group(1) if m else None


class Bazarr:
    """Bazarr's API: settings as JSON on the way out, as a form of `settings-<section>-<name>` on the way in."""

    def __init__(self, base, chave):
        self.base, self.chave = base.rstrip("/"), chave

    def _req(self, dados=None):
        req = urllib.request.Request(self.base + "/api/system/settings", data=dados, headers={"X-API-KEY": self.chave})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except (urllib.error.HTTPError, OSError) as e:
            raise LinkError(f"bazarr: {e}") from None

    def settings(self):
        return json.loads(self._req())

    def save(self, valores):
        self._req(urllib.parse.urlencode(valores).encode())


def _qbit_steps(q, arr, passos):
    prefs, existentes = q.prefs(), q.categories()
    if prefs.get("save_path", "").rstrip("/") != "/data/torrents":
        passos.append(("qbittorrent: default save path /data/torrents (where the arr apps look for it)",
                       lambda: q.set_prefs({"save_path": "/data/torrents"})))
    faltam = [APPS[a][4] for a in arr if APPS[a][4] not in existentes]
    if faltam:
        def criar():
            for nome in faltam:
                q.add_category(nome, CATEGORIES[nome])
            # without automatic management a category's folder is ignored
            q.set_prefs({"auto_tmm_enabled": True})
        passos.append((f"qbittorrent: categories {', '.join(faltam)}, each with its folder (automatic torrent management on)", criar))


def _naming_step(api, a, passos):
    chave, fabrica, novo = NAMING[a]
    atual = api.call("GET", "/config/naming")
    if not atual.get(chave) and all(atual.get(k) == v for k, v in fabrica.items()):
        esquema = "TRaSH Guides naming" if novo else "its own naming formats"
        passos.append((f"{a}: rename on import, {esquema}",
                       lambda: api.call("PUT", f"/config/naming/{atual['id']}", {**atual, **novo, chave: True})))


def _hardlink_step(api, a, passos):
    atual = api.call("GET", "/config/mediamanagement")
    if not atual.get("copyUsingHardlinks"):
        passos.append((f"{a}: use hardlinks instead of copy",
                       lambda: api.call("PUT", f"/config/mediamanagement/{atual['id']}", {**atual, "copyUsingHardlinks": True})))


def _bazarr_steps(ctx, instalados, apis, passos, avisos):
    chave = ctx["key"]("bazarr")
    if not chave:
        avisos.append("bazarr: no API key yet (start it once, so it writes config.yaml); left out.")
        return
    bz = Bazarr(ctx["url"]("bazarr"), chave)
    atual = bz.settings()
    interno = ctx.get("internal", lambda n, p: f"http://{n}:{p}")
    for a in ("sonarr", "radarr"):
        if a not in instalados or a not in apis or atual["general"].get(f"use_{a}") or atual[a].get("apikey"):
            continue
        destino = urllib.parse.urlsplit(interno(a, APPS[a][1]))
        valores = {f"settings-general-use_{a}": "true", f"settings-{a}-ip": destino.hostname,
                   f"settings-{a}-port": destino.port, f"settings-{a}-apikey": apis[a].chave}
        passos.append((f"bazarr: connect {a}", lambda v=valores: bz.save(v)))


RECYCLARR = {"sonarr": ("series", "series"), "radarr": ("movies", "movie")}   # app -> (instance name, quality_definition type)


def recyclarr_yaml(apis, interno):
    """The recyclarr.yml for the arr apps found: one instance each, the TRaSH quality sizes only (profiles change what the person
    already set up in the apps, so they are left for them to add)."""
    blocos = []
    for a in ("radarr", "sonarr"):
        if a in apis:
            nome, tipo = RECYCLARR[a]
            blocos.append(f"{a}:\n  {nome}:\n    base_url: {interno(a, APPS[a][1])}\n    api_key: {apis[a].chave}\n"
                          f"    quality_definition:\n      type: {tipo}\n")
    return "\n".join(blocos)


def _recyclarr_steps(ctx, apis, passos, avisos):
    pasta = ctx["recyclarr"]()
    alvo = [a for a in RECYCLARR if a in apis]
    if pasta is None or not alvo:
        return
    arquivo = pasta / "recyclarr.yml"
    if arquivo.exists():
        faltam = [a for a in alvo if f"{a}:" not in arquivo.read_text()]
        if faltam:
            avisos.append(f"recyclarr: recyclarr.yml already exists and has no {', '.join(faltam)} section; it was not touched "
                          "(an existing file is never rewritten).")
        return
    interno = ctx.get("internal", lambda n, p: f"http://{n}:{p}")
    texto = recyclarr_yaml({a: apis[a] for a in alvo}, interno)

    def escreve():
        pasta.mkdir(parents=True, exist_ok=True)
        fd = os.open(arquivo, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(texto)
    passos.append((f"recyclarr: write recyclarr.yml for {', '.join(alvo)} (TRaSH quality sizes)", escreve))


def plan(ctx):
    """([(description, callable)], [notice]). Reads what exists now, so a dry-run already shows the real differences.

    ctx: installed() -> [app], key(app) -> str, url(app) -> base on the host, mkdir(path) -> None, qbit() -> (user, pass) or None."""
    passos, avisos = [], []
    instalados = [a for a in ("sonarr", "radarr", "lidarr", "prowlarr", "bazarr", "qbittorrent") if a in ctx["installed"]()]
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
    if arr:
        passos.append(("folders under the media root: " + ", ".join(FOLDERS), lambda: [ctx["mkdir"](p) for p in FOLDERS]))
    # qBittorrent first: the arr apps test the sign-in when the client is added
    if q and arr:
        try:
            _qbit_steps(q, arr, passos)
        except (LinkError, ValueError) as e:
            avisos.append(str(e))
    for a in arr:
        if a not in apis:
            continue
        api = apis[a]
        try:
            if not api.call("GET", "/rootfolder"):
                passos.append((f"{a}: root folder {APPS[a][3]}", lambda api=api, a=a: _root(api, a)))
            _naming_step(api, a, passos)
            _hardlink_step(api, a, passos)
            if "qbittorrent" in instalados:
                if api.call("GET", "/downloadclient"):
                    pass
                elif not cred:
                    avisos.append(f"{a}: qBittorrent is not its download client yet; give QH_QBIT_USER and QH_QBIT_PASS "
                                  "(set a password in qBittorrent first) and run this again.")
                elif q:
                    passos.append((f"{a}: qBittorrent as the download client", lambda api=api, a=a, c=cred: _client(api, a, c)))
        except LinkError as e:
            avisos.append(f"{a}: {e}")
    if "prowlarr" in apis:
        pw = apis["prowlarr"]
        try:
            existentes = {x.get("implementation") for x in (pw.call("GET", "/applications") or [])}
            for a in arr:
                if a in apis and a.capitalize() not in existentes:
                    passos.append((f"prowlarr: {a} as an application", lambda a=a: _application(pw, a, apis[a], ctx)))
        except LinkError as e:
            avisos.append(f"prowlarr: {e}")
    if ctx.get("recyclarr"):
        _recyclarr_steps(ctx, apis, passos, avisos)
    if "bazarr" in instalados:
        try:
            _bazarr_steps(ctx, instalados, apis, passos, avisos)
        except (LinkError, ValueError, KeyError) as e:
            avisos.append(str(e))
    return passos, avisos


class Qbit:
    """qBittorrent's WebUI API (v2): a session cookie, preferences as JSON."""

    def __init__(self, base, usuario, senha):
        import http.cookiejar
        self.base = base.rstrip("/")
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

    def categories(self):
        return json.loads(self._req("/api/v2/torrents/categories"))

    def add_category(self, nome, pasta):
        self._req("/api/v2/torrents/createCategory", urllib.parse.urlencode({"category": nome, "savePath": pasta}).encode())

    def set_prefs(self, valores):
        self._req("/api/v2/app/setPreferences", urllib.parse.urlencode({"json": json.dumps(valores)}).encode())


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
    estado = {"prefs": {"save_path": "/downloads"}, "cats": {}, "root": {"sonarr": [], "lidarr": []},
              "clients": {}, "apps": [], "posts": [],
              "naming": {a: {"id": 1, NAMING[a][0]: False, **NAMING[a][1]} for a in ("sonarr", "lidarr")},
              "mm": {"sonarr": {"id": 1, "copyUsingHardlinks": False}, "lidarr": {"id": 1, "copyUsingHardlinks": True}},
              "bazarr": {"general": {"use_sonarr": False}, "sonarr": {"apikey": ""}, "radarr": {"apikey": ""}}}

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

        def _corpo(self):
            return self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode()

        def do_GET(self):
            q, p = self._quem(), self.path
            if p.startswith("/api/v2/"):
                if "SID=ok" not in (self.headers.get("Cookie") or ""):
                    return self._j({}, 403)
                return self._j(estado["cats"] if p.endswith("/categories") else estado["prefs"])
            if p == "/api/system/settings":
                return self._j(estado["bazarr"])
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
            for fim, chave in (("/config/naming", "naming"), ("/config/mediamanagement", "mm")):
                if p.endswith(fim):
                    return self._j(estado[chave][q])
            self._j({}, 404)

        def do_PUT(self):
            q, secao = self._quem(), self.path.split("/")[-2]
            corpo = json.loads(self._corpo())
            estado["posts"].append((q, self.path, corpo))
            estado[{"naming": "naming", "mediamanagement": "mm"}[secao]][q] = corpo
            self._j(corpo, 202)

        def do_POST(self):
            q = self._quem()
            if self.path == "/api/v2/auth/login":
                ok = urllib.parse.parse_qs(self._corpo()).get("password") == ["segredo1"]
                self.send_response(204 if ok else 401)
                if ok:
                    self.send_header("Set-Cookie", "SID=ok; path=/")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            if self.path.startswith("/api/v2/"):
                dados = urllib.parse.parse_qs(self._corpo())
                if self.path.endswith("/createCategory"):
                    estado["cats"][dados["category"][0]] = dados["savePath"][0]
                else:
                    novos = json.loads(dados["json"][0])
                    estado["prefs"].update(novos)
                return self._j({})
            if self.path == "/api/system/settings":
                for k, v in urllib.parse.parse_qsl(self._corpo()):
                    _, secao, nome = k.split("-", 2)
                    estado["bazarr"][secao][nome] = v
                return self._j({})
            corpo = json.loads(self._corpo() or "{}")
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
    ctx = {"installed": lambda: ["sonarr", "lidarr", "prowlarr", "bazarr", "qbittorrent"],
           "key": lambda a: {"sonarr": "S1", "lidarr": "L1", "prowlarr": "P1", "bazarr": "ab12"}[a], "url": lambda a: base,
           "mkdir": criadas.append, "qbit": lambda: None}
    passos, avisos = plan(ctx)
    nomes = [d for d, _ in passos]
    assert "sonarr: root folder /data/media/tv" in nomes and "sonarr: rename on import, TRaSH Guides naming" in nomes, nomes
    assert "sonarr: use hardlinks instead of copy" in nomes and "lidarr: use hardlinks instead of copy" not in nomes
    assert "prowlarr: lidarr as an application" in nomes and "bazarr: connect sonarr" in nomes
    assert not any("qBittorrent" in n or n.startswith("qbittorrent") for n in nomes), nomes
    assert sum("QH_QBIT_USER" in a for a in avisos) == 2 and not estado["posts"], "planning writes nothing"

    ctx["qbit"] = lambda: ("eu", "segredo1")
    passos, avisos = plan(ctx)
    nomes = [d for d, _ in passos]
    assert not avisos and nomes[1].startswith("qbittorrent: default save path"), (nomes, avisos)
    for _, fn in passos:
        fn()
    assert criadas == FOLDERS and estado["prefs"]["auto_tmm_enabled"]
    assert estado["cats"] == {"tv-sonarr": "/data/torrents/tv", "lidarr": "/data/torrents/music"}
    assert estado["prefs"]["save_path"] == "/data/torrents" and estado["mm"]["sonarr"]["copyUsingHardlinks"]
    assert estado["naming"]["sonarr"]["renameEpisodes"] and estado["naming"]["sonarr"]["seasonFolderFormat"] == "Season {season:00}"
    assert estado["naming"]["lidarr"]["renameTracks"]
    assert estado["bazarr"]["sonarr"] == {"apikey": "S1", "ip": "sonarr", "port": "8989"}
    lid = estado["root"]["lidarr"][0]
    assert lid["path"] == "/data/media/music" and lid["defaultQualityProfileId"] == 7 and lid["defaultMetadataProfileId"] == 7
    app = next(c for q, p, c in estado["posts"] if p.endswith("/applications") and c["name"] == "Sonarr")
    campos = {f["name"]: f["value"] for f in app["fields"]}
    assert campos == {"prowlarrUrl": "http://prowlarr:9696", "baseUrl": "http://sonarr:8989", "apiKey": "S1"} and app["syncLevel"] == "fullSync"
    cli = estado["clients"]["lidarr"][0]
    assert {f["name"]: f["value"] for f in cli["fields"]}["host"] == "qbittorrent" and cli["name"] == "qBittorrent"
    # run again: everything exists (the folders step is the only one that repeats, and it is `mkdir -p`)
    assert [d for d, _ in plan(ctx)[0] if not d.startswith("folders")] == [], plan(ctx)[0]
    # what the person changed is left alone: renaming turned off again with the new formats in place
    estado["naming"]["sonarr"]["renameEpisodes"] = False
    assert not any("rename" in d for d, _ in plan(ctx)[0])
    # recyclarr: written once with the keys, mode 600, only for the arr apps that have one; an existing file is never rewritten
    import tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as d:
        pasta = Path(d) / "config"
        ctx2 = {**ctx, "recyclarr": lambda: pasta}
        passos2, _ = plan(ctx2)
        escrever = [f for desc, f in passos2 if desc.startswith("recyclarr:")]
        assert len(escrever) == 1 and not pasta.exists(), "dry-run writes nothing"
        escrever[0]()
        texto = (pasta / "recyclarr.yml").read_text()
        assert "base_url: http://sonarr:8989\n    api_key: S1" in texto and "radarr:" not in texto and "type: series" in texto, texto
        assert oct((pasta / "recyclarr.yml").stat().st_mode & 0o777) == "0o600"
        assert not any(desc.startswith("recyclarr:") for desc, _ in plan(ctx2)[0])
        (pasta / "recyclarr.yml").write_text("radarr:\n  x: {}\n")
        assert any("no sonarr section" in a for a in plan(ctx2)[1]) and (pasta / "recyclarr.yml").read_text().startswith("radarr:")
    # a wrong password adds no client
    ctx["qbit"], estado["clients"] = lambda: ("eu", "errada99"), {}
    errado, av = plan(ctx)
    assert any("sign-in was refused" in a for a in av) and not any("qBittorrent as" in d for d, _ in errado)
    # a key that is not there is said, and a wrong key (401) is an error line, not a crash
    ctx["key"] = lambda a: None if a == "lidarr" else {"sonarr": "X", "prowlarr": "P1", "bazarr": "ab12"}[a]
    _, avisos = plan(ctx)
    assert any("lidarr: no API key" in a for a in avisos) and any(a.startswith("sonarr:") and "401" in a for a in avisos), avisos
    assert api_key("<Config><ApiKey>abc123</ApiKey></Config>") == "abc123" and api_key("") is None
    assert bazarr_key("addic7ed:\n  apikey: ''\nauth:\n  allow_iframe_embedding: false\n  apikey: ab12\n") == "ab12" and bazarr_key("") is None
    srv.shutdown()
    print("arrlink selftest: ok")
    return 0


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else print(__doc__) or 0)
