#!/usr/bin/env python3
"""Agents in a microVM of their own: the kits (`sandboxes/<kit>/`), the units of one sandbox, and its life.

A kit is a folder with `sandbox.json` (the agent, its pinned version, the base image, what it runs, what it needs) and a
`Containerfile` that builds the image. A sandbox is one run of a kit: a container under the `krun` OCI handler (libkrun: its own kernel,
rootless), with a folder of its own as the workspace (or a folder of yours, handed over on purpose) and the agent's credential
as a Podman secret, never a file in the folder.

It is a function of its own and not an app of the catalog: a microVM takes no `podman exec`, so the catalog's `HealthCmd` cannot run
in it (measured 2026-12-12); the unit says so with `# check: ignore health`. The console is `podman attach`.

The units are written to `~/.config/containers/systemd/sandbox/`, the volumes live under `~/.config/containers/volumes/sandbox-<name>/`
and the record of what exists is `~/.config/quadlet-homelab/sandboxes.json`. `install.py` runs it (`qh --sandbox VERB NAME`), the
store will show the same.

    python3 sandbox.py --selftest
"""

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KITS = ROOT / "sandboxes"
NAME = re.compile(r"[a-z0-9]([a-z0-9-]{0,28}[a-z0-9])?")
KIT_NAME = re.compile(r"[a-z0-9]([a-z0-9-]{0,28}[a-z0-9])?")
ENV_NAME = re.compile(r"[A-Z][A-Z0-9_]{1,63}")
VERSION = re.compile(r"\d+\.\d+\.\d+")
HOST = re.compile(r"(\*\.)?[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+")
HANDLER = "run.oci.handler=krun"
VERBS = ("create", "start", "stop", "rm", "ls", "attach", "credential", "allow")
# A workspace handed over from the host: never the system, never the places that hold the person's secrets.
SYSTEM_PATHS = ("/", "/etc", "/usr", "/bin", "/sbin", "/lib", "/lib64", "/boot", "/dev", "/proc", "/sys", "/var", "/run", "/root", "/opt", "/srv", "/tmp")
NOT_UNDER_HOME = (".config/containers", ".ssh", ".gnupg", ".local/share/containers", ".config/quadlet-homelab")


# -- the kits ----------------------------------------------------------------------------------------------------------

def kit_dir(kit, root=None):
    return (Path(root) if root else KITS) / kit


def validate_kit(folder):
    """What is wrong with a kit folder, as a list. It is the pins that matter (rule 9): the base image has an exact tag and the
    agent an exact version, and the Containerfile builds that same pair."""
    folder = Path(folder)
    erros = []
    arq = folder / "sandbox.json"
    if not KIT_NAME.fullmatch(folder.name):
        erros.append(f"{folder.name}: the folder is a kit name (lower case letters, digits and -)")
    try:
        d = json.loads(arq.read_text())
    except (OSError, ValueError) as e:
        return erros + [f"{folder.name}/sandbox.json: {e}"]
    if not isinstance(d, dict):
        return erros + [f"{folder.name}/sandbox.json is not an object"]
    for chave in ("title", "description", "agent", "base", "user", "workdir", "command", "resources", "credential"):
        if chave not in d:
            erros.append(f"{folder.name}/sandbox.json: `{chave}` is missing")
    desc = d.get("description")
    if not (isinstance(desc, dict) and all(isinstance(desc.get(l), str) and desc[l] for l in ("en", "pt"))):
        erros.append(f"{folder.name}/sandbox.json: `description` needs `en` and `pt`")
    agente = d.get("agent") if isinstance(d.get("agent"), dict) else {}
    if not VERSION.fullmatch(str(agente.get("version", ""))):
        erros.append(f"{folder.name}/sandbox.json: `agent.version` is an exact version (1.2.3), not a range or `latest` (rule 9)")
    base = str(d.get("base", ""))
    tag = base.rpartition(":")[2] if ":" in base.rpartition("/")[2] else ""
    if not tag or tag == "latest" or re.fullmatch(r"\d+", tag):
        erros.append(f"{folder.name}/sandbox.json: `base` needs an exact tag (a floating one like `22` or `latest` moves under the pin, rule 9)")
    user = d.get("user") if isinstance(d.get("user"), dict) else {}
    if not (isinstance(user.get("uid"), int) and user["uid"] > 0 and str(user.get("home", "")).startswith("/")):
        erros.append(f"{folder.name}/sandbox.json: `user` has a `uid` above 0 and an absolute `home`")
    cmd = d.get("command")
    if not (isinstance(cmd, list) and cmd and all(isinstance(x, str) and x for x in cmd)):
        erros.append(f"{folder.name}/sandbox.json: `command` is a list of words")
    rec = d.get("resources") if isinstance(d.get("resources"), dict) else {}
    if not all(isinstance(rec.get(k), int) and rec[k] > 0 for k in ("cpus", "ram_mib")):
        erros.append(f"{folder.name}/sandbox.json: `resources` has `cpus` and `ram_mib`, whole numbers")
    cred = d.get("credential") if isinstance(d.get("credential"), dict) else {}
    envs = cred.get("envs")
    if not (isinstance(envs, list) and envs and all(isinstance(x, str) and ENV_NAME.fullmatch(x) for x in envs) and cred.get("default") in (envs or [])):
        erros.append(f"{folder.name}/sandbox.json: `credential` lists the variable names it takes (`envs`) and which is the `default`")
    for k, v in (d.get("env") or {}).items():
        if not ENV_NAME.fullmatch(str(k)) or not isinstance(v, str) or "\n" in v:
            erros.append(f"{folder.name}/sandbox.json: `env.{k}` is not a variable name with a one-line value")
    gw = d.get("gateway") if isinstance(d.get("gateway"), dict) else {}
    img = str(gw.get("image", ""))
    gtag = img.rpartition(":")[2] if ":" in img.rpartition("/")[2] else ""
    if not gtag or gtag == "latest" or re.fullmatch(r"\d+", gtag):
        erros.append(f"{folder.name}/sandbox.json: `gateway.image` needs an exact tag (rule 9)")
    if not re.fullmatch(r"[a-z0-9.-]+:\d+", str(gw.get("upstream", ""))):
        erros.append(f"{folder.name}/sandbox.json: `gateway.upstream` is host:port of the model API")
    if not (isinstance(gw.get("dns"), list) and gw["dns"] and all(isinstance(x, str) and re.fullmatch(r"[0-9a-fA-F:.]+", x) for x in gw["dns"])):
        erros.append(f"{folder.name}/sandbox.json: `gateway.dns` lists the resolvers of the gateway (the internal network has none to the outside)")
    modos = gw.get("modes") if isinstance(gw.get("modes"), dict) else {}
    for env_ in (envs or []):
        m = modos.get(env_)
        if not (isinstance(m, dict) and m.get("inject") in ("api-key", "oauth") and ENV_NAME.fullmatch(str(m.get("sandbox_env", "")))):
            erros.append(f"{folder.name}/sandbox.json: `gateway.modes.{env_}` says how it is injected (`inject`: api-key or oauth) and which variable the sandbox gets (`sandbox_env`)")
    eg = d.get("egress") if isinstance(d.get("egress"), dict) else {}
    for chave in ("default", "login"):
        lista = eg.get(chave)
        if not (isinstance(lista, list) and all(isinstance(x, str) and HOST.fullmatch(x) for x in lista)):
            erros.append(f"{folder.name}/sandbox.json: `egress.{chave}` is a list of host names (`host` or `*.suffix`)")
    cf = folder / "Containerfile"
    if not cf.is_file():
        erros.append(f"{folder.name}: no Containerfile")
    else:
        texto = cf.read_text()
        if base and f"FROM {base}" not in texto:
            erros.append(f"{folder.name}/Containerfile does not start `FROM {base}` (the `base` of sandbox.json)")
        if agente.get("package") and agente.get("version") and f"{agente['package']}@{agente['version']}" not in texto:
            erros.append(f"{folder.name}/Containerfile does not install {agente['package']}@{agente['version']} (the `agent` of sandbox.json)")
    return erros


