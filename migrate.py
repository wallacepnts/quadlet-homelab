#!/usr/bin/env python3
"""Moves an install made under an app the repository has since split, to the apps that replaced it.

`media-stack` was one folder of thirteen units: `media-stack-jellyfin`, `media-stack-sonarr`... sharing one volumes
folder and one `.env`. Each of them is an app of its own now (`jellyfin`, `sonarr`...), with its own data folder, its own
`.env` and the unit named after it. A host that installed the old one has units, data and settings under the old names
that nothing in the repository owns any more, and the new apps would collide with them (the container names are the
same). This module finds that and moves it:

- the data folder `volumes/media-stack/<name>` becomes `volumes/<name>` (a rename: nothing is copied or deleted);
- the settings `env/media-stack.env` is copied to `env/<name>.env` for each app that read it, and
  `env/media-stack-gluetun.env` becomes `env/gluetun.env`;
- the unit is written again from the repository, for the access rule it was installed with, under its new name, with
  its drop-ins (image pin, customization) moved beside it;
- a unit that was running is started again, one that was stopped stays stopped, one that was stopped on purpose (masked) stays masked.

It acts only on units it finds under the old names, and nothing else. The plan is shown first; `--apply` does it.

    python3 migrate.py --selftest
"""

import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

# old app -> {"units": {old unit: new app}, "volumes": old volumes folder, "envs": {old env file: [new apps that read it]},
#              "secrets": {old podman secret: new name} (copied under the new name, the old one stays),
#              "strip": what the new app's name has in front of its old data subfolder (default none),
#              "marker": text only an OLD unit carries (when the new unit has the same name: the `vm` stack became one app per VM)}
MIGRATIONS = {
    "media-stack": {
        "units": {f"media-stack-{n}": n for n in ("bazarr", "deluge", "dispatcharr", "downtify", "gluetun", "jellyfin", "lidarr",
                                                   "navidrome", "prowlarr", "radarr", "sabnzbd", "seerr", "sonarr")},
        "volumes": "media-stack",
        "envs": {"media-stack.env": ["bazarr", "deluge", "lidarr", "navidrome", "prowlarr", "radarr", "sabnzbd", "seerr", "sonarr"],
                 "media-stack-gluetun.env": ["gluetun"]},
    },
    # `vm` was one folder of VMs (units `vm-<system>`, data in volumes/vm/<system>); each VM is an app of its own now, named for the system.
    "vm": {
        "units": {f"vm-{n}": n for n in ("windows", "windows-arm", "macos", "qemu", "chromeos", "zima", "dsm")},
        "volumes": "vm",
        "envs": {f"vm-{n}.env": [n] for n in ("windows", "windows-arm", "macos", "qemu", "chromeos", "zima", "dsm")},
        "secrets": {f"vm-{n}-password": f"{n}-password" for n in ("windows", "windows-arm", "chromeos")},
    },
}


def systemd_dir(home):
    return Path(home) / ".config/containers/systemd"


def find_unit(home, unit):
    """The installed `<unit>.container` (loose or in a subfolder), or None."""
    return next(iter(systemd_dir(home).rglob(f"{unit}.container")), None)


def is_old(home, m, p):
    """True when the installed unit `p` is the old one (a migration whose new unit keeps the name tells by a text only the old one has)."""
    return not m.get("marker") or m["marker"] in Path(p).read_text()


def legacy(home):
    """[{"from", "units": [{"old", "new", "path", "active", "masked"}]}] for the old installs found on this host."""
    achados = []
    for velho, m in MIGRATIONS.items():
        unidades = []
        for unit, novo in sorted(m["units"].items()):
            p = find_unit(home, unit)
            if p is not None and is_old(home, m, p):
                unidades.append({"old": unit, "new": novo, "path": str(p)})
        if unidades:
            achados.append({"from": velho, "units": unidades})
    return achados


def legacy_for(home, app):
    """The old unit that stands where the app `app` would be installed, or None: installing both would collide."""
    for m in MIGRATIONS.values():
        for unit, novo in m["units"].items():
            p = find_unit(home, unit) if novo == app else None
            if p is not None and is_old(home, m, p):
                return unit
    return None


