#!/usr/bin/env python3
"""Checks the rules of this repository that currently rely on human discipline.

It covers mainly the traps the conventions classify as "no visible error":
Quadlet generates the unit, `podman inspect` does not complain, and the
defect only shows up in production.

Usage:
    python3 check.py            # check the repository
    python3 check.py --selftest # test the parser itself

Exits 1 if there is any error, 0 if there are only warnings.
No dependencies: stdlib only, so it runs on the immutable host as-is.
"""

import os
import re
import shlex
import sys
from collections import defaultdict
from pathlib import Path

import manifest
import svcwidgets
import instances
from qhui import (translator, directives, directives_of, published_port, format_unit,
                  red, yellow, green, dim, CATEGORIAS, ICONES, ICONES_TOPO, ICONES_FICHA, TAGS, valid_template, ENV_TYPES, ENV_TYPE_LINE, env_value_problem,
                  MIN_PODMAN, BASELINE_PODMAN, QUADLET_KEY_SINCE, parse_version, key_floor)

PT = {
    "unit(s) reformatted": "unit(s) reformatada(s)",
    "services,": "serviços,",
    "containers,": "containers,",
    "published ports": "portas publicadas",
    "error(s),": "erro(s),",
    "warning(s)": "aviso(s)",
    "does not use the app name as a prefix": "não usa o nome do app como prefixo",
    "is single-container but has a .network": "tem um container só mas tem uma .network",
    "(single-container uses the default network)": "(um container só usa a rede padrão)",
    "— they become the same systemd unit": "— viram a mesma unit do systemd",
    "repeated in": "repetido em",
    "uses Notify=healthy without HealthCmd=": "usa Notify=healthy sem HealthCmd=",
    "(the image's own HEALTHCHECK does not count)": "(o HEALTHCHECK da própria imagem não conta)",
    "uses localhost in HealthCmd": "usa localhost no HealthCmd",
    "has a quoted argument in a CMD HealthCmd": "tem um argumento entre aspas num HealthCmd CMD",
    "(Podman keeps the quotes; write it as a list)": "(o Podman mantém as aspas; escreva como lista)",
    "has a HealthCmd list starting with CMD": "tem uma lista no HealthCmd começando com CMD",
    "(Podman 5.4 does not parse it; drop that item, or write": "(o Podman 5.4 não a interpreta; tire o item, ou escreva",
    "(resolves IPv4+IPv6; use 127.0.0.1)": "(resolve IPv4+IPv6; use 127.0.0.1)",
    "has a bare $ in HealthCmd (escape it as $$)": "tem um $ solto no HealthCmd (escape como $$)",
    "Label with a backslash — Quadlet drops the whole line":
        "Label com barra invertida — o Quadlet descarta a linha inteira",
    "Label with an unquoted space, truncates at the first one":
        "Label com espaço sem aspas, corta no primeiro",
    "has AutoUpdate= — nothing in this repository updates on its own, pin the image and remove it":
        "tem AutoUpdate= — nada neste repositório atualiza sozinho, fixe a imagem e remova-o",
    "is on a floating tag": "está em tag flutuante",
    "pin a version, or a digest where upstream publishes none":
        "fixe uma versão, ou um digest onde o projeto não publica versão",
    "nothing will report a new version": "nada vai reportar versão nova",
    "published by": "publicada por",
    "has no recipe in app.json [secrets] — install.py cannot generate it":
        "não tem receita em app.json [secrets] — o install.py não consegue gerá-lo",
    "app.json has a recipe for": "app.json tem receita para",
    "README table(s) regenerated": "tabela(s) de README regerada(s)",
    "is not a Secret= any unit declares": "não é um Secret= que alguma unit declare",
    "must start with `shell ` — install.py runs nothing else":
        "tem que começar com `shell ` — o install.py não roda outra coisa",
    "needs a `manual` recipe in [secrets] — a generated secret is never checked":
        "precisa de receita `manual` em [secrets] — secret gerado nunca é conferido",
    "which no unit uses": "que nenhuma unit usa",
    "which no unit declares as a Secret=": "que nenhuma unit declara como Secret=",
    "has no row in the README services table": "não tem linha na tabela de serviços do README",
    "the README says": "o README diz",
    "the unit says": "a unit diz",
    "could not find": "não encontrei",
}
loc = translator(PT)


ROOT = Path(__file__).resolve().parent
APPS = ROOT / "apps"

errors: list[str] = []
warnings: list[str] = []


def error(rule, msg):
    errors.append(f"{rule}: {msg}")


def warn(rule, msg):
    warnings.append(f"{rule}: {msg}")


# --------------------------------------------------------------------------
# parsing
# --------------------------------------------------------------------------



def exemptions(text):
    """Rules the unit waives itself, via `# check: ignore <rule> <reason>`.

    It lives in the unit instead of a central allowlist on purpose: the reason
    sits next to what it justifies, like every other comment in this repo.
    """
    return {m.group(1) for m in re.finditer(r"^#\s*check:\s*ignore\s+(\S+)", text, re.M)}




def main_unit(folder):
    """The .container that represents the app (the one `qh` starts)."""
    conts = sorted(folder.glob("*.container"))
    if not conts:
        return None
    exact = folder / f"{folder.name}.container"
    if exact in conts:
        return exact
    return conts[0] if len(conts) == 1 else None


# --------------------------------------------------------------------------
# checks
# --------------------------------------------------------------------------

def sidecars_soltos(textos, principal, da_opcao=()):
    """The sidecar units (stems) that nothing pulls up: no `Requires=`/`Wants=`/`After=` names them, and no unit joins them as `Network=<stem>.container`.

    `textos` is {stem: the unit's text}. A unit an install option names (`da_opcao`, app.json `options`) is pulled up by the drop-in the chosen value
    writes (`Requires=`/`After=` on the main unit): the unit text cannot say it, so it is not loose."""
    juntos = " ".join(textos.values())
    saida = []
    for stem in textos:
        if stem == principal or stem in da_opcao:
            continue
        puxado = re.search(rf"(Requires|Wants|After)=[^\n]*\b{re.escape(stem)}\.service", juntos)
        if not puxado and f"Network={stem}.container" not in juntos:
            saida.append(stem)
    return saida


CONF_SECOES = {"Unit", "Container", "Service"}


def options_problemas(folder, manifesto=None):
    """What is wrong with `options/` in one app folder, as a list of messages.

    The files are what an install option's value carries (docs/manifest.md): `<key>-<value>.env.example` (`KEY=value` lines the value
    turns on in the `.env`) and `<key>-<value>.container.conf` (Quadlet lines for the main unit's drop-in). Each has to be named after a real
    option and value, so a typo fails here and does not pass in silence; a file of another kind does not belong; the lines have the shape of
    their kind."""
    pasta = Path(folder) / "options"
    if not pasta.is_dir():
        return []
    m = manifesto if manifesto is not None else manifest.load(Path(folder))
    validos = {f"{k}-{v}" for k, o in (m.get("options") or {}).items() if isinstance(o, dict) for v in (o.get("values") or {})}
    erros = []
    for f in sorted(pasta.iterdir()):
        if f.is_dir():
            erros.append(f"options/{f.name}: a folder does not belong here")
            continue
        for sufixo in (".env.example", ".container.conf"):
            if f.name.endswith(sufixo):
                nome = f.name[: -len(sufixo)]
                break
        else:
            erros.append(f"options/{f.name}: only <key>-<value>.env.example and <key>-<value>.container.conf belong here")
            continue
        unidade = None
        if sufixo == ".container.conf" and "." in nome:
            nome, _, unidade = nome.partition(".")
            principal = main_unit(Path(folder))
            if not (Path(folder) / f"{unidade}.container").is_file() or (principal is not None and principal.stem == unidade):
                erros.append(f"options/{f.name}: {unidade!r} is not another .container of this app (the main unit's file has no unit in its name)")
        if nome not in validos:
            erros.append(f"options/{f.name}: no option value is named {nome!r} (app.json options: {', '.join(sorted(validos)) or 'none'})")
        secao = None
        for n, linha in enumerate(f.read_text().splitlines(), 1):
            l = linha.strip()
            if not l or l.startswith("#"):
                continue
            if sufixo == ".env.example":
                if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", l):
                    erros.append(f"options/{f.name}:{n}: a line is KEY=value (or a # comment)")
            else:
                m2 = re.match(r"^\[([A-Za-z]+)\]$", l)
                if m2:
                    secao = m2.group(1)
                    if secao not in CONF_SECOES:
                        erros.append(f"options/{f.name}:{n}: section [{secao}]: only {', '.join(sorted(CONF_SECOES))}")
                elif not re.match(r"^[A-Za-z]+=", l) or secao is None:
                    erros.append(f"options/{f.name}:{n}: a line is Key=value under a [Section] (or a # comment)")
    return erros


def choices_problemas(folder, manifesto=None):
    """What is wrong with `choices/` in one app folder: `<KEY>-<value>.env.example`, the other variables an answer sets (the language of a
    Windows sets its region and keyboard). Named after a real question and one of its options, `KEY=value` lines."""
    pasta = Path(folder) / "choices"
    if not pasta.is_dir():
        return []
    m = manifesto if manifesto is not None else manifest.load(Path(folder))
    perguntas = dict(m.get("choices") or {})
    for u in (m.get("units") or {}).values():
        perguntas.update((u or {}).get("choices") or {})
    validos = {f"{k}-{o if isinstance(o, str) else o.get('value')}" for k, q in perguntas.items() for o in q.get("options", [])}
    erros = []
    for f in sorted(pasta.iterdir()):
        if f.is_dir() or not f.name.endswith(".env.example"):
            erros.append(f"choices/{f.name}: only <KEY>-<value>.env.example belongs here")
            continue
        if f.name[: -len(".env.example")] not in validos:
            erros.append(f"choices/{f.name}: no answer is named {f.name[: -len('.env.example')]!r} (app.json choices)")
        for n, linha in enumerate(f.read_text().splitlines(), 1):
            l = linha.strip()
            if l and not l.startswith("#") and not re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", l):
                erros.append(f"choices/{f.name}:{n}: a line is KEY=value (or a # comment)")
    return erros


def check_options(folders):
    """`options/` and `choices/` of every app against its manifest (see options_problemas, choices_problemas)."""
    for folder in folders:
        for msg in options_problemas(folder) + choices_problemas(folder):
            error("options", f"apps/{folder.name}/{msg}")


def check_units(folders):
    seen = defaultdict(list)
    for folder in folders:
        files = sorted(folder.glob("*.container")) + sorted(folder.glob("*.network"))
        for f in files:
            seen[f.name].append(f"apps/{folder.name}")
            if not f.name.startswith(folder.name) and not folder.name.startswith(f.stem):
                warn("rule 1", f"apps/{folder.name}/{f.name} does not use the app name "
                               f"as a prefix")

        conts = [a for a in files if a.suffix == ".container"]
        nets = [a for a in files if a.suffix == ".network"]
        if nets and len(conts) == 1 and not any(
                "structure" in exemptions(c.read_text()) for c in conts):
            warn("structure", f"apps/{folder.name} is single-container but has a .network "
                              f"(single-container uses the default network)")

        for f in conts:
            check_container(f, folder)

        # A stack's sidecar that nothing pulls up sits installed and never
        # starts: `systemctl start <app>` walks Requires=/Wants=, and a unit
        # outside that walk only comes up at the next login, with an empty
        # journal in the meantime. Three of them hid that way. Only real stacks
        # are checked — a folder of independent services (vm, toolbx,
        # toolbx) has no main unit to hang them from.
        principal = main_unit(folder)
        if nets and principal and len(conts) > 1:
            for stem in sidecars_soltos({c.stem: c.read_text() for c in conts}, principal.stem, manifest.option_units(manifest.load(folder))):
                warn("sidecar", f"apps/{folder.name}/{stem}.container is pulled up by nothing "
                                f"— add Wants={stem}.service to {principal.name}")

    # The basename becomes the unit name across the whole host, even across
    # subfolders: two files with the same name in different folders really collide.
    for name, where in seen.items():
        if len(where) > 1:
            error("rule 1", f"basename {name} repeated in {', '.join(where)} "
                            f"— they become the same systemd unit")


