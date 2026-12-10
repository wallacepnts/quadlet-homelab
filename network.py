#!/usr/bin/env python3
"""The tailnet as part of the project: Tailscale or Headscale beside tsdproxy, or none at all (local only).

One choice, kept in `~/.config/quadlet-homelab/network.json`:

    local       no tailnet. The apps are reached on the LAN port, tsdproxy is stopped.
    tailscale   the host runs Tailscale (a host package: it has to be the host on the network, rule 20) and
                tsdproxy gives each app a name on the tailnet.
    headscale   the same, but the control server is Headscale, which the project runs as an app: your own
                network, no account at a third party. The host's Tailscale client signs in to it (`--login-server`)
                and tsdproxy points its `controlUrl` at it.

This module is the logic: reading the state, and the steps of a switch. What touches the world goes through
`ctx` (commands, the engine's own helpers), so the selftest runs against fakes. `install.py` builds the real
`ctx` and runs the steps (`qh --network MODE`), the store shows the state and starts the same command.

    python3 network.py --selftest
"""

import json
import re
import shutil
import sys
from pathlib import Path

import tspolicy

MODES = ("local", "tailscale", "headscale")
HEADSCALE_URL_PORT = 8093            # the port apps/headscale publishes
LABEL = re.compile(r"[a-z0-9]([a-z0-9-]{0,30}[a-z0-9])?")
INSTALL_SCRIPT = Path(__file__).resolve().parent / "install-tailscale.sh"
TS_COMMANDS = {
    "install": ["bash '%s'   # shows each command and asks first; transactional-update + reboot on an immutable host" % INSTALL_SCRIPT],
    "service": ["sudo systemctl enable --now tailscaled"],
    "operator": ["sudo tailscale set --operator=$USER      # once: lets the store sign the host in, without root"],
}


def config_file(home):
    return Path(home) / ".config/quadlet-homelab/network.json"


def load(home):
    """{mode, server_url, tailnet}; `tailscale` is what a host that never chose has always done."""
    try:
        d = json.loads(config_file(home).read_text())
    except (OSError, ValueError):
        d = {}
    d = d if isinstance(d, dict) else {}
    return {"mode": d.get("mode") if d.get("mode") in MODES else "tailscale",
            "server_url": d.get("server_url") or "", "tailnet": d.get("tailnet") or "",
            "services": d.get("services") is True and d.get("mode", "tailscale") == "tailscale",
            "chosen": d.get("mode") in MODES}


def save(home, cfg):
    f = config_file(home)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({k: cfg[k] for k in ("mode", "server_url", "tailnet", "services") if k in cfg}, indent=2) + "\n")


def check(mode, server_url="", tailnet=""):
    """Errors in what the form sent, as a list."""
    erros = []
    if mode not in MODES:
        erros.append(f"mode is one of: {', '.join(MODES)}")
    if server_url and not re.fullmatch(r"https?://[A-Za-z0-9.\-]+(:\d+)?(/[A-Za-z0-9._~/\-]*)?", server_url):
        erros.append("server_url is an http(s) address, like http://192.168.1.10:8093")
    if tailnet and not LABEL.fullmatch(tailnet):
        erros.append("tailnet is a name of lowercase letters, digits and -, up to 32")
    if mode == "headscale" and not tailnet:
        erros.append("a Headscale network needs a name (the apps' names on it)")
    return erros


def tailscale_bin(env):
    return env.get("QH_TAILSCALE") or shutil.which("tailscale")


def tailscale_state(ctx):
    """{installed, active, backend, ip, domain, operator} of the host's Tailscale client."""
    saida = {"installed": False, "active": False, "backend": None, "ip": None, "domain": None, "operator": False, "tags": [], "node_id": None}
    binario = ctx["tailscale_bin"]()
    if not binario:
        return saida
    saida["installed"] = True
    r = ctx["run_read"]([binario, "status", "--json"])
    try:
        d = json.loads(r)
    except (ValueError, TypeError):
        return saida                                 # tailscaled is not answering
    saida["active"] = True
    saida["backend"] = d.get("BackendState")
    ips = (d.get("Self") or {}).get("TailscaleIPs") or d.get("TailscaleIPs") or []
    saida["ip"] = next((i for i in ips if "." in i), None)
    saida["domain"] = (d.get("CurrentTailnet") or {}).get("MagicDNSSuffix") or None
    saida["node_id"] = (d.get("Self") or {}).get("ID") or None
    saida["tags"] = [t for t in ((d.get("Self") or {}).get("Tags") or []) if isinstance(t, str)]
    # `tailscale set --operator` is what lets the user (the store) run `tailscale up` without root; it is
    # recorded in the prefs, and `tailscale debug prefs` shows it
    prefs = ctx["run_read"]([binario, "debug", "prefs"])
    saida["operator"] = bool(re.search(r'"OperatorUser":\s*"[^"]+"', prefs or ""))
    return saida


