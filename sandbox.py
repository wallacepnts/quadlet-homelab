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
INJECT = ("api-key", "oauth", "bearer", "goog-key")     # how the gateway puts the real key in: x-api-key; a bearer plus Anthropic's oauth beta; a plain bearer; x-goog-api-key
VERBS = ("create", "start", "stop", "rm", "ls", "attach", "credential", "allow", "pull", "mcp")
ENGINE = KITS / "engine"     # what --engine adds to a kit's image (not a kit: no sandbox.json)
ENGINE_FILES = ("init.sh", "storage.conf", "containers.conf")
ENGINE_GB = 20               # the engine's disk: a sparse file, it takes what is used
# the registries the engine may pull from, added to the sandbox's list (`qh --sandbox allow` adds others)
ENGINE_EGRESS = ("registry-1.docker.io", "auth.docker.io", "production.cloudflare.docker.com", "production.cloudfront.docker.com", "ghcr.io", "pkg-containers.githubusercontent.com",
                 "quay.io", "cdn01.quay.io", "cdn02.quay.io", "cdn03.quay.io")
CLONE_MAX = 2 << 30          # a folder copied into a sandbox: past this it is not a project folder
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
    modelo = d.get("model", True)       # a kit with `"model": false` is a shell: no agent, no model API, no credential; the gateway only tunnels
    if not isinstance(modelo, bool):
        erros.append(f"{folder.name}/sandbox.json: `model` is true or false")
    for chave in ("title", "description", "agent", "base", "user", "workdir", "command", "resources", *(("credential",) if modelo else ())):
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
    if modelo and not (isinstance(envs, list) and envs and all(isinstance(x, str) and ENV_NAME.fullmatch(x) for x in envs) and cred.get("default") in (envs or [])):
        erros.append(f"{folder.name}/sandbox.json: `credential` lists the variable names it takes (`envs`) and which is the `default`")
    for k, v in (d.get("env") or {}).items():
        if not ENV_NAME.fullmatch(str(k)) or not isinstance(v, str) or "\n" in v:
            erros.append(f"{folder.name}/sandbox.json: `env.{k}` is not a variable name with a one-line value")
    gw = d.get("gateway") if isinstance(d.get("gateway"), dict) else {}
    img = str(gw.get("image", ""))
    gtag = img.rpartition(":")[2] if ":" in img.rpartition("/")[2] else ""
    if not gtag or gtag == "latest" or re.fullmatch(r"\d+", gtag):
        erros.append(f"{folder.name}/sandbox.json: `gateway.image` needs an exact tag (rule 9)")
    if modelo and not re.fullmatch(r"[a-z0-9.-]+:\d+", str(gw.get("upstream", ""))):
        erros.append(f"{folder.name}/sandbox.json: `gateway.upstream` is host:port of the model API")
    if not (isinstance(gw.get("dns"), list) and gw["dns"] and all(isinstance(x, str) and re.fullmatch(r"[0-9a-fA-F:.]+", x) for x in gw["dns"])):
        erros.append(f"{folder.name}/sandbox.json: `gateway.dns` lists the resolvers of the gateway (the internal network has none to the outside)")
    modos = gw.get("modes") if isinstance(gw.get("modes"), dict) else {}
    for env_ in (envs or []) if modelo else []:
        m = modos.get(env_)
        if not (isinstance(m, dict) and m.get("inject") in INJECT and ENV_NAME.fullmatch(str(m.get("sandbox_env", "")))):
            erros.append(f"{folder.name}/sandbox.json: `gateway.modes.{env_}` says how it is injected (`inject`: {', '.join(INJECT)}) and which variable the sandbox gets (`sandbox_env`)")
    if modelo and not ENV_NAME.fullmatch(str(gw.get("base_url_env", "ANTHROPIC_BASE_URL"))):
        erros.append(f"{folder.name}/sandbox.json: `gateway.base_url_env` is the variable the agent reads the API's address from")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,16}", str(gw.get("token_prefix", "sk-ant-api03-"))):
        erros.append(f"{folder.name}/sandbox.json: `gateway.token_prefix` is how the sandbox's own key starts (up to 16 characters)")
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
    d = json.loads((pasta / "sandbox.json").read_text())
    d.setdefault("model", True)
    if not d["model"]:
        d["credential"] = {"envs": [], "default": None}
    d["gateway"].setdefault("base_url_env", "ANTHROPIC_BASE_URL")
    d["gateway"].setdefault("token_prefix", "sk-ant-api03-")
    d["agent"].setdefault("cli", "claude")
    d["agent"].setdefault("login", "/login")
    return d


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
        "bridge_code": home / ".config/containers/volumes/sandbox-gateway/mcp_bridge.py",
        "mcp_network": home / ".config/containers/systemd/sandbox" / f"sandbox-{nome}-mcpnet.network",
        "record": home / ".config/quadlet-homelab/sandboxes.json",
    }


def token_secret(nome):
    return f"sandbox-{nome}-token"


def new_token(prefix="sk-ant-api03-"):
    """The key the sandbox presents to the gateway: it has the shape of an API key (the agent may refuse an odd one) and is worth nothing elsewhere."""
    import secrets
    return prefix + secrets.token_hex(24)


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

def image_name(kit, engine=False):
    return f"sandbox-{kit}-engine" if engine else f"sandbox-{kit}"


def engine_containerfile(kit, d, root=None):
    """The kit's Containerfile with the private engine on top (Podman inside the microVM)."""
    pasta = Path(root) / "engine" if root else ENGINE
    return (kit_dir(kit, root) / "Containerfile").read_text() + (pasta / "Containerfile.part").read_text().replace("@USER@", d["user"]["name"])


