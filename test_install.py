#!/usr/bin/env python3
"""Exercises install.py's lifecycle in a sandbox, the way it is actually used.

It calls the script as a subprocess instead of importing functions: what breaks
in practice is the command line, and that is where the defects showed up.

Runs without podman and without systemd — `--prefix` turns on sandbox mode,
which touches files only. That is the same reason this fits in a bare CI runner.

    python3 test_install.py
"""

import importlib.util
import json
import shutil
import os
import re
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("qh_install", ROOT / "install.py")
I = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(I)          # restart_order is pure: worth asserting directly
APP = "homebox"          # volume + secret + .env + User=: covers all four cases
STACK = "immich"         # 4 containers + a shared .network, in a subfolder

failures = []


def run(*args, stdin="", expected=0):
    # QH_LANG=en so the assertions do not depend on the machine's locale.
    env = {**os.environ, "QH_LANG": "en"}
    r = subprocess.run([sys.executable, str(ROOT / "install.py"), *args],
                       capture_output=True, text=True, input=stdin, cwd=ROOT, env=env)
    if r.returncode != expected:
        failures.append(f"`install.py {' '.join(args)}` exited {r.returncode}, "
                        f"expected {expected}\n{r.stdout}{r.stderr}")
    return r


def check(condition, description):
    if condition:
        print(f"  ok    {description}")
    else:
        print(f"  FAIL  {description}")
        failures.append(description)


def path(home, *parts):
    return Path(home, ".config/containers", *parts)


def scenario_install(home):
    saida = run(APP, "--apply", "--prefix", home).stdout
    marcas = re.findall(r"(?m)^\[(\d+)/(\d+)\] ", saida)
    check(marcas and [int(a) for a, _ in marcas] == list(range(1, len(marcas) + 1)) and all(int(b) == len(marcas) for _, b in marcas),
          f"each step is announced as [n/N] before it runs, in order ({len(marcas)} steps)")
    check(re.search(r"(?m)^\[\d+/\d+\] systemctl --user restart homebox", saida) is not None, "and the restart is one of them")
    check(path(home, "systemd", f"{APP}.container").is_file(), "install copies the unit")
    check(path(home, "volumes", APP, "data").is_dir(), "install creates the volume")
    check(path(home, "env", f"{APP}.env").is_file(), "install writes the .env")
    check(path(home, "secrets", APP).is_dir(), "install generates the secret")


def scenario_no_overwrite(home):
    env = path(home, "env", f"{APP}.env")
    env.write_text("EDITED_BY_THE_USER=1\n")
    again = run(APP, "--apply", "--prefix", home, expected=1)
    check("already installed" in again.stdout and "--reinstall" in again.stdout,
          "installing again refuses, naming the two ways out")
    check(env.read_text() == "EDITED_BY_THE_USER=1\n",
          "the refused install does NOT overwrite an edited .env")
    run(APP, "--reinstall", "--apply", "--prefix", home)
    check("EDITED_BY_THE_USER" not in env.read_text(),
          "--reinstall overwrites the .env")


def scenario_failure(home, tmp):
    """A plan that fails partway must not leave the service stopped, or lie.

    The stop that makes a backup cold is only safe if the start is guaranteed:
    a typo in `--out` used to stop the service, abort at `tar`, never reach the
    start, and still print `done: 1 backup`.
    """
    # Read-only, not missing: a missing --out is created now, and the point of
    # this scenario is a step that fails AFTER the stop, with a start to undo it.
    destino = Path(tmp, "so-leitura")
    destino.mkdir(exist_ok=True)
    destino.chmod(0o500)
    try:
        r = run(APP, "--backup", "--apply", "--prefix", home,
                "--out", str(destino), expected=1)
    finally:
        destino.chmod(0o700)
    saida = r.stdout + r.stderr
    check("FAILED at:" in saida, "a failed backup says where it failed")
    check("putting back what the failure stopped" in saida,
          "and runs the start the failure skipped")
    check("done:" not in saida, "a failed run does NOT print the green done line")
    check("Traceback" not in saida, "no traceback reaches the user")

    # An OSError is not a CalledProcessError: the loop used to let it through.
    # The target is the unit file, not its directory — a read-only directory
    # still allows overwriting a file that is already in it.
    alvo = path(home, "systemd", f"{APP}.container")
    modo = alvo.stat().st_mode
    alvo.chmod(0o400)
    try:
        r = run(APP, "--update", "--apply", "--prefix", home, expected=1)
        saida = r.stdout + r.stderr
        check("FAILED at:" in saida and "Traceback" not in saida,
              "a read-only unit file is reported, not raised")
    finally:
        alvo.chmod(modo)


def scenario_drift(home):
    """An edit made on the host has to survive being *named* before it is lost.

    The plan used to say only `cp unit -> target`, which reads as housekeeping;
    the line a hand had commented out to keep a port closed went with it and
    nothing said so.
    """
    unit = path(home, "systemd", f"{APP}.container")
    original = unit.read_text()
    unit.write_text(original.replace("[Container]",
                                     "[Container]\n# minha linha, escrita na mao"))
    seco = run(APP, "--update", "--prefix", home)
    check("differs" in seco.stdout and "minha linha" in seco.stdout,
          "--update names the host's own line before overwriting it")
    check("# minha linha" in unit.read_text(),
          "the dry run does not touch the file it warned about")
    run(APP, "--update", "--apply", "--prefix", home)
    check("# minha linha" not in unit.read_text(),
          "--apply does go through with the overwrite it announced")
    unit.write_text(original)
    limpo = run(APP, "--update", "--prefix", home)
    check("differs" not in limpo.stdout,
          "a unit matching the repository raises no drift warning")


def scenario_remove_safety(tmp):
    """A removal has to take the units, and only this unit's.

    Two ways it got that wrong. The flat layout — where a service sits whenever
    it gained a `.network` after being installed — left every file on disk
    while `--purge` deleted the data, and reported success: the next
    daemon-reload brought the whole stack back against an empty volume. And
    removing one unit of a stack took the shared `.network` with it, so the
    siblings stopped generating at all.
    """
    home = str(Path(tmp, "stack"))
    run(STACK, "--apply", "--prefix", home)
    sub = path(home, "systemd", STACK)
    check(sub.is_dir(), "the stack installs into its own subfolder")

    r = run(f"{STACK}-postgres", "--remove", "--apply", "--prefix", home)
    restantes = sorted(x.name for x in sub.iterdir())
    check(f"{STACK}-postgres.container" not in restantes,
          "removing one unit takes that unit")
    check(f"{STACK}-net.network" in restantes,
          "and leaves the .network its siblings still declare")
    check("data deleted" not in r.stdout,
          "a remove with no --purge does not claim data was deleted")

    # The flat layout: every unit loose in systemd/, which Service.installed()
    # and strays() both support and plan_remove used to walk straight past.
    plano = str(Path(tmp, "flat"))
    run(STACK, "--apply", "--prefix", plano)
    origem = path(plano, "systemd", STACK)
    for f in origem.iterdir():
        f.rename(path(plano, "systemd", f.name))
    origem.rmdir()
    run(STACK, "--remove", "--purge", "--apply", "--prefix", plano, stdin=f"{STACK}\n")
    sobraram = sorted(x.name for x in path(plano, "systemd").iterdir())
    check(not sobraram, f"a purge on the flat layout takes the units too ({sobraram})")
    check(not path(plano, "volumes", STACK).exists(),
          "and the data, which it already did")


def scenario_backup_restore(home, out):
    data = path(home, "volumes", APP, "data", "db.sqlite")
    data.write_text("backup-state")
    run(APP, "--backup", "--apply", "--prefix", home, "--out", out)
    tgz = next(Path(out).glob(f"{APP}-*.tar.gz"), None)
    check(tgz is not None, "backup produces the .tar.gz")
    if tgz is None:
        return None
    with tarfile.open(tgz) as t:
        inside = t.getnames()
    check(any(n.startswith("volumes/") for n in inside), "backup carries the volume")
    check(any(n.startswith("secrets/") for n in inside), "backup carries the secret")
    check(any(n.startswith("env/") for n in inside), "backup carries the .env")

    # The case the code review caught: in the sandbox the rm ran while the
    # extraction was only announced, so restoring deleted without putting back.
    data.write_text("changed-state")
    leftover = path(home, "volumes", APP, "data", "created-later.txt")
    leftover.write_text("should-not-survive")
    run(APP, "--restore", str(tgz), "--apply", "--prefix", home, stdin=f"{APP}\n")
    check(data.is_file() and data.read_text() == "backup-state",
          "restore puts the backup's content back")
    # And the other one: `tar x` on its own overwrites what is in the archive
    # and leaves the rest — with SQLite, an orphan -wal over an old .db corrupts.
    check(not leftover.exists(), "restore is a swap, not a mix (the new file is gone)")
    return tgz


def scenario_access(tmp):
    """The mode a unit was installed with has to survive reading it back.

    It was recovered by grepping for the comments the render leaves behind,
    which only exist on a unit carrying tsdproxy labels or a proxied port — so
    19 containers answered "both" however they were installed, `qh` reported 14
    services as permanently out of compliance, and `--href-local` was not
    representable at all. `unit_bytes` is pure, so the honest way to read the
    settings back is to render the combinations and see which one matches.
    """
    fonte = Path(ROOT, "apps", "memos", "memos.container")
    alvo = Path(tmp, "memos.container")
    for modo in I.ACCESS_MODES:
        alvo.write_bytes(I.unit_bytes(fonte, modo, False))
        lido = I.installed_access(alvo, fonte)
        check(lido[0] == modo, f"a unit written as --access {modo} reads back as {modo}")
    alvo.write_bytes(I.unit_bytes(fonte, "tailnet", True))
    check(I.installed_access(alvo, fonte) == ("both", False),
          "--href-local is the same unit as --access both: it reads back as both")

    # A unit the mode does not change says so, instead of guessing "both".
    sidecar = Path(ROOT, "apps", "immich", "immich-postgres.container")
    alvo.write_bytes(I.unit_bytes(sidecar, "local", False))
    check(I.installed_access(alvo, sidecar) == (None, False),
          "a unit with no tsdproxy label admits the mode cannot be told")

    # And the two paths that were silently reverting it.
    home = str(Path(tmp, "acc"))
    run(APP, "--apply", "--access", "local", "--prefix", home)
    unidade = path(home, "systemd", f"{APP}.container")
    antes = unidade.read_bytes()
    run(APP, "--reinstall", "--apply", "--prefix", home)
    check(unidade.read_bytes() == antes,
          "--reinstall keeps the mode the host already had")

    casa = str(Path(tmp, "acc2"))
    run(APP, "--apply", "--access", "both", "--href-local", "--prefix", casa)
    u2 = path(casa, "systemd", f"{APP}.container")
    antes_both = u2.read_bytes()
    os.utime(u2, (0, 0))
    run(APP, "--update", "--apply", "--prefix", casa)
    check(u2.read_bytes() == antes_both, "and --update keeps it")

    # A per-service exception survives the update that follows the rule.
    casa3 = str(Path(tmp, "acc3"))
    run("--set-access", "tailnet", "--prefix", casa3)
    run(APP, "--apply", "--prefix", casa3)
    run("--set-access", "local", APP, "--prefix", casa3)
    u3 = path(casa3, "systemd", f"{APP}.container")
    os.utime(u3, (0, 0))
    # Read by the comment `--access local` leaves, not by installed_access: this
    # process renders in the machine's language and the runs above in English.
    local = lambda: "# disabled by --access local: Label=tsdproxy.enable" in u3.read_text()
    run(APP, "--update", "--apply", "--prefix", casa3)
    check(local(), "--set-access MODE APP makes that service local while the rule stays tailnet")
    # exit 1: every service the sandbox never installed is "nothing to do"
    run("--all", "--update", "--apply", "--prefix", casa3, expected=1)
    check(local(), "and `--all --update` does not write it back to the rule")
    run("--set-access", "default", "--prefix", casa3, expected=2)


def scenario_answers(tmp):
    """Six answers the tool gave wrong, each on its own.

    The sharpest: `"unhealthy" in c` was tested before `"unhealthy"`, and
    "unhealthy" contains "healthy" — so a failing container printed green,
    never counted as needing attention, and `--status` exited 0.
    """
    # The real function, not a copy of its logic here: asserting a
    # reimplementation is how the restart-order test passed while the call site
    # was still wrong.
    check(I.estado_do_container("Up 2 hours (unhealthy)") == "unhealthy",
          "an unhealthy container does not read as healthy")
    check(I.estado_do_container("Up 2 hours (healthy)") == "healthy",
          "and a healthy one still does")
    check(I.estado_do_container("Exited (1) 3 minutes ago") == "down",
          "and a stopped one is down")

    # addresses() narrows to the picked unit, like every other accessor.
    s = I.Service("proxmox", None, "proxmox-backup", {"product": "all"})
    check(len(I.addresses(s, "exemplo")) == 1 and len(I.addresses(I.Service("proxmox", None, None, {"product": "all"}), "exemplo")) == 3,
          "a picked unit gets its own address, not the folder's three")

    # ${VAR} volumes reach the branch written for them.
    tipos = dict((f, t) for f, t in
                 ((p, tipo) for p, tipo in I.Service("frigate").volumes()))
    check(any(t is None for t in tipos.values()),
          "a ${VAR} volume is classified, not dropped before the test for it")

    # A typed value is data, not a regex replacement template.
    env = Path(tmp, "v.env")
    env.write_text("BOOT=alpine\n")
    I.set_env_value(env, "BOOT", r"C:\Users\me\x.iso")
    check(env.read_text().strip() == r"BOOT=C:\Users\me\x.iso",
          "a backslash in a typed value is stored, not interpreted")
    I.set_env_value(env, "BOOT", r"\g<0>")
    check(env.read_text().strip() == r"BOOT=\g<0>",
          "and neither is a group reference")

    # --status resolves a unit basename, and says so on a typo.
    home = str(Path(tmp, "st"))
    run("toolbx-ubuntu", "--apply", "--prefix", home)
    # exit 1 because nothing is running in a sandbox, which is what --status is
    # for; the question here is only whether the basename resolved at all.
    r = run("--status", "toolbx-ubuntu", "--prefix", home, expected=1)
    check("toolbx-ubuntu" in r.stdout, "--status accepts a unit basename")
    r = run("--status", "toolbx-ubuntuu", "--prefix", home, expected=1)
    check("not found" in r.stdout, "and a typo is reported, not answered")