def state(ctx):
    """Everything the Network screen shows."""
    home, cfg = ctx["home"], load(ctx["home"])
    ts = tailscale_state(ctx)
    return {"mode": cfg["mode"], "chosen": cfg["chosen"], "server_url": cfg["server_url"] or ctx["default_server_url"](),
            "tailnet": cfg["tailnet"] or (ts["domain"] or "").removesuffix(".ts.net"),
            "tailscale": ts,
            "headscale": {"installed": ctx["app_installed"]("headscale"), "active": ctx["unit_active"]("headscale")},
            "tsdproxy": {"installed": ctx["app_installed"]("tsdproxy"), "active": ctx["unit_active"]("tsdproxy"),
                         "authkey": ctx["secret_exists"]("authkey")},
            "services": cfg["services"], "access": ctx["saved_access"](), "commands": TS_COMMANDS}


SERVICE_NAME = re.compile(r"[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?")


def service_entries(apps):
    """[{name, port}] from [(name, host_port)]: one Tailscale Service per web app (the node name it has under tsdproxy,
    the host port its web interface is published on). A name that is not a valid Service name, a repeated one and
    an app with no port are left out, and reported in `skipped`."""
    saida, vistos, ignorados = [], set(), []
    for nome, porta in apps:
        if not (nome and SERVICE_NAME.fullmatch(nome) and str(porta).isdigit() and nome not in vistos):
            ignorados.append(nome or "?")
            continue
        vistos.add(nome)
        saida.append({"name": nome, "port": int(porta)})
    return saida, ignorados


def serve_command(binario, entry, off=False):
    """The `tailscale serve` command that advertises (or clears) the Service of an entry: a Service is `svc:<name>`,
    answered over HTTPS on 443, and forwarded to the port the app publishes on this host."""
    if off:
        return [binario, "serve", "clear", f"svc:{entry['name']}"]
    return [binario, "serve", f"--service=svc:{entry['name']}", "--https=443", f"127.0.0.1:{entry['port']}"]


def policy_snippet(entries, tag):
    """The lines for the tailnet policy file (grants and autoApprovers), once: Services are defined and approved there."""
    tag = tag or "tag:<your-tag>"
    grants = ",\n".join('    {"src": ["autogroup:member"], "dst": ["svc:%s"], "ip": ["tcp:443"]}' % e["name"] for e in entries)
    aprov = ", ".join('"svc:%s": ["%s"]' % (e["name"], tag) for e in entries)
    return '"grants": [\n%s\n],\n"autoApprovers": {"services": {%s}}' % (grants, aprov)