def render_build(kit, d, engine=False):
    """The `.build` unit of the kit's image: one per kit (and one more for the kit with the engine), shared by its sandboxes."""
    img = image_name(kit, engine)
    return f"""[Unit]
Description=Sandbox image of the kit {kit} ({d['title']} {d['agent']['version']}){' with a private engine' if engine else ''}

[Build]
ImageTag=localhost/{img}:{d['agent']['version']}
File=%h/.config/containers/volumes/sandbox-kit-{kit}{'-engine' if engine else ''}/build/Containerfile
SetWorkingDirectory=%h/.config/containers/volumes/sandbox-kit-{kit}{'-engine' if engine else ''}/build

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


def mcp_key_secret(nome):
    return f"sandbox-{nome}-mcp-key"


def mcp_secret(nome, alias):
    return f"sandbox-{nome}-mcp-{alias}"


def render_gateway(nome, kit, d, inject_secret=None, mcp=None):
    """The gateway's unit: on the sandbox's network and on the host's (`podman`), reads its code and its list of hosts read-only, holds the real
    credential (inject mode) and the sandbox's token as secrets of its own. It is an ordinary container, so it has the health probe the catalog asks."""
    gw = d["gateway"]
    segredos = f"Secret={token_secret(nome)},type=env,target=GATEWAY_TOKEN\n" if inject_secret else ""
    if inject_secret:
        segredos += f"Secret={inject_secret},type=env,target=GATEWAY_CREDENTIAL\n"
    montagem = ""
    if mcp:
        segredos += f"Secret={mcp_key_secret(nome)},type=env,target=GATEWAY_MCP_TOKEN\n"
        segredos += "".join(f"Secret={mcp_secret(nome, a)},type=env,target=MCP_TOKEN_{a.upper().replace('-', '_')}\n" for a, m in sorted(mcp.items()) if m.get("token") and not m.get("stdio"))
        montagem = f"Volume=%h/.config/containers/volumes/sandbox-{nome}/gateway/mcp.json:/etc/gateway/mcp.json:ro,Z\n"
    stdio = sorted(a for a, m in (mcp or {}).items() if m.get("stdio"))
    depende = "".join(f"Requires=sandbox-{nome}-mcp-{a}.service\nAfter=sandbox-{nome}-mcp-{a}.service\n" for a in stdio)
    rede_mcp = f"Network=sandbox-{nome}-mcpnet.network\n" if stdio else ""
    return f"""[Unit]
Description=Gateway of the sandbox {nome} (the model API with the credential put in, tunnels to the allowed hosts)
{depende}
[Container]
Image={gw['image']}
ContainerName=sandbox-{nome}-gw
Exec=python /gateway.py

Network=sandbox-{nome}-net.network
Network=podman
{rede_mcp}
EnvironmentFile=%h/.config/containers/env/sandbox-{nome}-gw.env
{segredos}
Volume=%h/.config/containers/volumes/sandbox-gateway/gateway.py:/gateway.py:ro,z
Volume=%h/.config/containers/volumes/sandbox-{nome}/gateway/egress.txt:/etc/gateway/egress.txt:ro,Z
{montagem}User=1000:1000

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


def render_gateway_env(d, login, cred_env, mcp=None):
    modo = "none" if login or not d["model"] else d["gateway"]["modes"][cred_env]["inject"]
    return (f"GATEWAY_MODE={modo}\nGATEWAY_UPSTREAM={d['gateway'].get('upstream', 'localhost:443')}\nGATEWAY_EGRESS=/etc/gateway/egress.txt\nGATEWAY_CONNECT_PORTS=443\n"
            f"GATEWAY_DNS={','.join(d['gateway']['dns'])}\n" + ("GATEWAY_MCP=/etc/gateway/mcp.json\n" if mcp else ""))


def render_container(nome, kit, d, workspace=None, cpus=None, ram_mib=None, cred_env=None, login=False, engine=False, mcp=None):
    """The unit of one sandbox: a krun microVM on the network with no way out. The workspace is a folder of the sandbox's own (`work/`) unless
    `workspace` hands over a host folder. In inject mode it holds only the token of its own; with `login` it has no credential and the person
    signs in inside (`/login`), what it is given staying in the agent's own home folder."""
    cpus = cpus or d["resources"]["cpus"]
    ram_mib = ram_mib or d["resources"]["ram_mib"]
    cred_env = cred_env or d["credential"]["default"]
    login = login or not d["model"]
    uid, home_dir = d["user"]["uid"], d["user"]["home"]
    linha_segredo = "" if login else f"Secret={token_secret(nome)},type=env,target={d['gateway']['modes'][cred_env]['sandbox_env']}\n"
    if mcp:
        linha_segredo += f"Secret={mcp_key_secret(nome)},type=env,target=SANDBOX_MCP_TOKEN\n"
    trabalho = f"{workspace}:{d['workdir']}:z" if workspace else f"%h/.config/containers/volumes/sandbox-{nome}/work:{d['workdir']}:Z"
    exec_ = " ".join(d["command"])
    # The engine: root inside the microVM only to mount its disk, then the agent's user (the init). newuidmap is setuid, so no NoNewPrivileges, and the
    # inner containers need the default capabilities; the boundary is the microVM.
    if engine:
        motor = f"User=0:0\nEntrypoint=/usr/local/bin/qh-engine-init\nVolume=%h/.config/containers/volumes/sandbox-{nome}/engine:/engine:Z\n"
        endurecer = "ReadOnly=true\nTmpfs=/tmp:size=512M\nAddCapability=SYS_ADMIN\nPidsLimit=2048"
    else:
        motor = ""
        endurecer = "ReadOnly=true\nTmpfs=/tmp:size=512M\nDropCapability=ALL\nPidsLimit=512\nNoNewPrivileges=true"
    return f"""[Unit]
Description=Sandbox {nome} ({d['title']} {d['agent']['version']}) in a microVM
# check: ignore health a microVM takes no `podman exec`, which is what a health probe runs: it is watched by `qh --sandbox ls`, entered with `podman attach`
Requires=sandbox-{nome}-gw.service
After=sandbox-{nome}-gw.service

[Container]
Image={image_name(kit, engine)}.build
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
{motor}
Annotation={HANDLER}
Annotation=krun.cpus={cpus}
Annotation=krun.ram_mib={ram_mib}

{endurecer}

[Service]
Restart=always
TimeoutStartSec={3660 if engine else 1860}
"""


def render_env(nome, d, login=False, engine=False):
    """The sandbox's variables: the kit's, the way out (the proxy: only tunnels to the allowed hosts), and in inject mode the model API at the gateway."""
    gw = f"sandbox-{nome}-gw"
    proxy = f"http://{gw}:8080"
    linhas = dict(d.get("env") or {})
    linhas.update({"HTTPS_PROXY": proxy, "HTTP_PROXY": proxy, "https_proxy": proxy, "http_proxy": proxy, "NO_PROXY": f"{gw},localhost,127.0.0.1", "no_proxy": f"{gw},localhost,127.0.0.1",
                   "NODE_USE_ENV_PROXY": "1"})
    if engine:
        linhas.update({"QH_UID": str(d["user"]["uid"]), "QH_ENGINE_GB": str(ENGINE_GB), "HOME": d["user"]["home"], "XDG_RUNTIME_DIR": "/tmp/run",
                       "TMPDIR": "/var/lib/engine/tmp", "CONTAINERS_STORAGE_CONF": "/etc/containers/qh-storage.conf"})
    if not login:
        linhas[d["gateway"]["base_url_env"]] = f"http://{gw}:8080"
    return "".join(f"{k}={v}\n" for k, v in sorted(linhas.items()))