def rewrite(texto, old_app, old_unit, new_app):
    """The old installed unit text as the new unit would read: the data folder and the settings file renamed. Only for
    recovering the access rule it was installed with (the new unit itself is written from the repository)."""
    m = MIGRATIONS[old_app]
    sub = new_app.removeprefix(m.get("strip", ""))
    t = texto.replace(f"volumes/{m['volumes']}/{sub}/", f"volumes/{new_app}/")
    t = t.replace(f"env/{old_unit}.env", f"env/{new_app}.env")
    for envfile in m["envs"]:
        if new_app in m["envs"][envfile]:
            t = t.replace(f"env/{envfile}", f"env/{new_app}.env")
    return t


def copiar_segredo(velho, novo):
    """Creates the podman secret `novo` with the value of `velho` (nothing when `novo` exists or `velho` does not)."""
    import subprocess
    if subprocess.run(["podman", "secret", "inspect", novo], capture_output=True).returncode == 0:
        return
    r = subprocess.run(["podman", "secret", "inspect", "--showsecret", "--format", "{{.SecretData}}", velho], capture_output=True, text=True)
    if r.returncode == 0 and r.stdout.strip():
        subprocess.run(["podman", "secret", "create", novo, "-"], input=r.stdout.strip(), text=True, capture_output=True)


def plan(home, old_app, *, I, active=None, masked=None, run=None):
    """[(description, callable)] to move `old_app`'s units; `I` is install.py (it knows how to write a unit).

    `active(unit)` and `masked(unit)` say what the host's systemd thinks (a sandbox has no systemd: nothing is running).
    `run(cmd)` acts on the host (the engine's own, which in a sandbox only says what it would do)."""
    executa = run is not None            # a sandbox has no podman: the secret is only named in the plan
    active = active or (lambda u: False)
    masked = masked or (lambda u: False)
    run = run or (lambda cmd: None)
    if old_app not in MIGRATIONS:
        raise KeyError(old_app)
    m = MIGRATIONS[old_app]
    home = Path(home)
    vol_velho, env_dir = home / ".config/containers/volumes" / m["volumes"], home / ".config/containers/env"
    passos, ligar, mascarar = [], [], []

    for u in legacy(home):
        if u["from"] != old_app:
            continue
        for item in u["units"]:
            velho, novo, caminho = item["old"], item["new"], Path(item["path"])
            s = I.Service(novo, str(home) if home != Path.home() else None)
            fonte = s.source(f"{novo}.container")
            alvo = s.unit_dest / f"{novo}.container"
            esta_ativo, esta_mascarado = active(velho), masked(velho)
            # The access rule it was installed with, read from the old bytes as the new unit would carry them.
            with tempfile.TemporaryDirectory() as t:
                tmp = Path(t, f"{novo}.container")
                tmp.write_text(rewrite(caminho.read_text(), old_app, velho, novo))
                lido = I.installed_access(tmp, fonte)
            modo = lido[0] if lido and lido[0] else "tailnet"
            href = lido[1] if lido and lido[1] is not None else modo == "local"

            if esta_ativo:
                passos.append((f"systemctl --user stop {velho}", lambda v=velho: run(["systemctl", "--user", "stop", f"{v}.service"])))
            dado_velho, dado_novo = vol_velho / novo.removeprefix(m.get("strip", "")), home / ".config/containers/volumes" / novo
            if dado_velho.exists():
                if dado_novo.exists() and any(dado_novo.iterdir()):
                    passos.append((f"!  {dado_novo} already has data: {dado_velho} is left where it is", lambda: None))
                else:
                    passos.append((f"mv {dado_velho} -> {dado_novo}", lambda a=dado_velho, b=dado_novo: (b.parent.mkdir(parents=True, exist_ok=True),
                                                                                                          shutil.rmtree(b, ignore_errors=True) if b.exists() else None, os.rename(a, b))))
            for envfile, apps in m["envs"].items():
                if novo in apps and (env_dir / envfile).is_file() and not (env_dir / f"{novo}.env").exists():
                    mover = envfile != "media-stack.env"        # the shared one is copied: the others still read it
                    passos.append((f"{'mv' if mover else 'cp'} {env_dir / envfile} -> {env_dir / (novo + '.env')}",
                                   lambda a=env_dir / envfile, b=env_dir / f"{novo}.env", mv=mover: (shutil.move(a, b) if mv else shutil.copy2(a, b))))
            for velho_seg, novo_seg in m.get("secrets", {}).items():
                if velho_seg.removeprefix(f"{velho}-") == novo_seg.removeprefix(f"{novo}-") and velho_seg.startswith(velho):
                    passos.append((f"podman secret: {velho_seg} -> {novo_seg}  (the same value; the old one stays)",
                                   lambda a=velho_seg, b=novo_seg: copiar_segredo(a, b) if executa else None))
            passos.append((f"write {alvo}  (from the repository, --access {modo}), and {velho} goes",
                           lambda f=fonte, d=alvo, vp=caminho, mo=modo, hr=href: (d.parent.mkdir(parents=True, exist_ok=True), I.write_unit(f, d, mo, hr))))
            drop_velho, drop_novo = caminho.parent / f"{velho}.container.d", alvo.parent / f"{novo}.container.d"
            if drop_velho.is_dir() and drop_velho != drop_novo:
                passos.append((f"mv {drop_velho} -> {drop_novo}", lambda a=drop_velho, b=drop_novo: (b.parent.mkdir(parents=True, exist_ok=True), shutil.move(a, b))))
            if caminho != alvo:            # the same name in the same place (a lone VM): the file just written is the one that stays
                passos.append((f"rm {caminho}", lambda p=caminho: p.unlink(missing_ok=True)))
            if esta_mascarado:
                mascarar.append((velho, novo))
            if esta_ativo:
                ligar.append(novo)
    sub = systemd_dir(home) / old_app
    passos.append((f"rmdir {sub} (when empty)", lambda: sub.is_dir() and not any(sub.iterdir()) and sub.rmdir()))
    passos.append((f"rmdir {vol_velho} (when empty)", lambda: vol_velho.is_dir() and not any(vol_velho.iterdir()) and vol_velho.rmdir()))
    passos.append(("systemctl --user daemon-reload", lambda: run(["systemctl", "--user", "daemon-reload"])))
    for velho, novo in mascarar:
        passos.append((f"systemctl --user unmask {velho}; mask {novo}", lambda v=velho, n=novo: (run(["systemctl", "--user", "unmask", f"{v}.service"]), run(["systemctl", "--user", "mask", f"{n}.service"]))))
    for novo in ligar:
        passos.append((f"systemctl --user start {novo}", lambda n=novo: run(["systemctl", "--user", "start", f"{n}.service"])))
    return passos


