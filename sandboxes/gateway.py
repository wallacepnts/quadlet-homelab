#!/usr/bin/env python3
"""The gateway of a sandbox: the only way out of its network, and the only holder of the real credential.

The sandbox lives on a Podman network with no route out. This container is on that network and on the host's, and does three things:

  1. The model API. The agent is pointed at this gateway (`ANTHROPIC_BASE_URL`) and carries a token of its own as its "key". A request
     with that token gets the real credential put in (an API key as `x-api-key`, or a subscription token as a bearer) and goes on to the
     API over TLS; anything else is refused. The real credential is in this container's environment only, never in the sandbox.
  2. A tunnel for the rest (`CONNECT host:443`) to the hosts of the egress list and no others. The gateway only ever sees a name and a
     port; it does not open the TLS inside (no interception, no CA to trust).
  3. `GET /healthz`, for the unit's health probe.

Everything else is answered 403. A request is read up to the end of its head, the head is rewritten, and the rest is piped as it is (so
a streamed answer arrives as it is produced); the upstream connection is `Connection: close`, one request each, which is also what keeps a
second request on the same socket from skipping the rewrite. Standard library only, one file, so that it can be read in full.

    python3 gateway.py              # serves on :8080 (the environment says how: see CONFIG)
    python3 gateway.py --selftest
"""

import asyncio
import hmac
import json
import os
import re
import ssl
import sys
import urllib.parse

CONFIG = {
    "GATEWAY_TOKEN": "the token the sandbox presents as its key (a secret of the sandbox's own)",
    "GATEWAY_CREDENTIAL": "the real credential: an API key (mode api-key) or a subscription token (mode oauth)",
    "GATEWAY_MODE": "api-key (x-api-key) | oauth (a bearer and Anthropic's beta header) | bearer (Authorization: Bearer) | goog-key (x-goog-api-key) | none (none: no model API through here, only the tunnel)",
    "GATEWAY_UPSTREAM": "host:port of the model API, api.anthropic.com:443",
    "GATEWAY_UPSTREAM_TLS": "1 (default) or 0 (tests)",
    "GATEWAY_EGRESS": "the file of allowed hosts, one per line (`host` or `*.suffix`), read at each request",
    "GATEWAY_CONNECT_PORTS": "ports a tunnel may go to, 443",
    "GATEWAY_DNS": "resolvers for the names it connects to (1.1.1.1,9.9.9.9); empty: the container's own",
    "GATEWAY_MCP": "the file of remote MCP servers ({name: {url, tools, secret}}), read at each request; empty: none",
    "GATEWAY_MCP_TOKEN": "what the sandbox presents on /mcp/ (a secret of its own)",
    "MCP_TOKEN_<NAME>": "the credential of one MCP server, put in as a bearer; the sandbox never sees it",
}
MAX_HEAD = 64 * 1024
MAX_MCP_BODY = 4 * 1024 * 1024
OAUTH_BETA = "oauth-2025-04-20"
HOP = {"host", "connection", "keep-alive", "proxy-connection", "proxy-authorization", "proxy-authenticate", "te", "trailer", "upgrade"}


def env(nome, padrao=""):
    return os.environ.get(nome, padrao)


def allowed_hosts(arquivo):
    try:
        linhas = open(arquivo, encoding="utf-8").read().splitlines()
    except OSError:
        return []
    return [l.strip().lower() for l in linhas if l.strip() and not l.strip().startswith("#")]


def host_allowed(host, lista):
    """`host` is in the list: exactly, or under a `*.suffix` entry (the suffix itself is not: write both when both are meant)."""
    host = host.lower().rstrip(".")
    for e in lista:
        if e == host:
            return True
        if e.startswith("*.") and host.endswith(e[1:]) and len(host) > len(e) - 1:
            return True
    return False


def parse_head(bruto):
    """(method, target, version, [(name, value)]) from the head of a request, or None when it is not one."""
    try:
        texto = bruto.decode("latin-1")
    except UnicodeDecodeError:
        return None
    linhas = texto.split("\r\n")
    m = re.fullmatch(r"([A-Z]+) (\S+) (HTTP/1\.[01])", linhas[0])
    if not m:
        return None
    cab = []
    for l in linhas[1:]:
        if not l:
            continue
        nome, sep, valor = l.partition(":")
        if not sep or not nome or nome != nome.strip():
            return None
        cab.append((nome.strip(), valor.strip()))
    return m.group(1), m.group(2), m.group(3), cab


def header(cab, nome):
    for k, v in cab:
        if k.lower() == nome:
            return v
    return None