def render(nome, kit, d, extra_egress=(), inject_secret=None, engine=False, mcp=None, **kw):
    """{name: text} of the files of one sandbox: the units, the env files and the list of hosts. Pure; `create` writes them. `inject_secret` is the
    Podman secret with the real credential (inject mode); without it the sandbox is in login mode."""
    login = inject_secret is None or not d["model"]
    cred_env = kw.get("cred_env") or d["credential"]["default"]
    return {
        f"{image_name(kit, engine)}.build": render_build(kit, d, engine),
        f"sandbox-{nome}.container": render_container(nome, kit, d, login=login, engine=engine, mcp=mcp, **kw),
        f"sandbox-{nome}-net.network": render_network(nome),
        f"sandbox-{nome}-gw.container": render_gateway(nome, kit, d, inject_secret=inject_secret, mcp=mcp),
        f"sandbox-{nome}.env": render_env(nome, d, login=login, engine=engine),
        f"sandbox-{nome}-gw.env": render_gateway_env(d, login, cred_env, mcp=mcp),
        f"sandbox-{nome}.egress": "".join(h + "\n" for h in egress_for(d, login, [*(ENGINE_EGRESS if engine else ()), *extra_egress])),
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
                allow=(), store_secret=None, clone=None, engine=False):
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
    if clone and workspace:
        erros.append("--clone and --workspace are two ways to give a folder: a copy the agent works on, or the folder itself")
    if clone:
        w = check_workspace(clone, home) or clone_size_error(clone)
        if w:
            erros.append(w)
    for chave, v, minimo in (("cpus", cpus, 1), ("ram_mib", ram_mib, 512)):
        if v is not None and (not isinstance(v, int) or v < minimo):
            erros.append(f"{chave} is a whole number from {minimo}")
    cred_env = cred_env or d["credential"]["default"]
    if d["model"] and cred_env not in d["credential"]["envs"]:
        erros.append(f"the credential of {kit} is one of: {', '.join(d['credential']['envs'])}")
    erros += [e for e in (check_host(h) for h in allow) if e]
    if erros:
        return [], [], erros
    p = paths(home, nome)
    segredo = secret_name(kit, cred_env) if d["model"] else None
    inject = bool(d["model"]) and not no_credential and secret_exists(segredo)
    login = not inject
    arquivos = render(nome, kit, d, extra_egress=tuple(allow), inject_secret=segredo if inject else None, workspace=workspace, cpus=cpus, ram_mib=ram_mib, cred_env=cred_env, engine=engine)
    avisos = []
    if not d["model"]:
        avisos.append(f"{d['title']}: no agent and no model API here, only a shell in a microVM whose way out is the gateway's list of hosts")
    elif login:
        avisos.append(f"login mode: no credential in the unit. Attach (`qh --sandbox attach {nome}`), run `{d['agent']['cli']}` and sign in with `{d['agent']['login']}` (an account "
                      f"login may do, no API key); what it is given stays in the sandbox's own home folder, where the agent can read it. For the key to stay out of the sandbox: "
                      f"`qh --sandbox credential --kit {kit}` first, then create (inject mode)")
    elif d["gateway"]["modes"][cred_env]["inject"] == "oauth":
        avisos.append(f"{cred_env} is a subscription token and the gateway sends it as the agent's own requests would: it works by the same header, but whether Anthropic's terms "
                      "for subscription tokens allow a proxy in front is yours to check; an API key does not have the question")
    if workspace:
        avisos.append(f"{workspace} is handed over read-write and relabelled for the container (:z): the agent can change everything in it, hooks and build files included")
    if clone:
        sujo = git_dirty(clone)
        avisos.append(f"{clone} is COPIED into the sandbox ({'a git clone: its commits, not the uncommitted work' if is_git(clone) else 'the folder as it is now'}); the sandbox never sees "
                      f"the original. Bring the agent's work back with `qh --sandbox pull {nome}` (shows what changes first). What is in the copy is readable by the agent: "
                      "a `.env` or a key file in the folder goes with it")
        if sujo:
            avisos.append(f"{clone} has {sujo} uncommitted change(s): they are NOT in the clone (commit them first if the agent should have them)")
    if engine:
        avisos.append(f"a private engine (`docker` is Podman) inside the microVM, with a disk of its own (up to {ENGINE_GB} GiB, sparse); the agent's process starts as its "
                      "user, but the unit keeps the capabilities the engine needs (the boundary is the microVM). Image registries are added to the hosts list: "
                      "what the inner containers may pull from, they may also send to")
    avisos.append(f"the way out is the gateway: only {', '.join(egress_for(d, login, allow)[:4])}... and the model API (list: {p['egress']}; edit it, `qh --sandbox allow {nome} HOST` adds one)")

    def gravar(destino, texto, modo=0o644):
        destino.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(destino, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, modo)
        with os.fdopen(fd, "w") as fh:
            fh.write(texto)
        os.chmod(destino, modo)

    img = image_name(kit, engine)
    kit_pasta = Path(home) / ".config/containers/volumes" / f"sandbox-kit-{kit}{'-engine' if engine else ''}" / "build/Containerfile"
    subpastas = ("home", "work", "gateway", *(("engine",) if engine else ()))
    passos = [
        (f"mkdir -p {p['volumes']}/{{{','.join(subpastas)}}}  (the agent's home, its workspace unless you hand a folder over, the gateway's list of hosts{', the engine disk' if engine else ''})",
         lambda: [(p["volumes"] / x).mkdir(parents=True, exist_ok=True) for x in subpastas]),
        (f"write {p['units'] / (img + '.build')}  (the image of the kit, shared)", lambda: gravar(p["units"] / f"{img}.build", arquivos[f"{img}.build"])),
        (f"write {kit_pasta}" + ("  (the kit's Containerfile plus the engine, and its files)" if engine else f"  (sandboxes/{kit}/Containerfile)"),
         lambda: (gravar(kit_pasta, engine_containerfile(kit, d, root) if engine else (kit_dir(kit, root) / "Containerfile").read_text()),
                  [gravar(kit_pasta.parent / f, ((Path(root) / "engine" if root else ENGINE) / f).read_text()) for f in (ENGINE_FILES if engine else ())])),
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
                       lambda: store_secret(token_secret(nome), new_token(d["gateway"]["token_prefix"])) if store_secret else None))
    info = {}
    if clone:
        info = {"clone": {"source": os.path.realpath(clone), "git": is_git(clone), "base": None}}

        def copiar():
            info["clone"]["base"] = clone_into(clone, p["volumes"] / "work")
        passos.append((f"{'git clone' if is_git(clone) else 'copy'} {clone} -> {p['volumes'] / 'work'}  (the sandbox's workspace: a copy, the original is never mounted)", copiar))
    passos.append((f"record the sandbox in {p['record']}",
                   lambda: save_record(home, {**load_record(home), nome: {"kit": kit, "workspace": workspace or None, "credential": cred_env, "mode": "inject" if inject else "login",
                                                                          "cpus": cpus or d["resources"]["cpus"], "ram_mib": ram_mib or d["resources"]["ram_mib"],
                                                                          "agent": d["agent"]["version"], "engine": bool(engine), **info}})))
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


# -- MCP servers (remote, over HTTP) ------------------------------------------------------------------------------------

MCP_ALIAS = re.compile(r"[a-z0-9]([a-z0-9-]{0,22}[a-z0-9])?")
MCP_TOOL = re.compile(r"[A-Za-z0-9_.-]{1,64}")


MCP_ENV = re.compile(r"[A-Z_][A-Z0-9_]{0,63}")
MCP_WORD = re.compile(r"[A-Za-z0-9_@./:=+,~-]{1,200}")
MCP_IMAGE = re.compile(r"[a-z0-9][a-z0-9._/-]{0,120}(:[A-Za-z0-9._-]{1,100})?(@sha256:[0-9a-f]{64})?")


def check_mcp_stdio(alias, image, command, env_name, tools):
    """The reason a local (stdio) MCP server is refused, or None. The image is pinned (a tag that is not `latest`, or a digest): the unit runs it."""
    base = check_mcp(alias, "https://x.invalid/", tools)
    if base:
        return base
    if not MCP_IMAGE.fullmatch(image or ""):
        return "the image is a name like `mcp/fetch:1.0` or `docker.io/org/server@sha256:...`"
    nome, _, resto = image.partition("@")[0].rpartition("/")[2].partition(":")
    if "@" not in image and (not resto or resto == "latest"):
        return "pin the image: a version tag (not `latest`) or a digest"
    if not command or len(command) > 40 or not all(MCP_WORD.fullmatch(w) for w in command):
        return "the command is the server's own (words of letters, digits and . / : = + , ~ - _ @), as in `mcp-server-fetch` or `uvx some-server`"
    if env_name is not None and not MCP_ENV.fullmatch(env_name):
        return "the variable that carries the server's token is in capitals, like `API_TOKEN`"
    return None


def render_mcp_network(nome):
    """The network the gateway shares with the local MCP servers, and the sandbox does not. Unlike the sandbox's, it has a route out: a server such as
    `fetch` exists to reach the internet for the agent (the same exposure as a remote server: what the agent sends to its tools leaves the machine)."""
    return f"""[Unit]
Description=Network of the local MCP servers of the sandbox {nome}: the gateway reaches them, the sandbox does not

[Network]
NetworkName=sandbox-{nome}-mcpnet
"""


def render_mcp_container(nome, alias, m, token_secret_name=None):
    """The unit of a local (stdio) MCP server: its own image, the bridge (stdlib Python) mounted in, hardened, reachable only from the gateway."""
    st = m["stdio"]
    segredo = f"Secret={token_secret_name},type=env,target={st['env']}\n" if token_secret_name and st.get("env") else ""
    return f"""[Unit]
Description=Local MCP server {alias} of the sandbox {nome} (stdio behind an HTTP bridge, reached by the gateway only)

[Container]
Image={st['image']}
ContainerName=sandbox-{nome}-mcp-{alias}
Entrypoint=python
Exec=/bridge.py -- {' '.join(st['command'])}

Network=sandbox-{nome}-mcpnet.network
{segredo}
Volume=%h/.config/containers/volumes/sandbox-gateway/mcp_bridge.py:/bridge.py:ro,z

ReadOnly=true
Tmpfs=/tmp:size=64M
DropCapability=ALL
PidsLimit=256
NoNewPrivileges=true

HealthCmd=CMD-SHELL python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/healthz', timeout=3)"
HealthInterval=30s
HealthTimeout=10s
HealthRetries=3
HealthStartPeriod=20s
HealthOnFailure=kill
Notify=healthy

[Service]
Restart=always
TimeoutStartSec=90
"""