def services_plan(on, apps, ctx):
    """([(description, callable)], [warning], text) to advertise the web apps as Tailscale Services (on) or clear them.

    One node for the host (it carries a tag) instead of one per app; Tailscale only, since Headscale has no Services.
    Defining each Service (name, tcp:443) is a step in the admin page for now: the API call is not validated."""
    home, cfg = ctx["home"], load(ctx["home"])
    if cfg["mode"] != "tailscale":
        return [], ["Services are a Tailscale feature: choose the Tailscale network first (Headscale and local-only have none)."], ""
    ts = tailscale_state(ctx)
    entries, ignorados = service_entries(ctx["service_apps"]())
    binario = ctx["tailscale_bin"]()
    steps, avisos, texto = [], [], ""
    if not ts["installed"] or not ts["active"]:
        return [], ["Tailscale is not running on this host: install it and sign in first."], ""
    if not entries:
        avisos.append("No installed app has a web interface on the tailnet to advertise.")
    if on:
        if not ts["tags"]:
            avisos.append("This host has no tag: a Service host must be a tagged node (`sudo tailscale up --advertise-tags=tag:NAME`, "
                          "with the tag in tagOwners of the policy).")
        if not ts["operator"]:
            avisos += ["Let the store run `tailscale serve` without root (once):"] + TS_COMMANDS["operator"]
        for e in entries:
            steps.append((f"advertise svc:{e['name']} -> 127.0.0.1:{e['port']}", lambda e=e: ctx["run"](serve_command(binario, e))))
        steps.append(("remember: Services on", lambda: save(home, {**cfg, "services": True})))
        texto = policy_snippet(entries, ts["tags"][0] if ts["tags"] else "")
        avisos.append("Define each Service in the admin (Services -> Define Service: name as listed, port tcp:443) and add the lines "
                      "below to the policy file. An app already served by tsdproxy under the same name keeps both: stop tsdproxy, or its node, once the Service answers.")
    else:
        for e in entries:
            steps.append((f"clear svc:{e['name']}", lambda e=e: ctx["run"](serve_command(binario, e, off=True))))
        steps.append(("remember: Services off", lambda: save(home, {**cfg, "services": False})))
    if on and ctx.get("approve"):
        # The host approved through the API, for when autoApprovers does not match it (needs the services + devices:core scopes).
        cliente = ctx["policy_client"]()
        if cliente is None:
            avisos.append("--approve needs QH_TS_CLIENT_ID and QH_TS_CLIENT_SECRET (a trust credential with the services and devices:core scopes).")
        elif not ts.get("node_id"):
            avisos.append("--approve: the node id of this host is not in `tailscale status`.")
        else:
            for e in entries:
                steps.append((f"approve this host for svc:{e['name']} (API)", lambda e=e: tspolicy.approve(cliente, e["name"], ts["node_id"])))
    if ctx.get("policy"):
        # The policy file edited through the API (tspolicy): the diff is real (the file is read now), the write is a step.
        cliente = ctx["policy_client"]()
        if cliente is None:
            avisos.append("--policy needs QH_TS_CLIENT_ID and QH_TS_CLIENT_SECRET (a trust credential with the policy_file scope).")
        else:
            try:
                dif, aplicar = tspolicy.plan(entries, ts["tags"][0] if ts["tags"] else "", cliente, ctx["backup_dir"], on)
            except tspolicy.PolicyError as e:
                avisos.append(f"policy file: {e}")
            else:
                texto = dif or "policy file: nothing to change."
                if on:
                    avisos = [a for a in avisos if not a.startswith("Define each Service")]
                    avisos.append("Define each Service in the admin (Services -> Define Service: name as listed, port tcp:443): "
                                  "the policy lines below are written by this command.")
                steps.append(("write the policy file (backup, validate, If-Match)", lambda: ctx["run_policy"](aplicar)))
    if ignorados:
        avisos.append("Left out (no valid name or port): " + ", ".join(ignorados))
    return steps, avisos, texto


def edit_yaml_value(text, path, value):
    """`text` with the scalar at the dotted `path` (two levels deep at most) set to `value`, keeping every
    other line as it was: the config files are the user's, and a YAML round trip would lose their comments."""
    chaves = path.split(".")
    linhas = text.split("\n")
    alvo, nivel, recuo = 0, 0, 0
    for i, l in enumerate(linhas):
        ind = len(l) - len(l.lstrip())
        if not l.strip() or l.lstrip().startswith("#"):
            continue
        if ind == recuo * 2 and re.match(rf"\s*{re.escape(chaves[nivel])}:", l):
            if nivel == len(chaves) - 1:
                linhas[i] = re.sub(r":.*$", f": {value}", l, count=1)
                return "\n".join(linhas)
            nivel, recuo = nivel + 1, recuo + 1
    return None


