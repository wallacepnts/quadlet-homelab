#!/usr/bin/env bash
# Installs the Tailscale client on this host, with the host's own package manager, and sets it up the way the
# panel needs: the service on, and this user allowed to sign the host in without root.
#
#   bash install-tailscale.sh            # shows what it will run, asks, and runs it (uses sudo)
#   bash install-tailscale.sh --yes      # does not ask (bootstrap.sh has already asked)
#   bash install-tailscale.sh --dry-run  # only shows the commands
#
# The panel opens this in its server console, and bootstrap.sh offers it after the network choice, so there is one
# list of commands for every distribution. Nothing here is piped from a website into a shell: every command is
# printed first, and a distribution this does not know gets the link to Tailscale's own instructions instead.
#
# Tailscale is a host package, not a container: it has to be the host on the network (convention 20).
# On an immutable host (MicroOS, Aeon, Kalpa) the package goes into a new snapshot with `transactional-update`,
# which takes a reboot to show; the script says so and does not reboot for you.
#
# Test hooks: QH_OS_RELEASE=<file>, QH_IMMUTABLE=0|1, QH_HAVE_TAILSCALE=0|1.
set -u

case "${QH_LANG:-${LC_ALL:-${LANG:-}}}" in
    pt*) PT=1 ;;
    *)   PT=0 ;;
esac
m() { if [ "$PT" = 1 ]; then printf '%s' "$1"; else printf '%s' "$2"; fi; }
say() { printf '  %s\n' "$*"; }

YES=0; DRY=0
for a in "$@"; do
    case "$a" in
        --yes|-y) YES=1 ;;
        --dry-run) DRY=1 ;;
        -h|--help) sed -n '2,15p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) echo "?: $a" >&2; exit 2 ;;
    esac
done
[ "$(id -u)" -ne 0 ] || { say "$(m 'rode como o seu usuário, não como root: o sudo é chamado onde precisa.' 'run it as your user, not root: sudo is called where it is needed.')"; exit 1; }

OSREL="${QH_OS_RELEASE:-/etc/os-release}"
[ -r "$OSREL" ] || OSREL=/usr/lib/os-release
# shellcheck disable=SC1090
ID=""; ID_LIKE=""; VERSION_ID=""; VERSION_CODENAME=""; UBUNTU_CODENAME=""
if [ -r "$OSREL" ]; then . "$OSREL"; fi
fam="$ID $ID_LIKE"
me=$(id -un)

# ---- what is there already
if [ -n "${QH_HAVE_TAILSCALE:-}" ]; then have=$QH_HAVE_TAILSCALE; else command -v tailscale >/dev/null 2>&1 && have=1 || have=0; fi
immutable=0
if [ -n "${QH_IMMUTABLE:-}" ]; then immutable=$QH_IMMUTABLE
elif command -v transactional-update >/dev/null 2>&1 && ! touch /usr/.qh-rw-test 2>/dev/null; then immutable=1
else rm -f /usr/.qh-rw-test 2>/dev/null; fi

running=0; operator=0
if [ "$have" = 1 ] && command -v tailscale >/dev/null 2>&1 && [ -z "${QH_HAVE_TAILSCALE:-}" ]; then
    systemctl is-active --quiet tailscaled 2>/dev/null && running=1
    tailscale debug prefs 2>/dev/null | grep -Eq '"OperatorUser":[[:space:]]*"[^"]+"' && operator=1
fi

