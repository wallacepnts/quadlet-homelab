#!/usr/bin/env bash
# Gets this repository onto a fresh host and starts its web panel, which is how you use it:
# install, update, back up, customize and remove services from a browser.
#
#   curl -fsSL https://raw.githubusercontent.com/wallacepnts/quadlet-homelab/main/bootstrap.sh | bash
#   curl -fsSL .../bootstrap.sh | bash -s -- memos     # and show the plan for one service
#
# What it deliberately does NOT do:
#
#   - run as root. Every service here is rootless Podman under `systemd --user`;
#     nothing in this repository writes outside your home. A bootstrap asking
#     for sudo would be the wrong shape for what it installs.
#   - install packages. Which command that is depends on your distribution, and
#     on an immutable one it also needs a reboot — not a thing to trigger from
#     a pipe.
#   - install a service. The panel (or `qh`, which is its engine, dry-run by default)
#     shows what an install would do before it does it; nothing is installed from here.
#
# What it does start: the panel, as a `systemd --user` service of yours (NO_PANEL=1 skips it).
set -euo pipefail

REPO=${REPO:-https://github.com/wallacepnts/quadlet-homelab}
DEST=${DEST:-$HOME/quadlet-homelab}

say()  { printf '  %s\n' "$*"; }
fail() { printf '\n  %s\n' "$*" >&2; exit 1; }

# Portuguese when the environment asks for it; QH_LANG wins, so a single run can
# be forced either way. Each message is a variable, chosen once, because two
# blocks of assignments read better in shell than translating strings at print.
case "${QH_LANG:-${LC_ALL:-${LANG:-}}}" in
pt*)
    M_ROOT="não rode isto como root — ver o cabeçalho deste script."
    M_MISSING="faltando:"
    M_INSTALL1="Instale com o gerenciador de pacotes da sua distribuição e rode"
    M_INSTALL2="de novo. Em sistema imutável o comando é outro e exige reboot."
    M_DEPSOK="git, python3, podman: ok"
    M_OLD1="é antigo demais — 5.4.2 ou mais novo é obrigatório (regra 23 das convenções)."
    M_OLD2="atualize o podman, ou use uma distribuição que traga 6.x."
    M_NOSD="systemd --user não está rodando para este usuário (tente: loginctl enable-linger $USER)"
    M_SDOK="systemd --user: ok"
    M_DIRS="~/.config/containers/{systemd,secrets,env,volumes}: prontos"
    M_NOFF="não consegui avançar" ; M_NOFF2="— deixando como está"
    M_UPD="atualizado" ; M_CLONED="clonado em"
    M_NOTGIT="existe e não é um clone git — mova, ou defina DEST="
    M_TAKEN=": já há outro arquivo aí — deixado em paz"
    M_OTHER="roda outra cópia — apague o link e rode de novo:"
    M_NOPATH="~/.local/bin ainda não está no PATH. Acrescente esta linha ao rc do seu shell:"
    M_PLAN="o plano de" ; M_PLAN2="(nada foi feito ainda):"
    M_TORUN="para executar:"
    M_NEXT="a seguir:"
    M_C1="  qh                 # os serviços"
    M_C2="  qh memos           # o plano de um, sem instalar"
    M_C3="  qh memos --apply   # fazer"
    M_ASK="Como os serviços devem ficar acessíveis?"
    M_A1="  1) só local          porta na rede local, sem tailnet (o mais simples)"
    M_A2="  2) Tailscale         cada app ganha um nome HTTPS na sua tailnet  [padrão]"
    M_A3="  3) Headscale         sua própria rede, sem conta em terceiros (o servidor roda aqui)"
    M_CHOICE="1, 2 ou 3 (Enter para o padrão):"
    M_SAVED="rede salva:"
    M_NETNAME="nome da sua rede (os apps ganham nomes nela) [casa]:"
    M_NETAPPLY="para aplicar (instala o que falta e liga):"
    M_TSASK="O Tailscale não está instalado neste computador. Instalar agora (mostra os comandos e pede confirmação; usa sudo)? [s/N]"
    M_PASK="De onde você vai abrir o painel?"
    M_P1="  1) só desta máquina     (127.0.0.1; de outro computador, por ssh -L)  [padrão]"
    M_P2="  2) da rede local        (qualquer aparelho da LAN, com a sua conta)"
    M_P3="  3) da tailnet           (precisa do Tailscale neste host)"
    M_PNOTS="o Tailscale não respondeu: o painel fica só nesta máquina."
    M_PUP="painel no ar:"
    M_PDOWN="o painel não subiu em 15 s — veja: journalctl --user -u qh-store -n 30"
    M_PTOKEN="primeiro acesso: abra o endereço e crie a sua conta (usuário e senha) agora"
    M_PFW="se o firewall estiver ativo, libere a porta 8484 (ex.: sudo firewall-cmd --add-port=8484/tcp --permanent)"
    M_PLINGER="para o painel subir sozinho no boot: loginctl enable-linger $USER"
    M_PGPU="placa de vídeo: para os apps usarem a GPU (Jellyfin, Immich…), seu usuário precisa estar no grupo %s (e entrar de novo na sessão depois)."
    M_PGPUASK="adicionar seu usuário a esse grupo agora (usa sudo)? [s/N]"
    M_PGPUOK="feito. Saia e entre de novo na sessão para valer."
    M_PGPUFAIL="não deu certo; rode à mão:"
    M_PDLG="limites de memória e CPU: o systemd do seu usuário não delega esses controladores, então os controles deslizantes de Personalizar ficam desligados (com um limite o container nem sobe)."
    M_PDLGASK="ligar agora (cria /etc/systemd/system/user@.service.d/delegate.conf, usa sudo)? [s/N]"
    M_PDLGOK="feito. Saia e entre de novo na sessão (ou reinicie) para valer."
    M_PDLGDONE="a delegação já está configurada: falta sair e entrar de novo na sessão (ou reiniciar)."
    M_PRT="runtime dos containers: o Podman usa o %s, e o acesso à placa de vídeo sem ser root só funciona com o crun (que está instalado)."
    M_PRTASK="usar o crun (cria ~/.config/containers/containers.conf.d/60-crun.conf, sem sudo)? [s/N]"
    M_PRTOK="feito: o crun vale para os containers que subirem a partir de agora."
    M_PNFT="rede dos containers: o kernel deste host não aceita uma regra do nftables que o Podman usa, e apps em rede própria não sobem. Com o iptables eles sobem."
    M_PNFTASK="usar o iptables (cria ~/.config/containers/containers.conf.d/60-firewall.conf, sem sudo)? [s/N]"
    M_PNFTOK="feito: o iptables vale para os containers que subirem a partir de agora."
    M_POPEN="abra o painel no navegador e instale os apps por ele."
    ;;