def scenario_keepid_reown(tmp):
    """A keep-id unit's folders belong to the host user; an old install left them to a subordinate uid.

    `reown_steps` plans the `podman unshare chown` only where the folder exists and is somebody else's, so an update
    does not list a chown for every keep-id app each time. A different owner is simulated by changing what the process
    thinks its uid is (no root here to chown to a real subuid).
    """
    home = str(Path(tmp, "reown"))
    s = I.Service("ntfy", home)
    dirs = s.keepid_dirs()
    check(dirs and all(d.startswith(home) for d in dirs), "keepid_dirs lists the folders of a keep-id unit under the home")
    check(I.reown_steps(s) == [], "a folder that does not exist yet has nothing to hand back")
    for d in dirs:
        os.makedirs(d)
    check(I.reown_steps(s) == [], "folders already owned by the host user plan no chown")
    real = os.getuid
    try:
        os.getuid = lambda: real() + 1
        passos = I.reown_steps(s)
        check(len(passos) == len(dirs) and all("podman unshare chown -R 0:0" in t for t, _ in passos),
              "a folder owned by someone else plans `podman unshare chown -R 0:0`")
        check(I.reown_steps(s, ["/nowhere"]) == [], "a restore only hands back the folders it carried")
        check(len(I.reown_steps(s, [dirs[0]])) == 1, "and does hand back the one it did carry")
    finally:
        os.getuid = real
    check(I.Service("homebox", home).keepid_dirs() == [] or "keep-id" in Path(ROOT, "apps/homebox/homebox.container").read_text(),
          "a unit without keep-id contributes no folders")


def scenario_backup_first(tmp):
    """`--update --backup-first` packs the data before the update touches anything."""
    home = str(Path(tmp, "bf"))
    dest = str(Path(tmp, "bf-out"))
    run(APP, "--apply", "--prefix", home)
    dados = [Path(v) for v, eh_arquivo in I.Service(APP, home).volumes() if not eh_arquivo]
    dados[0].mkdir(parents=True, exist_ok=True)
    (dados[0] / "dado.txt").write_text("importante")
    for f in path(home, "systemd").rglob("*.container"):
        os.utime(f, (0, 0))
    r = run(APP, "--update", "--backup-first", dest, "--prefix", home)
    check("tar czf" in r.stdout and "backup before the update" in r.stdout, "an update with something to do plans the backup first")
    check(r.stdout.index("tar czf") < r.stdout.index("cp "), "and the backup comes before the units are copied")
    run(APP, "--update", "--backup-first", dest, "--apply", "--prefix", home)
    arquivos = list(Path(dest).glob("*.tar.gz"))
    check(len(arquivos) == 1 and oct(arquivos[0].stat().st_mode & 0o777) == "0o600" and oct(Path(dest).stat().st_mode & 0o777) == "0o700",
          "the backup holds the secrets: the file is 0600 and the folder made for it 0700")
    r = run(APP, "--update", "--prefix", home)
    check("tar czf" not in r.stdout, "without the flag no backup is planned")
    # a data folder this user cannot list (a database's, owned by the container's uid) used to make the sum 0 and the backup vanish without a word
    I.SANDBOX = True
    antes = I.tree_bytes
    try:
        I.tree_bytes = lambda caminho: None
        passos, avisos = I.plan_backup_first(I.Service(APP, home), dest)
        check(passos and any("not measured" in a for a in avisos), "a data folder whose size cannot be read is still backed up, and the warning says it was not measured")
    finally:
        I.tree_bytes = antes
        I.SANDBOX = False
    # only the default folder is pruned, and only this app's archives: the newest two stay
    pasta = Path(tmp, "prune")
    pasta.mkdir()
    for n in (f"{APP}-20260101-000000", f"{APP}-20260102-000000", f"{APP}-20260103-000000", f"{APP}-extra-20250101-000000", f"{APP}-keep-me"):
        (pasta / f"{n}.tar.gz").write_text("x")
    I.prune_backups(pasta, APP)
    check(sorted(f.name for f in pasta.iterdir()) == sorted(f"{n}.tar.gz" for n in (f"{APP}-20260102-000000", f"{APP}-20260103-000000", f"{APP}-extra-20250101-000000", f"{APP}-keep-me")),
          "the prune keeps the newest two of the app and leaves every other file alone")
    I.SANDBOX, padrao = True, I.BACKUP_FIRST_DIR
    try:
        passos, _ = I.plan_backup_first(I.Service(APP, home), str(pasta))
        check(not any(d.startswith("rm ") for d, _ in passos), "a folder someone chose is never pruned")
        I.BACKUP_FIRST_DIR = str(pasta)
        passos, _ = I.plan_backup_first(I.Service(APP, home), str(pasta))
        textos = [d.split()[0] for d, _ in passos]
        check("rm" in textos and textos.index("rm") > textos.index("tar"), "the default folder is pruned, after the new archive is written")
    finally:
        I.SANDBOX, I.BACKUP_FIRST_DIR = False, padrao
    import argparse
    ns = lambda **kw: argparse.Namespace(**{"update": True, "prefix": None, "backup_first": None, "no_backup_first": False, **kw})
    check(I.backup_first_default(ns()) == I.BACKUP_FIRST_DIR, "on a real host an update takes the backup first by default")
    check(I.backup_first_default(ns(no_backup_first=True)) is None, "--no-backup-first turns it off")
    check(I.backup_first_default(ns(prefix="/tmp/x")) is None, "a sandbox (--prefix) does not write backups unless asked")
    check(I.backup_first_default(ns(backup_first="/tmp/d")) == "/tmp/d", "a folder given with --backup-first is kept")
    check(I.backup_first_default(ns(update=False)) is None, "only --update asks for it")


def scenario_image_digest(tmp):
    """The version pin carries the digest of what was pulled: the tag can be rewritten in the registry, the digest cannot."""
    d1, d2 = "sha256:" + "a" * 64, "sha256:" + "b" * 64
    real = I.run_read
    try:
        I.run_read = lambda cmd: json.dumps([f"docker.io/x/y@{d1}"]) if "inspect" in cmd and "image" in cmd else None
        check(I.image_digest("docker.io/x/y:1.2") == d1, "the digest comes from the local copy's RepoDigests")
        I.run_read = lambda cmd: json.dumps(["docker.io/other/z@" + d2]) if "image" in cmd else None
        check(I.image_digest("docker.io/x/y:1.2") is None, "a digest of another repository is not taken")
        def duas(cmd):
            if "image" in cmd:
                return json.dumps([f"docker.io/x/y@{d1}", f"docker.io/x/y@{d2}"])
            return '{"manifests": []}' if cmd[-1].endswith(d2) else '{"layers": []}'
        I.run_read = duas
        check(I.image_digest("docker.io/x/y:1.2") == d2, "with two digests, the multi-arch index wins over a single manifest")
        I.run_read = lambda cmd: "not json"
        check(I.image_digest("docker.io/x/y:1.2") is None, "an unreadable answer is no digest, not a crash")
    finally:
        I.run_read = real
    check(I.with_digest(f"docker.io/x/y:1.2@{d1}") == f"docker.io/x/y:1.2@{d1}", "an image that already has a digest is left alone")
    pin = Path(tmp, "pin.container")
    I.imagepin.write_pin(pin, f"docker.io/x/y:1.2@{d1}", "1.1")
    lido = I.imagepin.read_pin(pin)
    check(lido["image"] == f"docker.io/x/y:1.2@{d1}" and I.imagepin.tag_of(lido["image"]) == "1.2"
          and I.imagepin.image_repo(lido["image"]) == "docker.io/x/y", "the drop-in keeps tag and digest, and both are still readable")


def scenario_env_moved(tmp):
    """What a unit used to say as `Environment=` now lives in its env file; an update carries it over to the file the host already has."""
    home = str(Path(tmp, "envm"))
    run("ntfy", "--apply", "--prefix", home)
    unit = path(home, "systemd", "ntfy.container")
    env = path(home, "env", "ntfy.env")
    check("Environment=" not in unit.read_text() and "NTFY_BEHIND_PROXY=true" in env.read_text(),
          "a fresh install has the variables in the env file and none inline")
    # the host as an earlier version left it: the lines inline, the env file without them (and edited by the person)
    unit.write_text(unit.read_text().replace("EnvironmentFile=", "Environment=NTFY_BEHIND_PROXY=true\nEnvironment=NTFY_AUTH_DEFAULT_ACCESS=deny-all\nEnvironment=NTFY_LISTEN_HTTP=:2586\nEnvironmentFile=", 1))
    kept = "".join(l + "\n" for l in env.read_text().splitlines() if not l.startswith(("NTFY_BEHIND_PROXY", "NTFY_AUTH_DEFAULT_ACCESS", "NTFY_LISTEN_HTTP")))
    env.write_text(kept + "NTFY_LISTEN_HTTP=:9999\n")
    r = run("ntfy", "--update", "--prefix", home)
    check("Environment= moved to the env file" in r.stdout, "the update plans to carry the variables over")
    run("ntfy", "--update", "--apply", "--prefix", home)
    texto = env.read_text()
    check("NTFY_BEHIND_PROXY=true" in texto and "NTFY_AUTH_DEFAULT_ACCESS=deny-all" in texto, "the variables the file lacked are appended")
    check("NTFY_LISTEN_HTTP=:9999" in texto and texto.count("NTFY_LISTEN_HTTP=") == 1, "one the person already set is left as they set it")
    check("Environment=" not in unit.read_text(), "and the unit no longer carries them")
    # an app removed and installed again: the env file the removal kept lacks what the example says now
    run("ntfy", "--remove", "--apply", "--prefix", home)
    env.write_text("".join(l + "\n" for l in env.read_text().splitlines() if not l.startswith("NTFY_BEHIND_PROXY")))
    run("ntfy", "--apply", "--prefix", home)
    check("NTFY_BEHIND_PROXY=true" in env.read_text(), "an install over the env file a removal kept appends the lines it lacks")
    # an env file left readable by others is brought back to the user alone, by an update and by an install
    os.chmod(env, 0o644)
    r = run("ntfy", "--update", "--prefix", home)
    check("chmod 600" in r.stdout, "an update plans to close an env file that others can read")
    run("ntfy", "--update", "--apply", "--prefix", home)
    check(oct(env.stat().st_mode & 0o777) == "0o600", "and does")
    # a unit that had no env file at all
    run("anki", "--apply", "--prefix", home)
    u2, e2 = path(home, "systemd", "anki.container"), path(home, "env", "anki.env")
    u2.write_text(u2.read_text().replace("EnvironmentFile=%h/.config/containers/env/anki.env\n", "Environment=SYNC_HOST=0.0.0.0\n"))
    e2.unlink()
    run("anki", "--update", "--apply", "--prefix", home)
    check(e2.exists() and "SYNC_HOST=0.0.0.0" in e2.read_text(), "a host whose unit had no env file gets it written from the example")


def scenario_update_gaps(tmp):
    """An update is the weekly command, and it did less than an install.

    A version that adds a `Volume=` or a `User=` was copied and then died at
    the restart, because rule 6 was enforced on install only. The restart order
    went main-first, so the unit the tool followed to healthy was torn down
    twice more by its own dependencies. And on the flat-to-subfolder migration
    the drift warning compared against a file that did not exist yet, so a hand
    edit went out with the stray removal without a word.
    """
    check(I.restart_order(sorted(Path(ROOT, "apps", "owntracks").glob("*.container")))
          == ["owntracks-mosquitto", "owntracks-recorder", "owntracks-frontend"],
          "a two-deep chain orders dependencies first, main last")

    # And the plan has to USE it: asserting the function alone passed while the
    # call site still went main-first.
    ordenado = str(Path(tmp, "ordem"))
    run(STACK, "--apply", "--prefix", ordenado)
    for f in path(ordenado, "systemd", STACK).iterdir():
        os.utime(f, (0, 0))
    r = run(STACK, "--update", "--prefix", ordenado)
    reinicios = [l.split("restart ")[1].split()[0]
                 for l in r.stdout.splitlines() if "systemctl --user restart" in l]
    # a unit that itself requires the main one (immich's machine learning, which the main unit only wants) is restarted after it
    dependentes = {"immich-machine-learning"}
    reinicios = [u for u in reinicios if u not in dependentes]
    check(reinicios and reinicios[-1] == STACK,
          f"the plan restarts the main unit last ({reinicios})")

    home = str(Path(tmp, "upd"))
    run(APP, "--apply", "--prefix", home)
    unidade = path(home, "systemd", f"{APP}.container")

    # A missing volume directory is created by the update, not left to podman.
    alvo = path(home, "volumes", APP, "data")
    shutil.rmtree(alvo)
    unidade.write_text(unidade.read_text().replace("Image=", "# touched\nImage=", 1))
    r = run(APP, "--update", "--prefix", home)
    check(f"mkdir -p {alvo}" in r.stdout, "an update creates a Volume= that is missing")

    # The drift warning has to read the file that is actually there.
    plano = str(Path(tmp, "upd-flat"))
    run(STACK, "--apply", "--prefix", plano)
    origem = path(plano, "systemd", STACK)
    for f in origem.iterdir():
        f.rename(path(plano, "systemd", f.name))
    origem.rmdir()
    alvo = path(plano, "systemd", f"{STACK}.container")
    alvo.write_text(alvo.read_text().replace("[Container]", "[Container]\n# minha linha", 1))
    r = run(STACK, "--update", "--prefix", plano)
    check("minha linha" in r.stdout,
          "and names a hand edit even when the unit is moving address")


def scenario_sandbox(tmp):
    """--prefix promises not to touch the real host. It was touching it.

    `find_tailnet` read the real $HOME, so a rehearsal wrote the live tailnet
    name into the sandbox `.env` files and printed it — the leak CLAUDE.md
    records as having already happened once, "num bloco que mostrava a saída do
    install.py", and CI builds one sandbox per app exactly this way.
    """
    home = str(Path(tmp, "caixa"))
    env = {**os.environ, "QH_LANG": "en", "TAILNET": "segredo-de-teste"}
    r = subprocess.run([sys.executable, str(ROOT / "install.py"), APP,
                        "--apply", "--prefix", home],
                       capture_output=True, text=True, cwd=ROOT, env=env)
    escrito = "".join(f.read_text(errors="replace")
                      for f in Path(home).rglob("*") if f.is_file())
    check("segredo-de-teste" not in (r.stdout + r.stderr),
          "a sandbox run does not print the tailnet name")
    check("segredo-de-teste" not in escrito,
          "and does not write it into the files it creates")
    # postiz is one of the few units that still names the tailnet (in Environment=), so the
    # variable has something to stay a variable in
    r2 = subprocess.run([sys.executable, str(ROOT / "install.py"), "postiz", "--apply", "--prefix", home],
                        capture_output=True, text=True, cwd=ROOT, env=env)
    escrito2 = "".join(f.read_text(errors="replace") for f in Path(home).rglob("postiz*.container"))
    check("segredo-de-teste" not in (r2.stdout + r2.stderr) + escrito2, "a unit that names the tailnet does not get the real name either")
    check("${TAILNET}" in escrito2, "the unit keeps the variable instead")

    # Credentials are not world-readable, wherever they land.
    for f in [path(home, "env", f"{APP}.env"),
              *Path(path(home, "secrets", APP)).glob("*.txt")]:
        check(oct(f.stat().st_mode)[-3:] == "600", f"{f.name} is 0600")
    check(oct(path(home, "secrets", APP).stat().st_mode)[-3:] == "700",
          "and the secrets directory is 0700")

    # --verify consults systemd, podman and the tailnet; a sandbox has none.
    r = run(APP, "--verify", "--prefix", home, expected=2)
    check("--prefix" in (r.stdout + r.stderr),
          "--verify refuses under --prefix instead of asking the real host")