# Measured on Podman 6.0.2: one unit generated per key, its `podman run` line
# diffed against a bare one. PodmanArgs bypasses every check Quadlet makes —
# its own manual says using it "is not recommended" — and each defect this
# repository has found in a unit arrived through it.
NATIVO = {
    "--add-host": "AddHost", "--cap-add": "AddCapability",
    "--cap-drop": "DropCapability", "--device": "AddDevice", "--dns": "DNS",
    "--entrypoint": "Entrypoint", "--env": "Environment",
    "--env-file": "EnvironmentFile", "--hostname": "HostName",
    "--init": "RunInit", "--label": "Label", "--memory": "Memory",
    "--pids-limit": "PidsLimit", "--publish": "PublishPort",
    "--read-only": "ReadOnly", "--secret": "Secret",
    "--security-opt": "NoNewPrivileges= or SecurityLabel*=",
    "--shm-size": "ShmSize", "--stop-timeout": "StopTimeout",
    "--tmpfs": "Tmpfs", "--user": "User", "--userns": "UserNS",
    "--workdir": "WorkingDir",
}


def check_podman_args(text, ref):
    """What goes through PodmanArgs, which Quadlet never looks at.

    Two ways it has gone wrong here. A flag that has a key of its own ends up
    written twice, and the last one silently wins — radicale ran at 50 pids
    while its own unit said 256. And a space inside one argument does not
    survive: unquoted, systemd splits it into separate arguments; escaped with
    a backslash, Quadlet drops the argument and says nothing. Quoting is the
    only spelling that works (`PodmanArgs=--foo="a b"`).
    """
    for n, line in enumerate(text.splitlines(), 1):
        if not line.startswith("PodmanArgs="):
            continue
        valor = line.partition("=")[2]
        onde = f"{ref}:{n}"
        if "\\ " in valor:
            error("PodmanArgs", f"{onde}: a backslash-escaped space drops the whole "
                                f"argument — quote it instead")
            continue
        try:
            tokens = shlex.split(valor)
        except ValueError:
            error("PodmanArgs", f"{onde}: unbalanced quote")
            continue
        for i, tok in enumerate(tokens):
            if i and not tok.startswith("-") and "=" in tokens[i - 1]:
                error("PodmanArgs", f"{onde}: an unquoted space splits "
                                    f"`{tokens[i - 1]} {tok}` into two arguments")
                break
        for tok in tokens:
            chave = NATIVO.get(tok.partition("=")[0])
            if chave:
                error("PodmanArgs", f"{onde}: {tok.partition('=')[0]} has a Quadlet key "
                                    f"of its own — use {chave}")


# systemd expands `$VAR`, so a literal dollar in HealthCmd is written `$$`
# (rule 7). One expression, shared with the test that holds it to account: the
# selftest used to rebuild it, so loosening this one — dropping the lookbehind
# and condemning the correct `$$` too — still printed "selftest: ok".
# Rule 9: every image is pinned. A tag with no `x.y` in it — `latest`, `main`, a
# bare major like `16` or `17-alpine` — is rebuilt under the same name, so the
# host runs whatever was pushed last. A digest pins the content even on such a
# tag, which is how images that publish no version stay fixed (monica, the
# Fedora toolbox). A release date (`2026-07-14d`, how DokuWiki numbers its versions) names one build too.
PINNED_TAG = re.compile(r"\d+\.\d+|^\d{4}-\d{2}-\d{2}[a-z]?$")


def floating_tag(image):
    """The tag when the image is not pinned to one build, else None."""
    if "@sha256:" in image:
        return None
    nome = image.rsplit("/", 1)[-1]
    tag = nome.partition(":")[2] or "latest"
    return None if PINNED_TAG.search(tag) else tag


BARE_DOLLAR = re.compile(r"(?<!\$)\$(?!\$)[A-Za-z{]")


def bare_image(value):
    """An `Image=` with no tag and no digest: the version is not in the repository."""
    return ":" not in value.rpartition("/")[2] and "@" not in value


def image_templates(folder):
    """{unit: template} from `[image]` in the folder's app.json."""
    ini = manifest.view(folder)
    return dict(ini.items("image")) if ini.has_section("image") else {}


def image_template_problemas(folder):
    """What is wrong with a folder's `[image]` section, as [(unit, message)]."""
    saida = []
    ini = manifest.view(folder)
    fontes = dict(ini.items("upstream")) if ini.has_section("upstream") else {}
    for unit, tpl in image_templates(folder).items():
        caminho = folder / f"{unit}.container"
        if not caminho.exists():
            saida.append((unit, "is not a unit of this folder"))
            continue
        if not valid_template(tpl):
            saida.append((unit, f"template {tpl!r} needs exactly one {{version}} (or {{version:N}})"))
        imagens = [v for k, v in directives_of(caminho) if k == "Image"]
        if not imagens or not bare_image(imagens[0]):
            saida.append((unit, "has a template but its Image= is not bare: one of them has to go"))
        fonte = fontes.get(unit, "")
        if fonte == "-" or fonte.startswith(("compose:", "registry")):
            saida.append((unit, f"follows `{fonte}` in [upstream]: only a GitHub release can fill a template"))
    return saida


def selkies_problems(texto, env_texto):
    """A desktop streamed by Selkies (its env file sets CUSTOM_USER) is the same unit in every app.

    The page needs shared memory (`ShmSize=`), a password (`Secret=...target=PASSWORD`), and the three places that
    name its port (the published container port, the health probe, the proxy label) must agree: the calibre unit
    once shipped probing 3000 while the image listens on 8080 (`CUSTOM_PORT`), and the container stayed
    `starting` for good. `# check: ignore selkies <reason>` waives it."""
    if "CUSTOM_USER=" not in env_texto or "selkies" in exemptions(texto):
        return []
    ds = directives(texto)
    c = dict(ds)
    erros = []
    if not any(k == "ShmSize" for k, _ in ds):
        erros.append("a Selkies desktop needs ShmSize= (the browser inside it crashes on the default 64 MB)")
    if not any(k == "Secret" and "target=PASSWORD" in v for k, v in ds):
        erros.append("a Selkies desktop needs `Secret=<app>-password,type=env,target=PASSWORD` (without it the page is open)")
    portas = {int(m.group(1)) for k, v in ds if k == "PublishPort" for m in [re.search(r":(\d+)(?:/\w+)?$", v)] if m}
    sonda = {int(m.group(1)) for m in re.finditer(r"127\.0\.0\.1:(\d+)", c.get("HealthCmd", ""))}
    rotulo = {int(m.group(1)) for k, v in ds if k == "Label" for m in [re.search(r"tsdproxy\.port\.web=\S*?:(\d+)/http", v)] if m}
    if portas and (sonda != portas or (rotulo and rotulo != portas)):
        erros.append(f"the published port {sorted(portas)}, the health probe {sorted(sonda)} and the proxy label "
                     f"{sorted(rotulo)} must name the same port (the image's `CUSTOM_PORT` decides it)")
    return erros


def check_container(path, folder):
    text = path.read_text()
    ds = directives(text)
    keys = {c for c, _ in ds}
    ref = f"apps/{folder.name}/{path.name}"

    check_podman_args(text, ref)

    env_ex = path.with_name(path.stem + ".env.example")
    for problema in selkies_problems(text, env_ex.read_text() if env_ex.exists() else ""):
        error("selkies", f"{ref}: {problema}")

    # Rule 9. Nothing in this repository updates on its own: AutoUpdate= is refused, and an image is
    # either pinned here (a tag or a digest) or has NO tag and a `[image]` template in app.json —
    # `qh` then pins the latest release on the host, in a drop-in, and a person moves it.
    if "AutoUpdate" in keys:
        error("rule 9", f"{ref} has AutoUpdate= — nothing in this repository updates on "
                        f"its own, pin the image and remove it")
    if "floating" not in exemptions(text):
        for key, value in ds:
            if key != "Image" or value.endswith((".build", ".image")):
                continue            # an image the folder builds itself (a `.build` file): its version is the file's own, not a registry tag
            if bare_image(value):
                if path.stem not in image_templates(folder):
                    error("rule 9", f"{ref} has an image with no tag and no `[image]` template for "
                                    f"{path.stem} in app.json — `qh` would pull `latest`")
            elif tag := floating_tag(value):
                error("rule 9", f"{ref} is on a floating tag (`{tag}`) — pin a version, "
                                f"or a digest where upstream publishes none")

    if ("Notify", "healthy") in ds and "HealthCmd" not in keys:
        error("rule 14", f"{ref} uses Notify=healthy without HealthCmd= "
                         f"(the image's own HEALTHCHECK does not count)")

    for key, value in ds:
        if key == "HealthCmd":
            if "localhost" in value:
                error("rule 13", f"{ref} uses localhost in HealthCmd "
                                 f"(resolves IPv4+IPv6; use 127.0.0.1)")
            # Podman 5.4 does not parse a JSON list that starts with "CMD": the whole string becomes the command.
            if re.match(r'\[\s*"CMD(-SHELL)?"', value):
                error("rule 23", f"{ref} has a HealthCmd list starting with CMD "
                                 f"(Podman 5.4 does not parse it; drop that item, or write CMD /bin/x)")
            # Podman splits the CMD form at every space and keeps the quotes as part of the argument.
            if value.startswith("CMD ") and re.search(r'\s"', value):
                error("rule 23", f"{ref} has a quoted argument in a CMD HealthCmd "
                                 f"(Podman keeps the quotes; write it as a list)")
            # systemd expands $VAR; a literal one needs $$.
            if BARE_DOLLAR.search(value):
                error("rule 7", f"{ref} has a bare $ in HealthCmd (escape it as $$)")

        if key == "Label":
            if "\\" in value:
                error("rule 18", f"{ref}: Label with a backslash — Quadlet drops the "
                                 f"whole line ({value[:40]}…)")
            # systemd reads % as a specifier and refuses to load the unit:
            # "Failed to resolve unit specifiers". A literal one is %%.
            if re.search(r"(?<!%)%(?!%)", value):
                error("rule 12", f"{ref}: Label with a bare % — systemd reads it as a "
                                 f"specifier and the unit will not load, escape it as "
                                 f"%% ({value[:44]}…)")
            _, _, content = value.partition("=")
            if " " in content and not (content.startswith(('"', "'"))):
                error("rule 12", f"{ref}: Label with an unquoted space, truncates at the "
                                 f"first one ({value[:40]}…)")


def check_loopback(folders):
    """Publishing on the LAN is the project's default (the access rule is what closes it): a unit that binds a port to
    loopback is an exception, and says why."""
    for folder in folders:
        for f in sorted(folder.glob("*.container")):
            text = f.read_text()
            if "loopback" in exemptions(text):
                continue
            for key, value in directives(text):
                if key == "PublishPort" and value.startswith(("127.", "[::1]")):
                    error("loopback", f"apps/{folder.name}/{f.name}: {value} is published on this host only; "
                                      "say why with `# check: ignore loopback <reason>`")


def check_keepid_user(folders):
    """`UserNS=keep-id` goes in the place of `User=`, not beside it: `qh` gives the folders of a unit with a non-root `User=`
    to that uid (a subordinate one on the host), while keep-id runs it as the host user, who then cannot write them."""
    for folder in folders:
        for f in sorted(folder.glob("*.container")):
            ds = list(directives(f.read_text()))
            user = next((v.split(":")[0] for k, v in ds if k == "User"), "0")
            if user != "0" and any(k == "UserNS" and v.startswith("keep-id") for k, v in ds):
                error("keep-id", f"apps/{folder.name}/{f.name}: User={user} beside UserNS=keep-id; drop User= "
                                 "(keep-id already runs it as that uid, on folders that stay yours)")


