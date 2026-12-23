#!/usr/bin/env python3
"""Language and colour for the terminal, shared by the three tools.

It lives in one file because the three have to agree: `qh` speaking Portuguese
while `qh-check` answers in English is worse than either alone.

Translation runs over the composed line, not over each f-string. The keys are
whole phrases, long enough that they cannot collide with a path or a service
name, and adding a message costs one dictionary entry either way.

Usage:
    python3 qhui.py --selftest  # test the translation and the colour

No dependencies: stdlib only.
"""

import os
import re
import sys
from pathlib import Path

def ptbr_from(env):
    """Whether to speak Portuguese, from the environment.

    QH_LANG wins, so a single run can be forced either way without touching the
    locale; otherwise LC_ALL, then LANG. A variable set to the empty string is
    not an answer — it falls through to the next, the way the shell means it.
    """
    lang = env.get("QH_LANG") or env.get("LC_ALL") or env.get("LANG") or ""
    return lang.lower().startswith("pt")


PTBR = ptbr_from(os.environ)


# A tag that is not a version: the same name can point at different bytes
# tomorrow. Shared, because install.py decides whether to re-pull from this and
# updates.py decides whether a digest comparison is the only thing left — and
# install.py's private copy was two entries shorter, so a `:release` image was
# never re-pulled and `--update` kept running yesterday's build.
FLOATING = frozenset({"latest", "main", "master", "stable", "edge", "develop",
                      "nightly", "release"})


def ref_parts(image):
    """(tag, digest) of an image reference; either side can be empty.

    An image can pin both, and then only the digest carries the version: the
    valkey in immich's compose stayed at `9` from 3.1.0 to 3.2.0 while the
    digest under it moved to a rebuild. Splitting on the last colon without
    checking returns the 64-hex digest as if it were a tag.
    """
    caminho, _, digest = image.partition("@")
    ultimo = caminho.rpartition("/")[2]
    return (ultimo.rpartition(":")[2] if ":" in ultimo else ""), digest


def directives(text):
    """[(key, value)] for the directive lines, skipping comments and sections.

    Quadlet has no line continuation, so a simple scan is enough. Here and not
    in each tool because all three read the same files and have to agree about
    what they say: the day this learns a repeated-key semantic or section
    scoping, a copy left behind would make check.py certify a unit install.py
    then installs differently.
    """
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(("#", ";", "[")):
            continue
        key, sep, value = line.partition("=")
        if sep:
            out.append((key.strip(), value.strip()))
    return out


_PARSEADO = {}


def directives_of(path):
    """directives() for a file, parsed once per (path, mtime, size).

    `qh --all --update` called the parser 3743 times for 110 files — the same
    unit re-read by volumes(), images(), secrets(), chowns() and the rest, each
    from scratch. Keyed on mtime and size so a unit this process just wrote is
    parsed again rather than answered from before.
    """
    p = Path(path)
    try:
        st = p.stat()
        chave = (str(p), st.st_mtime_ns, st.st_size)
    except OSError:
        return []
    if chave not in _PARSEADO:
        _PARSEADO[chave] = directives(p.read_text())
    return _PARSEADO[chave]


def published_port(value):
    """(host port, protocol) for a `PublishPort=`, or None when Podman picks it.

    Forms: `port`, `host:cont`, `ip:host:cont`, each with an optional `/proto`.
    A bare `port` is the container side with a random host side — nothing to
    check. The host side stays a string: `${AGH_DNS_BIND}:53` is a real shape
    in this repository, and the two copies of this disagreed about it — one
    returned None, the other the variable name, so the same unit was a port
    collision to check.py and no port at all to install.py's preflight.
    """
    value, _, proto = value.partition("/")
    parts = value.split(":")
    if len(parts) < 2:
        return None
    return parts[-2], proto or "tcp"