def load_kit(kit, root=None):
    """The kit's sandbox.json, validated; ValueError with what is wrong."""
    if not KIT_NAME.fullmatch(kit or ""):
        raise ValueError(f"not a kit name: {kit!r}")
    pasta = kit_dir(kit, root)
    erros = validate_kit(pasta)
    if erros:
        raise ValueError("; ".join(erros))
    return json.loads((pasta / "sandbox.json").read_text())


def kits(root=None):
    base = Path(root) if root else KITS
    return sorted(p.name for p in base.iterdir() if p.is_dir() and (p / "sandbox.json").is_file()) if base.is_dir() else []


# -- names and folders -------------------------------------------------------------------------------------------------

def check_name(nome):
    if not NAME.fullmatch(nome or ""):
        return "a sandbox name is lower case letters, digits and -, up to 30 (it names its units and its folders)"
    return None


def check_workspace(caminho, home):
    """Why a folder cannot be handed to a sandbox, or None. It is read-write for an agent that runs commands: the checks keep out the
    system, the places holding secrets, and a path the Quadlet line would cut (a space, a colon)."""
    if not caminho or not os.path.isabs(caminho):
        return "the workspace is an absolute path"
    if any(c.isspace() or c in ':"\'\\$' for c in caminho):
        return "the workspace path has a space or a character a Quadlet line cannot carry (: \" ' \\ $)"
    real = os.path.realpath(caminho)
    if not os.path.isdir(real):
        return f"{caminho} is not a folder that exists"
    if real in SYSTEM_PATHS or any(real == p or real.startswith(p + "/") for p in SYSTEM_PATHS if p not in ("/", "/tmp", "/opt", "/srv", "/var", "/run")):
        return f"{caminho} is part of the system: hand over a folder of yours"
    h = os.path.realpath(str(home))
    if real == h:
        return "the whole home folder is not a workspace: pick the project's folder"
    if real == "/" or (real.startswith(h + "/") is False and h.startswith(real + "/")):
        return "a folder that holds your home is not a workspace"
    for p in NOT_UNDER_HOME:
        alvo = os.path.join(h, p)
        if real == alvo or real.startswith(alvo + "/") or alvo.startswith(real + "/"):
            return f"{caminho} holds or is part of ~/{p}, where the host keeps its secrets: pick another folder"
    return None


def secret_name(kit, env):
    return f"sandbox-{kit}-{env.lower().replace('_', '-')}"


def paths(home, nome):
    home = Path(home)
    return {
        "units": home / ".config/containers/systemd/sandbox",
        "container": home / ".config/containers/systemd/sandbox" / f"sandbox-{nome}.container",
        "network": home / ".config/containers/systemd/sandbox" / f"sandbox-{nome}-net.network",
        "gateway": home / ".config/containers/systemd/sandbox" / f"sandbox-{nome}-gw.container",
        "env": home / ".config/containers/env" / f"sandbox-{nome}.env",
        "gateway_env": home / ".config/containers/env" / f"sandbox-{nome}-gw.env",
        "volumes": home / ".config/containers/volumes" / f"sandbox-{nome}",
        "egress": home / ".config/containers/volumes" / f"sandbox-{nome}" / "gateway/egress.txt",
        "gateway_code": home / ".config/containers/volumes/sandbox-gateway/gateway.py",
        "record": home / ".config/quadlet-homelab/sandboxes.json",
    }