*)
    M_ROOT="do not run this as root — see the header of this script."
    M_MISSING="missing:"
    M_INSTALL1="Install them with your distribution's package manager, then run this"
    M_INSTALL2="again. On an immutable system the command differs and needs a reboot."
    M_DEPSOK="git, python3, podman: ok"
    M_OLD1="is too old — 5.4.2 or newer is required (conventions, rule 23)."
    M_OLD2="upgrade podman, or use a distribution that ships 6.x."
    M_NOSD="systemd --user is not running for this user (try: loginctl enable-linger $USER)"
    M_SDOK="systemd --user: ok"
    M_DIRS="~/.config/containers/{systemd,secrets,env,volumes}: ready"
    M_NOFF="could not fast-forward" ; M_NOFF2="— leaving it alone"
    M_UPD="updated" ; M_CLONED="cloned into"
    M_NOTGIT="exists and is not a git clone — move it or set DEST="
    M_TAKEN=": a different file is already there — left alone"
    M_OTHER="runs another copy — delete the link and run again:"
    M_NOPATH="~/.local/bin is not in PATH yet. Add this line to your shell's rc file:"
    M_PLAN="the plan for" ; M_PLAN2="(nothing is done yet):"
    M_TORUN="to run it:"
    M_NEXT="next:"
    M_C1="  qh                 # the services"
    M_C2="  qh memos           # the plan for one, without installing"
    M_C3="  qh memos --apply   # do it"
    M_ASK="How should the services be reachable?"
    M_A1="  1) local only        a port on the local network, no tailnet (the simplest)"
    M_A2="  2) Tailscale         each app gets an HTTPS name on your tailnet  [default]"
    M_A3="  3) Headscale         a network of your own, no account at a third party (the server runs here)"
    M_CHOICE="1, 2 or 3 (Enter for the default):"
    M_SAVED="network saved:"
    M_NETNAME="name of your network (the apps get names in it) [casa]:"
    M_NETAPPLY="to apply it (installs what is missing and turns it on):"
    M_TSASK="Tailscale is not installed on this computer. Install it now (shows the commands and asks first; uses sudo)? [y/N]"
    M_PASK="Where will you open the panel from?"
    M_P1="  1) this machine only    (127.0.0.1; from another computer, over ssh -L)  [default]"
    M_P2="  2) the local network    (any device on the LAN, with your account)"
    M_P3="  3) the tailnet          (needs Tailscale on this host)"
    M_PNOTS="Tailscale did not answer: the panel stays on this machine only."
    M_PUP="panel is up:"
    M_PDOWN="the panel did not come up in 15 s — see: journalctl --user -u qh-store -n 30"
    M_PTOKEN="first access: open the address and make your account (user and password) now"
    M_PFW="if a firewall is active, open port 8484 (e.g. sudo firewall-cmd --add-port=8484/tcp --permanent)"
    M_PLINGER="so the panel starts at boot on its own: loginctl enable-linger $USER"
    M_PGPU="video card: for apps to use the GPU (Jellyfin, Immich…), your user has to be in the %s group (and log in again afterwards)."
    M_PGPUASK="add your user to that group now (uses sudo)? [y/N]"
    M_PGPUOK="done. Log out and back in for it to apply."
    M_PGPUFAIL="that did not work; run it by hand:"
    M_PDLG="memory and CPU limits: your user's systemd does not delegate those controllers, so the sliders in Customize stay off (with a limit the container would not start)."
    M_PDLGASK="turn it on now (creates /etc/systemd/system/user@.service.d/delegate.conf, uses sudo)? [y/N]"
    M_PDLGOK="done. Log out and back in (or reboot) for it to apply."
    M_PRT="container runtime: Podman uses %s, and video card access without root only works with crun (which is installed)."
    M_PRTASK="use crun (creates ~/.config/containers/containers.conf.d/60-crun.conf, no sudo)? [y/N]"
    M_PRTOK="done: crun applies to containers started from now on."
    M_PDLGDONE="delegation is already set up: log out and back in (or reboot) for it to apply."
    M_PNFT="container network: this host's kernel refuses an nftables rule Podman uses, so apps on their own network do not start. With iptables they do."
    M_PNFTASK="use iptables (creates ~/.config/containers/containers.conf.d/60-firewall.conf, no sudo)? [y/N]"
    M_PNFTOK="done: iptables applies to containers started from now on."
    M_POPEN="open the panel in a browser and install apps from there."
    ;;