# The categories of the awesome-selfhosted list (https://awesomeselfhosted.dev), in the site's order: eight groups, each with its
# categories, every name in English and in Portuguese. This is the one table; the group of an app comes from its category, never
# written twice (docs/manifest.md, "Categories"). A category with no app here is hidden by the store, not removed from here.
TAXONOMIA = (
    ("Media", "Mídia", (
        ("Media Streaming", "Streaming de mídia"),
        ("Games", "Jogos"),
        ("Media Management", "Gerenciamento de mídia"),
        ("Photo Galleries", "Galerias de fotos"),
    )),
    ("Files & documents", "Arquivos e documentos", (
        ("File Transfer", "Transferência de arquivos"),
        ("Document Management", "Gestão de documentos"),
        ("Archiving & Digital Preservation", "Arquivamento e preservação digital"),
        ("Office Suites", "Suítes de escritório"),
    )),
    ("Notes & knowledge", "Notas e conhecimento", (
        ("Feed Readers", "Leitores de feeds"),
        ("Note-taking & Editors", "Notas e editores"),
        ("Wikis", "Wikis"),
        ("Bookmarks & Link Sharing", "Favoritos e links"),
        ("Learning and Courses", "Aprendizado e cursos"),
        ("Knowledge Management Tools", "Gestão do conhecimento"),
    )),
    ("Communication", "Comunicação", (
        ("Communication", "Comunicação"),
        ("Calendar & Contacts", "Agenda e contatos"),
    )),
    ("Work & business", "Trabalho e negócios", (
        ("Automation", "Automação"),
        ("Tasks & To-do Lists", "Tarefas e listas"),
        ("Ticketing", "Chamados"),
        ("Polls & Events", "Enquetes e eventos"),
        ("Groupware", "Groupware"),
        ("Time Tracking", "Controle de tempo"),
        ("Booking & Scheduling", "Reservas e agendamento"),
        ("Resource Planning", "Planejamento de recursos"),
        ("CRM", "CRM"),
        ("Community-Supported Agriculture", "Agricultura apoiada pela comunidade"),
        ("Conference Management", "Gestão de conferências"),
        ("HR Management", "Recursos humanos"),
    )),
    ("Home & life", "Casa e vida", (
        ("Miscellaneous", "Diversos"),
        ("Money & Budgeting", "Dinheiro e orçamento"),
        ("Home Automation & IoT", "Automação residencial e IoT"),
        ("Maps & GPS", "Mapas e GPS"),
        ("Inventory Management", "Inventário"),
        ("Recipe Management", "Receitas"),
        ("Health and Fitness", "Saúde e exercício"),
        ("Manufacturing", "Manufatura"),
        ("Password Managers", "Gerenciadores de senhas"),
        ("Video Surveillance", "Videovigilância"),
        ("Genealogy", "Genealogia"),
        ("Travel Organization", "Organização de viagens"),
    )),
    ("Web & publishing", "Web e publicação", (
        ("Content Management Systems", "Sistemas de gerenciamento de conteúdo"),
        ("Analytics", "Análise de acessos"),
        ("E-commerce", "Comércio eletrônico"),
        ("Search Engines", "Mecanismos de busca"),
        ("Blogging Platforms", "Plataformas de blog"),
        ("URL Shorteners", "Encurtadores de URL"),
    )),
    ("Dev & infrastructure", "Dev e infraestrutura", (
        ("Software Development", "Desenvolvimento de software"),
        ("Self-Hosting Platforms", "Plataformas de autohospedagem"),
        ("Pastebins", "Pastebins"),
        ("Database Management", "Gerenciamento de bancos de dados"),
        ("Personal Dashboards", "Painéis pessoais"),
        ("Web Servers", "Servidores web"),
        ("Generative AI", "IA generativa"),
        ("Remote Access", "Acesso remoto"),
        ("Network Utilities", "Utilitários de rede"),
        ("Proxy", "Proxy"),
        ("DNS", "DNS"),
    )),
)
# Derived, never edited: category (English) -> its Portuguese name, and -> the (English, Portuguese) of its group.
CATEGORIAS = {en: pt for _, _, cats in TAXONOMIA for en, pt in cats}
GRUPO_DA_CATEGORIA = {en: (g_en, g_pt) for g_en, g_pt, cats in TAXONOMIA for en, _ in cats}