def token_secret(nome):
    return f"sandbox-{nome}-token"


def new_token():
    """The key the sandbox presents to the gateway: it has the shape of an API key (the agent may refuse an odd one) and is worth nothing elsewhere."""
    import secrets
    return "sk-ant-api03-" + secrets.token_hex(24)


def egress_for(d, login, extra=()):
    """The hosts the gateway lets a tunnel reach: the kit's default, the Anthropic ones when the person signs in inside (they have to reach the
    login and the API themselves), and what was asked for. Order kept, no repeats."""
    vistos, saida = set(), []
    for h in [*d["egress"]["default"], *(d["egress"]["login"] if login else []), *extra]:
        if h not in vistos:
            vistos.add(h)
            saida.append(h)
    return saida


# -- the units -----------------------------------------------------------------------------------------------------------

def render_build(kit, d):
    """The `.build` unit of the kit's image: one per kit, shared by its sandboxes."""
    return f"""[Unit]
Description=Sandbox image of the kit {kit} ({d['title']} {d['agent']['version']})

[Build]
ImageTag=localhost/sandbox-{kit}:{d['agent']['version']}
File=%h/.config/containers/volumes/sandbox-kit-{kit}/build/Containerfile
SetWorkingDirectory=%h/.config/containers/volumes/sandbox-kit-{kit}/build

[Service]
TimeoutStartSec=1800
"""


def render_network(nome):
    """The sandbox's network: no route out. The gateway is on it and on the host's."""
    return f"""[Unit]
Description=Network of the sandbox {nome}: no route out, the gateway is the way

[Network]
NetworkName=sandbox-{nome}-net
Internal=true
"""


def render_gateway(nome, kit, d, inject_secret=None):
    """The gateway's unit: on the sandbox's network and on the host's (`podman`), reads its code and its list of hosts read-only, holds the real
    credential (inject mode) and the sandbox's token as secrets of its own. It is an ordinary container, so it has the health probe the catalog asks."""
    gw = d["gateway"]
    segredos = f"Secret={token_secret(nome)},type=env,target=GATEWAY_TOKEN\n" if inject_secret else ""
    if inject_secret:
        segredos += f"Secret={inject_secret},type=env,target=GATEWAY_CREDENTIAL\n"
    return f"""[Unit]
Description=Gateway of the sandbox {nome} (the model API with the credential put in, tunnels to the allowed hosts)

[Container]
Image={gw['image']}
ContainerName=sandbox-{nome}-gw
Exec=python /gateway.py

Network=sandbox-{nome}-net.network
Network=podman

EnvironmentFile=%h/.config/containers/env/sandbox-{nome}-gw.env
{segredos}
Volume=%h/.config/containers/volumes/sandbox-gateway/gateway.py:/gateway.py:ro,z
Volume=%h/.config/containers/volumes/sandbox-{nome}/gateway/egress.txt:/etc/gateway/egress.txt:ro,Z
User=1000:1000

ReadOnly=true
Tmpfs=/tmp:size=16M
DropCapability=ALL
PidsLimit=256
NoNewPrivileges=true

HealthCmd=CMD-SHELL python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/healthz', timeout=3)"
HealthInterval=30s
HealthTimeout=10s
HealthRetries=3
HealthStartPeriod=10s
HealthOnFailure=kill
Notify=healthy

[Service]
Restart=always
TimeoutStartSec=60
"""


def render_gateway_env(d, login, cred_env):
    modo = "none" if login else d["gateway"]["modes"][cred_env]["inject"]
    return (f"GATEWAY_MODE={modo}\nGATEWAY_UPSTREAM={d['gateway']['upstream']}\nGATEWAY_EGRESS=/etc/gateway/egress.txt\nGATEWAY_CONNECT_PORTS=443\n"
            f"GATEWAY_DNS={','.join(d['gateway']['dns'])}\n")


def render_container(nome, kit, d, workspace=None, cpus=None, ram_mib=None, cred_env=None, login=False):
    """The unit of one sandbox: a krun microVM on the network with no way out. The workspace is a folder of the sandbox's own (`work/`) unless
    `workspace` hands over a host folder. In inject mode it holds only the token of its own; with `login` it has no credential and the person
    signs in inside (`/login`), what it is given staying in the agent's own home folder."""
    cpus = cpus or d["resources"]["cpus"]
    ram_mib = ram_mib or d["resources"]["ram_mib"]
    cred_env = cred_env or d["credential"]["default"]
    uid, home_dir = d["user"]["uid"], d["user"]["home"]
    linha_segredo = "" if login else f"Secret={token_secret(nome)},type=env,target={d['gateway']['modes'][cred_env]['sandbox_env']}\n"
    trabalho = f"{workspace}:{d['workdir']}:z" if workspace else f"%h/.config/containers/volumes/sandbox-{nome}/work:{d['workdir']}:Z"
    exec_ = " ".join(d["command"])
    return f"""[Unit]
Description=Sandbox {nome} ({d['title']} {d['agent']['version']}) in a microVM
# check: ignore health a microVM takes no `podman exec`, which is what a health probe runs: it is watched by `qh --sandbox ls`, entered with `podman attach`
Requires=sandbox-{nome}-gw.service
After=sandbox-{nome}-gw.service

[Container]
Image=sandbox-{kit}.build
ContainerName=sandbox-{nome}
Exec={exec_}
PodmanArgs=--tty --interactive

Network=sandbox-{nome}-net.network

EnvironmentFile=%h/.config/containers/env/sandbox-{nome}.env
{linha_segredo}
Volume={trabalho}
Volume=%h/.config/containers/volumes/sandbox-{nome}/home:{home_dir}:Z
WorkingDir={d['workdir']}
UserNS=keep-id:uid={uid},gid={uid}

Annotation={HANDLER}
Annotation=krun.cpus={cpus}
Annotation=krun.ram_mib={ram_mib}

ReadOnly=true
Tmpfs=/tmp:size=512M
DropCapability=ALL
PidsLimit=512
NoNewPrivileges=true

[Service]
Restart=always
TimeoutStartSec=1860
"""