def plan(mode, opts, ctx):
    """([(description, callable)], [warning]) for switching to `mode`; the callables do the work.

    opts: server_url, tailnet. Nothing here runs anything: the steps run only on --apply."""
    home = ctx["home"]
    cfg0 = load(home)
    opts = {"server_url": opts.get("server_url") or cfg0["server_url"] or ctx["default_server_url"](),
            "tailnet": opts.get("tailnet") or cfg0["tailnet"]}
    steps, avisos = [], []
    erros = check(mode, opts["server_url"] if mode == "headscale" else "", opts["tailnet"])
    if erros:
        return [], erros
    ts = tailscale_state(ctx)
    novo = {"mode": mode, "server_url": opts["server_url"] if mode == "headscale" else cfg0["server_url"],
            "tailnet": opts["tailnet"] or cfg0["tailnet"]}
    steps.append((f"save the network choice: {mode}", lambda: save(home, novo)))

    if mode == "local":
        steps.append(("access rule: local (the LAN port, no tailnet name)", lambda: ctx["save_access"]("local")))
        for app in ctx["access_drift"]("local"):
            steps.append((f"update {app} to the new rule", lambda app=app: ctx["engine"]([app, "--update", "--apply"])))
        if ctx["unit_active"]("tsdproxy"):
            steps.append(("stop tsdproxy (not needed without a tailnet)", lambda: ctx["stop_unit"]("tsdproxy")))
        avisos.append("Headscale, if it runs, is left as it is, and so is the host's Tailscale: remove them by hand if you do not want them.")
        return steps, avisos

    # --- a tailnet: the host's client, tsdproxy, and for Headscale the server -------------------------
    if not ts["installed"]:
        avisos += ["Tailscale is not installed on this host. Install it (once), then run this again:"] + TS_COMMANDS["install"]
    elif not ts["active"]:
        avisos += ["tailscaled is not running:"] + TS_COMMANDS["service"]
    elif not ts["operator"]:
        avisos += ["Let the store sign the host in without root (once):"] + TS_COMMANDS["operator"]
    pronto = ts["installed"] and ts["active"]

    if mode == "headscale":
        url, nome = opts["server_url"], opts["tailnet"]
        if not ctx["app_installed"]("headscale"):
            steps.append(("install the Headscale server (the headscale app)", lambda: ctx["engine"](["headscale", "--apply"])))
        steps.append((f"Headscale: server_url {url}, base_domain {".".join((nome, "ts", "net"))}", lambda: ctx["headscale_config"](url, nome)))
        steps.append(("restart Headscale and wait until it answers", lambda: ctx["headscale_restart"]()))
        steps.append(("Headscale: a user and a reusable key for this host and tsdproxy", lambda: ctx["headscale_key"]()))
        if pronto:
            steps.append((f"sign this host in to {url}", lambda: ctx["ts_login"](url, ctx["key"]())))
        steps.append(("tsdproxy: the key as its secret, controlUrl pointing at Headscale, then restart",
                      lambda: ctx["tsdproxy_setup"](url, ctx["key"]())))
        steps.append(("labels: Headscale issues no HTTPS certificate, so tsdproxy serves plain HTTP on the tailnet", lambda: None))
        for app in ctx["tailnet_apps"]():
            steps.append((f"update {app} (its tsdproxy labels)", lambda app=app: ctx["engine"]([app, "--update", "--apply"])))
        avisos.append("Headscale cannot issue HTTPS certificates: the apps are served over HTTP on the tailnet (WireGuard still encrypts it). "
                      "Apps that insist on HTTPS — " + ", ".join(ctx["https_apps"]() or ["none installed"]) + " — need the Tailscale choice.")
    else:
        if pronto:
            if ts["backend"] != "Running":
                steps.append(("sign the host in to Tailscale (a link to open appears below)", lambda: ctx["ts_login"]("", ctx["key"]())))
        steps.append(("tsdproxy: controlUrl on Tailscale's own control plane", lambda: ctx["tsdproxy_control"]("https://controlplane.tailscale.com")))
        if not ctx["app_installed"]("tsdproxy"):
            avisos.append("tsdproxy is not installed: install it from the store (it asks for a reusable Tailscale auth key).")
        elif ctx["unit_active"]("tsdproxy") is False:
            steps.append(("start tsdproxy", lambda: ctx["start_unit"]("tsdproxy")))

    steps.append(("TAILNET for the units (environment.d)", lambda: ctx["write_tailnet"](novo["tailnet"] or ctx["tailnet_from_host"]())))
    if not ctx["saved_access"]() or ctx["saved_access"]() == "local":
        steps.append(("access rule: tailnet (apps get their names)", lambda: ctx["save_access"]("tailnet")))
    return steps, avisos