# The third level, as on the site: a category that splits in kinds. An app is in a kind (or, for Games, directly in the category); the category's count is the sum.
SUBCATEGORIAS = {
    "Communication": (
        ("Chat & Team Messaging", "Chat e mensagens de equipe"),
        ("Email Servers", "Servidores de e-mail"),
        ("Mail Delivery Agents", "Agentes de entrega de e-mail"),
        ("Mail Transfer Agents", "Agentes de transferência de e-mail"),
        ("Mailing Lists & Newsletters", "Listas de e-mail e newsletters"),
        ("Webmail", "Webmail"),
        ("IRC", "IRC"),
        ("SIP & VoIP", "SIP e VoIP"),
        ("Social Networks & Forums", "Redes sociais e fóruns"),
        ("Video Conferencing", "Videoconferência"),
        ("XMPP Servers", "Servidores XMPP"),
        ("XMPP Web Clients", "Clientes web XMPP"),
    ),
    "Document Management": (
        ("E-books", "E-books"),
        ("Digital Libraries", "Bibliotecas digitais"),
        ("Library Systems", "Sistemas de biblioteca"),
    ),
    "File Transfer": (
        ("File Sync & Sharing", "Sincronização e compartilhamento"),
        ("Object Storage & File Servers", "Armazenamento de objetos e servidores de arquivos"),
        ("Peer-to-Peer File Sharing", "Compartilhamento P2P"),
        ("File Upload & Drop", "Envio e entrega de arquivos"),
        ("Web File Managers", "Gerenciadores de arquivos web"),
    ),
    "Games": (
        ("Game Server Panels", "Painéis de servidores de jogos"),
    ),
    "Media Streaming": (
        ("Music & Audio Streaming", "Streaming de música e áudio"),
        ("Media Servers", "Servidores de mídia"),
        ("Video Streaming", "Streaming de vídeo"),
    ),
    "Software Development": (
        ("API Management", "Gerenciamento de APIs"),
        ("Feature Flags", "Feature flags"),
        ("IDEs & Dev Tools", "IDEs e ferramentas de dev"),
        ("Localization", "Localização"),
        ("Low Code", "Low code"),
        ("Project Management", "Gerenciamento de projetos"),
        ("Testing", "Testes"),
    ),
}
# The icon of each group, category and kind: the name of a Phosphor icon (MIT), the set the site draws with.
ICONES = {
    "Media": "film-strip",
    "Files & documents": "folders",
    "Notes & knowledge": "notebook",
    "Communication": "chats-circle",
    "Work & business": "briefcase",
    "Home & life": "house-line",
    "Web & publishing": "newspaper",
    "Dev & infrastructure": "hard-drives",
    "Document Management": "files",
    "File Transfer": "arrows-left-right",
    "Games": "game-controller",
    "Media Streaming": "broadcast",
    "Software Development": "code",
    "Analytics": "chart-line-up",
    "Archiving & Digital Preservation": "archive",
    "Automation": "flow-arrow",
    "Blogging Platforms": "pen-nib",
    "Booking & Scheduling": "calendar-check",
    "Bookmarks & Link Sharing": "bookmark-simple",
    "Calendar & Contacts": "address-book",
    "Chat & Team Messaging": "chat-teardrop-text",
    "Email Servers": "envelope-simple",
    "Mail Delivery Agents": "tray",
    "Mail Transfer Agents": "paper-plane-tilt",
    "Mailing Lists & Newsletters": "newspaper-clipping",
    "Webmail": "envelope-open",
    "IRC": "hash",
    "SIP & VoIP": "phone-call",
    "Social Networks & Forums": "users-three",
    "Video Conferencing": "video-camera",
    "XMPP Servers": "chat-centered-dots",
    "XMPP Web Clients": "browser",
    "Community-Supported Agriculture": "plant",
    "Conference Management": "presentation",
    "Content Management Systems": "layout",
    "CRM": "handshake",
    "DNS": "shield-check",
    "Database Management": "database",
    "E-books": "book-open",
    "Digital Libraries": "books",
    "Library Systems": "book-bookmark",
    "E-commerce": "shopping-cart",
    "Feed Readers": "rss",
    "File Sync & Sharing": "cloud-arrow-up",
    "Object Storage & File Servers": "hard-drives",
    "Peer-to-Peer File Sharing": "share-network",
    "File Upload & Drop": "upload-simple",
    "Web File Managers": "folder-open",
    "Game Server Panels": "sliders-horizontal",
    "Genealogy": "tree-structure",
    "Generative AI": "sparkle",
    "Groupware": "users-four",
    "Health and Fitness": "heartbeat",
    "HR Management": "identification-card",
    "Home Automation & IoT": "house-line",
    "Inventory Management": "package",
    "Knowledge Management Tools": "brain",
    "Learning and Courses": "graduation-cap",
    "Manufacturing": "cube",
    "Maps & GPS": "map-trifold",
    "Media Management": "film-strip",
    "Music & Audio Streaming": "music-notes",
    "Media Servers": "television-simple",
    "Video Streaming": "play-circle",
    "Miscellaneous": "dots-three-circle",
    "Money & Budgeting": "wallet",
    "Network Utilities": "network",
    "Note-taking & Editors": "note-pencil",
    "Office Suites": "file-doc",
    "Password Managers": "password",
    "Pastebins": "clipboard-text",
    "Personal Dashboards": "squares-four",
    "Photo Galleries": "images",
    "Polls & Events": "check-square-offset",
    "Proxy": "arrows-split",
    "Recipe Management": "cooking-pot",
    "Remote Access": "terminal-window",
    "Resource Planning": "buildings",
    "Search Engines": "magnifying-glass",
    "Self-Hosting Platforms": "stack",
    "API Management": "plugs-connected",
    "Feature Flags": "flag",
    "IDEs & Dev Tools": "code-block",
    "Localization": "translate",
    "Low Code": "puzzle-piece",
    "Project Management": "kanban",
    "Testing": "test-tube",
    "Tasks & To-do Lists": "list-checks",
    "Ticketing": "ticket",
    "Time Tracking": "timer",
    "Travel Organization": "airplane-tilt",
    "URL Shorteners": "link",
    "Video Surveillance": "security-camera",
    "Web Servers": "globe",
    "Wikis": "book-open-text",
}
# The entries above the groups in the store's side bar: all apps, new on the list, trending this month.
ICONES_TOPO = {"all": "squares-four", "new": "sparkle", "trending": "trend-up"}
# The icon of each line of an app's facts (the card beside it in the store).
ICONES_FICHA = {"category": "folders", "author": "user", "license": "scales", "stars": "star", "size": "download-simple", "arch": "cpu", "version": "tag",
                "updated": "clock-counter-clockwise", "requires": "plugs", "access": "lock-simple", "tags": "hash"}
# Derived: a kind -> its category; the kinds are categories too (a manifest's `category` may name one), in the group of their category.
PAI = {sub: pai for pai, subs in SUBCATEGORIAS.items() for sub, _ in subs}
for _pai, _subs in SUBCATEGORIAS.items():
    for _en, _pt in _subs:
        CATEGORIAS[_en] = _pt
        GRUPO_DA_CATEGORIA[_en] = GRUPO_DA_CATEGORIA[_pai]