def variant_legacy(home, app, manifest_mod, apps_dir):
    """The plain install of an app whose `variants` came after it (a `windows` made when Windows was one app), or None.

    Since then each value of the question is a system of its own, installed as the instance `<app>-<name>`; the plain unit has the
    base name, which no install makes any more. Returns {"app", "path", "value", "inst", "title"} (the value is read from the
    install's own `.env`, the first option when it has none), or {"error": text} when that value is not one of the variants."""
    base = Path(apps_dir) / app
    if not base.is_dir():
        return None
    dados = manifest_mod.load(base)
    v = dados.get("variants")
    p = find_unit(home, app)
    if not isinstance(v, dict) or p is None:
        return None
    chave, valor = v.get("choice", ""), None
    env = Path(home) / ".config/containers/env" / f"{app}.env"
    if env.is_file():
        for linha in env.read_text().splitlines():
            if linha.strip().startswith(f"{chave}="):
                valor = linha.partition("=")[2].strip().strip("\"'")
    var = manifest_mod.variant_of(dados, {chave: valor} if valor else None)
    if not var:
        return {"error": f"{app}: {chave}={valor} is not one of its variants"}
    return {"app": app, "path": str(p), "value": var["value"], "inst": var["name"], "title": var.get("title", var["name"])}


def modo_pelo_texto(texto):
    """The access rule an old unit was installed with, read from its own text, for a unit written by an older version of the repository
    (which `installed_access` cannot recognise: it renders the CURRENT source and compares bytes). The marks the installer leaves are what
    tell: the labels commented out by `--access local`, or the proxied port commented out by the tailnet rule; neither means both."""
    if "# disabled by --access local: Label=tsdproxy." in texto:
        return "local"
    if "# reached over tsdproxy-net, not the LAN: PublishPort=" in texto:
        return "tailnet"
    return "both" if "Label=tsdproxy.enable=true" in texto else "tailnet"