def selftest():
    import tempfile
    DOM = ".".join(("casa", "ts", "net"))
    assert check("headscale", "http://192.168.1.10:8093", "casa") == []
    assert check("headscale", "ftp://x", "casa") and check("headscale", "http://x", "Casa Nova") and check("headscale", "http://x", "")
    assert check("nope") and check("tailscale") == [] and check("local") == []
    assert edit_yaml_value("a:\n  b: 1\n  # c: 2\nd: 3\n", "a.b", "9") == "a:\n  b: 9\n  # c: 2\nd: 3\n"
    t = "tailscale:\n  providers:\n    default:\n      authKey: \"\"\n      controlUrl: https://x\n  dataDir: /data/\n"
    assert "controlUrl: http://hs:8093" in edit_yaml_value(t, "tailscale.providers.default.controlUrl", "http://hs:8093")
    assert edit_yaml_value("server_url: http://a\n", "server_url", "http://b") == "server_url: http://b\n"
    assert edit_yaml_value("a: 1\n", "x.y", "2") is None
    chamadas = []
    with tempfile.TemporaryDirectory() as tmp:
        status = json.dumps({"BackendState": "Running", "Self": {"TailscaleIPs": ["100.64.0.1", "fd7a::1"]},
                             "CurrentTailnet": {"MagicDNSSuffix": DOM}})
        ctx = {"home": tmp, "tailscale_bin": lambda: "/bin/tailscale",
               "run_read": lambda cmd: status if cmd[1] == "status" else '{"OperatorUser": "w"}',
               "default_server_url": lambda: "http://192.168.1.10:8093", "app_installed": lambda a: a == "tsdproxy",
               "unit_active": lambda u: u == "tsdproxy", "secret_exists": lambda n: True, "saved_access": lambda: "tailnet",
               "save_access": lambda m: chamadas.append(("access", m)), "access_drift": lambda m: ["memos"],
               "engine": lambda a: chamadas.append(("qh", a)), "stop_unit": lambda u: chamadas.append(("stop", u)),
               "start_unit": lambda u: chamadas.append(("start", u)), "tailnet_apps": lambda: ["memos"], "https_apps": lambda: ["vaultwarden"],
               "headscale_config": lambda u, n: chamadas.append(("hs-config", u, n)), "headscale_restart": lambda: chamadas.append("hs-restart"),
               "headscale_key": lambda: chamadas.append("hs-key"), "key": lambda: "KEY", "ts_login": lambda u, k: chamadas.append(("login", u, k)),
               "tsdproxy_setup": lambda u, k: chamadas.append(("tsd", u, k)), "tsdproxy_control": lambda u: chamadas.append(("control", u)),
               "write_tailnet": lambda n: chamadas.append(("tailnet", n)), "tailnet_from_host": lambda: "fromhost"}
        s = state(ctx)
        assert s["tailscale"] == {"installed": True, "active": True, "backend": "Running", "ip": "100.64.0.1", "domain": DOM, "operator": True, "tags": [], "node_id": None}, s["tailscale"]
        assert s["tailnet"] == "casa" and s["tsdproxy"] == {"installed": True, "active": True, "authkey": True} and s["mode"] == "tailscale" and not s["chosen"]
        # local: the rule, the services that drift, tsdproxy stopped; nothing else is touched
        steps, av = plan("local", {}, ctx)
        for _, fn in steps:
            fn()
        assert chamadas == [("access", "local"), ("qh", ["memos", "--update", "--apply"]), ("stop", "tsdproxy")], chamadas
        assert load(tmp)["mode"] == "local" and load(tmp)["chosen"]
        # headscale: server, config, key, host login, tsdproxy, apps — in that order, with the HTTP/HTTPS warning
        chamadas.clear()
        steps, av = plan("headscale", {"tailnet": "casa"}, ctx)
        assert [d.split(":")[0].split(" (")[0] for d, _ in steps][:3] == ["save the network choice", "install the Headscale server", "Headscale"], [d for d, _ in steps]
        for _, fn in steps:
            fn()
        ordem = [c if isinstance(c, str) else c[0] for c in chamadas]
        assert ordem == ["qh", "hs-config", "hs-restart", "hs-key", "login", "tsd", "qh", "tailnet"], ordem
        assert ("login", "http://192.168.1.10:8093", "KEY") in chamadas and ("tailnet", "casa") in chamadas
        assert any("vaultwarden" in a and "HTTPS" in a for a in av), av
        assert load(tmp) == {"mode": "headscale", "server_url": "http://192.168.1.10:8093", "tailnet": "casa", "services": False, "chosen": True}
        # tailscale on a host that is not ready: it says what to run, and does the part that does not need it
        ctx["tailscale_bin"] = lambda: None
        steps, av = plan("tailscale", {"tailnet": "casa"}, ctx)
        assert any("transactional-update" in a for a in av) and not any(d.startswith("sign the host in") for d, _ in steps)
        save(tmp, {"mode": "tailscale", "server_url": "", "tailnet": ""})
        assert plan("headscale", {"server_url": "http://x:1"}, ctx)[0] == [], "a Headscale network needs a name"
        # Services: names and ports from the apps, the commands, the policy lines, and what is refused
        e, ign = service_entries([("memos", "5230"), ("Bad Name", "1"), ("memos", "9"), ("sem-porta", ""), ("grafana", 3000)])
        assert e == [{"name": "memos", "port": 5230}, {"name": "grafana", "port": 3000}] and len(ign) == 3, (e, ign)
        assert serve_command("/bin/ts", e[0]) == ["/bin/ts", "serve", "--service=svc:memos", "--https=443", "127.0.0.1:5230"]
        assert serve_command("/bin/ts", e[0], off=True) == ["/bin/ts", "serve", "clear", "svc:memos"]
        assert '"svc:memos": ["tag:x"]' in policy_snippet(e, "tag:x") and "tag:<your-tag>" in policy_snippet(e, "")
        ran = []
        tagged = json.dumps({"BackendState": "Running", "Self": {"TailscaleIPs": ["100.64.0.1"], "Tags": ["tag:srv"]}, "CurrentTailnet": {"MagicDNSSuffix": DOM}})
        ctx.update({"tailscale_bin": lambda: "/bin/ts", "run": lambda cmd: ran.append(cmd), "service_apps": lambda: [("memos", "5230")],
                    "run_read": lambda cmd: tagged if cmd[1] == "status" else '{"OperatorUser": "w"}'})
        save(tmp, {"mode": "headscale", "server_url": "", "tailnet": "casa"})
        assert services_plan(True, [], ctx)[0] == [], "Headscale has no Services"
        save(tmp, {"mode": "tailscale", "server_url": "", "tailnet": "casa"})
        steps, av, txt = services_plan(True, [], ctx)
        for _, fn in steps:
            fn()
        assert ran == [["/bin/ts", "serve", "--service=svc:memos", "--https=443", "127.0.0.1:5230"]] and load(tmp)["services"] is True
        assert '"svc:memos": ["tag:srv"]' in txt and not any("no tag" in a for a in av), av
        assert state(ctx)["services"] is True
        ran.clear()
        for _, fn in services_plan(False, [], ctx)[0]:
            fn()
        assert ran == [["/bin/ts", "serve", "clear", "svc:memos"]] and load(tmp)["services"] is False
        ctx["run_read"] = lambda cmd: status if cmd[1] == "status" else '{"OperatorUser": "w"}'
        assert any("no tag" in a for a in services_plan(True, [], ctx)[1]), "a host with no tag is told so"
        # --approve: one API step per Service, with this host's node id; no credential, only a warning
        ctx["run_read"] = lambda cmd: tagged.replace('"Tags"', '"ID": "nXYZ", "Tags"') if cmd[1] == "status" else '{"OperatorUser": "w"}'
        ctx["approve"], ctx["policy_client"] = True, lambda: None
        steps, av, _ = services_plan(True, [], ctx)
        assert len(steps) == 2 and any("QH_TS_CLIENT_ID" in a for a in av)
        chamadas = []
        ctx["policy_client"] = lambda: "cliente"
        orig, tspolicy.approve = tspolicy.approve, lambda c, n, i: chamadas.append((c, n, i))
        try:
            for _, fn in services_plan(True, [], ctx)[0]:
                fn()
        finally:
            tspolicy.approve = orig
        assert chamadas == [("cliente", "memos", "nXYZ")], chamadas
    print("network selftest: ok")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else print(__doc__)