def render_env(nome, d, login=False):
    """The sandbox's variables: the kit's, the way out (the proxy: only tunnels to the allowed hosts), and in inject mode the model API at the gateway."""
    gw = f"sandbox-{nome}-gw"
    proxy = f"http://{gw}:8080"
    linhas = dict(d.get("env") or {})
    linhas.update({"HTTPS_PROXY": proxy, "HTTP_PROXY": proxy, "https_proxy": proxy, "http_proxy": proxy, "NO_PROXY": f"{gw},localhost,127.0.0.1", "no_proxy": f"{gw},localhost,127.0.0.1",
                   "NODE_USE_ENV_PROXY": "1"})
    if not login:
        linhas["ANTHROPIC_BASE_URL"] = f"http://{gw}:8080"
    return "".join(f"{k}={v}\n" for k, v in sorted(linhas.items()))


def render(nome, kit, d, extra_egress=(), inject_secret=None, **kw):
    """{name: text} of the files of one sandbox: the units, the env files and the list of hosts. Pure; `create` writes them. `inject_secret` is the
    Podman secret with the real credential (inject mode); without it the sandbox is in login mode."""
    login = inject_secret is None
    cred_env = kw.get("cred_env") or d["credential"]["default"]
    return {
        f"sandbox-{kit}.build": render_build(kit, d),
        f"sandbox-{nome}.container": render_container(nome, kit, d, login=login, **kw),
        f"sandbox-{nome}-net.network": render_network(nome),
        f"sandbox-{nome}-gw.container": render_gateway(nome, kit, d, inject_secret=inject_secret),
        f"sandbox-{nome}.env": render_env(nome, d, login=login),
        f"sandbox-{nome}-gw.env": render_gateway_env(d, login, cred_env),
        f"sandbox-{nome}.egress": "".join(h + "\n" for h in egress_for(d, login, extra_egress)),
    }


# -- the record ------------------------------------------------------------------------------------------------------------

def load_record(home):
    try:
        d = json.loads(paths(home, "x")["record"].read_text())
    except (OSError, ValueError):
        d = {}
    return d if isinstance(d, dict) else {}


def save_record(home, rec):
    f = paths(home, "x")["record"]
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(rec, indent=2, sort_keys=True) + "\n")


# -- the plans ---------------------------------------------------------------------------------------------------------------

def check_host(host):
    return None if HOST.fullmatch(host or "") else f"{host!r} is not a host name (`host.example` or `*.example`)"