esac

[ "$(id -u)" -ne 0 ] || fail "$M_ROOT"

printf '\nquadlet-homelab\n\n'

# 1. What has to be there already. Nothing here is installed for you: on an
#    immutable host that is a reboot, and it is your call to make.
missing=()
for c in git python3 podman; do command -v "$c" >/dev/null || missing+=("$c"); done
if [ ${#missing[@]} -gt 0 ]; then
    say "$M_MISSING ${missing[*]}"
    say ""
    say "$M_INSTALL1"
    say "$M_INSTALL2"
    exit 1
fi
say "$M_DEPSOK"

# 1b. Podman 5.4.2 is the floor (conventions, rule 23): the one Debian 13 ships, and the oldest whose Quadlet
#     generator takes the units (an app that needs a newer one says so, and `qh` checks it). `Notify=healthy` alone
#     needs 5.0: 601 of the 614 units use it.
pv=$(podman --version 2>/dev/null | grep -oE '[0-9]+\.[0-9]+(\.[0-9]+)?' | head -1)
if [ -n "$pv" ] && [ "$(printf '%s\n' 5.4.2 "$pv" | sort -V | head -1)" != 5.4.2 ]; then
    say "podman $pv $M_OLD1"
    fail "$M_OLD2"
fi
say "podman ${pv:-?}: ok"

# 2. `systemd --user` has to be live, or every `systemctl --user` below is a
#    confusing failure later instead of a clear one now.
systemctl --user show-environment >/dev/null 2>&1 \
    || fail "$M_NOSD"
say "$M_SDOK"

# 3. The four directories. This is the whole of "step zero" in the README.
mkdir -p "$HOME"/.config/containers/{systemd,secrets,env,volumes}
say "$M_DIRS"

# 4. The repository. Updating an existing clone is --ff-only so local edits are
#    never silently thrown away; a diverged clone is yours to sort out.
if [ -d "$DEST/.git" ]; then
    git -C "$DEST" pull --ff-only --quiet || say "$M_NOFF $DEST $M_NOFF2"
    say "$M_UPD $DEST"
else
    [ -e "$DEST" ] && fail "$DEST $M_NOTGIT."
    git clone --quiet "$REPO" "$DEST"
    say "$M_CLONED $DEST"
fi

cd "$DEST"

# 5. The four tools on PATH, so the repository's location stops mattering.
#    Only ever into ~/.local/bin: no sudo, nothing outside your home, and
#    nothing written to your shell's rc file — a bootstrap that edits how every
#    future shell starts is doing more than it was asked to. If PATH needs the
#    line, you get told, and you add it. Set NO_LINKS=1 to skip this entirely.
link() {
    local target="$DEST/$1" name=$2 dest="$HOME/.local/bin/$2" atual
    if [ -e "$dest" ]; then
        atual=$(readlink -f "$dest" 2>/dev/null)
        [ "$atual" = "$(readlink -f "$target")" ] && return   # já é este, nada a dizer
        # Another checkout of the same repository is the quiet failure, not the
        # harmless case this once assumed: the command answers, out of a copy
        # this script never updates. One left 41 commits behind reported 44
        # services as outdated that were not. Name the copy that answers; the
        # link is still the user's to move.
        [ "$(basename "$atual")" = "$1" ] \
            && { say "$name $M_OTHER ${atual/#$HOME/\~}"; return; }
        say "$name$M_TAKEN"
        return
    fi
    ln -sfn "$target" "$dest"
    say "$name -> ${target/#$HOME/\~}"
}

if [ "${NO_LINKS:-}" != 1 ]; then
    mkdir -p "$HOME/.local/bin"
    printf '\n'
    link install.py qh
    link check.py   qh-check
    link updates.py qh-updates
    link store.py   qh-store
    case ":$PATH:" in
        *":$HOME/.local/bin:"*) ;;
        *) say ""
           say "$M_NOPATH"
           say '  export PATH="$HOME/.local/bin:$PATH"' ;;
    esac