def check_mcp(alias, url, tools):
    import urllib.parse
    if not MCP_ALIAS.fullmatch(alias or "") or alias == "key":
        return "an MCP server's name is lower case letters, digits and -, up to 24 (`key` is taken)"
    u = urllib.parse.urlsplit(url or "")
    if u.scheme != "https" or not u.hostname or "@" in u.netloc or any(c.isspace() or c in '"\\' for c in url):
        return "an MCP server's address is an https:// URL with no user or password in it (the token goes apart)"
    if tools is not None and (not tools or not all(MCP_TOOL.fullmatch(t) for t in tools)):
        return "the tools are names (letters, digits, _ . -), comma separated"
    return None


def claude_mcp_config(home, nome, mcp, chave):
    """Writes the servers into the Claude Code configuration in the sandbox's home folder; returns a warning when it must not or cannot. The agent
    owns that folder: a link planted there is never followed (the file is replaced, not written through), and a file that does not read is left."""
    import stat
    pasta = paths(home, nome)["volumes"] / "home"
    alvo = pasta / ".claude.json"
    atual = {}
    try:
        fd = os.open(alvo, os.O_RDONLY | os.O_NOFOLLOW)
    except FileNotFoundError:
        fd = None
    except OSError:
        return f"{alvo} is not a plain file (a link?): left alone, add the servers inside the sandbox"
    if fd is not None:
        try:
            with os.fdopen(fd, "r", encoding="utf-8") as fh:
                if not stat.S_ISREG(os.fstat(fh.fileno()).st_mode):
                    raise ValueError
                atual = json.load(fh)
            if not isinstance(atual, dict):
                raise ValueError
        except (ValueError, OSError):
            return f"{alvo} does not read as JSON: left alone, add the servers inside the sandbox"
    servidores = atual.get("mcpServers") if isinstance(atual.get("mcpServers"), dict) else {}
    prefixo = f"http://sandbox-{nome}-gw:8080/mcp/"
    servidores = {k: v for k, v in servidores.items() if not (isinstance(v, dict) and str(v.get("url", "")).startswith(prefixo))}     # ours are rewritten, the person's stay
    for a in sorted(mcp):
        servidores[a] = {"type": "http", "url": prefixo + a, "headers": {"Authorization": f"Bearer {chave}"}}
    atual["mcpServers"] = servidores
    pasta.mkdir(parents=True, exist_ok=True)
    tmp = pasta / f".claude.json.qh-{os.getpid()}"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(atual, fh, indent=2)
    os.replace(tmp, alvo)
    return None


def plan_mcp(home, nome, add=None, remove=None, root=None, store_secret=None, drop_secret=None, read_secret=None, stdio=None):
    """([(description, fn)], [warnings], [errors]) for adding an MCP server (`add` = (alias, url, tools or None, token or "")) or taking one out.
    The server stays outside: the gateway speaks to it with the credential, the sandbox speaks to the gateway with a key of its own.
    A local server is `stdio` = (alias, image, command, env name or None, tools or None, token or ""): it runs in a container of its own that only the
    gateway reaches, and its token goes to that container, not to the gateway."""
    home = Path(home)
    rec = load_record(home)
    r = rec.get(nome)
    if r is None:
        return [], [], [f"no sandbox called {nome} (qh --sandbox ls)"]
    try:
        d = load_kit(r.get("kit"), root)
    except ValueError as e:
        return [], [], [str(e)]
    mcp = dict(r.get("mcp") or {})
    avisos = []
    if stdio:
        alias, imagem, comando, env_nome, tools, token = stdio
        e = check_mcp_stdio(alias, imagem, comando, env_nome, tools) or ("the token is one word" if token and any(c.isspace() for c in token) else None) \
            or ("a token needs the variable that carries it" if token and not env_nome else None)
        if e:
            return [], [], [e]
        antigo = mcp.get(alias)
        url = f"http://sandbox-{nome}-mcp-{alias}:8080/mcp"
        mcp[alias] = {"url": url, "tools": tools, "token": bool(token), "stdio": {"image": imagem, "command": list(comando), "env": env_nome}}
    elif add:
        alias, url, tools, token = add
        e = check_mcp(alias, url, tools) or ("the token is one word" if token and any(c.isspace() for c in token) else None)
        if e:
            return [], [], [e]
        antigo = mcp.get(alias)
        mcp[alias] = {"url": url, "tools": tools, "token": bool(token)}
    else:
        if remove not in mcp:
            return [], [], [f"{nome} has no MCP server called {remove}"]
        antigo = mcp.pop(remove)
        alias, token = remove, ""
    p = paths(home, nome)
    cred_env = r.get("credential") or d["credential"]["default"]
    login = r.get("mode") != "inject"
    inject_secret = None if login else secret_name(r["kit"], cred_env)
    chave_nome = mcp_key_secret(nome)
    chave = (read_secret(chave_nome) if read_secret else None) if r.get("mcp") else None
    passos = []

    def gravar(destino, texto, modo=0o644):
        destino.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(destino, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, modo)
        with os.fdopen(fd, "w") as fh:
            fh.write(texto)
        os.chmod(destino, modo)
    if mcp and not chave:
        chave = new_token("mcp-")
        passos.append((f"podman secret create {chave_nome}  (what the sandbox presents on the gateway's /mcp/)", lambda: store_secret(chave_nome, chave) if store_secret else None))
    if (add or stdio) and token:
        passos.append((f"podman secret create {mcp_secret(nome, alias)}  (the server's credential: " + ("the server's container only)" if stdio else "the gateway's only)"),
                       lambda: store_secret(mcp_secret(nome, alias), token) if store_secret else None))
    if antigo and antigo.get("token") and not ((add or stdio) and token) and drop_secret:
        passos.append((f"podman secret rm {mcp_secret(nome, alias)}", lambda: drop_secret(mcp_secret(nome, alias))))
    mcp_json = p["volumes"] / "gateway/mcp.json"
    passos.append((f"write {mcp_json}  (addresses and allowed tools, no credential)",
                   lambda: gravar(mcp_json, json.dumps({a: {"url": m["url"], "tools": m.get("tools"), **({"stdio": True} if m.get("stdio") else {})} for a, m in sorted(mcp.items())}, indent=2) + "\n")))
    passos.append((f"copy sandboxes/gateway.py -> {p['gateway_code']}", lambda: gravar(p["gateway_code"], ((Path(root) if root else KITS) / "gateway.py").read_text())))
    locais = {a: m for a, m in mcp.items() if m.get("stdio")}
    if locais:
        passos.append((f"copy sandboxes/mcp_bridge.py -> {p['bridge_code']}", lambda: gravar(p["bridge_code"], ((Path(root) if root else KITS) / "mcp_bridge.py").read_text())))
        passos.append((f"write {p['mcp_network']}  (the gateway and the local servers; the sandbox is not on it)", lambda: gravar(p["mcp_network"], render_mcp_network(nome))))
        for a, m in sorted(locais.items()):
            unidade = p["units"] / f"sandbox-{nome}-mcp-{a}.container"
            passos.append((f"write {unidade}", lambda a=a, m=m, unidade=unidade: gravar(unidade, render_mcp_container(nome, a, m, mcp_secret(nome, a) if m.get("token") else None))))
    for a, m in sorted((r.get("mcp") or {}).items()):
        if m.get("stdio") and a not in locais:
            unidade = p["units"] / f"sandbox-{nome}-mcp-{a}.container"
            passos.append((f"rm {unidade}  (the server is out)", lambda unidade=unidade: unidade.unlink(missing_ok=True)))
    if not locais and p["mcp_network"].exists():
        passos.append((f"rm {p['mcp_network']}", lambda: p["mcp_network"].unlink()))
    passos.append((f"write {p['gateway']} and {p['gateway_env']}", lambda: (
        gravar(p["gateway"], render_gateway(nome, r["kit"], d, inject_secret=inject_secret, mcp=mcp)),
        gravar(p["gateway_env"], render_gateway_env(d, login, cred_env, mcp=mcp), 0o600))))
    passos.append((f"write {p['container']}", lambda: gravar(p["container"], render_container(nome, r["kit"], d, workspace=r.get("workspace"), cpus=r.get("cpus"), ram_mib=r.get("ram_mib"),
                                                                                             cred_env=cred_env, login=login, engine=bool(r.get("engine")), mcp=mcp))))
    if not mcp and r.get("mcp") and drop_secret:
        passos.append((f"podman secret rm {chave_nome}", lambda: drop_secret(chave_nome)))
    if d["agent"]["cli"] == "claude" and d["model"]:
        def configurar():
            w = claude_mcp_config(home, nome, mcp, chave)
            if w:
                print(f"  !  {w}")
        passos.append((f"write the servers into {p['volumes'] / 'home/.claude.json'}  (Claude Code's configuration in the sandbox)", configurar))
    elif mcp:
        avisos.append(f"add each server in the agent yourself: http://sandbox-{nome}-gw:8080/mcp/<name>, header `Authorization: Bearer $SANDBOX_MCP_TOKEN` (the variable is in the sandbox)")
    passos.append((f"record it in {p['record']}", lambda: save_record(home, {**load_record(home), nome: {**load_record(home)[nome], "mcp": mcp}})))
    if stdio:
        avisos.append(f"{alias} runs from {imagem} in a container of its own: the sandbox reaches it only through the gateway, but the server itself has a route out, "
                      "and what the agent sends to its tools can leave your machine"
                      + ("" if tools else "; every tool of the server is allowed (--mcp-tools narrows it)"))
    elif add:
        avisos.append(f"the sandbox reaches {url.split('/')[2]} only through the gateway and only on this address; what the agent sends to that server's tools leaves your machine"
                      + ("" if tools else "; every tool of the server is allowed (--mcp-tools narrows it)"))
    avisos.append(f"stop and start the sandbox for the units to take effect: qh --sandbox stop {nome}; qh --sandbox start {nome}")
    return passos, avisos, []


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
    motor = bool(rec[nome].get("engine"))
    outros = [n for n, r in rec.items() if n != nome and r.get("kit") == kit and bool(r.get("engine")) == motor]     # who shares the same image
    img = image_name(kit, motor)
    ultimo = len(rec) == 1
    passos = []
    for chave in ("container", "gateway", "network", "mcp_network", "env", "gateway_env"):
        if p[chave].exists():
            passos.append((f"rm {p[chave]}", lambda f=p[chave]: f.unlink()))
    for a, m in sorted((rec[nome].get("mcp") or {}).items()):
        if m.get("stdio"):
            passos.append((f"rm sandbox-{nome}-mcp-{a}.container", lambda a=a: (p["units"] / f"sandbox-{nome}-mcp-{a}.container").unlink(missing_ok=True)))
    if rec[nome].get("mode") == "inject" and drop_secret:
        passos.append((f"podman secret rm {token_secret(nome)}", lambda: drop_secret(token_secret(nome))))
    if rec[nome].get("mcp") and drop_secret:
        for segredo_mcp in [mcp_key_secret(nome), *(mcp_secret(nome, a) for a, m in sorted(rec[nome]["mcp"].items()) if m.get("token"))]:
            passos.append((f"podman secret rm {segredo_mcp}", lambda n=segredo_mcp: drop_secret(n)))
    if not outros:
        build = p["units"] / f"{img}.build"
        if build.exists():
            passos.append((f"rm {build}  (no other sandbox uses the kit's image)", lambda: build.unlink()))
        pasta_kit = Path(home) / ".config/containers/volumes" / f"sandbox-kit-{kit}{'-engine' if motor else ''}"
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
            imagens.append((f"localhost/{img}:{d['agent']['version']}", "the kit's image, ~1 GB, no other sandbox uses it; the next start builds it again"))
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