def scenario_archive_safety(tmp):
    """What a backup promises: it can be restored, and only over its own service.

    Three ways it did not. A per-unit archive was refused by the same tool that
    wrote it, because the identity check cut every entry to two path components
    before comparing against full-depth paths. The check passed on ONE matching
    entry, so the rest of the tar — another service's units and secrets — came
    along. And the volume was deleted before tar ran, so an archive tar gave up
    on left the data gone with nothing put back.
    """
    home = str(Path(tmp, "arq"))
    out = str(Path(tmp, "arq-out"))
    unidade = "toolbx-ubuntu"
    run(unidade, "--apply", "--prefix", home)
    run(unidade, "--backup", "--apply", "--prefix", home, "--out", out)
    tgz = sorted(Path(out).glob(f"{unidade}-*.tar.gz"))
    check(bool(tgz), "a single unit of a stack can be backed up")
    if not tgz:
        return
    r = run(unidade, "--restore", str(tgz[0]), "--apply", "--prefix", home,
            stdin=f"{unidade}\n")
    check("restored." in r.stdout, "and the same tool takes it back")

    # One matching entry must not license the whole tar.
    mal = Path(tmp, "mal")
    (mal / "volumes" / "toolbx" / "ubuntu").mkdir(parents=True, exist_ok=True)
    (mal / "secrets" / "vaultwarden").mkdir(parents=True, exist_ok=True)
    (mal / "secrets" / "vaultwarden" / "admin-token.txt").write_text("stolen\n")
    envenenado = Path(tmp, "poison.tar.gz")
    subprocess.run(["tar", "czf", str(envenenado), "-C", str(mal),
                    "volumes/toolbx", "secrets/vaultwarden"], check=True)
    r = run(unidade, "--restore", str(envenenado), "--prefix", home, expected=1)
    check("secrets/vaultwarden" in r.stdout,
          "an archive carrying another service's paths is refused, naming them")

    # A tar that fails must not have deleted anything first.
    vivo = path(home, "volumes", "toolbx", "ubuntu")
    antes = sorted(x.name for x in vivo.rglob("*"))
    truncado = Path(tmp, "truncado.tar.gz")
    truncado.write_bytes(tgz[0].read_bytes()[:200])
    r = run(unidade, "--restore", str(truncado), "--apply", "--prefix", home,
            stdin=f"{unidade}\n", expected=1)
    check("Traceback" not in (r.stdout + r.stderr),
          "a truncated archive is reported, not raised")
    check(sorted(x.name for x in vivo.rglob("*")) == antes,
          "and the live data is still there")


def scenario_restore_refuses(home, tgz, out):
    run(APP, "--restore", str(Path(out) / "missing.tar.gz"), "--apply",
        "--prefix", home, stdin=f"{APP}\n", expected=1)
    check(True, "restoring a missing file exits 1")

    other = "traccar"
    r = run(other, "--restore", str(tgz), "--apply", "--prefix", home,
            stdin=f"{other}\n", expected=1)
    check(f"{APP}" in r.stdout and "carries paths that are not" in r.stdout,
          "restore refuses a .tar.gz from another service, naming what is foreign")

    broken = Path(out) / "broken.tar.gz"
    broken.write_bytes(b"this is not a tar")
    run(APP, "--restore", str(broken), "--apply", "--prefix", home,
        stdin=f"{APP}\n", expected=1)
    check(True, "restoring an unreadable file exits 1")


def scenario_remove(home):
    run(APP, "--remove", "--apply", "--prefix", home)
    check(not path(home, "systemd", f"{APP}.container").exists(),
          "remove takes the unit away")
    check(path(home, "volumes", APP).is_dir(), "remove KEEPS the data")

    run(APP, "--remove", "--purge", "--apply", "--prefix", home, stdin="wrong\n",
        expected=1)
    check(path(home, "volumes", APP).is_dir(),
          "a cancelled purge deletes nothing")

    run(APP, "--remove", "--purge", "--apply", "--prefix", home, stdin=f"{APP}\n")
    check(not path(home, "volumes", APP).exists(), "a confirmed purge deletes the volume")
    check(not path(home, "env", f"{APP}.env").exists(), "purge deletes the .env")


def scenario_recovery(tmp):
    """The recovery runbook, exercised: a wiped machine plus a .tar.gz.

    It exists so the order documented in the README does not go stale on its
    own — install first, restore afterwards.
    """
    home, out = str(Path(tmp) / "dr-home"), str(Path(tmp) / "dr-bkp")
    Path(out).mkdir(parents=True)
    run(APP, "--apply", "--prefix", home)
    data = path(home, "volumes", APP, "data", "db.sqlite")
    data.write_text("irreplaceable-data")
    run(APP, "--backup", "--apply", "--prefix", home, "--out", out)
    tgz = next(Path(out).glob(f"{APP}-*.tar.gz"))

    shutil.rmtree(home)                      # the machine died
    Path(home).mkdir(parents=True)

    # Restoring without installing has to refuse, with the command that fixes
    # it, instead of blowing up halfway through the extraction.
    r = run(APP, "--restore", str(tgz), "--apply", "--prefix", home,
            stdin=f"{APP}\n", expected=1)
    check("is not installed" in r.stdout,
          "restore on a wiped machine tells you to install first")

    run(APP, "--apply", "--prefix", home)
    run(APP, "--restore", str(tgz), "--apply", "--prefix", home, stdin=f"{APP}\n")
    check(data.is_file() and data.read_text() == "irreplaceable-data",
          "install + restore recovers the data on a wiped machine")
    check(path(home, "secrets", APP).is_dir() and
          path(home, "env", f"{APP}.env").is_file(),
          "recovery brings back the secret and the .env")


def scenario_local(home):
    import json
    run("memos", "--apply", "--prefix", home, "--local")
    # A glob rather than a fixed path: a service with 2+ Quadlet files goes into
    # a subfolder under systemd/, and memos is one of them (it has a .network).
    unit = next(path(home, "systemd").rglob("memos.container")).read_text()
    check("# disabled by --access local: Label=tsdproxy.enable" in unit and "Label=homepage" not in unit,
          "--local turns the tsdproxy labels off, and the unit carries no dashboard labels")
    cat = json.loads(run("--catalog", "memos", "--prefix", home).stdout)["apps"][0]
    web = cat["web"][0]
    check(web["local"] and web["local"].startswith("http://") and web["tailnet"] is None,
          f"--catalog still gives the LAN address, and no tailnet one without a tailnet ({web['local']})")
    pl_pg = json.loads(run("--catalog", "paperless-ngx", "--option", "database=postgres", "--prefix", home).stdout)["apps"][0]
    pl_sq = json.loads(run("--catalog", "paperless-ngx", "--prefix", home).stdout)["apps"][0]
    check("paperless-ngx-postgres" in [u["unit"] for u in pl_pg["units"]] and pl_pg["options"][0]["chosen"] == "postgres"
          and "paperless-ngx-postgres" not in [u["unit"] for u in pl_sq["units"]],
          "--catalog APP --option K=V: the units of that choice, without installing anything (the default leaves the optional one out)")
    run("any-sync-bundle", "--option", "mode=external", "--apply", "--prefix", home)
    dropin = next(path(home, "systemd").rglob("any-sync-bundle.container.d/20-options.conf")).read_text()
    check("HealthCmd=none" in dropin and "Notify=false" in dropin and "ExecStartPost=" in dropin,
          "options: the -minimal image has no shell, so the mode turns the in-container probe off and waits for the port from the host")
    check("User=1000" in dropin and "AddCapability=\n" in dropin,
          "options: with no embedded MongoDB the external mode runs the bundle as 1000 and clears the capabilities the all-in-one unit keeps")
    check(next(path(home, "env").rglob("any-sync-bundle-redis.env")).read_text().count("REDIS_MAXMEMORY=256mb") == 1,
          "options: the redis container has an .env of its own (any-sync-bundle-redis.env), from its own example")
    envf = next(path(home, "env").rglob("any-sync-bundle.env"))
    check("-minimal" in dropin and "Requires=any-sync-bundle-mongo.service any-sync-bundle-redis.service" in dropin and "ANY_SYNC_BUNDLE_INIT_MONGO_URI" not in dropin,
          "options: the external mode puts the -minimal image and the two units it needs on the main unit (the variables go to the .env, not here)")
    check("\nANY_SYNC_BUNDLE_INIT_MONGO_URI=mongodb://mongo:27017/?replicaSet=rs0" in envf.read_text() and "\nANY_SYNC_BUNDLE_INIT_REDIS_URI=redis://redis:6379/" in envf.read_text(),
          "options: the external mode turns its variables on in the .env, where they can be seen and edited")
    envf.write_text(envf.read_text().replace("redis://redis:6379/", "redis://meu-redis:6379/").replace("\nANY_SYNC_BUNDLE_INIT_MONGO_URI=mongodb://mongo:27017/?replicaSet=rs0", "\n# ANY_SYNC_BUNDLE_INIT_MONGO_URI=old"))
    run("any-sync-bundle", "--update", "--apply", "--prefix", home)
    texto_env = envf.read_text()
    check("redis://meu-redis:6379/" in texto_env and "\nANY_SYNC_BUNDLE_INIT_MONGO_URI=mongodb://mongo:27017/?replicaSet=rs0" in texto_env,
          "options: an update keeps a value the person changed and turns on one that is off (an install from before the variables moved to the .env)")
    run("any-sync-bundle", "--apply", "--local", "--prefix", f"{home}/enderecolan")
    env_lan = next(path(f"{home}/enderecolan", "env").rglob("any-sync-bundle.env")).read_text()
    check(re.search(r"^ANY_SYNC_BUNDLE_INIT_EXTERNAL_ADDRS=\d+\.\d+\.\d+\.\d+$", env_lan, re.M) and "${APP_ADDRS}" not in env_lan and "<your-" not in env_lan,
          "the address the clients use comes from the access rule: --local writes the host's LAN address (no placeholder, no ${APP_ADDRS} left)")
    run("any-sync-bundle", "--apply", "--prefix", f"{home}/enderecotn")
    env_tn = next(path(f"{home}/enderecotn", "env").rglob("any-sync-bundle.env")).read_text()
    check("EXTERNAL_ADDRS=any-sync." in env_tn and "${APP_ADDRS}" not in env_tn, "on the tailnet it is the name tsdproxy gives the app (the tailnet placeholder in a sandbox)")
    cat_dl = subprocess.run([sys.executable, "-c", "import install as I; from pathlib import Path; "
                          "print(I.catalog_entry('any-sync-bundle', Path('/nonexistent'), '', {}, {}, {}, {})['downloads'])"],
                         capture_output=True, text=True, cwd=Path(__file__).parent).stdout
    check("any-sync-bundle/data/client-config.yml" in cat_dl, "the app's page offers the file it generates for the client (app.json downloads, under the app's volume folder)")
    vm1 = run("macos", "--choice", "VERSION=14", "--prefix", f"{home}/vm1").stdout
    check("macos-sonoma.container" in vm1 and "windows" not in vm1 and "restart macos-sonoma" in vm1 and "volumes/macos-sonoma/storage" in vm1,
          "each system is an app of its own: macOS Sonoma installs as macos-sonoma, its folder of data, and starts it")
    run("windows", "--choice", "VERSION=2003", "--choice", "LANGUAGE=Portuguese", "--apply", "--prefix", f"{home}/vmw")
    env_vmw = next(Path(f"{home}/vmw/.config/containers/env").glob("windows-server-2003.env")).read_text()
    check(re.search(r"^VERSION=2003$", env_vmw, re.M) and re.search(r"^LANGUAGE=Portuguese$", env_vmw, re.M),
          "an answer given with --choice (the install form's) is written in the .env before the first start, with no terminal")
    check(re.search(r"^REGION=pt-BR$", env_vmw, re.M) and re.search(r"^KEYBOARD=pt-BR$", env_vmw, re.M),
          "the language answered also sets its region and keyboard (choices/LANGUAGE-Portuguese.env.example)")
    run("windows-server-2003", "--remove", "--purge", "--apply", "--prefix", f"{home}/vmw", stdin="windows-server-2003\n")
    dsm1 = run("dsm", "--prefix", f"{home}/dsm1").stdout
    check("dsm.container" in dsm1 and "dsm.env" in dsm1 and "restart dsm" in dsm1, "dsm installs the DSM VM")
    tor1 = run("tor", "--prefix", f"{home}/tor1").stdout
    check("tor.container" in tor1 and "restart tor" in tor1 and "/volumes/tor/data" in tor1, "tor installs its container and the folder of its state")
    tb1 = run("toolbx", "--option", "system=arch", "--prefix", f"{home}/tb1").stdout
    check("toolbx-arch.container" in tb1 and "toolbx-fedora.container" not in tb1 and "20-options.conf" not in tb1 and "restart toolbx-arch" in tb1,
          "toolbx with one system installs just that shell, with no drop-in naming itself, and starts it")
    tb4 = run("toolbx", "--option", "system=all", "--prefix", f"{home}/tb4").stdout
    check(all(f"toolbx-{x}.container" in tb4 for x in ("arch", "fedora", "rhel", "ubuntu")), "toolbx with the four systems installs all the shells")
    ext_plano = run("any-sync-bundle", "--option", "mode=external", "--prefix", f"{home}/nolog").stdout
    aio_plano = run("any-sync-bundle", "--option", "mode=aio", "--prefix", f"{home}/aiolog").stdout
    check("restart any-sync-bundle  (follows the log" in aio_plano.replace("systemctl --user ", "") and "restart any-sync-bundle  (follows the log" not in ext_plano.replace("systemctl --user ", ""),
          "options: a mode that turns the probe off does not announce 'follows the log while it starts' (nothing holds the start); the all-in-one still does")
    p44 = run("any-sync-bundle", "--option", "mode=external44", "--prefix", f"{home}/avx").stdout
    check("podman pull docker.io/mongo:4.4" in p44 and "mongo:8.0.4" not in p44 and "-minimal" in p44,
          "options: the external44 mode brings MongoDB 4.4 (a CPU without AVX), not 8.0, with the -minimal bundle")
    unidade = next(path(home, "systemd").rglob("any-sync-bundle.container"))
    arq = next(path(home, "systemd").rglob("any-sync-bundle.container.d/20-options.conf"))
    unidade.write_text(unidade.read_text().replace("1.7.0-2026-10-12", "1.6.0-2026-08-18")); arq.write_text(arq.read_text().replace("-minimal", "-OLD"))
    run("any-sync-bundle", "--update", "--apply", "--prefix", home)
    check("1.7.0-2026-10-12-minimal" in arq.read_text() and "-OLD" not in arq.read_text(),
          "options: an update rewrites the drop-in with the repository's tag and the variant (the image does not stay behind)")
    check("podman pull ghcr.io/grishy/any-sync-bundle:1.7.0-2026-10-12-minimal" in run("any-sync-bundle", "--option", "mode=external", "--prefix", f"{home}/novo").stdout,
          "options: the plan pulls the image of the chosen mode (the -minimal variant), not the plain one")
    check(cat["added"] is None or (isinstance(cat["added"], int) and cat["added"] > 1_600_000_000),
          f"--catalog says when the app first appeared in the history (an epoch), or nothing outside a clone ({cat['added']})")