fi

# 5b. The rule every install and update follows. Asked once, changed whenever
#     with `qh --set-access`. Read from /dev/tty because under `curl | bash`
#     stdin is the script itself; with no terminal the default stands.
ACCESS_FILE="$HOME/.config/quadlet-homelab/access"
if [ ! -f "$ACCESS_FILE" ] && [ -r /dev/tty ]; then
    printf '\n'
    say "$M_ASK"
    say "$M_A1"
    say "$M_A2"
    say "$M_A3"
    printf '  %s ' "$M_CHOICE"
    read -r escolha < /dev/tty || escolha=""
    # The network is part of the project: local only, Tailscale or Headscale. The choice is only recorded
    # here (network.json and the access rule); `qh --network` applies it, and the panel can change it later.
    # Nothing is installed without asking: Tailscale is offered below (install-tailscale.sh, which prints
    # every command first); the rest is left to `qh --network` and the panel.
    case "$escolha" in
        1) rede=local;     modo=local ;;
        3) rede=headscale; modo=tailnet ;;
        *) rede=tailscale; modo=tailnet ;;
    esac
    nome=""
    if [ "$rede" = headscale ]; then
        printf '  %s ' "$M_NETNAME"
        read -r nome < /dev/tty || nome=""
        nome=$(printf '%s' "${nome:-casa}" | tr 'A-Z' 'a-z' | tr -c 'a-z0-9\n-' '-' | sed 's/^-*//; s/-*$//')
        nome=${nome:-casa}
    fi
    mkdir -p "$(dirname "$ACCESS_FILE")"
    printf '%s\n' "$modo" > "$ACCESS_FILE"
    printf '{\n  "mode": "%s",\n  "server_url": "",\n  "tailnet": "%s"\n}\n' "$rede" "$nome" > "$(dirname "$ACCESS_FILE")/network.json"
    say "$M_SAVED $rede"
    if [ "$rede" = tailscale ] && ! command -v tailscale >/dev/null 2>&1 && [ -r /dev/tty ] \
       && [ "${PANEL_DRY:-}" != 1 ] && [ -f "$DEST/install-tailscale.sh" ]; then
        printf '  %s ' "$M_TSASK"
        read -r ts_ans < /dev/tty || ts_ans=""
        case "$ts_ans" in
            s|S|y|Y) bash "$DEST/install-tailscale.sh" --yes || true ;;
        esac
    fi
    if [ "$rede" != local ]; then
        say "$M_NETAPPLY"
        say "  qh --network $rede${nome:+ --tailnet $nome} --apply"
    fi