def plan_create(home, nome, kit, workspace=None, cpus=None, ram_mib=None, cred_env=None, root=None, secret_exists=lambda n: False, no_credential=False,
                allow=(), store_secret=None):
    """([(description, fn)], [warnings], [errors]) for creating a sandbox. Nothing is written here; the steps do.

    Two modes. With the kit's credential kept (`qh --sandbox credential`) the sandbox is in INJECT mode: it holds only a token of its own and
    the gateway puts the real credential into the model API requests. Without it (or with `no_credential`) it is in LOGIN mode: the person signs in
    inside and the sign-in lives in the sandbox's home folder; the gateway then only tunnels, to the Anthropic hosts too. Either way the sandbox's
    network has no route out but the gateway, which lets through only the hosts of the egress list."""
    home = Path(home)
    erros = [e for e in (check_name(nome),) if e]
    rec = load_record(home)
    if nome in rec:
        erros.append(f"the sandbox {nome} already exists (qh --sandbox rm {nome})")
    try:
        d = load_kit(kit, root)
    except ValueError as e:
        return [], [], [str(e)]
    if workspace:
        w = check_workspace(workspace, home)
        if w:
            erros.append(w)
    for chave, v, minimo in (("cpus", cpus, 1), ("ram_mib", ram_mib, 512)):
        if v is not None and (not isinstance(v, int) or v < minimo):
            erros.append(f"{chave} is a whole number from {minimo}")
    cred_env = cred_env or d["credential"]["default"]
    if cred_env not in d["credential"]["envs"]:
        erros.append(f"the credential of {kit} is one of: {', '.join(d['credential']['envs'])}")
    erros += [e for e in (check_host(h) for h in allow) if e]
    if erros:
        return [], [], erros
    p = paths(home, nome)
    segredo = secret_name(kit, cred_env)
    inject = not no_credential and secret_exists(segredo)
    login = not inject
    arquivos = render(nome, kit, d, extra_egress=tuple(allow), inject_secret=segredo if inject else None, workspace=workspace, cpus=cpus, ram_mib=ram_mib, cred_env=cred_env)
    avisos = []
    if login:
        avisos.append(f"login mode: no credential in the unit. Attach (`qh --sandbox attach {nome}`), run `claude` and sign in with `/login` (a subscription works, "
                      f"no API key); what it is given stays in the sandbox's own home folder, where the agent can read it. For the key to stay out of the sandbox: "
                      f"`qh --sandbox credential --kit {kit}` first, then create (inject mode)")
    elif d["gateway"]["modes"][cred_env]["inject"] == "oauth":
        avisos.append(f"{cred_env} is a subscription token and the gateway sends it as the agent's own requests would: it works by the same header, but whether Anthropic's terms "
                      "for subscription tokens allow a proxy in front is yours to check; an API key does not have the question")
    if workspace:
        avisos.append(f"{workspace} is handed over read-write and relabelled for the container (:z): the agent can change everything in it, hooks and build files included")
    avisos.append(f"the way out is the gateway: only {', '.join(egress_for(d, login, allow)[:4])}... and the model API (list: {p['egress']}; edit it, `qh --sandbox allow {nome} HOST` adds one)")

    def gravar(destino, texto, modo=0o644):
        destino.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(destino, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, modo)
        with os.fdopen(fd, "w") as fh:
            fh.write(texto)
        os.chmod(destino, modo)

    kit_pasta = Path(home) / ".config/containers/volumes" / f"sandbox-kit-{kit}" / "build/Containerfile"
    passos = [
        (f"mkdir -p {p['volumes']}/{{home,work,gateway}}  (the agent's home, its workspace unless you hand a folder over, and the gateway's list of hosts)",
         lambda: [(p["volumes"] / x).mkdir(parents=True, exist_ok=True) for x in ("home", "work", "gateway")]),
        (f"write {p['units'] / ('sandbox-' + kit + '.build')}  (the image of the kit, shared)", lambda: gravar(p["units"] / f"sandbox-{kit}.build", arquivos[f"sandbox-{kit}.build"])),
        (f"copy sandboxes/{kit}/Containerfile -> {kit_pasta}", lambda: gravar(kit_pasta, (kit_dir(kit, root) / "Containerfile").read_text())),
        (f"copy sandboxes/gateway.py -> {p['gateway_code']}  (shared by every sandbox's gateway, read-only in it)",
         lambda: gravar(p["gateway_code"], ((Path(root) if root else KITS) / "gateway.py").read_text())),
        (f"write {p['network']}  (Internal=true: no route out)", lambda: gravar(p["network"], arquivos[f"sandbox-{nome}-net.network"])),
        (f"write {p['gateway']}", lambda: gravar(p["gateway"], arquivos[f"sandbox-{nome}-gw.container"])),
        (f"write {p['container']}", lambda: gravar(p["container"], arquivos[f"sandbox-{nome}.container"])),
        (f"write {p['egress']}  (the hosts a tunnel may reach, read at each request)", lambda: gravar(p["egress"], arquivos[f"sandbox-{nome}.egress"])),
        (f"write {p['env']} and {p['gateway_env']}  (0600)", lambda: (gravar(p["env"], arquivos[f"sandbox-{nome}.env"], 0o600), gravar(p["gateway_env"], arquivos[f"sandbox-{nome}-gw.env"], 0o600))),
    ]
    if inject:
        passos.append((f"podman secret create {token_secret(nome)}  (the sandbox's own key: worth nothing outside this gateway)",
                       lambda: store_secret(token_secret(nome), new_token()) if store_secret else None))
    passos.append((f"record the sandbox in {p['record']}",
                   lambda: save_record(home, {**load_record(home), nome: {"kit": kit, "workspace": workspace or None, "credential": cred_env, "mode": "inject" if inject else "login",
                                                                          "cpus": cpus or d["resources"]["cpus"], "ram_mib": ram_mib or d["resources"]["ram_mib"],
                                                                          "agent": d["agent"]["version"]}})))
    return passos, avisos, []


def plan_allow(home, nome, host):
    """([(description, fn)], [warnings], [errors]): one more host in the sandbox's list. The gateway reads the file at each request: nothing to restart."""
    home = Path(home)
    erro = check_host(host)
    if erro:
        return [], [], [erro]
    if nome not in load_record(home):
        return [], [], [f"no sandbox called {nome} (qh --sandbox ls)"]
    f = paths(home, nome)["egress"]
    atuais = [l.strip() for l in f.read_text().splitlines()] if f.is_file() else []
    if host in atuais:
        return [], [f"{host} is already on the list"], []

    def juntar():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("".join(l + "\n" for l in [*atuais, host] if l))
    return [(f"add {host} to {f}", juntar)], [f"{host}: a tunnel (CONNECT, port 443) to it and to nothing else of that name; `*.{host}` is a different entry"], []