def scenario_catalog(home):
    """--catalog is what a front end reads: valid JSON, every app, the host's state."""
    import json
    r = run("--catalog", "--prefix", home)
    try:
        cat = json.loads(r.stdout)
    except ValueError:
        check(False, "--catalog prints JSON and nothing else")
        return
    apps = {a["id"]: a for a in cat["apps"]}
    pastas = {p.parent.name for p in (ROOT / "apps").glob("*/*.container")}
    check(set(apps) == pastas, "--catalog lists every folder that has a .container")
    sem = sorted(a for a, x in apps.items()
                 if not (x["icon"] and x["description"]["en"] and x["description"]["pt"]))
    check(not sem, "every app has an icon and both descriptions from the READMEs"
          + (f" (missing: {', '.join(sem)})" if sem else ""))
    grupos = {x["category"]["en"] for x in apps.values() if x["category"]}
    check(apps["windows"]["category"] == {"en": "Self-Hosting Platforms", "pt": "Plataformas de autohospedagem"}
          and apps["windows"]["group"] == {"en": "Dev & infrastructure", "pt": "Dev e infraestrutura"}
          and all(g and '"' not in g for g in grupos),
          "--catalog takes the category from app.json category, in both languages")
    # the tree the panel draws its side bar from: the site's order, only categories with an app, each with its count
    arv = cat["categories"]
    contados = {c["en"]: c["count"] for g in arv for c in g["categories"]}
    contados.update({k["en"]: k["count"] for g in arv for c in g["categories"] for k in c["children"]})     # a kind is counted too, and its category counts it
    check([g["group"]["en"] for g in arv][:2] == ["Media", "Files & documents"] and "Groupware" not in contados
          and sum(c["count"] for g in arv for c in g["categories"]) + cat["without_category"] == len(apps)
          and all(contados[x["category"]["en"]] > 0 for x in apps.values() if x["category"]),
          "--catalog hands out the categories by group, with the count of each, and the apps that have none")
    media = next(c for g in arv for c in g["categories"] if c["en"] == "Media Streaming")
    check(sum(k["count"] for k in media["children"]) + sum(1 for x in apps.values() if x["category"] and x["category"]["en"] == "Media Streaming") == media["count"]
          and apps["jellyfin"]["category"]["en"] == "Media Servers" and apps["jellyfin"]["parent"]["en"] == "Media Streaming"
          and apps["jellyfin"]["group"]["en"] == "Media" and apps["jellyfin"]["category"]["en"] in {k["en"] for k in media["children"]}
          and next(g for g in arv if g["group"]["en"] == "Media")["group"]["icon"] == "film-strip" and media["icon"] == "broadcast",
          "--catalog hands out the kinds under their category: the app's category is the kind, `parent` is the category, the count sums, every node has an icon")
    def filtrado(*args):
        o = json.loads(run("--catalog", "--prefix", home, *args).stdout)
        return o, {x["id"] for x in o["apps"]}
    check({"jellyfin", "plex"} <= filtrado("--category", "Media Streaming")[1] <= filtrado("--group", "Media")[1]
          and "jellyfin" in filtrado("--category", "Media Servers")[1] and "navidrome" not in filtrado("--category", "Media Servers")[1],
          "--category takes the kinds of the category, and --category with a kind takes only that kind")
    o1, so_wikis = filtrado("--category", "Wikis")
    o2, so_pt = filtrado("--category", "wikis")
    o3, grupo = filtrado("--group", "Notas e conhecimento")
    o4, ambos = filtrado("--group", "Notes & knowledge", "--category", "Proxy")
    check(so_wikis and so_wikis == so_pt and all(apps[i]["category"]["en"] == "Wikis" for i in so_wikis)
          and grupo >= so_wikis and all(apps[i]["group"]["en"] == "Notes & knowledge" for i in grupo)
          and not ambos and o1["categories"] == arv,
          "--catalog --category and --group filter the apps, in English or Portuguese, and leave the tree whole")
    check(run("--catalog", "--prefix", home, "--category", "Nope", expected=1).returncode == 1
          and run("--catalog", "--prefix", home, "--group", "Nope", expected=1).returncode == 1, "--catalog refuses a category or group that does not exist")
    check(apps[APP]["installed"] and all(u["installed"] for u in apps[APP]["units"]),
          "--catalog sees the sandbox install")
    check(not apps[STACK]["installed"], "--catalog does not see what was never installed")
    check(cat["tailnet"] is False, "--catalog under --prefix never reads the real tailnet")
    manuais = [s["secret"] for s in apps["vaultwarden"]["asks"]["secrets"]]
    check(manuais == ["vaultwarden-admin-token"],
          "--catalog names the `manual` secrets a form has to ask for")
    one = json.loads(run("--catalog", APP, "--prefix", home).stdout)
    check([a["id"] for a in one["apps"]] == [APP], "--catalog APP narrows to that service")


def scenario_override(tmp):
    """A customization is a drop-in beside the unit: qh sees it, keeps it, and removes it with the unit."""
    import json
    O = I.overrides
    home = str(Path(tmp, "ov"))
    run(APP, "--apply", "--prefix", home)
    unit = path(home, "systemd", f"{APP}.container")
    base = O.base_of(unit.read_text())
    texto = f"# base={O.base_hash(base)}\n[Container]\nEnvironment=\nEnvironment=NOVA=1\n"
    O.write_override(unit, texto)

    cat = json.loads(run("--catalog", APP, "--prefix", home).stdout)["apps"][0]
    check(cat["units"][0]["override"] is True, "--catalog says which unit carries a customization")
    check(json.loads(run("--catalog", "--prefix", str(Path(tmp, "vazio"))).stdout)["apps"][0]["units"][0]["override"] is False,
          "and false where there is none")
    # exit 1: nothing is running in a sandbox, which --status counts as needing attention
    check("customized" in run("--status", "--prefix", home, expected=1).stdout, "--status marks it")

    # An update leaves the drop-in alone and says so; the unit is made stale so there is something to update.
    unit.write_text(unit.read_text() + "# stale\n")
    out = run(APP, "--update", "--prefix", home).stdout
    check("keeps its customization" in out, "--update says it keeps the customization")
    check(O.read_override(unit) == texto, "and does not touch the file")
    # One written against another version of the unit is flagged, not silently kept.
    O.write_override(unit, texto.replace(O.base_hash(base), "0" * 16))
    check("older version of the unit" in run(APP, "--update", "--prefix", home).stdout,
          "a customization written against an older unit is flagged")
    run(APP, "--update", "--apply", "--prefix", home)
    check(O.read_override(unit) is not None, "--update --apply keeps the drop-in")

    run(APP, "--remove", "--apply", "--prefix", home)
    check(O.read_override(unit) is None and not O.dropin_path(unit).parent.exists(),
          "--remove takes the customization with the unit")


def scenario_custom_unit(tmp):
    """A `.container` the person rewrote whole stands in for the repository's: install, update, catalog and plan see it."""
    import json
    home = str(Path(tmp, "cu"))
    custom = Path(home, ".config/quadlet-homelab/custom-units", APP, f"{APP}.container")
    repo = Path(I.APPS, APP, f"{APP}.container").read_text()
    custom.parent.mkdir(parents=True)
    custom.write_text(repo.replace("[Container]", "[Container]\nLabel=qh.meu=sim", 1))
    run(APP, "--apply", "--prefix", home)
    unit = path(home, "systemd", f"{APP}.container")
    check("qh.meu=sim" in unit.read_text(), "the install writes the person's own unit, not the repository's")
    cat = json.loads(run("--catalog", APP, "--prefix", home).stdout)["apps"][0]
    check(cat["units"][0]["custom_unit"] is True and cat["units"][0]["drift"] is None, "--catalog says it is custom, and it is not drift")
    unit.write_text(unit.read_text() + "# stale\n")
    check("custom-units" in run(APP, "--update", "--prefix", home).stdout, "the update plan names the person's own file as the source")
    run(APP, "--update", "--apply", "--prefix", home)
    check("qh.meu=sim" in unit.read_text() and "# stale" not in unit.read_text(), "--update --apply rewrites from the person's unit")
    custom.unlink()
    run(APP, "--update", "--apply", "--prefix", home)
    check("qh.meu=sim" not in unit.read_text(), "without it, back to the repository's")
    run(APP, "--remove", "--apply", "--prefix", home)


def scenario_deprecated(tmp):
    """A service marked deprecated in app.json: qh warns, the catalog says so, `--all` leaves it out.

    Run from a copy of the repository, because the marking lives in a file of the repo."""
    import json
    raiz = Path(tmp, "dep-repo")
    raiz.mkdir()
    for f in ("install.py", "qhui.py", "overrides.py", "trials.py", "imagepin.py", "manifest.py", "instances.py", "network.py", "arrlink.py", "stars.py", "migrate.py", "tailnetapi.py", "sandbox.py"):
        shutil.copy(ROOT / f, raiz / f)
    shutil.copytree(ROOT / "apps", raiz / "apps", ignore_dangling_symlinks=True)   # apps/durockrj may point nowhere
    import manifest as MF
    dados = MF.load(raiz / "apps" / APP)
    dados["deprecated"] = "Archived upstream."
    MF.path_of(raiz / "apps" / APP).write_text(MF.dump(dados))
    home = str(Path(tmp, "dep-home"))

    def executa(*args, lang="en"):
        r = subprocess.run([sys.executable, str(raiz / "install.py"), *args], capture_output=True, text=True,
                           cwd=raiz, env={**os.environ, "QH_LANG": lang})
        return r.stdout + r.stderr, r.returncode
    out, _ = executa(APP, "--prefix", home)
    check("this service is marked deprecated: Archived upstream." in out, "qh warns, with the reason, before installing")
    out, _ = executa(APP, "--prefix", home, lang="pt")
    check("descontinuado: Archived upstream." in out, "…in Portuguese, with the reason as written (one language)")
    cat = json.loads(executa("--catalog", APP, "--prefix", home)[0])["apps"][0]
    check(cat["units"][0]["failure"] is None, "--catalog has a failure field per unit (empty in the sandbox, which asks no systemd)")
    check(cat["has_data"] is True, "--catalog says whether the service keeps data (the store offers a backup before updating)")
    check(cat["deprecated"] == {"en": "Archived upstream.", "pt": "Archived upstream."}, "--catalog carries the reason (the same text for both pages)")
    outro = json.loads(executa("--catalog", STACK, "--prefix", home)[0])["apps"][0]
    check(outro["deprecated"] is None, "and null for a service that is not marked")
    out, rc = executa("--all", "--prefix", home)
    check(f"{APP}: skipped, marked deprecated: Archived upstream." in out, "`--all` leaves it out and says why")
    check(f"{STACK}: skipped" not in out, "…and only that one")
    out, rc = executa(APP, "--apply", "--prefix", home)
    check(rc == 0 and (path(home, "systemd", f"{APP}.container")).is_file(), "naming it still installs: the warning is not a ban")


def scenario_trial(tmp):
    """--trial arms a self-removal; --trial-expire obeys the record and nothing beyond it."""
    import json
    import time
    home = str(Path(tmp, "trial-home"))
    rec = Path(home, ".config", "quadlet-homelab", "trials", f"{APP}.json")
    units = Path(home, ".config", "systemd", "user")
    out = run("--trial", "5m", APP, "--apply", "--prefix", home, expected=2)
    check("at least" in (out.stdout + out.stderr) or "minimum" in (out.stdout + out.stderr).lower() or out.returncode == 2,
          "a trial too short is refused")
    run(APP, "--apply", "--prefix", home, "--trial", "2h")
    check(rec.is_file() and (units / f"qh-trial-{APP}.timer").is_file(), "--trial writes the record and the timer")
    check("trial" in run("--status", "--prefix", home, expected=1).stdout, "--status marks it")
    check(APP in run("--trials", "--prefix", home).stdout, "--trials lists it")
    r = run(APP, "--apply", "--prefix", home, "--trial", "2h", expected=1)
    check("already installed" in r.stdout, "a trial over an installed service is refused")
    r = run(APP, "--trial-expire", "--prefix", home, expected=1)
    check("not due yet" in r.stdout and path(home, "systemd", f"{APP}.container").is_file(),
          "--trial-expire before its time refuses and removes nothing")
    d = json.loads(rec.read_text()); d["expires"] = int(time.time()) - 60; rec.write_text(json.dumps(d))
    run(APP, "--trial-expire", "--prefix", home)
    check(not path(home, "systemd", f"{APP}.container").is_file() and not rec.exists()
          and not (units / f"qh-trial-{APP}.timer").exists(), "after its time it removes the service and clears the trial")
    check(Path(home, ".config", "containers", "volumes", APP).exists(), "…and keeps the data, as armed")
    r = run(APP, "--apply", "--prefix", home, "--trial", "2h", "--trial-purge", expected=1)
    check("--trial-purge refused" in r.stdout and not rec.exists(), "--trial-purge over data from before is refused")
    run(APP, "--apply", "--prefix", home, "--trial", "2h")
    run(APP, "--trial-keep", "--apply", "--prefix", home)
    check(not rec.exists() and path(home, "systemd", f"{APP}.container").is_file(), "--trial-keep cancels it, the service stays")
    r = run(STACK, "--apply", "--prefix", str(Path(tmp, "trial-reboot")), "--trial", "reboot")
    d = json.loads(next(Path(tmp, "trial-reboot", ".config", "quadlet-homelab", "trials").glob("*.json")).read_text())
    check(d["mode"] == "reboot", "--trial reboot records the boot")
    r = run(STACK, "--trial-expire", "--prefix", str(Path(tmp, "trial-reboot")), expected=1)
    check("not due yet" in r.stdout, "…and does not end within the same boot")