fi

# 6. The panel: a `systemd --user` service (not a Quadlet: it drives systemd and podman as you), started
#    now. Where it listens is asked once, when its unit does not exist yet; a re-run keeps the answer.
#    PANEL_DRY=1 only says what it would do (the tests use it).
PANEL_URL=""
setup_panel() {
    [ "${NO_PANEL:-}" = 1 ] || [ "${NO_LINKS:-}" = 1 ] && return 0
    local unit_dir="$HOME/.config/systemd/user" listen="" escolha="" ip=""
    if [ ! -f "$unit_dir/qh-store.service" ] && [ -r /dev/tty ]; then
        printf '\n'
        say "$M_PASK"; say "$M_P1"; say "$M_P2"; say "$M_P3"
        printf '  %s ' "$M_CHOICE"
        { read -r escolha < /dev/tty; } 2>/dev/null || escolha=""
    fi
    case "$escolha" in
        2) listen="0.0.0.0:8484" ;;
        3) ip=$(tailscale ip -4 2>/dev/null | head -1 || true)
           if [ -n "$ip" ]; then listen="127.0.0.1:8484,$ip:8484"; else say "$M_PNOTS"; fi ;;
    esac
    if [ "${PANEL_DRY:-}" = 1 ]; then
        say "panel: unit -> $unit_dir/qh-store.service  listen=${listen:-default}"
        return 0
    fi
    mkdir -p "$unit_dir"
    install -m 644 "$DEST/store/qh-store.service" "$unit_dir/qh-store.service"
    if [ -n "$listen" ]; then
        mkdir -p "$unit_dir/qh-store.service.d"
        printf '[Service]\nEnvironment=QH_STORE_LISTEN=%s\n' "$listen" > "$unit_dir/qh-store.service.d/listen.conf"
    fi
    systemctl --user daemon-reload
    systemctl --user enable qh-store.service >/dev/null 2>&1 || true
    systemctl --user enable --now podman.socket >/dev/null 2>&1 || true      # the panel reads Podman through it (no process per read); without it, the CLI
    systemctl --user restart qh-store.service
    local token="$HOME/.config/quadlet-homelab/store-token" i
    for i in $(seq 1 30); do
        [ -s "$token" ] && systemctl --user is-active --quiet qh-store.service && break
        sleep 0.5
    done
    if [ ! -s "$token" ] || ! systemctl --user is-active --quiet qh-store.service; then
        say "$M_PDOWN"; return 0
    fi
    # Where it answers, from what it was given (a re-run reads the drop-in back).
    [ -z "$listen" ] && listen=$(sed -n 's/^Environment=QH_STORE_LISTEN=//p' "$unit_dir/qh-store.service.d/listen.conf" 2>/dev/null | head -1)
    case "${listen:-127.0.0.1:8484}" in
        0.0.0.0:*) PANEL_URL="http://$(hostname -I 2>/dev/null | awk '{print $1}'):8484"; say "$M_PFW" ;;
        *,*) PANEL_URL="http://${listen##*,}" ;;
        *) PANEL_URL="http://${listen:-127.0.0.1:8484}" ;;
    esac
    printf '\n'
    say "$M_PUP $PANEL_URL"
    say "$M_PTOKEN"
    loginctl enable-linger "$USER" >/dev/null 2>&1 || say "$M_PLINGER"
}
setup_panel