def check_env_tailnet(folders):
    """`qh` writes the tailnet where an example says `<your-tailnet>`; `${TAILNET}` would reach the app as it is."""
    for folder in folders:
        for f in sorted(folder.rglob("*.env.example")):
            if any("${TAILNET}" in l for l in f.read_text().splitlines() if not l.lstrip().startswith("#")):
                error("env", f"{f.relative_to(folder.parent.parent)}: ${{TAILNET}} is not replaced in an env file; write <your-tailnet>")


def check_ports(folders):
    uses = defaultdict(list)
    for folder in folders:
        for f in sorted(folder.glob("*.container")):
            text = f.read_text()
            if "ports" in exemptions(text):
                continue
            for key, value in directives(text):
                if key != "PublishPort":
                    continue
                p = published_port(value)
                if p:
                    uses[p].append(f"apps/{folder.name}/{f.name}")
    for (port, proto), where in sorted(uses.items()):
        if len(set(where)) > 1:
            error("ports", f"{port}/{proto} published by {', '.join(sorted(set(where)))}")
    return uses


def deprecated_problemas(valor):
    """What is wrong with a `[store] deprecated` reason, as a list; empty when it will do.

    It is shown to a person in the store, in a badge and a sentence: one line,
    saying what happened (archived, the image is gone, the project moved), not
    just that it is old.
    """
    v = valor.strip()
    if not v:
        return ["is empty — say why"]
    saida = []
    if len(v) > 300:
        saida.append(f"is {len(v)} characters; keep it to one short sentence (300 at most)")
    if re.search(r"[\r\n<>]", valor):
        saida.append("has a line break or a < >; it is shown as plain text, on one line")
    return saida


def env_help_problemas(texto):
    """What is wrong with the help of a `.env.example`, as [(line, message)]: the comment above a setting is what the panel's "?" shows,
    and it is written once per language, `# en: …` and `# pt: …` (a tag runs over the comment lines that follow it)."""
    saida, tags, primeira, atual = [], set(), None, None
    for n, linha in enumerate(texto.splitlines(), 1):
        if re.match(r"^#?\s*[A-Za-z_][A-Za-z0-9_]*=", linha):
            if primeira is not None and tags != {"en", "pt"}:
                faltam = " and ".join(f"`# {x}:`" for x in ("en", "pt") if x not in tags)
                saida.append((primeira, f"the help is in both languages: {faltam} is missing"))
            tags, primeira, atual = set(), None, None
        elif linha.startswith("#"):
            corpo = linha.lstrip("#").strip()
            if ENV_TYPE_LINE.match(corpo):
                continue
            m = re.match(r"^(en|pt):\s*\S", corpo)
            if m:
                tags.add(m.group(1))
            if corpo and primeira is None:
                primeira = n
        elif not linha.strip():
            tags, primeira = set(), None
    return saida


def env_type_problemas(texto):
    """What is wrong with the `# type:` hints of a `.env.example`, as [(line, message)].

    A hint belongs to the setting just below it: a known type, followed by a KEY= line before
    any blank line, and the value the example ships has to be one of that type."""
    saida, pendente = [], None
    for n, linha in enumerate(texto.splitlines(), 1):
        corpo = linha.lstrip("#").strip() if linha.startswith("#") else None
        m = ENV_TYPE_LINE.match(corpo) if corpo is not None else None
        if m:
            tipo = m.group(1).lower()
            if tipo not in ENV_TYPES:
                saida.append((n, f"unknown type {tipo!r} (one of {', '.join(ENV_TYPES)})"))
                pendente = None
            else:
                pendente = (n, tipo)
        elif re.match(r"^#?\s*[A-Za-z_][A-Za-z0-9_]*=", linha):
            if pendente:
                valor = linha.split("=", 1)[1]
                if env_value_problem(pendente[1], valor):
                    saida.append((n, f"the value {valor.strip()!r} is not a {pendente[1]}"))
            pendente = None
        elif not linha.strip():
            if pendente:
                saida.append((pendente[0], "a type hint with no setting below it"))
            pendente = None
    if pendente:
        saida.append((pendente[0], "a type hint with no setting below it"))
    return saida


def docs_problemas(valor):
    """What is wrong with `docs` (an https URL), as a list."""
    return [] if re.fullmatch(r"https://[A-Za-z0-9.-]+(/\S*)?", valor.strip()) else ["is not a plain https:// URL"]


def backup_problemas(ini):
    """What is wrong with an app.json [backup] section, as a list."""
    saida = []
    for key, valor in ini.items("backup"):
        if key not in ("mode", "exclude"):
            saida.append(f"has no key {key!r} (only `mode` and `exclude`)")
        elif key == "mode" and valor.strip() != "stop":
            saida.append("mode must be `stop`")
        elif key == "exclude":
            for p in (l.strip() for l in valor.splitlines() if l.strip()):
                if p.startswith("/") or ".." in Path(p).parts:
                    saida.append(f"exclude {p!r}: a pattern relative to the volumes, no leading / and no ..")
    return saida


def repo_problemas(valor):
    """What is wrong with `[store] repo`, as a list; empty when it will do.

    The store links the project, its issues and its releases from it, so it has to be a
    page that exists: `owner/repo` on GitHub, or a full https URL. Only needed where the
    image's own path would point somewhere else (the registry path is not always the
    repository's), which is why it is an override and not a field every service fills in.
    """
    v = valor.strip()
    if re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", v) or re.fullmatch(r"https://[A-Za-z0-9.-]+/[A-Za-z0-9._/-]+", v):
        return []
    return ["is neither `owner/repo` (GitHub) nor a full https:// URL"]


def upstream_problema(valor):
    """What is wrong with an [upstream] value, or None when it parses.

    updates.py reads four forms and nothing checked which one it got:

        -                                  nothing to compare
        registry                           the registry's tag list
        registry:<pattern>                 that list, filtered
        compose:<owner>/<repo>:<path>      the tag the app's own compose pins
        compose:<url>                      the same, for a compose off GitHub
        <owner>/<repo>                     that project's GitHub releases

    A value outside them does not raise: it compares against the wrong thing
    or against nothing, and the run reports "cannot compare" at best. The
    grammar only grew a word recently — `registry:latest` — which is when a
    stray space in it became a way to switch the mode off in silence.
    """
    if valor == "-":
        return None
    if valor.startswith("registry"):
        resto = valor[len("registry"):]
        if not resto:
            return None
        if not resto.startswith(":"):
            return "expected `registry` or `registry:<pattern>`"
        padrao = resto[1:]
        if not padrao or padrao != padrao.strip():
            return "the pattern after `registry:` is empty or padded with spaces"
        try:
            re.compile(padrao)
        except re.error as e:
            return f"the pattern after `registry:` is not a regex ({e})"
        return None
    if valor.startswith("compose:"):
        resto = valor[len("compose:"):]
        if resto.startswith(("http://", "https://")):
            return None
        if ":" not in resto:
            return "expected `compose:<owner>/<repo>:<path>` or `compose:<url>`"
        repo, path = resto.split(":", 1)
        if repo.count("/") != 1 or not all(repo.split("/")) or not path:
            return "expected `<owner>/<repo>:<path>` after `compose:`"
        return None
    if valor.count("/") != 1 or not all(valor.split("/")) or " " in valor:
        return "expected `<owner>/<repo>`, `registry`, `compose:...` or `-`"
    return None


def layout_targets(folders):
    """Every .container the layout applies to: the apps and the template."""
    return [c for f in folders for c in sorted(f.glob("*.container"))] + \
        sorted((ROOT / "_template").glob("*.container"))


def check_layout(folders):
    """Every unit in the shared layout — the blocks of qhui.LAYOUT, a blank line apart.

    A convention nobody enforces lasts until the next unit is copied from an old
    one. Reordering never changes what runs (see qhui.LAYOUT), so this is an
    error and not a warning: the fix is mechanical, `python3 check.py --format`.
    """
    for c in layout_targets(folders):
        texto = c.read_text()
        if format_unit(texto) != texto:
            error("layout", f"{c.relative_to(ROOT)} is not in the standard layout — "
                            f"run: python3 check.py --format")


def check_schema():
    """apps/app-schema.json is what `manifest.schema` builds, so the editor and `check.py` say the same."""
    f = APPS / "app-schema.json"
    if not f.is_file() or f.read_text() != manifest.schema_text(tuple(CATEGORIAS), tuple(TAGS)):
        error("manifest", f"{f.relative_to(ROOT)} is out of date — run: python3 check.py --schema")


def floor_problems(units, declarado):
    """What is wrong with the Podman floor of a service (conventions, rule 23), as a list of messages.

    The repository's minimum is 5.4.2 (`MIN_PODMAN`) and nothing declares less. The newest Quadlet key the units use is a
    release of Podman too (`QUADLET_KEY_SINCE`): above the minimum, the app.json has to SAY so with `min_podman`, at
    least that version, or the unit installs on a host that cannot read it and fails at the generator."""
    erros = []
    if declarado and parse_version(declarado) and parse_version(declarado) < parse_version(MIN_PODMAN):
        erros.append(f'"min_podman": "{declarado}" is below the repository\'s minimum, {MIN_PODMAN}: leave it out (rule 23)')
    piso, chaves = key_floor(units)
    if not piso or parse_version(piso) <= parse_version(BASELINE_PODMAN):
        return erros
    if declarado and parse_version(declarado) and parse_version(declarado) >= parse_version(piso):
        return erros
    return erros + [f"uses {', '.join(chaves)} (Podman {piso}), above the {BASELINE_PODMAN} every app needs: "
                    f'declare "min_podman": "{piso}" in app.json (rule 23)']


QUADLET_SUFFIXES = (".container", ".network", ".volume", ".image", ".build", ".pod", ".kube")
START_MARGIN = 15       # seconds: room left between the start timeout and the first probe / the end of the start period
HEALTH_KEYS = ("HealthCmd", "HealthInterval", "HealthTimeout", "HealthRetries", "HealthStartPeriod")


def unit_sections(text):
    """{section: [(key, value)]} of a unit, comments and blank lines skipped, repeated keys kept in order."""
    saida, atual = {}, None
    for linha in text.splitlines():
        linha = linha.strip()
        if not linha or linha.startswith(("#", ";")):
            continue
        if linha.startswith("[") and linha.endswith("]"):
            atual = linha[1:-1]
            saida.setdefault(atual, [])
        elif atual is not None and "=" in linha:
            k, _, v = linha.partition("=")
            saida[atual].append((k.strip(), v.strip()))
    return saida


def _seconds(valor):
    m = re.fullmatch(r"(\d+)(s|min|m)?", (valor or "").strip())
    return int(m.group(1)) * (60 if m.group(2) in ("min", "m") else 1) if m else None