# -- clone mode: the agent works on a copy, the work comes back on purpose ----------------------------------------------------------

def _git(args, cwd=None, git_dir=None, timeout=120):
    """Runs git; the environment cannot pull in a config the sandbox wrote (see sanitized_repo)."""
    import subprocess
    cmd = ["git", "--no-pager"] + (["--git-dir", str(git_dir)] if git_dir else []) + list(args)
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0"}
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)


def is_git(pasta):
    return (Path(pasta) / ".git").exists()


def git_dirty(pasta):
    """How many uncommitted changes a git folder has (0 for a folder that is not a repository)."""
    if not is_git(pasta):
        return 0
    r = _git(["status", "--porcelain"], cwd=pasta)
    return len([l for l in r.stdout.splitlines() if l.strip()]) if r.returncode == 0 else 0


def clone_size_error(pasta):
    """A copy is made of the whole folder: refuse one that is not a project (past CLONE_MAX), counting without following links."""
    total, n = 0, 0
    for raiz, dirs, arqs in os.walk(pasta):
        for f in arqs:
            n += 1
            try:
                total += os.lstat(os.path.join(raiz, f)).st_size
            except OSError:
                pass
            if total > CLONE_MAX or n > 400000:
                return f"{pasta} is too big to copy into a sandbox (over {CLONE_MAX >> 30} GiB or 400000 files): pick the project's folder, or hand a folder over with --workspace"
    return None


def clone_into(origem, destino):
    """Copies the folder into the sandbox's workspace. A git repository is cloned (its history, no hooks, no link back to the original); another folder is
    copied as it is. Returns the commit the clone started from (None for a folder that is not a repository)."""
    import shutil
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    if is_git(origem):
        r = _git(["clone", "--no-hardlinks", "--quiet", str(origem), str(destino)], timeout=900)
        if r.returncode != 0:
            raise OSError(f"git clone failed: {r.stderr.strip()[-300:]}")
        _git(["remote", "remove", "origin"], cwd=destino)
        return _git(["rev-parse", "HEAD"], cwd=destino).stdout.strip() or None
    shutil.copytree(origem, destino, symlinks=True, dirs_exist_ok=True)
    return None


def sanitized_repo(work, tmp):
    """A clean copy of what a sandbox's git repository holds (objects, refs, HEAD) in `tmp`, with a config of ours. The sandbox wrote the
    original's `.git/config`, and a config can name programs git runs (core.fsmonitor, core.alternateRefsCommand, hooks): git is never run
    inside the sandbox's folder, only on this copy."""
    import shutil
    work = Path(work)
    tmp = Path(tmp)
    gitdir = work / ".git"
    if not gitdir.is_dir():
        raise OSError(f"{work} has no .git folder")
    ignorar = shutil.ignore_patterns("alternates", "http-alternates")
    shutil.copytree(gitdir / "objects", tmp / "objects", symlinks=True, ignore=ignorar)
    shutil.copytree(gitdir / "refs", tmp / "refs", symlinks=True)
    for nome in ("packed-refs", "HEAD"):
        if (gitdir / nome).is_file() and not (gitdir / nome).is_symlink():
            shutil.copy2(gitdir / nome, tmp / nome)
    (tmp / "config").write_text("[core]\n\trepositoryformatversion = 0\n\tbare = true\n")
    return tmp