def categoria(nome):
    """The category of an app as the catalog hands it out, {"en", "pt"} (None for infrastructure with none)."""
    return {"en": nome, "pt": CATEGORIAS.get(nome, nome)} if nome else None


def grupo_de(nome):
    """The group of a category, {"en", "pt"}: None when the category is still one of the flat list or there is none."""
    g = GRUPO_DA_CATEGORIA.get(nome)
    return {"en": g[0], "pt": g[1]} if g else None


def pai_de(nome):
    """The category a kind belongs to, {"en", "pt"}; None for a category (or for what is not one)."""
    p = PAI.get(nome)
    return {"en": p, "pt": CATEGORIAS[p]} if p else None


def com_filhas(nome):
    """The category and its kinds, as the set of English names an app can carry to be counted in it."""
    return {nome, *(en for en, _ in SUBCATEGORIAS.get(nome, ()))}


def arvore(usadas=None):
    """The groups in the site's order, each with its categories and each category with its kinds:
    [(group en, group pt, [(category en, category pt, [(kind en, kind pt), ...]), ...]), ...].
    With `usadas` (the names that have an app) a kind with none is left out; so is a category with none of its own nor of its kinds,
    and a group left with none goes too."""
    saida = []
    for g_en, g_pt, cats in TAXONOMIA:
        ficam = []
        for en, pt in cats:
            filhas = [(e, p) for e, p in SUBCATEGORIAS.get(en, ()) if usadas is None or e in usadas]
            if usadas is None or en in usadas or filhas:
                ficam.append((en, pt, filhas))
        if ficam:
            saida.append((g_en, g_pt, ficam))
    return saida


# What an app is about, across the categories: `tags` in app.json, at most MAX_TAGS, each one of these (key -> label in Portuguese; the English label is the key in words).
MAX_TAGS = 5
TAGS = {
    "ai": "IA",
    "automation": "Automação",
    "backup": "Backup",
    "books": "Livros",
    "calendar": "Agenda",
    "cameras": "Câmeras",
    "chat": "Chat",
    "cloud": "Nuvem",
    "containers": "Containers",
    "dashboard": "Painel",
    "design": "Design",
    "developer": "Desenvolvimento",
    "documents": "Documentos",
    "download": "Download",
    "email": "E-mail",
    "finance": "Finanças",
    "games": "Jogos",
    "health": "Saúde e treino",
    "monitoring": "Monitoramento",
    "music": "Música",
    "network": "Rede",
    "notes": "Notas",
    "notifications": "Notificações",
    "passwords": "Senhas",
    "photos": "Fotos",
    "printing": "Impressão",
    "privacy": "Privacidade",
    "reading": "Leitura",
    "search": "Busca",
    "security": "Segurança",
    "smart-home": "Casa inteligente",
    "social": "Redes sociais",
    "storage": "Armazenamento",
    "streaming": "Streaming",
    "sync": "Sincronização",
    "tasks": "Tarefas",
    "tracking": "Rastreamento",
    "travel": "Viagem",
    "video": "Vídeo",
    "virtual-machine": "Máquina virtual",
    "vpn": "VPN",
}


# -- typed .env settings ---------------------------------------------------------------
# A `# type: number` line in the comments above a setting in a `.env.example` says what
# box the store shows and what it accepts. Without one a setting is plain text.

def valid_template(texto):
    """True for an image tag template with exactly one `{version}` (or `{version:N}`) and no other braces."""
    quase = re.sub(r"\{version(?::\d+)?\}", "", texto or "", count=1)
    return len(re.findall(r"\{version(?::\d+)?\}", texto or "")) == 1 and "{" not in quase and "}" not in quase


ENV_TYPES = ("text", "password", "bool", "number", "email", "url", "ip")
ENV_TYPE_LINE = re.compile(r"^type:\s*([A-Za-z]+)\s*$", re.I)
BOOL_PAIRS = (("true", "false"), ("yes", "no"), ("on", "off"), ("y", "n"), ("1", "0"))


def bool_pair(valor):
    """(on, off) in the style `valor` is written in — `Y`/`N`, `yes`/`no`, `1`/`0`, `True`/`False` — default true/false."""
    v = (valor or "").strip().strip("\"'")
    for ligado, desligado in BOOL_PAIRS:
        if v.lower() in (ligado, desligado):
            if v.isupper() and not v.isdigit():
                return ligado.upper(), desligado.upper()
            if v[:1].isupper() and len(v) > 1:
                return ligado.capitalize(), desligado.capitalize()
            return ligado, desligado
    return "true", "false"