def skeleton_problems(texto, nome):
    """What is wrong with the skeleton of one Quadlet file (conventions, rule 24), as a list of messages.

    The skeleton is what every unit says the same way, whatever the app: a Description, the container named after the
    unit, always restarted and wanted by the user's default target, a health block that makes systemd wait for the app
    (`Notify=healthy`) and a start timeout that outlasts the health start period. An app that cannot have one of them says why in the unit
    (`# check: ignore health <reason>`, `# check: ignore container-name <reason>`); a probe is acted on, `HealthOnFailure=kill`
    (`# check: ignore health-on-failure <reason>` for a guest that must not be cut)."""
    sec, ign = unit_sections(texto), exemptions(texto)
    stem, suffix = Path(nome).stem, Path(nome).suffix
    erros = []
    if not any(k == "Description" and v for k, v in sec.get("Unit", [])):
        erros.append("has no Description= in [Unit]: one short line saying what it is")
    if suffix != ".container":
        return erros
    c = {}
    for k, v in sec.get("Container", []):
        c.setdefault(k, v)
    srv = dict(sec.get("Service", []))
    if c.get("ContainerName") != stem and "container-name" not in ign:
        erros.append(f"ContainerName={c.get('ContainerName')} is not the unit's name ({stem}): "
                     "a name other containers resolve needs `# check: ignore container-name <reason>`")
    if srv.get("Restart") != "always":
        erros.append("[Service] has no Restart=always")
    if ("WantedBy", "default.target") not in sec.get("Install", []):
        erros.append("[Install] has no WantedBy=default.target")
    if "TimeoutStartSec" not in srv:
        erros.append("[Service] has no TimeoutStartSec=: say how long the start may take, do not leave systemd's 90 s")
    if "health" not in ign:
        faltam = (["Notify=healthy"] if c.get("Notify") != "healthy" else []) + [k + "=" for k in HEALTH_KEYS if k not in c]
        if faltam:
            erros.append(f"no complete health block, missing {', '.join(faltam)}: a service that cannot have one "
                         "says why with `# check: ignore health <reason>`")
    if "health" not in ign and "health-on-failure" not in ign and c.get("HealthCmd") and c.get("HealthOnFailure") != "kill":
        erros.append("has a health probe but no HealthOnFailure=kill: without it an app that turns unhealthy after the start keeps running "
                     "dead; with it Podman kills the container and `Restart=always` brings it back. A guest that must not be cut "
                     "says why with `# check: ignore health-on-failure <reason>`")
    hp, ts = _seconds(c.get("HealthStartPeriod")), _seconds(srv.get("TimeoutStartSec"))
    iv, to = _seconds(c.get("HealthInterval")), _seconds(c.get("HealthTimeout"))
    if hp is not None and ts is not None and ts < hp + START_MARGIN:
        erros.append(f"TimeoutStartSec={srv['TimeoutStartSec']} is not at least {START_MARGIN} s above HealthStartPeriod={c['HealthStartPeriod']}: "
                     "systemd would give up while the app is still allowed to be starting")
    if iv is not None and to is not None and ts is not None and c.get("Notify") == "healthy" and ts < iv + to + START_MARGIN:
        erros.append(f"TimeoutStartSec={srv['TimeoutStartSec']} is under HealthInterval + HealthTimeout + {START_MARGIN} s ({iv + to + START_MARGIN} s): "
                     "the first probe only runs one interval after the start, and Notify=healthy waits for it, so systemd times the start out "
                     "just before the app is reported healthy (measured on actual with 60 s / 60 s)")
    return erros


BASELINE = (("NoNewPrivileges", "true", "no-new-privileges"),
            ("DropCapability", "ALL", "drop-capability"),
            ("PidsLimit", None, "pids-limit"))


def environment_problems(texto, nome):
    """`Environment=` in a `.container`, as a list of messages: configuration lives in the app's `.env.example` (`<unit>.env.example`,
    written to `~/.config/containers/env/` and never overwritten), not in the unit. A line that needs systemd to expand a variable
    (`${TAILNET}`, which an env file would carry as text) stays, and so does one the unit waives with
    `# check: ignore environment <reason>`."""
    if Path(nome).suffix != ".container" or "environment" in exemptions(texto):
        return []
    return [f"has `Environment={v.split('=', 1)[0]}=...`: put it in {Path(nome).stem}.env.example (`EnvironmentFile=` in the unit)"
            for k, v in unit_sections(texto).get("Container", []) if k == "Environment" and "${" not in v]


def baseline_problems(texto, nome):
    """The hardening every container gets without testing (rule 20), as a list of messages: `NoNewPrivileges=true`,
    `DropCapability=ALL` (what the app needs is added back with `AddCapability=`) and a `PidsLimit=`. A unit that cannot
    take one says why next to it with `# check: ignore no-new-privileges|drop-capability|pids-limit <reason>`."""
    if Path(nome).suffix != ".container":
        return []
    ign, c = exemptions(texto), {}
    for k, v in unit_sections(texto).get("Container", []):
        c.setdefault(k, v)
    erros = []
    for chave, valor, regra in BASELINE:
        ok = c.get(chave, "").upper() == valor.upper() if valor else bool(c.get(chave))
        if not ok and regra not in ign:
            erros.append(f"has no {chave}={valor or '<n>'}: the baseline of rule 20; if the app cannot take it, "
                         f"say why with `# check: ignore {regra} <reason>`")
    return erros


def check_skeleton(folders):
    """Every Quadlet file in the standard skeleton (rule 24)."""
    for folder in folders:
        for f in sorted(folder.iterdir()):
            if f.is_file() and f.suffix in QUADLET_SUFFIXES:
                for problema in skeleton_problems(f.read_text(), f.name):
                    error("rule 24", f"apps/{folder.name}/{f.name} {problema}")
                for problema in baseline_problems(f.read_text(), f.name):
                    error("rule 20", f"apps/{folder.name}/{f.name} {problema}")
                for problema in environment_problems(f.read_text(), f.name):
                    error("rule 22", f"apps/{folder.name}/{f.name} {problema}")


def check_manifest_format(folders):
    """Every app.json in the canonical text of `manifest.dump` (one key per line, short values inline)."""
    for folder in folders:
        f = manifest.path_of(folder)
        if f.is_file() and f.read_text() != manifest.dump(manifest.load(folder)):
            error("layout", f"{f.relative_to(ROOT)} is not in the standard format — run: python3 check.py --format")


def check_shared_labels(folders):
    """A host path two units mount — the same one, or one inside the other — is `:z`.

    `:Z` is a private SELinux label: each container that starts relabels the
    path to its own categories, and the one that started before loses it.
    Measured: two containers on one folder with `:Z`, the first reads it, the
    second starts, the first gets `Permission denied`. The old media-stack mounted
    ${MEDIA_DATA_DIR} that way in nine units — only the last one up could see
    the media — and authentik and beszel shared a folder the same way. `:z` is
    the shared label; a container with SecurityLabelDisable (zerobyte, which
    reads everyone's volumes) is out of the question and skipped.
    """
    montagens = []   # (host, unit, private)
    for folder in folders:
        for c in folder.glob("*.container"):
            texto = c.read_text()
            if re.search(r"^SecurityLabelDisable=true", texto, re.M):
                continue
            for k, v in directives_of(c):
                if k != "Volume":
                    continue
                partes = v.split(":")
                host = partes[0].rstrip("/")
                if len(partes) < 2 or host.startswith(("/etc/", "%t/")) or not partes[1].startswith("/"):
                    continue
                opcoes = partes[2].split(",") if len(partes) > 2 else []
                montagens.append((host, c.stem, "Z" in opcoes))
    ditos = set()
    for i, (a, ua, za) in enumerate(montagens):
        for b, ub, zb in montagens[i + 1:]:
            if ua == ub or not (a == b or b.startswith(a + "/") or a.startswith(b + "/")):
                continue
            for host, unit, privado in ((a, ua, za), (b, ub, zb)):
                if privado and (unit, host) not in ditos:
                    ditos.add((unit, host))
                    outro = ub if unit == ua else ua
                    error("rule 16", f"{unit} mounts {host} with :Z, and {outro} mounts it too — "
                                     f"the private label locks one of them out; use :z")


def category_problems(app, category):
    """Every app has a category of the table (docs/manifest.md, "Categories"), the infrastructure too."""
    return [] if category else ['"category" is missing: one of the categories in qhui.TAXONOMIA (docs/manifest.md, "Categories")']


def check_icons():
    """Every icon qhui.ICONES names (groups, categories, kinds) has its `.i-ph-<name>` rule in the store's stylesheet."""
    css = (ROOT / "store" / "style.css").read_text()
    for nome in sorted(set(ICONES.values()) | set(ICONES_TOPO.values()) | set(ICONES_FICHA.values())):
        if f".i-ph-{nome} " not in css:
            error("icons", f"store/style.css has no .i-ph-{nome} rule (qhui.ICONES names it; Phosphor, regular weight)")