def plan_pull(home, nome):
    """([(description, fn)], [info and warnings], [errors]) for bringing a clone sandbox's work back. Nothing is written without applying the steps.

    A git clone: the sandbox's branches are fetched into the ORIGINAL repository as `refs/sandbox/<name>/<branch>` (no working tree is touched, no
    branch of yours moves; merge what you want). A copied folder: files the agent added or changed are copied over the original (deletions are only
    listed). What shows first is what will change."""
    import filecmp
    import shutil
    import tempfile
    home = Path(home)
    rec = load_record(home).get(nome)
    if rec is None:
        return [], [], [f"no sandbox called {nome} (qh --sandbox ls)"]
    c = rec.get("clone")
    if not c:
        return [], [], [f"{nome} was not made with --clone: its workspace is {rec.get('workspace') or 'its own folder'}, there is nothing to pull"]
    work = paths(home, nome)["volumes"] / "work"
    origem = c["source"]
    if not work.is_dir():
        return [], [], [f"{work} is gone"]
    if not os.path.isdir(origem):
        return [], [], [f"the original folder {origem} is gone"]
    info = []
    if c.get("git"):
        base = c.get("base")
        tmp = Path(tempfile.mkdtemp(prefix="qh-pull-"))
        try:
            try:
                limpo = sanitized_repo(work, tmp / "repo")
            except OSError as e:
                return [], [], [str(e)]
            r = _git(["for-each-ref", "--format=%(refname:short) %(objectname)", "refs/heads"], git_dir=limpo)
            ramos = [l.split() for l in r.stdout.splitlines() if l.strip()]
            trazer_ramos = []
            for ramo, sha in ramos:
                faixa = f"{base}..{sha}" if base else sha
                n = _git(["rev-list", "--count", faixa], git_dir=limpo).stdout.strip() or "0"
                if n == "0":
                    continue
                trazer_ramos.append((ramo, sha))
                lista = _git(["log", "--oneline", "--no-decorate", "-n", "8", faixa], git_dir=limpo).stdout.strip().splitlines()
                stat = _git(["diff", "--shortstat", f"{base}..{sha}"] if base else ["show", "--shortstat", "--format=", sha], git_dir=limpo).stdout.strip()
                info.append(f"branch {ramo}: {n} new commit(s){('; ' + stat) if stat else ''}")
                info += [f"      {l}" for l in lista]
                if int(n) > 8:
                    info.append(f"      ... and {int(n) - 8} more")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        if not trazer_ramos:
            return [], ["nothing to bring: the sandbox's branches have no commit beyond where the clone started (what the agent did but did not commit stays in the sandbox: ask it to commit)"], []

        def trazer():
            # a fresh clean copy at the moment of applying; the commits fetched are exactly the ones listed above (by hash), not whatever the agent did since
            tmp2 = Path(tempfile.mkdtemp(prefix="qh-pull-"))
            try:
                limpo2 = sanitized_repo(work, tmp2 / "repo")
                refspecs = [f"+{sha}:refs/sandbox/{nome}/{ramo}" for ramo, sha in trazer_ramos]
                r = _git(["fetch", "--no-tags", "--quiet", str(limpo2), *refspecs], cwd=origem, timeout=900)
                if r.returncode != 0:
                    raise OSError(f"git fetch failed: {r.stderr.strip()[-300:]}")
            finally:
                shutil.rmtree(tmp2, ignore_errors=True)
        info.append(f"the commits go into {origem} as refs/sandbox/{nome}/<branch>: look (`git log refs/sandbox/{nome}/<branch>`), then merge what you want; no branch of yours moves")
        info.append("uncommitted work in the sandbox is not brought: ask the agent to commit it")
        return [(f"git fetch the listed commits into {origem} (refs/sandbox/{nome}/*)", trazer)], info, []
    # a copied folder: compare the trees
    novos, mudados, apagados = [], [], []
    for raiz, dirs, arqs in os.walk(work):
        rel = os.path.relpath(raiz, work)
        for f in arqs:
            a = Path(raiz) / f
            if a.is_symlink():
                continue
            alvo = Path(origem) / rel / f if rel != "." else Path(origem) / f
            relf = os.path.normpath(os.path.join(rel, f))
            if not alvo.exists():
                novos.append(relf)
            elif alvo.is_file() and not filecmp.cmp(a, alvo, shallow=False):
                mudados.append(relf)
    for raiz, dirs, arqs in os.walk(origem):
        rel = os.path.relpath(raiz, origem)
        for f in arqs:
            relf = os.path.normpath(os.path.join(rel, f))
            if not (work / relf).exists() and not (Path(raiz) / f).is_symlink():
                apagados.append(relf)
    if not (novos or mudados or apagados):
        return [], ["nothing to bring: the sandbox's folder is the same as the original"], []
    for rotulo, lista in (("new", novos), ("changed", mudados), ("deleted in the sandbox (NOT deleted in the original)", apagados)):
        if lista:
            info.append(f"{len(lista)} {rotulo}:")
            info += [f"      {x}" for x in sorted(lista)[:15]] + ([f"      ... and {len(lista) - 15} more"] if len(lista) > 15 else [])
    info.append("the files go over the original: anything the agent wrote there (scripts, hooks, build files) runs on your machine the day you run it: read the list")

    def copiar():
        for relf in [*novos, *mudados]:
            src, dst = work / relf, Path(origem) / relf
            real = os.path.realpath(dst.parent)
            if not (real == os.path.realpath(origem) or real.startswith(os.path.realpath(origem) + os.sep)):
                raise OSError(f"{relf} would land outside {origem}")
            dst.parent.mkdir(parents=True, exist_ok=True)
            if dst.is_symlink():
                raise OSError(f"{dst} is a link in the original: not overwritten")
            shutil.copy2(src, dst)
    return [(f"copy {len(novos) + len(mudados)} file(s) from the sandbox over {origem}", copiar)], info, []


# -- selftest ----------------------------------------------------------------------------------------------------------------

def selftest():
    import tempfile
    import shutil
    assert kits() == ["claude", "codex", "gemini", "shell"], kits()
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
    _selftest_clone()
    _selftest_kits()
    _selftest_engine()
    _selftest_mcp()
    print("sandbox selftest: ok")


def _selftest_kits():
    """The other kits: each one's API, how the gateway puts the key in, the shape of the sandbox's own token, and the shell with no model at all."""
    for k in kits():
        assert validate_kit(KITS / k) == [], (k, validate_kit(KITS / k))
    d = load_kit("codex")
    arq = render("demo", "codex", d, inject_secret="sandbox-codex-openai-api-key")
    assert "GATEWAY_MODE=bearer" in arq["sandbox-demo-gw.env"] and "GATEWAY_UPSTREAM=api.openai.com:443" in arq["sandbox-demo-gw.env"]
    assert "OPENAI_BASE_URL=http://sandbox-demo-gw:8080" in arq["sandbox-demo.env"] and "ANTHROPIC_BASE_URL" not in arq["sandbox-demo.env"]
    assert "Secret=sandbox-demo-token,type=env,target=OPENAI_API_KEY" in arq["sandbox-demo.container"] and "ImageTag=localhost/sandbox-codex:0.178.0" in arq["sandbox-codex.build"]
    assert new_token(d["gateway"]["token_prefix"]).startswith("sk-")
    login = render("demo", "codex", d)
    assert "auth.openai.com" in login["sandbox-demo.egress"] and "GATEWAY_MODE=none" in login["sandbox-demo-gw.env"] and "OPENAI_BASE_URL" not in login["sandbox-demo.env"]
    g = load_kit("gemini")
    arq = render("demo", "gemini", g, inject_secret="sandbox-gemini-gemini-api-key")
    assert "GATEWAY_MODE=goog-key" in arq["sandbox-demo-gw.env"] and "GOOGLE_GEMINI_BASE_URL=http://sandbox-demo-gw:8080" in arq["sandbox-demo.env"] and "NO_BROWSER=true" in arq["sandbox-demo.env"]
    assert new_token(g["gateway"]["token_prefix"]).startswith("AIza")
    sh = load_kit("shell")
    assert sh["model"] is False and sh["credential"] == {"envs": [], "default": None}
    arq = render("demo", "shell", sh, inject_secret="x")
    assert "GATEWAY_MODE=none" in arq["sandbox-demo-gw.env"] and "Secret=sandbox-demo-token" not in arq["sandbox-demo.container"] and "BASE_URL" not in arq["sandbox-demo.env"]
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        passos, avisos, erros = plan_create(Path(tmp), "sh", "shell", secret_exists=lambda n: True)
        assert not erros and any("no agent" in a for a in avisos), (avisos, erros)
        for desc, fn in passos:
            fn()
        assert load_record(Path(tmp))["sh"]["mode"] == "login", "a shell has no credential to inject"


