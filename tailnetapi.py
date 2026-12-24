#!/usr/bin/env python3
"""Taking an app's node off the tailnet: tsdproxy registers one node per app and never deregisters it.

This is the part that talks to the Tailscale API (`GET /api/v2/tailnet/-/devices`, `DELETE /api/v2/device/{id}`) with an API access
token kept as the Podman secret `tailscale-api-key`, and the part that decides WHICH devices to delete. Two uses:

    qh <app> --remove      the node the app asked tsdproxy for (`Label=tsdproxy.name=`), once it is offline
    qh --tailnet-prune     the nodes of apps that are not installed any more, offline for N days

The decision is the careful part: the account holds the person's phone and laptop too. A node is deleted only when it is OFFLINE,
and the prune only touches devices that carry the tag the tsdproxy auth key was made with (`tag:tsdproxy`), never an untagged
device. Headscale has its own CLI (`headscale nodes delete`); this module is Tailscale's API only.

    python3 tailnetapi.py --selftest
"""

from pathlib import Path
import json
import os
import re
import socket
import ssl
import subprocess
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

API_BASE = "https://api.tailscale.com"
SECRET = "tailscale-api-key"          # the Podman secret holding the API access token (`tskey-api-…`, 90 days at most)
DEFAULT_TAG = "tag:tsdproxy"
DEFAULT_DAYS = 14
ONLINE_GRACE = 300                    # seconds: a node seen this recently counts as online when the API does not say
TIMEOUT = 20


def api_base(env=None):
    return ((env or os.environ).get("QH_TAILSCALE_API") or API_BASE).rstrip("/")


def _call(method, path, token, base=None, opener=None):
    """One API call; returns the parsed JSON (or {}) and raises ApiError with a message a person can act on."""
    req = urllib.request.Request(api_base() + path if base is None else base.rstrip("/") + path, method=method,
                                 headers={"Authorization": f"Bearer {token}", "Accept": "application/json"})
    try:
        with (opener or urllib.request.urlopen)(req, timeout=TIMEOUT) as r:
            corpo = r.read()
    except urllib.error.HTTPError as e:
        quem = {401: "the token is refused (expired or revoked: a new one is made under Settings, Keys, in the Tailscale admin)",
                403: "the token has no permission to read or delete devices",
                404: "the device is not there (already deleted?)"}.get(e.code, f"HTTP {e.code}")
        raise ApiError(quem, e.code) from None
    except (urllib.error.URLError, OSError, TimeoutError) as e:
        raise ApiError(f"could not reach the Tailscale API ({getattr(e, 'reason', e)})", 0) from None
    try:
        return json.loads(corpo) if corpo else {}
    except ValueError:
        raise ApiError("the Tailscale API answered something that is not JSON", 0) from None


class ApiError(Exception):
    def __init__(self, msg, code=0):
        super().__init__(msg)
        self.code = code


def devices(token, base=None, opener=None):
    """Every device of the tailnet the token belongs to: [{id, hostname, name, tags, online, lastSeen}, …]."""
    d = _call("GET", "/api/v2/tailnet/-/devices?fields=all", token, base, opener)
    lista = d.get("devices") if isinstance(d, dict) else None
    return [x for x in (lista or []) if isinstance(x, dict)]


def delete(token, device_id, base=None, opener=None):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", str(device_id or "")):
        raise ApiError("the device has no usable id", 0)
    _call("DELETE", f"/api/v2/device/{device_id}", token, base, opener)


def short(dev):
    """The node's own name (what tsdproxy asked for), not the whole `name.<your-tailnet>.ts.net`."""
    nome = dev.get("hostname") or (dev.get("name") or "").split(".")[0]
    return nome.lower()


def parse_time(texto):
    try:
        return datetime.fromisoformat(str(texto).replace("Z", "+00:00"))
    except ValueError:
        return None