def presented_token(cab):
    """What the sandbox sent as its key: `x-api-key` or `x-goog-api-key`, or a bearer (`Authorization`)."""
    k = header(cab, "x-api-key") or header(cab, "x-goog-api-key")
    if k:
        return k
    a = header(cab, "authorization") or ""
    return a[7:].strip() if a.lower().startswith("bearer ") else ""


def mcp_servers(arquivo):
    """The MCP servers of this sandbox, or {} when there is no file or it does not read."""
    try:
        with open(arquivo, encoding="utf-8") as fh:
            d = json.load(fh)
    except (OSError, ValueError):
        return {}
    return d if isinstance(d, dict) else {}


def mcp_env(nome):
    return "MCP_TOKEN_" + nome.upper().replace("-", "_")


def mcp_check(corpo, permitidas):
    """(what to log, refusal or None) for a JSON-RPC body on its way to a server. With a list of allowed tools, a `tools/call` of any other name is
    refused here and never reaches the server; a body that cannot be read is refused too (the filter cannot be skipped by sending something odd)."""
    try:
        msg = json.loads(corpo.decode("utf-8")) if corpo else None
    except (ValueError, UnicodeDecodeError):
        return [], ("the body is not JSON", None) if permitidas is not None else None
    itens = msg if isinstance(msg, list) else [msg]
    chamadas, recusa = [], None
    for m in itens:
        if not isinstance(m, dict) or not isinstance(m.get("method"), str):
            continue
        if m["method"] == "tools/call":
            params = m.get("params") if isinstance(m.get("params"), dict) else {}
            nome = str(params.get("name"))[:80]
            chamadas.append(f"tools/call {nome}")
            if permitidas is not None and params.get("name") not in permitidas:
                recusa = (f"the tool {nome} is not on this sandbox's list for the server", m.get("id"))
        else:
            chamadas.append(m["method"][:80])
    return chamadas, recusa


def mcp_head(metodo, caminho, cab, host, porta, credencial, tamanho):
    """The request to the MCP server: the sandbox's token, cookies and hop headers out, the server's credential in."""
    fora = HOP | {"authorization", "x-api-key", "x-goog-api-key", "cookie", "content-length", "transfer-encoding", "expect"}
    saida = [(k, v) for k, v in cab if k.lower() not in fora]
    saida.insert(0, ("Host", host if porta == 443 else f"{host}:{porta}"))
    if credencial:
        saida.append(("Authorization", f"Bearer {credencial}"))
    saida += [("Content-Length", str(tamanho)), ("Connection", "close")]
    return (f"{metodo} {caminho} HTTP/1.1\r\n" + "".join(f"{k}: {v}\r\n" for k, v in saida) + "\r\n").encode("latin-1")


async def handle_mcp(leitor, escritor, metodo, alvo, cab, cfg):
    token = cfg.get("mcp_token", env("GATEWAY_MCP_TOKEN"))
    enviado = presented_token(cab)
    if not token or not enviado or not hmac.compare_digest(enviado.encode(), token.encode()):
        log(f"mcp {metodo} refused (token)")
        return await responder(escritor, 403, "Forbidden", "the sandbox's token is missing or wrong\n")
    caminho, _, consulta = alvo.partition("?")
    nome = caminho[len("/mcp/"):].strip("/")
    srv = mcp_servers(cfg.get("mcp", env("GATEWAY_MCP", "/etc/gateway/mcp.json"))).get(nome)
    if not isinstance(srv, dict):
        return await responder(escritor, 404, "Not Found", "no MCP server of that name in this sandbox\n")
    u = urllib.parse.urlsplit(str(srv.get("url", "")))
    # a local (stdio) server is a container on a network of its own, reached by name over plain http; nothing else may be
    interno = srv.get("stdio") is True
    if u.scheme not in ("https", "http") or not u.hostname or (u.scheme == "http" and cfg.get("tls", True) and not interno):
        return await responder(escritor, 502, "Bad Gateway", "the server's address is not https\n")
    if (header(cab, "transfer-encoding") or "").strip():
        return await responder(escritor, 411, "Length Required")
    try:
        tamanho = int(header(cab, "content-length") or 0)
    except ValueError:
        return await responder(escritor, 400, "Bad Request")
    if not 0 <= tamanho <= MAX_MCP_BODY:
        return await responder(escritor, 413, "Payload Too Large")
    try:
        corpo = await asyncio.wait_for(leitor.readexactly(tamanho), 60) if tamanho else b""
    except (asyncio.IncompleteReadError, asyncio.TimeoutError):
        return await responder(escritor, 400, "Bad Request")
    permitidas = srv.get("tools") if isinstance(srv.get("tools"), list) else None
    chamadas, recusa = mcp_check(corpo, permitidas)
    for c in chamadas or [metodo]:
        log(f"mcp {nome} {c}{' REFUSED' if recusa and c.startswith('tools/call') else ''}")
    if recusa:
        texto, ident = recusa
        r = json.dumps({"jsonrpc": "2.0", "id": ident, "error": {"code": -32601, "message": texto}})
        escritor.write(f"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: {len(r.encode())}\r\nConnection: close\r\n\r\n{r}".encode())
        await escritor.drain()
        return escritor.close()
    seguro = u.scheme == "https"
    porta = u.port or (443 if seguro else 80)
    try:
        ctx = ssl.create_default_context() if seguro else None
        destino_ip = u.hostname if interno else await resolve(u.hostname)       # the name of a local server is the network's, not GATEWAY_DNS's
        up_l, up_e = await asyncio.wait_for(asyncio.open_connection(destino_ip, porta, ssl=ctx, server_hostname=u.hostname if seguro else None), 15)
    except (OSError, asyncio.TimeoutError, ssl.SSLError):
        log(f"mcp {nome} unreachable")
        return await responder(escritor, 502, "Bad Gateway")
    destino = (u.path or "/") + (f"?{u.query}" if u.query else "")
    cred = None if interno else (cfg.get("mcp_credentials", {}).get(nome) or env(mcp_env(nome)))
    up_e.write(mcp_head(metodo, destino, cab, u.hostname, porta, cred, len(corpo)) + corpo)
    await up_e.drain()
    # the answer streams back as it comes (it may be an event stream); the client leaving ends it
    await asyncio.gather(pipe(leitor, up_e), pipe(up_l, escritor))