def scenario_backup_exclude(tmp):
    """`[backup] exclude` leaves rebuildable folders out of the archive, says how much, and the restore brings the folders back."""
    raiz = Path(tmp, "bx-repo")
    raiz.mkdir()
    for f in ("install.py", "qhui.py", "overrides.py", "trials.py", "imagepin.py", "manifest.py", "instances.py", "network.py", "arrlink.py", "stars.py", "migrate.py", "tailnetapi.py", "sandbox.py"):
        shutil.copy(ROOT / f, raiz / f)
    shutil.copytree(ROOT / "apps", raiz / "apps", ignore_dangling_symlinks=True)
    import manifest as MF
    dados = MF.load(raiz / "apps" / APP)
    dados["backup"] = {"exclude": ["data/cache", "nothing/here"]}
    MF.path_of(raiz / "apps" / APP).write_text(MF.dump(dados))
    home, out = str(Path(tmp, "bx-home")), str(Path(tmp, "bx-out"))

    def executa(*args, stdin=""):
        r = subprocess.run([sys.executable, str(raiz / "install.py"), *args], capture_output=True, text=True,
                           cwd=raiz, input=stdin, env={**os.environ, "QH_LANG": "en"})
        return r.stdout + r.stderr
    executa(APP, "--apply", "--prefix", home)
    cache = path(home, "volumes", APP, "data", "cache")
    cache.mkdir(parents=True)
    (cache / "blob").write_bytes(b"x" * 3000)
    keep = path(home, "volumes", APP, "data", "db.sqlite")
    keep.write_text("state")
    plano = executa(APP, "--backup", "--prefix", home, "--out", out)
    check("the backup leaves out" in plano and "data/cache" in plano and "2.9 KB" in plano,
          "the plan says how much the backup leaves out")
    check("exclude matches nothing here" not in plano, "…and a pattern that matches something is not called useless")
    executa(APP, "--backup", "--apply", "--prefix", home, "--out", out)
    tgz = next(Path(out).glob(f"{APP}-*.tar.gz"))
    with tarfile.open(tgz) as t:
        dentro = t.getnames()
    check(any(n.endswith("db.sqlite") for n in dentro) and not any("data/cache" in n for n in dentro),
          "the archive has the data and not the excluded folder")
    shutil.rmtree(cache)
    executa(APP, "--restore", str(tgz), "--apply", "--prefix", home, stdin=f"{APP}\n")
    check(keep.read_text() == "state" and not cache.exists(), "restore brings the data back, and the excluded folder stays gone (the app rebuilds it)")


def scenario_stopped(tmp):
    """A service stopped on purpose (masked) is left alone by an update, shown as stopped, and unmasked by --remove."""
    home = str(Path(tmp, "stop-home"))
    run(APP, "--apply", "--prefix", home)
    masc = Path(home, ".config/systemd/user", f"{APP}.service")
    masc.parent.mkdir(parents=True, exist_ok=True)
    masc.symlink_to("/dev/null")
    out = run(APP, "--update", "--prefix", home).stdout
    check("skipped: stopped on purpose" in out, "an update does not restart what was stopped on purpose")
    st = run("--status", "--prefix", home, expected=0).stdout
    check("stopped" in st, "--status shows it as stopped, and it is not a problem (exit 0)")
    import json
    unit = json.loads(run("--catalog", APP, "--prefix", home).stdout)["apps"][0]["units"][0]
    check(unit["stopped"] is True, "--catalog carries stopped")
    run(APP, "--remove", "--apply", "--prefix", home)
    check(not masc.exists() and not masc.is_symlink(), "--remove lifts the mask, or the next install of this name would not start")


def scenario_pins(tmp):
    """A unit with no version in the repository: `qh` pins one on the host, keeps it, moves it on request."""
    import json
    home = str(Path(tmp, "pin-home"))
    unit = Path(home, ".config/containers/systemd", f"{APP}.container")
    drop = I.imagepin.dropin_path(unit)
    tpl = I.imagepin.templates(I.Service(APP).ini)[APP]
    repo = I.imagepin.image_repo(next(v for k, v in I.directives_of(ROOT / "apps" / APP / f"{APP}.container") if k == "Image"))

    def com_fake(release, *args):
        r = subprocess.run([sys.executable, str(ROOT / "install.py"), *args], capture_output=True, text=True, cwd=ROOT,
                           env={**os.environ, "QH_LANG": "en", "QH_FAKE_LATEST": json.dumps({APP: release})})
        return r.stdout + r.stderr
    run(APP, "--apply", "--prefix", home)
    check(not drop.exists(), "a sandbox install, with no network, pins nothing")
    check(I.imagepin.tag_of(next(v for k, v in I.directives_of(unit) if k == "Image")) == "", "the unit on the host is as bare as the repository's")
    run(APP, "--remove", "--apply", "--prefix", home)

    out = com_fake("v1.2.3", APP, "--apply", "--prefix", home)
    check(drop.is_file() and I.imagepin.read_pin(unit)["image"] == f"{repo}:{I.imagepin.fill(tpl, 'v1.2.3')}",
          "an install pins the latest release in a drop-in beside the unit")
    check(f"pin {APP}: Image={repo}:" in out, "and the plan says which version it pins")
    antes = drop.read_text()
    run(APP, "--update", "--apply", "--prefix", home)
    check(drop.read_text() == antes, "a plain --update keeps the pinned version")
    out = com_fake("v1.3.0", APP, "--update", "--latest", "--apply", "--prefix", home)
    check(I.imagepin.read_pin(unit)["image"].endswith(I.imagepin.fill(tpl, "v1.3.0")) and
          I.imagepin.read_pin(unit)["was"] == I.imagepin.fill(tpl, "v1.2.3"), "--update --latest moves it, and remembers what it was")
    out = com_fake("v2.0.0", APP, "--update", "--latest", "--apply", "--prefix", home)
    check(I.imagepin.read_pin(unit)["image"].endswith(I.imagepin.fill(tpl, "v1.3.0")) and "major" in out,
          "a major jump is held back, and says so")
    com_fake("v2.0.0", APP, "--update", "--latest", "--major", "--apply", "--prefix", home)
    check(I.imagepin.read_pin(unit)["image"].endswith(I.imagepin.fill(tpl, "v2.0.0")), "--major takes it")
    out = com_fake("v2.0.0", APP, "--update", "--latest", "--prefix", home)
    check(f"pin {APP}:" not in out, "nothing newer: no new pin is planned")
    run(APP, "--remove", "--apply", "--prefix", home)
    check(not drop.exists() and not drop.parent.exists(), "--remove takes the pin along")

    # A host installed before versions left the repository runs a tagged unit: the first update writes that down
    legacy = str(Path(tmp, "pin-legacy"))
    lu = Path(legacy, ".config/containers/systemd", f"{APP}.container")
    run(APP, "--apply", "--prefix", legacy)
    lu.write_text(lu.read_text().replace(f"Image={repo}", f"Image={repo}:7.7.7"))
    run(APP, "--update", "--apply", "--prefix", legacy)
    check(I.imagepin.read_pin(lu) == {"image": f"{repo}:7.7.7", "was": None}, "an old host keeps running what it ran: its tag becomes the pin")
    check(I.imagepin.tag_of(next(v for k, v in I.directives_of(lu) if k == "Image")) == "", "while the unit itself goes back to the repository's")


def scenario_options(tmp):
    """app.json `options`: a unit only a chosen value names, its drop-in, the saved choice, read-only afterwards."""
    app, pg = "paperless-ngx", "paperless-ngx-postgres"
    casa = str(Path(tmp) / "opt-default")
    run(app, "--apply", "--prefix", casa)
    d = path(casa, "systemd", app)
    check((d / f"{app}.container").is_file() and not (d / f"{pg}.container").exists(), "options: the default leaves the optional unit out")
    check(not (d / f"{app}.container.d" / "20-options.conf").exists(), "options: the default adds no drop-in")
    check('"database": "sqlite"' in Path(casa, ".config/quadlet-homelab/options.json").read_text(), "options: the choice is recorded")
    r = run(app, "--apply", "--prefix", casa, "--option", "database=postgres", expected=1)
    check("moves the data" in r.stdout + r.stderr, "options: changing it after the install is refused")
    run(app, "--update", "--apply", "--prefix", casa)
    check(not (d / f"{pg}.container").exists(), "options: an update keeps the saved choice")

    pgh = str(Path(tmp) / "opt-pg")
    run(app, "--apply", "--prefix", pgh, "--option", "database=postgres")
    d = path(pgh, "systemd", app)
    drop = (d / f"{app}.container.d" / "20-options.conf").read_text()
    check((d / f"{pg}.container").is_file(), "options: a chosen value installs its unit")
    check("Requires=paperless-ngx-postgres.service" in drop and "Environment=" not in drop
          and "Secret=paperless-ngx-db-password,type=env,target=PAPERLESS_DBPASS" in drop, "options: the drop-in carries Requires and the secret, no variable")
    envp = (path(pgh, "env") / "paperless-ngx.env").read_text()
    check("PAPERLESS_DBENGINE=postgresql" in envp and "PAPERLESS_DBHOST=db" in envp and "PAPERLESS_DBENGINE=sqlite" not in envp,
          "options: the chosen value's variables (options/database-postgres.env.example) are in the .env, over the example's default")
    check(path(pgh, "volumes", app, "postgres").is_dir(), "options: the chosen unit's volume is made")
    run(app, "--update", "--apply", "--prefix", pgh)
    check((d / f"{app}.container.d" / "20-options.conf").is_file() and (d / f"{pg}.container").is_file(), "options: an update keeps the units and the drop-in")
    r = run(app, "--apply", "--prefix", str(Path(tmp) / "opt-bad"), "--option", "database=mysql", expected=1)
    check("is one of" in r.stdout + r.stderr, "options: a value that is not offered is refused")
    r = run(app, "--apply", "--prefix", str(Path(tmp) / "opt-bad"), "--option", "nope=1", expected=1)
    check("no option" in r.stdout + r.stderr, "options: an unknown option is refused")
    run(app, "--remove", "--apply", "--prefix", pgh)
    check("paperless-ngx" not in Path(pgh, ".config/quadlet-homelab/options.json").read_text(), "options: removing forgets the choice")

    # a unit that itself Requires= the app (a worker): the app only Wants= it, since Requires=/After= both ways is an ordering cycle
    prod = str(Path(tmp) / "opt-prod")
    run("nocodb", "--apply", "--prefix", prod, "--option", "mode=production")
    d = path(prod, "systemd", "nocodb")
    drop = (d / "nocodb.container.d" / "20-options.conf").read_text()
    check("Requires=nocodb-postgres.service nocodb-redis.service" in drop and "Wants=nocodb-worker.service" in drop
          and "Requires=nocodb-worker.service" not in drop and "After=nocodb-postgres.service nocodb-redis.service" in drop
          and "nocodb-worker.service" not in drop.split("Wants=")[0], "options: a unit that requires the app is Wants= of it, not Requires=/After= (no ordering cycle)")
    check((d / "nocodb-worker.container").is_file() and "Requires=nocodb.service" in (d / "nocodb-worker.container").read_text(),
          "options: the worker is installed and requires the app")

    # the folders an option's drop-in mounts are made, and the ones it resets are not
    for escolha, tem, nao in (("official", "volumes/kimai/data", "volumes/kimai/config"), ("linuxserver", "volumes/kimai/config", "volumes/kimai/data")):
        home = str(Path(tmp) / f"kimai-{escolha}")
        r = run("kimai", "--apply", "--prefix", home, "--option", f"image={escolha}")
        check(Path(home, ".config/containers", tem).is_dir() and not Path(home, ".config/containers", nao).exists(),
              f"options: image={escolha} makes {tem} and not {nao} (a drop-in's Volume= counts, an empty one resets)")

    # an option that runs the app as another build (linuxserver.io's): the pin follows that repository and its tag shape
    for escolha, esperado in (("official", "docker.io/qbittorrentofficial/qbittorrent-nox:5.3.1-1"), ("linuxserver", "lscr.io/linuxserver/qbittorrent:5.3.1")):
        home = str(Path(tmp) / f"qb-{escolha}")
        os.environ["QH_FAKE_LATEST"] = json.dumps({"qbittorrent": "v5.3.1"})
        try:
            run("qbittorrent", "--apply", "--prefix", home, "--option", f"image={escolha}")
        finally:
            del os.environ["QH_FAKE_LATEST"]
        d = path(home, "systemd")
        pino = (d / "qbittorrent.container.d" / "10-image.conf").read_text()
        check(f"Image={esperado}\n" in pino, f"options: image={escolha} pins {esperado}")
        extra = d / "qbittorrent.container.d" / "20-options.conf"
        check(escolha == "official" or ("User=0:0" in extra.read_text() and "ReadOnly=false" in extra.read_text()),
              "options: the linuxserver build gets its own user and a writable root")
        check(escolha == "linuxserver" or not extra.exists(), "options: the default build has no options drop-in")
        if escolha == "linuxserver":
            # a host that installed the linuxserver build before the option existed has no record of it: the repository it runs says
            (Path(home) / ".config/quadlet-homelab/options.json").unlink()
            os.environ["QH_FAKE_LATEST"] = json.dumps({"qbittorrent": "v5.3.2"})
            try:
                r = run("qbittorrent", "--update", "--latest", "--prefix", home)
            finally:
                del os.environ["QH_FAKE_LATEST"]
            check("lscr.io/linuxserver/qbittorrent:5.3.2" in r.stdout and "qbittorrentofficial" not in r.stdout,
                  "options: an install made before the option keeps the build it runs (the repository says which)")