def env_value_problem(tipo, valor):
    """The type name when `valor` is not one, else None. An empty value is never a problem: it means unset."""
    import ipaddress
    v = (valor or "").strip().strip("\"'")
    if v == "" or tipo in (None, "text", "password"):
        return None
    if tipo == "bool":
        return None if v.lower() in {x for par in BOOL_PAIRS for x in par} else tipo
    if tipo == "number":
        try:
            float(v)
            return None if v.lower() not in ("nan", "inf", "-inf", "infinity") else tipo
        except ValueError:
            return tipo
    if tipo == "email":
        return None if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", v) else tipo
    if tipo == "url":
        return None if re.fullmatch(r"https?://[^\s/]+(/\S*)?", v) else tipo
    if tipo == "ip":
        try:
            ipaddress.ip_address(v)
            return None
        except ValueError:
            return tipo
    return tipo


def translator(phrases):
    """A loc(s) for this script's phrases, longest first.

    Longest first matters: "the services" is a substring of "act on ALL the
    services in apps/", and translating the short one first leaves the line
    half English.
    """
    order = sorted(phrases.items(), key=lambda kv: -len(kv[0]))

    def loc(s):
        if not PTBR:
            return s
        for en, pt in order:
            if en in s:
                s = s.replace(en, pt)
        return s

    return loc


# argparse's own words: the `usage:` line, the section headings, `-h` and every
# error it raises. They come from gettext, and there is no pt_BR catalogue
# shipped with Python, so the lookup is replaced instead — the keys are the
# literals in the stdlib's argparse, and a miss falls back to English.
_ARGPARSE = {
    "usage: ": "uso: ",
    "positional arguments": "argumentos posicionais",
    "options": "opções",
    "show this help message and exit": "mostra esta ajuda e sai",
    "the following arguments are required: %s": "faltam estes argumentos: %s",
    "unrecognized arguments: %s": "argumentos desconhecidos: %s",
    "one of the arguments %s is required": "é preciso um destes argumentos: %s",
    "not allowed with argument %s": "não pode junto com %s",
    "expected one argument": "esperava um argumento",
    "expected at least one argument": "esperava ao menos um argumento",
    "expected at most one argument": "esperava no máximo um argumento",
    "ignored explicit argument %r": "argumento %r ignorado",
    "invalid choice: %(value)r (choose from %(choices)s)":
        "opção inválida: %(value)r (escolha entre %(choices)s)",
    "invalid %(type)s value: %(value)r": "valor inválido para %(type)s: %(value)r",
    "ambiguous option: %(option)s could match %(matches)s":
        "opção ambígua: %(option)s pode ser %(matches)s",
    "unexpected option: %(option)s": "opção inesperada: %(option)s",
    "argument %(argument_name)s: %(message)s": "argumento %(argument_name)s: %(message)s",
    "%(prog)s: error: %(message)s\n": "%(prog)s: erro: %(message)s\n",
    " (default: %(default)s)": " (padrão: %(default)s)",
    "expected %s argument": "esperava %s argumento",
    "expected %s arguments": "esperava %s argumentos",
}


def argparse_ptbr():
    """Translates argparse itself. Call before building the parser.

    `-h`'s own help text is translated when `add_argument` runs, which is inside
    `ArgumentParser.__init__` — patching afterwards leaves that one line English.
    """
    if not PTBR:
        return
    import argparse
    argparse._ = lambda s: _ARGPARSE.get(s, s)
    argparse.ngettext = lambda um, varios, n: _ARGPARSE.get(
        um if n == 1 else varios, um if n == 1 else varios)


# Colour only when a person is looking: piped into a file or a grep, the escape
# codes are noise that breaks the very matching the pipe was for. NO_COLOR is
# the convention every tool that does this respects.
COLOR = sys.stdout.isatty() and not os.environ.get("NO_COLOR")


def _c(code):
    def pinta(s):
        return f"\033[{code}m{s}\033[0m" if COLOR else s
    return pinta


red = _c("31")
green = _c("32")
yellow = _c("33")
blue = _c("34")
dim = _c("2")
bold = _c("1")


# The layout every .container follows, in [Container]: one block per concern,
# separated by a blank line, in this order. A reader finds the image, the ports
# or the hardening in the same place in all of them — before this, the hardening
# sat at the top of some units and at the bottom of others, and the SELinux
# label that belongs to a socket mount floated among the ports.
# Reordering does not change what runs. Checked against Quadlet's generated
# services for all 122 units: 108 came out byte for byte the same, and in the
# other 14 the podman arguments were the same set, each flag's own values in
# the same order — only distinct flags traded places (--env with --label,
# --pids-limit with --shm-size), which podman does not care about. What would
# matter, repeated keys, keeps its order: they are never reordered here.
LAYOUT = (
    ("identity", ("Image", "ContainerName", "HostName", "Exec", "Entrypoint",
                  "WorkingDir", "RunInit", "StopSignal", "AutoUpdate", "Pull")),
    ("network", ("Network", "NetworkAlias", "IP", "DNS", "AddHost", "PublishPort")),
    ("config", ("Environment", "EnvironmentFile", "Secret")),
    ("data", ("SecurityLabelDisable", "SecurityLabelType", "SecurityLabelLevel",
              "Volume", "Mount")),
    ("host", ("AddDevice", "ShmSize", "PodmanArgs")),
    ("hardening", ("ReadOnly", "Tmpfs", "DropCapability", "AddCapability", "User",
                   "Group", "UserNS", "PidsLimit", "NoNewPrivileges")),
    ("health", ("HealthCmd", "HealthInterval", "HealthTimeout", "HealthRetries",
                "HealthStartPeriod", "HealthOnFailure", "Notify")),
    ("labels", ("Label",)),
)
_LAYOUT_POS = {k: (g, i) for g, (_, ks) in enumerate(LAYOUT) for i, k in enumerate(ks)}
_DIRETIVA = re.compile(r"^#?\s*([A-Za-z]+)=")