def seen_ago(dev, now=None):
    """Seconds since the device was last seen, or None when the API does not say."""
    t = parse_time(dev.get("lastSeen"))
    if t is None:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=timezone.utc)
    return max(0.0, ((now or datetime.now(timezone.utc)) - t).total_seconds())


def is_online(dev, now=None):
    """Online when the API says it is connected to the control server; failing that, seen in the last few minutes.
    A device that says nothing at all counts as online: the safe answer is the one that deletes nothing."""
    if "connectedToControl" in dev:
        return bool(dev["connectedToControl"])
    ago = seen_ago(dev, now)
    return True if ago is None else ago < ONLINE_GRACE


def _belongs_to(nome, alvos, clash=True):
    """`nome` is one of the names, or (with `clash`) one tsdproxy gave after a clash (`app-1`). That second reading is only safe
    with the tag filter on: `pixel-9` is a phone, not the second `pixel`."""
    return any(nome == a or (clash and re.fullmatch(re.escape(a) + r"-\d+", nome)) for a in alvos)


def plan_app_nodes(devs, names, tag=None, now=None):
    """(to_delete, skipped) for an app being removed. `names` are the `tsdproxy.name` labels of its units. Only OFFLINE devices go; with
    `tag` set, only the ones that carry it. `skipped` is [(device, why)] for a device that matched the name but must stay."""
    alvos = {n.lower() for n in names if n}
    apagar, ficam = [], []
    for d in devs:
        nome = short(d)
        if not _belongs_to(nome, alvos, clash=bool(tag)):
            continue
        if is_online(d, now):
            ficam.append((d, "still online: tsdproxy has not let go of it yet (stop the app and run this again)"))
        elif tag and tag not in (d.get("tags") or []):
            ficam.append((d, f"does not carry {tag}: it was not made by tsdproxy's key"))
        else:
            apagar.append(d)
    return apagar, ficam


def plan_prune(devs, keep, tag, days, now=None):
    """(to_delete, skipped) for the periodic cleanup: devices that carry `tag`, are offline and were last seen more than `days` ago, whose
    name is not one of `keep` (the apps installed now, and tsdproxy itself). Nothing without a tag: that would reach the person's own devices."""
    if not tag:
        return [], [({"hostname": "(any)"}, "no tag configured: the cleanup only touches devices with the tsdproxy tag")]
    guardados = {k.lower() for k in keep if k}
    apagar, ficam = [], []
    for d in devs:
        if tag not in (d.get("tags") or []):
            continue
        nome = short(d)
        if _belongs_to(nome, guardados):
            continue
        if is_online(d, now):
            continue
        ago = seen_ago(d, now)
        if ago is None or ago < days * 86400:
            quanto = "an unknown time" if ago is None else (f"{ago / 86400:.1f} days" if ago >= 86400 else f"{ago / 3600:.1f} h")
            ficam.append((d, f"offline for {quanto}, less than {days} days"))
            continue
        apagar.append(d)
    return apagar, ficam


def describe(dev, now=None):
    ago = seen_ago(dev, now)
    visto = "never seen" if ago is None else (f"seen {ago / 86400:.1f} days ago" if ago >= 86400 else f"seen {ago / 3600:.1f} h ago")
    return f"{short(dev)}  ({'online' if is_online(dev, now) else 'offline'}, {visto}, {','.join(dev.get('tags') or []) or 'no tag'})"


# -- the health of the tailnet, from the host's own client (no API token) ---------------------------------------------
CERT_WARN_DAYS = 14     # tsdproxy renews about 30 days ahead: below this, the renewal is failing
KEY_WARN_DAYS = 14


