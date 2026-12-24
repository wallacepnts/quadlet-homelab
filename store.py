#!/usr/bin/env python3
"""The app store: a web front end over `qh --catalog` and `qh <app> --apply`.

It installs nothing by itself. The catalog is `qh --catalog`, the plan is the
same dry-run a person reads in the terminal, and the install is the same
`qh <app> --apply` — one install path, not two. What the terminal would ask
(`manual` secrets, `[vars]`) the form asks first, and it is stored through the
same functions install.py uses, so a value the terminal refuses is refused here.

It runs on the host as a systemd --user service, not as a container: its whole
job is driving systemd and podman as you. A container would need your home,
your podman socket and your systemd bus, which is the same access without the
honesty (store/qh-store.service, docs/tools.md).

Access is a token in ~/.config/quadlet-homelab/store-token, created on the
first start. It listens on 127.0.0.1 unless told otherwise.

    python3 store.py                          # http://127.0.0.1:8484
    python3 store.py --listen 100.64.0.1:8484 # the host's tailnet address
    QH_STORE_LISTEN=100.64.0.1:8484 store.py  # the same, as the service reads it
    python3 store.py --prefix /tmp/test       # against a sandbox, like qh --prefix
    python3 store.py --selftest

No dependencies: stdlib only.
"""

import argparse
import base64
import ssl
import urllib.error
import urllib.parse
import urllib.request
import configparser
import contextlib
import datetime
import hashlib
import hmac
import struct
import html
import importlib.util
import json
import os
import platform
import re
import secrets
import signal
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from http import cookies
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import overrides as O  # noqa: E402
import qhui  # noqa: E402
import qrmini  # noqa: E402
import resources  # noqa: E402
import hostctl  # noqa: E402
import migrate  # noqa: E402
import ctrinfo  # noqa: E402
import alerts as A  # noqa: E402
import network as N  # noqa: E402
import svcwidgets as W  # noqa: E402
import imagepin  # noqa: E402
import manifest  # noqa: E402
import trials  # noqa: E402
import wsterm  # noqa: E402
import sandbox as SBX  # noqa: E402

_spec = importlib.util.spec_from_file_location("qh_install", ROOT / "install.py")
I = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(I)
_spec = importlib.util.spec_from_file_location("qh_updates", ROOT / "updates.py")
U = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(U)

PT = {
    "Cancelled.": "Cancelado.",
    "Putting back what had been done…": "Desfazendo o que já tinha sido feito…",
    "only an install can be cancelled": "só uma instalação pode ser cancelada",
    "the store is at": "a loja está em",
    "token created in": "token criado em",
    "the token is in": "o token está em",
    "read it with": "leia com",
    "another job is running": "outra tarefa está rodando",
    "nothing to do": "nada a fazer",
    "not running": "não está rodando",
    "this image is in use or an installed unit asks for it: not removed": "esta imagem está em uso ou uma unit instalada a pede: não foi removida",
    "your own .container saved": "o seu .container foi guardado",
    "this system is already installed as": "este sistema já está instalado como",
    "your own lines saved": "as suas linhas foram guardadas",
    "your own lines removed": "as suas linhas foram removidas",
    "The service did not come up with these lines. Going back to the previous ones:": "O serviço não subiu com estas linhas. Voltando às anteriores:",
    "back to the repository's .container": "de volta ao .container do repositório",
    "The service did not come up with this .container. Going back to the previous one:": "O serviço não subiu com este .container. Voltando ao anterior:",
    "confirm the warnings to go on": "confirme os avisos para continuar",
    "pick a time between a minute and a week from now": "escolha um horário entre um minuto e uma semana a partir de agora",
    "unknown service": "serviço desconhecido",
    "unknown unit": "unit desconhecida",
    "unknown action": "ação desconhecida",
    "not asked by this service": "não é pedido por este serviço",
    "empty value": "valor vazio",
    "no such backup of this service": "não há esse backup deste serviço",
    "not a .tar.gz": "não é um .tar.gz",
    "the upload was cut short": "o envio foi interrompido",
    "a backup with this name already exists; try again in a second":
        "já existe um backup com esse nome; tente de novo em um segundo",
    "not installed": "não instalado",
    "unknown file": "arquivo desconhecido",
    "marked deprecated, no install:": "marcado como descontinuado, sem instalação:",
    "invalid form": "formulário inválido",
    "no Quadlet generator here: only the form's own rules were checked":
        "sem o gerador do Quadlet aqui: só as regras do próprio formulário foram conferidas",
    "customization removed": "personalização removida", "written": "gravado",
    "restarted — it came up": "reiniciado — subiu",
    "saved, not applied: the container keeps running as it was until you apply": "salvo, não aplicado: o container segue como estava até você aplicar",
    "nothing waiting to be applied": "nada esperando para ser aplicado",
    "The service did not come up with these changes. Going back to the previous ones:": "O serviço não subiu com estas mudanças. Voltando às anteriores:",
    "saved changes discarded": "mudanças salvas descartadas",
    "not a registry address (for example ghcr.io)": "não é um endereço de registro (por exemplo ghcr.io)",
    "the user is required": "o usuário é obrigatório",
    "the password or token is required": "a senha ou o token é obrigatório",
    "logged in": "entrou",
    "a dump is made of PostgreSQL and MariaDB": "o dump é feito para PostgreSQL e MariaDB",
    "the dump failed": "o dump falhou",
    "dump kept": "dump guardado",
    "unknown dump": "dump desconhecido",
    "the restore failed": "a restauração falhou",
    "database restored from": "banco restaurado de",
    "stop the app first: these are still running": "pare o app antes: estes ainda estão rodando",
    "type the database name to confirm": "digite o nome do banco para confirmar",
    "not a database, or not installed": "não é um banco de dados, ou não está instalado",
    "the text is required": "o texto é obrigatório",
    "the text passes 64 KB or has null bytes": "o texto passa de 64 KB ou tem bytes nulos",
    "line": "linha",
    "use KEY=value, a comment starting with # or a blank line": "use CHAVE=valor, um comentário com # ou uma linha em branco",
    "the .env was written as text": "o .env foi gravado como texto",
    "The service did not come up with this customization. Going back to the previous one:":
        "O serviço não subiu com esta personalização. Voltando para a anterior:",
    "back as it was, and running": "voltou como estava, e está rodando",
    "back as it was, but it still does not start": "voltou como estava, mas ainda não sobe",
    "not a setting of this file, or not a single line":
        "não é uma opção deste arquivo, ou não é uma linha só",
    "set": "definido", "turned off": "desligado",
    "nothing to update": "nada para atualizar",
    "this deletes the data, secrets and .env: type the service name to confirm":
        "isto apaga os dados, os secrets e o .env: digite o nome do serviço para confirmar",
    "not a folder this form may use": "não é uma pasta que este formulário possa usar",
    "applying the customization of": "aplicando a personalização de",
    "this address takes a WebSocket": "este endereço espera um WebSocket",
    "a sandbox has no containers to enter": "um sandbox não tem containers para entrar",
    "too many consoles open": "consoles demais abertos",
    "too many log streams open": "muitos logs ao vivo abertos",
    "network created": "rede criada",
    "a variable of the .env that does not exist, or a value that is not valid": "uma variável do .env que não existe, ou um valor que não vale",
    "written in the .env": "gravado no .env",
    "no .env to write": "sem .env para gravar",
    "not a time zone this host knows": "não é um fuso que este host conheça",
    "pick a time zone to apply": "escolha um fuso para aplicar",
    "unknown container": "container desconhecido",
    "this container belongs to an app: use the app's controls": "este container é de um app: use os controles do app",
    "stop it first": "pare-o primeiro",
    "type the container name to confirm": "digite o nome do container para confirmar",
    "this service keeps no data to back up": "este serviço não guarda dados para copiar",
    "not a valid value for the type": "não é um valor válido para o tipo",
    "an upgrade edits the repository, which a sandbox does not have":
        "atualizar a versão edita o repositório, que um sandbox não tem",
    "a restore overwrites the data: type the service name to confirm":
        "restaurar sobrescreve os dados: digite o nome do serviço para confirmar",
    "no GitHub releases for this image": "sem releases no GitHub para esta imagem",
    "no GitHub repository known for this image": "nenhum repositório do GitHub conhecido para esta imagem",
    "GitHub did not answer (rate limit?)": "o GitHub não respondeu (limite de requisições?)",
    "no spaces: Volume= would cut the path there": "sem espaços: o Volume= cortaria o caminho ali",
    "the service refused this value:": "o serviço recusou este valor:",
    "secret stored": "secret gravado",
    "sandbox, not executed": "sandbox, não executado",
    "the web store over qh (install, update, remove, logs)":
        "a loja web sobre o qh (instalar, atualizar, remover, logs)",
    "address and port to listen on, comma-separated for several":
        "endereço e porta para escutar, separados por vírgula para vários",
    "use another home (to test without touching the real one)":
        "usar outro home (para testar sem tocar no real)",
    "test the store against a sandbox": "testar a loja contra um sandbox",
    "the user name is 3 to 32 letters, digits, dots, dashes or underscores":
        "o nome de usuário tem de 3 a 32 letras, números, pontos, traços ou sublinhados",
    "the password needs at least 8 characters": "a senha precisa de pelo menos 8 caracteres",
    "sign in with an account to change its password": "entre com uma conta para trocar a senha dela",
    "the current password is wrong": "a senha atual está errada",
    "only a session opened with the token can make or reset accounts":
        "só uma sessão aberta com o token pode criar ou redefinir contas",
    "invalid request": "pedido inválido",
    "no account yet: open the address and make one":
        "ainda não há conta: abra o endereço e crie uma",
    "your own two-factor is turned off with the password and a code":
        "a sua própria verificação em duas etapas se desliga com a senha e um código",
    "make an account, or reset its password (asks for it), and exit":
        "criar uma conta, ou redefinir a senha dela (pergunta a senha), e sair",
    "password": "senha", "again": "de novo", "the passwords differ": "as senhas não são iguais",
    "account saved": "conta salva",
    "no such account": "essa conta não existe", "two-factor is already on": "a verificação em duas etapas já está ligada",
    "two-factor is not on": "a verificação em duas etapas não está ligada",
    "start again: there is no code being set up": "comece de novo: não há código sendo configurado",
    "the code is wrong": "o código está errado", "too many attempts: wait 5 minutes": "tentativas demais: espere 5 minutos",
    "the password or the code is wrong": "a senha ou o código está errado",
    "remove the two-factor of an account (the phone was lost) and exit": "tirar a verificação em duas etapas de uma conta (o celular foi perdido) e sair",
    "that kit has no credential": "esse kit não tem credencial", "unknown MCP server": "servidor MCP desconhecido", "the token is one word": "o token é uma palavra só", "that sandbox was not made with a clone": "esse sandbox não foi feito com uma cópia",
    "a clone and a handed folder exclude each other": "uma cópia e uma pasta entregue se excluem",
    "unknown sandbox": "sandbox desconhecido", "unknown kit": "kit desconhecido", "that sandbox already exists": "esse sandbox já existe",
    "cpus and memory are whole numbers": "CPUs e memória são números inteiros", "unknown credential": "credencial desconhecida", "the hosts are a list": "os hosts são uma lista",
    "type the name of the sandbox to delete its data": "digite o nome do sandbox para apagar os dados dele",
    "that does not look like a key or a token (one word, at least 16 characters)": "isso não parece uma chave nem um token (uma palavra, de 16 caracteres ou mais)",
}
loc = qhui.translator(PT)

STATIC = ROOT / "store"
ARQUIVOS = {"/": "index.html", "/login": "login.html",
            "/app.js": "app.js", "/style.css": "style.css", "/fonts/jakarta.woff2": "fonts/jakarta.woff2"}
# The page's words, one file per language: the page gets the one in use (see `page_language`).
LANGS = ("en", "pt")
ARQUIVOS.update({f"/lang-{c}.js": f"lang-{c}.js" for c in LANGS})
# The pages and dialogs used less often are in app-<name>.js, fetched the first time they are needed (see `carrega` in app.js).
ARQUIVOS.update({f"/{f.name}": f.name for f in sorted(STATIC.glob("app-*.js"))})
IMAGENS = {".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg",
           ".jpeg": "image/jpeg", ".gif": "image/gif"}
ASSET = re.compile(r"^/assets/([a-z0-9][a-z0-9._-]*)/(icon(?:-dark)?\.(?:svg|png|webp|jpg)|screenshots/[A-Za-z0-9._-]+)$")
TIPOS = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".css": "text/css; charset=utf-8", ".woff2": "font/woff2"}
# Nothing inline, nothing from elsewhere: the logos and screenshots are served by this very server
# (/assets/...), and every string the page
# shows goes in through textContent, and this is the second fence behind that.
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; "
       "connect-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
ACOES = ("install", "update", "remove", "backup", "restore", "upgrade", "access", "trial-keep")
COOKIE = "qh_store"
NOME = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
BACKUP = re.compile(r"-\d{8}-\d{6}\.tar\.gz")     # what --backup names its archive after the app
VERBOS = {"start", "stop", "restart", "force-stop", "force-restart"}

PREFIX = None              # --prefix: the sandbox every qh call is pointed at


def drafts_dir():
    """The folder of the drafts of new instances (outside the repository)."""
    return I.drafts_root(Path(PREFIX) if PREFIX else Path.home())


def app_dir(nome):
    """apps/<name>, or the draft of that name (a new instance being customized), under the sandbox this store points at."""
    return I.app_dir(nome, Path(PREFIX) if PREFIX else None)


def app_glob(padrao):
    """`I.APPS.glob`, plus the drafts' folder when the pattern names one file (a unit); a wildcard file name scans the real apps only."""
    yield from I.APPS.glob(padrao)
    if "*" not in padrao.rsplit("/", 1)[-1] and drafts_dir().is_dir():
        yield from drafts_dir().glob(padrao)
JOBS, JOB_LOCK = {}, threading.Lock()
# What is installed against what upstream released. Network-bound, and
# upstream does not move by the hour: kept on disk for a day, so a restart does
# not ask again either. A job re-asks for its own service only — what it
# changed is that service's installed side, never anyone's upstream.
UPDATES, UPDATES_LOCK, UPDATES_TTL = {"at": None, "rows": None}, threading.Lock(), 24 * 3600
# The jobs that change what is installed, and with it the comparison.
MUDA_VERSAO = {"install", "update", "upgrade", "update-all", "remove"}


# -- the host, through qh --------------------------------------------------------

def qh(*args):
    """argv for install.py, carrying --prefix when there is one."""
    cmd = [sys.executable, str(ROOT / "install.py"), *args]
    # An update from the panel takes the data backup first (the rollback puts the version back, not the database).
    if not PREFIX and "--update" in args and "--apply" in args:
        cmd.append("--backup-first")
    return cmd + (["--prefix", PREFIX] if PREFIX else [])


def qh_env(lang):
    """The environment for qh; `lang` None keeps the host's own language.

    NO_COLOR: the output lands in a <pre>, where escape codes are noise.
    """
    # PYTHONUNBUFFERED: qh writes to a pipe here, and a pipe is block-buffered: the progress would arrive in one piece at the end.
    env = {**os.environ, "NO_COLOR": "1", "PYTHONUNBUFFERED": "1"}
    if lang:
        env["QH_LANG"] = "pt_BR" if lang == "pt" else "en"
    return env


# A short-lived cache of the answers that cost a process or a few `podman` calls (the catalog takes over a second), dropped
# whenever the panel changes something (any POST, and the end of any job): the page asks again right after an action and must
# get the new state. A change made from a terminal shows after the validity runs out.
CACHE, CACHE_LOCK, CACHE_GEN = {}, threading.Lock(), [0]


def cached(chave, validade, fn):
    with CACHE_LOCK:
        gen = CACHE_GEN[0]
        v = CACHE.get(chave)
        if v and v[0] == gen and time.time() - v[1] < validade:
            return v[2]
    valor = fn()                      # outside the lock: two asks at once may both compute, which only costs time
    with CACHE_LOCK:
        if CACHE_GEN[0] == gen:       # something changed while it ran: this answer is already old
            CACHE[chave] = (gen, time.time(), valor)
    return valor


def invalidate_caches():
    with CACHE_LOCK:
        CACHE_GEN[0] += 1
        CACHE.clear()


# One photograph of Podman for all the pages (STORE-PLAN 19.1): `images`, `ps -a`, `volume ls` are asked by several answers
# at once (the storage page asks four), each its own process of ~50 ms. Within a few seconds they share the reading; it is
# dropped with the rest of the cache whenever the panel changes something. A copy goes out, so nobody edits the shared one.
SNAPSHOT_TTL = 4
_podman_json_real = resources.podman_json


SNAPSHOT_LOCKS = {}


def _podman_json_snapshot(*args):
    import copy
    with CACHE_LOCK:
        trava = SNAPSHOT_LOCKS.setdefault(args, threading.Lock())
    with trava:               # two asks at the same moment (the storage page makes four) wait for one process, not two
        return copy.deepcopy(cached(("podman",) + args, SNAPSHOT_TTL, lambda: _podman_json_real(*args)))


resources.podman_json = _podman_json_snapshot


# What Podman does outside the panel (a unit that restarts, an app that turns unhealthy, a `qh` in a terminal) reaches the open pages
# through `/events` on its socket: one thread listens, and the streams publish a new `containers` number once things settle.
EVENTS = {"v": int(time.time()), "first": None, "last": 0.0, "thread": None}
EVENTS_LOCK = threading.Lock()
EVENTS_QUIET, EVENTS_MAX = 1.0, 5.0      # wait for this long without news (systemd settles after Podman), but never longer than the second
EVENT_ACTIONS = {"container": {"create", "start", "died", "stop", "remove", "pause", "unpause", "rename"},
                 "image": {"pull", "remove", "tag", "untag"}, "volume": {"create", "remove"}, "network": {"create", "remove"}}


def event_matters(evento, saude):
    """Whether an event changes something on a page. Every health check sends a `health_status`: only a different answer counts,
    and `saude` ({container id: last answer}) is what remembers it."""
    tipo, acao, cid = evento.get("Type"), evento.get("Action"), evento.get("id")
    if tipo == "container":
        if acao == "health_status":
            antes, saude[cid] = saude.get(cid), evento.get("HealthStatus")
            return antes is not None and antes != saude[cid]
        if acao == "start":
            saude[cid] = "starting"
        elif acao == "remove":
            saude.pop(cid, None)
    return acao in EVENT_ACTIONS.get(tipo, ())


def events_mark():
    with EVENTS_LOCK:
        EVENTS["last"] = time.monotonic()
        if EVENTS["first"] is None:
            EVENTS["first"] = EVENTS["last"]


def events_version():
    """The number the pages compare. A change that has settled raises it and drops what the panel had cached."""
    with EVENTS_LOCK:
        agora = time.monotonic()
        pronto = EVENTS["first"] is not None and (agora - EVENTS["last"] >= EVENTS_QUIET or agora - EVENTS["first"] >= EVENTS_MAX)
        if pronto:
            EVENTS["first"] = None
            EVENTS["v"] += 1
    if pronto:
        invalidate_caches()
    with EVENTS_LOCK:
        return EVENTS["v"]


def events_listen(sock, saude):
    """One connection to `/events`, until Podman closes it."""
    c = resources.api_connection(sock, None)
    try:
        c.request("GET", f"/{resources.API_VERSION}/libpod/events?stream=true")
        r = c.getresponse()
        while r.status == 200:
            linha = r.readline()
            if not linha:
                return
            try:
                if event_matters(json.loads(linha), saude):
                    events_mark()
            except (ValueError, AttributeError):
                continue
    finally:
        c.close()


def events_watch():
    """Starts the listener once, at the first page that asks. No socket (or a sandbox): the pages keep refreshing as before."""
    sock = None if PREFIX else resources.api_socket()
    if not sock:
        return

    def laco():
        import http.client
        saude = {}
        while True:
            try:
                events_listen(sock, saude)
            except (OSError, http.client.HTTPException):
                pass
            time.sleep(5)
            events_mark()                 # whatever happened while it was not listening
    with EVENTS_LOCK:
        if EVENTS["thread"] is None:
            EVENTS["thread"] = threading.Thread(target=laco, daemon=True)
            EVENTS["thread"].start()


COMPRESSIVEL = ("application/json", "text/html", "text/css", "text/javascript", "application/javascript", "image/svg+xml")
GZIP_CACHE = {}          # name -> ((size, mtime), etag, gzip): the static files are compressed once, not at every ask


def gzip_bytes(corpo, nivel=6):
    import gzip as _gz
    return _gz.compress(corpo, nivel, mtime=0)


def etag_of(corpo):
    return '"' + hashlib.sha1(corpo).hexdigest()[:20] + '"'


def tailnet_health(force=False):
    """`qh --tailnet-health --json`, kept 5 minutes (netcheck and a TLS handshake per app take seconds)."""
    def correr():
        r = subprocess.run(qh("--tailnet-health", "--json"), capture_output=True, text=True, cwd=ROOT, timeout=90)
        return json.loads(r.stdout)          # a failed run is an error, and is never kept
    return cached(("tailnet-health",), 0 if force else 300, correr)


def catalog(lang="en"):
    def correr():
        r = subprocess.run(qh("--catalog"), capture_output=True, text=True, env=qh_env(lang), cwd=ROOT, timeout=120)
        json.loads(r.stdout)          # an answer that is not JSON is an error, and is never kept
        return r.stdout
    return mark_pending(apply_look(json.loads(cached(("catalog", lang), 15, correr))))


# -- how an app looks: its name, icon, icon colour and the address "Open" goes to ------------------------------------
# Kept beside the panel's own settings (store-apps.json, icons/), so a reinstall or a repository update never loses it.
ICON_MAX = 1024 * 1024
ICON_TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".gif": "image/gif", ".svg": "image/svg+xml"}
HEX_COLOR = re.compile(r"^#[0-9a-fA-F]{6}$")
HOST_NAME = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9.-]{0,251}[A-Za-z0-9])?$")
URL_PATH = re.compile(r"^/[A-Za-z0-9._~!$&'()*+,;=:@%/-]{0,199}$")
SVG_BAD = re.compile(r"(?is)<\s*(script|foreignobject|iframe|embed|object)|\son[a-z]+\s*=|javascript:|<!entity")


def look_file():
    return ui_dir() / "store-apps.json"


def look_load():
    try:
        d = json.loads(look_file().read_text())
    except (OSError, ValueError):
        return {}
    return d if isinstance(d, dict) else {}


def look_icon(app):
    return next((ui_dir() / "icons" / f"{app}{e}" for e in ICON_TYPES if (ui_dir() / "icons" / f"{app}{e}").is_file()), None)


def icon_kind(dados):
    """The extension of an icon by its bytes (never by what the sender claims), or None. An SVG must carry no script."""
    if dados.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if dados.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if dados[:4] == b"RIFF" and dados[8:12] == b"WEBP":
        return ".webp"
    if dados[:6] in (b"GIF87a", b"GIF89a"):
        return ".gif"
    try:
        txt = dados.decode("utf-8")
    except UnicodeDecodeError:
        return None
    if "<svg" in txt[:4096].lower() and not SVG_BAD.search(txt):
        return ".svg"
    return None


def web_parts(w, rede):
    """(the parts of one address — scheme, host, port, path — that were set, errors). `rede` is only for the messages."""
    if not isinstance(w, dict):
        return {}, [f"webui {rede}: protocol, address, port and path"]
    esquema, host, porta, caminho = (str(w.get(k) or "").strip() for k in ("scheme", "host", "port", "path"))
    novo, erros = {}, []
    if esquema and esquema not in ("http", "https"):
        erros.append(f"webui {rede}: scheme is http or https")
    elif esquema:
        novo["scheme"] = esquema
    if host and not HOST_NAME.match(host):
        erros.append(f"webui {rede}: the host is a name or an address, without a path")
    elif host:
        novo["host"] = host
    if porta and not (porta.isdigit() and 1 <= int(porta) <= 65535):
        erros.append(f"webui {rede}: the port is a number from 1 to 65535")
    elif porta:
        novo["port"] = int(porta)
    if caminho and not URL_PATH.match(caminho):
        erros.append(f"webui {rede}: the path starts with / and has no spaces")
    elif caminho and caminho != "/":
        novo["path"] = caminho
    return novo, erros


def look_clean(d):
    """(what is kept of a look, errors). An empty value means "back to the default" and is dropped."""
    ok, erros = {}, []
    titulo = d.get("title")
    if titulo is not None:
        titulo = str(titulo).strip()
        if len(titulo) > 60 or "\n" in titulo:
            erros.append("title: up to 60 characters, one line")
        elif titulo:
            ok["title"] = titulo
    cor = d.get("icon_bg")
    if cor is not None:
        if cor and not HEX_COLOR.match(str(cor)):
            erros.append("icon_bg: a colour like #1a73e8")
        elif cor:
            ok["icon_bg"] = str(cor).lower()
    cor2 = d.get("icon_bg2")
    if cor2:
        if not HEX_COLOR.match(str(cor2)):
            erros.append("icon_bg2: a colour like #1a73e8")
        elif "icon_bg" not in ok:
            erros.append("icon_bg2: the second colour of a gradient needs the first one")
        else:
            ok["icon_bg2"] = str(cor2).lower()
    tema = d.get("icon_theme")
    if tema:
        if tema not in ("light", "dark"):
            erros.append("icon_theme: light or dark (empty follows the panel's theme)")
        else:
            ok["icon_theme"] = tema
    w = d.get("webui")
    if w:
        if not isinstance(w, dict) or not set(w) <= {"tailnet", "local"}:
            erros.append("webui: one address for the tailnet and one for the local network")
        else:
            novo = {}
            for rede in ("tailnet", "local"):
                partes, e = web_parts(w.get(rede) or {}, rede)
                erros += e
                if partes:
                    novo[rede] = partes
            if novo:
                ok["webui"] = novo
    return ok, erros


def look_save(app, d):
    """Writes the look of `app` (title, icon_bg, webui); the icon has its own calls. Returns the errors."""
    ok, erros = look_clean(d)
    if erros:
        return erros
    todos = look_load()
    atual = {k: v for k, v in todos.get(app, {}).items() if k not in ("title", "icon_bg", "icon_bg2", "icon_theme", "webui")}       # the icon's own keys stay
    atual.update(ok)
    if atual:
        todos[app] = atual
    else:
        todos.pop(app, None)
    ui_dir().mkdir(parents=True, exist_ok=True)
    look_file().write_text(json.dumps(todos, indent=2) + "\n")
    return []


def look_set_src(app, src):
    """Remembers where the icon of `app` came from (the address or path the person wrote), so the field can show it again."""
    todos = look_load()
    atual = dict(todos.get(app, {}))
    if src:
        atual["icon_src"] = src
    else:
        atual.pop("icon_src", None)
    if atual:
        todos[app] = atual
    else:
        todos.pop(app, None)
    ui_dir().mkdir(parents=True, exist_ok=True)
    look_file().write_text(json.dumps(todos, indent=2) + "\n")


def read_local_icon(caminho):
    """(bytes, error) of an icon taken from a file on this server: an absolute path (or ~/…) inside the home folder, no larger than 1 MB."""
    casa = Path(PREFIX or Path.home()).resolve()
    try:
        p = Path(caminho).expanduser() if not PREFIX else Path(str(caminho).replace("~", str(casa), 1))
        real = p.resolve(strict=True)
    except (OSError, RuntimeError):
        return None, "that file does not exist"
    if not p.is_absolute() or (real != casa and casa not in real.parents):
        return None, "the file has to be inside your home folder"
    if not real.is_file() or real.stat().st_size > ICON_MAX:
        return None, "not a file, or over 1 MB"
    return real.read_bytes(), None


def look_set_icon(app, dados):
    """Saves the icon of `app` (an empty body removes it). Returns an error, or None."""
    for e in ICON_TYPES:
        (ui_dir() / "icons" / f"{app}{e}").unlink(missing_ok=True)
    if not dados:
        look_set_src(app, "")
        return None
    tipo = icon_kind(dados)
    if not tipo:
        return "not a PNG, JPEG, WebP, GIF or SVG image (an SVG with a script is refused)"
    (ui_dir() / "icons").mkdir(parents=True, exist_ok=True)
    (ui_dir() / "icons" / f"{app}{tipo}").write_bytes(dados)
    return None


def fetch_icon(url):
    """(bytes, error) of an icon taken from the internet: https only, never an address inside this network, at most 1 MB."""
    import ipaddress
    u = urllib.parse.urlparse(url)
    if u.scheme != "https" or not u.hostname:
        return None, "the icon address must start with https://"
    try:
        for fam, _t, _p, _c, ender in socket.getaddrinfo(u.hostname, u.port or 443, proto=socket.IPPROTO_TCP):
            ip = ipaddress.ip_address(ender[0])
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
                return None, "that address points inside this network"
    except OSError:
        return None, "that address does not resolve"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "qh-store"})
        with urllib.request.urlopen(req, timeout=10) as f:
            dados = f.read(ICON_MAX + 1)
    except (OSError, ValueError) as e:
        return None, f"could not fetch it: {e}"
    return (dados, None) if len(dados) <= ICON_MAX else (None, "the icon is over 1 MB")


# An app that takes the person's own ISO: the choice value that means it, the variant it installs as (so the instance's volume), and the file
# the project looks for in its `storage` folder. The panel sends the file straight to where the install will look for it.
ISO_APPS = {"windows": ("custom", "windows-custom", "custom.iso"), "qemu": ("custom", "qemu-custom", "custom.iso")}


def apply_look(cat):
    """The catalog with each app's own name, icon, icon colour and web address laid over what the manifest says."""
    looks = look_load()
    for a in cat.get("apps", []):
        if a.get("id") in ISO_APPS:
            a["own_iso"] = ISO_APPS[a["id"]][0]
        lk = looks.get(a.get("id"))
        arq = look_icon(a.get("id", ""))
        a["name_default"], a["icon_default"] = a.get("name"), a.get("icon")
        if arq:
            a["icon"] = f"/ui/icon/{a['id']}?v={int(arq.stat().st_mtime)}"
        if lk:
            if lk.get("title"):
                a["name"] = lk["title"]
            if lk.get("icon_bg"):
                a["icon_cfg"] = {**(a.get("icon_cfg") or {}), "bg": lk["icon_bg"], "tone": "light", **({"bg2": lk["icon_bg2"]} if lk.get("icon_bg2") else {})}
        a["look"] = {**(lk or {}), "own_icon": bool(arq)}
    return cat


def updates_file():
    return Path(PREFIX or Path.home()) / ".cache/quadlet-homelab/store-updates.json"


def ask_updates(*apps):
    """`qh-updates --host --json [APP...]`: rows, or None when it could not answer."""
    r = subprocess.run([sys.executable, str(ROOT / "updates.py"), *apps, "--host", "--json"],
                       capture_output=True, text=True, cwd=ROOT, env=qh_env("en"), timeout=300)
    if r.returncode != 0:
        return None
    return json.loads(r.stdout) if r.stdout.strip() else []


def save_updates():
    f = updates_file()
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"at": UPDATES["at"], "rows": UPDATES["rows"]}))


def updates(force=False):
    """The comparison, from memory, then disk, then the network: {checked, rows}.

    Under --prefix there is no host to compare and the sandbox must not reach
    the network, so it answers empty.
    """
    if PREFIX:
        return {"checked": None, "rows": []}
    with UPDATES_LOCK:
        if UPDATES["rows"] is None and updates_file().is_file():
            try:
                UPDATES.update(json.loads(updates_file().read_text()))
            except (ValueError, OSError):
                pass          # unreadable cache: asked again below
        velho = UPDATES["at"] is None or time.time() - UPDATES["at"] > UPDATES_TTL
        if force or velho or UPDATES["rows"] is None:
            linhas = ask_updates()
            if linhas is not None:
                UPDATES.update(at=time.time(), rows=linhas)
                save_updates()
        return {"checked": UPDATES["at"], "rows": UPDATES["rows"] or []}


def refresh_updates(app):
    """Re-asks one service after a job changed what it runs, keeping every other row.

    A few lookups instead of all of them, and the time of the last full check
    stays what it was: the other rows are no newer than before.
    """
    if PREFIX or UPDATES["rows"] is None:
        return            # nothing cached yet: the next read asks for everything
    linhas = ask_updates(app)
    if linhas is None:
        return
    with UPDATES_LOCK:
        UPDATES["rows"] = [r for r in UPDATES["rows"] if r["app"] != app] + linhas
        save_updates()


NOTES, NOTES_TTL = {}, 3600     # repo -> (when, releases): the API quota is 60 an hour


def notes(unit):
    """The release notes between the installed tag of `unit` and upstream's.

    Only what GitHub publishes as releases: an image followed by registry tag
    or by another project's compose has none to read here, and says so.
    """
    host = Path(PREFIX or Path.home()) / ".config/containers/systemd"
    item = next((i for i in U.services(host) if i[1] == unit), None)
    vazio = {"repo": None, "url": None, "releases": []}
    if item is None:
        return {**vazio, "reason": loc("not installed")}
    _, _, imagem, override, _ = item
    if override and override.startswith(("registry", "compose:")):
        return {**vazio, "reason": loc("no GitHub releases for this image")}
    repo = U.github_repo(imagem, override)
    if not repo:
        return {**vazio, "reason": loc("no GitHub repository known for this image")}
    url = f"https://github.com/{repo}/releases"
    aqui = imagem.split("@")[0].rpartition(":")[2]
    linha = next((r for r in (UPDATES["rows"] or []) if r["unit"] == unit), None)
    teto = linha["there"] if linha and linha["bucket"] == "BEHIND" else None
    guardado = NOTES.get(repo)
    if not guardado or time.time() - guardado[0] > NOTES_TTL:
        lidas = U.fetch_releases(repo)
        if lidas is None:
            return {"repo": repo, "url": url, "releases": [],
                    "reason": loc("GitHub did not answer (rate limit?)")}
        NOTES[repo] = guardado = (time.time(), lidas)
    return {"repo": repo, "url": url, "releases": U.releases_between(guardado[1], aqui, teto)[:20]}


def whats_new(app):
    """The latest published release of the project behind `app`: {tag, name, date, body, url}, or {} when there is none to show.

    The repository is the one the manifest names as `source` (so it works before the install, and for an app with no unit in the registry);
    what GitHub says is shared with the release notes of an update (`NOTES`, an hour). A project that is not on GitHub, a prerelease and
    a failed request all answer {}: the panel then shows nothing."""
    m = manifest.load(app_dir(app)) if service_dir(app) else {}
    achou = re.match(r"^https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?/?$", str((m or {}).get("source") or ""))
    if not achou:
        return {}
    repo = achou.group(1)
    guardado = NOTES.get(repo)
    if not guardado or time.time() - guardado[0] > NOTES_TTL:
        lidas = U.fetch_releases(repo, 15)
        if lidas is None:
            return {}
        NOTES[repo] = guardado = (time.time(), lidas)
    r = next((x for x in guardado[1] if isinstance(x, dict) and not x.get("draft") and not x.get("prerelease")), None)
    if not r:
        return {}
    corpo = str(r.get("body") or "").strip()
    return {"tag": r.get("tag_name") or "", "name": r.get("name") or "", "date": str(r.get("published_at") or "")[:10],
            "body": corpo[:6000], "url": r.get("html_url") or f"https://github.com/{repo}/releases"}


# -- what's new, for the whole store ---------------------------------------------------------------------------------
# The newest release of each app that has a GitHub repository, read from the repository's own Atom feed (`releases.atom`): a page of the
# website, so it does not spend the API quota the release notes of an update do. Filled in the background (a hundred feeds take a while),
# kept on disk for NEWS_TTL, and shown as it was while the next round runs.
NEWS = {"items": [], "when": 0, "busy": False, "done": 0, "total": 0}
NEWS_TTL, NEWS_LOCK = 6 * 3600, threading.Lock()
NEWS_PRE = re.compile(r"(?i)(?<![a-z])(?:alpha|beta|rc|pre|preview|nightly|snapshot|canary|dev)(?![a-z])")


def news_file():
    return Path(PREFIX or Path.home()) / ".cache/quadlet-homelab/store-news.json"


def html_to_md(corpo, limite=2500):
    """The HTML of a release in an Atom feed as the plain Markdown the panel draws: headings, lists, bold and code kept, the rest dropped."""
    t = re.sub(r"(?is)<(script|style|svg|picture|img)\b.*?(?:</\1>|/?>)", "", corpo or "")
    t = re.sub(r"(?i)<h[1-6][^>]*>", "\n## ", t)
    t = re.sub(r"(?i)</h[1-6]>", "\n", t)
    t = re.sub(r"(?i)<li[^>]*>", "\n- ", t)
    t = re.sub(r"(?i)</?(?:p|div|ul|ol|br|tr|blockquote|pre|hr)[^>]*>", "\n", t)
    t = re.sub(r"(?i)</?(?:strong|b)>", "**", t)
    t = re.sub(r"(?i)</?code>", "`", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = html.unescape(t)
    t = re.sub(r"[ \t]+\n", "\n", t)
    t = re.sub(r"\n{3,}", "\n\n", t).strip()
    return t[:limite].rsplit("\n", 1)[0] + "\n…" if len(t) > limite else t


def news_feed(repo):
    """The newest stable release of `repo` from its Atom feed: {tag, name, date, body, url}, or None."""
    import xml.etree.ElementTree as ET
    req = urllib.request.Request(f"https://github.com/{repo}/releases.atom", headers={"User-Agent": "qh-store"})
    try:
        with urllib.request.urlopen(req, timeout=20) as f:
            dados = f.read(3_000_000)
        raiz = ET.fromstring(dados)
    except (OSError, ET.ParseError, ValueError):
        return None
    ns = {"a": "http://www.w3.org/2005/Atom"}
    for e in raiz.findall("a:entry", ns):
        link = (e.find("a:link", ns).get("href") if e.find("a:link", ns) is not None else "") or ""
        tag = link.rsplit("/", 1)[-1]
        if not tag or not re.search(r"\d", tag) or NEWS_PRE.search(tag):
            continue                 # a moving tag ("stable", "latest") is no release, and neither is a prerelease
        nome = (e.find("a:title", ns).text or "").strip() if e.find("a:title", ns) is not None else ""
        corpo = e.find("a:content", ns)
        return {"tag": urllib.parse.unquote(tag), "name": nome, "date": (e.find("a:updated", ns).text or "")[:10] if e.find("a:updated", ns) is not None else "",
                "body": html_to_md(corpo.text if corpo is not None else ""), "url": link}
    return None


def news_repos():
    """{app: owner/repo} for the apps of the catalog that name a GitHub repository (an instance is its base app's business)."""
    saida = {}
    for a in catalog("en").get("apps", []):
        if a.get("instance_of"):
            continue
        m = re.match(r"^https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?/?$", str(a.get("source") or ""))
        if m:
            saida[a["id"]] = m.group(1)
    return saida


def news_round():
    """One round over every repository: the answers replace the list, a failed one keeps what was known of that app."""
    anteriores = {i["app"]: i for i in NEWS["items"]}
    repos = news_repos()
    with NEWS_LOCK:
        NEWS.update(busy=True, done=0, total=len(repos))
    novos = {}

    def um(par):
        app, repo = par
        r = news_feed(repo)
        with NEWS_LOCK:
            NEWS["done"] += 1
        return app, (r and {**r, "app": app, "repo": repo})

    try:
        with ThreadPoolExecutor(max_workers=4) as ex:
            for app, r in ex.map(um, repos.items()):
                if r:
                    novos[app] = r
                elif app in anteriores:
                    novos[app] = anteriores[app]
        itens = sorted(novos.values(), key=lambda i: (i["date"], i["app"]), reverse=True)
        with NEWS_LOCK:
            NEWS.update(items=itens, when=time.time())
        try:
            arq = news_file()
            arq.parent.mkdir(parents=True, exist_ok=True)
            arq.write_text(json.dumps({"when": NEWS["when"], "items": itens}))
        except OSError:
            pass
    finally:
        with NEWS_LOCK:
            NEWS["busy"] = False


def news(forcar=False):
    """What the news page shows: {items, updating, checked, done, total}. Starts a round in the background when the list is older than NEWS_TTL."""
    with NEWS_LOCK:
        vazio = not NEWS["items"] and not NEWS["when"]
    if vazio:
        try:
            d = json.loads(news_file().read_text())
            with NEWS_LOCK:
                NEWS.update(items=d.get("items") or [], when=float(d.get("when") or 0))
        except (OSError, ValueError):
            pass
    with NEWS_LOCK:
        velho = forcar or time.time() - NEWS["when"] > NEWS_TTL
        iniciar = velho and not NEWS["busy"] and not PREFIX
        if iniciar:
            NEWS["busy"] = True
        estado = {"items": list(NEWS["items"]), "updating": NEWS["busy"], "checked": int(NEWS["when"]), "done": NEWS["done"], "total": NEWS["total"]}
    if iniciar:
        threading.Thread(target=news_round, daemon=True).start()
    return estado


def login(app):
    """The credential `[login]` names, as `qh` prints it after an install."""
    s = I.Service(app, PREFIX)
    par = s.login()
    # Under --prefix there is no podman secret to read: the sandbox never
    # created one, and the real one with the same name is not the sandbox's.
    if not par or PREFIX or not I.secret_exists(par[1]):
        return {"available": False}
    user, secret = par
    senha = I.read_secret(secret)
    if user is None:
        user, _, senha = senha.partition(":")     # one secret holding user:password
    return {"available": True, "user": user, "password": senha}


def db_url(kind, user, senha, host, port, database):
    """The connection URL of a database, with the user and the password percent-encoded."""
    q = lambda x: urllib.parse.quote(x, safe="")
    esquema = {"postgres": "postgresql", "mariadb": "mysql", "mysql": "mysql", "redis": "redis", "valkey": "redis", "mongo": "mongodb"}[kind]
    if kind in ("redis", "valkey"):
        auth = f":{q(senha)}@" if senha else ""
    else:
        auth = (q(user) + (f":{q(senha)}" if senha else "") + "@") if user else ""
    return f"{esquema}://{auth}{host}:{port}" + (f"/{q(database)}" if database and kind not in ("redis", "valkey") else "")


def db_credentials(unit):
    """{kind, user, password, database, host, port, url} of an installed database unit (app.json units.<unit>.db), the password read from its
    podman secret; None when the unit is not a database or is not installed. Under --prefix there is no secret to read."""
    pasta = unit_pasta(unit)
    if not pasta or installed_unit(unit) is None:
        return None
    s = I.Service(pasta, PREFIX)
    caminho = next((u for u in s.folder_units if u.stem == unit), None) or next(app_glob(f"{pasta}/{unit}.container"), None)
    info = I.db_info(s, caminho) if caminho else None
    if not info:
        return None
    senha = ""
    segredo = ((s.manifest.get("units") or {}).get(unit) or {}).get("db", {}).get("password")
    if segredo and not PREFIX and I.secret_exists(segredo):
        senha = I.read_secret(segredo)
    return {**info, "password": senha, "url": db_url(info["kind"], info["user"], senha, info["host"], info["port"], info["database"])}


# -- the logical backup of a database: a dump taken while it runs -------------------------------------------
# `pg_dump` and `mariadb-dump` read a consistent snapshot of a running database, so this one needs no stop (the volume copy does). The
# dump is a plain SQL file, gzipped, in `<backups>/dumps/<unit>-<date>.sql.gz`; it also loads into another major version.

DUMP_KINDS = ("postgres", "mariadb", "mysql")
DUMP_NAME = re.compile(r"^(?P<unit>[a-z0-9][a-z0-9-]*)-\d{8}-\d{6}\.sql\.gz$")


def dump_dir():
    return backup_dir() / "dumps"


def dump_file(unit, nome):
    """The dump `nome` of `unit` in the dumps folder, or None: a bare name in the shape the dump writes, of this unit only."""
    m = DUMP_NAME.fullmatch(nome or "")
    if not m or m["unit"] != unit:
        return None
    f = dump_dir() / nome
    return f if f.is_file() else None


def dumps(unit):
    d = dump_dir()
    if not d.is_dir():
        return []
    saida = []
    for f in d.iterdir():
        if dump_file(unit, f.name):
            st = f.stat()
            saida.append({"file": f.name, "size": st.st_size, "date": int(st.st_mtime)})
    return sorted(saida, key=lambda x: x["file"], reverse=True)


def db_target(unit):
    """(kind, user, database, container name, password, env) of an installed database unit a dump can be taken of, or raises ValueError."""
    cred = db_credentials(unit)
    if cred is None:
        raise ValueError(loc("not a database, or not installed"))
    if cred["kind"] not in DUMP_KINDS:
        raise ValueError(loc("a dump is made of PostgreSQL and MariaDB"))
    nome = I.container_name(installed_unit(unit))
    env = {**os.environ, "MYSQL_PWD": cred["password"]} if cred["kind"] != "postgres" else dict(os.environ)
    return cred["kind"], cred["user"], cred["database"], nome, cred["password"], env


def dump_database(unit):
    """Takes a dump of the database and keeps it. Runs inside a job."""
    kind, user, banco, nome, senha, env = db_target(unit)
    if PREFIX and "QH_PODMAN" not in os.environ:
        print(f"  ({loc('sandbox, not executed')})")
        return True
    comando = ([PODMAN, "exec", nome, "pg_dump", "-U", user, "--no-owner", "--clean", "--if-exists", banco] if kind == "postgres"
               else [PODMAN, "exec", "-e", "MYSQL_PWD", nome, "mariadb-dump", "-u", user, "--single-transaction", "--routines", banco])
    dump_dir().mkdir(parents=True, exist_ok=True)
    final = dump_dir() / f"{unit}-{time.strftime('%Y%m%d-%H%M%S')}.sql.gz"
    parcial = final.with_name(final.name + ".part")
    fd = os.open(parcial, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    import gzip
    erro = b""
    try:
        with os.fdopen(fd, "wb") as bruto, gzip.GzipFile(fileobj=bruto, mode="wb") as gz:
            proc = subprocess.Popen(comando, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
            for pedaco in iter(lambda: proc.stdout.read(65536), b""):
                gz.write(pedaco)
            erro = proc.stderr.read()
            rc = proc.wait()
    except OSError as e:
        parcial.unlink(missing_ok=True)
        print(f"  {type(e).__name__}")
        return False
    if rc != 0 or parcial.stat().st_size < 30:
        parcial.unlink(missing_ok=True)
        print("  " + loc("the dump failed") + ": " + redact(erro.decode("utf-8", "replace").strip().splitlines()[-1] if erro.strip() else f"rc={rc}").replace(senha or "\0", "***"))
        return False
    parcial.rename(final)
    print(f"  {loc('dump kept')}: {final.name} ({final.stat().st_size} bytes)")
    return True


def restore_database(unit, arquivo):
    """Loads a dump into the database, replacing what it has. The app's other containers have to be stopped first. Runs inside a job."""
    kind, user, banco, nome, senha, env = db_target(unit)
    f = dump_file(unit, arquivo)
    if f is None:
        print("  " + loc("unknown dump"))
        return False
    pasta = unit_pasta(unit)
    if not PREFIX:
        ativos = [u.stem for u in I.Service(pasta, PREFIX).units if u.suffix == ".container" and u.stem != unit
                  and subprocess.run(["systemctl", "--user", "is-active", "--quiet", f"{u.stem}.service"]).returncode == 0]
        if ativos:
            print("  " + loc("stop the app first: these are still running") + ": " + ", ".join(ativos))
            return False
    elif "QH_PODMAN" not in os.environ:
        print(f"  ({loc('sandbox, not executed')})")
        return True
    comando = ([PODMAN, "exec", "-i", nome, "psql", "-U", user, "-d", banco, "-v", "ON_ERROR_STOP=1", "-q"] if kind == "postgres"
               else [PODMAN, "exec", "-i", "-e", "MYSQL_PWD", nome, "mariadb", "-u", user, banco])
    import gzip
    proc = subprocess.Popen(comando, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    try:
        with gzip.open(f, "rb") as gz:
            for pedaco in iter(lambda: gz.read(65536), b""):
                proc.stdin.write(pedaco)
        proc.stdin.close()
    except (OSError, BrokenPipeError):
        pass
    saida, erro = proc.stdout.read(), proc.stderr.read()
    rc = proc.wait()
    if rc != 0:
        print("  " + loc("the restore failed") + ": " + redact(erro.decode("utf-8", "replace").strip().splitlines()[-1] if erro.strip() else f"rc={rc}").replace(senha or "\0", "***"))
        return False
    print(f"  {loc('database restored from')} {f.name}")
    return True


def backup_dir():
    return Path(PREFIX or Path.home()) / ".local/share/quadlet-homelab/backups"


def backup_file(app, nome):
    """The archive `nome` of `app` in the backup folder, or None.

    A bare name in the exact shape --backup writes, never a path: `../` and
    another service's archive both fail the pattern, so nothing outside the
    folder and nothing of another app is reachable through it. qh --restore
    checks the contents belong to the service on top of this.
    """
    if not (nome or "").startswith(f"{app}-") or not BACKUP.fullmatch(nome[len(app):]):
        return None
    f = backup_dir() / nome
    return f if f.is_file() else None


def backups(app):
    d = backup_dir()
    if not d.is_dir():
        return []
    saida = []
    for f in d.iterdir():
        if backup_file(app, f.name):
            st = f.stat()
            saida.append({"file": f.name, "size": st.st_size, "date": int(st.st_mtime)})
    return sorted(saida, key=lambda x: x["file"], reverse=True)


def all_backups():
    """Every archive in the backup folder, newest first: {app, file, size, date}. The app is read from the name and
    checked the way `backup_file` does, so a stray file in the folder is not listed."""
    d = backup_dir()
    if not d.is_dir():
        return []
    saida = []
    for f in d.iterdir():
        m = re.fullmatch(r"(.+?)(-\d{8}-\d{6}\.tar\.gz)", f.name)
        if m and backup_file(m.group(1), f.name):
            st = f.stat()
            saida.append({"app": m.group(1), "file": f.name, "size": st.st_size, "date": int(st.st_mtime)})
    return sorted(saida, key=lambda x: (x["date"], x["file"]), reverse=True)


def choice_args(app, pedidas):
    """The `--choice` arguments for the answers the install form gave, or None when one is not a question of the app or not on its list.
    `pedidas` is [{"unit": "windows" or "", "key": "VERSION", "value": "11"}]."""
    s = I.Service(app, PREFIX)
    validas = {(u, k): {v for v, _ in opts} for u, k, _, opts in s.choices()}
    saida = []
    for x in pedidas if isinstance(pedidas, list) else None or []:
        if not isinstance(x, dict) or not all(isinstance(x.get(c, ""), str) for c in ("unit", "key", "value")):
            return None
        unit, key, valor = x.get("unit") or None, x.get("key", ""), x.get("value", "")
        if valor not in validas.get((unit, key), ()):
            return None
        saida.append(f"--choice={unit + ':' if unit else ''}{key}={valor}")
    return saida


def bump_cmd(app, aplicar):
    """qh-updates --bump for this one service: the repository's Image= and Pinned lines."""
    return [sys.executable, str(ROOT / "updates.py"), app, "--bump"] + (["--apply"] if aplicar else [])


def pinning(app):
    """(some, all): whether some / every container of the service leaves its version to the host.

    Those are moved by `qh --update --latest`, on the host; the others still have a tag in the
    repository, and moving that is `qh-updates --bump`, a change to review and commit."""
    s = I.Service(app, PREFIX)
    stems = [u.stem for u in s.units if u.suffix == ".container"]
    tpls = imagepin.templates(s.ini)
    com = [x for x in stems if x in tpls]
    return bool(com), bool(stems) and len(com) == len(stems)


def upgrade_cmds(app, aplicar=True):
    """The commands of "Update to X" for one service: a bump in the repository for what keeps its tag
    there, and `--update --latest` for what leaves its version to the host."""
    algum, todos = pinning(app)
    return ([] if todos else [bump_cmd(app, aplicar)]) + [
        qh(app, "--update", *(["--latest"] if algum else []), *(["--apply"] if aplicar else []))]


TZ_REGIOES = ("Africa", "America", "Antarctica", "Arctic", "Asia", "Atlantic", "Australia", "Europe", "Indian", "Pacific")


def tz_zones():
    """The zone names the host knows (UTC and the regions of the IANA database), for the Settings field."""
    def ler():
        raiz = I.ZONEINFO
        nomes = ["UTC"]
        for regiao in TZ_REGIOES:
            base = raiz / regiao
            if base.is_dir():
                nomes += sorted(p.relative_to(raiz).as_posix() for p in base.rglob("*") if p.is_file() and I.valid_tz(p.relative_to(raiz).as_posix()))
        return nomes
    return cached("tz_zones", 3600, ler)


def tz_state():
    """The zone chosen for the apps, the host's own, the names to pick from, and which installed apps run in which zone."""
    casa = Path(PREFIX) if PREFIX else None
    saved = I.saved_tz(casa)
    return {"saved": saved, "host": I.host_tz(), "zones": tz_zones(),
            # the apps whose .env holds ANOTHER zone than the chosen one: a zone of their own, kept as it is
            "apps": [{"app": a, "zone": z} for a, _, z, _ in I.tz_targets(casa) if not saved or z != saved]}


def apps_with_update(lang="en"):
    """[(app, "upgrade"|"update")] for the installed services that have something to take: a newer
    release than what runs, or a repository that changed since the install."""
    cat = catalog(lang)
    linhas = {r["unit"]: r for r in updates()["rows"]}
    saida = []
    for a in cat["apps"]:
        us = [u for u in a["units"] if u["installed"]]
        if not us or any(u.get("stopped") for u in us) and all(u.get("stopped") for u in us):
            continue                    # nothing installed, or stopped on purpose: left as it is
        if any(linhas.get(u["unit"], {}).get("bucket") == "BEHIND" for u in us):
            algum, todos = pinning(a["id"])
            if PREFIX and not todos:
                continue                # a bump edits the repository, which a sandbox does not have
            saida.append((a["id"], "upgrade"))
        elif any(u.get("drift") for u in us):
            saida.append((a["id"], "update"))
    return saida


# -- alerts ----------------------------------------------------------------------

ALERT_LOCK, ALERT_EVERY = threading.Lock(), 300


def alert_home():
    return Path(PREFIX) if PREFIX else Path.home()


def alerts_tick(**kw):
    """One check of what is wrong, telling the ntfy topic (alerts.py); quiet when alerts are off."""
    cfg = A.load(alert_home())
    if not cfg["enabled"]:
        return []
    cat = catalog("en")["apps"]
    with ALERT_LOCK:
        return A.run(cat, updates()["rows"], alert_home(), cfg, **kw)


def alerts_loop():
    while True:
        time.sleep(ALERT_EVERY)
        try:
            alerts_tick()
        except Exception as e:        # a failed check must not end the watcher
            print(f"alerts: {type(e).__name__}: {e}", file=sys.stderr, flush=True)


def alert_backup_failed(job):
    """A backup job ended with an error: told at once, not at the next check."""
    cfg = A.load(alert_home())
    if not cfg["enabled"] or not cfg["kinds"].get("backup"):
        return
    ev = {"key": f"backup:{job.app}", "kind": "backup", "title": f"Backup of {job.app} failed",
          "message": f"The backup exited with code {job.rc}. See the history in the store."}
    with ALERT_LOCK:
        A.run([], [], alert_home(), cfg, extra=[ev])


def alerts_state(home=None):
    try:
        return json.loads(A.state_file(home or alert_home()).read_text())
    except (OSError, ValueError):
        return {}


# -- appearance -------------------------------------------------------------------

UI_DEFAULTS = {"theme": "system", "accent": "blue", "card": "shadow", "density": "comfortable",
               "bg_blur": 8, "bg_dim": 35, "icon_size": "medium", "depth": "flat"}
UI_CHOICES = {"theme": ("system", "light", "dark", "petroleo"),
              "accent": ("orange", "blue", "green", "teal", "purple", "pink", "red", "slate"),
              "card": ("shadow", "hairline"), "density": ("comfortable", "compact"),
              "icon_size": ("small", "medium", "large"), "depth": ("flat", "soft")}
UI_RANGES = {"bg_blur": (0, 20), "bg_dim": (0, 80)}
BG_MAX = 8 * 1024 * 1024
IMAGE_TYPES = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "gif": "image/gif", "webp": "image/webp", "bmp": "image/bmp"}
BG_TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp"}


def ui_dir():
    return Path(PREFIX or Path.home()) / ".config/quadlet-homelab"


def ui_settings():
    """The panel's appearance (theme, accent, background...), kept on the server so every browser sees the same."""
    try:
        d = json.loads((ui_dir() / "store-ui.json").read_text())
    except (OSError, ValueError):
        d = {}
    saida = dict(UI_DEFAULTS)
    saida.update({k: v for k, v in (d if isinstance(d, dict) else {}).items() if ui_clean({k: v})[1] == []})
    bg = ui_background()
    saida["background"] = bool(bg)
    saida["bg_version"] = int(bg.stat().st_mtime) if bg else None
    return saida


def ui_clean(d):
    """(the valid settings out of `d`, errors)."""
    ok, erros = {}, []
    for k, v in d.items():
        if k in UI_CHOICES:
            (ok.__setitem__(k, v) if v in UI_CHOICES[k] else erros.append(f"{k}: one of {', '.join(UI_CHOICES[k])}"))
        elif k in UI_RANGES:
            lo, hi = UI_RANGES[k]
            (ok.__setitem__(k, v) if isinstance(v, int) and not isinstance(v, bool) and lo <= v <= hi
             else erros.append(f"{k}: a whole number from {lo} to {hi}"))
        else:
            erros.append(f"unknown setting {k!r}")
    return ok, erros


def ui_save(d):
    ok, erros = ui_clean(d)
    if erros:
        return erros
    atual = {k: v for k, v in ui_settings().items() if k in UI_DEFAULTS}
    atual.update(ok)
    ui_dir().mkdir(parents=True, exist_ok=True)
    (ui_dir() / "store-ui.json").write_text(json.dumps(atual, indent=2) + "\n")
    return []


def ui_background():
    return next((ui_dir() / f"store-bg{e}" for e in BG_TYPES if (ui_dir() / f"store-bg{e}").is_file()), None)


def bg_kind(dados):
    """The extension of an image by its first bytes (never by what the browser claims), or None."""
    if dados.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if dados.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if dados[:4] == b"RIFF" and dados[8:12] == b"WEBP":
        return ".webp"
    return None


def ui_set_background(dados):
    """Saves the background image (or removes it, for an empty body). Returns an error, or None."""
    for e in BG_TYPES:
        (ui_dir() / f"store-bg{e}").unlink(missing_ok=True)
    if not dados:
        return None
    tipo = bg_kind(dados)
    if not tipo:
        return "not a PNG, JPEG or WebP image"
    ui_dir().mkdir(parents=True, exist_ok=True)
    (ui_dir() / f"store-bg{tipo}").write_bytes(dados)
    return None


# -- site monitor -----------------------------------------------------------------

MON, MON_LOCK, MON_TTL = {"at": 0.0, "data": {}}, threading.Lock(), 60


def probe(url, timeout=5):
    """{ok, status, ms} for one address: up when it answers at all below a 500 (a login page's 401 is up).

    Only reachability is asked, nothing is sent, so the certificate is not checked: a self-signed app is
    still an app that answers."""
    inicio = time.monotonic()
    ctx = ssl._create_unverified_context()
    status = None
    for metodo in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, method=metodo, headers={"User-Agent": "qh-store-monitor"})
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                status = resp.status
            break
        except urllib.error.HTTPError as e:
            status = e.code
            if e.code != 405 or metodo == "GET":      # some apps refuse HEAD: then a GET
                break
        except (urllib.error.URLError, OSError, ValueError):
            return {"ok": False, "status": None, "ms": None}
    return {"ok": status is not None and status < 500, "status": status, "ms": round((time.monotonic() - inicio) * 1000)}


def monitor(force=False, sondar=probe):
    """{app: {ok, status, ms}} of the installed apps that have one address to open, refreshed once a minute.

    It catches the container that is "healthy" while the app inside it does not answer. A sandbox has no
    apps running, so it answers empty."""
    if PREFIX and sondar is probe:
        return {}
    with MON_LOCK:
        if not force and time.time() - MON["at"] < MON_TTL:
            return MON["data"]
        alvos = {}
        for a in catalog("en")["apps"]:
            instaladas = {u["unit"] for u in a["units"] if u["installed"] and not u.get("stopped")}
            webs = [w for w in a.get("web", []) if w["unit"] in instaladas]
            if len(webs) == 1 and (webs[0].get("tailnet") or webs[0].get("local")):
                # the tailnet address first (what the person opens); the local one when that does not answer, to tell the app down from the tailnet down
                alvos[a["id"]] = [u for u in (webs[0].get("tailnet"), webs[0].get("local")) if u]

        def sondagem(urls):
            r = sondar(urls[0])
            if not r.get("ok") and len(urls) > 1:
                r2 = sondar(urls[1])
                if r2.get("ok"):
                    return {**r2, "tailnet_down": True}
            return r
        with ThreadPoolExecutor(8) as ex:
            res = dict(zip(alvos, ex.map(sondagem, alvos.values())))
        MON.update(at=time.time(), data=res)
        return res


# -- service widgets ---------------------------------------------------------------

SVC, SVC_LOCK, SVC_TTL = {"at": 0.0, "data": {}}, threading.Lock(), 60


def svc_home():
    return Path(PREFIX) if PREFIX else Path.home()


def svc_slots(apps):
    """[(app, widget, slot, unit, url)] of the widgets of the installed apps, with the address to call."""
    saida = []
    cfg = W.load(svc_home())
    for a in apps:
        ws = manifest.load(app_dir(a["id"])).get("widgets") or []
        instaladas = {u["unit"] for u in a["units"] if u["installed"]}
        for w in ws if isinstance(ws, list) else []:
            if not isinstance(w, dict) or w.get("type") not in W.TYPES:
                continue
            unit = w.get("unit") or a.get("main_unit")
            if unit not in instaladas:
                continue
            web = next((x for x in a.get("web", []) if x["unit"] == unit), {})
            url = (cfg.get(W.slot(a["id"], w)) or {}).get("url") or web.get("tailnet") or web.get("local")
            saida.append((a["id"], w, W.slot(a["id"], w), unit, url))
    return saida


def svc_state(force=False, apps=None, get=W.http_get):
    """{app: [{type, unit, slot, auth, configured, url, fields | error}]}, read at most once a minute.

    The credential never leaves: what goes back is whether there is one, and the numbers."""
    with SVC_LOCK:
        if not force and apps is None and time.time() - SVC["at"] < SVC_TTL:
            return SVC["data"]
        apps = catalog("en")["apps"] if apps is None else apps
        cfg = W.load(svc_home())
        itens = []
        for app, w, slot, unit, url in svc_slots(apps):
            cred = cfg.get(slot) or {}
            itens.append(({"type": w["type"], "unit": unit, "slot": slot, "auth": list(W.AUTH[W.TYPES[w["type"]][0]]),
                           "configured": W.configured(w["type"], cred), "url": bool(url)}, app, cred, url))
        def ler(item):
            meta, _app, cred, url = item
            if not (meta["configured"] and url) or (PREFIX and get is W.http_get):
                return meta
            return {**meta, **W.read(meta["type"], url, cred, get)}
        with ThreadPoolExecutor(8) as ex:
            lidos = list(ex.map(ler, itens))
        saida = {}
        for (_, app, _, _), meta in zip(itens, lidos):
            saida.setdefault(app, []).append(meta)
        SVC.update(at=time.time(), data=saida)
        return saida


def svc_config(app, slot, valores):
    """Saves a widget's credential: only the keys its type takes (plus an address), an empty one kept as it was.
    Returns an error, or None."""
    pastas = {x[2]: x[1] for x in svc_slots([a for a in catalog("en")["apps"] if a["id"] == app])}
    if slot not in pastas:
        return "unknown widget"
    campos = W.AUTH[W.TYPES[pastas[slot]["type"]][0]]
    cfg = W.load(svc_home())
    atual = dict(cfg.get(slot) or {})
    if valores.get("clear"):
        atual = {}
    for k, v in valores.items():
        if k in ("clear", "lang"):
            continue
        if k not in campos and k != "url":
            return f"unknown field {k!r}"
        if not isinstance(v, str) or len(v) > 500:
            return f"{k}: text up to 500 characters"
        v = v.strip()
        if k == "url" and v and not re.fullmatch(r"https?://[^\s]+", v):
            return "url: an http:// or https:// address"
        if v:
            atual[k] = v
        elif k == "url":
            atual.pop("url", None)
    cfg[slot] = atual
    W.save(svc_home(), cfg)
    with SVC_LOCK:
        SVC["at"] = 0.0
    return None


def settings():
    """What the Settings screen shows: the access rule, who does not follow it, the tailnet."""
    home = Path(PREFIX) if PREFIX else None
    regra = I.saved_access(home)
    return {"access": regra or "tailnet", "default": regra is None,
            "drift": I.access_drift(regra or "tailnet", PREFIX), "tailnet": bool(I.find_tailnet()),
            "modes": list(I.ACCESS_MODES)}


def bump_vazio(saida):
    """Whether a bump dry-run found nothing to take (or held it back as a major)."""
    return not any(f in saida for f in ("BUMP (", U.PT.get("BUMP (", "BUMP (")))


def flags(app, action, arquivo=""):
    """The qh flags for an action, or None when it is not one (or its archive is missing)."""
    if action == "restore":
        f = backup_file(app, arquivo)
        return ["--restore", str(f)] if f else None
    if action in ("upgrade", "access"):
        return []           # not a single qh flag: built in the handler
    if action == "trial-keep":
        return ["--trial-keep"]
    return {"install": [], "update": ["--update"], "remove": ["--remove"],
            "backup": ["--backup", "--out", str(backup_dir())]}.get(action)


# -- history ---------------------------------------------------------------------

HISTORY_LOCK = threading.Lock()
HISTORY_CAP, HISTORY_KEEP, OUTPUT_CAP = 2 * 1024 * 1024, 1024 * 1024, 20000
# What qh prints after an install (show_secrets), in either language: the one
# place a credential reaches the output. The page shows it live, as the
# terminal does; the record on disk must not keep it.
CREDENCIAL = re.compile(r"^(\s*(?:user|password|usuário|usuario|senha)\s*:\s*)(.*)$", re.I | re.M)


def redact(texto):
    return CREDENCIAL.sub(lambda m: m.group(1) + "***", texto)


def history_file():
    return Path(PREFIX or Path.home()) / ".local/share/quadlet-homelab/store-history.jsonl"


def history_add(job):
    """Appends a finished job: what, when, how it ended, from where, and its output.

    One JSON line per job, private to the user (the output names paths and
    units), with the credentials masked and only the tail of a long output
    kept — an error is at the end. The file is compacted to its newest half
    when it passes 2 MB, so it cannot grow without a bound.
    """
    saida = redact("".join(job.out))
    if len(saida) > OUTPUT_CAP:
        saida = "…\n" + saida[-OUTPUT_CAP:]
    linha = json.dumps({"id": job.id, "app": job.app, "action": job.action, "unit": job.unit,
                        "start": round(job.started, 1), "end": round(time.time(), 1),
                        "rc": job.rc, "from": job.origem, "output": saida,
                        "rolled_back": "[rolled back]" in saida},
                       ensure_ascii=False)
    f = history_file()
    f.parent.mkdir(parents=True, exist_ok=True)
    with HISTORY_LOCK:
        fd = os.open(f, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        with os.fdopen(fd, "a") as fh:
            fh.write(linha + "\n")
        if f.stat().st_size > HISTORY_CAP:
            mantidas, total = [], 0
            for velha in reversed(f.read_text().splitlines()):
                total += len(velha) + 1
                if total > HISTORY_KEEP:
                    break
                mantidas.append(velha)
            tmp = f.with_name(f.name + ".tmp")
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w") as fh:
                fh.write("\n".join(reversed(mantidas)) + "\n")
            tmp.replace(f)


def history_read(app=None, limite=100):
    """Entries newest first, without their output; `app` narrows to one service."""
    f = history_file()
    if not f.is_file():
        return []
    saida = []
    for linha in reversed(f.read_text().splitlines()):
        try:
            e = json.loads(linha)
        except ValueError:
            continue              # a torn last line is a lost entry, not a broken page
        if app and e.get("app") != app:
            continue
        e.pop("output", None)
        saida.append(e)
        if len(saida) >= limite:
            break
    return saida


def history_get(id_):
    f = history_file()
    if f.is_file():
        for linha in reversed(f.read_text().splitlines()):
            try:
                e = json.loads(linha)
            except ValueError:
                continue
            if e.get("id") == id_:
                return e
    return None


# -- links to the project ---------------------------------------------------------

REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")


def image_path(imagem):
    """An image reference without its digest and tag: `ghcr.io/owner/name`."""
    ref = imagem.split("@")[0]
    return ref.rpartition(":")[0] if ":" in ref.split("/")[-1] else ref


def repo_url(imagem, override):
    """The project's repository, only where something reliable says which it is.

    The `[upstream]` override is the author naming it. Without one — and for
    `-` and `registry`, which only say how to compare versions, not where the
    project lives — only a registry that mirrors the repository's own path says
    it too (ghcr.io, lscr.io, GitLab's). A Docker Hub name proves nothing:
    `vaultwarden/server` is built from `dani-garcia/vaultwarden`, and a guess
    would be a link to a 404.
    """
    if override and override != "-" and not override.startswith("registry"):
        alvo = override[len("compose:"):].split(":")[0] if override.startswith("compose:") else override
        return f"https://github.com/{alvo}" if REPO.fullmatch(alvo) else None
    partes = image_path(imagem).split("/")
    if partes[0] == "ghcr.io" and len(partes) >= 3:
        return f"https://github.com/{partes[1]}/{partes[2]}"
    if partes[0] == "lscr.io" and len(partes) >= 3:
        return f"https://github.com/{partes[1]}/docker-{partes[2]}"
    if partes[0] == "registry.gitlab.com" and len(partes) == 3:
        return f"https://gitlab.com/{partes[1]}/{partes[2]}"
    return None


def image_page(imagem):
    """The registry's own page for an image, or None for a registry with no such page."""
    p = image_path(imagem).split("/")
    if p[0] == "docker.io" and len(p) == 3:
        return (f"https://hub.docker.com/_/{p[2]}" if p[1] == "library"
                else f"https://hub.docker.com/r/{p[1]}/{p[2]}")
    if p[0] == "ghcr.io" and len(p) >= 3:
        return f"https://github.com/{p[1]}/{p[2]}/pkgs/container/{p[-1]}"
    if p[0] == "quay.io" and len(p) == 3:
        return f"https://quay.io/repository/{p[1]}/{p[2]}"
    return None


def remote_https(remoto):
    """https://github.com/<owner>/<repo> from a git remote in either its ssh or https form."""
    m = re.fullmatch(r"(?:git@github\.com:|https://github\.com/)([\w.-]+/[\w.-]+?)(?:\.git)?/?", remoto.strip())
    return f"https://github.com/{m.group(1)}" if m else None


def recipe_base():
    """This repository's page on GitHub, from the clone's own origin, or None."""
    if "base" not in RECIPE:
        r = subprocess.run(["git", "-C", str(ROOT), "remote", "get-url", "origin"],
                           capture_output=True, text=True)
        RECIPE["base"] = remote_https(r.stdout) if r.returncode == 0 else None
    return RECIPE["base"]


RECIPE = {}


def repo_from_field(valor):
    """The project's page from `[store] repo`: `owner/repo` on GitHub, or a full https URL."""
    v = (valor or "").strip().rstrip("/")
    if REPO.fullmatch(v):
        return f"https://github.com/{v}"
    return v if re.fullmatch(r"https://[A-Za-z0-9.-]+/[A-Za-z0-9._/-]+", v) else None


def issues_url(repo):
    """Where a project takes bug reports, for the hosts whose address is known; else None."""
    host = repo.split("/")[2] if repo.startswith("https://") else ""
    if host in ("github.com", "codeberg.org"):
        return repo + "/issues"
    if host == "gitlab.com":
        return repo + "/-/issues"
    return None


def docs_url(app):
    """The documentation link the service's `app.json` names (`docs`), or None."""
    v = (manifest.load(app_dir(app)).get("docs") or "").strip()
    return v if v.startswith("https://") else None


def same_page(a, b):
    """Whether two addresses are the same page, ignoring a #fragment and a trailing slash."""
    norm = lambda u: u.split("#")[0].rstrip("/").lower()
    return norm(a) == norm(b)


def links(app):
    """[{kind, url}]: the project, its documentation and issues, releases, image page, and this repo's recipe.

    The project's repository comes from `[store] repo` when the unit's own image would point
    at the wrong place (the registry path is not always the repository's); else from the
    sources `repo_url` trusts."""
    s = I.Service(app, PREFIX)
    principal = s.main_unit()
    saida = []
    repo = repo_from_field(s.ini.get("store", "repo", fallback=None)) if s.ini.has_section("store") else None
    imagem = ""
    if principal:
        imagem = next((v for k, v in I.directives_of(principal) if k == "Image"), "")
        override = s.ini.get("upstream", principal.stem, fallback=None) if s.ini.has_section("upstream") else None
        repo = repo or repo_url(imagem, override)
    if repo:
        saida.append({"kind": "repo", "url": repo})
    docs = docs_url(app)
    if docs and not (repo and same_page(docs, repo)):      # a README anchor of the repo is the repo
        saida.append({"kind": "docs", "url": docs})
    if repo and issues_url(repo):
        saida.append({"kind": "issues", "url": issues_url(repo)})
    if repo and repo.startswith("https://github.com/"):
        saida.append({"kind": "releases", "url": repo + "/releases"})
    pagina = image_page(imagem) if imagem else None
    if pagina:
        saida.append({"kind": "image", "url": pagina})
    base = recipe_base()
    if base:
        saida.append({"kind": "recipe", "url": f"{base}/tree/main/apps/{app}"})
    return saida


# -- customizing a unit: the drop-in ---------------------------------------------------

def systemd_dir():
    return Path(PREFIX or Path.home()) / ".config/containers/systemd"


def installed_unit(unit):
    """The unit's installed file, flat or in its folder, or None."""
    return next(iter(systemd_dir().rglob(f"{unit}.container")), None)


def listening():
    """{(port, proto)} bound on the host now. Empty in a sandbox: it has no host to ask."""
    if PREFIX:
        return set()
    saida = set()
    for linha in (I.run_read(["ss", "-H", "-ltun"]) or "").splitlines():
        c = linha.split()
        m = re.search(r":(\d+)$", c[4]) if len(c) >= 5 else None
        if m:
            saida.add((int(m.group(1)), "udp" if c[0].startswith("udp") else "tcp"))
    return saida


def volume_roots():
    """Where a NEW volume may live. The containers' own folder, the folders the person
    wrote in `store-roots`, and the ones the repository's units already ask them for
    (${MEDIA_DATA_DIR}): they chose those, so the store trusts them."""
    casa = Path(PREFIX or Path.home())
    raizes = [str(casa / ".config/containers/volumes")]
    arq = casa / ".config/quadlet-homelab/store-roots"
    if arq.is_file():
        raizes += [l.strip() for l in arq.read_text().splitlines()
                   if l.strip().startswith("/")]
    if not PREFIX:
        for u in systemd_dir().rglob("*.container"):
            for k, v in I.directives_of(u):
                if k == "Volume":
                    for nome in re.findall(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}", v.split(":")[0]):
                        if I.manager_var(nome):
                            raizes.append(I.manager_var(nome))
    return list(dict.fromkeys(raizes))


DIRS_CAP = 500


def host_value(path):
    """A path as the unit file should carry it: `%h/...` under the home, the plain path elsewhere."""
    casa = str(Path(PREFIX or Path.home()))
    return "%h" + path[len(casa):] if path == casa or path.startswith(casa + "/") else path


def list_dirs(path=""):
    """The folders the volume picker may show: {path, value, shown, parent, dirs: [{name, path}]}.

    Only inside the permitted roots (the same list the form validates against), by real path, so a
    symlink cannot lead out of them; a folder entry that is itself a symlink is not followed. With no
    path it is the roots themselves. Hidden folders are left out, and so are files: it is for choosing
    where a volume lives, not for browsing."""
    raizes = [os.path.realpath(r) for r in volume_roots()]
    if not path:
        return {"path": "", "value": "", "shown": "", "parent": None,
                "dirs": [{"name": host_value(r).replace("%h", "~"), "path": r} for r in raizes if os.path.isdir(r)]}
    real = O.resolve_host(path, Path(PREFIX or Path.home()), I.manager_var)
    if not real or not real.startswith("/"):
        raise ValueError(loc("not a folder this form may use"))
    real = os.path.realpath(real)
    dentro_de_raiz = real in raizes
    if not (dentro_de_raiz or O.under(real, raizes)) or not os.path.isdir(real):
        raise ValueError(loc("not a folder this form may use"))
    dirs = []
    try:
        with os.scandir(real) as it:
            for e in sorted(it, key=lambda x: x.name.lower()):
                if len(dirs) >= DIRS_CAP:
                    break
                if e.name.startswith(".") or not e.is_dir(follow_symlinks=False):
                    continue
                dirs.append({"name": e.name, "path": os.path.join(real, e.name)})
    except OSError:
        pass
    pai = os.path.dirname(real)
    return {"path": real, "value": host_value(real), "shown": host_value(real).replace("%h", "~"),
            "parent": pai if (not dentro_de_raiz and (pai in raizes or O.under(pai, raizes))) else None,
            "at_root": dentro_de_raiz, "dirs": dirs}


def cgroup_limits():
    """Whether this user's systemd delegates the memory and CPU controllers.

    Without them `--memory` and `--cpu-shares` stop the container from starting
    (`memory.swap.max: no such file or directory`), so the form does not offer them."""
    uid = os.getuid()
    # QH_CGROUP_CONTROLLERS names a file standing in for the real one, so a host that does not
    # delegate them can still exercise the form (the tests do).
    f = Path(os.environ.get("QH_CGROUP_CONTROLLERS")
             or f"/sys/fs/cgroup/user.slice/user-{uid}.slice/user@{uid}.service/cgroup.controllers")
    try:
        c = f.read_text().split()
    except OSError:
        return {"memory": False, "cpu": False}
    return {"memory": "memory" in c, "cpu": "cpu" in c}


def custom_context(unit, efetivo):
    """What validation needs to know about this host, for this unit."""
    try:
        floor = int(Path("/proc/sys/net/ipv4/ip_unprivileged_port_start").read_text())
    except (OSError, ValueError):
        floor = 1024
    em_uso = {}
    for outra in systemd_dir().rglob("*.container"):
        if outra.stem == unit:
            continue
        listas, _ = O.merged(O.base_of(outra.read_text()), O.read_override(outra))
        for raw in listas["ports"]:
            it = O.parse_item("ports", raw)
            if not it.get("opaque"):
                em_uso[(it["host"], it["proto"])] = outra.stem
    proprias = {(i["host"], i["proto"]) for i in O.describe(efetivo[0])["ports"] if not i.get("opaque")}
    try:
        mem_total = int(re.search(r"MemTotal:\s+(\d+)", Path("/proc/meminfo").read_text()).group(1)) * 1024
    except (OSError, AttributeError, ValueError):
        mem_total = 0
    return O.Contexto(Path(PREFIX or Path.home()), roots=volume_roots(), floor=floor, em_uso=em_uso,
                      escutando=listening() - proprias, var=I.manager_var, limits_ok=cgroup_limits(),
                      mem_total=mem_total, ncpu=os.cpu_count() or 0)


def unit_source(unit, pre=False):
    """(installed path or None, the unit's text, its drop-in text or None).

    The text is the installed file's. With `pre` and no installed file it is what `qh` WOULD write
    — the repository's unit rendered for the access rule in force — which is what a customization
    made before the install has to be measured against."""
    p = installed_unit(unit)
    if p is not None:
        return p, p.read_text(), O.read_override(p)
    if pre and unit_exists(unit):
        caminho = next(app_glob(f"*/{unit}.container"))
        sv = I.Service(caminho.parent.name, PREFIX)
        modo, href = I.effective_access(sv)
        return None, I.unit_bytes(sv.source(caminho.name), modo, href).decode(), None
    raise LookupError(loc("not installed"))


TAGS_MAX = 15            # versions offered: the newest ones; anything older is typed
TAGS_CACHE = {}          # image -> (when, [tags]); a registry is not asked again for ten minutes
TAG_RELEASE = re.compile(r"^v?\d+(?:\.\d+)*(?:-[A-Za-z0-9.]+)*$")
TAG_PRE = re.compile(r"(?i)(?:^|[-.])(?:rc|alpha|beta|dev|nightly|preview|snapshot|test)\d*(?:$|[-.])")


def tag_key(tag):
    nums = [int(n) for n in re.findall(r"\d+", tag.split("-", 1)[0])]
    return (nums, tag)


def tag_list(image):
    """The versions of an image the registry lists, newest first: release-shaped tags only (no `latest`, no
    digests-as-tags, no release candidates), the newest TAGS_MAX. [] when the registry will not say, or in a sandbox."""
    repo = image.split("@")[0]
    if ":" in repo.rsplit("/", 1)[-1]:
        repo = repo.rsplit(":", 1)[0]
    if PREFIX or not O.IMAGE_REF.match(repo):
        return []
    agora = time.time()
    if repo in TAGS_CACHE and agora - TAGS_CACHE[repo][0] < 600:
        return TAGS_CACHE[repo][1]
    todas = U.registry_tags(repo, paginas=5) or []
    boas = sorted({t for t in todas if TAG_RELEASE.match(t) and not TAG_PRE.search(t)}, key=tag_key, reverse=True)[:TAGS_MAX]
    TAGS_CACHE[repo] = (agora, boas)
    return boas


def network_of(texto, drop_in=False):
    """The first `Network=` of a unit text; the last one that is not a reset in a drop-in (which resets, then sets). Or ''."""
    todos = [v.strip() for k, v in O.parse_sections(texto or "").get("Container", []) if k == "Network"]
    valores = [v for v in todos if v]
    if drop_in and todos and not valores:
        return O.DEFAULT_NETWORK              # a drop-in that only resets the list: Podman's own network
    return (valores[-1] if drop_in else valores[0]) if valores else ''


def network_choices(unit_texto, app=None):
    """The networks a container of `app` can be put on, as Quadlet names them (`name.network`): its own, the tailnet proxy's,
    and the ones nobody in the repository owns (the person's own). Not another app's: those are the private networks of a stack,
    where its database talks to its worker, and joining one would put this container beside someone else's data."""
    donos = I.net_owners()
    nomes = {p.name for p in systemd_dir().rglob("*.network")} | set(donos)
    ok = {n for n in nomes if donos.get(n) in (None, app, "tsdproxy")}
    atual = network_of(unit_texto)
    if atual:
        ok.add(atual)
    return [O.DEFAULT_NETWORK, *sorted(ok)]


def image_of(texto):
    """The `Image=` a unit text (or a drop-in) carries, or ''."""
    return next((v.strip() for k, v in O.parse_sections(texto or "").get("Container", []) if k == "Image"), "")


ENV_VALOR_MAX = 500


def env_file_defaults(unit, opcoes=None):
    """[{key, value, type, var?, resolved?}]: the active lines of the `.env.example` that becomes this unit's env file, what a new install starts with.

    A value that is a global variable (`${TZ}`) is shown as the variable, with `resolved` the value the install will write (the zone
    chosen in Settings, else the host's); typing another value gives that app one of its own.
    Left out: a secret (a password type, or a name that says so) and a value that holds any other `${...}` the install fills in (the tailnet).
    `opcoes`: the install choices being looked at; the variables the chosen mode turns on come with the mode's value, whether the example has
    them on or commented."""
    app = unit_pasta(unit)
    if not app:
        return []
    try:
        s = I.Service(app, PREFIX or None, None, opcoes)
        alvo = s.env_file_for(unit)
        achado = next((ex for ex, destino in s.examples() if destino and alvo and Path(destino) == Path(alvo)), None)
    except SystemExit:
        return []
    if achado is None:
        return []
    valores = I.global_vars(Path(PREFIX) if PREFIX else None)
    # What the install writes where the example says `<your-tailnet>` or `${APP_ADDRS}`: shown as it will be (only on the real host; a sandbox has no tailnet)
    tailnet = "" if PREFIX else I.find_tailnet()
    try:
        enderecos = I.app_addrs(s, I.effective_access(s)[0], tailnet)
    except (SystemExit, OSError):
        enderecos = None
    saida = []
    for e in I.parse_env(achado.read_text()):
        if not e["active"] or e.get("type") == "password" or SENSIVEL.search(e["key"]):
            continue
        if enderecos is not None and "${APP_ADDRS}" in e["value"]:
            e = {**e, "value": e["value"].replace("${APP_ADDRS}", enderecos)}
        if tailnet and "<your-tailnet>" in e["value"]:
            e = {**e, "value": e["value"].replace("<your-tailnet>", tailnet)}
        m = I.GLOBAL_VAR_REF.fullmatch(e["value"])
        if m:
            saida.append({"key": e["key"], "value": e["value"], "type": "text", "var": m.group(1), "resolved": valores[m.group(1)]})
        elif "${" not in e["value"]:
            saida.append({"key": e["key"], "value": e["value"], "type": e.get("type", "text")})
    if opcoes:
        no_env, _, env_modo, _ = I.option_env_split(s)
        if no_env and alvo and env_modo and Path(env_modo) == Path(alvo):
            for k, v in no_env.items():
                linha = next((x for x in saida if x["key"] == k), None)
                if linha:
                    linha["value"] = v
                else:
                    saida.append({"key": k, "value": v, "type": "text"})
    # What each variable is for: the comment above it in the app's examples (the unit's own and the install modes'), shown behind a "?"
    ajudas = {}
    for ex in [*sorted(Path(s.dir).glob("*.env.example")), *sorted((Path(s.dir) / "options").glob("*.env.example"))]:
        try:
            for e in I.parse_env(ex.read_text()):
                if e["help"] and e["key"] not in ajudas:
                    ajudas[e["key"]] = (e["help"], e.get("help_pt"))
        except OSError:
            pass
    for linha in saida:
        if linha["key"] in ajudas:
            linha["help"], pt = ajudas[linha["key"]]
            if pt:
                linha["help_pt"] = pt
    return saida


def mode_dropin(unit, opcoes=None):
    """The text the install mode adds to the main unit (its drop-in: the image variant, the units it needs, the lines of its
    `options/<key>-<value>.container.conf`), or None: shown in the Customize screen so it is not a hidden part of the unit."""
    app = unit_pasta(unit)
    if not app:
        return None
    try:
        s = I.Service(app, PREFIX or None, None, opcoes)
        main = s.main_unit()
        if main is None:
            return None
        if main.stem == unit:
            return I.options_dropin_text(s)
        outra = next((u for u in s.units if u.suffix == ".container" and u.stem == unit), None)
        conf = s.option_conf(outra) if outra is not None and s.manifest.get("options") else ""
        return I.dropin_lines(conf) if conf.strip() else None
    except SystemExit:
        return None


def volume_kinds(unit, volumes):
    """{host: "file" | "folder"} for the host paths of a unit's volumes the Customize screen can tell: a path that is a file on disk or a
    file the app ships (a config, a managed file), and a folder otherwise. A named volume (no path) and a path with a systemd variable are left out."""
    saida = {}
    arquivos = set()
    try:
        sv = I.Service(unit_pasta(unit), PREFIX)
        arquivos = {str(d) for _, d in sv.managed_files()} | set(sv.config_dests())
    except (OSError, SystemExit, KeyError, ValueError, TypeError):
        pass
    casa = str(Path(PREFIX or Path.home()))
    for raw in volumes:
        host = raw.split(":")[0]
        if not host.startswith(("/", "%h", "~")) or "${" in host:
            continue
        real = host.replace("%h", casa).replace("~", casa, 1)
        saida[host] = "file" if real in arquivos or os.path.isfile(real) else "folder"
    return saida


def custom_state(unit, pre=False, opcoes=None):
    """What the Customize screen starts from: the unit, what it carries now, and the rules."""
    p, unit_texto, texto = unit_source(unit, pre)
    base = O.base_of(unit_texto)
    efetivo = O.merged(base, texto)
    gravada = O.recorded_base(texto) if texto else None
    casa = str(Path(PREFIX or Path.home()))
    destino = O.dropin_path(p or systemd_dir() / f"{unit}.container")
    return {"unit": unit, "file": str(destino).replace(casa, "~"), "pre": p is None,
            "override": texto is not None, "text": texto, "pending": unit in pending_all(),
            "base_changed": bool(gravada and gravada != O.base_hash(base)),
            "base": O.describe(base[0]), "base_restart": base[1],
            "effective": O.describe(efetivo[0]), "restart": efetivo[1], "volume_kinds": volume_kinds(unit, efetivo[0]["volumes"]),
            "roots": [r.replace(casa, "~") for r in volume_roots()], "caps_ok": list(O.CAPS_OK),
            "restarts": list(O.RESTARTS), "quadlet": O.quadlet_binary() is not None,
            "unit_source": (unit_custom_file(unit).read_text() if unit_custom_file(unit) and unit_custom_file(unit).is_file()
                            else unit_repo_text(unit)),
            "repo_text": unit_repo_text(unit), "custom_unit": bool(unit_custom_file(unit) and unit_custom_file(unit).is_file()),
            "installed_text": unit_texto if p is not None else None,
            "limits": cgroup_limits(), "limit_values": O.merged_limits(unit_texto, texto),
            "image_base": image_of(unit_texto), "image_override": image_of(texto),
            "command_base": O.container_value(unit_texto, "Exec") or "", "command_override": O.container_value(texto, "Exec") or "",
            "init_base": bool(O.init_of(unit_texto)), "init_override": O.init_of(texto),
            "network_base": network_of(unit_texto), "network_override": network_of(texto, True), "networks": network_choices(unit_texto, unit_pasta(unit)),
            "env_file": env_file_defaults(unit, opcoes) if p is None else [],
            "mode_dropin": mode_dropin(unit, opcoes),
            "custom_dropin": (custom_dropin_path(unit).read_text() if custom_dropin_path(unit) and custom_dropin_path(unit).is_file() else "")}


# -- the unit as text: see it, rewrite it, or install the person's own -------------------------------
UNIT_MAX = 64 * 1024
RISKY = (("Container", "SecurityLabelDisable", "true", "desliga o rótulo SELinux do container"),
         ("Container", "Network", "host", "usa a rede do host, sem isolamento"),
         ("Container", "UserNS", "host", "usa o espaço de usuários do host"),
         ("Container", "PodmanArgs", None, "passa argumentos soltos ao podman"),
         ("Container", "AutoUpdate", None, "baixa imagens sozinho (regra 9: nada atualiza sozinho)"))
SERVICE_EXEC = ("ExecStart", "ExecStartPre", "ExecStartPost", "ExecStop", "ExecStopPost", "ExecReload")


def unit_pasta(unit):
    c = next(app_glob(f"*/{unit}.container"), None)
    return c.parent.name if c else None


def unit_repo_text(unit):
    """The repository's `.container` as written: what the editor starts from when the person has not rewritten it."""
    c = next(app_glob(f"*/{unit}.container"), None)
    return c.read_text() if c else ""


def unit_custom_file(unit):
    pasta = unit_pasta(unit)
    return I.custom_unit_file(Path(PREFIX or Path.home()), pasta, f"{unit}.container") if pasta else None


def unit_risks(texto):
    """The set of things in `texto` that run commands on the host, widen what the container may do or leave the rules."""
    secoes = O.parse_sections(texto)
    achados = set()
    for sec, chave, valor, porque in RISKY:
        for k, v in secoes.get(sec, []):
            if k == chave and (valor is None or v.lower() == valor):
                achados.add(f"{chave}={v}: {porque}")
    for k, v in secoes.get("Container", []):
        if k == "PodmanArgs" and "--privileged" in v:
            achados.add(f"PodmanArgs={v}: roda com --privileged, acesso total ao host")
    for k, v in secoes.get("Service", []):
        if k in SERVICE_EXEC:
            achados.add(f"{k}=: executa um comando no host, como o seu usuário")
    for k, v in secoes.get("Container", []):
        if k == "AddCapability":
            for c in re.split(r"[\s,]+", v):
                c = c.upper().removeprefix("CAP_")
                if c and c not in O.CAPS_OK and c != "ALL":
                    achados.add(f"AddCapability={c}: fora da lista curta ({', '.join(O.CAPS_OK[:4])}…)")
        elif k == "Volume":
            host = v.split(":")[0]
            if host.startswith("/") and not O.under(host, volume_roots()) and host not in ("/etc/localtime",):
                achados.add(f"Volume={host}: pasta do host fora das permitidas")
        elif k == "Image" and re.search(r":(latest|main|master|stable)$", v):
            achados.add(f"Image={v}: tag flutuante (regra 9)")
    return achados


def quadlet_check_text(unit, texto):
    """(ok or None, problems): the host's own generator on a scratch copy of the app's units with `texto` as this one."""
    binario = O.quadlet_binary()
    if not binario or not unit_pasta(unit):
        return None, []
    with tempfile.TemporaryDirectory() as tmp:
        copia = Path(tmp) / "units"
        copia.mkdir()
        # Every unit of the repository, so what this one names (a network of another app) is there to be found.
        for f in [*app_glob("*/*.container"), *app_glob("*/*.network")]:
            shutil.copy2(f, copia / f.name)
        (copia / f"{unit}.container").write_text(texto)
        r = subprocess.run([binario, "-dryrun", "-user"], capture_output=True, text=True,
                           env={**os.environ, "QUADLET_UNIT_DIRS": str(copia)}, timeout=60)
    problemas = [re.sub(r"^quadlet-generator\[\d+\]:\s*", "", l).replace(str(copia), "")
                 for l in r.stderr.splitlines() if f'"{unit}.container"' in l and "converting" in l]
    return (not problemas), problemas


CUSTOM_DROPIN = "60-custom.conf"      # the person's own lines for a unit: after 10-image, 20-options and 50-store, so they win
DROPIN_SECOES = ("Unit", "Container", "Service", "Install")
DROPIN_REFUSADO = (("Container", "Image", "a versão é do repositório (regra 9): escolha outra no modo ou atualize pelo qh"),
                   ("Container", "AutoUpdate", "nada atualiza sozinho (regra 9)"),
                   ("Container", "ContainerName", "o nome do container é o da unit (regra 24)"))


def custom_dropin_path(unit):
    """`<unit>.container.d/60-custom.conf` beside the installed unit, or None when the unit is not installed."""
    p = installed_unit(unit)
    return (p.parent / (p.name + ".d") / CUSTOM_DROPIN) if p else None


def quadlet_check_dropin(unit, texto):
    """(ok or None, problems): the host's generator on a scratch copy of the app's units with `texto` as this unit's drop-in."""
    binario = O.quadlet_binary()
    if not binario or not unit_pasta(unit):
        return None, []
    with tempfile.TemporaryDirectory() as tmp:
        copia = Path(tmp) / "units"
        copia.mkdir()
        for f in [*app_glob("*/*.container"), *app_glob("*/*.network")]:
            shutil.copy2(f, copia / f.name)
        pasta = copia / f"{unit}.container.d"
        pasta.mkdir()
        (pasta / CUSTOM_DROPIN).write_text(texto)
        r = subprocess.run([binario, "-dryrun", "-user"], capture_output=True, text=True,
                           env={**os.environ, "QUADLET_UNIT_DIRS": str(copia)}, timeout=60)
    problemas = [re.sub(r"^quadlet-generator\[\d+\]:\s*", "", l).replace(str(copia), "")
                 for l in r.stderr.splitlines() if f'"{unit}.container"' in l and "converting" in l]
    return (not problemas), problemas


def dropin_review(unit, texto):
    """{errors, warnings, empty}: what blocks saving `texto` as the person's own drop-in for `unit`, and what only deserves a second look.
    An empty text is valid: it removes the drop-in."""
    if not isinstance(texto, str):
        return {"errors": ["o texto é inválido"], "warnings": [], "empty": False}
    if not texto.strip():
        return {"errors": [], "warnings": [], "empty": True}
    erros = []
    if len(texto.encode()) > UNIT_MAX or "\0" in texto:
        erros.append(f"o arquivo passa de {UNIT_MAX // 1024} KB ou tem bytes nulos")
    if not erros:
        atual = None
        for n, linha in enumerate(texto.splitlines(), 1):
            l = linha.strip()
            if not l or l.startswith(("#", ";")):
                continue
            if l.startswith("[") and l.endswith("]"):
                atual = l[1:-1]
                if atual not in DROPIN_SECOES:
                    erros.append(f"linha {n}: seção [{atual}] — só {', '.join(DROPIN_SECOES)}")
            elif "=" not in l or atual is None:
                erros.append(f"linha {n}: uma linha é Chave=valor, dentro de uma [Seção]")
        secoes = O.parse_sections(texto)
        for sec, chave, porque in DROPIN_REFUSADO:
            if any(k == chave for k, _ in secoes.get(sec, [])):
                erros.append(f"{chave}=: {porque}")
    if not erros:
        ok, problemas = quadlet_check_dropin(unit, texto)
        erros += [f"quadlet: {x}" for x in problemas]
    return {"errors": erros, "warnings": sorted(unit_risks(texto)) if not erros else [], "empty": False}


def apply_custom_dropin(unit, texto, defer=False):
    """Writes (an empty `texto` removes) the person's own drop-in, reloads, restarts, and goes back if the service does not come up.
    Runs inside a job."""
    arq = custom_dropin_path(unit)
    anterior = arq.read_text() if arq.is_file() else None

    def guardar(t):
        if t is None or not t.strip():
            arq.unlink(missing_ok=True)
        else:
            arq.parent.mkdir(parents=True, exist_ok=True)
            arq.write_text(t if t.endswith("\n") else t + "\n")

    guardar(texto)
    print(f"  {loc('your own lines saved')}: {arq}" if texto and texto.strip() else f"  {loc('your own lines removed')}")
    if defer:
        pending_mark(unit, "dropin", anterior)
        print("  " + loc("saved, not applied: the container keeps running as it was until you apply"))
        return True
    if PREFIX:
        print(f"  ({loc('sandbox, not executed')}: systemctl --user daemon-reload; try-restart {unit})")
        return True
    if systemctl("daemon-reload", tempo=60) and systemctl("try-restart", unit):
        print("  " + loc("restarted — it came up"))
        pending_clear(unit)
        return True
    print("\n" + loc("The service did not come up with these lines. Going back to the previous ones:"))
    guardar(anterior)
    systemctl("daemon-reload", tempo=60)
    ok = systemctl("try-restart", unit)
    print("  " + (loc("back as it was, and running") if ok else loc("back as it was, but it still does not start")))
    return False


def unit_review(unit, texto):
    """{errors, warnings, changed}: what blocks saving `texto` as the unit, what only deserves a second look
    (what it adds against the repository's own file), and whether it differs from that file at all."""
    erros = []
    if not isinstance(texto, str) or not texto.strip():
        return {"errors": ["o texto está vazio"], "warnings": [], "changed": False}
    if len(texto.encode()) > UNIT_MAX or "\0" in texto:
        erros.append(f"o arquivo passa de {UNIT_MAX // 1024} KB ou tem bytes nulos")
    secoes = O.parse_sections(texto) if not erros else {}
    if not erros and not any(k == "Image" and v for k, v in secoes.get("Container", [])):
        erros.append("falta [Container] com Image=")
    if not erros:
        ok, problemas = quadlet_check_text(unit, texto)
        erros += [f"quadlet: {x}" for x in problemas]
    repo = unit_repo_text(unit)
    novos = sorted(unit_risks(texto) - unit_risks(repo)) if not erros else []
    return {"errors": erros, "warnings": novos, "changed": texto.strip() != repo.strip()}


def apply_custom_unit(app, unit, texto):
    """Keeps `texto` as the person's own `.container` (None goes back to the repository's), has qh write it where systemd
    reads it, and puts the previous one back if the service no longer comes up. Runs inside a job."""
    arq = I.custom_unit_file(Path(PREFIX or Path.home()), app, f"{unit}.container")
    anterior = arq.read_text() if arq.is_file() else None

    def guardar(t):
        if t is None:
            arq.unlink(missing_ok=True)
            with contextlib.suppress(OSError):
                arq.parent.rmdir()
        else:
            arq.parent.mkdir(parents=True, exist_ok=True)
            arq.write_text(t)

    def atualizar():
        r = subprocess.run(qh(app, "--update", "--apply"), capture_output=True, text=True, cwd=ROOT, env=qh_env(None))
        print((r.stdout + r.stderr).rstrip())
        return r.returncode == 0

    ativo_antes = PREFIX or subprocess.run(["systemctl", "--user", "is-active", f"{unit}.service"], capture_output=True).returncode == 0
    guardar(texto)
    print(("  " + loc("your own .container saved")) if texto is not None else ("  " + loc("back to the repository's .container")))
    if atualizar() and (PREFIX or not ativo_antes or systemctl("is-active", f"{unit}.service")):
        return True
    print("\n" + loc("The service did not come up with this .container. Going back to the previous one:"))
    guardar(anterior)
    atualizar()
    return False


def unit_drift_diff(unit):
    """{unit, changed, diff}: the installed `.container` against what `qh --update` would write now (the repository's, or the
    person's own, rendered for the access rule the unit was installed with), as a unified diff. Empty when they agree."""
    import difflib
    p = installed_unit(unit)
    pasta = unit_pasta(unit)
    if p is None or not pasta:
        raise LookupError(loc("not installed"))
    fonte = I.Service(pasta, PREFIX).source(p.name)
    lido = I.installed_access(p, fonte)
    modo = lido[0] if lido and lido[0] else "tailnet"
    href = lido[1] if lido and lido[1] is not None else modo == "local"
    novo = I.unit_bytes(fonte, modo, href).decode("utf-8", "replace")
    linhas = list(difflib.unified_diff(p.read_text().splitlines(), novo.splitlines(), "installed", "repository", lineterm="", n=2))
    return {"unit": unit, "changed": bool(linhas), "diff": "\n".join(linhas)}


def clean_config(config):
    """The form's payload as items of the right types, or ValueError."""
    if not isinstance(config, dict):
        raise ValueError("config")
    saida = {}
    for grupo, _ in O.GROUPS:
        itens = config.get(grupo)
        if itens is None:
            continue
        if not isinstance(itens, list) or len(itens) > 200:
            raise ValueError(grupo)
        limpos = []
        for i in itens:
            if not isinstance(i, dict):
                raise ValueError(grupo)
            if i.get("opaque") or "raw" in i:
                limpos.append({"raw": str(i.get("raw", "")), "opaque": True})
            elif grupo == "ports":
                if i.get("proto") not in ("tcp", "udp"):
                    raise ValueError("proto")
                limpos.append({"bind": str(i.get("bind") or ""), "host": int(i["host"]),
                               "container": int(i["container"]), "proto": i["proto"]})
            elif grupo == "volumes":
                limpos.append({"host": str(i["host"]), "container": str(i["container"]),
                               "label": str(i.get("label") or ""), "ro": bool(i.get("ro")),
                               "extra": [str(x) for x in (i.get("extra") or [])]})
            elif grupo == "env":
                limpos.append({"key": str(i["key"]), "value": str(i.get("value", ""))})
            elif grupo == "devices":
                limpos.append({"path": str(i["path"])})
            elif grupo == "groups":
                limpos.append({"name": str(i["name"]).strip()})
            elif grupo == "sysctls":
                limpos.append({"key": str(i["key"]).strip(), "value": str(i.get("value", "")).strip()})
            else:
                limpos.append({"name": str(i["name"]).upper().removeprefix("CAP_")})
        saida[grupo] = limpos
    restart = config.get("restart")
    if restart is not None and not isinstance(restart, str):
        raise ValueError("restart")
    lim = config.get("limits")
    if lim is not None:
        if not isinstance(lim, dict) or not all(isinstance(lim.get(k, ""), str) for k in ("memory", "cpus")):
            raise ValueError("limits")
        saida["limits"] = {"memory": lim.get("memory", ""), "cpus": lim.get("cpus", "")}
    imagem = config.get("image")
    if imagem is not None:
        if not isinstance(imagem, str):
            raise ValueError("image")
        saida["image"] = imagem
    rede = config.get("network")
    if rede is not None:
        if not isinstance(rede, str):
            raise ValueError("network")
        saida["network"] = rede
    comando = config.get("command")
    if comando is not None:
        if not isinstance(comando, str):
            raise ValueError("command")
        saida["command"] = comando
    init = config.get("init")
    if init is not None:
        if not isinstance(init, bool):
            raise ValueError("init")
        saida["init"] = init
    return saida, (restart or None)


def pre_check(unit, unit_texto, texto):
    """quadlet_check for a unit that is not installed yet: a scratch tree with the rendered unit in it.

    The tree is the host's own (so units it names resolve) plus the repository's `.network` files,
    since the owner of a network may be installed in the same run."""
    import shutil
    with tempfile.TemporaryDirectory() as tmp:
        arvore = Path(tmp, "systemd")
        if systemd_dir().is_dir():
            shutil.copytree(systemd_dir(), arvore, ignore=shutil.ignore_patterns("*.tmp"))
        arvore.mkdir(exist_ok=True)
        # the drafts' own networks too (a new instance being customized: its `.container` names `<app>-net-<name>.network`, which only its folder has)
        for rede in [*app_glob("*/*.network"), *(drafts_dir().glob("*/*.network") if drafts_dir().is_dir() else [])]:
            if not any(arvore.rglob(rede.name)):
                shutil.copy(rede, arvore / rede.name)
        alvo = arvore / f"{unit}.container"
        alvo.write_text(unit_texto)
        return O.quadlet_check(arvore, alvo, texto)


def custom_plan(unit, config, pre=False):
    """{text, errors, warnings, generated, changed}: what saving would write, and whether it holds.

    The form's own rules first, then the host's Quadlet generator on a scratch copy —
    which knows the keys but not the values, so the first is not optional."""
    p, unit_texto, drop = unit_source(unit, pre)
    try:
        desejado, restart = clean_config(config)
    except (ValueError, KeyError, TypeError) as e:
        return {"text": None, "errors": [f"{loc('invalid form')}: {e}"], "warnings": [], "generated": "",
                "changed": False}
    base = O.base_of(unit_texto)
    ctx = custom_context(unit, O.merged(base, drop))
    texto, erros, avisos = O.validate_and_render(base, desejado, restart, ctx, propria=unit,
                                                 base_limits=O.limits_in(O.parse_sections(unit_texto)),
                                                 base_image=image_of(unit_texto), base_network=network_of(unit_texto),
                                                 base_command=(O.container_value(unit_texto, "Exec") or ""), base_init=O.init_of(unit_texto),
                                                 redes=set(network_choices(unit_texto, unit_pasta(unit))),
                                                 nova_rede=not pre)           # a network can be made for an installed unit; a unit not installed yet cannot
    # The network the form names that does not exist yet: made as a `.network` unit beside the others when the change is applied.
    nova_rede = None
    rede_pedida = str(desejado.get("network") or "").strip()
    if not erros and rede_pedida and rede_pedida != O.DEFAULT_NETWORK and rede_pedida not in set(network_choices(unit_texto, unit_pasta(unit))):
        nova_rede = rede_pedida
    gerado = ""
    if not erros:
        ok, mensagens, gerado = (O.quadlet_check(systemd_dir(), p, texto, extras={nova_rede: O.network_unit_text(nova_rede)} if nova_rede else None) if p is not None
                                 else pre_check(unit, unit_texto, texto))
        if ok is False:
            erros += mensagens
        elif ok is None:
            avisos.append(loc("no Quadlet generator here: only the form's own rules were checked"))
    return {"text": texto, "errors": erros, "warnings": avisos, "generated": gerado, "new_network": nova_rede,
            "changed": texto is not None, "desired": desejado, "base_text": unit_texto}


def new_volume_dirs(unit_texto, plano):
    """The host folders of volumes the person ADDED, which apply_override creates.

    Only the ones the unit did not already carry; the validation has by now
    confirmed each sits inside a permitted root, so mkdir cannot reach elsewhere."""
    antigos = {O.canon("volumes", r) for r in O.base_of(unit_texto)[0]["volumes"]}
    casa = Path(PREFIX or Path.home())
    saida = []
    for item in plano["desired"].get("volumes", []):
        if item.get("opaque") or O.render_item("volumes", item) in antigos:
            continue
        real = O.resolve_host(item["host"], casa, I.manager_var)
        if real:
            saida.append(real)
    return saida


def systemctl(*args, tempo=300):
    r = subprocess.run(["systemctl", "--user", *args], capture_output=True, text=True, timeout=tempo)
    if r.returncode and (r.stdout or r.stderr).strip():
        print((r.stderr or r.stdout).strip())
    return r.returncode == 0


# -- private image registries -----------------------------------------------------
# `podman login` for a registry that needs an account (a private GitHub, GitLab or Docker Hub image). The login lives in
# ~/.config/containers/auth.json, which Podman reads for every pull, so a unit that names a private image just works.
# The password goes in through stdin and is never read back: the list shows the host and the user only.

REGISTRY_HOST = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.-]{0,200}(:[0-9]{1,5})?$")


def registry_authfile():
    return Path(PREFIX or Path.home()) / ".config/containers/auth.json"


def registries_list():
    """[{host, user}] of the registries logged in to; never a password."""
    try:
        d = json.loads(registry_authfile().read_text())
    except (OSError, ValueError):
        return []
    saida = []
    for host, v in sorted((d.get("auths") or {}).items()):
        user = ""
        try:
            user = base64.b64decode((v or {}).get("auth", "")).decode("utf-8", "replace").partition(":")[0]
        except (ValueError, TypeError):
            pass
        saida.append({"host": host, "user": user})
    return saida


def registry_login(host, user, senha):
    """(ok, message): `podman login` with the password on stdin."""
    if not isinstance(host, str) or not REGISTRY_HOST.fullmatch(host):
        return False, loc("not a registry address (for example ghcr.io)")
    if not isinstance(user, str) or not user.strip() or len(user) > 200 or "\n" in user:
        return False, loc("the user is required")
    if not isinstance(senha, str) or not senha or len(senha) > 4000 or "\n" in senha:
        return False, loc("the password or token is required")
    arq = registry_authfile()
    arq.parent.mkdir(parents=True, exist_ok=True)
    try:
        r = subprocess.run([PODMAN, "login", "--authfile", str(arq), "-u", user.strip(), "--password-stdin", host],
                           input=senha, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as e:
        return False, f"podman login: {type(e).__name__}"
    if r.returncode != 0:
        return False, redact((r.stderr or r.stdout).strip().splitlines()[-1] if (r.stderr or r.stdout).strip() else "login failed").replace(senha, "***")
    with contextlib.suppress(OSError):
        arq.chmod(0o600)
    return True, loc("logged in")


def registry_logout(host):
    if not isinstance(host, str) or not REGISTRY_HOST.fullmatch(host):
        return False, loc("not a registry address (for example ghcr.io)")
    r = subprocess.run([PODMAN, "logout", "--authfile", str(registry_authfile()), host], capture_output=True, text=True, timeout=30)
    return r.returncode == 0, (r.stderr or r.stdout).strip().splitlines()[-1] if (r.stderr or r.stdout).strip() else ""


# -- changes saved but not applied yet -----------------------------------------
# "Save" writes the drop-in and stops there; the container keeps running as it was until the person applies.
# What the file held before the first unapplied save is kept, so applying can go back if the service does not come up
# and discarding can restore it.

def pending_file():
    return Path(PREFIX or Path.home()) / ".local/share/quadlet-homelab/store-pending.json"


def pending_all():
    try:
        d = json.loads(pending_file().read_text())
    except (OSError, ValueError):
        return {}
    return d if isinstance(d, dict) else {}


def pending_write(d):
    f = pending_file()
    if not d:
        f.unlink(missing_ok=True)
        return
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(d))


def pending_mark(unit, kind, anterior):
    """Notes that `kind` ("form" or "dropin") of `unit` was saved without being applied; the first previous text is the one kept."""
    d = pending_all()
    u = d.setdefault(unit, {})
    u.setdefault(kind, {"previous": anterior})
    pending_write(d)


def pending_clear(unit):
    d = pending_all()
    if d.pop(unit, None) is not None:
        pending_write(d)


def mark_pending(cat):
    """Adds `pending` to each installed unit of the catalog that has saved changes not applied yet."""
    d = pending_all()
    if not d:
        return cat
    for app in cat.get("apps", []):
        for u in app.get("units", []):
            if u.get("unit") in d or u.get("name") in d:
                u["pending"] = True
    return cat


def pending_restore(unit, info):
    """Puts back what the files held before the unapplied saves."""
    p = installed_unit(unit)
    if p is None:
        return
    if "form" in info:
        anterior = info["form"]["previous"]
        if anterior is None:
            O.remove_override(p)
        else:
            O.write_override(p, anterior)
    if "dropin" in info:
        arq = custom_dropin_path(unit)
        anterior = info["dropin"]["previous"]
        if arq is not None:
            if anterior is None:
                arq.unlink(missing_ok=True)
            else:
                arq.parent.mkdir(parents=True, exist_ok=True)
                arq.write_text(anterior)


def apply_pending(unit):
    """Applies what was saved: reload and restart, and goes back to what the files held before if the service does not come up.
    Runs inside a job."""
    info = pending_all().get(unit)
    if not info:
        print("  " + loc("nothing waiting to be applied"))
        return True
    if PREFIX:
        print(f"  ({loc('sandbox, not executed')}: systemctl --user daemon-reload; try-restart {unit})")
        pending_clear(unit)
        return True
    if systemctl("daemon-reload", tempo=60) and systemctl("try-restart", unit):
        print("  " + loc("restarted — it came up"))
        pending_clear(unit)
        return True
    print("\n" + loc("The service did not come up with these changes. Going back to the previous ones:"))
    log = subprocess.run(["journalctl", "--user", "-u", f"{unit}.service", "-n", "12", "--no-pager", "-o", "cat"],
                         capture_output=True, text=True).stdout
    print(log.rstrip())
    pending_restore(unit, info)
    pending_clear(unit)
    systemctl("daemon-reload", tempo=60)
    ok = systemctl("try-restart", unit)
    print("  " + (loc("back as it was, and running") if ok else loc("back as it was, but it still does not start")))
    return False


def discard_pending(unit):
    """Throws away what was saved and not applied. Runs inside a job."""
    info = pending_all().get(unit)
    if not info:
        print("  " + loc("nothing waiting to be applied"))
        return True
    pending_restore(unit, info)
    pending_clear(unit)
    if not PREFIX:
        systemctl("daemon-reload", tempo=60)
    print("  " + loc("saved changes discarded"))
    return True


def apply_override(unit, texto, novos_volumes=(), nova_rede=None, defer=False):
    """Writes (or removes) the drop-in, reloads, restarts — and goes back if the service does not come up.

    A volume that does not exist, a port the app refuses: the person would be left
    with a broken service and a form. Instead the previous state is restored and the
    reason is printed. Runs inside a job, so print() is the job's output."""
    p = installed_unit(unit)
    anterior = O.read_override(p)
    criada = None
    if nova_rede and texto is not None:
        arq = systemd_dir() / nova_rede
        if not arq.exists():
            arq.write_text(O.network_unit_text(nova_rede))
            criada = arq
            print(f"  {loc('network created')}: {arq}")
    for pasta in novos_volumes:
        Path(pasta).mkdir(parents=True, exist_ok=True)
        print(f"  mkdir -p {pasta}")
    if texto is None:
        O.remove_override(p)
        print("  " + loc("customization removed"))
    else:
        O.write_override(p, texto)
        print(f"  {loc('written')}: {O.dropin_path(p)}")
    if defer:
        pending_mark(unit, "form", anterior)
        print("  " + loc("saved, not applied: the container keeps running as it was until you apply"))
        return True
    if PREFIX:
        print(f"  ({loc('sandbox, not executed')}: systemctl --user daemon-reload; try-restart {unit})")
        return True
    if systemctl("daemon-reload", tempo=60) and systemctl("try-restart", unit):
        print("  " + loc("restarted — it came up"))
        pending_clear(unit)
        return True
    print("\n" + loc("The service did not come up with this customization. Going back to the previous one:"))
    log = subprocess.run(["journalctl", "--user", "-u", f"{unit}.service", "-n", "12", "--no-pager", "-o", "cat"],
                         capture_output=True, text=True).stdout
    print(log.rstrip())
    if anterior is None:
        O.remove_override(p)
    else:
        O.write_override(p, anterior)
    if criada is not None:                     # the network made for this change goes too
        criada.unlink(missing_ok=True)
    systemctl("daemon-reload", tempo=60)
    ok = systemctl("try-restart", unit)
    print("  " + (loc("back as it was, and running") if ok else loc("back as it was, but it still does not start")))
    return False


# -- the .env of a service ------------------------------------------------------

SENSIVEL = re.compile(r"PASS|SECRET|TOKEN|KEY|CREDENTIAL|AUTH", re.I)


def env_files(app):
    """The .env files this service reads that exist on the host, by name."""
    s = I.Service(app, PREFIX)
    return s, {Path(p).name: Path(p) for p in s.env_files() if Path(p).is_file()}


def env_view(app):
    """[{file, units, entries}]: what the form edits, from the installed files."""
    s, arquivos = env_files(app)
    saida = []
    for nome, f in arquivos.items():
        usam = [u.stem for u in s.units if u.suffix == ".container"
                and f in {Path(s._expand(v)) for k, v in I.directives_of(u) if k == "EnvironmentFile"}]
        entradas = I.parse_env(f.read_text())
        for e in entradas:
            e["sensitive"] = bool(SENSIVEL.search(e["key"])) or e["type"] == "password"
            if e["type"] == "bool":
                e["bool"] = list(qhui.bool_pair(e["value"]))     # what the checkbox writes: (on, off)
        saida.append({"file": nome, "units": usam, "entries": entradas})
    return saida


def env_check(app, nome, mudar, desligar):
    """The file to edit, or ValueError saying why the request is refused.

    Only keys the file already names (active or commented) are accepted: the
    form edits the app's settings, it does not add lines to a file the unit
    feeds straight into a container. Values are one line, because a newline
    would be a second setting.
    """
    f = env_files(app)[1].get(nome)
    if f is None:
        raise ValueError(loc("unknown file"))
    tipos = {e["key"]: e["type"] for e in I.parse_env(f.read_text())}
    conhecidas = set(tipos)
    for k, v in mudar.items():
        if k not in conhecidas or not isinstance(v, str) or "\n" in v or "\r" in v:
            raise ValueError(f"{k}: " + loc("not a setting of this file, or not a single line"))
        if qhui.env_value_problem(tipos[k], v):
            raise ValueError(f"{k}: " + loc("not a valid value for the type") + f" {tipos[k]}")
    for k in desligar:
        if k not in conhecidas:
            raise ValueError(f"{k}: " + loc("not a setting of this file, or not a single line"))
    return f


ENV_TEXT_MAX = 64 * 1024
ENV_TEXT_LINE = re.compile(r"^(?:\s*(?:#.*)?|[A-Za-z_][A-Za-z0-9_]{0,63}=[^\x00]*)$")


def env_text_check(texto):
    """[message] of what is wrong with the text of a .env: a line that is not a comment, blank or KEY=value."""
    if not isinstance(texto, str):
        return [loc("the text is required")]
    if len(texto.encode()) > ENV_TEXT_MAX or "\x00" in texto:
        return [loc("the text passes 64 KB or has null bytes")]
    return [f"{loc('line')} {n}: {loc('use KEY=value, a comment starting with # or a blank line')}"
            for n, linha in enumerate(texto.splitlines(), 1) if not ENV_TEXT_LINE.match(linha)][:10]


def env_raw_save(app, nome, texto):
    """Writes the whole text into one .env, keeping a .bak of what it was. Runs inside a job."""
    f = env_files(app)[1].get(nome)
    if f is None:
        raise ValueError(loc("unknown file"))
    erros = env_text_check(texto)
    if erros:
        raise ValueError("; ".join(erros))
    bak = f.with_name(f.name + ".bak")
    fd = os.open(bak, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        fh.write(f.read_text())
    modo = f.stat().st_mode & 0o777
    f.write_text(texto if texto.endswith("\n") or not texto else texto + "\n")
    f.chmod(modo)
    print("  " + loc("the .env was written as text"))


def env_save(app, nome, mudar, desligar):
    """Writes the form's changes into one .env, keeping a .bak of what it was."""
    f = env_check(app, nome, mudar, desligar)
    bak = f.with_name(f.name + ".bak")
    fd = os.open(bak, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        fh.write(f.read_text())
    for k, v in mudar.items():
        I.set_env_value(f, k, v)
        print(f"  {k}: " + loc("set"))
    for k in desligar:
        if k not in mudar:
            I.unset_env_value(f, k)
            print(f"  {k}: " + loc("turned off"))



# -- resources: CPU, memory, disk ------------------------------------------------

STATS = {"t": None, "raw": None, "result": None}
STATS_LOCK, DISK = threading.Lock(), {}
DISK_TTL = 600
NOMES = {}                  # container name -> unit, built once from the repository


def parse_cgroup(texto):
    """The cgroup v2 path in /proc/<pid>/cgroup (`0::/path`), or None (v1, or none)."""
    for linha in texto.splitlines():
        if linha.startswith("0::"):
            return linha[3:].strip() or None
    return None


def vm_rss(pid):
    """Resident memory of a process in bytes, 0 if it is gone or unreadable."""
    try:
        for linha in Path(f"/proc/{pid}/status").read_text().splitlines():
            if linha.startswith("VmRSS:"):
                return int(linha.split()[1]) * 1024
    except (OSError, ValueError):
        pass
    return 0


def cgroup_usage(caminho):
    """(resident bytes, cpu microseconds) of a cgroup and everything under it.

    Read from /proc and cgroupfs because `podman stats` answers 0B for memory
    here: rootless, the memory controller is not delegated to the user's
    cgroup. RSS counts a page shared between a container's processes once per
    process, so it can read high for a multi-process app; it is a size to
    compare, not an accounting.
    """
    base = Path("/sys/fs/cgroup") / caminho.lstrip("/")
    rss = 0
    for pasta, _, arquivos in os.walk(base):
        if "cgroup.procs" in arquivos:
            try:
                rss += sum(vm_rss(p) for p in Path(pasta, "cgroup.procs").read_text().split())
            except OSError:
                pass
    cpu = 0
    try:
        for linha in (base / "cpu.stat").read_text().splitlines():
            if linha.startswith("usage_usec"):
                cpu = int(linha.split()[1])
    except (OSError, ValueError):
        pass
    return rss, cpu


def container_units():
    if not NOMES:
        for u in app_glob("*/*.container"):
            NOMES[I.container_name(u)] = u.stem
    return NOMES


def parse_net_dev(texto):
    """(received, sent) bytes from the text of /proc/<pid>/net/dev, every interface but the loopback."""
    rx = tx = 0
    try:
        for linha in texto.splitlines()[2:]:
            nome, _, resto = linha.partition(":")
            c = resto.split()
            if nome.strip() != "lo" and len(c) >= 9:
                rx += int(c[0])
                tx += int(c[8])
    except ValueError:
        pass
    return rx, tx


def net_bytes(pid):
    """(received, sent) bytes of a container's network namespace."""
    try:
        return parse_net_dev(Path(f"/proc/{pid}/net/dev").read_text())
    except OSError:
        return 0, 0


def sample():
    """{container name: (resident bytes, cpu usec, received bytes, sent bytes)} for the containers running now."""
    saida = {}
    containers = []
    for args in I.podman_engines():                 # the default engine and any engine of its own an app runs in (umbrel)
        try:
            containers += json.loads(I.run_read(["podman", *args, "ps", "--format", "json"]) or "[]")
        except ValueError:
            if not args:
                return saida
    for c in containers:
        try:
            cg = parse_cgroup(Path(f"/proc/{c['Pid']}/cgroup").read_text())
        except (OSError, KeyError):
            continue
        if cg and c.get("Names"):
            saida[c["Names"][0]] = (*cgroup_usage(cg), *net_bytes(c["Pid"]))
    return saida


def stats():
    """{unit: {cpu, mem}}: CPU as percent of one core over the last interval, memory in bytes.

    CPU is a rate, so it takes two readings: the first call waits a second for
    the second one, and later calls reuse the reading the previous call left.
    A call within 3 seconds of the last gets the same answer — several open
    pages must not make the host read /proc for each of them.
    """
    if PREFIX:
        return {}
    with STATS_LOCK:
        agora = time.time()
        if STATS["result"] is not None and agora - STATS["t"] < 3:
            return STATS["result"]
        antes, ta = STATS["raw"], STATS["t"]
        if antes is None:
            antes, ta = sample(), time.time()
            time.sleep(1.0)
        raw, tb = sample(), time.time()
        nomes, resultado = container_units(), {}
        for nome, (rss, usec, rx, tx) in raw.items():
            unit = nomes.get(nome)
            if not unit:
                continue
            dt = max(tb - ta, 0.001)
            cpu = (usec - antes[nome][1]) / (dt * 1e6) * 100 if nome in antes else 0.0
            rx_bps = max(rx - antes[nome][2], 0) / dt if nome in antes else 0.0
            tx_bps = max(tx - antes[nome][3], 0) / dt if nome in antes else 0.0
            resultado[unit] = {"cpu": round(max(cpu, 0.0), 1), "mem": rss, "rx": round(rx_bps), "tx": round(tx_bps)}
        STATS.update(t=tb, raw=raw, result=resultado)
        return resultado


def resources_survey():
    """Unused images, networks and volumes. A sandbox has no podman of its own, so it reports none
    (unless a stand-in is named in QH_PODMAN, which is how the tests exercise it)."""
    if PREFIX and "QH_PODMAN" not in os.environ:
        return {"images": [], "networks": [], "volumes": [], "reclaimable": 0}
    return resources.survey(Path(PREFIX or Path.home()))


# -- files: the folders of the apps ------------------------------------------------------------

def files_roots(app):
    """{name: absolute path} of the directories under .../volumes/ the app's units use, or None when it is not installed."""
    if not service_dir(app):
        return None
    sv = I.Service(app, PREFIX)
    return {Path(r).name: r for r in sv.volume_roots()} if sv.installed() else None


def files_user_roots():
    """{"@VAR": path}: the folders the person chose for what the apps share (the media root, the recordings), read
    from the systemd variables the installed apps' `Volume=` lines use. Only folders that exist."""
    saida = {}
    for p in sorted(I.APPS.iterdir()):
        if not p.is_dir() or files_roots(p.name) is None:
            continue
        for caminho, _ in I.Service(p.name, PREFIX).volumes():
            for nome in re.findall(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}", caminho):
                valor = I.manager_var(nome)
                proibido = os.path.realpath(Path(PREFIX or Path.home()) / FILES_NEVER)
                if valor and Path(valor).is_dir() and not (os.path.realpath(valor) + os.sep).startswith(proibido + os.sep) \
                        and not proibido.startswith(os.path.realpath(valor) + os.sep) and os.path.realpath(valor) != proibido:
                    saida["@" + nome] = valor
    return saida


FILES_RO = {"@systemd": ".config/containers/systemd", "@env": ".config/containers/env"}     # to look at, never to change
FILES_NEVER = ".config/containers/secrets"          # not reachable by any root: the secrets are one file each, in the clear


def files_fixed_roots():
    """{"@systemd": path, "@env": path}: the units and the .env files, read only. A root that is or holds `secrets/` is
    refused outright, whatever it is called."""
    base = Path(PREFIX or Path.home())
    proibido = os.path.realpath(base / FILES_NEVER)
    saida = {}
    for nome, rel in FILES_RO.items():
        caminho = base / rel
        real = os.path.realpath(caminho)
        if caminho.is_dir() and real != proibido and not real.startswith(proibido + os.sep) and not proibido.startswith(real + os.sep):
            saida[nome] = str(caminho)
    return saida


def files_writable(path):
    """False for the read-only roots; the panel and the server both ask."""
    partes = [x for x in (path or "").split("/") if x]
    return bool(partes) and partes[0] not in FILES_RO


def files_apps():
    """The installed apps that keep data under volumes/, then the folders of the person's own, by name."""
    return sorted(p.name for p in I.APPS.iterdir() if p.is_dir() and files_roots(p.name)) + sorted(files_user_roots()) + sorted(files_fixed_roots())


def files_split(path):
    """(app, root path, rest) for "app/volume/sub/dir"; (app, None, "") for "app"; (None, None, "") for the top.

    "@NAME" is a folder of the person's own (the media root): its path is the root, with no volume level.
    Raises hostctl.FsError for what does not exist."""
    partes = [x for x in (path or "").split("/") if x]
    if not partes:
        return None, None, ""
    if partes[0].startswith("@"):
        dono = files_fixed_roots().get(partes[0]) or files_user_roots().get(partes[0])
        if dono is None:
            raise hostctl.FsError(404, "unknown folder")
        return partes[0], dono, "/".join(partes[1:])
    roots = files_roots(partes[0])
    if roots is None:
        raise hostctl.FsError(404, "unknown app")
    if len(partes) == 1:
        return partes[0], None, ""
    if partes[1] not in roots:
        raise hostctl.FsError(404, "unknown volume")
    return partes[0], roots[partes[1]], "/".join(partes[2:])


def files_run(op, root, rel, *extra):
    """The operation of hostctl on `root`/`rel`: inside `podman unshare` on a host (a container's files belong to a
    subuid the user cannot read from outside), in this process in a sandbox. Returns (rc, stdout bytes, stderr)."""
    if PREFIX or not shutil.which("podman"):
        raise RuntimeError("direct")
    r = subprocess.run(["podman", "unshare", "python3", str(Path(hostctl.__file__).resolve()), op, root, rel, *map(str, extra)],
                       capture_output=True, timeout=600)
    return r.returncode, r.stdout, r.stderr.decode(errors="replace")


def files_exec(op, root, rel, *extra):
    """A change to a folder, by hostctl in `podman unshare` (or in this process in a sandbox): the answer dict."""
    try:
        rc, out, err = files_run(op, root, rel, *extra)
    except RuntimeError:
        fn = {"fs-mkdir": hostctl.fs_mkdir, "fs-rename": hostctl.fs_rename, "fs-delete": hostctl.fs_delete,
              "fs-copy": hostctl.fs_copy, "fs-move": hostctl.fs_move}[op]
        return fn(root, rel, *extra)
    d = json.loads(out or b"{}")
    if "error" in d:
        raise hostctl.FsError(d["code"], d["error"])
    return d


def files_change(d):
    """One change asked by the panel ({op, path, name | to}), refused when it leaves the app's folders."""
    op, path = d.get("op"), d.get("path", "")
    if not files_writable(path) or (op in ("copy", "move") and not files_writable(d.get("to", ""))):
        raise hostctl.FsError(403, "read only")
    app, root, rel = files_split(path)
    if root is None:
        raise hostctl.FsError(400, "choose a folder")
    # What an app has open is not taken out from under it: stop it from the panel first (copying and sending files in stays allowed).
    if op in ("delete", "move", "rename") and files_app_running(app):
        raise hostctl.FsError(409, "app running")
    if op == "mkdir":
        return files_exec("fs-mkdir", root, rel, str(d.get("name", "")))
    if op == "rename":
        return files_exec("fs-rename", root, rel, str(d.get("name", "")))
    if op == "delete":
        return files_exec("fs-delete", root, rel)
    if op in ("copy", "move"):
        _, droot, drel = files_split(d.get("to", ""))
        if droot is None:
            raise hostctl.FsError(400, "choose a folder")
        return files_exec("fs-" + op, root, rel, droot, drel)
    raise hostctl.FsError(400, "operation")


def files_list(path):
    app, root, rel = files_split(path)
    if app is None:
        return {"entries": [{"name": a, "type": "dir", "size": None, "mtime": None} for a in files_apps()], "truncated": False}
    if root is None:
        return {"entries": [{"name": n, "type": "dir", "size": None, "mtime": None} for n in sorted(files_roots(app))], "truncated": False}
    try:
        rc, out, err = files_run("fs-ls", root, rel)
    except RuntimeError:
        return {**hostctl.fs_list(root, rel), "limits": files_limits(root), "running": files_app_running(app)}
    d = json.loads(out or b"{}")
    if "error" in d:
        raise hostctl.FsError(d["code"], d["error"])
    return {**d, "limits": files_limits(root), "running": files_app_running(app)}


FILES_UPLOAD_MAX = int(os.environ.get("QH_FILES_UPLOAD_MAX") or 8 << 30)      # bytes of one uploaded file
FILES_RESERVE = 512 << 20                                                       # free space an upload never takes


def files_limits(root):
    """{"upload_max", "free"}: the biggest file the panel takes, and what the disk under the folder has left after the reserve."""
    try:
        livre = max(shutil.disk_usage(root).free - FILES_RESERVE, 0)
    except OSError:
        livre = None
    return {"upload_max": FILES_UPLOAD_MAX, "free": livre}


def files_check_upload(root, n):
    """FsError for an upload that is over the limit or would eat the disk, before a byte is read."""
    lim = files_limits(root)
    if n > lim["upload_max"]:
        raise hostctl.FsError(413, "too big")
    if lim["free"] is not None and n > lim["free"]:
        raise hostctl.FsError(507, "disk full")


def files_app_running(app):
    """True when a unit of the app is running: its data is open, and a file taken from under it breaks it."""
    if not app or app.startswith("@") or not service_dir(app):
        return False
    if "QH_FILES_RUNNING" in os.environ:                          # the tests, which have no systemd
        return app in os.environ["QH_FILES_RUNNING"].split(",")
    if PREFIX:
        return False
    return any(subprocess.run(["systemctl", "--user", "is-active", "--quiet", f"{u.stem}.service"]).returncode == 0
               for u in I.Service(app, PREFIX).units if u.suffix == ".container")


def files_find(path, q):
    """{"entries": [{path, name, type, ...}], "truncated"}: a name search under a folder; at an app's level, across its volumes."""
    app, root, rel = files_split(path)
    if app is None:
        raise hostctl.FsError(400, "choose a folder")
    q = (q or "").strip()
    if root is None:
        achados, cortado = [], False
        for nome, raiz in sorted((files_roots(app) or {}).items()):
            d = files_find(f"{app}/{nome}", q)
            achados += [{**e, "path": f"{nome}/{e['path']}"} for e in d["entries"]]
            cortado = cortado or d["truncated"]
        return {"entries": achados[:hostctl.FIND_MAX], "truncated": cortado or len(achados) > hostctl.FIND_MAX}
    try:
        rc, out, err = files_run("fs-find", root, rel, q)
    except RuntimeError:
        return hostctl.fs_find(root, rel, q)
    d = json.loads(out or b"{}")
    if "error" in d:
        raise hostctl.FsError(d["code"], d["error"])
    return d


def files_preview(path):
    app, root, rel = files_split(path)
    if root is None:
        raise hostctl.FsError(400, "not a file")
    try:
        rc, out, err = files_run("fs-preview", root, rel)
    except RuntimeError:
        return hostctl.fs_preview(root, rel)
    d = json.loads(out or b"{}")
    if "error" in d:
        raise hostctl.FsError(d["code"], d["error"])
    return d


# -- what Podman says: health, what really runs, the images -----------------------------------------------------

def inspect_unit(unit):
    """`podman inspect` of the container of `unit`, or None when there is none (not running, or a sandbox)."""
    if PREFIX and "QH_PODMAN" not in os.environ:
        return None
    caminho = next(app_glob(f"*/{unit}.container"), None)
    if caminho is None:
        return None
    rc, out, _ = ctrinfo.podman("inspect", I.container_name(caminho))
    if rc != 0:
        return None
    try:
        return (json.loads(out) or [None])[0]
    except ValueError:
        return None


def health_state(unit):
    raw = inspect_unit(unit)
    if raw is None:
        return {"status": "none", "streak": 0, "runs": [], "config": {}, "running": False}
    return ctrinfo.health_view(raw)


def health_run(unit):
    """Runs the probe now, as the container's own `podman healthcheck run`. (rc, state after) ; rc 0 is healthy."""
    caminho = next(app_glob(f"*/{unit}.container"), None)
    rc, out, err = ctrinfo.podman("healthcheck", "run", I.container_name(caminho), timeout=60)
    return rc, (out or err).strip(), health_state(unit)


def runtime_state(unit, reveal=False):
    raw = inspect_unit(unit)
    if raw is None:
        return None
    p = installed_unit(unit)
    texto = p.read_text() if p is not None else next(app_glob(f"*/{unit}.container")).read_text()
    return ctrinfo.runtime_view(raw, ctrinfo.secret_env_keys(texto), reveal)


def images_state():
    """Every image on the disk: size, which apps use it, build date, version labels, and whether it can go. Kept 5 s."""
    if PREFIX and "QH_PODMAN" not in os.environ:
        return []
    return cached("images", 5, _images_state)


def _images_state():
    casa = Path(PREFIX or Path.home())
    nomes, digests = resources.wanted_images(casa)
    unidades = container_units()
    def de(nome):
        u = unidades.get(nome)
        return {"unit": u, "app": unit_pasta(u)} if u else None
    vistas = ctrinfo.image_views(resources.podman_json("images"), resources.podman_json("ps", "-a"), nomes, digests, resources.normalize,
                                 lambda n: (de(n) or {}).get("unit"))
    for im in vistas:
        for u in im["used_by"]:
            u["app"] = unit_pasta(u["unit"]) if u["unit"] else None
    return vistas


def sandboxes_state():
    """What the Sandboxes page shows: whether the `krun` handler is here, the kits (with which credential is kept for each) and the sandboxes that
    exist (state, mode, workspace, the hosts their gateway lets a tunnel reach)."""
    casa = Path(PREFIX) if PREFIX else Path.home()
    kits = []
    for k in SBX.kits():
        try:
            d = SBX.load_kit(k)
        except ValueError:
            continue
        kept = {e: (casa / ".config/containers/secrets/sandbox" / f"{SBX.secret_name(k, e)}.txt").is_file() for e in d["credential"]["envs"]}
        kits.append({"name": k, "title": d["title"], "description": d["description"], "agent": d["agent"]["version"], "model": d["model"], "cli": d["agent"]["cli"], "resources": d["resources"],
                     "credential": {"envs": d["credential"]["envs"], "default": d["credential"]["default"], "kept": kept}, "egress": d["egress"]["default"]})
    caixas = []
    for n, r in sorted(SBX.load_record(casa).items()):
        estado = "-"
        if not PREFIX:
            try:
                estado = subprocess.run(["systemctl", "--user", "is-active", f"sandbox-{n}"], capture_output=True, text=True, timeout=10).stdout.strip() or "inactive"
            except (OSError, subprocess.SubprocessError):
                estado = "unknown"
        arq = SBX.paths(casa, n)["egress"]
        egress = [l.strip() for l in arq.read_text().splitlines() if l.strip()] if arq.is_file() else []
        caixas.append({"name": n, "kit": r.get("kit"), "agent": r.get("agent"), "mode": r.get("mode"), "state": estado, "workspace": r.get("workspace"),
                       "cpus": r.get("cpus"), "ram_mib": r.get("ram_mib"), "egress": egress, "clone": (r.get("clone") or {}).get("source"), "engine": bool(r.get("engine")),
                       "mcp": [{"name": a, "url": m.get("url"), "tools": m.get("tools"), "token": bool(m.get("token")), "local": (m.get("stdio") or {}).get("image")} for a, m in sorted((r.get("mcp") or {}).items())]})
    return {"krun": bool(shutil.which("krun") or Path("/usr/bin/krun").exists()), "kits": kits, "sandboxes": caixas, "prefix": bool(PREFIX)}


def containers_state():
    """Every container of the host, the repository's and the others, for the Storage page. Kept 5 s: three pages read it."""
    if PREFIX and "QH_PODMAN" not in os.environ:
        return []
    return cached("containers", 5, lambda: ctrinfo.container_views(resources.podman_json("ps", "-a"), lambda n: container_units().get(n)))


def volumes_state():
    if PREFIX and "QH_PODMAN" not in os.environ:
        return []

    def ler():
        soltos = {v["Name"] for v in resources.podman_json("volume", "ls", "--filter", "dangling=true")}
        return ctrinfo.volume_views(resources.podman_json("volume", "ls"), soltos)
    return cached("volumes", 5, ler)


def container_action(nome, acao):
    """start, stop or remove a container that is NOT one of the repository's. Runs inside a job.

    The panel acts on what it does not own only on a person's explicit request, and never removes one that is running."""
    invalidate_caches()               # fresh: the state of a container is what decides whether it may be removed
    alvo = next((c for c in containers_state() if c["name"] == nome), None)
    if alvo is None:
        print(loc("unknown container"))
        return False
    if alvo["origin"] == "qh":
        print(loc("this container belongs to an app: use the app's controls"))
        return False
    if acao == "remove" and alvo["state"] == "running":
        print(loc("stop it first"))
        return False
    rc, out, err = ctrinfo.podman({"start": "start", "stop": "stop", "remove": "rm"}[acao], nome, timeout=120)
    print((out or err).strip() or "ok")
    return rc == 0


def image_history(iid):
    rc, out, err = ctrinfo.podman("image", "history", "--format", "json", iid)
    if rc != 0:
        raise LookupError(err.strip() or "history")
    return ctrinfo.history_view(json.loads(out or "[]"))


def image_remove(iid):
    """Removes one image that nothing uses and no installed unit asks for. Runs inside a job."""
    invalidate_caches()               # what a destructive step checks is read fresh, never from the short cache
    alvo = next((i for i in images_state() if i["id"] == iid), None)
    if alvo is None or not alvo["removable"]:
        print(loc("this image is in use or an installed unit asks for it: not removed"))
        return False
    rc, out, err = ctrinfo.podman("rmi", "--force", iid, timeout=120)
    print((out or err).strip())
    return rc == 0


def force_unit(unit, restart):
    """A container that does not answer to the stop: `podman kill` first, then the unit is stopped (stays so after a reboot, as
    the Stop button does) or restarted. Runs inside a job."""
    caminho = next(app_glob(f"*/{unit}.container"))
    nome = I.container_name(caminho)
    if PREFIX:
        print(f"({loc('sandbox, not executed')}: podman kill {nome}; systemctl --user {'restart' if restart else 'mask --now'} {unit})")
        return True
    rc, out, err = ctrinfo.podman("kill", nome)
    print((f"podman kill {nome}: " + ((out or err).strip() or "ok")))
    if restart:
        if I.unit_masked(Path.home(), unit):
            systemctl("unmask", unit)
        return systemctl("restart", unit)
    return systemctl("mask", "--now", unit)


USAGE, USAGE_LOCK, USAGE_TTL = {"at": 0.0, "apps": []}, threading.Lock(), 300


def disk_usage(refresh=False):
    """What each installed app's data takes on disk, largest first, kept five minutes (walking a library is slow).

    Only the directories under .../volumes/ the unit names: a shared root such as `${MEDIA_DATA_DIR}` is the
    person's own folder, not the app's."""
    with USAGE_LOCK:
        if not refresh and USAGE["at"] and time.time() - USAGE["at"] < USAGE_TTL:
            return USAGE
        roots = {}
        for p in sorted(I.APPS.iterdir()):
            if p.is_dir():
                s = I.Service(p.name, PREFIX)
                if s.installed() and s.volume_roots():
                    roots[p.name] = s.volume_roots()
        USAGE.update(at=time.time(), apps=hostctl.usage(roots, unshare=False if PREFIX else None))
        return USAGE


class _SandboxSystemd:
    """The part of systemd a scheduled power action needs, for a sandbox that must not touch the machine."""

    def __init__(self, base):
        self.base = base

    def __call__(self, cmd, **kw):
        class R:
            stdout, returncode = "", 0
        r = R()
        if cmd[:3] == ["systemctl", "--user", "is-active"]:
            r.stdout = "active\n" if hostctl.state_file(self.base).exists() else "inactive\n"
        return r


def power_run():
    return _SandboxSystemd(PREFIX) if PREFIX else hostctl._run


HOST_PREV, HOST_LOCK = {}, threading.Lock()       # the last reading of CPU and network, for the rates
VIRTUAL_NICS = ("lo", "veth", "podman", "cni", "br-", "docker", "tailscale", "virbr")



# -- ports: which are taken before an install says "address already in use" ------------------------------------------

def listening_ports(proc="/proc"):
    """{port} listening on this host (TCP in LISTEN, UDP bound), from /proc/net: what a new bind would collide with."""
    saida = set()
    for arq, tcp in (("tcp", True), ("tcp6", True), ("udp", False), ("udp6", False)):
        try:
            linhas = Path(proc, "net", arq).read_text().splitlines()[1:]
        except OSError:
            continue
        for l in linhas:
            c = l.split()
            if len(c) > 3 and (c[3] == "0A" or not tcp):          # 0A: TCP_LISTEN
                try:
                    porta = int(c[1].rpartition(":")[2], 16)
                except ValueError:
                    continue
                if porta:
                    saida.add(porta)
    return saida


def ports_check(app, proc="/proc"):
    """What the host ports `app` would publish are up against: [{unit, host, container, proto, taken_by}], and the next free port for each.

    The ports are the ones its units publish with the access rule applied (with the tailnet only, the web port is not published, so it
    cannot collide). A port is taken when something listens on it, or when another app's unit publishes it; the app's own, already
    installed, does not count against it."""
    s = I.Service(app, PREFIX)
    home = Path(PREFIX or Path.home())
    modo, href = I.effective_access(s)
    meus, saida = set(), []
    for u in s.units:
        if u.suffix != ".container":
            continue
        texto = I.unit_bytes(u, modo, href).decode(errors="replace")
        for v in I.instances.directive_values(texto, "PublishPort"):
            m = I.instances.PORT.match(v)
            if m:
                meus.add(int(m.group(2)))
                saida.append({"unit": u.stem, "host": int(m.group(2)), "container": int(m.group(3)), "proto": (m.group(4) or "/tcp").lstrip("/")})
    if not saida:
        return {"ports": [], "conflicts": []}
    donos = {}
    for outra in app_glob("*/*.container"):
        dono = outra.parent.name
        if dono == app or not I.Service(dono, PREFIX).installed():
            continue
        for v in I.instances.directive_values(outra.read_text(), "PublishPort"):
            m = I.instances.PORT.match(v)
            if m:
                donos.setdefault(int(m.group(2)), dono)
    escuta = listening_ports(proc)
    if I.Service(app, PREFIX).installed():
        # its own ports are listening now, by itself: only what someone else holds is a conflict
        escuta -= meus
    tomadas = set(donos) | escuta
    conflitos = []
    for p in saida:
        if p["host"] in tomadas:
            livre = I.instances.next_port(p["host"], tomadas | meus, lambda x: x not in tomadas)
            conflitos.append({**p, "taken_by": donos.get(p["host"]), "suggest": livre})
    return {"ports": saida, "conflicts": conflitos}



STACK = {"at": 0.0, "out": None}


def stack_counts(df, ps):
    """{containers, running, stopped, images, images_unused, volumes}: what Podman holds, from `system df` and `ps -a` (JSON, already parsed)."""
    por_tipo = {x.get("Type"): x for x in df or []}
    estados = [c.get("State") for c in ps or []]
    return {"containers": len(estados), "running": estados.count("running"), "stopped": sum(1 for e in estados if e != "running"),
            "images": (por_tipo.get("Images") or {}).get("Total"), "images_in_use": (por_tipo.get("Images") or {}).get("Active"),
            "volumes": (por_tipo.get("Local Volumes") or {}).get("Total")}


def stack():
    """What the Podman of this user holds, for the Metrics page: cached for half a minute (it is a few `podman` calls)."""
    if PREFIX:
        return None
    if STACK["out"] is not None and time.time() - STACK["at"] < 30:
        return STACK["out"]
    try:
        rc1, df, _ = ctrinfo.podman("system", "df", "--format", "json", timeout=20)
        rc2, ps, _ = ctrinfo.podman("ps", "-a", "--format", "json", timeout=20)
        saida = stack_counts(json.loads(df) if rc1 == 0 and df.strip() else [], json.loads(ps) if rc2 == 0 and ps.strip() else [])
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None
    STACK.update(at=time.time(), out=saida)
    return saida


NET_FS = ("nfs", "nfs4", "cifs", "smb3", "smbfs", "sshfs", "fuse.sshfs", "9p", "ceph", "glusterfs")
REAL_FS = ("btrfs", "ext4", "ext3", "ext2", "xfs", "f2fs", "vfat", "exfat", "ntfs", "ntfs3", "zfs", "iso9660", "udf")


def disks_summary(proc="/proc", sys_="/sys"):
    """The disks of the host, read only: what /sys says of each block device (size, model, USB or not,
    removable) with its partitions, and for each one the mount point and the free space when it is mounted.
    Also the network shares mounted (NFS, SMB). Nothing is written and no command runs."""
    def ler(caminho):
        try:
            return Path(caminho).read_text().strip()
        except OSError:
            return ""
    montagens = {}
    redes = []
    for l in ler(f"{proc}/mounts").splitlines():
        c = l.split()
        if len(c) < 3:
            continue
        ponto = c[1].replace("\\040", " ")
        if c[0].startswith("/dev/"):
            nome = c[0][5:]
            if proc == "/proc" and nome.startswith(("mapper/", "disk/")):
                nome = os.path.realpath(c[0]).rsplit("/", 1)[-1]
            if c[2] in REAL_FS:
                montagens.setdefault(nome, []).append((ponto, c[2]))
        elif c[2] in NET_FS:
            redes.append((c[0], ponto, c[2]))
    def uso(ponto):
        try:
            u = shutil.disk_usage(ponto)
            return {"total": u.total, "used": u.used}
        except OSError:
            return {}
    def montado(nome):
        pontos = montagens.get(nome) or []
        if not pontos:
            return None
        ponto, tipo = min(pontos, key=lambda x: len(x[0]))
        return {"mount": ponto, "type": tipo, "mounts": len(pontos), **uso(ponto)}
    discos = []
    base = Path(sys_, "block")
    try:
        nomes = sorted(d.name for d in base.iterdir())
    except OSError:
        nomes = []
    for nome in nomes:
        if re.match(r"(loop|ram|zram|dm-|md|nbd|fd|sr)\d", nome):
            continue
        d = base / nome
        try:
            tamanho = int(ler(d / "size") or 0) * 512
        except ValueError:
            tamanho = 0
        if not tamanho:
            continue
        real = os.path.realpath(d)
        usb = "/usb" in real
        rot = ler(d / "queue/rotational")
        tipo = "nvme" if nome.startswith("nvme") else "usb" if usb else "hdd" if rot == "1" else "ssd" if rot == "0" else "disk"
        partes = []
        for q in sorted(d.iterdir(), key=lambda x: x.name):
            if q.is_dir() and q.name.startswith(nome) and (q / "partition").exists():
                try:
                    tam = int(ler(q / "size") or 0) * 512
                except ValueError:
                    tam = 0
                partes.append({"name": q.name, "size": tam, "mounted": montado(q.name)})
        discos.append({"name": nome, "model": " ".join(ler(d / "device/model").split()) or None,
                       "vendor": ler(d / "device/vendor") or None, "size": tamanho, "type": tipo, "usb": usb,
                       "removable": ler(d / "removable") == "1", "readonly": ler(d / "ro") == "1",
                       "mounted": montado(nome), "partitions": partes})
    return {"disks": discos, "network": [{"source": a, "mount": b, "type": c, **uso(b)} for a, b, c in redes]}


def host_summary(proc="/proc", sys_="/sys", disk_path=None, prev=None, now=time.monotonic):
    """Load, CPU, memory, disk, network, temperature and uptime of the host: a few small file reads.

    `cpu.pct` and the network rates are between this reading and the previous one (kept in `prev`), so the
    first call after a start says None for them; a second call under a second later reuses the last answer.
    Each field is None when the host does not say (no sensor in a VM, say)."""
    prev = HOST_PREV if prev is None else prev
    def ler(caminho):
        try:
            return Path(caminho).read_text()
        except OSError:
            return ""
    r = {"cpus": os.cpu_count() or 1, "load": None, "mem": None, "temp": None, "uptime": None,
         "cpu": None, "disk": None, "net": None, "pressure": None, "swap": None, "io": None, "links": None,
         "loads": None, "host": None, "filesystems": None, "fans": None}
    t0 = now()
    if prev.get("at") is not None and t0 - prev["at"] < 1 and prev.get("out"):
        return prev["out"]
    try:
        cargas = [float(x) for x in ler(f"{proc}/loadavg").split()[:3]]
        r["load"], r["loads"] = cargas[0], cargas
    except (ValueError, IndexError):
        pass
    mem = dict(re.findall(r"^(\w+):\s+(\d+)", ler(f"{proc}/meminfo"), re.M))
    if mem.get("MemTotal") and mem.get("MemAvailable"):
        total = int(mem["MemTotal"])
        r["mem"] = {"total": total * 1024, "used": (total - int(mem["MemAvailable"])) * 1024,
                    "cached": int(mem.get("Cached", 0)) * 1024, "buffers": int(mem.get("Buffers", 0)) * 1024, "slab": int(mem.get("Slab", 0)) * 1024}
    temps = []
    for f in Path(sys_, "class/thermal").glob("thermal_zone*/temp"):
        try:
            temps.append(int(ler(f).strip()) / 1000)
        except ValueError:
            pass
    if not temps:
        for f in Path(sys_, "class/hwmon").glob("hwmon*/temp*_input"):
            try:
                temps.append(int(ler(f).strip()) / 1000)
            except ValueError:
                pass
    temps = [x for x in temps if 0 < x < 130]
    r["temp"] = round(max(temps), 1) if temps else None
    try:
        r["uptime"] = int(float(ler(f"{proc}/uptime").split()[0]))
    except (ValueError, IndexError):
        pass
    # CPU: busy share between two readings of the first line of /proc/stat
    try:
        n = [int(x) for x in ler(f"{proc}/stat").splitlines()[0].split()[1:9]]
        total, idle = sum(n), n[3] + n[4]
        pct = None
        if "cpu" in prev and total > prev["cpu"][0]:
            pct = round(100 * (1 - (idle - prev["cpu"][1]) / (total - prev["cpu"][0])), 1)
        prev["cpu"] = (total, idle)
        r["cpu"] = {"pct": pct, "cpus": r["cpus"], "load": r["load"]}
    except (ValueError, IndexError):
        pass
    # disk: the filesystem the apps' data lives on
    try:
        u = shutil.disk_usage(disk_path or (PREFIX or Path.home()))
        r["disk"] = {"total": u.total, "used": u.used}
    except OSError:
        pass
    # network: bytes through the real interfaces (not the container bridges, nor the tailnet's copy of the same traffic)
    rx = tx = 0
    visto = False
    for l in ler(f"{proc}/net/dev").splitlines()[2:]:
        nome, _, resto = l.partition(":")
        campos = resto.split()
        if len(campos) >= 9 and not nome.strip().startswith(VIRTUAL_NICS):
            rx, tx, visto = rx + int(campos[0]), tx + int(campos[8]), True
    if visto:
        taxa = (None, None)
        if "net" in prev and t0 > prev["net"][0]:
            dt = t0 - prev["net"][0]
            taxa = (max(0, round((rx - prev["net"][1]) / dt)), max(0, round((tx - prev["net"][2]) / dt)))
        prev["net"] = (t0, rx, tx)
        r["net"] = {"rx": rx, "tx": tx, "rx_rate": taxa[0], "tx_rate": taxa[1]}
    # pressure (PSI): the share of the last 10 s, 1 and 5 min that something waited for CPU, memory or I/O. The kernel says it only when it is built so.
    pressao = {}
    for tipo in ("cpu", "memory", "io"):
        for l in ler(f"{proc}/pressure/{tipo}").splitlines():
            m = re.match(r"(some|full) avg10=([\d.]+) avg60=([\d.]+) avg300=([\d.]+)", l)
            if m and (m.group(1) == "some" or tipo != "cpu"):
                pressao.setdefault(tipo, {})[m.group(1)] = {"avg10": float(m.group(2)), "avg60": float(m.group(3)), "avg300": float(m.group(4))}
    r["pressure"] = pressao or None
    # swap, from /proc/meminfo
    if mem.get("SwapTotal") is not None:
        total_s, livre_s = int(mem["SwapTotal"]) * 1024, int(mem.get("SwapFree", 0)) * 1024
        r["swap"] = {"total": total_s, "used": max(0, total_s - livre_s)}
    # disk I/O: bytes read and written by the whole disks (not their partitions, not loop or ram devices), as a rate between two readings
    lidos = escritos = ticks = 0
    algum = False
    for l in ler(f"{proc}/diskstats").splitlines():
        c = l.split()
        if len(c) >= 10 and re.fullmatch(r"(sd[a-z]+|vd[a-z]+|xvd[a-z]+|nvme\d+n\d+|mmcblk\d+)", c[2]):
            lidos, escritos, algum = lidos + int(c[5]) * 512, escritos + int(c[9]) * 512, True
            ticks = max(ticks, int(c[12])) if len(c) > 12 else ticks
    if algum:
        taxa_io, ocupado = (None, None), None
        if "io" in prev and t0 > prev["io"][0]:
            dt = t0 - prev["io"][0]
            taxa_io = (max(0, round((lidos - prev["io"][1]) / dt)), max(0, round((escritos - prev["io"][2]) / dt)))
            if len(prev["io"]) > 3:         # milliseconds the busiest disk spent working, over the time between the readings
                ocupado = max(0.0, min(100.0, round((ticks - prev["io"][3]) / (dt * 10), 1)))
        prev["io"] = (t0, lidos, escritos, ticks)
        r["io"] = {"read_rate": taxa_io[0], "write_rate": taxa_io[1], "busy": ocupado}
    # the link: each real interface, up or down, and its speed when the driver says it
    links = []
    for d in sorted(Path(sys_, "class/net").glob("*")):
        if d.name.startswith(VIRTUAL_NICS):
            continue
        estado_if = ler(d / "operstate").strip() or None
        try:
            velocidade = int(ler(d / "speed").strip())
        except ValueError:
            velocidade = None
        links.append({"name": d.name, "state": estado_if, "speed": velocidade if velocidade and velocidade > 0 else None,
                      "wireless": (d / "wireless").exists() or (d / "phy80211").exists()})
    r["links"] = links or None
    # who this machine is
    def dmi(nome):
        return ler(f"{sys_}/class/dmi/id/{nome}").strip() or None
    modelo = next((m.group(1).strip() for m in re.finditer(r"^model name\s*:\s*(.+)$", ler(f"{proc}/cpuinfo"), re.M)), None)
    os_nome = next((m.group(1) for m in re.finditer(r'^PRETTY_NAME="?([^"\n]+)"?', ler(f"{proc}/../etc/os-release") if proc == "/proc" else "", re.M)), None)
    r["host"] = {"name": ler(f"{proc}/sys/kernel/hostname").strip() or (socket.gethostname() if proc == "/proc" else None),
                 "kernel": ler(f"{proc}/sys/kernel/osrelease").strip() or None, "os": os_nome, "arch": platform.machine() if proc == "/proc" else None,
                 "cpu_model": modelo, "board": " · ".join(x for x in (dmi("board_vendor"), dmi("board_name")) if x) or None}
    # the filesystems on real disks, one row for each device (a btrfs subvolume is the same disk again): the shortest mount point names it
    dispositivos = {}
    for l in ler(f"{proc}/mounts").splitlines():
        c = l.split()
        if len(c) >= 3 and c[2] in ("btrfs", "ext4", "ext3", "xfs", "f2fs", "vfat", "exfat", "ntfs", "ntfs3", "zfs") and c[0].startswith("/"):
            dispositivos.setdefault(c[0], []).append((c[1].replace("\\040", " "), c[2]))
    fs = []
    for dev, pontos in dispositivos.items():
        ponto, tipo = min(pontos, key=lambda x: len(x[0]))
        try:
            u = shutil.disk_usage(ponto)
        except OSError:
            continue
        fs.append({"device": dev, "mount": ponto, "type": tipo, "total": u.total, "used": u.used, "mounts": len(pontos)})
    r["filesystems"] = sorted(fs, key=lambda x: x["mount"]) or None
    ventoinhas = []
    for f in sorted(Path(sys_, "class/hwmon").glob("hwmon*/fan*_input")):
        try:
            ventoinhas.append(int(ler(f).strip()))
        except ValueError:
            pass
    r["fans"] = ventoinhas or None
    prev["at"], prev["out"] = t0, r
    return r


def disk(app):
    """{bytes, paths: [{name, bytes}]} for the data volumes this service owns, or bytes None.

    Through `podman unshare`, because rootless the files belong to subuids the
    plain user cannot read. The same set `qh --backup` packs: a service's own
    volumes, not a shared media root. Cached, since a big library can take a
    while to walk and the number does not need to be fresh.
    """
    if PREFIX:
        return {"bytes": None, "paths": []}
    guardado = DISK.get(app)
    if guardado and time.time() - guardado[0] < DISK_TTL:
        return guardado[1]
    s = I.Service(app)
    proprios = s.exclusive_volumes()
    raizes = [r for r in (proprios if proprios is not None else s.volume_roots()) if Path(r).exists()]
    saida = {"bytes": 0, "paths": []}
    if raizes:
        try:
            r = subprocess.run(["podman", "unshare", "du", "-sk", *raizes],
                               capture_output=True, text=True, timeout=120)
        except (OSError, subprocess.TimeoutExpired):
            return {"bytes": None, "paths": []}
        for linha in r.stdout.splitlines():
            kb, _, caminho = linha.partition("\t")
            if kb.isdigit():
                saida["paths"].append({"name": Path(caminho).name, "bytes": int(kb) * 1024})
        saida["bytes"] = sum(x["bytes"] for x in saida["paths"])
    DISK[app] = (time.time(), saida)
    return saida


# -- architecture ----------------------------------------------------------------

ARCH_TTL = 7 * 24 * 3600     # a pinned tag does not change what it is built for
ARCH_NOMES = {"x86_64": "amd64", "amd64": "amd64", "aarch64": "arm64", "arm64": "arm64",
              "armv7l": "arm", "armv6l": "arm"}


def host_arch():
    return ARCH_NOMES.get(platform.machine(), platform.machine())


def arch_report(units, host, lookup):
    """What each unit's image is built for, and whether it runs on `host`.

    `units` is [(unit, image)]; `lookup(image)` gives a set like
    {"linux/amd64"} or None when the registry would not say. `ok` is None for
    an unknown answer: not knowing is not a warning.
    """
    saida = []
    for unit, imagem in units:
        plataformas = lookup(imagem)
        linux = sorted(p.split("/", 1)[1] for p in (plataformas or ()) if p.startswith("linux/"))
        saida.append({"unit": unit, "image": imagem, "platforms": linux or None,
                      "ok": None if not plataformas else f"linux/{host}" in plataformas})
    return saida


def arch_cache_file():
    return Path(PREFIX or Path.home()) / ".cache/quadlet-homelab/store-arch.json"


def arch(app):
    """{host, units: [{unit, image, platforms, ok}], runs: [common platforms]} for a service."""
    s = I.Service(app, PREFIX)
    units = [(u.stem, next((v for k, v in I.directives_of(u) if k == "Image"), ""))
             for u in s.units if u.suffix == ".container"]
    host = host_arch()
    if PREFIX:             # a sandbox must not reach the network
        return {"host": host, "units": arch_report(units, host, lambda _i: None), "runs": None, "version": None, "updated": None}
    try:
        guardado = json.loads(arch_cache_file().read_text())
    except (OSError, ValueError):
        guardado = {}
    agora = time.time()
    faltam = sorted({i for _, i in units if i and not (
        i in guardado and "size" in guardado[i] and agora - guardado[i]["at"] < ARCH_TTL)})
    if faltam:
        with ThreadPoolExecutor(max_workers=8) as pool:
            for imagem, plataformas, tamanho in zip(faltam, pool.map(U.architectures, faltam),
                                                    pool.map(lambda i: U.image_size(i, host), faltam)):
                if plataformas is not None:      # a failed lookup is asked again next time
                    guardado[imagem] = {"at": agora, "platforms": sorted(plataformas), "size": tamanho}
        arch_cache_file().parent.mkdir(parents=True, exist_ok=True)
        arch_cache_file().write_text(json.dumps(guardado))
    relatorio = arch_report(units, host, lambda i: set(guardado.get(i, {}).get("platforms", [])) or None)
    conjuntos = [set(x["platforms"]) for x in relatorio if x["platforms"]]
    tamanhos = [guardado.get(i, {}).get("size") for _, i in units if i]
    versao = atualizado = None
    principal = s.main_unit()
    if principal:
        imagem = next((v for k, v in I.directives_of(principal) if k == "Image"), "")
        fonte = s.ini.get("upstream", principal.stem, fallback=None) if s.ini.has_section("upstream") else None
        repo = None if (fonte or "").startswith(("registry", "compose:")) else U.github_repo(imagem, fonte)
        if repo:
            chave = f"gh:{repo}"
            if not (chave in guardado and "date" in guardado[chave] and agora - guardado[chave]["at"] < ARCH_TTL):
                nova_tag = U.latest_release(repo)
                guardado[chave] = {"at": agora, "tag": nova_tag, "date": U.release_date(repo, nova_tag) if nova_tag else None}
                arch_cache_file().write_text(json.dumps(guardado))
            tag = guardado[chave].get("tag")
            atualizado = guardado[chave].get("date")
            versao = re.sub(r"^v(?=\d)", "", tag) if tag else None
    return {"version": versao, "updated": atualizado, "host": host, "units": relatorio,
            "runs": sorted(set.intersection(*conjuntos)) if conjuntos else None,
            "download": sum(x for x in tamanhos if x) or None}


def em_dia(saida):
    """Whether a dry-run said there is nothing to change.

    qh exits 0 either way, so the page could not tell "here is the plan" from
    "there is no plan" and offered a Confirm that did nothing. EM_DIA is the
    line qh prints for exactly that case, in either language.
    """
    return any(f in saida for f in (I.EM_DIA, I.PT.get(I.EM_DIA, I.EM_DIA)))


def service_dir(app):
    """The folder of a service the store may act on, or None."""
    if not NOME.match(app or ""):
        return None
    d = app_dir(app)
    return d if d.is_dir() and any(d.glob("*.container")) else None


def control_cmds(app, verbo, estados=None):
    """(commands, history action) for play/pause/stop of a whole service, or ([], None) when there is nothing to do.

    `estados` is {container: podman Status}; read from podman when not given (tests give it)."""
    s = I.Service(app, PREFIX)
    instaladas = [u for u in s.installed() if u.suffix == ".container"]
    if not instaladas:
        return [], None
    if estados is None:
        estados = {} if PREFIX else I.host_state()[1]
    por_estado = {u.stem: I.estado_do_container(estados.get(I.container_name(u), "—")) for u in instaladas}
    nomes = {u.stem: I.container_name(u) for u in instaladas}
    mascaradas = [u.stem for u in instaladas if I.unit_masked(s.home, u.stem)]
    parados = [x for x, e in por_estado.items() if e == "paused"]
    rodando = [x for x, e in por_estado.items() if e in ("up", "healthy", "unhealthy")]
    if verbo == "pause":
        return ([["podman", "pause", *(nomes[x] for x in rodando)]], "pause") if rodando else ([], None)
    if verbo == "stop":
        if len(mascaradas) == len(instaladas):
            return [], None
        # Masked, not just stopped: a plain stop is undone by the next boot, which starts every
        # unit wanted by default.target. Mask is what survives it; play lifts it. A frozen
        # container does not stop on SIGTERM, so it is thawed first.
        return ([["podman", "unpause", *(nomes[x] for x in parados)]] if parados else []) \
            + [["systemctl", "--user", "mask", "--now", *(u.stem for u in instaladas)]], "stop"
    # play: thaw what is frozen, start what is not running
    cmds = [["podman", "unpause", *(nomes[x] for x in parados)]] if parados else []
    faltam = [u for u in instaladas if por_estado[u.stem] not in ("up", "healthy", "unhealthy", "paused")]
    if mascaradas:
        cmds.append(["systemctl", "--user", "unmask", *mascaradas])
    if faltam:
        cmds.append(["systemctl", "--user", "start", *(u.stem for u in faltam)])
    return cmds, ("resume" if parados and not faltam else "start") if cmds else None


PODMAN = os.environ.get("QH_PODMAN", "podman")                      # tests point it at a stand-in
HOST_SHELL = "host"          # the console of the server itself, not of a container
SHELLS = threading.BoundedSemaphore(4)                               # each console is a thread, a pty and a process


def same_origin(origin, host):
    """Whether a browser's Origin header names this very server. A WebSocket carries no custom header
    for the page to prove itself with, so this is what stops another site from opening a console."""
    return bool(origin) and bool(host) and urlparse(origin).netloc == host and urlparse(origin).scheme in ("http", "https")


JOURNALCTL = os.environ.get("QH_JOURNALCTL", "journalctl")      # tests point it at a stand-in
STREAMS = threading.BoundedSemaphore(8)                              # a log stream is a thread and a process each
HEARTBEAT = 15


def sse_frame(linha):
    """One Server-Sent Events message for one log line (a line holds no newline, but be sure)."""
    return ("data: " + linha.replace("\r", "").replace("\n", " ") + "\n\n").encode()


def journal_line(d):
    """(line, priority) of one `journalctl -o json` record: the line as `-o short-iso` writes it, and the priority the
    journal kept (a container's stderr is kept as 3, its stdout as 6)."""
    try:
        quando = datetime.datetime.fromtimestamp(int(d.get("__REALTIME_TIMESTAMP", 0)) / 1e6).astimezone().strftime("%Y-%m-%dT%H:%M:%S%z")
    except (ValueError, OverflowError, OSError):
        quando = ""
    msg = d.get("MESSAGE", "")
    if isinstance(msg, list):
        msg = bytes(x for x in msg if isinstance(x, int) and 0 <= x < 256).decode("utf-8", "replace")
    ident = d.get("SYSLOG_IDENTIFIER") or d.get("_COMM") or ""
    pid = d.get("_PID")
    quem = f"{ident}[{pid}]" if pid else ident
    try:
        prio = int(d.get("PRIORITY", 6))
    except (TypeError, ValueError):
        prio = 6
    return f"{quando} {d.get('_HOSTNAME', '')} {quem}: {str(msg).rstrip(chr(10))}", prio


def manifest_tipo(nome):
    return IMAGENS[Path(nome).suffix.lower()]


LOG_SOURCES = {"qh-store": ["-u", "qh-store.service"], "system": []}   # the panel itself, and the whole user journal


def log_args(unit):
    """journalctl's selector for a log source: an app's unit, the panel ("qh-store") or the whole user journal ("system")."""
    if unit in LOG_SOURCES:
        return LOG_SOURCES[unit]
    return ["-u", f"{unit}.service"] if unit_exists(unit) else None


def log_source(unit):
    """What a log stream reads: ("journal", args) for an app, the panel or the system, ("container", name) for `ctr:<name>`
    (any container Podman knows, so one of a project of the person's own is read too), or None for anything else."""
    if isinstance(unit, str) and unit.startswith("ctr:"):
        nome = unit[4:]
        return ("container", nome) if any(c["name"] == nome for c in containers_state()) else None
    args = log_args(unit)
    return ("journal", args) if args is not None else None


def is_sandbox_unit(unit):
    """`sandbox-<name>` of a sandbox that exists: the console of one is `podman attach` to its container (a microVM takes no `podman exec`)."""
    return isinstance(unit, str) and unit.startswith("sandbox-") and unit[8:] in SBX.load_record(Path(PREFIX) if PREFIX else Path.home())


def unit_exists(unit):
    return bool(NOME.match(unit or "")) and any(app_glob(f"*/{unit}.container"))


def chain(app):
    """The services an install of `app` needs first, in install order, then `app`.

    qh refuses an install whose network's owner is missing (79 of the 82 need
    tsdproxy's). Followed through: an owner may have owners of its own.
    """
    faltam, fila = [], [app]
    while fila:
        for dono, _ in I.missing_prereqs(I.Service(fila.pop(), PREFIX)):
            if dono not in faltam and dono != app:
                faltam.append(dono)
                fila.append(dono)
    return I.install_order(faltam) + [app]


def install_refusal(app, lang="en"):
    """Why an install of `app` is refused, or None: it, or a service it would bring, is marked
    deprecated and not installed yet. What is already installed is never refused — it
    can still be managed, and removing it is the likeliest next thing a person wants."""
    for x in chain(app):
        s = I.Service(x, PREFIX)
        razao = I.deprecation(s.ini)
        if razao and not s.installed():
            return f"{x}: " + loc("marked deprecated, no install:") + " " + razao["pt" if lang == "pt" else "en"]
    return None


def asks(app):
    """({manual secret names}, {Volume= variable names}) — the only answers accepted."""
    s = I.Service(app, PREFIX)
    manuais = set()
    if s.ini.has_section("secrets"):
        manuais = {n for n, r in s.ini.items("secrets")
                   if r.strip().partition(" ")[0] == "manual" and n in s.secrets()}
    variaveis = {n for p, f in s.volumes() if f is None
                 for n in re.findall(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}", p)}
    return manuais, variaveis


def provision(app, segredos, variaveis):
    """Stores the answers the terminal would have asked for. False stops the job.

    Runs before `qh --apply`, which then finds the secret existing and the
    variable set and asks nothing. An empty answer is skipped, as in the
    terminal: the install goes on and says what is still missing.
    """
    s = I.Service(app, PREFIX)
    for nome, valor in variaveis.items():
        if not valor.strip() or I.manager_var(nome):
            continue
        erro = I.var_problem(s, nome, valor)
        if erro:
            print(f"  {nome}: {erro}")
            return False
        conf, valor = I.save_var(s, nome, valor)
        if conf is None:
            print(f"  {nome}: " + loc("no spaces: Volume= would cut the path there"))
            return False
        print(f"  -> {conf}: {nome}={valor}")
    for nome, valor in segredos.items():
        valor = valor.strip()
        if not valor:
            continue
        ok, porque = I.secret_ok(s, nome, valor)
        if not ok:
            print(f"  {nome}: " + loc("the service refused this value:") + f" {porque}")
            return False
        if porque:
            print(f"  !  {porque}")
        I.store_secret(s, nome, valor)
        print(f"  {nome}: " + loc("secret stored"))
    return True


class Job:
    """One run, its output as it arrives, and its exit code once it has one."""

    def __init__(self, app, action, origem="", unit=""):
        self.id = secrets.token_hex(8)
        self.app, self.action, self.origem, self.unit = app, action, origem, unit
        self.started = time.time()
        self.out, self.rc = [], None
        self.proc, self.cancelled = None, False

    def write(self, texto):           # a file, for redirect_stdout
        if texto:
            self.out.append(texto)

    def flush(self):
        pass


def cancel_job(job):
    """Stop a running job: SIGINT to qh and what it started (its own process group), which is the Ctrl+C of the terminal.
    True when there was something to stop. The worker then runs the job's `desfazer`, if it has one."""
    if job.rc is not None or job.cancelled:
        return False
    job.cancelled = True
    _sigint(job)
    return True


def _sigint(job):
    p = job.proc
    if p is not None and p.poll() is None:
        try:
            os.killpg(os.getpgid(p.pid), signal.SIGINT)
        except (ProcessLookupError, PermissionError):
            pass


def start_job(app, action, cmd, lang, prepare=None, entrada=None, refrescar=None, origem="",
              unit="", depois=None, continuar=False, desfazer=None):
    """The job, running in the background — or None when another one still is.

    One at a time: two `qh --apply` racing each other over the same
    systemd/ tree is the one thing the terminal never does.
    """
    if not JOB_LOCK.acquire(blocking=False):
        # The last job has published its exit code but is still writing its history entry before it lets go of the lock (a few ms): a page that
        # starts the next one the instant it sees the end must not be told "another job is running". A job that is really running is refused at once.
        ultimo = next(reversed(JOBS.values()), None)
        if not (ultimo is not None and ultimo.rc is not None and JOB_LOCK.acquire(timeout=3)):
            return None
    job = Job(app, action, origem, unit)
    JOBS[job.id] = job
    for velho in list(JOBS)[:-20]:
        JOBS.pop(velho, None)

    def worker():
        try:
            if prepare:
                # One job at a time is what makes swapping the global stdout
                # safe here: install.py's helpers say() what they do.
                with contextlib.redirect_stdout(job):
                    seguir = prepare()
                if seguir is False:
                    job.rc = 1
                    return
            rc, falhou = 0, 0
            # One command, or several in order (an upgrade is a bump, then an
            # update): each runs only if the one before it succeeded.
            for i, uno in enumerate(cmd if cmd and isinstance(cmd[0], list) else [cmd] if cmd else []):
                if job.cancelled:
                    break
                if i:
                    job.write("\n" + "─" * 60 + "\n")
                if PREFIX and uno[0] in ("systemctl", "podman"):
                    job.write(f"({loc('sandbox, not executed')}: {' '.join(uno)})\n")
                    continue
                # `entrada` is what the person typed where the terminal asks —
                # the app name a restore wants before overwriting. qh checks it.
                # The host's language, not the page's: qh translates the
                # dashboard labels it writes into the unit, so a unit installed
                # from a page in English read as "changed" to qh in Portuguese
                # ever after. Only read-only output follows the page.
                p = job.proc = subprocess.Popen(uno, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                                stdin=subprocess.PIPE if entrada else subprocess.DEVNULL,
                                                text=True, cwd=ROOT, env=qh_env(None), start_new_session=True)
                if job.cancelled:                  # asked to stop between the check and the start
                    _sigint(job)
                if entrada:
                    p.stdin.write(entrada + "\n")
                    p.stdin.close()
                for linha in p.stdout:
                    job.write(linha)
                rc = p.wait()
                if rc:
                    falhou = rc
                    if not continuar:
                        break
            if continuar and falhou:
                rc = falhou          # `continuar`: every command ran; the job still says one of them failed
            if job.cancelled:
                rc = rc or 130
                job.write("\n" + loc("Cancelled.") + "\n")
                if desfazer:         # what the cancelled install had already put in place goes back out
                    job.write(loc("Putting back what had been done…") + "\n")
                    d = subprocess.run(desfazer, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                       cwd=ROOT, env=qh_env(None), stdin=subprocess.DEVNULL)
                    job.write(d.stdout or "")
            # What has to follow a successful run: the customization chosen before an install, which is
            # written into the unit's drop-in only once the unit exists.
            if rc == 0 and depois:
                with contextlib.redirect_stdout(job):
                    if depois() is False:
                        rc = 1
            # Refreshed BEFORE the exit code is published: the page asks for
            # the comparison as soon as it sees the job end, and it got the
            # pre-update answer — 26.11.0 installed, "new version 26.11.0".
            if action in MUDA_VERSAO:
                for x in (refrescar or [app]):
                    refresh_updates(x)
            invalidate_caches()          # before the exit code is published, for the same reason as the line above
            job.rc = rc
            if action == "backup" and rc:
                try:
                    alert_backup_failed(job)
                except Exception:
                    pass
        except Exception as e:        # the page must learn the job ended
            job.write(f"\n{type(e).__name__}: {e}\n")
            invalidate_caches()
            job.rc = 1
        finally:
            try:
                history_add(job)
            except Exception:     # the record of a job must never be what breaks it
                pass
            JOB_LOCK.release()

    threading.Thread(target=worker, daemon=True).start()
    return job


# -- access ----------------------------------------------------------------------

def token_file():
    return Path(PREFIX or Path.home()) / ".config/quadlet-homelab/store-token"


def load_token():
    """(token, created now?) — written 0600 on the first start."""
    f = token_file()
    if f.is_file() and f.read_text().strip():
        return f.read_text().strip(), False
    f.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(f, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        fh.write(secrets.token_urlsafe(24) + "\n")
    return f.read_text().strip(), True


def cookie_for(token):
    # A digest, not the token: the cookie jar is not where the key should live.
    return hashlib.sha256(f"qh-store:{token}".encode()).hexdigest()


# -- accounts -------------------------------------------------------------------
# A user name and a password, as in any panel. The first visit makes the first account; after that, a
# signed-in account makes the others, and what was lost is recovered from a terminal on the host
# (`qh-store --set-user NAME`, `qh-store --reset-2fa NAME`). The file `store-token` is no longer a login: it
# is the secret the session cookies are signed with, and nobody types it.

USER_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{2,31}$")
PASSWORD_MIN = 8
SESSION_DAYS = 30


def users_file():
    return Path(PREFIX or Path.home()) / ".config/quadlet-homelab/store-users.json"


def load_users():
    try:
        d = json.loads(users_file().read_text())
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def save_users(users):
    f = users_file()
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_name(f.name + ".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        json.dump(users, fh, indent=2)
        fh.write("\n")
    tmp.replace(f)


def keep_memory_low():
    """Hands large buffers back to the system as soon as they are freed (glibc).

    Each scrypt takes 16 MB. After the first one is freed, glibc raises the size from which it uses mmap and keeps the next ones in the arena of
    whichever thread asked: a few logins at once left the panel holding well over 100 MB. Setting the threshold turns that adjustment off."""
    try:
        import ctypes
        ctypes.CDLL(None).mallopt(-3, 128 * 1024)          # M_MMAP_THRESHOLD
    except (OSError, AttributeError):
        pass                                               # another libc: nothing to tune


keep_memory_low()


def _scrypt(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, n=2 ** 14, r=8, p=1, dklen=32)


def hash_password(password):
    salt = os.urandom(16)
    return "scrypt$" + base64.b64encode(salt).decode() + "$" + base64.b64encode(_scrypt(password, salt)).decode()


def verify_password(password, stored):
    try:
        alg, salt, digest = stored.split("$")
        if alg != "scrypt":
            return False
        return hmac.compare_digest(_scrypt(password, base64.b64decode(salt)), base64.b64decode(digest))
    except (ValueError, TypeError):
        return False


# An unknown name costs the same time as a wrong password. Written out, not computed: hashing at import costs 16 MB and 50 ms at every start,
# and no password can match a digest that is just zeros.
DUMMY_HASH = "scrypt$" + base64.b64encode(bytes(16)).decode() + "$" + base64.b64encode(bytes(32)).decode()


def normalize_user(name):
    return (name or "").strip().lower()


def user_problem(name, password):
    """Why this name and password cannot make an account ('' when they can)."""
    if not USER_RE.match(name):
        return loc("the user name is 3 to 32 letters, digits, dots, dashes or underscores")
    if len(password) < PASSWORD_MIN:
        return loc("the password needs at least 8 characters")
    return ""


def set_user(name, password):
    """Make the account, or change its password (the sessions of the old one stop working)."""
    users = load_users()
    rec = users.get(name, {})          # a new password keeps the two-factor of the account: losing the phone is a different thing
    rec.update(hash=hash_password(password), changed=datetime.datetime.now().isoformat(timespec="seconds"))
    users[name] = rec
    save_users(users)


def check_login(name, password):
    users = load_users()
    stored = users.get(name, {}).get("hash", DUMMY_HASH)
    ok = verify_password(password, stored)
    return ok and name in users


def _fingerprint(user, users, token):
    """What a session is tied to: the password hash of the account and whether it has two-factor on (a new password,
    or turning two-factor on or off, ends the sessions that came before)."""
    rec = users.get(user, {})
    if not rec.get("hash"):
        return None
    on = int(bool(rec.get("totp", {}).get("enabled")))
    return hashlib.sha256(f"{user}|{rec['hash']}|{on}".encode()).hexdigest()[:16]


def make_cookie(token, kind, user, ttl):
    """A signed cookie value: user, expiry and fingerprint. Stateless, so it survives a restart of the store. `kind` keeps the
    session and the half-way "password done, code to come" cookie from being taken for each other."""
    fp = _fingerprint(user, load_users(), token)
    payload = f"{user}|{int(time.time()) + ttl}|{fp}"
    key = hashlib.sha256(f"qh-store-{kind}:{token}".encode()).digest()
    sig = hmac.new(key, payload.encode(), hashlib.sha256).hexdigest()
    return base64.urlsafe_b64encode(f"{payload}|{sig}".encode()).decode().rstrip("=")


def read_cookie(token, kind, value):
    """The user a cookie value of this kind proves, or None."""
    try:
        raw = base64.urlsafe_b64decode(value + "=" * (-len(value) % 4)).decode()
        user, exp, fp, sig = raw.rsplit("|", 3)
        key = hashlib.sha256(f"qh-store-{kind}:{token}".encode()).digest()
        good = hmac.new(key, f"{user}|{exp}|{fp}".encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, good) or int(exp) < time.time():
            return None
        atual = _fingerprint(user, load_users(), token)
        return user if atual and hmac.compare_digest(fp, atual) else None
    except (ValueError, TypeError, UnicodeDecodeError):
        return None


def make_session(token, user):
    return make_cookie(token, "session", user, SESSION_DAYS * 86400)


def read_session(token, value):
    return read_cookie(token, "session", value)


# -- two-factor: TOTP (RFC 6238), what Aegis, Google Authenticator, Bitwarden and the like read -------------------

COOKIE_2FA = "qh_store_2fa"
PENDING_SECONDS = 300
ISSUER = "qh store"
FAIL_MAX, FAIL_LOCK = 5, 300
FAILS = {}                                      # name -> [failures, locked until]: in memory, a restart forgives


def fail_locked(name):
    f = FAILS.get(name)
    return bool(f and f[1] > time.time())


def fail_add(name):
    if len(FAILS) > 1000:
        FAILS.clear()
    f = FAILS.setdefault(name, [0, 0])
    f[0] += 1
    if f[0] >= FAIL_MAX:
        f[0], f[1] = 0, time.time() + FAIL_LOCK


def fail_clear(name):
    FAILS.pop(name, None)


def totp_new_secret():
    return base64.b32encode(os.urandom(20)).decode().rstrip("=")


def totp_at(secret, counter):
    key = base64.b32decode(secret + "=" * (-len(secret) % 8))
    mac = hmac.new(key, struct.pack(">Q", counter), hashlib.sha1).digest()
    o = mac[-1] & 15
    return f"{(struct.unpack('>I', mac[o:o + 4])[0] & 0x7fffffff) % 10 ** 6:06d}"


def totp_check(secret, code, last=0, now=None):
    """The counter of a good code (this step, the one before or the one after, for clocks that drift), or None.
    A counter at or below the last one used is refused: a code works once."""
    code = re.sub(r"\s", "", code or "")
    if not re.fullmatch(r"\d{6}", code):
        return None
    atual = int((now if now is not None else time.time()) // 30)
    for contador in (atual, atual - 1, atual + 1):
        if contador > last and hmac.compare_digest(totp_at(secret, contador), code):
            return contador
    return None


def totp_uri(user, secret):
    q = urllib.parse.quote
    return f"otpauth://totp/{q(ISSUER)}:{q(user)}?secret={secret}&issuer={q(ISSUER)}"


def _recovery_hash(code):
    return hashlib.sha256(re.sub(r"[^a-z0-9]", "", code.lower()).encode()).hexdigest()


def new_recovery_codes(n=8):
    alfabeto = "abcdefghjkmnpqrstuvwxyz23456789"
    return ["".join(secrets.choice(alfabeto) for _ in range(4)) + "-" + "".join(secrets.choice(alfabeto) for _ in range(4)) for _ in range(n)]


def second_factor_ok(name, code):
    """Checks a six-digit code, or else a recovery code (used up by being used). Saves what changed."""
    users = load_users()
    rec = users.get(name)
    if not rec or not rec.get("totp", {}).get("enabled"):
        return False
    contador = totp_check(rec["totp"]["secret"], code, rec["totp"].get("last", 0))
    if contador:
        rec["totp"]["last"] = contador
        save_users(users)
        return True
    h = _recovery_hash(code or "")
    if len(re.sub(r"[^a-z0-9]", "", (code or "").lower())) == 8 and h in rec.get("recovery", []):
        rec["recovery"].remove(h)
        save_users(users)
        return True
    return False


def totp_state(name):
    rec = load_users().get(name, {})
    return {"enabled": bool(rec.get("totp", {}).get("enabled")), "recovery_left": len(rec.get("recovery", []))}


# -- HTTP -----------------------------------------------------------------------

def jobs_active():
    """What is running now (so a window closed, or a page reloaded, can pick the job up again): the job, the step it is on, from
    the last "[n/N] what" line qh printed, and the app of a job over several, from "=== [i/N] app ===". None when nothing runs."""
    vivo = next((j for j in reversed(list(JOBS.values())) if j.rc is None), None)
    if not vivo:
        return None
    saida = "".join(vivo.out)
    achados = re.findall(r"(?m)^\[(\d+)/(\d+)\] (.*)$", saida)
    passo = {"n": int(achados[-1][0]), "of": int(achados[-1][1]), "text": achados[-1][2]} if achados else None
    cab = re.findall(r"(?m)^=== \[(\d+)/(\d+)\] (.+?) ===$", saida)
    apps = {"n": int(cab[-1][0]), "of": int(cab[-1][1]), "name": cab[-1][2]} if cab else None
    return {"id": vivo.id, "app": vivo.app, "action": vivo.action, "started": vivo.started, "step": passo, "apps": apps}


STREAM_MAX = 600          # seconds one /api/stream connection lives; the browser reconnects by itself, so a closed tab cannot hold a thread for long


def page_language(cookie, accept):
    """The language of the page's words: the one the page last used (its cookie), or else the browser's first."""
    achado = re.search(r"(?:^|;\s*)qh-lang=(\w+)", cookie or "")
    if achado and achado[1] in LANGS:
        return achado[1]
    return "pt" if (accept or "").strip().lower().startswith("pt") else "en"


class Handler(BaseHTTPRequestHandler):
    token = ""
    server_version = "qh-store"

    def log_message(self, fmt, *args):     # the journal gets errors, not every poll
        pass

    def _send(self, code, body=b"", tipo="application/json", headers=(), etag=None, gz=None):
        """`etag` makes the answer revalidated (Cache-Control: no-cache): the page asks again with If-None-Match and gets a
        304 with no body when nothing changed. Text answers go out gzipped when the browser takes it; `gz` is the
        already compressed body when the caller kept one (the static files)."""
        if etag and self.headers.get("If-None-Match") == etag:
            code, body, gz = 304, b"", None
        base = tipo.split(";")[0]
        if code == 200 and gz is None and len(body) >= 1400 and base in COMPRESSIVEL and "gzip" in self.headers.get("Accept-Encoding", ""):
            gz = gzip_bytes(body)
        usa_gz = gz is not None and code == 200 and "gzip" in self.headers.get("Accept-Encoding", "")
        corpo = gz if usa_gz else body
        self.send_response(code)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-cache" if etag else "no-store")
        if etag:
            self.send_header("ETag", etag)
        if usa_gz or base in COMPRESSIVEL:
            self.send_header("Vary", "Accept-Encoding")
        if usa_gz:
            self.send_header("Content-Encoding", "gzip")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", CSP)
        for k, v in headers:
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(corpo)

    def _stream(self):
        """`/api/stream`: Server-Sent Events in place of the page's polling loops. One connection carries the host line (`host`, every 5 s,
        the same answer as /api/host), the job running (`jobs`, as soon as it changes, checked each second), a number that moves when Podman
        did something (`containers`, see `events_version`) and the per-app numbers (`stats`, every 10 s). The page keeps its polls as the fallback: they only skip a turn while the stream is talking."""
        self.send_response(200)
        for k, v in (("Content-Type", "text/event-stream"), ("Cache-Control", "no-store"), ("X-Accel-Buffering", "no"),
                     ("X-Content-Type-Options", "nosniff"), ("Referrer-Policy", "no-referrer"), ("Content-Security-Policy", CSP)):
            self.send_header(k, v)
        self.end_headers()
        self.close_connection = True
        self.connection.settimeout(15)          # a client that stops reading cannot hold the thread

        def manda(nome, dado):
            self.wfile.write(f"event: {nome}\ndata: {json.dumps(dado, ensure_ascii=False)}\n\n".encode())
            self.wfile.flush()

        inicio = time.monotonic()
        visto = {"jobs": "?", "containers": None}
        n = 0
        events_watch()
        try:
            self.wfile.write(b"retry: 3000\n\n")
            while time.monotonic() - inicio < STREAM_MAX:
                job = jobs_active()
                chave = json.dumps(job, sort_keys=True)
                if chave != visto["jobs"]:
                    visto["jobs"] = chave
                    manda("jobs", {"job": job})
                versao = events_version()
                if versao != visto["containers"]:
                    visto["containers"] = versao
                    manda("containers", {"v": versao})
                if n % 5 == 0:
                    try:
                        with HOST_LOCK:
                            leitura = host_summary()
                    except Exception:
                        leitura = None         # a reading that failed: the next turn tries again
                    if leitura is not None:
                        manda("host", leitura)
                if n % 10 == 0:
                    try:
                        numeros = stats()
                    except Exception:
                        numeros = None
                    if numeros is not None:
                        manda("stats", {"stats": numeros})
                n += 1
                time.sleep(1)
        except OSError:
            return                              # the page went away

    def _json(self, code, data, headers=()):
        self._send(code, json.dumps(data, ensure_ascii=False).encode(), headers=headers)

    def _post_sandboxes(self, d, lang):
        """The Sandboxes page's actions, each one a job of `qh --sandbox …` (so the engine stays the one way in): create, start, stop, rm, allow, and
        credential (the key goes through stdin and is never read back). Everything is checked here too, because what is sent is arguments."""
        casa = Path(PREFIX) if PREFIX else Path.home()
        acao = d.get("action", "")
        nome = str(d.get("name") or "").strip()
        rec = SBX.load_record(casa)

        def erro(msg):
            return self._json(400, {"error": msg})
        if acao in ("start", "stop", "rm", "allow", "pull", "mcp", "mcp_rm", "mcp_stdio") and nome not in rec:
            return erro(loc("unknown sandbox"))
        entrada = None
        if acao == "create":
            kit = str(d.get("kit") or "claude")
            if kit not in SBX.kits():
                return erro(loc("unknown kit"))
            e = SBX.check_name(nome)
            if e:
                return erro(e)
            if nome in rec:
                return erro(loc("that sandbox already exists"))
            kd = SBX.load_kit(kit)
            args = ["--sandbox", "create", nome, "--kit", kit]
            ws = str(d.get("workspace") or "").strip()
            if ws:
                e = SBX.check_workspace(ws, casa)
                if e:
                    return erro(e)
                args += ["--workspace", ws]
            clone = str(d.get("clone") or "").strip()
            if clone:
                if ws:
                    return erro(loc("a clone and a handed folder exclude each other"))
                e = SBX.check_workspace(clone, casa) or SBX.clone_size_error(clone)
                if e:
                    return erro(e)
                args += ["--clone", clone]
            for chave, flag, minimo in (("cpus", "--cpus", 1), ("ram_mib", "--ram", 512)):
                v = d.get(chave)
                if v not in (None, ""):
                    if not (isinstance(v, int) and not isinstance(v, bool) and minimo <= v <= 1 << 20):
                        return erro(loc("cpus and memory are whole numbers"))
                    args += [flag, str(v)]
            env_ = str(d.get("credential_env") or "")
            if env_ and kd["model"]:
                if env_ not in kd["credential"]["envs"]:
                    return erro(loc("unknown credential"))
                args += ["--credential-env", env_]
            if d.get("no_credential"):
                args.append("--no-credential")
            if d.get("engine") is True:
                args.append("--engine")
            hosts = d.get("allow") or []
            if not isinstance(hosts, list) or len(hosts) > 50:
                return erro(loc("the hosts are a list"))
            for h in hosts:
                e = SBX.check_host(str(h))
                if e:
                    return erro(e)
                args += ["--allow", str(h)]
            args.append("--apply")
        elif acao in ("start", "stop"):
            args = ["--sandbox", acao, nome]
        elif acao == "mcp":
            alias, url = str(d.get("alias") or "").strip(), str(d.get("url") or "").strip()
            tools = [t.strip() for t in str(d.get("tools") or "").split(",") if t.strip()] or None
            token = str(d.get("token") or "").strip()
            e = SBX.check_mcp(alias, url, tools)
            if e:
                return erro(e)
            if any(c.isspace() for c in token) or len(token) > 4096:
                return erro(loc("the token is one word"))
            args = ["--sandbox", "mcp", nome, "--mcp", f"{alias}={url}", *(["--mcp-tools", ",".join(tools)] if tools else []), "--apply"]
            entrada = token or "\n"          # qh reads one line: an empty one is "no token" (and nothing at all would be no stdin)
        elif acao == "mcp_stdio":
            # a local MCP server: its own container from a pinned image; the token (the value of one variable) goes to that container
            import shlex
            alias, imagem, var = str(d.get("alias") or "").strip(), str(d.get("image") or "").strip(), str(d.get("env") or "").strip() or None
            tools = [t.strip() for t in str(d.get("tools") or "").split(",") if t.strip()] or None
            token = str(d.get("token") or "").strip()
            try:
                comando = shlex.split(str(d.get("command") or ""))
            except ValueError:
                return erro(loc("the command does not read"))
            e = SBX.check_mcp_stdio(alias, imagem, comando, var, tools)
            if e:
                return erro(e)
            if any(c.isspace() for c in token) or len(token) > 4096 or (token and not var):
                return erro(loc("the token is one word, and needs the variable that carries it"))
            args = ["--sandbox", "mcp", nome, "--mcp-stdio", f"{alias}={imagem}", "--mcp-cmd", " ".join(comando), *(["--mcp-env", var] if var else []),
                    *(["--mcp-tools", ",".join(tools)] if tools else []), "--apply"]
            entrada = (token or "\n") if var else None
        elif acao == "mcp_rm":
            alias = str(d.get("alias") or "")
            if alias not in (rec[nome].get("mcp") or {}):
                return erro(loc("unknown MCP server"))
            args = ["--sandbox", "mcp", nome, "--mcp-rm", alias, "--apply"]
        elif acao == "pull":
            if not rec[nome].get("clone"):
                return erro(loc("that sandbox was not made with a clone"))
            args = ["--sandbox", "pull", nome, *(["--apply"] if d.get("apply") is True else [])]
        elif acao == "rm":
            args = ["--sandbox", "rm", nome, "--apply"]
            if d.get("purge"):
                if str(d.get("confirm") or "") != nome:
                    return erro(loc("type the name of the sandbox to delete its data"))
                args.append("--purge")
                entrada = nome
        elif acao == "allow":
            hosts = d.get("allow") or []
            if not isinstance(hosts, list) or not hosts or len(hosts) > 50:
                return erro(loc("the hosts are a list"))
            args = ["--sandbox", "allow", nome]
            for h in hosts:
                e = SBX.check_host(str(h))
                if e:
                    return erro(e)
                args += ["--allow", str(h)]
        elif acao == "credential":
            kit = str(d.get("kit") or "claude")
            if kit not in SBX.kits():
                return erro(loc("unknown kit"))
            valor = str(d.get("value") or "").strip()
            if len(valor) < 16 or any(c.isspace() for c in valor):
                return erro(loc("that does not look like a key or a token (one word, at least 16 characters)"))
            env_ = str(d.get("credential_env") or "")
            kd = SBX.load_kit(kit)
            if not kd["model"]:
                return erro(loc("that kit has no credential"))
            if env_ and env_ not in kd["credential"]["envs"]:
                return erro(loc("unknown credential"))
            args = ["--sandbox", "credential", "--kit", kit, *(["--credential-env", env_] if env_ else [])]
            entrada = valor
        else:
            return erro(loc("unknown action"))
        job = start_job("_host", f"sandbox-{acao}", [qh(*args)], lang, entrada=entrada, origem=self.client_address[0])
        if job is None:
            return self._json(409, {"error": loc("another job is running")})
        return self._json(202, {"job": job.id})

    def _shell(self, unit, shell="auto"):
        """A console in the unit's container: `podman exec -it` on a pty, over a WebSocket.

        Whoever holds the token already controls every service, so a console adds no power, only
        convenience — but it is a shell, so the browser's Origin must be this server's own, the
        session is limited in number and time, and each one is written to the history."""
        if not same_origin(self.headers.get("Origin", ""), self.headers.get("Host", "")):
            return self._json(403, {"error": "origin"})
        chave = self.headers.get("Sec-WebSocket-Key", "")
        if ("websocket" not in self.headers.get("Upgrade", "").lower() or self.headers.get("Sec-WebSocket-Version") != "13"
                or not chave):
            return self._json(400, {"error": loc("this address takes a WebSocket")})
        if PREFIX and "QH_PODMAN" not in os.environ:
            return self._json(400, {"error": loc("a sandbox has no containers to enter")})
        if not SHELLS.acquire(blocking=False):
            return self._json(429, {"error": loc("too many consoles open")})
        job = None
        try:
            sbx = unit != HOST_SHELL and is_sandbox_unit(unit)
            if unit == HOST_SHELL:
                nome = HOST_SHELL
                job = Job(HOST_SHELL, "shell", self.client_address[0], unit)
            elif sbx:
                nome = unit
                job = Job("sandbox", "shell", self.client_address[0], unit)
            else:
                caminho = next(app_glob(f"*/{unit}.container"))
                nome = I.container_name(caminho)
                job = Job(caminho.parent.name, "shell", self.client_address[0], unit)
            self.send_response(101, "Switching Protocols")
            self.send_header("Upgrade", "websocket")
            self.send_header("Connection", "Upgrade")
            self.send_header("Sec-WebSocket-Accept", wsterm.accept_key(chave))
            self.end_headers()
            self.wfile.flush()
            marca = secrets.token_hex(8)

            def gravar(texto):     # the transcript: what the console printed, the tail of it (history_add keeps the last part)
                job.write(texto.replace("\r\n", "\n").replace("\r", "\n"))
                if sum(map(len, job.out)) > 4 * OUTPUT_CAP:
                    job.out[:] = ["".join(job.out)[-2 * OUTPUT_CAP:]]

            def limpar():          # the shell on the container's side outlives our `podman exec`
                subprocess.run([PODMAN, "exec", nome, "sh", "-c", wsterm.reap_cmd(marca)],
                               capture_output=True, timeout=15)
            if sbx:                    # the container's own terminal: the tmux the sandbox runs as PID 1; leaving it stops nothing, so no reaping
                motivo = wsterm.serve(self.connection, [PODMAN, "attach", "--detach-keys=", nome], gravar=gravar)
            elif unit == HOST_SHELL:     # our own session leader: stopping it takes the shell with it, no reaping
                motivo = wsterm.serve(self.connection, ["env", "TERM=dumb", "sh", "-c", wsterm.SHELL_CMDS[shell]], gravar=gravar)
            else:
                motivo = wsterm.serve(self.connection, [PODMAN, "exec", "-it", "-e", "TERM=dumb", "-e", f"QH_CONSOLE={marca}",
                                                        nome, "sh", "-c", wsterm.SHELL_CMDS[shell]], limpar=limpar, gravar=gravar)
            job.write(f"\n--- console in {nome}: {motivo}, {round(time.time() - job.started)}s\n")
            job.rc = 0
        except Exception as e:                       # the connection is gone either way
            if job:
                job.write(f"console failed: {type(e).__name__}: {e}\n")
                job.rc = 1
        finally:
            SHELLS.release()
            self.close_connection = True
            if job:
                try:
                    history_add(job)
                except Exception:
                    pass

    def _stream_logs(self, unit, meta=False):
        """`journalctl -f` for one unit as Server-Sent Events: the last 200 lines, then the new ones.

        Ends when the browser goes away. An idle journal writes nothing, so a comment line goes out
        every HEARTBEAT seconds — that write is what notices a closed tab and frees the process."""
        import select
        fonte = log_source(unit)
        if fonte is None:
            return self._json(400, {"error": loc("unknown unit")})
        if PREFIX and ("QH_PODMAN" if fonte[0] == "container" else "QH_JOURNALCTL") not in os.environ:
            return self._json(200, {"output": ""})          # a sandbox has no journal of its own
        if not STREAMS.acquire(blocking=False):
            return self._json(429, {"error": loc("too many log streams open")})
        proc = None
        try:
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("X-Accel-Buffering", "no")        # a proxy in front must not hold the lines back
            self.send_header("Content-Security-Policy", CSP)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            # With meta (the panel's log view), a journal source goes out as JSON, {l: the line, p: its priority}, so the
            # page can tell stdout from stderr; a container read by `podman logs` has no such mark and stays plain.
            meta = meta and fonte[0] == "journal"
            cmd = ([ctrinfo.PODMAN, "logs", "-f", "--tail", "200", "--timestamps", fonte[1]] if fonte[0] == "container"
                   else [JOURNALCTL, "--user", *fonte[1], "-n", "200", "-f", "--no-pager", "-o", "json" if meta else "short-iso"])
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
            while True:
                pronto, _, _ = select.select([proc.stdout], [], [], HEARTBEAT)
                if pronto:
                    linha = proc.stdout.readline()
                    if not linha:
                        break                                  # journalctl ended
                    if meta:
                        try:
                            texto, prio = journal_line(json.loads(linha))
                        except ValueError:
                            texto, prio = linha.rstrip("\n"), 6
                        self.wfile.write(sse_frame(json.dumps({"l": texto, "p": prio}, ensure_ascii=False)))
                    else:
                        self.wfile.write(sse_frame(linha.rstrip("\n")))
                else:
                    self.wfile.write(b": ping\n\n")
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass                                               # the page closed
        finally:
            if proc is not None:
                proc.kill()
                proc.wait()
            STREAMS.release()
            self.close_connection = True

    def _redirect(self, where, headers=()):
        self._send(303, b"", "text/plain", [("Location", where), *headers])

    def _session(self):
        """The account this request's cookie proves, or None."""
        jar = cookies.SimpleCookie(self.headers.get("Cookie", ""))
        return read_session(self.token, jar[COOKIE].value) if COOKIE in jar else None

    def _pending(self):
        """The account whose password was accepted and whose code is still to come (a five-minute cookie), or None."""
        jar = cookies.SimpleCookie(self.headers.get("Cookie", ""))
        return read_cookie(self.token, "pending", jar[COOKIE_2FA].value) if COOKIE_2FA in jar else None

    def _logged(self):
        return self._session() is not None

    def _login_cookie(self, user):
        """The Set-Cookie that signs `user` in; Secure when the proxy in front says it spoke https."""
        https = self.headers.get("X-Forwarded-Proto", "").lower() == "https"
        return ("Set-Cookie", f"{COOKIE}={make_session(self.token, user)}; Path=/; HttpOnly; SameSite=Strict; "
                f"Max-Age={SESSION_DAYS * 86400}" + ("; Secure" if https else ""))

    def _body(self, limite=65536):
        n = int(self.headers.get("Content-Length") or 0)
        if n > limite:
            raise ValueError("body too large")
        return self.rfile.read(n) if n else b""

    def _file_upload(self, q):
        """A file sent from the browser into a folder of an app: streamed into hostctl, which writes it beside its final name
        and renames it only when whole. Announced length and written length must agree, so a cut upload is not kept."""
        if not files_writable(q.get("path", [""])[0]):
            raise hostctl.FsError(403, "read only")
        _, root, rel = files_split(q.get("path", [""])[0])
        if root is None:
            raise hostctl.FsError(400, "choose a folder")
        nome, ow = q.get("name", [""])[0], q.get("overwrite", ["0"])[0] == "1"
        n = int(self.headers.get("Content-Length") or -1)
        if n < 0:
            raise hostctl.FsError(411, "length")
        hostctl.clean_name(nome)
        files_check_upload(root, n)
        if PREFIX or not shutil.which("podman"):
            class Lido:
                def __init__(s, f, restante):
                    s.f, s.rest = f, restante
                def read(s, k=-1):
                    k = s.rest if k is None or k < 0 else min(k, s.rest)
                    dados = s.f.read(k)
                    s.rest -= len(dados)
                    return dados
            return self._json(200, hostctl.fs_write(root, rel, nome, Lido(self.rfile, n), ow, n))
        proc = subprocess.Popen(["podman", "unshare", "python3", str(Path(hostctl.__file__).resolve()), "fs-write", root, rel, nome,
                                 "1" if ow else "0", str(n)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            restante = n
            while restante:
                dados = self.rfile.read(min(restante, 1 << 20))
                if not dados:
                    break
                proc.stdin.write(dados)
                restante -= len(dados)
            proc.stdin.close()
            out = proc.stdout.read()
            proc.wait(timeout=60)
        except (BrokenPipeError, OSError):
            proc.kill()
            raise hostctl.FsError(502, "write")
        finally:
            if proc.poll() is None:
                proc.kill()
        d = json.loads(out or b"{}")
        if "error" in d:
            raise hostctl.FsError(d["code"], d["error"])
        return self._json(200, d)

    def _file_zip(self, path, names):
        """The names picked in a folder, as one zip streamed while it is built. The size is checked before the first byte."""
        app, root, rel = files_split(path)
        if root is None:
            raise hostctl.FsError(400, "choose a folder")
        if not names or len(names) > 500:
            raise hostctl.FsError(400, "names")
        nome = (rel.rsplit("/", 1)[-1] or app or "files").lstrip("@") + ".zip"
        cab = [("Content-Type", "application/zip"), ("X-Content-Type-Options", "nosniff"), ("Cache-Control", "no-store"),
               ("Content-Disposition", "attachment; filename*=UTF-8''" + urllib.parse.quote(nome))]
        if PREFIX or not shutil.which("podman"):
            hostctl.zip_plan(root, rel, names)
            self.send_response(200)
            for k, v in cab:
                self.send_header(k, v)
            self.send_header("Connection", "close")
            self.end_headers()
            self.close_connection = True
            hostctl.fs_zip(root, rel, names, self.wfile)
            return
        proc = subprocess.Popen(["podman", "unshare", "python3", str(Path(hostctl.__file__).resolve()), "fs-zip", root, rel, *names],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            primeiro = proc.stdout.read(1 << 16)
            if not primeiro and proc.wait() != 0:
                erro = json.loads(proc.stderr.read() or b"{}")
                raise hostctl.FsError(erro.get("code", 400), erro.get("error", "zip"))
            self.send_response(200)
            for k, v in cab:
                self.send_header(k, v)
            self.send_header("Connection", "close")
            self.end_headers()
            self.close_connection = True
            self.wfile.write(primeiro)
            shutil.copyfileobj(proc.stdout, self.wfile, 1 << 20)
        finally:
            proc.kill()
            proc.wait()

    def _file_download(self, path, inline=False):
        """A file of an app's folder, streamed as a download. Refused paths answer before a byte is sent."""
        app, root, rel = files_split(path)
        if root is None:
            raise hostctl.FsError(400, "not a file")
        nome = (rel.rsplit("/", 1)[-1] or "file")
        # `inline` shows an image in the panel; only these types, so a page of a container's making is never rendered
        tipo = IMAGE_TYPES.get(nome.rsplit(".", 1)[-1].lower()) if inline else None
        cab = lambda tam: ([("Content-Type", tipo or "application/octet-stream"), ("X-Content-Type-Options", "nosniff"),   # noqa: E731
                            ("Cache-Control", "no-store"),
                            ("Content-Disposition", ("inline" if tipo else "attachment") + "; filename*=UTF-8''" + urllib.parse.quote(nome))]
                           + ([("Content-Length", str(tam))] if tam is not None else []))
        if PREFIX or not shutil.which("podman"):
            f, tam = hostctl.fs_open(root, rel)
            with f:
                self.send_response(200)
                for k, v in cab(tam):
                    self.send_header(k, v)
                self.end_headers()
                shutil.copyfileobj(f, self.wfile, 1 << 20)
            return
        proc = subprocess.Popen(["podman", "unshare", "python3", str(Path(hostctl.__file__).resolve()), "fs-cat", root, rel],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            primeiro = proc.stdout.read(1 << 16)
            if not primeiro and proc.wait() != 0:
                erro = json.loads(proc.stderr.read() or b"{}")
                raise hostctl.FsError(erro.get("code", 400), erro.get("error", "read"))
            self.send_response(200)
            for k, v in cab(None):
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(primeiro)
            shutil.copyfileobj(proc.stdout, self.wfile, 1 << 20)
        finally:
            proc.kill()
            proc.wait()

    def _download(self, f):
        """Streams an archive: a backup can be gigabytes, so never read whole."""
        self.send_response(200)
        self.send_header("Content-Type", "application/gzip")
        self.send_header("Content-Length", str(f.stat().st_size))
        self.send_header("Content-Disposition", f'attachment; filename="{f.name}"')
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        with f.open("rb") as fh:
            shutil.copyfileobj(fh, self.wfile, 1 << 20)

    def _upload(self, app):
        """An archive sent from the browser, saved under the name --backup would give it.

        Streamed to a hidden .part and renamed only once complete and gzip, so
        a cut upload never shows up in the list as something to restore.
        """
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0:
            return self._json(400, {"error": loc("not a .tar.gz")})
        d = backup_dir()
        d.mkdir(parents=True, exist_ok=True)
        nome = f"{app}-{time.strftime('%Y%m%d-%H%M%S')}.tar.gz"
        destino, parte = d / nome, d / f".{nome}.part"
        if destino.exists():
            return self._json(409, {"error": loc("a backup with this name already exists; "
                                                 "try again in a second")})
        restante = n
        with parte.open("wb") as fh:
            while restante:
                bloco = self.rfile.read(min(1 << 20, restante))
                if not bloco:
                    break
                fh.write(bloco)
                restante -= len(bloco)
        with parte.open("rb") as fh:
            gzip = fh.read(2) == b"\x1f\x8b"
        if restante or not gzip:
            parte.unlink()
            return self._json(400, {"error": loc("the upload was cut short") if restante
                                    else loc("not a .tar.gz")})
        parte.rename(destino)
        return self._json(201, {"file": nome})

    def _iso_upload(self, q):
        """The person's own ISO, streamed into the storage folder of the instance it will install as, as the file the project looks for.
        Written to a hidden .part and renamed only when whole, so a cut upload is never taken for the ISO."""
        app = q.get("app", [""])[0]
        if app not in ISO_APPS:
            return self._json(400, {"error": loc("unknown service")})
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0:
            return self._json(400, {"error": loc("the upload was cut short")})
        _, instancia, nome = ISO_APPS[app]
        pasta = Path(PREFIX or Path.home()) / ".config/containers/volumes" / instancia / "storage"
        pasta.mkdir(parents=True, exist_ok=True)
        destino, parte = pasta / nome, pasta / f".{nome}.part"
        restante = n
        with parte.open("wb") as fh:
            while restante:
                bloco = self.rfile.read(min(1 << 20, restante))
                if not bloco:
                    break
                fh.write(bloco)
                restante -= len(bloco)
        if restante:
            parte.unlink()
            return self._json(400, {"error": loc("the upload was cut short")})
        parte.rename(destino)
        return self._json(201, {"file": nome, "size": n})

    def _asset(self, app, nome):
        """The logo or a screenshot of an app, from its own folder: nothing outside it, nothing but images.

        An SVG is served with a policy that lets it draw and nothing else, so opening one in a tab runs no script."""
        base = app_dir(app).resolve()
        arquivo = (base / nome).resolve()
        if not base.is_dir() or base not in arquivo.parents or arquivo.suffix.lower() not in IMAGENS or not arquivo.is_file():
            return self._json(404, {"error": "not found"})
        corpo = arquivo.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", IMAGENS[arquivo.suffix.lower()])
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "private, max-age=3600")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; sandbox")
        self.end_headers()
        self.wfile.write(corpo)

    def _static(self, nome):
        f = STATIC / nome
        corpo = f.read_bytes()
        if nome == "index.html":
            # The saved look goes into the page itself (the CSP allows no inline script): the first paint already has the person's
            # accent and theme, instead of the stylesheet's defaults until the panel asks /api/ui.
            u = ui_settings()
            attrs = " ".join(f'data-{a}="{html.escape(str(u.get(k) or d), quote=True)}"' for a, k, d in
                             (("theme", "theme", "system"), ("accent", "accent", "blue"), ("card", "card", "shadow"), ("density", "density", "comfortable"),
                              ("isize", "icon_size", "medium"), ("depth", "depth", "flat")))
            corpo = corpo.replace(b"<html ", f"<html {attrs} ".encode(), 1)
            lingua = page_language(self.headers.get("Cookie"), self.headers.get("Accept-Language"))
            corpo = corpo.replace(b"/lang-en.js", f"/lang-{lingua}.js".encode(), 1)
        if nome == "index.html":                  # it carries the person's look: made at each ask, compressed with it
            return self._send(200, corpo, TIPOS[f.suffix], etag=etag_of(corpo))
        st = f.stat()
        valido = (st.st_size, st.st_mtime_ns)
        if GZIP_CACHE.get(nome, (None,))[0] != valido:
            GZIP_CACHE[nome] = (valido, etag_of(corpo), gzip_bytes(corpo, 9) if TIPOS[f.suffix].split(";")[0] in COMPRESSIVEL else None)
        _, etag, gz = GZIP_CACHE[nome]
        self._send(200, corpo, TIPOS[f.suffix], etag=etag, gz=gz)

    # GET ---------------------------------------------------------------------

    def do_GET(self):
        url = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        if url.path in ("/login", "/login/2fa"):
            # A refused attempt comes back as ?e=N. The page cannot read its own query (no inline script, by the CSP),
            # so the notice is put in the HTML here: a fixed text per code, nothing from the request is echoed.
            html = (STATIC / ARQUIVOS["/login"]).read_text()
            avisos = {"1": "Usuário ou senha inválidos / Invalid user or password",
                      "2": "Token inválido / Invalid token",
                      "3": "As senhas não são iguais / The passwords differ",
                      "4": "Nome de usuário inválido (3 a 32 letras, números, ponto, traço ou sublinhado) / Invalid user name (3 to 32 letters, digits, dots, dashes or underscores)",
                      "5": "A senha precisa de pelo menos 8 caracteres / The password needs at least 8 characters",
                      "6": "Já existe uma conta: entre com ela / An account already exists: sign in with it",
                      "7": "Código inválido / Invalid code",
                      "8": "Tentativas demais: espere 5 minutos / Too many attempts: wait 5 minutes",
                      "9": "A verificação expirou: entre de novo / The check expired: sign in again"}
            aviso = f'<p class="erro" role="alert">{avisos[q["e"]]}</p>' if q.get("e") in avisos else ""
            if url.path == "/login/2fa":
                if not self._pending():
                    return self._redirect("/login?e=9")
                parte = "twofa"
            else:
                parte = "setup" if not load_users() else "signin"
            # The page has three forms and the server keeps one: the first account (it needs the token), the sign-in, or the code.
            for marca in ("setup", "signin", "twofa"):
                x, y = f"<!--{marca}-->", f"<!--/{marca}-->"
                i, j = html.index(x), html.index(y)
                html = html[:i] + (html[i + len(x):j] if marca == parte else "") + html[j + len(y):]
            return self._send(200, html.replace("<!--error-->", aviso).encode(), TIPOS[".html"])
        if url.path == "/logout":
            return self._redirect("/login", [("Set-Cookie", f"{COOKIE}=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0")])
        if url.path in ("/style.css", "/fonts/jakarta.woff2"):         # the login page draws with both
            return self._static(ARQUIVOS[url.path])
        if not self._logged():
            if url.path.startswith("/api/"):
                return self._json(401, {"error": "login"})
            return self._redirect("/login")
        if url.path in ARQUIVOS:
            return self._static(ARQUIVOS[url.path])
        m = ASSET.match(url.path)
        if m:
            return self._asset(m.group(1), m.group(2))
        lang = "pt" if q.get("lang") == "pt" else "en"
        if url.path == "/api/account":
            usuario = self._session()
            return self._json(200, {"user": usuario, "users": sorted(load_users()), "totp": totp_state(usuario)})
        if url.path == "/api/catalog":
            return self._json(200, catalog(lang))
        if url.path == "/api/updates":
            return self._json(200, updates(force=q.get("refresh") == "1"))
        if url.path == "/api/plan":
            app, action = q.get("app", ""), q.get("action", "")
            if not service_dir(app):
                return self._json(400, {"error": loc("unknown service")})
            extra = flags(app, action, q.get("file", ""))
            if extra is None:
                return self._json(400, {"error": loc("unknown action") if action not in ACOES
                                        else loc("no such backup of this service")})
            recusa = install_refusal(app, lang) if action == "install" else None
            if recusa:
                return self._json(400, {"error": recusa})
            algum, todos = pinning(app) if action == "upgrade" else (False, False)
            if action == "upgrade" and PREFIX and not todos:
                return self._json(400, {"error": loc("an upgrade edits the repository, "
                                                     "which a sandbox does not have")})
            if action == "upgrade":
                # What leaves its version to the host is moved there; the rest is a bump in the repository.
                cmds = ([] if todos else [bump_cmd(app, False)]) + ([qh(app, "--update", "--latest")] if algum else [])
            else:
                cmds = [qh(app, *extra, *(["--purge"] if action == "remove" and q.get("purge") == "1" else []))]
            if action == "install":
                # The dry-run of each service the install takes along, in order; the app's own with the install choices asked about, if any.
                ops = manifest.load(app_dir(app)).get("options") or {}
                escolhas = []
                for par in urllib.parse.parse_qs(url.query).get("option", []):
                    k, _, v = par.partition("=")
                    if k not in ops or v not in ops[k]["values"]:
                        return self._json(400, {"error": loc("unknown action")})
                    escolhas.append(f"--option={k}={v}")
                pedidas = []
                for par in urllib.parse.parse_qs(url.query).get("choice", []):
                    chave, _, valor = par.partition("=")
                    unit, _, nome = chave.rpartition(":")
                    pedidas.append({"unit": unit, "key": nome, "value": valor})
                extras_choice = choice_args(app, pedidas)
                if extras_choice is None:
                    return self._json(400, {"error": loc("unknown action")})
                cmds = [qh(x, *(escolhas + extras_choice if x == app else [])) for x in chain(app)]
            saida, rc = "", 0
            for i, c in enumerate(cmds):
                r = subprocess.run(c, capture_output=True, text=True, stdin=subprocess.DEVNULL,
                                   env=qh_env(lang), cwd=ROOT, timeout=300)
                saida += ("\n" + "─" * 60 + "\n" if i else "") + r.stdout + r.stderr
                rc = rc or r.returncode
            r = subprocess.CompletedProcess(cmds[-1], rc)
            vazio = (em_dia(saida) if todos else bump_vazio(saida) and (not algum or em_dia(saida))) if action == "upgrade" else em_dia(saida)
            return self._json(200, {"rc": r.returncode, "output": saida, "nothing": vazio})
        if url.path == "/api/backups/all":
            return self._json(200, {"dir": str(backup_dir()), "backups": all_backups()})
        if url.path == "/api/db":
            unit = q.get("unit", "")
            if not unit_exists(unit):
                return self._json(400, {"error": loc("unknown unit")})
            cred = db_credentials(unit)
            if cred is None:
                return self._json(404, {"error": loc("not a database, or not installed")})
            return self._json(200, cred)
        if url.path in ("/api/dumps", "/api/db/dump/file"):
            unit = q.get("unit", "")
            if not unit_exists(unit):
                return self._json(400, {"error": loc("unknown unit")})
            if url.path == "/api/dumps":
                return self._json(200, {"dir": str(dump_dir()), "dumps": dumps(unit)})
            f = dump_file(unit, q.get("file", ""))
            if not f:
                return self._json(404, {"error": loc("unknown dump")})
            return self._download(f)
        if url.path in ("/api/login", "/api/backups", "/api/backup/file"):
            app = q.get("app", "")
            if not service_dir(app):
                return self._json(400, {"error": loc("unknown service")})
            if url.path == "/api/login":
                return self._json(200, login(app))
            if url.path == "/api/backups":
                return self._json(200, {"dir": str(backup_dir()), "backups": backups(app)})
            f = backup_file(app, q.get("file", ""))
            if not f:
                return self._json(404, {"error": loc("no such backup of this service")})
            return self._download(f)
        if url.path == "/api/resources":
            try:
                return self._json(200, cached("resources", 20, resources_survey))
            except (RuntimeError, OSError, subprocess.TimeoutExpired, ValueError) as e:
                return self._json(502, {"error": f"podman: {e}"})
        if url.path.startswith("/api/files"):
            try:
                if url.path == "/api/files":
                    return self._json(200, {"path": q.get("path", ""), **files_list(q.get("path", ""))})
                if url.path == "/api/files/preview":
                    return self._json(200, files_preview(q.get("path", "")))
                if url.path == "/api/files/search":
                    return self._json(200, {"path": q.get("path", ""), **files_find(q.get("path", ""), q.get("q", ""))})
                if url.path == "/api/files/zip":
                    return self._file_zip(q.get("path", ""), [x for x in parse_qs(url.query).get("name", []) if x])
                if url.path == "/api/files/download":
                    return self._file_download(q.get("path", ""), q.get("inline") == "1")
            except hostctl.FsError as e:
                return self._json(e.code, {"error": str(e)})
            except (OSError, subprocess.TimeoutExpired, ValueError) as e:
                return self._json(502, {"error": str(e)})
        if url.path in ("/api/health", "/api/runtime"):
            unit = q.get("unit", "")
            if not unit_exists(unit):
                return self._json(400, {"error": loc("unknown unit")})
            if url.path == "/api/health":
                return self._json(200, health_state(unit))
            vista = runtime_state(unit, q.get("reveal") == "1")
            return self._json(200, vista) if vista else self._json(404, {"error": loc("not installed")})
        if url.path == "/api/images":
            try:
                return self._json(200, {"images": images_state()})
            except (RuntimeError, OSError, subprocess.TimeoutExpired, ValueError) as e:
                return self._json(502, {"error": f"podman: {e}"})
        if url.path in ("/api/containers", "/api/volumes"):
            try:
                if url.path == "/api/volumes":
                    return self._json(200, {"volumes": volumes_state()})
                return self._json(200, {"containers": containers_state()})
            except (RuntimeError, OSError, subprocess.TimeoutExpired, ValueError) as e:
                return self._json(502, {"error": f"podman: {e}"})
        if url.path == "/api/containers/logs":
            alvo = next((c for c in containers_state() if c["name"] == q.get("name", "")), None)
            if alvo is None:
                return self._json(404, {"error": loc("unknown container")})
            rc, out, err = ctrinfo.podman("logs", "--tail", "200", "--timestamps", alvo["name"], timeout=30)
            return self._json(200, {"output": out + err})
        if url.path == "/api/images/history":
            iid = q.get("id", "")
            if not re.fullmatch(r"[0-9a-f]{12,64}", iid):
                return self._json(400, {"error": "id"})
            try:
                return self._json(200, {"layers": image_history(iid)})
            except (LookupError, ValueError, OSError, subprocess.TimeoutExpired) as e:
                return self._json(404, {"error": str(e)})
        if url.path == "/api/usage":
            u = disk_usage(q.get("refresh") == "1")
            return self._json(200, {"apps": u["apps"], "at": int(u["at"])})
        if url.path == "/api/power":
            return self._json(200, {"scheduled": hostctl.state(Path(PREFIX or Path.home()), power_run())})
        if url.path == "/api/disks":
            return self._json(200, disks_summary())
        if url.path == "/api/host":
            with HOST_LOCK:
                return self._json(200, host_summary())
        if url.path == "/api/ports":
            app = q.get("app", "")
            if not service_dir(app):
                return self._json(400, {"error": loc("unknown service")})
            return self._json(200, ports_check(app))
        if url.path == "/api/stack":
            return self._json(200, {"stack": stack()})
        if url.path == "/api/tailnet-health":
            return self._json(200, {"health": tailnet_health(force=q.get("refresh") == "1")})
        if url.path == "/api/events":
            if PREFIX:
                return self._json(200, {"events": [], "degraded": False})
            lista, degradado = cached("events", 10, ctrinfo.events)
            return self._json(200, {"events": lista, "degraded": degradado})
        if url.path == "/api/links":
            app = q.get("app", "")
            if not service_dir(app):
                return self._json(400, {"error": loc("unknown service")})
            return self._json(200, {"links": links(app)})
        if url.path == "/api/settings":
            return self._json(200, settings())
        if url.path == "/api/registries":
            return self._json(200, {"registries": registries_list()})
        if url.path == "/api/tz":
            return self._json(200, tz_state())
        if url.path == "/api/vars":
            return self._json(200, {"vars": I.shared_vars(Path(PREFIX) if PREFIX else Path.home())})
        if url.path == "/api/network":
            return self._json(200, N.state(I.network_ctx(Path(PREFIX) if PREFIX else Path.home(), PREFIX)))
        if url.path == "/api/sandboxes":
            return self._json(200, cached("sandboxes", 3, sandboxes_state))
        if url.path == "/api/tailnet-clean":
            casa = Path(PREFIX) if PREFIX else Path.home()
            cfg = N.load(casa)
            return self._json(200, {"mode": cfg["mode"], "key": (casa / ".config/containers/secrets/tailnet/api-key.txt").is_file(),
                                    "tag": cfg["api_tag"], "days": cfg["prune_days"]})
        if url.path == "/api/ui":
            return self._json(200, ui_settings())
        if url.path == "/api/svc":
            return self._json(200, {"apps": svc_state(force=q.get("refresh") == "1")})
        if url.path == "/api/monitor":
            return self._json(200, {"apps": monitor()})
        if url.path == "/ui/background":
            f = ui_background()
            if not f:
                return self._json(404, {"error": "not found"})
            corpo = f.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", BG_TYPES[f.suffix])
            self.send_header("Content-Length", str(len(corpo)))
            self.send_header("Cache-Control", "private, max-age=86400")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(corpo)
            return
        if url.path.startswith("/ui/icon/"):
            app = url.path.rsplit("/", 1)[1]
            f = look_icon(app) if service_dir(app) else None
            if not f:
                return self._json(404, {"error": "not found"})
            corpo = f.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", ICON_TYPES[f.suffix])
            self.send_header("Content-Length", str(len(corpo)))
            self.send_header("Cache-Control", "private, max-age=86400")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; sandbox")   # an SVG opened by itself runs nothing
            self.end_headers()
            self.wfile.write(corpo)
            return
        if url.path == "/api/alerts":
            return self._json(200, {"config": A.public(A.load(alert_home())), "kinds": list(A.KINDS),
                                    "sent": len(alerts_state())})
        if url.path == "/api/dirs":
            try:
                return self._json(200, list_dirs(q.get("path", "")))
            except ValueError as e:
                return self._json(400, {"error": str(e)})
        if url.path == "/api/catalog-option":
            # The catalog entry of an app as it would be with other install choices (what units each one switches on): read-only,
            # so the custom install sheet can redraw its containers before anything is installed.
            app = q.get("app", "")
            if not service_dir(app):
                return self._json(400, {"error": loc("unknown service")})
            ops = manifest.load(app_dir(app)).get("options") or {}
            escolhas = {}
            for par in urllib.parse.parse_qs(url.query).get("option", []):
                k, _, v = par.partition("=")
                if k not in ops or v not in ops[k]["values"]:
                    return self._json(400, {"error": loc("unknown action")})
                escolhas[k] = v
            r = subprocess.run(qh("--catalog", app, *(f"--option={k}={v}" for k, v in escolhas.items())), capture_output=True, text=True,
                               env=qh_env("pt" if q.get("lang") == "pt" else "en"), cwd=ROOT, timeout=60)
            try:
                return self._json(200, {"app": mark_pending(apply_look(json.loads(r.stdout)))["apps"][0]})
            except (ValueError, IndexError):
                return self._json(500, {"error": loc("could not read the draft")})
        if url.path == "/api/custom":
            unit = q.get("unit", "")
            if not unit_exists(unit):
                return self._json(400, {"error": loc("unknown unit")})
            ops = (manifest.load(app_dir(unit_pasta(unit))).get("options") or {}) if unit_pasta(unit) else {}
            opcoes = {}
            for par in urllib.parse.parse_qs(url.query).get("option", []):
                k, _, v = par.partition("=")
                if k not in ops or v not in ops[k]["values"]:
                    return self._json(400, {"error": loc("unknown action")})
                opcoes[k] = v
            try:
                return self._json(200, custom_state(unit, pre=q.get("pre") == "1", opcoes=opcoes or None))
            except LookupError as e:
                return self._json(404, {"error": str(e)})
        if url.path == "/api/drift":
            unit = q.get("unit", "")
            if not unit_exists(unit):
                return self._json(400, {"error": loc("unknown unit")})
            try:
                return self._json(200, unit_drift_diff(unit))
            except LookupError as e:
                return self._json(404, {"error": str(e)})
        if url.path == "/api/env/raw":
            app = q.get("app", "")
            if not service_dir(app):
                return self._json(400, {"error": loc("unknown service")})
            f = env_files(app)[1].get(q.get("file", ""))
            if f is None:
                return self._json(404, {"error": loc("unknown file")})
            return self._json(200, {"text": f.read_text()})
        if url.path in ("/api/env", "/api/disk", "/api/arch"):
            app = q.get("app", "")
            if not service_dir(app):
                return self._json(400, {"error": loc("unknown service")})
            if url.path == "/api/env":
                return self._json(200, {"files": env_view(app)})
            if url.path == "/api/disk":
                return self._json(200, disk(app))
            return self._json(200, arch(app))
        if url.path == "/api/tags":
            return self._json(200, {"tags": tag_list(q.get("image", ""))})
        if url.path == "/api/history":
            try:
                limite = max(1, min(500, int(q.get("limit", "100"))))
            except ValueError:
                limite = 100
            return self._json(200, {"entries": history_read(q.get("app") or None, limite)})
        if url.path.startswith("/api/history/"):
            e = history_get(url.path.rsplit("/", 1)[1])
            return self._json(200, e) if e else self._json(404, {"error": "history"})
        if url.path == "/api/stats":
            return self._json(200, {"stats": stats()})
        if url.path == "/api/news":
            return self._json(200, news(forcar=q.get("refresh") == "1"))
        if url.path == "/api/whatsnew":
            app = q.get("app", "")
            if not service_dir(app):
                return self._json(400, {"error": loc("unknown service")})
            return self._json(200, {"release": whats_new(app) or None})
        if url.path == "/api/notes":
            unit = q.get("unit", "")
            if not unit_exists(unit):
                return self._json(400, {"error": loc("unknown unit")})
            return self._json(200, notes(unit))
        if url.path == "/api/jobs/active":
            return self._json(200, {"job": jobs_active()})
        if url.path == "/api/stream":
            return self._stream()
        if url.path.startswith("/api/job/"):
            job = JOBS.get(url.path.rsplit("/", 1)[1])
            if not job:
                return self._json(404, {"error": "job"})
            desde = int(q.get("from", "0") or 0)
            return self._json(200, {"app": job.app, "action": job.action, "rc": job.rc, "cancelled": job.cancelled,
                                    "next": len(job.out), "output": "".join(job.out[desde:])})
        if url.path == "/api/shell":
            unit = q.get("unit", "")
            if unit != HOST_SHELL and not unit_exists(unit) and not is_sandbox_unit(unit):
                return self._json(400, {"error": loc("unknown unit")})
            if q.get("shell", "auto") not in wsterm.SHELL_CMDS:
                return self._json(400, {"error": loc("unknown action")})
            return self._shell(unit, q.get("shell", "auto"))
        if url.path == "/api/logs/stream":
            unit = q.get("unit", "")
            if log_source(unit) is None:
                return self._json(400, {"error": loc("unknown unit")})
            return self._stream_logs(unit, q.get("meta") == "1")
        if url.path == "/api/logs":
            unit = q.get("unit", "")
            if log_args(unit) is None:
                return self._json(400, {"error": loc("unknown unit")})
            if PREFIX:
                return self._json(200, {"output": ""})
            r = subprocess.run(["journalctl", "--user", *log_args(unit), "-n", "200",
                                "--no-pager", "-o", "short-iso"],
                               capture_output=True, text=True, timeout=30)
            return self._json(200, {"output": r.stdout + r.stderr})
        return self._json(404, {"error": "not found"})

    # POST --------------------------------------------------------------------

    def do_POST(self):
        invalidate_caches()               # anything a POST does changes what the next answer should say: before it and after it
        try:
            return self._post()
        finally:
            invalidate_caches()

    def _post(self):
        url = urlparse(self.path)
        if url.path == "/login":
            try:
                corpo = self._body()
            except ValueError:
                return self._json(413, {"error": "too large"})
            campos = {k: v[0] for k, v in parse_qs(corpo.decode(errors="replace")).items()}
            nome = normalize_user(campos.get("username"))
            if fail_locked(nome):
                return self._redirect("/login?e=8")
            if nome and check_login(nome, campos.get("password", "")):
                if totp_state(nome)["enabled"]:       # the password is half of it: the code comes next
                    return self._redirect("/login/2fa", [("Set-Cookie", f"{COOKIE_2FA}={make_cookie(self.token, 'pending', nome, PENDING_SECONDS)}; "
                                                          f"Path=/; HttpOnly; SameSite=Strict; Max-Age={PENDING_SECONDS}")])
                fail_clear(nome)
                return self._redirect("/", [self._login_cookie(nome)])
            fail_add(nome)
            time.sleep(1)
            return self._redirect("/login?e=1")
        if url.path == "/login/2fa":
            try:
                corpo = self._body()
            except ValueError:
                return self._json(413, {"error": "too large"})
            nome = self._pending()
            if not nome:
                return self._redirect("/login?e=9")
            if fail_locked(nome):
                return self._redirect("/login?e=8")
            codigo = parse_qs(corpo.decode(errors="replace")).get("code", [""])[0]
            if second_factor_ok(nome, codigo):
                fail_clear(nome)
                return self._redirect("/", [self._login_cookie(nome), ("Set-Cookie", f"{COOKIE_2FA}=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0")])
            fail_add(nome)
            time.sleep(1)
            return self._redirect("/login/2fa?e=7" if not fail_locked(nome) else "/login?e=8")
        if url.path == "/setup":
            # The first account: only while there is none (whoever gets here first makes it, as in any panel: do it right after installing).
            try:
                corpo = self._body()
            except ValueError:
                return self._json(413, {"error": "too large"})
            campos = {k: v[0] for k, v in parse_qs(corpo.decode(errors="replace")).items()}
            if load_users():
                return self._redirect("/login?e=6")
            nome, senha = normalize_user(campos.get("username")), campos.get("password", "")
            if not USER_RE.match(nome):
                return self._redirect("/login?e=4")
            if senha != campos.get("password2", ""):
                return self._redirect("/login?e=3")
            if len(senha) < PASSWORD_MIN:
                return self._redirect("/login?e=5")
            set_user(nome, senha)
            return self._redirect("/", [self._login_cookie(nome)])
        if not self._logged():
            return self._json(401, {"error": "login"})
        # A header a plain <form> cannot send: a page elsewhere that posts here
        # with the cookie still fails, without a CSRF token to keep in sync.
        if self.headers.get("X-QH-Store") != "1":
            return self._json(403, {"error": "missing X-QH-Store"})
        if url.path.startswith("/api/account/totp/"):
            try:
                d = json.loads(self._body() or b"{}")
            except (ValueError, json.JSONDecodeError):
                return self._json(400, {"error": loc("invalid request")})
            usuario = self._session()
            acao = url.path.rsplit("/", 1)[1]
            users = load_users()
            if acao == "reset":
                # A signed-in account takes two-factor off ANOTHER one (its phone was lost); its own asks for the password and a code.
                alvo = normalize_user(d.get("username"))
                if alvo == usuario:
                    return self._json(400, {"error": loc("your own two-factor is turned off with the password and a code")})
                if alvo not in users:
                    return self._json(404, {"error": loc("no such account")})
                users[alvo].pop("totp", None)
                users[alvo].pop("recovery", None)
                save_users(users)
                return self._json(200, {"ok": True})
            rec = users[usuario]
            if acao == "begin":
                if rec.get("totp", {}).get("enabled"):
                    return self._json(400, {"error": loc("two-factor is already on")})
                segredo = totp_new_secret()
                rec["totp"] = {"secret": segredo, "enabled": False, "last": 0}
                save_users(users)
                uri = totp_uri(usuario, segredo)
                return self._json(200, {"secret": segredo, "uri": uri, "qr": ["".join("1" if x else "0" for x in row) for row in qrmini.matrix(uri)]})
            if acao == "enable":
                pendente = rec.get("totp")
                if not pendente or pendente.get("enabled"):
                    return self._json(400, {"error": loc("start again: there is no code being set up")})
                contador = totp_check(pendente["secret"], str(d.get("code", "")))
                if not contador:
                    time.sleep(1)
                    return self._json(403, {"error": loc("the code is wrong")})
                pendente.update(enabled=True, last=contador)
                codigos = new_recovery_codes()
                rec["recovery"] = [_recovery_hash(c) for c in codigos]
                save_users(users)
                return self._json(200, {"ok": True, "codes": codigos}, [self._login_cookie(usuario)])
            if acao == "disable":
                if not rec.get("totp", {}).get("enabled"):
                    return self._json(400, {"error": loc("two-factor is not on")})
                if fail_locked(usuario):
                    return self._json(429, {"error": loc("too many attempts: wait 5 minutes")})
                if not (check_login(usuario, str(d.get("password", ""))) and second_factor_ok(usuario, str(d.get("code", "")))):
                    fail_add(usuario)
                    time.sleep(1)
                    return self._json(403, {"error": loc("the password or the code is wrong")})
                users = load_users()
                users[usuario].pop("totp", None)
                users[usuario].pop("recovery", None)
                save_users(users)
                fail_clear(usuario)
                return self._json(200, {"ok": True}, [self._login_cookie(usuario)])
            return self._json(404, {"error": "unknown"})
        if url.path in ("/api/account/password", "/api/account/user"):
            try:
                d = json.loads(self._body() or b"{}")
            except (ValueError, json.JSONDecodeError):
                return self._json(400, {"error": loc("invalid request")})
            usuario = self._session()
            if url.path == "/api/account/password":
                # Your own password: the old one is asked again, so a stolen cookie is not enough to take the account.
                nova = str(d.get("new", ""))
                if not check_login(usuario, str(d.get("current", ""))):
                    time.sleep(1)
                    return self._json(403, {"error": loc("the current password is wrong")})
                problema = user_problem(usuario, nova)
                if problema:
                    return self._json(400, {"error": problema})
                set_user(usuario, nova)
                return self._json(200, {"ok": True}, [self._login_cookie(usuario)])
            # An account made, or the password of another reset, by a signed-in one (they are all equals: each one runs the panel).
            nome, senha = normalize_user(d.get("username")), str(d.get("password", ""))
            problema = user_problem(nome, senha)
            if problema:
                return self._json(400, {"error": problema})
            set_user(nome, senha)
            return self._json(200, {"ok": True, "users": sorted(load_users())})
        if url.path == "/api/ui/background":
            try:
                dados = self._body(BG_MAX)
            except ValueError:
                return self._json(413, {"error": "the image is over 8 MB"})
            erro = ui_set_background(dados)
            return self._json(400, {"error": erro}) if erro else self._json(200, ui_settings())
        if url.path == "/api/look/icon-upload":
            app = parse_qs(url.query).get("app", [""])[0]
            if not service_dir(app):
                return self._json(400, {"error": loc("unknown service")})
            try:
                dados = self._body(ICON_MAX)
            except ValueError:
                return self._json(413, {"error": "the icon is over 1 MB"})
            erro = look_set_icon(app, dados)
            return self._json(400, {"error": erro}) if erro else self._json(200, {"look": look_load().get(app, {}), "icon": bool(dados)})
        if url.path.startswith("/api/files/"):
            try:
                if url.path == "/api/files/upload":
                    return self._file_upload(parse_qs(url.query))
                if url.path == "/api/files/op":
                    d0 = json.loads(self._body() or b"{}")
                    return self._json(200, files_change(d0 if isinstance(d0, dict) else {}))
            except hostctl.FsError as e:
                return self._json(e.code, {"error": str(e)})
            except (OSError, subprocess.TimeoutExpired, ValueError) as e:
                return self._json(502, {"error": str(e)})
        if url.path == "/api/iso/upload":
            return self._iso_upload(parse_qs(url.query))
        if url.path == "/api/backup/upload":
            app = parse_qs(url.query).get("app", [""])[0]
            if not service_dir(app):
                return self._json(400, {"error": loc("unknown service")})
            return self._upload(app)
        try:
            d = json.loads(self._body() or b"{}")
        except ValueError:
            return self._json(400, {"error": "json"})
        lang = "pt" if d.get("lang") == "pt" else "en"

        if url.path in ("/api/look", "/api/look/icon"):
            app = d.get("app", "")
            if not isinstance(app, str) or not service_dir(app):
                return self._json(400, {"error": loc("unknown service")})
            if url.path == "/api/look/icon":
                if d.get("remove"):
                    look_set_icon(app, b"")
                    return self._json(200, {"look": look_load().get(app, {}), "icon": False})
                origem = str(d.get("url") or "").strip()
                if origem.startswith(("/", "~")):
                    dados, erro = read_local_icon(origem)
                else:
                    if PREFIX and "QH_ICON_FETCH" not in os.environ:
                        return self._json(400, {"error": loc("a sandbox does not reach the network")})
                    dados, erro = fetch_icon(origem)
                erro = erro or look_set_icon(app, dados)
                if not erro:
                    look_set_src(app, origem)
                return self._json(400, {"error": erro}) if erro else self._json(200, {"look": look_load().get(app, {}), "icon": True})
            erros = look_save(app, {k: d[k] for k in ("title", "icon_bg", "icon_bg2", "icon_theme", "webui") if k in d})
            return self._json(400, {"error": "; ".join(erros)}) if erros else self._json(200, {"look": look_load().get(app, {})})
        if url.path in ("/api/import/compose", "/api/import/search"):
            # The image form: the one-service compose the engine makes from it (what the preview and the install then read), and
            # the search of Docker Hub (the only registry with a public one).
            import composeimport as CI
            try:
                if url.path.endswith("/search"):
                    if PREFIX and "QH_HUB_FETCH" not in os.environ:
                        return self._json(400, {"error": loc("a sandbox does not reach the network")})

                    def baixa(u):
                        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "qh-store"}), timeout=20) as f:
                            return f.read(1_000_000).decode()
                    return self._json(200, {"results": CI.hub_search(d.get("q"), baixa)})
                lista = lambda k: d.get(k) if isinstance(d.get(k), list) else []
                return self._json(200, {"compose": CI.compose_from_image(
                    d.get("image") or "", lista("ports"), lista("volumes"), lista("env"), d.get("restart") or "unless-stopped",
                    d.get("memory") or "", d.get("cpus") or "")})
            except (CI.Unsupported, ValueError, OSError) as e:
                return self._json(400, {"error": str(e)})
        if url.path == "/api/import/harden":
            # The probe of an imported app: DropCapability=ALL and ReadOnly tried unit by unit, what stays healthy is kept.
            nome = d.get("name")
            if not isinstance(nome, str) or not NOME.match(nome) or "import" not in I.instances.load(Path(PREFIX) if PREFIX else Path.home()).get(nome, {}):
                return self._json(400, {"error": loc("unknown service")})
            job = start_job(nome, "harden", qh(nome, "--harden", "--apply"), lang, origem=self.client_address[0])
            if job is None:
                return self._json(409, {"error": loc("another job is running")})
            return self._json(202, {"job": job.id})
        if url.path in ("/api/import/preview", "/api/import/install"):
            # A Docker Compose file turned into an app of its own (`qh --import -`): the preview is the engine's dry run, the
            # install is the same command with --apply, as a job, so verification and the tailnet node work as for any app.
            texto, nome = d.get("compose"), d.get("name")
            if (not isinstance(texto, str) or not texto.strip() or len(texto) > 200_000 or not isinstance(nome, str)
                    or not NOME.match(nome) or len(nome) > 30):
                return self._json(400, {"error": loc("unknown action")})
            if url.path.endswith("/preview"):
                try:
                    r = subprocess.run(qh("--import", "-", "--name", nome), input=texto, capture_output=True, text=True,
                                       env=qh_env(lang), cwd=ROOT, timeout=120)
                except (OSError, subprocess.SubprocessError):
                    return self._json(500, {"error": loc("could not read the draft")})
                saida = (r.stdout + r.stderr).strip()
                return self._json(200 if r.returncode == 0 else 400, {"ok": r.returncode == 0, "text": saida, "error": None if r.returncode == 0 else saida})
            job = start_job(nome, "install", qh("--import", "-", "--name", nome, "--apply"), lang, entrada=texto,
                            origem=self.client_address[0])
            if job is None:
                return self._json(409, {"error": loc("another job is running")})
            return self._json(202, {"job": job.id})
        if url.path in ("/api/instance/draft", "/api/instance/discard"):
            # The folder of an instance that does not exist yet, so the sheet can customize it before the install: kept in the
            # user's cache (never in the repository), unrecorded (nothing is installed, no unit is written), dropped by `discard`
            # or, stale, by the next qh run. The answer carries the app's catalog entry, built from that folder.
            casa = Path(PREFIX) if PREFIX else Path.home()
            if url.path.endswith("/draft"):
                app, nome = d.get("app", ""), d.get("name", "")
                base = I.APPS / app if NOME.match(app or "") else None
                if (base is None or not base.is_dir() or not isinstance(nome, str) or I.instances.is_instance(base)
                        or I.instances.refusal(base) or I.instances.name_problem(app, nome, I.taken_names(casa))):
                    return self._json(400, {"error": loc("unknown action")})
                try:
                    novo = I.create_instance(app, nome, casa, False, draft=True)
                except SystemExit as e:
                    return self._json(400, {"error": str(e)})
                try:
                    r = subprocess.run(qh("--catalog", novo), capture_output=True, text=True, env=qh_env(lang), cwd=ROOT, timeout=60)
                    entrada = apply_look(json.loads(r.stdout))["apps"][0]
                except (ValueError, IndexError, OSError, subprocess.SubprocessError):
                    shutil.rmtree(drafts_dir() / novo, ignore_errors=True)
                    return self._json(500, {"error": loc("could not read the draft")})
                return self._json(200, {"id": novo, "app": entrada})
            alvo = drafts_dir() / d.get("id", "")
            if not NOME.match(d.get("id") or "") or not alvo.is_dir() or not (alvo / I.instances.DRAFT).is_file():
                return self._json(400, {"error": loc("unknown action")})
            shutil.rmtree(alvo)
            return self._json(200, {"ok": True})
        if url.path in ("/api/custom/preview", "/api/custom/apply", "/api/custom/reset"):
            unit = d.get("unit", "")
            if not unit_exists(unit):
                return self._json(400, {"error": loc("unknown unit")})
            # Only a preview may look at a unit that is not installed yet (the form before an install).
            pre = bool(d.get("pre")) and url.path.endswith("/preview")
            if installed_unit(unit) is None and not pre:
                return self._json(404, {"error": loc("not installed")})
            reverter = url.path.endswith("/reset")
            try:
                plano = custom_plan(unit, {} if reverter else d.get("config") or {}, pre=pre)
            except LookupError as e:
                return self._json(404, {"error": str(e)})
            if url.path.endswith("/preview"):
                return self._json(200, {k: v for k, v in plano.items() if k not in ("desired", "base_text")})
            if plano["errors"] and not reverter:
                return self._json(400, {"error": "; ".join(plano["errors"]), "errors": plano["errors"]})
            novos = [] if reverter else new_volume_dirs(plano["base_text"], plano)
            texto = None if reverter else plano["text"]
            pasta = next(app_glob(f"*/{unit}.container")).parent.name
            job = start_job(pasta, "revert" if reverter else "customize", [], lang,
                            lambda: apply_override(unit, texto, novos, plano.get("new_network"), defer=bool(d.get("defer")) and not reverter),
                            origem=self.client_address[0], unit=unit)
            if job is None:
                return self._json(409, {"error": loc("another job is running")})
            return self._json(202, {"job": job.id})

        if url.path in ("/api/custom/commit", "/api/custom/discard"):
            unit = d.get("unit", "")
            if not unit_exists(unit) or installed_unit(unit) is None:
                return self._json(400, {"error": loc("unknown unit")})
            fn = apply_pending if url.path.endswith("/commit") else discard_pending
            job = start_job(unit_pasta(unit), "customize", [], lang, lambda: fn(unit), origem=self.client_address[0], unit=unit)
            if job is None:
                return self._json(409, {"error": loc("another job is running")})
            return self._json(202, {"job": job.id})

        if url.path in ("/api/custom/dropin-check", "/api/custom/dropin-save"):
            unit = d.get("unit", "")
            if not unit_exists(unit):
                return self._json(400, {"error": loc("unknown unit")})
            rev = dropin_review(unit, d.get("text"))
            if url.path.endswith("-check"):
                return self._json(200, rev)
            if installed_unit(unit) is None:
                return self._json(404, {"error": loc("not installed")})
            if rev["errors"]:
                return self._json(400, {"error": "; ".join(rev["errors"]), **rev})
            if rev["warnings"] and d.get("ack") is not True:
                return self._json(400, {"error": loc("confirm the warnings to go on"), "need_ack": True, **rev})
            texto = None if rev["empty"] else d["text"]
            app = unit_pasta(unit)
            job = start_job(app, "custom-dropin", [], lang, lambda: apply_custom_dropin(unit, texto, defer=bool(d.get("defer"))),
                            origem=self.client_address[0], unit=unit)
            if job is None:
                return self._json(409, {"error": loc("another job is running")})
            return self._json(202, {"job": job.id})

        if url.path in ("/api/custom/unit-check", "/api/custom/unit-save", "/api/custom/unit-reset"):
            unit = d.get("unit", "")
            if not unit_exists(unit):
                return self._json(400, {"error": loc("unknown unit")})
            app = unit_pasta(unit)
            if url.path.endswith("-check"):
                return self._json(200, unit_review(unit, d.get("text")))
            if installed_unit(unit) is None:
                return self._json(404, {"error": loc("not installed")})
            texto = None
            if url.path.endswith("-save"):
                texto = d.get("text")
                rev = unit_review(unit, texto)
                if rev["errors"]:
                    return self._json(400, {"error": "; ".join(rev["errors"]), **rev})
                if rev["warnings"] and d.get("ack") is not True:
                    return self._json(400, {"error": loc("confirm the warnings to go on"), "need_ack": True, **rev})
                if not rev["changed"]:
                    texto = None                       # the same as the repository's: nothing is custom
            job = start_job(app, "custom-unit", [], lang, lambda: apply_custom_unit(app, unit, texto),
                            origem=self.client_address[0], unit=unit)
            if job is None:
                return self._json(409, {"error": loc("another job is running")})
            return self._json(202, {"job": job.id})

        if url.path == "/api/env/raw/save":
            app, nome, texto = d.get("app", ""), d.get("file", ""), d.get("text")
            if not service_dir(app):
                return self._json(400, {"error": loc("unknown service")})
            if env_files(app)[1].get(nome) is None:
                return self._json(400, {"error": loc("unknown file")})
            erros = env_text_check(texto)
            if erros:
                return self._json(400, {"error": "; ".join(erros), "errors": erros})
            principal = I.Service(app, PREFIX).main_unit()
            usam = next((x["units"] for x in env_view(app) if x["file"] == nome), []) \
                or ([principal.stem] if principal else [])
            cmd = [["systemctl", "--user", "try-restart", u] for u in usam]
            job = start_job(app, "env", cmd, lang, lambda: env_raw_save(app, nome, texto),
                            origem=self.client_address[0])
            if job is None:
                return self._json(409, {"error": loc("another job is running")})
            return self._json(202, {"job": job.id})
        if url.path == "/api/secret":
            # A typed secret replaced after the install (an expired Tailscale auth key): qh checks it with the app's
            # `validate`, stores it and restarts what uses it. The value goes to qh on stdin, never on its command line.
            app, nome, valor = d.get("app", ""), d.get("secret", ""), d.get("value")
            if not service_dir(app):
                return self._json(400, {"error": loc("unknown service")})
            if nome not in asks(app)[0]:
                return self._json(400, {"error": f"{nome}: " + loc("not asked by this service")})
            campo = (manifest.load(service_dir(app)).get("ask") or {}).get(nome)
            if not isinstance(valor, str) or "\n" in valor.strip() or not (valor.strip() or (campo or {}).get("default")):
                return self._json(400, {"error": f"{nome}: " + loc("empty value")})
            valor = valor.strip() or campo["default"]      # empty: an optional secret goes back to its default
            erro = manifest.check_value(campo, valor.strip(), lang) if campo else None
            if erro:
                return self._json(400, {"error": f"{nome}: {erro}"})
            job = start_job(app, "secret", qh(app, "--secret", nome, "--apply"), lang, entrada=valor.strip(),
                            origem=self.client_address[0])
            if job is None:
                return self._json(409, {"error": loc("another job is running")})
            return self._json(202, {"job": job.id})
        if url.path == "/api/env/save":
            app = d.get("app", "")
            if not service_dir(app):
                return self._json(400, {"error": loc("unknown service")})
            mudar, desligar = d.get("set") or {}, d.get("off") or []
            if not (isinstance(mudar, dict) and isinstance(desligar, list)
                    and all(isinstance(k, str) for k in [*mudar, *desligar])):
                return self._json(400, {"error": "set/off"})
            nome = d.get("file", "")
            try:                                   # refused here, before any job exists
                env_check(app, nome, mudar, desligar)
            except ValueError as e:
                return self._json(400, {"error": str(e)})
            principal = I.Service(app, PREFIX).main_unit()
            usam = next((x["units"] for x in env_view(app) if x["file"] == nome), []) \
                or ([principal.stem] if principal else [])
            # try-restart: a stopped service is not started by editing its settings.
            cmd = [["systemctl", "--user", "try-restart", u] for u in usam]
            job = start_job(app, "env", cmd, lang, lambda: env_save(app, nome, mudar, desligar),
                            origem=self.client_address[0])
            if job is None:
                return self._json(409, {"error": loc("another job is running")})
            return self._json(202, {"job": job.id})

        if url.path == "/api/svc/config":
            app, slot = d.get("app", ""), d.get("slot", "")
            valores = d.get("values") or {}
            if not service_dir(app) or not isinstance(valores, dict):
                return self._json(400, {"error": loc("unknown service")})
            erro = svc_config(app, slot, valores)
            return self._json(400, {"error": erro}) if erro else self._json(200, {"apps": svc_state(force=True)})
        if url.path == "/api/ui":
            erros = ui_save({k: v for k, v in d.items() if k != "lang"}) if isinstance(d, dict) else ["an object"]
            return self._json(400, {"error": "; ".join(erros)}) if erros else self._json(200, ui_settings())
        if url.path == "/api/alerts":
            atual = A.load(alert_home())
            if d.get("clear_token"):
                atual["token"] = ""
            novo = {**atual, **{k: v for k, v in d.items() if k in A.DEFAULTS and k != "token"}}
            if d.get("token"):
                novo["token"] = d["token"]
            cfg, erros = A.clean(novo)
            if erros:
                return self._json(400, {"error": "; ".join(erros)})
            A.save(cfg, alert_home())
            return self._json(200, {"config": A.public(cfg)})
        if url.path == "/api/alerts/test":
            cfg = A.load(alert_home())
            if not (cfg["server"] and cfg["topic"]):
                return self._json(400, {"error": "set the server and the topic first"})
            erro = A.push(cfg, {"kind": "test", "title": "Quadlet store: test", "message": "Alerts are working."})
            return self._json(200 if not erro else 502, {"ok": not erro, **({"error": erro} if erro else {})})
        if url.path == "/api/vars":
            nome, valor = str(d.get("name") or "").strip(), str(d.get("value") or "").strip()
            if not re.fullmatch(r"[A-Z][A-Z0-9_]*", nome) or not valor or "\n" in valor or any(c.isspace() for c in valor):
                return self._json(400, {"error": loc("give a variable name and a path with no spaces")})
            args = ["--set-var", f"{nome}={valor}", *(["--copy-data"] if d.get("copy") else []), "--apply"]
            job = start_job("_host", "set-var", [qh(*args)], lang, origem=self.client_address[0], continuar=True)
            if job is None:
                return self._json(409, {"error": loc("another job is running")})
            return self._json(202, {"job": job.id})
        if url.path == "/api/arr-link":
            u, senha = str(d.get("user") or "").strip(), str(d.get("password") or "")
            if "\n" in u or "\n" in senha or bool(u) != bool(senha):
                return self._json(400, {"error": loc("give the qBittorrent user and password, or neither")})
            args = ["--arr-link", "--apply", *(["--qbit-stdin"] if u else [])]
            job = start_job("_host", "arr-link", [qh(*args)], lang, entrada=f"{u}\n{senha}" if u else None,
                            origem=self.client_address[0], continuar=True)
            if job is None:
                return self._json(409, {"error": loc("another job is running")})
            return self._json(202, {"job": job.id})
        if url.path == "/api/sandboxes":
            return self._post_sandboxes(d, lang)
        if url.path == "/api/tailnet-clean":
            # The API token (the cleanup of the tailnet's nodes) goes in through stdin and is never read back; the rest is the dry-run and the real run.
            acao = d.get("action", "")
            if acao == "key":
                valor = str(d.get("value") or "").strip()
                if not re.fullmatch(r"tskey-api-[A-Za-z0-9_-]{8,}", valor) and "QH_TAILSCALE_API" not in os.environ:
                    return self._json(400, {"error": loc("that is not an API access token (it starts with tskey-api-)")})
                job = start_job("_host", "tailnet-key", [qh("--tailnet-key")], lang, entrada=valor, origem=self.client_address[0])
            elif acao in ("plan", "apply"):
                dias = d.get("days")
                if dias is not None and not (isinstance(dias, int) and not isinstance(dias, bool) and 1 <= dias <= 365):
                    return self._json(400, {"error": loc("days is a number from 1 to 365")})
                args = ["--tailnet-prune", *(["--tailnet-days", str(dias)] if dias else []), *(["--apply"] if acao == "apply" else [])]
                job = start_job("_host", "tailnet-prune" if acao == "apply" else "tailnet-plan", [qh(*args)], lang, origem=self.client_address[0])
            else:
                return self._json(400, {"error": loc("unknown action")})
            if job is None:
                return self._json(409, {"error": loc("another job is running")})
            return self._json(202, {"job": job.id})
        if url.path == "/api/network":
            modo = d.get("mode", "")
            url_h, nome = str(d.get("server_url") or "").strip(), str(d.get("tailnet") or "").strip()
            erros = N.check(modo, url_h, nome)
            if erros:
                return self._json(400, {"error": "; ".join(erros)})
            args = ["--network", modo, *(["--tailnet", nome] if nome else []), *(["--login-server", url_h] if modo == "headscale" and url_h else []), "--apply"]
            job = start_job("_host", "network", [qh(*args)], lang, origem=self.client_address[0], continuar=True)
            if job is None:
                return self._json(409, {"error": loc("another job is running")})
            return self._json(202, {"job": job.id})
        if url.path == "/api/health/run":
            unit = d.get("unit", "")
            if not unit_exists(unit):
                return self._json(400, {"error": loc("unknown unit")})
            if PREFIX and "QH_PODMAN" not in os.environ:
                return self._json(409, {"error": loc("not running")})
            if not (inspect_unit(unit) or {}).get("State", {}).get("Running"):
                return self._json(409, {"error": loc("not running")})
            rc, saida, estado = health_run(unit)
            return self._json(200, {"rc": rc, "output": saida, "health": estado})
        if url.path == "/api/containers/action":
            nome, acao = d.get("name", ""), d.get("action", "")
            if acao not in ("start", "stop", "remove") or not isinstance(nome, str):
                return self._json(400, {"error": loc("unknown action")})
            alvo = next((c for c in containers_state() if c["name"] == nome), None)
            if alvo is None:
                return self._json(404, {"error": loc("unknown container")})
            if alvo["origin"] == "qh":
                return self._json(400, {"error": loc("this container belongs to an app: use the app's controls")})
            if acao == "remove":
                if alvo["state"] == "running":
                    return self._json(400, {"error": loc("stop it first")})
                if d.get("confirm") != nome:
                    return self._json(400, {"error": loc("type the container name to confirm")})
            job = start_job("_host", f"container-{acao}", [], lang, lambda: container_action(nome, acao), origem=self.client_address[0])
            if job is None:
                return self._json(409, {"error": loc("another job is running")})
            return self._json(202, {"job": job.id})
        if url.path == "/api/images/rm":
            iid = d.get("id", "")
            if not isinstance(iid, str) or not re.fullmatch(r"[0-9a-f]{12,64}", iid):
                return self._json(400, {"error": "id"})
            alvo = next((i for i in images_state() if i["id"] == iid), None)
            if alvo is None:
                return self._json(404, {"error": loc("unknown action")})
            if not alvo["removable"]:
                return self._json(400, {"error": loc("this image is in use or an installed unit asks for it: not removed")})
            job = start_job("_host", "image-rm", [], lang, lambda: image_remove(iid), origem=self.client_address[0])
            if job is None:
                return self._json(409, {"error": loc("another job is running")})
            return self._json(202, {"job": job.id})
        if url.path == "/api/migrate":
            # An install made under an app the repository split (media-stack): moved to the apps that replaced it.
            velho = d.get("from", "")
            if velho not in migrate.MIGRATIONS:
                return self._json(400, {"error": loc("unknown action")})
            casa = Path(PREFIX) if PREFIX else Path.home()
            achados = [x for x in migrate.legacy(casa) if x["from"] == velho]
            if not achados:
                return self._json(404, {"error": loc("nothing to do")})
            novos = [u["new"] for u in achados[0]["units"]]
            job = start_job("_host", "migrate", [qh("--migrate", velho, "--apply")], lang, origem=self.client_address[0], refrescar=novos)
            if job is None:
                return self._json(409, {"error": loc("another job is running")})
            return self._json(202, {"job": job.id, "apps": novos})
        if url.path == "/api/power":
            # Reboot or power off the machine, now or later (polkit lets the logged-in user do it). Not while a job
            # runs: a restart in the middle of an update leaves a half-written unit. The answer goes out first.
            base, rodar = Path(PREFIX or Path.home()), power_run()
            if d.get("action") == "cancel":
                hostctl.cancel(base, rodar)
                return self._json(200, {"scheduled": None})
            verbo = {"reboot": "reboot", "poweroff": "poweroff"}.get(d.get("action", ""))
            if not verbo:
                return self._json(400, {"error": loc("unknown action")})
            if "minutes" in d or "at" in d:
                try:
                    espera = hostctl.delay_of(d.get("minutes"), d.get("at"))
                except ValueError:
                    return self._json(400, {"error": loc("pick a time between a minute and a week from now")})
                feito = hostctl.schedule(base, verbo, espera, rodar)
                if feito is None:
                    return self._json(502, {"error": "systemd-run"})
                return self._json(202, {"scheduled": feito})
            if JOB_LOCK.locked():
                return self._json(409, {"error": loc("another job is running")})
            if not PREFIX:                  # a sandbox does not touch the machine
                threading.Timer(2.0, lambda: subprocess.run(["systemctl", verbo], check=False)).start()
            return self._json(202, {"action": verbo})

        if url.path == "/api/settings":
            modo = d.get("access", "")
            if modo not in I.ACCESS_MODES:
                return self._json(400, {"error": loc("unknown action")})
            cmds = [qh("--set-access", modo)]
            if d.get("apply"):
                # Bring the services that do not follow the new rule in line: an update each, which restarts it. A header before
                # each one says which it is, and how far along the whole run is (the page draws a bar from it).
                fora = I.access_drift(modo, PREFIX)
                for i, x in enumerate(fora, 1):
                    cmds += [["echo", f"\n=== [{i}/{len(fora)}] {x} ==="], qh(x, "--update", "--apply")]
            job = start_job("_host", "settings", cmds, lang, origem=self.client_address[0], continuar=True)
            if job is None:
                return self._json(409, {"error": loc("another job is running")})
            return self._json(202, {"job": job.id})

        if url.path in ("/api/registries/login", "/api/registries/logout"):
            if url.path.endswith("/login"):
                ok, msg = registry_login(d.get("host", ""), d.get("user", ""), d.get("password", ""))
            else:
                ok, msg = registry_logout(d.get("host", ""))
            if not ok:
                return self._json(400, {"error": msg or loc("unknown action")})
            return self._json(200, {"ok": True, "message": msg, "registries": registries_list()})

        if url.path == "/api/tz":
            # The zone every app runs in: saved by qh (a new install follows it); with `apply`, every installed app that has a `TZ`
            # gets it and restarts. An empty zone drops the choice.
            zona = d.get("zone", "")
            if not isinstance(zona, str) or (zona and not I.valid_tz(zona)):
                return self._json(400, {"error": loc("not a time zone this host knows")})
            cmds = [qh("--set-tz", zona or "default")]
            if d.get("apply"):
                if not zona:
                    return self._json(400, {"error": loc("pick a time zone to apply")})
                cmds.append(qh("--apply-tz", "--apply"))
            job = start_job("_host", "tz", cmds, lang, origem=self.client_address[0], continuar=True)
            if job is None:
                return self._json(409, {"error": loc("another job is running")})
            return self._json(202, {"job": job.id})

        if url.path == "/api/update-all":
            # Every installed service with something to take, one after the other: a failure does not stop
            # the rest, and the job says at the end that one did. Backups are not taken here; the box next
            # to a single Update does that, and an update of everything is the sum of those.
            quais = apps_with_update(lang)
            if not quais:
                return self._json(400, {"error": loc("nothing to update")})
            # A header before each service says which one is being updated now.
            cmds = [c for i, (app, tipo) in enumerate(quais, 1) for c in
                    [["echo", f"\n=== [{i}/{len(quais)}] {app} ==="],
                     *(upgrade_cmds(app) if tipo == "upgrade" else [qh(app, "--update", "--apply")])]]
            job = start_job("_host", "update-all", cmds, lang, refrescar=[a for a, _ in quais],
                            origem=self.client_address[0], continuar=True)
            if job is None:
                return self._json(409, {"error": loc("another job is running")})
            return self._json(202, {"job": job.id, "apps": [a for a, _ in quais]})

        if url.path in ("/api/db/dump", "/api/db/restore"):
            unit = d.get("unit", "")
            if not unit_exists(unit):
                return self._json(400, {"error": loc("unknown unit")})
            try:
                kind, user, banco, nome, senha, env = db_target(unit)
            except ValueError as e:
                return self._json(400, {"error": str(e)})
            if url.path.endswith("/dump"):
                fn, acao = (lambda: dump_database(unit)), "dump"
            else:
                arquivo = d.get("file", "")
                if dump_file(unit, arquivo) is None:
                    return self._json(404, {"error": loc("unknown dump")})
                if d.get("confirm") != banco:       # the database's name, typed: this replaces what it holds
                    return self._json(400, {"error": loc("type the database name to confirm")})
                fn, acao = (lambda: restore_database(unit, arquivo)), "dump-restore"
            job = start_job(unit_pasta(unit), acao, [], lang, fn, origem=self.client_address[0], unit=unit)
            if job is None:
                return self._json(409, {"error": loc("another job is running")})
            return self._json(202, {"job": job.id})

        if url.path == "/api/run":
            app, action = d.get("app", ""), d.get("action", "")
            if not service_dir(app):
                return self._json(400, {"error": loc("unknown service")})
            extra = flags(app, action, d.get("file", ""))
            if extra is None:
                return self._json(400, {"error": loc("unknown action") if action not in ACOES
                                        else loc("no such backup of this service")})
            recusa = install_refusal(app, lang) if action == "install" else None
            if recusa:
                return self._json(400, {"error": recusa})
            segredos, variaveis = d.get("secrets") or {}, d.get("vars") or {}
            if not (isinstance(segredos, dict) and isinstance(variaveis, dict)
                    and all(isinstance(v, str) for v in [*segredos.values(), *variaveis.values()])):
                return self._json(400, {"error": "secrets/vars"})
            # An install takes the services it needs along, and the answers
            # for all of them: each name goes to the service that asks it.
            cadeia = chain(app) if action == "install" else [app]
            dono_s, dono_v = {}, {}
            for x in cadeia:
                manuais, nomes = asks(x)
                for n in manuais:
                    dono_s.setdefault(n, x)
                for n in nomes:
                    dono_v.setdefault(n, x)
            fora = sorted(set(segredos) - set(dono_s)) + sorted(set(variaveis) - set(dono_v))
            if fora:
                return self._json(400, {"error": f"{', '.join(fora)}: "
                                        + loc("not asked by this service")})

            # What the manifest's `ask` says about each answer (length, format, a number's range).
            for dono, valores in ((dono_s, segredos), (dono_v, variaveis)):
                for n, v in valores.items():
                    campo = (manifest.load(service_dir(dono[n])).get("ask") or {}).get(n)
                    erro = manifest.check_value(campo, v.strip(), lang) if campo else None
                    if erro:
                        return self._json(400, {"error": f"{n}: {erro}"})

            def prepare():
                for x in cadeia:
                    if provision(x, {n: v for n, v in segredos.items() if dono_s[n] == x},
                                 {n: v for n, v in variaveis.items() if dono_v[n] == x}) is False:
                        return False
                return True
            if action != "install" or not (segredos or variaveis):
                prepare = None
            entrada = None
            if action == "remove" and d.get("purge"):
                # Deleting the data: the service's name typed, the way a restore asks for it, and qh asks it
                # again on its own stdin. Nothing but a typed name reaches `--purge`.
                entrada = d.get("confirm", "")
                if not isinstance(entrada, str) or entrada.strip() != app:
                    return self._json(400, {"error": loc("this deletes the data, secrets and .env: "
                                                         "type the service name to confirm")})
                extra = [*extra, "--purge"]
            if action == "restore":
                # The same guard the terminal has: the name, typed by the person.
                entrada = d.get("confirm", "")
                if not isinstance(entrada, str) or entrada.strip() != app:
                    return self._json(400, {"error": loc("a restore overwrites the data: "
                                                         "type the service name to confirm")})
            nova = d.get("instance")
            # An app whose `variants` make each answer a system of its own installs as that system: named, titled and with the logo of it
            if action == "install" and not nova and (I.APPS / app).is_dir() and not I.instances.is_instance(I.APPS / app):
                resp = {x.get("key"): x.get("value") for x in (d.get("choices") or []) if isinstance(x, dict)}
                variante = manifest.variant_of(manifest.load(I.APPS / app), resp)
                if variante:
                    nova = variante["name"]
                    if I.instances.name_problem(app, nova, I.taken_names(Path(PREFIX) if PREFIX else Path.home())):
                        return self._json(400, {"error": loc("this system is already installed as") + f" {app}-{nova}"})
            if nova:
                base = I.APPS / app
                if (action != "install" or not isinstance(nova, str) or not base.is_dir() or I.instances.is_instance(base)
                        or I.instances.name_problem(app, nova, I.taken_names(Path(PREFIX) if PREFIX else Path.home()))):
                    return self._json(400, {"error": loc("unknown action")})
                extra = [*extra, f"--instance={nova}"]
            escolhas = d.get("options") or {}
            if escolhas:
                ops = (manifest.load(app_dir(app)).get("options") or {})
                if (action != "install" or not isinstance(escolhas, dict)
                        or any(k not in ops or v not in ops[k]["values"] for k, v in escolhas.items())):
                    return self._json(400, {"error": loc("unknown action")})
                extra = [*extra, *(f"--option={k}={v}" for k, v in escolhas.items())]
            respostas = d.get("choices") or []
            if respostas:
                extras_choice = choice_args(app, respostas) if action == "install" else None
                if extras_choice is None:
                    return self._json(400, {"error": loc("unknown action")})
                extra = [*extra, *extras_choice]
            cmd = qh(app, *extra, "--apply")
            custom = d.get("custom") or {}
            depois = None
            if custom:
                # A customization made before the install: validated now, against the unit as it will be
                # written, and applied once the install has put the unit there.
                if action != "install" or not isinstance(custom, dict):
                    return self._json(400, {"error": loc("unknown action")})
                planos, envs = {}, {}
                for nome, cfg in custom.items():
                    caminho = next(app_glob(f"*/{nome}.container"), None) if unit_exists(nome) else None
                    if caminho is None or caminho.parent.name != (f"{app}-{nova}" if nova else app):
                        return self._json(400, {"error": loc("unknown unit")})
                    cfg = dict(cfg) if isinstance(cfg, dict) else cfg
                    # The variables of the `.env` the sheet showed filled in: only the ones the person changed, and only keys the example has.
                    pedido = cfg.pop("envfile", None) if isinstance(cfg, dict) else None
                    if pedido:
                        padrao = {e["key"]: e["value"] for e in env_file_defaults(nome)}
                        if (not isinstance(pedido, dict) or any(k not in padrao for k in pedido)
                                or any(not isinstance(v, str) or "\n" in v or "\r" in v or len(v) > ENV_VALOR_MAX or (v != padrao[k] and "${" in v)
                                       for k, v in pedido.items())):
                            return self._json(400, {"error": f"{nome}: " + loc("a variable of the .env that does not exist, or a value that is not valid")})
                        mudou = {k: v for k, v in pedido.items() if v != padrao[k]}
                        if mudou:
                            envs[nome] = mudou
                    plano = custom_plan(nome, cfg, pre=True)
                    if plano["errors"]:
                        return self._json(400, {"error": f"{nome}: " + "; ".join(plano["errors"]), "errors": plano["errors"]})
                    if plano["text"] is not None:
                        planos[nome] = plano

                def depois(planos=planos, envs=envs):
                    feito = True
                    for nome, valores in envs.items():           # the .env the install has just written
                        arq = I.Service(f"{app}-{nova}" if nova else app, PREFIX or None).env_file_for(nome)
                        for chave, valor in valores.items():
                            if arq and Path(arq).exists():
                                I.set_env_value(arq, chave, valor)
                                print(f"  {loc('written in the .env')}: {chave}={valor}")
                            else:
                                print(f"  {loc('no .env to write')} {chave}")
                                feito = False
                    for nome, plano in planos.items():
                        print(f"\n{loc('applying the customization of')} {nome}:")
                        feito = apply_override(nome, plano["text"], new_volume_dirs(plano["base_text"], plano), plano.get("new_network")) and feito
                    return feito
                if not planos and not envs:
                    depois = None
            unidades_proprias = d.get("custom_units") or {}
            if unidades_proprias:
                # The person's own `.container` for a unit of this service, chosen before the install: reviewed now
                # (blocking errors; warnings only with `ack`), written beside the store's settings, and the install
                # then reads it in place of the repository's file.
                if action != "install" or not isinstance(unidades_proprias, dict):
                    return self._json(400, {"error": loc("unknown action")})
                escritos = {}
                for nome, texto in unidades_proprias.items():
                    if not unit_exists(nome) or unit_pasta(nome) != (f"{app}-{nova}" if nova else app):
                        return self._json(400, {"error": loc("unknown unit")})
                    rev = unit_review(nome, texto)
                    if rev["errors"]:
                        return self._json(400, {"error": f"{nome}: " + "; ".join(rev["errors"]), **rev})
                    if rev["warnings"] and d.get("ack") is not True:
                        return self._json(400, {"error": loc("confirm the warnings to go on"), "need_ack": True, **rev})
                    if rev["changed"]:
                        escritos[nome] = texto
                if escritos:
                    previo = prepare

                    def prepare(previo=previo, escritos=escritos):
                        for nome, texto in escritos.items():
                            arq = unit_custom_file(nome)
                            arq.parent.mkdir(parents=True, exist_ok=True)
                            arq.write_text(texto)
                            print(f"  {loc('your own .container saved')}: {nome}")
                        return previo() if previo else True
            dropins_proprios = d.get("custom_dropins") or {}
            if dropins_proprios:
                # The person's own lines for a unit (the sheet's "Your own lines"), chosen before the install: reviewed now and
                # written as `<unit>.container.d/60-custom.conf` once the install has put the unit there.
                if action != "install" or not isinstance(dropins_proprios, dict):
                    return self._json(400, {"error": loc("unknown action")})
                dropins = {}
                for nome, texto in dropins_proprios.items():
                    if not unit_exists(nome) or unit_pasta(nome) != (f"{app}-{nova}" if nova else app):
                        return self._json(400, {"error": loc("unknown unit")})
                    rev = dropin_review(nome, texto)
                    if rev["errors"]:
                        return self._json(400, {"error": f"{nome}: " + "; ".join(rev["errors"]), **rev})
                    if rev["warnings"] and d.get("ack_dropin") is not True:
                        return self._json(400, {"error": loc("confirm the warnings to go on"), "need_ack": True, **rev})
                    if not rev["empty"]:
                        dropins[nome] = texto
                if dropins:
                    antes_dropin = depois

                    def depois(antes_dropin=antes_dropin, dropins=dropins):
                        feito = antes_dropin() if antes_dropin else True
                        for nome, texto in dropins.items():
                            feito = apply_custom_dropin(nome, texto) and feito
                        return feito
            # The look chosen in the install sheet of an app whose system is picked in the form (Windows: windows-11, windows-xp…): the instance
            # does not exist yet, so it is written once the install is done, under the name it ends up with.
            look_pedido = d.get("look")
            if look_pedido is not None:
                if action != "install" or not nova or not isinstance(look_pedido, dict):
                    return self._json(400, {"error": loc("unknown action")})
                look_ok, look_erros = look_clean(look_pedido)
                if look_erros:
                    return self._json(400, {"error": "; ".join(look_erros)})
                if look_ok:
                    antes_look = depois

                    def depois(antes_look=antes_look, look_ok=look_ok, alvo=f"{app}-{nova}"):
                        feito = antes_look() if antes_look else True
                        return (not look_save(alvo, look_ok)) and feito
            acesso = d.get("access")
            if acesso is not None:
                # The access chosen in the custom install sheet: the app's exception, saved before qh writes its units.
                if action != "install" or acesso not in I.ACCESS_MODES:
                    return self._json(400, {"error": loc("unknown action")})

                def prepare(previo=prepare, modo=acesso, alvo=f"{app}-{nova}" if nova else app):
                    I.save_app_access(alvo, modo, Path(PREFIX) if PREFIX else None)
                    return previo() if previo else True
            quando = d.get("trial")
            if quando:
                # Install to try it: qh removes it by itself, by a timer. Only the service asked
                # for — what it pulled in along stays, as it may be somebody else's.
                if action != "install":
                    return self._json(400, {"error": loc("unknown action")})
                try:
                    trials.parse_duration(quando)
                except (ValueError, TypeError) as e:
                    return self._json(400, {"error": str(e)})
                cmd = qh(app, "--apply", "--trial", quando, *(["--trial-purge"] if d.get("trial_purge") else []))
            if action == "upgrade":
                # The version is taken in the repository first — it stays the
                # source, and the change is there to review and commit — then
                # brought to the host by the same --update as always.
                algum, todos = pinning(app)
                if PREFIX and not todos:
                    return self._json(400, {"error": loc("an upgrade edits the repository, "
                                                         "which a sandbox does not have")})
                cmd = upgrade_cmds(app)
            if d.get("backup_first"):
                # Opt-in safety net: the same cold backup the Backups screen makes, then the update.
                # Chained, so a backup that fails stops the update before it touches anything.
                if action not in ("update", "upgrade"):
                    return self._json(400, {"error": loc("unknown action")})
                if not I.Service(app, PREFIX).volume_roots():
                    return self._json(400, {"error": loc("this service keeps no data to back up")})
                antes = qh(app, *flags(app, "backup"), "--apply")
                cmd = [antes, *(cmd if cmd and isinstance(cmd[0], list) else [cmd])]
            if action == "install" and len(cadeia) > 1:
                cmd = [qh(x, "--apply") for x in cadeia[:-1]] + [cmd] if quando else [qh(x, "--apply") for x in cadeia]
            if action == "access":
                # An exception for this service, then the update that writes it
                # into the unit. `default` drops it, back to the rule.
                modo = d.get("mode", "")
                if modo not in I.ACCESS_MODES + ("default",):
                    return self._json(400, {"error": loc("unknown action")})
                cmd = [qh("--set-access", modo, app)]
                if I.Service(app, PREFIX).installed():
                    cmd.append(qh(app, "--update", "--apply"))
            desfazer = qh(app, "--remove", *([f"--instance={nova}"] if nova else []), "--apply") if action == "install" else None
            job = start_job(app, action, cmd, lang, prepare, entrada, refrescar=cadeia,
                            origem=self.client_address[0], depois=depois, desfazer=desfazer)
        elif url.path.startswith("/api/job/") and url.path.endswith("/cancel"):
            job = JOBS.get(url.path.split("/")[3])
            if not job:
                return self._json(404, {"error": "job"})
            if job.action != "install":
                return self._json(409, {"error": loc("only an install can be cancelled")})
            return self._json(200, {"cancelled": cancel_job(job)})
        elif url.path == "/api/prune":
            tipo = d.get("kind", "")
            if tipo not in resources.KINDS:
                return self._json(400, {"error": loc("unknown action")})
            if PREFIX and "QH_PODMAN" not in os.environ:
                return self._json(400, {"error": loc("a sandbox has no podman images to prune")})
            # Volumes are data: the word typed, like a restore's service name. The CLI is told it was asked.
            if tipo == "volumes" and d.get("confirm") != "volumes":
                return self._json(400, {"error": loc("removing volumes deletes data: type `volumes` to confirm")})
            cmd = [sys.executable, str(ROOT / "resources.py"), "prune", tipo, "--apply", "--confirmed"]
            if PREFIX:
                cmd += ["--prefix", PREFIX]
            job = start_job("_host", "prune", cmd, lang, origem=self.client_address[0])
        elif url.path == "/api/control":
            # Play, pause and stop for the whole service. Play also lifts a pause; pause freezes the
            # running containers (`podman pause`) and leaves the units active; stop stops every unit
            # of the service together, so no dependency is left writing.
            app, verbo = d.get("app", ""), d.get("verb", "")
            if not service_dir(app):
                return self._json(400, {"error": loc("unknown service")})
            if verbo not in ("play", "pause", "stop"):
                return self._json(400, {"error": loc("unknown action")})
            cmd, acao = control_cmds(app, verbo)
            if not cmd:
                return self._json(400, {"error": loc("nothing to do: it is not installed, or already in that state")})
            job = start_job(app, acao, cmd, lang, origem=self.client_address[0])
        elif url.path == "/api/unit":
            unit, verbo = d.get("unit", ""), d.get("verb", "")
            if not unit_exists(unit):
                return self._json(400, {"error": loc("unknown unit")})
            if verbo not in VERBOS:
                return self._json(400, {"error": loc("unknown action")})
            # The verbs Quadlet units take (rule 4): never enable/disable.
            # Recorded under the service, with the unit beside it, so a service's
            # history holds its restarts as well as its installs.
            pasta = next(app_glob(f"*/{unit}.container")).parent.name
            if verbo in ("force-stop", "force-restart"):
                job = start_job(pasta, verbo, [], lang, lambda: force_unit(unit, verbo == "force-restart"),
                                origem=self.client_address[0], unit=unit)
                if job is None:
                    return self._json(409, {"error": loc("another job is running")})
                return self._json(202, {"job": job.id})
            cmd_unit = ["systemctl", "--user", verbo, unit]
            if verbo == "stop":
                cmd_unit = ["systemctl", "--user", "mask", "--now", unit]    # stays stopped after a reboot
            if verbo in ("start", "restart") and I.unit_masked(PREFIX or Path.home(), unit):
                cmd_unit = [["systemctl", "--user", "unmask", unit], cmd_unit]     # it was stopped on purpose
            job = start_job(pasta, verbo, cmd_unit, lang,
                            origem=self.client_address[0], unit=unit)
        else:
            return self._json(404, {"error": "not found"})
        if job is None:
            return self._json(409, {"error": loc("another job is running")})
        return self._json(202, {"job": job.id})


# -- entry points ----------------------------------------------------------------

def serve(listen):
    """One server per address in `listen`, comma-separated.

    Several, so the store can stay on 127.0.0.1 for this machine and also
    answer on the host's tailnet address for tsdproxy — rather than 0.0.0.0,
    which would put it on the LAN as well.
    """
    token, novo = load_token()
    Handler.token = token
    servidores = []
    for endereco in (x.strip() for x in listen.split(",") if x.strip()):
        host, _, porta = endereco.rpartition(":")
        servidores.append(ThreadingHTTPServer((host.strip("[]"), int(porta)), Handler))
        print(loc("the store is at") + f" http://{endereco}", flush=True)
    if not load_users():
        print(loc("no account yet: open the address and make one"), flush=True)
    return servidores


def bench():
    """The ruler of the panel's speed (STORE-PLAN 19.0): the read-only answers that ask Podman, cold (cache dropped) and warm
    (the next ask), five times each, plus the memory of this process and what the page weighs on the wire."""
    import gzip
    import resource
    alvos = [("images", images_state), ("containers", containers_state), ("volumes", volumes_state),
             ("resources", lambda: cached("resources", 20, resources_survey))]
    print(f"{'endpoint':<12}{'cold ms':>10}{'warm ms':>10}")
    for nome, fn in alvos:
        frio, quente = [], []
        for _ in range(5):
            invalidate_caches()
            t = time.perf_counter()
            try:
                fn()
            except (RuntimeError, OSError, subprocess.TimeoutExpired, ValueError) as e:
                print(f"{nome:<12} failed: {e}")
                break
            frio.append((time.perf_counter() - t) * 1000)
            t = time.perf_counter()
            fn()
            quente.append((time.perf_counter() - t) * 1000)
        if frio:
            print(f"{nome:<12}{sorted(frio)[len(frio) // 2]:>10.1f}{sorted(quente)[len(quente) // 2]:>10.2f}")
    from concurrent.futures import ThreadPoolExecutor
    tempos = []
    for _ in range(5):                # the storage page: the four asked at once, from a cold cache
        invalidate_caches()
        t = time.perf_counter()
        with ThreadPoolExecutor(4) as ex:
            list(ex.map(lambda f: f(), [fn for _, fn in alvos]))
        tempos.append((time.perf_counter() - t) * 1000)
    print(f"{'4 at once':<12}{sorted(tempos)[2]:>10.1f}")
    print(f"{'file':<24}{'bytes':>10}{'gzip':>10}")
    for caminho, nome in ARQUIVOS.items():
        f = STATIC / nome
        if f.is_file():
            corpo = f.read_bytes()
            print(f"{caminho:<24}{len(corpo):>10}{len(gzip.compress(corpo, 6)):>10}")
    print(f"RSS of this process: {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.0f} MB (peak)")


def selftest():
    """Login, the fences, and an install end to end — all against a sandbox."""
    import tempfile
    import urllib.error
    import urllib.request

    global PREFIX
    with tempfile.TemporaryDirectory() as tmp:
        PREFIX = tmp
        I.SANDBOX = True
        token, _ = load_token()
        Handler.token = token
        srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{srv.server_address[1]}"

        class SemRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *a, **kw):
                return None
        abrir = urllib.request.build_opener(SemRedirect).open

        def pedir(path, data=None, headers=None, metodo=None):
            req = urllib.request.Request(base + path, data=data, headers=headers or {},
                                         method=metodo)
            try:
                r = abrir(req, timeout=300)
                return r.status, r.headers, r.read()
            except urllib.error.HTTPError as e:
                return e.code, e.headers, e.read()

        try:
            st, h, _ = pedir("/")
            assert st == 303 and h["Location"] == "/login", (st, h)
            st, _, _ = pedir("/api/catalog")
            assert st == 401, st
            _, _, limpa = pedir("/login")
            assert b"erro" not in limpa and b"<!--error-->" not in limpa and b"<!--setup-->" not in limpa, "the plain page has no notice"
            _, _, tentativa = pedir("/login?e=1%3Cscript%3E")
            assert b"<script>" not in tentativa, "nothing from the query is echoed"
            # No account yet: the page offers to make the first one; the sign-in form and any token field are not there
            assert b'action="/setup"' in limpa and b'name="password2"' in limpa and b'action="/login"' not in limpa and b'name="token"' not in limpa
            assert pedir("/login", b"token=" + token.encode())[1]["Location"].endswith("e=1"), "the token no longer signs in"
            forma = lambda **kw: urllib.parse.urlencode(kw).encode()
            for ruim, esperado in ((dict(username="a b", password="long-enough-1", password2="long-enough-1"), "e=4"),
                                   (dict(username="ana", password="long-enough-1", password2="different-1"), "e=3"),
                                   (dict(username="ana", password="short", password2="short"), "e=5")):
                st, h, _ = pedir("/setup", forma(**ruim))
                assert st == 303 and esperado in h["Location"] and "Set-Cookie" not in h, (ruim, h["Location"])
            assert not users_file().exists(), "a refused setup makes no account"
            st, h, _ = pedir("/setup", forma(username="Ana", password="long-enough-1", password2="long-enough-1"))
            assert st == 303 and h["Location"] == "/" and "HttpOnly" in h["Set-Cookie"] and "SameSite=Strict" in h["Set-Cookie"], h
            biscoito = h["Set-Cookie"].split(";")[0]
            assert token not in biscoito
            assert oct(users_file().stat().st_mode & 0o777) == "0o600" and "long-enough-1" not in users_file().read_text(), "hashed, 0600"
            assert "ana" in load_users(), "the name is kept lowercase"
            st, h, _ = pedir("/setup", forma(username="eve", password="long-enough-1", password2="long-enough-1"))
            assert st == 303 and "e=6" in h["Location"], "a second setup is refused once an account exists"
            _, _, entrar = pedir("/login")
            assert b'name="username"' in entrar and b'action="/setup"' not in entrar and b'name="token"' not in entrar, "now: sign in, and no token anywhere"
            st, h, _ = pedir("/login", forma(username="ana", password="wrong-password"))
            assert st == 303 and "e=1" in h["Location"] and "Set-Cookie" not in h
            st, h, _ = pedir("/login", forma(username="nobody", password="long-enough-1"))
            assert st == 303 and "e=1" in h["Location"], "an unknown name is refused like a wrong password"
            _, _, avisa = pedir("/login?e=1")
            assert b"Usu\xc3\xa1rio ou senha inv\xc3\xa1lidos" in avisa and b'role="alert"' in avisa
            st, h, _ = pedir("/login", forma(username=" ANA ", password="long-enough-1"))
            assert st == 303 and h["Location"] == "/", "name case and spaces do not matter"
            ok = {"Cookie": h["Set-Cookie"].split(";")[0]}
            api = {**ok, "X-QH-Store": "1", "Content-Type": "application/json"}
            adulterado = ok["Cookie"][:-2] + ("AA" if not ok["Cookie"].endswith("AA") else "BB")
            assert pedir("/api/account", headers={"Cookie": adulterado})[0] == 401, "a changed cookie is refused"
            assert pedir("/login", forma(username="ana", password="long-enough-1"), {"X-Forwarded-Proto": "https"})[1]["Set-Cookie"].endswith("; Secure"), "behind an https proxy the cookie is Secure"

            # The account area. Another account is made by a signed-in one, and its password and two-factor are tested on it,
            # so the main session of this test is left alone.
            assert json.loads(pedir("/api/account", headers=ok)[2]) == {"user": "ana", "users": ["ana"], "totp": {"enabled": False, "recovery_left": 0}}
            st, _, corpo = pedir("/api/account/user", json.dumps({"username": "bob", "password": "bobs-password-1"}).encode(), api)
            assert st == 200 and json.loads(corpo)["users"] == ["ana", "bob"], corpo
            assert pedir("/api/account/user", json.dumps({"username": "bob", "password": "x"}).encode(), api)[0] == 400, "a short password is refused"
            assert pedir("/api/account/user", json.dumps({"username": "eve", "password": "eves-password-1"}).encode())[0] == 401, "and signing in comes first"
            st, h, _ = pedir("/login", forma(username="bob", password="bobs-password-1"))
            na = {"Cookie": h["Set-Cookie"].split(";")[0], "X-QH-Store": "1", "Content-Type": "application/json"}
            st, _, _ = pedir("/api/account/password", json.dumps({"current": "wrong", "new": "new-password-1"}).encode(), na)
            assert st == 403, "the current password is asked again"
            assert pedir("/api/account/password", json.dumps({"current": "bobs-password-1", "new": "short"}).encode(), na)[0] == 400
            antigo = na["Cookie"]
            st, h, _ = pedir("/api/account/password", json.dumps({"current": "bobs-password-1", "new": "new-password-1"}).encode(), na)
            assert st == 200 and "Set-Cookie" in h, "a new session comes back with the new password"
            na = {"Cookie": h["Set-Cookie"].split(";")[0], "X-QH-Store": "1", "Content-Type": "application/json"}
            assert pedir("/api/account", headers={"Cookie": antigo})[0] == 401, "the old password's sessions stop working"
            assert pedir("/api/account", headers={"Cookie": na["Cookie"]})[0] == 200
            assert pedir("/login", forma(username="bob", password="bobs-password-1"))[1]["Location"].endswith("e=1"), "the old password no longer signs in"

            # Two-factor: a code from an authenticator app after the password
            assert totp_at("GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ", 59 // 30) == "287082", "RFC 6238's test vector"
            st, _, corpo = pedir("/api/account/totp/begin", b"{}", na)
            inicio = json.loads(corpo)
            assert st == 200 and inicio["uri"].startswith("otpauth://totp/qh%20store:bob?secret=") and len(inicio["qr"]) >= 21, inicio
            assert all(set(r) <= {"0", "1"} and len(r) == len(inicio["qr"]) for r in inicio["qr"]), "a square QR of 0 and 1"
            assert pedir("/api/account/totp/enable", json.dumps({"code": "000000"}).encode(), na)[0] == 403, "a wrong code does not turn it on"
            agora = int(time.time() // 30)
            st, h, corpo = pedir("/api/account/totp/enable", json.dumps({"code": totp_at(inicio["secret"], agora)}).encode(), na)
            ligado = json.loads(corpo)
            assert st == 200 and len(ligado["codes"]) == 8 and "Set-Cookie" in h, ligado
            assert ligado["codes"][0] not in users_file().read_text(), "the recovery codes are stored hashed"
            assert pedir("/api/account", headers={"Cookie": na["Cookie"]})[0] == 401, "turning two-factor on ends the other sessions"
            na = {"Cookie": h["Set-Cookie"].split(";")[0], "X-QH-Store": "1", "Content-Type": "application/json"}
            st, h, _ = pedir("/login", forma(username="bob", password="new-password-1"))
            assert st == 303 and h["Location"] == "/login/2fa" and COOKIE_2FA in h["Set-Cookie"] and COOKIE + "=" not in h["Set-Cookie"], "the password alone no longer signs in"
            meio = h["Set-Cookie"].split(";")[0]
            assert pedir("/api/account", headers={"Cookie": meio.replace(COOKIE_2FA, COOKIE)})[0] == 401, "the half-way cookie is not a session"
            assert pedir("/login/2fa")[1]["Location"] == "/login?e=9", "no half-way cookie: back to the start"
            _, _, pagina = pedir("/login/2fa", headers={"Cookie": meio})
            assert b'name="code"' in pagina and b'name="username"' not in pagina
            st, h, _ = pedir("/login/2fa", forma(code="123456"), {"Cookie": meio})
            assert st == 303 and "e=7" in h["Location"] and "Set-Cookie" not in h, "a wrong code"
            st, h, _ = pedir("/login/2fa", forma(code=totp_at(inicio["secret"], agora + 1)), {"Cookie": meio})
            assert st == 303 and h["Location"] == "/", h
            dupla = [v for k, v in h.items() if k == "Set-Cookie" and v.startswith(COOKIE + "=")][0].split(";")[0]
            assert pedir("/api/account", headers={"Cookie": dupla})[0] == 200, "the code opens the session"
            st, h, _ = pedir("/login", forma(username="bob", password="new-password-1"))
            meio2 = h["Set-Cookie"].split(";")[0]
            st, h, _ = pedir("/login/2fa", forma(code=totp_at(inicio["secret"], agora + 1)), {"Cookie": meio2})
            assert "e=7" in h["Location"], "a code works once: the same step again is refused"
            codigo = ligado["codes"][0]
            st, h, _ = pedir("/login/2fa", forma(code=codigo), {"Cookie": meio2})
            assert st == 303 and h["Location"] == "/", "a recovery code signs in"
            st, h, _ = pedir("/login", forma(username="bob", password="new-password-1"))
            meio3 = h["Set-Cookie"].split(";")[0]
            st, h, _ = pedir("/login/2fa", forma(code=codigo), {"Cookie": meio3})
            assert "e=7" in h["Location"], "and only once"
            assert totp_state("bob") == {"enabled": True, "recovery_left": 7}
            for _ in range(4):
                st, h, _ = pedir("/login/2fa", forma(code="999999"), {"Cookie": meio3})
            assert "e=8" in h["Location"], "five wrong codes lock the account for a while"
            assert pedir("/login", forma(username="bob", password="new-password-1"))[1]["Location"] == "/login?e=8", "the password does not get past the lock either"
            FAILS.clear()
            # Turning it off asks for the password and a code
            assert pedir("/api/account/totp/disable", json.dumps({"password": "wrong", "code": ligado["codes"][1]}).encode(), na)[0] == 403
            FAILS.clear()
            st, h, _ = pedir("/api/account/totp/disable", json.dumps({"password": "new-password-1", "code": ligado["codes"][1]}).encode(), na)
            assert st == 200 and totp_state("bob")["enabled"] is False, "off, with the password and a recovery code"
            assert pedir("/login", forma(username="bob", password="new-password-1"))[1]["Location"] == "/", "and the password alone signs in again"
            # A signed-in account takes two-factor off ANOTHER one (the phone was lost), never off itself: that one asks for the code
            users = load_users(); users["bob"]["totp"] = {"secret": totp_new_secret(), "enabled": True, "last": 0}; users["bob"]["recovery"] = []; save_users(users)
            assert pedir("/api/account/totp/reset", json.dumps({"username": "ana"}).encode(), api)[0] == 400, "not its own"
            assert pedir("/api/account/totp/reset", json.dumps({"username": "nobody"}).encode(), api)[0] == 404
            assert pedir("/api/account/totp/reset", json.dumps({"username": "bob"}).encode(), api)[0] == 200 and totp_state("bob")["enabled"] is False
            st, _, _ = pedir("/api/account/user", json.dumps({"username": "bob", "password": "bobs-password-2"}).encode(), api)
            assert st == 200 and pedir("/login", forma(username="bob", password="bobs-password-2"))[1]["Location"] == "/", "an account can reset another's password"
            st, h, _ = pedir("/logout", headers=ok)
            assert st == 303 and h["Location"] == "/login" and "Max-Age=0" in h["Set-Cookie"], "signing out clears the cookie"

            st, h, corpo = pedir("/", headers=ok)
            assert st == 200 and b"app.js" in corpo and "script-src 'self'" in h["Content-Security-Policy"]
            # the pages used less often come as app-<name>.js, behind the login like the rest of the page; the stand-ins in app.js name only files that exist
            lazy = sorted(f.name for f in STATIC.glob("app-*.js"))
            assert "app-common.js" in lazy and len(lazy) >= 2, lazy
            for nome in lazy:
                assert pedir("/" + nome)[0] == 303, nome + " is served without a login"
                st, h, corpo = pedir("/" + nome, headers=ok)
                assert st == 200 and h["Content-Type"].startswith("text/javascript") and corpo.rstrip().endswith(f'__chunk("{nome[4:-3]}");'.encode()), (nome, st)
            # the words: one language per page, from the cookie the page writes, or the browser's
            for cabecalhos, lingua in (({}, b"en"), ({"Accept-Language": "pt-BR,pt;q=0.9"}, b"pt"),
                                       ({"Accept-Language": "pt-BR", "Cookie": ok["Cookie"] + "; qh-lang=en"}, b"en"),
                                       ({"Cookie": ok["Cookie"] + "; qh-lang=pt"}, b"pt")):
                corpo = pedir("/", headers={**ok, **cabecalhos})[2]
                assert b'src="/lang-%s.js"' % lingua in corpo and corpo.count(b"/lang-") == 1, (cabecalhos, lingua)
            for c in LANGS:
                assert pedir(f"/lang-{c}.js")[0] == 303, "the words are behind the login like the rest of the page"
                assert pedir(f"/lang-{c}.js", headers=ok)[0] == 200
            principal = (STATIC / "app.js").read_text()
            for achado in re.findall(r'carrega\("([a-z]+)"\)', principal):
                assert f"app-{achado}.js" in lazy, f"app.js waits for app-{achado}.js, which does not exist"
            st, _, corpo = pedir("/api/catalog?lang=pt", headers=ok)
            cat = json.loads(corpo)
            assert st == 200 and any(a["id"] == "homebox" for a in cat["apps"])

            st, _, corpo = pedir("/api/updates", headers=ok)
            assert st == 200 and json.loads(corpo) == {"checked": None, "rows": []}, corpo

            # an install takes the network's owner along, and plans both
            assert chain("homebox") == ["tsdproxy", "homebox"], chain("homebox")
            assert chain("tsdproxy") == ["tsdproxy"]

            st, _, corpo = pedir("/api/plan?app=homebox&action=install", headers=ok)
            assert "tsdproxy" in json.loads(corpo)["output"], "the plan shows the owner too"
            assert st == 200 and json.loads(corpo)["rc"] == 0 and not json.loads(corpo)["nothing"]
            for ruim in ("../etc", "nao-existe", "homebox;id"):
                st, _, _ = pedir(f"/api/plan?app={ruim}&action=install", headers=ok)
                assert st == 400, (ruim, st)

            corpo = json.dumps({"app": "homebox", "action": "install"}).encode()
            st, _, _ = pedir("/api/run", corpo, ok)
            assert st == 403, st                      # no X-QH-Store: a <form> elsewhere
            st, _, _ = pedir("/api/run", json.dumps(
                {"app": "homebox", "action": "install", "secrets": {"x-y": "z"}}).encode(), api)
            assert st == 400, st                      # a secret the service does not ask
            st, _, _ = pedir("/api/run", json.dumps({"app": "homebox", "action": "purge"}).encode(), api)
            assert st == 400, st
            st, _, _ = pedir("/api/unit", json.dumps({"unit": "homebox", "verb": "enable"}).encode(), api)
            assert st == 400, st                      # rule 4: no enable/disable

            st, _, corpo = pedir("/api/run", corpo, api)
            assert st == 202, (st, corpo)
            job = json.loads(corpo)["job"]
            for _ in range(300):
                st, _, corpo = pedir(f"/api/job/{job}", headers=ok)
                estado = json.loads(corpo)
                if estado["rc"] is not None:
                    break
                time.sleep(0.5)
            assert estado["rc"] == 0, estado["output"]
            st, _, corpo = pedir("/api/catalog", headers=ok)
            hb = next(a for a in json.loads(corpo)["apps"] if a["id"] == "homebox")
            assert hb["installed"], "the install shows up in the catalog"
            cat_api = json.loads(corpo)
            assert hb["category"] == {"en": "Inventory Management", "pt": "Inventário"} and hb["group"] == {"en": "Home & life", "pt": "Casa e vida"}, "the app carries its category and the group above it"
            assert any(g["group"]["en"] == "Home & life" and any(c["en"] == "Inventory Management" and c["count"] >= 1 for c in g["categories"])
                       for g in cat_api["categories"]) and "without_category" in cat_api, "and the catalog carries the tree the side bar is drawn from"
            ts = next(a for a in json.loads(corpo)["apps"] if a["id"] == "tsdproxy")
            assert ts["installed"] and hb["requires"] == [], "and the owner came first"

            # access: an exception for one service, applied; `default` drops it
            for modo, esperado in (("local", "local"), ("default", None)):
                st, _, corpo = pedir("/api/run", json.dumps(
                    {"app": "homebox", "action": "access", "mode": modo}).encode(), api)
                assert st == 202, (st, corpo)
                job = json.loads(corpo)["job"]
                for _ in range(300):
                    estado = json.loads(pedir(f"/api/job/{job}", headers=ok)[2])
                    if estado["rc"] is not None:
                        break
                    time.sleep(0.5)
                assert estado["rc"] == 0, estado["output"]
                assert I.app_accesses(Path(tmp)).get("homebox") == esperado, modo
            st, _, _ = pedir("/api/run", json.dumps(
                {"app": "homebox", "action": "access", "mode": "lan"}).encode(), api)
            assert st == 400, st
            for caminho in ("/api/plan?app=immich&action=upgrade", None):
                if caminho:
                    st, _, _ = pedir(caminho, headers=ok)
                else:
                    st, _, _ = pedir("/api/run", json.dumps(
                        {"app": "immich", "action": "upgrade"}).encode(), api)
                assert st == 400, ("a sandbox never bumps the real repository (immich keeps a pinned sidecar)", st)
            # A service that leaves its version to the host can be upgraded in a sandbox: it edits no repository.
            assert pinning("homebox") == (True, True) and pinning("immich")[0] and not pinning("immich")[1]
            tpl = imagepin.templates(I.Service("homebox", PREFIX).ini)["homebox"]
            os.environ["QH_FAKE_LATEST"] = json.dumps({"homebox": "v9.9.9"})
            try:
                st, _, corpo = pedir("/api/run", json.dumps({"app": "homebox", "action": "upgrade"}).encode(), api)
                assert st == 202, (st, corpo)
                job = json.loads(corpo)["job"]
                for _ in range(300):
                    estado = json.loads(pedir(f"/api/job/{job}", headers=ok)[2])
                    if estado["rc"] is not None:
                        break
                    time.sleep(0.5)
                assert estado["rc"] == 0, estado["output"]
                pino = imagepin.read_pin(Path(tmp, ".config/containers/systemd/homebox.container"))
                assert pino and pino["image"].endswith(":" + imagepin.fill(tpl, "v9.9.9")), pino
            finally:
                os.environ.pop("QH_FAKE_LATEST", None)
            assert bump_vazio("nada a subir.") and not bump_vazio("SUBIR (1):  (dry-run)")
            assert em_dia(f"homebox: {I.EM_DIA}") and em_dia("homebox: já está em dia — nada a mudar")
            assert not em_dia("homebox: update, 5 steps  (dry-run)")

            # A `manual` secret goes through the same store_secret as the terminal
            st, _, corpo = pedir("/api/run", json.dumps(
                {"app": "vaultwarden", "action": "install",
                 "secrets": {"vaultwarden-admin-token": "$argon2id$teste"}}).encode(), api)
            assert st == 202, (st, corpo)
            job = json.loads(corpo)["job"]
            for _ in range(300):
                estado = json.loads(pedir(f"/api/job/{job}", headers=ok)[2])
                if estado["rc"] is not None:
                    break
                time.sleep(0.5)
            gravado = Path(tmp, ".config/containers/secrets/vaultwarden/admin-token.txt")
            assert estado["rc"] == 0 and gravado.read_text() == "$argon2id$teste", estado["output"]
            assert oct(gravado.stat().st_mode)[-3:] == "600"

            def esperar(resposta):
                job = json.loads(resposta)["job"]
                for _ in range(300):
                    estado = json.loads(pedir(f"/api/job/{job}", headers=ok)[2])
                    if estado["rc"] is not None:
                        return estado
                    time.sleep(0.5)
                raise AssertionError("job never finished")

            # login: the sandbox has no podman secret to read, and says so
            st, _, corpo = pedir("/api/login?app=vaultwarden", headers=ok)
            assert st == 200 and json.loads(corpo) == {"available": False}, corpo

            # backup through qh --backup, listed, downloadable, and nothing else is
            st, _, corpo = pedir("/api/run", json.dumps({"app": "homebox", "action": "backup"}).encode(), api)
            assert st == 202 and esperar(corpo)["rc"] == 0
            lista = json.loads(pedir("/api/backups?app=homebox", headers=ok)[2])["backups"]
            assert len(lista) == 1 and lista[0]["file"].startswith("homebox-"), lista
            nome = lista[0]["file"]
            st, h, corpo = pedir(f"/api/backup/file?app=homebox&file={nome}", headers=ok)
            assert st == 200 and corpo[:2] == b"\x1f\x8b" and len(corpo) == lista[0]["size"]
            assert "attachment" in h["Content-Disposition"]
            for ruim in ("../../.config/quadlet-homelab/store-token", f"x{nome}", nome + ".bak"):
                st, _, _ = pedir(f"/api/backup/file?app=homebox&file={ruim}", headers=ok)
                assert st == 404, (ruim, st)
            st, _, _ = pedir(f"/api/backup/file?app=vaultwarden&file={nome}", headers=ok)
            assert st == 404, "one service's archive is not reachable through another"

            # upload: gzip only, and never under a name the list would show half-written
            up = {**ok, "X-QH-Store": "1", "Content-Type": "application/octet-stream"}
            time.sleep(1.1)                       # --backup names by the second
            st, _, _ = pedir("/api/backup/upload?app=homebox", b"not a tarball", up)
            assert st == 400, st
            st, _, corpo = pedir("/api/backup/upload?app=homebox", corpo, up)
            assert st == 201, (st, corpo)
            assert len(json.loads(pedir("/api/backups?app=homebox", headers=ok)[2])["backups"]) == 2
            todos = json.loads(pedir("/api/backups/all", headers=ok)[2])["backups"]
            assert {x["file"] for x in todos} >= {x["file"] for x in json.loads(pedir("/api/backups?app=homebox", headers=ok)[2])["backups"]} \
                and all(x["app"] for x in todos), "the global list has every app's backups, each with its app"
            assert not list(backup_dir().glob(".*.part")), "no partial file left behind"
            assert pedir("/api/iso/upload?app=homebox", b"x", up)[0] == 400, "only an app that takes an own ISO"
            st, _, corpo = pedir("/api/iso/upload?app=windows", b"ISO-BYTES", up)
            iso = Path(PREFIX) / ".config/containers/volumes/windows-custom/storage/custom.iso"
            assert st == 201 and iso.read_bytes() == b"ISO-BYTES" and not list(iso.parent.glob(".*.part")), (st, corpo)

            # backup before updating: opt-in, only for an update, and the archive is made before the update runs
            assert pedir("/api/run", json.dumps({"app": "homebox", "action": "install", "backup_first": True}).encode(), api)[0] == 400
            antes_n = len(json.loads(pedir("/api/backups?app=homebox", headers=ok)[2])["backups"])
            time.sleep(1.1)          # the archive is named by the second
            st, _, corpo = pedir("/api/run", json.dumps({"app": "homebox", "action": "update", "backup_first": True}).encode(), api)
            assert st == 202, (st, corpo)
            estado = esperar(corpo)
            assert estado["rc"] == 0 and estado["output"].index("tar czf") < estado["output"].index("restart"), estado["output"][:400]
            assert len(json.loads(pedir("/api/backups?app=homebox", headers=ok)[2])["backups"]) == antes_n + 1, "the update made a backup first"

            # play / pause / stop of a whole service, from the state podman reports
            arriba, congelado, parado = {"homebox": "Up 3 hours (healthy)"}, {"homebox": "Up 3 hours (Paused)"}, {}
            assert I.estado_do_container("Up 3 hours (Paused)") == "paused" and I.estado_do_container("Paused") == "paused"
            assert control_cmds("homebox", "pause", arriba) == ([["podman", "pause", "homebox"]], "pause")
            assert control_cmds("homebox", "pause", congelado) == ([], None), "pausing what is paused is nothing to do"
            assert control_cmds("homebox", "play", arriba) == ([], None), "playing what runs is nothing to do"
            assert control_cmds("homebox", "play", congelado) == ([["podman", "unpause", "homebox"]], "resume")
            cmds, acao = control_cmds("homebox", "play", parado)
            assert acao == "start" and cmds == [["systemctl", "--user", "start", "homebox"]], cmds
            cmds, _ = control_cmds("homebox", "stop", congelado)
            assert cmds[0] == ["podman", "unpause", "homebox"] and cmds[-1][:4] == ["systemctl", "--user", "mask", "--now"], "a frozen one is thawed before it is stopped, and masked so a reboot keeps it so"
            cmds, _ = control_cmds("homebox", "stop", parado)
            assert cmds == [["systemctl", "--user", "mask", "--now", "homebox"]], "a stopped one is masked too: it would come back at the next boot"
            masc = Path(tmp, ".config/systemd/user/homebox.service")
            masc.parent.mkdir(parents=True, exist_ok=True)
            masc.symlink_to("/dev/null")
            assert control_cmds("homebox", "stop", parado) == ([], None), "masked already: nothing to do"
            assert control_cmds("homebox", "play", parado)[0] == [["systemctl", "--user", "unmask", "homebox"],
                                                                 ["systemctl", "--user", "start", "homebox"]], "play lifts the mask, then starts"
            masc.unlink()
            assert pedir("/api/control", json.dumps({"app": "homebox", "verb": "dance"}).encode(), api)[0] == 400
            assert pedir("/api/control", json.dumps({"app": "nope", "verb": "stop"}).encode(), api)[0] == 400
            assert pedir("/api/control", json.dumps({"app": "homebox", "verb": "pause"}).encode(), api)[0] == 400, "nothing is running in the sandbox"

            # restore: the plan first, then qh --restore with that archive
            st, _, corpo = pedir(f"/api/plan?app=homebox&action=restore&file={nome}", headers=ok)
            assert st == 200 and json.loads(corpo)["rc"] == 0, corpo
            st, _, _ = pedir("/api/plan?app=homebox&action=restore&file=../x", headers=ok)
            assert st == 400, st
            st, _, _ = pedir("/api/run", json.dumps(
                {"app": "homebox", "action": "restore", "file": nome}).encode(), api)
            assert st == 400, "a restore without the typed name is refused"
            st, _, corpo = pedir("/api/run", json.dumps(
                {"app": "homebox", "action": "restore", "file": nome,
                 "confirm": "homebox"}).encode(), api)
            assert st == 202, (st, corpo)
            estado = esperar(corpo)
            assert estado["rc"] == 0, estado["output"]

            # the .env form: only keys the file names, one line, a .bak of what was there
            st, _, corpo = pedir("/api/env?app=homebox", headers=ok)
            arquivos = json.loads(corpo)["files"]
            assert st == 200 and arquivos and arquivos[0]["entries"], corpo
            nome_env, chave = arquivos[0]["file"], arquivos[0]["entries"][0]["key"]
            alvo = Path(tmp, ".config/containers/env", nome_env)
            modo = oct(alvo.stat().st_mode)[-3:]

            def salvar(corpo_json, esperado):
                st, _, resp = pedir("/api/env/save", json.dumps(corpo_json).encode(), api)
                assert st == esperado, (corpo_json, st, resp)
                return resp
            salvar({"app": "homebox", "file": nome_env, "set": {"NAO_EXISTE": "1"}}, 400)
            salvar({"app": "homebox", "file": nome_env, "set": {chave: "a\nB=2"}}, 400)
            salvar({"app": "homebox", "file": "../x.env", "set": {chave: "1"}}, 400)
            salvar({"app": "homebox", "file": nome_env, "off": ["NAO_EXISTE"]}, 400)
            st, _, _ = pedir("/api/env/save", json.dumps({}).encode(), ok)
            assert st == 403, "the form needs the X-QH-Store header too"
            estado = esperar(salvar({"app": "homebox", "file": nome_env, "set": {chave: "valor-novo"}}, 202))
            assert estado["rc"] == 0, estado["output"]
            assert f"{chave}=valor-novo" in alvo.read_text()
            assert oct(alvo.stat().st_mode)[-3:] == modo, "the file keeps its permissions"
            bak = alvo.with_name(alvo.name + ".bak")
            assert bak.is_file() and oct(bak.stat().st_mode)[-3:] == "600", "a private .bak is kept"
            assert f"{chave}=valor-novo" not in bak.read_text(), "and it holds what the file was before"
            estado = esperar(salvar({"app": "homebox", "file": nome_env, "off": [chave]}, 202))
            assert estado["rc"] == 0 and f"# {chave}=valor-novo" in alvo.read_text()
            entrada = next(e for e in json.loads(pedir("/api/env?app=homebox", headers=ok)[2])["files"][0]["entries"]
                           if e["key"] == chave)
            assert not entrada["active"], "a key turned off shows as optional"
            # typed settings: a `# type:` hint gives the box and refuses a value that is not one
            alvo.write_text("# type: number\nCORES=2\n# type: bool\nFLAG=Y\nPLAIN=x\n")
            tip = {e["key"]: e for e in json.loads(pedir("/api/env?app=homebox", headers=ok)[2])["files"][0]["entries"]}
            assert tip["CORES"]["type"] == "number" and tip["PLAIN"]["type"] == "text" and tip["FLAG"]["bool"] == ["Y", "N"], tip
            salvar({"app": "homebox", "file": nome_env, "set": {"CORES": "four"}}, 400)
            assert "CORES=2" in alvo.read_text(), "a refused value changes nothing"
            salvar({"app": "homebox", "file": nome_env, "set": {"FLAG": "maybe"}}, 400)
            # the .env as text: read whole, written whole (a line that is not a comment, blank or KEY=value is refused)
            assert json.loads(pedir(f"/api/env/raw?app=homebox&file={nome_env}", headers=ok)[2])["text"] == alvo.read_text()
            assert pedir("/api/env/raw?app=homebox&file=../x.env", headers=ok)[0] == 404
            def texto_cru(corpo_json, esperado):
                st, _, resp = pedir("/api/env/raw/save", json.dumps(corpo_json).encode(), api)
                assert st == esperado, (corpo_json, st, resp)
                return resp
            antes_cru = alvo.read_text()
            texto_cru({"app": "homebox", "file": nome_env, "text": "isto nao e uma linha\nOK=1\n"}, 400)
            texto_cru({"app": "homebox", "file": nome_env, "text": "1X=2\n"}, 400)
            texto_cru({"app": "homebox", "file": "../x.env", "text": "A=1\n"}, 400)
            assert alvo.read_text() == antes_cru, "a refused text changes nothing"
            assert pedir("/api/env/raw/save", json.dumps({}).encode(), ok)[0] == 403
            estado = esperar(texto_cru({"app": "homebox", "file": nome_env, "text": "# um comentario\nNOVA=um valor com espaços\n\nOUTRA=2"}, 202))
            assert estado["rc"] == 0 and alvo.read_text() == "# um comentario\nNOVA=um valor com espaços\n\nOUTRA=2\n", alvo.read_text()

            # a typed secret replaced (an expired Tailscale auth key): only a manual one, never empty, the value on qh's stdin
            def troca(corpo_json, esperado):
                st, _, resp = pedir("/api/secret", json.dumps(corpo_json).encode(), api)
                assert st == esperado, (corpo_json, st, resp)
                return resp
            troca({"app": "tsdproxy", "secret": "nope", "value": "x"}, 400)
            troca({"app": "homebox", "secret": "authkey", "value": "x"}, 400)
            troca({"app": "tsdproxy", "secret": "authkey", "value": "  "}, 400)
            troca({"app": "tsdproxy", "secret": "authkey", "value": "a\nb"}, 400)
            assert pedir("/api/secret", json.dumps({}).encode(), ok)[0] == 403
            estado = esperar(troca({"app": "tsdproxy", "secret": "authkey", "value": " tskey-auth-selftest "}, 202))
            assert estado["rc"] == 0, estado["output"]
            assert Path(tmp, ".config/containers/secrets/tsdproxy/authkey.txt").read_text() == "tskey-auth-selftest"
            assert "tskey-auth-selftest" not in estado["output"] and "try-restart" in estado["output"], estado["output"]
            ts = next(x for x in json.loads(pedir("/api/catalog", headers=ok)[2])["apps"] if x["id"] == "tsdproxy")
            assert ts["secret_alerts"] == [], "the sandbox reads no podman secret, so it flags nothing"
            assert oct(alvo.stat().st_mode)[-3:] == modo and alvo.with_name(alvo.name + ".bak").read_text() == antes_cru
            alvo.write_text(antes_cru)
            esperar(salvar({"app": "homebox", "file": nome_env, "set": {"CORES": "4", "FLAG": "N"}}, 202))
            assert "CORES=4" in alvo.read_text() and "FLAG=N" in alvo.read_text()

            # resources: a sandbox has no host to measure, and no network to ask
            assert json.loads(pedir("/api/stats", headers=ok)[2]) == {"stats": {}}
            assert json.loads(pedir("/api/disk?app=homebox", headers=ok)[2]) == {"bytes": None, "paths": []}
            a = json.loads(pedir("/api/arch?app=homebox", headers=ok)[2])
            assert a["host"] == host_arch() and a["runs"] is None and a["units"][0]["ok"] is None, a

            # links: this repo's recipe for it, and the project where one is known
            lk = {x["kind"]: x["url"] for x in json.loads(pedir("/api/links?app=vaultwarden", headers=ok)[2])["links"]}
            assert lk["repo"] == "https://github.com/dani-garcia/vaultwarden", lk
            assert lk["issues"] == "https://github.com/dani-garcia/vaultwarden/issues" and lk["docs"].startswith("https://"), lk
            assert lk["releases"].endswith("/releases") and lk["image"].startswith("https://hub.docker.com/")
            st, _, _ = pedir("/api/links?app=../x", headers=ok)
            assert st == 400, st

            # customize: a drop-in beside the unit, with rules for what is new
            unidade = Path(tmp, ".config/containers/systemd/homebox.container")
            est = json.loads(pedir("/api/custom?unit=homebox", headers=ok)[2])
            assert est["override"] is False and est["roots"] and est["restart"] == "always", est
            # the install choices of an app, read-only: the units each value switches on (nothing is installed)
            st_o, _, corpo_o = pedir("/api/catalog-option?app=paperless-ngx&option=database%3Dpostgres", headers=ok)
            assert st_o == 200 and "paperless-ngx-postgres" in [u["unit"] for u in json.loads(corpo_o)["app"]["units"]], (st_o, corpo_o[:200])
            assert pedir("/api/catalog-option?app=paperless-ngx&option=database%3Dnada", headers=ok)[0] == 400, "a value the app does not offer"
            assert pedir("/api/catalog-option?app=nao-existe", headers=ok)[0] == 400, "an unknown app"
            # a new instance's draft: the network its unit names exists only in its own folder, and the preview has to resolve it
            nome_d = I.create_instance("any-sync-bundle", "t", Path(PREFIX), False, draft=True)
            assert not custom_plan("any-sync-bundle-t", {}, pre=True)["errors"], custom_plan("any-sync-bundle-t", {}, pre=True)["errors"]
            shutil.rmtree(drafts_dir() / nome_d)
            assert "SYS_ADMIN" not in est["caps_ok"] and set(est["limits"]) == {"memory", "cpu"}
            for ruim in ("../x", "nao-existe"):
                assert pedir(f"/api/custom?unit={ruim}", headers=ok)[0] == 400, ruim
            assert pedir("/api/custom?unit=memos", headers=ok)[0] == 404, "a unit that is not installed"

            def cfg(**mudar):
                efet = est["effective"]
                return {"ports": efet["ports"], "volumes": efet["volumes"], "env": efet["env"],
                        "devices": efet["devices"], "caps": efet["caps"], **mudar}

            def previa(c, rota="preview"):
                st, _, corpo = pedir(f"/api/custom/{rota}", json.dumps({"unit": "homebox", "config": c}).encode(), api)
                return st, json.loads(corpo)
            boa = cfg(ports=est["effective"]["ports"] + [{"bind": "", "host": 8123, "container": 7745, "proto": "tcp"}],
                      volumes=est["effective"]["volumes"] + [{"host": "%h/.config/containers/volumes/extra",
                                                               "container": "/extra", "label": "Z", "ro": False, "extra": []}],
                      env=est["effective"]["env"] + [{"key": "NOVA", "value": 'a b $x 100%'}],
                      caps=est["effective"]["caps"] + [{"name": "NET_RAW"}], restart="on-failure")
            st, pre = previa(boa)
            assert st == 200 and not pre["errors"] and pre["changed"], pre
            assert "PublishPort=8123:7745" in pre["text"] and "Restart=on-failure" in pre["text"] and "AddCapability=NET_RAW" in pre["text"]
            assert 'NOVA="a b $$x 100%%"' in pre["text"], pre["text"]
            st, g = previa({**boa, "groups": [{"name": "keep-groups"}]})
            assert st == 200 and not g["errors"] and "GroupAdd=keep-groups" in g["text"], g
            assert previa({**boa, "groups": [{"name": "a b"}]})[1]["errors"], "a group name with a space"
            st, g = previa({**boa, "sysctls": [{"key": "net.ipv4.ip_forward", "value": "1"}], "command": "sleep 5", "init": True})
            assert st == 200 and not g["errors"] and "Sysctl=net.ipv4.ip_forward=1" in g["text"] and "Exec=sleep 5" in g["text"] and "RunInit=true" in g["text"], g
            assert previa({**boa, "sysctls": [{"key": "vm.swappiness", "value": "1"}]})[1]["errors"], "only the sysctls a container may set"
            assert previa({**boa, "init": "yes"})[1]["errors"], "init is a true or false"
            assert any("rede local" in w for w in pre["warnings"]), "a new published port says it opens the LAN"
            if O.quadlet_binary():
                assert "--publish 8123:7745" in pre["generated"], pre["generated"]
            assert not O.dropin_path(unidade).exists(), "a preview writes nothing"
            texto_boa = pre["text"]

            for ruim, parte in ((cfg(volumes=est["effective"]["volumes"] + [{"host": "/etc", "container": "/e", "label": "Z", "ro": False, "extra": []}]), "fora das pastas"),
                                (cfg(caps=[{"name": "SYS_ADMIN"}]), "lista permitida"),
                                (cfg(ports=[{"bind": "", "host": 80, "container": 80, "proto": "tcp"}]), "a partir da"),
                                (cfg(env=[{"key": "1X", "value": "a"}]), "variável"),
                                (cfg(devices=[{"path": "/dev/nao-existe"}]), "não existe"),
                                (cfg(ports=[{"raw": "8080", "opaque": True}]), "não vem da unit"),
                                (dict(cfg(), restart="sempre"), "reinício")):
                st, pre = previa(ruim)
                assert pre["errors"] and any(parte in e for e in pre["errors"]), (parte, pre["errors"])
                st, rec = previa(ruim, "apply")
                assert st == 400 and not O.dropin_path(unidade).exists(), ("apply refuses what preview refused", parte)
            assert previa({"ports": "nao-lista"})[1]["errors"], "a malformed payload is an error, not a crash"
            st, _, _ = pedir("/api/custom/apply", json.dumps({"unit": "homebox", "config": boa}).encode(), ok)
            assert st == 403, "and it needs the X-QH-Store header like every write"

            st, aplicado = previa(boa, "apply")
            assert st == 202, aplicado
            estado = esperar(json.dumps(aplicado).encode())
            assert estado["rc"] == 0 and "extra" in estado["output"], estado["output"]
            assert O.read_override(unidade) == texto_boa and oct(O.dropin_path(unidade).stat().st_mode)[-3:] == "600"
            assert Path(tmp, ".config/containers/volumes/extra").is_dir(), "the new volume's folder is created"
            est = json.loads(pedir("/api/custom?unit=homebox", headers=ok)[2])
            assert est["override"] and any(i.get("host") == 8123 for i in est["effective"]["ports"]), est["effective"]["ports"]
            assert est["effective"]["env"][-1] == {"key": "NOVA", "value": "a b $x 100%"}, "the value reads back unescaped"
            assert est["restart"] == "on-failure" and est["base_changed"] is False
            hb2 = next(a for a in json.loads(pedir("/api/catalog", headers=ok)[2])["apps"] if a["id"] == "homebox")
            assert hb2["units"][0]["override"] is True, "the catalog says it is customized"
            # "Save" without applying: the drop-in is written, nothing restarts, and the catalog says so until it is applied or discarded
            antes = O.read_override(unidade)
            st, _, corpo = pedir("/api/custom/apply", json.dumps({"unit": "homebox", "config": dict(boa, restart="no"), "defer": True}).encode(), api)
            assert st == 202, corpo
            estado = esperar(corpo)
            assert estado["rc"] == 0 and "não aplicado" in estado["output"], estado["output"]
            assert O.read_override(unidade) != antes and "Restart=no" in O.read_override(unidade)
            assert json.loads(pedir("/api/custom?unit=homebox", headers=ok)[2])["pending"] is True
            hb3 = next(a for a in json.loads(pedir("/api/catalog", headers=ok)[2])["apps"] if a["id"] == "homebox")
            assert hb3["units"][0].get("pending") is True, "the catalog marks the unapplied changes"
            st, _, corpo = pedir("/api/custom/discard", json.dumps({"unit": "homebox"}).encode(), api)
            assert st == 202 and esperar(corpo)["rc"] == 0
            assert O.read_override(unidade) == antes, "discarding puts the file back"
            assert json.loads(pedir("/api/custom?unit=homebox", headers=ok)[2])["pending"] is False
            st, _, corpo = pedir("/api/custom/apply", json.dumps({"unit": "homebox", "config": dict(boa, restart="no"), "defer": True}).encode(), api)
            esperar(corpo)
            st, _, corpo = pedir("/api/custom/commit", json.dumps({"unit": "homebox"}).encode(), api)
            assert st == 202 and esperar(corpo)["rc"] == 0
            assert json.loads(pedir("/api/custom?unit=homebox", headers=ok)[2])["pending"] is False, "applying clears it"
            O.write_override(unidade, antes)
            # the kind of each volume of a unit: a file, a folder, and no entry for a named volume or a systemd variable
            Path(tmp, "um-arquivo.conf").write_text("x")
            Path(tmp, "uma-pasta").mkdir(exist_ok=True)
            tipos = volume_kinds("homebox", ["%h/um-arquivo.conf:/a:ro", "%h/uma-pasta:/b:Z", "nomeado:/c", "${MEDIA}/x:/d", f"{tmp}/um-arquivo.conf:/e"])
            assert tipos == {"%h/um-arquivo.conf": "file", "%h/uma-pasta": "folder", f"{tmp}/um-arquivo.conf": "file"}, tipos
            assert json.loads(pedir("/api/custom?unit=homebox", headers=ok)[2])["volume_kinds"] is not None
            # a database's connection URL: the user and the password are percent-encoded; a Redis has no user
            assert db_url("postgres", "u", "p@ss/w:rd", "db", 5432, "app") == "postgresql://u:p%40ss%2Fw%3Ard@db:5432/app"
            assert db_url("mariadb", "u", "", "m", 3306, "d") == "mysql://u@m:3306/d" and db_url("valkey", "", "x y", "r", 6379, "") == "redis://:x%20y@r:6379"
            assert db_url("redis", "", "", "r", 6379, "") == "redis://r:6379" and db_url("mongo", "", "", "m", 27017, "") == "mongodb://m:27017"
            assert pedir("/api/db?unit=nope", headers=ok)[0] == 400 and pedir("/api/db?unit=homebox", headers=ok)[0] == 404, "not a database"
            assert pedir("/api/db?unit=homebox")[0] == 401, "the credentials need the login"
            # the logical dump of a database: taken while it runs, kept as a gzip, loaded back by name; a refused request changes nothing
            with tempfile.TemporaryDirectory() as fk:
                saida_psql = Path(fk, "psql-in")
                stub = Path(fk, "podman")
                stub.write_text('#!/bin/sh\ncase "$*" in\n  *pg_dump*) echo "-- dump"; echo "CREATE TABLE t();";;\n  *psql*) cat > "' + str(saida_psql) + '";;\n  *) echo "unexpected $*" >&2; exit 1;;\nesac\n')
                stub.chmod(0o755)
                velho_podman, velha_cred = globals()["PODMAN"], globals()["db_credentials"]
                globals()["PODMAN"] = str(stub)
                globals()["db_credentials"] = lambda unit: {"kind": "postgres", "user": "app", "database": "appdb", "password": "pw", "host": "db", "port": 5432, "url": "x"} if unit == "homebox" else None
                os.environ["QH_PODMAN"] = str(stub)
                try:
                    assert dumps("homebox") == [] and dump_file("homebox", "../x") is None and dump_file("homebox", "outro-20260101-000000.sql.gz") is None
                    for _ in range(200):                # a job of an earlier check may still hold the lock
                        if not JOB_LOCK.locked():
                            break
                        time.sleep(0.05)
                    st, _, corpo = pedir("/api/db/dump", json.dumps({"unit": "homebox"}).encode(), api)
                    assert st == 202, corpo
                    assert esperar(corpo)["rc"] == 0
                    lista = dumps("homebox")
                    assert len(lista) == 1 and oct((dump_dir() / lista[0]["file"]).stat().st_mode)[-3:] == "600"
                    import gzip as _gz
                    assert _gz.open(dump_dir() / lista[0]["file"]).read() == b"-- dump\nCREATE TABLE t();\n"
                    assert json.loads(pedir("/api/dumps?unit=homebox", headers=ok)[2])["dumps"][0]["file"] == lista[0]["file"]
                    assert pedir("/api/db/dump/file?unit=homebox&file=" + lista[0]["file"], headers=ok)[0] == 200
                    assert pedir("/api/db/dump/file?unit=homebox&file=../../x", headers=ok)[0] == 404
                    pedido = lambda corpo_json, esperado: pedir("/api/db/restore", json.dumps(corpo_json).encode(), api)[0] == esperado
                    assert pedido({"unit": "homebox", "file": lista[0]["file"]}, 400), "restoring needs the database name typed"
                    assert pedido({"unit": "homebox", "file": lista[0]["file"], "confirm": "outro"}, 400)
                    assert pedido({"unit": "homebox", "file": "nao-existe-20260101-000000.sql.gz", "confirm": "appdb"}, 404)
                    for _ in range(200):
                        if not JOB_LOCK.locked():
                            break
                        time.sleep(0.05)
                    st, _, corpo = pedir("/api/db/restore", json.dumps({"unit": "homebox", "file": lista[0]["file"], "confirm": "appdb"}).encode(), api)
                    assert st == 202 and esperar(corpo)["rc"] == 0 and saida_psql.read_bytes() == b"-- dump\nCREATE TABLE t();\n", "the dump is fed to psql"
                    globals()["db_credentials"] = lambda unit: {"kind": "redis", "user": "", "database": "", "password": "", "host": "r", "port": 6379, "url": "x"}
                    assert pedir("/api/db/dump", json.dumps({"unit": "homebox"}).encode(), api)[0] == 400, "only PostgreSQL and MariaDB"
                finally:
                    globals()["PODMAN"], globals()["db_credentials"] = velho_podman, velha_cred
                    os.environ.pop("QH_PODMAN", None)
                    shutil.rmtree(dump_dir(), ignore_errors=True)
            # private registries: the address is checked, the login keeps the user and never gives the password back
            stub = Path(tmp, "regbin", "podman")
            stub.parent.mkdir(exist_ok=True)
            stub.write_text('#!/bin/sh\nif [ "$1" = login ]; then cat >/dev/null; mkdir -p "$(dirname "$3")"; '
                            'printf \'{"auths":{"%s":{"auth":"%s"}}}\' "$7" "$(printf "%s" "$5:segredo" | base64)" > "$3"; fi\n')
            stub.chmod(0o755)
            velho_podman = globals()["PODMAN"]
            globals()["PODMAN"] = str(stub)
            try:
                assert registries_list() == []
                assert not registry_login("not a host", "ana", "tok")[0] and not registry_login("ghcr.io", "", "tok")[0] and not registry_login("ghcr.io", "ana", "")[0]
                assert registry_login("ghcr.io", "ana", "tok")[0]
                assert registries_list() == [{"host": "ghcr.io", "user": "ana"}] and "segredo" not in json.dumps(registries_list())
                assert oct(registry_authfile().stat().st_mode)[-3:] == "600"
                st, _, corpo = pedir("/api/registries/login", json.dumps({"host": "x y", "user": "a", "password": "b"}).encode(), api)
                assert st == 400, corpo
                assert json.loads(pedir("/api/registries", headers=ok)[2])["registries"] == [{"host": "ghcr.io", "user": "ana"}]
            finally:
                globals()["PODMAN"] = velho_podman
                registry_authfile().unlink(missing_ok=True)
            # saving what the form already shows again is not a conflict with itself
            st, de_novo = previa(cfg(ports=est["effective"]["ports"], volumes=est["effective"]["volumes"],
                                     env=est["effective"]["env"], caps=est["effective"]["caps"], restart="on-failure"))
            assert not de_novo["errors"], de_novo["errors"]

            # the unit moved under the customization: flagged
            antes = O.read_override(unidade)
            O.write_override(unidade, antes.replace(O.recorded_base(antes), "0" * 16))
            assert json.loads(pedir("/api/custom?unit=homebox", headers=ok)[2])["base_changed"] is True
            O.write_override(unidade, antes)

            st, rev = pedir("/api/custom/reset", json.dumps({"unit": "homebox"}).encode(), api)[0:3:2]
            assert st == 202, rev
            assert esperar(rev)["rc"] == 0 and O.read_override(unidade) is None, "revert removes the file"
            assert json.loads(pedir("/api/custom?unit=homebox", headers=ok)[2])["override"] is False

            # limits: offered only where the user's systemd delegates the controllers (a stand-in file says so)
            with tempfile.TemporaryDirectory() as cg:
                falso_cg = Path(cg, "cgroup.controllers")
                lim = {"memory": "512m", "cpus": "1.5"}

                def com_limites(cfg_base):
                    return {**cfg_base, "limits": lim}
                falso_cg.write_text("pids\n")
                os.environ["QH_CGROUP_CONTROLLERS"] = str(falso_cg)
                try:
                    assert json.loads(pedir("/api/custom?unit=homebox", headers=ok)[2])["limits"] == {"memory": False, "cpu": False}
                    st, pre = previa(com_limites(cfg()))
                    assert pre["errors"] and "não delega o controlador memory" in pre["errors"][0], pre
                    assert previa(cfg())[1]["errors"] == [], "a form without limits is not affected"
                    falso_cg.write_text("cpuset cpu io memory pids\n")
                    assert json.loads(pedir("/api/custom?unit=homebox", headers=ok)[2])["limits"] == {"memory": True, "cpu": True}
                    st, pre = previa(com_limites(cfg()))
                    assert not pre["errors"] and "Memory=512m" in pre["text"] and "PodmanArgs=--cpus=1.5" in pre["text"], pre
                    assert "--memory 512m" in pre["generated"] and "--cpus=1.5" in pre["generated"], pre["generated"]
                    st, ap = pedir("/api/custom/apply", json.dumps({"unit": "homebox", "config": com_limites(cfg())}).encode(), api)[0:3:2]
                    assert st == 202 and esperar(ap)["rc"] == 0, ap
                    est2 = json.loads(pedir("/api/custom?unit=homebox", headers=ok)[2])
                    assert est2["limit_values"] == {"memory": "512m", "cpus": "1.5"} and est2["override"], est2
                    st, rev = pedir("/api/custom/reset", json.dumps({"unit": "homebox"}).encode(), api)[0:3:2]
                    assert st == 202 and esperar(rev)["rc"] == 0 and O.read_override(unidade) is None
                    # a network the form names that does not exist: planned with its unit, made on apply, and the unit joins it
                    st, pn = previa({**cfg(), "network": "meu-net.network"})
                    assert not pn["errors"] and "Network=meu-net.network" in pn["text"] and pn["new_network"] == "meu-net.network", pn
                    assert previa({**cfg(), "network": "Meu Net"})[1]["errors"], "a name that is not a valid one"
                    st, an = pedir("/api/custom/apply", json.dumps({"unit": "homebox", "config": {**cfg(), "network": "meu-net.network"}}).encode(), api)[0:3:2]
                    assert st == 202 and esperar(an)["rc"] == 0, an
                    assert "NetworkName=meu-net" in (systemd_dir() / "meu-net.network").read_text() and "meu-net.network" in network_choices("", "homebox"), "the network is made and offered"
                    pedir("/api/custom/reset", json.dumps({"unit": "homebox"}).encode(), api)
                    (systemd_dir() / "meu-net.network").unlink()
                finally:
                    os.environ.pop("QH_CGROUP_CONTROLLERS", None)

            # logos and screenshots: served from the app's own folder, behind the login, and nothing else
            logo = manifest.icon_file(I.APPS / "memos")
            assert pedir(f"/assets/memos/{logo}")[0] == 303, "the assets need the login too (redirected to /login)"
            st, h, corpo = pedir(f"/assets/memos/{logo}", headers=ok)
            assert st == 200 and h["Content-Type"] == manifest_tipo(logo) and len(corpo) > 80, (st, h)
            assert "sandbox" in h["Content-Security-Policy"] and "private" in h["Cache-Control"]
            first = sorted((I.APPS / "memos" / "screenshots").glob("1.*"))
            if first:
                assert pedir(f"/assets/memos/screenshots/{first[0].name}", headers=ok)[0] == 200
            for ruim in ("/assets/memos/../../install.py", "/assets/nope/icon.svg", "/assets/memos/app.json",
                         "/assets/memos/screenshots/../app.json", "/assets/memos/memos.container", "/assets/memos/icon.exe"):
                assert pedir(ruim, headers=ok)[0] == 404, ruim
            cat_icone = json.loads(pedir("/api/catalog", headers=ok)[2])["apps"][0]["icon"]
            assert cat_icone.startswith("/assets/"), "the catalog points at the store's own assets"

            # folder picker: only inside the permitted roots, by real path, no symlink out, no hidden, no files
            raiz_v = Path(tmp, ".config/containers/volumes")
            (raiz_v / "meus/dados").mkdir(parents=True, exist_ok=True)
            (raiz_v / ".oculta").mkdir(exist_ok=True)
            (raiz_v / "arquivo.txt").write_text("x")
            with tempfile.TemporaryDirectory() as fora:
                if not (raiz_v / "fuga").exists():
                    (raiz_v / "fuga").symlink_to(fora)
                lr = json.loads(pedir("/api/dirs", headers=ok)[2])
                assert [d["path"] for d in lr["dirs"]] == [os.path.realpath(raiz_v)] and lr["parent"] is None, lr
                lv = json.loads(pedir("/api/dirs?path=" + urllib.parse.quote(lr["dirs"][0]["path"]), headers=ok)[2])
                nomes = [d["name"] for d in lv["dirs"]]
                assert "meus" in nomes and not {".oculta", "arquivo.txt", "fuga"} & set(nomes), lv   # no file, no hidden, no symlink
                assert lv["parent"] is None and lv["at_root"] is True and lv["value"].startswith(("%h", str(tmp))), lv
                sub = json.loads(pedir("/api/dirs?path=" + urllib.parse.quote(next(d["path"] for d in lv["dirs"] if d["name"] == "meus")), headers=ok)[2])
                assert [d["name"] for d in sub["dirs"]] == ["dados"] and sub["parent"] == lv["path"], sub
                assert pedir("/api/dirs?path=" + urllib.parse.quote(lv["path"] + "/../.."), headers=ok)[0] == 400, "no .. out of the root"
                assert pedir("/api/dirs?path=" + urllib.parse.quote(fora), headers=ok)[0] == 400, "a folder outside the roots"
                assert pedir("/api/dirs?path=" + urllib.parse.quote(lv["path"] + "/fuga"), headers=ok)[0] == 400, "a symlink that leads out"
                assert pedir("/api/dirs?path=%25h/.config/containers/volumes/meus", headers=ok)[0] == 200, "%h is understood"
                assert pedir("/api/dirs?path=/etc", headers=ok)[0] == 400
            assert pedir("/api/dirs")[0] == 401, "the picker needs the login too"

            # customize BEFORE the install: the form works on the unit as it will be written; the install
            # applies it once the unit exists; and a preview is the only thing allowed on what is not installed
            assert installed_unit("mailpit") is None
            assert pedir("/api/custom?unit=mailpit", headers=ok)[0] == 404, "without `pre`, an uninstalled unit is still not there"
            pre = json.loads(pedir("/api/custom?unit=mailpit&pre=1", headers=ok)[2])
            assert pre["pre"] is True and pre["override"] is False and pre["effective"]["env"] is not None, pre
            assert pedir("/api/custom/apply", json.dumps({"unit": "mailpit", "pre": True, "config": {}}).encode(), api)[0] == 404, \
                "apply never works on an uninstalled unit"
            cfg_pre = {"ports": pre["effective"]["ports"], "volumes": pre["effective"]["volumes"],
                       "env": pre["effective"]["env"] + [{"key": "PRE_NOVA", "value": "antes"}],
                       "devices": pre["effective"]["devices"], "caps": pre["effective"]["caps"], "restart": "on-failure"}
            st, corpo = pedir("/api/custom/preview", json.dumps({"unit": "mailpit", "pre": True, "config": cfg_pre}).encode(), api)[0:3:2]
            vis = json.loads(corpo)
            assert st == 200 and not vis["errors"] and "PRE_NOVA=antes" in vis["text"] and "base_text" not in vis, vis
            ruim_pre = {**cfg_pre, "env": [{"key": "1ruim", "value": "x"}]}
            st, _, corpo = pedir("/api/run", json.dumps({"app": "mailpit", "action": "install", "custom": {"mailpit": ruim_pre}}).encode(), api)
            assert st == 400 and "variável" in json.loads(corpo)["error"], "a bad customization refuses the install before it starts"
            st, _, corpo = pedir("/api/run", json.dumps({"app": "mailpit", "action": "install", "custom": {"homebox": cfg_pre}}).encode(), api)
            assert st == 400, "a customization of another app's unit does not ride on this install"
            st, _, corpo = pedir("/api/run", json.dumps({"app": "mailpit", "action": "update", "custom": {"mailpit": cfg_pre}}).encode(), api)
            assert st == 400, "only an install takes one"
            proprio = unit_repo_text("mailpit").replace("[Container]", "[Container]\nLabel=qh.meu=sim", 1)
            perigo = proprio.replace("[Container]", "[Container]\nPodmanArgs=--privileged", 1)
            for ruim_u, esperado in (({"homebox": proprio}, 400), ({"mailpit": ""}, 400), ({"mailpit": "[Service]\nRestart=no\n"}, 400), ({"mailpit": perigo}, 400)):
                st, _, corpo = pedir("/api/run", json.dumps({"app": "mailpit", "action": "install", "custom_units": ruim_u}).encode(), api)
                assert st == esperado, (ruim_u, st, corpo)
            assert json.loads(pedir("/api/run", json.dumps({"app": "mailpit", "action": "install", "custom_units": {"mailpit": perigo}}).encode(), api)[2])["need_ack"] is True
            assert pedir("/api/run", json.dumps({"app": "mailpit", "action": "update", "custom_units": {"mailpit": proprio}}).encode(), api)[0] == 400, "only an install takes one"
            assert not unit_custom_file("mailpit").is_file(), "a refused install writes nothing"
            assert pedir("/api/run", json.dumps({"app": "mailpit", "action": "install", "access": "lan"}).encode(), api)[0] == 400
            st, _, corpo = pedir("/api/run", json.dumps({"app": "mailpit", "action": "install", "custom": {"mailpit": cfg_pre},
                                                         "custom_units": {"mailpit": proprio}, "access": "both"}).encode(), api)
            assert st == 202, (st, corpo)
            job = json.loads(corpo)["job"]
            for _ in range(600):
                estado = json.loads(pedir(f"/api/job/{job}", headers=ok)[2])
                if estado["rc"] is not None:
                    break
                time.sleep(0.5)
            assert estado["rc"] == 0 and "mailpit" in estado["output"], estado["output"][-400:]
            gravado = O.read_override(installed_unit("mailpit"))
            assert gravado and "PRE_NOVA=antes" in gravado and "Restart=on-failure" in gravado, gravado
            assert I.app_accesses(Path(tmp)).get("mailpit") == "both", "the access of the sheet is saved as the app's exception"
            assert unit_custom_file("mailpit").read_text() == proprio and "qh.meu=sim" in installed_unit("mailpit").read_text(), "the install used the person's own unit"
            assert json.loads(pedir("/api/catalog", headers=ok)[2])["apps"] and I.Service("mailpit", PREFIX).has_custom_unit("mailpit.container")

            # the .env variables come filled in on the install sheet; the ones changed there are written into the .env the install makes
            pb = json.loads(pedir("/api/custom?unit=bazarr&pre=1", headers=ok)[2])
            padroes = {e["key"]: e["value"] for e in pb["env_file"]}
            assert padroes.get("PUID") == "0" and padroes.get("TZ") == "${TZ}", pb["env_file"]
            por_chave = {e["key"]: e for e in pb["env_file"]}
            assert por_chave["TZ"]["var"] == "TZ" and por_chave["TZ"]["resolved"] and "var" not in por_chave["PUID"], por_chave
            assert json.loads(pedir("/api/custom?unit=homebox", headers=ok)[2])["env_file"] == [], "an installed unit has its own .env: the sheet does not show the example"
            # the TZ row is the variable, and what it resolves to follows the zone chosen in Settings
            I.save_tz("Europe/Lisbon", Path(PREFIX))
            try:
                tzl = {e["key"]: e for e in json.loads(pedir("/api/custom?unit=bazarr&pre=1", headers=ok)[2])["env_file"]}
                assert tzl["TZ"]["value"] == "${TZ}" and tzl["TZ"]["resolved"] == "Europe/Lisbon", tzl
            finally:
                I.save_tz(None, Path(PREFIX))
            cfg_b = {"ports": pb["effective"]["ports"], "volumes": pb["effective"]["volumes"], "env": pb["effective"]["env"],
                     "devices": pb["effective"]["devices"], "caps": pb["effective"]["caps"], "restart": pb["restart"] or ""}
            for ruim_e in ({"NAO_EXISTE": "x"}, {"PUID": "1\n2"}, {"PUID": "x" * 600}, ["PUID"], {"PUID": "${TZ}"}, {"TZ": "${PUID}"}):
                st, _, corpo = pedir("/api/run", json.dumps({"app": "bazarr", "action": "install", "custom": {"bazarr": {**cfg_b, "envfile": ruim_e}}}).encode(), api)
                assert st == 400, (ruim_e, st, corpo)
            st, _, corpo = pedir("/api/run", json.dumps({"app": "bazarr", "action": "install",
                                                         "custom": {"bazarr": {**cfg_b, "envfile": {"PUID": "1234"}}}}).encode(), api)
            assert st == 202, (st, corpo)
            for _ in range(600):
                estado = json.loads(pedir(f"/api/job/{json.loads(corpo)['job']}", headers=ok)[2])
                if estado["rc"] is not None:
                    break
                time.sleep(0.5)
            envb = I.Service("bazarr", PREFIX).env_file_for("bazarr")
            assert estado["rc"] == 0 and "PUID=1234" in Path(envb).read_text() and "PGID=0" in Path(envb).read_text() and "TZ=" in Path(envb).read_text(), (estado["output"][-300:], Path(envb).read_text())
            assert "${" not in Path(envb).read_text(), "a global variable is written as its value, never as a reference"

            # the panel on its own: settings (the access rule), update everything, delete the data with a typed name
            def espera_job(corpo_json):
                job = json.loads(corpo_json)["job"]
                for _ in range(600):
                    est = json.loads(pedir(f"/api/job/{job}", headers=ok)[2])
                    if est["rc"] is not None:
                        return est
                    time.sleep(0.5)
            cfg0 = json.loads(pedir("/api/settings", headers=ok)[2])
            assert cfg0["access"] == "tailnet" and cfg0["modes"] == ["local", "tailnet", "both"] and cfg0["tailnet"] is False, cfg0
            assert pedir("/api/settings", json.dumps({"access": "lan"}).encode(), api)[0] == 400
            st, _, corpo = pedir("/api/settings", json.dumps({"access": "both"}).encode(), api)
            assert st == 202 and espera_job(corpo)["rc"] == 0
            cfg1 = json.loads(pedir("/api/settings", headers=ok)[2])
            assert cfg1["access"] == "both" and cfg1["default"] is False, cfg1
            st, _, corpo = pedir("/api/settings", json.dumps({"access": "tailnet"}).encode(), api)
            assert espera_job(corpo)["rc"] == 0
            # the time zone of the apps: readable, a bad zone refused, saved through qh, applied as a job, and dropped again
            tz0 = json.loads(pedir("/api/tz", headers=ok)[2])
            assert tz0["saved"] is None and "UTC" in tz0["zones"] and tz0["host"] and isinstance(tz0["apps"], list), tz0
            assert pedir("/api/tz", json.dumps({"zone": "Not/AZone"}).encode(), api)[0] == 400
            assert pedir("/api/tz", json.dumps({"zone": ""}).encode(), ok)[0] == 403, "a POST needs the CSRF header"
            assert pedir("/api/tz", json.dumps({"zone": "", "apply": True}).encode(), api)[0] == 400, "nothing to apply without a zone"
            st, _, corpo = pedir("/api/tz", json.dumps({"zone": "Europe/Lisbon"}).encode(), api)
            assert st == 202 and espera_job(corpo)["rc"] == 0
            assert json.loads(pedir("/api/tz", headers=ok)[2])["saved"] == "Europe/Lisbon"
            st, _, corpo = pedir("/api/tz", json.dumps({"zone": "America/Sao_Paulo", "apply": True}).encode(), api)
            fim = espera_job(corpo)
            assert st == 202 and fim["rc"] == 0 and json.loads(pedir("/api/tz", headers=ok)[2])["saved"] == "America/Sao_Paulo", fim
            st, _, corpo = pedir("/api/tz", json.dumps({"zone": ""}).encode(), api)
            assert espera_job(corpo)["rc"] == 0 and json.loads(pedir("/api/tz", headers=ok)[2])["saved"] is None
            # network: the state is readable, a bad choice is refused, and a good one starts the qh job
            n0 = json.loads(pedir("/api/network", headers=ok)[2])
            assert n0["mode"] == "tailscale" and n0["chosen"] is False and n0["tailscale"]["installed"] in (True, False) and "commands" in n0, n0
            assert pedir("/api/network", json.dumps({"mode": "wireguard"}).encode(), api)[0] == 400
            assert pedir("/api/network", json.dumps({"mode": "headscale", "tailnet": ""}).encode(), api)[0] == 400, "Headscale needs a name"
            assert pedir("/api/network", json.dumps({"mode": "headscale", "tailnet": "casa", "server_url": "ftp://x"}).encode(), api)[0] == 400
            st, _, c = pedir("/api/network", json.dumps({"mode": "local"}).encode(), api)
            assert st == 202, c
            jn = json.loads(c)["job"]
            for _ in range(200):
                est = json.loads(pedir(f"/api/job/{jn}", headers=ok)[2])
                if est["rc"] is not None:
                    break
                time.sleep(0.2)
            assert est["rc"] == 0 and "network: local" in est["output"], est["output"][-300:]
            assert N.load(Path(tmp))["mode"] == "local" and json.loads(pedir("/api/network", headers=ok)[2])["mode"] == "local"
            N.save(Path(tmp), {"mode": "tailscale", "server_url": "", "tailnet": ""})
            pedir("/api/settings", json.dumps({"access": "tailnet"}).encode(), api)
            # the tailnet cleanup: the account is needed, a token that is not an API token is refused, and the three jobs (keep the token, see, delete) talk to the API
            # the compose import: the preview is the engine's dry run (nothing recorded), a refused file says why
            ymlok = json.dumps({"compose": "services:\n  a:\n    image: nginx:1.27\n    ports: ['8091:80']\n", "name": "zzcmp"}).encode()
            assert pedir("/api/import/preview", ymlok, {})[0] in (401, 403), "the import needs the account"
            rp = pedir("/api/import/preview", ymlok, api)
            assert rp[0] == 200 and "zzcmp" in json.loads(rp[2])["text"], rp
            rp = pedir("/api/import/preview", json.dumps({"compose": "services:\n  a:\n    build: .\n", "name": "zzcmp"}).encode(), api)
            assert rp[0] == 400 and "build" in json.loads(rp[2])["error"], rp
            assert pedir("/api/import/preview", json.dumps({"compose": "x", "name": "Bad Name"}).encode(), api)[0] == 400
            assert not (I.APPS / "zzcmp").exists()
            assert pedir("/api/import/harden", json.dumps({"name": "zzcmp"}).encode(), api)[0] == 400, "only an imported app can be probed"
            rc_ = pedir("/api/import/compose", json.dumps({"image": "nginx:1.27", "ports": ["8091:80"], "volumes": ["data:/data"], "env": ["A=b"], "memory": "256m"}).encode(), api)
            assert rc_[0] == 200 and "mem_limit" in json.loads(rc_[2])["compose"], rc_
            assert pedir("/api/import/compose", json.dumps({"image": "a b"}).encode(), api)[0] == 400
            assert pedir("/api/import/search", json.dumps({"q": "nginx"}).encode(), api)[0] == 400, "a sandbox does not search"
            assert pedir("/api/tailnet-clean", headers={})[0] in (401, 403), "the cleanup needs the account"
            assert json.loads(pedir("/api/tailnet-clean", headers=ok)[2]) == {"mode": "tailscale", "key": False, "tag": "tag:tsdproxy", "days": 14}
            assert pedir("/api/tailnet-clean", json.dumps({"action": "key", "value": "tskey-auth-abcdefgh12"}).encode(), api)[0] == 400, "an auth key cannot delete devices"
            assert pedir("/api/tailnet-clean", json.dumps({"action": "plan", "days": 0}).encode(), api)[0] == 400
            assert pedir("/api/tailnet-clean", json.dumps({"action": "nope"}).encode(), api)[0] == 400
            # the Sandboxes page: the account is needed, the arguments are checked here, and an action is a job of `qh --sandbox`
            assert pedir("/api/sandboxes", headers={})[0] in (401, 403)
            sb = json.loads(pedir("/api/sandboxes", headers=ok)[2])
            assert sb["prefix"] and sb["sandboxes"] == [] and sb["kits"][0]["name"] == "claude" and sb["kits"][0]["credential"]["kept"], sb
            sbp = lambda c: pedir("/api/sandboxes", json.dumps(c).encode(), api)
            for ruim in ({"action": "nope"}, {"action": "create", "name": "Bad Name"}, {"action": "create", "name": "ok1", "kit": "nada"},
                         {"action": "create", "name": "ok1", "cpus": "2"}, {"action": "create", "name": "ok1", "allow": ["a b"]},
                         {"action": "create", "name": "ok1", "workspace": "/etc"}, {"action": "start", "name": "ghost"},
                         {"action": "credential", "kit": "claude", "credential_env": "NOPE", "value": "x"}):
                assert sbp(ruim)[0] == 400, ruim
            for _ in range(50):
                st, _, c = sbp({"action": "create", "name": "caixa", "no_credential": True, "allow": ["example.org"]})
                if st != 409 and b"outra tarefa" not in c:
                    break
                time.sleep(0.2)
            assert st in (200, 202), c
            jn = json.loads(c)["job"]
            for _ in range(150):
                est = json.loads(pedir(f"/api/job/{jn}", headers=ok)[2])
                if est["rc"] is not None:
                    break
                time.sleep(0.2)
            assert est["rc"] == 0, est["output"][-300:]
            rec = SBX.load_record(Path(tmp))
            assert rec["caixa"]["mode"] == "login" and "example.org" in (SBX.paths(Path(tmp), "caixa")["egress"]).read_text(), rec
            assert sbp({"action": "create", "name": "caixa"})[0] == 400, "the name is taken"
            assert sbp({"action": "rm", "name": "caixa", "purge": True, "confirm": "outro"})[0] == 400, "purge needs the name typed"
            assert sbp({"action": "allow", "name": "caixa", "allow": []})[0] == 400
            assert sbp({"action": "create", "name": "c2", "clone": "/etc"})[0] == 400, "a clone of the system is refused like a handed folder"
            assert sbp({"action": "create", "name": "c2", "clone": str(Path(tmp)), "workspace": str(Path(tmp))})[0] == 400, "a clone and a handed folder exclude each other"
            assert sbp({"action": "pull", "name": "caixa"})[0] == 400, "pull needs a sandbox made with a clone"
            assert sbp({"action": "pull", "name": "ghost"})[0] == 400
            assert sbp({"action": "credential", "kit": "shell", "value": "x" * 20})[0] == 400, "the shell kit has no credential"
            st, _, c = sbp({"action": "create", "name": "motor", "engine": True, "no_credential": True})
            assert st in (200, 202), c
            for _ in range(150):
                est = json.loads(pedir(f"/api/job/{json.loads(c)['job']}", headers=ok)[2])
                if est["rc"] is not None:
                    break
                time.sleep(0.2)
            assert est["rc"] == 0 and SBX.load_record(Path(tmp))["motor"]["engine"] is True, est["output"][-300:]
            for ruim in ({"action": "mcp", "name": "caixa", "alias": "x", "url": "http://x.example"}, {"action": "mcp", "name": "caixa", "alias": "x", "url": "https://x.example", "token": "a b"},
                         {"action": "mcp_rm", "name": "caixa", "alias": "nada"}, {"action": "mcp", "name": "ghost", "alias": "x", "url": "https://x.example"}):
                assert sbp(ruim)[0] == 400, ruim
            for corpo, esperado in (({"action": "mcp", "name": "caixa", "alias": "docs", "url": "https://docs.example.com/mcp", "tools": "search"}, ["docs"]), ({"action": "mcp_rm", "name": "caixa", "alias": "docs"}, [])):
                st, _, c = sbp(corpo)
                assert st in (200, 202), c
                for _ in range(150):
                    est = json.loads(pedir(f"/api/job/{json.loads(c)['job']}", headers=ok)[2])
                    if est["rc"] is not None:
                        break
                    time.sleep(0.2)
                assert est["rc"] == 0 and sorted(SBX.load_record(Path(tmp))["caixa"].get("mcp", {})) == esperado, est["output"][-300:]
            # a local (stdio) server: refused with an unpinned image or a command that is not words; accepted, it shows in the list as local and goes out again
            for ruim in ({"action": "mcp_stdio", "name": "caixa", "alias": "f", "image": "mcp/fetch", "command": "mcp-server-fetch"},
                         {"action": "mcp_stdio", "name": "caixa", "alias": "f", "image": "mcp/fetch:1.0", "command": "a;b"},
                         {"action": "mcp_stdio", "name": "caixa", "alias": "f", "image": "mcp/fetch:1.0", "command": "x", "token": "t"},
                         {"action": "mcp_stdio", "name": "ghost", "alias": "f", "image": "mcp/fetch:1.0", "command": "x"}):
                assert sbp(ruim)[0] == 400, ruim
            for corpo, esperado in (({"action": "mcp_stdio", "name": "caixa", "alias": "fetch", "image": "docker.io/mcp/fetch:1.0", "command": "mcp-server-fetch", "env": "API_TOKEN", "token": "abc", "tools": "fetch"}, ["fetch"]),
                                    ({"action": "mcp_rm", "name": "caixa", "alias": "fetch"}, [])):
                st, _, c = sbp(corpo)
                assert st in (200, 202), c
                for _ in range(150):
                    est = json.loads(pedir(f"/api/job/{json.loads(c)['job']}", headers=ok)[2])
                    if est["rc"] is not None:
                        break
                    time.sleep(0.2)
                assert est["rc"] == 0 and sorted(SBX.load_record(Path(tmp))["caixa"].get("mcp", {})) == esperado, est["output"][-300:]
                if esperado:
                    lista = json.loads(pedir("/api/sandboxes", headers=ok)[2])
                    assert [m["local"] for b in lista["sandboxes"] for m in b.get("mcp", []) if b["name"] == "caixa"] == ["docker.io/mcp/fetch:1.0"], lista
            kits_api = [k["name"] for k in json.loads(pedir("/api/sandboxes", headers=ok)[2])["kits"]]
            assert kits_api == ["claude", "codex", "gemini", "shell"], kits_api
            apagados_ts = []

            class FakeTs(BaseHTTPRequestHandler):
                def log_message(self, *a):
                    pass

                def _ok(self):
                    if self.headers.get("Authorization") != "Bearer tskey-api-aaaaaaaa1":
                        self.send_response(401); self.end_headers(); return False
                    return True

                def do_GET(self):
                    if self._ok():
                        corpo = json.dumps({"devices": [{"id": "z1", "hostname": "oldapp", "tags": ["tag:tsdproxy"], "connectedToControl": False,
                                                         "lastSeen": "2020-01-01T00:00:00Z"},
                                                        {"id": "z2", "hostname": "phone", "tags": [], "connectedToControl": False,
                                                         "lastSeen": "2020-01-01T00:00:00Z"}]}).encode()
                        self.send_response(200); self.send_header("Content-Length", str(len(corpo))); self.end_headers(); self.wfile.write(corpo)

                def do_DELETE(self):
                    if self._ok():
                        apagados_ts.append(self.path.rsplit("/", 1)[1])
                        self.send_response(200); self.send_header("Content-Length", "0"); self.end_headers()
            fake_ts = ThreadingHTTPServer(("127.0.0.1", 0), FakeTs)
            threading.Thread(target=fake_ts.serve_forever, daemon=True).start()

            def job_ts(corpo):
                for _ in range(50):                         # the job before this one may still hold the lock a moment after its output is complete
                    st, _, c = pedir("/api/tailnet-clean", json.dumps(corpo).encode(), api)
                    if st != 409:
                        break
                    time.sleep(0.2)
                assert st == 202, (st, c)
                jid = json.loads(c)["job"]
                for _ in range(200):
                    est = json.loads(pedir(f"/api/job/{jid}", headers=ok)[2])
                    if est["rc"] is not None:
                        return est
                    time.sleep(0.2)
                raise AssertionError("the job did not finish")
            try:
                est = job_ts({"action": "plan"})
                assert est["rc"] == 1 and "qh --tailnet-key" in est["output"], est["output"][-300:]          # no token yet
                os.environ["QH_TAILSCALE_API"] = f"http://127.0.0.1:{fake_ts.server_address[1]}"
                est = job_ts({"action": "key", "value": "tskey-api-aaaaaaaa1"})
                assert est["rc"] == 0 and "saved" in est["output"].lower(), est["output"][-300:]
                assert json.loads(pedir("/api/tailnet-clean", headers=ok)[2])["key"] is True
                assert oct(Path(tmp, ".config/containers/secrets/tailnet/api-key.txt").stat().st_mode & 0o777) == "0o600", "the token file is 0600"
                est = job_ts({"action": "plan"})
                assert est["rc"] == 0 and "oldapp" in est["output"] and "phone" not in est["output"] and apagados_ts == [], est["output"][-300:]   # listed, the phone untouched, nothing deleted
                est = job_ts({"action": "apply", "days": 30})
                assert est["rc"] == 0 and apagados_ts == ["z1"], (est["output"][-300:], apagados_ts)
                # a bad token at the API is refused before it is kept
                os.environ["QH_TAILSCALE_API"] = f"http://127.0.0.1:{fake_ts.server_address[1]}"
                assert job_ts({"action": "key", "value": "tskey-api-wrongwrong1"})["rc"] == 1
            finally:
                os.environ.pop("QH_TAILSCALE_API", None)
                fake_ts.shutdown()
            # shared path variables: listed for the account, set through a job that refuses a name no installed app uses
            assert pedir("/api/vars", headers={})[0] in (401, 403), "the variables need the account"
            assert isinstance(json.loads(pedir("/api/vars", headers=ok)[2])["vars"], list)
            assert pedir("/api/vars", json.dumps({"name": "x y", "value": "/a"}).encode(), api)[0] == 400, "a bad name is refused"
            assert pedir("/api/vars", json.dumps({"name": "MEDIA_DATA_DIR", "value": "/a b"}).encode(), api)[0] == 400, "a path with a space is refused"
            # arr link: the job runs `qh --arr-link`; with no arr app installed on the test host it says so and fails
            assert pedir("/api/arr-link", json.dumps({}).encode(), {})[0] in (401, 403), "the arr link needs the account"
            assert pedir("/api/arr-link", json.dumps({"user": "admin"}).encode(), api)[0] == 400, "a user with no password is refused"
            for _ in range(50):
                st, _, c = pedir("/api/arr-link", json.dumps({}).encode(), api)
                if st != 409:
                    break
                time.sleep(0.2)
            assert st == 202, c
            jn = json.loads(c)["job"]
            for _ in range(200):
                est = json.loads(pedir(f"/api/job/{jn}", headers=ok)[2])
                if est["rc"] is not None:
                    break
                time.sleep(0.2)
            assert est["rc"] == 1 and "No Sonarr" in est["output"], est["output"][-300:]

            # service widgets: the address from the catalog, the credential from the panel, never sent back
            falso_cat = [{"id": "immich", "main_unit": "immich", "web": [{"unit": "immich", "local": "http://x:2283", "tailnet": None}],
                          "units": [{"unit": "immich", "installed": True}]},
                         {"id": "sonarr", "main_unit": "sonarr", "web": [{"unit": "sonarr", "local": "http://x:8989", "tailnet": "https://sonarr.t"}],
                          "units": [{"unit": "sonarr", "installed": True}]}]
            pedidos = []
            def api_falsa(u, h=None):
                pedidos.append((u, h))
                return {"photos": 3, "videos": 1, "usage": 10} if "statistics" in u else {"totalRecords": 4} if "pageSize" in u else [{}]
            st0 = svc_state(apps=falso_cat, get=api_falsa)
            assert [x["type"] for x in st0["immich"]] == ["immich"] and [x["type"] for x in st0["sonarr"]] == ["sonarr"], "the widgets of an installed app"
            assert st0["immich"][0]["configured"] is False and "fields" not in st0["immich"][0] and not pedidos, "nothing is asked without a key"
            antes_cat = catalog
            globals()["catalog"] = lambda lang="en": {"apps": falso_cat}
            try:
                assert pedir("/api/svc/config", json.dumps({"app": "immich", "slot": "immich", "values": {"password": "x"}}).encode(), api)[0] == 400, "only the fields the type takes"
                assert pedir("/api/svc/config", json.dumps({"app": "immich", "slot": "nope", "values": {"key": "x"}}).encode(), api)[0] == 400
                assert pedir("/api/svc/config", json.dumps({"app": "immich", "slot": "immich", "values": {"url": "ftp://x"}}).encode(), api)[0] == 400
                st, _, c = pedir("/api/svc/config", json.dumps({"app": "immich", "slot": "immich", "values": {"key": "segredo-123"}}).encode(), api)
                assert st == 200 and b"segredo-123" not in c, "the key never comes back"
                assert W.load(Path(tmp))["immich"] == {"key": "segredo-123"}
                pedir("/api/svc/config", json.dumps({"app": "sonarr", "slot": "sonarr", "values": {"key": "k2"}}).encode(), api)
                lido = svc_state(apps=falso_cat, get=api_falsa)
                assert {x["key"]: x["value"] for x in lido["immich"][0]["fields"]} == {"photos": 3, "videos": 1, "storage": 10}, lido
                assert pedidos[0] == ("http://x:2283/api/server/statistics", {"x-api-key": "segredo-123"})
                assert any(u.startswith("https://sonarr.t/api/v3/") for u, _ in pedidos), "the tailnet address first, when there is one"
                pedir("/api/svc/config", json.dumps({"app": "immich", "slot": "immich", "values": {"key": ""}}).encode(), api)
                assert W.load(Path(tmp))["immich"] == {"key": "segredo-123"}, "an empty box keeps the key"
                pedir("/api/svc/config", json.dumps({"app": "immich", "slot": "immich", "values": {"clear": True}}).encode(), api)
                assert W.load(Path(tmp))["immich"] == {}, "clear forgets it"
            finally:
                globals()["catalog"] = antes_cat

            # site monitor: up when it answers below a 500 (a 401 login page is up), down when nothing answers
            class Site(BaseHTTPRequestHandler):
                def do_HEAD(self):
                    codigo = {"/up": 200, "/login": 401, "/nohead": 405, "/broken": 502}[self.path]
                    self.send_response(codigo); self.end_headers()
                def do_GET(self):
                    self.send_response(200); self.end_headers()
                def log_message(self, *a): pass
            site = ThreadingHTTPServer(("127.0.0.1", 0), Site)
            threading.Thread(target=site.serve_forever, daemon=True).start()
            raiz = f"http://127.0.0.1:{site.server_address[1]}"
            assert probe(raiz + "/up")["ok"] and probe(raiz + "/login")["ok"], "answering, even with a login page, is up"
            sem_head = probe(raiz + "/nohead")
            assert sem_head["ok"] is True and sem_head["status"] == 200, "a refused HEAD falls back to GET"
            assert probe(raiz + "/broken")["ok"] is False and probe(raiz + "/broken")["status"] == 502
            assert probe("http://127.0.0.1:1/")["ok"] is False and probe("http://127.0.0.1:1/")["status"] is None, "nothing listening is down"
            site.shutdown()
            assert json.loads(pedir("/api/monitor", headers=ok)[2]) == {"apps": {}}, "a sandbox monitors nothing"
            fake = {"https://x.example": {"ok": False, "status": None, "ms": None}, "http://10.0.0.1:1": {"ok": True, "status": 200, "ms": 4}}
            falso_cat2 = {"apps": [{"id": "z", "units": [{"unit": "z", "installed": True}], "web": [{"unit": "z", "tailnet": "https://x.example", "local": "http://10.0.0.1:1"}]}]}
            _cat0 = globals()["catalog"]
            globals()["catalog"] = lambda lang="en": falso_cat2
            try:
                r_mon = monitor(force=True, sondar=lambda u: fake[u])
            finally:
                globals()["catalog"] = _cat0
            assert r_mon["z"]["ok"] is True and r_mon["z"]["tailnet_down"] is True, "the app that answers locally while the tailnet does not is not reported as down"
            MON["at"] = 0

            # appearance: validated, kept on the server; the background is sniffed by its bytes, served only after login
            u0 = json.loads(pedir("/api/ui", headers=ok)[2])
            assert u0["theme"] == "system" and u0["accent"] == "blue" and u0["icon_size"] == "medium" and u0["depth"] == "flat" and u0["background"] is False, u0
            assert pedir("/api/ui", json.dumps({"theme": "neon"}).encode(), api)[0] == 400
            assert pedir("/api/ui", json.dumps({"bg_blur": 99}).encode(), api)[0] == 400
            assert pedir("/api/ui", json.dumps({"icon_size": "huge"}).encode(), api)[0] == 400 and pedir("/api/ui", json.dumps({"depth": "x"}).encode(), api)[0] == 400
            assert pedir("/style.css")[0] == 200 and pedir("/fonts/jakarta.woff2")[2][:4] == b"wOF2", "the login page draws with the stylesheet and the font, signed out"
            import gzip as _gzip
            st, h, cru = pedir("/style.css")
            assert "Content-Encoding" not in h and h["ETag"] and h["Cache-Control"] == "no-cache", "no gzip unless asked; revalidated"
            st, h2, comp = pedir("/style.css", headers={"Accept-Encoding": "gzip"})
            assert h2["Content-Encoding"] == "gzip" and _gzip.decompress(comp) == cru and len(comp) < len(cru) / 2, "style.css goes out gzipped"
            assert int(h2["Content-Length"]) == len(comp) and h2["ETag"] == h["ETag"]
            st, _, vazio = pedir("/style.css", headers={"If-None-Match": h["ETag"]})
            assert st == 304 and vazio == b"", "an unchanged file is a 304 with no body"
            assert pedir("/style.css", headers={"If-None-Match": '"old"'})[0] == 200
            assert pedir("/api/ui", json.dumps({"nope": 1}).encode(), api)[0] == 400
            st, _, c = pedir("/api/ui", json.dumps({"theme": "dark", "accent": "teal", "density": "compact", "lang": "pt"}).encode(), api)
            assert st == 200 and json.loads(c)["accent"] == "teal" and json.loads(pedir("/api/ui", headers=ok)[2])["density"] == "compact"
            pag = pedir("/", headers=ok)[2].decode()
            assert 'data-accent="teal"' in pag and 'data-theme="dark"' in pag and 'data-density="compact"' in pag, "the saved look is in the first paint"
            png = b"\x89PNG\r\n\x1a\n" + b"\0" * 64
            assert pedir("/api/ui/background", b"<svg onload=alert(1)>", api)[0] == 400, "only PNG, JPEG or WebP, by their bytes"
            st, _, c = pedir("/api/ui/background", png, api)
            assert st == 200 and json.loads(c)["background"] is True
            assert pedir("/ui/background")[0] in (303, 401), "the background needs the login too"
            st, cab, c = pedir("/ui/background", headers=ok)
            assert st == 200 and c == png and cab.get("Content-Type") == "image/png", (st, cab)
            assert json.loads(pedir("/api/ui/background", b"", api)[2])["background"] is False, "an empty body removes it"
            # how an app looks: title, colour and web address saved, the icon uploaded and served, all through the login
            st, _, c = pedir("/api/look", json.dumps({"app": "homebox", "title": "Minha Caixa", "icon_bg": "#112233",
                                                      "webui": {"tailnet": {"scheme": "https", "host": "caixa.lan", "port": "8443", "path": "/x"}, "local": {"port": "9090"}}}).encode(), api)
            assert st == 200 and json.loads(c)["look"]["title"] == "Minha Caixa", (st, c)
            assert pedir("/api/look", json.dumps({"app": "homebox", "icon_bg": "azul"}).encode(), api)[0] == 400
            assert pedir("/api/look", json.dumps({"app": "nao-existe", "title": "x"}).encode(), api)[0] == 400
            hb = next(a for a in json.loads(pedir("/api/catalog?lang=en", headers=ok)[2])["apps"] if a["id"] == "homebox")
            assert hb["name"] == "Minha Caixa" and hb["icon_cfg"]["bg"] == "#112233" and hb["look"]["webui"]["tailnet"]["port"] == 8443 and hb["look"]["webui"]["local"]["port"] == 9090 and hb["name_default"] == "HomeBox", hb["name"]
            assert pedir("/api/look/icon-upload?app=homebox", b"<svg onload=alert(1)></svg>", api)[0] == 400
            st, _, c = pedir("/api/look/icon-upload?app=homebox", b"<svg xmlns='http://www.w3.org/2000/svg'><circle r='4'/></svg>", api)
            assert st == 200 and json.loads(c)["icon"] is True
            st, cab, c = pedir("/ui/icon/homebox", headers=ok)
            assert st == 200 and c.startswith(b"<svg") and cab.get("Content-Type") == "image/svg+xml" and "sandbox" in cab.get("Content-Security-Policy", ""), (st, cab)
            assert pedir("/ui/icon/homebox")[0] in (303, 401), "the icon needs the login too"
            hb = next(a for a in json.loads(pedir("/api/catalog?lang=en", headers=ok)[2])["apps"] if a["id"] == "homebox")
            assert hb["icon"].startswith("/ui/icon/homebox?v=") and hb["look"]["own_icon"] is True
            (Path(PREFIX) / "icone.png").write_bytes(png)
            st, _, c = pedir("/api/look/icon", json.dumps({"app": "homebox", "url": "~/icone.png"}).encode(), api)
            assert st == 200 and json.loads(c)["look"]["icon_src"] == "~/icone.png", (st, c)
            assert pedir("/api/look/icon", json.dumps({"app": "homebox", "url": "/etc/hostname"}).encode(), api)[0] == 400, "only files inside the home folder"
            hb = next(a for a in json.loads(pedir("/api/catalog?lang=en", headers=ok)[2])["apps"] if a["id"] == "homebox")
            assert hb["look"]["icon_src"] == "~/icone.png" and hb["icon_default"] and hb["icon"].startswith("/ui/icon/"), hb["look"]
            assert json.loads(pedir("/api/look/icon", json.dumps({"app": "homebox", "remove": True}).encode(), api)[2])["icon"] is False
            assert pedir("/api/look/icon", json.dumps({"app": "homebox", "url": "https://example.com/a.png"}).encode(), api)[0] == 400, "a sandbox does not fetch"
            pedir("/api/look", json.dumps({"app": "homebox", "title": "", "icon_bg": "", "webui": {}}).encode(), api)
            hb = next(a for a in json.loads(pedir("/api/catalog?lang=en", headers=ok)[2])["apps"] if a["id"] == "homebox")
            assert hb["name"] == "HomeBox" and "webui" not in hb["look"], "empty fields put the defaults back"
            pedir("/api/ui", json.dumps({"theme": "system", "accent": "blue", "density": "comfortable"}).encode(), api)

            # alerts: opt-in, validated, the token never comes back, a test message reaches the ntfy topic
            recebido = []
            class Ntfy(BaseHTTPRequestHandler):
                def do_POST(self):
                    recebido.append((self.path, self.headers.get("Authorization"), self.rfile.read(int(self.headers["Content-Length"]))))
                    self.send_response(200); self.end_headers()
                def log_message(self, *a): pass
            ntfy = ThreadingHTTPServer(("127.0.0.1", 0), Ntfy)
            threading.Thread(target=ntfy.serve_forever, daemon=True).start()
            al0 = json.loads(pedir("/api/alerts", headers=ok)[2])
            assert al0["config"]["enabled"] is False and "token" not in al0["config"], al0
            assert pedir("/api/alerts", json.dumps({"enabled": True}).encode(), api)[0] == 400, "on needs a server and a topic"
            assert pedir("/api/alerts/test", b"{}", api)[0] == 400
            corpo_al = {"enabled": True, "server": f"http://127.0.0.1:{ntfy.server_address[1]}", "topic": "lab", "token": "tk_abc"}
            st, _, c = pedir("/api/alerts", json.dumps(corpo_al).encode(), api)
            assert st == 200 and json.loads(c)["config"]["has_token"] is True and b"tk_abc" not in c, c
            assert b"tk_abc" not in pedir("/api/alerts", headers=ok)[2]
            st, _, c = pedir("/api/alerts", json.dumps({"disk_percent": 80}).encode(), api)
            assert st == 200 and A.load(Path(tmp))["token"] == "tk_abc" and A.load(Path(tmp))["disk_percent"] == 80, "the token stays when the form leaves it blank"
            assert pedir("/api/alerts/test", b"{}", api)[0] == 200
            assert recebido and recebido[0][0] == "/lab" and recebido[0][1] == "Bearer tk_abc", recebido
            ntfy.shutdown()
            pedir("/api/alerts", json.dumps({"enabled": False}).encode(), api)
            assert pedir("/api/update-all", b"{}", api)[0] == 400, "nothing to update in the sandbox"
            assert choice_args("windows", [{"unit": "", "key": "VERSION", "value": "2003"}]) == ["--choice=VERSION=2003"]
            assert choice_args("windows", [{"unit": "", "key": "VERSION", "value": "nope"}]) is None, "only a value on the app's own list"
            assert choice_args("windows", [{"unit": "", "key": "RAM_SIZE", "value": "64G"}]) is None, "and only a question the app asks"
            antes_apps, apps_with_update_orig = None, apps_with_update
            try:
                globals()["apps_with_update"] = lambda lang="en": [("homebox", "update")]
                st, _, corpo = pedir("/api/update-all", b"{}", api)
                assert st == 202 and json.loads(corpo)["apps"] == ["homebox"], corpo
                est = espera_job(corpo)
                assert est["rc"] == 0 and "=== [1/1] homebox ===" in est["output"], est["output"][-300:]
            finally:
                globals()["apps_with_update"] = apps_with_update_orig
            # ask: a value that breaks the manifest's rule is refused before anything is installed
            st, _, corpo = pedir("/api/run", json.dumps({"app": "vaultwarden", "action": "install",
                                                        "secrets": {"vaultwarden-admin-token": "plain"}, "vars": {}}).encode(), api)
            assert st == 400 and "vaultwarden-admin-token" in json.loads(corpo)["error"] and "argon2" in json.loads(corpo)["error"].lower(), corpo
            cat_v = next(a for a in json.loads(pedir("/api/catalog", headers=ok)[2])["apps"] if a["id"] == "vaultwarden")
            assert cat_v["asks"]["secrets"][0]["field"]["required"] is True, "the catalog carries the ask entry"

            # power: only the two known verbs, and not while a job runs (a sandbox never touches the machine)
            assert pedir("/api/power", json.dumps({"action": "halt"}).encode(), api)[0] == 400
            assert pedir("/api/power", json.dumps({"action": "reboot"}).encode(), api)[0] == 202
            JOB_LOCK.acquire()
            try:
                assert pedir("/api/power", json.dumps({"action": "poweroff"}).encode(), api)[0] == 409, "busy: no power action"
            finally:
                JOB_LOCK.release()
            # scheduled power: armed, listed, replaced and cancelled; bad times refused (a sandbox never calls systemd)
            assert json.loads(pedir("/api/power", headers=ok)[2]) == {"scheduled": None}
            st, _, corpo = pedir("/api/power", json.dumps({"action": "reboot", "minutes": 30}).encode(), api)
            assert st == 202 and json.loads(corpo)["scheduled"]["action"] == "reboot", corpo
            assert json.loads(pedir("/api/power", headers=ok)[2])["scheduled"]["action"] == "reboot"
            assert pedir("/api/power", json.dumps({"action": "poweroff", "at": "03:30"}).encode(), api)[0] == 202
            assert json.loads(pedir("/api/power", headers=ok)[2])["scheduled"]["action"] == "poweroff", "the new one replaces the old"
            assert pedir("/api/power", json.dumps({"action": "reboot", "minutes": 0}).encode(), api)[0] == 400
            assert pedir("/api/power", json.dumps({"action": "reboot", "at": "25:00"}).encode(), api)[0] == 400
            assert pedir("/api/power", json.dumps({"action": "cancel"}).encode(), api)[0] == 200
            assert json.loads(pedir("/api/power", headers=ok)[2]) == {"scheduled": None}
            # files: the app's volume folders, listed, previewed and downloaded; nothing outside them, no links
            apps_f = json.loads(pedir("/api/files", headers=ok)[2])["entries"]
            assert apps_f and all(e["type"] == "dir" for e in apps_f), apps_f
            dono = apps_f[0]["name"]
            raizes = json.loads(pedir(f"/api/files?path={dono}", headers=ok)[2])["entries"]
            assert raizes and raizes[0]["type"] == "dir", raizes
            vol = Path(tmp, ".config/containers/volumes", raizes[0]["name"])
            (vol / "sub").mkdir(parents=True, exist_ok=True)
            (vol / "sub/a.txt").write_text("olá\n"); (vol / "sub/b.bin").write_bytes(b"\x00\x01")
            os.symlink("/etc/passwd", vol / "sub/pw")
            base_f = f"{dono}/{raizes[0]['name']}"
            lista = json.loads(pedir(f"/api/files?path={urllib.parse.quote(base_f + '/sub')}", headers=ok)[2])
            assert [e["name"] for e in lista["entries"]] == ["a.txt", "b.bin", "pw"] and lista["entries"][2]["type"] == "link", lista
            pv = json.loads(pedir(f"/api/files/preview?path={urllib.parse.quote(base_f + '/sub/a.txt')}", headers=ok)[2])
            assert pv["text"] == "olá\n", pv
            assert pedir(f"/api/files/preview?path={urllib.parse.quote(base_f + '/sub/b.bin')}", headers=ok)[0] == 415
            st, h, corpo = pedir(f"/api/files/download?path={urllib.parse.quote(base_f + '/sub/a.txt')}", headers=ok)
            assert st == 200 and corpo == "olá\n".encode() and "attachment" in h["Content-Disposition"], (st, corpo)
            (vol / "sub/p.png").write_bytes(b"\x89PNG")
            st, h, c = pedir(f"/api/files/download?path={urllib.parse.quote(base_f + '/sub/p.png')}&inline=1", headers=ok)
            assert st == 200 and h["Content-Type"] == "image/png" and h["Content-Disposition"].startswith("inline"), dict(h)
            st, h, c = pedir(f"/api/files/download?path={urllib.parse.quote(base_f + '/sub/a.txt')}&inline=1", headers=ok)
            assert h["Content-Type"] == "application/octet-stream" and h["Content-Disposition"].startswith("attachment"), "only images are shown inline"
            for ruim in (base_f + "/sub/pw", base_f + "/../x", dono + "/nope", "nope", base_f + "/sub/missing"):
                assert pedir(f"/api/files?path={urllib.parse.quote(ruim)}", headers=ok)[0] in (400, 404), ruim
                assert pedir(f"/api/files/download?path={urllib.parse.quote(ruim)}", headers=ok)[0] in (400, 404), ruim
            assert pedir("/api/files/download?path=" + urllib.parse.quote(base_f), headers=ok)[0] == 400, "a folder is not a download"
            cat_p = json.loads(pedir("/api/catalog", headers=ok)[2])
            assert cat_p["podman_recommended"] == I.RECOMMENDED_PODMAN and isinstance(cat_p["podman_outdated"], bool) and isinstance(cat_p["oci_runtime"], str), "the catalog says which Podman it was verified on"
            # migrate: an install made under media-stack is found, offered and moved to the apps that replaced it
            assert json.loads(pedir("/api/catalog", headers=ok)[2])["legacy"] == [], "no old install here"
            assert pedir("/api/migrate", json.dumps({"from": "nope"}).encode(), api)[0] == 400
            assert pedir("/api/migrate", json.dumps({"from": "media-stack"}).encode(), api)[0] == 404, "nothing to move"
            velho_d = Path(tmp, ".config/containers/systemd/media-stack"); velho_d.mkdir(parents=True)
            (velho_d / "media-stack-sonarr.container").write_text("[Container]\nImage=x\nVolume=%h/.config/containers/volumes/media-stack/sonarr/config:/config:Z\n")
            Path(tmp, ".config/containers/volumes/media-stack/sonarr/config").mkdir(parents=True)
            Path(tmp, ".config/containers/volumes/media-stack/sonarr/config/db").write_text("data")
            lg = json.loads(pedir("/api/catalog", headers=ok)[2])["legacy"]
            assert lg and lg[0]["from"] == "media-stack" and [u["new"] for u in lg[0]["units"]] == ["sonarr"], lg
            st, _, c = pedir("/api/migrate", json.dumps({"from": "media-stack"}).encode(), api)
            assert st == 202 and json.loads(c)["apps"] == ["sonarr"], c
            est_m = espera_job(c)
            assert est_m["rc"] == 0, est_m["output"][-500:]
            assert Path(tmp, ".config/containers/volumes/sonarr/config/db").read_text() == "data" and installed_unit("sonarr") is not None
            assert json.loads(pedir("/api/catalog", headers=ok)[2])["legacy"] == [], "moved: nothing old is left"
            assert pedir("/api/migrate", json.dumps({"from": "media-stack"}).encode(), ok)[0] == 403, "needs the CSRF header"
            # drift: what the repository changed since the install, as a diff the panel shows before the update
            d_ok = json.loads(pedir("/api/drift?unit=homebox", headers=ok)[2])
            assert d_ok["changed"] is False and d_ok["diff"] == "", d_ok
            inst_h = installed_unit("homebox"); texto_h = inst_h.read_text()
            inst_h.write_text(texto_h.replace("[Container]", "[Container]\nLabel=stale=1", 1))
            d_ch = json.loads(pedir("/api/drift?unit=homebox", headers=ok)[2])
            inst_h.write_text(texto_h)
            assert d_ch["changed"] is True and "-Label=stale=1" in d_ch["diff"] and d_ch["diff"].startswith("--- installed"), d_ch
            assert pedir("/api/drift?unit=memos", headers=ok)[0] == 404 and pedir("/api/drift?unit=nope", headers=ok)[0] == 400
            # the unit as text: reviewed, saved as the person's own, applied by qh, and put back
            rep = json.loads(pedir("/api/custom?unit=homebox", headers=ok)[2])
            assert rep["custom_unit"] is False and rep["unit_source"] == rep["repo_text"] and "[Container]" in rep["repo_text"], rep.keys()
            def rev(texto, caminho="unit-check", **extra):
                return pedir(f"/api/custom/{caminho}", json.dumps({"unit": "homebox", "text": texto, **extra}).encode(), api)
            st, _, c = rev(rep["repo_text"])
            assert st == 200 and json.loads(c) == {"errors": [], "warnings": [], "changed": False}, c
            st, _, c = rev(rep["repo_text"] + "\n# a note\n")
            assert json.loads(c)["changed"] is True and not json.loads(c)["errors"] and not json.loads(c)["warnings"], c
            assert json.loads(rev("")[2])["errors"] and json.loads(rev("[Service]\nRestart=always\n")[2])["errors"], "no Image: refused"
            risco = rep["repo_text"].replace("[Container]", "[Container]\nPodmanArgs=--privileged\nAddCapability=SYS_ADMIN", 1)
            avisos = json.loads(rev(risco)[2])["warnings"]
            assert any("--privileged" in a for a in avisos) and any("SYS_ADMIN" in a for a in avisos), avisos
            assert any("ExecStartPre" in a for a in json.loads(rev(rep["repo_text"] + "\n[Service]\nExecStartPre=/bin/true\n")[2])["warnings"])
            st, _, c = rev(risco, "unit-save")
            assert st == 400 and json.loads(c)["need_ack"] is True and not unit_custom_file("homebox").is_file(), "warnings need a yes"
            assert rev("", "unit-save")[0] == 400
            st, _, c = rev(risco, "unit-save", ack=True)
            assert st == 202, c
            est_u = espera_job(c)
            assert est_u["rc"] == 0, est_u["output"][-600:]
            assert unit_custom_file("homebox").read_text() == risco and "--privileged" in installed_unit("homebox").read_text(), "qh wrote the unit from it"
            rep2 = json.loads(pedir("/api/custom?unit=homebox", headers=ok)[2])
            assert rep2["custom_unit"] is True and rep2["unit_source"] == risco and rep2["repo_text"] == rep["repo_text"]
            st, _, c = rev(rep["repo_text"], "unit-save")
            assert st == 202 and espera_job(c)["rc"] == 0 and not unit_custom_file("homebox").is_file(), "the repository's own text is not custom"
            assert "--privileged" not in installed_unit("homebox").read_text()
            assert espera_job(rev(risco, "unit-save", ack=True)[2])["rc"] == 0 and unit_custom_file("homebox").is_file()
            st, _, c = pedir("/api/custom/unit-reset", json.dumps({"unit": "homebox"}).encode(), api)
            assert st == 202 and espera_job(c)["rc"] == 0 and not unit_custom_file("homebox").is_file(), "reset goes back to the repository's"
            assert pedir("/api/custom/unit-save", json.dumps({"unit": "memos", "text": "x"}).encode(), api)[0] in (400, 404)
            assert pedir("/api/custom/unit-save", json.dumps({"unit": "homebox", "text": risco}).encode(), ok)[0] == 403, "needs the CSRF header"
            # the person's own lines (60-custom.conf): reviewed, written beside the generated drop-ins, removed by an empty text
            def lin(texto, rota, **extra):
                st, _, c = pedir(f"/api/custom/dropin-{rota}", json.dumps({"unit": "homebox", "text": texto, **extra}).encode(), api)
                return st, c
            assert json.loads(lin("[Container]\nEnvironment=A=b\n", "check")[1])["errors"] == []
            assert json.loads(lin("[Container]\nImage=x\n", "check")[1])["errors"], "a version is the repository's"
            assert json.loads(lin("[Foo]\nA=b\n", "check")[1])["errors"] and json.loads(lin("oops", "check")[1])["errors"]
            assert lin("[Container]\nImage=x\n", "save")[0] == 400
            assert lin("[Container]\nPodmanArgs=--x\n", "save")[0] == 400, "a risky line needs a yes"
            st, c = lin("[Container]\nEnvironment=A=b\n", "save")
            assert st == 202 and espera_job(c)["rc"] == 0 and custom_dropin_path("homebox").read_text() == "[Container]\nEnvironment=A=b\n"
            assert json.loads(pedir("/api/custom?unit=homebox", headers=ok)[2])["custom_dropin"].startswith("[Container]"), "the sheet gets it back"
            assert espera_job(lin("", "save")[1])["rc"] == 0 and not custom_dropin_path("homebox").exists(), "an empty text removes it"
            # files, changing them: create, upload (whole or cut), rename, copy, move and delete; nothing leaves the volume
            Q = urllib.parse.quote
            def op(**d):
                return pedir("/api/files/op", json.dumps(d).encode(), api)
            assert op(op="mkdir", path=base_f, name="docs")[0] == 200 and (vol / "docs").is_dir()
            assert op(op="mkdir", path=base_f, name="docs")[0] == 409
            assert op(op="mkdir", path=base_f, name="../x")[0] == 400
            assert op(op="mkdir", path=dono, name="x")[0] == 400, "no folder is chosen above the volumes"
            assert pedir("/api/files/op", json.dumps({"op": "mkdir", "path": base_f, "name": "z"}).encode(), ok)[0] == 403, "the CSRF header is needed"
            st, _, c = pedir(f"/api/files/upload?path={Q(base_f + '/docs')}&name=r.txt", b"12345", api)
            assert st == 200 and json.loads(c) == {"name": "r.txt"} and (vol / "docs/r.txt").read_bytes() == b"12345", (st, c)
            st, _, c = pedir(f"/api/files/upload?path={Q(base_f + '/docs')}&name=r.txt", b"67", api)
            assert json.loads(c) == {"name": "r (1).txt"}, "a taken name is not overwritten"
            st, _, c = pedir(f"/api/files/upload?path={Q(base_f + '/docs')}&name=r.txt&overwrite=1", b"new", api)
            assert (vol / "docs/r.txt").read_bytes() == b"new"
            assert pedir(f"/api/files/upload?path={Q(base_f + '/docs')}&name=..%2Fx", b"1", api)[0] == 400
            assert pedir(f"/api/files/upload?path={Q(base_f + '/sub/pw')}&name=x", b"1", api)[0] == 400, "not into a link"
            assert pedir(f"/api/files/upload?path={Q(dono)}&name=x", b"1", api)[0] == 400
            assert op(op="rename", path=base_f + "/docs/r.txt", name="s.txt")[0] == 200 and (vol / "docs/s.txt").exists()
            assert op(op="copy", path=base_f + "/docs/s.txt", to=base_f + "/sub")[0] == 200 and (vol / "sub/s.txt").exists()
            assert op(op="move", path=base_f + "/docs", to=base_f + "/sub")[0] == 200 and (vol / "sub/docs/s.txt").exists() and not (vol / "docs").exists()
            assert op(op="move", path=base_f + "/sub", to=base_f + "/sub/docs")[0] == 400, "a folder does not go into itself"
            assert op(op="delete", path=base_f + "/sub/docs")[0] == 200 and not (vol / "sub/docs").exists()
            assert op(op="delete", path=base_f)[0] == 400, "the volume itself is not deleted"
            assert op(op="delete", path=base_f + "/sub/pw")[0] == 200 and not os.path.lexists(vol / "sub/pw") and Path("/etc/passwd").exists(), "a link goes, its target stays"
            assert op(op="delete", path=base_f + "/nope")[0] == 404
            assert op(op="wat", path=base_f)[0] == 400
            # search, zip, the size limit and the lock on a running app
            achou = json.loads(pedir(f"/api/files/search?path={Q(base_f)}&q=S.TXT", headers=ok)[2])
            assert "sub/s.txt" in [e["path"] for e in achou["entries"]], achou
            assert pedir(f"/api/files/search?path={Q(base_f)}&q=", headers=ok)[0] == 400, "an empty search is refused"
            assert pedir(f"/api/files/search?path=&q=a", headers=ok)[0] == 400, "no search at the top"
            via_app = json.loads(pedir(f"/api/files/search?path={Q(base_f.split('/')[0])}&q=s.txt", headers=ok)[2])
            assert any(e["path"].endswith("sub/s.txt") for e in via_app["entries"]), via_app
            st, cab, corpo = pedir(f"/api/files/zip?path={Q(base_f)}&name=sub", headers=ok)
            import io, zipfile as _zf
            assert st == 200 and "sub/s.txt" in _zf.ZipFile(io.BytesIO(corpo)).namelist(), (st, corpo[:80])
            assert pedir(f"/api/files/zip?path={Q(base_f)}&name=nope", headers=ok)[0] == 404
            assert pedir(f"/api/files/zip?path={Q(base_f)}", headers=ok)[0] == 400, "a zip of nothing"
            assert pedir(f"/api/files/zip?path={Q(base_f)}&name=..%2Fx", headers=ok)[0] == 400
            limite = FILES_UPLOAD_MAX
            globals()["FILES_UPLOAD_MAX"] = 4
            try:
                assert pedir(f"/api/files/upload?path={Q(base_f + '/sub')}&name=big.bin", b"12345", api)[0] == 413, "over the limit"
                assert pedir(f"/api/files/upload?path={Q(base_f + '/sub')}&name=ok.bin", b"1234", api)[0] == 200
                lim = json.loads(pedir(f"/api/files?path={Q(base_f)}", headers=ok)[2])["limits"]
                assert lim["upload_max"] == 4 and lim["free"] is not None, lim
            finally:
                globals()["FILES_UPLOAD_MAX"] = limite
            os.environ["QH_FILES_RUNNING"] = base_f.split("/")[0]
            try:
                assert op(op="delete", path=base_f + "/sub/s.txt")[0] == 409 and (vol / "sub/s.txt").exists(), "a running app's data is not deleted"
                assert op(op="move", path=base_f + "/sub/s.txt", to=base_f)[0] == 409
                assert op(op="rename", path=base_f + "/sub/s.txt", name="t.txt")[0] == 409
                assert op(op="copy", path=base_f + "/sub/s.txt", to=base_f)[0] == 200, "copying out is allowed"
                assert op(op="mkdir", path=base_f, name="nova")[0] == 200, "so is making a folder"
                assert json.loads(pedir(f"/api/files?path={Q(base_f)}", headers=ok)[2])["running"] is True
            finally:
                del os.environ["QH_FILES_RUNNING"]
            assert op(op="delete", path=base_f + "/nova")[0] == 200 and op(op="delete", path=base_f + "/s.txt")[0] == 200, "stopped, it is free again"
            # read-only roots: the units and the .env files can be looked at, never changed; the secrets are not reachable
            Path(tmp, ".config/containers/env").mkdir(parents=True, exist_ok=True)
            Path(tmp, ".config/containers/env/x.env").write_text("A=1\n")
            Path(tmp, ".config/containers/secrets/x").mkdir(parents=True, exist_ok=True)
            Path(tmp, ".config/containers/secrets/x/token.txt").write_text("SECRET")
            topo = [e["name"] for e in json.loads(pedir("/api/files", headers=ok)[2])["entries"]]
            assert "@systemd" in topo and "@env" in topo and not any("secret" in n for n in topo), topo
            lista_env = [e["name"] for e in json.loads(pedir("/api/files?path=%40env", headers=ok)[2])["entries"]]
            assert "x.env" in lista_env, lista_env
            assert json.loads(pedir("/api/files/preview?path=%40env%2Fx.env", headers=ok)[2])["text"] == "A=1\n"
            assert pedir("/api/files/download?path=%40env%2Fx.env", headers=ok)[2] == b"A=1\n"
            for corpo_ro in ({"op": "mkdir", "path": "@env", "name": "n"}, {"op": "delete", "path": "@env/x.env"},
                             {"op": "rename", "path": "@env/x.env", "name": "y"}, {"op": "copy", "path": base_f + "/sub/a.txt", "to": "@env"},
                             {"op": "move", "path": "@systemd/nope", "to": base_f}):
                assert pedir("/api/files/op", json.dumps(corpo_ro).encode(), api)[0] == 403, corpo_ro
            assert pedir("/api/files/upload?path=%40env&name=n", b"1", api)[0] == 403
            assert Path(tmp, ".config/containers/env/x.env").read_text() == "A=1\n" and not Path(tmp, ".config/containers/env/n").exists()
            for fora in ("@secrets", "@secrets/x", "@env/../secrets/x/token.txt"):
                assert pedir(f"/api/files?path={urllib.parse.quote(fora)}", headers=ok)[0] in (400, 404), fora
            os.symlink(Path(tmp, ".config/containers/secrets"), Path(tmp, ".config/containers/env/linked"))
            assert pedir("/api/files?path=%40env%2Flinked", headers=ok)[0] == 400, "a link into the secrets is not followed"
            assert pedir("/api/files/download?path=%40env%2Flinked%2Fx%2Ftoken.txt", headers=ok)[0] == 400
            os.unlink(Path(tmp, ".config/containers/env/linked"))
            # disk usage: the volumes of an installed app, summed
            uso = json.loads(pedir("/api/usage?refresh=1", headers=ok)[2])
            assert all(set(x) == {"app", "bytes"} for x in uso["apps"]) and uso["at"] > 0, uso
            # the running job can be found again after its window was closed
            assert json.loads(pedir("/api/jobs/active", headers=ok)[2]) == {"job": None}, "nothing running"
            lento = start_job("_host", "update-all", [["sleep", "1"]], "en")
            vivo = json.loads(pedir("/api/jobs/active", headers=ok)[2])["job"]
            assert vivo and vivo["id"] == lento.id and vivo["action"] == "update-all" and vivo["started"] and vivo["step"] is None and vivo["apps"] is None, vivo
            for _ in range(100):
                if lento.rc is not None:
                    break
                time.sleep(0.1)
            assert json.loads(pedir("/api/jobs/active", headers=ok)[2]) == {"job": None}, "finished is not running"
            # the live stream: refused without a login; with one, the job, the host line and the numbers arrive as events, and the connection stays open
            assert pedir("/api/stream")[0] == 401, "the stream needs the login"
            import http.client
            ligacao = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=10)
            ligacao.request("GET", "/api/stream", headers=ok)
            resp = ligacao.getresponse()
            assert resp.status == 200 and resp.getheader("Content-Type") == "text/event-stream" and resp.getheader("X-Accel-Buffering") == "no", resp.status
            vistos = {}
            while len(vistos) < 4:
                linha = resp.readline().decode()
                assert linha, "the stream closed early"
                if linha.startswith("event: "):
                    nome = linha[7:].strip()
                    vistos[nome] = json.loads(resp.readline().decode()[6:])
            assert set(vistos) == {"jobs", "containers", "host", "stats"} and vistos["jobs"] == {"job": None} and "mem" in vistos["host"] and "stats" in vistos["stats"], vistos
            ligacao.close()
            # Podman's events: a health check repeating itself says nothing, a change does; the number moves once things settle
            saude, ev = {}, lambda acao, **k: {"Type": "container", "Action": acao, "id": "c1", **k}
            assert not event_matters(ev("health_status", HealthStatus="healthy"), saude), "the first answer of one already running"
            assert not event_matters(ev("health_status", HealthStatus="healthy"), saude)
            assert event_matters(ev("health_status", HealthStatus="unhealthy"), saude)
            assert event_matters(ev("start"), saude) and event_matters(ev("health_status", HealthStatus="healthy"), saude), "starting to healthy"
            assert event_matters(ev("died"), saude) and event_matters(ev("remove"), saude) and saude == {}
            assert not event_matters(ev("exec_died"), saude) and event_matters({"Type": "image", "Action": "pull"}, saude)
            v = events_version()
            events_mark()
            assert events_version() == v, "not settled yet"
            EVENTS["last"] -= EVENTS_QUIET
            assert events_version() == v + 1 and events_version() == v + 1
            events_mark()
            EVENTS["first"] -= EVENTS_MAX
            assert events_version() == v + 2, "a host that never goes quiet still publishes"
            # a job over several apps tells which one it is on (for the badge's "2/19"), and the step inside it
            varios = start_job("_host", "settings", [["sh", "-c", "echo '=== [2/19] actual ==='; echo '[5/6] restart actual'; sleep 1"]], "en")
            time.sleep(0.4)
            vivo = json.loads(pedir("/api/jobs/active", headers=ok)[2])["job"]
            assert vivo and vivo["apps"] == {"n": 2, "of": 19, "name": "actual"} and vivo["step"]["n"] == 5, vivo
            for _ in range(100):
                if varios.rc is not None:
                    break
                time.sleep(0.1)
            # a failing command does not stop the ones after it, and the job still ends as failed
            j = start_job("_host", "update-all", [["sh", "-c", "echo first; exit 3"], ["echo", "second"]], "en", continuar=True)
            for _ in range(100):
                if j.rc is not None:
                    break
                time.sleep(0.1)
            assert j.rc == 3 and "first" in "".join(j.out) and "second" in "".join(j.out), (j.rc, j.out)
            # delete the data: the name typed, twice (here and in qh), and only for an installed service
            assert installed_unit("mailpit") is not None
            for confirma in (None, "outro", ""):
                corpo_p = {"app": "mailpit", "action": "remove", "purge": True, **({"confirm": confirma} if confirma is not None else {})}
                assert pedir("/api/run", json.dumps(corpo_p).encode(), api)[0] == 400, confirma
            assert installed_unit("mailpit") is not None, "a refused purge touches nothing"
            plano_p = json.loads(pedir("/api/plan?app=mailpit&action=remove&purge=1", headers=ok)[2])
            assert "DELETE DATA" in plano_p["output"] or "APAGA" in plano_p["output"].upper(), plano_p["output"][:200]
            st, _, corpo = pedir("/api/run", json.dumps({"app": "mailpit", "action": "remove", "purge": True, "confirm": "mailpit"}).encode(), api)
            assert st == 202, (st, corpo)
            assert espera_job(corpo)["rc"] == 0 and installed_unit("mailpit") is None, "the typed name deletes it"
            assert not Path(tmp, ".config/containers/volumes/mailpit").exists(), "and its data"

            # deprecated: a service marked in app.json is not offered for install, but stays manageable
            with tempfile.TemporaryDirectory() as dep:
                copia = Path(dep, "apps")
                shutil.copytree(I.APPS, copia, ignore_dangling_symlinks=True)
                for nome in ("memos", "homebox"):
                    dados = manifest.load(copia / nome)
                    dados["deprecated"] = "Archived upstream."
                    manifest.path_of(copia / nome).write_text(manifest.dump(dados))
                original, I.APPS = I.APPS, copia
                try:
                    st, _, corpo = pedir("/api/run", json.dumps({"app": "memos", "action": "install"}).encode(), api)
                    assert st == 400 and "Archived upstream." in json.loads(corpo)["error"], (st, corpo)
                    st, _, corpo = pedir("/api/run", json.dumps({"app": "memos", "action": "install", "lang": "pt"}).encode(), api)
                    assert st == 400 and "Archived upstream." in json.loads(corpo)["error"], "the reason is the same on the Portuguese page"
                    st, _, corpo = pedir("/api/plan?app=memos&action=install", headers=ok)
                    assert st == 400 and "memos" in json.loads(corpo)["error"], "the plan of an install is refused too"
                    assert pedir("/api/plan?app=memos&action=update", headers=ok)[0] == 200, "only the install is refused"
                    assert install_refusal("homebox") is None, "one that is already installed is never refused"
                    assert install_refusal("gitea") is None, "and an unmarked one is not"
                finally:
                    I.APPS = original

            # resources: a sandbox without a stand-in podman reports nothing; with one, the page can list and prune
            assert json.loads(pedir("/api/resources", headers=ok)[2])["images"] == [], "a sandbox touches no real podman"
            assert pedir("/api/prune", json.dumps({"kind": "images"}).encode(), api)[0] == 400
            with tempfile.TemporaryDirectory() as fk:
                falso = Path(fk, "podman")
                falso.write_text("""#!/bin/sh
case "$*" in
  "images --format json") echo '[{"Id":"i9","Names":["docker.io/o/old:1"],"Size":500,"Containers":0}]';;
  "ps -a --format json") echo '[]';;
  "network ls --format json") echo '[{"name":"podman"}]';;
  "volume ls --filter dangling=true --format json") echo '[{"Name":"vf"}]';;
  "ps -a -q --filter ancestor=i9") ;;
  "rmi --force i9"|"volume rm vf") echo gone;;
  *) echo "unexpected: $*" >&2; exit 1;;
esac
""")
                falso.chmod(0o755)
                os.environ["QH_PODMAN"], resources.PODMAN = str(falso), str(falso)
                try:
                    r = json.loads(pedir("/api/resources", headers=ok)[2])
                    assert [i["id"] for i in r["images"]] == ["i9"] and r["reclaimable"] == 500 and r["volumes"][0]["name"] == "vf", r
                    assert pedir("/api/prune", json.dumps({"kind": "bogus"}).encode(), api)[0] == 400
                    assert pedir("/api/prune", json.dumps({"kind": "volumes"}).encode(), api)[0] == 400, "volumes need the word typed"
                    st, _, corpo = pedir("/api/prune", json.dumps({"kind": "images"}).encode(), api)
                    assert st == 202 and esperar(corpo)["rc"] == 0
                    st, _, corpo = pedir("/api/prune", json.dumps({"kind": "volumes", "confirm": "volumes"}).encode(), api)
                    assert st == 202 and esperar(corpo)["rc"] == 0
                    assert json.loads(pedir("/api/history?app=_host", headers=ok)[2])["entries"][0]["action"] == "prune"
                finally:
                    os.environ.pop("QH_PODMAN", None)
                    resources.PODMAN = "podman"

            # what Podman says: health with the last runs, what really runs (values masked), the images, and the force verbs
            with tempfile.TemporaryDirectory() as fk2:
                nome_h = I.container_name(next(app_glob("*/homebox.container")))
                alvo_secret = next(iter(ctrinfo.secret_env_keys(installed_unit("homebox").read_text())), "ADMIN_TOKEN")
                inspecao = {"Id": "f" * 64, "Name": nome_h, "ImageName": "docker.io/x/homebox:1", "Image": "a" * 64, "Created": "2026-11-18T00:00:00Z",
                            "Path": "/app", "Args": ["serve"], "RestartCount": 1,
                            "State": {"Status": "running", "Running": True, "StartedAt": "2026-11-18T00:00:01Z",
                                      "Health": {"Status": "unhealthy", "FailingStreak": 3, "Log": [
                                          {"Start": "t1", "End": "t1", "ExitCode": 0, "Output": ""}, {"Start": "t2", "End": "t2", "ExitCode": 1, "Output": "boom"}]}},
                            "Config": {"Env": [f"{alvo_secret}=hunter2", "TZ=UTC"], "Healthcheck": {"Test": ["CMD-SHELL", "true"], "Interval": 30 * 10 ** 9, "Retries": 3},
                                       "HealthcheckOnFailureAction": "none"},
                            "HostConfig": {"ReadonlyRootfs": True, "PidsLimit": 256}, "Mounts": [], "NetworkSettings": {"Networks": {}, "Ports": {}}}
                imagens_j = [{"Id": "1" * 12 + "aa", "Names": ["docker.io/x/old:1"], "Size": 900, "Containers": 0, "CreatedAt": "2026-01-01T00:00:00Z",
                              "Labels": {"org.opencontainers.image.version": "1.0"}},
                             {"Id": "2" * 12 + "bb", "Names": ["docker.io/x/homebox:1"], "Size": 500, "Containers": 1, "CreatedAt": "2026-02-01T00:00:00Z"}]
                ctrs_j = [{"Names": [nome_h], "ImageID": "2" * 12 + "bb", "State": "running", "Id": "d" * 64, "Image": "docker.io/x/homebox:1"},
                          {"Names": ["stray"], "State": "exited", "Id": "e" * 64, "Image": "golang:1", "Created": 1700000000},
                          {"Names": ["busy"], "State": "running", "Id": "f" * 64, "Image": "golang:1"}]
                vols_j = [{"Name": "vf"}, {"Name": "vu", "CreatedAt": "2026-03-01T00:00:00Z"}]
                falso2 = Path(fk2, "podman")
                falso2.write_text(f"""#!/bin/sh
case "$*" in
  "inspect {nome_h}") echo '{json.dumps([inspecao])}';;
  "healthcheck run {nome_h}") echo healthy; exit 0;;
  "images --format json") echo '{json.dumps(imagens_j)}';;
  "ps -a --format json") echo '{json.dumps(ctrs_j)}';;
  "image history --format json {'1' * 12 + 'aa'}") echo '[{{"created":"t","CreatedBy":"/bin/sh -c #(nop) CMD x","size":3}}]';;
  "rmi --force {'1' * 12 + 'aa'}") echo removed;;
  "volume ls --format json") echo '{json.dumps(vols_j)}';;
  "volume ls --filter dangling=true --format json") echo '[{{"Name":"vf"}}]';;
  "logs --tail 200 --timestamps stray") echo "line from stray";;
  "logs -f --tail 200 --timestamps stray") echo "2026-01-01T00:00:00Z streamed from stray";;
  "start stray"|"rm stray"|"stop busy") echo ok;;
  *) echo "unexpected: $*" >&2; exit 1;;
esac
""")
                falso2.chmod(0o755)
                os.environ["QH_PODMAN"], resources.PODMAN, ctrinfo.PODMAN = str(falso2), str(falso2), str(falso2)
                try:
                    h = json.loads(pedir("/api/health?unit=homebox", headers=ok)[2])
                    assert h["status"] == "unhealthy" and h["streak"] == 3 and [x["exit"] for x in h["runs"]] == [1, 0] and h["runs"][0]["output"] == "boom", h
                    assert h["config"]["test"] == "true" and h["config"]["interval"] == 30.0 and h["config"]["on_failure"] is None
                    assert pedir("/api/health?unit=nope", headers=ok)[0] == 400
                    st, _, c = pedir("/api/health/run", json.dumps({"unit": "homebox"}).encode(), api)
                    assert st == 200 and json.loads(c)["rc"] == 0 and json.loads(c)["output"] == "healthy" and json.loads(c)["health"]["status"] == "unhealthy", c
                    assert pedir("/api/health/run", json.dumps({"unit": "homebox"}).encode(), ok)[0] == 403
                    rt = json.loads(pedir("/api/runtime?unit=homebox", headers=ok)[2])
                    assert all(e["value"] != "hunter2" for e in rt["env"]) and rt["revealed"] is False and rt["command"] == "/app serve", rt["env"]
                    assert any(e["key"] == alvo_secret and e["secret"] for e in rt["env"]) or alvo_secret == "ADMIN_TOKEN", "a Secret= variable is flagged"
                    rt2 = json.loads(pedir("/api/runtime?unit=homebox&reveal=1", headers=ok)[2])
                    assert {e["key"]: e["value"] for e in rt2["env"]}[alvo_secret] == "hunter2" and rt2["revealed"] is True
                    im = json.loads(pedir("/api/images", headers=ok)[2])["images"]
                    por = {i["id"]: i for i in im}
                    assert [i["id"] for i in im] == ["1" * 12 + "aa", "2" * 12 + "bb"] and por["1" * 12 + "aa"]["removable"] and por["1" * 12 + "aa"]["labels"] == {"version": "1.0"}
                    assert not por["2" * 12 + "bb"]["removable"] and por["2" * 12 + "bb"]["used_by"][0]["unit"] == "homebox" and por["2" * 12 + "bb"]["used_by"][0]["app"] == "homebox"
                    assert json.loads(pedir(f"/api/images/history?id={'1' * 12 + 'aa'}", headers=ok)[2])["layers"][0]["by"] == "CMD x"
                    assert pedir("/api/images/history?id=zz", headers=ok)[0] == 400
                    # every container of the host, the repository's and the others; the others are acted on only when asked
                    cs = json.loads(pedir("/api/containers", headers=ok)[2])["containers"]
                    por_c = {c["name"]: c for c in cs}
                    assert por_c["stray"]["origin"] == "external" and por_c["stray"]["created"] == "2023-11-14T22:13:20Z", por_c
                    assert por_c[nome_h]["origin"] == "qh" and por_c[nome_h]["unit"] == "homebox", por_c[nome_h]
                    assert [c["name"] for c in cs][:2] == ["busy", "stray"], "foreign first, running before stopped"
                    vs = json.loads(pedir("/api/volumes", headers=ok)[2])["volumes"]
                    assert [(v["name"], v["in_use"]) for v in vs] == [("vu", True), ("vf", False)], vs
                    assert json.loads(pedir("/api/containers/logs?name=stray", headers=ok)[2])["output"].strip() == "line from stray"
                    assert pedir("/api/containers/logs?name=nope", headers=ok)[0] == 404
                    st, _, c = pedir("/api/logs/stream?unit=ctr:stray", headers=ok)
                    assert st == 200 and b"streamed from stray" in c, c
                    assert pedir("/api/logs/stream?unit=ctr:nope", headers=ok)[0] == 400 and pedir("/api/logs/stream?unit=ctr:", headers=ok)[0] == 400, "only a container Podman knows"
                    acao = lambda **d: pedir("/api/containers/action", json.dumps(d).encode(), api)
                    assert acao(name=nome_h, action="stop")[0] == 400, "a repository container is the app's business"
                    assert acao(name="nope", action="start")[0] == 404 and acao(name="stray", action="bogus")[0] == 400
                    assert acao(name="busy", action="remove", confirm="busy")[0] == 400, "a running one is never removed"
                    assert acao(name="stray", action="remove")[0] == 400 and acao(name="stray", action="remove", confirm="other")[0] == 400, "the name is typed"
                    assert pedir("/api/containers/action", json.dumps({"name": "stray", "action": "start"}).encode(), ok)[0] == 403, "a POST needs the CSRF header"
                    for pedido in (dict(name="stray", action="start"), dict(name="busy", action="stop"), dict(name="stray", action="remove", confirm="stray")):
                        st, _, c = acao(**pedido)
                        assert st == 202 and esperar(c)["rc"] == 0, (pedido, c)
                    for ruim in ("zz", "2" * 12 + "bb", "3" * 12 + "cc"):
                        assert pedir("/api/images/rm", json.dumps({"id": ruim}).encode(), api)[0] in (400, 404), ruim
                    st, _, c = pedir("/api/images/rm", json.dumps({"id": "1" * 12 + "aa"}).encode(), api)
                    assert st == 202 and esperar(c)["rc"] == 0, c
                finally:
                    os.environ.pop("QH_PODMAN", None)
                    resources.PODMAN, ctrinfo.PODMAN = "podman", "podman"
            assert json.loads(pedir("/api/containers", headers=ok)[2])["containers"] == [] and json.loads(pedir("/api/volumes", headers=ok)[2])["volumes"] == [], "a sandbox lists nothing"
            assert json.loads(pedir("/api/images", headers=ok)[2])["images"] == [] and pedir("/api/health/run", json.dumps({"unit": "homebox"}).encode(), api)[0] == 409, "a sandbox touches no real podman"
            for verbo_f in ("force-stop", "force-restart"):
                st, _, c = pedir("/api/unit", json.dumps({"unit": "homebox", "verb": verbo_f}).encode(), api)
                assert st == 202, (verbo_f, c)
                assert esperar(c)["rc"] == 0 and any(e["action"] == verbo_f for e in json.loads(pedir("/api/history?app=homebox", headers=ok)[2])["entries"]), verbo_f

            # console: a WebSocket to `podman exec -it`; refused unless it is this server's own page asking
            global PODMAN
            import socket as _s
            alvo = urlparse(base)
            origem_certa = f"{alvo.scheme}://{alvo.netloc}"

            def ws_abrir(unit, origin, extra=None):
                c = _s.create_connection((alvo.hostname, alvo.port), timeout=10)
                cab = [f"GET /api/shell?unit={unit} HTTP/1.1", f"Host: {alvo.netloc}", "Upgrade: websocket", "Connection: Upgrade",
                       "Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==", "Sec-WebSocket-Version: 13",
                       f"Cookie: {ok['Cookie']}"] + ([f"Origin: {origin}"] if origin else []) + (extra or [])
                c.sendall(("\r\n".join(cab) + "\r\n\r\n").encode())
                resp = b""
                while b"\r\n\r\n" not in resp:
                    resp += c.recv(4096)
                return c, resp
            assert pedir("/api/shell?unit=homebox")[0] == 401, "the console needs the login"
            for origin in (None, "http://evil.example", origem_certa + ".evil.example"):
                c, resp = ws_abrir("homebox", origin)
                assert resp.startswith(b"HTTP/1.0 403") or resp.startswith(b"HTTP/1.1 403"), (origin, resp[:40])
                c.close()
            st, _, _ = pedir("/api/shell?unit=homebox", headers={**ok, "Origin": origem_certa})
            assert st == 400, "a plain GET is not a WebSocket"
            assert ws_abrir("nope", origem_certa)[1][9:12] == b"400"
            c, resp = ws_abrir("homebox", origem_certa)
            assert resp[9:12] == b"400", "a sandbox has no containers"
            c.close()
            with tempfile.TemporaryDirectory() as fk:
                falso = Path(fk, "podman")
                falso.write_text("#!/bin/sh\nexec cat\n")
                falso.chmod(0o755)
                os.environ["QH_PODMAN"] = str(falso)
                antes_podman, PODMAN = PODMAN, str(falso)
                try:
                    c, resp = ws_abrir("homebox", origem_certa)
                    assert resp[9:12] == b"101" and b"s3pPLMBiTxaQ9kYGzzhZRbK+xOo=" in resp, resp[:200]
                    c.sendall(wsterm._mascarado(wsterm.OP_TEXT, json.dumps({"t": "in", "d": "console-ok\r"}).encode()))
                    c.settimeout(5)
                    recebido = resp.split(b"\r\n\r\n", 1)[1]
                    fim = time.time() + 5
                    while b"console-ok" not in recebido and time.time() < fim:
                        recebido += c.recv(4096)
                    assert b"console-ok" in recebido, recebido
                    c.sendall(wsterm._mascarado(wsterm.OP_CLOSE, b"\x03\xe8"))
                    time.sleep(0.5)
                    c.close()
                    hist = json.loads(pedir("/api/history?app=homebox&limit=5", headers=ok)[2])["entries"]
                    assert any(e["action"] == "shell" for e in hist), "a console leaves a line in the history"
                    c, resp = ws_abrir("host", origem_certa)            # the server's own shell, no container
                    assert resp[9:12] == b"101", resp[:80]
                    c.sendall(wsterm._mascarado(wsterm.OP_TEXT, json.dumps({"t": "in", "d": "echo $((6*7))\r"}).encode()))
                    c.settimeout(5)
                    recebido = resp.split(b"\r\n\r\n", 1)[1]
                    fim = time.time() + 5
                    while b"42" not in recebido.split(b"6*7))", 1)[-1] and time.time() < fim:
                        recebido += c.recv(4096)
                    assert b"42" in recebido.split(b"6*7))", 1)[-1], recebido
                    c.sendall(wsterm._mascarado(wsterm.OP_CLOSE, b"\x03\xe8"))
                    time.sleep(0.5)
                    c.close()
                    hist = json.loads(pedir("/api/history?app=host&limit=5", headers=ok)[2])["entries"]
                    assert any(e["action"] == "shell" for e in hist), "the host console is in the history too"
                finally:
                    os.environ.pop("QH_PODMAN", None)
                    PODMAN = antes_podman
            assert SHELLS._value == 4, "every console gives its slot back"

            # live logs: Server-Sent Events from `journalctl -f`; a sandbox has no journal, a stand-in has lines
            assert pedir("/api/logs/stream?unit=homebox")[0] == 401, "the stream needs the login too"
            assert pedir("/api/logs/stream?unit=nope", headers=ok)[0] == 400
            assert pedir("/api/logs/stream?unit=qh-store;x", headers=ok)[0] == 400, "only the known sources and real units"
            assert pedir("/api/logs/stream?unit=qh-store", headers=ok)[0] == 200, "the panel's own journal is a source"
            assert log_args("system") == [] and log_args("qh-store") == ["-u", "qh-store.service"] and log_args("nope") is None
            # the answer cache: kept while valid, dropped by a change, never kept when it was computed across a change
            conta = []
            vez = lambda: (conta.append(1), len(conta))[1]
            assert cached("t", 5, vez) == 1 and cached("t", 5, vez) == 1 and len(conta) == 1, "kept while valid"
            invalidate_caches()
            assert cached("t", 5, vez) == 2, "a change drops it"
            assert cached("t", 0, vez) == 3 and cached("t", 0, vez) == 4, "a validity of zero never keeps"
            assert cached("u", 5, lambda: (invalidate_caches(), "old")[1]) == "old" and cached("u", 5, lambda: "new") == "new", "computed across a change: not kept"
            assert sse_frame("a\r\nb") == b"data: a b\n\n"
            assert parse_net_dev("Inter-|   Receive\n face |bytes    packets\n    lo: 100 1 0 0 0 0 0 0 100 1 0 0 0 0 0 0\n"
                                 "  eth0: 5000 9 0 0 0 0 0 0 700 8 0 0 0 0 0 0\n tap0: 20 1 0 0 0 0 0 0 30 1 0 0 0 0 0 0\n") == (5020, 730), "the loopback is left out"
            assert net_bytes(2 ** 31 - 1) == (0, 0), "no such process reads as zero"
            assert json.loads(pedir("/api/logs/stream?unit=homebox", headers=ok)[2]) == {"output": ""}, "a sandbox answers plainly"
            with tempfile.TemporaryDirectory() as fk:
                falso = Path(fk, "journalctl")
                falso.write_text("#!/bin/sh\necho 'nov 15 first line'\necho 'nov 15 second: erro'\nsleep 0.3\n")
                falso.chmod(0o755)
                os.environ["QH_JOURNALCTL"] = str(falso)
                global JOURNALCTL
                antes, JOURNALCTL = JOURNALCTL, str(falso)
                try:
                    st, h, corpo = pedir("/api/logs/stream?unit=homebox", headers=ok)
                    assert st == 200 and h["Content-Type"] == "text/event-stream" and h["Cache-Control"] == "no-cache", (st, h)
                    assert corpo == b"data: nov 15 first line\n\ndata: nov 15 second: erro\n\n", corpo
                finally:
                    os.environ.pop("QH_JOURNALCTL", None)
                    JOURNALCTL = antes
            # the log view asks for meta: each line goes out as JSON with the priority the journal kept (stderr is 3)
            with tempfile.TemporaryDirectory() as fk:
                falso = Path(fk, "journalctl")
                falso.write_text(
                    "#!/bin/sh\n"
                    'case "$*" in\n'
                    "  *'-o json'*)\n"
                    '    echo \'{"__REALTIME_TIMESTAMP":"1700000000000000","_HOSTNAME":"h","SYSLOG_IDENTIFIER":"u","_PID":"7","MESSAGE":"boom","PRIORITY":"3"}\'\n'
                    '    echo \'{"__REALTIME_TIMESTAMP":"1700000001000000","SYSLOG_IDENTIFIER":"u","MESSAGE":[104,105],"PRIORITY":"6"}\';;\n'
                    "  *) echo plain;;\n"
                    "esac\nsleep 0.3\n")
                falso.chmod(0o755)
                os.environ["QH_JOURNALCTL"] = str(falso)
                antes, JOURNALCTL = JOURNALCTL, str(falso)
                try:
                    st, h, corpo = pedir("/api/logs/stream?unit=homebox&meta=1", headers=ok)
                    quadros = [json.loads(x[6:]) for x in corpo.decode().split("\n\n") if x.startswith("data: ")]
                    assert st == 200 and [x["p"] for x in quadros] == [3, 6] and "h u[7]: boom" in quadros[0]["l"] and quadros[1]["l"].endswith("u: hi"), quadros
                    st, h, corpo = pedir("/api/logs/stream?unit=homebox", headers=ok)
                    assert corpo == b"data: plain\n\n", "without meta the lines stay plain"
                finally:
                    os.environ.pop("QH_JOURNALCTL", None)
                    JOURNALCTL = antes
            assert STREAMS._value == 8, "every stream gives its slot back"

            # host summary: parsed from /proc and /sys, each field None when the host does not say
            with tempfile.TemporaryDirectory() as fk:
                Path(fk, "proc").mkdir()
                Path(fk, "proc/loadavg").write_text("2.00 1.00 0.5 1/100 99\n")
                Path(fk, "proc/meminfo").write_text("MemTotal: 1000 kB\nMemAvailable: 250 kB\n")
                Path(fk, "proc/uptime").write_text("7200.5 100.0\n")
                Path(fk, "sys/class/thermal/thermal_zone0").mkdir(parents=True)
                Path(fk, "sys/class/thermal/thermal_zone0/temp").write_text("48500\n")
                Path(fk, "proc/stat").write_text("cpu  100 0 100 700 100 0 0 0 0 0\n")
                Path(fk, "proc/pressure").mkdir()
                Path(fk, "proc/pressure/cpu").write_text("some avg10=1.50 avg60=0.80 avg300=0.40 total=123\n")
                Path(fk, "proc/pressure/memory").write_text("some avg10=0.00 avg60=0.10 avg300=0.20 total=1\nfull avg10=0.00 avg60=0.00 avg300=0.05 total=2\n")
                Path(fk, "proc/pressure/io").write_text("some avg10=12.25 avg60=3.00 avg300=1.00 total=9\nfull avg10=8.00 avg60=2.00 avg300=0.50 total=8\n")
                Path(fk, "proc/meminfo").write_text("MemTotal: 1000 kB\nMemAvailable: 250 kB\nSwapTotal: 2048 kB\nSwapFree: 512 kB\n")
                Path(fk, "proc/mounts").write_text("/dev/sda1 / ext4 rw 0 0\n/dev/sda1 /home ext4 rw 0 0\ntmpfs /run tmpfs rw 0 0\n")
                Path(fk, "proc/cpuinfo").write_text("processor : 0\nmodel name\t: Test CPU @ 3.00GHz\n")
                Path(fk, "proc/sys/kernel").mkdir(parents=True)
                Path(fk, "proc/sys/kernel/hostname").write_text("caixa\n")
                Path(fk, "proc/sys/kernel/osrelease").write_text("7.0.0-test\n")
                Path(fk, "sys/class/dmi/id").mkdir(parents=True)
                Path(fk, "sys/class/dmi/id/board_vendor").write_text("Acme\n")
                Path(fk, "sys/class/dmi/id/board_name").write_text("Board 1\n")
                Path(fk, "sys/class/hwmon/hwmon0").mkdir(parents=True)
                Path(fk, "sys/class/hwmon/hwmon0/fan1_input").write_text("1200\n")
                Path(fk, "proc/diskstats").write_text("   8       0 sda 100 0 2000 0 50 0 4000 0 0 0 0 0 0 0 0 0 0\n   8       1 sda1 90 0 1800 0 40 0 3000 0 0 0 0 0 0 0 0 0 0\n   7 0 loop0 1 0 8 0 0 0 0 0 0 0 0 0 0 0 0 0 0\n")
                Path(fk, "sys/class/net/eth0").mkdir(parents=True)
                Path(fk, "sys/class/net/eth0/operstate").write_text("up\n")
                Path(fk, "sys/class/net/eth0/speed").write_text("1000\n")
                Path(fk, "sys/class/net/wlan0/wireless").mkdir(parents=True)
                Path(fk, "sys/class/net/wlan0/operstate").write_text("down\n")
                Path(fk, "sys/class/net/veth9").mkdir(parents=True)
                Path(fk, "proc/net").mkdir()
                Path(fk, "proc/net/dev").write_text("Inter-|   Receive\n face |bytes\n  lo: 5 0 0 0 0 0 0 0 5 0 0 0 0 0 0 0\n"
                                                    " eth0: 1000 1 0 0 0 0 0 0 400 1 0 0 0 0 0 0\n veth1: 9999 1 0 0 0 0 0 0 9999 1 0 0 0 0 0 0\n")
                estado, relogio = {}, [100.0]
                r = host_summary(f"{fk}/proc", f"{fk}/sys", fk, estado, lambda: relogio[0])
                assert (r["load"], r["uptime"], r["temp"], r["mem"]["used"]) == (2.0, 7200, 48.5, 750 * 1024), r
                assert r["cpu"]["pct"] is None and r["net"]["rx_rate"] is None and r["net"]["rx"] == 1000 and r["net"]["tx"] == 400, "first reading: totals, no rates; bridges and lo are left out"
                assert r["disk"]["total"] > 0 and r["disk"]["used"] >= 0
                assert r["pressure"]["cpu"]["some"]["avg10"] == 1.5 and "full" not in r["pressure"]["cpu"] and r["pressure"]["io"]["full"]["avg60"] == 2.0, r["pressure"]
                assert r["swap"] == {"total": 2048 * 1024, "used": 1536 * 1024}, r["swap"]
                assert r["loads"] == [2.0, 1.0, 0.5] and r["host"]["name"] == "caixa" and r["host"]["kernel"] == "7.0.0-test" and r["host"]["cpu_model"] == "Test CPU @ 3.00GHz" and r["host"]["board"] == "Acme · Board 1", (r["loads"], r["host"])
                assert [(f["device"], f["mount"], f["type"], f["mounts"]) for f in r["filesystems"]] == [("/dev/sda1", "/", "ext4", 2)], r["filesystems"]
                for n, extra in (("sda", {"queue/rotational": "0", "device/model": "TEST  DISK", "removable": "0"}), ("sdb", {"removable": "1", "queue/rotational": "1"}), ("loop0", {})):
                    Path(fk, "sys/block", n).mkdir(parents=True, exist_ok=True)
                    Path(fk, "sys/block", n, "size").write_text("2048\n")
                    for k, v in extra.items():
                        Path(fk, "sys/block", n, k).parent.mkdir(parents=True, exist_ok=True)
                        Path(fk, "sys/block", n, k).write_text(v + "\n")
                Path(fk, "sys/block/sda/sda1").mkdir()
                Path(fk, "sys/block/sda/sda1/partition").write_text("1\n")
                Path(fk, "sys/block/sda/sda1/size").write_text("1024\n")
                dk = disks_summary(f"{fk}/proc", f"{fk}/sys")
                assert [d["name"] for d in dk["disks"]] == ["sda", "sdb"], "loop devices are left out"
                assert dk["disks"][0]["model"] == "TEST DISK" and dk["disks"][0]["type"] == "ssd" and dk["disks"][0]["size"] == 1048576, dk["disks"][0]
                assert dk["disks"][0]["partitions"][0]["name"] == "sda1" and dk["disks"][0]["partitions"][0]["mounted"]["mount"] == "/", dk
                assert dk["disks"][1]["removable"] and dk["disks"][1]["type"] == "hdd" and dk["disks"][1]["partitions"] == [], dk["disks"][1]
                assert dk["network"] == [], dk
                assert r["fans"] == [1200] and r["mem"]["cached"] == 0, (r["fans"], r["mem"])
                assert r["io"]["read_rate"] is None, "first reading: no rate yet"
                assert [(l["name"], l["state"], l["speed"], l["wireless"]) for l in r["links"]] == [("eth0", "up", 1000, False), ("wlan0", "down", None, True)], r["links"]
                assert host_summary(f"{fk}/proc", f"{fk}/sys", fk, estado, lambda: relogio[0] + 0.5) is r, "a second reading under a second later reuses the answer"
                Path(fk, "proc/stat").write_text("cpu  200 0 200 800 200 0 0 0 0 0\n")        # +200 busy, +200 idle: 50%
                Path(fk, "proc/net/dev").write_text("Inter-|   Receive\n face |bytes\n eth0: 3000 1 0 0 0 0 0 0 900 1 0 0 0 0 0 0\n")
                relogio[0] = 102.0
                r = host_summary(f"{fk}/proc", f"{fk}/sys", fk, estado, lambda: relogio[0])
                assert r["cpu"]["pct"] == 50.0, r["cpu"]
                assert (r["net"]["rx_rate"], r["net"]["tx_rate"]) == (1000, 250), r["net"]
                assert (r["io"]["read_rate"], r["io"]["write_rate"]) == (0, 0) and r["io"]["busy"] == 0.0, "no change in the counters, no I/O"
                Path(fk, "proc/diskstats").write_text("   8       0 sda 100 0 2000 0 50 0 4000 0 0 500 0 0 0 0 0 0 0\n")      # 500 ms busy in the 2 s since the last reading
                relogio[0] = 104.0
                r = host_summary(f"{fk}/proc", f"{fk}/sys", fk, estado, lambda: relogio[0])
                assert r["io"]["busy"] == 25.0, r["io"]
                assert host_summary(f"{fk}/none", f"{fk}/none", fk, {})["mem"] is None, "a host that says nothing gives None, not a crash"
            assert "uptime" in json.loads(pedir("/api/host", headers=ok)[2]), "/api/host answers"
            assert set(json.loads(pedir("/api/disks", headers=ok)[2])) == {"disks", "network"}, "/api/disks answers"

            # the Podman stack, in numbers
            assert stack_counts([{"Type": "Images", "Total": 70, "Active": 33}, {"Type": "Local Volumes", "Total": 16}],
                                [{"State": "running"}, {"State": "running"}, {"State": "exited"}]) == {
                "containers": 3, "running": 2, "stopped": 1, "images": 70, "images_in_use": 33, "volumes": 16}
            assert json.loads(pedir("/api/stack", headers=ok)[2]) == {"stack": None}, "a sandbox has no Podman to ask"
            assert pedir("/api/tailnet-health", headers={})[0] in (401, 403), "the tailnet's state needs the account"
            assert json.loads(pedir("/api/tailnet-health", headers=ok)[2])["health"]["available"] is False, "a sandbox reads no tailnet"
            # ports: what listens (from /proc/net), and a conflict with the port a service would publish, with the next free one
            with tempfile.TemporaryDirectory() as fk2:
                Path(fk2, "net").mkdir()
                Path(fk2, "net/tcp").write_text("  sl  local_address rem_address   st\n   0: 00000000:1E31 00000000:0000 0A 0:0 00:0 0 1\n   1: 0100007F:0050 0100007F:9999 01 0:0 00:0 0 1\n")
                Path(fk2, "net/udp").write_text("  sl  local_address rem_address   st\n   0: 00000000:0035 00000000:0000 07 0:0 00:0 0 1\n")
                assert listening_ports(fk2) == {7729, 53}, listening_ports(fk2)       # 0x1E31 listening; the established :80 is not
                (Path(PREFIX) / ".config/quadlet-homelab").mkdir(parents=True, exist_ok=True)
                (Path(PREFIX) / ".config/quadlet-homelab/access").write_text("both\n")
                livre = ports_check("memos", fk2)
                assert livre["conflicts"] == [] and livre["ports"] and not I.Service("memos", PREFIX).installed(), livre
                porta = livre["ports"][0]["host"]
                Path(fk2, "net/tcp").write_text("  sl  local_address rem_address   st\n   0: 00000000:%04X 00000000:0000 0A 0:0 00:0 0 1\n" % porta)
                c = ports_check("memos", fk2)["conflicts"]
                assert len(c) == 1 and c[0]["host"] == porta and c[0]["suggest"] == porta + 1 and c[0]["taken_by"] is None, c
                assert json.loads(pedir("/api/ports?app=memos", headers=ok)[2])["ports"], "/api/ports answers"
                assert pedir("/api/ports?app=nope", headers=ok)[0] == 400
                (Path(PREFIX) / ".config/quadlet-homelab/access").unlink()

            # trial: a duration that does not parse, or a trial on anything but an install, never starts a job
            for corpo in ({"app": "memos", "action": "install", "trial": "soon"},
                          {"app": "memos", "action": "install", "trial": "5m"},
                          {"app": "memos", "action": "update", "trial": "2h"}):
                assert pedir("/api/run", json.dumps(corpo).encode(), api)[0] == 400, corpo

            # history: every job is on disk, newest first, with who asked and how it ended
            lista = [e for e in json.loads(pedir("/api/history?app=homebox", headers=ok)[2])["entries"]
                     if e["action"] not in ("shell", "custom-unit", "custom-dropin", "force-stop", "force-restart")]     # a console and a rewritten .container are recorded too
            acoes = [e["action"] for e in lista]
            assert acoes[:2] == ["revert", "customize"], "the customization and its revert are in the history"
            assert "env" in acoes and "install" in acoes and "backup" in acoes, acoes
            assert all("output" not in e and e["from"] == "127.0.0.1" for e in lista)
            assert all(e["app"] == "homebox" for e in lista) and lista[0]["start"] <= lista[0]["end"]
            todos = json.loads(pedir("/api/history?limit=3", headers=ok)[2])["entries"]
            assert len(todos) == 3, "limit narrows it"
            det = json.loads(pedir(f"/api/history/{lista[-1]['id']}", headers=ok)[2])
            assert det["action"] == "install" and det["rc"] == 0 and "homebox" in det["output"]
            st, _, corpo = pedir("/api/unit", json.dumps({"unit": "homebox", "verb": "restart"}).encode(), api)
            assert st == 202, (st, corpo)
            assert esperar(corpo)["rc"] == 0
            ultima = json.loads(pedir("/api/history?app=homebox&limit=1", headers=ok)[2])["entries"][0]
            assert (ultima["action"], ultima["unit"]) == ("restart", "homebox"), ultima
            st, _, _ = pedir("/api/history/nao-existe", headers=ok)
            assert st == 404, st
            assert oct(history_file().stat().st_mode)[-3:] == "600", "the history is private"
            st, _, _ = pedir("/api/history", metodo="GET")
            assert st == 401, "and behind the login"

            # release notes: a unit that is not installed answers without the network
            assert json.loads(pedir("/api/news", headers=ok)[2])["items"] == [], "a sandbox reads no feeds"
            assert all(bool(NEWS_PRE.search(x)) == r for x, r in (("5.2.0RC3", True), ("v1.2.0-rc1", True), ("2026.11-beta.2", True), ("v3.4.2", False), ("release-1.0", False), ("stable", False)))
            assert html_to_md("<h2>A</h2><ul><li><b>x</b> <code>y</code></li></ul><p>z</p>") == "## A\n\n- **x** `y`\n\nz", "a release's HTML becomes the Markdown the panel draws"
            assert pedir("/api/whatsnew?app=nao-existe", headers=ok)[0] == 400, "the latest release is asked of an app of the catalog"
            st, _, corpo = pedir("/api/notes?unit=memos", headers=ok)
            assert st == 200 and json.loads(corpo)["releases"] == [], corpo
        finally:
            srv.shutdown()
    # links: the repository only from a source that can be trusted, never a guess
    assert repo_url("docker.io/vaultwarden/server:1.37.5-alpine", "dani-garcia/vaultwarden") == \
        "https://github.com/dani-garcia/vaultwarden"
    assert repo_url("docker.io/vaultwarden/server:1", None) is None, "a Docker Hub name is not a repository"
    assert repo_url("ghcr.io/hargata/lubelogger:v1.7.4", None) == "https://github.com/hargata/lubelogger"
    assert repo_url("lscr.io/linuxserver/jellyfin:10", None) == "https://github.com/linuxserver/docker-jellyfin"
    assert repo_url("registry.gitlab.com/fmd-foss/fmd-server:0.17", None) == "https://gitlab.com/fmd-foss/fmd-server"
    assert repo_url("docker.io/x/y:1", "-") is None, "no override and no mirror: no link"
    assert repo_url("registry.gitlab.com/fmd-foss/fmd-server:0.17", "registry:^[0-9]+$") == \
        "https://gitlab.com/fmd-foss/fmd-server", "`registry` says how to compare, not where it lives"
    assert repo_url("ghcr.io/a/b:1", "-") == "https://github.com/a/b"
    assert repo_url("ghcr.io/a/b:1", "compose:karakeep-app/karakeep:docker/docker-compose.yml") == \
        "https://github.com/karakeep-app/karakeep"
    assert repo_url("docker.io/x/y:1", "compose:https://example.org/c.yml") is None
    assert repo_url("docker.io/x/y:1", "not a repo") is None, "an override must look like owner/repo"
    assert image_page("docker.io/vaultwarden/server:1.37.5@sha256:" + "a" * 64) == \
        "https://hub.docker.com/r/vaultwarden/server"
    assert image_page("docker.io/library/nginx:1.29") == "https://hub.docker.com/_/nginx"
    assert image_page("ghcr.io/hargata/lubelogger:v1") == "https://github.com/hargata/lubelogger/pkgs/container/lubelogger"
    assert image_page("registry.fedoraproject.org/fedora-toolbox:44") is None
    assert remote_https("git@github.com:me/quadlet-homelab.git\n") == "https://github.com/me/quadlet-homelab"
    assert remote_https("https://github.com/me/quadlet-homelab") == "https://github.com/me/quadlet-homelab"
    assert remote_https("git@example.org:me/x.git") is None

    # links: the documentation is the one the README names, the issues come from the repository
    assert repo_from_field("owner/repo") == "https://github.com/owner/repo"
    assert repo_from_field("https://codeberg.org/o/r/") == "https://codeberg.org/o/r"
    assert repo_from_field("javascript:alert(1)") is None and repo_from_field("a b/c") is None and repo_from_field("") is None
    assert issues_url("https://github.com/o/r") == "https://github.com/o/r/issues"
    assert issues_url("https://gitlab.com/o/r") == "https://gitlab.com/o/r/-/issues"
    assert issues_url("https://codeberg.org/o/r") == "https://codeberg.org/o/r/issues"
    assert issues_url("https://example.org/o/r") is None, "a host whose issue tracker's address is not known gets no guess"
    assert same_page("https://github.com/o/r#readme", "https://github.com/o/r/") and not same_page("https://o.org/", "https://github.com/o/r")
    with tempfile.TemporaryDirectory() as dd:
        antes, I.APPS = I.APPS, Path(dd)
        try:
            (I.APPS / "demo").mkdir()
            manifest.path_of(I.APPS / "demo").write_text(manifest.dump({"docs": "https://docs.example.org/demo"}))
            assert docs_url("demo") == "https://docs.example.org/demo", "read from [store] docs"
            manifest.path_of(I.APPS / "demo").write_text(manifest.dump({"category": "Miscellaneous"}))
            assert docs_url("demo") is None and docs_url("nao-existe") is None
        finally:
            I.APPS = antes

    # what the history keeps of an output: no credential, only the tail, a bounded file
    assert redact("  user:     joe\n  password: s3cret\n  usuário:  ana\n  senha:    x\nok: y") == \
        "  user:     ***\n  password: ***\n  usuário:  ***\n  senha:    ***\nok: y"
    assert redact("a password: in prose") == "a password: in prose", "only a line that starts with the label"
    with tempfile.TemporaryDirectory() as tmp2:
        PREFIX = tmp2
        for i in range(130):
            falso = Job(f"app{i}", "install", "127.0.0.1")
            falso.out, falso.rc = [f"{i}:" + "x" * 30000], 0
            history_add(falso)
        assert history_file().stat().st_size <= HISTORY_CAP, "the file is compacted past its cap"
        linhas = history_file().read_text().splitlines()
        assert all(json.loads(x) for x in linhas) and json.loads(linhas[-1])["app"] == "app129"
        assert len(linhas) < 130 and json.loads(linhas[-1])["output"].startswith("…\n"), "newest kept, tail cut"
        assert oct(history_file().stat().st_mode)[-3:] == "600"
        PREFIX = tmp

    # CPU and memory are read from /proc and cgroupfs: the parsing is pure, the reading is real
    assert parse_cgroup("0::/user.slice/a.scope\n") == "/user.slice/a.scope"
    assert parse_cgroup("12:memory:/x\n11:cpu:/x\n") is None, "cgroup v1 has no unified path"
    assert vm_rss(os.getpid()) > 0 and vm_rss(2 ** 22 + 1) == 0

    # which platforms an image runs on, against the host's
    amd, dois = {"linux/amd64", "linux/unknown"}, {"linux/amd64", "linux/arm64"}
    r = arch_report([("a", "i/a"), ("b", "i/b"), ("c", "i/c")], "arm64",
                    {"i/a": amd, "i/b": dois, "i/c": None}.get)
    assert [x["ok"] for x in r] == [False, True, None], "an unknown answer is not a warning"
    assert r[0]["platforms"] == ["amd64", "unknown"] and r[2]["platforms"] is None
    assert ARCH_NOMES["x86_64"] == "amd64" and ARCH_NOMES["aarch64"] == "arm64"
    # how an app looks: validated, merged into the catalog, the icon kept by its bytes
    assert look_clean({"title": "  Meu app ", "icon_bg": "#ABCDEF", "webui": {"tailnet": {"scheme": "https", "host": "x.y", "port": "8080", "path": "/a"}, "local": {"port": "1234"}}}) == (
        {"title": "Meu app", "icon_bg": "#abcdef", "webui": {"tailnet": {"scheme": "https", "host": "x.y", "port": 8080, "path": "/a"}, "local": {"port": 1234}}}, [])
    assert look_clean({"icon_theme": "dark"}) == ({"icon_theme": "dark"}, []) and look_clean({"icon_theme": "neon"})[1], "the logo version is light or dark"
    assert look_clean({"icon_theme": ""}) == ({}, []), "empty follows the panel's theme"
    assert look_clean({"icon_bg": "#112233", "icon_bg2": "#AABBCC"}) == ({"icon_bg": "#112233", "icon_bg2": "#aabbcc"}, [])
    assert look_clean({"icon_bg2": "#aabbcc"})[1] and look_clean({"icon_bg": "#112233", "icon_bg2": "azul"})[1], "a gradient needs both colours, both valid"
    for ruim in ({"title": "x" * 61}, {"icon_bg": "red"}, {"webui": {"local": {"port": "99999"}}}, {"webui": {"tailnet": {"scheme": "ftp"}}}, {"webui": {"local": {"path": "a b"}}},
                 {"webui": {"tailnet": {"host": "a/b"}}}, {"webui": {"scheme": "https"}}):
        assert look_clean(ruim)[1], ruim
    assert icon_kind(b"\x89PNG\r\n\x1a\n....") == ".png" and icon_kind(b"<svg xmlns='x'></svg>") == ".svg"
    assert icon_kind(b"<svg onload=alert(1)></svg>") is None and icon_kind(b"<svg><script>x</script></svg>") is None and icon_kind(b"hello") is None
    tmpd = Path(tempfile.mkdtemp()); (tmpd / "i.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"0" * 20)
    pf0 = PREFIX; globals()["PREFIX"] = str(tmpd)
    try:
        assert read_local_icon("~/i.png")[0].startswith(b"\x89PNG") and read_local_icon("~/nao.png")[1] and read_local_icon("/etc/passwd")[1]
        (tmpd / "fora").mkdir(); (tmpd / "fora" / "x").symlink_to("/etc/passwd")
        assert read_local_icon("~/fora/x")[1], "a link out of the home folder is not followed"
    finally:
        globals()["PREFIX"] = pf0
    assert fetch_icon("http://example.com/a.png")[1] and fetch_icon("https://127.0.0.1/a.png")[1]
    # the networks offered: the app's own, the tailnet proxy's, and the person's own; never another stack's private one
    escolha = network_choices("[Container]\nNetwork=tsdproxy-net.network\n", "copyparty")
    assert "tsdproxy-net.network" in escolha and "authentik-net.network" not in escolha and "immich-net.network" not in escolha, escolha
    assert "authentik-net.network" in network_choices("", "authentik"), "a stack sees its own network"
    # the version list: release-shaped tags, newest first, and none in a sandbox
    assert tag_key("1.20.26") > tag_key("1.9.0") and tag_key("v2.0") > tag_key("v1.99.1")
    antes_u = U.registry_tags
    U.registry_tags = lambda *_a, **_k: ["latest", "1.9.0", "1.20.26", "1.21.0-rc1", "sha256-abc", "1.20.13", "main", "1.20.26-alpine"]
    pf = PREFIX
    globals()["PREFIX"] = None
    TAGS_CACHE.clear()
    try:
        assert tag_list("ghcr.io/o/r:1.0") == ["1.20.26-alpine", "1.20.26", "1.20.13", "1.9.0"] or tag_list("ghcr.io/o/r")[0].startswith("1.20.26"), tag_list("ghcr.io/o/r")
        assert "latest" not in tag_list("ghcr.io/o/r") and "1.21.0-rc1" not in tag_list("ghcr.io/o/r") and tag_list("BAD IMAGE") == []
    finally:
        U.registry_tags = antes_u
        globals()["PREFIX"] = pf
    # cancelling: SIGINT to the running command, then what the job asked to put back
    j = start_job("x", "install", ["sleep", "30"], None, desfazer=[sys.executable, "-c", "print('undone')"])
    assert j is not None
    for _ in range(50):
        if j.proc is not None:
            break
        time.sleep(0.05)
    assert cancel_job(j) and not cancel_job(j)
    for _ in range(100):
        if j.rc is not None:
            break
        time.sleep(0.1)
    assert j.rc not in (None, 0) and j.cancelled and "undone" in "".join(j.out), (j.rc, j.out)
    print("store selftest: ok")


def main():
    qhui.argparse_ptbr()
    ap = argparse.ArgumentParser(description=loc("the web store over qh (install, update, remove, logs)"))
    ap.add_argument("--listen", default=os.environ.get("QH_STORE_LISTEN") or "127.0.0.1:8484",
                    help=loc("address and port to listen on, comma-separated for several")
                    + " (QH_STORE_LISTEN)")
    ap.add_argument("--prefix", help=loc("use another home (to test without touching the real one)"))
    ap.add_argument("--selftest", action="store_true", help=loc("test the store against a sandbox"))
    ap.add_argument("--bench", action="store_true", help=loc("time the answers that ask Podman and weigh the page (read only)"))
    ap.add_argument("--set-user", metavar="NAME", help=loc("make an account, or reset its password (asks for it), and exit"))
    ap.add_argument("--reset-2fa", metavar="NAME", help=loc("remove the two-factor of an account (the phone was lost) and exit"))
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return 0
    if a.bench:
        bench()
        return 0
    global PREFIX
    PREFIX = a.prefix
    I.SANDBOX = bool(a.prefix)
    if a.reset_2fa:
        users = load_users()
        alvo = normalize_user(a.reset_2fa)
        if alvo not in users:
            print(loc("no such account"), file=sys.stderr)
            return 1
        users[alvo].pop("totp", None)
        users[alvo].pop("recovery", None)
        save_users(users)
        print(loc("account saved") + f": {alvo}")
        return 0
    if a.set_user:
        import getpass
        nome = normalize_user(a.set_user)
        senha = getpass.getpass(loc("password") + ": ")
        if senha != getpass.getpass(loc("again") + ": "):
            print(loc("the passwords differ"), file=sys.stderr)
            return 1
        problema = user_problem(nome, senha)
        if problema:
            print(problema, file=sys.stderr)
            return 1
        set_user(nome, senha)
        print(loc("account saved") + f": {nome}")
        return 0
    if not PREFIX:
        threading.Thread(target=alerts_loop, daemon=True).start()
    *outros, ultimo = serve(a.listen)
    for srv in outros:
        threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        ultimo.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