def check_manifest(folders):
    """Every Secret= has a recipe, and every .example has a known destination.

    This is what keeps install.py from stopping halfway through a service.
    """
    for folder in folders:
        ini = manifest.view(folder)
        for problema in manifest.problems(manifest.load(folder), tuple(CATEGORIAS), folder, tuple(TAGS)):
            error("manifest", f"apps/{folder.name}/app.json: {problema}")
        for problema in category_problems(folder.name, (manifest.load(folder) or {}).get("category")):
            error("manifest", f"apps/{folder.name}/app.json: {problema}")
        for problema in floor_problems(sorted(folder.glob("*.container")) + sorted(folder.glob("*.build")), (manifest.load(folder) or {}).get("min_podman")):
            error("podman", f"apps/{folder.name}: {problema}")
        recipes = set(ini["secrets"]) if ini.has_section("secrets") else set()
        declared = set()
        for f in sorted(folder.glob("*.container")):
            for key, value in directives_of(f):
                if key == "Secret":
                    declared.add(value.split(",")[0])
        # A Secret= an install option adds to the app in its drop-in (options/<key>-<value>.container.conf) is declared by the choice
        for conf in sorted((folder / "options").glob("*.container.conf")):
            for linha in conf.read_text().splitlines():
                if linha.startswith("Secret="):
                    declared.add(linha[len("Secret="):].split(",")[0])
        for unit, msg in image_template_problemas(folder):
            error("manifest", f"apps/{folder.name}: app.json [image] {unit} {msg}")
        for exemplo in sorted(folder.glob("*.env.example")):
            for n, msg in env_type_problemas(exemplo.read_text()) + env_help_problemas(exemplo.read_text()):
                error("manifest", f"apps/{folder.name}/{exemplo.name}:{n}: {msg}")
        for exemplo in sorted((folder / "options").glob("*.env.example")):
            for n, msg in env_help_problemas(exemplo.read_text()):
                error("manifest", f"apps/{folder.name}/options/{exemplo.name}:{n}: {msg}")
        for missing in sorted(declared - recipes):
            error("manifest", f"apps/{folder.name}: Secret={missing} has no recipe in "
                              f"app.json [secrets] — install.py cannot generate it")
        for extra in sorted(recipes - declared):
            warn("manifest", f"apps/{folder.name}: app.json has a recipe for {extra}, "
                             f"which no unit uses")
        # `[choices.<unit>]` and `[login.<unit>]` target one unit of a folder.
        # The suffix was validated by nobody: renaming [choices.windows] to
        # [choices.vm-windowss] left check.py at zero errors while `qh
        # windows` stopped asking VERSION and LANGUAGE — so the VM silently
        # downloaded the default edition — and `qh chromeos` stopped printing
        # the password you need to log in. install.py skips a section whose
        # suffix matches no unit, without a word. Same failure the [validate]
        # check below was written to catch.
        unidades = {f.stem for f in folder.glob("*.container")}
        for secao in ini.sections():
            prefixo, _, sufixo = secao.partition(".")
            if not sufixo or prefixo not in ("choices", "login"):
                continue
            if sufixo not in unidades:
                error("manifest", f"apps/{folder.name}: app.json [{secao}] names "
                                  f"{sufixo}, which is not a unit of this folder")
        # [upstream] keys are unit names too, and its values have a grammar
        # (see upstream_problema). Neither was validated. A key naming no unit
        # is dropped by updates.py without a word, and the image falls back to
        # guessing its GitHub repository from the image name — the very guess
        # the override exists to replace.
        for key, valor in (ini.items("upstream") if ini.has_section("upstream") else []):
            if key not in unidades:
                error("manifest", f"apps/{folder.name}: app.json [upstream] {key} "
                                  f"is not a unit of this folder")
            problema = upstream_problema(valor)
            if problema:
                error("manifest", f"apps/{folder.name}: app.json [upstream] {key} = "
                                  f"{valor} — {problema}")
        if ini.has_section("backup"):
            for problema in backup_problemas(ini):
                error("manifest", f"apps/{folder.name}: app.json [backup] {problema}")
        # What the app store shows about the service: category, links, the discontinued reason, the
        # Podman floor. The view builds this section from app.json, so a key here is always a known one.
        if ini.has_section("store"):
            for key, valor in ini.items("store"):
                for problema in (repo_problemas(valor) if key == "repo"
                                 else docs_problemas(valor) if key == "docs"
                                 else [] if key == "group" and valor.strip() in CATEGORIAS
                                 else [f"is not one of: {', '.join(CATEGORIAS)}"] if key == "group"
                                 else [] if key == "min_podman" and re.fullmatch(r"\d+\.\d+(\.\d+)?", valor.strip())
                                 else ["is not a version like 6.1"] if key == "min_podman"
                                 else [] if key == "requires_https"
                                 else deprecated_problemas(valor)):
                    error("manifest", f"apps/{folder.name}: app.json [store] {key} {problema}")
        # widgets: a type the store knows how to read, and a unit that is in this folder
        for w in (manifest.load(folder).get("widgets") or []) if isinstance(manifest.load(folder).get("widgets"), list) else []:
            if not isinstance(w, dict):
                continue
            if w.get("type") not in svcwidgets.TYPES:
                error("manifest", f"apps/{folder.name}: widget type {w.get('type')!r} is not one of: {', '.join(svcwidgets.TYPES)}")
            if w.get("unit") and not (folder / f"{w['unit']}.container").is_file():
                error("manifest", f"apps/{folder.name}: widget unit {w['unit']!r} is not a .container in the folder")
        # [vars]: every ${VAR} a Volume= of this folder names needs a default
        # here, because it is what the install offers when it asks — and a
        # variable left unset turns `${MEDIA_DATA_DIR}/downloads` into
        # `/downloads`, which is how downtify failed to start.
        usadas = set()
        for c in folder.glob("*.container"):
            for k, v in directives_of(c):
                if k == "Volume":
                    usadas |= set(re.findall(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}", v.split(":")[0]))
        declaradas = set(ini["vars"]) if ini.has_section("vars") else set()
        for nome in sorted(usadas - {d.upper() for d in declaradas} - declaradas):
            error("manifest", f"apps/{folder.name}: Volume= uses ${{{nome}}} with no default "
                              f"in app.json [vars] — the install has nothing to offer")
        for nome in sorted(declaradas - usadas - {u.lower() for u in usadas}):
            warn("manifest", f"apps/{folder.name}: app.json [vars] {nome} is used by no Volume=")
        # [login] names the secret the install prints as the credentials, in
        # either shape (`password` next to a literal user, or `credentials`
        # holding `user:password`). A typo here is silent — the footer would
        # just skip the block.
        for secao in [s for s in ini.sections() if s == "login" or s.startswith("login.")]:
            # install.py reads `password` (with or without `user`) or
            # `credentials`. A section with neither is printed by nobody, and
            # that went unseen: koffan's password-only form was once in this
            # state, and the install showed no password at all.
            if not (ini.has_option(secao, "password") or ini.has_option(secao, "credentials")):
                error("manifest", f"apps/{folder.name}: app.json [{secao}] has neither "
                                  f"`password` nor `credentials` — install.py prints nothing")
            for key in ("password", "credentials"):
                name = ini.get(secao, key, fallback=None)
                if name and name not in declared:
                    error("manifest", f"apps/{folder.name}: app.json [{secao}] {key} = "
                                      f"{name}, which no unit declares as a Secret=")
        # [validate] keys are secret names too. A typo there is worse than no
        # check at all: the install prints nothing, and you believe the value
        # was verified when it was never looked at.
        for key in (ini["validate"] if ini.has_section("validate") else ()):
            if key not in declared:
                error("manifest", f"apps/{folder.name}: app.json [validate] {key} "
                                  f"is not a Secret= any unit declares")
            # `shell` is the only form install.py runs. Any other word makes the
            # check silently do nothing, which is worse than having none: the
            # install prints no warning and you believe the value was verified.
            elif not ini.get("validate", key, fallback="").startswith("shell "):
                error("manifest", f"apps/{folder.name}: app.json [validate] {key} "
                                  f"must start with `shell ` — install.py runs nothing else")
            # Only a `manual` secret is ever typed, and typing is the only moment
            # there is a value to check. A recipe that generates its own has
            # nothing to validate, so the entry would never fire.
            elif not ini.get("secrets", key, fallback="").startswith("manual"):
                error("manifest", f"apps/{folder.name}: app.json [validate] {key} "
                                  f"needs a `manual` recipe in [secrets] — a generated "
                                  f"secret is never checked")
        # `expires` names a secret the store warns about and offers to replace. Only a typed one can be
        # replaced from a form (a generated secret has no expiry to speak of), and a typo would warn about nothing.
        for key in (manifest.load(folder).get("expires") or {}):
            if key not in declared:
                error("manifest", f"apps/{folder.name}: app.json expires.{key} is not a Secret= any unit declares")
            elif not ini.get("secrets", key, fallback="").startswith("manual"):
                error("manifest", f"apps/{folder.name}: app.json expires.{key} needs a `manual` recipe in "
                                  f"[secrets] — only a typed secret is replaced by hand")


# O rótulo que pode aparecer imediatamente antes de `.ts.net`. Vazio inclusive:
# a documentação mostra `my-app..ts.net` de propósito, pra explicar o que
# acontece quando ${TAILNET} não está definida.
TAILNET_PLACEHOLDERS = {"", "${TAILNET}", "<tailnet>", "<your-tailnet>", "your-tailnet"}

# The label before `.ts.net`, which is the tailnet's name. One expression, used
# by the check and by the test that holds it to account. The selftest used to
# rebuild it instead, so loosening this one — dropping `{}` from the class, and
# with it `${TAILNET}` as a recognised placeholder — still printed "ok" while
# the guard on the repository's most emphatic rule quietly stopped guarding.
TAILNET_NAME = re.compile(r"([A-Za-z0-9_${}<>-]*)\.ts\.net")


def check_tailnet():
    """No real tailnet name anywhere: the repository is public.

    It leaked once from a block showing install.py's output — which looks like
    a log rather than configuration, and so escaped review. This checks every
    text file, not just the units.
    """
    skip = {".git", "__pycache__", "volumes", "secrets"}
    for f in sorted(ROOT.rglob("*")):
        if not f.is_file() or any(p in skip for p in f.parts):
            continue
        try:
            text = f.read_text()
        except (UnicodeDecodeError, OSError):
            continue
        lines = text.split("\n")
        for m in TAILNET_NAME.finditer(text):
            if m.group(1) not in TAILNET_PLACEHOLDERS:
                line = text[: m.start()].count("\n") + 1
                if "check: ignore tailnet" in lines[line - 1]:
                    continue
                error("tailnet", f"{f.relative_to(ROOT)}:{line} carries a real "
                                 f"tailnet name (`{m.group(1)}`) — the repository is "
                                 f"public; use ${{TAILNET}} or <your-tailnet>")


def check_socket_label():
    """A unit that mounts Podman's socket has to say how SELinux should see it.

    `:z` labels the file, but the process stays `container_t`, which the policy
    does not let talk to the runtime. The service then starts, passes its health
    check, and sees no containers — the worst shape a failure can take, and one
    that only appears on some distributions.
    """
    for f in sorted(f for f in APPS.glob("*/*.container") if not instances.is_instance(f.parent)):
        text = f.read_text()
        monta = any(k == "Volume" and "podman.sock" in v for k, v in directives(text))
        if not monta:
            continue
        if not any(k.startswith("SecurityLabel") for k, _ in directives(text)):
            error("rule 16", f"{f.relative_to(ROOT)} mounts podman.sock without a "
                             f"SecurityLabel — on SELinux it starts healthy and sees "
                             f"nothing; use SecurityLabelType=container_runtime_t")


def check_config_sources():
    """A [config] line whose source is missing is a step that never runs.

    install.py skips it without a word, and the service starts with no
    configuration — caddy did, and only the container's own error said so.
    """
    for pasta in sorted(p for p in APPS.iterdir() if p.is_dir() and not instances.is_instance(p)):
        cp = manifest.view(pasta)
        for secao in ("config", "managed"):
            if not cp.has_section(secao):
                continue
            for origem, _ in cp.items(secao):
                if not (pasta / origem).exists():
                    error("config", f"apps/{pasta.name}/app.json: \"{secao}\" names "
                                    f"`{origem}`, which does not exist")


def check_counts(folders):
    """The counts the READMEs open with, against what the folder actually holds.

    They are prose, so nothing breaks when they drift — the number just quietly
    becomes a lie, and the next person to add a service does not think to look.
    Both languages carry the same two claims, so both are checked.
    """
    conts = sorted(f for f in ROOT.glob("apps/*/*.container") if not instances.is_instance(f.parent))     # an instance is a copy, not a unit of the repository
    notify = [u for u in conts if "Notify=healthy" in u.read_text()]
    esperado = {
        "README.md": [
            (rf"{len(folders)} self-hosted services", "the service count"),
            (rf"{len(notify)} of the {len(conts)} units use it", "the Notify=healthy count"),
        ],
        "docs/pt-BR/README.md": [
            (rf"{len(folders)} serviços self-hosted", "the service count"),
            (rf"{len(notify)} das {len(conts)} units usam", "the Notify=healthy count"),
        ],
        # The same claim, in the comment explaining why bootstrap refuses
        # podman 4.x. It was not checked and it was the one that drifted:
        # it still said 80 of 88 when the repository had reached 102 of 110.
        "bootstrap.sh": [
            (rf"{len(notify)} of the {len(conts)} units use it", "the Notify=healthy count"),
        ],
    }
    for arquivo, checagens in esperado.items():
        texto = (ROOT / arquivo).read_text()
        for frase, oque in checagens:
            if frase not in texto:
                error("counts", f"{arquivo}: {oque} is stale — it should read "
                                f"\u201c{frase}\u201d")


README_TABLES = (("en", ROOT / "README.md"), ("pt", ROOT / "docs" / "pt-BR" / "README.md"))


def regenerated_readmes(folders):
    """{path: new text} of the READMEs whose services table differs from what app.json says.

    The table is the shop window — a logo, a name, one line, in both languages — and it is generated
    from `apps/*/app.json`, between two markers, so it cannot list an app twice or forget one."""
    apps = []
    for pasta in folders:
        m = manifest.load(pasta)
        logo = manifest.icon_file(pasta)
        if m.get("title") and logo and isinstance(m.get("short_desc"), dict):
            apps.append((pasta.name, m, logo))
    if len(apps) != len(folders):
        error("table", f"only {len(apps)} of {len(folders)} apps have a title, a short_desc and a logo: "
                       f"the services table would lose the rest")
        return {}
    saida = {}
    for lang, path in README_TABLES:
        atual = path.read_text()
        novo = manifest.splice(atual, manifest.services_table(apps, lang))
        if novo is None:
            error("table", f"{path.relative_to(ROOT)} has no `{manifest.TABLE_BEGIN[:20]}…` markers around the services table")
        elif novo != atual:
            saida[path] = novo
    return saida


def check_table(folders):
    for path in regenerated_readmes(folders):
        error("table", f"{path.relative_to(ROOT)}: the services table is out of date — "
                       f"regenerate it with `python3 check.py --readme`")


HARDENING = ROOT / "docs" / "hardening.md"
LINHA_HARD = re.compile(r"^\| `([a-z0-9.-]+)` \| (yes|no) \| (.+?) \|$")


def hardening_state(path):
    """(ReadOnly, capabilities) as the unit declares them, in the table's words."""
    t = path.read_text()
    def g(k):
        return re.findall(rf"^{k}=(\S+)", t, re.M)
    ro = "yes" if g("ReadOnly") and g("ReadOnly")[0].lower() == "true" else "no"
    drop, add = g("DropCapability"), sorted({a.lower() for a in g("AddCapability")})
    if drop and drop[0].lower() == "all":
        caps = (f"{len(add)} (" + ", ".join(f"`{a}`" for a in add) + ")") if add else "**none**"
    else:
        caps = "podman default" + (f" + {len(add)} add" if add else "")
    user, userns = g("User"), g("UserNS")
    if user:
        caps += f" + `User={user[0]}`"
    elif userns:
        caps += f" + `UserNS={userns[0]}`"
    return ro, caps


def check_hardening(folders):
    """docs/hardening.md's measured state, against the units it describes.

    The table is the expensive half of the repository: every row cost a test of
    what an image tolerates. It lived outside version control and drifted —
    radicale read `podman default` while its unit dropped all and added four,
    and fourteen containers had no row at all. Both are the kind of thing only a
    check finds, because nobody reads a 110-row table top to bottom.
    """
    if not HARDENING.exists():
        error("hardening", "docs/hardening.md is missing — the measured state lives there")
        return
    linhas = {}
    for n, line in enumerate(HARDENING.read_text().splitlines(), 1):
        m = LINHA_HARD.match(line)
        if m:
            linhas[m.group(1)] = (n, m.group(2), m.group(3))
    units = {c.stem: c for f in folders for c in f.glob("*.container")}
    for nome in sorted(set(units) - set(linhas)):
        error("hardening", f"{nome} has no row in docs/hardening.md")
    for nome in sorted(set(linhas) - set(units)):
        error("hardening", f"docs/hardening.md has a row for {nome}, which is not a unit")
    for nome, (n, ro, caps) in sorted(linhas.items()):
        if nome not in units:
            continue
        real_ro, real_caps = hardening_state(units[nome])
        if (ro, caps) != (real_ro, real_caps):
            error("hardening", f"docs/hardening.md:{n}: {nome} reads `{ro} | {caps}`, "
                               f"the unit says `{real_ro} | {real_caps}`")


# --------------------------------------------------------------------------
# selftest
# --------------------------------------------------------------------------

def selftest():
    # [store] repo: owner/repo on GitHub, or a full https URL
    assert repo_problemas("netbootxyz/netboot.xyz") == [] and repo_problemas("https://codeberg.org/o/r") == []
    assert repo_problemas("") and repo_problemas("not a repo") and repo_problemas("http://github.com/o/r") and repo_problemas("a/b/c")

    # a sidecar nothing pulls up is loose, unless an install option names it (the chosen value's drop-in pulls it up)
    _t = {"app": "[Unit]\nDescription=a\n", "app-db": "[Unit]\nDescription=db\n", "app-cache": "[Unit]\nDescription=c\nRequires=app-db.service\n"}
    assert sidecars_soltos(_t, "app") == ["app-cache"], "app-db is named by app-cache's Requires=; app-cache by nothing"
    assert sidecars_soltos(_t, "app", {"app-cache"}) == [] and sidecars_soltos(_t, "app", {"app-cache", "app-db"}) == []
    assert sidecars_soltos({**_t, "app": "[Unit]\nRequires=app-db.service app-cache.service\n"}, "app") == [], "named by the main unit: pulled up"

    # options/: named after a real option and value, each file the shape of its kind
    import tempfile as _tf
    with _tf.TemporaryDirectory() as _d:
        _o = Path(_d, "options")
        _o.mkdir()
        _m = {"options": {"mode": {"question": "q", "default": "a", "values": {"a": {"label": "A"}, "ext": {"label": "E"}}}}}
        (_o / "mode-ext.env.example").write_text("# why\nHOST=db\nPORT=5\n")
        (_o / "mode-ext.container.conf").write_text("# why\n[Container]\nNotify=false\n\n[Service]\nExecStartPost=/x\n")
        assert options_problemas(_d, _m) == [], options_problemas(_d, _m)
        (_o / "mode-typo.env.example").write_text("A=1\n")
        (_o / "mode-ext.txt").write_text("x")
        (_o / "mode-a.env.example").write_text("not a variable line\n")
        (_o / "mode-a.container.conf").write_text("Notify=false\n")
        (_o / "mode-ext.container.conf").write_text("[Install]\nWantedBy=x\n")
        ps = options_problemas(_d, _m)
        assert any("mode-typo" in x and "no option value" in x for x in ps) and any("mode-ext.txt" in x for x in ps)
        assert any("mode-a.env.example:1" in x for x in ps) and any("mode-a.container.conf:1" in x for x in ps) and any("[Install]" in x for x in ps), ps

    # choices/: the other variables an answer sets
    import tempfile as _tf
    with _tf.TemporaryDirectory() as _t:
        _c = Path(_t) / "choices"; _c.mkdir()
        _m = {"choices": {"LANGUAGE": {"question": "q", "options": ["English", "Portuguese"]}}}
        (_c / "LANGUAGE-Portuguese.env.example").write_text("REGION=pt-BR\n")
        assert choices_problemas(_t, _m) == [], choices_problemas(_t, _m)
        (_c / "LANGUAGE-Klingon.env.example").write_text("REGION=x\n")
        (_c / "LANGUAGE-English.env.example").write_text("not a line\n")
        assert len(choices_problemas(_t, _m)) == 2
    # .env.example help in both languages
    assert env_help_problemas("# en: Zone.\n# pt: Fuso.\nTZ=UTC\n") == [] and env_help_problemas("TZ=UTC\n") == []
    assert env_help_problemas("# Zone.\nTZ=UTC\n") and env_help_problemas("# en: Zone.\nTZ=UTC\n") and env_help_problemas("# pt: Fuso.\nTZ=UTC\n")
    assert env_help_problemas("# en: Zone.\n# more\n# pt: Fuso.\n# mais\n# type: number\nTZ=1\n") == []
    # .env.example type hints
    assert env_type_problemas("# CPU\n# type: number\nCORES=2\n") == []
    assert env_type_problemas("# type: number\nRAM=4G\n") and env_type_problemas("# type: nope\nX=1\n")
    assert env_type_problemas("# type: bool\n\nX=1\n"), "a hint must sit right above its setting"
    assert env_type_problemas("# type: bool\n# X=Y\n") == [], "an optional (commented) setting carries one too"

    # [backup]: mode and exclude only; exclude is relative
    import configparser as _cp
    _i = _cp.ConfigParser(interpolation=None); _i.read_string("[backup]\nmode = stop\nexclude =\n    upload/thumbs\n")
    assert backup_problemas(_i) == []
    _i.read_string("[backup]\nexclude =\n    /abs\n    a/../b\nfoo = 1\n")
    assert len(backup_problemas(_i)) == 3

    # rule 24: the skeleton of a unit
    ok = ("[Unit]\nDescription=x\n\n[Container]\nImage=x\nContainerName=a\nHealthCmd=CMD true\nHealthInterval=30s\nHealthTimeout=5s\n"
          "HealthRetries=3\nHealthStartPeriod=20s\nHealthOnFailure=kill\nNotify=healthy\n\n[Service]\nRestart=always\nTimeoutStartSec=60\n\n[Install]\nWantedBy=default.target\n")
    assert skeleton_problems(ok, "a.container") == [], skeleton_problems(ok, "a.container")
    assert skeleton_problems("[Network]\nNetworkName=n\n", "n.network") and not skeleton_problems("[Unit]\nDescription=n\n\n[Network]\nNetworkName=n\n", "n.network")
    for ruim, trecho in ((ok.replace("Description=x\n", ""), "Description"), (ok.replace("ContainerName=a", "ContainerName=b"), "ContainerName"),
                         (ok.replace("Restart=always", "Restart=on-failure"), "Restart=always"), (ok.replace("WantedBy=default.target", "WantedBy=multi-user.target"), "WantedBy"),
                         (ok.replace("TimeoutStartSec=60\n", ""), "TimeoutStartSec"), (ok.replace("HealthTimeout=5s\n", ""), "HealthTimeout"),
                         (ok.replace("Notify=healthy\n", ""), "Notify=healthy"), (ok.replace("HealthInterval=30s", "HealthInterval=10s").replace("HealthTimeout=5s", "HealthTimeout=2s").replace("HealthStartPeriod=20s", "HealthStartPeriod=40s").replace("TimeoutStartSec=60", "TimeoutStartSec=50"), "above HealthStartPeriod")):
        achado = skeleton_problems(ruim, "a.container")
        assert len(achado) == 1 and trecho in achado[0], (trecho, achado)
    assert skeleton_problems(ok.replace("ContainerName=a", "# check: ignore container-name other containers resolve it\nContainerName=b"), "a.container") == []
    sem_saude = ok.replace("Notify=healthy\n", "").replace("HealthCmd=CMD true\n", "")
    assert environment_problems("[Container]\nEnvironment=A=1\n", "a.container") and environment_problems("[Container]\nEnvironment=A=1\n", "a.network") == []
    assert environment_problems("[Container]\nEnvironment=A=https://x.${TAILNET}.ts.net\n", "a.container") == [], "systemd's own expansion stays inline"
    assert environment_problems("# check: ignore environment why\n[Container]\nEnvironment=A=1\n", "a.container") == []
    base = "[Container]\nNoNewPrivileges=true\nDropCapability=ALL\nPidsLimit=256\n"
    _sk = "[Container]\nImage=lscr.io/linuxserver/x\nPublishPort=8300:8080\nSecret=x-password,type=env,target=PASSWORD\nShmSize=1g\nHealthCmd=CMD-SHELL curl -s http://127.0.0.1:8080/\nLabel=tsdproxy.port.web=443/https:8080/http\n"
    assert selkies_problems(_sk, "CUSTOM_USER=admin\n") == [] and selkies_problems(_sk, "") == [], "only a unit whose env sets CUSTOM_USER is a Selkies desktop"
    assert selkies_problems(_sk.replace("127.0.0.1:8080", "127.0.0.1:3000"), "CUSTOM_USER=a\n"), "the probe must name the published port"
    assert selkies_problems(_sk.replace("https:8080", "https:3000"), "CUSTOM_USER=a\n"), "the proxy label must name it too"
    assert selkies_problems(_sk.replace("ShmSize=1g\n", ""), "CUSTOM_USER=a\n") and selkies_problems(_sk.replace("target=PASSWORD", "target=X"), "CUSTOM_USER=a\n")
    assert selkies_problems("# check: ignore selkies it is a test\n" + _sk.replace("ShmSize=1g\n", ""), "CUSTOM_USER=a\n") == []
    assert baseline_problems(base, "a.container") == []
    assert len(baseline_problems("[Container]\nImage=x\n", "a.container")) == 3
    assert len(baseline_problems(base.replace("DropCapability=ALL\n", ""), "a.container")) == 1
    assert baseline_problems("# check: ignore drop-capability needs root\n" + base.replace("DropCapability=ALL\n", ""), "a.container") == []
    sem_acao = ok.replace("HealthOnFailure=kill\n", "")
    assert any("HealthOnFailure=kill" in e for e in skeleton_problems(sem_acao, "a.container")), "a probe nobody acts on is an error"
    assert skeleton_problems("# check: ignore health-on-failure a guest\n" + sem_acao, "a.container") == [], "and a stated exemption waives it"
    assert skeleton_problems("# check: ignore health a shell\n" + sem_saude, "a.container") == [], "a stated exemption waives only the health block"
    assert skeleton_problems(ok.replace("TimeoutStartSec=60\n", "TimeoutStartSec=3min\n").replace("HealthStartPeriod=20s", "HealthStartPeriod=1min"), "a.container") == []
    assert skeleton_problems(ok.replace("TimeoutStartSec=60", "TimeoutStartSec=50"), "a.container") == [], "interval 30 + timeout 5 + 15: exactly enough"
    slow = ok.replace("HealthInterval=30s", "HealthInterval=60s").replace("HealthTimeout=5s", "HealthTimeout=10s")
    achado = skeleton_problems(slow.replace("TimeoutStartSec=60", "TimeoutStartSec=60"), "a.container")
    assert len(achado) == 1 and "first probe" in achado[0], achado
    assert skeleton_problems(slow.replace("TimeoutStartSec=60", "TimeoutStartSec=85"), "a.container") == []
    assert skeleton_problems(ok.replace("TimeoutStartSec=60", "TimeoutStartSec=45"), "a.container") != [], "under interval + timeout + 15"

    # rule 23: the minimum is 5.4.2 and nothing declares less; a key newer than it needs min_podman at least that high
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        antigo, novo, so_umask = (Path(tmp, n) for n in ("a.container", "b.container", "c.container"))
        antigo.write_text("[Container]\nImage=x\nNetworkAlias=a\nPidsLimit=1\n")          # old keys: the minimum already has them
        novo.write_text("[Container]\nImage=x\nUmask=0027\nImageVolume=ignore\n")       # 6.2 and 6.1
        so_umask.write_text("[Container]\nImage=x\nImageVolume=ignore\n")
        assert floor_problems([antigo], None) == [] and floor_problems([], None) == [] and floor_problems([antigo], "5.4.2") == []
        achado = floor_problems([novo], None)
        assert len(achado) == 1 and "Umask" in achado[0] and '"min_podman": "6.2"' in achado[0], achado
        assert floor_problems([novo], "6.1") != [], "declaring less than the newest key is not enough"
        assert floor_problems([novo], "6.2") == [] and floor_problems([novo], "6.2.1") == []
        assert floor_problems([so_umask], "6.1") == [] and floor_problems([so_umask], "5.4.2") != []
        baixo = floor_problems([antigo], "5.3")
        assert len(baixo) == 1 and "below the repository's minimum" in baixo[0], baixo
    for app_dir in sorted(APPS.iterdir()):
        if app_dir.is_dir():
            assert not floor_problems(sorted(app_dir.glob("*.container")), (manifest.load(app_dir) or {}).get("min_podman")), app_dir.name

    # [store] min_podman: a version like 6.1
    assert re.fullmatch(r"\d+\.\d+(\.\d+)?", "6.1") and not re.fullmatch(r"\d+\.\d+(\.\d+)?", "five")

    # the generator's stderr: an error names the unit, a warning is kept apart
    e, w = quadlet_problemas('quadlet-generator[1]: Warning: a.container specifies the image "x" which not fully\n'
                             'quadlet-generator[1]: converting "a.container": unsupported key \'Foo\' in group \'Container\' in /t/a.container\n'
                             'quadlet-generator[1]: converting "b.container": requested Quadlet unit missing.network was not found\n'
                             'quadlet-generator[1]: processing encountered some errors\n', {"a.container": 1, "b.container": 1})
    assert [x[0] for x in e] == ["a.container", "b.container"] and "unsupported key" in e[0][1], e
    assert [x[0] for x in w] == ["a.container"], w
    assert quadlet_problemas("Loading source drop-in file x\n", {}) == ([], [])
    # and the real generator, when this machine has one: it must refuse a key it does not know
    if quadlet_generator()[0] and quadlet_generator()[1] >= QUADLET_MIN:
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            pasta = Path(t, "app")
            pasta.mkdir()
            (pasta / "app.container").write_text("[Container]\nImage=docker.io/x/y:1\nFoo=bar\n")
            (pasta / "app2.container").write_text("[Container]\nImage=docker.io/x/y:1\nNetwork=missing.network\n")
            antes = len(errors)
            check_quadlet([pasta])
            novos = errors[antes:]
            del errors[antes:]
            assert any("app.container" in x and "unsupported key 'Foo'" in x for x in novos), novos
            assert any("app2.container" in x and "missing.network" in x for x in novos), novos

    # [store] deprecated: one plain line that says why
    assert deprecated_problemas("Archived upstream on 2026-03-01; no release since 1.4.2.") == []
    assert deprecated_problemas("   ") == ["is empty — say why"]
    assert deprecated_problemas("x" * 301)[0].startswith("is 301 characters")
    assert deprecated_problemas("two\nlines") and deprecated_problemas("a <b>bold</b> claim")

    # rule 9: a version or a digest pins the image; anything else floats
    assert floating_tag("docker.io/library/postgres:16") == "16"
    assert floating_tag("docker.io/dokuwiki/dokuwiki:2026-07-14d") is None
    assert floating_tag("docker.io/library/postgres:17-alpine") == "17-alpine"
    assert floating_tag("ghcr.io/gethomepage/homepage:latest") == "latest"
    assert floating_tag("ghcr.io/x/y") == "latest", "no tag at all is latest"
    assert floating_tag("localhost:5000/y") == "latest", "a registry port is not a tag"
    assert floating_tag("docker.io/library/postgres:16.15") is None
    assert floating_tag("lscr.io/linuxserver/sabnzbd:version-5.1.3") is None
    assert floating_tag("ghcr.io/monicahq/monica:main-apache@sha256:" + "a" * 64) is None
    assert floating_tag("quay.io/toolbx/arch-toolbox@sha256:" + "b" * 64) is None
    assert floating_tag("docker.io/jeankhawand/anki-sync-server:26.08-distroless") is None

    # directives() and published_port() live in qhui.py now, tested there —
    # one parser for the three tools, so a change cannot land in one of them.

    # $$ is the correct escape; a bare $ is the silent defect of rule 7
    bad = BARE_DOLLAR
    assert bad.search("test $$(date)") is None
    assert bad.search("echo $VAR") is not None
    assert bad.search("price is R$ 5") is None, "a lone dollar sign is not expansion"
    # The correct escape itself, which nothing asserted: `$$(date)` above does
    # not reach the lookbehind, because `(` is outside the character class. So
    # dropping `(?<!\$)` left the selftest green while every properly escaped
    # unit became an error — a check that condemns the fix it asks for.
    assert bad.search("echo $$VAR") is None, "the escape rule 7 asks for is not a defect"
    assert bad.search("test $${HOME}") is None, "the braced form escapes the same way"

    # the hardening table's two columns, in the words docs/hardening.md uses
    import tempfile as _tf
    with _tf.TemporaryDirectory() as d:
        u = Path(d) / "x.container"
        u.write_text("[Container]\nReadOnly=true\nDropCapability=ALL\n")
        assert hardening_state(u) == ("yes", "**none**")
        u.write_text("[Container]\nDropCapability=all\nAddCapability=CHOWN\n"
                     "AddCapability=setuid\nUser=999\n")
        assert hardening_state(u) == ("no", "2 (`chown`, `setuid`) + `User=999`")
        u.write_text("[Container]\nUserNS=keep-id\n")
        assert hardening_state(u) == ("no", "podman default + `UserNS=keep-id`"), \
            "keep-id is not hardening, but it does decide the owner"

    assert LINHA_HARD.match("| `wud` | yes | **none** |").groups() == ("wud", "yes", "**none**")
    assert LINHA_HARD.match("| Container | `ReadOnly` | Capabilities |") is None, \
        "the header is not a row"

    # PodmanArgs: the three spellings of a space, and the flag with a key of its own
    def pa(valor):
        errors.clear()
        check_podman_args(f"PodmanArgs={valor}\n", "u")
        saida = list(errors)
        errors.clear()
        return saida

    assert pa('--foo="a b"') == [], "quoting is the spelling that survives"
    assert pa("--privileged") == [], "a flag with no Quadlet key is what PodmanArgs is for"
    assert "splits" in pa("--foo=a b")[0], "unquoted, systemd makes it two arguments"
    assert "drops" in pa(r"--foo=a\ b")[0], "backslash-escaped, Quadlet emits nothing"
    assert "PidsLimit" in pa("--pids-limit=50")[0]
    assert "ShmSize" in pa("--shm-size=512m")[0]
    assert "DropCapability" in pa("--cap-drop=NET_RAW")[0]
    assert pa("--device-cgroup-rule=c 226:* rwm"), "the defect chromeos shipped with"

    # o guarda de tailnet: pega nome real, aceita os placeholders
    lab = TAILNET_NAME.findall
    assert lab("https://traccar.some-real-name.ts.net") == ["some-real-name"]  # check: ignore tailnet
    assert lab("https://memos.${TAILNET}.ts.net") == ["${TAILNET}"]
    assert lab("https://x.<your-tailnet>.ts.net") == ["<your-tailnet>"]
    assert lab("https://my-app..ts.net") == [""], "TAILNET vazia é exemplo da doc"
    assert all(x in TAILNET_PLACEHOLDERS for x in
               lab("https://a.${TAILNET}.ts.net https://b.<tailnet>.ts.net"))
    assert "some-real-name" not in TAILNET_PLACEHOLDERS  # check: ignore tailnet

    # [upstream]: the four forms updates.py reads, and the ways a value looks
    # right and means nothing. Calling upstream_problema rather than restating
    # the grammar, so loosening the shipped one fails here.
    for bom in ("-", "registry", "registry:latest", r"registry:^1\.2\..*$",
                "compose:immich-app/immich:docker/docker-compose.yml",
                "compose:https://goauthentik.io/docker-compose.yml",
                "karakeep-app/karakeep"):
        assert upstream_problema(bom) is None, bom
    for ruim in ("registry: latest", "registry latest", "registry:", "registry:[",
                 "compose:immich-app/immich", "compose:immich:docker/x.yml",
                 "compose:", "karakeep", "karakeep/app/karakeep", ""):
        assert upstream_problema(ruim), ruim

    # the category: one of the table, required
    _m = {"title": "X", "short_desc": {"en": "a", "pt": "b"}, "description": {"en": "a", "pt": "b"}}
    assert any("category" in x for x in manifest.problems({**_m, "category": "Productivity"}, tuple(CATEGORIAS))), "the old flat names are refused"
    assert not any("category" in x for x in manifest.problems({**_m, "category": "Wikis"}, tuple(CATEGORIAS))) and category_problems("wikijs", "Wikis") == []
    assert category_problems("wikijs", None) and category_problems("wikijs", ""), "an app with no category fails"
    assert category_problems("postfix", None) and category_problems("postfix", "Mail Transfer Agents") == [], "the infrastructure has a category like any other"
    assert all(c in CATEGORIAS for c in ("Wikis", "Proxy", "Games")) and "Tools" not in CATEGORIAS
    print("selftest: ok")


# --------------------------------------------------------------------------

QUADLET_GERADORES = ("/usr/libexec/podman/quadlet", "/usr/lib/podman/quadlet", "/usr/local/libexec/podman/quadlet")
QUADLET_MIN = (5, 4)             # the repository's minimum Podman (rule 23): its generator is the one that counts


def quadlet_generator():
    """(path, (major, minor)) of Podman's Quadlet generator, or (None, None) when this machine has none."""
    import shutil
    import subprocess
    for c in (*QUADLET_GERADORES, shutil.which("quadlet") or ""):
        if c and Path(c).is_file():
            try:
                r = subprocess.run([c, "--version"], capture_output=True, text=True, timeout=20)
            except (OSError, subprocess.TimeoutExpired):
                continue
            m = re.search(r"(\d+)\.(\d+)", r.stdout + r.stderr)
            return c, (int(m.group(1)), int(m.group(2))) if m else None
    return None, None


def quadlet_problemas(stderr, donos):
    """([(unit, message)], [(unit, warning)]) from the generator's stderr.

    An error reads `converting "x.container": unsupported key 'Foo' in group 'Container'`; a warning
    `Warning: x.container specifies the image ...`. `donos` maps a unit's file name to its folder."""
    erros, avisos = [], []
    for linha in stderr.splitlines():
        m = re.search(r'converting "([^"]+)": (.+)$', linha)
        if m:
            erros.append((m.group(1), m.group(2)))
            continue
        m = re.search(r"Warning: (\S+) (.+)$", linha)
        if m and m.group(1) in donos:
            avisos.append((m.group(1), m.group(2)))
    return erros, avisos


def check_sandboxes(exigido=False):
    """The kits of `sandboxes/`: the pins (rule 9: an exact tag and an exact agent version, and the Containerfile builds that pair), and
    the units a sandbox of each kit gets. Those are written by `sandbox.py` at create time, not kept in the repository, so they are
    rendered here and held to the same floor as an app's: the skeleton of rule 24 (with the one exception a microVM forces, no health
    probe, said in the unit), no inline `Environment=`, no `AutoUpdate=`, and the generator of Podman has to take them."""
    import subprocess
    import tempfile
    import sandbox
    for kit in sandbox.kits():
        for e in sandbox.validate_kit(sandbox.KITS / kit):
            error("sandbox", e)
        try:
            d = sandbox.load_kit(kit)
        except ValueError:
            continue
        exemplo_mcp = {"docs": {"url": "https://docs.example.com/mcp", "tools": ["search"], "token": True}}
        for rotulo, segredo, motor, mcp in (("inject", "sandbox-sample-credential", False, None), ("login", None, False, None), ("engine", None, True, None), ("mcp", None, False, exemplo_mcp)):
            arquivos = sandbox.render("sample", kit, d, inject_secret=segredo, engine=motor, mcp=mcp)
            # the engine needs setuid newuidmap and the default capabilities inside the microVM, and SYS_ADMIN to mount its disk
            endurecimento = (("AddCapability=SYS_ADMIN", "AddCapability=SYS_ADMIN (the engine's disk)"),) if motor else (("NoNewPrivileges=true", "NoNewPrivileges=true"), ("DropCapability=ALL", "DropCapability=ALL"))
            unit, gw, rede = arquivos["sandbox-sample.container"], arquivos["sandbox-sample-gw.container"], arquivos["sandbox-sample-net.network"]
            for exigencia, motivo in (("Description=", "a Description="), ("ContainerName=sandbox-sample", "ContainerName= equal to the unit name"),
                                      ("Restart=always", "Restart=always"), ("TimeoutStartSec=", "TimeoutStartSec="),
                                      ("# check: ignore health", "`# check: ignore health <reason>` (a microVM takes no `podman exec`, so no probe)"),
                                      ("Annotation=run.oci.handler=krun", "the krun handler (the microVM)"), *endurecimento, ("ReadOnly=true", "ReadOnly=true"), ("PidsLimit=", "PidsLimit="),
                                      ("Network=sandbox-sample-net.network", "the sandbox's own network"), ("Requires=sandbox-sample-gw.service", "Requires= of its gateway")):
                if exigencia not in unit:
                    error("sandbox", f"sandboxes/{kit} ({rotulo}): the unit of a sandbox lacks {motivo}")
            if "Network=podman" in unit or "PublishPort" in unit:
                error("sandbox", f"sandboxes/{kit} ({rotulo}): the sandbox is on its internal network only: no `Network=podman`, no published port")
            if "Internal=true" not in rede:
                error("sandbox", f"sandboxes/{kit} ({rotulo}): the sandbox's network is not `Internal=true`: it would have a way out")
            if segredo and segredo in unit:
                error("sandbox", f"sandboxes/{kit} ({rotulo}): the real credential is in the sandbox's unit (it belongs to the gateway only)")
            # the gateway is an ordinary container: the whole skeleton of rule 24, with its health probe
            for exigencia in ("Description=", "ContainerName=sandbox-sample-gw", "Restart=always", "TimeoutStartSec=", "HealthCmd=", "HealthInterval=", "HealthTimeout=", "HealthRetries=",
                              "HealthStartPeriod=", "HealthOnFailure=kill", "Notify=healthy", "NoNewPrivileges=true", "DropCapability=ALL", "PidsLimit=", "ReadOnly=true", "Network=podman"):
                if exigencia not in gw:
                    error("sandbox", f"sandboxes/{kit} ({rotulo}): the gateway unit lacks {exigencia}")
            if re.search(r"(?m)^(Environment|AutoUpdate)=", unit + gw):
                error("sandbox", f"sandboxes/{kit} ({rotulo}): a unit carries Environment= or AutoUpdate= (the variables go in the env file, nothing updates by itself: rules 22 and 9)")
            gerador, versao = quadlet_generator()
            if not gerador or not versao or versao < QUADLET_MIN:
                if exigido:
                    error("quadlet", f"no Quadlet generator at Podman {MIN_PODMAN}+ here, so the sandbox units of {kit} were not generated")
                continue
            with tempfile.TemporaryDirectory(prefix="qh-quadlet-sbx-") as tmp:
                for nome, texto in arquivos.items():
                    if nome.endswith((".container", ".build", ".network")):
                        Path(tmp, nome).write_text(texto)
                r = subprocess.run([gerador, "-dryrun", "-user"], capture_output=True, text=True, env={**os.environ, "QUADLET_UNIT_DIRS": tmp}, timeout=120)
            erros, _ = quadlet_problemas(r.stderr, {})
            for unidade, msg in erros:
                error("quadlet", f"sandboxes/{kit} ({rotulo}): {unidade}: {msg}")


def check_quadlet(folders, exigido=False):
    """Every unit through Podman's own generator (`quadlet -dryrun -user`), the way the host will read it.

    The rest of this file knows the mistakes this repository has made; the generator knows what
    Quadlet accepts: an unsupported key, a `Network=` that names a file that is not there, a
    section it cannot read. Those used to show up at install. It does not validate VALUES it does
    not interpret (`Notify=maybe` passes), so this is a floor and not a substitute for the rest.

    All the units go in one directory, as on the host (a name is unique across apps, rule 1): a
    `Network=tsdproxy-net.network` has to find its file. Run when the machine has a generator at
    Podman 5.4 or newer; `exigido` (--quadlet) makes its absence an error, which is what CI asks for."""
    import subprocess
    import tempfile
    gerador, versao = quadlet_generator()
    if not gerador or not versao or versao < QUADLET_MIN:
        if exigido:
            error("quadlet", f"no Quadlet generator at Podman {MIN_PODMAN}+ here "
                             f"(found: {gerador or 'none'} {versao or ''})")
        return
    donos = {}
    with tempfile.TemporaryDirectory(prefix="qh-quadlet-") as tmp:
        for folder in folders:
            for f in sorted(folder.iterdir()):
                if f.is_file() and f.suffix in (".container", ".network", ".volume", ".image", ".build", ".pod", ".kube"):
                    donos[f.name] = folder
                    Path(tmp, f.name).write_bytes(f.read_bytes())
        env = {**os.environ, "QUADLET_UNIT_DIRS": tmp}
        r = subprocess.run([gerador, "-dryrun", "-user"], capture_output=True, text=True, env=env, timeout=120)
    erros, avisos = quadlet_problemas(r.stderr, donos)
    # each `options/<key>-<value>.container.conf` as the main unit's drop-in, over the same tree: the generator has to take it
    for folder in folders:
        pasta = folder / "options"
        principal = main_unit(folder)
        if not principal or not pasta.is_dir():
            continue
        for conf in sorted(pasta.glob("*.container.conf")):
            with tempfile.TemporaryDirectory(prefix="qh-quadlet-") as tmp2:
                for f in sorted(folder.iterdir()):
                    if f.is_file() and f.suffix in (".container", ".network"):
                        Path(tmp2, f.name).write_bytes(f.read_bytes())
                for outra in folders:                 # the networks of other apps this one joins (tsdproxy-net)
                    for rede in outra.glob("*.network"):
                        if not Path(tmp2, rede.name).exists():
                            Path(tmp2, rede.name).write_bytes(rede.read_bytes())
                partes = conf.name.split(".")
                alvo = folder / f"{partes[1]}.container" if len(partes) == 4 else principal
                dropin = Path(tmp2, f"{alvo.name}.d")
                dropin.mkdir()
                (dropin / "20-options.conf").write_text(conf.read_text())
                r2 = subprocess.run([gerador, "-dryrun", "-user"], capture_output=True, text=True,
                                    env={**os.environ, "QUADLET_UNIT_DIRS": tmp2}, timeout=120)
            for unit, msg in quadlet_problemas(r2.stderr, {alvo.name: folder})[0]:
                if unit == alvo.name:
                    error("quadlet", f"apps/{folder.name}/options/{conf.name} (as the drop-in of {alvo.name}): {msg}")
    for unit, msg in erros:
        pasta = donos.get(unit)
        error("quadlet", f"apps/{pasta.name if pasta else '?'}/{unit}: {msg}")
    for unit, msg in avisos:
        warn("quadlet", f"apps/{donos[unit].name}/{unit}: {msg}")
    if r.returncode != 0 and not erros:
        error("quadlet", f"the generator failed ({r.returncode}): {r.stderr.strip().splitlines()[-1] if r.stderr.strip() else ''}")


def main():
    if "--selftest" in sys.argv:
        selftest()
        return 0

    if not APPS.is_dir():
        print(loc(f"could not find {APPS}"), file=sys.stderr)
        return 2

    folders = sorted(p for p in APPS.iterdir() if p.is_dir() and not instances.is_instance(p))
    if "--readme" in sys.argv:
        feitos = regenerated_readmes(folders)
        for path, texto in feitos.items():
            path.write_text(texto)
            print(f"  {path.relative_to(ROOT)}")
        print(loc(f"{len(feitos)} README table(s) regenerated"))
        return 0
    if "--schema" in sys.argv:
        (APPS / "app-schema.json").write_text(manifest.schema_text(tuple(CATEGORIAS), tuple(TAGS)))
        print("  apps/app-schema.json")
        return 0
    if "--format" in sys.argv:
        feitos = 0
        for c in layout_targets(folders):
            texto = c.read_text()
            novo_texto = format_unit(texto)
            if novo_texto != texto:
                c.write_text(novo_texto)
                print(f"  {c.relative_to(ROOT)}")
                feitos += 1
        for pasta in folders:
            f = manifest.path_of(pasta)
            if f.is_file() and f.read_text() != manifest.dump(manifest.load(pasta)):
                f.write_text(manifest.dump(manifest.load(pasta)))
                print(f"  {f.relative_to(ROOT)}")
                feitos += 1
        print(loc(f"{feitos} unit(s) reformatted"))
        return 0
    check_units(folders)
    check_options(folders)
    check_quadlet(folders, exigido="--quadlet" in sys.argv)
    check_sandboxes(exigido="--quadlet" in sys.argv)
    check_layout(folders)
    check_manifest_format(folders)
    check_skeleton(folders)
    check_schema()
    check_loopback(folders)
    check_keepid_user(folders)
    check_env_tailnet(folders)
    uses = check_ports(folders)
    check_manifest(folders)
    check_icons()
    check_shared_labels(folders)
    check_socket_label()
    check_config_sources()
    check_counts(folders)
    check_table(folders)
    check_hardening(folders)
    check_tailnet()

    conts = sum(len(list(p.glob("*.container"))) for p in folders)
    print(dim(loc(f"{len(folders)} services, {conts} containers, "
                  f"{len(uses)} published ports")) + "\n")

    for label, cor, items in (("ERROR", red, errors), ("warn ", yellow, warnings)):
        for i in items:
            print(f"  {cor(label)}  {loc(i)}")
    if errors or warnings:
        print()
    placar = loc(f"{len(errors)} error(s), {len(warnings)} warning(s)")
    print(red(placar) if errors else yellow(placar) if warnings else green(placar))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