def plan_remove(home, nome, purge=False, root=None, rmi=None, drop_secret=None):
    """([(description, fn)], [warnings], [errors]) for removing a sandbox; with `purge` its volumes (the work done in it) go too, and the images
    nothing else needs (the kit's, and the gateway's once the last sandbox is gone)."""
    home = Path(home)
    rec = load_record(home)
    if nome not in rec:
        return [], [], [f"no sandbox called {nome} (qh --sandbox ls)"]
    import shutil
    p = paths(home, nome)
    kit = rec[nome].get("kit", "")
    outros = [n for n, r in rec.items() if n != nome and r.get("kit") == kit]
    ultimo = len(rec) == 1
    passos = []
    for chave in ("container", "gateway", "network", "env", "gateway_env"):
        if p[chave].exists():
            passos.append((f"rm {p[chave]}", lambda f=p[chave]: f.unlink()))
    if rec[nome].get("mode") == "inject" and drop_secret:
        passos.append((f"podman secret rm {token_secret(nome)}", lambda: drop_secret(token_secret(nome))))
    if not outros:
        build = p["units"] / f"sandbox-{kit}.build"
        if build.exists():
            passos.append((f"rm {build}  (no other sandbox uses the kit's image)", lambda: build.unlink()))
        pasta_kit = Path(home) / ".config/containers/volumes" / f"sandbox-kit-{kit}"
        if pasta_kit.exists():
            passos.append((f"rm -rf {pasta_kit}  (the Containerfile copy the build read)", lambda: shutil.rmtree(pasta_kit, ignore_errors=True)))
    if ultimo and p["units"].is_dir():
        passos.append((f"rmdir {p['units']}  (empty once the units are gone)", lambda: p["units"].rmdir() if not any(p["units"].iterdir()) else None))
    if ultimo and p["gateway_code"].parent.exists():
        passos.append((f"rm -rf {p['gateway_code'].parent}  (the gateway's code, no sandbox left)", lambda: shutil.rmtree(p["gateway_code"].parent, ignore_errors=True)))
    passos.append((f"forget the sandbox in {p['record']}", lambda: save_record(home, {k: v for k, v in load_record(home).items() if k != nome})))
    avisos = []
    imagens = []
    if not outros:
        try:
            d = load_kit(kit, root)
            imagens.append((f"localhost/sandbox-{kit}:{d['agent']['version']}", "the kit's image, ~1 GB, no other sandbox uses it; the next start builds it again"))
            if ultimo:
                imagens.append((d["gateway"]["image"], "the gateway's image, no sandbox left"))
        except ValueError:
            pass
    for tag, motivo in imagens:
        if purge and rmi:
            passos.append((f"podman rmi {tag}  ({motivo})", lambda t=tag: rmi(t)))
        else:
            avisos.append(f"the image {tag} stays (--purge removes it with the last sandbox that needs it, or `podman rmi`)")
    if purge:
        if p["volumes"].exists():
            passos.append((f"rm -rf {p['volumes']}  (the agent's home and the work done in it)", lambda: shutil.rmtree(p["volumes"], ignore_errors=True)))
    elif p["volumes"].exists():
        avisos.append(f"data kept: {p['volumes']} (--purge deletes it)")
    if rec[nome].get("workspace"):
        avisos.append(f"{rec[nome]['workspace']} is yours and is never deleted; only its SELinux label was changed")
    return passos, avisos, []


# -- selftest ----------------------------------------------------------------------------------------------------------------