# ---- the commands, per family
cmds=(); reboot=0; unknown=0
if [ "$have" != 1 ]; then
    case " $fam " in
        *" opensuse"*|*" suse "*|*" sles "*|*" sled "*)
            if [ "$immutable" = 1 ]; then cmds+=("sudo transactional-update --non-interactive pkg install tailscale"); reboot=1
            else cmds+=("sudo zypper --non-interactive install tailscale"); fi ;;
        *" rhel "*|*" centos "*|*" rocky "*|*" almalinux "*)
            major=${VERSION_ID%%.*}
            cmds+=("sudo dnf config-manager --add-repo https://pkgs.tailscale.com/stable/centos/$major/tailscale.repo" "sudo dnf install -y tailscale") ;;
        *" fedora "*)
            cmds+=("sudo dnf config-manager addrepo --from-repofile=https://pkgs.tailscale.com/stable/fedora/tailscale.repo" "sudo dnf install -y tailscale") ;;
        *" debian "*|*" ubuntu "*)
            base=ubuntu; case " $ID " in *" debian "*|*" raspbian "*) base=debian ;; esac
            [ "$ID" = ubuntu ] || [ "$ID" = debian ] || [ "$ID" = raspbian ] || base=$([ -n "$UBUNTU_CODENAME" ] && echo ubuntu || echo debian)
            code=${UBUNTU_CODENAME:-$VERSION_CODENAME}
            if [ -z "$code" ]; then unknown=1; else
                cmds+=("sudo mkdir -p --mode=0755 /usr/share/keyrings"
                       "curl -fsSL https://pkgs.tailscale.com/stable/$base/$code.noarmor.gpg | sudo tee /usr/share/keyrings/tailscale-archive-keyring.gpg >/dev/null"
                       "curl -fsSL https://pkgs.tailscale.com/stable/$base/$code.tailscale-keyring.list | sudo tee /etc/apt/sources.list.d/tailscale.list >/dev/null"
                       "sudo apt-get update" "sudo apt-get install -y tailscale")
            fi ;;
        *" arch "*|*" manjaro "*)
            cmds+=("sudo pacman -S --noconfirm tailscale") ;;
        *) unknown=1 ;;
    esac
fi
if [ "$unknown" = 1 ]; then
    say "$(m 'não conheço o gerenciador de pacotes desta distribuição. As instruções oficiais:' "I do not know this distribution's package manager. The official instructions:")"
    say "  https://tailscale.com/download/linux"
    exit 3
fi
# the service and the operator come after the package (on an immutable host, after the reboot: the unit is not there yet)
if [ "$reboot" = 0 ]; then
    [ "$running" = 1 ] || cmds+=("sudo systemctl enable --now tailscaled" "sleep 3")
    [ "$operator" = 1 ] || cmds+=("sudo tailscale set --operator=$me")
fi

if [ "${#cmds[@]}" -eq 0 ]; then
    say "$(m 'o Tailscale já está instalado, ligado e liberado para o seu usuário. Falta entrar na rede: pelo painel (Configurações → Rede) ou com `tailscale up`.' 'Tailscale is already installed, running and open to your user. What is left is joining the network: in the panel (Settings → Network) or with `tailscale up`.')"
    exit 0
fi

say "$(m 'O que vai rodar (usa sudo):' 'What will run (uses sudo):')"
for c in "${cmds[@]}"; do say "  $c"; done
[ "$reboot" = 1 ] && say "$(m 'Este host é imutável: o pacote entra num novo snapshot e só aparece depois de reiniciar.' 'This host is immutable: the package goes into a new snapshot and only shows after a reboot.')"
[ "$DRY" = 1 ] && { say "$(m '(só mostrando: nada foi executado)' '(dry run: nothing was executed)')"; exit 0; }

if [ "$YES" != 1 ]; then
    printf '  %s ' "$(m 'Rodar agora? [s/N]' 'Run it now? [y/N]')"
    resp=""
    if [ -t 0 ]; then read -r resp; else { read -r resp < /dev/tty; } 2>/dev/null || resp=""; fi
    case "$resp" in s|S|y|Y|sim|yes) ;; *) say "$(m 'nada foi feito.' 'nothing was done.')"; exit 1 ;; esac
fi

for c in "${cmds[@]}"; do
    say "\$ $c"
    bash -c "$c" || { say "$(m 'falhou. Corrija e rode de novo: o que já está feito é pulado.' 'it failed. Fix it and run again: what is already done is skipped.')"; exit 1; }
done

if [ "$reboot" = 1 ]; then
    say "$(m 'Pacote instalado no novo snapshot. REINICIE o computador e rode isto de novo para ligar o serviço.' 'Package installed in the new snapshot. REBOOT, then run this again to turn the service on.')"
    exit 0
fi
say "$(m 'Pronto. Falta entrar na rede: pelo painel (Configurações → Rede) ou com `tailscale up`.' 'Done. What is left is joining the network: in the panel (Settings → Network) or with `tailscale up`.')"
