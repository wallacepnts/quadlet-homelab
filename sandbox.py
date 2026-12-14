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
HANDLER = "run.oci.handler=krun"
VERBS = ("create", "start", "stop", "rm", "ls", "attach", "credential")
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
        "env": home / ".config/containers/env" / f"sandbox-{nome}.env",
        "volumes": home / ".config/containers/volumes" / f"sandbox-{nome}",
        "record": home / ".config/quadlet-homelab/sandboxes.json",
    }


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


def render_container(nome, kit, d, workspace=None, cpus=None, ram_mib=None, cred_env=None, login=False):
    """The unit of one sandbox. The workspace is a folder of the sandbox's own (`work/`) unless `workspace` hands over a host folder.
    With `login` there is no credential secret: the person signs in inside the sandbox (`/login` in the agent, with a subscription) and
    the agent keeps what it is given in its own home folder."""
    cpus = cpus or d["resources"]["cpus"]
    ram_mib = ram_mib or d["resources"]["ram_mib"]
    cred_env = cred_env or d["credential"]["default"]
    uid, home_dir = d["user"]["uid"], d["user"]["home"]
    segredo = secret_name(kit, cred_env)
    linha_segredo = "" if login else f"Secret={segredo},type=env,target={cred_env}\n"
    trabalho = f"{workspace}:{d['workdir']}:z" if workspace else f"%h/.config/containers/volumes/sandbox-{nome}/work:{d['workdir']}:Z"
    exec_ = " ".join(d["command"])
    return f"""[Unit]
Description=Sandbox {nome} ({d['title']} {d['agent']['version']}) in a microVM
# check: ignore health a microVM takes no `podman exec`, which is what a health probe runs: it is watched by `qh --sandbox ls`, entered with `podman attach`

[Container]
Image=sandbox-{kit}.build
ContainerName=sandbox-{nome}
Exec={exec_}
PodmanArgs=--tty --interactive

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


def render_env(d):
    return "".join(f"{k}={v}\n" for k, v in sorted((d.get("env") or {}).items()))


def render(nome, kit, d, **kw):
    """{name: text} of the files of one sandbox: units, env file. Pure; `create` writes them."""
    return {
        f"sandbox-{kit}.build": render_build(kit, d),
        f"sandbox-{nome}.container": render_container(nome, kit, d, **kw),
        f"sandbox-{nome}.env": render_env(d),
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

def plan_create(home, nome, kit, workspace=None, cpus=None, ram_mib=None, cred_env=None, root=None, secret_exists=lambda n: False, no_credential=False):
    """([(description, fn)], [warnings], [errors]) for creating a sandbox. Nothing is written here; the steps do."""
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
    if erros:
        return [], [], erros
    p = paths(home, nome)
    segredo = secret_name(kit, cred_env)
    # No key needed: with no credential secret (or --no-credential) the person signs in inside the sandbox, as with a subscription
    login = no_credential or not secret_exists(segredo)
    arquivos = render(nome, kit, d, workspace=workspace, cpus=cpus, ram_mib=ram_mib, cred_env=cred_env, login=login)
    avisos = []
    if login:
        avisos.append(f"no credential in the unit: attach (`qh --sandbox attach {nome}`), run `claude` and sign in with `/login` (a subscription works, no API key); "
                      f"what it is given stays in the sandbox's own home folder. To use a key or a token instead: `qh --sandbox credential --kit {kit}` first, then create")
    if workspace:
        avisos.append(f"{workspace} is handed over read-write and relabelled for the container (:z): the agent can change everything in it, hooks and build files included")

    def gravar(destino, texto, modo=0o644):
        destino.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(destino, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, modo)
        with os.fdopen(fd, "w") as fh:
            fh.write(texto)

    passos = [
        (f"mkdir -p {p['volumes']}/{{home,work}}  (the agent's home and, unless you hand a folder over, its workspace)",
         lambda: [(p["volumes"] / s).mkdir(parents=True, exist_ok=True) for s in ("home", "work")]),
        (f"write {p['units'] / ('sandbox-' + kit + '.build')}  (the image of the kit, shared)",
         lambda: gravar(p["units"] / f"sandbox-{kit}.build", arquivos[f"sandbox-{kit}.build"])),
        (f"copy sandboxes/{kit}/Containerfile -> {Path(home) / '.config/containers/volumes' / ('sandbox-kit-' + kit) / 'build/Containerfile'}",
         lambda: gravar(Path(home) / ".config/containers/volumes" / f"sandbox-kit-{kit}" / "build/Containerfile", (kit_dir(kit, root) / "Containerfile").read_text())),
        (f"write {p['container']}", lambda: gravar(p["container"], arquivos[f"sandbox-{nome}.container"])),
        (f"write {p['env']}  (0600)", lambda: gravar(p["env"], arquivos[f"sandbox-{nome}.env"], 0o600)),
        (f"record the sandbox in {p['record']}",
         lambda: save_record(home, {**load_record(home), nome: {"kit": kit, "workspace": workspace or None, "credential": cred_env,
                                                               "login": login, "cpus": cpus or d["resources"]["cpus"], "ram_mib": ram_mib or d["resources"]["ram_mib"],
                                                               "agent": d["agent"]["version"]}})),
    ]
    return passos, avisos, []


def plan_remove(home, nome, purge=False, root=None, rmi=None):
    """([(description, fn)], [warnings], [errors]) for removing a sandbox; with `purge` its volumes (the work done in it) go too."""
    home = Path(home)
    rec = load_record(home)
    if nome not in rec:
        return [], [], [f"no sandbox called {nome} (qh --sandbox ls)"]
    p = paths(home, nome)
    kit = rec[nome].get("kit", "")
    outros = [n for n, r in rec.items() if n != nome and r.get("kit") == kit]
    passos = []
    if p["container"].exists():
        passos.append((f"rm {p['container']}", lambda: p["container"].unlink()))
    if p["env"].exists():
        passos.append((f"rm {p['env']}", lambda: p["env"].unlink()))
    if not outros:
        import shutil
        build = p["units"] / f"sandbox-{kit}.build"
        if build.exists():
            passos.append((f"rm {build}  (no other sandbox uses the kit's image)", lambda: build.unlink()))
        pasta_kit = Path(home) / ".config/containers/volumes" / f"sandbox-kit-{kit}"
        if pasta_kit.exists():
            passos.append((f"rm -rf {pasta_kit}  (the Containerfile copy the build read)", lambda: shutil.rmtree(pasta_kit, ignore_errors=True)))
        d = None
        try:
            d = load_kit(kit, root)
        except ValueError:
            pass
        imagem = f"localhost/sandbox-{kit}:{d['agent']['version']}" if d else ""
        # The image is rebuilt by the next start (minutes, ~1 GB): --purge, which says "delete what this left", takes it too once no sandbox needs it
        if purge and imagem and rmi:
            passos.append((f"podman rmi {imagem}  (the kit's image, ~1 GB, no other sandbox uses it; the next start builds it again)", lambda: rmi(imagem)))
            avisos_imagem = ""
        else:
            avisos_imagem = f"the built image {imagem} stays (--purge removes it with the last sandbox of the kit, or `podman rmi`); another sandbox of the kit starts from it" if imagem else ""
    passos.append((f"forget the sandbox in {p['record']}", lambda: save_record(home, {k: v for k, v in load_record(home).items() if k != nome})))
    avisos = [avisos_imagem] if not outros and avisos_imagem else []
    if purge:
        import shutil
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
    # the pins are checked, not trusted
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
        j["base"] = d["base"]; j["agent"]["version"] = "9.9.9"
        (k / "sandbox.json").write_text(json.dumps(j))
        assert any("does not install" in e for e in validate_kit(k)), "the Containerfile has to build the pinned pair"
        (k / "Containerfile").unlink()
        assert any("no Containerfile" in e for e in validate_kit(k))
    # names
    assert check_name("demo") is None and check_name("a-b-1") is None
    for ruim in ("", "Demo", "-a", "a-", "a b", "a/b", "x" * 31, None):
        assert check_name(ruim), ruim
    # workspaces
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp, "home"); proj = home / "proj"; proj.mkdir(parents=True); (home / ".ssh").mkdir(); (home / ".config/containers").mkdir(parents=True)
        assert check_workspace(str(proj), home) is None
        for ruim, parte in (("rel/path", "absolute"), (str(home / "nao-existe"), "exists"), ("/", "system"), ("/etc", "system"), ("/usr/lib", "system"),
                            (str(home), "whole home"), (str(home / ".ssh"), ".ssh"), (str(home / ".config/containers"), "containers"),
                            (str(proj) + "/a b", "space"), (str(tmp), "holds your home")):
            w = check_workspace(ruim, home)
            assert w and parte in w, (ruim, w)
    # the unit
    u = render_container("demo", "claude", d)
    for linha in ("Image=sandbox-claude.build", "ContainerName=sandbox-demo", "Annotation=run.oci.handler=krun", "Annotation=krun.cpus=2", "Annotation=krun.ram_mib=4096",
                  "PodmanArgs=--tty --interactive", "Exec=tmux new-session -A -s agent", "UserNS=keep-id:uid=1000,gid=1000", "ReadOnly=true", "DropCapability=ALL",
                  "NoNewPrivileges=true", "Secret=sandbox-claude-anthropic-api-key,type=env,target=ANTHROPIC_API_KEY", "Restart=always",
                  "EnvironmentFile=%h/.config/containers/env/sandbox-demo.env",
                  "Volume=%h/.config/containers/volumes/sandbox-demo/work:/work:Z"):
        assert linha in u, linha
    assert "# check: ignore health" in u and "AutoUpdate" not in u and "Environment=" not in u.replace("EnvironmentFile=", "")
    w = render_container("demo", "claude", d, workspace="/home/x/proj", cpus=4, ram_mib=8192, cred_env="CLAUDE_CODE_OAUTH_TOKEN")
    assert "Volume=/home/x/proj:/work:z" in w and "krun.cpus=4" in w and "target=CLAUDE_CODE_OAUTH_TOKEN" in w and "sandbox-claude-claude-code-oauth-token" in w
    assert "DISABLE_AUTOUPDATER=1" in render_env(d)
    assert "ImageTag=localhost/sandbox-claude:2.1.346" in render_build("claude", d)
    # the plans, run on a folder
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp); (home / "proj").mkdir()
        passos, avisos, erros = plan_create(home, "demo", "claude")
        assert not erros and any("sign in with `/login`" in a for a in avisos)
        for desc, fn in passos:
            fn()
        p = paths(home, "demo")
        assert "Secret=" not in p["container"].read_text() and load_record(home)["demo"]["login"] is True, "with no credential secret the unit has none: the person signs in inside"
        assert p["container"].is_file() and p["env"].is_file() and oct(p["env"].stat().st_mode & 0o777) == "0o600"
        assert (p["units"] / "sandbox-claude.build").is_file() and (home / ".config/containers/volumes/sandbox-kit-claude/build/Containerfile").is_file()
        assert (p["volumes"] / "work").is_dir() and (p["volumes"] / "home").is_dir()
        assert load_record(home)["demo"]["kit"] == "claude"
        assert plan_create(home, "demo", "claude")[2], "a second create of the same name is refused"
        assert plan_create(home, "outro", "claude", workspace=str(home))[2], "the whole home is refused"
        assert plan_create(home, "x2", "nada")[2] and plan_create(home, "x3", "claude", cred_env="OPENAI_API_KEY")[2]
        passos, avisos, erros = plan_create(home, "dois", "claude", workspace=str(home / "proj"), secret_exists=lambda n: True)
        assert not erros and not any("/login" in a for a in avisos) and any("handed over" in a for a in avisos)
        for desc, fn in passos:
            fn()
        assert "Secret=sandbox-claude-anthropic-api-key,type=env" in paths(home, "dois")["container"].read_text(), "with the credential secret kept, the unit takes it"
        sem = plan_create(home, "tres", "claude", secret_exists=lambda n: True, no_credential=True)
        assert not sem[2] and any("/login" in a for a in sem[1]), "--no-credential forces the sign-in inside"
        # removing: the kit's image stays while another sandbox uses it; data stays without --purge
        passos, avisos, erros = plan_remove(home, "demo")
        for desc, fn in passos:
            fn()
        assert not p["container"].exists() and (p["units"] / "sandbox-claude.build").exists() and p["volumes"].exists() and any("data kept" in a for a in avisos)
        assert "demo" not in load_record(home) and "dois" in load_record(home)
        removidas = []
        passos, avisos, erros = plan_remove(home, "dois", purge=True, rmi=removidas.append)
        assert any("is yours" in a for a in avisos)
        for desc, fn in passos:
            fn()
        assert removidas == ["localhost/sandbox-claude:2.1.346"], "--purge of the last sandbox of the kit removes its image"
        assert not (p["units"] / "sandbox-claude.build").exists() and not paths(home, "dois")["volumes"].exists() and (home / "proj").is_dir(), "the handed-over folder is never touched"
        assert not (home / ".config/containers/volumes/sandbox-kit-claude").exists(), "the last sandbox takes the Containerfile copy along"
        # without --purge the image stays and the warning says so; while another sandbox uses the kit it stays even with --purge
        for desc, fn in plan_create(home, "a1", "claude")[0] + plan_create(home, "a2", "claude")[0]:
            fn()
        removidas.clear()
        sem_purge = plan_remove(home, "a1", rmi=removidas.append)
        assert not [x for x in sem_purge[0] if "podman rmi" in x[0]] and not removidas
        outro = plan_remove(home, "a1", purge=True, rmi=removidas.append)
        assert not [x for x in outro[0] if "podman rmi" in x[0]], "another sandbox of the kit still needs the image"
        for desc, fn in sem_purge[0]:
            fn()                                       # a1 is gone: a2 is now the last one of the kit
        ultimo = plan_remove(home, "a2", rmi=removidas.append)
        assert any("image localhost/sandbox-claude" in a and "stays" in a for a in ultimo[1]) and not [x for x in ultimo[0] if "podman rmi" in x[0]]
        assert plan_remove(home, "demo")[2]
    print("sandbox selftest: ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        print(__doc__)