def rewrite(metodo, alvo, versao, cab, modo, credencial, host_upstream):
    """The head that goes to the model API: the sandbox's own key and hop headers out, the real credential in, `Connection: close`."""
    saida = [(k, v) for k, v in cab if k.lower() not in HOP and k.lower() not in ("x-api-key", "x-goog-api-key", "authorization")]
    saida.insert(0, ("Host", host_upstream))
    if modo == "api-key":
        saida.append(("x-api-key", credencial))
    elif modo == "goog-key":
        saida.append(("x-goog-api-key", credencial))
    elif modo == "bearer":
        saida.append(("Authorization", f"Bearer {credencial}"))
    elif modo == "oauth":
        saida.append(("Authorization", f"Bearer {credencial}"))
        beta = [v for k, v in saida if k.lower() == "anthropic-beta"]
        saida = [(k, v) for k, v in saida if k.lower() != "anthropic-beta"]
        partes = [p.strip() for b in beta for p in b.split(",") if p.strip()]
        if OAUTH_BETA not in partes:
            partes.append(OAUTH_BETA)
        saida.append(("anthropic-beta", ",".join(partes)))
    saida.append(("Connection", "close"))
    return (f"{metodo} {alvo} {versao}\r\n" + "".join(f"{k}: {v}\r\n" for k, v in saida) + "\r\n").encode("latin-1")


async def pipe(leitor, escritor):
    try:
        while True:
            dados = await leitor.read(65536)
            if not dados:
                break
            escritor.write(dados)
            await escritor.drain()
    except (ConnectionError, asyncio.CancelledError, OSError):
        pass
    finally:
        try:
            escritor.close()
        except OSError:
            pass


def dns_query(nome, servidores, timeout=3.0):
    """The IPv4 address of `nome`, asked of the `servidores` in order over UDP, or None. The container's own resolver is not used on purpose:
    on the sandbox's network it lists the network's DNS first, which knows no outside name and says so at once, and a libc takes that answer."""
    import socket
    import struct
    import random
    ident = random.randrange(65536)
    corpo = b"".join(bytes([len(x)]) + x.encode("ascii") for x in nome.rstrip(".").split(".")) + b"\x00"
    pergunta = struct.pack(">HHHHHH", ident, 0x0100, 1, 0, 0, 0) + corpo + struct.pack(">HH", 1, 1)
    for srv in servidores:
        try:
            with socket.socket(socket.AF_INET6 if ":" in srv else socket.AF_INET, socket.SOCK_DGRAM) as u:
                u.settimeout(timeout)
                u.sendto(pergunta, (srv, 53))
                dados, _ = u.recvfrom(4096)
        except OSError:
            continue
        if len(dados) < 12 or struct.unpack(">H", dados[:2])[0] != ident:
            continue
        rcode, qd, an = dados[3] & 15, struct.unpack(">H", dados[4:6])[0], struct.unpack(">H", dados[6:8])[0]
        if rcode:
            continue
        i = 12

        def pular(i):
            while i < len(dados):
                n = dados[i]
                if n == 0:
                    return i + 1
                if n & 0xC0 == 0xC0:
                    return i + 2
                i += n + 1
            return i
        for _ in range(qd):
            i = pular(i) + 4
        for _ in range(an):
            i = pular(i)
            if i + 10 > len(dados):
                break
            tipo, _cls, _ttl, tam = struct.unpack(">HHIH", dados[i:i + 10])
            i += 10
            if tipo == 1 and tam == 4:
                return ".".join(str(b) for b in dados[i:i + 4])
            i += tam
    return None