def selftest():
    import tempfile
    import shutil
    assert kits() == ["claude"], kits()
    d = load_kit("claude")
    assert validate_kit(KITS / "claude") == []
    # the pins and the gateway/egress fields are checked, not trusted
    with tempfile.TemporaryDirectory() as tmp:
        k = Path(tmp) / "x"
        shutil.copytree(KITS / "claude", k)
        j = json.loads((k / "sandbox.json").read_text())
        j["agent"]["version"] = "latest"
        (k / "sandbox.json").write_text(json.dumps(j))
        assert any("exact version" in e for e in validate_kit(k)), validate_kit(k)
        j["agent"]["version"] = "2.1.346"; j["base"] = "docker.io/library/node:22"
        (k / "sandbox.json").write_text(json.dumps(j))
        assert any("exact tag" in e for e in validate_kit(k))
        j["base"] = d["base"]; j["gateway"]["image"] = "docker.io/library/python:3"
        (k / "sandbox.json").write_text(json.dumps(j))
        assert any("gateway.image" in e for e in validate_kit(k))
        j["gateway"]["image"] = d["gateway"]["image"]; j["egress"]["default"] = ["not a host"]
        (k / "sandbox.json").write_text(json.dumps(j))
        assert any("egress.default" in e for e in validate_kit(k))
        j["egress"]["default"] = d["egress"]["default"]; del j["gateway"]["modes"]["CLAUDE_CODE_OAUTH_TOKEN"]
        (k / "sandbox.json").write_text(json.dumps(j))
        assert any("gateway.modes.CLAUDE_CODE_OAUTH_TOKEN" in e for e in validate_kit(k))
        j["gateway"]["modes"] = d["gateway"]["modes"]; j["agent"]["version"] = "9.9.9"
        (k / "sandbox.json").write_text(json.dumps(j))
        assert any("does not install" in e for e in validate_kit(k)), "the Containerfile has to build the pinned pair"
        (k / "Containerfile").unlink()
        assert any("no Containerfile" in e for e in validate_kit(k))
    # names and hosts
    assert check_name("demo") is None and check_name("a-b-1") is None
    for ruim in ("", "Demo", "-a", "a-", "a b", "a/b", "x" * 31, None):
        assert check_name(ruim), ruim
    for bom in ("github.com", "*.github.com", "a.b-c.io"):
        assert check_host(bom) is None, bom
    for ruim in ("github", "a b.com", "-a.com", "http://a.com", "a.com/x", "*", "", "A.COM"):
        assert check_host(ruim), ruim
    # workspaces
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp, "home"); proj = home / "proj"; proj.mkdir(parents=True); (home / ".ssh").mkdir(); (home / ".config/containers").mkdir(parents=True)
        assert check_workspace(str(proj), home) is None
        for ruim, parte in (("rel/path", "absolute"), (str(home / "nao-existe"), "exists"), ("/", "system"), ("/etc", "system"), ("/usr/lib", "system"),
                            (str(home), "whole home"), (str(home / ".ssh"), ".ssh"), (str(home / ".config/containers"), "containers"),
                            (str(proj) + "/a b", "space"), (str(tmp), "holds your home")):
            w = check_workspace(ruim, home)
            assert w and parte in w, (ruim, w)
    # the units, INJECT mode: the sandbox holds a token of its own, the gateway holds the real credential
    arq = render("demo", "claude", d, inject_secret="sandbox-claude-anthropic-api-key")
    u, gw, rede, env, genv, eg = (arq[k] for k in ("sandbox-demo.container", "sandbox-demo-gw.container", "sandbox-demo-net.network", "sandbox-demo.env", "sandbox-demo-gw.env", "sandbox-demo.egress"))
    for linha in ("Image=sandbox-claude.build", "ContainerName=sandbox-demo", "Annotation=run.oci.handler=krun", "Annotation=krun.cpus=2", "Annotation=krun.ram_mib=4096",
                  "PodmanArgs=--tty --interactive", "Exec=tmux new-session -A -s agent", "UserNS=keep-id:uid=1000,gid=1000", "ReadOnly=true", "DropCapability=ALL",
                  "NoNewPrivileges=true", "Restart=always", "Network=sandbox-demo-net.network", "Requires=sandbox-demo-gw.service", "After=sandbox-demo-gw.service",
                  "Secret=sandbox-demo-token,type=env,target=ANTHROPIC_API_KEY", "EnvironmentFile=%h/.config/containers/env/sandbox-demo.env",
                  "Volume=%h/.config/containers/volumes/sandbox-demo/work:/work:Z"):
        assert linha in u, linha
    assert "sandbox-claude-anthropic-api-key" not in u, "the real credential is not in the sandbox's unit"
    assert "# check: ignore health" in u and "AutoUpdate" not in u and "Environment=" not in u.replace("EnvironmentFile=", "")
    assert "Network=podman" not in u, "the sandbox is on the internal network only"
    assert "Internal=true" in rede and "NetworkName=sandbox-demo-net" in rede
    for linha in ("ContainerName=sandbox-demo-gw", "Network=sandbox-demo-net.network", "Network=podman", "Secret=sandbox-demo-token,type=env,target=GATEWAY_TOKEN",
                  "Secret=sandbox-claude-anthropic-api-key,type=env,target=GATEWAY_CREDENTIAL", "Image=docker.io/library/python:3.13.18-slim-trixie", "Exec=python /gateway.py",
                  "gateway.py:/gateway.py:ro,z", "egress.txt:/etc/gateway/egress.txt:ro,Z", "HealthCmd=CMD-SHELL python -c", "HealthOnFailure=kill", "Notify=healthy",
                  "ReadOnly=true", "DropCapability=ALL", "User=1000:1000"):
        assert linha in gw, linha
    assert "GATEWAY_MODE=api-key" in genv and "GATEWAY_UPSTREAM=api.anthropic.com:443" in genv and "GATEWAY_DNS=1.1.1.1,9.9.9.9" in genv and "DNS=" not in gw.replace("GATEWAY_DNS", "")
    assert "ANTHROPIC_BASE_URL=http://sandbox-demo-gw:8080" in env and "HTTPS_PROXY=http://sandbox-demo-gw:8080" in env and "NO_PROXY=sandbox-demo-gw,localhost,127.0.0.1" in env
    assert "DISABLE_AUTOUPDATER=1" in env
    assert "registry.npmjs.org" in eg and "api.anthropic.com" not in eg, "in inject mode the model API goes through the injection, not a tunnel"
    # the units, LOGIN mode: no credential anywhere, the Anthropic hosts tunnel through
    arq = render("demo", "claude", d, inject_secret=None)
    assert "Secret=" not in arq["sandbox-demo.container"] and "Secret=" not in arq["sandbox-demo-gw.container"]
    assert "GATEWAY_MODE=none" in arq["sandbox-demo-gw.env"] and "ANTHROPIC_BASE_URL" not in arq["sandbox-demo.env"]
    assert "api.anthropic.com" in arq["sandbox-demo.egress"] and "platform.claude.com" in arq["sandbox-demo.egress"]
    # more: a workspace, the other credential, extra hosts
    arq = render("demo", "claude", d, inject_secret="sandbox-claude-claude-code-oauth-token", extra_egress=("example.org", "github.com"), workspace="/home/x/proj", cpus=4, ram_mib=8192,
                 cred_env="CLAUDE_CODE_OAUTH_TOKEN")
    assert "Volume=/home/x/proj:/work:z" in arq["sandbox-demo.container"] and "krun.cpus=4" in arq["sandbox-demo.container"]
    assert "target=ANTHROPIC_AUTH_TOKEN" in arq["sandbox-demo.container"] and "GATEWAY_MODE=oauth" in arq["sandbox-demo-gw.env"]
    assert arq["sandbox-demo.egress"].splitlines().count("github.com") == 1 and "example.org" in arq["sandbox-demo.egress"], "an extra host is added once"
    assert "ImageTag=localhost/sandbox-claude:2.1.346" in render_build("claude", d)
    assert len(token_secret("demo")) and new_token().startswith("sk-ant-api03-") and len(new_token()) == 13 + 48 and new_token() != new_token()
    # the plans, run on a folder
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp); (home / "proj").mkdir()
        guardados, apagados = {}, []
        passos, avisos, erros = plan_create(home, "demo", "claude")
        assert not erros and any("login mode" in a for a in avisos) and any("the way out is the gateway" in a for a in avisos)
        for desc, fn in passos:
            fn()
        p = paths(home, "demo")
        assert p["container"].is_file() and p["gateway"].is_file() and p["network"].is_file() and p["env"].is_file() and p["gateway_env"].is_file()
        assert oct(p["env"].stat().st_mode & 0o777) == "0o600" and oct(p["gateway_env"].stat().st_mode & 0o777) == "0o600"
        assert p["egress"].is_file() and "registry.npmjs.org" in p["egress"].read_text() and p["gateway_code"].is_file() and "def handle" in p["gateway_code"].read_text()
        assert (p["units"] / "sandbox-claude.build").is_file() and (home / ".config/containers/volumes/sandbox-kit-claude/build/Containerfile").is_file()
        assert (p["volumes"] / "work").is_dir() and (p["volumes"] / "home").is_dir()
        assert "Secret=" not in p["container"].read_text() and load_record(home)["demo"]["mode"] == "login"
        assert plan_create(home, "demo", "claude")[2], "a second create of the same name is refused"
        assert plan_create(home, "outro", "claude", workspace=str(home))[2], "the whole home is refused"
        assert plan_create(home, "x2", "nada")[2] and plan_create(home, "x3", "claude", cred_env="OPENAI_API_KEY")[2] and plan_create(home, "x4", "claude", allow=["nao e host"])[2]
        passos, avisos, erros = plan_create(home, "dois", "claude", workspace=str(home / "proj"), secret_exists=lambda n: True, store_secret=lambda n, v: guardados.update({n: v}),
                                            allow=["example.org"])
        assert not erros and not any("login mode" in a for a in avisos) and any("handed over" in a for a in avisos)
        for desc, fn in passos:
            fn()
        assert "Secret=sandbox-claude-anthropic-api-key,type=env,target=GATEWAY_CREDENTIAL" in paths(home, "dois")["gateway"].read_text()
        assert list(guardados) == ["sandbox-dois-token"] and guardados["sandbox-dois-token"].startswith("sk-ant-api03-")
        assert "example.org" in paths(home, "dois")["egress"].read_text() and load_record(home)["dois"]["mode"] == "inject"
        sem = plan_create(home, "tres", "claude", secret_exists=lambda n: True, no_credential=True)
        assert not sem[2] and any("login mode" in a for a in sem[1]), "--no-credential forces the sign-in inside"
        oauth = plan_create(home, "quatro", "claude", cred_env="CLAUDE_CODE_OAUTH_TOKEN", secret_exists=lambda n: True)
        assert any("subscription token" in a for a in oauth[1])
        # allow: one more host in the list, once
        passos, avisos, erros = plan_allow(home, "dois", "github.io")
        assert not erros
        for desc, fn in passos:
            fn()
        assert "github.io" in paths(home, "dois")["egress"].read_text().splitlines()
        assert plan_allow(home, "dois", "github.io")[0] == [] and plan_allow(home, "dois", "x")[2] and plan_allow(home, "nada", "a.io")[2]
        # removing: the kit's image and the gateway's stay while another sandbox needs them; data stays without --purge
        passos, avisos, erros = plan_remove(home, "demo", drop_secret=apagados.append)
        for desc, fn in passos:
            fn()
        assert not p["container"].exists() and not p["gateway"].exists() and not p["network"].exists() and not p["env"].exists() and not p["gateway_env"].exists()
        assert (p["units"] / "sandbox-claude.build").exists() and p["volumes"].exists() and any("data kept" in a for a in avisos) and apagados == [], "a login-mode sandbox has no token secret"
        assert "demo" not in load_record(home) and "dois" in load_record(home) and p["gateway_code"].exists()
        removidas = []
        passos, avisos, erros = plan_remove(home, "dois", purge=True, rmi=removidas.append, drop_secret=apagados.append)
        assert any("is yours" in a for a in avisos)
        for desc, fn in passos:
            fn()
        assert removidas == ["localhost/sandbox-claude:2.1.346", "docker.io/library/python:3.13.18-slim-trixie"], removidas
        assert apagados == ["sandbox-dois-token"], "an inject-mode sandbox's token secret goes with it"
        assert not (p["units"] / "sandbox-claude.build").exists() and not paths(home, "dois")["volumes"].exists() and (home / "proj").is_dir(), "the handed-over folder is never touched"
        assert not (home / ".config/containers/volumes/sandbox-kit-claude").exists() and not p["gateway_code"].parent.exists(), "the last sandbox takes the shared copies along"
        assert not p["units"].exists(), "and the folder of the units, which is empty by then"
        # the other sandboxes (tres, quatro were only planned): with two of the kit, the first one's purge leaves the images
        for desc, fn in plan_create(home, "a1", "claude")[0] + plan_create(home, "a2", "claude")[0]:
            fn()
        removidas.clear()
        sem_purge = plan_remove(home, "a1", rmi=removidas.append)
        assert not [x for x in sem_purge[0] if "podman rmi" in x[0]] and not removidas
        outro = plan_remove(home, "a1", purge=True, rmi=removidas.append)
        assert not [x for x in outro[0] if "podman rmi" in x[0]], "another sandbox of the kit still needs the image"
        for desc, fn in sem_purge[0]:
            fn()
        ultimo = plan_remove(home, "a2", rmi=removidas.append)
        assert any("image localhost/sandbox-claude" in a and "stays" in a for a in ultimo[1]) and not [x for x in ultimo[0] if "podman rmi" in x[0]]
        assert plan_remove(home, "demo")[2]
    print("sandbox selftest: ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        print(__doc__)