def format_unit(text):
    """The unit laid out in LAYOUT's blocks. Only whitespace and order change.

    Comments travel with the line under them — a `# check: ignore` or the
    instruction above a commented-out `# PublishPort=` stays attached to what it
    is about, and a commented-out directive is placed as the directive it would
    be. Repeated keys keep their relative order, which is the only order Quadlet
    honours. A key LAYOUT does not know goes in a block of its own after the
    host one, so a new key is never lost, only unplaced. Labels get a block per
    prefix (tsdproxy, homepage, wud), in the order the unit first used them.
    Sections other than [Container] keep their lines, minus inner blank lines.
    """
    preambulo, secoes, atual = [], [], None
    for linha in text.splitlines():
        if linha.startswith("["):
            atual = (linha.strip(), [])
            secoes.append(atual)
        elif atual is None:
            preambulo.append(linha)
        else:
            atual[1].append(linha)

    def itens(linhas):
        """[(key or None, [lines])] — comment lines attached to what follows."""
        out, pendente, anterior_desligada = [], [], False
        for linha in linhas:
            if not linha.strip():
                anterior_desligada = False
                continue
            m = _DIRETIVA.match(linha)
            comentario = linha.lstrip().startswith(("#", ";"))
            desligada = comentario and bool(m and m.group(1) in _LAYOUT_POS)
            if comentario and not desligada:
                pendente.append(linha.rstrip())
                anterior_desligada = False
                continue
            # Commented-out directives in a row are one switch:
            # gluetun's "uncomment everything below" covers three ports and ten
            # labels, and splitting them between the network and label blocks
            # would leave half of what has to be turned on somewhere else.
            if desligada and anterior_desligada and not pendente:
                out[-1][1].append(linha.rstrip())
                continue
            chave = m.group(1) if m else None
            out.append((chave, pendente + [linha.rstrip()]))
            pendente, anterior_desligada = [], desligada
        return out, pendente

    blocos_saida = []
    for cabecalho, linhas in secoes:
        corpo, sobra = itens(linhas)
        if cabecalho != "[Container]":
            texto = [l for _, ls in corpo for l in ls] + sobra
            blocos_saida.append("\n".join([cabecalho] + texto))
            continue
        grupos = {}
        prefixos = []
        for n, (chave, ls) in enumerate(corpo):
            g, i = _LAYOUT_POS.get(chave, (len(LAYOUT) - 3.5, 0))  # unknown: after host
            sub = 0
            if chave == "Label":
                valor = ls[-1].split("=", 1)[1].strip().strip('"')
                pre = valor.split(".", 1)[0].split("=", 1)[0]
                if pre not in prefixos:
                    prefixos.append(pre)
                sub = prefixos.index(pre)
            # A commented-out switch goes after the active lines of its block:
            # the instruction above one is about those lines ("comment the
            # four lines above" in deluge), and moving it among
            # them would make it point at the wrong ones.
            desligada = ls[-1].lstrip().startswith(("#", ";"))
            grupos.setdefault((g, sub), []).append((desligada, i, n, ls))
        partes = []
        for chave_g in sorted(grupos):
            itens_g = sorted(grupos[chave_g])
            partes.append("\n".join(l for *_, ls in itens_g for l in ls))
        if sobra:
            partes.append("\n".join(sobra))
        blocos_saida.append(cabecalho + "\n" + "\n\n".join(partes))

    cabeca = "\n".join(preambulo).strip("\n")
    corpo = "\n\n".join(blocos_saida)
    return (cabeca + "\n" + corpo if cabeca else corpo) + "\n"


# -- Podman versions ------------------------------------------------------------------------------

# The Podman this repository was last verified against (every unit through its Quadlet generator, 2026-11-18). A host
# older than this is told so: 6.1.1 to 6.1.3 closed three ways to write outside a directory or to drop the sandbox.
RECOMMENDED_PODMAN = "6.1.4"
# The oldest Podman this repository runs on: 5.4.2, the one Debian 13 ships. `qh` refuses to install or update on an
# older host, the store says so, and every Quadlet key that arrived later is declared by the app that uses it. The units
# went through the 5.4.2 generator (2026-12-22); running them there has had far less use than on 6.
MIN_PODMAN = "5.4.2"
# What a unit may use without saying so: everything up to the minimum. A key that arrived after it needs `min_podman`.
BASELINE_PODMAN = MIN_PODMAN
# The Podman release that introduced each Quadlet key newer than the minimum, read from the release notes (older keys
# are not listed: the minimum already has them). Add a key, with its release, the day a unit first uses it.
QUADLET_KEY_SINCE = {
    "Memory": "5.5", "ReloadCmd": "5.5", "ReloadSignal": "5.5", "Retry": "5.5", "RetryDelay": "5.5",
    "InterfaceName": "5.6",
    "HttpProxy": "5.7", "BuildArg": "5.7", "IgnoreFile": "5.7",
    "AppArmor": "5.8",
    "ImageVolume": "6.1",
    "Umask": "6.2", "SetMountsDependency": "6.2",
}