_CACHE = {}


async def resolve(nome):
    """An IP to connect to for `nome`: the name itself when it is already an address, else asked of GATEWAY_DNS (cached a minute), else the system's."""
    import socket
    import time
    try:
        socket.inet_aton(nome)
        return nome
    except OSError:
        pass
    servidores = [x.strip() for x in env("GATEWAY_DNS").split(",") if x.strip()]
    if not servidores:
        return nome
    quando, ip = _CACHE.get(nome, (0, None))
    if ip and time.monotonic() - quando < 60:
        return ip
    ip = await asyncio.get_running_loop().run_in_executor(None, dns_query, nome, servidores)
    if not ip:
        raise OSError(f"no address for {nome}")
    _CACHE[nome] = (time.monotonic(), ip)
    return ip


def log(*partes):
    print(*partes, flush=True)


async def responder(escritor, codigo, texto, corpo=""):
    msg = corpo or texto
    escritor.write(f"HTTP/1.1 {codigo} {texto}\r\nContent-Type: text/plain\r\nContent-Length: {len(msg)}\r\nConnection: close\r\n\r\n{msg}".encode())
    try:
        await escritor.drain()
    except OSError:
        pass
    escritor.close()


async def handle(leitor, escritor, cfg=None):
    cfg = cfg or {}
    token, cred = cfg.get("token", env("GATEWAY_TOKEN")), cfg.get("credential", env("GATEWAY_CREDENTIAL"))
    modo = cfg.get("mode", env("GATEWAY_MODE", "none"))
    upstream = cfg.get("upstream", env("GATEWAY_UPSTREAM", "api.anthropic.com:443"))
    tls = cfg.get("tls", env("GATEWAY_UPSTREAM_TLS", "1") != "0")
    egress = cfg.get("egress", env("GATEWAY_EGRESS", "/etc/gateway/egress.txt"))
    portas = cfg.get("ports", {int(x) for x in env("GATEWAY_CONNECT_PORTS", "443").split(",") if x.strip()})
    try:
        try:
            bruto = await asyncio.wait_for(leitor.readuntil(b"\r\n\r\n"), 30)
        except (asyncio.IncompleteReadError, asyncio.LimitOverrunError, asyncio.TimeoutError, ConnectionError):
            escritor.close()
            return
        pedido = parse_head(bruto[:-4])
        if not pedido:
            return await responder(escritor, 400, "Bad Request")
        metodo, alvo, versao, cab = pedido
        if metodo == "CONNECT":
            host, _, porta = alvo.rpartition(":")
            if not host or not porta.isdigit() or int(porta) not in portas or not host_allowed(host.strip("[]"), allowed_hosts(egress)):
                log(f"CONNECT {alvo} refused")
                return await responder(escritor, 403, "Forbidden", f"{host or alvo} is not on this sandbox's list of allowed hosts\n")
            try:
                dest_l, dest_e = await asyncio.wait_for(asyncio.open_connection(await resolve(host.strip("[]")), int(porta)), 15)
            except (OSError, asyncio.TimeoutError):
                return await responder(escritor, 502, "Bad Gateway")
            log(f"CONNECT {alvo} ok")
            escritor.write(b"HTTP/1.1 200 Connection established\r\n\r\n")
            await escritor.drain()
            await asyncio.gather(pipe(leitor, dest_e), pipe(dest_l, escritor))
            return
        if not alvo.startswith("/"):
            log(f"{metodo} {alvo.split('?')[0][:80]} refused (proxy form)")
            return await responder(escritor, 403, "Forbidden", "this gateway takes the model API and tunnels (CONNECT) to allowed hosts\n")
        if metodo == "GET" and alvo.split("?")[0] == "/healthz":
            return await responder(escritor, 200, "OK", "ok\n")
        if alvo.startswith("/mcp/"):
            return await handle_mcp(leitor, escritor, metodo, alvo, cab, cfg)
        if modo == "none" or not cred or not token:
            return await responder(escritor, 403, "Forbidden", "no model API through this gateway\n")
        enviado = presented_token(cab)
        if not enviado or not hmac.compare_digest(enviado.encode(), token.encode()):
            log(f"{metodo} {alvo.split('?')[0][:80]} refused (token)")
            return await responder(escritor, 403, "Forbidden", "the sandbox's token is missing or wrong\n")
        host, _, porta = upstream.partition(":")
        try:
            ctx = ssl.create_default_context() if tls else None
            up_l, up_e = await asyncio.wait_for(asyncio.open_connection(await resolve(host), int(porta or 443), ssl=ctx, server_hostname=host if tls else None), 15)
        except (OSError, asyncio.TimeoutError, ssl.SSLError):
            return await responder(escritor, 502, "Bad Gateway")
        log(f"{metodo} {alvo.split('?')[0][:80]} -> {host} ({modo})")
        # the rewritten head goes first; the body (what already came in with the head, then the rest as it arrives) is piped as it is, and
        # the answer comes back as the API writes it
        up_e.write(rewrite(metodo, alvo, versao, cab, modo, cred, host))
        await up_e.drain()
        await asyncio.gather(pipe(leitor, up_e), pipe(up_l, escritor))
    except (ConnectionError, OSError):
        pass
    finally:
        try:
            escritor.close()
        except OSError:
            pass