def _selftest_mcp():
    """MCP servers: the gateway gets the credential and the mount, the sandbox only its key, the agent's config is written without following a link."""
    import tempfile
    assert check_mcp("gh", "https://api.example.com/mcp/", None) is None
    for ruim in (("GH", "https://x.example", None), ("key", "https://x.example", None), ("a", "http://x.example", None), ("a", "https://u:p@x.example", None), ("a", "https://x.example", ["no space"]), ("a", "https://x.example", [])):
        assert check_mcp(*ruim), ruim
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        cofre = {}
        for desc, fn in plan_create(home, "m", "claude")[0]:
            fn()
        p = paths(home, "m")
        antes = p["egress"].read_text()
        fazer = lambda **kw: plan_mcp(home, "m", store_secret=cofre.__setitem__, drop_secret=cofre.pop, read_secret=cofre.get, **kw)
        (p["volumes"] / "home/.claude.json").write_text(json.dumps({"theme": "x", "mcpServers": {"meu": {"type": "http", "url": "https://mine.example"}}}))
        passos, avisos, erros = fazer(add=("gh", "https://api.example.com/mcp/", ["list_issues"], "tok-github-123"))
        assert not erros, erros
        for desc, fn in passos:
            fn()
        chave = cofre["sandbox-m-mcp-key"]
        gw, ct = p["gateway"].read_text(), p["container"].read_text()
        assert "Secret=sandbox-m-mcp-gh,type=env,target=MCP_TOKEN_GH" in gw and "target=GATEWAY_MCP_TOKEN" in gw and "mcp.json:/etc/gateway/mcp.json:ro,Z" in gw
        assert "target=SANDBOX_MCP_TOKEN" in ct and "mcp-gh" not in ct and "MCP_TOKEN_GH" not in ct, "the server's credential is not in the sandbox's unit"
        assert "tok-github-123" not in gw + ct + (p["volumes"] / "gateway/mcp.json").read_text() + (p["volumes"] / "home/.claude.json").read_text()
        conf = json.loads((p["volumes"] / "home/.claude.json").read_text())
        assert conf["theme"] == "x" and "meu" in conf["mcpServers"] and conf["mcpServers"]["gh"]["headers"]["Authorization"] == f"Bearer {chave}"
        assert p["egress"].read_text() == antes, "hosts added by hand are not rewritten"
        # a second server without credential keeps the same key; removing both takes the secrets away
        for desc, fn in fazer(add=("docs", "https://docs.example.com/mcp", None, ""))[0]:
            fn()
        assert cofre["sandbox-m-mcp-key"] == chave and "MCP_TOKEN_DOCS" not in p["gateway"].read_text()
        for n in ("gh", "docs"):
            for desc, fn in fazer(remove=n)[0]:
                fn()
        assert cofre == {} and "mcp" not in p["gateway"].read_text() and "SANDBOX_MCP_TOKEN" not in p["container"].read_text()
        assert list(json.loads((p["volumes"] / "home/.claude.json").read_text())["mcpServers"]) == ["meu"]
        assert fazer(remove="gh")[2]
        # a link planted by the agent is not written through
        vitima = home / "victim"
        vitima.write_text("intact")
        (p["volumes"] / "home/.claude.json").unlink()
        (p["volumes"] / "home/.claude.json").symlink_to(vitima)
        assert "left alone" in claude_mcp_config(home, "m", {"gh": {}}, "k") and vitima.read_text() == "intact"
        # removal of the sandbox takes the MCP secrets
        for desc, fn in fazer(add=("gh", "https://api.example.com/mcp/", None, "tok-github-123"))[0]:
            if "claude.json" not in desc:
                fn()
        tirados = []
        for desc, fn in plan_remove(home, "m", drop_secret=tirados.append)[0]:
            fn()
        assert sorted(tirados) == ["sandbox-m-mcp-gh", "sandbox-m-mcp-key"], tirados
        for desc, fn in plan_create(home, "m", "claude")[0]:
            fn()
        # a local (stdio) server: a unit of its own on a network the sandbox is not on, its token in that unit and not in the gateway's
        for ruim in (("fetch", "mcp/fetch", ["mcp-server-fetch"], None, None), ("fetch", "mcp/fetch:latest", ["mcp-server-fetch"], None, None),
                     ("fetch", "mcp/fetch:1", [], None, None), ("fetch", "mcp/fetch:1", ["a b;c"], None, None), ("fetch", "mcp/fetch:1", ["x"], "lower", None),
                     ("Fetch", "mcp/fetch:1", ["x"], None, None)):
            assert check_mcp_stdio(*ruim), ruim
        assert check_mcp_stdio("fetch", "docker.io/mcp/fetch@sha256:" + "a" * 64, ["mcp-server-fetch"], "API_TOKEN", ["fetch"]) is None
        assert fazer(stdio=("f", "mcp/fetch:1", ["x"], None, None, "tok"))[2], "a token needs its variable"
        passos, avisos, erros = fazer(stdio=("fetch", "docker.io/mcp/fetch:1.0", ["mcp-server-fetch", "--ignore-robots-txt"], "API_TOKEN", ["fetch"], "tok-local-999"))
        assert not erros, erros
        for desc, fn in passos:
            if "claude.json" not in desc:
                fn()
        un = (p["units"] / "sandbox-m-mcp-fetch.container").read_text()
        gw = p["gateway"].read_text()
        assert "Exec=/bridge.py -- mcp-server-fetch --ignore-robots-txt" in un and "Network=sandbox-m-mcpnet.network" in un and "Image=docker.io/mcp/fetch:1.0" in un
        assert "Secret=sandbox-m-mcp-fetch,type=env,target=API_TOKEN" in un and "DropCapability=ALL" in un and "ReadOnly=true" in un and "mcp_bridge.py:/bridge.py:ro" in un
        assert "Requires=sandbox-m-mcp-fetch.service" in gw and "Network=sandbox-m-mcpnet.network" in gw and "MCP_TOKEN_FETCH" not in gw, "the token never reaches the gateway"
        assert "mcpnet" not in p["container"].read_text() and "mcp-fetch" not in p["container"].read_text(), "the sandbox is not on the servers' network"
        assert "Internal=true" not in p["mcp_network"].read_text() and p["bridge_code"].read_text().startswith("#!/usr/bin/env python3")
        assert json.loads((p["volumes"] / "gateway/mcp.json").read_text())["fetch"] == {"url": "http://sandbox-m-mcp-fetch:8080/mcp", "tools": ["fetch"], "stdio": True}
        assert cofre["sandbox-m-mcp-fetch"] == "tok-local-999"
        assert any("route out" in a for a in avisos)
        for desc, fn in fazer(remove="fetch")[0]:
            if "claude.json" not in desc:
                fn()
        assert not (p["units"] / "sandbox-m-mcp-fetch.container").exists() and not p["mcp_network"].exists() and "sandbox-m-mcp-fetch" not in cofre
        for desc, fn in fazer(stdio=("fetch", "docker.io/mcp/fetch:1.0", ["mcp-server-fetch"], None, None, ""))[0]:
            if "claude.json" not in desc:
                fn()
        tirados = []
        for desc, fn in plan_remove(home, "m", drop_secret=tirados.append)[0]:
            fn()
        assert not (p["units"] / "sandbox-m-mcp-fetch.container").exists() and "sandbox-m-mcp-key" in tirados