def variant_plan(home, found, *, I, manifest_mod, apps_dir, active=None, masked=None, run=None):
    """[(description, callable)] to turn a plain install into the instance of its variant: the same data, settings, secrets and
    drop-ins under the instance's names, the unit written from the instance's folder with the access rule it had, and what was
    running started again. Nothing is deleted: the old secret stays, the data folder is renamed."""
    executa = run is not None
    active, masked, run = active or (lambda u: False), masked or (lambda u: False), run or (lambda cmd: None)
    home, app, inst = Path(home), found["app"], found["inst"]
    novo = f"{app}-{inst}"
    caminho = Path(found["path"])
    cfg = home / ".config/containers"
    dados = manifest_mod.load(Path(apps_dir) / app)
    passos = []
    esta_ativo = active(app)
    if esta_ativo:
        passos.append((f"systemctl --user stop {app}", lambda: run(["systemctl", "--user", "stop", f"{app}.service"])))
    estado = {}
    passos.append((f"create the instance {novo}  ({found['title']})", lambda: estado.setdefault("nome", I.create_instance(app, inst, home, True))))
    velho_dado, novo_dado = cfg / "volumes" / app, cfg / "volumes" / novo
    if velho_dado.exists():
        if novo_dado.exists() and any(novo_dado.iterdir()):
            passos.append((f"!  {novo_dado} already has data: {velho_dado} is left where it is", lambda: None))
        else:
            passos.append((f"mv {velho_dado} -> {novo_dado}", lambda a=velho_dado, b=novo_dado: (b.parent.mkdir(parents=True, exist_ok=True),
                                                                                                shutil.rmtree(b, ignore_errors=True) if b.exists() else None, os.rename(a, b))))
    env_velho, env_novo = cfg / "env" / f"{app}.env", cfg / "env" / f"{novo}.env"
    if env_velho.is_file() and not env_novo.exists():
        passos.append((f"mv {env_velho} -> {env_novo}", lambda: shutil.move(env_velho, env_novo)))
    for seg in dados.get("secrets", {}):
        passos.append((f"podman secret: {seg} -> {seg}-{inst}  (the same value; the old one stays)",
                       lambda a=seg, b=f"{seg}-{inst}": copiar_segredo(a, b) if executa else None))
    drop_velho, drop_novo = caminho.parent / f"{app}.container.d", caminho.parent / f"{novo}.container.d"

    def escrever():
        s = I.Service(novo, str(home) if home != Path.home() else None)
        fonte = s.source(f"{novo}.container")
        alvo = s.unit_dest / f"{novo}.container"
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t, f"{novo}.container")
            tmp.write_text(caminho.read_text().replace(f"volumes/{app}/", f"volumes/{novo}/").replace(f"env/{app}.env", f"env/{novo}.env"))
            lido = I.installed_access(tmp, fonte)
        modo = lido[0] if lido and lido[0] else modo_pelo_texto(caminho.read_text())
        href = lido[1] if lido and lido[1] is not None else modo == "local"
        alvo.parent.mkdir(parents=True, exist_ok=True)
        I.write_unit(fonte, alvo, modo, href)
    passos.append((f"write the unit {novo}  (from the instance's folder, with the access rule {app} was installed with)", escrever))

    def portas_de(texto):
        return sorted({(h, c) for h, c, _ in re.findall(r"^\s*(?:#[^\n]*?)?PublishPort=(?:[^:\s]+:)?(\d+):(\d+)(/\w+)?", texto, re.M)})
    antes = portas_de(caminho.read_text())

    def avisar_portas():
        depois = portas_de(next((home / ".config/containers/systemd").rglob(f"{novo}.container")).read_text())
        mudou = [(a, b) for a, b in zip(antes, depois) if a[0] != b[0]]
        for (h0, c0), (h1, c1) in mudou:
            print(f"  !  host port {h0} -> {h1} (container {c0}): a bookmark, an RDP client or a firewall rule that used {h0} has to use {h1}")
        if not mudou:
            print("  the host ports stay the same")
    passos.append(("report the host ports that change (the instance takes the next free ones: an RDP client, a bookmark or a firewall rule must follow)", avisar_portas))
    if drop_velho.is_dir():
        passos.append((f"mv {drop_velho} -> {drop_novo}", lambda: shutil.move(drop_velho, drop_novo)))
    passos.append((f"rm {caminho}", lambda: caminho.unlink(missing_ok=True)))
    passos.append(("systemctl --user daemon-reload", lambda: run(["systemctl", "--user", "daemon-reload"])))
    if masked(app):
        passos.append((f"systemctl --user unmask {app}; mask {novo}", lambda: (run(["systemctl", "--user", "unmask", f"{app}.service"]), run(["systemctl", "--user", "mask", f"{novo}.service"]))))
    if esta_ativo:
        passos.append((f"systemctl --user start {novo}", lambda: run(["systemctl", "--user", "start", f"{novo}.service"])))
    return passos