def parse_version(texto):
    """(5, 4, 2) from "5.4.2" or "5.4.0-dev"; None when it is not a version."""
    m = re.match(r"\s*v?(\d+)\.(\d+)(?:\.(\d+))?", texto or "")
    return tuple(int(x or 0) for x in m.groups()) if m else None


def key_floor(units):
    """(version string, the keys that set it) for the Quadlet keys the units use: the newest release among them, or None.

    The floor a unit really has, whatever its app.json says; `check.py` holds the two together."""
    achados = {}
    for u in units:
        if Path(u).suffix in (".container", ".build", ".network"):
            for k, _ in directives_of(u):
                if k in QUADLET_KEY_SINCE:
                    achados[k] = QUADLET_KEY_SINCE[k]
    if not achados:
        return None, []
    novo = max(achados.values(), key=parse_version)
    return novo, sorted(k for k, v in achados.items() if v == novo)


def selftest():
    assert bool_pair("Y") == ("Y", "N") and bool_pair("no") == ("yes", "no") and bool_pair("1") == ("1", "0")
    assert bool_pair("True") == ("True", "False") and bool_pair("whatever") == ("true", "false")
    assert env_value_problem("number", "2") is None and env_value_problem("number", "2.5") is None
    assert env_value_problem("number", "4G") == "number" and env_value_problem("number", "nan") == "number"
    assert env_value_problem("email", "a@b.co") is None and env_value_problem("email", "a@b") == "email"
    assert env_value_problem("url", "http://gitea:3000") is None and env_value_problem("url", "gitea:3000") == "url"
    assert env_value_problem("ip", "10.0.0.1") is None and env_value_problem("ip", "::1") is None and env_value_problem("ip", "10.0.0") == "ip"
    assert env_value_problem("bool", "Y") is None and env_value_problem("bool", "maybe") == "bool"
    assert env_value_problem("number", "") is None and env_value_problem("text", "anything") is None
    """The three things here that can be wrong without anyone noticing.

    Nothing tested this file, and it speaks for all three tools: a bug here is
    a line half in one language, or escape codes written into a pipe.
    """
    global PTBR, COLOR

    # Longest first. "the services" is inside "act on ALL the services", and
    # replacing the short one first leaves the rest of the phrase English --
    # the reason `translator` sorts at all.
    antes = PTBR
    PTBR = True
    try:
        loc = translator({"the services": "os serviços",
                          "act on ALL the services": "age em TODOS os serviços"})
        assert loc("act on ALL the services") == "age em TODOS os serviços"
        assert loc("the services in apps/") == "os serviços in apps/"
        # A key that is not in the line leaves it alone, and an unknown line
        # comes back whole rather than half-translated.
        assert loc("nothing to replace here") == "nothing to replace here"
        # Substitution is on the composed line, so a path inside it survives.
        assert loc("the services at /home/x") == "os serviços at /home/x"
    finally:
        PTBR = antes

    PTBR = False
    try:
        loc = translator({"hello": "olá"})
        assert loc("hello") == "hello", "English mode must not translate"
    finally:
        PTBR = antes

    # The environment, in the order the shell means it.
    # The unit parser the three tools share.
    assert directives("[Container]\n# c\nImage=x:1\n\nPublishPort=8080:80\n") == [
        ("Image", "x:1"), ("PublishPort", "8080:80")]
    assert directives("Label=homepage.name=Open WebUI") == [
        ("Label", "homepage.name=Open WebUI")], "only the FIRST = splits"
    assert directives("  Image=x:1") == [("Image", "x:1")], "indented still counts"

    assert published_port("8099:8082") == ("8099", "tcp")
    assert published_port("5056:5055/udp") == ("5056", "udp")
    assert published_port("127.0.0.1:8082:80") == ("8082", "tcp")
    assert published_port("69") is None, "a bare port is picked by Podman"
    assert published_port("${VAR}:53/udp") == ("${VAR}", "udp"), \
        "a variable host side is still a published port"

    assert ptbr_from({"QH_LANG": "pt_BR.UTF-8"}) is True
    assert ptbr_from({"QH_LANG": "en", "LANG": "pt_BR.UTF-8"}) is False, "QH_LANG wins"
    assert ptbr_from({"LC_ALL": "pt_BR.UTF-8", "LANG": "en_US"}) is True, "LC_ALL beats LANG"
    assert ptbr_from({"QH_LANG": "", "LANG": "pt_BR"}) is True, "empty is not an answer"
    assert ptbr_from({}) is False
    assert ptbr_from({"LANG": "C.UTF-8"}) is False

    # Colour only when a person is looking: piped or NO_COLOR, the escape codes
    # are noise that breaks the matching the pipe was for.
    cor = COLOR
    try:
        COLOR = True
        assert red("x") == "\033[31mx\033[0m"
        COLOR = False
        assert red("x") == "x", "no colour must leave the string byte for byte"
        assert dim("x") == "x"
    finally:
        COLOR = cor

    # format_unit: the blocks in order, a blank line apart, and the three cases
    # that would have broken a unit silently when this was written.
    bagunca = """[Unit]
Description=x
[Container]
Label=wud.watch=true
PidsLimit=256
Image=a/b:1
Label=tsdproxy.enable=true
PublishPort=1:1
# comment ports and the two lines above, then uncomment below
#Network=outra.network
#Label=tsdproxy.name=y
Network=n.network
# about the volume
Volume=/a:/b:Z
FutureKey=kept
Label=homepage.name=X
[Service]
Restart=always
"""
    f = format_unit(bagunca)
    assert format_unit(f) == f, "idempotent"
    blocos = f.split("[Container]\n")[1].split("\n\n[Service]")[0].split("\n\n")
    assert blocos[0] == "Image=a/b:1", blocos[0]
    # the switch stays whole — its label too, as in gluetun — and
    # after the active lines it talks about, even though it starts with Network=,
    # which alone would sort ahead of the ports (deluge's case)
    assert blocos[1] == ("Network=n.network\nPublishPort=1:1\n"
                         "# comment ports and the two lines above, then uncomment below\n"
                         "#Network=outra.network\n#Label=tsdproxy.name=y"), blocos[1]
    assert blocos[2] == "# about the volume\nVolume=/a:/b:Z", "a comment travels with its line"
    assert blocos[3] == "FutureKey=kept", "an unknown key is placed, never dropped"
    assert blocos[4] == "PidsLimit=256"
    assert blocos[5:] == ["Label=wud.watch=true", "Label=tsdproxy.enable=true",
                          "Label=homepage.name=X"], "one block per label prefix, first-seen order"
    assert "\n\n[Service]\nRestart=always\n" in f and f.endswith("always\n")

    # the awesome-selfhosted table: 8 groups, 57 categories, 31 kinds under 6 of them (88 topics), a name in each language, and no name twice
    assert len(TAXONOMIA) == 8 and len(CATEGORIAS) == 88 and len(SUBCATEGORIAS) == 6 and len(PAI) == 31, (len(TAXONOMIA), len(CATEGORIAS))
    nomes = [en for _, _, cats in TAXONOMIA for en, _ in cats]
    assert len(nomes) == len(set(nomes)), "a category sits in one group only"
    assert all(en and pt for _, _, cats in TAXONOMIA for en, pt in cats) and all(a and b for a, b, _ in TAXONOMIA)
    assert GRUPO_DA_CATEGORIA["Wikis"] == ("Notes & knowledge", "Notas e conhecimento")
    assert GRUPO_DA_CATEGORIA["DNS"][0] == "Dev & infrastructure"
    assert [g[0] for g in arvore()][:2] == ["Media", "Files & documents"], "the site's order"
    parcial = arvore({"Wikis", "Proxy"})
    assert [(g, [c for c, _, _ in cs]) for g, _, cs in parcial] == [("Notes & knowledge", ["Wikis"]), ("Dev & infrastructure", ["Proxy"])]
    assert arvore(set()) == [], "no app, no group"
    kinds = arvore({"Media Servers"})
    assert [(g, [(c, [k for k, _ in ks]) for c, _, ks in cs]) for g, _, cs in kinds] == [("Media", [("Media Streaming", ["Media Servers"])])], "a kind brings its category"
    assert GRUPO_DA_CATEGORIA["Media Servers"][0] == "Media" and pai_de("Media Servers") == {"en": "Media Streaming", "pt": "Streaming de mídia"} and pai_de("Wikis") is None
    assert com_filhas("Games") == {"Games", "Game Server Panels"} and com_filhas("Wikis") == {"Wikis"}
    assert all(n in ICONES for n in CATEGORIAS) and all(g in ICONES for g, _, _ in TAXONOMIA), "every group, category and kind has an icon"

    assert categoria("Wikis") == {"en": "Wikis", "pt": "Wikis"} and categoria("Proxy") == {"en": "Proxy", "pt": "Proxy"}
    assert categoria("Games") == {"en": "Games", "pt": "Jogos"} and categoria(None) is None
    assert grupo_de("Tools") is None and grupo_de(None) is None, "a name outside the table has no group"
    assert grupo_de("Proxy") == {"en": "Dev & infrastructure", "pt": "Dev e infraestrutura"}
    print("selftest: ok")


if __name__ == "__main__":
    # The flag is required, like the other three: a bare `python3 qhui.py`
    # running the tests would make the CI line read as something it is not.
    if "--selftest" not in sys.argv:
        print("usage: qhui.py --selftest", file=sys.stderr)
        raise SystemExit(2)
    selftest()