def _selftest_engine():
    """--engine: its own image, a disk, the units it needs and only those, and a removal that does not take the plain kit's image along."""
    import tempfile
    d = load_kit("claude")
    arq = render("e", "claude", d, engine=True)
    u = arq["sandbox-e.container"]
    for linha in ("Image=sandbox-claude-engine.build", "User=0:0", "Entrypoint=/usr/local/bin/qh-engine-init", "AddCapability=SYS_ADMIN",
                  "Volume=%h/.config/containers/volumes/sandbox-e/engine:/engine:Z", "ReadOnly=true", "UserNS=keep-id:uid=1000,gid=1000"):
        assert linha in u, linha
    assert "DropCapability" not in u and "NoNewPrivileges" not in u
    assert "QH_UID=1000" in arq["sandbox-e.env"] and "CONTAINERS_STORAGE_CONF=" in arq["sandbox-e.env"] and "registry-1.docker.io" in arq["sandbox-e.egress"]
    assert "ImageTag=localhost/sandbox-claude-engine:2.1.346" in arq["sandbox-claude-engine.build"]
    plano = render("s", "claude", d)
    assert "registry-1.docker.io" not in plano["sandbox-s.egress"] and "DropCapability=ALL" in plano["sandbox-s.container"] and "User=0" not in plano["sandbox-s.container"]
    cf = engine_containerfile("claude", d)
    assert cf.startswith("# Claude Code") and "podman-docker" in cf and "node:100000:65536" in cf and "@USER@" not in cf
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        for nome, motor in (("um", True), ("dois", False)):
            for desc, fn in plan_create(home, nome, "claude", engine=motor)[0]:
                fn()
        ctx = home / ".config/containers/volumes/sandbox-kit-claude-engine/build"
        assert all((ctx / f).is_file() for f in ("Containerfile", *ENGINE_FILES)) and (paths(home, "um")["volumes"] / "engine").is_dir()
        tirados = []
        passos = plan_remove(home, "um", purge=True, rmi=tirados.append)[0]
        for desc, fn in passos:
            fn()
        assert tirados == ["localhost/sandbox-claude-engine:2.1.346"], tirados
        assert not ctx.exists() and (home / ".config/containers/volumes/sandbox-kit-claude/build/Containerfile").is_file()


def _selftest_clone():
    """Clone mode against a real git repository and a plain folder: the copy, the preview, the pull by hash, the hostile config."""
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp) / "home"
        (home / ".config/quadlet-homelab").mkdir(parents=True)
        src = Path(tmp) / "proj"
        src.mkdir()
        g = lambda *a, cwd=src: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()
        g("init", "-q", "-b", "main")
        (src / "a.txt").write_text("one\n")
        g("add", "."); g("commit", "-q", "-m", "first")
        (src / "wip.txt").write_text("not committed\n")
        passos, avisos, erros = plan_create(home, "cl", "claude", clone=str(src))
        assert not erros, erros
        assert any("uncommitted" in a for a in avisos) and any("COPIED" in a for a in avisos), avisos
        assert plan_create(home, "cl2", "claude", clone=str(src), workspace=str(src))[2], "clone and workspace exclude each other"
        for desc, fn in passos:
            fn()
        rec = load_record(home)["cl"]
        work = paths(home, "cl")["volumes"] / "work"
        assert rec["workspace"] is None and rec["clone"]["git"] and rec["clone"]["base"] == g("rev-parse", "HEAD"), rec
        assert (work / "a.txt").read_text() == "one\n" and not (work / "wip.txt").exists(), "uncommitted work is not in the clone"
        assert g("remote", cwd=work) == "", "the clone has no link back to the original"
        assert plan_pull(home, "cl")[1] == ["nothing to bring: the sandbox's branches have no commit beyond where the clone started (what the agent did but did not commit stays in the sandbox: ask it to commit)"]
        # the agent works, and plants a hostile config, hook and alternates
        (work / "b.txt").write_text("two\n")
        g("add", ".", cwd=work); g("commit", "-q", "-m", "agent: add b", cwd=work)
        g("checkout", "-q", "-b", "feature", cwd=work)
        (work / "c.txt").write_text("three\n")
        g("add", ".", cwd=work); g("commit", "-q", "-m", "agent: add c", cwd=work)
        marca = Path(tmp) / "PWNED"
        cfg = work / ".git/config"
        cfg.write_text(cfg.read_text() + f"[core]\n\tfsmonitor = touch {marca}\n\talternateRefsCommand = touch {marca}\n\thooksPath = {tmp}/hooks\n")
        (work / ".git/objects/info").mkdir(exist_ok=True)
        (work / ".git/objects/info/alternates").write_text("/etc\n")
        passos, info, erros = plan_pull(home, "cl")
        assert not erros and len(passos) == 1, (passos, info, erros)
        texto = "\n".join(info)
        assert "branch main: 1 new commit" in texto and "branch feature: 2 new commit" in texto and "agent: add c" in texto, texto
        assert not marca.exists(), "preview: a config written by the sandbox must not run anything"
        assert subprocess.run(["git", "rev-parse", "--verify", "-q", "refs/sandbox/cl/feature"], cwd=src, capture_output=True).returncode != 0, "nothing is written before applying"
        passos[0][1]()
        assert not marca.exists(), "apply: a config written by the sandbox must not run anything"
        assert g("rev-parse", "refs/sandbox/cl/feature") and g("log", "--format=%s", "-1", "refs/sandbox/cl/feature") == "agent: add c"
        assert g("rev-parse", "main") == rec["clone"]["base"] and g("branch", "--show-current") == "main", "no branch of the original moves"
        assert (src / "wip.txt").read_text() == "not committed\n"
        # a plain folder: copy, compare, bring
        plain = Path(tmp) / "plain"
        plain.mkdir()
        (plain / "x.txt").write_text("x\n"); (plain / "y.txt").write_text("y\n")
        passos, avisos, erros = plan_create(home, "pl", "claude", clone=str(plain))
        assert not erros and any("the folder as it is now" in a for a in avisos), (avisos, erros)
        for desc, fn in passos:
            fn()
        w2 = paths(home, "pl")["volumes"] / "work"
        assert (w2 / "x.txt").read_text() == "x\n" and load_record(home)["pl"]["clone"]["git"] is False
        assert plan_pull(home, "pl")[1] == ["nothing to bring: the sandbox's folder is the same as the original"]
        (w2 / "x.txt").write_text("x2\n"); (w2 / "new.txt").write_text("n\n"); (w2 / "y.txt").unlink()
        (w2 / "evil").symlink_to("/etc/passwd")
        passos, info, erros = plan_pull(home, "pl")
        texto = "\n".join(info)
        assert "1 new:" in texto and "new.txt" in texto and "1 changed:" in texto and "1 deleted in the sandbox (NOT deleted" in texto and "evil" not in texto, texto
        passos[0][1]()
        assert (plain / "x.txt").read_text() == "x2\n" and (plain / "new.txt").is_file() and (plain / "y.txt").is_file() and not (plain / "evil").exists()
        assert plan_pull(home, "cl-no")[2] and plan_pull(home, "pl")[2] == [] 
        # a sandbox that was not a clone has nothing to pull
        for desc, fn in plan_create(home, "own", "claude")[0]:
            fn()
        assert "not made with --clone" in plan_pull(home, "own")[2][0]
        # a folder past the limit is refused
        assert clone_size_error(str(plain)) is None
    # too big
    global CLONE_MAX
    guardado, CLONE_MAX = CLONE_MAX, 10
    try:
        with tempfile.TemporaryDirectory() as t2:
            (Path(t2) / "f").write_text("x" * 100)
            assert "too big" in clone_size_error(t2)
    finally:
        CLONE_MAX = guardado


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        print(__doc__)