def scenario_import(tmp):
    """`--import`: a compose file becomes an ordinary app (outside git), and is refused when it cannot be one."""
    home = str(Path(tmp, "imp-home"))
    um = Path(tmp, "um.yml")
    um.write_text("services:\n  web:\n    image: nginx:1.27\n    ports: ['8089:80']\n    environment:\n      API_TOKEN: abc\n"
                  "    volumes: [data:/data]\nvolumes:\n  data:\n")
    r = run("--import", str(um), "--name", "zzimp", "--prefix", home)
    check("zzimp" in r.stdout and not Path(home, ".config/quadlet-homelab/instances.json").exists(), "import: a dry run records nothing")
    check(not (ROOT / "apps" / "zzimp").exists(), "import: and leaves no folder in apps/")
    run("--import", str(um), "--name", "zzimp", "--apply", "--prefix", home)
    u = path(home, "systemd", "zzimp.container")
    texto = u.read_text() if u.is_file() else ""
    check("ContainerName=zzimp" in texto and "Restart=always" in texto and "NoNewPrivileges=true" in texto, "import: the unit has the repository's skeleton")
    check("Secret=zzimp-web-api-token" in texto, "import: a secret-like variable becomes a secret")
    import manifest as MF
    from qhui import CATEGORIAS, TAGS
    probs = MF.problems(MF.load(ROOT / "apps" / "zzimp"), tuple(CATEGORIAS), None, tuple(TAGS))
    check(not probs, f"import: the generated app.json is valid {probs}")
    r = run("--import", str(um), "--name", "zzimp", "--prefix", home, expected=1)
    check("already" in r.stdout + r.stderr, "import: the same name twice is refused")
    r = run("zzimp", "--harden", "--prefix", home)
    check("DropCapability=ALL" in r.stdout and "ReadOnly=true" in r.stdout, "harden: the dry run says what it would try")
    r = run(APP, "--harden", "--prefix", home, expected=1)
    check("--import" in r.stdout + r.stderr, "harden: only an app made by --import")
    run("zzimp", "--remove", "--purge", "--apply", "--prefix", home, stdin="zzimp\n")
    check(not (ROOT / "apps" / "zzimp").exists() and "zzimp" not in Path(home, ".config/quadlet-homelab/instances.json").read_text(),
          "import: removing forgets the record and the folder")
    r = run("--import-image", "nginx:1.27", "--name", "zzimg", "--port", "8089:80", "--volume", "data:/data", "--env", "A=b",
            "--mem-limit", "256m", "--cpu-limit", "1", "--apply", "--prefix", home)
    texto = path(home, "systemd", "zzimg.container").read_text() if path(home, "systemd", "zzimg.container").is_file() else ""
    check("--memory=256m" in texto and "--cpus=1" in texto and "volumes/zzimg/data" in texto, "import-image: the form's limits and volume reach the unit")
    run("zzimg", "--remove", "--purge", "--apply", "--prefix", home, stdin="zzimg\n")
    r = run("--import-image", "a b", "--name", "zzimg", "--prefix", home, expected=1)
    check("image" in r.stdout + r.stderr, "import-image: a bad image is refused")
    check(not (ROOT / "apps" / "zzimg").exists(), "import-image: leaves no folder")
    # several services: a network of their own, <name>-<service> units, the dependency, a secret shared by what reads the same value
    varios = Path(tmp, "varios.yml")
    varios.write_text("services:\n  web:\n    image: nginx:1.27\n    ports: ['8090:80']\n    depends_on: [db]\n    environment:\n      DB_HOST: db\n"
                      "  db:\n    image: postgres:16.4\n    environment:\n      POSTGRES_PASSWORD: secretvalue\n    volumes: [pg:/var/lib/postgresql/data]\n"
                      "volumes:\n  pg:\n")
    r = run("--import", str(varios), "--name", "zzmulti", "--apply", "--prefix", home)
    pasta = Path(home, ".config/containers/systemd/zzmulti")
    web = (pasta / "zzmulti.container").read_text() if (pasta / "zzmulti.container").is_file() else ""
    db = (pasta / "zzmulti-db.container").read_text() if (pasta / "zzmulti-db.container").is_file() else ""
    check((pasta / "zzmulti-net.network").is_file() and "Network=zzmulti-net.network" in db, "import: several services get a network of their own")
    check("ContainerName=zzmulti-db" in db and "zzmulti-db.service" in web, "import: the second service is <name>-<service>, and the first waits for it")
    check("NetworkAlias=db" in db and "PublishPort" not in db, "import: services reach each other by the compose's name; only the published one has a port")
    check("Secret=zzmulti-db-postgres-password" in db, "import: the database password becomes a secret")
    check("volumes/zzmulti/pg" in db, "import: the named volume is a folder of the app")
    check(("PidsLimit=" in web and "PidsLimit=" in db) and "NoNewPrivileges=true" in db, "import: every unit has the base hardening")
    run("zzmulti", "--remove", "--purge", "--apply", "--prefix", home, stdin="zzmulti\n")
    check(not (ROOT / "apps" / "zzmulti").exists() and not pasta.exists(), "import: removing the stack takes every unit and the folder")
    for nome, corpo, msg in (("zzbuild", "services:\n  a:\n    build: .\n", "build"),
                             ("zzpriv", "services:\n  a:\n    image: nginx:1.27\n    privileged: true\n", "privileged"),
                             ("zzsock", "services:\n  a:\n    image: nginx:1.27\n    volumes: ['/var/run/docker.sock:/s']\n", "sock")):
        f = Path(tmp, nome + ".yml")
        f.write_text(corpo)
        r = run("--import", str(f), "--name", nome, "--prefix", home, expected=1)
        check(msg in r.stdout + r.stderr, f"import: {msg} is refused")
        check(not (ROOT / "apps" / nome).exists(), f"import: {msg} leaves no folder")


def scenario_instances(tmp):
    """`--instance`: the app a second time, under its own names, volumes, secrets and port."""
    import instances
    renamed = instances.rename("ContainerName=ollama\nHealthCmd=CMD-SHELL ollama list || exit 1\n", {"ollama"}, "-b")
    check(renamed == "ContainerName=ollama-b\nHealthCmd=CMD-SHELL ollama list || exit 1\n", "instances: the program a command runs keeps its name")
    home = str(Path(tmp) / "inst")
    r = run(APP, "--instance", "casa", "--prefix", home)
    check("homebox-casa" in r.stdout and not Path(home, ".config/quadlet-homelab/instances.json").exists(), "instances: a dry run records nothing")
    run(APP, "--instance", "casa", "--apply", "--prefix", home)
    u = path(home, "systemd", f"{APP}-casa.container")
    texto = u.read_text() if u.is_file() else ""
    check(u.is_file() and f"ContainerName={APP}-casa" in texto, "instances: the unit and its container carry the suffix")
    check(path(home, "volumes", f"{APP}-casa", "data").is_dir() and path(home, "env", f"{APP}-casa.env").is_file(), "instances: its own volume and .env")
    check(f"volumes/{APP}-casa/" in texto and f"volumes/{APP}/" not in texto, "instances: the unit points at its own volume")
    check("homebox-casa" in "".join(p.name for p in path(home, "secrets").iterdir()) if path(home, "secrets").is_dir() else True, "instances: its own secrets")
    reg = Path(home, ".config/quadlet-homelab/instances.json").read_text()
    check('"homebox-casa"' in reg and '"app": "homebox"' in reg, "instances: the record names the base app")
    r = run(APP, "--instance", "casa", "--apply", "--prefix", home, expected=1)
    check("already exists" in r.stdout + r.stderr, "instances: the same name twice is refused")
    r = run(APP, "--instance", "Bad Name", "--prefix", home, expected=1)
    check("lowercase" in r.stdout + r.stderr, "instances: a bad name is refused")
    run(APP, "--instance", "sala", "--apply", "--prefix", home)
    p1 = [l for l in texto.splitlines() if l.startswith(("PublishPort=", "# reached over"))]
    p2 = [l for l in path(home, "systemd", f"{APP}-sala.container").read_text().splitlines() if l.startswith(("PublishPort=", "# reached over"))]
    check(p1 != p2 or not p1, "instances: each one gets a port of its own")
    r = run("--catalog", f"{APP}-casa", "--prefix", home)
    check('"instance_of": "homebox"' in r.stdout, "instances: --catalog says whose instance it is")
    run(f"{APP}-casa", "--update", "--apply", "--prefix", home)
    check(u.is_file(), "instances: an update works on the instance")
    r = run(f"{APP}-casa", "--instance", "x", "--prefix", home, expected=1)
    check("not an instance" in r.stdout + r.stderr, "instances: an instance is not instanced again")
    run(f"{APP}-casa", "--remove", "--purge", "--apply", "--prefix", home, stdin=f"{APP}-casa\n")
    reg_f = Path(home, ".config/quadlet-homelab/instances.json")
    check(not u.exists() and (not reg_f.exists() or "homebox-casa" not in reg_f.read_text()), "instances: removing forgets the record")
    check(not (ROOT / "apps" / f"{APP}-casa").exists(), "instances: and the generated folder")
    run(f"{APP}-sala", "--remove", "--purge", "--apply", "--prefix", home, stdin=f"{APP}-sala\n")
    check(not any(p.name.startswith(f"{APP}-") for p in (ROOT / "apps").iterdir()), "instances: no generated folder is left in apps/")

    # variants: an answer that is a system of its own installs as that system (name, folders, container, title and logo)
    home_v = str(Path(tmp) / "var")
    antes_v = {p.name for p in (ROOT / "apps").iterdir() if p.name.startswith("windows-")}      # the host may have instances of its own
    dry = run("windows", "--choice", "VERSION=xp", "--prefix", home_v).stdout
    check("windows-xp" in dry and "windows-xp" not in antes_v and not (ROOT / "apps" / "windows-xp").exists(), "variants: a dry run names the system and leaves no folder in apps/")
    run("windows", "--choice", "VERSION=xp", "--apply", "--prefix", home_v)
    u_v = path(home_v, "systemd", "windows-xp.container")
    texto_v = u_v.read_text() if u_v.is_file() else ""
    env_v = path(home_v, "env", "windows-xp.env")
    check("ContainerName=windows-xp" in texto_v and "volumes/windows-xp/" in texto_v and "tsdproxy.name=windows-xp" in texto_v,
          "variants: Windows XP is the container windows-xp, with its own data folder and tsdproxy name")
    check(env_v.is_file() and re.search(r"^VERSION=xp$", env_v.read_text(), re.M), "variants: its .env has the system chosen")
    check(re.search(r"^DISK_CACHE=writeback$", env_v.read_text(), re.M), "the old Windows boot on btrfs: DISK_CACHE=writeback is in the .env (direct I/O refuses their disk image there)")
    manifesto_v = json.loads((ROOT / "apps" / "windows-xp" / "app.json").read_text())
    check(manifesto_v["title"] == "Windows XP" and (ROOT / "apps/windows-xp/icon.svg").read_bytes() == (ROOT / "apps/windows/icons/xp.svg").read_bytes()
          and "VERSION" not in manifesto_v.get("choices", {}) and "variants" not in manifesto_v, "variants: its title and logo are the system's, and it is not a template")
    r = run("windows", "--choice", "VERSION=xp", "--apply", "--prefix", home_v, expected=1)
    check("already exists" in r.stdout + r.stderr, "variants: the same system twice is refused")
    run("windows", "--choice", "VERSION=7u", "--apply", "--prefix", home_v)
    check(path(home_v, "systemd", "windows-7.container").is_file(), "variants: another system beside it")
    for x in ("xp", "7"):
        run(f"windows-{x}", "--remove", "--purge", "--apply", "--prefix", home_v, stdin=f"windows-{x}\n")
    check({p.name for p in (ROOT / "apps").iterdir() if p.name.startswith("windows-")} == antes_v, "variants: no generated folder is left in apps/")


def scenario_rollback(tmp):
    """An update whose new version does not start puts the previous units back, and still ends as a failure."""
    home = str(Path(tmp) / "rb")
    run(APP, "--apply", "--prefix", home)
    u = path(home, "systemd", f"{APP}.container")
    antes = u.read_bytes() + b"# the version that was running\n"
    u.write_bytes(antes)
    s = I.Service(APP, home)
    I.SANDBOX = True
    original = I.restart_unit
    try:
        steps, _ = I.plan_update(s, "tailnet", False, False, False, 30)
        check(any("put the previous version back" in d for d, _ in steps) and any("keep the current units" in d for d, _ in steps),
              "rollback: the update plan keeps the old units and checks health")

        def quebra(unit, cname=None):
            raise subprocess.CalledProcessError(1, ["systemctl"], "", "Job failed")
        I.restart_unit = quebra
        erro = None
        for _, acao in steps:
            try:
                acao()
            except I.UpdateRolledBack as e:
                erro = e
                break
        check(erro is not None and "rolled back" in str(erro), "rollback: a start that fails ends the update as a failure")
        check(u.read_bytes() == antes, "rollback: the previous unit is back, byte for byte")
        steps2, _ = I.plan_update(s, "tailnet", False, False, False, 0)
        check(not any("put the previous version back" in d for d, _ in steps2), "rollback: --rollback-wait 0 turns it off")
    finally:
        I.restart_unit = original
        I.SANDBOX = False
    seq = {"a": ["starting", "healthy"], "b": ["running"]}
    relogio = [0]
    ok, _ = I.wait_healthy([("a", "a"), ("b", None)], 60, lambda n: relogio.__setitem__(0, relogio[0] + n), lambda: relogio[0], lambda u, c: seq[u].pop(0) if len(seq[u]) > 1 else seq[u][0])
    check(ok, "rollback: healthy within the time is an update that stays")
    relogio[0] = 0
    ok, motivo = I.wait_healthy([("a", "a")], 10, lambda n: relogio.__setitem__(0, relogio[0] + n), lambda: relogio[0], lambda u, c: "starting")
    check(not ok and "not healthy after 10s" in motivo, "rollback: never healthy is a rollback")
    relogio[0] = 0
    ok, motivo = I.wait_healthy([("a", "a")], 10, lambda n: None, lambda: relogio[0], lambda u, c: "unhealthy")
    check(not ok and "unhealthy" in motivo, "rollback: an unhealthy container is a rollback at once")


def scenario_network(tmp):
    """`--network`: the tailnet as a choice — local only, Tailscale, or Headscale with its own server."""
    home = str(Path(tmp) / "net")
    r = run("--network", "--prefix", home)
    check("network: tailscale" in r.stdout and "not chosen yet" in r.stdout, "network: with no choice, Tailscale is what a host has always had")
    r = run("--network", "wireguard", "--prefix", home, expected=2)
    r = run("--network", "headscale", "--prefix", home, expected=1)
    check("needs a name" in r.stdout + r.stderr, "network: a Headscale network needs a name")
    r = run("--network", "headscale", "--tailnet", "casa", "--login-server", "ftp://x", "--prefix", home, expected=1)
    check("http(s)" in r.stdout + r.stderr, "network: the server address is http(s) only")
    run("--network", "local", "--apply", "--prefix", home)
    check('"mode": "local"' in Path(home, ".config/quadlet-homelab/network.json").read_text()
          and Path(home, ".config/quadlet-homelab/access").read_text().startswith("local"), "network: local saves the choice and the local rule")
    r = run("--network", "headscale", "--tailnet", "casa", "--login-server", "http://192.168.1.10:8093", "--apply", "--prefix", home)
    cfg = Path(home, ".config/containers/volumes/headscale/config/config.yaml").read_text()
    check("server_url: http://192.168.1.10:8093" in cfg and "base_domain: " + ".".join(("casa", "ts", "net")) in cfg, "network: Headscale is installed and its config filled in")
    check("controlUrl: http://192.168.1.10:8093" in Path(home, ".config/containers/volumes/tsdproxy/config/tsdproxy.yaml").read_text(), "network: tsdproxy points at Headscale")
    check(Path(home, ".config/environment.d/tailnet.conf").read_text() == "TAILNET=casa\n", "network: TAILNET for the units is the network's name")
    run(APP, "--apply", "--prefix", home)
    check(path(home, "systemd", f"{APP}.container").is_file(), "network: an app installs under Headscale")
    run("paperless-ngx", "--apply", "--prefix", home)
    check("tsdproxy.port.web=80/http:8000/http" in path(home, "systemd", "paperless-ngx", "paperless-ngx.container").read_text(),
          "network: under Headscale the proxied port is plain HTTP (no certificate to issue)")
    run("--network", "tailscale", "--apply", "--prefix", home)
    run("paperless-ngx", "--update", "--apply", "--prefix", home)
    check("443/https:8000/http" in path(home, "systemd", "paperless-ngx", "paperless-ngx.container").read_text(), "network: back on Tailscale, an update restores the HTTPS port")