# -- selftest ---------------------------------------------------------------------------------------------

def selftest():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import install as I
    # An unit written by an older version of the repository is read by its own marks
    assert modo_pelo_texto("# disabled by --access local: Label=tsdproxy.enable=true\nPublishPort=8006:8006\n") == "local"
    assert modo_pelo_texto("# reached over tsdproxy-net, not the LAN: PublishPort=8006:8006\nLabel=tsdproxy.enable=true\n") == "tailnet"
    assert modo_pelo_texto("Label=tsdproxy.enable=true\nPublishPort=8006:8006\n") == "both"
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        sd = home / ".config/containers/systemd/media-stack"
        sd.mkdir(parents=True)
        # an old install: jellyfin (no env), sonarr (the shared env), gluetun (its own env), with data and drop-ins
        for n in ("jellyfin", "sonarr", "gluetun"):
            (sd / f"media-stack-{n}.container").write_text(f"[Container]\nImage=x/{n}\nVolume=%h/.config/containers/volumes/media-stack/{n}/config:/config:Z\n")
        (sd / "media-stack-sonarr.container.d").mkdir()
        (sd / "media-stack-sonarr.container.d/10-image.conf").write_text("[Container]\nImage=lscr.io/linuxserver/sonarr:4.0\n")
        for n in ("jellyfin", "sonarr"):
            d = home / ".config/containers/volumes/media-stack" / n / "config"
            d.mkdir(parents=True)
            (d / "data.db").write_text(n)
        env = home / ".config/containers/env"
        env.mkdir(parents=True)
        (env / "media-stack.env").write_text("PUID=1000\n")
        (env / "media-stack-gluetun.env").write_text("VPN=x\n")

        achado = legacy(home)
        assert len(achado) == 1 and [u["new"] for u in achado[0]["units"]] == ["gluetun", "jellyfin", "sonarr"], achado
        assert legacy_for(home, "sonarr") == "media-stack-sonarr" and legacy_for(home, "radarr") is None
        assert legacy(Path(tmp, "empty")) == []

        # the plan reads the host's state; nothing runs in this sandbox
        cmds = []
        passos = plan(home, "media-stack", I=I, active=lambda u: u == "media-stack-jellyfin", masked=lambda u: u == "media-stack-gluetun", run=cmds.append)
        descricoes = [d for d, _ in passos]
        assert any(d.startswith("mv ") and "volumes/media-stack/jellyfin" in d for d in descricoes), descricoes
        assert any(d.startswith("cp ") and "media-stack.env" in d and "sonarr.env" in d for d in descricoes), "the shared env is copied"
        assert any(d.startswith("mv ") and "media-stack-gluetun.env" in d for d in descricoes), "gluetun's own env is moved"
        for _, f in passos:
            f()
        s = lambda *p: home.joinpath(".config/containers", *p)
        assert (s("volumes/jellyfin/config/data.db")).read_text() == "jellyfin" and not s("volumes/media-stack").exists(), "data renamed, the old folder gone"
        assert s("env/sonarr.env").read_text() == "PUID=1000\n" and s("env/media-stack.env").exists(), "the shared env is kept for whoever still reads it"
        assert s("env/gluetun.env").read_text() == "VPN=x\n" and not s("env/media-stack-gluetun.env").exists()
        assert s("systemd/jellyfin.container").is_file() and "jellyfin" in s("systemd/jellyfin.container").read_text()
        assert "volumes/jellyfin/" in s("systemd/jellyfin.container").read_text(), "written from the repository, the new data folder"
        assert s("systemd/sonarr.container.d/10-image.conf").read_text().endswith("sonarr:4.0\n"), "the drop-in moves with it"
        assert not s("systemd/media-stack").exists() and legacy(home) == [], "nothing of the old install is left"
        assert ["systemctl", "--user", "stop", "media-stack-jellyfin.service"] in cmds and ["systemctl", "--user", "start", "jellyfin.service"] in cmds
        assert ["systemctl", "--user", "mask", "gluetun.service"] in cmds and ["systemctl", "--user", "unmask", "media-stack-gluetun.service"] in cmds
        assert not any(c[:3] == ["systemctl", "--user", "start"] and c[3] in ("sonarr.service", "gluetun.service") for c in cmds), "a stopped one stays stopped"
        # data that is already there is never overwritten
        d = home / ".config/containers/volumes/media-stack/bazarr"
        (d / "config").mkdir(parents=True)
        (d / "config/x").write_text("old")
        n_ = home / ".config/containers/volumes/bazarr/config"
        n_.mkdir(parents=True)
        (n_ / "y").write_text("new")
        (home / ".config/containers/systemd/media-stack-bazarr.container").write_text("[Container]\nImage=x\n")
        for _, f in plan(home, "media-stack", I=I):
            f()
        assert (n_ / "y").read_text() == "new" and (d / "config/x").read_text() == "old", "an existing data folder is left alone and so is the old one"
        try:
            plan(home, "nope", I=I)
            raise AssertionError("an unknown old app")
        except KeyError:
            pass
    # the `vm` stack, one app per VM named for the system: the unit loses its `vm-`, the data and the settings follow
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        sd = home / ".config/containers/systemd"
        (sd / "vm").mkdir(parents=True)
        antigo = "[Container]\nImage=x\nEnvironmentFile=%h/.config/containers/env/vm-{n}.env\nVolume=%h/.config/containers/volumes/vm/{n}/storage:/storage:Z\n"
        (sd / "vm" / "vm-macos.container").write_text(antigo.format(n="macos"))
        (sd / "vm-qemu.container").write_text(antigo.format(n="qemu"))                       # a lone VM sits flat
        (sd / "zima.container").write_text("[Container]\nImage=x\n")                          # already the new layout
        for n in ("macos", "qemu"):
            (home / ".config/containers/volumes/vm" / n / "storage").mkdir(parents=True)
            (home / ".config/containers/volumes/vm" / n / "storage/disk").write_text(n)
        (home / ".config/containers/env").mkdir(parents=True)
        (home / ".config/containers/env/vm-qemu.env").write_text("RAM_SIZE=8G\n")
        achado = legacy(home)
        assert [(u["old"], u["new"]) for u in achado[0]["units"]] == [("vm-macos", "macos"), ("vm-qemu", "qemu")], achado
        assert legacy_for(home, "qemu") == "vm-qemu" and legacy_for(home, "zima") is None, "a unit already in the new layout is not old"
        passos = plan(home, "vm", I=I, active=lambda u: u == "vm-qemu")
        assert any("podman secret" in d for d, _ in passos) is False, "no secret to carry for these two"
        for _, f in passos:
            f()
        s = lambda *p: home.joinpath(".config/containers", *p)
        assert s("volumes/macos/storage/disk").read_text() == "macos" and s("volumes/qemu/storage/disk").read_text() == "qemu", "data renamed"
        assert s("env/qemu.env").read_text() == "RAM_SIZE=8G\n" and not s("env/vm-qemu.env").exists(), "the settings follow the name"
        assert not s("volumes/vm").exists() and not s("systemd/vm").exists(), "the old folders are gone"
        assert s("systemd/macos.container").is_file() and s("systemd/qemu.container").is_file() and not s("systemd/vm-qemu.container").exists()
        assert "volumes/qemu/storage" in s("systemd/qemu.container").read_text() and legacy(home) == []
        # a Windows keeps its password: the secret is named in the plan, to be copied under the new name
        (sd / "vm-windows.container").write_text("[Container]\nImage=x\n")
        assert any("vm-windows-password -> windows-password" in d for d, _ in plan(home, "vm", I=I)), "the secret of a Windows is carried"
    print("migrate selftest: ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        print(__doc__)