async def serve(porta=8080, cfg=None, host="0.0.0.0"):
    srv = await asyncio.start_server(lambda l, e: handle(l, e, cfg), host, porta, limit=MAX_HEAD)
    return srv


def selftest():
    import threading
    import socket
    import tempfile

    # pure parts
    assert host_allowed("github.com", ["github.com"]) and not host_allowed("evil-github.com", ["github.com"]) and not host_allowed("github.com.evil.io", ["github.com"])
    assert host_allowed("api.github.com", ["*.github.com"]) and not host_allowed("github.com", ["*.github.com"]) and not host_allowed("xgithub.com", ["*.github.com"])
    assert host_allowed("GitHub.com.", ["github.com"]) and not host_allowed("a.b", [])
    h = parse_head(b"POST /v1/messages HTTP/1.1\r\nHost: x\r\nx-api-key: T\r\nanthropic-beta: a,b\r\nContent-Length: 2")
    assert h and h[0] == "POST" and h[1] == "/v1/messages" and presented_token(h[3]) == "T"
    assert presented_token([("Authorization", "Bearer abc")]) == "abc" and presented_token([("Authorization", "Basic abc")]) == ""
    assert parse_head(b"garbage") is None and parse_head(b"GET / HTTP/1.1\r\n bad: x") is None
    cab = [("Host", "gw"), ("x-api-key", "sandbox-token"), ("Authorization", "Bearer sandbox-token"), ("Connection", "keep-alive"), ("Proxy-Authorization", "z"),
           ("anthropic-beta", "files-api-2025-04-14"), ("Content-Type", "application/json")]
    r = rewrite("POST", "/v1/messages", "HTTP/1.1", cab, "api-key", "REAL-KEY", "api.anthropic.com").decode()
    assert "x-api-key: REAL-KEY" in r and "sandbox-token" not in r and "Host: api.anthropic.com" in r and "Connection: close" in r and "Proxy-Authorization" not in r and "keep-alive" not in r
    r = rewrite("POST", "/v1/responses", "HTTP/1.1", cab, "bearer", "REAL-BEARER", "api.openai.com").decode()
    assert "Authorization: Bearer REAL-BEARER" in r and "x-api-key" not in r and "sandbox-token" not in r and "anthropic-beta: files-api" in r and "Host: api.openai.com" in r, r
    r = rewrite("POST", "/v1beta/models/x:generateContent", "HTTP/1.1", [*cab, ("x-goog-api-key", "sandbox-token")], "goog-key", "REAL-GOOG", "generativelanguage.googleapis.com").decode()
    assert "x-goog-api-key: REAL-GOOG" in r and "sandbox-token" not in r and "Authorization" not in r, r
    assert presented_token([("x-goog-api-key", "G")]) == "G"
    r = rewrite("POST", "/v1/messages", "HTTP/1.1", cab, "oauth", "REAL-TOKEN", "api.anthropic.com").decode()
    assert "Authorization: Bearer REAL-TOKEN" in r and "x-api-key" not in r and "sandbox-token" not in r
    assert f"anthropic-beta: files-api-2025-04-14,{OAUTH_BETA}" in r, r
    assert rewrite("GET", "/", "HTTP/1.1", [("anthropic-beta", OAUTH_BETA)], "oauth", "T", "h").decode().count(OAUTH_BETA) == 1

    # the resolver: a fake DNS server answering one name, with a compressed name in the answer as real servers do
    import struct

    def fake_dns(srv, quantas):
        while True:
            try:
                dados, quem = srv.recvfrom(512)
            except OSError:
                return
            quantas.append(dados)
            ident = dados[:2]
            if b"\x04fake\x04test\x00" in dados:
                resp = ident + b"\x81\x80" + struct.pack(">HHHH", 1, 2, 0, 0) + dados[12:] + b"\xc0\x0c" + struct.pack(">HHIH", 5, 1, 60, 2) + b"\xc0\x0c" + b"\xc0\x0c" + struct.pack(">HHIH", 1, 1, 60, 4) + bytes([127, 0, 0, 1])
            else:
                resp = ident + b"\x81\x83" + struct.pack(">HHHH", 1, 0, 0, 0) + dados[12:]
            srv.sendto(resp, quem)
    dns_srv = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    dns_srv.bind(("127.0.0.1", 0))
    consultas = []
    threading.Thread(target=fake_dns, args=(dns_srv, consultas), daemon=True).start()
    porta_dns = dns_srv.getsockname()[1]
    import unittest.mock as mock
    real_sendto = socket.socket.sendto

    def sendto_porta(self, dados, endereco):
        return real_sendto(self, dados, (endereco[0], porta_dns)) if endereco[1] == 53 else real_sendto(self, dados, endereco)
    with mock.patch.object(socket.socket, "sendto", sendto_porta):
        assert dns_query("fake.test", ["127.0.0.1"]) == "127.0.0.1", "an answer behind a CNAME, with compressed names"
        assert dns_query("nada.test", ["127.0.0.1"]) is None, "NXDOMAIN is None"
        assert dns_query("fake.test", ["127.0.0.2", "127.0.0.1"], timeout=0.3) == "127.0.0.1", "a server that does not answer is skipped"
    os.environ["GATEWAY_DNS"] = ""
    assert asyncio.run(resolve("203.0.113.7")) == "203.0.113.7" and asyncio.run(resolve("qualquer.nome")) == "qualquer.nome", "no resolver configured: the name goes to the system"
    dns_srv.close()

    # the whole thing, against a fake API and a fake tunnel target, on loopback
    visto = []

    def fake_api(srv):
        while True:
            try:
                c, _ = srv.accept()
            except OSError:
                return
            dados = b""
            c.settimeout(5)
            try:
                while b"\r\n\r\n" not in dados:
                    dados += c.recv(4096)
                cabeca, _, corpo = dados.partition(b"\r\n\r\n")
                n = int(re.search(rb"(?i)content-length: (\d+)", cabeca).group(1)) if re.search(rb"(?i)content-length", cabeca) else 0
                while len(corpo) < n:
                    corpo += c.recv(4096)
                visto.append((cabeca.decode(), corpo))
                # a streamed answer: two events with a pause, as the API sends them
                c.sendall(b"HTTP/1.1 200 OK\r\nContent-Type: text/event-stream\r\nConnection: close\r\n\r\ndata: um\n\n")
                import time
                time.sleep(0.4)
                c.sendall(b"data: dois\n\n")
            except (OSError, AttributeError):
                pass
            finally:
                c.close()

    api = socket.socket()
    api.bind(("127.0.0.1", 0))
    api.listen(8)
    threading.Thread(target=fake_api, args=(api,), daemon=True).start()
    alvo_tunel = socket.socket()
    alvo_tunel.bind(("127.0.0.1", 0))
    alvo_tunel.listen(8)

    def eco(srv):
        while True:
            try:
                c, _ = srv.accept()
            except OSError:
                return
            try:
                c.sendall(b"ola-do-alvo:" + c.recv(100))
            except OSError:
                pass
            c.close()
    threading.Thread(target=eco, args=(alvo_tunel,), daemon=True).start()

    with tempfile.TemporaryDirectory() as tmp:
        lista = os.path.join(tmp, "egress.txt")
        open(lista, "w").write("# the hosts\n127.0.0.1\n")
        cfg = {"token": "tok-do-sandbox", "credential": "chave-de-verdade", "mode": "api-key", "upstream": f"127.0.0.1:{api.getsockname()[1]}", "tls": False,
               "egress": lista, "ports": {alvo_tunel.getsockname()[1]}}

        async def teste():
            srv = await serve(0, cfg, "127.0.0.1")
            porta = srv.sockets[0].getsockname()[1]

            async def pedir(bruto, ler=True, t=5):
                l, e = await asyncio.open_connection("127.0.0.1", porta)
                e.write(bruto)
                await e.drain()
                dados = b""
                if ler:
                    try:
                        while True:
                            x = await asyncio.wait_for(l.read(65536), t)
                            if not x:
                                break
                            dados += x
                    except asyncio.TimeoutError:
                        pass
                e.close()
                return dados.decode(errors="replace")
            r = await pedir(b"GET /healthz HTTP/1.1\r\nHost: gw\r\n\r\n")
            assert r.startswith("HTTP/1.1 200") and "ok" in r, r
            r = await pedir(b"POST /v1/messages HTTP/1.1\r\nHost: gw\r\nContent-Length: 2\r\n\r\n{}")
            assert r.startswith("HTTP/1.1 403") and not visto, "no token: refused before anything reaches the API"
            r = await pedir(b"POST /v1/messages HTTP/1.1\r\nHost: gw\r\nx-api-key: errado\r\nContent-Length: 2\r\n\r\n{}")
            assert r.startswith("HTTP/1.1 403") and not visto
            # the token: the key is swapped, the body goes along, the answer streams back (the first event before the second is written)
            l, e = await asyncio.open_connection("127.0.0.1", porta)
            e.write(b'POST /v1/messages?beta=true HTTP/1.1\r\nHost: gw\r\nx-api-key: tok-do-sandbox\r\nContent-Length: 14\r\nanthropic-version: 2023-06-01\r\n\r\n{"model":"x"}\n')
            await e.drain()
            primeiro = await asyncio.wait_for(l.readuntil(b"data: um\n\n"), 5)
            assert b"200 OK" in primeiro and not b"dois" in primeiro, "the first event arrives before the API writes the second"
            resto = await asyncio.wait_for(l.read(65536), 5)
            assert b"data: dois" in resto
            e.close()
            cabeca, corpo = visto[-1]
            assert "x-api-key: chave-de-verdade" in cabeca and "tok-do-sandbox" not in cabeca and corpo == b'{"model":"x"}\n' and "Connection: close" in cabeca
            assert "POST /v1/messages?beta=true HTTP/1.1" in cabeca and "anthropic-version: 2023-06-01" in cabeca
            # a bearer works as the token too
            r = await pedir(b"GET /v1/models HTTP/1.1\r\nHost: gw\r\nAuthorization: Bearer tok-do-sandbox\r\n\r\n")
            assert "200 OK" in r and "Authorization" not in visto[-1][0], r
            # the tunnel: an allowed host and port, then a refused host, a refused port, and the proxy form
            l, e = await asyncio.open_connection("127.0.0.1", porta)
            e.write(f"CONNECT 127.0.0.1:{alvo_tunel.getsockname()[1]} HTTP/1.1\r\nHost: x\r\n\r\n".encode())
            await e.drain()
            assert b"200 Connection established" in await asyncio.wait_for(l.readuntil(b"\r\n\r\n"), 5)
            e.write(b"ping")
            await e.drain()
            assert b"ola-do-alvo:ping" in await asyncio.wait_for(l.read(100), 5)
            e.close()
            r = await pedir(b"CONNECT example.com:443 HTTP/1.1\r\nHost: x\r\n\r\n")
            assert r.startswith("HTTP/1.1 403") and "allowed hosts" in r, r
            r = await pedir(f"CONNECT 127.0.0.1:{alvo_tunel.getsockname()[1] + 1} HTTP/1.1\r\nHost: x\r\n\r\n".encode())
            assert r.startswith("HTTP/1.1 403"), "a port off the list is refused"
            r = await pedir(b"GET http://example.com/ HTTP/1.1\r\nHost: example.com\r\n\r\n")
            assert r.startswith("HTTP/1.1 403") and "tunnels" in r, r
            r = await pedir(b"not http at all\r\n\r\n")
            assert r.startswith("HTTP/1.1 400")
            # MCP: the sandbox's own token in, the server's credential put on the way out, a tool off the list refused before it leaves
            arq_mcp = os.path.join(tmp, "mcp.json")
            json.dump({"gh": {"url": f"http://127.0.0.1:{api.getsockname()[1]}/mcp/x?v=1", "tools": ["list_issues"]}, "aberto": {"url": f"http://127.0.0.1:{api.getsockname()[1]}/m"}}, open(arq_mcp, "w"))
            cfg.update({"mcp": arq_mcp, "mcp_token": "mcp-tok", "mcp_credentials": {"gh": "segredo-do-github"}})

            def chamada(nome, corpo, chave="mcp-tok"):
                c = json.dumps(corpo).encode()
                return (f"POST /mcp/{nome} HTTP/1.1\r\nHost: gw\r\nAuthorization: Bearer {chave}\r\nCookie: a=b\r\nContent-Type: application/json\r\n"
                        f"Content-Length: {len(c)}\r\n\r\n").encode() + c
            visto.clear()
            ferramenta = lambda n: {"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {"name": n, "arguments": {}}}
            r = await pedir(chamada("gh", ferramenta("list_issues"), "errado"))
            assert r.startswith("HTTP/1.1 403") and not visto, "a wrong token never reaches the server"
            r = await pedir(chamada("gh", ferramenta("list_issues")))
            assert r.startswith("HTTP/1.1 200") and "data: um" in r and "data: dois" in r, r
            cabeca, corpo = visto[-1]
            assert "Authorization: Bearer segredo-do-github" in cabeca and "mcp-tok" not in cabeca and "Cookie" not in cabeca and cabeca.startswith("POST /mcp/x?v=1 ") and b"list_issues" in corpo, cabeca
            visto.clear()
            r = await pedir(chamada("gh", ferramenta("delete_repo")))
            assert '"error"' in r and "not on this sandbox's list" in r and '"id": 7' in r and not visto, r
            r = await pedir(chamada("gh", [ferramenta("list_issues"), ferramenta("delete_repo")]))
            assert '"error"' in r and not visto, "one forbidden call refuses the batch"
            r = await pedir(b"POST /mcp/gh HTTP/1.1\r\nHost: gw\r\nAuthorization: Bearer mcp-tok\r\nContent-Length: 3\r\n\r\nxxx")
            assert '"error"' in r and not visto, "with a tool list, a body that is not JSON does not pass"
            r = await pedir(b"POST /mcp/gh HTTP/1.1\r\nHost: gw\r\nAuthorization: Bearer mcp-tok\r\nTransfer-Encoding: chunked\r\n\r\n0\r\n\r\n")
            assert r.startswith("HTTP/1.1 411") and not visto
            r = await pedir(chamada("aberto", ferramenta("anything")))
            assert "data: um" in r and "Authorization" not in visto[-1][0], "no tool list and no credential: it just passes, without the sandbox's token"
            r = await pedir(chamada("nada", ferramenta("x")))
            assert r.startswith("HTTP/1.1 404")
            assert mcp_env("my-gh") == "MCP_TOKEN_MY_GH"
            # a local server (stdio): plain http is allowed for it only, and it never gets a credential from the gateway
            json.dump({"gh": {"url": f"http://127.0.0.1:{api.getsockname()[1]}/x"}, "local": {"url": f"http://127.0.0.1:{api.getsockname()[1]}/mcp", "stdio": True}}, open(arq_mcp, "w"))
            tls_antes, cfg["tls"] = cfg.get("tls", True), True
            visto.clear()
            r = await pedir(chamada("gh", ferramenta("x")))
            assert r.startswith("HTTP/1.1 502") and not visto, "plain http to anything but a local server stays refused"
            r = await pedir(chamada("local", ferramenta("x")))
            assert "data: um" in r and "Authorization" not in visto[-1][0], r
            cfg["tls"] = tls_antes
            # the list is read again at each request: a host added while it runs is allowed at once
            open(lista, "w").write("127.0.0.1\nexample.com\n")
            assert host_allowed("example.com", allowed_hosts(lista))
            srv.close()
            await srv.wait_closed()
            # no credential, or mode none: no API through here at all
            srv = await serve(0, {**cfg, "mode": "none"}, "127.0.0.1")
            porta2 = srv.sockets[0].getsockname()[1]
            l, e = await asyncio.open_connection("127.0.0.1", porta2)
            e.write(b"GET /v1/models HTTP/1.1\r\nHost: gw\r\nx-api-key: tok-do-sandbox\r\n\r\n")
            await e.drain()
            assert b"403" in await asyncio.wait_for(l.read(200), 5)
            e.close()
            srv.close()
        asyncio.run(teste())
    api.close()
    alvo_tunel.close()
    print("gateway selftest: ok")


async def main():
    srv = await serve(int(env("GATEWAY_PORT", "8080")))
    log(f"gateway up: mode {env('GATEWAY_MODE', 'none')}, upstream {env('GATEWAY_UPSTREAM', 'api.anthropic.com:443')}, egress file {env('GATEWAY_EGRESS', '/etc/gateway/egress.txt')}")
    async with srv:
        await srv.serve_forever()


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        asyncio.run(main())