def scenario_migrate_variant(tmp):
    """A `windows` installed before the `variants` is the instance of the system it runs: data, settings and drop-in follow, nothing is lost."""
    home = Path(tmp, "mv")
    c = home / ".config/containers"
    (c / "systemd").mkdir(parents=True)
    (c / "env").mkdir()
    (c / "volumes/windows/storage").mkdir(parents=True)
    (c / "volumes/windows/storage/data.img").write_text("disk")
    (c / "env/windows.env").write_text("VERSION=xp\nRAM_SIZE=4G\n")
    (c / "systemd/windows.container").write_text("[Unit]\nDescription=old\n\n[Container]\nImage=x\nContainerName=windows\n"
                                                 "EnvironmentFile=%h/.config/containers/env/windows.env\nPublishPort=8006:8006\nPublishPort=3389:3389/tcp\nPublishPort=3389:3389/udp\n")
    (c / "systemd/windows.container.d").mkdir()
    (c / "systemd/windows.container.d/10-image.conf").write_text("[Container]\nImage=dockurr/windows:5.0\n")
    seco = run("--migrate", "windows", "--prefix", str(home))
    check("windows-xp" in seco.stdout and (c / "systemd/windows.container").exists(), "--migrate without --apply only says what it would do")
    try:
        feito = run("--migrate", "windows", "--apply", "--prefix", str(home))
        check("host port 8006 ->" in feito.stdout and "RDP client" in feito.stdout, "the migration says which host ports changed (an RDP client must follow)")
        check((c / "volumes/windows-xp/storage/data.img").read_text() == "disk" and not (c / "volumes/windows").exists(),
              "the data folder is renamed to the instance's")
        check((c / "env/windows-xp.env").read_text() == "VERSION=xp\nRAM_SIZE=4G\n", "the settings follow, as they were")
        check((c / "systemd/windows-xp.container").is_file() and not (c / "systemd/windows.container").exists(),
              "the unit is written under the instance's name and the old one goes")
        check((c / "systemd/windows-xp.container.d/10-image.conf").is_file(), "the image pin moves beside it")
        check("windows-xp" in (home / ".config/quadlet-homelab/instances.json").read_text(), "the instance is recorded")
        again = run("--migrate", "windows", "--prefix", str(home))
        check("windows-xp" not in again.stdout, "a second run finds nothing to move")
    finally:
        shutil.rmtree(Path(ROOT, "apps", "windows-xp"), ignore_errors=True)


def scenario_set_var(tmp):
    """One value of a path variable for every app that uses it: written once, the per-app lines taken out, a name nobody uses refused."""
    home = str(Path(tmp, "sv"))
    run("sonarr", "--apply", "--prefix", home)
    envd = Path(home, ".config/environment.d")
    envd.mkdir(parents=True, exist_ok=True)
    (envd / "sonarr.conf").write_text("MEDIA_DATA_DIR=/old\nOUTRA=1\n")
    (envd / "radarr.conf").write_text("MEDIA_DATA_DIR=/old\n")
    seco = run("--set-var", f"MEDIA_DATA_DIR={home}/novo", "--prefix", home)
    check("dry-run" in seco.stdout or "simula" in seco.stdout, "--set-var without --apply only says what it would do")
    check(not (envd / "qh-vars.conf").exists(), "--set-var without --apply writes nothing")
    run("--set-var", f"MEDIA_DATA_DIR={home}/novo", "--apply", "--prefix", home)
    check((envd / "qh-vars.conf").read_text() == f"MEDIA_DATA_DIR={home}/novo\n", "--set-var writes the value once, in one file")
    check((envd / "sonarr.conf").read_text() == "OUTRA=1\n" and not (envd / "radarr.conf").exists(),
          "--set-var takes the line out of the per-app files, keeps the other lines and removes a file left empty")
    check(Path(home, "novo").is_dir(), "--set-var makes the new folder")
    run("--set-var", "NADA=/x", "--prefix", home, expected=1)
    run("--set-var", "MEDIA_DATA_DIR=/tem espaco", "--prefix", home, expected=1)


def scenario_tailnet_health(tmp):
    """`--tailnet-health` reads the host's client (a fake one here) and judges it."""
    import tailnetapi
    fake = Path(tmp, "tailscale")
    status = {"BackendState": "Running", "Health": [], "MagicDNSSuffix": "your-tailnet.ts.net", "CertDomains": ["pc.your-tailnet.ts.net"],
              "Self": {"Relay": "sao", "KeyExpiry": "2000-01-20T00:00:00Z"}, "Peer": {"a": {"DNSName": "web.your-tailnet.ts.net."}, "b": {"DNSName": "sync.your-tailnet.ts.net."}}}
    rede = {"UDP": True, "IPv6": False, "PreferredDERP": 11, "RegionLatency": {"11": 25000000}}
    fake.write_text(f"#!/usr/bin/env python3\nimport sys\nif sys.argv[1] == 'status': print({json.dumps(status)!r})\n"
                    f"elif sys.argv[1] == 'netcheck': print('a log line\\n' + {json.dumps(rede, indent=1)!r})\nelse: sys.exit(1)\n")
    fake.chmod(0o755)
    agora = tailnetapi.parse_time("2000-01-10T00:00:00Z").timestamp()
    d = tailnetapi.health(["web", "sync", "gone"], {"web", "gone"}, cli=str(fake), probe=lambda h: (3, ""), now=agora)
    check(d["key_days"] == 10 and d["latency_ms"] == 25 and d["udp"] is True, "tailnet health reads status and netcheck")
    check([c["name"] for c in d["certs"]] == ["web"] and d["missing"] == ["gone"], "…certificates only of web nodes that are there")
    check([k for k, _ in d["problems"]] == ["key", "cert", "missing"], "…and names what is wrong")
    check(tailnetapi.health([], set(), cli=str(Path(tmp, "none"))) == {"available": False}, "…no client, nothing to say")
    no = Path(tmp, ".config/containers/volumes/tsdproxy/data/default/web")
    no.mkdir(parents=True)
    (no / "tailscaled.log1.txt").write_text('{"text":"429 urn:ietf:params:acme:error:rateLimited: too many certificates, retry after 2000-01-10 12:00:00 UTC: see"}\n')
    check(tailnetapi.cert_limit(tmp, "web", now=agora) == agora + 43200, "…the certificate rate limit is read from the node's log")
    check(tailnetapi.cert_limit(tmp, "other", now=agora) == agora + 43200, "…it is the tailnet's limit: it counts for a node that did not log it")
    check(tailnetapi.cert_limit(tmp, "web", now=agora + 9 * 86400) is None, "…and not after a week")
    (no / "certs").mkdir()
    (no / "certs/web.crt").write_text("x")
    check(tailnetapi.cert_limit(tmp, "web", now=agora) is None, "…and forgotten once the node has its certificate")


def scenario_tailnet_nodes(tmp):
    """The tailnet's nodes through the Tailscale API (a fake one here): `--remove` takes the app's offline node off by itself, only a tagged and
    offline node goes, the cleanup lists before it deletes and never touches an installed app's node nor a device with no tag."""
    import threading
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    home = str(Path(tmp, "tn"))
    velho = "2020-01-01T00:00:00Z"
    devs = [{"id": "d1", "hostname": "ntfy", "tags": ["tag:tsdproxy"], "connectedToControl": False, "lastSeen": velho},
            {"id": "d2", "hostname": "oldapp", "tags": ["tag:tsdproxy"], "connectedToControl": False, "lastSeen": velho},
            {"id": "d3", "hostname": "phone", "tags": [], "connectedToControl": False, "lastSeen": velho},
            {"id": "d4", "hostname": "busy", "tags": ["tag:tsdproxy"], "connectedToControl": True, "lastSeen": velho}]
    chamadas = []

    class Falso(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _ok(self):
            if self.headers.get("Authorization") != "Bearer tskey-api-testtoken1":
                self.send_response(401); self.end_headers(); return False
            return True

        def do_GET(self):
            if self._ok():
                chamadas.append("GET")
                corpo = json.dumps({"devices": devs}).encode()
                self.send_response(200); self.send_header("Content-Length", str(len(corpo))); self.end_headers(); self.wfile.write(corpo)

        def do_DELETE(self):
            if self._ok():
                ident = self.path.rsplit("/", 1)[1]
                chamadas.append("DELETE " + ident)
                devs[:] = [d for d in devs if d["id"] != ident]
                self.send_response(200); self.send_header("Content-Length", "0"); self.end_headers()
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Falso)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    antigo = {k: os.environ.get(k) for k in ("QH_TAILSCALE_API", "QH_TAILNET_WAIT")}
    try:
        run("ntfy", "--apply", "--prefix", home)
        # no token yet: the removal says the node stays for the admin, and calls nothing
        r = run("ntfy", "--remove", "--apply", "--prefix", home)
        check("does NOT deregister" in r.stdout and "qh --tailnet-key" not in r.stdout and not chamadas,
              "--remove with no API token leaves the node and says so")
        os.environ["QH_TAILSCALE_API"] = f"http://127.0.0.1:{srv.server_address[1]}"
        os.environ["QH_TAILNET_WAIT"] = "0"
        run("--tailnet-key", "--prefix", home, stdin="tskey-auth-abcdefgh1234\n", expected=1)
        check(not Path(home, ".config/containers/secrets/tailnet/api-key.txt").exists(), "an auth key is not kept as the API token")
        r = run("--tailnet-key", "--prefix", home, stdin="tskey-api-wrongwrong1\n", expected=1)
        run("--tailnet-key", "--prefix", home, stdin="tskey-api-testtoken1\n")
        arq = Path(home, ".config/containers/secrets/tailnet/api-key.txt")
        check(arq.read_text() == "tskey-api-testtoken1" and oct(arq.stat().st_mode & 0o777) == "0o600", "the API token is kept, 0600, with no newline")
        # a dry-run of the removal names the step and deletes nothing
        run("ntfy", "--apply", "--prefix", home)
        chamadas.clear()
        r = run("ntfy", "--remove", "--prefix", home)
        check("take the node(s) ntfy off the tailnet" in r.stdout and "DELETE d1" not in chamadas, "--remove without --apply names the node step and deletes nothing")
        # the removal takes ntfy's node (offline, tagged) and nothing else
        r = run("ntfy", "--remove", "--apply", "--prefix", home)
        check("DELETE d1" in chamadas and [c for c in chamadas if c.startswith("DELETE")] == ["DELETE d1"] and "is off the tailnet" in r.stdout,
              "--remove --apply deletes the app's offline tagged node, and only that one")
        # the cleanup: listed first (dry-run), the installed app's node and the untagged and the online ones kept
        run("ntfy", "--apply", "--prefix", home)
        devs.insert(0, {"id": "d1b", "hostname": "ntfy", "tags": ["tag:tsdproxy"], "connectedToControl": False, "lastSeen": velho})
        chamadas.clear()
        r = run("--tailnet-prune", "--prefix", home)
        check("oldapp" in r.stdout and "d2" not in " ".join(chamadas) and not [c for c in chamadas if c.startswith("DELETE")],
              "--tailnet-prune without --apply lists the idle nodes and deletes none")
        check("ntfy" not in r.stdout.split("stays")[0] or "ntfy  (" not in r.stdout, "the node of an installed app is not on the list")
        r = run("--tailnet-prune", "--apply", "--prefix", home)
        check([c for c in chamadas if c.startswith("DELETE")] == ["DELETE d2"], "--tailnet-prune --apply deletes the idle uninstalled app's node only (not the installed app's, the phone, the busy one)")
        # Headscale has its own CLI: the cleanup refuses there
        Path(home, ".config/quadlet-homelab").mkdir(parents=True, exist_ok=True)
        Path(home, ".config/quadlet-homelab/network.json").write_text(json.dumps({"mode": "headscale", "tailnet": "casa"}))
        r = run("--tailnet-prune", "--prefix", home, expected=1)
        check("headscale" in r.stderr.lower(), "--tailnet-prune refuses on Headscale")
    finally:
        srv.shutdown()
        for k, v in antigo.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)


def scenario_settle(tmp):
    """The check after an install waits for a unit that is still starting (n8n's worker comes up after the main one), and not for one that failed."""
    estados = {"n8n": ["active"], "n8n-worker": ["activating", "activating", "active"], "falhou": ["failed"], "preso": ["activating"]}
    relogio = [0.0]
    dormiu = []

    def dorme(n):
        dormiu.append(n); relogio[0] += n

    def ativo(u):
        fila = estados[u]
        return fila.pop(0) if len(fila) > 1 else fila[0]
    sobrou = I.settle_units(["n8n", "n8n-worker", "falhou"], wait=60, sleep=dorme, now=lambda: relogio[0], ativo=ativo)
    check(sobrou == [] and len(dormiu) == 2, "a worker still `activating` is waited for until it is active, and a failed unit is not waited for")
    relogio[0], dormiu[:] = 0.0, []
    sobrou = I.settle_units(["preso"], wait=10, sleep=dorme, now=lambda: relogio[0], ativo=ativo)
    check(sobrou == ["preso"] and sum(dormiu) >= 10, "a unit that never leaves `activating` is given up on when the time is up, and reported")
    check(I.settle_units(["n8n"], wait=0, sleep=dorme, now=lambda: relogio[0], ativo=ativo) == [], "nothing is waited for when everything is up")
    # a worker whose start is still queued behind the main unit reads `inactive`: the job queue says it is coming
    filas = [{"sure-worker"}, {"sure-worker"}, set()]
    relogio[0], dormiu[:] = 0.0, []
    sobrou = I.settle_units(["sure", "sure-worker"], wait=60, sleep=dorme, now=lambda: relogio[0], ativo=lambda u: "active" if u == "sure" else "inactive",
                            fila=lambda: filas.pop(0) if len(filas) > 1 else filas[0])
    check(sobrou == [] and len(dormiu) == 2, "a unit still `inactive` with its start queued is waited for until the queue drops it")


