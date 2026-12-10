#!/usr/bin/env python3
"""install-tailscale.sh, in dry-run, against the os-release of several distributions: the commands it would run.

    python3 test_install_tailscale.py
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RELEASES = {
    "tumbleweed": 'ID="opensuse-tumbleweed"\nID_LIKE="opensuse suse"\nVERSION_ID="20261201"\n',
    "microos": 'ID="opensuse-microos"\nID_LIKE="suse opensuse opensuse-tumbleweed"\nVERSION_ID="20261201"\n',
    "leap": 'ID="opensuse-leap"\nID_LIKE="suse opensuse"\nVERSION_ID="16.0"\n',
    "fedora": 'ID=fedora\nVERSION_ID=43\n',
    "rocky": 'ID="rocky"\nID_LIKE="rhel centos fedora"\nVERSION_ID="9.5"\n',
    "ubuntu": 'ID=ubuntu\nID_LIKE=debian\nVERSION_ID="24.04"\nVERSION_CODENAME=noble\nUBUNTU_CODENAME=noble\n',
    "debian": 'ID=debian\nVERSION_ID="12"\nVERSION_CODENAME=bookworm\n',
    "mint": 'ID=linuxmint\nID_LIKE="ubuntu debian"\nVERSION_ID="22"\nVERSION_CODENAME=wilma\nUBUNTU_CODENAME=noble\n',
    "arch": 'ID=arch\n',
    "alpine": 'ID=alpine\nVERSION_ID=3.22\n',
}


def run(release, **env):
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp, "os-release")
        f.write_text(RELEASES[release])
        e = {**os.environ, "QH_OS_RELEASE": str(f), "QH_LANG": "en", "QH_HAVE_TAILSCALE": "0", "QH_IMMUTABLE": "0", **env}
        r = subprocess.run(["bash", str(ROOT / "install-tailscale.sh"), "--dry-run"], capture_output=True, text=True, env=e)
        return r.returncode, r.stdout


failures = []


def check(cond, what):
    print(("  ok    " if cond else "  FAIL  ") + what)
    if not cond:
        failures.append(what)


rc, out = run("tumbleweed")
check(rc == 0 and "sudo zypper --non-interactive install tailscale" in out and "systemctl enable --now tailscaled" in out
      and "tailscale set --operator=" in out and "transactional-update" not in out and "nothing was executed" in out, "openSUSE Tumbleweed: zypper, the service, the operator")
rc, out = run("microos", QH_IMMUTABLE="1")
check(rc == 0 and "transactional-update --non-interactive pkg install tailscale" in out and "reboot" in out
      and "enable --now tailscaled" not in out and "--operator" not in out, "MicroOS: a snapshot, a reboot, and no service step before it")
rc, out = run("leap")
check("zypper" in out, "Leap: zypper")
rc, out = run("fedora")
check("addrepo --from-repofile=https://pkgs.tailscale.com/stable/fedora/tailscale.repo" in out and "dnf install -y tailscale" in out, "Fedora: the repo, then dnf")
rc, out = run("rocky")
check("stable/centos/9/tailscale.repo" in out and "dnf install -y tailscale" in out, "Rocky 9: the centos/9 repo")
rc, out = run("ubuntu")
check("stable/ubuntu/noble.noarmor.gpg" in out and "stable/ubuntu/noble.tailscale-keyring.list" in out and "apt-get install -y tailscale" in out, "Ubuntu: noble's key and list, then apt")
rc, out = run("debian")
check("stable/debian/bookworm.noarmor.gpg" in out, "Debian: bookworm")
rc, out = run("mint")
check("stable/ubuntu/noble" in out, "Mint: its Ubuntu base (noble)")
rc, out = run("arch")
check("pacman -S --noconfirm tailscale" in out, "Arch: pacman")
rc, out = run("alpine")
check(rc == 3 and "https://tailscale.com/download/linux" in out and "sudo" not in out, "an unknown distribution: the official link, and nothing run")
rc, out = run("tumbleweed", QH_HAVE_TAILSCALE="1")
check("zypper" not in out and "enable --now tailscaled" in out and "--operator" in out, "already installed: only the service and the operator")
rc, out = run("tumbleweed", QH_LANG="pt")
check("O que vai rodar" in out, "in Portuguese when asked")
# an unknown flag is refused, and a real (not dry) run without a yes and without a terminal does nothing
r = subprocess.run(["bash", str(ROOT / "install-tailscale.sh"), "--nope"], capture_output=True, text=True)
check(r.returncode == 2, "an unknown flag is refused")
with tempfile.TemporaryDirectory() as tmp:
    Path(tmp, "os-release").write_text(RELEASES["tumbleweed"])
    r = subprocess.run(["bash", str(ROOT / "install-tailscale.sh")], capture_output=True, text=True, stdin=subprocess.DEVNULL, start_new_session=True,
                       env={**os.environ, "QH_OS_RELEASE": f"{tmp}/os-release", "QH_LANG": "en", "QH_HAVE_TAILSCALE": "0", "QH_IMMUTABLE": "0"})
    check(r.returncode == 1 and "nothing was done" in r.stdout and "$ sudo" not in r.stdout, "without a yes and a terminal to ask on, nothing is run")

print("\n" + ("everything passed" if not failures else f"{len(failures)} failed"))
sys.exit(1 if failures else 0)
