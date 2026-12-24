#!/usr/bin/env python3
"""Installs a service from this repository on the host, deriving the steps from the unit.

Most of what a service README tells you to do is already stated, in a
structured way, inside the `.container` itself: `Volume=` says which directory
to create, `EnvironmentFile=` says where the `.env` goes, `Secret=` says which
secrets exist, `User=` says the volume needs a `podman unshare chown`. This
script reads that and runs it.

What can NOT be derived lives in `apps/<app>/app.json` — today only each
secret's recipe and the destination of a config file that lands inside a
directory volume.

    python3 install.py traccar             # dry-run: only shows what it would do
    python3 install.py traccar --apply
    python3 install.py traccar --apply --prefix /tmp/test   # sandbox

No dependencies: stdlib only.
"""

import argparse
import collections
import configparser
import difflib
import getpass
import importlib.util
import json
import os
import re
import secrets
import shlex
import shutil
import string
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse
from pathlib import Path

import imagepin
import instances
import manifest
import migrate
import arrlink
import stars
import network
import overrides
import qhui
import sandbox
import tailnetapi
import trials

# The docstring `--help` opens with. It is prose, not a phrase, so it is a
# second text rather than an entry in a translation table.
AJUDA_PT = """Instala um serviço deste repositório no host, derivando os passos da unit.

Quase tudo que o README de um serviço manda fazer já está declarado, de forma
estruturada, dentro do próprio `.container`: o `Volume=` diz qual diretório
criar, o `EnvironmentFile=` diz onde vai o `.env`, o `Secret=` diz quais
segredos existem, o `User=` diz que o volume precisa de `podman unshare chown`.
Este script lê isso e executa.

O que NÃO dá pra derivar fica em `apps/<app>/app.json` — hoje só a receita
de cada segredo e o destino de um arquivo de config que cai dentro de um volume
de diretório.

    python3 install.py traccar             # simulação: só mostra o que faria
    python3 install.py traccar --apply
    python3 install.py traccar --apply --prefix /tmp/teste   # sandbox

Sem dependências: só a stdlib.
"""
from qhui import (translator, directives, directives_of, published_port,
                  ref_parts, FLOATING, CATEGORIAS, TAXONOMIA, ICONES, arvore, categoria, com_filhas, grupo_de, pai_de, TAGS,
                  RECOMMENDED_PODMAN, MIN_PODMAN, BASELINE_PODMAN, QUADLET_KEY_SINCE, parse_version, key_floor,
                  red, yellow, green, dim, bold)

ROOT = Path(__file__).resolve().parent
APPS = ROOT / "apps"


def drafts_root(home):
    """Where the store customizes a new instance before it exists: the user's cache, never the repository (apps/ is the project's own)."""
    return Path(home) / ".cache/quadlet-homelab/drafts"


DRAFTS_HOME = None     # the home the run is pointed at (--prefix), so drafts are looked for in the right cache


def app_dir(name, home=None):
    """The folder of an app: apps/<name>, else the draft of that name (a new instance being customized by the store)."""
    d = APPS / name
    if not d.is_dir():
        r = drafts_root(home or DRAFTS_HOME or Path.home()) / name
        if r.is_dir():
            return r
    return d




# --------------------------------------------------------------------------
# secret recipes
# --------------------------------------------------------------------------

def make_secret(recipe):
    """('value', None) for what can be generated, (None, 'instruction') for manual."""
    kind, _, rest = recipe.partition(" ")
    rest = rest.strip()
    if kind == "manual":
        return None, rest
    if kind == "shell":
        # Not under --prefix. `secret_ok` already guards the identical mechanism
        # 1600 lines down; this one did not, and apps/tsdproxy/app.json shows
        # what a recipe can hold — `podman run ... tailscale up --authkey=...`.
        # One line moved from [validate] to [secrets] and a rehearsal would pull
        # an image and register a tailnet node on the real host.
        if SANDBOX:
            return "sandbox-placeholder", None
        out = subprocess.run(rest, shell=True, capture_output=True, text=True, check=True)
        return out.stdout.strip("\n"), None
    n = int(rest)
    if kind == "rand-hex":
        return secrets.token_hex(n), None
    if kind == "rand-base64":
        return secrets.token_urlsafe(n), None       # urlsafe avoids / and + in the value
    if kind == "rand-urlsafe":
        return secrets.token_urlsafe(n), None
    if kind == "rand-alnum":
        alpha = string.ascii_letters + string.digits
        return "".join(secrets.choice(alpha) for _ in range(n)), None
    raise ValueError(f"unknown recipe: {recipe}")


# --------------------------------------------------------------------------
# language
# --------------------------------------------------------------------------

# Translation runs over the composed line, not over each f-string. The keys are
# whole phrases, long enough that they cannot collide with a path or a service
# name, and adding a message costs one entry here either way.
PT = {
    "shows the plan": "mostra o plano",
    "(dry-run)": "(simulação)",
    "nothing was done. repeat with --apply": "nada foi feito. repita com --apply",
    "done. Check with:": "pronto. Confira com:",
    "already installed —": "já instalado —",
    'tsdproxy does NOT deregister the tailnet node — remove it in the Tailscale admin': 'o tsdproxy NÃO desregistra o nó da tailnet — isso é no admin do Tailscale',
    'steps': 'passos',
    'This OVERWRITES the current data, with no way back.': 'Isso SOBRESCREVE os dados atuais, sem volta.',
    'This DELETES the data listed above, with no way back.': 'Isso APAGA os dados listados acima, sem volta.',
    'cancelled.': 'cancelado.',
    '  number or value [': '  número ou valor [',
    '  (default)': '  (padrão)',
    'could not find the file': 'não encontrei o arquivo',
    'installed and stopped:': 'instalados e parados:',
    "unit(s) in": "unit(s) em",
    "  --update     re-copies the units and restarts, keeping data, env and secrets":
        "  --update     recopia as units e reinicia, mantendo dados, env e secrets",
    "  --reinstall  installs again, OVERWRITING env, config and secrets":
        "  --reinstall  instala de novo, SOBRESCREVENDO env, config e secrets",
    "nothing to do for": "nada a fazer para",
    "The items marked (!) above were not done — see":
        "Os itens marcados com (!) acima não foram feitos — ver",
    "restored.": "restaurado.",
    "backup ready.": "backup pronto.",
    "removed.": "removido.",
    "cancelled.": "cancelado.",
    "type `": "digite `",
    "` to confirm: ": "` para confirmar: ",
    "FAILED at:": "FALHOU em:",
    "(follows the log while it starts)": "(acompanha o log enquanto sobe)",
    "(substituting ${TAILNET})": "(substituindo ${TAILNET})",
    "already exists — kept (use --reinstall to overwrite)":
        "já existe — mantido (use --reinstall para sobrescrever)",
    "already exists — kept (recreating changes the value and invalidates sessions/keys)":
        "já existe — mantido (recriar muda o valor e invalida sessões/chaves)",
    "has no obvious destination — declare it in app.json (config)":
        "não tem destino óbvio — declare em app.json (config)",
    "has no recipe in app.json (secrets)": "não tem receita em app.json (secrets)",
    "(putting back what the failure stopped)": "(subindo de volta o que a falha parou)",
    "this one failed too:": "este também falhou:",
    "did not finish — what ran before the failure:":
        "não terminou — o que rodou antes da falha:",
    "the copy on the host differs — this rewrites it, dropping ":
        "a cópia no host difere — isto reescreve ela, descartando ",
    " line(s) of its own": " linha(s) próprias",
    " more line(s)": " linha(s) a mais",
    "has a systemd variable — create it by hand once the variable is set":
        "tem variável do systemd — crie na mão depois que a variável existir",
    "does not look installed — use the normal install":
        "não parece instalado — use a instalação normal",
    "kept at the default — no terminal to ask on. Edit":
        "mantido no padrão — sem terminal para perguntar. Edite",
    "before the first start.": "antes do primeiro start.",
    "still has a placeholder — edit it before using":
        "ainda tem um placeholder — edite antes de usar",
    "not one of the listed values — using": "não está entre os valores listados — usando",
    "as given": "como veio",
    "empty — skipped, create it by hand later (see the README)":
        "vazio — pulado, crie na mão depois (ver o README)",
    "value, or Enter to generate one (not echoed): ":
        "valor, ou Enter para gerar um (não ecoado): ",
    "value (not echoed): ": "valor (não ecoado): ",
    "(sandbox, not executed:": "(sandbox, não executado:",
    "the services": "os serviços",
    "user:     ": "usuário:  ",
    "password: ": "senha:    ",
    "ask for the value of": "perguntar o valor de",
    ", or generate one": ", ou gerar um",
    "steps": "passos",
    "ok —": "ok —",
    'execute (without it, only show)': 'executa (sem isso, só mostra)',
    'use another home (to test without touching the real one)': 'usa outra home (pra testar sem tocar na real)',
    'list the services': 'lista os serviços',
    "test the script's parser": 'testa o parser do script',
    'shorthand for --access local': 'atalho para --access local',
    're-copies the units and restarts; touches no data, env or secret': 'recopia as units e reinicia; não toca em dados, env nem secret',
    'installs again, OVERWRITING env, config and secrets': 'instala de novo, SOBRESCREVENDO env, config e secrets',
    'stops and removes the units, keeping the data': 'para e remove as units, mantendo os dados',
    'cold backup of the data (stop, pack, bring back)': 'backup a frio dos dados (para, empacota, religa)',
    'with --update: cold backup of the data first (to DIR, default ~/.local/share/qh-backups; skipped above 1 GB)': 'com --update: backup a frio dos dados antes (em DIR, padrão ~/.local/share/qh-backups; pulado acima de 1 GB)',
    'restores a .tar.gz from --backup OVER the current data': 'restaura um .tar.gz do --backup POR CIMA dos dados atuais',
    'with --remove: also delete volumes, secrets and env': 'com --remove: apaga também volumes, secrets e env',
    'with --backup: where to write the .tar.gz (default: here)': 'com --backup: onde gravar o .tar.gz (padrão: aqui)',
    'act on ALL the services in apps/': 'age sobre TODOS os serviços de apps/',
    'one or more services, or a single unit of one ': 'um ou mais serviços, ou uma unit só de um ',
    'type each secret instead of generating it ': 'digita cada secret em vez de gerá-lo ',
    '(Enter takes the generated one)': '(Enter aceita o gerado)',
    'point the dashboard link at the LAN instead of the tailnet ': 'aponta o link do dashboard pra LAN em vez do nome da tailnet ',
    'name (implied by --access local)': '(implícito no --access local)',
    'local: no tsdproxy, link to the LAN | tailnet: link via the ': 'local: sem tsdproxy, link pra LAN | tailnet: link pelo nome da ',
    'tailnet name (default) | both: on the tailnet, with a LAN link': 'tailnet (padrão) | both: na tailnet, com link da LAN',
    "(run it with no arguments to see the list)": "(rode sem argumentos para ver a lista)",
    'To be on a tailnet, in this order:': 'Para estar numa tailnet, nesta ordem:',
    '  1. Tailscale, as a host package — not a Quadlet. It has to integrate': '  1. Tailscale, como pacote do sistema — não Quadlet. Ele precisa se',
    "     with the host's systemd-resolved for MagicDNS, and a container": '     integrar ao systemd-resolved do host pro MagicDNS, e container',
    '     does not share the D-Bus and mount namespaces.': '     não compartilha os namespaces de D-Bus e mount.',
    '     install the tailscale package for your distribution': '     instale o pacote tailscale da sua distribuição',
    '  2. The name of your tailnet, which the units use in their links:': '  2. O nome da sua tailnet, que as units usam nos links:',
    '  3. tsdproxy, which publishes every other service on the tailnet:': '  3. tsdproxy, que publica todos os outros serviços na tailnet:',
    '  Without a tailnet, install any service with --local.': '  Sem tailnet, instale qualquer serviço com --local.',
    "to join a tailnet:": "para entrar numa tailnet:",
    "(https://tailscale.com/download), then:": "(https://tailscale.com/download) e depois:",
    'Tailscale is not installed': 'Tailscale não está instalado',
    'tailscaled is not running': 'tailscaled não está rodando',
    'Tailscale is installed but not logged in': 'Tailscale instalado, mas sem login',
    'Tailscale is up': 'Tailscale no ar',
    'TAILNET is set': 'TAILNET definida',
    "no TAILNET: the service works locally just the same, but the dashboard link will be broken — use --local to point it at the LAN address":
        "sem TAILNET: o serviço funciona do mesmo jeito na rede local, mas o link do dashboard ficará quebrado — use --local para apontá-lo ao endereço da LAN",
    "TAILNET is set but tailscale is not installed — `python3 install.py tailscale` explains how":
        "TAILNET está definida, mas o tailscale não está instalado — `python3 install.py tailscale` explica como",
    "tailscaled is not active — `sudo systemctl enable --now tailscaled`":
        "o tailscaled não está ativo — `sudo systemctl enable --now tailscaled`",
    "host port ": "porta do host ",
    " is below this kernel's unprivileged floor (": " está abaixo do piso de portas sem privilégio deste kernel (",
    ") — rootless cannot bind it. Lower the floor once: ": ") — o rootless não consegue abrir. Baixe o piso uma vez: ",
    'TAILNET is not set': 'TAILNET não definida',
    'tsdproxy is not installed': 'tsdproxy não instalado',
    'tsdproxy is installed but not running': 'tsdproxy instalado, mas parado',
    'tsdproxy is running': 'tsdproxy rodando',
    '  pending: step': '  pendente: passo',
    '  nothing pending — you are on the tailnet.': '  nada pendente — você está na tailnet.',
    'save the rule every install and update follows ': 'salva a regra que toda instalação e atualização segue ',
    '(local, tailnet or both), and exit': '(local, tailnet ou both), e sai',
    'rule saved:': 'regra salva:',
    'customized': 'personalizada',
    'no trial armed.': 'nenhum experimento armado.',
    'Nothing to do.': 'Nada a fazer.',
    'not due yet:': 'ainda não venceu:',
    'already removed; clearing the trial.': 'já removido; limpando o experimento.',
    'kept: the trial is cancelled.': 'mantido: o experimento foi cancelado.',
    'would keep it: the timer and the record go, the service stays':
        'manteria: o timer e o registro saem, o serviço fica',
    'confirmed when the trial was armed; nobody is here to type it.':
        'confirmado quando o experimento foi armado; ninguém está aqui para digitar.',
    '--trial refused: it is already installed, and a trial is for a new install':
        '--trial recusado: já está instalado, e um experimento é para uma instalação nova',
    '--trial-purge refused: there is data from before, and the trial would delete it:':
        '--trial-purge recusado: há dados de antes, e o experimento os apagaria:',
    '--trial-purge only makes sense with --trial': '--trial-purge só faz sentido com --trial',
    '--trial is for a NEW install of the services named, and nothing else with it':
        '--trial é para uma instalação NOVA dos serviços nomeados, e nada mais junto',
    '--trial takes a whole service, not one unit of a stack': '--trial recebe um serviço inteiro, não uma unit de uma stack',
    '--trial-keep and --trial-expire name the services': '--trial-keep e --trial-expire nomeiam os serviços',
    '--trial-keep and --trial-expire are opposites': '--trial-keep e --trial-expire são opostos',
    'install to try it: remove it by itself after `6h`, `2d`... or at the next `reboot`':
        'instala para experimentar: remove sozinho depois de `6h`, `2d`... ou no próximo `reboot`',
    'with --trial: delete the data too, at the end (refused if there is data already)':
        'com --trial: apaga os dados também, no fim (recusado se já há dados)',
    'cancel the trial of the services named: they stay': 'cancela o experimento dos serviços nomeados: eles ficam',
    'end the trial now — what its timer runs (refused before its time)':
        'encerra o experimento agora — o que o timer dele roda (recusado antes da hora)',
    "this machine on the tailnet (state, key, DNS, netcheck) and each app's certificate; --json for a front end":
        'este computador na tailnet (estado, chave, DNS, netcheck) e o certificado de cada app; --json para uma interface',
    'with --tailnet-health: print JSON': 'com --tailnet-health: imprime JSON',
    'the trials armed, and when each ends': 'os experimentos armados, e quando cada um termina',
    'at the next reboot': 'no próximo reinício',
    'and DELETES its data': 'e APAGA os dados', 'keeping its data': 'mantendo os dados',
    'the backup leaves out': 'o backup deixa de fora',
    'they rebuild themselves; the restore recreates the empty folders': 'eles se refazem; a restauração recria as pastas vazias',
    '[backup] exclude matches nothing here:': '[backup] exclude não casa com nada aqui:',
    "the host has no NVIDIA GPU set up for containers (no CDI spec: install the NVIDIA Container Toolkit and run `nvidia-ctk cdi generate --output=/etc/cdi/nvidia.yaml`); the unit will not start until then":
        "o host não tem GPU NVIDIA configurada para containers (sem spec CDI: instale o NVIDIA Container Toolkit e rode `nvidia-ctk cdi generate --output=/etc/cdi/nvidia.yaml`); a unit não sobe até lá",
    'could not find the version to pin: ': 'não achei a versão para fixar: ',
    'with --update: also move each image to its latest release (a major jump needs --major)': 'com --update: leva também cada imagem à última release (um salto de major exige --major)',
    'with --update --latest: allow the jump to a new major version': 'com --update --latest: permite o salto para uma versão major nova',
    "the app's notes in the panel": 'as notas do app no painel',
    'this service needs Podman': 'este serviço precisa do Podman',
    'the host has': 'o host tem',
    'update Podman before installing': 'atualize o Podman antes',
    'waiting for it to be healthy': 'esperando ficar saudável',
    'nothing to migrate for': 'nada a migrar para',
    'no install of': 'nenhuma instalação de',
    'found: nothing to do': 'encontrada: nada a fazer',
    'moving the install of': 'movendo a instalação de',
    'nothing was changed: add --apply to do it': 'nada foi alterado: acrescente --apply para fazer',
    'done: the apps are independent now; open the store and look at them': 'pronto: os apps são independentes agora; abra a loja e veja',
    'move an install made under an app the repository split (media-stack) to the apps that replaced it': 'move uma instalação feita sob um app que o repositório dividiu (media-stack) para os apps que o substituíram',
    'is installed from the old app it came from: run': 'está instalado pelo app antigo de onde saiu: rode',
    'is installed from before its variants: run': 'foi instalado antes das variantes: rode',
    'first, so it becomes': 'antes, para que ele vire',
    'first, which moves its data and settings here': 'antes, que traz os dados e as configurações para cá',
    'this service is marked deprecated:': 'este serviço está marcado como descontinuado:',
    'skipped, marked deprecated:': 'ignorado, marcado como descontinuado:',
    'keeps its customization (50-store.conf)': 'mantém a personalização dela (50-store.conf)',
    'its customization was written against an older version of the unit — review it in the store (Customize)':
        'a personalização foi feita sobre uma versão mais antiga da unit — revise na loja (Personalizar)',
    '(your customization)': '(a sua personalização)',
    'with services named, an exception for them (`default` drops it)':
        'com serviços nomeados, uma exceção para eles (`default` remove)',
    'follows the rule again': 'volta a seguir a regra',
    'exception saved:': 'exceção salva:',
    '  apply it with:': '  aplique com:',
    '`default` drops a service\'s exception: name the service':
        '`default` remove a exceção de um serviço: nomeie o serviço',
    'every install and update follows it, unless --access says otherwise': 'toda instalação e atualização segue ela, a menos que o --access diga outra coisa',
    '  rule:': '  regra:',
    '  (default, never set)': '  (padrão, nunca definida)',
    '  change it with:  qh --set-access <local|tailnet|both>': '  mudar com:  qh --set-access <local|tailnet|both>',
    '  installed but not following it:': '  instalados que não a seguem:',
    '  bring them in line:  qh --all --update --apply': '  alinhar todos:  qh --all --update --apply',
    'save the time zone every app runs in (America/Sao_Paulo, UTC...; `default` drops it), and exit':
        'salva o fuso horário de todos os apps (America/Sao_Paulo, UTC...; `default` remove), e sai',
    'the time zone chosen for the apps, and which apps follow it': 'o fuso horário escolhido para os apps, e quais apps o seguem',
    'restart the running apps now so they take the global time zone (with --apply)':
        'reinicia já os apps rodando para usarem o fuso global (com --apply)',
    'nothing running to restart; new starts use': 'nada rodando para reiniciar; as próximas partidas usam',
    'no zone chosen yet: qh --set-tz ZONE': 'nenhum fuso escolhido ainda: qh --set-tz FUSO',
    'time zone': 'fuso horário', 'was': 'era', 'app(s) failed': 'app(s) falharam',
    'time zone dropped: each app keeps what its .env says': 'fuso removido: cada app mantém o que o seu .env diz',
    'not a time zone this host knows (America/Sao_Paulo, Europe/Lisbon, UTC...)':
        'não é um fuso que este host conheça (America/Sao_Paulo, Europe/Lisbon, UTC...)',
    'time zone saved:': 'fuso salvo:',
    'every container takes it at its next start; restart the running apps now with: qh --apply-tz --apply':
        'todo container o usa na próxima partida; reinicie já os apps rodando com: qh --apply-tz --apply',
    'time zone chosen:': 'fuso escolhido:', '(none: each app keeps what its .env says)': '(nenhum: cada app mantém o que o seu .env diz)',
    'global variables': 'variáveis globais', 'time zone of this host:': 'fuso deste host:', 'apps whose .env holds another zone (a zone of their own, kept as it is):':
        'apps cujo .env tem outro fuso (um fuso próprio, mantido como está):',
    'every app with a TZ follows the global zone': 'todo app com TZ segue o fuso global',
    'what is installed, running, and changed in the repository': 'o que está instalado, rodando, e mudou no repositório',
    'the services as JSON, for a front end (the app store)': 'os serviços em JSON, para uma interface (a loja de apps)',
    'nothing installed yet.': 'nada instalado ainda.',
    '  installed:': '  instalados:',
    'needing attention:': 'precisando de atenção:',
    'already up to date — nothing to change': 'já está em dia — nada a mudar',
    'nothing to do for': 'nada a fazer para',
    '--ask-secrets needs a terminal and --apply': '--ask-secrets precisa de um terminal e de --apply',
    '--purge only makes sense with --remove': '--purge só faz sentido com --remove',
    'not found in apps/: ': 'não encontrado em apps/: ',
    '  (run it with no arguments to see the list)': '  (rode sem argumento nenhum para ver a lista)',
    "naming a single unit works for install, --update and --remove. Backup and restore act on the whole service's data — use the folder name.": 'nomear uma unit só vale para instalar, --update e --remove. Backup e restauração agem sobre os dados do serviço inteiro — use o nome da pasta.',
    'this unit shares directories with the rest of the service — acting on it alone would take their data too. Use the folder name.': 'esta unit compartilha diretórios com o resto do serviço — agir sobre ela sozinha levaria os dados dos outros junto. Use o nome da pasta.',
    '--restore acts on a single service: the .tar.gz belongs to one': '--restore age sobre um serviço só: o .tar.gz é de um',
    '--all does not work with --restore': '--all não funciona com --restore',
    'changed in the repository:': 'mudaram no repositório:',
    'duplicated': 'duplicada',
    'done:': 'feito:',
    'directories': 'diretórios',
    '(old copy, same unit)': '(cópia antiga, mesma unit)',
    'units and files copied': 'units e arquivos copiados',
    'secrets created': 'secrets criados',
    'images pulled': 'imagens baixadas',
    'volumes chowned': 'volumes com dono ajustado',
    'services restarted': 'serviços reiniciados',
    'services stopped': 'serviços parados',
    'archives written': 'arquivos gravados',
    'data deleted': 'dados apagados',
    'secrets removed': 'secrets removidos',
    'directory': 'diretório',
    'unit or file copied': 'unit ou arquivo copiado',
    'secret created': 'secret criado',
    'image pulled': 'imagem baixada',
    'volume chowned': 'volume com dono ajustado',
    'service restarted': 'serviço reiniciado',
    'service stopped': 'serviço parado',
    'archive written': 'arquivo gravado',
    'secret removed': 'secret removido',
    'done.': 'pronto.',
    'Check with:': 'Confira com:',
    'verifying:': 'verificando:',
    'missing prerequisite': 'falta um pré-requisito',
    'is not set, and Volume= needs it:': 'não está definida, e o Volume= precisa dela:',
    '  or run it with --apply in a terminal, and it asks': '  ou rode com --apply num terminal, e ele pergunta',
    '  path': '  caminho',
    '  no spaces: Volume= would cut the path there': '  sem espaços: o Volume= cortaria o caminho ali',
    '  set it, then run the install again:': '  defina, e rode a instalação de novo:',
    '  checking the value — this pulls an image and reaches the network...':
        '  conferindo o valor — isto baixa uma imagem e acessa a rede...',
    'the service refused this value:': 'o serviço recusou este valor:',
    'not checked: unknown [validate] form':
        'não conferido: forma desconhecida em [validate]',
    'not checked: --prefix does not reach the network':
        'não conferido: --prefix não acessa a rede',
    'not checked: the check could not start': 'não conferido: a checagem não iniciou',
    'not checked: the check timed out': 'não conferido: a checagem estourou o tempo',
    'not checked: the check itself failed': 'não conferido: a própria checagem falhou',
    '  type it again, or press Enter to skip and create it by hand':
        '  digite de novo, ou Enter para pular e criar na mão',
    'belongs to': 'pertence ao',
    'which is not installed': 'que não está instalado',
    '  install it first:': '  instale ele primeiro:',
    'still starting, waiting for:': 'ainda subindo, esperando por:',
    'check(s) failed — the service is NOT working':
        'verificação(ões) falharam — o serviço NÃO está funcionando',
    'checks that the service exists and answers, and exits != 0 if not '
    '(runs on its own after every --apply)':
        'confere que o serviço existe e responde, e sai != 0 se não '
        '(roda sozinho ao fim de todo --apply)',
    "unit(s) in": "unit(s) em",
    "failed:": "falharam:",
    "not a secret typed by hand (a manual one) of this service": "não é um secret digitado à mão (manual) deste serviço",
    "old backup removed:": "backup antigo removido:",
    "would replace the secret": "trocaria o secret",
    "restarts:": "reinicia:",
    "empty value: nothing was changed": "valor vazio: nada foi alterado",
    "the service refused this value; the old one stays:": "o serviço recusou este valor; o antigo continua:",
    "secret replaced": "secret trocado",
    "restarted:": "reiniciado:",
    "replaces a secret typed by hand (read from stdin), checks it and restarts what uses it":
        "troca um secret digitado à mão (lido do stdin), confere e reinicia o que o usa",
}

loc = translator(PT)


def step_receipt(seconds):
    """How long a step took, as the line `qh` prints under it: "(0.4s)", "(<0.1s)", "(12s)", "(2min 5s)".

    No words, so it reads the same in every language; the panel parses this exact shape (RECEIPT_RE in app.js)."""
    if seconds < 0.1:
        return "(<0.1s)"
    if seconds < 10:
        return f"({seconds:.1f}s)"
    n = round(seconds)
    return f"({n // 60}min {n % 60}s)" if n >= 60 else f"({n}s)"


def say(*a, **kw):
    """print(), translated."""
    print(*(loc(x) if isinstance(x, str) else x for x in a), **kw)


# --------------------------------------------------------------------------
# reading the service
# --------------------------------------------------------------------------

# Software this repository deliberately does NOT install via Quadlet
# (root README, rule 21): it needs to *be* the host on the network, not a
# neighbour of it.
NOT_QUADLET = {"tailscale": None}   # printed by show_tailscale()


def tailscale_steps():
    """The three steps to be on a tailnet, each with what the host actually shows.

    Printing the same instructions to someone who is already on the tailnet is
    noise; the useful answer is which step is missing. Everything here reads
    without privilege, so a check never asks for a password.
    """
    import shutil

    def ok(cmd):
        return subprocess.run(cmd, capture_output=True, text=True).returncode == 0

    steps = []

    # 1. the daemon, and whether it is logged in
    if not shutil.which("tailscale"):
        steps.append((False, loc("Tailscale is not installed"),
                      ["install the tailscale package for your distribution",
                       "(https://tailscale.com/download)"]))
    elif not ok(["systemctl", "is-active", "--quiet", "tailscaled"]):
        steps.append((False, loc("tailscaled is not running"),
                      ["sudo systemctl enable --now tailscaled"]))
    else:
        r = subprocess.run(["tailscale", "ip", "-4"], capture_output=True, text=True)
        ip = r.stdout.strip().splitlines()[0] if r.returncode == 0 and r.stdout.strip() else ""
        if ip:
            steps.append((True, loc("Tailscale is up") + f" ({ip})", []))
        else:
            steps.append((False, loc("Tailscale is installed but not logged in"),
                          ["sudo tailscale up"]))

    # 2. TAILNET, which every unit's link is built from
    tn = find_tailnet()
    if tn:
        steps.append((True, loc("TAILNET is set") + f" ({tn})", []))
    else:
        steps.append((False, loc("TAILNET is not set"),
                      ["mkdir -p ~/.config/environment.d",
                       "echo 'TAILNET=<your-tailnet>' > ~/.config/environment.d/tailnet.conf",
                       "systemctl --user daemon-reload"]))

    # 3. tsdproxy, which publishes everything else
    s = Service("tsdproxy")
    if not s.installed():
        steps.append((False, loc("tsdproxy is not installed"), ["qh tsdproxy --apply"]))
    elif not ok(["systemctl", "--user", "is-active", "--quiet", "tsdproxy"]):
        steps.append((False, loc("tsdproxy is installed but not running"),
                      ["systemctl --user start tsdproxy"]))
    else:
        steps.append((True, loc("tsdproxy is running"), []))

    return steps


def show_tailscale():
    steps = tailscale_steps()
    say("")
    for i, (done, titulo, cmds) in enumerate(steps, 1):
        say(f"  {green('✓') if done else yellow('·')} {i}. {titulo}")
        for c in cmds:
            say(f"       {c}")
    pend = [i for i, (d, _, _) in enumerate(steps, 1) if not d]
    say("")
    if pend:
        say(loc("  pending: step") + " " + ", ".join(map(str, pend)))
    else:
        say(loc("  nothing pending — you are on the tailnet."))
    say(loc("  Without a tailnet, install any service with --local."))


def effective_access(s, cli=None, cli_href=False, unit=None):
    """(mode, href_local) for this service: stated, then saved, then installed.

    One definition instead of five. The chain was written out at every caller
    and three of them disagreed: --reinstall left `installed_access` out, so a
    service put on the LAN with --local was silently rewritten onto the tailnet
    and then had its LAN address printed — the address the same run had just
    commented out. --verify left it out too, and curled a tailnet name for a
    node that was never registered.
    """
    if cli:
        return cli, cli_href or cli == "local"
    excecao = app_accesses(s.home).get(s.name)
    if excecao:
        return excecao, cli_href or excecao == "local"
    salvo = saved_access(s.home)
    if salvo:
        return salvo, cli_href or salvo == "local"
    # The main unit, not whichever sorts first: a stack's first unit
    # alphabetically is a label-less sidecar, and those answer None to
    # everything.
    alvo = unit or s.main_unit()
    if alvo is not None:
        lido = installed_access(s.unit_dest / alvo.name, alvo)
        if lido:
            modo, href = lido
            if modo:
                return modo, (href if href is not None else modo == "local")
            if href is not None:
                return "tailnet", href
    return "tailnet", cli_href


def access_drift(regra, prefix=None):
    """Installed services whose unit does not match the rule in force.

    A rule that only applies to what you install next is half a rule: the
    services already on the host keep whatever they were installed with, and
    nothing says so. This is what turns that into one line.
    """
    fora = []
    excecoes = app_accesses(Path(prefix) if prefix else None)
    for d in sorted(x.name for x in APPS.iterdir() if x.is_dir()):
        s = Service(d, prefix)
        esperado = excecoes.get(d, regra)
        for u in s.installed():
            lido = installed_access(u)
            # A unit the mode does not change answers None, and None is not a
            # disagreement. Counting it as one is what reported 14 of the 74
            # services as out of compliance for good, offering an update that
            # rewrote bytes already identical.
            if lido and lido[0] and lido[0] != esperado:
                fora.append(u.stem)
                break
    return fora




_TAILSCALE = {}


def tem_tailscale():
    """Whether the tailscale binary is on PATH. Asked once per run.

    preflight runs per service, so `qh --all` resolved the same PATH 74 times
    and asked systemd 74 more — neither answer can change while the process is
    alive.
    """
    if "bin" not in _TAILSCALE:
        import shutil
        _TAILSCALE["bin"] = bool(shutil.which("tailscale"))
    return _TAILSCALE["bin"]


def tailscaled_ativo():
    """Whether the daemon is running. Asked once per run, for the same reason."""
    if "ativo" not in _TAILSCALE:
        _TAILSCALE["ativo"] = subprocess.run(
            ["systemctl", "is-active", "--quiet", "tailscaled"]).returncode == 0
    return _TAILSCALE["ativo"]


# The three preflight messages with no moving part. Constants so that selftest can
# hold each to having a Portuguese entry: they went untranslated for as long as they
# were literals in the middle of a function, and `say` falls back to English silently.
SEM_TAILNET = ("no TAILNET: the service works locally just the same, but the dashboard "
               "link will be broken — use --local to point it at the LAN address")
SEM_TAILSCALE = ("TAILNET is set but tailscale is not installed — "
                 "`python3 install.py tailscale` explains how")
TAILSCALED_PARADO = "tailscaled is not active — `sudo systemctl enable --now tailscaled`"


def preflight(s, tailnet, local=False):
    """Warns when the host lacks what the service assumes.

    The tailnet is OPTIONAL in this repository: every service publishes a port
    on the host and works on the local network alone. What does not work
    without it is the units' `homepage.href`, which points at a `.ts.net`
    domain — hence --local.

    That is why preflight distinguishes two cases: whoever has TAILNET set is
    using a tailnet, and a stopped tailscaled is a real problem; whoever has
    nothing set only needs to know that --local exists.
    """
    problems = []

    # A privileged host port fails at start, not at install, and the message
    # podman gives ("Couldn't listen on requested ports") does not say why.
    floor = 1024
    try:
        floor = int(Path("/proc/sys/net/ipv4/ip_unprivileged_port_start").read_text())
    except (OSError, ValueError):
        pass
    # published_port now returns (host, proto) and keeps the host side as a
    # string, because `${AGH_DNS_BIND}:53` is a real shape here. Only a numeric
    # one can be compared against the floor.
    portas = (published_port(v) for k, v in s.ds if k == "PublishPort")
    low = sorted({int(h) for h in (p[0] for p in portas if p)
                  if h.isdigit() and int(h) < floor})
    if low:
        ports = ", ".join(str(p) for p in low)
        problems.append(f"host port {ports} is below this kernel's unprivileged floor "
                        f"({floor}) — rootless cannot bind it. Lower the floor once: "
                        f"sudo sysctl -w net.ipv4.ip_unprivileged_port_start={low[0]}")

    uses_tailnet = any(c == "Label" and v.startswith("tsdproxy.enable") for c, v in s.ds) \
        or any("<your-tailnet>" in ex.read_text() for ex, _ in s.examples())
    if not uses_tailnet or local:
        return problems

    if tailnet:
        # Wants a tailnet: a missing daemon is an error.
        if not tem_tailscale():
            problems.append(SEM_TAILSCALE)
        elif not tailscaled_ativo():
            problems.append(TAILSCALED_PARADO)
    else:
        problems.append(SEM_TAILNET)
    return problems


def options_file(home):
    return Path(home) / ".config/quadlet-homelab/options.json"


def saved_options(home, app):
    """{option: value} chosen at the install of `app`, or {} (read-only afterwards: a switch would be a migration)."""
    try:
        return json.loads(options_file(home).read_text()).get(app, {})
    except (OSError, ValueError, AttributeError):
        return {}


def save_options(home, app, chosen):
    f = options_file(home)
    try:
        todos = json.loads(f.read_text())
    except (OSError, ValueError):
        todos = {}
    if chosen is None:
        todos.pop(app, None)
    else:
        todos[app] = chosen
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(todos, indent=2) + "\n")


def options_dropin(unit_path):
    """Where the chosen options' environment, secrets and ordering go for the main unit."""
    p = Path(unit_path)
    return p.parent / (p.name + ".d") / "20-options.conf"


CUSTOM_UNITS = ".config/quadlet-homelab/custom-units"


def shown(path):
    """A path for the plan: relative to the repository when it is in it, `~/...` when it is the person's own unit."""
    path = Path(path)
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path).replace(str(Path.home()), "~", 1)


def custom_unit_file(home, app, filename):
    """Where a unit the person rewrote whole is kept: beside the store's settings, not in the repository, and not in
    systemd/ (the next `qh --update` rewrites that). `Service` reads it in place of the repository's file."""
    return Path(home) / CUSTOM_UNITS / app / filename


class Service:
    def __init__(self, name, prefix=None, only=None, options=None):
        self.name = name
        self.only = only
        self.dir = app_dir(name, prefix)
        if not self.dir.is_dir():
            raise SystemExit(f"apps/{name} does not exist")
        self.home = Path(prefix) if prefix else Path.home()
        # What the app says about itself: apps/<app>/app.json (manifest.py). `ini` is the view of it that
        # answers the questions app.json used to (sections, items, get), so the readers did not change.
        self.manifest = manifest.load(self.dir)
        self.ini = manifest.view(self.dir)

        self.units = sorted(self.dir.glob("*.container")) + sorted(self.dir.glob("*.network")) + sorted(self.dir.glob("*.build"))
        # The install options (app.json "options"): what was chosen at the install, or what is passed now,
        # or the defaults. A unit only some value names is part of the service only when a chosen value says so.
        escolhidas = options if options is not None else saved_options(self.home, name)
        if options is None and not escolhidas and self.manifest.get("options"):
            escolhidas = self._opcoes_ja_instaladas()
        self.options = manifest.chosen_options(self.manifest, escolhidas)
        if self.manifest.get("options"):
            ligadas = set(manifest.active_units(self.manifest, [u.stem for u in self.units if u.suffix == ".container"],
                                                self.options))
            self.units = [u for u in self.units if u.suffix != ".container" or u.stem in ligadas]
        # What the folder holds, before any filtering: `unit_dest` reads this,
        # because installing one unit of a stack must still land in the stack's
        # subfolder alongside the others.
        self.folder_units = list(self.units)
        if only:
            chosen = self.dir / f"{only}.container"
            if not chosen.is_file():
                raise SystemExit(f"apps/{name}/{only}.container does not exist")
            # The `.network` files stay: `Network=` names the file, and Quadlet
            # cannot generate the unit without it. They are cheap and inert. A `.build` stays for the same reason (`Image=x.build`).
            self.units = [chosen] + sorted(self.dir.glob("*.network")) + sorted(self.dir.glob("*.build"))
        # A unit rewritten whole by the person (the store's "your own .container") stands in for the repository's:
        # same file name, other place. Everything below and everything that reads `s.units` sees it, and the
        # repository's file is still what `source` falls back on.
        def propria(u):
            c = custom_unit_file(self.home, name, u.name)
            return c if u.suffix == ".container" and c.is_file() else u
        self.units = [propria(u) for u in self.units]
        self.folder_units = [propria(u) for u in self.folder_units]
        # Everything below — volumes, env files, secrets, examples — derives
        # from these directives, so the filter above narrows all of them at once.
        self.ds = []
        for u in self.units:
            if u.suffix != ".container":
                continue
            dirs = list(directives_of(u))
            if self.manifest.get("options"):
                # what the chosen options add to a unit (its drop-in) changes what it mounts and which user it runs as
                dirs = apply_container_conf(dirs, self.option_conf(u))
            self.ds += dirs

    def source(self, filename):
        """The file a unit is installed from: the person's own `.container` when there is one, else the repository's."""
        c = custom_unit_file(self.home, self.name, filename)
        return c if filename.endswith(".container") and c.is_file() else self.dir / filename

    def has_custom_unit(self, filename):
        return custom_unit_file(self.home, self.name, filename).is_file()

    # -- destinations -----------------------------------------------------

    def _expand(self, path):
        """%h becomes the effective home; ~ likewise. Leaves ${VAR} intact on purpose."""
        return path.replace("%h", str(self.home)).replace("~", str(self.home), 1)

    @property
    def unit_dest(self):
        base = self.home / ".config/containers/systemd"
        # 1 quadlet file goes loose; 2+ get their own subfolder (root README).
        # Counted on the folder, not on the filtered set: one unit picked out of
        # a stack still belongs in the stack's subfolder.
        return base if len(self.folder_units) == 1 else base / self.name

    def volumes(self):
        """[(host_path, is_file)] for the Volume= entries that live in the home."""
        out = []
        for k, v in self.ds:
            if k != "Volume":
                continue
            host = v.split(":")[0]
            # The variable test comes first: `${MEDIA_DATA_DIR}` starts with `$`,
            # not `%h`, so the filter below dropped it as if it were
            # /etc/localtime — and with it the warning written for exactly this
            # case, which no run has ever printed. Eleven real bind mounts
            # (media-stack ×9, komga, frigate) got no mkdir and no word.
            if "${" in host:
                out.append((self._expand(host), None))
                continue
            if not (host.startswith("%h") or host.startswith(str(self.home))):
                continue        # bind of a system path (e.g. /etc/localtime)
            path = self._expand(host)
            if "${" in path:
                out.append((path, None))     # systemd variable, not resolved here
                continue
            # A file if something in the folder says so: either a matching
            # .example, or a [config] entry naming it as a destination. Without
            # the second test, a config the repository ships under its real name
            # gets `mkdir -p`'d into a DIRECTORY with the file's name, and the
            # container then bind-mounts that directory over the file the app
            # wanted to read — owntracks' frontend-config.js.
            base = Path(path).name
            is_file = ((self.dir / f"{base}.example").exists()
                       or path in self.config_dests()
                       or path in {str(d) for _, d in self.managed_files()}
                       # Already a file on disk, or declared as one by whichever
                       # app owns it: a unit may mount a file out of another
                       # service's volume, and that service's app.json is the
                       # only place saying so.
                       or Path(path).is_file()
                       or path in config_dests_de_todos())
            out.append((path, is_file))
        return out

    def config_dests(self):
        """Expanded destinations declared in app.json's "config"."""
        if not self.ini.has_section("config"):
            return set()
        return {self._expand(v) for _, v in self.ini.items("config")}

    def managed_files(self):
        """[(file of the folder, destination on the host)] from app.json's "managed": the app's own files (a Containerfile, a script), which
        are copied again at every install and update, unlike "config", which becomes the person's after the first copy."""
        if not self.ini.has_section("managed"):
            return []
        return [(self.dir / rel, self._expand(dest)) for rel, dest in self.ini.items("managed") if (self.dir / rel).is_file()]

    def env_files(self):
        # dict.fromkeys: no duplicates (a stack repeats the same EnvironmentFile
        # across several containers) while keeping declaration order.
        return list(dict.fromkeys(self._expand(v) for k, v in self.ds
                                  if k == "EnvironmentFile"))

    def secrets(self):
        names, seen = [], set()
        for k, v in self.ds:
            if k == "Secret":
                n = v.split(",")[0]
                if n not in seen:
                    seen.add(n)
                    names.append(n)
        # a recipe may read another secret's value (influxdb's token file is made from its token): the manifest's
        # order is the order of creation, not the order of the Secret= lines
        ordem = list((self.manifest.get("secrets") or {}).keys())
        names.sort(key=lambda n: ordem.index(n) if n in ordem else len(ordem))
        return names

    def login(self):
        """(username, secret name) for the credential you actually type, or None.

        Only the service knows which of its secrets is the login password and
        what the username next to it is — a JWT key and an API token are also
        secrets, and neither is something you type into a form. `app.json`
        says so explicitly rather than the script guessing.

        Two shapes, because services store it two ways. Either the username is
        fixed in the app and only the password is a secret:

            [login]
            user = admin
            password = filebrowser-admin-password

        or there is no username at all, and `user` is simply left out:

            [login]
            password = koffan-password

        or one secret holds both as `user:password`, because that is the form
        the app itself reads (vaultzap's basic auth). Then the username comes
        back as None and the caller splits at the first `:`, where the app
        splits too.

            [login]
            credentials = vaultzap-basic-auth
        """
        secao = "login"
        # The unit the install is about: the one picked, or the one an install option left as the app
        alvo = self.only or (self.main_unit().stem if self.manifest.get("options") and self.main_unit() is not None else None)
        if alvo:
            # A stack can have one login per unit — windows and chromeos
            # have different users and different passwords.
            porunit = f"login.{Path(alvo).stem}"
            if self.ini.has_section(porunit):
                secao = porunit
        if not self.ini.has_section(secao):
            return None
        both = self.ini.get(secao, "credentials", fallback=None)
        if both:
            return (None, both)
        user = self.ini.get(secao, "user", fallback=None)
        secret = self.ini.get(secao, "password", fallback=None)
        # A third shape: a password and no username at all — koffan's app has
        # none, and fmd-server's is a registration token the phone asks for.
        # Requiring `user` made both return None, and the install that exists
        # to show you the password showed nothing, without a word.
        return (user or "", secret) if secret else None

    def installed(self):
        """The unit files of this service already on the host, in either layout.

        Both are checked because the destination depends on how many Quadlet
        files the service has: one lands flat in `systemd/`, a stack goes in
        `systemd/<app>/`. `unit_dest` alone will not do — in the flat case it
        is the shared directory, which exists the moment anything at all is
        installed. Basenames are unique across the repository (rule 1), so a
        hit is always this service's own file.
        """
        found = []
        for u in self.units:
            for p in (self.unit_dest / u.name, self.unit_dest.parent / u.name):
                if p.exists():
                    found.append(p)
                    break
        # A network on its own is not the app: `--access local` puts tsdproxy's there without tsdproxy.
        if found and all(p.suffix == ".network" for p in found) and any(u.suffix == ".container" for u in self.units):
            return []
        return found

    def strays(self):
        """Copies of this service's units sitting outside `unit_dest`.

        The destination is not fixed: one Quadlet file lands flat in
        `systemd/`, two or more get a subfolder. A service that gains a
        `.network` therefore moves, and the copy at the old address stays.
        Quadlet reads the whole tree, so both keep defining the same unit
        name and the stale one can be the one that wins — with nothing in
        `systemctl status` naming the file it came from. tsdproxy ran for a
        week on labels the repository had already replaced.
        """
        base = self.home / ".config/containers/systemd"
        nomes = {u.name for u in self.folder_units}
        if not base.is_dir():
            return []
        # Not cached, deliberately. This answers about the filesystem now, and
        # the selftest writes a stray between two asks to say so. Caching it
        # was worth 0.27s of a 1.09s run — not worth a question that can answer
        # from before the file it is being asked about appeared.
        return sorted(p for p in base.rglob("*")
                      if p.name in nomes and p.is_file() and p.parent != self.unit_dest)

    def _opcoes_ja_instaladas(self):
        """The option values that describe what is already on the host, for an app installed before it had options (toolbx had its four
        shells, and then a choice of system): the value whose units are exactly the optional ones installed. {} when nothing is installed."""
        base = self.home / ".config/containers/systemd"
        aqui = {u.stem for u in self.dir.glob("*.container") if next(iter(base.rglob(u.name)), None) is not None} if base.is_dir() else set()
        opcionais = manifest.option_units(self.manifest)
        instaladas = aqui & opcionais
        achado = {}
        # an option that runs the app as another build (linuxserver.io's): the repository the installed unit runs says which
        principal = self.main_unit() if hasattr(self, "folder_units") else None
        if base.is_dir():
            for chave, o in self.manifest["options"].items():
                if not any("image" in v for v in o["values"].values()):
                    continue
                alvo = next(iter(base.rglob(f"{self.dir.name}.container")), None) if principal is None else next(iter(base.rglob(principal.name)), None)
                if alvo is None:
                    continue
                rodando = imagepin.image_repo(imagepin.effective_image(alvo))
                achado.update({chave: nome for nome, v in o["values"].items() if "image" in v and v["image"]["repo"] == rodando})
        if not instaladas:
            return achado
        for chave, o in self.manifest["options"].items():
            for nome, v in o["values"].items():
                if chave not in achado and set(v.get("units", [])) == instaladas:
                    achado[chave] = nome
                    break
        return achado

    def option_conf(self, unit):
        """What the chosen install options add to this unit of the app, main or not (the lines of their `.container.conf` files)."""
        principal = self.main_unit()
        outra = None if principal is not None and unit.stem == principal.stem else unit.stem
        return manifest.option_unit_conf(self.manifest, self.options, self.dir, outra)

    def main_unit(self):
        """The .container that represents the app — the one you `start`.

        Rule 1 of the root README: the unit name is the file's BASENAME, not
        the folder's. `apps/actual-budget/actual.container` becomes
        `actual.service`. A stack with no clear main unit (vm) returns
        None: which one comes up is the user's choice, and `Requires=` pulls
        the chain from there — unless the user already made that choice by
        naming a single unit, which is what `only` is.
        """
        if self.only:
            return self.dir / f"{self.only}.container"
        # What this install has: the units an option left on, when the app has options (the folder holds all of them)
        ativas = sorted(u for u in self.units if u.suffix == ".container") if hasattr(self, "folder_units") and self.manifest.get("options") else None
        conts = ativas if ativas is not None else sorted(self.dir.glob("*.container"))
        exact = self.dir / f"{self.dir.name}.container"
        if exact in conts:
            return exact
        return conts[0] if len(conts) == 1 else None

    def volume_roots(self):
        """The directories under .../volumes/ this service actually uses.

        Also not deducible from the folder name: actual-budget writes to
        volumes/actual/.
        """
        base = str(self.home / ".config/containers/volumes") + "/"
        roots = set()
        for path, _ in self.volumes():
            if path.startswith(base) and "${" not in path:
                roots.add(base + path[len(base):].split("/")[0])
        return sorted(roots)

    def uid(self):
        for k, v in self.ds:
            if k == "User":
                return v.split(":")[0]
        return None

    def _volume_sets(self):
        """(the picked unit's directories, its siblings'), or None if none picked.

        A path with a systemd variable is never included — `${MEDIA_DATA_DIR}`
        is the library, not this service's data.
        """
        if not self.only:
            return None
        # Fenced to the volumes directory, like volume_roots() is. What this
        # answers feeds `--remove --purge`, and a `%h` mount outside that tree
        # is not this service's data to delete: zerobyte declares
        # `%h/.config/containers/volumes` and `%h/.config/containers/secrets`
        # read-only so it can back them up. Unfenced, a sibling unit in that
        # folder — routine under rule 1 — would make `--purge` plan
        # `rm -rf ~/.config/containers/volumes`: every service's data, behind a
        # confirmation that only asks for this app's name.
        cerca = str(self.home / ".config/containers/volumes") + "/"
        minhas, outras = set(), set()
        for u in self.dir.glob("*.container"):
            alvo = minhas if u.stem == self.only else outras
            for k, v in directives_of(u):
                if k == "Volume":
                    origem = v.split(":")[0]
                    if "$" in origem or not origem.startswith("%h"):
                        continue
                    caminho = self._expand(origem)
                    if not caminho.startswith(cerca):
                        continue
                    alvo.add(caminho)
        return minhas, outras

    def exclusive_volumes(self):
        """Volume directories that belong to the picked unit and to no other.

        `volume_roots()` collapses a folder to `volumes/<app>`, which is right
        for a stack that shares its data and wrong for a folder of independent
        services: purging one of the old media-stack's twelve would take the other
        eleven with it.
        """
        pares = self._volume_sets()
        return None if pares is None else sorted(pares[0] - pares[1])

    def exclusive_envs(self):
        """EnvironmentFile= this unit declares and no sibling of the folder does.

        the old media-stack's twelve read one shared `.env`; each VM reads its own.
        A per-unit backup carries only the second kind, so restoring one unit
        cannot hand an old shared file back to the other eleven.
        """
        if not self.only:
            return None
        minhas, outras = set(), set()
        for u in self.dir.glob("*.container"):
            alvo = minhas if u.stem == self.only else outras
            for k, v in directives_of(u):
                if k == "EnvironmentFile":
                    alvo.add(self._expand(v))
        return sorted(minhas - outras)

    def secret_files(self):
        """The files under secrets/<folder>/ holding this service's secrets.

        The directory belongs to the folder, so a picked unit takes the files
        it declares and not the directory — vm-windows' backup must not carry
        the ChromeOS password.
        """
        d = self.home / ".config/containers/secrets" / self.name
        return [d / (n.removeprefix(self.name + "-") + ".txt") for n in self.secrets()]

    def shared_volumes(self):
        """Directories of the picked unit that a sibling declares as well.

        Not the inverse of `exclusive_volumes()`: a unit with no `Volume=` at
        all yields the empty list from both, and reading that as "everything is
        shared" is what refused `--remove` on gluetun, which owns no data and
        shares none.
        """
        pares = self._volume_sets()
        return [] if pares is None else sorted(pares[0] & pares[1])

    def chowns(self):
        """[(directory, uid)] — each unit's own volumes, at that unit's uid.

        Not the folder's volume root: a stack can have one unit with `User=`
        and others without, and chowning the shared root to that one uid takes
        the other containers' directories with it. immich is the case — the
        Postgres runs as 999, the server does not, and one `chown -R` on
        `volumes/immich` left the server unable to write its own uploads.
        """
        out = []
        # the app's own managed files are the repository's, rewritten at every update by the person's user: a chown to the unit's uid would lock them out
        managed = {str(d) for _, d in self.managed_files()}
        for u in self.units:
            if u.suffix != ".container":
                continue
            dirs = list(directives(u.read_text()))
            principal = self.main_unit()
            if self.manifest.get("options"):
                # the chosen options' drop-in may run a unit as another user or mount other folders
                dirs = apply_container_conf(dirs, self.option_conf(u))
            uid = next((v.split(":")[0] for k, v in dirs if k == "User"), None)
            if not uid or uid == "0":
                continue
            for valor in (v for k, v in dirs if k == "Volume"):
                origem = self._expand(valor.split(":")[0])
                if origem.startswith(str(self.home)) and "$" not in origem and origem not in managed:
                    out.append((origem, uid))
        return out

    def keepid_dirs(self):
        """[directory] — the folders of the units that run under `UserNS=keep-id`, which are meant to belong to the host user.

        Podman's documentation: with keep-id the user's own uid is mapped to the one in the container, so the files the app writes are the
        person's and can be read and edited without `podman unshare`. A folder left by an earlier version of the unit (`User=1000` without
        keep-id) belongs to a subordinate uid instead, and the container could no longer write it.
        """
        out = []
        for u in self.units:
            if u.suffix != ".container":
                continue
            dirs = list(directives(u.read_text()))
            if self.manifest.get("options"):
                dirs = apply_container_conf(dirs, self.option_conf(u))
            if not any(k == "UserNS" and v.startswith("keep-id") for k, v in dirs):
                continue
            for valor in (v for k, v in dirs if k == "Volume"):
                origem = self._expand(valor.split(":")[0])
                if origem.startswith(str(self.home)) and "$" not in origem and origem not in out:
                    out.append(origem)
        return out

    def images(self):
        """The `Image=` values, deduplicated, in declaration order.

        A value ending in `.build` or `.image` names another Quadlet file
        rather than a registry reference — there is nothing to pull for those.
        """
        out = []
        for k, v in self.ds:
            if k == "Image" and not v.endswith((".build", ".image")) and v not in out:
                out.append(v)
        return out

    def env_file_for(self, unit_stem):
        """That unit's own `EnvironmentFile=`, or None."""
        path = self.source(f"{unit_stem}.container")
        if not path.is_file():
            return None
        for key, value in directives_of(path):
            if key == "EnvironmentFile":
                return self._expand(value)
        return None

    def choices(self):
        """[(unit, KEY, question, [(value, label)])] from app.json.

        For `.env` values that are a pick from a fixed list and that only
        matter on the FIRST install — the Windows edition is downloaded once
        and never revisited. Asking beats shipping a default the user then has
        to find and edit. The first option is the default.

        `[choices]` targets the service's single `.env`; `[choices.<unit>]`
        targets that unit's own, which is what a folder holding several
        independent services needs — `apps/vm` asks a different VERSION for
        Windows than for macOS, and one section could not hold both.

        configparser lowercases keys, so they come back upper-cased: these are
        environment variables.
        """
        out = []
        for section in self.ini.sections():
            if section == "choices":
                unit = None
            elif section.startswith("choices."):
                unit = section.split(".", 1)[1]
                if self.only and unit != self.only:
                    continue          # a unit this run is not installing
            else:
                continue
            for key, block in self.ini.items(section):
                lines = [l.strip() for l in block.strip().splitlines() if l.strip()]
                if len(lines) < 2:
                    continue                  # a question with no options is not one
                opts = []
                for line in lines[1:]:
                    # `value: label`, or a bare value when it describes itself
                    value, _, label = line.partition(":")
                    opts.append((value.strip(), label.strip()))
                out.append((unit, key.upper(), lines[0], opts))
        return out

    def _env_de_unit_desligada(self, alvo):
        """True for `<unit>.env` of a unit this install leaves out (an option did not choose it): its example is not a loose file."""
        ligadas = {u.stem for u in self.units if u.suffix == ".container"}
        return any(alvo == f"{u.stem}.env" and u.stem not in ligadas for u in self.dir.glob("*.container"))

    def examples(self):
        """[(example_file, destination)] — matched by name, falling back to the ini."""
        pairs, ini_dests = [], dict(self.ini.items("config")) if self.ini.has_section("config") else {}
        vols = [c for c, _ in self.volumes()]
        envs = self.env_files()
        for ex in sorted(self.dir.glob("*.example")):
            target = ex.name[: -len(".example")]
            if ex.name in ini_dests:
                pairs.append((ex, self._expand(ini_dests[ex.name])))
                continue
            if target == ".env" and len(envs) == 1:
                # `.env.example` is the generic name: the destination is the
                # unit's single EnvironmentFile=, which carries the app's name.
                found = envs[0]
            else:
                found = next((c for c in vols if Path(c).name == target), None) \
                    or next((e for e in envs if Path(e).name == target), None)
            if found:
                pairs.append((ex, found))
            elif not self.only and not self._env_de_unit_desligada(target):
                pairs.append((ex, None))
            # With `only`, an unmatched .example belongs to one of the units we
            # filtered out (a unit's own env when another unit of the folder is installed).
            # Reporting it as "no obvious destination" would be a false alarm.

        # A config the app reads but never writes has no `.example` suffix and no
        # name to match a volume by — homepage's `config/*.yaml`. Naming it in
        # [config] is what makes `qh` install it; without this the app starts on
        # whatever sample it ships, which is how the dashboard grew a "My First
        # Group". The path is relative to the app's folder.
        for rel, dest in ini_dests.items():
            if rel.endswith(".example"):
                continue
            f = self.dir / rel
            if f.is_file():
                pairs.append((f, self._expand(dest)))
        return pairs


# --------------------------------------------------------------------------
# plan
# --------------------------------------------------------------------------

_PODMAN = []


def podman_version():
    """The host's Podman as a tuple, or None when it cannot be told (not installed, a sandbox box).

    QH_PODMAN_VERSION overrides it — for tests, and for a host whose podman answers oddly."""
    if _PODMAN:
        return _PODMAN[0]
    v = parse_version(os.environ.get("QH_PODMAN_VERSION", ""))
    if v is None:
        r = (subprocess.run(["podman", "version", "--format", "{{.Client.Version}}"],
                            capture_output=True, text=True) if shutil.which("podman") else None)
        v = parse_version(r.stdout if r is not None and r.returncode == 0 else "")
    _PODMAN.append(v)
    return v


_OCI = []


def oci_runtime():
    """The OCI runtime Podman runs containers with ("crun", "runc"), or "" when it cannot be told.

    It matters because `GroupAdd=keep-groups` (the panel's GPU button) is only honoured by crun: with runc a non-root container
    loses the user's groups and gets "permission denied" on a device. QH_OCI_RUNTIME overrides it (tests)."""
    if _OCI:
        return _OCI[0]
    v = os.environ.get("QH_OCI_RUNTIME", "")
    if not v and shutil.which("podman"):
        r = subprocess.run(["podman", "info", "--format", "{{.Host.OCIRuntime.Name}}"], capture_output=True, text=True)
        v = r.stdout.strip() if r.returncode == 0 else ""
    _OCI.append(v)
    return v


_ADDED = None


def added_dates():
    """{app folder: epoch of the first commit that touched it}, read once from the repository's history, oldest first; {} when the
    folder is no git clone (a copy, a sandbox). The store sorts by it ("added recently")."""
    global _ADDED
    if _ADDED is None:
        _ADDED = {}
        try:
            r = subprocess.run(["git", "-C", str(ROOT), "log", "--reverse", "--name-only", "--format=@%at", "--", "apps"],
                               capture_output=True, text=True, timeout=20)
            quando = 0
            for linha in r.stdout.splitlines():
                if linha.startswith("@"):
                    quando = int(linha[1:] or 0)
                elif linha.startswith("apps/") and linha.count("/") >= 2:
                    _ADDED.setdefault(linha.split("/")[1], quando)
        except (OSError, ValueError, subprocess.SubprocessError):
            _ADDED = {}
    return _ADDED


_STARS = None


def star_counts():
    """{app folder: GitHub stars} from `stars.json` (refreshed by `stars.py`); {} when there is none. The store's "Popular"."""
    global _STARS
    if _STARS is None:
        _STARS = stars.load(ROOT / "stars.json")
    return _STARS


_DELTAS = None


def star_deltas():
    """({app folder: stars gained}, the date they count from) from `stars.json`'s history: the store's "Trending"."""
    global _DELTAS
    if _DELTAS is None:
        _DELTAS = stars.deltas(ROOT / "stars.json")
    return _DELTAS


def min_podman(s):
    """The oldest Podman this service runs on, as "5.4.2": the repository's minimum, or more when the service declares
    `[store] min_podman` or its units use a Quadlet key that arrived later (`QUADLET_KEY_SINCE`). The largest counts."""
    pedidos = [MIN_PODMAN]
    if s.ini.has_section("store") and s.ini.get("store", "min_podman", fallback="").strip():
        pedidos.append(s.ini.get("store", "min_podman").strip())
    derivado, _ = key_floor(s.units)
    if derivado:
        pedidos.append(derivado)
    return max((p for p in pedidos if parse_version(p)), key=parse_version)


def podman_outdated():
    """(host, recommended) as strings when the host's Podman is older than the one this repository was verified on."""
    host = podman_version()
    if host and host < parse_version(RECOMMENDED_PODMAN):
        return ".".join(map(str, host)), RECOMMENDED_PODMAN
    return None


def podman_too_old(s):
    """(needed, host) as strings when the host's Podman is older than the service needs; else None."""
    need, host = min_podman(s), podman_version()
    if need and host and host < parse_version(need):
        return need, ".".join(map(str, host))
    return None


def _selftest_failures():
    ok = "Id=a.service\nActiveState=active\nSubState=running\nResult=success\nNRestarts=0\nExecMainExitTimestamp=\nExecMainStatus=0\n"
    laco = "Id=b.service\nActiveState=activating\nSubState=auto-restart\nResult=exit-code\nNRestarts=7\nExecMainExitTimestamp=@1700000000\nExecMainStatus=1\n"
    caiu = "Id=c.service\nActiveState=failed\nSubState=failed\nResult=exit-code\nNRestarts=0\nExecMainExitTimestamp=@1700000100\nExecMainStatus=125\n"
    r = parse_failures("\n\n".join([ok, laco, caiu]))
    assert set(r) == {"b", "c"}, "a healthy unit is not reported"
    assert r["b"] == {"restarts": 7, "exit": 1, "result": "exit-code", "state": "activating", "sub": "auto-restart", "last": 1700000000}
    assert r["c"]["exit"] == 125 and r["c"]["state"] == "failed"
    assert parse_failures("") == {} and parse_failures("Id=x.service\nNRestarts=oops\n") == {}


def _selftest_receipt():
    assert [step_receipt(x) for x in (0.01, 0.4, 3.26, 9.96, 12.4, 59.6, 125)] == ["(<0.1s)", "(0.4s)", "(3.3s)", "(10.0s)", "(12s)", "(1min 0s)", "(2min 5s)"], "the receipt line"


def _selftest_tz():
    import tempfile
    v = global_vars(None)
    assert set(v) == {"TZ"} and valid_tz(v["TZ"]), v
    assert fill_global_vars("TZ=${TZ}\nPUID=${PUID}\nX=${TAILNET}\nY=$TZ\n") == f"TZ={v['TZ']}\nPUID=${{PUID}}\nX=${{TAILNET}}\nY=$TZ\n", "only ${TZ}, only in the ${NAME} form"
    with tempfile.TemporaryDirectory() as t0:
        assert global_vars(Path(t0))["TZ"] == host_tz(), "no zone chosen: the host's"
        save_tz("Asia/Tokyo", Path(t0))
        assert global_vars(Path(t0))["TZ"] == "Asia/Tokyo" and fill_global_vars("${TZ}", Path(t0)) == "Asia/Tokyo"
    assert valid_tz("UTC") and valid_tz("America/Sao_Paulo") and valid_tz("Europe/Lisbon"), "real zones"
    for ruim in ("", "../etc/passwd", "/etc/localtime", "America/Nao_Existe", "a b", "America//Sao_Paulo", None, 5):
        assert not valid_tz(ruim), ruim
    with tempfile.TemporaryDirectory() as tmp:
        casa = Path(tmp)
        assert saved_tz(casa) is None
        save_tz("Europe/Lisbon", casa)
        assert saved_tz(casa) == "Europe/Lisbon" and tz_file(casa).read_text() == "Europe/Lisbon\n"
        c = tz_conf(casa).read_text()
        assert '[containers]' in c and 'tz = "Europe/Lisbon"' in c and 'env = ["TZ=Europe/Lisbon"]' in c, "the Podman default carries the zone twice: /etc/localtime and $TZ"
        tz_file(casa).write_text("lixo/fora\n")
        assert saved_tz(casa) is None, "a file that holds nothing valid is no choice"
        save_tz("UTC", casa)
        save_tz(None, casa)
        assert saved_tz(casa) is None and not tz_file(casa).exists() and not tz_conf(casa).exists(), "dropping the choice removes both"


def _selftest_env_types():
    es = parse_env("# Cores\n# type: number\nCORES=2\n# plain\nNAME=x\n\n# type: bool\n# FLAG=Y\n")
    por = {e["key"]: e for e in es}
    assert por["CORES"]["type"] == "number" and por["CORES"]["help"] == "Cores", "the hint is a type, not help"
    assert por["NAME"]["type"] == "text", "a hint belongs to the setting right below it only"
    assert por["FLAG"]["type"] == "bool" and not por["FLAG"]["active"]


def _selftest_podman():
    assert parse_version("5.4.2") == (5, 4, 2) and parse_version("v6.0") == (6, 0, 0) and parse_version("5.4.0-dev") == (5, 4, 0)
    assert parse_version("") is None and parse_version("x") is None
    assert parse_version("5.10") > parse_version("5.9"), "versions compare as numbers, not text"


def permissions(ds):
    """What a unit set asks for that reaches past its own container, read from its directives.

    `ds` is [(key, value)] as `Service.ds`. Each entry is {kind, items}: `podman_socket` (the Podman API,
    which controls every container of the user), `privileged`, `host_network`, `cgroupns_host`,
    `selinux_off` (SecurityLabelDisable), `devices` and `capabilities` (the ones added on top of
    DropCapability). Nothing is declared in app.json: the unit is the source."""
    saida = {}
    def add(kind, item=None):
        lista = saida.setdefault(kind, [])
        if item and item not in lista:
            lista.append(item)
    for k, v in ds:
        v = v.strip()
        if k == "Volume" and re.search(r"(podman|docker)\.sock$", v.split(":")[0]):
            add("podman_socket")
        elif k == "PodmanArgs":
            if "--privileged" in v.split():
                add("privileged")
            if "--cgroupns=host" in v.split():
                add("cgroupns_host")
        elif k == "Privileged" and v.lower() == "true":
            add("privileged")
        elif k == "Network" and v == "host":
            add("host_network")
        elif k == "SecurityLabelDisable" and v.lower() == "true":
            add("selinux_off")
        elif k == "AddDevice":
            add("devices", v.split(":")[0])
        elif k == "AddCapability":
            add("capabilities", v.upper())
    ordem = ("privileged", "podman_socket", "host_network", "cgroupns_host", "selinux_off", "devices", "capabilities")
    return [{"kind": k, "items": saida[k]} for k in ordem if k in saida]


def _selftest_permissions():
    ds = [("Volume", "%t/podman/podman.sock:/var/run/docker.sock:ro,z"), ("Volume", "%h/x:/y:Z"),
          ("PodmanArgs", "--privileged"), ("Network", "host"), ("AddDevice", "/dev/net/tun:/dev/net/tun"),
          ("AddDevice", "/dev/kvm"), ("AddCapability", "chown"), ("AddCapability", "CHOWN"), ("SecurityLabelDisable", "true")]
    p = {x["kind"]: x["items"] for x in permissions(ds)}
    assert list(p) == ["privileged", "podman_socket", "host_network", "selinux_off", "devices", "capabilities"], p
    assert p["devices"] == ["/dev/net/tun", "/dev/kvm"] and p["capabilities"] == ["CHOWN"]
    assert permissions([("Volume", "%h/a:/b:Z"), ("Image", "x")]) == []


def deprecation(ini):
    """{en, pt} from `[store] deprecated` (and `deprecated_pt`) in an app.json, or None.

    A service the project no longer maintains, or whose image can no longer be
    pulled, is marked there with the reason. The store then offers no install and
    shows the badge; `qh` warns, and `--all` leaves it out. An installed one stays
    manageable — removing it is exactly what a person may want next.
    """
    en = ini.get("store", "deprecated", fallback="").strip() if ini.has_section("store") else ""
    if not en:
        return None
    return {"en": en, "pt": ini.get("store", "deprecated_pt", fallback="").strip() or en}


def option_env_split(s):
    """(the chosen options' variables, {}, the `.env` path, its example): what the chosen values turn on in the `.env`.

    The variables of a value are in the app's folder, `options/<key>-<value>.env.example` (never in app.json or a `.container`), and go to the
    `.env` of the main unit, where the person sees and edits them. The empty second item is what the drop-in used to carry."""
    todas = manifest.option_env(s.manifest, s.options, s.dir) if s.manifest.get("options") else {}
    main = s.main_unit()
    env = s.env_file_for(main.stem) if main is not None and main.is_file() else None
    exemplo = next((ex for ex, alvo in s.examples() if alvo is not None and env and str(alvo) == str(env)), None)
    return todas, {}, env, exemplo


def option_env_steps(s):
    """The step that turns the chosen options' variables on in the `.env` (after the `.env` exists).

    A variable is written when the line is missing, commented out, or still the value the `.env.example` ships; one the person changed is kept."""
    no_env, _, env, exemplo = option_env_split(s)
    if not no_env or not env:
        return []
    padrao = {e["key"]: e["value"] for e in parse_env(exemplo.read_text()) if e["active"]} if exemplo else {}

    def garantir(env=Path(env), vars=dict(no_env), padrao=padrao):
        if not env.exists():
            return
        for k, v in vars.items():
            atual = re.search(rf"^{re.escape(k)}=(.*)$", env.read_text(), re.M)
            if atual is None or (k in padrao and atual.group(1) == padrao[k]):
                set_env_value(env, k, v)
    return [(f"turn on {', '.join(no_env)} in {Path(env).name}  (the install mode's variables; a value you changed is kept)", garantir)]


CONF_SCALARS = {"Image", "Exec", "Entrypoint", "User", "Group", "ReadOnly", "HealthCmd", "HealthInterval", "HealthTimeout",
                "HealthRetries", "HealthStartPeriod", "WorkingDir", "StopSignal", "PidsLimit", "UserNS", "RunInit"}


def apply_container_conf(dirs, conf):
    """The `[Container]` directives of a unit after a drop-in's lines: a scalar key is replaced, an empty value clears
    every earlier one of that key (how a Quadlet drop-in resets a list), and any other value is added."""
    dirs = list(dirs)
    secao = None
    for linha in (conf or "").splitlines():
        linha = linha.strip()
        if linha.startswith("[") and linha.endswith("]"):
            secao = linha[1:-1]
            continue
        if secao != "Container" or not linha or linha.startswith("#") or "=" not in linha:
            continue
        k, _, v = linha.partition("=")
        k, v = k.strip(), v.strip()
        if v == "":
            dirs = [(a, b) for a, b in dirs if a != k]
        elif k in CONF_SCALARS:
            dirs = [(a, b) for a, b in dirs if a != k] + [(k, v)]
        else:
            dirs.append((k, v))
    return dirs


def options_dropin_text(s):
    """The drop-in of the main unit for the chosen options, or None when they add nothing.

    The optional units a chosen value switches on become `Requires=`/`After=` of the main unit (they are
    not in its own text, since a unit that is not installed would fail it), its `env` becomes
    `Environment=`, and a `"secret:VARIABLE"` entry becomes `Secret=…,type=env,target=VARIABLE`."""
    m = s.manifest
    if not m.get("options"):
        return None
    nomes = [u.stem for u in s.units if u.suffix == ".container"]
    principal = s.main_unit()
    caminhos = {u.stem: u for u in s.units if u.suffix == ".container"}

    def exige_o_principal(nome):
        """A unit that itself `Requires=` the main one (a worker, a cron beside the app): the app must not require it back."""
        try:
            texto = caminhos[nome].read_text()
        except (KeyError, OSError):
            return False
        return any(f"{principal.stem}.service" in l.partition("=")[2].split()
                   for l in texto.splitlines() if l.startswith("Requires="))

    # a unit only depends on the others when it is the app (the main one), and never on itself
    opcionais = [u for u in nomes if principal is not None and u in manifest.option_units(m) and u != principal.stem]
    # one that requires the app is only wanted by it (`Wants=`, as the cron of nextcloud is): Requires=/After= both ways is an ordering cycle
    dependentes = [u for u in opcionais if exige_o_principal(u)]
    extras = [u for u in opcionais if u not in dependentes]
    env, segredos = {}, manifest.option_secret_env(m, s.options)
    sufixo = manifest.option_image_suffix(m, s.options)
    conf = manifest.option_unit_conf(m, s.options, s.dir)
    imagem = None
    if sufixo:
        # The same release under another variant of its tag: read from the main unit as the repository has it now.
        main = s.main_unit()
        base = next((v for k, v in directives_of(main) if k == "Image"), "") if main is not None and main.is_file() else ""
        if base and ":" in base.rsplit("/", 1)[-1] and "@" not in base:
            imagem = base + sufixo
    if not (extras or dependentes or env or segredos or imagem or conf.strip()):
        return None
    texto = ""
    if extras or dependentes:
        texto += "[Unit]\n"
        if extras:
            deps = " ".join(f"{u}.service" for u in extras)
            texto += f"After={deps}\nRequires={deps}\n"
        if dependentes:
            texto += "Wants=" + " ".join(f"{u}.service" for u in dependentes) + "\n"
        texto += "\n"
    if env or segredos or imagem:
        texto += "[Container]\n" + (f"Image={imagem}\n" if imagem else "") + "".join(f"Environment={k}={v}\n" for k, v in env.items())
        texto += "".join(f"Secret={n},type=env,target={var}\n" for n, var in segredos)
    if conf.strip():
        # the lines the app's folder says (options/<key>-<value>.container.conf): a section may repeat, as in any drop-in
        texto += ("\n" if texto else "") + dropin_lines(conf)
    return texto


def dropin_lines(conf):
    """A `.container.conf` as it is written into a drop-in: without its comments."""
    return "".join(l for l in conf.splitlines(keepends=True) if not l.lstrip().startswith("#")).strip("\n") + "\n"


def userns_steps(s, dest):
    """Podman 5 keeps the image's user under `UserNS=keep-id:uid=U,gid=G`, so the unit runs as root; Podman 6 runs it as U:G (measured
    on 5.4.2 and 6.2.1). On a 5.x host a drop-in says so. It sorts before the options' and the customization's drop-ins, which win."""
    host = podman_version()
    if not host or host >= (6,):
        return []
    saida = []
    for u in s.units:
        if u.suffix != ".container":
            continue
        ds = directives(u.read_text())
        ids = next((m for k, v in ds if k == "UserNS" and (m := re.fullmatch(r"keep-id:uid=(\d+),gid=(\d+)", v))), None)
        if not ids or any(k == "User" for k, _ in ds):
            continue
        alvo = dest / (u.name + ".d") / "05-userns.conf"
        texto = f"[Container]\nUser={ids[1]}\nGroup={ids[2]}\n"
        if alvo.is_file() and alvo.read_text() == texto:
            continue
        def escrever(alvo=alvo, texto=texto):
            alvo.parent.mkdir(parents=True, exist_ok=True)
            alvo.write_text(texto)
        saida.append((f"write {alvo}  (Podman 5: run as {ids[1]}:{ids[2]})", escrever))
    return saida


def option_steps(s, dest, warnings):
    """Steps that record the chosen install options and write the main unit's drop-in for them."""
    if not s.manifest.get("options"):
        return []
    saida = []
    if s.only:
        return saida                  # one unit named on the command line is the choice itself: no option is recorded for it
    escolha = ", ".join(f"{k}={v}" for k, v in s.options.items())
    saida.append((f"record the install options ({escolha})",
                  lambda: save_options(s.home, s.name, dict(s.options))))
    texto = options_dropin_text(s)
    main = s.main_unit()
    if main is None or s.only:
        if texto:
            warnings.append("the options add a drop-in, but there is no single main unit to put it on")
        return saida
    alvo = options_dropin(dest / main.name)
    if texto:
        def escrever(alvo=alvo, texto=texto):
            alvo.parent.mkdir(parents=True, exist_ok=True)
            alvo.write_text(texto)
        saida.append((f"write {alvo}  (what the chosen options add to {main.stem})", escrever))
    elif alvo.exists():
        saida.append((f"rm {alvo}  (the chosen options add nothing)", lambda alvo=alvo: alvo.unlink()))
    for u in s.units:
        if u.suffix != ".container" or u.stem == main.stem:
            continue
        alvo, conf = options_dropin(dest / u.name), s.option_conf(u)
        if conf.strip():
            def escrever_outra(alvo=alvo, texto=dropin_lines(conf)):
                alvo.parent.mkdir(parents=True, exist_ok=True)
                alvo.write_text(texto)
            saida.append((f"write {alvo}  (what the chosen options add to {u.stem})", escrever_outra))
        elif alvo.exists():
            saida.append((f"rm {alvo}  (the chosen options add nothing)", lambda alvo=alvo: alvo.unlink()))
    return saida


def rel_root(p):
    """`p` relative to the repository when it is inside it (a draft instance lives in the cache, outside)."""
    try:
        return Path(p).relative_to(ROOT)
    except ValueError:
        return Path(p)


def parse_choices(itens):
    """{(unit or None, KEY): value} from `--choice [UNIT:]KEY=VALUE` arguments. A value is one line of printable text."""
    saida = {}
    for item in itens or []:
        chave, sep, valor = item.partition("=")
        unit, _, nome = chave.rpartition(":")
        if not sep or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", nome) or not valor.strip() or len(valor) > 300 \
                or any(c in valor for c in "\r\n\0"):
            raise SystemExit(f"--choice {item!r}: it is [UNIT:]KEY=VALUE, with a one-line value")
        saida[(unit or None, nome.upper())] = valor.strip()
    return saida


def host_has(feature, root="/"):
    """Whether the host has what an option value `requires` (manifest.HOST_FEATURES). `nvidia-gpu`: a CDI spec for the NVIDIA devices
    (`nvidia-ctk cdi generate`), which is what `AddDevice=nvidia.com/gpu=all` needs."""
    if feature == "nvidia-gpu":
        return any((Path(root) / d / n).exists() for d in ("etc/cdi", "var/run/cdi") for n in ("nvidia.yaml", "nvidia.json"))
    return True


def unmet_requirements(s):
    """`[(option, value, feature)]` of the chosen option values whose host requirement is not met."""
    saida = []
    for chave, o in (s.manifest.get("options") or {}).items():
        escolhido = s.options.get(chave)
        feature = (o["values"].get(escolhido) or {}).get("requires")
        if feature and not host_has(feature):
            saida.append((chave, escolhido, feature))
    return saida


def plan_install(s, tailnet, force=False, interactive=False, access="tailnet",
                 href_local=False, ask_secrets=False, choices=None):
    steps = []      # (description, callable, or None when it is only a warning)
    warnings = []
    razao = deprecation(s.ini)
    if razao:
        warnings.append("this service is marked deprecated: " + razao["pt" if qhui.PTBR else "en"])

    for chave, valor, _ in unmet_requirements(s):
        warnings.append(f"{chave}={valor}: " + loc("the host has no NVIDIA GPU set up for containers (no CDI spec: install the NVIDIA Container Toolkit and run `nvidia-ctk cdi generate --output=/etc/cdi/nvidia.yaml`); the unit will not start until then"))

    pins, sem_versao = image_pins(s)
    if sem_versao:
        return [], [loc("could not find the version to pin: ") + "; ".join(sem_versao)]
    velho = podman_too_old(s)
    if velho:                  # a floor, not a hint: the units are written for it (conventions, rule 23)
        return [], [loc("this service needs Podman") + f" {velho[0]}+, " + loc("the host has") + f" {velho[1]}: "
                    + loc("update Podman before installing")]

    anterior = migrate.legacy_for(s.home, s.name)
    if anterior:               # the same container name and ports: both cannot be here
        return [], [f"{anterior} " + loc("is installed from the old app it came from: run") + f" `qh --migrate {anterior.rsplit('-' + s.name, 1)[0]} --apply` "
                    + loc("first, which moves its data and settings here")]
    dest = s.unit_dest
    steps.append((f"mkdir -p {dest}", lambda: dest.mkdir(parents=True, exist_ok=True)))
    for velha in s.strays():
        steps.append((f"rm {velha}  (old copy, same unit)",
                      lambda velha=velha: velha.unlink()))
    for u in s.units:
        target = dest / u.name
        mark = ""
        if access == "local":
            mark = "  (no tsdproxy, href to the LAN)"
        elif href_local:
            mark = "  (on the tailnet, href to the LAN)"
        steps.append((f"cp {shown(u)} -> {target}{mark}",
                      lambda u=u, target=target: write_unit(u, target, access, href_local)))

    if access == "local" and PROXY_NETWORK[1] in foreign_networks(s) and not Service(PROXY_NETWORK[0], s.home).installed():
        steps.append(proxy_network_step(s.home))

    steps.extend(userns_steps(s, dest))
    steps.extend(option_steps(s, dest, warnings))

    for path, is_file in s.volumes():
        if is_file is None:
            real = resolve_vars(path)
            if real is None:
                warnings.append(f"{path} has a systemd variable — create it by hand once the "
                                f"variable is set")
                continue
            d = Path(real)
            steps.append((f"mkdir -p {d}  ({path})",
                          lambda d=d: d.mkdir(parents=True, exist_ok=True)))
            continue
        d = Path(path).parent if is_file else Path(path)
        steps.append((f"mkdir -p {d}", lambda d=d: d.mkdir(parents=True, exist_ok=True)))

    written = []
    for ex, target in s.examples():
        if target is None:
            warnings.append(f"{ex.name} has no obvious destination — declare it in "
                            f"app.json (config)")
            continue
        if Path(target).exists() and not force:
            # These files become the user's after the first install: they hold
            # passwords, tokens and the already-closed signup.
            warnings.append(f"{target} already exists — kept (use --reinstall to overwrite)")
            # An env file left by an earlier install (a removal keeps it) lacks what the unit used to say inline and the example says now:
            # the lines it has no value for are appended, the ones it has are the person's.
            if str(target) in {str(e) for e in s.env_files()}:
                faltam = missing_env_lines(ex, Path(target))
                if faltam:
                    steps.append((f"append {', '.join(k for k, _ in faltam)} to {target}  (the example has them, the file does not)",
                                  lambda target=Path(target), faltam=faltam: append_env(target, faltam)))
            continue
        steps.append((f"cp {rel_root(ex)} -> {target}"
                      + ("  (substituting ${TAILNET})" if tailnet else ""),
                      lambda ex=ex, target=target: write_example(ex, Path(target), tailnet, s.home, app_addrs(s, access, tailnet))))
        written.append(target)
        # The zone chosen for the apps goes into the file just written, when the example carries a `TZ=` line.
        if GLOBAL_VAR_REF.search(ex.read_text()):
            vals = global_vars(s.home)
            nomes = ", ".join(f"{k}={vals[k]}" for k in GLOBAL_VARS if f"${{{k}}}" in ex.read_text())
            steps[-1] = (steps[-1][0] + f"  ({loc('global variables')}: {nomes})", steps[-1][1])

    steps.extend(tighten_env_steps(s))        # an env file an earlier install left readable by others
    steps.extend(option_env_steps(s))         # the install mode's variables, on in the `.env` just written (or already there)

    steps.extend(managed_steps(s))

    # Only on a file this run actually writes: an existing .env is the user's,
    # and a question that silently rewrites it would be a trap. Must come after
    # the copy step above — the steps run in order.
    by_env = {}
    for unit, key, question, opts in s.choices():
        env = s.env_file_for(unit) if unit else \
            next((w for w in written if w in s.env_files()), None)
        if env not in written:
            continue      # that .env was kept, or belongs to a unit not installed now
        by_env.setdefault(env, []).append((key, question, opts))
    escolhidas = choices or {}
    for env, items in by_env.items():
        # What the caller already chose (the store's install form, `--choice`) is written at once; the rest is asked or left at the default
        itens_unit = {k: u for u, k, _, _ in s.choices() if s.env_file_for(u) == env or (u is None and env in written)}
        for key, _, _ in list(items):
            valor = escolhidas.get((itens_unit.get(key), key)) or escolhidas.get((None, key))
            if valor is not None:
                steps.append((f"set {key}={valor} in {Path(env).name}",
                              lambda env=env, key=key, valor=valor: set_env_value(env, key, valor)))
                for k2, v2 in manifest.read_env_file(manifest.choice_env_file(s.dir, key, valor)).items():
                    steps.append((f"set {k2}={v2} in {Path(env).name}  (goes with {key}={valor})",
                                  lambda env=env, k2=k2, v2=v2: set_env_value(env, k2, v2)))
                items[:] = [i for i in items if i[0] != key]
        if not items:
            continue
        keys = ", ".join(k for k, _, _ in items)
        if interactive:
            steps.append((f"choose {keys} in {Path(env).name}  (asks)",
                          lambda env=env, items=items: ask_choices(env, items, s.dir)))
        else:
            warnings.append(f"{keys}: kept at the default — no terminal to ask on. "
                            f"Edit {env} before the first start.")

    recipes = dict(s.ini.items("secrets")) if s.ini.has_section("secrets") else {}
    for name in s.secrets():
        r = recipes.get(name)
        if not r:
            warnings.append(f"secret {name} has no recipe in app.json (secrets)")
            continue
        if r.startswith("manual"):
            instruction = r.partition(" ")[2]
            if secret_exists(name) and not force:
                continue
            if interactive:
                steps.append((f"ask for the value of {name}  ({instruction})",
                              lambda name=name, instruction=instruction:
                                  ask_secret(s, name, instruction)))
            elif secret_default(s, name) is not None:
                if not secret_exists(name):
                    steps.append((f"podman secret create {name}  (optional: the value in the .env, or the default)",
                                  lambda name=name: adopt_secret(s, name)))
            else:
                warnings.append(f"secret {name}: {instruction}")
            continue
        if secret_exists(name) and not force:
            warnings.append(f"secret {name} already exists — kept "
                            f"(recreating changes the value and invalidates sessions/keys)")
            continue
        if ask_secrets and interactive:
            steps.append((f"ask for the value of {name}, or generate one  ({r})",
                          lambda name=name, r=r: ask_or_generate(s, name, r)))
            continue
        steps.append((f"podman secret create {name}  ({r})",
                      lambda name=name, r=r: create_secret(s, name, r)))

    for diretorio, uid in s.chowns():
        steps.append((f"podman unshare chown -R {uid}:{uid} {diretorio}",
                      lambda d=diretorio, u=uid: run(["podman", "unshare", "chown", "-R",
                                                      f"{u}:{u}", d])))
    steps.extend(reown_steps(s))

    # Before the start, not during it: systemd would pull the image too, but
    # into the journal, leaving the terminal silent for gigabytes at a time.
    steps.extend(pin_steps(s, pins))
    steps.extend(pull_steps(s, pins))
    warnings.extend(pin_warnings(pins))

    steps.append(("systemctl --user daemon-reload",
                  lambda: run(["systemctl", "--user", "daemon-reload"])))

    main = s.main_unit()
    if main:
        unit = main.stem
        # restart, not start: `start` on an already-running service is a silent
        # no-op, and then a new unit, a new .env and a new secret do not take
        # effect — the container keeps the old ones. `restart` also brings up
        # what was stopped.
        cname = container_name(main) if waits_for_health(main, s) else None
        mark = "  (follows the log while it starts)" if cname else ""
        if unit_masked(s.home, unit):
            steps.append(skipped_restart(unit))
        else:
            for b in build_services(main):
                steps.append((f"systemctl --user restart {b}  (builds the image: it can take minutes)",
                              lambda b=b: run(["systemctl", "--user", "restart", b])))
            steps.append((f"systemctl --user restart {unit}{mark}",
                          lambda unit=unit, cname=cname: restart_unit(unit, cname)))
    else:
        names = " ".join(sorted(u.stem for u in s.units if u.suffix == ".container"))
        warnings.append(f"stack with no main unit — start the one you want: "
                        f"systemctl --user start <one of: {names}>")
    return steps, warnings


def build_services(unit_path):
    """The services that build the image of a unit (`Image=x.build` -> `x-build`), which have to be restarted for a changed
    Containerfile or version to make a new image: restarting the container alone keeps the image already built."""
    try:
        return [v[:-len(".build")] + "-build" for k, v in directives_of(unit_path) if k == "Image" and v.endswith(".build")]
    except OSError:
        return []


def run_lenient(cmd):
    """Like run(), but without failing: stopping what is already stopped is success."""
    if SANDBOX:
        say(f"       (sandbox, not executed: {' '.join(cmd)})")
        return
    subprocess.run(cmd, capture_output=True)


_SEGREDOS_MOTOR = None


def secret_podman(name):
    """`podman` plus the engine arguments a secret lives under. A secret belongs to the engine it was made in, and a unit that runs in an
    engine of its own (`GlobalArgs=`, as umbrel and casa) only sees the secrets of that one: the secrets such a unit declares are made there."""
    global _SEGREDOS_MOTOR
    if _SEGREDOS_MOTOR is None:
        _SEGREDOS_MOTOR = {}
        runtime = os.environ.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}")
        for f in sorted(APPS.glob("*/*.container")):
            linhas = f.read_text().splitlines()
            globais = next((l.partition("=")[2] for l in linhas if l.startswith("GlobalArgs=")), None)
            if globais is None:
                continue
            args = shlex.split(globais.replace("%h", str(Path.home())).replace("%t", runtime))
            for l in linhas:
                if l.startswith("Secret="):
                    _SEGREDOS_MOTOR[l.partition("=")[2].split(",")[0]] = args
    return ["podman", *_SEGREDOS_MOTOR.get(name, [])]


def read_secret(name):
    """The stored value, or a fallback line when podman will not give it back."""
    r = subprocess.run([*secret_podman(name), "secret", "inspect", "--showsecret",
                        "--format", "{{.SecretData}}", name],
                       capture_output=True, text=True)
    return r.stdout.strip("\n") if r.returncode == 0 else f"<run: podman secret inspect --showsecret {name}>"


def secret_exists(name):
    if SANDBOX:
        return False
    r = subprocess.run([*secret_podman(name), "secret", "exists", name], capture_output=True)
    return r.returncode == 0


def service_units(s):
    """Unit names (basename, rule 1) of all the service's containers."""
    return sorted(u.stem for u in s.units if u.suffix == ".container")


ACCESS_MODES = ("local", "tailnet", "both")


# The time zone the apps run in: ONE choice for every container of the user, kept as a Podman default (`containers.conf.d`), not a
# line in each app's env file. Podman's own `tz` sets the container's /etc/localtime (it works even in an image with no tzdata), and
# `env` sets `TZ` for the apps that read the variable. A container takes it at its next start. The env files follow too, so they never
# contradict the zone: saving a zone rewrites the `TZ=` line of every installed app that was FOLLOWING the zone (it carries the previous
# global zone, or the repository's default); an app that carries any other zone has one of its own and keeps it.
TZ_REPO_DEFAULT = "America/Sao_Paulo"      # what the `.env.example` files used to ship with, and what an old install still holds

# A global variable, as CasaOS has them (`TZ: $TZ`): an `.env.example` names `${TZ}` and the install writes the zone chosen in Settings (else
# the host's own) into the .env it creates. Only the zone: a PUID/PGID is an id INSIDE the container (the host user is root there, unless the
# unit asks for `UserNS=keep-id`), so it is a number the app's own example says, not something one global value could stand for.
GLOBAL_VARS = ("TZ",)
GLOBAL_VAR_REF = re.compile(r"\$\{(" + "|".join(GLOBAL_VARS) + r")\}")


def global_vars(home=None):
    """{name: value} of the global variables: TZ, the chosen zone, else the host's."""
    return {"TZ": saved_tz(home) or host_tz()}


def fill_global_vars(texto, home=None):
    """The text with each `${TZ}` replaced by its value."""
    valores = global_vars(home)
    return GLOBAL_VAR_REF.sub(lambda m: valores[m.group(1)], texto)
ZONEINFO = Path("/usr/share/zoneinfo")
TZ_NAME = re.compile(r"^[A-Za-z][A-Za-z0-9_+-]*(?:/[A-Za-z0-9_+-]+){0,2}$")
TZ_LINE = re.compile(r"^TZ=(.*)$", re.M)


def tz_file(home=None):
    return (home or Path.home()) / ".config/quadlet-homelab/tz"


def tz_conf(home=None):
    """The Podman drop-in that carries the zone: the default of every container this user runs."""
    return (home or Path.home()) / ".config/containers/containers.conf.d/50-qh-timezone.conf"


def tz_conf_text(zona):
    return ("# Written by qh (--set-tz, or Settings in the store). The time zone of every container of this user; remove the file to\n"
            "# go back to what each app's own .env says.\n"
            f'[containers]\ntz = "{zona}"\nenv = ["TZ={zona}"]\n')


def valid_tz(nome):
    """True for an IANA zone name (`America/Sao_Paulo`, `UTC`) that the host knows when it has a zone database."""
    if not isinstance(nome, str) or not TZ_NAME.match(nome):
        return False
    return not ZONEINFO.is_dir() or (ZONEINFO / nome).is_file()


def saved_tz(home=None):
    """The zone chosen for the apps, or None when none was (each app keeps what its `.env` says)."""
    f = tz_file(home)
    try:
        v = f.read_text().splitlines()[0].strip()
    except (OSError, IndexError):
        return None
    return v if valid_tz(v) else None


def save_tz(nome, home=None):
    """Save the zone (None drops the choice): the choice itself, and the Podman default that makes it reach every container."""
    f, c = tz_file(home), tz_conf(home)
    if nome is None:
        f.unlink(missing_ok=True)
        c.unlink(missing_ok=True)
        return f
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(nome + "\n")
    c.parent.mkdir(parents=True, exist_ok=True)
    c.write_text(tz_conf_text(nome))
    return f


def host_tz():
    """The host's own zone, from /etc/localtime, or "UTC" when it cannot be told."""
    try:
        alvo = os.readlink("/etc/localtime")
    except OSError:
        return "UTC"
    return alvo.split("zoneinfo/", 1)[1] if "zoneinfo/" in alvo else "UTC"


def sync_tz_envs(zona, anterior, home=None):
    """Put `zona` into the `TZ=` line of every installed app's env file that followed the zone before: [(app, file, was)].

    A line is following when it holds the previous global zone, the repository's old default, or the host's own zone (what a new install
    got while none was chosen). Any other value is a zone of that app's own, and stays."""
    seguem = {anterior, TZ_REPO_DEFAULT, host_tz()} - {None, zona}
    feitos = []
    for app, env, atual, _ in tz_targets(home):
        if atual in seguem:
            set_env_value(env, "TZ", zona)
            feitos.append((app, env, atual))
    return feitos


def tz_targets(home=None, apps=None):
    """[(app, env file, its zone, [units that read it])] for the installed apps whose env file has an active `TZ=` line."""
    saida = []
    for pasta in sorted(x.name for x in APPS.iterdir() if x.is_dir()) if apps is None else apps:
        s = Service(pasta, str(home) if home else None)
        if not s.installed():
            continue
        unidades = {}
        for u in s.units:
            if u.suffix != ".container" or not (s.unit_dest / u.name).exists() and not (s.unit_dest.parent / u.name).exists():
                continue
            env = s.env_file_for(u.stem)
            if env:
                unidades.setdefault(str(env), []).append(u.stem)
        for env, nomes in unidades.items():
            try:
                m = TZ_LINE.search(Path(env).read_text())
            except OSError:
                continue
            if m:
                saida.append((pasta, env, m.group(1).strip(), nomes))
    return saida


def access_file(home=None):
    return (home or Path.home()) / ".config/quadlet-homelab/access"


def saved_access(home=None):
    """The mode chosen once and followed from then on, or None if never set.

    The file's first line. The lines after it are the per-service exceptions
    (`app_accesses`), so a file written before they existed reads the same.
    """
    f = access_file(home)
    if not f.exists():
        return None
    linhas = f.read_text().splitlines()
    v = linhas[0].strip() if linhas else ""
    return v if v in ACCESS_MODES else None


def app_accesses(home=None):
    """{app: mode} — the services that do not follow the rule, one `app = mode` line each.

    An exception lives beside the rule and not only in the installed unit: the
    unit alone lost it, because the rule outranks what is installed and the
    next `qh --all --update` wrote the service back to the rule.
    """
    f = access_file(home)
    if not f.exists():
        return {}
    saida = {}
    for linha in f.read_text().splitlines()[1:]:
        app, sep, modo = linha.partition("=")
        if sep and modo.strip() in ACCESS_MODES:
            saida[app.strip()] = modo.strip()
    return saida


def _write_access(regra, excecoes, home):
    f = access_file(home)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text((regra or "") + "\n"
                 + "".join(f"{a} = {m}\n" for a, m in sorted(excecoes.items())))
    return f


def save_access(mode, home=None):
    return _write_access(mode, app_accesses(home), home)


def save_app_access(app, mode, home=None):
    """Sets one service's exception; `mode` None drops it, back to the rule."""
    excecoes = app_accesses(home)
    if mode:
        excecoes[app] = mode
    else:
        excecoes.pop(app, None)
    return _write_access(saved_access(home), excecoes, home)


def installed_access(path, source=None):
    """(mode, href_local) the unit on the host was installed with, or None.

    `unit_bytes` is a pure function of (source, mode, href_local), so the way
    to recover the settings is to render every combination and see which one
    produced these bytes — not to grep for the comments the render happens to
    leave behind. Those comments only appear on a unit that carries tsdproxy
    labels or a proxied port: 19 containers have neither and are byte-identical
    in all three modes, so grepping answered "both" for 14 of the 74 services
    however they were installed. Bare `qh` reported them as out of compliance
    for good, and offered an update that rewrote identical bytes. `--href-local`
    leaves no comment at all, so it was not representable either.

    Each half is None on its own when the renders disagree about it. A unit
    with no tsdproxy label and no proxied port — immich's Postgres, every
    toolbx — is byte-identical in all six combinations, so both halves come
    back None: the mode makes no difference to that file, and saying "both"
    was an answer the file never gave.
    """
    if not path.exists():
        return None
    if source is None:
        # Callers that have only the installed path: find the repository file
        # it came from, by name, which rule 1 makes unambiguous.
        hits = sorted(APPS.glob(f"*/{path.name}"))
        if not hits:
            return None
        source = hits[0]
    alvo = path.read_bytes()
    casam = [(modo, False) for modo in ACCESS_MODES if unit_bytes(source, modo, False) == alvo]
    if not casam:
        return None                      # edited by hand, or another version
    modos = {m for m, _ in casam}
    hrefs = {h for _, h in casam}
    return (modos.pop() if len(modos) == 1 else None,
            hrefs.pop() if len(hrefs) == 1 else None)


# Not a warning: an update that finds everything in place did its job. `run_one`
# checks for this one by identity, so being in sync does not exit non-zero — on
# `--all` that would be most of the list.
EM_DIA = "already up to date — nothing to change"
# Neither success worth a nudge nor a failure: `run_one` says so with this.
EM_SINCRONIA = 2


def unit_current(u, target, modo, href_local):
    """True when the host file AND the running container both match the repository.

    The file alone is not enough. Quadlet bakes the labels into the container
    at creation, so a unit already correct on disk can be backed by a container
    still running the previous ones — which is exactly how bazarr and jellyfin
    kept the old dashboard groups after their files had been updated. The
    container's creation time against the file's mtime settles it, and covers
    every other thing the unit feeds it (image, env, ports) for free.
    """
    if not target.exists() or unit_bytes(u, modo, href_local) != target.read_bytes():
        return False
    if u.suffix != ".container":
        return True
    criado = (run_read(["podman", "inspect", container_name(u),
                        "--format", "{{.Created.Unix}}"]) or "").strip()
    if not criado.isdigit():
        # Not running: let the restart bring it up rather than call it current.
        return False
    return int(criado) >= int(target.stat().st_mtime)


def unit_drift(u, target, modo, href_local):
    """The lines that differ between the installed unit and what would be written.

    `unit_current` already makes this exact comparison — the repository's file
    with the access rewrite applied, against the bytes on the host — and keeps
    only the boolean. What it throws away is the answer to the question worth
    asking before an overwrite: what of mine goes away? A `PublishPort`
    commented out by hand to keep a password vault off the LAN is one line
    here, and was nothing at all in a plan that only said `cp`.
    """
    if not target.exists():
        return []
    velho = target.read_bytes().decode("utf-8", "replace").splitlines()
    # Measured against the closest render, not just the one about to be written.
    # A switch of --access rewrites the tsdproxy labels by design: the anki unit
    # installed with --local and moved to the tailnet reported the five labels
    # the switch adds as the host's own lines, and closed a finished update
    # with "not done". The requested mode goes first, so a tie keeps it.
    combos = [(modo, href_local)] + [(m, h) for m in ACCESS_MODES
                                     for h in (False, True) if (m, h) != (modo, href_local)]
    return min((_drift(unit_bytes(u, m, h).decode("utf-8", "replace").splitlines(), velho)
                for m, h in combos), key=len)


def _drift(novo, velho):
    # Content, not position. Units are laid out by qhui.format_unit, and a
    # line that only moved to its block is not a line of yours that goes away:
    # a positional diff reported the whole vaultwarden unit as eight lines
    # "dropped" the day the layout came in, which trains people to skim past
    # the one warning that exists to catch a hand-commented PublishPort.
    fica = collections.Counter(l.rstrip() for l in novo if l.strip())
    tinha = collections.Counter(l.rstrip() for l in velho if l.strip())
    perde, ganha = tinha - fica, fica - tinha
    saida = []
    for linhas, sinal, conta in ((velho, "-", perde), (novo, "+", ganha)):
        for l in linhas:
            l = l.rstrip()
            if conta[l] > 0:
                saida.append(sinal + l)
                conta[l] -= 1
    return saida


def drift_warning(u, linhas, limite=10):
    """The drift as one warning: `-` is what the host loses, `+` what it gains."""
    perde = sum(1 for l in linhas if l.startswith("-"))
    cabeca = (f"{u.name}: the copy on the host differs — this rewrites it, "
              f"dropping {perde} line(s) of its own")
    corpo = [f"       {l}" for l in linhas[:limite]]
    if len(linhas) > limite:
        corpo.append(f"       … {len(linhas) - limite} more line(s)")
    return "\n".join([cabeca] + corpo)


def undo(restantes):
    """Runs the Recovery steps a failed plan never reached.

    Announced, because a service coming back up is not a detail the person
    reading a failure should have to assume. And each one is attempted even if
    the one before it also failed: they are independent units, and the point is
    to leave as little stopped as possible.
    """
    for desc, action in restantes:
        if not isinstance(action, Recovery):
            continue
        say(f"  {yellow('->')} {desc}  " + loc("(putting back what the failure stopped)"),
            file=sys.stderr)
        try:
            action()
        except Exception as e:                     # noqa: BLE001 - reported, not hidden
            say(f"     {red(loc('this one failed too:'))} {e}", file=sys.stderr)


class Recovery:
    """A step that has to run even when an earlier one failed.

    The stop that makes a backup cold is only worth it if the start is
    guaranteed. Without that, a typo in `--out` makes `tar` exit non-zero, the
    plan gives up at that step, and the service stays down until someone
    notices — the run having printed "backup ready". Marking the step is what
    lets the executor tell a step that undoes the damage from one that causes
    it, without reading the description back, which is how `classificar` gets
    the summary wrong.
    """

    def __init__(self, action):
        self.action = action

    def __call__(self):
        return self.action()


def restart_order(paths):
    """The folder's units, each after everything it declares Requires= on.

    Rule 8: restarting a dependency also restarts whoever requires it. Going
    main-first meant immich came up, was followed to healthy, and was then torn
    down twice more as Postgres and Redis restarted under it — the wait paid for
    nothing, and a sidecar that failed left the main unit stopped with nothing
    after it to bring it back.
    """
    nomes = {p.stem: p for p in paths if p.suffix == ".container"}
    precisa = {}
    for nome, caminho in nomes.items():
        texto = caminho.read_text()
        pedidos = set()
        for chave, valor in directives(texto):
            if chave in ("Requires", "Wants", "After"):
                pedidos |= {v.removesuffix(".service") for v in valor.split()}
        precisa[nome] = pedidos & set(nomes)
    saida, restantes = [], sorted(nomes)
    while restantes:
        prontos = [n for n in restantes if precisa[n] <= set(saida)]
        if not prontos:
            # A cycle: systemd would refuse it anyway, and guessing an order is
            # better than looping. Whatever is left goes in its declared order.
            saida += restantes
            break
        saida += prontos
        restantes = [n for n in restantes if n not in prontos]
    return saida


ROLLBACK_WAIT = 120      # seconds an updated service has to be healthy before the update is taken back


class UpdateRolledBack(OSError):
    """The new version did not come up and the previous one was put back: the run must still end in failure."""


def podman_engines():
    """The Podman engines the units of this user run in: the default one and each `GlobalArgs=` set an installed .container names
    (umbrel's engine of its own), as lists of arguments to put right after `podman`. A container is only in the engine it was made in."""
    achados = [[]]
    base = Path.home() / ".config/containers/systemd"
    runtime = os.environ.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}")
    for f in sorted(base.rglob("*.container")) if base.is_dir() else []:
        for linha in f.read_text().splitlines():
            if linha.startswith("GlobalArgs="):
                args = shlex.split(linha.partition("=")[2].replace("%h", str(Path.home())).replace("%t", runtime))
                if args not in achados:
                    achados.append(args)
    return achados


def podman_ps(*extra):
    """`podman ps` in every engine of the user, the lines together (None when the default engine is not there to answer)."""
    saidas = []
    for args in podman_engines():
        r = run_read(["podman", *args, "ps", *extra])
        if r is None and not args:
            return None
        saidas.append(r or "")
    return "".join(s if s.endswith("\n") or not s else s + "\n" for s in saidas)


def unit_health(unit, cname):
    """'healthy', 'unhealthy', 'running' (no healthcheck), 'starting', or 'down', for a unit and its container."""
    ativo = subprocess.run(["systemctl", "--user", "is-active", unit], capture_output=True, text=True).stdout.strip()
    if ativo in ("failed", "inactive", "deactivating"):
        return "down"
    if ativo == "activating":
        # `auto-restart` is a loop; a first start is just starting
        sub = subprocess.run(["systemctl", "--user", "show", "-p", "SubState", "--value", unit],
                             capture_output=True, text=True).stdout.strip()
        return "down" if sub == "auto-restart" else "starting"
    if not cname:
        return "running"
    st = (podman_ps("--filter", f"name=^{cname}$", "--format", "{{.Status}}") or "").strip()
    if "(starting)" in st:
        return "starting"
    return estado_do_container(st) if st else "down"


def wait_healthy(units, wait, sleep=time.sleep, now=time.monotonic, health=unit_health):
    """(True, "") when every (unit, container) came up healthy within `wait` seconds, else (False, reason).

    A unit with no healthcheck is taken as good once it has stayed active for a few seconds."""
    inicio = now()
    limite, quieto = inicio + wait, inicio + min(wait, 15)
    pendentes, ultimo = dict(units), inicio
    while pendentes:
        if now() - ultimo >= 10:                    # a long wait is not a hung script: say what it is waiting for
            ultimo = now()
            say(f"       … {', '.join(pendentes)}: " + loc("waiting for it to be healthy") + f" ({int(now() - inicio)}s / {wait}s)")
        for unit, cname in list(pendentes.items()):
            h = health(unit, cname)
            if h in ("down", "unhealthy"):
                return False, f"{unit} is {h}"
            if h == "healthy" or (h == "running" and now() >= quieto):
                del pendentes[unit]
        if not pendentes:
            return True, ""
        if now() >= limite:
            return False, f"{', '.join(pendentes)} not healthy after {wait}s"
        sleep(2)
    return True, ""


def snapshot_paths(s):
    """The files an update rewrites: the units, the version pin's drop-in, and any stray old copy."""
    dest = s.unit_dest
    caminhos = []
    for u in s.units:
        caminhos.append(dest / u.name)
        if u.suffix == ".container":
            caminhos.append(imagepin.dropin_path(dest / u.name))
            caminhos.append(options_dropin(dest / u.name))          # what the install options add: rewritten by an update, so it rolls back too
    return caminhos + list(s.strays())


def plan_update(s, access="tailnet", href_local=False, latest=False, major=False, rollback_wait=None):
    """Re-copies the units over the installed ones and restarts. Touches no
    data, env or secret.

    It is the `wget -O` over the top described in CLAUDE.md, turned into a
    script: a commit in the repository does not change the file already
    installed on the host.
    """
    steps, warnings = [], []
    velho = podman_too_old(s)
    if velho:
        return [], [loc("this service needs Podman") + f" {velho[0]}+, " + loc("the host has") + f" {velho[1]}: "
                    + loc("update Podman before installing")]
    dest = s.unit_dest
    if not s.installed():
        # No steps on purpose: copying the unit without creating the volumes
        # leaves a service systemd keeps restarting until it hits the start
        # limit, and `--all --update` would do that to every service you never
        # installed.
        return [], ["does not look installed — use the normal install"]

    modos = {u.name: effective_access(s, access, href_local, u)[0] for u in s.units}
    # href_local follows the same chain: without it an update reverted a link
    # deliberately pointed at the LAN, every time.
    href_local = effective_access(s, access, href_local)[1]
    # A customization is a drop-in beside the unit, so this update leaves it alone.
    # One that resets a list was written against the unit as it was, though, and
    # hides whatever the repository added to that list since — which is said here.
    instaladas = {x.name: x for x in s.installed()}
    for u in s.units:
        antiga = instaladas.get(u.name)
        texto = overrides.read_override(antiga) if antiga else None
        if texto is None or u.suffix != ".container":
            continue
        novo = overrides.base_of(unit_bytes(u, modos[u.name], href_local).decode())
        gravado = overrides.recorded_base(texto)
        warnings.append(f"{u.stem}: " + (
            "its customization was written against an older version of the unit — "
            "review it in the store (Customize)"
            if gravado and gravado != overrides.base_hash(novo)
            else "keeps its customization (50-store.conf)"))
    # The version-bump path: a changed tag means a new image, which is exactly
    # the download worth watching. Read before the skip, since a moving tag is
    # reason enough to go on even with every file already in place.
    pins, sem_versao = image_pins(s, latest=latest, major=major)
    if sem_versao:
        return [], [loc("could not find the version to pin: ") + "; ".join(sem_versao)]
    pulls = pull_steps(s, pins)
    gravar = pin_steps(s, pins)
    sobras = [n for n in sorted(manifest.option_units(s.manifest) - {u.stem for u in s.units if u.suffix == ".container"}) if (dest / f"{n}.container").exists()]
    if not pulls and not gravar and not s.strays() and not managed_changed(s) and not sobras and not env_moved_steps(s) and not tighten_env_steps(s) and not userns_steps(s, dest) and all(
            unit_current(u, dest / u.name, modos[u.name], href_local) for u in s.units):
        return [], [EM_DIA] + pin_warnings(pins)

    steps.append((f"mkdir -p {dest}", lambda: dest.mkdir(parents=True, exist_ok=True)))
    espera = ROLLBACK_WAIT if rollback_wait is None else rollback_wait
    anterior = {}
    if espera > 0:
        steps.append(("keep the current units and version pin (to roll back to)",
                      lambda: anterior.update({p: (p.read_bytes() if p.is_file() else None) for p in snapshot_paths(s)})))

    # Rule 6 applies to an update too. `plan_install` creates every `Volume=`
    # path; this one created only the systemd directory, so a bump that adds a
    # volume copied the unit and then died at the restart with podman's
    # `statfs ...: no such file or directory`. Only what is missing: naming
    # sixty directories that already exist on every weekly update is noise.
    for path, is_file in s.volumes():
        if is_file is None:
            # A ${VAR} path too: skipping it made the update that fixed an unset
            # MEDIA_DATA_DIR restart downtify into a downloads/
            # folder nobody had created — the same statfs, one step later.
            real = resolve_vars(path)
            if real is not None and not Path(real).exists():
                steps.append((f"mkdir -p {real}  ({path})",
                              lambda d=Path(real): d.mkdir(parents=True, exist_ok=True)))
            continue
        d = Path(path).parent if is_file else Path(path)
        if not d.exists():
            steps.append((f"mkdir -p {d}  (new in this version)",
                          lambda d=d: d.mkdir(parents=True, exist_ok=True)))

    # A [config] file the new version mounts and this host has never had: the
    # unit would point at nothing and the container fail at start. Postiz's
    # nginx.conf is the case. Created, never overwritten — these files became the
    # user's after the first install — and owned by the unit's `User=`, because
    # `write_example` writes them 0600 and that user is not the one who owns it.
    donos = {str(d): u for d, u in s.chowns()}
    for ex, target in s.examples():
        if target is None or target not in s.config_dests() or Path(target).exists():
            continue
        uid = donos.get(str(target))
        steps.append((f"cp {rel_root(ex)} -> {target}  (new in this version)"
                      + (f", chown {uid}:{uid}" if uid else ""),
                      lambda ex=ex, target=Path(target), uid=uid: novo_config(ex, target, uid)))

    steps.extend(managed_steps(s))

    # A secret the new version brings (the unit now asks for one the host never had) and that has a recipe that makes itself: the restart
    # would fail on a missing secret, so it is made here, never recreated when it exists. A `manual` one is left to the person,
    # unless it is optional (`ask.default`): then it takes what the `.env` had.
    recipes = dict(s.ini.items("secrets")) if s.ini.has_section("secrets") else {}
    for name in s.secrets():
        r = recipes.get(name)
        if r and not r.startswith("manual") and not secret_exists(name):
            steps.append((f"podman secret create {name}  ({r})  (new in this version)",
                          lambda name=name, r=r: create_secret(s, name, r)))
        elif r and secret_default(s, name) is not None and not secret_exists(name):
            steps.append((f"podman secret create {name}  (new in this version: the value in the .env, or the default)",
                          lambda name=name: adopt_secret(s, name)))

    # An optional unit the install options now leave out (live co-editing turned off, say) and that an earlier install put on the host: it is
    # stopped and its files removed, or it would go on running beside an app that was told not to have it. Its data stays where it is.
    for nome in sobras:
        velho = dest / f"{nome}.container"
        steps.append((f"systemctl --user stop {nome}  (turned off by the install options)",
                      lambda nome=nome: run_lenient(["systemctl", "--user", "stop", nome])))
        steps.append((f"rm {velho}  (turned off by the install options)",
                      lambda velho=velho: (velho.unlink(), shutil.rmtree(velho.with_name(velho.name + ".d"), ignore_errors=True))))

    # And the chown, for the same reason — but only where it changed. `chown -R`
    # on immich's library every week would cost minutes for nothing, so this
    # compares the installed unit's `User=` against the one about to be written.
    for u in s.units:
        if u.suffix != ".container":
            continue
        antigo = dest / u.name
        if not antigo.exists():
            continue
        def user_de(texto):
            return next((v.split(":")[0] for k, v in directives(texto) if k == "User"), None)
        if user_de(antigo.read_text()) == user_de(u.read_text()):
            continue
        um = Service(s.name, s.home, u.stem)
        for diretorio, uid in um.chowns():
            steps.append((f"podman unshare chown -R {uid}:{uid} {diretorio}  "
                          f"(User= changed in this version)",
                          lambda d=diretorio, x=uid: run(["podman", "unshare", "chown",
                                                          "-R", f"{x}:{x}", d])))
    # the other way: a unit that went from User=N to UserNS=keep-id takes its folders back from the subordinate uid
    steps.extend(reown_steps(s))
    # a variable the unit used to carry inline and the env file carries now
    steps.extend(env_moved_steps(s))
    steps.extend(tighten_env_steps(s))

    # Before writing: a copy left at the old address would go on defining the
    # same unit, and copying over one of the two does not settle which wins.
    for velha in s.strays():
        steps.append((f"rm {velha}  (old copy, same unit)",
                      lambda velha=velha: velha.unlink()))
    for u in s.units:
        target = dest / u.name
        modo = modos[u.name]
        # Said before the copy, because after it there is nothing left to read —
        # and read from wherever the file actually is. On the flat-to-subfolder
        # migration `target` does not exist yet, so the comparison came back
        # empty and the line someone had edited by hand went out with the stray
        # removal, silently. That is the loss this warning exists to prevent.
        atual = target if target.exists() else next(
            (v for v in s.strays() if v.name == u.name), target)
        drift = unit_drift(u, atual, modo, href_local)
        if drift:
            warnings.append(drift_warning(u, drift))
        steps.append((f"cp {shown(u)} -> {target}  (--access {modo})",
                      lambda u=u, target=target, modo=modo:
                          write_unit(u, target, modo, href_local)))
    steps.extend(gravar)
    # What the chosen install options add to the main unit (the image variant, env, the units it needs) follows the repository's unit:
    # a new tag has to reach the drop-in too, or the unit goes on running the old image under it.
    steps.extend(userns_steps(s, dest))
    steps.extend(option_steps(s, dest, warnings))
    steps.extend(option_env_steps(s))
    steps.extend(pulls)
    warnings.extend(pin_warnings(pins))
    steps.append(("systemctl --user daemon-reload",
                  lambda: run(["systemctl", "--user", "daemon-reload"])))
    # Every unit, not just the main one. A sidecar nothing declares as a
    # dependency — beszel's agent, authentik's worker, immich's ML — would be
    # copied and then never started, sitting installed with an empty journal
    # until the next login. Restarting the main one alone hid three of them.
    targets = restart_order(s.units)
    paths = {u.stem: u for u in s.units if u.suffix == ".container"}
    reiniciadas = []                      # (unit, container) of what this update restarts
    desfeito = []

    def voltar(motivo):
        """Puts the previous units and pin back, reloads, restarts them, and ends the run as a failure."""
        if desfeito or not anterior:
            raise UpdateRolledBack(motivo)
        desfeito.append(1)
        say(f"\n{red('!!')} {motivo} — " + loc("rolling back to the version that was running"))
        for p, dados in anterior.items():
            if dados is None:
                if p.exists():
                    p.unlink()
                    try:
                        p.parent.rmdir() if p.parent.name.endswith(".d") else None
                    except OSError:
                        pass
            else:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(dados)
        run_lenient(["systemctl", "--user", "daemon-reload"])
        for unit, _ in reiniciadas:
            run_lenient(["systemctl", "--user", "reset-failed", unit])
            run_lenient(["systemctl", "--user", "restart", unit])
        say(f"{yellow('[rolled back]')} " + loc("the previous version is back: ") + ", ".join(u for u, _ in reiniciadas))
        raise UpdateRolledBack(f"{motivo}; " + loc("rolled back to the previous version"))

    def reinicia(unit, cname):
        reiniciadas.append((unit, container_name(paths[unit]) if unit in paths else None))
        try:
            restart_unit(unit, cname)
        except subprocess.CalledProcessError as e:
            ultima = ((e.stderr or "").strip().splitlines() or [""])[-1]
            voltar(f"{unit} did not start" + (f": {ultima}" if ultima else ""))

    for unit in targets:
        path = paths.get(unit)
        cname = container_name(path) if path and waits_for_health(path, s) else None
        mark = "  (follows the log while it starts)" if cname else ""
        if unit_masked(s.home, unit):
            steps.append(skipped_restart(unit))
            continue
        for b in build_services(path) if path else []:
            steps.append((f"systemctl --user restart {b}  (builds the image: it can take minutes)",
                          lambda b=b: run(["systemctl", "--user", "restart", b])))
        steps.append((f"systemctl --user restart {unit}{mark}",
                      lambda unit=unit, cname=cname: reinicia(unit, cname)))
    if espera > 0 and any(not unit_masked(s.home, u) for u in targets):
        def confere():
            if SANDBOX:
                say(f"       (sandbox, not checked: health of {', '.join(u for u, _ in reiniciadas)})")
                return
            ok, motivo = wait_healthy(reiniciadas, espera)
            if not ok:
                voltar(motivo)
        steps.append((f"wait until it is healthy (up to {espera}s), or put the previous version back", confere))
    return steps, warnings


def backup_excludes(s):
    """Patterns from `[backup] exclude`, one per line: what a backup leaves out because it rebuilds itself.

    The same key zerobyte's jobs read. For `tar` each is a pattern that matches at any depth,
    so give enough of the path to be unambiguous (`upload/thumbs`, not `thumbs`)."""
    bruto = s.ini.get("backup", "exclude", fallback="") if s.ini.has_section("backup") else ""
    return [l.strip() for l in bruto.splitlines() if l.strip()]


def matches_exclude(rel, patterns):
    """Whether tar's --exclude would skip `rel` (a path under the archive root): any trailing run of components."""
    import fnmatch
    partes = Path(rel).parts
    return any(fnmatch.fnmatchcase("/".join(partes[i:]), p) for p in patterns for i in range(len(partes)))


def excluded_report(base, targets, patterns):
    """[(relative path, bytes or None)] for what the patterns would leave out of the archive.

    A directory is counted whole and not entered again. None is a size this user cannot read —
    a volume owned by a service's own uid — and it is shown as unknown, not as zero."""
    achados = []
    for alvo in targets:
        pilha = [Path(alvo)]
        while pilha:
            rel = pilha.pop()
            caminho = base / rel
            if matches_exclude(rel, patterns):
                achados.append((str(rel), tree_bytes(caminho)))
                continue
            try:
                if caminho.is_dir() and not caminho.is_symlink():
                    pilha.extend(rel / e.name for e in os.scandir(caminho))
            except OSError:
                pass
    return sorted(achados)


def tree_bytes(caminho):
    """Total size of a file or directory tree; None when part of it cannot be read."""
    total, legivel = 0, True
    pilha = [caminho]
    while pilha:
        p = pilha.pop()
        try:
            if p.is_symlink():
                continue
            if p.is_dir():
                pilha.extend(Path(e.path) for e in os.scandir(p))
            else:
                total += p.stat().st_size
        except OSError:
            legivel = False
    return total if legivel else None


def data_bytes(caminho):
    """The size of a data folder, also when part of it belongs to another uid (a database's folder is owned by the container's user, and
    this user cannot list it): `podman unshare du`, which reads it as that owner. None when even that cannot say."""
    n = tree_bytes(caminho)
    if n is not None or SANDBOX:
        return n
    try:
        r = subprocess.run(["podman", "unshare", "du", "-sb", "--", str(caminho)], capture_output=True, text=True, timeout=600)
        return int(r.stdout.split()[0]) if r.returncode == 0 else None
    except (OSError, ValueError, IndexError, subprocess.SubprocessError):
        return None


def human_bytes(n):
    for unidade in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unidade == "TB":
            return f"{n:.0f} {unidade}" if unidade == "B" else f"{n:.1f} {unidade}"
        n /= 1024


def plan_backup(s, destination):
    """Cold backup of the data: stops the service, packs it, brings it back.

    Cold on purpose. Copying SQLite or Postgres while the process is writing is
    the classic recipe for an archive that only reveals itself as corrupt when
    you try to restore it — the same warning the zerobyte README makes.

    It complements [zerobyte](apps/zerobyte), it does not replace it: that one
    is the scheduled, encrypted backup, this one is the "before bumping the
    version" backup.
    """
    steps, warnings = [], []
    base = s.home / ".config/containers"
    targets = []                                # relative to ~/.config/containers

    # With one unit picked, only what is that unit's own — the same rule that
    # decides what --remove --purge may delete. Anything a sibling also uses
    # stays out, so restoring one unit can never rewrite another one's data.
    proprios = s.exclusive_volumes()
    for root in (proprios if proprios is not None else s.volume_roots()):
        rel = sob_base(root, base) if Path(root).exists() else None
        if rel:
            targets.append(rel)
        elif Path(root).exists():
            warnings.append(f"{root} is outside {base} — not in the archive")
    if not targets:
        warnings.append("no volume found — has the service been installed?")

    # Secrets and .env are tiny and they are what makes the backup restorable:
    # without them the data comes back, but the service does not start.
    if proprios is None:
        source = base / "secrets" / s.name
        if source.exists():
            targets.append(str(source.relative_to(base)))
    else:
        for f in s.secret_files():
            if f.exists():
                targets.append(str(f.relative_to(base)))
    envs = s.exclusive_envs() if proprios is not None else s.env_files()
    for e in envs:
        rel = sob_base(e, base) if Path(e).exists() else None
        if rel:
            targets.append(rel)
        elif Path(e).exists():
            warnings.append(f"{e} is outside {base} — not in the archive")
    if proprios is not None and not s.exclusive_envs() and s.env_files():
        warnings.append("the folder's shared .env is not in the archive — it belongs "
                        "to the other units too")

    if not targets:
        return steps, warnings

    stamp = time.strftime("%Y%m%d-%H%M%S")
    archive = Path(destination).expanduser().resolve() / f"{s.only or s.name}-{stamp}.tar.gz"
    units = service_units(s)

    # Before stopping anything: a destination that does not exist makes tar exit
    # non-zero, and the service was already down by then.
    # The archive holds the data AND the app's secrets and env file: for this user only (a folder made here is 0700, the file 0600).
    steps.append((f"mkdir -p {archive.parent}",
                  lambda: archive.parent.mkdir(parents=True, exist_ok=True, mode=0o700)))
    steps.append((f"systemctl --user stop {' '.join(units)}",
                  lambda: run_lenient(["systemctl", "--user", "stop", *units])))
    excl = backup_excludes(s)
    fora = excluded_report(base, targets, excl) if excl else []
    if excl:
        soma = sum(b for _, b in fora if b is not None)
        desconhecidos = any(b is None for _, b in fora)
        if fora:
            warnings.append(loc("the backup leaves out") + f" {'≥ ' if desconhecidos else ''}{human_bytes(soma)}: "
                            + ", ".join(f"{r} ({human_bytes(b) if b is not None else '?'})" for r, b in fora[:6])
                            + (f" (+{len(fora) - 6})" if len(fora) > 6 else "")
                            + " — " + loc("they rebuild themselves; the restore recreates the empty folders"))
        else:
            warnings.append(loc("[backup] exclude matches nothing here:") + " " + ", ".join(excl))
    skip = [f"--exclude={p}" for p in excl]
    steps.append((f"tar czf {archive}\n         from {base}: {' '.join(targets)}"
                  + (f"\n         without: {' '.join(excl)}" if excl else ""),
                  lambda: tar_cmd("czf", str(archive), *skip, "-C", str(base), *targets)))
    steps.append((f"chmod 600 {archive}  (it holds the secrets: for this user only)", lambda: archive.chmod(0o600)))
    main = s.main_unit()
    restart = [main.stem] if main else units
    for unit in restart:
        steps.append((f"systemctl --user start {unit}",
                      Recovery(lambda unit=unit:
                               run_lenient(["systemctl", "--user", "start", unit]))))
    warnings.append(f"to restore: tar xzf {archive.name} -C {base}")
    return steps, warnings


BACKUP_FIRST_DIR = "~/.local/share/qh-backups"
BACKUP_FIRST_MAX = 1 << 30      # an update that has to copy more than this first is asked for by hand (--backup)
BACKUP_FIRST_KEEP = 2           # copies of each app kept in BACKUP_FIRST_DIR; a folder someone chose is never pruned


def old_backups(folder, name, keep):
    """The archives of `name` in `folder` beyond the newest `keep`, oldest first.

    The whole name is matched, stamp included: `actual` must not take the copies of `actual-budget`, and a file the person
    renamed to keep is left alone."""
    padrao = re.compile(re.escape(name) + r"-\d{8}-\d{6}\.tar\.gz")
    meus = sorted(f for f in Path(folder).glob("*.tar.gz") if padrao.fullmatch(f.name) and f.is_file() and not f.is_symlink())
    return meus[:-keep] if keep else meus


def prune_backups(folder, name, keep=BACKUP_FIRST_KEEP):
    for f in old_backups(folder, name, keep):
        f.unlink(missing_ok=True)
        say(f"  {loc('old backup removed:')} {f.name}")


def plan_backup_first(s, destination):
    """The cold backup `--update --backup-first` takes before touching anything, as (steps, warnings).

    A rollback puts the units and the version back, not the data: a new version that migrates the database and then
    fails leaves a database the old one cannot read. This is the copy that covers that. Above BACKUP_FIRST_MAX it is
    skipped with a warning, so a weekly update of a photo library does not pack a terabyte each time.
    """
    proprios = s.exclusive_volumes()
    raizes = proprios if proprios is not None else s.volume_roots()
    total, sem_medida = 0, []
    for r in raizes:
        if not Path(r).exists():
            continue
        n = data_bytes(Path(r))
        if n is None:
            sem_medida.append(Path(r).name)
        else:
            total += n
    # A folder this user cannot even list is a database's: exactly the data that needs the copy. The size not being known is a reason to
    # say so, never to skip it silently (it used to: the sum came out 0 and nothing was planned, no warning).
    if not total and not sem_medida:
        return [], []
    if total > BACKUP_FIRST_MAX:
        return [], [f"no backup before the update: the data is {'at least ' if sem_medida else ''}{human_bytes(total)} (over {human_bytes(BACKUP_FIRST_MAX)}); "
                    f"take one with --backup if you want it"]
    steps, warnings = plan_backup(s, destination)
    pasta = Path(destination).expanduser()
    if steps and pasta.resolve() == Path(BACKUP_FIRST_DIR).expanduser().resolve():
        # Planned right after the new archive is written and closed to others, so a tar that fails removes nothing.
        nome = s.only or s.name
        sobra = old_backups(pasta, nome, BACKUP_FIRST_KEEP - 1)      # the one about to be written counts
        if sobra:
            i = next(n for n, (d, _) in enumerate(steps) if d.startswith("chmod 600")) + 1
            steps.insert(i, (f"rm {' '.join(f.name for f in sobra)}  (older backups of this app: the newest {BACKUP_FIRST_KEEP} are kept)",
                             lambda: prune_backups(pasta, nome)))
    tamanho = human_bytes(total) if not sem_medida else (f"at least {human_bytes(total)}, " if total else "") + f"size of {', '.join(sem_medida)} not measured"
    return steps, ([f"backup before the update ({tamanho}), in {Path(destination).expanduser()}"] + warnings) if steps else warnings


def backup_first_default(a):
    """Where `--update` takes the backup first: what was asked for, else the default folder on a real host. Never under `--prefix` (a sandbox
    must not write into the real home), and never when `--no-backup-first` says so."""
    if a.update and not a.prefix and a.backup_first is None and not a.no_backup_first:
        return BACKUP_FIRST_DIR
    return a.backup_first


def swap_in(origem, destino):
    """Puts an extracted path in place of the live one, deleting it only now.

    The delete and the move are one step on purpose: between them is the window
    where the service has neither, and a plan that failed in that window is the
    thing this whole reordering exists to avoid.
    """
    if not origem.exists():
        return
    if destino.exists():
        _rmtree(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    origem.rename(destino)


def sob_base(caminho, base):
    """`caminho` relative to `base`, or None when it is not under it at all.

    `relative_to` raises for a path outside the tree, at plan time, where the
    step loop's handler cannot reach it — it would come out as a traceback.
    Every `EnvironmentFile=` in the repository sits under
    `~/.config/containers/env/`, so this guards a shape that does not exist
    yet rather than fixing one that does.
    """
    try:
        return str(Path(caminho).relative_to(base))
    except ValueError:
        return None


def pertence(nome, raizes):
    """Whether an archive entry sits at or under one of the service's paths.

    Compared whole, and with the separator: `volumes/traccar-evil` is not under
    `volumes/traccar`, which a bare startswith would have accepted.
    """
    nome = nome.rstrip("/")
    return any(nome == r or nome.startswith(r + "/") for r in raizes)


def plan_restore(s, archive):
    """Restores a .tar.gz produced by --backup, over what exists today.

    It first checks that the archive belongs to THIS service: restoring the
    homebox backup on top of traccar would wipe out both at once.
    """
    steps, warnings = [], []
    base = s.home / ".config/containers"
    tgz = Path(archive).expanduser().resolve()
    if not tgz.is_file():
        return steps, [f"could not find the file {tgz}"]

    import tarfile
    try:
        with tarfile.open(tgz) as t:
            inside = t.getnames()
    # EOFError, not TarError, is what a truncated gzip raises — the failure a
    # half-copied archive actually produces — and it came out as a traceback.
    except (tarfile.TarError, OSError, EOFError) as e:
        return steps, [f"{tgz.name} is not a readable tar.gz: {e}"]

    proprios = s.exclusive_volumes()
    raizes = proprios if proprios is not None else s.volume_roots()
    expected = [r for r in (sob_base(x, base) for x in raizes) if r]
    expected.append(f"secrets/{s.name}")
    expected += [r for r in
                 (sob_base(e, base) for e in
                  (s.exclusive_envs() if proprios is not None else s.env_files())) if r]
    # EVERY entry has to be this service's, not at least one. The old test cut
    # each name to two components before comparing against full-depth expected
    # paths, so a per-unit backup — `volumes/vm/qemu/storage` — never
    # matched and the tool refused the archive it had just written. And "at
    # least one" is not containment: an archive with one matching directory
    # licensed the rest of the tar, which is extracted into the directory that
    # holds every service's units, secrets and volumes.
    estranhos = sorted({n for n in inside if not pertence(n, expected)})
    if estranhos:
        return steps, [f"{tgz.name} carries paths that are not {s.name}'s: "
                       + ", ".join(estranhos[:3])
                       + (f" (+{len(estranhos) - 3})" if len(estranhos) > 3 else "")]

    # Restoring does not install: without the unit in place, tar would have
    # nowhere to extract to and start would not find the service. Failing here,
    # with the command that fixes it, beats a "tar: Error is not recoverable"
    # halfway through.
    if not any((s.unit_dest / u.name).exists() for u in s.units):
        return steps, [f"{s.name} is not installed — run this first: "
                       f"python3 install.py {s.name} --apply"]

    units = service_units(s)
    steps.append((f"systemctl --user stop {' '.join(units)}",
                  lambda: run_lenient(["systemctl", "--user", "stop", *units])))

    # Clear before extracting, otherwise "restore" becomes a merge: `tar x`
    # overwrites what is in the archive and leaves the rest. With SQLite that
    # corrupts — a -wal from the current state on top of an old .db is exactly
    # the bad scenario. Only the roots the archive actually carries, so a
    # partial backup does not delete what it cannot put back.
    # Extract first, swap second. The old order deleted the volume and then ran
    # tar, so an archive tar refuses mid-stream — a malformed member, a full
    # disk — left the data gone and nothing put back. Extracting into a
    # temporary directory costs one copy and makes the failure harmless.
    temporario = base / f".qh-restore-{time.strftime('%Y%m%d-%H%M%S')}"
    steps.append((f"mkdir -p {temporario}",
                  lambda: temporario.mkdir(parents=True, exist_ok=True)))
    # unshare in both directions: as namespace-root, tar recreates the owner
    # recorded in the archive — without it, the volume of a service with User=
    # comes back wrong.
    steps.append((f"tar xzf {tgz.name} -C {temporario}   ({len(inside)} entries)",
                  rotulado(None, lambda: tar_cmd("xzf", str(tgz), "-C", str(temporario)))))

    restored = []
    for alvo in expected:
        if not any(pertence(n, [alvo]) for n in inside):
            continue
        destino = base / alvo
        if str(destino).startswith(str(base / "volumes") + "/"):
            restored.append(str(destino))
        steps.append((f"{destino}  <- swap in what was extracted",
                      rotulado("data restored",
                               lambda a=alvo: swap_in(temporario / a, base / a))))
    steps.append((f"rm -rf {temporario}",
                  rotulado(None, Recovery(lambda: _rmtree(temporario)))))
    # An archive that left folders out (`[backup] exclude`) comes back without them, and a bind
    # mount of a directory that does not exist fails the start (conventions, rule 6).
    if restored:
        faltam = [Path(p) for p, arq in s.volumes() if not arq and str(p).startswith(str(base / "volumes") + "/")]
        if faltam:
            steps.append(("mkdir -p the volume folders the swap left out",
                          lambda faltam=faltam: [p.mkdir(parents=True, exist_ok=True) for p in faltam]))
    # Per unit, like the install: one unit's User= must not chown a sibling's
    # directory. Only what the archive carries — a chown on a path that was not
    # extracted fails, and run() uses check=True, which would abort the plan
    # with the service stopped and never restarted.
    for diretorio, uid in s.chowns():
        if any(str(diretorio).startswith(str(r)) for r in restored):
            steps.append((f"podman unshare chown -R {uid}:{uid} {diretorio}   "
                          f"(a backup from another machine carries another subuid)",
                          lambda d=diretorio, u=uid: run(["podman", "unshare", "chown",
                                                          "-R", f"{u}:{u}", d])))
    steps.extend(reown_steps(s, restored))
    # The tar carries the secret's FILE, but what the service reads is the
    # podman secret — and that one disappears on --remove --purge, or never
    # existed on a fresh machine. Without recreating it, Quadlet cannot resolve
    # Secret= and the unit does not start.
    for name in s.secrets():
        source = base / "secrets" / s.name / (name.removeprefix(s.name + "-") + ".txt")
        rel = str(source.relative_to(base))
        if rel not in inside:
            # Silence here is how a restore comes back with the data and a unit
            # that cannot start: Quadlet fails to resolve Secret= and the only
            # message is `no such secret`, which does not mention the archive.
            # Naming the files the archive DOES carry is what closes the gap —
            # a secret saved by hand under another name (admin-token-hash.txt
            # for admin-token) is the case that produced this.
            pasta = f"secrets/{s.name}/"
            tem = sorted(Path(n).name for n in inside
                         if n.startswith(pasta) and not n.endswith("/"))
            warnings.append(
                f"secret {name}: the archive has no {Path(rel).name} — "
                + (f"it carries {', '.join(tem)}; create it by hand from the right one "
                   f"(podman secret create {name} <file>)" if tem
                   else "it carries no secret file at all, so recreate it with "
                        f"`qh {s.name} --reinstall --apply`"))
            continue
        steps.append((f"podman secret create {name}  (from the restored file)",
                      lambda name=name, source=source: recreate_secret(name, source)))

    main = s.main_unit()
    for unit in ([main.stem] if main else units):
        steps.append((f"systemctl --user start {unit}",
                      Recovery(lambda unit=unit:
                               run_lenient(["systemctl", "--user", "start", unit]))))
    return steps, warnings


def recreate_secret(name, source):
    if secret_exists(name):
        run([*secret_podman(name), "secret", "rm", name])
    run([*secret_podman(name), "secret", "create", name, str(source)])


def tailnet_token(home):
    """The API access token the cleanup uses (`QH_TAILSCALE_API_KEY`, else the Podman secret `tailscale-api-key`; in a sandbox, its file), or None."""
    if os.environ.get("QH_TAILSCALE_API_KEY"):
        return os.environ["QH_TAILSCALE_API_KEY"].strip() or None
    arquivo = Path(home) / ".config/containers/secrets/tailnet/api-key.txt"
    if SANDBOX:
        return arquivo.read_text().strip() or None if arquivo.is_file() else None
    return (read_secret(tailnetapi.SECRET).strip() or None) if secret_exists(tailnetapi.SECRET) else None


def unit_node_names(files):
    """The tailnet node names (`Label=tsdproxy.name=`) the unit files ask for."""
    return sorted({n for n in (tsdproxy_name(f) for f in files if Path(f).is_file()) if n})


def installed_node_names(home):
    """The node names of every installed app: the ones the cleanup must never touch."""
    raiz = Path(home) / ".config/containers/systemd"
    return unit_node_names(sorted(raiz.glob("**/*.container")) if raiz.is_dir() else [])


def web_node_names(home):
    """The installed apps' nodes that serve HTTPS: a `443/https` port, or no port label at all (tsdproxy detects it)."""
    raiz = Path(home) / ".config/containers/systemd"
    nomes = set()
    for f in raiz.glob("**/*.container") if raiz.is_dir() else []:
        portas = [v for k, v in directives_of(f) if k == "Label" and v.strip('"').startswith("tsdproxy.port.")]
        if tsdproxy_name(f) and (not portas or any("=443/https" in v for v in portas)):
            nomes.add(tsdproxy_name(f))
    return nomes


def remove_nodes(home, names, token):
    """Takes the app's nodes off the tailnet through the API. tsdproxy lets go of a node a few seconds after its container stops, and only an
    offline node is deleted, so this waits for that (up to QH_TAILNET_WAIT seconds). Never fails the removal: a problem is said and the
    node is left for the admin."""
    tag = network.load(home)["api_tag"]
    fim = time.monotonic() + float(os.environ.get("QH_TAILNET_WAIT", "24"))
    while True:
        try:
            devs = tailnetapi.devices(token)
        except tailnetapi.ApiError as e:
            say(f"  {yellow('!')}  tailnet: {e}; the node stays: remove it in the Tailscale admin")
            return
        apagar, ficam = tailnetapi.plan_app_nodes(devs, names, tag)
        if not any("still online" in why for _, why in ficam) or time.monotonic() >= fim:
            break
        time.sleep(4)
    for d in apagar:
        try:
            tailnetapi.delete(token, d.get("id"))
            say(f"  {green('->')} the node {tailnetapi.short(d)} is off the tailnet")
        except tailnetapi.ApiError as e:
            say(f"  {yellow('!')}  tailnet: {tailnetapi.short(d)} could not be deleted: {e}")
    for d, why in ficam:
        say(f"  {yellow('!')}  tailnet: {tailnetapi.short(d)} stays: {why}")
    if not apagar and not ficam:
        say(f"  tailnet: no node named {', '.join(names)} (already gone)")


def plan_remove(s, purge):
    """Stops, removes the units and (only with --purge) deletes volumes and secrets."""
    steps, warnings = [], []
    units = service_units(s)
    # A mask left behind would make the next install of this name fail to start.
    if any(unit_masked(s.home, u) for u in units):
        steps.append((f"systemctl --user unmask {' '.join(units)}  (it was stopped on purpose)",
                      lambda: unmask_units(s.home, units)))
    nos = unit_node_names([s.unit_dest / u.name for u in s.units if u.suffix == ".container"] + [u for u in s.units if u.suffix == ".container"])
    steps.append((f"systemctl --user stop {' '.join(units)}",
                  lambda: run_lenient(["systemctl", "--user", "stop", *units])))
    # reset-failed: without it the 'failed' state stays dangling after the unit
    # is gone (a trap documented in CLAUDE.md).
    steps.append((f"systemctl --user reset-failed {' '.join(units)}",
                  lambda: run_lenient(["systemctl", "--user", "reset-failed", *units])))
    dest = s.unit_dest
    # Only when the whole folder is being removed: with one unit picked, its
    # eleven siblings live in that same directory.
    if not s.only and dest.name == s.name and dest.is_dir():
        steps.append((f"rm -rf {dest}",
                      rotulado("units removed", lambda: _rmtree(dest))))
        # Apps installed without tsdproxy (or left behind by its removal) still join its network.
        raiz = s.home / ".config/containers/systemd"
        if s.name == PROXY_NETWORK[0] and any(dest not in p.parents and f"Network={PROXY_NETWORK[1]}" in p.read_text()
                                              for p in raiz.glob("**/*.container")):
            steps.append(proxy_network_step(s.home))
    else:
        for u in s.units:
            # Service.units keeps the .network files when a unit is picked,
            # because installing that unit needs them. Removing it does not:
            # the siblings still carry `Network=`, and Quadlet generates
            # nothing for a unit whose network file is gone — they keep running
            # and never come back, with `systemctl start` naming no file.
            if s.only and u.suffix in (".network", ".build"):
                continue
            target = dest / u.name
            if target.exists():
                steps.append((f"rm {target}",
                              rotulado("units removed",
                                       lambda target=target: target.unlink())))
                if overrides.read_override(target) is not None:
                    steps.append((f"rm {overrides.dropin_path(target)}  (your customization)",
                                  rotulado("units removed",
                                           lambda target=target: overrides.remove_override(target))))
    if s.manifest.get("options") and not s.only and saved_options(s.home, s.name):
        steps.append(("forget the chosen install options",
                      lambda: save_options(s.home, s.name, None)))
    for u in s.units:
        if u.suffix == ".container" and imagepin.read_pin(dest / u.name) is not None and (s.only or dest.name != s.name or not dest.is_dir()):
            steps.append((f"rm {imagepin.dropin_path(dest / u.name)}  (the version it was pinned to)",
                          rotulado("units removed", lambda alvo=dest / u.name: imagepin.remove_pin(alvo))))
    # The copy at the other address defines the same unit. plan_install and
    # plan_update both clear it; leaving it here is what let a --purge delete
    # the data while every file stayed on disk, and Quadlet went on generating
    # from them — reported as a clean removal.
    for velha in s.strays():
        steps.append((f"rm {velha}  (old copy, same unit)",
                      rotulado("units removed", lambda velha=velha: (velha.unlink(), shutil.rmtree(velha.with_name(velha.name + ".d"), ignore_errors=True)))))
    # A systemd unit the app brought along (`managed`, as umbrel's engine service): the repository's own file, not the person's, so it goes with the app
    for _, destino in s.managed_files():
        destino = Path(destino)
        if destino.suffix == ".service" and destino.parent == s.home / ".config/systemd/user" and destino.exists():
            steps.append((f"rm {destino}  (the service the app brought)",
                          rotulado("units removed", lambda d=destino: d.unlink())))
    steps.append(("systemctl --user daemon-reload",
                  lambda: run(["systemctl", "--user", "daemon-reload"])))
    if trials.read(s.home, s.name) is not None:
        steps.append((f"disarm the trial of {s.name}  ({trials.unit_names(s.name)[1]})",
                      lambda: disarm_trial(s.home, s.name)))

    # With a single unit picked, only what is that unit's own: its siblings keep
    # their directories, the shared .env and the secrets they also read.
    proprios = s.exclusive_volumes()
    alvos = proprios if proprios is not None else s.volume_roots()
    if purge:
        for root in alvos:
            if Path(root).exists():
                steps.append((f"rm -rf {root}   ({size(root)})",
                              lambda root=root: _rmtree(Path(root))))
        if proprios is None:
            for name in s.secrets():
                if secret_exists(name):
                    steps.append((f"podman secret rm {name}",
                                  lambda name=name: run([*secret_podman(name), "secret", "rm", name])))
            source = s.home / ".config/containers/secrets" / s.name
            if source.exists():
                steps.append((f"rm -rf {source}", lambda: _rmtree(source)))
            for e in s.env_files():
                if Path(e).exists():
                    steps.append((f"rm {e}", lambda e=e: Path(e).unlink()))
        else:
            warnings.append("shared .env and secrets kept — they belong to the "
                            "other units of this folder too")
    else:
        kept = [r for r in alvos if Path(r).exists()]
        if kept:
            warnings.append("data kept: " + ", ".join(f"{r} ({size(r)})" for r in kept))
    if nos and NETWORK_MODE == "tailscale" and not s.only:
        token = tailnet_token(s.home)
        if token and (not SANDBOX or os.environ.get("QH_TAILSCALE_API")):
            steps.append((f"take the node(s) {', '.join(nos)} off the tailnet (Tailscale API)", lambda: remove_nodes(s.home, nos, token)))
        else:
            warnings.append("tsdproxy does NOT deregister the tailnet node — remove it in the Tailscale admin"
                            + ("" if SANDBOX else " (or give qh an API token once: qh --tailnet-key)"))
    elif nos:
        warnings.append("tsdproxy does NOT deregister the tailnet node — remove it in the Tailscale admin"
                        + (" (Headscale: headscale nodes delete)" if NETWORK_MODE == "headscale" else ""))
    if instances.is_instance(s.dir) and not s.only:
        # An instance is gone with its units: the record and the generated folder go too (the base app stays).
        steps.append((f"forget the instance {s.name}", lambda: forget_instance(s.home, s.name)))
    return steps, warnings


def tar_cmd(*args):
    """tar via `podman unshare` outside the sandbox, plain tar inside it.

    Outside, unshare is mandatory: as namespace-root it reads and recreates the
    owner of a volume belonging to a service with User=, which is a subuid.
    Inside the sandbox the files belong to the user themselves — and routing
    this through run() would make tar merely announced while the rm really
    happened, i.e. the sandbox would destroy without putting anything back.
    """
    if SANDBOX:
        subprocess.run(["tar", *args], check=True, capture_output=True, text=True)
        return
    run(["podman", "unshare", "tar", *args])


def _rmtree(path):
    """rm -rf via podman unshare: the volume of a service with User= belongs to
    a subuid, which the host user cannot delete directly."""
    if SANDBOX:
        import shutil
        shutil.rmtree(path, ignore_errors=True)
        return
    run(["podman", "unshare", "rm", "-rf", str(path)])


def size(path):
    # The only podman call in the file with no SANDBOX guard: a plain dry-run of
    # `--remove --prefix` died with FileNotFoundError where podman is absent —
    # the podman-free runner the CI workflow and test_install.py both promise.
    if SANDBOX:
        return "?"
    try:
        r = subprocess.run(["podman", "unshare", "du", "-sh", str(path)],
                           capture_output=True, text=True)
    except OSError:
        return "?"
    return r.stdout.split("\t")[0].strip() if r.returncode == 0 else "?"


_TODOS_CONFIG = None


def config_dests_de_todos():
    """Every [config] destination declared by every app, read once.

    A unit can mount a file that belongs to another service, and only that
    service's app.json knows it is a file. Without this, the path is
    `mkdir -p`'d into a directory with the file's name, and the container then
    mounts that directory over the file the other app wanted to read.
    """
    global _TODOS_CONFIG
    if _TODOS_CONFIG is None:
        _TODOS_CONFIG = set()
        for d in sorted(APPS.iterdir()):
            if d.is_dir():
                try:
                    _TODOS_CONFIG |= Service(d.name).config_dests()
                except Exception:
                    pass
    return _TODOS_CONFIG


NETWORK_MODE = "tailscale"     # local | tailscale | headscale, from network.json (set in main)


def unit_bytes(source, access, href_local):
    """Copies the unit, adjusting how the service becomes reachable.

    Local access works in all three modes, because every unit publishes a port
    on the host — and tsdproxy depends on exactly that port to reach the
    service. What the mode decides is whether to register a tailnet node:

      local    strips the tsdproxy labels (comments them out, does not delete)
      tailnet  keeps the labels                                     (default)
      both     keeps the labels

    `--href-local` (the dashboard link straight to the LAN) lost its link when the
    dashboard labels went; what it still means is the tailnet node WITH the LAN port
    left open, which is what `both` is, so the two write the same unit.
    """
    if href_local and access == "tailnet":
        access = "both"          # the same unit: the node registered, the LAN port left open
    data = source.read_bytes()

    # On the tailnet and nowhere else: the port tsdproxy proxies is commented
    # out, so nothing of it is open on the LAN. tsdproxy still reaches the
    # container over the shared network — measured: it dials the container's own
    # IP on the internal port, which is why tsdproxy.autodetect is on the units.
    # Only that one port: a unit can also publish DNS, MQTT or a torrent port,
    # which devices reach directly and which no proxy stands in front of.
    if access == "tailnet":
        text = data.decode()
        web = next((v.rpartition(":")[2].partition("/")[0]
                    for c, v in directives(text)
                    if c == "Label" and v.startswith("tsdproxy.port.web")), None)
        if web:
            def hide(m):
                if m.group(0).partition("/")[0].rpartition(":")[2] != web:
                    return m.group(0)
                return "# reached over tsdproxy-net, not the LAN: " + m.group(0)
            text = re.sub(r"(?m)^PublishPort=.*$", hide, text)
            data = text.encode()

    if access == "local":
        data = re.sub(r"(?m)^(Label=tsdproxy\.)", r"# disabled by --access local: \1", data.decode()).encode()
    elif NETWORK_MODE == "headscale":
        # Headscale issues no HTTPS certificate for its MagicDNS names: tsdproxy serves plain HTTP on the tailnet
        # (WireGuard still encrypts the hop), so the proxied port moves from 443/https to 80/http.
        data = re.sub(r"(?m)^(Label=tsdproxy\.port\.[^=]+=)443/https:", r"\g<1>80/http:", data.decode()).encode()
    return data


def write_unit(source, destination, access, href_local):
    destination.write_bytes(unit_bytes(source, access, href_local))


def reown_steps(s, only=None):
    """Steps that hand a keep-id unit's existing folders back to the host user (`podman unshare chown -R 0:0`: namespace root is the user).

    Planned only where the folder exists and is somebody else's, so an update does not list a chown for every keep-id app each time.
    `only` limits it to the folders a restore carried.
    """
    steps = []
    for d in s.keepid_dirs():
        if only is not None and not any(str(d).startswith(str(r)) for r in only):
            continue
        try:
            if not os.path.isdir(d) or os.stat(d).st_uid == os.getuid():
                continue
        except OSError:
            continue
        steps.append((f"podman unshare chown -R 0:0 {d}  (UserNS=keep-id: the folder is yours, as Podman's documentation describes)",
                      lambda d=d: run(["podman", "unshare", "chown", "-R", "0:0", d])))
    return steps


def missing_env_lines(example, target):
    """[(KEY, value)] the example sets as a real line (not a comment, not a placeholder to fill in) and the env file has no line for."""
    tem = {m.group(1) for m in re.finditer(r"(?m)^#?\s*([A-Za-z_][A-Za-z0-9_]*)=", Path(target).read_text())}
    out = []
    for m in re.finditer(r"(?m)^([A-Za-z_][A-Za-z0-9_]*)=(.*)$", Path(example).read_text()):
        k, v = m.group(1), m.group(2)
        if k not in tem and not re.search(r"CHANGEME|<your-|\$\{", v):
            out.append((k, v))
    return out


def tighten_env_steps(s):
    """A step per env file of this app that others can read: `chmod 600`. An env file holds what the app is configured with and often a
    credential, and `write_example` creates it 0600; one an older version or a hand-made copy left looser is brought back to that."""
    steps = []
    for e in s.env_files():
        try:
            modo = os.stat(e).st_mode & 0o777
        except OSError:
            continue
        if modo & 0o077:
            steps.append((f"chmod 600 {e}  (it was {modo:o}: the env file is for this user only)", lambda e=e: os.chmod(e, 0o600)))
    return steps


def append_env(target, pairs):
    """Appends the (KEY, value) pairs the file still has no line for (checked when the step runs, so two steps never write one twice)."""
    texto = Path(target).read_text()
    novas = [(k, v) for k, v in pairs if not re.search(rf"(?m)^#?\s*{re.escape(k)}=", texto)]
    if novas:
        Path(target).write_text(texto.rstrip("\n") + "\n" + "".join(f"{k}={v}\n" for k, v in novas))


def env_moved_steps(s):
    """Steps that bring an app's env file up to what its example says now, on an update.

    The variables moved from the unit to the app's `.env.example` (nothing configurable lives in a `.container`), and an env file already
    on the host is the person's and is never rewritten: without this the update would take the line out of the unit and the app would
    lose it. Per env file: written from the example when the host has none (a unit that had no env file); else the lines it has no value
    for are appended: the value the host's installed unit carried inline when there is one (what the app really ran with), else the
    example's. A line the file already has, or has commented out, is the person's and is left alone.
    """
    steps = []
    dest = s.unit_dest
    por_destino = {str(d): ex for ex, d in s.examples() if d}
    for u in s.units:
        if u.suffix != ".container":
            continue
        def inline(texto):
            return {v.split("=", 1)[0]: v.split("=", 1)[1] for k, v in directives(texto) if k == "Environment" and "=" in v}
        antigo = dest / u.name
        antes = inline(antigo.read_text()) if antigo.exists() else {}
        agora = inline(u.read_text())
        for alvo in (Path(s._expand(v)) for k, v in directives_of(u) if k == "EnvironmentFile"):
            ex = por_destino.get(str(alvo))
            if ex is None:
                continue
            if not alvo.exists():
                if any(k in antes and k not in agora for k in re.findall(r"(?m)^([A-Za-z_][A-Za-z0-9_]*)=", ex.read_text())):
                    steps.append((f"cp {rel_root(ex)} -> {alvo}  (the unit's Environment= moved to the env file)",
                                  lambda ex=ex, alvo=alvo: write_example(ex, alvo, find_tailnet())))
                continue
            pares = {k: antes[k] for k in antes if k not in agora}
            for k, v in missing_env_lines(ex, alvo):
                pares.setdefault(k, v)
            pares = {k: v for k, v in pares.items() if re.search(rf"(?m)^{re.escape(k)}=", ex.read_text())}
            faltam = [(k, v) for k, v in pares.items() if not re.search(rf"(?m)^#?\s*{re.escape(k)}=", alvo.read_text())]
            if faltam:
                steps.append((f"append {', '.join(k for k, _ in faltam)} to {alvo}  (the unit's Environment= moved to the env file)",
                              lambda alvo=alvo, faltam=faltam: append_env(alvo, faltam)))
    return steps


def managed_changed(s):
    """True when a managed file is missing on the host or differs from the folder's: an update has something to do even if the units are the same."""
    for origem, destino in s.managed_files():
        try:
            if not Path(destino).is_file() or Path(destino).read_bytes() != origem.read_bytes():
                return True
        except OSError:
            return True
    return False


def managed_steps(s):
    """Steps that copy the files app.json calls "managed" (the app's own code: a Containerfile, a start script), overwriting what is there."""
    def copia(origem, destino):
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(origem, destino)
        destino.chmod(0o644)
    return [(f"cp {rel_root(origem)} -> {destino}  (managed: the app's own file, copied at every install and update)",
             lambda o=origem, d=Path(destino): copia(o, d)) for origem, destino in s.managed_files()]


def novo_config(source, destination, uid):
    """Writes a [config] file the host lacks, owned by the unit's user if it has one."""
    write_example(source, destination, find_tailnet())
    if uid:
        run(["podman", "unshare", "chown", f"{uid}:{uid}", str(destination)])


TAILNET_SUFFIX = ".ts" + ".net"          # a Tailscale name ends in it; kept apart so no line of this file looks like a real tailnet


def tsdproxy_name(unit_path):
    """The node name the unit asks tsdproxy for (`Label=tsdproxy.name=`), or None."""
    for k, v in directives_of(unit_path):
        if k == "Label" and v.strip().strip('"').startswith("tsdproxy.name="):
            return v.strip().strip('"').split("=", 1)[1].strip() or None
    return None


def app_addrs(s, mode, tailnet):
    """The address(es) clients reach this app at, from the access rule and tsdproxy: `<name>.<tailnet>.ts.net` on the tailnet, the host's
    address on the LAN, both separated by a comma when it is on both. Written into an example where it says `${APP_ADDRS}`.

    The name is the one the main unit asks tsdproxy for (an instance has its own). With no tailnet known the placeholder
    `<your-tailnet>` stays, so the usual warning asks for it; with no name at all, `<your-address>`."""
    main = s.main_unit()
    nome = tsdproxy_name(main) if main is not None and main.is_file() else None
    partes = []
    if mode in ("tailnet", "both"):
        partes.append(f"{nome}.{tailnet or '<your-tailnet>'}{TAILNET_SUFFIX}" if nome else "<your-address>")
    if mode in ("local", "both"):
        try:
            partes.append(local_ip())
        except OSError:
            partes.append("<your-address>")
    return ",".join(partes) or "<your-address>"


def write_example(source, destination, tailnet, home=None, addrs=None):
    txt = source.read_text()
    if tailnet:
        txt = txt.replace("<your-tailnet>", tailnet)
    if addrs is not None:
        txt = txt.replace("${APP_ADDRS}", addrs.replace("<your-tailnet>", tailnet) if tailnet else addrs)
    txt = fill_global_vars(txt, home)
    destination.parent.mkdir(parents=True, exist_ok=True)
    # 0600 like the secret files: 54 apps ship a .env.example, several with a
    # credential field the README tells you to fill in by hand, and
    # `set_env_value` writes the answers to [choices] into the same file. It was
    # being created world-readable while store_secret took care three lines of
    # code away.
    fd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        fh.write(txt)
    if re.search(r"CHANGEME|<your-", txt):
        say(f"    ! {destination} still has a placeholder — edit it before using")


def set_env_value(path, key, value):
    """Set KEY=value in an already-written .env, in place.

    Replaces the existing line — including a commented-out one, which is how
    the `.example` files carry an optional setting — or appends when the key is
    not mentioned at all.
    """
    p = Path(path)
    text = p.read_text()
    line = f"{key}={value}"
    # The real setting first, a commented-out one only as a fallback. The
    # `.example` files illustrate options in comments (`#   BOOT=https://...`),
    # and rewriting one of those would leave the actual line untouched below —
    # two KEY= lines, with the wrong one winning.
    active = re.compile(rf"^{re.escape(key)}=.*$", re.M)
    commented = re.compile(rf"^#\s*{re.escape(key)}=.*$", re.M)
    for pattern in (active, commented):
        if pattern.search(text):
            # A function, not the string: re.sub reads `\\` escapes and
            # `\\g<...>` in the replacement, and this value came from input().
            # A Windows path crashed with `bad escape \\U`; `\\g<0>` silently
            # wrote `BOOT=BOOT=alpine`.
            p.write_text(pattern.sub(lambda _m: line, text, count=1))
            return
    p.write_text(text.rstrip("\n") + f"\n{line}\n")


ENV_CHAVE = r"[A-Za-z_][A-Za-z0-9_]*"


def parse_env(texto):
    """[{key, value, active, help}] for a .env the way the `.example` files write them.

    A setting is `KEY=value`; an optional one ships commented out
    (`# KEY=value`), which is the shape set_env_value and unset_env_value
    already speak. The comment lines just above an entry, up to the last blank
    line, are its help. A key written both ways is one entry, the active one:
    the file means what the active line says.

    A `# type: number|bool|email|url|ip|password` line among those comments gives the
    entry its `type` (default `text`), which the store turns into the right box.
    """
    ativo = re.compile(rf"^({ENV_CHAVE})=(.*)$")
    comentado = re.compile(rf"^#\s*({ENV_CHAVE})=(.*)$")
    entradas, vistos, tipo = [], {}, "text"
    ajuda, idioma = {"": [], "en": [], "pt": []}, ""      # the help: comment lines, or `# en:` / `# pt:` blocks (a block runs to the next tag)
    for linha in texto.splitlines():
        m_ativo, m_com = ativo.match(linha), comentado.match(linha)
        if m_ativo or m_com:
            m = m_ativo or m_com
            chave = m.group(1)
            entrada = {"key": chave, "value": m.group(2), "active": bool(m_ativo),
                       "help": " ".join(ajuda["en"] or ajuda[""])[:1500], "type": tipo}
            if ajuda["pt"]:
                entrada["help_pt"] = " ".join(ajuda["pt"])[:1500]
            if chave not in vistos:
                vistos[chave] = len(entradas)
                entradas.append(entrada)
            elif m_ativo and not entradas[vistos[chave]]["active"]:
                entradas[vistos[chave]] = entrada
            ajuda, idioma, tipo = {"": [], "en": [], "pt": []}, "", "text"
        elif linha.startswith("#"):
            texto_linha = linha.lstrip("#").strip()
            tem_tipo = qhui.ENV_TYPE_LINE.match(texto_linha)
            if tem_tipo:                # `# type: number`: a hint to the form, not part of the help
                tipo = tem_tipo.group(1).lower()
            else:
                marca = re.match(r"^(en|pt):\s*(.*)$", texto_linha)
                if marca:
                    idioma = marca.group(1)
                    texto_linha = marca.group(2)
                if texto_linha:
                    ajuda[idioma].append(texto_linha)
        elif not linha.strip():
            ajuda, idioma, tipo = {"": [], "en": [], "pt": []}, "", "text"
    return entradas


def unset_env_value(path, key):
    """Comments out an active KEY= line, keeping its value for when it comes back.

    The opposite of set_env_value, and in the shape the `.example` files use
    for an optional setting, so set_env_value finds it again.
    """
    p = Path(path)
    texto = p.read_text()
    ativo = re.compile(rf"^{re.escape(key)}=.*$", re.M)
    p.write_text(ativo.sub(lambda m: "# " + m.group(0), texto, count=1))


def ask_choices(path, choices, folder=None):
    """Asks for each [choices] key and writes the answers into the .env."""
    for key, question, options in choices:
        default = options[0][0]
        say(f"\n  {question}")
        for i, (value, label) in enumerate(options, 1):
            mark = "  (default)" if i == 1 else ""
            sep = "  " if label else ""
            say(f"   {i:>2}) {value:<10}{sep}{label}{mark}")
        try:
            # loc() by hand: input() does not go through say()
            raw = input(loc(f"  number or value [{default}]: ")).strip()
        except EOFError:
            raw = ""
        if not raw:
            picked = default
        elif raw.isdigit() and 1 <= int(raw) <= len(options):
            picked = options[int(raw) - 1][0]
        elif any(raw == v for v, _ in options):
            picked = raw
        else:
            # Not on the list is not necessarily wrong — upstream accepts a URL
            # for VERSION, for instance — so take it and say so.
            picked = raw
            say(f"  not one of the listed values — using `{raw}` as given")
        set_env_value(path, key, picked)
        say(f"  {key}={picked}")
        if folder is not None:
            for k2, v2 in manifest.read_env_file(manifest.choice_env_file(folder, key, picked)).items():
                set_env_value(path, k2, v2)
                say(f"  {k2}={v2}  (goes with {key}={picked})")


def secret_ok(s, name, value):
    """(ok, note) for this secret's `[validate]` check in app.json.

    Some credentials are only wrong at the far end. A Tailscale auth key the
    control plane refuses leaves tsdproxy healthy and publishing nothing, which
    reads as success everywhere except the tailnet — it cost a whole afternoon
    once. The check is a command in `app.json`, because only the service
    knows what "valid" means for its own credential.

    The value goes in on STDIN, never on argv: /proc shows a command line to
    anyone on the box, and this is the one string that must not be there.

    **Exit 1 means the value is wrong. Any other non-zero means the check could
    not run** — no network, no podman, an image that would not pull — and that
    must never reject a value that may well be right. It lines up with podman's
    own convention, which reserves 125..127 for failing to run the container at
    all, so a pull that dies is not read as a bad password.
    """
    import signal

    campo = (s.manifest.get("ask") or {}).get(name)
    erro = manifest.check_value(campo, value, "pt" if qhui.PTBR else "en") if campo else None
    if erro:                    # what app.json's `ask` says (length, format): no command needed to know it
        return False, erro

    receita = (s.ini.get("validate", name, fallback=None)
               if s.ini.has_section("validate") else None)
    if not receita:
        return True, ""
    if not receita.startswith("shell "):
        # An unknown form is a check nobody runs. check.py refuses it at build
        # time; saying so here too covers an app.json edited by hand, which
        # is the case where silence would be believed.
        return True, loc("not checked: unknown [validate] form") + f" {receita.split()[0]!r}"
    if SANDBOX:
        # --prefix is the documented way to rehearse an install without touching
        # the host. A check that pulls an image and registers a tailnet node is
        # exactly the kind of touching it promises not to do.
        return True, loc("not checked: --prefix does not reach the network")

    say(loc("  checking the value — this pulls an image and reaches the network..."))
    try:
        # start_new_session + killpg: the recipe runs `podman run`, a grandchild.
        # Killing only `sh` on timeout leaves the container alive, and for the
        # tailscale check that means the node it registered stays on the tailnet
        # — the very thing the recipe logs out to avoid.
        proc = subprocess.Popen(["sh", "-c", receita.partition(" ")[2]],
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True,
                                start_new_session=True)
    except OSError as e:
        return True, loc("not checked: the check could not start") + f" ({e})"
    try:
        out, err = proc.communicate(value, timeout=300)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
        except OSError:
            pass
        proc.communicate()
        return True, loc("not checked: the check timed out")
    if proc.returncode == 0:
        return True, ""
    linhas = [x for x in (err or out or "").strip().splitlines() if x.strip()]
    porque = linhas[-1] if linhas else f"exit {proc.returncode}"
    if proc.returncode != 1:
        return True, (loc("not checked: the check itself failed")
                      + f" (exit {proc.returncode}) {porque}")
    return False, porque


def ask_secret(s, name, instruction):
    """Reads the value from the terminal and creates the secret.

    A `manual` secret is one that cannot be drawn at random — a password you
    are going to type, an auth key from another system, a hash produced by
    another tool. Asking right away avoids an install that ends up "almost
    done", which is when the pending step gets forgotten.
    """
    say(f"\n  {name}")
    say(f"  {instruction}")
    while True:
        value = getpass.getpass("  value (not echoed): ").strip()
        if not value and secret_default(s, name) is not None:
            if not secret_exists(name):
                adopt_secret(s, name)
            return
        if not value:
            say("  empty — skipped, create it by hand later (see the README)")
            return
        ok, porque = secret_ok(s, name, value)
        # print(), not say(): `porque` carries the command's own stderr, and
        # say() runs the whole line through the translator — which substitutes
        # by substring, so a "connection refused" in there would come back as
        # "connection recusado".
        if ok:
            if porque:
                print(f"  {yellow('!')}  {porque}")
            store_secret(s, name, value)
            return
        say(f"  {red(loc('the service refused this value:'))}")
        print(f"    {porque}")
        say(loc("  type it again, or press Enter to skip and create it by hand"))


def ask_or_generate(s, name, recipe):
    """Type the value, or press Enter and take the generated one.

    Generated is the right default — it is long, random and nobody reuses it
    from another site. But a password you have to type into a login form every
    day is worth choosing, and the alternative was reading it back out of the
    secret and pasting it in. Enter keeps the old behaviour exactly.
    """
    say(f"\n  {name}  ({recipe})")
    value = getpass.getpass("  value, or Enter to generate one (not echoed): ").strip()
    store_secret(s, name, value or make_secret(recipe)[0])


def create_secret(s, name, recipe):
    value, _ = make_secret(recipe)
    store_secret(s, name, value)


def secret_default(s, name):
    """`ask.<name>.default` of a `manual` secret: the value that stands for "not given". None when it must be typed."""
    return ((s.manifest.get("ask") or {}).get(name) or {}).get("default")


def env_of_secret(s, name):
    """[(.env file, variable)] a `Secret=name,type=env,target=VAR` of the app takes the place of."""
    out = []
    for u in s.units:
        if u.suffix != ".container":
            continue
        arquivo = s.env_file_for(u.stem)
        for k, v in directives_of(u):
            partes = v.split(",")
            if k == "Secret" and partes[0] == name and "type=env" in partes and arquivo:
                out += [(Path(arquivo), p[len("target="):]) for p in partes if p.startswith("target=")]
    return out


def adopt_secret(s, name):
    """Creates an optional `manual` secret: with the value the `.env` already had for its variable, else the default.

    The secret wins over the `.env`, so a key typed there before the unit asked for a secret would be lost without this.
    The line leaves the `.env`: the key would otherwise stay there in clear text, doing nothing."""
    valor, linhas = secret_default(s, name), []
    for arquivo, var in env_of_secret(s, name):
        if not arquivo.is_file():
            continue
        texto = arquivo.read_text()
        achado = re.search(rf"^{re.escape(var)}=(.*)$", texto, re.M)
        if achado:
            linhas.append((arquivo, var))
            valor = achado[1].strip() or valor
    store_secret(s, name, valor)
    for arquivo, var in linhas:
        nota = f"# {var} is the podman secret {name}: change it on the app's page or with `qh {s.name} --secret {name}`"
        arquivo.write_text(re.sub(rf"^{re.escape(var)}=.*$", lambda _: nota, arquivo.read_text(), flags=re.M))


def store_secret(s, name, value):
    d = s.home / ".config/containers/secrets" / s.name
    d.mkdir(parents=True, exist_ok=True, mode=0o700)
    f = d / (name.removeprefix(s.name + "-") + ".txt")
    # Opened 0600, not written and then chmod'd: between those two the file
    # existed 0644 with the secret already in it, and the directory stayed
    # world-traversable for good.
    # No trailing newline: several apps read the raw value, and the \n becomes
    # part of the password (vaultzap with type=env is the known case here).
    fd = os.open(f, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        fh.write(value)
    f.chmod(0o600)                 # an existing file keeps its old mode
    if secret_exists(name):
        run([*secret_podman(name), "secret", "rm", name])
    run([*secret_podman(name), "secret", "create", name, str(f)])


EXPIRY_WARN_DAYS = 14      # how far ahead of `expires.<secret>.days` the store starts warning


def _epoch(cmd):
    """The Unix time a command prints (`1796267232`, `@1796267232`), or None."""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return int(r.stdout.strip().lstrip("@")) if r.returncode == 0 else None
    except (ValueError, OSError, subprocess.SubprocessError):
        return None


def secret_alerts(s, now=None):
    """The `expires` secrets of an installed service that need replacing: [{secret, refused, days_left}].

    Two signals, because neither is enough alone. The far end refusing it is the certain one, read from the main unit's
    log since its last start and since the secret was last stored (an old refusal of the key just replaced is not news).
    The age is the early one: a Tailscale auth key lives 90 days at most, and tsdproxy only finds out the next time it
    has to register a node — which for an app already up can be months later, with no app looking broken meanwhile.
    The age counts from when the secret was stored, the closest the host knows to when the key was made."""
    if SANDBOX or not s.installed():
        return []
    principal = s.main_unit()
    saida = []
    for nome in s.secrets():
        dias, recusa = manifest.expiry(s.manifest, nome)
        if not (dias or recusa):
            continue
        gravado = _epoch([*secret_podman(nome), "secret", "inspect", "--format", "{{.UpdatedAt.Unix}}", nome])
        if gravado is None:
            continue
        agora = now or time.time()
        restam = None if not dias else dias - int((agora - gravado) // 86400)
        recusado = False
        if recusa and principal is not None:
            inicio = _epoch(["systemctl", "--user", "show", "--timestamp=unix", "-p", "ActiveEnterTimestamp",
                             "--value", principal.stem]) or 0
            try:
                r = subprocess.run(["journalctl", "--user", "-u", principal.stem, "-o", "cat", "--no-pager",
                                    "--since", f"@{max(gravado, inicio)}", "-n", "2000"],
                                   capture_output=True, text=True, timeout=15)
                recusado = bool(recusa.search(r.stdout))
            except (OSError, subprocess.SubprocessError):
                pass
        if recusado or (restam is not None and restam <= EXPIRY_WARN_DAYS):
            saida.append({"secret": nome, "refused": recusado, "days_left": restam})
    return saida


def secret_warning(app, alert):
    """One `secret_alerts` entry as the line `qh --status` prints, with the command that replaces the value."""
    name, days = alert["secret"], alert["days_left"]
    if alert["refused"]:
        why = f"o segredo {name} foi recusado" if qhui.PTBR else f"the secret {name} was refused"
    elif days > 0:
        why = f"o segredo {name} vence em {days} dia(s)" if qhui.PTBR else f"the secret {name} expires in {days} day(s)"
    else:
        why = f"o segredo {name} passou da validade" if qhui.PTBR else f"the secret {name} is past its lifetime"
    return f"{app}: {why} — qh {app} --secret {name} --apply"


def replace_secret(s, name, apply):
    """`qh <app> --secret NAME`: a typed secret replaced, checked first, and the units that use it restarted.

    The value comes on stdin (one line), never on argv: /proc shows a command line to anyone on the box. The check is
    the same `validate` the install runs, and a refusal keeps the old value: a key the far end rejects is no better
    than the expired one, and the old one may still serve the nodes already registered. Returns the exit code."""
    receita = (s.ini.get("secrets", name, fallback="") if s.ini.has_section("secrets") else "").strip()
    if name not in s.secrets() or not receita.startswith("manual"):
        say(red(f"{s.name}: {name}: " + loc("not a secret typed by hand (a manual one) of this service")))
        return 1
    usam = [u.stem for u in s.units if u.suffix == ".container"
            and any(k == "Secret" and v.split(",")[0] == name for k, v in directives_of(u))]
    if not apply:
        say(f"{s.name}: " + loc("would replace the secret") + f" {name}" + "; " + loc("restarts:") + " " + ", ".join(usam))
        return 0
    if sys.stdin.isatty():
            valor = getpass.getpass(f"{name}: ")
    else:
        valor = sys.stdin.readline()
    valor = valor.strip() or secret_default(s, name)
    if not valor:
        say(red(f"{name}: " + loc("empty value: nothing was changed")))
        return 1
    ok, porque = secret_ok(s, name, valor)
    if not ok:
        say(red(f"{name}: " + loc("the service refused this value; the old one stays:") + f" {porque}"))
        return 1
    if porque:
        say(f"  !  {porque}")
    store_secret(s, name, valor)
    say(f"  {name}: " + loc("secret replaced"))
    for u in usam:
        # try-restart: a unit that was stopped on purpose stays stopped, and takes the new value at its next start.
        run(["systemctl", "--user", "try-restart", u])
        say(f"  {loc('restarted:')} {u}")
    return 0


SANDBOX = False     # with --prefix: touches files, not systemd nor podman


def waits_for_health(unit_path, s=None):
    """True when the unit makes systemd hold the start until it is healthy.

    With the service `s`, the main unit counts what the chosen install mode adds to it (`options/<key>-<value>.container.conf`): a mode that
    turns the probe off (`Notify=false`) holds nothing, whatever the unit file says."""
    if ("Notify", "healthy") not in directives_of(unit_path):
        return False
    if s is not None and s.manifest.get("options"):
        main = s.main_unit()
        if main is not None and Path(unit_path).name == main.name:
            conf = manifest.option_unit_conf(s.manifest, s.options, s.dir)
            notas = re.findall(r"^Notify=(\S+)", conf, re.M)
            if notas and notas[-1] != "healthy":
                return False
    return True


def container_name(unit_path):
    """The `ContainerName=`, or the unit's basename, which is what Quadlet uses."""
    for key, value in directives_of(unit_path):
        if key == "ContainerName":
            return value
    return unit_path.stem


def unit_masked(home, unit):
    """True when the unit was stopped on purpose (the store's stop): masked, which survives a reboot.

    `systemctl mask` is a symlink to /dev/null in the user's unit directory. It is not enable/disable
    (conventions, rule 4): the generated unit keeps its own [Install], and unmasking gives it back."""
    p = Path(home or Path.home()) / ".config/systemd/user" / f"{unit}.service"
    try:
        return p.is_symlink() and os.readlink(p) == "/dev/null"
    except OSError:
        return False


def unmask_units(home, units):
    """Lifts the mask from those that have one. In the sandbox the symlink is just a file, so remove it."""
    mascaradas = [u for u in units if unit_masked(home, u)]
    if not mascaradas:
        return
    if SANDBOX:
        for u in mascaradas:
            (Path(home) / ".config/systemd/user" / f"{u}.service").unlink()
        return
    run_lenient(["systemctl", "--user", "unmask", *mascaradas])


def skipped_restart(unit):
    """The step in place of a restart for a unit stopped on purpose: restarting it would undo the stop."""
    texto = (f"systemctl --user restart {unit}  — pulado: parado de propósito (▶ na loja, ou `systemctl --user unmask {unit}`)"
             if qhui.PTBR else
             f"systemctl --user restart {unit}  — skipped: stopped on purpose (play in the store, or `systemctl --user unmask {unit}`)")
    return (texto, lambda: None)


def restart_unit(unit, container=None):
    """`systemctl restart`, streaming the container's log while it blocks.

    A unit with `Notify=healthy` holds systemd until the healthcheck passes —
    up to `TimeoutStartSec`. For a service that downloads something before it
    can answer (a VM fetching a guest OS is minutes of it), that is a terminal
    that looks hung while the interesting output goes to the journal. The
    container's own log is where the progress is, so show it until systemd
    returns, then stop following.
    """
    cmd = ["systemctl", "--user", "restart", unit]
    if SANDBOX:
        say(f"       (sandbox, not executed: {' '.join(cmd)})")
        return
    # Clear the start limit first. A few failed starts — the install that ran
    # before its folder existed — leave systemd refusing *any* start with
    # `start-limit-hit`, the fixed one included, and the fix then looks broken.
    # CLAUDE.md warns about exactly this; harmless when nothing failed.
    run_lenient(["systemctl", "--user", "reset-failed", unit])
    if container is None:
        run(cmd)
        return

    # On a restart the OLD container is still there for the first moments: following it ends in
    # `no container with ID ... found in database` as systemd removes it. So the one to follow is
    # the one whose ID is not the old one's.
    antigo = container_id(container)
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    follow = None
    try:
        # The container does not exist until systemd creates it, and following
        # a container that is not there yet fails immediately.
        while proc.poll() is None and follow is None:
            atual = container_id(container)
            if atual and atual != antigo:
                say()
                follow = subprocess.Popen(["podman", "logs", "-f", atual], stderr=subprocess.DEVNULL)
            else:
                time.sleep(0.5)
        out, err = proc.communicate()
    finally:
        if follow is not None:
            follow.terminate()
            try:
                follow.wait(timeout=5)
            except subprocess.TimeoutExpired:
                follow.kill()
    if proc.returncode:
        raise subprocess.CalledProcessError(proc.returncode, cmd, out, err)


def container_id(nome):
    """The ID of the container called `nome`, or None when there is none (yet, or any more)."""
    r = subprocess.run(["podman", "container", "inspect", "--format", "{{.Id}}", nome],
                       capture_output=True, text=True)
    return r.stdout.strip() or None if r.returncode == 0 else None


_IMAGENS = None


def image_exists(image):
    """True when the image is already on the host, so the pull step is skipped.

    One listing instead of one question per image: `qh --all --update` asked
    218 times and spent 2.5s of a 3.8s run doing it, before deciding to write
    nothing. The cache is per process and this is a dry-run/plan-time read; the
    pull steps that follow invalidate it as they run.
    """
    global _IMAGENS
    if _IMAGENS is None:
        saida = run_read(["podman", "images", "--format",
                          "{{.Repository}}:{{.Tag}}\n{{.Repository}}@{{.Digest}}"])
        _IMAGENS = set((saida or "").split())
    if image in _IMAGENS:
        return True
    # A short name (`nginx:1.30`) is stored fully qualified, so the listing
    # spells it differently and only the direct question can answer. Every
    # Image= in this repository carries its registry, so that path is for a unit
    # someone writes by hand — asking for the other 109 was the whole cost.
    host = image.split("/")[0]
    if "." in host or ":" in host or host == "localhost":
        return False
    return subprocess.run(["podman", "image", "exists", image],
                          capture_output=True).returncode == 0


def pull(image):
    """Pulls with podman's own output going straight to the terminal.

    `run()` captures output, which is right for systemctl and wrong here: the
    progress bars ARE the point. Without them, a multi-gigabyte image looks
    exactly like a hung script — and the reason to pull here at all, instead of
    letting the start do it implicitly, is that systemd sends that download to
    the journal where nobody is watching it.
    """
    if SANDBOX:
        say(f"       (sandbox, not executed: podman pull {image})")
        return
    say()
    subprocess.run(["podman", "pull", image], check=True)


def moving_tag(image):
    """True when the tag can point at a different image than it did yesterday.

    `image_exists` is the right skip for a pinned tag — `:1.5.1-stable` is the
    same bytes forever, and re-pulling it is wasted time. It is exactly wrong
    for a moving tag: the local copy having the name proves nothing about it
    being current, so the pull gets skipped and `--update` silently keeps
    running yesterday's build.
    """
    tag, digest = ref_parts(image)
    # A digest pins the bytes: that one never moves, whatever the tag beside it
    # says. rpartition(":") used to hand back the 64-hex digest as a tag.
    if digest:
        return False
    # No tag at all is `:latest`. The old `"/" in tag` reached that answer by
    # accident — for an untagged image rpartition returned the whole path, and
    # the slash in it was what said "moving".
    return not tag or tag in FLOATING


def image_pins(s, latest=False, major=False):
    """({unit: {image, was, write, note}}, [problem]) for the units whose version is not in the repository.

    Such a unit has a bare `Image=` and a template in `[image]`; the host pins it in a drop-in. What
    to pin, in this order: the drop-in already there; else the tag the installed unit itself carries
    (a host installed before versions left the repository keeps running what it runs); else the
    latest release. `latest=True` asks for the newest instead of keeping, and holds a major jump back
    unless `major=True`. A sandbox has no network and pins nothing."""
    tpls = imagepin.templates(s.ini)
    fontes = dict(s.ini.items("upstream")) if s.ini.has_section("upstream") else {}
    instaladas = {x.name: x for x in s.installed()}
    pins, problemas = {}, []
    for u in s.units:
        if u.suffix != ".container" or u.stem not in tpls:
            continue
        repo_image = next((v for k, v in directives_of(u) if k == "Image"), "")
        if repo_image.endswith((".build", ".image")):
            continue                                   # an image the folder builds (`Image=x.build`): it has no registry tag to pin
        tpl = tpls[u.stem]
        variante = manifest.option_image(s.manifest, s.options) if s.manifest.get("options") and u == s.main_unit() else None
        if variante:
            # the chosen install option runs the app as another build (linuxserver.io's, say): its repository and tag shape
            repo_image, tpl = variante["repo"], variante["tag"]
        inst = instaladas.get(u.name)
        pin = imagepin.read_pin(inst) if inst else None
        atual = pin["image"] if pin else None
        if not atual and inst:
            proprio = next((v for k, v in directives_of(inst) if k == "Image"), "")
            atual = proprio if imagepin.tag_of(proprio) else None
        if atual and imagepin.image_repo(atual) != imagepin.image_repo(repo_image):
            atual, pin = None, None                    # a pin of the other build: not this choice's version
        semear = bool(atual) and pin is None          # a legacy host: write down what it runs
        if atual and not latest:
            pins[u.stem] = {"image": atual, "was": None, "write": semear, "note": None}
            continue
        if SANDBOX and not os.environ.get("QH_FAKE_LATEST"):
            pins[u.stem] = {"image": atual, "was": None, "write": semear, "note": "sandbox"}
            continue
        tag, release, why = imagepin.latest(u.stem, repo_image, tpl, fontes.get(u.stem) or None)
        if not tag:
            if atual:
                pins[u.stem] = {"image": atual, "was": None, "write": semear, "note": why}
            else:
                problemas.append(f"{u.stem}: " + (why or "no release"))
            continue
        novo = f"{repo_image}:{tag}"
        if atual:
            import updates as U
            antes = imagepin.tag_of(atual)
            if U.numeros(tag) <= U.numeros(antes):
                pins[u.stem] = {"image": atual, "was": None, "write": semear, "note": None}
            elif U.major(antes, tag) and not major:
                pins[u.stem] = {"image": atual, "was": None, "write": semear,
                                "note": f"major {antes} -> {tag}: read the release notes, then --major"}
            else:
                pins[u.stem] = {"image": novo, "was": antes, "write": True, "note": None}
        else:
            pins[u.stem] = {"image": novo, "was": None, "write": True, "note": None}
    return pins, problemas


def image_digest(image):
    """The `sha256:...` of the image as the registry serves it (the multi-arch index, not one architecture), or None.

    Read from the local copy's RepoDigests after a pull. Several can be there (an older pull of the same tag, an
    index and a per-arch manifest): the one that is an index wins, because a per-arch digest pins the machine too.
    """
    repo = imagepin.image_repo(image)
    bruto = run_read(["podman", "image", "inspect", "--format", "{{json .RepoDigests}}", image])
    try:
        candidatos = [d.partition("@")[2] for d in json.loads(bruto or "[]") if d.partition("@")[0] == repo]
    except ValueError:
        return None
    candidatos = [d for d in candidatos if re.fullmatch(r"sha256:[0-9a-f]{64}", d)]
    if len(candidatos) > 1:
        for d in candidatos:
            if '"manifests"' in (run_read(["podman", "manifest", "inspect", f"{repo}@{d}"]) or ""):
                return d
    return candidatos[0] if candidatos else None


def with_digest(image):
    """`repo:tag` -> `repo:tag@sha256:...` once the image is on the host (pulled here if it is not); unchanged when it
    already has a digest, in a sandbox, or when the digest cannot be read: the tag alone is the pin that always worked."""
    if "@" in image or SANDBOX or not imagepin.tag_of(image):
        return image
    digest = image_digest(image)
    if not digest and not image_exists(image):
        run(["podman", "pull", "-q", image])
        digest = image_digest(image)
    return f"{image}@{digest}" if digest else image


def write_digest_pin(unit_path, image, was=None):
    """Writes the pin by tag first and adds the digest once the image is here: the digest may need the whole download, and an
    install interrupted in it used to leave a unit with a bare `Image=` that pulled `latest` at the next boot."""
    imagepin.write_pin(unit_path, image, was)
    pinned = with_digest(image)
    if pinned != image:
        imagepin.write_pin(unit_path, pinned, was)


def pin_steps(s, pins):
    """The steps that write each unit's pin (the drop-in) on the host.

    The pin is the tag **and** the digest of what was pulled: a tag can be rewritten in the registry, the digest cannot.
    The tag stays in front of it so the version is still readable, and Podman pulls by the digest."""
    saida = []
    for stem, p in pins.items():
        if not p.get("write") or not p.get("image"):
            continue
        alvo = s.unit_dest / f"{stem}.container"
        desc = f"pin {stem}: Image={p['image']}" + ("@sha256:…" if "@" not in p["image"] and not SANDBOX else "")
        saida.append((desc + (f"  (was {p['was']})" if p.get("was") else ""),
                      lambda alvo=alvo, p=p: write_digest_pin(alvo, p["image"], p.get("was"))))
    return saida


def pin_warnings(pins):
    return [f"{stem}: {p['note']}" for stem, p in pins.items()
            if p.get("note") and p["note"] != "sandbox"]


def pull_steps(s, pins=None):
    """A pull step per image the host does not have yet, or whose tag moves.

    A unit with a bare `Image=` is pulled at the tag its pin says; one with no pin (a sandbox) is not pulled."""
    out, vistos = [], set()
    for u in s.units:
        if u.suffix != ".container":
            continue
        for k, v in directives_of(u):
            if k != "Image" or v.endswith((".build", ".image")):
                continue
            image = (pins or {}).get(u.stem, {}).get("image") or v
            if imagepin.tag_of(image) == "" and "@" not in image and u.stem in imagepin.templates(s.ini):
                continue                       # bare and unpinned: nothing to pull (a sandbox)
            sufixo = manifest.option_image_suffix(s.manifest, s.options) if s.manifest.get("options") else ""
            principal = s.main_unit()
            if sufixo and principal is not None and u == principal and ":" in image.rsplit("/", 1)[-1] and "@" not in image:
                image += sufixo                # the install mode runs the main unit's image as its variant (options_dropin_text): that is the one to pull
            if image in vistos:
                continue
            vistos.add(image)
            # moving_tag first: it is string work, and when it is true the answer
            # from image_exists is thrown away anyway.
            if not SANDBOX and not moving_tag(image) and image_exists(image):
                continue
            out.append((f"podman pull {image}", lambda image=image: pull(image)))
    return out



def run(cmd):
    """A command that acts on the host (systemctl, podman).

    With --prefix the file destination changes, but `systemctl --user stop X`
    and `podman secret rm X` would still apply to the REAL service — so in a
    sandbox they are only announced. Without this, `--remove --prefix` would
    take down the real service.
    """
    if SANDBOX:
        say(f"       (sandbox, not executed: {' '.join(cmd)})")
        return
    subprocess.run(cmd, check=True, capture_output=True, text=True)


def local_ip():
    """IP of the interface that reaches the network — without sending a packet.

    `connect` on a UDP socket only pins the route and fills in the local sockname.
    """
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("192.0.2.1", 9))     # TEST-NET-1, not routable
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


def addresses(service, tailnet):
    """[(unit, local_url, tailnet_url)] for the containers that serve HTTP.

    Everything comes from the unit itself: `tsdproxy.port.web` says which
    INTERNAL port is the web one (a service may publish several, like traccar
    with the OsmAnd protocol port), the matching `PublishPort` gives the host
    one, and the tailnet URL is the node's name (`tsdproxy.name`) under the
    tailnet's domain.
    """
    ip = local_ip()
    out = []
    # service.units, not a fresh glob: every other accessor narrows to the
    # picked unit and this one did not, so `qh qemu --apply`
    # printed twelve URLs and the auto-verify curled the eleven tailnet names
    # that were never registered — eleven red crosses and exit 1 on an install
    # that worked.
    principal = service.main_unit() if (getattr(service, "manifest", None) or {}).get("options") else None
    for f in sorted(u for u in service.units if u.suffix == ".container"):
        ds = directives_of(f)
        if principal is not None and f.name == principal.name:
            # what the chosen install mode adds to the main unit (options/<key>-<value>.container.conf) counts too: Nextcloud's Apache
            # mode brings the port and the tsdproxy labels there
            for linha in manifest.option_unit_conf(service.manifest, service.options, service.dir).splitlines():
                chave, igual, valor = linha.strip().partition("=")
                if igual and not linha.lstrip().startswith(("#", "[")):
                    ds = [*ds, (chave, valor)]
        labels = {}
        for key, value in ds:
            if key == "Label":
                k, _, v = value.partition("=")
                labels[k] = v.strip('"')
        internal = labels.get("tsdproxy.port.web", "").rpartition(":")[2].partition("/")[0]
        published = [v.partition("/")[0].split(":") for c, v in ds if c == "PublishPort"]
        published = [x for x in published if len(x) >= 2]
        # It has a UI if it declares the web port to tsdproxy, or names a node and declares no
        # other port: tsdproxy autodetects the one it publishes (tsdproxy's own dashboard). An
        # MQTT broker and a sync backend publish ports without having an interface —
        # any-sync-bundle names a node, but only for its sync and quic ports.
        outras = any(k.startswith("tsdproxy.port.") and k != "tsdproxy.port.web" for k in labels)
        autodetecta = "tsdproxy.name" in labels and not outras and not internal and len(published) == 1
        if not internal and not autodetecta:
            continue

        host, onde = None, ip
        if internal:
            host = next((x[-2] for x in published if x[-1] == internal), None)
        elif len(published) == 1:
            # Without the label (tsdproxy auto-detects), a single port leaves no
            # doubt about which one is the interface.
            host = published[0][-2]
        if any(len(x) == 3 and x[0].startswith("127.") and x[1] == host for x in published):
            onde = "127.0.0.1"          # published on this host only: the LAN address would answer nothing
        nome_no = labels.get("tsdproxy.name") or container_name(f)
        href = ("http://" if NETWORK_MODE == "headscale" else "https://") + ".".join((nome_no, tailnet, "ts", "net")) if tailnet else ""
        out.append((f.stem,
                    f"http://{onde}:{host}" if host else None,
                    href or None))
    return out


def manager_var(nome):
    """A variable of the systemd --user manager's environment, or "".

    That is where Quadlet expands `${VAR}` in `Volume=`, not this process's
    environment. `show-environment` answers for the manager as it is now; a
    file just written to environment.d only reaches it on the daemon-reload
    the install is about to run, so those files are read too.
    """
    if SANDBOX:
        return ""
    saida = run_read(["systemctl", "--user", "show-environment"]) or ""
    m = re.search(rf"^{re.escape(nome)}=(.*)$", saida, re.M)
    if m and m.group(1).strip():
        return m.group(1).strip()
    for conf in sorted((Path.home() / ".config/environment.d").glob("*.conf")):
        try:
            m = re.search(rf"^{re.escape(nome)}=(.*)$", conf.read_text(), re.M)
        except OSError:
            continue
        if m and m.group(1).strip():
            return os.path.expandvars(m.group(1).strip().strip('"'))
    return ""


def resolve_vars(path):
    """`path` with every ${VAR} replaced by the manager's value, or None if one is unset."""
    nomes = re.findall(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}", path)
    valores = {n: manager_var(n) for n in nomes}
    if not all(valores.values()):
        return None
    return re.sub(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}", lambda m: valores[m.group(1)], path)


def missing_vars(s):
    """[(variable, host path)] for Volume= paths naming a variable nobody set.

    Unset, systemd substitutes an empty string: downtify's
    `${MEDIA_DATA_DIR}/downloads` became `/downloads`, podman answered
    `statfs /downloads: no such file or directory`, and the install had already
    copied the unit, pulled the image and restarted into that.
    """
    faltam = []
    for path, is_file in s.volumes():
        if is_file is None:
            for nome in re.findall(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}", path):
                if not manager_var(nome):
                    faltam.append((nome, path))
    return faltam


def var_default(s, nome):
    """The default `[vars]` in app.json gives for a variable, `~` expanded, or ""."""
    if not s.ini.has_section("vars"):
        return ""
    bruto = s.ini.get("vars", nome, fallback="").strip()
    return os.path.expanduser(bruto) if bruto else ""


def ask_vars(s, faltam):
    """Asks for each missing Volume= variable and writes it to environment.d.

    Where the media lives is the one path decision the media apps leave to you,
    so it is asked, not assumed — with the default its README already gives
    one Enter away. Written as an absolute path: a Volume= with a space in it
    is cut at the space, and a relative one resolves against nothing useful.
    Returns False when the answer was left empty, so the install stops.
    """
    for nome in sorted({n for n, _ in faltam}):
        usos = ", ".join(p for n, p in faltam if n == nome)
        padrao = var_default(s, nome)
        say(f"\n  {nome}  ({usos})")
        while True:
            # loc() by hand: input() does not go through say()
            valor = input(loc("  path") + (f" [{padrao}]" if padrao else "") + ": ").strip() or padrao
            if not valor:
                return False
            erro = var_problem(s, nome, valor)
            if erro:
                say(f"  {erro}")
                continue
            conf, valor = save_var(s, nome, valor)
            if conf is None:
                say(loc("  no spaces: Volume= would cut the path there"))
                continue
            break
        say(f"  -> {conf}: {nome}={valor}")
    return True


def var_problem(s, nome, valor):
    """Why `valor` does not fit the `ask` entry of the variable `nome` (app.json), or None."""
    campo = (s.manifest.get("ask") or {}).get(nome)
    return manifest.check_value(campo, valor.strip(), "pt" if qhui.PTBR else "en") if campo else None


def save_var(s, nome, valor):
    """(environment.d file, absolute path) after writing `nome=valor`, or (None, None).

    None means the path holds whitespace — a Volume= with a space in it is cut
    at the space. Written as an absolute path: a relative one resolves against
    nothing useful. Shared by the terminal (ask_vars) and the store, so the two
    cannot disagree on what a valid answer is.
    """
    valor = os.path.abspath(os.path.expanduser(valor.strip()))
    if any(c.isspace() for c in valor):
        return None, None
    # s.home, not Path.home(): under --prefix the answer belongs to the sandbox.
    conf = s.home / ".config/environment.d" / f"{s.dir.name}.conf"
    conf.parent.mkdir(parents=True, exist_ok=True)
    with conf.open("a") as f:
        f.write(f"{nome}={valor}\n")
    return conf, valor


def find_tailnet():
    """$TAILNET, or environment.d if the session has not reloaded yet.

    Substituting an empty string is the silent failure mode the root README
    describes for homepage.href — better to warn loudly and leave the
    placeholder in place.
    """
    # Under --prefix nothing real may be read: the sandbox is documented as
    # "test without touching the real one", and this call reached the actual
    # $HOME — writing the live tailnet name into the sandbox .env files and
    # printing it to the terminal. CLAUDE.md records that exact leak, "num
    # bloco que mostrava a saída do install.py", and CI builds one sandbox per
    # app this way. The placeholder is also what a rehearsal should show.
    if SANDBOX:
        return ""
    value = os.environ.get("TAILNET", "").strip()
    if not value:
        conf = Path.home() / ".config/environment.d/tailnet.conf"
        if conf.exists():
            m = re.search(r"^TAILNET=(.*)$", conf.read_text(), re.M)
            value = m.group(1).strip() if m else ""
    # `<your-tailnet>` is the placeholder every README and .env.example carries,
    # and pasting the example line verbatim is the obvious way to set it. A DNS
    # label cannot hold `<`, so the value is never real — treated as unset it
    # gets the warning the empty case already prints, instead of building a
    # homepage.href out of the placeholder and looking like it worked.
    return "" if value.startswith("<") or value.endswith(">") else value


# --------------------------------------------------------------------------

def selftest():
    _selftest_podman()
    _selftest_permissions()
    _selftest_env_types()
    _selftest_failures()
    _selftest_receipt()
    _selftest_tz()
    """Checks the internal-port -> host-port match, which is the part of
    `addresses()` that is easy to get silently wrong."""
    import tempfile, types
    with tempfile.TemporaryDirectory() as d:
        dd = Path(d)
        # traccar: publishes the web port AND the OsmAnd protocol; only the web
        # one must come out
        (dd / "x.container").write_text(
            "[Container]\n"
            "PublishPort=8099:8082\n"
            "PublishPort=5056:5055/udp\n"
            "Label=tsdproxy.name=x\n"
            "Label=tsdproxy.port.web=443/https:8082/http\n")
        # a broker with no web: must not show up
        (dd / "y.container").write_text("[Container]\nPublishPort=1884:1883\n")
        # a backend that names a node but only for its own protocol ports: not a UI
        (dd / "z.container").write_text(
            "[Container]\nPublishPort=33010:33010\nPublishPort=33020:33020/udp\n"
            "Label=tsdproxy.name=backend\nLabel=tsdproxy.port.sync=33010/tcp:33010/tcp\n")
        # like tsdproxy itself: a node name, no port labels, a single published port
        (dd / "w.container").write_text(
            "[Container]\nPublishPort=8080:8080\n"
            "Label=tsdproxy.name=dash\n")
        # .units, because addresses() now narrows to the picked unit like
        # every other accessor instead of re-globbing the folder.
        fake = types.SimpleNamespace(dir=dd, units=sorted(dd.glob("*.container")))
        r = {u: (l, t) for u, l, t in addresses(fake, "your-tailnet")}
        assert set(r) == {"x", "w"}, r
        assert r["x"][0].endswith(":8099"), r          # the web port, not OsmAnd's
        assert r["x"][1] == "https://x.your-tailnet.ts.net", r
        assert r["w"][0].endswith(":8080"), r          # single port, no label
        assert r["w"][1] == "https://dash.your-tailnet.ts.net", r
        no_tail = {u: t for u, _, t in addresses(fake, "")}
        assert no_tail["x"] is None, "without TAILNET it must not invent a URL"

    # store_secret: no trailing \n (it becomes part of the password) and owner-only
    global SANDBOX
    SANDBOX = True
    with tempfile.TemporaryDirectory() as d:
        svc = types.SimpleNamespace(home=Path(d), name="app")
        store_secret(svc, "app-token", "abc:123")
        f = Path(d) / ".config/containers/secrets/app/token.txt"
        assert f.read_text() == "abc:123", repr(f.read_text())
        assert f.stat().st_mode & 0o777 == 0o600, oct(f.stat().st_mode)
    SANDBOX = False

    # A stack of several VMs with a login and a question per unit: the shape these tests need from a multi-unit folder with its own
    # settings, built here so they do not depend on which apps the repository happens to ship. The real apps stay visible beside it.
    global APPS
    _apps_reais = APPS
    _fx = ROOT / ".qh-selftest-fixture"          # inside the repository: paths are shown relative to it
    shutil.rmtree(_fx, ignore_errors=True)
    _fx.mkdir()
    import atexit
    atexit.register(shutil.rmtree, _fx, True)
    for _p in _apps_reais.iterdir():
        if _p.is_dir():
            (_fx / _p.name).symlink_to(_p)
    _vm = _fx / "vm"
    _vm.mkdir()
    for _u, _vols in (("windows", ("storage", "oem", "shared")), ("macos", ("storage",)), ("qemu", ("storage",)), ("chromeos", ("storage",))):
        (_vm / f"vm-{_u}.container").write_text(
            f"[Unit]\nDescription=x\n\n[Container]\nImage=docker.io/x/{_u}\nContainerName=vm-{_u}\nEnvironmentFile=%h/.config/containers/env/vm-{_u}.env\n"
            + (f"Secret=vm-{_u}-password,type=env,target=PASSWORD\n" if _u in ("windows", "chromeos") else "")
            + "".join(f"Volume=%h/.config/containers/volumes/vm/{_u}/{v}:/{v}:Z\n" for v in _vols) + "\n[Install]\nWantedBy=default.target\n")
        (_vm / f"vm-{_u}.env.example").write_text("RAM_SIZE=4G\n")
    _opts = lambda *o: [{"value": x, "label": f"label {x}"} for x in o]
    (_vm / "app.json").write_text(json.dumps({
        "title": "VM", "short_desc": {"en": "x", "pt": "x"}, "description": {"en": "x", "pt": "x"}, "category": "Self-Hosting Platforms",
        "secrets": {"vm-windows-password": "rand-alnum 20", "vm-chromeos-password": "rand-alnum 20"},
        "units": {
            "vm-windows": {"login": {"user": "Docker", "password": "vm-windows-password"},
                           "choices": {"VERSION": {"question": "q", "options": [{"value": "11", "label": "Windows 11"}, {"value": "xp", "label": "Windows XP Professional — 0.6 GB"}]},
                                       "LANGUAGE": {"question": "q", "options": ["English", "Portuguese"]}}},
            "vm-chromeos": {"login": {"user": "admin", "password": "vm-chromeos-password"}},
            "vm-macos": {"choices": {"VERSION": {"question": "q", "options": ["15", "14"]}}},
            "vm-qemu": {"choices": {"BOOT": {"question": "q", "options": ["alpine", "ubuntu"]}}}}}))
    APPS = _fx

    # find_app: a folder, a unit basename, and something that is neither
    assert find_app("toolbx") == ("toolbx", None)
    assert find_app("toolbx-ubuntu") == ("toolbx", "toolbx-ubuntu")
    assert find_app("nope") == (None, None)
    # the folder wins when a unit shares its name (apps/openwa/openwa.container)
    assert find_app("openwa") == ("openwa", None)

    # picking one unit narrows the volumes to that unit's, and drops the other
    # units' .example files instead of calling them undeclared
    with tempfile.TemporaryDirectory() as d:
        full = Service("vm", prefix=d)
        one = Service("vm", prefix=d, only="vm-windows")
        assert len(one.units) < len(full.units), (len(one.units), len(full.units))
        assert one.main_unit().stem == "vm-windows", one.main_unit()
        assert one.unit_dest == full.unit_dest, "a picked unit stays in the stack's folder"
        # The resolved ones are this unit's.
        assert all("/vm/windows" in p for p, t in one.volumes() if t is not None), one.volumes()
        # A ${VAR} volume comes back classified (is_file None) instead of being dropped.
        assert any(t is None for _, t in Service("downtify", prefix=d).volumes()), "the ${VAR} volume is kept"
        assert all(t is not None for _, t in one.examples()), one.examples()

    # What --purge may delete is fenced to the volumes directory, the same way
    # volume_roots() is. Unfenced, a folder whose unit declares a wider `%h`
    # mount — zerobyte reads ~/.config/containers/volumes to back it up — put
    # every service's data one `--purge` away, behind a confirmation that only
    # asks for this app's name.
    with tempfile.TemporaryDirectory() as d:
        pasta = Path(d) / "apps" / "cercado"
        pasta.mkdir(parents=True)
        (pasta / "cercado.container").write_text(
            "[Container]\nImage=x:1\n"
            "Volume=%h/.config/containers/volumes/cercado/data:/data:Z\n"
            "Volume=%h/.config/containers/volumes:/sources:ro\n"
            "Volume=%h/.config/rclone:/rclone:ro\n")
        (pasta / "cercado-worker.container").write_text(
            "[Container]\nImage=x:1\n"
            "Volume=%h/.config/containers/volumes/cercado/w:/w:Z\n")
        antes = APPS
        globals()["APPS"] = Path(d) / "apps"
        try:
            own = Service("cercado", only="cercado").exclusive_volumes()
        finally:
            globals()["APPS"] = antes
        assert all("/volumes/cercado" in p for p in own), own
        assert not any(p.endswith("/containers/volumes") or p.endswith("/rclone")
                       for p in own), f"a purge must not reach outside: {own}"

    # [choices]: the question, the options, and set_env_value replacing a
    # commented-out line rather than appending a second one
    ch = Service("vm").choices()
    keys = sorted({k for _, k, _, _ in ch})
    assert keys == ["BOOT", "LANGUAGE", "VERSION"], keys
    # the same key asked twice, scoped to different units, is the whole point
    versions = {u for u, k, _, _ in ch if k == "VERSION"}
    # membership, not equality: a new unit asking VERSION is not a regression
    assert {"vm-windows", "vm-macos"} <= versions, versions
    win = next(o for u, k, _, o in ch if k == "VERSION" and u == "vm-windows")
    mac = next(o for u, k, _, o in ch if k == "VERSION" and u == "vm-macos")
    assert win[0][0] == "11" and ("xp", "Windows XP Professional — 0.6 GB") in win, win[0]
    assert mac[0][0] == "15" and win != mac, mac[0]
    boot = next(o for u, k, _, o in ch if k == "BOOT")
    assert boot[0][0] == "alpine", boot[0]            # first option is the default
    lang = next(o for _, k, _, o in ch if k == "LANGUAGE")
    assert lang[0] == ("English", ""), lang[0]        # a bare value keeps an empty label

    # a pinned tag is the same bytes forever; a moving one is not, and skipping
    # its pull is how `--update` silently keeps yesterday's build
    assert not moving_tag("ghcr.io/x/y:1.5.1-stable")
    assert not moving_tag("docker.io/dockurr/windows:6.04")
    assert moving_tag("ghcr.io/wallacepnts/vaultzap:latest")
    assert moving_tag("ghcr.io/x/y:main")
    # no tag at all means :latest, and the registry port must not read as one
    assert moving_tag("ghcr.io/x/y")
    assert not moving_tag("registry:5000/x/y:2.1")
    # One list now, shared with updates.py, which was two entries longer
    assert moving_tag("ghcr.io/karakeep-app/karakeep-chrome:release")
    assert moving_tag("docker.io/x/y:stable")
    # a digest pins the bytes whatever the tag says
    assert not moving_tag("quay.io/toolbx/arch-toolbox@sha256:" + "a" * 64)
    assert not moving_tag("docker.io/valkey/valkey:9@sha256:" + "b" * 64)

    # what show_secrets() gates on: names when there are any, nothing otherwise
    assert Service("filebrowser").secrets() == ["filebrowser-admin-password",
                                                "filebrowser-jwt-secret"]
    assert Service("toolbx").secrets() == []
    # [login] picks the one secret worth printing; without the section, none
    assert Service("filebrowser").login() == ("admin", "filebrowser-admin-password")
    assert Service("homebox").login() is None       # prints nothing at all
    # the combined shape: no username of its own, the secret carries both.
    # Synthetic because no shipped service uses it right now — vaultzap did,
    # until upstream replaced its Basic Auth with a login screen, and the
    # commented-out Basic Auth path in its unit is one uncomment from needing
    # it again.
    combined = Service("vaultzap")
    combined.ini = manifest.View({"login": {"credentials": "x-basic-auth"}})
    assert combined.login() == (None, "x-basic-auth")

    # --ask-secrets swaps the generate step for a prompt, and only with a
    # terminal to prompt on
    with tempfile.TemporaryDirectory() as d:
        # SANDBOX so secret_exists() answers the same on any host: the first
        # version of this test read the real podman, and passed only while both
        # secrets happened to exist.
        antes_sb = SANDBOX
        try:
            SANDBOX = True
            fb = Service("filebrowser", d)
            passos = lambda **kw: [t for t, _ in plan_install(fb, None, **kw)[0]]
            plain = [t for t in passos() if t.startswith("podman secret create")]
            asked = [t for t in passos(interactive=True, ask_secrets=True)
                     if t.startswith("ask for the value")]
            assert len(plain) == 2, plain          # senha e chave do JWT
            assert len(asked) == len(plain), (asked, plain)
        finally:
            SANDBOX = antes_sb
        # without a terminal the flag is ignored rather than silently skipping
        assert passos(ask_secrets=True) == passos()

    # tailscale_steps() reads the host, so the values vary; the shape must not
    passos = tailscale_steps()
    assert len(passos) == 3, passos
    for feito, titulo, cmds in passos:
        assert isinstance(feito, bool) and titulo and isinstance(cmds, list)
        assert feito == (not cmds), (feito, cmds)   # pendente sempre traz o comando

    # one login per unit, where a stack has more than one
    def _login(nome):
        pasta, only = find_app(nome)
        return Service(pasta, None, only).login()
    assert _login("vm-windows") == ("Docker", "vm-windows-password")
    assert _login("vm-chromeos") == ("admin", "vm-chromeos-password")
    assert _login("vm-macos") is None                  # essa não tem senha
    # a password with no username: koffan and fmd-server returned None before
    assert Service("koffan").login() == ("", "koffan-password")
    assert Service("fmd-server").login() == ("", "fmd-server-registration-token")
    assert Service("proxmox").login() == ("root", "proxmox-root-password")

    # drift: a unit installed under one rule is the others' drift. In a sandbox,
    # because the real host may have nothing installed — which is every CI run.
    with tempfile.TemporaryDirectory() as d:
        s = Service("memos", prefix=d)
        s.unit_dest.mkdir(parents=True, exist_ok=True)
        write_unit(s.units[0], s.unit_dest / "memos.container", "local", True)
        assert access_drift("local", d) == []
        assert access_drift("tailnet", d) == ["memos"]
        assert access_drift("both", d) == ["memos"]

    # --status reads the host, so the numbers vary; the shape must not
    assert callable(show_status)
    assert run_read(["true"]) == ""
    assert run_read(["false"]) is None
    assert run_read(["comando-que-nao-existe-xyz"]) is None

    # every app's catalog group is one we have a Portuguese name for, and no unit still carries the old labels
    for pasta in APPS.iterdir():
        if pasta.is_dir():
            g = (manifest.load(pasta).get("category") or "").strip()
            assert not g or g in CATEGORIAS, (pasta, g)
    for u in APPS.glob("*/*.container"):
        assert not re.search(r"(?m)^#?\s*Label=(homepage|wud)\.", u.read_text()), u

    # a picked unit backs up its own data, and nothing a sibling shares
    with tempfile.TemporaryDirectory() as d:
        s = Service("vm", prefix=d, only="vm-windows")
        assert s.exclusive_envs() == [str(Path(d) / ".config/containers/env/vm-windows.env")]
        assert [f.name for f in s.secret_files()] == ["windows-password.txt"]
        # authentik's worker has its own env file now (`authentik-worker.env`), which the
        # main unit does not read, so it is the worker's alone; the main one's is not shared either
        assert Service("authentik", prefix=d, only="authentik-worker").exclusive_envs() == [
            str(Path(d) / ".config/containers/env/authentik-worker.env")]
        # and a unit that shares a directory is still refused by the caller
        assert Service("authentik", prefix=d, only="authentik-worker").shared_volumes()
        assert Service("vm", prefix=d, only="vm-windows").shared_volumes() == []

    # secrets are created in the manifest's order: influxdb's token file is made from its token, which must exist first
    assert Service("influxdb").secrets() == ["influxdb-token", "influxdb-admin-token-file"]

    # --harden refuses a hardening under which the container answers but most of its processes are gone
    assert lost_processes(20, 8) and not lost_processes(20, 15) and not lost_processes(3, 1) and not lost_processes(None, 2) and not lost_processes(20, None)

    # a [config] destination is a file, even with no .example next to it
    ot = Service("owntracks")
    js = next(c for c, _ in ot.volumes() if c.endswith("frontend-config.js"))
    assert dict(ot.volumes())[js] is True, "senão o mkdir cria um diretório com o nome do arquivo"
    assert js in ot.config_dests()
    assert Service("actual-budget").config_dests() == set(), "sem [config], nada"

    # in sync means the file matches AND a container answers for it
    with tempfile.TemporaryDirectory() as d:
        u = Service("memos", prefix=d).units[0]
        alvo = Path(d) / u.name
        assert not unit_current(u, alvo, "both", False), "não instalado"
        alvo.write_bytes(unit_bytes(u, "both", False))
        assert not unit_current(u, alvo, "both", False), "arquivo bate, container nenhum responde"
        alvo.write_bytes(b"[Container]\nImage=outra\n")
        assert not unit_current(u, alvo, "both", False), "arquivo diferente"
        # a .network has no container, so the file is the whole answer
        rede = next(x for x in Service("tsdproxy").units if x.suffix == ".network")
        alvo = Path(d) / rede.name
        alvo.write_bytes(unit_bytes(rede, "both", False))
        assert unit_current(rede, alvo, "both", False)

    # a unit left where the service used to live is found, and only that one
    with tempfile.TemporaryDirectory() as d:
        s = Service("tsdproxy", prefix=d)
        base = Path(d) / ".config/containers/systemd"
        (base / "tsdproxy").mkdir(parents=True)
        (base / "tsdproxy" / "tsdproxy.container").write_text("atual")
        (base / "outro-app.container").write_text("de outro serviço")
        assert s.strays() == []
        (base / "tsdproxy.container").write_text("a que ficou pra trás")
        assert [p.parent for p in s.strays()] == [base]
        assert [p.name for p in s.strays()] == ["tsdproxy.container"]

    # The tailnet probes run in parallel and must still come back in the order
    # they were asked. Someone reaching for as_completed would get them in the
    # order they finished, which shuffles the report — the slowest service
    # would be listed last whatever its position.
    import http.server
    import socketserver
    import threading
    from concurrent.futures import ThreadPoolExecutor as _Pool

    class _H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            atraso, _, codigo = self.path.strip("/").partition("/")
            time.sleep(int(atraso) / 100)
            self.send_response(int(codigo))
            self.end_headers()

        def log_message(self, *a):
            pass

    class _S(socketserver.ThreadingTCPServer):
        allow_reuse_address = True
        daemon_threads = True

    with _S(("127.0.0.1", 0), _H) as srv:
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        porta = srv.server_address[1]
        # Decreasing delays: finishing order is the reverse of asking order.
        pedidos = [(20, 200), (15, 404), (10, 500), (5, 301), (0, 200)]
        urls = [f"http://127.0.0.1:{porta}/{d}/{c}" for d, c in pedidos]
        with _Pool(max_workers=8) as pool:
            codigos = list(pool.map(sonda_http, urls))
        srv.shutdown()
    assert codigos == [str(c) for _, c in pedidos], codigos

    # argparse's own words. Rendering real help is what catches a Python whose
    # literals no longer match our keys — the table would silently miss instead.
    antes_pt, guardado = qhui.PTBR, (argparse._, argparse.ngettext)
    try:
        qhui.PTBR = True
        qhui.argparse_ptbr()
        texto = argparse.ArgumentParser(prog="qh").format_help()
        for esperado in ("uso: ", "opções:", "mostra esta ajuda"):
            assert esperado in texto, (esperado, texto)
    finally:
        qhui.PTBR = antes_pt
        argparse._, argparse.ngettext = guardado

    # removing one unit of a folder touches only what is that unit's own
    def _um(nome):
        pasta, only = find_app(nome)
        return Service(pasta, None, only)
    assert [str(x).split("/volumes/")[-1] for x in _um("vm-qemu").exclusive_volumes()] \
        == ["vm/qemu/storage"], "só o diretório da unit"
    assert _um("vm").exclusive_volumes() is None, "pasta inteira não filtra"
    # sharing is not the inverse of owning: the tika unit declares no Volume= at all,
    # so both lists are empty and --remove on it alone is safe
    assert _um("paperless-ngx-tika").exclusive_volumes() == []
    assert _um("paperless-ngx-tika").shared_volumes() == []
    assert [str(x).split("/volumes/")[-1] for x in _um("authentik-worker").shared_volumes()] \
        == ["authentik/data"], "o worker grava no mesmo diretório do authentik"
    assert _um("vm-qemu").shared_volumes() == []
    # ${MEDIA_DATA_DIR} é a biblioteca compartilhada, nunca alvo de purge
    assert not any("$" in str(x) for x in Service("downtify").exclusive_volumes() or [])

    # the repo column compares against what an install would write, not the raw
    # file: --access tailnet comments the proxied port out, and a byte compare
    # would report every service as changed forever
    with tempfile.TemporaryDirectory() as d:
        src = APPS / "memos" / "memos.container"
        alvo = Path(d) / "memos.container"
        write_unit(src, alvo, "tailnet", False)
        assert alvo.read_bytes() != src.read_bytes(), "tailnet comenta a porta"
        assert unit_bytes(src, "tailnet", False) == alvo.read_bytes()
        # `both` changes nothing, in either language: the unit carries no display text to translate
        antes_pt = qhui.PTBR
        try:
            for pt in (False, True):
                qhui.PTBR = pt
                assert unit_bytes(src, "both", False) == src.read_bytes()
        finally:
            qhui.PTBR = antes_pt

    # verbs are a closed set too: `remove` is a substring of half the sentences
    import qhui as _v
    b = _v.PTBR
    try:
        _v.PTBR = True
        assert verbo("remove", 1) == "remoção" and verbo("remove", 3) == "remoções"
        assert loc("remove it in the Tailscale admin") == "remove it in the Tailscale admin"
        _v.PTBR = False
        assert verbo("remove", 1) == "remove" and verbo("remove", 2) == "removes"
    finally:
        _v.PTBR = b

    # status words are looked up whole: `up` is a substring of `update`, and
    # the phrase translator once turned an update summary into "1 no ardate"
    import qhui as _u
    a = _u.PTBR
    try:
        _u.PTBR = True
        assert est("up") == "no ar" and est("update") == "update"
        assert loc("update") == "atualização" or "update" in loc("update")
    finally:
        _u.PTBR = a

    # colour never reaches a pipe, and never changes the text itself
    import qhui as _ui
    antes_cor = _ui.COLOR
    try:
        _ui.COLOR = False
        assert _ui.red("x") == "x" and _ui.green("y") == "y"
        _ui.COLOR = True
        assert _ui.red("x") == "\033[31mx\033[0m"
        assert len("x") == 1                       # o texto não muda, só o entorno
    finally:
        _ui.COLOR = antes_cor

    # --update on a service that is not installed does nothing: copying the
    # unit without its volumes leaves systemd restarting it to the start limit
    with tempfile.TemporaryDirectory() as d:
        passos, avisos = plan_update(Service("freshrss", d))
        assert passos == [] and avisos, (passos, avisos)

    # --update creates a [config] file the host lacks — Postiz's nginx.conf, which
    # the new unit mounts — left to the host user (UserNS=keep-id, no chown), and never rewrites one it has
    with tempfile.TemporaryDirectory() as d:
        h = Path(d)
        un = h / ".config/containers/systemd/postiz"
        un.mkdir(parents=True)
        for u in (APPS / "postiz").glob("*.container"):
            (un / u.name).write_text(u.read_text())
        alvo = h / ".config/containers/volumes/postiz/config/nginx.conf"
        passos, _ = plan_update(Service("postiz", h))
        cps = [t for t, _ in passos if "nginx.conf" in t and t.startswith("cp ")]
        assert len(cps) == 1 and "(new in this version)" in cps[0] and "chown" not in cps[0], cps  # keep-id: the file is the host user's, no chown
        alvo.parent.mkdir(parents=True)
        alvo.write_text("do usuário\n")
        passos, _ = plan_update(Service("postiz", h))
        assert not [t for t, _ in passos if "nginx.conf" in t and t.startswith("cp ")], \
            "an existing config is the user's: --update must not touch it"

    # the summary classifies the steps it already prints; a step that no rule
    # matches would vanish from it silently
    assert classificar("mkdir -p /x") == "directories"
    assert classificar("cp a -> b") == "units and files copied"
    assert classificar("podman pull x") == "images pulled"
    assert classificar("systemctl --user restart x  (follows the log)") == "services restarted"
    assert classificar("systemctl --user daemon-reload") is None
    assert set(SINGULAR) == {r for _, r in FEITO} | ROTULOS, \
        "every label — matched or stated — needs a singular"

    # the form's view of a .env: active, optional (commented) and the help above each
    env = parse_env("# Zone.\nTZ=UTC\n\n# Optional.\n# Pick one.\n# PORT=8080\n#   BOOT=alpine\nTZ=other\n")
    assert [(e["key"], e["value"], e["active"]) for e in env] == [
        ("TZ", "UTC", True), ("PORT", "8080", False), ("BOOT", "alpine", False)], env
    assert env[0]["help"] == "Zone." and env[1]["help"] == "Optional. Pick one."
    assert parse_env("# A=1\nA=2\n")[0] == {"key": "A", "value": "2", "active": True, "help": "", "type": "text"}, \
        "the active line wins over a commented one"
    assert parse_env("# Leave it true until the first account exists\n") == []
    bi = parse_env("# en: The zone.\n# more of it\n# pt: O fuso.\n# e mais\nTZ=UTC\n\n# Plain.\nB=1\n")
    assert bi[0]["help"] == "The zone. more of it" and bi[0]["help_pt"] == "O fuso. e mais" and "help_pt" not in bi[1] and bi[1]["help"] == "Plain.", bi

    # the deprecation notice: English by default, its own Portuguese when there is one
    from configparser import ConfigParser
    ini = ConfigParser(interpolation=None)
    assert deprecation(ini) is None
    ini.read_string("[store]\nscreenshots = https://a.example/x.png\n")
    assert deprecation(ini) is None, "another [store] key does not deprecate"
    ini.read_string("[store]\ndeprecated = Archived upstream.\n")
    assert deprecation(ini) == {"en": "Archived upstream.", "pt": "Archived upstream."}, "no pt: the English one stands in"
    ini.read_string("[store]\ndeprecated = Archived upstream.\ndeprecated_pt = Arquivado no upstream.\n")
    assert deprecation(ini) == {"en": "Archived upstream.", "pt": "Arquivado no upstream."}
    ini.read_string("[store]\ndeprecated =   \n")
    assert deprecation(ini) is None, "an empty reason is not a deprecation"

    # every preflight message has a Portuguese entry: `say` falls back to English without a word
    for aviso in (SEM_TAILNET, SEM_TAILSCALE, TAILSCALED_PARADO):
        assert aviso in PT, f"no Portuguese for the preflight message: {aviso[:40]}..."
    antes_pt = qhui.PTBR
    qhui.PTBR = True
    try:
        assert loc("host port 80 is below this kernel's unprivileged floor (1024) — rootless "
                   "cannot bind it. Lower the floor once: sudo sysctl -w x=80") == \
            "porta do host 80 está abaixo do piso de portas sem privilégio deste kernel (1024) — o " \
            "rootless não consegue abrir. Baixe o piso uma vez: sudo sysctl -w x=80"
    finally:
        qhui.PTBR = antes_pt

    # unset_env_value comments a key out, and set_env_value brings it back
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "x.env"
        f.write_text("A=1\nB=2\n")
        unset_env_value(f, "A")
        assert f.read_text() == "# A=1\nB=2\n"
        set_env_value(f, "A", "3")
        assert f.read_text() == "A=3\nB=2\n", f.read_text()

    # the saved rule: command line beats it, it beats what the host has
    with tempfile.TemporaryDirectory() as d:
        h = Path(d)
        assert saved_access(h) is None
        save_access("local", h)
        assert saved_access(h) == "local"
        (h / ".config/quadlet-homelab/access").write_text("lixo\n")
        assert saved_access(h) is None, "valor inválido não vale como regra"
        # per-service exceptions: beside the rule, never in place of it
        save_access("tailnet", h)
        save_app_access("vaultwarden", "local", h)
        save_app_access("memos", "both", h)
        assert saved_access(h) == "tailnet", "the exceptions do not move the rule"
        assert app_accesses(h) == {"vaultwarden": "local", "memos": "both"}
        save_access("both", h)
        assert app_accesses(h) == {"vaultwarden": "local", "memos": "both"}, \
            "changing the rule keeps the exceptions"
        save_app_access("memos", None, h)
        assert app_accesses(h) == {"vaultwarden": "local"} and saved_access(h) == "both"
        assert effective_access(Service("vaultwarden", h)) == ("local", True), \
            "an exception outranks the rule"
        assert effective_access(Service("vaultwarden", h), "tailnet") == ("tailnet", False), \
            "and --access outranks the exception"
        assert effective_access(Service("memos", h))[0] == "both", "the rest follow the rule"

    # an update keeps the mode it finds, unless --access says otherwise
    with tempfile.TemporaryDirectory() as d:
        src, alvo = APPS / "adguardhome" / "adguardhome.container", Path(d) / "a.container"
        assert installed_access(alvo, src) is None             # nada instalado
        # (mode, href_local), recovered by rendering the combinations and
        # matching the bytes — not by grepping for the comments the render
        # leaves, which 19 containers never receive.
        for modo in ACCESS_MODES:
            write_unit(src, alvo, modo, False)
            assert installed_access(alvo, src)[0] == modo, modo
        write_unit(src, alvo, "tailnet", True)
        assert installed_access(alvo, src) == ("both", False), "--href-local is `both` now: the same bytes"
        # A unit no mode changes says so, instead of guessing "both".
        sidecar = APPS / "immich" / "immich-postgres.container"
        write_unit(sidecar, alvo, "local", False)
        assert installed_access(alvo, sidecar) == (None, False), \
            "no tsdproxy label: the mode cannot be told from the bytes"

    # only the proxied port is hidden, and only on the tailnet: a unit that also
    # publishes DNS, MQTT or a torrent port keeps those in every mode
    with tempfile.TemporaryDirectory() as d:
        src = APPS / "adguardhome" / "adguardhome.container"
        for modo, escondida in (("tailnet", True), ("local", False), ("both", False)):
            alvo = Path(d) / f"{modo}.container"
            write_unit(src, alvo, modo, False)
            linhas = [l for l in alvo.read_text().splitlines() if "PublishPort" in l]
            web = [l for l in linhas if l.rstrip().endswith("3006:3000/tcp")]
            # by the container port, not the host one: the host side is
            # ${AGH_DNS_BIND} now, and the point of the test is that a port
            # nobody proxies stays open in every mode.
            dns = [l for l in linhas if l.rstrip().endswith((":53/tcp", ":53/udp"))]
            assert len(web) == 1 and len(dns) == 2, (modo, linhas)
            assert web[0].startswith("#") is escondida, (modo, web)
            assert not any(l.startswith("#") for l in dns), (modo, dns)

    # the language layer: longest phrase wins, and a path is never mangled
    antes = qhui.PTBR
    try:
        qhui.PTBR = True
        assert loc("act on ALL the services in apps/") == "age sobre TODOS os serviços de apps/"
        assert loc("the services") == "os serviços"
        # um caminho que contém uma palavra traduzível continua intacto
        assert loc("mkdir -p /home/x/install/data") == "mkdir -p /home/x/install/data"
        qhui.PTBR = False
        assert loc("act on ALL the services in apps/") == "act on ALL the services in apps/"
    finally:
        qhui.PTBR = antes

    # what the already-installed guard gates on, in both layouts
    with tempfile.TemporaryDirectory() as d:
        flat, stack = Service("filebrowser", d), Service("vm", d)
        assert flat.installed() == [] and stack.installed() == []
        flat.unit_dest.mkdir(parents=True, exist_ok=True)
        (flat.unit_dest / "filebrowser.container").touch()
        assert len(flat.installed()) == 1, flat.installed()
        # the flat unit sits in the same directory the stack's parent is, and
        # must not be mistaken for one of the stack's own
        assert stack.installed() == [], stack.installed()
        stack.unit_dest.mkdir(parents=True, exist_ok=True)
        (stack.unit_dest / "vm-macos.container").touch()
        assert len(stack.installed()) == 1 < len(stack.units)

    with tempfile.TemporaryDirectory() as d:
        env = Path(d) / "x.env"
        env.write_text("VERSION=11\n# LANGUAGE=Portuguese\nRAM_SIZE=4G\n")
        set_env_value(env, "VERSION", "core11")
        set_env_value(env, "LANGUAGE", "French")
        set_env_value(env, "CPU_CORES", "4")
        got = env.read_text().splitlines()
        assert got[0] == "VERSION=core11", got
        assert got[1] == "LANGUAGE=French", got       # the commented line, uncommented
        assert got.count("LANGUAGE=French") == 1, got
        assert got[-1] == "CPU_CORES=4", got          # absent key is appended

        # a commented illustration must not win over the real setting below it
        env.write_text("#   BOOT=https://example.com/x.iso\nBOOT=alpine\n")
        set_env_value(env, "BOOT", "arch")
        got = env.read_text().splitlines()
        assert got == ["#   BOOT=https://example.com/x.iso", "BOOT=arch"], got

    # images(): dedup, order, and skipping a `.build`/`.image` reference
    with tempfile.TemporaryDirectory() as d:
        fake = types.SimpleNamespace()
        fake.ds = [("Image", "docker.io/a/b:1"), ("Volume", "x:y"),
                   ("Image", "docker.io/a/b:1"), ("Image", "quay.io/c/d:2"),
                   ("Image", "local.build")]
        assert Service.images(fake) == ["docker.io/a/b:1", "quay.io/c/d:2"], \
            Service.images(fake)

    # waits_for_health / container_name: which units get the log followed
    with tempfile.TemporaryDirectory() as d:
        u = Path(d) / "svc.container"
        u.write_text("[Container]\nImage=x\nContainerName=my-app\nNotify=healthy\n")
        assert waits_for_health(u) is True
        assert container_name(u) == "my-app"
        u.write_text("[Container]\nImage=x\nNotify=healthy\n")
        assert container_name(u) == "svc", "no ContainerName= means the unit basename"
        u.write_text("[Container]\nImage=x\n")
        assert waits_for_health(u) is False, "no Notify=healthy means no waiting to narrate"

    # published_port: the host side, and the forms that have no host side
    # One parser now, shared with check.py: the two used to disagree about the
    # return type AND about a variable host side.
    assert published_port("445:445") == ("445", "tcp")
    assert published_port("69:69/udp") == ("69", "udp")
    assert published_port("127.0.0.1:8082:80") == ("8082", "tcp")
    assert published_port("69") is None, "a bare port is picked by Podman"
    assert published_port("${AGH_DNS_BIND}:53/udp") == ("${AGH_DNS_BIND}", "udp"), \
        "a variable host side is a port both tools have to see the same way"

    # find_tailnet: the placeholder is the value people actually paste, and
    # accepting it builds a homepage.href that looks right and resolves nowhere.
    _antes = os.environ.get("TAILNET")
    try:
        for ruim in ("<your-tailnet>", "<sua-tailnet>"):
            os.environ["TAILNET"] = ruim
            assert find_tailnet() == "", f"{ruim} is a placeholder, not a tailnet"
        os.environ["TAILNET"] = "example-tailnet"
        assert find_tailnet() == "example-tailnet", "a real name still comes through"
    finally:
        os.environ.pop("TAILNET", None)
        if _antes is not None:
            os.environ["TAILNET"] = _antes

    # secret_ok: no [validate] entry means anything passes; a command that
    # fails refuses and hands back its last line; one that cannot run at all
    # must NOT refuse, or a broken network blocks an install that would work.
    import types as _t
    def _ini(texto, ask=None):
        c = configparser.ConfigParser(interpolation=None); c.optionxform = str
        c.read_string(texto)
        return _t.SimpleNamespace(ini=c, manifest={"ask": ask} if ask else {})
    assert secret_ok(_ini("[secrets]\nk = manual x\n"), "k", "v") == (True, ""), \
        "no [validate] section means no opinion"
    assert secret_ok(_ini("[validate]\nk = shell true\n"), "k", "v") == (True, "")
    # wait_healthy says what it waits for every 10 s, so a long start is not a hung script
    import io, contextlib
    _t0 = [0.0]
    def _agora():
        return _t0[0]
    def _dorme(x):
        _t0[0] += x * 5                         # a fast clock: 2 s of sleep is 10 s of waiting
    _buf = io.StringIO()
    with contextlib.redirect_stdout(_buf):
        _ok, _m = wait_healthy({"u": "c"}, 40, sleep=_dorme, now=_agora, health=lambda u, c: "starting")
    assert _ok is False and "not healthy after 40s" in _m
    assert _buf.getvalue().count("…") >= 2 and "(10s / 40s)" in _buf.getvalue(), _buf.getvalue()
    # the Podman floor of a service: the repository's minimum, or the newest Quadlet key its units use, or what app.json asks
    with tempfile.TemporaryDirectory() as _tmp_d:
        _u = Path(_tmp_d, "x.container"); _u.write_text("[Container]\nImage=x\nNotify=healthy\nImageVolume=ignore\nUmask=0027\n")
        _fake = _t.SimpleNamespace(ini=configparser.ConfigParser(interpolation=None), units=[_u])
        assert min_podman(_fake) == "6.2", min_podman(_fake)
        _u.write_text("[Container]\nImage=x\nImageVolume=ignore\n")
        assert min_podman(_fake) == "6.1", "the newest key sets it"
        _u.write_text("[Container]\nImage=x\nNotify=healthy\nNetworkAlias=a\n")
        assert min_podman(_fake) == MIN_PODMAN == "5.4.2", "an old key asks for nothing: the minimum is 5.4.2"
        _fake.ini.read_string("[store]\nmin_podman = 6.1\n")
        assert min_podman(_fake) == "6.1", "app.json can ask for more"
        # a host older than the floor is refused, for an install and for an update (QH_PODMAN_VERSION stands in for the host)
        _fake = _t.SimpleNamespace(ini=configparser.ConfigParser(interpolation=None), units=[_u])
        _antes_v, _antes_p = os.environ.get("QH_PODMAN_VERSION"), list(_PODMAN)
        try:
            for _v, _velho in (("5.4.1", True), ("5.4.2", False), ("6.1.4", False)):
                os.environ["QH_PODMAN_VERSION"] = _v; _PODMAN.clear()
                assert bool(podman_too_old(_fake)) is _velho, _v
            _u.write_text("[Container]\nImage=x\nUserNS=keep-id:uid=1000,gid=1000\n")
            _dest = Path(_tmp_d, "units")
            os.environ["QH_PODMAN_VERSION"] = "6.2.1"; _PODMAN.clear()
            assert not userns_steps(_fake, _dest), "Podman 6 already runs keep-id:uid= as that user"
            os.environ["QH_PODMAN_VERSION"] = "5.4.2"; _PODMAN.clear()
            for _, _fn in userns_steps(_fake, _dest):
                _fn()
            assert (_dest / "x.container.d/05-userns.conf").read_text() == "[Container]\nUser=1000\nGroup=1000\n"
            assert not userns_steps(_fake, _dest), "written once"
            _u.write_text("[Container]\nImage=x\nUser=0\nUserNS=keep-id:uid=1000,gid=1000\n")
            assert not userns_steps(_fake, _dest), "a unit that names its user keeps it"
        finally:
            _PODMAN.clear(); _PODMAN.extend(_antes_p)
            if _antes_v is None:
                os.environ.pop("QH_PODMAN_VERSION", None)
            else:
                os.environ["QH_PODMAN_VERSION"] = _antes_v
    assert key_floor([]) == (None, []) and parse_version("6.1.4") > parse_version(BASELINE_PODMAN)
    # `ask` in app.json: the length and format are judged here, before any command, in the terminal and the store alike
    _pt_antes, qhui.PTBR = qhui.PTBR, False
    _ask = {"k": {"type": "password", "min": 12, "regex": "[a-z]+", "pattern_error": {"en": "letters only", "pt": "só letras"}}}
    assert secret_ok(_ini("", _ask), "k", "short") == (False, "at least 12 characters")
    assert secret_ok(_ini("", _ask), "k", "A" * 12) == (False, "letters only")
    assert secret_ok(_ini("", _ask), "k", "a" * 12) == (True, "")
    assert var_problem(_ini("", {"V": {"type": "number", "max": 5}}), "V", "9") == "at most 5"
    assert var_problem(_ini("", {}), "V", "9") is None
    qhui.PTBR = _pt_antes
    ok, porque = secret_ok(_ini("[validate]\nk = shell echo nope >&2; exit 1\n"), "k", "v")
    assert (ok, porque) == (False, "nope"), (ok, porque)
    # Exit 1 condemns the value; anything else means the check broke, and a
    # broken check must never reject a value that may be right. podman answers
    # 125 for an image it cannot run, which is the case this protects.
    for codigo in (2, 125, 127):
        ok, _ = secret_ok(_ini(f"[validate]\nk = shell exit {codigo}\n"), "k", "v")
        assert ok, f"exit {codigo} is a check that failed, not a value that is wrong"
    # An unknown form runs nothing, and saying nothing would be believed.
    ok, porque = secret_ok(_ini("[validate]\nk = cmd x\n"), "k", "v")
    assert ok and "unknown" in porque.lower() or "desconhecid" in porque.lower(), porque
    # The value arrives on stdin and nowhere else.
    ok, _ = secret_ok(_ini("[validate]\nk = shell test \"$(cat)\" = segredo\n"),
                      "k", "segredo")
    assert ok, "the value is what the command reads on stdin"

    # --prefix promises to touch files and nothing else; a check that pulls an
    # image and registers a tailnet node would break that promise silently.
    _mod = sys.modules[__name__]
    _mod.SANDBOX = True
    try:
        ok, porque = secret_ok(_ini("[validate]\nk = shell exit 1\n"), "k", "v")
        assert ok and porque, "under --prefix the command must not run at all"
    finally:
        _mod.SANDBOX = False

    # missing_prereqs: 71 of the 74 services name tsdproxy's network, and
    # Quadlet resolves that against the HOST. An empty host owes the whole list;
    # a service that ships its own network owes nothing.
    with tempfile.TemporaryDirectory() as d:
        vazio = Service("memos", d)
        assert missing_prereqs(vazio) == [("tsdproxy", "tsdproxy-net.network")], \
            missing_prereqs(vazio)
        # immich carries immich-net.network in its own folder: its own network
        # travels with it, so only the foreign one can ever be a prerequisite.
        assert ("immich", "immich-net.network") not in missing_prereqs(Service("immich", d)), \
            "a stack's own .network is copied alongside, never a prerequisite"

    # Local only: tsdproxy is not asked for, its network comes along, and the network alone does not count as tsdproxy installed.
    with tempfile.TemporaryDirectory() as d:
        s = Service("memos", d)
        assert missing_prereqs(s, "local") == [], missing_prereqs(s, "local")
        passos = [t for t, _ in plan_install(s, "", access="local")[0]]
        assert any("tsdproxy-net.network" in t for t in passos), passos
        proxy_network_step(Path(d))[1]()
        assert Service("tsdproxy", d).installed() == [], Service("tsdproxy", d).installed()
        assert missing_prereqs(s, "tailnet") == [("tsdproxy", "tsdproxy-net.network")]

    # install_order: whoever owns a network comes before whoever needs it, and
    # equals keep the order they came in.
    ordem = install_order(["memos", "tsdproxy", "postfix"])
    assert ordem.index("tsdproxy") < ordem.index("memos"), ordem
    assert set(ordem) == {"memos", "tsdproxy", "postfix"}, ordem
    assert install_order(["postfix", "toolbx"]) == ["postfix", "toolbx"], \
        "with nothing to reorder the caller's order is kept"
    # A service whose owner is not in the list must not be dropped.
    assert install_order(["memos"]) == ["memos"], install_order(["memos"])

    # quadlet_units: a .container naming a .network nobody installed generates
    # NOTHING, and that is invisible in the file system — only the generator
    # says so. Skipped where podman is not installed, which is most CI runners.
    if quadlet_units(Path.home())[0] is not None:
        with tempfile.TemporaryDirectory() as d:
            sd = Path(d) / ".config/containers/systemd"
            sd.mkdir(parents=True)
            (sd / "orphan.container").write_text(
                "[Container]\nImage=x\nNetwork=nobody-net.network\n")
            gerados, erros = quadlet_units(Path(d))
            assert gerados == [], gerados
            assert any("nobody-net.network" in e for e in erros), erros

    # verify_service: a service with nothing on the host answers in one line,
    # not one failure per unit, volume and secret it would have had.
    with tempfile.TemporaryDirectory() as d:
        h = Path(d)
        (h / "apps/app").mkdir(parents=True)
        (h / "apps/app/app.container").write_text(
            "[Container]\nImage=x\nVolume=%h/.config/containers/volumes/app:/d\n")
        fake = types.SimpleNamespace(name="app", home=h, units=[h / "apps/app/app.container"],
                                     installed=lambda: [])
        got = verify_service(fake, "")
        assert len(got) == 1 and got[0][0] is False, got
        assert "not installed" in got[0][2], got

    # unit_drift compares content: a unit the layout only reordered loses
    # nothing of the user's, and a hand-commented PublishPort still shows.
    with tempfile.TemporaryDirectory() as d:
        u = APPS / "memos" / "memos.container"
        alvo = Path(d) / "memos.container"
        base = unit_bytes(u, "tailnet", False).decode()
        alvo.write_text("\n".join(sorted(l for l in base.splitlines() if l.strip())) + "\n")
        assert unit_drift(u, alvo, "tailnet", False) == [], "reordering is not a loss"
        alvo.write_text(base + "# PublishPort=5230:5230\n")
        assert unit_drift(u, alvo, "tailnet", False) == ["-# PublishPort=5230:5230"]
        # Installed with --local, now going to the tailnet: the labels that
        # change are the switch the person asked for, not lines of theirs.
        alvo.write_bytes(unit_bytes(u, "local", False))
        assert unit_drift(u, alvo, "tailnet", False) == [], "an access switch is not a loss"
        alvo.write_bytes(unit_bytes(u, "local", False) + b"# PublishPort=5230:5230\n")
        assert unit_drift(u, alvo, "tailnet", False) == ["-# PublishPort=5230:5230"]

    # sonda_tailnet: silence is waited out, an answer ends the wait, a 5xx is
    # final — a node getting its first certificate is not a node that failed.
    real = globals()["sonda_http"]
    try:
        respostas = iter(["", "000", "", "200"])
        globals()["sonda_http"] = lambda url: next(respostas)
        assert sonda_tailnet("x", prazo=60, intervalo=0) == "200", "waits for a node being born"
        respostas = iter(["502", "200"])
        assert sonda_tailnet("x", prazo=60, intervalo=0) == "502", "a 5xx is not waited on"
        globals()["sonda_http"] = lambda url: ""
        assert sonda_tailnet("x", prazo=0, intervalo=0) == "", "the deadline still ends it"
    finally:
        globals()["sonda_http"] = real

    # Volume= with a systemd variable: refused when unset, created when set.
    real_mv = globals()["manager_var"]
    try:
        dl = Service("downtify", tempfile.mkdtemp())      # a home of its own: the real one may still carry media-stack-downtify
        globals()["manager_var"] = lambda n: ""
        assert missing_vars(dl) == [("MEDIA_DATA_DIR", "${MEDIA_DATA_DIR}/downloads")], \
            "an unset variable must stop the install, not become /downloads"
        with tempfile.TemporaryDirectory() as d:
            globals()["manager_var"] = lambda n: d
            assert missing_vars(dl) == []
            feitos = [t for t, _ in plan_install(dl, "")[0]]
            assert any(t.startswith(f"mkdir -p {d}/downloads") for t in feitos), feitos
    finally:
        globals()["manager_var"] = real_mv

    # resolve_vars: what both the install and the update plan create for a
    # Volume= that names a variable; the update used to skip these entirely.
    real_mv = globals()["manager_var"]
    try:
        globals()["manager_var"] = lambda n: "/m" if n == "A" else ""
        assert resolve_vars("${A}/downloads") == "/m/downloads"
        assert resolve_vars("${A}/${B}") is None, "one unset variable leaves nothing to create"
    finally:
        globals()["manager_var"] = real_mv

    say("selftest: ok")



def show_addresses(s, tailnet, modo="both"):
    """The URLs, raw, ready to click or paste, for the mode it was installed in.

    Printing the LAN address of a service whose LAN port was just closed sends
    you to a connection refused; printing a tailnet name for one installed
    `--local` sends you to a name that does not resolve. A stack gets the unit
    name above each one, because otherwise the bare list would not say which is
    which.
    """
    lines = addresses(s, tailnet)
    if not lines:
        return
    many = len(lines) > 1
    saida = []
    for unit, local, tail in lines:
        quais = {"local": (local,), "tailnet": (tail,)}.get(modo, (local, tail))
        urls = [u for u in quais if u]
        if urls:
            saida.append((unit, urls))
    if not saida:
        return
    say()
    for unit, urls in saida:
        if many:
            say(f"{unit}:")
        for url in urls:
            say(f"  {url}" if many else url)


def run_read(cmd):
    """stdout of a read-only command, or None when it is not available."""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return r.stdout if r.returncode == 0 else None
    except Exception:
        return None


def net_owners():
    """{`<file>.network`: the app that ships it} for the whole repository.

    Rule 1 makes the basename the unit name across the host, so one file name
    has exactly one owner and this map cannot be ambiguous.
    """
    return {n.name: n.parent.name for n in APPS.glob("*/*.network")}


def foreign_networks(s):
    """The `.network` units this service names but does not ship, by owner app.

    A stack's own network travels with it in the same folder and `plan_install`
    copies both; only a reference across folders is a prerequisite. `Network=`
    may carry options after a colon, so the file name is the part before it.
    """
    donos = net_owners()
    out = {}
    for u in s.units:
        if u.suffix != ".container":
            continue
        for k, v in directives_of(u):
            if k != "Network":
                continue
            arq = v.split(":")[0]
            if not arq.endswith(".network") or (s.dir / arq).exists():
                continue
            dono = donos.get(arq)
            if dono and dono != s.name:
                out[arq] = dono
    return out


def missing_prereqs(s, access=None):
    """[(owner, .network file)] this service needs and the host does not have.

    Quadlet resolves `Network=x.network` against the units already on the HOST,
    not against this repository. A `.container` naming a network nobody
    installed copies fine, generates nothing, and `systemctl start` then answers
    "Unit not found" without ever naming the file it could not convert. 71 of
    the 74 services here point at tsdproxy's network, so installing almost
    anything before tsdproxy produces exactly that.
    """
    # `s.home`, not the real one: under --prefix the service lives in a sandbox,
    # and asking the actual host whether the owner is installed would answer
    # about a machine this run is not touching.
    faltando = sorted((dono, arq) for arq, dono in foreign_networks(s).items()
                      if not Service(dono, s.home).installed())
    # Without a tailnet tsdproxy has nothing to do (and asks for an auth key): only its network is needed, and the install brings it.
    if (access or effective_access(s)[0]) == "local":
        faltando = [f for f in faltando if f != PROXY_NETWORK]
    return faltando


PROXY_NETWORK = ("tsdproxy", "tsdproxy-net.network")


def proxy_network_step(home):
    """(description, callable) that puts tsdproxy's .network file on the host, where installing tsdproxy later writes the same file."""
    dono, arq = PROXY_NETWORK
    origem, dest = APPS / dono / arq, Service(dono, home).unit_dest
    def copia():
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(origem, dest / arq)
    return (f"cp {rel_root(origem)} -> {dest / arq}  (the network the unit joins; tsdproxy itself is not needed)", copia)


def install_order(apps):
    """`apps` reordered so a service comes after whoever owns the network it needs.

    `--all` installs alphabetically, and actual-budget sorts long before
    tsdproxy: on a fresh host that is seventy units copied in an order where
    none of them can generate. Ordering costs nothing and is the difference
    between `qh --all --apply` working on a new machine and not.
    """
    dentro = set(apps)
    precisa = {a: set(foreign_networks(Service(a)).values()) & dentro for a in apps}
    saida, restantes = [], list(apps)
    while restantes:
        # Stable: `restantes` keeps the caller's order, so equals stay alphabetical.
        prontos = [a for a in restantes if not precisa[a] - set(saida)]
        if not prontos:
            return saida + restantes       # a cycle: leave the rest as they came
        saida += prontos
        restantes = [a for a in restantes if a not in prontos]
    return saida


def quadlet_units(home):
    """(the units Quadlet generates, the errors it hit), or (None, []) without it.

    `installed()` answers "is the file on the host", which is a different
    question. A `.container` naming a `.network` nobody installed copies fine,
    generates NOTHING, and `systemctl start` then answers "Unit not found"
    without ever naming the file it could not convert. The generator is the
    only thing that knows, and it says so in one line.
    """
    exe = next((p for p in ("/usr/libexec/podman/quadlet", "/usr/lib/podman/quadlet")
                if Path(p).is_file()), None)
    if not exe:
        return None, []
    # XDG_CONFIG_HOME, not HOME: the generator resolves the user's config
    # directory through XDG and ignores HOME entirely, so pointing it elsewhere
    # with HOME reads the real ~/.config/containers/systemd and answers about
    # the wrong host. `home / ".config"` is the same assumption `unit_dest`
    # already makes.
    r = subprocess.run([exe, "-user", "-dryrun"], capture_output=True, text=True,
                       env={**os.environ, "HOME": str(home),
                            "XDG_CONFIG_HOME": str(Path(home) / ".config")})
    gerados = re.findall(r"^---(\S+)---$", r.stdout, re.M)
    # `converting "x.container": reason` names the file and the reason; the rest
    # of stderr is one "Loading source unit file" per input, which says nothing.
    erros = [linha.partition("]: ")[2] or linha
             for linha in r.stderr.splitlines() if "converting" in linha]
    return gerados, erros


def sonda_http(url):
    """The HTTP status `url` answers with, or "" when nothing does."""
    return (run_read(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}",
                      "--max-time", "10", url]) or "").strip()


def sonda_tailnet(url, prazo=150, intervalo=5):
    """The status `url` answers with, waiting out a tailnet node still being born.

    A service installed for the first time gets a node tsdproxy creates on the
    spot: it logs in, then asks for its first TLS certificate, and that last
    step took a minute for fmd-server. The check ran the moment the container
    turned healthy and reported "the node did not register" for a node that
    answered 200 forty seconds later. Only silence is retried — a 5xx is the
    proxy answering that the target is missing, and waiting does not fix that.
    The deadline is what a node that truly never registers still costs.
    """
    fim = time.monotonic() + prazo
    while True:
        code = sonda_http(url)
        if code and code != "000" or time.monotonic() + intervalo > fim:
            return code
        time.sleep(intervalo)


VERIFY_SETTLE = 150      # seconds a unit that is still starting is waited for before the check calls it down


def settle_units(unidades, wait=None, sleep=time.sleep, now=time.monotonic, ativo=None, fila=None):
    """Waits for the units systemd still reports as `activating`, and returns the ones that still are when the time is up.

    A stack comes up from its main unit, and the units that wait for it (n8n's worker, a queue consumer) start after it: the install
    returned when the main one was healthy, and the check ran while the worker was still inside its start period. That read as "the
    service is NOT working" and thirty seconds later it was. A unit that FAILED is not waited for: only one that is `activating`, or
    whose start is still queued (`systemctl list-jobs`: `Wants=` queues the worker's start behind the main unit, and until it runs the
    unit reads `inactive`)."""
    wait = float(os.environ.get("QH_VERIFY_WAIT", VERIFY_SETTLE)) if wait is None else wait
    ativo = ativo or (lambda u: (run_read(["systemctl", "--user", "is-active", u]) or "").strip())
    fila = fila or (lambda: {l.split()[1].removesuffix(".service") for l in (run_read(["systemctl", "--user", "list-jobs", "--no-legend"]) or "").splitlines()
                              if len(l.split()) > 2 and l.split()[2] == "start"})
    fim = now() + wait
    avisou = False
    while True:
        na_fila = fila()
        pendentes = [u for u in unidades if ativo(u) in ("activating", "reloading") or u in na_fila]
        if not pendentes or now() >= fim:
            return pendentes
        if not avisou:
            say(f"  {dim('still starting, waiting for: ' + ', '.join(pendentes))}")
            avisou = True
        sleep(3)


def cert_limit_text(retry):
    """What to tell someone whose app has no certificate because of Let's Encrypt's weekly limit."""
    pt = qhui.PTBR
    texto = ("sem certificado: limite do Let's Encrypt (50 por semana na tailnet)" if pt
             else "no certificate: Let's Encrypt limit (50 a week per tailnet)")
    if retry > time.time():
        texto += (", tente depois de " if pt else ", retry after ") + time.strftime("%Y-%m-%d %H:%M", time.localtime(retry))
    return texto + ("; é pedido de novo quando o endereço é aberto" if pt else "; it is requested again when the address is opened")


def verify_service(s, tailnet, modo="tailnet"):
    """Checks that the service EXISTS and answers — not that the plan ran.

    Every silent failure this script has produced has the same shape: the steps
    ran to the end, `done.` was printed, and the service was not working. The
    steps use check=True, so a command that fails aborts the plan — but a
    prerequisite nobody installed, a secret nobody typed and an auth key the
    control plane refuses are not commands, and none of them moves an exit code.

    Returns [(ok, what, detail)], with ok=None for a check that does not apply.
    """
    import json

    out = []
    conts = [u for u in s.units if u.suffix == ".container"]

    # Nothing installed is one answer, not sixteen: every check below would fail
    # for the same reason, and a screen of red hides which of them is the cause.
    if not s.installed():
        return [(False, s.name, f"not installed — python3 install.py {s.name} --apply")]

    gerados, erros = quadlet_units(s.home)
    if gerados is None:
        out.append((None, "generated units", "quadlet generator not found"))
    for u in (conts if gerados is not None else []):
        nome = f"{u.stem}.service"
        motivo = next((e for e in erros if u.name in e), "")
        out.append((nome in gerados, nome, "generated" if nome in gerados
                    else motivo or "Quadlet generated nothing from this file"))

    for name in s.secrets():
        existe = secret_exists(name)
        out.append((existe, f"secret {name}", "exists" if existe else
                    "missing — Quadlet cannot resolve Secret= and the unit dies at start"))

    for path, _ in s.volumes():
        if "${" in path:
            continue            # systemd resolves it; the label check below sees the result
        existe = Path(path).exists()
        out.append((existe, f"volume {path}", "exists" if existe else
                    "missing — a bind mount of a nonexistent path fails at start"))

    settle_units([u.stem for u in conts])
    saude = {}
    for linha in (podman_ps("-a", "--format", "{{.Names}}|{{.Status}}") or "").splitlines():
        nome, _, estado = linha.partition("|")
        saude[nome] = estado
    for u in conts:
        ativo = (run_read(["systemctl", "--user", "is-active", u.stem]) or "").strip()
        estado = saude.get(container_name(u), "")
        no_ar = ativo == "active" and estado_do_container(estado) in ("up", "healthy")
        out.append((no_ar, u.stem, estado.lower() if no_ar else
                    f"{ativo or 'inactive'}"
                    f"{', ' + estado.lower() if estado else ''}"
                    f" — journalctl --user -u {u.stem} -n 30"))

    # A label still carrying ${VAR} or a <placeholder> costs nothing at start
    # and everything afterwards: the dashboard link points at a name that does
    # not resolve, and the only symptom is a click that goes nowhere. The
    # running container is where the value is final — `systemctl cat` is not,
    # it shows the literal ${VAR} even when the expansion worked (rule 19).
    for u in conts:
        cru = run_read(["podman", "inspect", container_name(u), "--format",
                        "{{json .Config.Labels}}"])
        try:
            labels = json.loads(cru) if cru else None
        except ValueError:
            labels = None
        if not labels:
            continue
        ruins = sorted(k for k, v in labels.items()
                       if isinstance(v, str) and ("${" in v or re.search(r"<[a-z-]+>", v)))
        if ruins:
            out.append((False, f"{u.stem} labels",
                        f"unresolved value in {', '.join(ruins)}"
                        f" — see ~/.config/environment.d/"))

    # Reachable on the tailnet is the one thing no local check can see: tsdproxy
    # stays healthy while every proxy it manages fails to register, because its
    # healthcheck measures its own webserver and not the nodes.
    if modo != "local" and tailnet:
        alvos = [(unit, tail) for unit, _local, tail in addresses(s, tailnet) if tail]
        # In parallel, because these are independent probes of different hosts
        # and the timeout is what costs: a stack whose nodes never registered
        # spent `--max-time 10` on each in turn — two minutes for media-stack's
        # twelve, at the moment something is already broken. `map` keeps the
        # results in the order of the list, so the output does not shuffle.
        with ThreadPoolExecutor(max_workers=8) as pool:
            codes = list(pool.map(lambda alvo: sonda_tailnet(alvo[1]), alvos))
        for (unit, tail), code in zip(alvos, codes):
            # 4xx is an answer: a login wall is the service working. 5xx is the
            # proxy answering for a target that is not there.
            respondeu = code[:1] in ("2", "3", "4")
            limite = None if respondeu else tailnetapi.cert_limit(s.home, urlparse(tail).hostname.split(".")[0])
            out.append((respondeu, f"{unit} on the tailnet",
                        f"HTTP {code}" if respondeu else
                        cert_limit_text(limite) if limite else
                        (f"HTTP {code} — the node is up but the target is not"
                         if code[:1] == "5" else
                         f"no answer at {tail} after 150s — the node did not "
                         f"register (podman logs tsdproxy)")))
    return out


def show_verify(s, tailnet, modo="tailnet"):
    """Prints one line per check and answers whether all of them passed.

    A line each, like `qh tailscale`, and not a count: a summary that only says
    "3 failed" sends you back to running the checks by hand, which is the thing
    this replaces.
    """
    checks = verify_service(s, tailnet, modo)
    if not checks:
        return True
    say(f"\n{s.name}: " + loc("verifying:"))
    for ok, what, detail in checks:
        marca = green("\u2713") if ok else (yellow("\u00b7") if ok is None else red("\u2717"))
        say(f"  {marca} {what}" + (f"  {dim(detail)}" if detail else ""))
    ruins = [c for c in checks if c[0] is False]
    if ruins:
        say(red(f"\n{len(ruins)} ") + red(loc("check(s) failed — the service is NOT working")))
    return not ruins


VERBOS = {
    "install": ("instalação", "instalações"),
    "reinstall": ("reinstalação", "reinstalações"),
    "update": ("atualização", "atualizações"),
    "remove": ("remoção", "remoções"),
    "remove + DELETE DATA": ("remoção com APAGAR DADOS", "remoções com APAGAR DADOS"),
    "backup": ("backup", "backups"),
    "RESTORE (overwrites)": ("RESTAURAÇÃO (sobrescreve)", "RESTAURAÇÕES (sobrescrevem)"),
}


def verbo(v, n):
    """A closed set too: `remove` is a substring of half the sentences here."""
    if not qhui.PTBR:
        return v if n == 1 else v + "s"
    par = VERBOS.get(v)
    return (par[0] if n == 1 else par[1]) if par else v


ESTADOS = {
    "service": "serviço", "unit": "unit", "container": "container", "repo": "repo",
    "active": "ativo", "inactive": "inativo", "failed": "falhou",
    "activating": "iniciando", "deactivating": "parando",
    "healthy": "saudável", "unhealthy": "doente", "up": "no ar", "down": "parado", "paused": "pausado", "stopped": "parado de propósito",
    "changed": "mudou",
}


def est(v):
    """A closed set of words, looked up whole.

    Not through the phrase translator: `up` is a substring of `update`, and a
    three hundred line run once ended in "1 no ardate".
    """
    return ESTADOS.get(v, v) if qhui.PTBR else v


def estado_do_container(status):
    """What `podman ps --format {{.Status}}` means, in one word.

    "unhealthy" contains "healthy", so the parenthesised word is what decides —
    testing the substring made the unhealthy branch unreachable, and a failing
    container printed green in `--status` while the run exited 0. Read in two
    places, written here once.
    """
    if "Paused" in status:              # `podman pause`: alive and frozen, which is neither up nor down
        return "paused"
    if "(unhealthy)" in status:
        return "unhealthy"
    if "(healthy)" in status:
        return "healthy"
    if status.startswith("Up"):
        return "up"
    return "—" if status == "—" else "down"


def unit_deriva(s, u):
    """"", "changed" or "duplicated": the installed unit `u` against the repository."""
    fonte = s.source(u.name)
    deriva = ""
    if fonte.exists():
        # Rendered with what the file itself says it was installed
        # with: hard-coding href_local=(modo=="local") reported every
        # service installed with --href-local as changed, forever.
        lido = installed_access(u, fonte)
        modo = (lido[0] if lido and lido[0] else "tailnet")
        href = (lido[1] if lido and lido[1] is not None else modo == "local")
        deriva = "changed" if unit_bytes(fonte, modo, href) != u.read_bytes() else ""
    # Louder than "changed", and reported even when the file the tool
    # looks at is in fact current: what runs may be the other copy.
    if any(p.name == u.name for p in s.strays()):
        deriva = "duplicated"
    return deriva


# -- trial installs: an app that removes itself (trials.py has the why) -----------------

def trial_preexisting(s):
    """What this service already has on the host before an install: volumes with data, env
    files, secrets. A trial that deletes its data at the end must never be armed over any
    of it — the data would be the app the person already uses, not the one they are trying."""
    achados = []
    proprios = s.exclusive_volumes()
    for raiz in (proprios if proprios is not None else s.volume_roots()):
        p = Path(raiz)
        if p.is_dir() and any(p.iterdir()):
            achados.append(str(p))
    achados += [str(e) for e in s.env_files() if Path(e).exists()]
    achados += [f"secret {n}" for n in s.secrets() if secret_exists(n)]
    return achados


def trial_steps(s, spec, purge):
    """The steps that arm a trial, run AFTER the install steps: the record, its units, the enable.

    The deadline is taken when the record is written, not when the plan is made, so
    a slow pull does not eat into the time the person asked for."""
    modo, segundos = trials.parse_duration(spec)
    servico, timer = trials.unit_names(s.name)
    # Not loc("in"): the translator swaps any substring, and a key that short would
    # turn "install" into "emstall" in every message it does not have its own entry for.
    quando = (loc("at the next reboot") if modo == "reboot"
              else ("em " if qhui.PTBR else "in ") + trials.humanize(segundos))
    fim = loc("and DELETES its data") if purge else loc("keeping its data")

    def grava():
        agora = time.time()
        trials.write_all(s.home, trials.new_record(s.name, modo, None if modo == "reboot" else agora + segundos,
                                                  purge, agora, trials.boot_id()),
                         sys.executable, str(Path(__file__).resolve()))
    # `enable`, and `--now` only for the timer: the reboot service must not run until the next boot.
    alvo = ["--now", timer] if modo == "time" else [servico]
    return [(f"trial: remove {s.name} {quando}, {fim}  ({servico})", grava),
            ("systemctl --user daemon-reload", lambda: run(["systemctl", "--user", "daemon-reload"])),
            (f"systemctl --user enable {' '.join(alvo)}", lambda: run(["systemctl", "--user", "enable", *alvo]))]


def disarm_trial(home, app):
    """Stops the timer, deletes the record and the units. Safe to run twice, and from inside the very
    service the timer started: `disable` without `--now` on that one, so it does not stop itself."""
    servico, timer = trials.unit_names(app)
    run_lenient(["systemctl", "--user", "disable", "--now", timer])
    run_lenient(["systemctl", "--user", "disable", servico])
    trials.remove_all(home, app)
    run_lenient(["systemctl", "--user", "daemon-reload"])


def trial_info(s):
    """What the store needs of a trial: when it ends and whether the data goes with it."""
    rec = trials.read(s.home, s.name)
    return None if rec is None else {"mode": rec["mode"], "expires": rec["expires"], "purge": rec["purge"]}


def show_tailnet_health(prefix=None, as_json=False):
    """`qh --tailnet-health`: the host's tailnet (tailscale status, get, dns status, netcheck) and the certificate of each app's node."""
    home = Path(prefix) if prefix else Path.home()
    cli = os.environ.get("QH_TAILSCALE_CLI") or (None if prefix else "tailscale")    # a rehearsal reads nothing real
    if cli and NETWORK_MODE != "local":
        d = tailnetapi.health(installed_node_names(home), web_node_names(home), cli=cli, https=NETWORK_MODE == "tailscale",
                              limit=lambda n: tailnetapi.cert_limit(home, n))
    else:
        d = {"available": False}
    d["mode"] = NETWORK_MODE
    if as_json:
        print(json.dumps(d))
        return 0
    pt = qhui.PTBR
    if not d["available"]:
        say(f"  {yellow('!')}  " + ("sem tailnet para verificar (rede local, ou o tailscale não responde)" if pt
                                    else "no tailnet to check (local network, or tailscale does not answer)"))
        return 0 if NETWORK_MODE == "local" or prefix else 1
    sim = lambda v: "?" if v is None else ("sim" if pt else "yes") if v else ("não" if pt else "no")
    dias = lambda n: "?" if n is None else f"{n} " + ("dia(s)" if pt else "day(s)")
    linhas = [("estado" if pt else "state", d["state"]),
              ("chave deste computador" if pt else "this machine's key", dias(d["key_days"]) if d["key_days"] is not None else ("não vence" if pt else "does not expire")),
              ("MagicDNS", sim(d["magic_dns"])), ("UDP", sim(d["udp"])), ("IPv6", sim(d["ipv6"])),
              ("relay (DERP)", d["relay"] + (f" {d['latency_ms']} ms" if d["latency_ms"] is not None else "")),
              ("certificados HTTPS" if pt else "HTTPS certificates", sim(d["https"])),
              ("Tailscale SSH", sim(d["ssh"]))]
    for k, v in linhas:
        say(f"  {k:<24} {v}")
    for c in d["certs"]:
        ruim = c["days"] is None or c["days"] <= tailnetapi.CERT_WARN_DAYS
        say(f"  {red('!') if ruim else green('✓')}  {c['name']:<22} {dias(c['days']) if c['days'] is not None else cert_limit_text(c['retry']) if c['retry'] else c['error']}")
    for n in d["missing"]:
        say(f"  {red('!')}  {n:<22} " + ("não está na tailnet" if pt else "not on the tailnet"))
    for w in d["warnings"]:
        say(f"  {yellow('!')}  {w}")
    return 1 if d["problems"] else 0


def show_trials(home=None):
    recs = trials.read_all(Path(home) if home else Path.home())
    if not recs:
        say(loc("no trial armed."))
        return 0
    agora = time.time()
    cab = ("serviço", "termina", "dados") if qhui.PTBR else ("service", "ends", "data")
    say(dim(f"  {cab[0]:<26} {cab[1]:<36} {cab[2]}"))
    for app, r in sorted(recs.items()):
        fim = (loc("at the next reboot") if r["mode"] == "reboot" else
               f"{time.strftime('%Y-%m-%d %H:%M', time.localtime(r['expires']))}  "
               f"({trials.humanize(trials.remaining(r, agora))})")
        rotulo = (("APAGADOS", "mantidos") if qhui.PTBR else ("DELETED", "kept"))[0 if r["purge"] else 1]
        say(f"  {app:<26} {fim:<36} {rotulo}")
    return 0


def host_state():
    """({unit: systemd ActiveState}, {container: podman Status}) for every unit and container."""
    ativos, saude = {}, {}
    r = run_read(["systemctl", "--user", "list-units", "--type=service",
                  "--all", "--no-legend", "--plain"])
    for linha in (r or "").splitlines():
        campos = linha.split()
        if len(campos) >= 4 and campos[0].endswith(".service"):
            ativos[campos[0][:-8]] = campos[2]
    r = podman_ps("-a", "--format", "{{.Names}}|{{.Status}}")
    for linha in (r or "").splitlines():
        nome, _, estado = linha.partition("|")
        saude[nome] = estado
    return ativos, saude


def show_status(apps=None, home=None):
    """What is installed, what is running, and what drifted from the repository.

    One row per service: a folder with several units collapses into `2/12`,
    because the question at this level is "is this service up", not which of
    its twelve pieces. Naming services expands those into a row each.
    """
    ativos, saude = host_state()

    def estado_container(u):
        cont = container_name(u)
        return estado_do_container(saude.get(cont, "—"))

    # Through find_app, like every other path: `--status windows` compared a
    # unit basename against folder names and answered "nothing installed yet" —
    # the same output a typo gets, so the two were indistinguishable.
    if apps:
        resolvidos = {find_app(x)[0] for x in apps}
        desconhecidos = sorted(x for x in apps if find_app(x) == (None, None))
        if desconhecidos:
            say(loc("not found in apps/: ") + ", ".join(desconhecidos))
            return 1
        apps = resolvidos
    linhas, problemas, mudados, escondidas = [], 0, 0, 0
    avisos = []
    for d in sorted(x.name for x in APPS.iterdir() if x.is_dir()):
        if apps and d not in apps:
            continue
        s = Service(d, home)
        units = [u for u in s.installed() if u.suffix == ".container"]
        if not units:
            continue
        avisos += [(secret_warning(d, a), a["refused"]) for a in secret_alerts(s)]
        detalhe = []
        for u in units:
            deriva = unit_deriva(s, u)
            e, c = ativos.get(u.stem, "—"), estado_container(u)
            parado = unit_masked(s.home, u.stem)
            if parado:
                e = "stopped"          # chosen, so not a problem — and it stays visible: it will not come back by itself
            elif e != "active" or c in ("unhealthy", "down"):
                problemas += 1
            if deriva:
                mudados += 1
            detalhe.append((u.stem, e, c, deriva or "—", overrides.read_override(u) is not None,
                            trials.read(s.home, d) is not None))
        # In a folder of independent services, an inactive unit is one you chose
        # not to start — noise, not news. In a real stack (its own .network) an
        # inactive piece is why the service is down, so those stay. `failed`
        # always stays: that one nobody chose.
        stack = any(u.suffix == ".network" for u in s.units)
        if apps or stack:
            linhas += detalhe
        else:
            visiveis = [x for x in detalhe if x[1] != "inactive"]
            escondidas += len(detalhe) - len(visiveis)
            linhas += visiveis

    if not linhas:
        say(loc("nothing installed yet."))
        return 0

    def coluna(v, largura, bons=(), ruins=()):
        """Translate, colour, then pad by the visible text: an escape code has
        width 0, so padding the coloured string collapses every column after."""
        cor = green if v in bons else red if v in ruins else dim
        texto = est(v)
        return cor(texto) + " " * max(0, largura - len(texto))

    say(dim(f"  {est('service'):<26} {est('unit'):<10} {est('container'):<10} {est('repo')}"))
    for n, e, c, dv, ov, tr in linhas:
        say(f"  {n:<26} {coluna(e, 10, ('active',), ('failed',))}"
            f" {coluna(c, 10, ('healthy', 'up'), ('unhealthy', 'down'))}"
            f" {yellow(est(dv)) if dv == 'changed' else dim(dv)}"
            + (f"  {dim(loc('customized'))}" if ov else "")
            + (f"  {yellow(('experimento' if qhui.PTBR else 'trial'))}" if tr else ""))
    say("")
    say(loc("  installed:") + f" {sum(1 for _ in linhas)}  "
        + loc("needing attention:") + f" {problemas}  "
        + loc("changed in the repository:") + f" {mudados}"
        + (f"  {loc('installed and stopped:')} {escondidas}" if escondidas else ""))
    for texto, recusado in avisos:
        say(f"  {red('!') if recusado else yellow('!')}  {texto}")
    return 1 if problemas else 0


def app_cards(pastas):
    """({app: {icon, name, description}}, {app: {description}}) for the catalog, from each app.json.

    The title, the logo and the one-line description in both languages are what the services table in
    the READMEs shows too; that table is generated from the same files (`check.py --readme`)."""
    en, pt = {}, {}
    for d in pastas:
        m = manifest.load(app_dir(d))
        if not m:
            continue
        logo = manifest.icon_file(app_dir(d))
        # `?v=` is the file's date: the browser keeps assets for a day, and a logo that changed must show up when it does
        escuro = manifest.icon_dark_file(app_dir(d))
        en[d] = {"icon": f"/assets/{d}/{logo}?v={int((app_dir(d) / logo).stat().st_mtime)}" if logo else None, "name": m.get("title", d),
                 "icon_dark": f"/assets/{d}/{escuro}?v={int((app_dir(d) / escuro).stat().st_mtime)}" if escuro else None,
                 "description": (m.get("short_desc") or {}).get("en", ""),
                 "long": (m.get("description") or {}).get("en", ""), "author": m.get("author"),
                 "website": m.get("website"), "source": m.get("source"), "docs": m.get("docs"),
                 "demo": m.get("demo"), "video": m.get("video"), "license": m.get("license"), "architectures": m.get("architectures")}
        pt[d] = {"description": (m.get("short_desc") or {}).get("pt", ""), "long": (m.get("description") or {}).get("pt", "")}
    return en, pt


def unit_failures(units):
    """{unit: {restarts, exit, result, state, sub, last}} for the units with something to report.

    From one `systemctl show` for all of them. Worth reporting: restarted by systemd (NRestarts),
    a Result other than success, a failed state, or waiting to be restarted (auto-restart, a loop).
    `last` is when the main process last exited, unix seconds, or None."""
    if not units:
        return {}
    return parse_failures(run_read(["systemctl", "--user", "show", "--timestamp=unix",
                                    "-p", "Id,NRestarts,ExecMainStatus,Result,ActiveState,SubState,ExecMainExitTimestamp",
                                    *(f"{u}.service" for u in units)]))


def parse_failures(texto):
    """The reportable units out of `systemctl show` output (blocks separated by a blank line)."""
    saida = {}
    for bloco in (texto or "").split("\n\n"):
        c = dict(l.split("=", 1) for l in bloco.splitlines() if "=" in l)
        unit = c.get("Id", "")[:-8] if c.get("Id", "").endswith(".service") else None
        if not unit:
            continue
        try:
            reinicios = int(c.get("NRestarts") or 0)
            saida_cod = int(c.get("ExecMainStatus") or 0)
        except ValueError:
            continue
        ts = c.get("ExecMainExitTimestamp", "")
        ultimo = int(ts[1:]) if ts.startswith("@") and ts[1:].isdigit() else None
        resultado, estado, sub = c.get("Result", "success"), c.get("ActiveState", ""), c.get("SubState", "")
        if reinicios or resultado not in ("success", "") or estado == "failed" or sub == "auto-restart":
            saida[unit] = {"restarts": reinicios, "exit": saida_cod, "result": resultado,
                           "state": estado, "sub": sub, "last": ultimo}
    return saida


def db_info(s, u):
    """{kind, user, database, host, port, password: bool} for a unit that is a database (app.json units.<unit>.db), else None.
    The host is the unit's network alias, or its container name; the password is a flag only, never the value."""
    db = ((s.manifest.get("units") or {}).get(u.stem) or {}).get("db")
    if not db:
        return None
    ds = directives_of(u)
    alias = next((v for k, v in ds if k == "NetworkAlias"), "") or next((v for k, v in ds if k == "ContainerName"), u.stem)
    return {"kind": db["kind"], "user": db.get("user", ""), "database": db.get("database", ""), "host": db.get("host") or alias,
            "port": db.get("port") or manifest.DB_KINDS[db["kind"]], "password": bool(db.get("password"))}


def catalog_entry(d, home, tailnet, en, pt, ativos, saude, falhas=None, opcoes=None):
    """One service as the store sees it: the window, what the install asks, the host."""
    s = Service(d, home, None, opcoes)          # `opcoes`: what the store is asking about ("what if the install mode were this?"), else the saved or default choice
    vitrine = en.get(d, {})
    # What the install cannot invent: `manual` secrets and the ${VAR} of a
    # Volume= nobody set. Everything else is generated, so a form asks only this.
    manuais = []
    if s.ini.has_section("secrets"):
        for nome, receita in s.ini.items("secrets"):
            tipo, _, texto = receita.strip().partition(" ")
            if tipo == "manual" and nome in s.secrets():
                manuais.append({"secret": nome, "instruction": texto.strip(),
                                "exists": not SANDBOX and secret_exists(nome),
                                "field": (s.manifest.get("ask") or {}).get(nome)})
    variaveis = sorted({n for p, f in s.volumes() if f is None
                        for n in re.findall(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}", p)})
    instaladas = {p.name: p for p in s.installed()}
    units = []
    for u in s.units:
        if u.suffix != ".container":
            continue
        imagem = next((v for k, v in directives_of(u) if k == "Image"), "")
        p = instaladas.get(u.name)
        units.append({
            "unit": u.stem,
            # The name the store gives this container (app.json units.<unit>.title), when the app says one: a text or {en, pt}.
            "title": ((s.manifest.get("units") or {}).get(u.stem) or {}).get("title"),
            # A database (app.json units.<unit>.db): its kind, user and database, the host it is reached at and whether it has a password; the password itself never.
            "db": db_info(s, u),
            "image": imagem,
            # What runs, which is not what the repository pins until --update.
            "installed_image": imagepin.effective_image(p) if p else None,
            "templated": u.stem in imagepin.templates(s.ini),
            "installed": p is not None,
            # Switched on only by an install option (app.json options): the page before the install says so.
            "optional": u.stem in manifest.option_units(s.manifest),
            # A drop-in beside the unit (overrides.py): the store's Customize screen wrote it.
            "override": bool(p and overrides.read_override(p) is not None),
            # The person rewrote the whole `.container` (the store's "your own .container"): qh installs that one.
            "custom_unit": s.has_custom_unit(u.name),
            "service": ativos.get(u.stem) if p else None,
            "failure": (falhas or {}).get(u.stem) if p else None,
            "stopped": bool(p) and unit_masked(s.home, u.stem),     # stopped on purpose: stays so after a reboot
            "container": estado_do_container(saude.get(container_name(p), "—")) if p else None,
            "drift": (unit_deriva(s, p) or None) if p else None,
        })
    principal = s.main_unit()
    # The category is `[store] group` in app.json (the group above it, from qhui.TAXONOMIA, is derived). Infrastructure with no place in the
    # catalog's groups (homepage itself, postfix) has none, and says so.
    grupo = s.ini.get("store", "group", fallback="").strip() or None if s.ini.has_section("store") else None
    return {
        "id": d,
        "name": vitrine.get("name", d),
        "category": categoria(grupo),          # the kind when the app is in one (Media Servers), else the category
        "parent": pai_de(grupo),               # the category of that kind (Media Streaming), None when the app is in a category itself
        "group": grupo_de(grupo),
        # What the app is about across the categories (app.json tags): key and the label in each language.
        "tags": [{"key": k, "en": k.replace("-", " ").capitalize(), "pt": TAGS.get(k, k)}
                 for k in (s.ini.get("store", "tags", fallback="").split(",") if s.ini.has_section("store") else []) if k],
        "icon": vitrine.get("icon"),
        "icon_dark": vitrine.get("icon_dark"),
        "description": {"en": vitrine.get("description", ""),
                        "pt": pt.get(d, {}).get("description", "")},
        "about": {"en": vitrine.get("long", ""), "pt": pt.get(d, {}).get("long", "")},
        "author": vitrine.get("author"), "website": vitrine.get("website"), "source": vitrine.get("source"),
        "docs": vitrine.get("docs"), "demo": vitrine.get("demo"), "video": vitrine.get("video"), "license": vitrine.get("license"),
        "architectures": vitrine.get("architectures"),
        # An install choice the developer offers (app.json options): asked on the first install, read-only after.
        "options": [{"key": k, "question": o["question"], "default": o["default"], "chosen": s.options[k], "group": o.get("group"),
                     "values": [{"value": n, "label": v["label"], "image_suffix": v.get("image_suffix", ""), "units": v.get("units", []),
                                 "requires": v.get("requires"), "available": host_has(v["requires"]) if v.get("requires") else True} for n, v in o["values"].items()]}
                    for k, o in (s.manifest.get("options") or {}).items()],
        "instance_of": (s.manifest.get("instance") or {}).get("of"),
        "icon_cfg": s.manifest.get("icon") or None,
        # The optional containers the chosen options leave out: the page before the install lists them too, as off.
        "off_units": [{"unit": u.stem, "optional": True,
                       "title": ((s.manifest.get("units") or {}).get(u.stem) or {}).get("title"),
                       "image": next((v for k, v in directives_of(u) if k == "Image"), "")}
                      for u in sorted(s.dir.glob("*.container"))
                      if u.stem in manifest.option_units(s.manifest) and u.stem not in {x.stem for x in s.units}],
        # Commands the app's page offers as buttons in its console (app.json scripts): {name, command, unit}.
        "scripts": [{"name": x["name"], "command": x["command"], "unit": x.get("unit") or (s.main_unit().stem if s.main_unit() else "")}
                    for x in (s.manifest.get("scripts") or [])],
        "options_locked": bool(instaladas) and bool(saved_options(s.home, d)),
        # How many secrets the install makes by itself (the ones it asks for are in `asks`).
        "secrets_generated": len([n for n in s.secrets() if n not in {m["secret"] for m in manuais}]),
        # What the install asks once and keeps in the app's .env (app.json choices): the panel shows each as a list at the first install
        "choices": [{"unit": u or "", "key": k, "question": q, "options": [{"value": v, "label": l} for v, l in opts]}
                    for u, k, q, opts in s.choices()],
        # What each value of a question becomes when the app installs as the system it names: {choice, values: {value: {name, title}}}
        "variants": ({"choice": s.manifest["variants"]["choice"],
                      "values": {v: {"name": i["name"], "title": i["title"]} for v, i in s.manifest["variants"]["values"].items()}}
                     if isinstance(s.manifest.get("variants"), dict) else None),
        # Files the app generates for its clients, offered as a download on its page (app.json downloads): "<volume folder>/<path>"
        "downloads": [{"file": f"{(Path(s.volume_roots()[0]).name if instaladas and s.volume_roots() else d)}/{b['file']}", "label": {"en": manifest.text(b["label"], "en"), "pt": manifest.text(b["label"], "pt")},
                       "hint": {"en": manifest.text(b.get("hint", ""), "en"), "pt": manifest.text(b.get("hint", ""), "pt")}}
                      for b in (s.manifest.get("downloads") or [])],
        "permissions": permissions(s.ds),
        "main_unit": principal.stem if principal else None,
        # Images the project hosts, named in app.json (store): https only,
        # the same rule check.py holds the file to.
        # The images in the app's own folder, which the store serves (/assets/<app>/...).
        "screenshots": [f"/assets/{d}/screenshots/{n}" for n in manifest.screenshot_files(s.dir)],
        "installed": bool(instaladas),
        # Whether there is a typed credential to show after the install
        # ([login] in app.json); the value itself is asked for apart.
        "has_login": s.login() is not None,
        # Marked in app.json (store): the store shows the reason and offers no install.
        "deprecated": deprecation(s.ini),
        "notes": manifest.notes(s.dir),
        "min_podman": min_podman(s),
        "added": added_dates().get(d),
        "stars": star_counts().get(d),
        "stars_delta": star_deltas()[0].get(d),          # stars gained since `trending_since` (the answer's top level)
        "requires_https": s.ini.get("store", "requires_https", fallback="") == "true" if s.ini.has_section("store") else False,
        "podman_too_old": bool(podman_too_old(s)),
        # A typed secret that stops working on its own (app.json `expires`): refused by the far end, or near its end.
        "secret_alerts": secret_alerts(s),
        # Armed with `--trial`: the store shows when it ends, and offers to keep it.
        "trial": trial_info(s),
        # How it is reached: the mode in force for it, and whether that is an
        # exception of its own (`qh --set-access MODE APP`) or the rule.
        "access": {"mode": effective_access(s)[0],
                   "exception": app_accesses(s.home).get(d)},
        # A .env it ships an example of, which a form can edit.
        "has_data": bool(s.volume_roots()),
        "has_env": any(dest in s.env_files() for _, dest in s.examples() if dest),
        # Whoever owns a network it needs and is not installed: install
        # refuses until they are, so a front end offers them first.
        "requires": sorted({dono for dono, _ in missing_prereqs(s)}),
        "depends": sorted(set(foreign_networks(s).values()) - {d}),       # the apps whose network it joins, installed or not
        "units": units,
        # An app with no web interface (app.json `no_gui`) has no address to open, whatever port it publishes.
        "no_gui": bool(s.manifest.get("no_gui")),
        "web": [] if s.manifest.get("no_gui") else [{"unit": u, "local": local, "tailnet": rede}
                                                   for u, local, rede in addresses(s, tailnet)],
        "asks": {
            "secrets": manuais,
            "vars": [{"name": n, "default": var_default(s, n),
                      "set": bool(manager_var(n)), "field": (s.manifest.get("ask") or {}).get(n)} for n in variaveis],
        },
    }


def run_migration(old_app, apply, prefix=None):
    """`qh --migrate OLD`: move an install made under an app the repository split to the apps that replaced it.

    The plan is printed first and nothing is touched without --apply. What was running is started again."""
    home = Path(prefix) if prefix else Path.home()
    # an app whose `variants` came after its install (a plain `windows`): it becomes the instance of the system it runs
    achado = migrate.variant_legacy(home, old_app, manifest, APPS) if old_app not in migrate.MIGRATIONS else None
    if old_app not in migrate.MIGRATIONS and not achado and (APPS / old_app / manifest.FILE).is_file() and isinstance(manifest.load(APPS / old_app).get("variants"), dict):
        say(loc("no install of") + f" {old_app} " + loc("found: nothing to do"))
        return 0
    if old_app not in migrate.MIGRATIONS and not achado:
        say(loc("nothing to migrate for") + f" {old_app}: " + ", ".join(sorted(migrate.MIGRATIONS)))
        return 1
    if achado and "error" in achado:
        say(red(achado["error"]))
        return 1
    if not achado and not any(x["from"] == old_app for x in migrate.legacy(home)):
        say(loc("no install of") + f" {old_app} " + loc("found: nothing to do"))
        return 0

    def ativo(unit):
        if SANDBOX:
            return False
        r = subprocess.run(["systemctl", "--user", "is-active", f"{unit}.service"], capture_output=True, text=True)
        return r.stdout.strip() == "active"
    if achado:
        passos = migrate.variant_plan(home, achado, I=sys.modules[__name__], manifest_mod=manifest, apps_dir=APPS, active=ativo,
                                      masked=lambda u: unit_masked(home, u), run=run)
    else:
        passos = migrate.plan(home, old_app, I=sys.modules[__name__], active=ativo, masked=lambda u: unit_masked(home, u), run=run)
    say(loc("moving the install of") + f" {old_app}:")
    for descricao, _ in passos:
        say(f"  -> {descricao}")
    if not apply:
        say("\n" + loc("nothing was changed: add --apply to do it"))
        return 0
    for descricao, f in passos:
        try:
            f()
        except (OSError, subprocess.CalledProcessError) as e:
            say(red(f"  x {descricao}: {e}"))
            return 1
    say("\n" + loc("done: the apps are independent now; open the store and look at them"))
    return 0


def category_filter(category=None, group=None):
    """(the English names of the categories asked for, or None for all; an error text or None) from --category and --group.

    A name is matched in English or Portuguese without regard to case. --group takes every category of the group;
    both together keep only the categories that are in both."""
    def acha(nome, nomes):
        nome = nome.strip().casefold()
        return next((en for en, pt in nomes if nome in (en.casefold(), pt.casefold())), None)
    if not category and not group:
        return None, None
    ficam = None
    if group:
        g = next((c for en, pt, c in TAXONOMIA if group.strip().casefold() in (en.casefold(), pt.casefold())), None)
        if g is None:
            return None, loc("no such group: ") + group + " (" + ", ".join(en for en, _, _ in TAXONOMIA) + ")"
        ficam = {n for en, _ in g for n in com_filhas(en)}
    if category:
        en = acha(category, [(e, p) for e, p in CATEGORIAS.items()])
        if en is None:
            return None, loc("no such category: ") + category
        ficam = com_filhas(en) if ficam is None else ficam & com_filhas(en)
    return ficam, None


def show_catalog(apps=None, home=None, opcoes=None, category=None, group=None):
    """Every service as JSON on stdout: what a front end needs and nothing it must parse.

    Read-only, like --status: the store shows this and then calls the same
    `qh <app> --apply` a person would, so there is one install path, not two.
    """
    import json
    if apps:
        desconhecidos = sorted(x for x in apps if find_app(x) == (None, None))
        if desconhecidos:
            say(loc("not found in apps/: ") + ", ".join(desconhecidos))
            return 1
        apps = {find_app(x)[0] for x in apps}
    # Under --prefix the host is not what is being asked about: the sandbox's
    # units are files nobody started, and the real systemd would answer for
    # the real ones that share their names.
    ativos, saude = ({}, {}) if SANDBOX else host_state()
    tailnet = find_tailnet()
    pastas = sorted(x.name for x in APPS.iterdir()
                    if x.is_dir() and (apps is None or x.name in apps)
                    and any(x.glob("*.container")))
    if apps:          # a name asked for that is a store draft (a new instance being customized) is not in apps/: it is read from its own folder
        pastas = sorted({*pastas, *(x for x in apps if not (APPS / x).is_dir() and app_dir(x).is_dir() and any(app_dir(x).glob("*.container")))})
    ficam, erro = category_filter(category, group)
    if erro:
        say(erro)
        return 1
    en, pt = app_cards(pastas)
    falhas = {} if SANDBOX else unit_failures(sorted(
        u.stem for d in pastas for u in app_dir(d).glob("*.container") if u.stem in ativos))
    entradas = [catalog_entry(d, home, tailnet, en, pt, ativos, saude, falhas, opcoes if len(pastas) == 1 else None) for d in pastas]
    # The categories with an app, grouped, in the awesome-selfhosted order, each with its kinds and how many apps it has (a category counts its kinds; the whole catalog, not the filter).
    contagem = {}
    for e in entradas:
        if e["category"]:
            contagem[e["category"]["en"]] = contagem.get(e["category"]["en"], 0) + 1
    def no(en_, pt_, filhas=()):
        kids = [no(e, p) for e, p in filhas]
        return {"en": en_, "pt": pt_, "icon": ICONES[en_], "count": contagem.get(en_, 0) + sum(k["count"] for k in kids), "children": kids}
    arvore_loja = [{"group": {"en": g_en, "pt": g_pt, "icon": ICONES[g_en]}, "categories": [no(en_, pt_, filhas) for en_, pt_, filhas in cats]}
                   for g_en, g_pt, cats in arvore(set(contagem))]
    if ficam is not None:
        entradas = [e for e in entradas if e["category"] and e["category"]["en"] in ficam]
    saida = {
        "access": saved_access(Path(home) if home else None) or "tailnet",
        "tailnet": bool(tailnet),
        "podman": ".".join(map(str, podman_version())) if podman_version() else None,
        # An install made under an app the repository split (media-stack): found by name, and moved by `qh --migrate`.
        "legacy": migrate.legacy(home or Path.home()),
        "podman_recommended": RECOMMENDED_PODMAN,
        "podman_outdated": bool(podman_outdated()),
        "oci_runtime": oci_runtime(),
        "trending_since": star_deltas()[1],
        "categories": arvore_loja,
        "without_category": sum(1 for e in entradas if not e["category"]) if ficam is None else None,
        "apps": entradas,
    }
    print(json.dumps(saida, ensure_ascii=False, indent=2))
    return 0


# What each executed step counts as, matched on the description it already
# prints. Keeping the classification here means a new step shows up in the
# summary without a second place to update.
FEITO = (
    ("mkdir -p ", "directories"),
    ("cp ", "units and files copied"),
    ("podman secret create", "secrets created"),
    ("ask for the value of", "secrets created"),
    ("podman pull", "images pulled"),
    ("podman unshare chown", "volumes chowned"),
    ("systemctl --user restart", "services restarted"),
    ("systemctl --user stop", "services stopped"),
    ("tar ", "archives written"),
    ("rm -rf ", "data deleted"),
    ("podman secret rm", "secrets removed"),
)


SINGULAR = {
    "directories": "directory",
    "units and files copied": "unit or file copied",
    "secrets created": "secret created",
    "images pulled": "image pulled",
    "volumes chowned": "volume chowned",
    "services restarted": "service restarted",
    "services stopped": "service stopped",
    "archives written": "archive written",
    "data deleted": "data deleted",
    "secrets removed": "secret removed",
    "units removed": "unit removed",
    "data restored": "data restored",
}


# Labels a step states outright, instead of leaving them to be read back out of
# the description. Declared so the selftest can hold SINGULAR to the same
# completeness it already holds FEITO to.
ROTULOS = frozenset({"units removed", "data restored"})


def rotulado(rotulo, action):
    """Tags what a step does, so the summary does not have to read it back.

    Matching the description by prefix is how `rm -rf <unit dir>` — the units,
    on a remove with no --purge — was counted as "data deleted" three lines
    under a warning saying the data was kept. A step knows what it is at the
    moment it is created; only the summary had to guess.
    """
    assert rotulo is None or rotulo in ROTULOS, f"undeclared step label: {rotulo}"
    action.rotulo = rotulo
    return action


def classificar(desc, action=None):
    # hasattr, not getattr-or-None: a step that states `None` is saying it
    # counts as nothing — the temporary directory a restore extracts into is
    # not an archive written, and cleaning it up is not data deleted. Falling
    # through to the prefixes there is how both got into the summary.
    if hasattr(action, "rotulo"):
        return action.rotulo
    for prefixo, rotulo in FEITO:
        if desc.startswith(prefixo) or f" {prefixo}" in desc[:20]:
            return rotulo
    return None


def show_summary(feitos, verbos):
    """What actually ran, once, at the end.

    With one service the step list above is the summary; with `--all` it is
    three hundred lines, and the question left is "so what changed".
    """
    if not feitos:
        return
    say("")
    resumo = ", ".join(f"{n} {loc(SINGULAR.get(r, r) if n == 1 else r)}"
                       for r, n in sorted(feitos.items(), key=lambda kv: -kv[1]))
    # `verbos` counts only what ran to the end. Empty means every service failed
    # partway, and a green `done:` over a blank list reads as success — say what
    # did happen instead, in the colour of a run that did not finish.
    if verbos:
        porverbo = ", ".join(f"{n} {verbo(v, n)}" for v, n in sorted(verbos.items()))
        say(green(loc("done:")) + f" {porverbo}")
    else:
        say(yellow(loc("did not finish — what ran before the failure:")))
    say(f"  {resumo}")


def show_secrets(s):
    """The credentials you log in with, in the clear.

    A password you cannot see is a password you cannot use, and the alternative
    was pasting a `podman secret inspect` after every install. `[login]` in
    app.json names the one secret that is a typed password — the JWT keys and
    API tokens next to it are secrets too, and printing those would be noise for
    everyone who is never going to type them.

    It lands in the scrollback: worth knowing before you screenshot an install
    or paste its output somewhere.
    """
    login = s.login()
    # secret_exists() so a dry-run before the first install stays quiet rather
    # than printing a placeholder for something that is not there yet.
    if not login or not secret_exists(login[1]):
        return
    user, secret = login
    password = read_secret(secret)
    if user is None:
        # one secret holding `user:password` — split where the app splits
        user, _, password = password.partition(":")
    if user:
        say(f"\n  user:     {user}\n  password: {password}")
    else:
        say(f"\n  password: {password}")


def find_app(name):
    """(folder, unit) for an APP argument — a folder name, or a unit basename.

    The folder wins when both exist (they are the same service anyway:
    `apps/openwa/openwa.container`). Otherwise the basename is looked up across
    every folder, which is unambiguous by rule 1 — one basename, one unit, in
    the whole repository — and `check.py` fails the build if that ever breaks.
    """
    if app_dir(name).is_dir():
        return name, None
    hits = sorted(APPS.glob(f"*/{name}.container"))
    return (hits[0].parent.name, name) if hits else (None, None)


def parse_options(app, dados, perguntar, home=None):
    """{option: value} from `--option KEY=VALUE` (checked against the app's options), or None to use what is saved.

    In a terminal, an option left out of a first install is asked. A bad key or value ends the run."""
    m = manifest.load(app_dir(app, home))
    ops = m.get("options") or {}
    escolhidas = {}
    for x in dados or []:
        k, _, v = x.partition("=")
        if k not in ops:
            raise SystemExit(f"{app}: no option {k!r}" + (f" (has: {', '.join(ops)})" if ops else " (this app has none)"))
        if v not in ops[k]["values"]:
            raise SystemExit(f"{app}: {k} is one of: {', '.join(ops[k]['values'])}")
        escolhidas[k] = v
    if not ops:
        return None
    ja = saved_options(home or Path.home(), app)
    for k, v in escolhidas.items():
        if k in ja and ja[k] != v:
            raise SystemExit(f"{app}: {k} was chosen as {ja[k]!r} at the install; changing it moves the data "
                             f"(remove the service with its data and install again)")
    for k, o in ops.items():
        if k in escolhidas or k in ja or not perguntar:
            continue
        lingua = "pt" if qhui.PTBR else "en"
        print(f"\n{manifest.text(o['question'], lingua)}")
        nomes = list(o["values"])
        for n, nome in enumerate(nomes, 1):
            print(f"  {n}) {manifest.text(o['values'][nome]['label'], lingua)}" + ("  [default]" if nome == o["default"] else ""))
        resp = input("> ").strip()
        escolhidas[k] = nomes[int(resp) - 1] if resp.isdigit() and 1 <= int(resp) <= len(nomes) else o["default"]
    return escolhidas or None


def run_one(a, ap, app, access, href_local, feitos=None, verbos=None):
    feitos = {} if feitos is None else feitos
    verbos = {} if verbos is None else verbos
    """Runs the chosen action for ONE service. Returns the exit code."""
    if app in NOT_QUADLET and not (APPS / app).is_dir():
        show_tailscale()
        return 0

    folder, only = find_app(app)
    escolhidas = parse_options(folder, a.option, a.apply and not a.prefix and sys.stdin.isatty()
                               and not (a.update or a.backup or a.restore or a.remove or a.reinstall),
                               Path(a.prefix) if a.prefix else None)
    s = Service(folder, a.prefix, only, escolhidas)

    if a.trial:
        # A trial ends by removing the service. So it may only ever be armed on one this very
        # command installs: not on one that is already here (it is somebody's app), and not
        # with the data deleted when there was data before (it is somebody's data).
        if s.installed():
            say(f"{app}: " + red(loc("--trial refused: it is already installed, and a trial is for a new install")))
            return 1
        if a.trial_purge:
            antes = trial_preexisting(s)
            if antes:
                say(f"{app}: " + red(loc("--trial-purge refused: there is data from before, and the trial would delete it:")))
                for x in antes[:6]:
                    say(f"    {x}")
                return 1

    if a.secret:
        return replace_secret(s, a.secret, a.apply)

    if a.verify:
        # Read-only, so it does not wait for --apply: the whole point is to be
        # cheap enough to run whenever you are unsure.
        return 0 if show_verify(s, find_tailnet(),
                                effective_access(s, access, href_local)[0]) else 1

    # A prerequisite that is not on the host is not a warning. The units would
    # copy, Quadlet would generate nothing from them, and the failure would
    # surface later as a start that says "Unit not found" and names no file.
    # Refuse before writing, naming what to install first. It applies to every
    # --access mode: `local` comments out the tsdproxy labels and the proxied
    # port, and leaves `Network=` exactly as it was.
    # Not under --prefix: that sandbox is a throwaway directory with nothing
    # installed in it by design, so every service would refuse. CI builds one
    # per app exactly that way.
    if not (a.remove or a.backup or a.restore or a.prefix):
        faltando = missing_prereqs(s)
        if faltando:
            say(f"{app}: {red(loc('missing prerequisite'))}")
            for dono, arq in faltando:
                say(f"  {arq} " + loc("belongs to") + f" {dono}, "
                    + loc("which is not installed"))
            donos = " ".join(sorted({d for d, _ in faltando}))
            say(loc("  install it first:") + f"  qh {donos} --apply")
            return 1
        sem_valor = missing_vars(s)
        if sem_valor and a.apply and sys.stdin.isatty():
            if ask_vars(s, sem_valor):
                sem_valor = missing_vars(s)
        if sem_valor:
            say(f"{app}: {red(loc('missing prerequisite'))}")
            for nome, path in sem_valor:
                say(f"  {nome} " + loc("is not set, and Volume= needs it:") + f" {path}")
            nomes = sorted({n for n, _ in sem_valor})
            say(loc("  set it, then run the install again:"))
            for nome in nomes:
                sugestao = var_default(s, nome).replace(str(Path.home()), "$HOME") or "/path/to/it"
                say(f"    echo \"{nome}={sugestao}\" >> ~/.config/environment.d/{s.dir.name}.conf")
            say("    systemctl --user daemon-reload")
            say(loc("  or run it with --apply in a terminal, and it asks"))
            return 1

    # A plain install over an installed service is never what someone means:
    # it rewrites the units and restarts, but leaves env, config and secrets
    # untouched — an update wearing the wrong name. Stop and let the caller
    # say which of the two they wanted.
    if not (a.update or a.reinstall or a.remove or a.backup or a.restore):
        here = s.installed()
        # Half installed does not count: a unit whose volumes were never created
        # can only fail, and refusing the plain install would send you to
        # --reinstall, which overwrites env and secrets to fix what is missing.
        completo = here and all(Path(c).exists() for c, arq in s.volumes()
                                if arq is not None)
        if here and completo:
            # "1 of 6" is the case worth seeing: a stack where only some units
            # are on the host refuses too, and --reinstall is what completes it.
            # `1/1` instead of "1 of 1": a word interpolated between two
            # translated halves is a word that stays English.
            say(f"{app}: {yellow(loc('already installed —'))}"
                f" {len(here)}/{len(s.units)} " + loc("unit(s) in")
                + f" {here[0].parent}")
            say("  --update     re-copies the units and restarts, keeping data, "
                  "env and secrets")
            say("  --reinstall  installs again, OVERWRITING env, config and secrets")
            # Still the answer to "what was my password" — the refusal is about
            # not reinstalling, not about withholding what is already there.
            show_secrets(s)
            return 1

    tailnet = find_tailnet()
    # Same precedence plan_update uses, so the address printed at the end is the
    # one the unit actually got: what you typed, then the saved rule, then what
    # the host already had.
    modo_efetivo, href_local = effective_access(s, access, href_local)
    for problem in preflight(s, tailnet, modo_efetivo == "local"):
        say(f"  !  {problem}")
    if a.update:
        verb, (steps, warnings) = "update", plan_update(s, access, href_local, a.latest, a.major, a.rollback_wait)
        if a.backup_first and steps:
            salvo, avisos = plan_backup_first(s, a.backup_first)
            steps, warnings = salvo + steps, avisos + warnings
    elif a.backup:
        verb, (steps, warnings) = "backup", plan_backup(s, a.out)
    elif a.restore:
        verb, (steps, warnings) = "RESTORE (overwrites)", plan_restore(s, a.restore)
    elif a.remove:
        verb, (steps, warnings) = ("remove + DELETE DATA" if a.purge else "remove",
                                   plan_remove(s, a.purge))
    else:
        verb = "reinstall" if a.reinstall else "install"
        interactive = a.apply and not a.prefix and sys.stdin.isatty()
        if a.ask_secrets and not interactive:
            ap.error(loc("--ask-secrets needs a terminal and --apply"))
        steps, warnings = plan_install(s, tailnet, force=a.reinstall,
                                       interactive=interactive,
                                       access=modo_efetivo,
                                       href_local=href_local,
                                       ask_secrets=a.ask_secrets,
                                       choices=parse_choices(a.choice))
        if a.trial and steps:
            steps += trial_steps(s, a.trial, a.trial_purge)

    if not steps:
        # With no steps, "done" would be a lie: the reason is in the warnings
        # (wrong file, nothing installed, missing volume). Being in sync is the
        # one case that is not a failure.
        em_dia = EM_DIA in warnings
        say(f"{app}: " + (loc(EM_DIA) if em_dia else loc("nothing to do for") + f" `{verb}`."))
        for w in warnings:
            if w is not EM_DIA:
                say(f"  !  {loc(w)}")
        return EM_SINCRONIA if em_dia else 1

    say(f"{app}: {verbo(verb, 1)}, {len(steps)} " + loc("steps")
        + ("" if a.apply else "  " + loc("(dry-run)")))
    for desc, _ in steps:
        say(f"  {'->' if a.apply else '  '} {desc}")
    for w in warnings:
        say(f"  {yellow('!')}  {loc(w)}")

    if not a.apply:
        if not (a.remove or a.backup or a.restore):
            show_addresses(s, tailnet, modo_efetivo)
            if not a.update:
                show_secrets(s)
        return 0

    if a.purge or a.restore:
        # Deleting/overwriting data is irreversible: confirm by typing the name.
        # With several services, each one asks for its own — on purpose.
        say("\nThis OVERWRITES the current data, with no way back."
              if a.restore else "\nThis DELETES the data listed above, with no way back.")
        if a.confirmed:
            say(loc("confirmed when the trial was armed; nobody is here to type it."))
        else:
            try:
                # loc() by hand: input() does not go through say()
                if input(loc(f"type `{app}` to confirm: ")).strip() != app:
                    say("cancelled.")
                    return 1
            except (EOFError, KeyboardInterrupt):
                say("\ncancelled.")
                return 1

    for n, (desc, action) in enumerate(steps):
        # Said before it runs, so a front end (and a person watching a long step) knows which one is under way.
        say(f"[{n + 1}/{len(steps)}] {desc}")
        t0 = time.monotonic()
        try:
            action()
            say(f"      {step_receipt(time.monotonic() - t0)}")      # the receipt: what the step took, read by the panel too
            rotulo = classificar(desc, action)
            if rotulo:
                feitos[rotulo] = feitos.get(rotulo, 0) + 1
        # A step is not only a subprocess. `mkdir`, `unlink`, `write_bytes` and
        # `write_text` raise OSError on a full or read-only disk; `set_env_value`
        # raises re.error on a value the user typed; `getpass` raises EOFError on
        # Ctrl-D. Catching only CalledProcessError turned each of those into a
        # traceback with the service half installed and never restarted.
        except (subprocess.CalledProcessError, OSError, EOFError,
                KeyboardInterrupt, re.error) as e:
            detalhe = (getattr(e, "stderr", None) or str(e)
                       or type(e).__name__).strip()
            say(f"\n{red(loc('FAILED at:'))} {desc}\n{detalhe}", file=sys.stderr)
            undo(steps[n + 1:])
            if isinstance(e, KeyboardInterrupt):
                raise
            return 1
    # Counted here and not before the loop: this is what drives the green
    # `done:` line, and a run that failed at step 2 was still printing it.
    verbos[verb] = verbos.get(verb, 0) + 1
    unit = (s.main_unit() or Path(app)).stem
    if a.restore:
        say(f"\n{app}: restored.")
    elif a.backup:
        say(f"\n{app}: backup ready.")
    elif a.remove:
        say(f"\n{app} removed.")
    else:
        say(f"\n{app}: {green(loc('done.'))} " + loc("Check with:")
            + f"  systemctl --user status {unit}")
        show_addresses(s, tailnet, modo_efetivo)
        # Not on an update: it changes no credential, and `qh --all --update`
        # would spill every password in the terminal at once. `qh <app>` still
        # prints it, which is the deliberate way to look one up.
        if not a.update:
            show_secrets(s)
    if warnings and not (a.remove or a.backup or a.restore):
        say("The items marked (!) above were not done — see the app's notes in the panel (apps/%s/notes.md)" % s.name)
    # The plan reaching its last step is not the same as the service working.
    # Nothing to verify after a backup (the data did not change) or a remove
    # (the service is meant to be gone), and --prefix is a sandbox with no
    # systemd or podman behind it.
    if a.backup or a.remove or a.prefix:
        return 0
    return 0 if show_verify(s, tailnet, modo_efetivo) else 1


def zerobyte_jobs(called):
    """`--zerobyte`: hand over to the job generator in apps/zerobyte/jobs/.

    It lives with the service and not here because it is Zerobyte's, but it
    imports Service to know which volume folders are this repository's — so it
    only runs from inside the repository, which is where `qh` points.
    """
    caminho = APPS / "zerobyte" / "jobs" / "zerobyte-jobs.py"
    spec = importlib.util.spec_from_file_location("zerobyte_jobs", caminho)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    sys.argv = [f"{called} --zerobyte", *(x for x in sys.argv[1:] if x != "--zerobyte")]
    return mod.main()


# -- instances ---------------------------------------------------------------------

def all_host_ports():
    """Every host port any unit in apps/ (instances included) publishes."""
    return instances.host_ports(u.read_text() for u in APPS.glob("*/*.container"))


def sync_instances(home, prune=True):
    """Builds, or refreshes, the folder of every recorded instance, and drops the ones nobody recorded.

    The folder is rebuilt only when the base app (or the record) changed, so a run that changes nothing writes
    nothing and two runs at once do not trip over each other."""
    reg = instances.load(home)
    mudou = False
    for nome, rec in reg.items():
        if "import" in rec:
            write_import(APPS / nome, rec["import"]["files"])
            continue
        base, dest = APPS / rec["app"], APPS / nome
        if not base.is_dir():
            continue
        fp = instances.fingerprint(base, rec["name"], rec.get("ports", {}))
        if dest.is_dir() and instances.current(dest, fp):
            continue
        ports = instances.make(base, dest, rec["name"], all_host_ports() - {int(p) for u in rec.get("ports", {}).values()
                                                                             for p in u.values()},
                               manifest, rec.get("ports"))
        if ports != rec.get("ports"):
            rec["ports"], mudou = ports, True
    if mudou:
        instances.save(home, reg)
    for d in list(APPS.iterdir()) if prune else []:
        if d.is_dir() and instances.is_instance(d) and d.name not in reg:
            shutil.rmtree(d)
    # the drafts of the store (outside the repository): a stale one goes
    rascunhos = drafts_root(home)
    for d in list(rascunhos.iterdir()) if prune and rascunhos.is_dir() else []:
        if d.is_dir() and not instances.fresh_draft(d):
            shutil.rmtree(d, ignore_errors=True)


def taken_names(home):
    """App folder names that are real apps, plus the instances recorded for this home (an unrecorded
    instance folder is a leftover of a dry run and can be rebuilt)."""
    return ({d.name for d in APPS.iterdir() if d.is_dir() and not instances.is_instance(d)}
            | set(instances.load(home)))


def create_instance(app, inst, home, record, draft=False):
    """Makes `<app>-<inst>`: returns its name, or raises SystemExit with the reason. `record` saves it (an apply).
    `draft` leaves a mark so the folder stays a few hours unrecorded: the panel customizes it before the install."""
    base = APPS / app
    if not base.is_dir() or instances.is_instance(base):
        raise SystemExit(f"{app}: --instance needs one of the apps in apps/ (not an instance, not a single unit)")
    motivo = instances.refusal(base) or instances.name_problem(app, inst, taken_names(home))
    if motivo:
        raise SystemExit(f"{app}: {motivo}")
    nome = f"{app}-{inst}"
    destino = drafts_root(home) / nome if draft else APPS / nome
    ports = instances.make(base, destino, inst, all_host_ports(), manifest)
    if draft:
        (destino / instances.DRAFT).write_text("")
    if record:
        shutil.rmtree(drafts_root(home) / nome, ignore_errors=True)         # the real instance replaces its draft
        reg = instances.load(home)
        reg[nome] = {"app": app, "name": inst, "ports": ports}
        instances.save(home, reg)
    return nome


def write_import(dest, files):
    """Writes the folder of an imported compose (outside git, skipped by check.py) unless it already holds exactly this."""
    import hashlib
    fp = hashlib.sha1(json.dumps(files, sort_keys=True).encode()).hexdigest()[:16]
    if dest.is_dir() and instances.current(dest, fp):
        return
    shutil.rmtree(dest, ignore_errors=True)
    for rel, texto in files.items():
        f = dest / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(texto)
    (dest / instances.MARKER).write_text(f"import\n{fp}\n")
    (dest / ".gitignore").write_text("*\n")


def run_import(origem, nome, home, apply, texto=None):
    """`--import FILE --name NAME`: turns a compose file into the folder of an ordinary app and returns its name."""
    import composeimport as CI
    if not nome:
        raise SystemExit(loc("--import needs --name: the name of the app that will be created"))
    try:
        if texto is None:
            texto = sys.stdin.read() if origem == "-" else Path(origem).read_text()
    except OSError as e:
        raise SystemExit(f"{origem}: {e}")
    if nome in taken_names(home):
        raise SystemExit(f"{nome}: " + loc("there is already an app or instance with this name"))
    head = tags = None
    if not SANDBOX:
        import updates as U
        head, tags = U._manifest_head, U.registry_tags
    try:
        r = CI.convert(texto, nome, head, tags, all_host_ports(), instances.port_free)
    except CI.Unsupported as e:
        raise SystemExit(f"{origem}: {e}")
    say(CI.render(r))
    r.files["compose.yml"] = texto
    write_import(APPS / nome, r.files)
    if apply:
        reg = instances.load(home)
        reg[nome] = {"import": {"files": r.files}}
        instances.save(home, reg)
    else:
        shutil.rmtree(APPS / nome, ignore_errors=True)
    return nome


def probe_health(unit, cname):
    """unit_health, with a container that has no healthcheck ('up') counted as running, which wait_healthy takes as good after a few quiet seconds."""
    h = unit_health(unit, cname)
    return "running" if h == "up" else h


def process_count(cname):
    """How many processes the container runs (`podman top`), or None when it cannot be read."""
    r = subprocess.run(["podman", "top", cname, "pid"], capture_output=True, text=True)
    return len(r.stdout.split("\n")) - 2 if r.returncode == 0 and r.stdout.strip() else None


def lost_processes(antes, agora):
    """A hardened container that answers healthy but runs far fewer processes than before has part of the app dead
    (libreoffice and inkscape answered 200 on the page with the desktop's app already gone): 60% of the baseline is the line."""
    return antes is not None and agora is not None and antes >= 5 and agora < antes * 0.6


HARDEN_STEPS = (("DropCapability=ALL",), ("ReadOnly=true", "Tmpfs=/tmp:size=64M"))


def refusal_reason(unit, desde):
    """What the unit said when it did not come up: the lines of its journal that name an error, else the last ones."""
    r = subprocess.run(["journalctl", "--user", "-u", unit, "--since", desde, "-n", "40", "--no-pager", "-o", "cat"],
                       capture_output=True, text=True)
    linhas = [l.strip() for l in r.stdout.splitlines() if l.strip()]
    ruins = [l for l in linhas if re.search(r"error|denied|not permitted|read-only|cannot|failed|fatal|panic", l, re.I)]
    return " | ".join((ruins or linhas)[-3:])[:300] or "did not become healthy"


def run_harden(app, home, apply):
    """`qh <app> --harden`: tries, unit by unit, DropCapability=ALL and ReadOnly=true+Tmpfs on the running app, keeps what comes
    up healthy and records what was refused with the error (the measurement of CLAUDE.md's "Hardening de serviço novo")."""
    reg = instances.load(home)
    rec = reg.get(app)
    if not rec or "import" not in rec:
        raise SystemExit(f"{app}: " + loc("--harden is for apps made by --import"))
    svc = Service(app, home if SANDBOX else None)
    unidades = [u for u in svc.units if u.suffix == ".container"]
    say(f"{app}: " + loc("will try, one unit at a time:") + " " + "; ".join("+".join(x) for x in HARDEN_STEPS))
    if not apply or SANDBOX:
        say(loc("(dry run: add --apply to restart the units and measure)") if not apply else "(sandbox, not executed)")
        return 0
    instalados = {p.name: p for p in svc.installed()}
    principal = app
    aceito, recusado = {}, {}
    for u in unidades:
        nome = u.stem
        host = instalados.get(u.name)
        if host is None:
            raise SystemExit(f"{nome}: " + loc("not installed; install the app first"))
        texto = host.read_text()
        m = re.search(r"^ContainerName=(\S+)", texto, re.M)
        cname = m.group(1) if m else nome
        tm = re.search(r"^TimeoutStartSec=(\d+)", texto, re.M)
        espera = (int(tm.group(1)) if tm else 60) + 15
        dropin = host.parent / f"{u.name}.d"
        arq = dropin / "95-probe.conf"
        ok = []
        base_procs = process_count(cname)
        for passo in HARDEN_STEPS:
            candidatas = [*ok, *passo]
            dropin.mkdir(exist_ok=True)
            arq.write_text("[Container]\n" + "\n".join(candidatas) + "\n")
            desde = time.strftime("%Y-%m-%d %H:%M:%S")
            say(f"  {nome}: " + "+".join(passo) + " ...")
            run(["systemctl", "--user", "daemon-reload"])
            subprocess.run(["systemctl", "--user", "reset-failed", nome], capture_output=True)
            subprocess.run(["systemctl", "--user", "restart", nome], capture_output=True)
            subprocess.run(["systemctl", "--user", "start", principal], capture_output=True)
            bom, porque = wait_healthy({nome: cname}, espera, health=probe_health)
            if bom:
                time.sleep(8)       # the app a session starts on its own (a desktop's window) can die a few seconds after the page answers
                agora = process_count(cname)
                if lost_processes(base_procs, agora):
                    bom = False
                    porque = f"{agora} processes where there were {base_procs}"
            if bom:
                ok = candidatas
                say("    " + green(loc("accepted")))
            else:
                motivo = refusal_reason(nome, desde) if "processes where" not in str(porque) else str(porque)
                recusado.setdefault(nome, {})["+".join(passo)] = motivo
                say("    " + red(loc("refused")) + f": {motivo}")
        shutil.rmtree(dropin, ignore_errors=True)
        run(["systemctl", "--user", "daemon-reload"])
        if ok:
            aceito[u.name] = ok
    # keep what came up: into the record (the folder is rebuilt from it) and into the unit on the host
    files = dict(rec["import"]["files"])
    for arquivo, linhas in aceito.items():
        corpo = files[arquivo].rstrip("\n")
        corpo = corpo.replace("\n[Install]", "\n" + "\n".join(linhas) + "\n\n[Install]", 1) if "\n[Install]" in corpo else corpo + "\n" + "\n".join(linhas)
        files[arquivo] = qhui.format_unit(corpo + "\n")
    files["hardening.json"] = json.dumps({"tested": time.strftime("%Y-%m-%d"), "accepted": aceito, "refused": recusado}, indent=2) + "\n"
    antigo = {n: p.read_text() for n, p in instalados.items()}
    rec["import"]["files"] = files
    instances.save(home, reg)
    write_import(APPS / app, files)
    for arquivo in aceito:
        instalados[arquivo].write_text(files[arquivo])
    run(["systemctl", "--user", "daemon-reload"])
    if aceito:
        for u in unidades:
            subprocess.run(["systemctl", "--user", "restart", u.stem], capture_output=True)
        subprocess.run(["systemctl", "--user", "start", principal], capture_output=True)
        bom, porque = wait_healthy({u.stem: u.stem for u in unidades}, 180, health=probe_health)
        if not bom:
            for n, t in antigo.items():
                instalados[n].write_text(t)
            run(["systemctl", "--user", "daemon-reload"])
            subprocess.run(["systemctl", "--user", "restart", principal], capture_output=True)
            raise SystemExit(f"{app}: " + loc("the units together did not come up with the accepted hardening; the previous units were put back") + f" ({porque})")
    say(f"{app}: " + loc("accepted") + f" {sum(len(v) for v in aceito.values())}, " + loc("refused") + f" {sum(len(v) for v in recusado.values())}"
        + " (" + loc("recorded in the app folder") + ": hardening.json)")
    return 0


def forget_instance(home, nome):
    reg = instances.load(home)
    if reg.pop(nome, None) is not None:
        instances.save(home, reg)
    d = APPS / nome
    if d.is_dir() and instances.is_instance(d):
        shutil.rmtree(d)


# -- the tailnet as part of the project (network.py) --------------------------------------

def network_ctx(home, prefix=None):
    """The real hooks network.py works through: commands, this engine's helpers, the host."""
    home = Path(home)
    pre = ["--prefix", str(prefix)] if prefix else []
    cache = {}

    def engine(args):
        r = subprocess.run([sys.executable, str(ROOT / "install.py"), *args, *pre], text=True, capture_output=True,
                           env={**os.environ, "QH_LANG": os.environ.get("QH_LANG", "en")})
        for l in (r.stdout + r.stderr).splitlines():
            say(f"       {l}")
        if r.returncode:
            raise subprocess.CalledProcessError(r.returncode, args, r.stdout, r.stderr)

    def unit_active(u):
        if SANDBOX:
            return False
        return subprocess.run(["systemctl", "--user", "is-active", "--quiet", u]).returncode == 0

    def app_installed(app):
        return bool(Service(app, home).installed()) if (APPS / app).is_dir() else False

    def edit(path, chave, valor):
        f = Path(path)
        if not f.is_file():
            raise OSError(f"{f} does not exist yet — install the app first")
        novo = network.edit_yaml_value(f.read_text(), chave, valor)
        if novo is None:
            raise OSError(f"{f}: no `{chave}` to set")
        f.write_text(novo)

    hs_cfg = home / ".config/containers/volumes/headscale/config/config.yaml"
    tsd_cfg = home / ".config/containers/volumes/tsdproxy/config/tsdproxy.yaml"
    ts = lambda: os.environ.get("QH_TAILSCALE") or shutil.which("tailscale")

    def hs(*args):
        r = subprocess.run(["podman", "exec", "headscale", "headscale", *args], capture_output=True, text=True, timeout=60)
        if r.returncode:
            raise subprocess.CalledProcessError(r.returncode, args, r.stdout, r.stderr)
        return r.stdout

    def headscale_restart():
        run(["systemctl", "--user", "restart", "headscale"])
        if SANDBOX:
            return
        for _ in range(30):
            if subprocess.run(["podman", "exec", "headscale", "headscale", "health"], capture_output=True).returncode == 0:
                return
            time.sleep(2)
        raise OSError("Headscale did not answer within a minute: see `journalctl --user -u headscale`")

    def headscale_key():
        if SANDBOX:
            say("       (sandbox, not executed: a Headscale user and a reusable pre-authenticated key)")
            cache["key"] = "sandbox-key"
            return
        try:
            hs("users", "create", "qh")
        except subprocess.CalledProcessError:
            pass                                       # it exists already
        uid = next(u["id"] for u in json.loads(hs("users", "list", "-o", "json")) if u["name"] == "qh")
        cache["key"] = json.loads(hs("preauthkeys", "create", "--user", str(uid), "--reusable", "--expiration", "87600h", "-o", "json"))["key"]

    def ts_run(cmd):
        if SANDBOX:
            say(f"       (sandbox, not executed: {esconde(' '.join(cmd))})")
            return
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for linha in p.stdout:                         # the sign-in link, when there is no key, is in here
            say(f"       {esconde(linha.rstrip())}")
        if p.wait():
            raise subprocess.CalledProcessError(p.returncode, cmd[:2])

    def esconde(texto):
        """A command or its error, without the pre-authenticated key: it ends up in the panel's job log."""
        return re.sub(r"(--auth-?key=)\S+", r"\1…", texto)

    def lembra_perfil():
        """Keeps the host's Tailscale profile before it signs in elsewhere, so `--network tailscale` can switch back to it.
        True when the host is signed in to Tailscale."""
        def ler(*args):
            return subprocess.run([ts() or "tailscale", *args], capture_output=True, text=True, timeout=20).stdout
        prefs = ler("debug", "prefs")
        if SANDBOX or '"LoggedOut": true' in prefs or "tailscale.com" not in prefs.partition('"ControlURL"')[2].partition("\n")[0]:
            return False
        atual = [l.split()[0] for l in ler("switch", "--list").splitlines()[1:] if l.rstrip().endswith("*")]
        if atual:
            network.save(home, {**network.load(home), "ts_profile": atual[0]})
        return True

    def ts_login(url, key):
        # `login`, not `up`: it adds a profile and keeps the one the host had, and `up` refuses to change the server
        # of a signed-in host. The operator is per profile, so the new one needs it too.
        if lembra_perfil() and url and os.geteuid() != 0:
            # The operator belongs to a profile: the one `login` creates has none yet, the rest of the command is refused
            # and the host is left signed out, with no way back without root.
            raise OSError("this host is signed in to Tailscale, and only root can sign it in elsewhere without leaving it signed out. "
                          f"Do it by hand: sudo tailscale login --operator={getpass.getuser()} --login-server={url} "
                          "(the key: podman exec headscale headscale preauthkeys create)")
        ts_run([ts() or "tailscale", "login", "--timeout=180s", f"--operator={getpass.getuser()}"]
               + ([f"--login-server={url}"] if url else []) + ([f"--auth-key={key}"] if key else []))

    def ts_switch(perfil):
        ts_run([ts() or "tailscale", "switch", perfil])

    # tsdproxy keeps one auth key: the one for Tailscale is set aside while it holds Headscale's.
    chave_tsd = home / ".config/containers/secrets/tsdproxy/authkey.txt"
    guardada = chave_tsd.with_name("authkey.tailscale.txt")

    def tsdproxy_control(url):
        edit(tsd_cfg, "tailscale.providers.default.controlUrl", url)
        if "tailscale.com" in url and guardada.is_file():
            store_secret(Service("tsdproxy", home), "authkey", guardada.read_text())
            guardada.unlink()
        if unit_active("tsdproxy"):
            run(["systemctl", "--user", "restart", "tsdproxy"])

    def tsdproxy_setup(url, key):
        if not app_installed("tsdproxy"):
            engine(["tsdproxy", "--apply"])
        if tsd_cfg.is_file() and chave_tsd.is_file() and "controlplane.tailscale.com" in tsd_cfg.read_text() and not guardada.exists():
            os.close(os.open(guardada, os.O_WRONLY | os.O_CREAT, 0o600))
            guardada.write_text(chave_tsd.read_text())
        store_secret(Service("tsdproxy", home), "authkey", key)
        tsdproxy_control(url)
        run(["systemctl", "--user", "restart", "tsdproxy"])

    def write_tailnet(nome):
        if not nome and SANDBOX:
            say("       (sandbox, not executed: the tailnet's name is read from the host)")
            return
        if not nome:
            raise OSError("no tailnet name: pass --tailnet NAME")
        f = home / ".config/environment.d/tailnet.conf"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(f"TAILNET={nome}\n")

    def tailnet_apps():
        saida = []
        for d in sorted(x.name for x in APPS.iterdir() if x.is_dir() and not instances.is_instance(x)):
            s = Service(d, home)
            if d != "tsdproxy" and s.installed() and any(k == "Label" and v.startswith("tsdproxy.enable") for k, v in s.ds):
                saida.append(d)
        return saida

    def https_apps():
        return [d for d in tailnet_apps() if manifest.load(APPS / d).get("requires_https")]

    def stop_unit(u):
        run(["systemctl", "--user", "mask", "--now", u])

    def start_unit(u):
        run(["systemctl", "--user", "unmask", u])
        run(["systemctl", "--user", "start", u])

    leitura = lambda cmd: run_read(cmd) if (not SANDBOX or os.environ.get("QH_TAILSCALE")) else None
    return {"home": home, "run": run, "tailscale_bin": ts, "run_read": leitura,
            "default_server_url": lambda: f"http://{local_ip()}:{network.HEADSCALE_URL_PORT}",
            "app_installed": app_installed, "unit_active": unit_active, "secret_exists": lambda n: False if SANDBOX else secret_exists(n),
            "saved_access": lambda: saved_access(home), "save_access": lambda m: save_access(m, home),
            "access_drift": lambda m: access_drift(m, prefix), "engine": engine, "stop_unit": stop_unit, "start_unit": start_unit,
            "tailnet_apps": tailnet_apps, "https_apps": https_apps,
            "headscale_config": lambda url, nome: (edit(hs_cfg, "server_url", url), edit(hs_cfg, "dns.base_domain", ".".join((nome, "ts", "net")))),
            "headscale_restart": headscale_restart, "headscale_key": headscale_key, "key": lambda: cache.get("key", ""),
            "ts_login": ts_login, "ts_switch": ts_switch, "tsdproxy_setup": tsdproxy_setup, "tsdproxy_control": tsdproxy_control, "write_tailnet": write_tailnet,
            "tailnet_from_host": lambda: ((network.tailscale_state({"tailscale_bin": ts, "run_read": leitura})["domain"]) or "").removesuffix(".ts.net")}


def run_apply_tz(apps, apply, prefix=None):
    """`qh --apply-tz`: make the zone take effect NOW: every installed app that is running restarts, so its container starts with it.
    A stopped app stays stopped. (The env files were already put right when the zone was saved.)"""
    home = Path(prefix) if prefix else None
    zona = saved_tz(home)
    if not zona:
        say(loc("no zone chosen yet: qh --set-tz ZONE"))
        return 1
    plano = []
    for pasta in sorted(x.name for x in APPS.iterdir() if x.is_dir()) if apps is None else apps:
        s = Service(pasta, str(home) if home else None)
        if not s.installed():
            continue
        passos = []
        for u in restart_order(s.installed()):
            if SANDBOX or subprocess.run(["systemctl", "--user", "is-active", "--quiet", f"{u}.service"]).returncode == 0:
                passos.append((f"systemctl --user restart {u}", lambda u=u: restart_unit(u)))
        if passos:
            plano.append((pasta, passos))
    if not plano:
        say(f"{loc('nothing running to restart; new starts use')} {zona}")
        return 0
    say(f"{loc('time zone')}: {zona}, {len(plano)} app(s)" + ("" if apply else "  (dry-run)"))
    falhou = 0
    for i, (app, passos) in enumerate(plano, 1):
        say(f"=== [{i}/{len(plano)}] {app} ===")
        say(f"{app}: {len(passos)} {loc('steps')}")
        for desc, _ in passos:
            say(f"  {'->' if apply else '  '} {desc}")
        if not apply:
            continue
        for n, (desc, fn) in enumerate(passos):
            say(f"[{n + 1}/{len(passos)}] {desc}")
            t0 = time.monotonic()
            try:
                fn()
            except (subprocess.CalledProcessError, OSError) as e:
                say(f"\n{red('FAILED at:')} {desc}\n{(getattr(e, 'stderr', None) or str(e) or type(e).__name__).strip()}", file=sys.stderr)
                falhou += 1
                break
            say(f"      {step_receipt(time.monotonic() - t0)}")
    if apply:
        say(f"\n{loc('time zone')}: " + (green('done.') if not falhou else red(f"{falhou} {loc('app(s) failed')}")))
    return 1 if falhou else 0


def run_network(mode, opts, apply, prefix=None):
    """`qh --network MODE`: the plan, and with --apply the steps. Returns the exit code."""
    home = Path(prefix) if prefix else Path.home()
    ctx = network_ctx(home, prefix)
    if mode is True:                                   # bare --network: where things stand
        s = network.state(ctx)
        say(f"network: {s['mode']}" + ("" if s["chosen"] else "  (not chosen yet; Tailscale is what a host without a choice has always had)"))
        t = s["tailscale"]
        say("  tailscale: " + ("not installed" if not t["installed"] else "tailscaled not running" if not t["active"]
                              else f"{t['backend']}" + (f", {t['ip']}" if t["ip"] else "") + (f", {t['domain']}" if t["domain"] else "")))
        say(f"  headscale: {'running' if s['headscale']['active'] else 'installed' if s['headscale']['installed'] else 'not installed'}"
            + (f"  ({s['server_url']})" if s["mode"] == "headscale" else ""))
        say(f"  tsdproxy:  {'running' if s['tsdproxy']['active'] else 'installed' if s['tsdproxy']['installed'] else 'not installed'}"
            + ("" if s["tsdproxy"]["authkey"] else "  (no authkey secret yet)"))
        return 0
    steps, avisos = network.plan(mode, opts, ctx)
    if not steps:
        for w in avisos:
            say(f"  !  {w}")
        return 1
    say(f"network: {mode}, {len(steps)} steps" + ("" if apply else "  (dry-run)"))
    for desc, _ in steps:
        say(f"  {'->' if apply else '  '} {desc}")
    for w in avisos:
        say(f"  {yellow('!')}  {w}")
    if not apply:
        return 0
    for desc, fn in steps:
        try:
            fn()
        except (subprocess.CalledProcessError, OSError, StopIteration, ValueError) as e:
            say(f"\n{red('FAILED at:')} {desc}\n{(getattr(e, 'stderr', None) or str(e) or type(e).__name__).strip()}", file=sys.stderr)
            return 1
    say(f"\nnetwork: {green('done.')} {mode}")
    return 0


def shared_vars(home=None):
    """[{name, value, apps}]: the path variables (`vars` of an app.json) that installed apps use, with the value the systemd
    manager has now and which apps read it. One value serves all of them, which is why it is edited in one place."""
    home = home or Path.home()
    usos = {}
    for pasta in sorted(p.name for p in APPS.iterdir() if p.is_dir()):
        if pasta.startswith("_"):
            continue
        try:
            s = Service(pasta, home)
            if not s.installed():
                continue
            for nome in (s.manifest.get("vars") or {}):
                usos.setdefault(nome, []).append(pasta)
        except (OSError, ValueError, KeyError):
            continue
    return [{"name": n, "value": manager_var(n), "apps": a} for n, a in sorted(usos.items())]


def run_set_var(spec, apply, prefix=None, copy=False):
    """`qh --set-var NAME=PATH`: one value of a path variable for every app that uses it. Writes it once
    (`environment.d/qh-vars.conf`), takes the lines of the per-app files out, makes the folder, optionally copies the old one
    into it, and restarts the apps. Returns the exit code."""
    home = Path(prefix) if prefix else Path.home()
    nome, _, valor = spec.partition("=")
    nome = nome.strip()
    atuais = {v["name"]: v for v in shared_vars(home)}
    if nome not in atuais:
        say(f"  {red('!')}  {nome or '?'}: no installed app uses a variable with that name"
            + (" (" + ", ".join(atuais) + ")" if atuais else ""), file=sys.stderr)
        return 1
    valor = os.path.abspath(os.path.expanduser(valor.strip()))
    if not valor.strip() or any(c.isspace() for c in valor):
        say(f"  {red('!')}  the path is empty or has a space: Volume= would cut it there", file=sys.stderr)
        return 1
    antigo, apps = atuais[nome]["value"], atuais[nome]["apps"]
    envd = home / ".config/environment.d"
    conf = envd / "qh-vars.conf"
    # the new folder gets the owner of the old one (the containers' user, not this one), or the apps could not write to it
    passos = [(f"make {valor}", (lambda: run(["podman", "unshare", "sh", "-c", 'mkdir -p "$1" && chown --reference="$2" "$1"', "sh", valor, antigo]))
               if antigo and Path(antigo).is_dir() and not SANDBOX else (lambda: Path(valor).mkdir(parents=True, exist_ok=True)))]
    if copy and antigo and os.path.abspath(antigo) != valor:
        passos.append((f"copy {antigo} into {valor} (as the owner the containers use)",
                       lambda: run(["podman", "unshare", "cp", "-a", antigo.rstrip("/") + "/.", valor])))

    def gravar():
        envd.mkdir(parents=True, exist_ok=True)
        linhas = [l for l in (conf.read_text().splitlines() if conf.exists() else []) if not l.startswith(f"{nome}=")]
        conf.write_text("\n".join(linhas + [f"{nome}={valor}"]) + "\n")
        for f in sorted(envd.glob("*.conf")):
            if f == conf:
                continue
            velhas = f.read_text().splitlines()
            novas = [l for l in velhas if not l.startswith(f"{nome}=")]
            if novas != velhas:
                f.write_text("\n".join(novas) + "\n") if novas else f.unlink()
    passos.append((f"write {nome}={valor} in {conf} and take it out of the per-app files", gravar))
    if not SANDBOX:
        passos.append(("systemctl --user daemon-reload", lambda: run(["systemctl", "--user", "daemon-reload"])))
        for a in apps:
            passos.append((f"restart {a}", lambda a=a: run(["systemctl", "--user", "restart", a])))
    say(f"set-var {nome}: {antigo or '(unset)'} -> {valor}, {len(passos)} steps, used by {', '.join(apps)}" + ("" if apply else "  (dry-run)"))
    for desc, _ in passos:
        say(f"  {'->' if apply else '  '} {desc}")
    if not apply:
        return 0
    for desc, f in passos:
        try:
            f()
        except (subprocess.CalledProcessError, OSError) as e:
            say(f"\n{red('FAILED at:')} {desc}\n{(getattr(e, 'stderr', None) or str(e)).strip()}", file=sys.stderr)
            return 1
    say(f"\nset-var: {green('done.')}")
    return 0


def store_tailnet_key(home, valor):
    """Keeps the API token as the Podman secret `tailscale-api-key` (and its 0600 file, which is what a sandbox reads)."""
    d = Path(home) / ".config/containers/secrets/tailnet"
    d.mkdir(parents=True, exist_ok=True, mode=0o700)
    f = d / "api-key.txt"
    fd = os.open(f, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        fh.write(valor)
    f.chmod(0o600)
    if not SANDBOX:
        if secret_exists(tailnetapi.SECRET):
            run(["podman", "secret", "rm", tailnetapi.SECRET])
        run(["podman", "secret", "create", tailnetapi.SECRET, str(f)])


def run_tailnet_key(prefix=None):
    """`qh --tailnet-key`: the Tailscale API access token, read from the terminal (hidden) or stdin, checked against the API, then kept as a
    Podman secret. It is what lets `qh <app> --remove` and `qh --tailnet-prune` take nodes off the tailnet. Returns the exit code."""
    home = Path(prefix) if prefix else Path.home()
    if sys.stdin.isatty():
            valor = getpass.getpass("Tailscale API access token (tskey-api-..., from Settings > Keys in the admin; 90 days at most): ")
    else:
        valor = sys.stdin.readline()
    valor = valor.strip()
    if not re.fullmatch(r"tskey-api-[A-Za-z0-9_-]{8,}", valor) and not os.environ.get("QH_TAILSCALE_API"):
        say(f"  {red('!')}  that is not an API access token (it starts with tskey-api-); an auth key (tskey-auth-) cannot list or delete devices", file=sys.stderr)
        return 1
    try:
        n = len(tailnetapi.devices(valor))
    except tailnetapi.ApiError as e:
        say(f"  {red('!')}  {e}", file=sys.stderr)
        return 1
    store_tailnet_key(home, valor)
    say(f"tailnet key: {green('saved')} (the token sees {n} devices). Next: qh --tailnet-prune (dry-run), and qh <app> --remove takes the app's node off by itself.")
    say(f"  the nodes tsdproxy makes have to carry the tag {network.load(home)['api_tag']}: make the tsdproxy auth key with it (Settings > Keys, tag), and the tag needs a tagOwners entry in the access policy.")
    return 0


def run_tailnet_prune(apply, prefix=None, days=None):
    """`qh --tailnet-prune`: lists (and with --apply deletes) the tailnet nodes of apps that are not installed any more: the ones that carry the tsdproxy
    tag, are offline and were last seen more than N days ago. Returns the exit code."""
    home = Path(prefix) if prefix else Path.home()
    if NETWORK_MODE != "tailscale":
        say(f"  {red('!')}  the cleanup is for the Tailscale network (this host is on: {NETWORK_MODE}); on Headscale, `headscale nodes delete` does it", file=sys.stderr)
        return 1
    token = tailnet_token(home)
    if not token:
        say(f"  {red('!')}  no API token yet: qh --tailnet-key", file=sys.stderr)
        return 1
    cfg = network.load(home)
    dias = days or cfg["prune_days"]
    try:
        devs = tailnetapi.devices(token)
    except tailnetapi.ApiError as e:
        say(f"  {red('!')}  {e}", file=sys.stderr)
        return 1
    guardar = set(installed_node_names(home)) | {"tsdproxy"}
    apagar, ficam = tailnetapi.plan_prune(devs, guardar, cfg["api_tag"], dias)
    say(f"tailnet-prune: {len(apagar)} node(s) with {cfg['api_tag']}, offline for {dias}+ days and not an installed app" + ("" if apply else "  (dry-run)"))
    for d in apagar:
        say(f"  {'->' if apply else '  '} {tailnetapi.describe(d)}")
    for d, why in ficam:
        say(f"  {yellow('!')}  {tailnetapi.short(d)} stays: {why}")
    if not apagar or not apply:
        return 0
    falhou = 0
    for d in apagar:
        try:
            tailnetapi.delete(token, d.get("id"))
        except tailnetapi.ApiError as e:
            falhou += 1
            say(f"  {red('!')}  {tailnetapi.short(d)} could not be deleted: {e}", file=sys.stderr)
    say(f"\ntailnet-prune: {green('done.')} {len(apagar) - falhou} deleted" + (f", {falhou} failed" if falhou else ""))
    return 1 if falhou else 0


def store_sandbox_credential(home, kit, env, valor):
    """Keeps an agent's credential as the Podman secret `sandbox-<kit>-<env>` (and its 0600 file, which is what a sandbox run reads)."""
    nome = sandbox.secret_name(kit, env)
    d = Path(home) / ".config/containers/secrets/sandbox"
    d.mkdir(parents=True, exist_ok=True, mode=0o700)
    f = d / f"{nome}.txt"
    fd = os.open(f, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        fh.write(valor)
    f.chmod(0o600)
    if not SANDBOX:
        if secret_exists(nome):
            run(["podman", "secret", "rm", nome])
        run(["podman", "secret", "create", nome, str(f)])
    return nome


def store_sandbox_secret(home, nome, valor):
    """A Podman secret of a sandbox (the token the sandbox presents to its gateway), with its 0600 file under ~/.config/containers/secrets/sandbox/."""
    d = Path(home) / ".config/containers/secrets/sandbox"
    d.mkdir(parents=True, exist_ok=True, mode=0o700)
    f = d / f"{nome}.txt"
    fd = os.open(f, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        fh.write(valor)
    f.chmod(0o600)
    if not SANDBOX:
        if secret_exists(nome):
            run(["podman", "secret", "rm", nome])
        run(["podman", "secret", "create", nome, str(f)])


def drop_sandbox_secret(home, nome):
    f = Path(home) / ".config/containers/secrets/sandbox" / f"{nome}.txt"
    if f.exists():
        f.unlink()
    if not SANDBOX and secret_exists(nome):
        run(["podman", "secret", "rm", nome])


def run_sandbox(a):
    """`qh --sandbox VERB [NAME]`: agents in a microVM (sandbox.py). create and rm plan first and act with --apply; start, stop, ls, attach
    and credential act at once. Returns the exit code."""
    home = Path(a.prefix) if a.prefix else Path.home()
    verbo = a.sandbox
    nomes = a.app or []
    if verbo not in sandbox.VERBS:
        say(f"  {red('!')}  --sandbox is one of: {', '.join(sandbox.VERBS)}", file=sys.stderr)
        return 2
    if verbo == "ls":
        rec = sandbox.load_record(home)
        if not rec:
            say("no sandbox yet: qh --sandbox create NAME --kit claude --apply")
            return 0
        say(f"  {'NAME':<20} {'KIT':<8} {'AGENT':<9} {'MODE':<8} {'STATE':<10} WORKSPACE")
        for n, r in sorted(rec.items()):
            estado = "-" if SANDBOX else ((run_read(["systemctl", "--user", "is-active", f"sandbox-{n}"]) or "inactive").strip())
            onde = r.get("workspace") or (f"(a copy of {r['clone']['source']})" if r.get("clone") else "(its own folder)")
            say(f"  {n:<20} {r.get('kit', ''):<8} {r.get('agent', ''):<9} {r.get('mode', ''):<8} {estado:<10} {onde}")
        return 0
    if verbo == "credential":
        kit = a.kit or "claude"
        try:
            d = sandbox.load_kit(kit)
        except ValueError as e:
            say(f"  {red('!')}  {e}", file=sys.stderr)
            return 1
        env = a.credential_env or d["credential"]["default"]
        if env not in d["credential"]["envs"]:
            say(f"  {red('!')}  the credential of {kit} is one of: {', '.join(d['credential']['envs'])}", file=sys.stderr)
            return 1
        if sys.stdin.isatty():
                    valor = getpass.getpass(f"{env} (kept as a Podman secret, never in a file of the sandbox): ")
        else:
            valor = sys.stdin.readline()
        valor = valor.strip()
        if len(valor) < 16 or any(c.isspace() for c in valor):
            say(f"  {red('!')}  that does not look like a key or a token (one word, at least 16 characters)", file=sys.stderr)
            return 1
        nome = store_sandbox_credential(home, kit, env, valor)
        say(f"credential: {green('saved')} as {nome}; a sandbox of {kit} takes it as {env}")
        return 0
    if not nomes or len(nomes) != 1:
        say(f"  {red('!')}  --sandbox {verbo} takes one sandbox name", file=sys.stderr)
        return 2
    nome = nomes[0]
    if verbo in ("start", "stop", "attach"):
        if nome not in sandbox.load_record(home):
            say(f"  {red('!')}  no sandbox called {nome} (qh --sandbox ls)", file=sys.stderr)
            return 1
        if verbo == "attach":
            if SANDBOX:
                say("       (sandbox, not executed: podman attach)")
                return 0
            say(f"attached to sandbox-{nome}: the container's terminal. Leave without stopping it with Ctrl-P then Ctrl-Q is OFF here: close the console and it stays up.")
            os.execvp("podman", ["podman", "attach", "--detach-keys=", f"sandbox-{nome}"])
        # the gateway comes up with the sandbox (Requires=) and has to go with it: it is the sandbox's own
        locais = [f"sandbox-{nome}-mcp-{x}" for x, m in sorted((sandbox.load_record(home).get(nome, {}).get("mcp") or {}).items()) if m.get("stdio")]
        run(["systemctl", "--user", verbo, *(["sandbox-" + nome, "sandbox-" + nome + "-gw", *locais] if verbo == "stop" else ["sandbox-" + nome])])
        if verbo == "stop":
            run_lenient(["systemctl", "--user", "reset-failed", f"sandbox-{nome}", f"sandbox-{nome}-gw", *locais])
        say(f"sandbox {nome}: {verbo} done" + ("  (the first start builds the image, minutes)" if verbo == "start" else ""))
        return 0
    if verbo == "allow":
        if not a.allow:
            say(f"  {red('!')}  --sandbox allow NAME --allow HOST (one or more)", file=sys.stderr)
            return 2
        for h in a.allow:
            passos, avisos, erros = sandbox.plan_allow(home, nome, h)
            for e in erros:
                say(f"  {red('!')}  {e}", file=sys.stderr)
            if erros:
                return 1
            for desc, fn in passos:
                fn()
                say(f"  -> {desc}")
            for w in avisos:
                say(f"  {yellow('!')}  {w}")
        return 0
    if verbo == "mcp":
        if not a.mcp and not a.mcp_rm and not a.mcp_stdio:
            r = sandbox.load_record(home).get(nome)
            if r is None:
                say(f"  {red('!')}  no sandbox called {nome} (qh --sandbox ls)", file=sys.stderr)
                return 1
            for n, m in sorted((r.get("mcp") or {}).items()):
                say(f"  {n:<16} {('local: ' + m['stdio']['image']) if m.get('stdio') else m['url']}  tools: {', '.join(m['tools']) if m.get('tools') else 'all'}{'  (with token)' if m.get('token') else ''}")
            if not r.get("mcp"):
                say(f"no MCP server: qh --sandbox mcp {nome} --mcp NAME=https://... --apply")
            return 0
        add = local = None
        if a.mcp_stdio:
            if a.mcp:
                ap.error(loc("--mcp and --mcp-stdio are two ways to add a server: one at a time"))
            alias, sep, imagem = a.mcp_stdio.partition("=")
            if not sep or not a.mcp_cmd:
                say(f"  {red('!')}  --mcp-stdio NAME=IMAGE --mcp-cmd 'server command'", file=sys.stderr)
                return 2
            tools = [t.strip() for t in a.mcp_tools.split(",") if t.strip()] if a.mcp_tools is not None else None
            token = ""
            if a.mcp_env:
                if sys.stdin.isatty():
                                    token = getpass.getpass(f"value of {a.mcp_env} for the server (empty: none): ").strip()
                else:
                    token = sys.stdin.readline().strip()
            local = (alias, imagem, shlex.split(a.mcp_cmd), a.mcp_env or None, tools, token)
        if a.mcp:
            alias, sep, url = a.mcp.partition("=")
            if not sep:
                say(f"  {red('!')}  --mcp NAME=URL", file=sys.stderr)
                return 2
            tools = [t.strip() for t in a.mcp_tools.split(",") if t.strip()] if a.mcp_tools is not None else None
            if sys.stdin.isatty():
                            token = getpass.getpass("token of the server (empty: none): ").strip()
            else:
                token = sys.stdin.readline().strip()
            add = (alias, url, tools, token)

        def ler_segredo(n):
            f = home / ".config/containers/secrets/sandbox" / f"{n}.txt"
            return f.read_text() if f.is_file() else None
        passos, avisos, erros = sandbox.plan_mcp(home, nome, add=add, remove=a.mcp_rm, stdio=local, store_secret=lambda n, v: store_sandbox_secret(home, n, v),
                                                 drop_secret=lambda n: drop_sandbox_secret(home, n), read_secret=ler_segredo)
        if erros:
            for e in erros:
                say(f"  {red('!')}  {e}", file=sys.stderr)
            return 1
        passos.append(("systemctl --user daemon-reload", lambda: run(["systemctl", "--user", "daemon-reload"])))
        say(f"sandbox mcp {nome}: {len(passos)} steps" + ("" if a.apply else "  (dry-run)"))
        for desc, fn in passos:
            say(f"  {'->' if a.apply else '  '} {desc}")
            if a.apply:
                try:
                    fn()
                except (subprocess.CalledProcessError, OSError) as e:
                    say(f"\n{red('FAILED at:')} {desc}\n{(getattr(e, 'stderr', None) or str(e)).strip()}", file=sys.stderr)
                    return 1
        for w in avisos:
            say(f"  {yellow('!')}  {w}")
        return 0
    if verbo == "pull":
        passos, info, erros = sandbox.plan_pull(home, nome)
        if erros:
            for e in erros:
                say(f"  {red('!')}  {e}", file=sys.stderr)
            return 1
        for l in info:
            say(f"  {l}")
        if not passos:
            return 0
        say(f"sandbox pull {nome}: {len(passos)} step(s)" + ("" if a.apply else "  (dry-run: add --apply to bring them)"))
        for desc, fn in passos:
            say(f"  {'->' if a.apply else '  '} {desc}")
            if a.apply:
                try:
                    fn()
                except (subprocess.CalledProcessError, OSError) as e:
                    say(f"\n{red('FAILED at:')} {desc}\n{(getattr(e, 'stderr', None) or str(e)).strip()}", file=sys.stderr)
                    return 1
        if a.apply:
            say(f"\nsandbox {nome}: {green('brought')}")
        return 0
    if verbo == "create":
        kit = a.kit or "claude"
        passos, avisos, erros = sandbox.plan_create(home, nome, kit, workspace=a.workspace, clone=a.clone, engine=a.engine, cpus=a.cpus, ram_mib=a.ram, cred_env=a.credential_env,
                                                    secret_exists=secret_exists if not SANDBOX else (lambda n: Path(home, ".config/containers/secrets/sandbox", n + ".txt").is_file()),
                                                    no_credential=a.no_credential, allow=a.allow or (), store_secret=lambda n, v: store_sandbox_secret(home, n, v))
    else:
        passos, avisos, erros = sandbox.plan_remove(home, nome, purge=a.purge, rmi=lambda tag: run_lenient(["podman", "rmi", tag]),
                                                    drop_secret=lambda n: drop_sandbox_secret(home, n))
        if not erros:
            unidades = [f"sandbox-{nome}", f"sandbox-{nome}-gw", f"sandbox-{nome}-net-network", f"sandbox-{nome}-mcpnet-network",
                        *(f"sandbox-{nome}-mcp-{x}" for x, m in sorted((sandbox.load_record(home).get(nome, {}).get("mcp") or {}).items()) if m.get("stdio"))]
            passos = [(f"systemctl --user stop {' '.join(unidades)}", lambda: run_lenient(["systemctl", "--user", "stop", *unidades])),
                      (f"systemctl --user reset-failed {' '.join(unidades)}", lambda: run_lenient(["systemctl", "--user", "reset-failed", *unidades]))] + passos
    if erros:
        for e in erros:
            say(f"  {red('!')}  {e}", file=sys.stderr)
        return 1
    passos = passos + [("systemctl --user daemon-reload", lambda: run(["systemctl", "--user", "daemon-reload"]))]
    if verbo == "rm":
        # the network service stays `active (exited)` and the network itself stays in Podman after its unit is gone: both go with the sandbox
        passos.append((f"podman network rm sandbox-{nome}-net", lambda: run_lenient(["podman", "network", "rm", "-f", f"sandbox-{nome}-net"])))
        passos.append((f"podman network rm sandbox-{nome}-mcpnet  (if there were local MCP servers)", lambda: run_lenient(["podman", "network", "rm", "-f", f"sandbox-{nome}-mcpnet"])))
    say(f"sandbox {verbo} {nome}: {len(passos)} steps" + ("" if a.apply else "  (dry-run)"))
    for desc, _ in passos:
        say(f"  {'->' if a.apply else '  '} {desc}")
    for w in avisos:
        say(f"  {yellow('!')}  {w}")
    if not a.apply:
        return 0
    if verbo == "rm" and a.purge:
        say(f"\nThis DELETES the agent's home and its work in {nome}, with no way back.")
        say(f"type `{nome}` to confirm: ", end="")
        if sys.stdin.readline().strip() != nome:
            say("\ncancelled.")
            return 1
    for desc, fn in passos:
        try:
            fn()
        except (subprocess.CalledProcessError, OSError) as e:
            say(f"\n{red('FAILED at:')} {desc}\n{(getattr(e, 'stderr', None) or str(e)).strip()}", file=sys.stderr)
            return 1
    if verbo == "create":
        say(f"\nsandbox {nome}: {green('created')}. Start it: qh --sandbox start {nome}; enter it: qh --sandbox attach {nome}")
    else:
        say(f"\nsandbox {nome}: {green('removed')}")
    return 0


def run_arr_link(apply, prefix=None, qbit_stdin=False):
    """`qh --arr-link`: links the installed arr apps through their APIs (arrlink.py); only adds what is missing."""
    home = Path(prefix) if prefix else Path.home()
    raiz = manager_var("MEDIA_DATA_DIR") or str(home / "data")

    def chave(app):
        pasta = home / ".config/containers/volumes" / app / "config"
        try:
            if app == "bazarr":
                return arrlink.bazarr_key((pasta / "config/config.yaml").read_text())
            return arrlink.api_key((pasta / "config.xml").read_text())
        except OSError:
            return None

    def mkdir(caminho):
        # as the host user: the media apps run as it (PUID=0 rootless, or keep-id), which is what lets an import be a hardlink
        (Path(raiz) / caminho.removeprefix("/data/")).mkdir(parents=True, exist_ok=True)

    def qbit():
        if qbit_stdin:                      # the panel passes the sign-in on stdin, never in the command line
            u, p = sys.stdin.readline().strip(), sys.stdin.readline().strip()
        else:
            u, p = os.environ.get("QH_QBIT_USER", ""), os.environ.get("QH_QBIT_PASS", "")
        return (u, p) if u and p else None

    portas = {"prowlarr": arrlink.PROWLARR[0], "qbittorrent": arrlink.QBIT[1], "bazarr": arrlink.BAZARR[1],
              **{a: v[0] for a, v in arrlink.APPS.items()}}
    ctx = {"installed": lambda: [a for a in portas if (APPS / a).is_dir() and Service(a, home).installed()],
           "key": chave, "mkdir": mkdir, "qbit": qbit,
           "recyclarr": lambda: (home / ".config/containers/volumes/recyclarr/config"
                                 if (APPS / "recyclarr").is_dir() and Service("recyclarr", home).installed() else None),
           "url": lambda a: f"http://127.0.0.1:{portas[a]}"}
    steps, avisos = arrlink.plan(ctx)
    say(f"arr link, {len(steps)} steps" + ("" if apply else "  (dry-run)"))
    for desc, _ in steps:
        say(f"  {'->' if apply else '  '} {desc}")
    for w in avisos:
        say(f"  {yellow('!')}  {w}")
    if not steps:
        say("  nothing to add")
        return 0 if not avisos else 1
    if not apply:
        return 0
    for desc, f in steps:
        try:
            f()
        except (arrlink.LinkError, subprocess.CalledProcessError, OSError) as e:
            say(f"\n{red('FAILED at:')} {desc}\n{(getattr(e, 'stderr', None) or str(e)).strip()}", file=sys.stderr)
            return 1
    say(f"\narr link: {green('done.')}")
    return 0


def main():
    # The examples in the docstring have to match how you actually invoked it:
    # installed as a `qh` symlink, telling you to type `python3 install.py`
    # sends you back to a directory you no longer need to be in.
    called = Path(sys.argv[0]).name
    how = "python3 install.py" if called.endswith(".py") else called
    # Before the parser: the generator carries flags of its own (--url,
    # --repository), which this one would reject as unknown.
    if "--zerobyte" in sys.argv[1:]:
        return zerobyte_jobs(called)
    qhui.argparse_ptbr()
    abertura = AJUDA_PT if qhui.PTBR else __doc__
    ap = argparse.ArgumentParser(description=abertura.replace("python3 install.py", how),
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("app", nargs="*", metavar="APP",
                    help=loc("one or more services, or a single unit of one "
                             "(`toolbx-arch`, `toolbx-ubuntu`)"))
    ap.add_argument("--apply", action="store_true", help=loc("execute (without it, only show)"))
    ap.add_argument("--prefix", help=loc("use another home (to test without touching the real one)"))
    ap.add_argument("--selftest", action="store_true", help=loc("test the script's parser"))
    ap.add_argument("--status", action="store_true",
                    help=loc("what is installed, running, and changed in the repository"))
    ap.add_argument("--migrate", metavar="OLD_APP",
                    help=loc("move an install made under an app the repository split (media-stack) to the apps that replaced it"))
    ap.add_argument("--catalog", action="store_true",
                    help=loc("the services as JSON, for a front end (the app store)"))
    ap.add_argument("--category", metavar="NAME",
                    help=loc("with --catalog: only the apps of this category (its name in English or Portuguese)"))
    ap.add_argument("--group", metavar="NAME",
                    help=loc("with --catalog: only the apps of the categories of this group (its name in English or Portuguese)"))
    ap.add_argument("--set-access", choices=ACCESS_MODES + ("default",), metavar="MODE",
                    help=loc("save the rule every install and update follows "
                             "(local, tailnet or both), and exit") + "; "
                    + loc("with services named, an exception for them (`default` drops it)"))
    ap.add_argument("--set-tz", metavar="ZONE",
                    help=loc("save the time zone every app runs in (America/Sao_Paulo, UTC...; `default` drops it), and exit"))
    ap.add_argument("--tz", action="store_true", help=loc("the time zone chosen for the apps, and which apps follow it"))
    ap.add_argument("--apply-tz", action="store_true",
                    help=loc("restart the running apps now so they take the global time zone (with --apply)"))
    ap.add_argument("--access", choices=ACCESS_MODES, default=None,
                    help=loc("local: no tsdproxy, link to the LAN | tailnet: link via the "
                             "tailnet name (default) | both: on the tailnet, with a LAN link"))
    ap.add_argument("--href-local", action="store_true",
                    help=loc("point the dashboard link at the LAN instead of the tailnet "
                             "name (implied by --access local)"))
    ap.add_argument("--local", action="store_true",
                    help=loc("shorthand for --access local"))
    action = ap.add_mutually_exclusive_group()
    action.add_argument("--update", action="store_true",
                        help=loc("re-copies the units and restarts; touches no data, env or secret"))
    ap.add_argument("--latest", action="store_true",
                    help=loc("with --update: also move each image to its latest release (a major jump needs --major)"))
    ap.add_argument("--major", action="store_true",
                    help=loc("with --update --latest: allow the jump to a new major version"))
    action.add_argument("--reinstall", action="store_true",
                        help=loc("installs again, OVERWRITING env, config and secrets"))
    action.add_argument("--remove", action="store_true",
                        help=loc("stops and removes the units, keeping the data"))
    action.add_argument("--backup", action="store_true",
                        help=loc("cold backup of the data (stop, pack, bring back)"))
    action.add_argument("--restore", metavar="FILE",
                        help=loc("restores a .tar.gz from --backup OVER the current data"))
    action.add_argument("--secret", metavar="NAME",
                        help=loc("replaces a secret typed by hand (read from stdin), checks it and restarts what uses it"))
    action.add_argument("--verify", action="store_true",
                        help=loc("checks that the service exists and answers, and exits != 0 "
                                 "if not (runs on its own after every --apply)"))
    ap.add_argument("--rollback-wait", type=int, default=None, metavar="SECONDS",
                    help=loc("with --update: seconds the new version has to be healthy before it is rolled back (default 120, 0 = never roll back)"))
    ap.add_argument("--backup-first", nargs="?", const=BACKUP_FIRST_DIR, metavar="DIR",
                    help=loc("with --update: cold backup of the data first (to DIR, default ~/.local/share/qh-backups; skipped above 1 GB). "
                             "It is on by default on a real host (not with --prefix); this picks the folder"))
    ap.add_argument("--no-backup-first", action="store_true", help=loc("with --update: do not take the backup first (it is the default on a real host)"))
    ap.add_argument("--network", nargs="?", const=True, metavar="MODE",
                    help=loc("the tailnet: local, tailscale or headscale (alone: where things stand). Use with --tailnet NAME and --login-server URL"))
    ap.add_argument("--arr-link", action="store_true",
                    help=loc("link the installed arr apps through their APIs (Prowlarr applications, root folders, qBittorrent as the download client "
                             "when QH_QBIT_USER and QH_QBIT_PASS are set); only touches what is missing or at its default; use with --apply"))
    ap.add_argument("--qbit-stdin", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--set-var", metavar="NAME=PATH",
                    help=loc("one value of a path variable (MEDIA_DATA_DIR...) for every installed app that uses it, written once and restarting them; "
                             "use with --apply, and --copy-data to copy the old folder into the new one"))
    ap.add_argument("--copy-data", action="store_true", help=loc("with --set-var: copy the old folder's content into the new one"))
    ap.add_argument("--sandbox", metavar="VERB", help=loc("agents in a microVM: create, start, stop, rm, ls, attach, credential, allow or pull (with the sandbox NAME; create, rm and pull need --apply)"))
    ap.add_argument("--kit", metavar="KIT", help=loc("with --sandbox: the kit (sandboxes/<kit>/), default claude"))
    ap.add_argument("--workspace", metavar="PATH", help=loc("with --sandbox create: hand this folder of yours over as the workspace (default: a folder of the sandbox's own)"))
    ap.add_argument("--cpus", type=int, metavar="N", help=loc("with --sandbox create: CPUs of the microVM (default: the kit's)"))
    ap.add_argument("--ram", type=int, metavar="MIB", help=loc("with --sandbox create: memory of the microVM in MiB (default: the kit's)"))
    ap.add_argument("--allow", action="append", metavar="HOST", help=loc("with --sandbox create or allow: one more host the sandbox's gateway lets a tunnel reach (repeat for more)"))
    ap.add_argument("--clone", metavar="PATH", help=loc("with --sandbox create: the agent works on a COPY of this folder (a git repository is cloned); bring its work back with --sandbox pull"))
    ap.add_argument("--engine", action="store_true", help=loc("with --sandbox create: a private engine (`docker` is Podman) inside the microVM, with a disk of its own"))
    ap.add_argument("--mcp", metavar="NAME=URL", help=loc("with --sandbox mcp: add a remote MCP server (https); its token, if any, is read from stdin"))
    ap.add_argument("--mcp-stdio", metavar="NAME=IMAGE", help=loc("with --sandbox mcp: add a local MCP server (stdio) that runs in a container of its own from IMAGE (pinned); needs --mcp-cmd"))
    ap.add_argument("--mcp-cmd", metavar="COMMAND", help=loc("with --mcp-stdio: the server's command inside the image, e.g. 'mcp-server-fetch'"))
    ap.add_argument("--mcp-env", metavar="VAR", help=loc("with --mcp-stdio: the variable that carries the server's token, which is read from stdin"))
    ap.add_argument("--mcp-tools", metavar="A,B", help=loc("with --mcp: only these tools of the server may be called"))
    ap.add_argument("--mcp-rm", metavar="NAME", help=loc("with --sandbox mcp: take a server out"))
    ap.add_argument("--no-credential", action="store_true", help=loc("with --sandbox create: no key in the unit; sign in inside the sandbox (/login, a subscription works)"))
    ap.add_argument("--credential-env", metavar="VAR", help=loc("with --sandbox create or credential: the variable the agent reads its credential from (default: the kit's)"))
    ap.add_argument("--tailnet-key", action="store_true",
                    help=loc("keep the Tailscale API access token (read from the terminal or stdin) that lets --remove and --tailnet-prune take nodes off the tailnet"))
    ap.add_argument("--tailnet-prune", action="store_true",
                    help=loc("the tailnet nodes of apps that are not installed any more (tsdproxy tag, offline for N days); use with --apply to delete them"))
    ap.add_argument("--tailnet-health", action="store_true",
                    help=loc("this machine on the tailnet (state, key, DNS, netcheck) and each app's certificate; --json for a front end"))
    ap.add_argument("--json", action="store_true", help=loc("with --tailnet-health: print JSON"))
    ap.add_argument("--tailnet-days", type=int, metavar="N", help=loc("with --tailnet-prune: days offline before a node counts as unused (default 14)"))
    ap.add_argument("--tailnet", metavar="NAME", help=loc("with --network: the tailnet's name (the apps' names on it)"))
    ap.add_argument("--login-server", metavar="URL", help=loc("with --network headscale: the address of the Headscale server"))
    ap.add_argument("--instance", metavar="NAME",
                    help=loc("install the app once more, as <app>-NAME: its own units, volumes, secrets and port"))
    ap.add_argument("--import", dest="import_file", metavar="FILE",
                    help=loc("install a Docker Compose file (or - for stdin) as an app of its own; needs --name"))
    ap.add_argument("--name", metavar="NAME", help=loc("with --import or --import-image: the name of the new app"))
    ap.add_argument("--harden", action="store_true",
                    help=loc("an app made by --import: try DropCapability=ALL and ReadOnly on each unit, keep what stays healthy, record what is refused; use with --apply"))
    ap.add_argument("--import-image", dest="import_image", metavar="IMAGE",
                    help=loc("install one image as an app of its own (a one-service compose is made for it); needs --name"))
    ap.add_argument("--port", action="append", default=[], metavar="HOST:CONTAINER", help=loc("with --import-image: a published port"))
    ap.add_argument("--volume", action="append", default=[], metavar="NAME:/PATH", help=loc("with --import-image: a volume (a folder of its own)"))
    ap.add_argument("--env", action="append", default=[], metavar="KEY=VALUE", help=loc("with --import-image: an environment variable"))
    ap.add_argument("--restart", default="unless-stopped", metavar="POLICY", help=loc("with --import-image: no, always, on-failure or unless-stopped"))
    ap.add_argument("--mem-limit", dest="mem_limit", default="", metavar="SIZE", help=loc("with --import-image: memory limit, e.g. 512m"))
    ap.add_argument("--cpu-limit", dest="cpu_limit", default="", metavar="N", help=loc("with --import-image: CPU limit, e.g. 1.5"))
    ap.add_argument("--option", action="append", default=[], metavar="KEY=VALUE",
                    help=loc("an install option of the app (app.json options), e.g. database=postgres; asked for in a terminal when left out"))
    ap.add_argument("--choice", action="append", default=[], metavar="[UNIT:]KEY=VALUE",
                    help=loc("an answer to a question of the install (app.json choices), e.g. VERSION=11; asked for in a terminal when left out"))
    ap.add_argument("--ask-secrets", action="store_true",
                    help=loc("type each secret instead of generating it "
                             "(Enter takes the generated one)"))
    ap.add_argument("--purge", action="store_true",
                    help=loc("with --remove: also delete volumes, secrets and env"))
    ap.add_argument("--out", default=".",
                    help=loc("with --backup: where to write the .tar.gz (default: here)"))
    ap.add_argument("--all", action="store_true",
                    help=loc("act on ALL the services in apps/"))
    ap.add_argument("--zerobyte", action="store_true",
                    help=loc("create the Zerobyte backup jobs (`--zerobyte --help` for its own flags)"))
    ap.add_argument("--trial", metavar="WHEN",
                    help=loc("install to try it: remove it by itself after `6h`, `2d`... or at the next `reboot`"))
    ap.add_argument("--trial-purge", action="store_true",
                    help=loc("with --trial: delete the data too, at the end (refused if there is data already)"))
    ap.add_argument("--trial-keep", action="store_true",
                    help=loc("cancel the trial of the services named: they stay"))
    ap.add_argument("--trial-expire", action="store_true",
                    help=loc("end the trial now — what its timer runs (refused before its time)"))
    ap.add_argument("--trials", action="store_true", help=loc("the trials armed, and when each ends"))
    # Set by --trial-expire: the consent for what it deletes was given when the trial was armed.
    ap.set_defaults(confirmed=False)
    a = ap.parse_args()
    # An update takes the cold backup of the data first by default on a real host (the rollback puts the version back, not the data).
    # Not under --prefix: a sandbox must not write into the real home, and the tests ask for it with the flag.
    a.backup_first = backup_first_default(a)
    globals()["DRAFTS_HOME"] = Path(a.prefix) if a.prefix else None          # where the store's drafts are looked for (see app_dir)

    if a.selftest:
        selftest()
        return 0

    global SANDBOX
    SANDBOX = bool(a.prefix)
    if a.sandbox:
        return run_sandbox(a)
    casa_inst = Path(a.prefix) if a.prefix else Path.home()
    global NETWORK_MODE
    _rede = network.load(casa_inst)
    NETWORK_MODE = _rede["mode"] if _rede["chosen"] else "tailscale"
    if a.tailnet_key:
        return run_tailnet_key(a.prefix)
    if a.tailnet_prune:
        if a.tailnet_days is not None and not 1 <= a.tailnet_days <= 365:
            ap.error("--tailnet-days is between 1 and 365")
        return run_tailnet_prune(a.apply, a.prefix, a.tailnet_days)
    if a.set_var:
        return run_set_var(a.set_var, a.apply, a.prefix, a.copy_data)
    if a.arr_link:
        return run_arr_link(a.apply, a.prefix, a.qbit_stdin)
    if a.network is not None:
        if a.network is not True and a.network not in network.MODES:
            ap.error(f"--network is one of: {', '.join(network.MODES)}")
        return run_network(a.network, {"server_url": a.login_server, "tailnet": a.tailnet}, a.apply, a.prefix)
    # A sandbox run has its own record: it must not delete the folders of the real one.
    sync_instances(casa_inst, prune=not a.prefix)
    # An app whose `variants` make each value of a question a system of its own (Windows XP, Ubuntu…) installs as that system:
    # the instance is named for it, with its own container, folders, title and logo.
    variante = None
    if (not a.instance and len(a.app) == 1 and not a.all and not (a.update or a.backup or a.restore or a.remove or a.status or a.migrate or a.catalog
                                                                    or a.reinstall or a.network is not None or a.set_access or a.set_tz or a.tz or a.apply_tz)):
        _pasta, _so = find_app(a.app[0])
        if _pasta and not _so and (APPS / _pasta).is_dir() and not instances.is_instance(APPS / _pasta):
            variante = manifest.variant_of(manifest.load(APPS / _pasta), {k: v for (_u, k), v in parse_choices(a.choice).items()})
            if variante:
                _velho = migrate.variant_legacy(Path(a.prefix) if a.prefix else Path.home(), _pasta, manifest, APPS)
                if _velho and "error" not in _velho:
                    # a plain `windows` installed before the variants holds the same ports and the same kind of data: it is moved, not duplicated
                    say(red(f"{_pasta} " + loc("is installed from before its variants: run") + f" `qh --migrate {_pasta} --apply` " + loc("first, so it becomes") + f" {_pasta}-{_velho['inst']}"))
                    return 1
                a.instance = variante["name"]
    if a.import_file or a.import_image:
        if a.app or a.all or (a.import_file and a.import_image):
            ap.error(loc("--import takes no app: the file is the app"))
        texto_img = None
        if a.import_image:
            import composeimport as CI
            try:
                texto_img = CI.compose_from_image(a.import_image, a.port, a.volume, a.env, a.restart, a.mem_limit, a.cpu_limit)
            except CI.Unsupported as e:
                raise SystemExit(f"{a.import_image}: {e}")
        a.app = [run_import(a.import_file or a.import_image, a.name, casa_inst, a.apply, texto_img)]
        if not a.apply:
            return 0
    if a.instance:
        if len(a.app) != 1 or a.all:
            ap.error(loc("--instance takes exactly one app"))
        if a.update or a.backup or a.restore or a.remove:
            ap.error(loc("--instance creates an instance; to act on one, name it: <app>-NAME"))
        a.app = [create_instance(find_app(a.app[0])[0], a.instance, casa_inst, a.apply, draft=bool(variante) and not a.apply)]

    if a.harden:
        if len(a.app) != 1:
            ap.error(loc("--harden takes exactly one app"))
        return run_harden(a.app[0], casa_inst, a.apply)

    if a.status:
        return show_status(a.app or None, a.prefix)

    if a.migrate:
        return run_migration(a.migrate, a.apply, a.prefix)

    if a.catalog:
        escolhas = {k: v for k, _, v in (x.partition("=") for x in (a.option or []))} or None       # --catalog APP --option K=V: the units of that choice
        return show_catalog(a.app or None, a.prefix, escolhas, a.category, a.group)

    if a.trials:
        return show_trials(a.prefix)

    if a.tailnet_health:
        return show_tailnet_health(a.prefix, a.json)


    if a.set_access:
        casa = Path(a.prefix) if a.prefix else None
        if a.app:
            # Named services: an exception for each, the rule left alone.
            # `default` drops the exception, and the service follows the rule.
            pastas = [find_app(x)[0] for x in a.app]
            if None in pastas:
                ap.error(loc("not found in apps/: ")
                         + ", ".join(x for x, p in zip(a.app, pastas) if p is None))
            for pasta in dict.fromkeys(pastas):
                f = save_app_access(pasta, None if a.set_access == "default" else a.set_access, casa)
                say(f"{pasta}: " + (loc("follows the rule again") if a.set_access == "default"
                                    else loc("exception saved:") + f" {a.set_access}") + f"  ({f})")
            say(loc("  apply it with:") + f"  qh {' '.join(dict.fromkeys(pastas))} --update --apply")
            return 0
        if a.set_access == "default":
            ap.error(loc("`default` drops a service's exception: name the service"))
        f = save_access(a.set_access, casa)
        say(loc("rule saved:") + f" {a.set_access}  ({f})")
        say(loc("every install and update follows it, unless --access says otherwise"))
        return 0

    if a.set_tz is not None:
        casa = Path(a.prefix) if a.prefix else None
        if a.set_tz == "default":
            f = save_tz(None, casa)
            say(f"{loc('time zone dropped: each app keeps what its .env says')}  ({f})")
            return 0
        if not valid_tz(a.set_tz):
            ap.error(f"{a.set_tz!r}: {loc('not a time zone this host knows (America/Sao_Paulo, Europe/Lisbon, UTC...)')}")
        anterior = saved_tz(casa)
        f = save_tz(a.set_tz, casa)
        say(f"{loc('time zone saved:')} {a.set_tz}  ({f})")
        for app, env, antes in sync_tz_envs(a.set_tz, anterior, casa):
            say(f"  {app}: TZ {antes} -> {a.set_tz}  ({Path(env).name})")
        say(loc("every container takes it at its next start; restart the running apps now with: qh --apply-tz --apply"))
        return 0

    if a.tz:
        casa = Path(a.prefix) if a.prefix else None
        zona = saved_tz(casa)
        say(f"{loc('time zone chosen:')} {zona or loc('(none: each app keeps what its .env says)')}")
        say(f"{loc('time zone of this host:')} {host_tz()}")
        proprios = [(app, atual) for app, _, atual, _ in tz_targets(casa) if not zona or atual != zona]
        say(loc("apps whose .env holds another zone (a zone of their own, kept as it is):") if proprios
            else loc("every app with a TZ follows the global zone"))
        for app, atual in proprios:
            say(f"  {app}: {atual}")
        return 0

    if a.apply_tz:
        return run_apply_tz(a.app or None, a.apply, a.prefix)

    if a.all:
        a.app = sorted(x.name for x in APPS.iterdir() if x.is_dir())
        # --all --verify asks about the HOST, so the host decides the list: a
        # service nobody installed is absent, not broken, and seventy red blocks
        # saying "not installed" bury the one service that is actually failing.
        # Naming a service is the opposite request, and still answers.
        if a.verify:
            a.app = [x for x in a.app if Service(x, a.prefix).installed()]
        elif not (a.remove or a.backup or a.restore):
            # Whoever owns a network goes before whoever needs it. Not on a
            # remove: there the right order is the reverse, and taking the
            # network down first would be the same mistake upside down.
            a.app = install_order(a.app)
            # `--all` installs everything there is, and a deprecated service is the
            # one thing it must not bring in by surprise. Updating what is installed
            # is another matter, and stays.
            if not a.update:
                for x in list(a.app):
                    sv = Service(x, a.prefix)
                    motivo = deprecation(sv.ini)
                    if motivo and not sv.installed():
                        say(f"{x}: " + loc("skipped, marked deprecated:") + " " + motivo["pt" if qhui.PTBR else "en"])
                        a.app.remove(x)

    if not a.app:
        for p in sorted(x.name for x in APPS.iterdir() if x.is_dir()):
            say(" ", p)
        regra = saved_access()
        say(loc("\n  rule:") + f" --access {regra or 'tailnet'}"
            + ("" if regra else loc("  (default, never set)")))
        say(loc("  change it with:  qh --set-access <local|tailnet|both>"))
        fora = access_drift(regra or "tailnet")
        if fora:
            say(loc("  installed but not following it:") + f" {len(fora)}"
                + f" ({', '.join(fora[:4])}{', …' if len(fora) > 4 else ''})")
            say(loc("  bring them in line:  qh --all --update --apply"))
        # Only when there is something to join: telling someone already on a
        # tailnet how to join one is the kind of line that trains people to
        # stop reading the output.
        if any(not feito for feito, _, _ in tailscale_steps()):
            say(loc("  to join a tailnet:  qh tailscale"))
        return 0

    if a.purge and not a.remove and not a.sandbox:
        ap.error(loc("--purge only makes sense with --remove"))
    # --verify asks systemd, podman and the tailnet whether the service answers.
    # A sandbox has none of the three, so every check fails by construction —
    # and it was reaching the real host instead, curling the real tailnet.
    if a.verify and a.prefix:
        ap.error(loc("--verify asks the host, which is what --prefix is not"))
    # Check the names BEFORE starting: with several services, finding out
    # halfway through that the third does not exist leaves the job half done.
    unknown = [x for x in a.app
               if x not in NOT_QUADLET and find_app(x) == (None, None)]
    if unknown:
        ap.error(loc("not found in apps/: ") + ", ".join(unknown)
                 + loc("  (run it with no arguments to see the list)"))

    if a.trial_purge and not a.trial:
        ap.error(loc("--trial-purge only makes sense with --trial"))
    if a.trial:
        try:
            trials.parse_duration(a.trial)
        except ValueError as e:
            ap.error(f"--trial: {e}")
        if (a.update or a.remove or a.backup or a.restore or a.reinstall or a.verify or a.all
                or a.trial_keep or a.trial_expire):
            ap.error(loc("--trial is for a NEW install of the services named, and nothing else with it"))
        if any(find_app(x)[1] for x in a.app):
            ap.error(loc("--trial takes a whole service, not one unit of a stack"))
    if (a.trial_keep or a.trial_expire) and not a.app:
        ap.error(loc("--trial-keep and --trial-expire name the services"))
    if a.trial_keep and a.trial_expire:
        ap.error(loc("--trial-keep and --trial-expire are opposites"))
    casa = Path(a.prefix) if a.prefix else Path.home()

    if a.trial_keep:
        rc = 0
        for x in a.app:
            nome = find_app(x)[0]
            if trials.read(casa, nome) is None:
                say(f"{x}: " + loc("no trial armed."))
                rc = 1
            elif not a.apply:
                say(f"{x}: " + loc("would keep it: the timer and the record go, the service stays")
                    + "  " + loc("(dry-run)"))
            else:
                disarm_trial(casa, nome)
                say(f"{x}: " + loc("kept: the trial is cancelled."))
        if not a.apply:
            say("\n" + loc("nothing was done. repeat with --apply"))
        return rc

    pendentes, nao_vencidos = {}, []
    if a.trial_expire:
        # What the timer runs. It does what the RECORD says — remove, and delete the data only if
        # that was asked when the trial was armed — and it asks nobody, so nothing here may go
        # beyond that record. Too early is refused: a timer is a little early at most.
        a.remove, a.apply, a.confirmed = True, True, True
        for x in a.app:
            nome = find_app(x)[0]
            rec = trials.read(casa, nome)
            if rec is None:
                say(f"{x}: " + loc("no trial armed.") + " " + loc("Nothing to do."))
                continue
            vencido, porque = trials.due(rec, time.time(), trials.boot_id())
            if not vencido:
                say(f"{x}: " + loc("not due yet:") + f" {porque}")
                nao_vencidos.append(x)
            elif not Service(nome, a.prefix).installed():
                say(f"{x}: " + loc("already removed; clearing the trial."))
                disarm_trial(casa, nome)
            else:
                pendentes[x] = rec
        a.app = list(pendentes)
        if not a.app:
            return 1 if nao_vencidos else 0

    # Backup and restore always take the folder: the archive is the service's,
    # and restoring one piece of a stack over data the others share is how you
    # corrupt it. Remove is allowed on a single unit when that unit's volumes
    # are its own — the old media-stack's twelve each have a directory nobody else
    # touches, and refusing there was protecting nothing.
    picked = [x for x in a.app if find_app(x)[1]]
    if picked and (a.remove or a.backup or a.restore):
        compartilham = [x for x in picked
                        if Service(find_app(x)[0], a.prefix, find_app(x)[1]).shared_volumes()]
        if compartilham:
            ap.error(loc(f"{', '.join(compartilham)}: this unit shares directories with "
                         f"the rest of the service — acting on it alone would take their "
                         f"data too. Use the folder name."))

    if a.restore and len(a.app) > 1:
        ap.error(loc("--restore acts on a single service: the .tar.gz belongs to one"))
    if a.all and a.restore:
        ap.error(loc("--all does not work with --restore"))

    # One flag, one meaning: --access decides the tailnet node, --href-local
    # decides the dashboard link. Before, --local did both things depending on
    # whether it came alone, which is the kind of behaviour nobody gets right
    # the first time.
    # `a.access is not None` IS the record of "the user stated it" — scanning
    # argv re-derives it and gets it wrong, because argparse accepts any
    # unambiguous prefix: `--local --acce both` passed the guard and silently
    # installed local. It also fired on an --out path containing the text.
    if a.local and a.access is not None:
        ap.error("--local is shorthand for --access local; to change only the "
                 "link use --href-local")
    # None means "not stated": an update then keeps the mode the host already
    # has, and a fresh install falls back to the default.
    access = "local" if a.local else a.access
    href_local = a.href_local or access == "local"
    failures, feitos, verbos, sincronizados = [], {}, {}, 0
    for i, app in enumerate(a.app):
        if len(a.app) > 1:
            say(("\n" if i else "") + "─" * 62)
        if a.trial_expire:
            a.purge = pendentes[app]["purge"]
        rc = run_one(a, ap, app, access, href_local, feitos, verbos)
        if a.trial_expire and rc == 0:
            disarm_trial(casa, find_app(app)[0])     # idempotent: plan_remove already did it
        if rc == EM_SINCRONIA:
            sincronizados += 1
        elif rc:
            failures.append(app)

    if len(a.app) > 1:
        say("\n" + "─" * 62)
        say(f"{len(a.app) - len(failures)}/{len(a.app)} ok"
              + (f" — failed: {', '.join(failures)}" if failures else ""))
    # Not for the entries that only print instructions: nothing was going to be
    # done for them with --apply either, so the line would be a wrong nudge.
    if a.apply:
        show_summary(feitos, verbos)
    # Not when everything failed either: a refusal is never fixed by repeating
    # the same command with --apply, and the nudge trains people to try it.
    elif not a.verify and sincronizados < len(a.app) \
            and len(failures) < len(a.app) \
            and any(x not in NOT_QUADLET for x in a.app):
        # Not when everything was already in sync: --apply would do nothing, and
        # telling someone to run it again is a nudge into a no-op.
        say("\nnothing was done. repeat with --apply")
    return 1 if failures or nao_vencidos else 0


if __name__ == "__main__":
    sys.exit(main())