def scenario_sandbox_agents(tmp):
    """`qh --sandbox`: agents in a microVM. create plans before it writes, refuses a bad name or a folder it must not hand over, keeps the
    credential as a secret, and rm keeps the work unless --purge is confirmed with the name."""
    home = str(Path(tmp, "sbx"))
    proj = Path(home, "proj")
    proj.mkdir(parents=True)
    r = run("--sandbox", "ls", "--prefix", home)
    check("no sandbox yet" in r.stdout, "--sandbox ls says there is none yet")
    r = run("--sandbox", "create", "demo", "--prefix", home)
    check("dry-run" in r.stdout or "simula" in r.stdout, "--sandbox create without --apply is a dry-run")
    check(not Path(home, ".config/containers/systemd/sandbox").exists(), "and writes nothing")
    r = run("--sandbox", "create", "demo", "--apply", "--prefix", home)
    unit = Path(home, ".config/containers/systemd/sandbox/sandbox-demo.container")
    texto = unit.read_text() if unit.is_file() else ""
    check("Annotation=run.oci.handler=krun" in texto and "ContainerName=sandbox-demo" in texto and "# check: ignore health" in texto,
          "--sandbox create --apply writes the unit under the krun handler, with the reason for no health probe")
    check(Path(home, ".config/containers/systemd/sandbox/sandbox-claude.build").is_file() and Path(home, ".config/containers/env/sandbox-demo.env").is_file(),
          "and the kit's image unit and the env file")
    check(oct(Path(home, ".config/containers/env/sandbox-demo.env").stat().st_mode & 0o777) == "0o600", "the env file is 0600")
    check("/login" in r.stdout and "Secret=" not in texto, "with no credential kept the unit has no secret and the output says to sign in inside (a subscription works, no key)")
    check("demo" in run("--sandbox", "ls", "--prefix", home).stdout, "--sandbox ls lists it")
    run("--sandbox", "create", "demo", "--apply", "--prefix", home, expected=1)
    run("--sandbox", "create", "Bad_Name", "--apply", "--prefix", home, expected=1)
    run("--sandbox", "create", "x1", "--workspace", home, "--apply", "--prefix", home, expected=1)
    run("--sandbox", "create", "x2", "--workspace", "relative/dir", "--apply", "--prefix", home, expected=1)
    run("--sandbox", "create", "x3", "--kit", "nao-existe", "--apply", "--prefix", home, expected=1)
    check(not Path(home, ".config/containers/systemd/sandbox/sandbox-x1.container").exists(), "a refused create writes nothing")
    run("--sandbox", "create", "proj", "--workspace", str(proj), "--cpus", "1", "--ram", "1024", "--apply", "--prefix", home)
    t2 = Path(home, ".config/containers/systemd/sandbox/sandbox-proj.container").read_text()
    check(f"Volume={proj}:/work:z" in t2 and "krun.cpus=1" in t2 and "krun.ram_mib=1024" in t2, "a handed-over folder is the workspace, with the CPUs and memory asked for")
    r = run("--sandbox", "start", "demo", "--prefix", home)
    check("not executed: systemctl --user start sandbox-demo" in r.stdout, "start in a sandbox run only announces the systemctl")
    run("--sandbox", "start", "nada", "--prefix", home, expected=1)
    run("--sandbox", "credential", "--prefix", home, stdin="curta\n", expected=1)
    run("--sandbox", "credential", "--prefix", home, stdin="sk-ant-api03-testtesttesttest\n")
    seg = Path(home, ".config/containers/secrets/sandbox/sandbox-claude-anthropic-api-key.txt")
    check(seg.is_file() and oct(seg.stat().st_mode & 0o777) == "0o600" and seg.read_text() == "sk-ant-api03-testtesttesttest", "the credential is kept 0600, as the kit's secret")
    run("--sandbox", "credential", "--credential-env", "OPENAI_API_KEY", "--prefix", home, stdin="sk-testtesttesttest\n", expected=1)
    run("--sandbox", "create", "chave", "--apply", "--prefix", home)
    sb = Path(home, ".config/containers/systemd/sandbox")
    check("Secret=sandbox-chave-token,type=env,target=ANTHROPIC_API_KEY" in (sb / "sandbox-chave.container").read_text() and "sandbox-claude-anthropic-api-key" not in (sb / "sandbox-chave.container").read_text(),
          "a sandbox created after the credential was kept holds only a token of its own, not the credential")
    check("Secret=sandbox-claude-anthropic-api-key,type=env,target=GATEWAY_CREDENTIAL" in (sb / "sandbox-chave-gw.container").read_text()
          and "GATEWAY_MODE=api-key" in Path(home, ".config/containers/env/sandbox-chave-gw.env").read_text(), "the real credential is the gateway's, in inject mode")
    tok = Path(home, ".config/containers/secrets/sandbox/sandbox-chave-token.txt")
    check(tok.is_file() and tok.read_text().startswith("sk-ant-api03-") and oct(tok.stat().st_mode & 0o777) == "0o600", "the sandbox's token is made at create, 0600, shaped like a key")
    check("Internal=true" in (sb / "sandbox-chave-net.network").read_text() and "Network=podman" not in (sb / "sandbox-chave.container").read_text(), "the sandbox is on an internal network with no way out")
    check("login" in run("--sandbox", "ls", "--prefix", home).stdout and "inject" in run("--sandbox", "ls", "--prefix", home).stdout, "--sandbox ls shows the mode of each (login or inject)")
    run("--sandbox", "create", "semchave", "--no-credential", "--apply", "--prefix", home)
    check("Secret=" not in Path(home, ".config/containers/systemd/sandbox/sandbox-semchave.container").read_text(), "--no-credential leaves the secret out even when one is kept")
    egress = Path(home, ".config/containers/volumes/sandbox-semchave/gateway/egress.txt")
    check("api.anthropic.com" in egress.read_text(), "login mode lets the Anthropic hosts through the gateway (the sign-in has to reach them)")
    run("--sandbox", "allow", "semchave", "--allow", "example.org", "--allow", "*.example.net", "--prefix", home)
    check("example.org" in egress.read_text().splitlines() and "*.example.net" in egress.read_text().splitlines(), "--sandbox allow adds hosts to the gateway's list")
    run("--sandbox", "allow", "semchave", "--allow", "nao e um host", "--prefix", home, expected=1)
    run("--sandbox", "allow", "nada", "--allow", "a.io", "--prefix", home, expected=1)
    run("--sandbox", "create", "comextra", "--allow", "internal.example", "--apply", "--prefix", home)
    check("internal.example" in Path(home, ".config/containers/volumes/sandbox-comextra/gateway/egress.txt").read_text(), "--allow at create puts the host on the list from the start")
    run("--sandbox", "rm", "comextra", "--apply", "--prefix", home)
    run("--sandbox", "rm", "chave", "--apply", "--prefix", home)
    check(not tok.exists(), "removing a sandbox removes its token secret")
    run("--sandbox", "rm", "semchave", "--apply", "--prefix", home)
    (Path(home, ".config/containers/volumes/sandbox-demo/work/trabalho.txt")).write_text("feito")
    r = run("--sandbox", "rm", "demo", "--apply", "--prefix", home)
    check(not Path(home, ".config/containers/systemd/sandbox/sandbox-demo.container").exists() and "data kept" in r.stdout
          and Path(home, ".config/containers/volumes/sandbox-demo/work/trabalho.txt").is_file(), "rm removes the units and keeps the work (and says so)")
    run("--sandbox", "create", "demo", "--apply", "--prefix", home)
    r = run("--sandbox", "rm", "demo", "--purge", "--apply", "--prefix", home, stdin="outro\n", expected=1)
    check(Path(home, ".config/containers/volumes/sandbox-demo/work/trabalho.txt").is_file() and "cancelled" in r.stdout, "rm --purge with the wrong name cancels and deletes nothing")
    run("--sandbox", "rm", "demo", "--purge", "--apply", "--prefix", home, stdin="demo\n")
    check(not Path(home, ".config/containers/volumes/sandbox-demo").exists(), "rm --purge with the name typed deletes the sandbox's folders")
    r = run("--sandbox", "rm", "proj", "--purge", "--apply", "--prefix", home, stdin="proj\n")
    check(proj.is_dir(), "a folder handed over is never deleted")
    check("podman rmi localhost/sandbox-claude:" in r.stdout, "--purge of the last sandbox of the kit also removes the kit's image (announced, in a sandbox run)")
    run("--sandbox", "rm", "demo", "--apply", "--prefix", home, expected=1)
    # clone mode and the other kits, through the CLI
    repo = Path(tmp, "repo")
    repo.mkdir()
    git = lambda *a, cwd=repo: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *a], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()
    git("init", "-q", "-b", "main")
    (repo / "a.txt").write_text("one\n")
    git("add", "."); git("commit", "-q", "-m", "first")
    r = run("--sandbox", "create", "cop", "--clone", str(repo), "--prefix", home)
    check("dry-run" in r.stdout or "simula" in r.stdout and not Path(home, ".config/containers/volumes/sandbox-cop").exists(), "--sandbox create --clone without --apply writes nothing")
    run("--sandbox", "create", "bad", "--clone", str(repo), "--workspace", str(repo), "--apply", "--prefix", home, expected=1)
    run("--sandbox", "create", "cop", "--clone", str(repo), "--apply", "--prefix", home)
    work = Path(home, ".config/containers/volumes/sandbox-cop/work")
    check((work / "a.txt").read_text() == "one\n" and (work / ".git").is_dir(), "--clone puts a git clone of the folder in the sandbox's own workspace")
    check(str(repo) not in Path(home, ".config/containers/systemd/sandbox/sandbox-cop.container").read_text(), "the original folder is not in the sandbox's unit: it is never mounted")
    r = run("--sandbox", "ls", "--prefix", home)
    check("a copy of" in r.stdout, "--sandbox ls says the sandbox works on a copy")
    r = run("--sandbox", "pull", "cop", "--prefix", home)
    check("nothing to bring" in r.stdout, "pull with no new commit says there is nothing to bring")
    (work / "b.txt").write_text("two\n")
    git("add", ".", cwd=work); git("commit", "-q", "-m", "agent: add b", cwd=work)
    r = run("--sandbox", "pull", "cop", "--prefix", home)
    check("1 new commit" in r.stdout and "agent: add b" in r.stdout and "dry-run" in r.stdout, "pull shows the commits first (dry-run)")
    check(subprocess.run(["git", "rev-parse", "--verify", "-q", "refs/sandbox/cop/main"], cwd=repo, capture_output=True).returncode != 0, "and brings nothing without --apply")
    run("--sandbox", "pull", "cop", "--apply", "--prefix", home)
    check(git("log", "--format=%s", "-1", "refs/sandbox/cop/main") == "agent: add b" and git("rev-parse", "main") == git("rev-parse", "HEAD") and not (repo / "b.txt").exists(),
          "pull --apply fetches the commits into refs/sandbox/<name>/ and touches no branch and no file of the original")
    run("--sandbox", "pull", "chave", "--prefix", home, expected=1)
    run("--sandbox", "rm", "cop", "--purge", "--apply", "--prefix", home, stdin="cop\n")
    check(repo.is_dir() and (repo / "a.txt").is_file(), "removing a clone sandbox never touches the original")
    run("--sandbox", "create", "sh", "--kit", "shell", "--apply", "--prefix", home)
    check("GATEWAY_MODE=none" in Path(home, ".config/containers/env/sandbox-sh-gw.env").read_text(), "the shell kit makes a sandbox with no model API")
    run("--sandbox", "credential", "--kit", "shell", "--prefix", home, stdin="x" * 20 + "\n", expected=1)
    run("--sandbox", "create", "cx", "--kit", "codex", "--apply", "--prefix", home)
    check("OPENAI_BASE_URL" not in Path(home, ".config/containers/env/sandbox-cx.env").read_text() and "target=OPENAI_API_KEY" not in Path(home, ".config/containers/systemd/sandbox/sandbox-cx.container").read_text(),
          "the codex kit without a kept key is login mode: no base URL, no key line")
    run("--sandbox", "rm", "sh", "--apply", "--prefix", home)
    run("--sandbox", "rm", "cx", "--apply", "--prefix", home)


def scenario_requires(tmp):
    """An option value that `requires` the NVIDIA GPU: warned about when the host has no CDI spec, quiet when it has."""
    with tempfile.TemporaryDirectory() as raiz:
        check(not I.host_has("nvidia-gpu", raiz), "an empty root has no NVIDIA CDI spec")
        (Path(raiz) / "etc/cdi").mkdir(parents=True)
        (Path(raiz) / "etc/cdi/nvidia.yaml").write_text("cdiVersion: 0.5.0\n")
        check(I.host_has("nvidia-gpu", raiz), "a CDI spec in /etc/cdi is the NVIDIA GPU")
    s = I.Service("comfyui", prefix=str(tmp), options={"gpu": "nvidia"})
    antes = I.host_has
    try:
        I.host_has = lambda f, root="/": False
        check(I.unmet_requirements(s) == [("gpu", "nvidia", "nvidia-gpu")], "the GPU value is unmet on a host without the spec")
        _, avisos = I.plan_install(s, "x")
        check(any("CDI" in a for a in avisos), "and the install warns about it")
        s2 = I.Service("comfyui", prefix=str(tmp), options={"gpu": "cpu"})
        check(I.unmet_requirements(s2) == [], "the CPU value needs nothing")
        I.host_has = lambda f, root="/": True
        check(I.unmet_requirements(s) == [], "and nothing is unmet once the host has it")
    finally:
        I.host_has = antes


def main():
    with tempfile.TemporaryDirectory() as tmp:
        home, out = str(Path(tmp) / "home"), str(Path(tmp) / "backups")
        Path(out).mkdir(parents=True)

        print("install:");            scenario_install(home)
        print("user files:");         scenario_no_overwrite(home)
        print("catalog:");            scenario_catalog(home)
        print("customization:");      scenario_override(tmp)
        print("own .container:");      scenario_custom_unit(tmp)
        print("install options:");    scenario_options(tmp)
        print("instances:");          scenario_instances(tmp)
        print("import:");             scenario_import(tmp)
        print("rollback:");           scenario_rollback(tmp)
        print("network:");            scenario_network(tmp)
        print("tailnet health:");     scenario_tailnet_health(tmp)
        print("tailnet nodes:");      scenario_tailnet_nodes(tmp)
        print("check waits:");        scenario_settle(tmp)
        print("sandbox agents:");     scenario_sandbox_agents(tmp)
        print("deprecated:");         scenario_deprecated(tmp)
        print("drift:");              scenario_drift(home)
        print("failure:");            scenario_failure(home, tmp)
        print("remove safety:");      scenario_remove_safety(tmp)
        print("archive safety:");     scenario_archive_safety(tmp)
        print("access mode:");        scenario_access(tmp)
        print("answers:");            scenario_answers(tmp)
        print("update gaps:");        scenario_update_gaps(tmp)
        print("keep-id reown:");       scenario_keepid_reown(tmp)
        print("backup first:");        scenario_backup_first(tmp)
        print("image digest:");        scenario_image_digest(tmp)
        print("env moved:");           scenario_env_moved(tmp)
        print("shared variables:");   scenario_set_var(tmp)
        print("variant migration:");   scenario_migrate_variant(tmp)
        print("sandbox:");            scenario_sandbox(tmp)
        print("backup and restore:"); tgz = scenario_backup_restore(home, out)
        if tgz:
            print("restore refuses:"); scenario_restore_refuses(home, tgz, out)
        print("removal:");            scenario_remove(home)

        print("backup exclude:");      scenario_backup_exclude(tmp)
        print("stopped on purpose:");  scenario_stopped(tmp)
        print("version pins:");        scenario_pins(tmp)
        print("host requirements:");  scenario_requires(tmp)
        print("trials:");              scenario_trial(tmp)
        print("recovery:");           scenario_recovery(tmp)

        with tempfile.TemporaryDirectory() as other:
            print("without a tailnet:"); scenario_local(other)

    print()
    if failures:
        print(f"{len(failures)} failure(s):")
        for f in failures:
            print(f"  - {f.splitlines()[0]}")
        return 1
    print("everything passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