def _cli_json(cli, *args, timeout=15):
    """What `tailscale <args>` prints, as JSON (netcheck writes log lines around it), or None."""
    try:
        r = subprocess.run([cli, *args], capture_output=True, text=True, timeout=timeout)
        inicio = 0 if r.stdout.startswith("{") else r.stdout.index("\n{") + 1
        return json.JSONDecoder().raw_decode(r.stdout, inicio)[0] if r.returncode == 0 else None
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def cert_days(host, now=None, port=443, timeout=8):
    """(days the certificate served at host has left, "") or (None, why it could not be read)."""
    try:
        with socket.create_connection((host, port), timeout) as s:
            with ssl.create_default_context().wrap_socket(s, server_hostname=host) as tls:
                fim = ssl.cert_time_to_seconds(tls.getpeercert()["notAfter"])
    except ssl.SSLError as e:
        return None, getattr(e, "verify_message", "") or e.reason or "TLS error"
    except OSError as e:
        return None, e.strerror or str(e) or "unreachable"
    agora = now or datetime.now(timezone.utc).timestamp()
    return int((fim - agora) // 86400), ""


def cert_limit(home, node, now=None):
    """When Let's Encrypt said to retry (epoch), if `node` has no certificate because of its rate limit; None otherwise.

    The 429 is only in a node's own tsnet log (`podman logs tsdproxy` shows a bare "context deadline exceeded"), and not every refused node
    writes it. The limit is per tailnet, so any node's answer of the last week counts for every node still without a certificate."""
    dados = Path(home) / ".config/containers/volumes/tsdproxy/data"
    if any(dados.glob(f"*/{node}/certs/*.crt")):
        return None
    achados = []
    for log in dados.glob("*/*/tailscaled.log*.txt"):
        try:
            texto = log.read_text(errors="replace")
        except OSError:
            continue
        achados += re.findall(r"acme:error:rateLimited.{0,300}?retry after (\d{4}-\d\d-\d\d \d\d:\d\d:\d\d) UTC", texto)
    if not achados:
        return None
    retry = int(datetime.strptime(max(achados), "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc).timestamp())
    return retry if retry > (now or datetime.now(timezone.utc).timestamp()) - 168 * 3600 else None


def health(nodes, web, cli="tailscale", https=True, probe=cert_days, now=None, limit=lambda node: None):
    """The state of the host on its tailnet, which of the app nodes in `nodes` are on it, and the certificate of those in `web`.
    `problems` are (kind, value) pairs."""
    st = _cli_json(cli, "status", "--json")
    if st is None:
        return {"available": False}
    eu = st.get("Self") or {}
    prefs = _cli_json(cli, "get", "--json") or {}
    dns = _cli_json(cli, "dns", "status", "--json") or {}
    rede = _cli_json(cli, "netcheck", "--format=json", timeout=30) or {}
    agora = now or datetime.now(timezone.utc).timestamp()
    fim = parse_time(eu.get("KeyExpiry") or "")
    lat = (rede.get("RegionLatency") or {}).get(str(rede.get("PreferredDERP")))
    sufixo = st.get("MagicDNSSuffix") or ""
    tem_https = bool(st.get("CertDomains"))
    pares = {str(p.get("DNSName") or "").split(".")[0].lower() for p in (st.get("Peer") or {}).values()}
    presentes = [n for n in nodes if n in web and n.lower() in pares]
    certs = []
    if https and tem_https and sufixo and st.get("BackendState") == "Running":
        with ThreadPoolExecutor(8) as ex:
            lidos = ex.map(lambda n: probe(f"{n}.{sufixo}"), presentes)
            certs = [{"name": n, "days": d, "error": e, "retry": None if d is not None else limit(n)} for n, (d, e) in zip(presentes, lidos)]
    out = {
        "available": True, "state": st.get("BackendState") or "", "warnings": list(st.get("Health") or []),
        "key_days": int((fim.timestamp() - agora) // 86400) if fim else None,
        "exit_node": prefs.get("exit-node") or "", "ssh": prefs.get("ssh"), "accept_dns": prefs.get("accept-dns"),
        "magic_dns": (dns.get("CurrentTailnet") or {}).get("MagicDNSEnabled"),
        "udp": rede.get("UDP"), "ipv6": rede.get("IPv6"), "relay": eu.get("Relay") or "",
        "latency_ms": None if lat is None else round(lat / 1e6),
        "https": tem_https if https else None, "certs": sorted(certs, key=lambda c: (c["days"] is not None, c["days"] or 0, c["name"])),
        "missing": sorted(n for n in nodes if n.lower() not in pares),
    }
    problemas = []
    if out["state"] != "Running":
        problemas.append(("state", out["state"]))
    if out["key_days"] is not None and out["key_days"] <= KEY_WARN_DAYS:
        problemas.append(("key", out["key_days"]))
    if https and not tem_https:
        problemas.append(("https", ""))
    if out["udp"] is False:
        problemas.append(("udp", ""))
    problemas += [("cert", c["name"]) for c in certs if c["days"] is None or c["days"] <= CERT_WARN_DAYS]
    problemas += [("missing", n) for n in out["missing"]]
    out["problems"] = problemas
    return out


def selftest():
    import threading
    from datetime import timedelta
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    agora = datetime(2026, 12, 12, 12, 0, tzinfo=timezone.utc)
    ts = lambda **kw: (agora - timedelta(**kw)).isoformat().replace("+00:00", "Z")
    tabela = [
        {"id": "n1", "hostname": "ntfy", "name": "ntfy.<your-tailnet>.ts.net", "tags": ["tag:tsdproxy"], "connectedToControl": False, "lastSeen": ts(days=20)},
        {"id": "n2", "hostname": "ntfy-1", "name": "ntfy-1.<your-tailnet>.ts.net", "tags": ["tag:tsdproxy"], "connectedToControl": False, "lastSeen": ts(days=2)},
        {"id": "n3", "hostname": "vaultwarden", "name": "vaultwarden.<your-tailnet>.ts.net", "tags": ["tag:tsdproxy"], "connectedToControl": True, "lastSeen": ts(minutes=1)},
        {"id": "n4", "hostname": "pixel-9", "name": "pixel-9.<your-tailnet>.ts.net", "tags": [], "connectedToControl": False, "lastSeen": ts(days=60)},
        {"id": "n5", "hostname": "mealie", "name": "mealie.<your-tailnet>.ts.net", "tags": ["tag:tsdproxy"], "lastSeen": ts(days=30)},
        {"id": "n6", "hostname": "old", "name": "old.<your-tailnet>.ts.net", "tags": ["tag:tsdproxy"], "connectedToControl": False, "lastSeen": ts(days=40)},
        {"id": "n7", "hostname": "ntfy", "name": "ntfy-2.<your-tailnet>.ts.net", "tags": [], "connectedToControl": False, "lastSeen": ts(days=50)},
        {"id": "n8", "hostname": "silent", "name": "silent.<your-tailnet>.ts.net", "tags": ["tag:tsdproxy"]},
    ]
    apagados, auth = [], []

    class Falso(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _auth(self):
            auth.append(self.headers.get("Authorization"))
            if self.headers.get("Authorization") != "Bearer tskey-api-ok":
                self.send_response(401); self.end_headers(); return False
            return True

        def do_GET(self):
            if not self._auth():
                return
            assert self.path.startswith("/api/v2/tailnet/-/devices")
            corpo = json.dumps({"devices": [t for t in tabela if t["id"] not in apagados]}).encode()
            self.send_response(200); self.send_header("Content-Length", str(len(corpo))); self.end_headers(); self.wfile.write(corpo)

        def do_DELETE(self):
            if not self._auth():
                return
            ident = self.path.rsplit("/", 1)[1]
            if ident == "n6":                                   # the account says no to this one
                self.send_response(403); self.end_headers(); return
            apagados.append(ident)
            self.send_response(200); self.send_header("Content-Length", "0"); self.end_headers()

    srv = ThreadingHTTPServer(("127.0.0.1", 0), Falso)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    try:
        # the read and the delete, with the token as a bearer
        lista = devices("tskey-api-ok", base)
        assert len(lista) == 8 and auth[-1] == "Bearer tskey-api-ok"
        # a refused token says what to do, and a down server says it could not reach it
        try:
            devices("wrong", base); raise AssertionError("a bad token must raise")
        except ApiError as e:
            assert e.code == 401 and "Settings" in str(e), e
        try:
            devices("tskey-api-ok", "http://127.0.0.1:1"); raise AssertionError("a dead server must raise")
        except ApiError as e:
            assert e.code == 0 and "reach" in str(e), e
        # removing an app: only its own offline, tagged nodes (the name and the `-N` a clash gives), never an online one or an untagged one
        apagar, ficam = plan_app_nodes(lista, ["ntfy"], DEFAULT_TAG, agora)
        assert sorted(d["id"] for d in apagar) == ["n1", "n2"], apagar
        assert [d["id"] for d, _ in ficam] == ["n7"] and "tsdproxy" in ficam[0][1], ficam          # same name, no tag: a person's device
        apagar, ficam = plan_app_nodes(lista, ["vaultwarden"], DEFAULT_TAG, agora)
        assert apagar == [] and "online" in ficam[0][1], "an online node stays"
        assert [d["id"] for d in plan_app_nodes(lista, ["ntfy"], None, agora)[0]] == ["n1", "n7"], "with no tag set, the exact name alone decides (no `-N`)"
        apagar, ficam = plan_app_nodes(lista, ["pixel"], DEFAULT_TAG, agora)
        assert apagar == [] and [d["id"] for d, _ in ficam] == ["n4"], "pixel-9 reads as a clash name, but a phone carries no tag: it stays"
        assert plan_app_nodes(lista, ["pixel"], None, agora) == ([], []), "with no tag, `-N` is not read as a clash at all"
        # the prune: tagged, offline, old enough, and not an app that is installed
        apagar, ficam = plan_prune(lista, ["vaultwarden", "tsdproxy"], DEFAULT_TAG, 14, agora)
        assert sorted(d["id"] for d in apagar) == ["n1", "n5", "n6"], [d["id"] for d in apagar]
        assert {d["id"] for d, _ in ficam} == {"n2"}, ficam            # 2 days is too recent; n8 says nothing at all, so it counts as online and is left alone without a word
        apagar, _ = plan_prune(lista, ["ntfy"], DEFAULT_TAG, 14, agora)
        assert "n1" not in [d["id"] for d in apagar] and "n2" not in [d["id"] for d in apagar], "an installed app's node (and its -N) is kept"
        assert plan_prune(lista, [], "", 14, agora)[0] == [], "no tag, no cleanup"
        assert plan_prune(lista, [], DEFAULT_TAG, 90, agora)[0] == [], "nothing is old enough"
        # online with no field: the API says nothing but the last sighting is recent
        assert is_online({"lastSeen": ts(minutes=1)}, agora) and not is_online({"lastSeen": ts(days=1)}, agora) and is_online({}, agora)
        # delete
        delete("tskey-api-ok", "n1", base)
        assert apagados == ["n1"]
        try:
            delete("tskey-api-ok", "n6", base); raise AssertionError("a 403 must raise")
        except ApiError as e:
            assert e.code == 403 and "permission" in str(e), e
        for ruim in ("", "../x", "a b", None):
            try:
                delete("tskey-api-ok", ruim, base); raise AssertionError(f"id {ruim!r} must be refused")
            except ApiError:
                pass
        assert "n1" not in [d["id"] for d in devices("tskey-api-ok", base)], "the deleted one is gone from the list"
        assert "ntfy" in describe(lista[0], agora) and "offline" in describe(lista[0], agora)
    finally:
        srv.shutdown()
    print("tailnetapi selftest: ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        print(__doc__)