# 6b. A video card the user cannot open (the group that owns /dev/dri/renderD128 is not theirs): apps cannot use the GPU
#     until they are in it. It takes sudo, so it is asked, never done on its own: on a terminal the answer decides
#     (the default is no); with no terminal, or under PANEL_DRY, the command is only printed. NO_GPU_CHECK=1 skips this.
setup_gpu() {
    [ "${NO_GPU_CHECK:-}" = 1 ] && return 0
    [ -e /dev/dri/renderD128 ] || return 0
    local grupo cmd resp=""
    grupo=$(stat -c %G /dev/dri/renderD128 2>/dev/null)
    { [ -z "$grupo" ] || [ "$grupo" = UNKNOWN ]; } && return 0
    id -nG | tr ' ' '\n' | grep -qx "$grupo" && return 0
    cmd="sudo usermod -aG $grupo,video $USER"
    printf '\n'
    # shellcheck disable=SC2059
    say "$(printf "$M_PGPU" "$grupo")"
    if [ "${PANEL_DRY:-}" != 1 ] && { : < /dev/tty; } 2>/dev/null; then       # a terminal that can really be opened
        printf '  %s ' "$M_PGPUASK"
        { read -r resp < /dev/tty; } 2>/dev/null || resp=""
        case "$resp" in
            s|S|y|Y|sim|yes)
                if $cmd; then say "$M_PGPUOK"; else say "$M_PGPUFAIL  $cmd"; fi
                return 0 ;;
        esac
    fi
    say "  $cmd"
}
setup_gpu

# 6c. The memory and CPU limits of Customize need those cgroup controllers delegated to the user's systemd; without them a
#     container with a limit does not start, so the panel keeps the sliders off. Turning it on is a root change (a drop-in
#     for user@.service) and takes a new login: asked like the video card, never done on its own. NO_DELEGATE_CHECK=1 skips.
setup_delegate() {
    [ "${NO_DELEGATE_CHECK:-}" = 1 ] && return 0
    local uid dir ctl cmd resp="" arq=/etc/systemd/system/user@.service.d/delegate.conf
    uid=$(id -u)
    ctl=/sys/fs/cgroup/user.slice/user-$uid.slice/user@$uid.service/cgroup.controllers
    [ -r "$ctl" ] || return 0
    tr ' ' '\n' < "$ctl" | grep -qx memory && tr ' ' '\n' < "$ctl" | grep -qx cpu && return 0
    printf '\n'
    if [ -f "$arq" ]; then say "$M_PDLGDONE"; return 0; fi
    say "$M_PDLG"
    cmd="sudo sh -c 'mkdir -p /etc/systemd/system/user@.service.d && printf \"[Service]\\nDelegate=cpu cpuset io memory pids\\n\" > $arq && systemctl daemon-reload'"
    if [ "${PANEL_DRY:-}" != 1 ] && { : < /dev/tty; } 2>/dev/null; then
        printf '  %s ' "$M_PDLGASK"
        { read -r resp < /dev/tty; } 2>/dev/null || resp=""
        case "$resp" in
            s|S|y|Y|sim|yes)
                if sudo sh -c "mkdir -p /etc/systemd/system/user@.service.d && printf '[Service]\nDelegate=cpu cpuset io memory pids\n' > $arq && systemctl daemon-reload"; then
                    say "$M_PDLGOK"
                else
                    say "$M_PGPUFAIL  $cmd"
                fi
                return 0 ;;
        esac
    fi
    say "  $cmd"
}
setup_delegate

# 6d. Rootless GPU access (the video card's groups, `keep-groups`) only works with the crun runtime; the SUSE drop-in pins runc,
#     and a drop-in in containers.conf.d wins over it. A file in the user's home, no root: asked, never done on its own.
#     NO_RUNTIME_CHECK=1 skips.
setup_runtime() {
    [ "${NO_RUNTIME_CHECK:-}" = 1 ] && return 0
    local rt resp="" dir="$HOME/.config/containers/containers.conf.d"
    command -v crun >/dev/null 2>&1 || return 0
    rt=$(podman info --format '{{.Host.OCIRuntime.Name}}' 2>/dev/null) || return 0
    [ -n "$rt" ] && [ "$rt" != crun ] || return 0
    printf '\n'
    # shellcheck disable=SC2059
    say "$(printf "$M_PRT" "$rt")"
    if [ "${PANEL_DRY:-}" != 1 ] && { : < /dev/tty; } 2>/dev/null; then
        printf '  %s ' "$M_PRTASK"
        { read -r resp < /dev/tty; } 2>/dev/null || resp=""
        case "$resp" in
            s|S|y|Y|sim|yes)
                if mkdir -p "$dir" && printf '[engine]\nruntime = "crun"\n' > "$dir/60-crun.conf"; then
                    say "$M_PRTOK"
                else
                    say "$M_PGPUFAIL  printf '[engine]\\nruntime = \"crun\"\\n' > $dir/60-crun.conf"
                fi
                return 0 ;;
        esac
    fi
    say "  mkdir -p $dir && printf '[engine]\\nruntime = \"crun\"\\n' > $dir/60-crun.conf"
}
setup_runtime

# 6e. Some kernels (the Debian VM of Android's Terminal is one) lack nftables' `fib`, which Podman's network uses: a container on a
#     bridge network then fails to start with a netavark error. iptables works there. Probed in the rootless network namespace, only
#     offered when plain nftables works and that rule does not; a drop-in in the user's home, asked, never done on its own.
#     NO_FIREWALL_CHECK=1 skips.
setup_firewall() {
    [ "${NO_FIREWALL_CHECK:-}" = 1 ] && return 0
    local nft ipt resp="" dir="$HOME/.config/containers/containers.conf.d"
    nft=$(command -v nft || echo /usr/sbin/nft)
    ipt=$(command -v iptables || echo /usr/sbin/iptables)
    [ -x "$nft" ] && [ -x "$ipt" ] || return 0
    grep -qs '^ *firewall_driver' "$HOME/.config/containers/containers.conf" "$dir"/*.conf && return 0
    echo 'table inet qh_probe { }' | podman unshare --rootless-netns "$nft" -f - >/dev/null 2>&1 || return 0
    echo 'table inet qh_probe { chain c { type nat hook prerouting priority -100; fib daddr type local accept; }; }' |
        podman unshare --rootless-netns "$nft" -f - >/dev/null 2>&1 && return 0
    printf '\n'
    say "$M_PNFT"
    if [ "${PANEL_DRY:-}" != 1 ] && { : < /dev/tty; } 2>/dev/null; then
        printf '  %s ' "$M_PNFTASK"
        { read -r resp < /dev/tty; } 2>/dev/null || resp=""
        case "$resp" in
            s|S|y|Y|sim|yes)
                if mkdir -p "$dir" && printf '[network]\nfirewall_driver = "iptables"\n' > "$dir/60-firewall.conf"; then
                    say "$M_PNFTOK"
                    return 0
                fi ;;
        esac
    fi
    say "  printf '[network]\\nfirewall_driver = \"iptables\"\\n' > $dir/60-firewall.conf"
}
setup_firewall

# 7. Hand over. With the panel up, that is where to go; with an argument, a service's plan (a dry-run).
printf '\n'
if [ -n "$PANEL_URL" ] && [ $# -eq 0 ]; then
    say "$M_POPEN"
elif [ $# -gt 0 ]; then
    say "$M_PLAN $1 $M_PLAN2"
    printf '\n'
    python3 install.py "$@"
    printf '\n'
    say "$M_TORUN  qh $* --apply"
else
    say "$M_NEXT"
    say "$M_C1"
    say "$M_C2"
    say "$M_C3"
fi
printf '\n'
