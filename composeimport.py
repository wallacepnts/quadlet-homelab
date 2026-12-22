#!/usr/bin/env python3
"""A Docker Compose file as an app of this repository (`qh --import compose.yml --name X`).

The result is an ordinary app folder (units, `.env.example` files, `app.json`) with the version pinned and the
skeleton of rule 24, nothing more: install, update, backup and removal are the ones every app has. Only a subset
of Compose is understood, and what is not understood is said out loud: a key that is carried over with a
different meaning, or not at all, is a warning, and a feature that cannot be translated safely is a refusal
(`build`, `extends`, `profiles`, `privileged`, the Docker socket, anchors, interpolation that needs a shell).

This reads YAML with a reader of its own, for the same reason the rest of the repository uses the standard
library only: the host has no PyYAML.

    python3 composeimport.py --selftest
"""

import json
import re
import shlex
import sys
from pathlib import Path

SECRET_NAME = re.compile(r"(PASSWORD|PASSWD|SECRET|TOKEN|API_?KEY|PRIVATE_?KEY|ENCRYPTION_?KEY|(^|_)KEY$|_PASS$)", re.I)
FLOATING = {"latest", "stable", "main", "master", "edge", "nightly", "dev", "develop", "rolling", "current", "release"}
HOST_DENY = ("/etc", "/proc", "/sys", "/dev", "/boot", "/root", "/run", "/var/run", "/var/lib/docker", "/usr", "/bin", "/sbin", "/lib")
VOLUMES = "%h/.config/containers/volumes"
ENVS = "%h/.config/containers/env"
NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


class Unsupported(Exception):
    """The compose uses something that cannot be translated: the message says what and why."""


# -- the YAML subset ----------------------------------------------------------------------

def _strip_comment(s):
    out, q = [], None
    for i, c in enumerate(s):
        if q:
            if c == q:
                q = None
        elif c in "'\"" and (i == 0 or s[i - 1] in " \t[{,:-"):
            q = c
        elif c == "#" and (i == 0 or s[i - 1] in " \t"):
            break
        out.append(c)
    return "".join(out).rstrip()


def _scalar(s):
    s = s.strip()
    if s == "" or s in ("~", "null", "Null", "NULL"):
        return None
    if s[0] in "&*!":
        raise Unsupported("YAML anchors, aliases and tags (&, *, !) are not supported: write the values out")
    if s[0] == '"' and s.endswith('"') and len(s) > 1:
        return re.sub(r'\\(["\\/])', r"\1", s[1:-1]).replace("\\n", "\n").replace("\\t", "\t")
    if s[0] == "'" and s.endswith("'") and len(s) > 1:
        return s[1:-1].replace("''", "'")
    if s[0] == "[":
        return [_scalar(x) for x in _split_flow(s[1:s.rindex("]")])] if s.endswith("]") else _bad(s)
    if s[0] == "{":
        if not s.endswith("}"):
            _bad(s)
        saida = {}
        for item in _split_flow(s[1:-1]):
            k, sep, v = item.partition(":")
            if not sep:
                _bad(s)
            saida[str(_scalar(k))] = _scalar(v)
        return saida
    if s in ("true", "True", "TRUE"):
        return True
    if s in ("false", "False", "FALSE"):
        return False
    return s


def _bad(s):
    raise Unsupported(f"cannot read this YAML value: {s[:60]}")


def _split_flow(s):
    partes, atual, prof, q = [], [], 0, None
    for c in s:
        if q:
            atual.append(c)
            if c == q:
                q = None
            continue
        if c in "'\"":
            q = c
        elif c in "[{":
            prof += 1
        elif c in "]}":
            prof -= 1
        if c == "," and prof == 0:
            partes.append("".join(atual))
            atual = []
        else:
            atual.append(c)
    if "".join(atual).strip():
        partes.append("".join(atual))
    return [p.strip() for p in partes]


def parse_yaml(text):
    """The compose file as dicts, lists and strings (booleans for true/false, None for null). Numbers stay text."""
    if re.search(r"(?m)^---\s*\S", text) or len(re.findall(r"(?m)^---\s*$", text)) > 1:
        raise Unsupported("only one YAML document per file")
    bruto = text.expandtabs(2).splitlines()
    linhas = []                                     # (indent, content, raw index)
    for i, l in enumerate(bruto):
        c = _strip_comment(l)
        if c.strip() and c.strip() != "---":
            linhas.append((len(c) - len(c.lstrip()), c.strip(), i))
    if not linhas:
        raise Unsupported("the file is empty")
    valor, fim = _bloco(linhas, 0, linhas[0][0], bruto)
    if fim != len(linhas):
        raise Unsupported(f"cannot read the YAML near line {linhas[fim][2] + 1}")
    return valor


def _bloco(linhas, i, indent, bruto):
    if linhas[i][1].startswith("- ") or linhas[i][1] == "-":
        return _sequencia(linhas, i, indent, bruto)
    return _mapa(linhas, i, indent, bruto)


def _sequencia(linhas, i, indent, bruto):
    saida = []
    while i < len(linhas) and linhas[i][0] == indent and (linhas[i][1].startswith("- ") or linhas[i][1] == "-"):
        resto = linhas[i][1][1:].strip()
        if not resto:
            if i + 1 < len(linhas) and linhas[i + 1][0] > indent:
                v, i = _bloco(linhas, i + 1, linhas[i + 1][0], bruto)
                saida.append(v)
                continue
            saida.append(None)
            i += 1
        elif re.match(r"^[A-Za-z0-9_.\-/]+:(\s|$)", resto) and not resto.startswith(("'", '"')) and "://" not in resto.split(":", 1)[0]:
            # a mapping that starts on the dash line: rewrite it as an indented block
            novo = (indent + 2, resto, linhas[i][2])
            sub = [novo]
            j = i + 1
            while j < len(linhas) and linhas[j][0] > indent:
                sub.append(linhas[j])
                j += 1
            v, _ = _mapa(sub, 0, indent + 2, bruto)
            saida.append(v)
            i = j
        else:
            saida.append(_scalar(resto))
            i += 1
    return saida, i


def _mapa(linhas, i, indent, bruto):
    saida = {}
    while i < len(linhas) and linhas[i][0] == indent:
        c = linhas[i][1]
        m = re.match(r"""^("[^"]*"|'[^']*'|[^:\s][^:]*?)\s*:(\s+(.*))?$""", c)
        if not m or c.startswith("- "):
            raise Unsupported(f"cannot read the YAML near line {linhas[i][2] + 1}: {c[:60]}")
        chave = _scalar(m.group(1))
        chave = str(chave)
        if chave == "<<":
            raise Unsupported("YAML merge keys (<<) are not supported: write the values out")
        resto = (m.group(3) or "").strip()
        i += 1
        if resto in ("|", ">", "|-", ">-", "|+", ">+"):
            bloco, ult = [], linhas[i - 1][2]
            ind = None
            for k in range(ult + 1, len(bruto)):
                l = bruto[k]
                if l.strip() and len(l) - len(l.lstrip()) <= indent:
                    break
                if l.strip() and ind is None:
                    ind = len(l) - len(l.lstrip())
                bloco.append(l[ind:] if ind is not None and l.strip() else "")
            while i < len(linhas) and linhas[i][2] > ult and linhas[i][2] <= ult + len(bloco):
                i += 1
            texto = "\n".join(bloco).rstrip("\n")
            saida[chave] = texto.replace("\n", " ") if resto.startswith(">") else texto
        elif resto:
            saida[chave] = _scalar(resto)
        elif i < len(linhas) and (linhas[i][0] > indent or (linhas[i][0] == indent and linhas[i][1].startswith("- "))):
            v, i = _bloco(linhas, i, linhas[i][0], bruto)
            saida[chave] = v
        else:
            saida[chave] = None
    return saida, i


# -- interpolation ------------------------------------------------------------------------

_VAR = re.compile(r"\$(?:\$|\{([A-Za-z_][A-Za-z0-9_]*)(?:(:?-)([^}]*))?\}|([A-Za-z_][A-Za-z0-9_]*))|\$\{[^}]*\}")


def expand(s, unset):
    """`${VAR:-default}` becomes its default, `$$` a dollar; a `${VAR}` with no default is left empty and named in `unset`."""
    if not isinstance(s, str) or "$" not in s:
        return s

    def sub(m):
        if m.group(0) == "$$":
            return "$"
        nome = m.group(1) or m.group(4)
        if nome is None:
            raise Unsupported(f"interpolation that needs a shell ({m.group(0)}) is not supported: write the value out")
        if m.group(2):
            return m.group(3) or ""
        unset.add(nome)
        return ""
    return _VAR.sub(sub, s)


# -- images -------------------------------------------------------------------------------

def split_image(ref):
    """(name with registry, tag or None, digest or None) of an image reference."""
    ref = ref.strip()
    digest = None
    if "@" in ref:
        ref, _, digest = ref.partition("@")
    tag = None
    ultimo = ref.rsplit("/", 1)[-1]
    if ":" in ultimo:
        ref, _, tag = ref.rpartition(":")
    partes = ref.split("/")
    if not ("." in partes[0] or ":" in partes[0] or partes[0] == "localhost") or len(partes) == 1:
        ref = "docker.io/" + (ref if "/" in ref else "library/" + ref)
    return ref, tag, digest


def pin_image(ref, head=None, tags=None):
    """The image reference to run: `repo:tag@sha256:...`, a tag that says its version and a digest that cannot move.

    A floating tag (`latest`, none) is looked up: the digest it points at, and the numbered tag with the same digest
    when the registry has one. `head(image, tag)` answers the registry's headers (a mapping with
    `Docker-Content-Digest`), `tags(image)` its tag list; both are the hooks of the network. Raises Unsupported when the
    registry cannot be asked, because an unpinned image is the one thing this does not write."""
    nome, tag, digest = split_image(ref)
    if digest:
        return f"{nome}:{tag}@{digest}" if tag else f"{nome}@{digest}"
    tag = tag or "latest"
    if head is None:
        return f"{nome}:{tag}"
    h = head(nome, tag)
    if not h:
        raise Unsupported(f"{nome}:{tag}: the registry did not answer (is the image name and tag right, and is this machine online?)")
    alvo = h.get("Docker-Content-Digest")
    if not alvo:
        raise Unsupported(f"{nome}:{tag}: the registry gave no digest")
    if tag.lower() in FLOATING or not re.search(r"\d+\.\d+", tag):
        achado = None
        try:
            candidatos = [t for t in (tags(nome) or []) if re.fullmatch(r"v?\d+(\.\d+){1,3}", t)] if tags else []
        except Exception:
            candidatos = []
        num = lambda t: tuple(int(n) for n in re.findall(r"\d+", t))
        for cand in sorted(candidatos, key=num, reverse=True)[:12]:
            outro = head(nome, cand)
            if outro and outro.get("Docker-Content-Digest") == alvo:
                achado = cand
                break
        tag = achado or tag
    return f"{nome}:{tag}@{alvo}"


# -- the conversion -----------------------------------------------------------------------

class Result:
    def __init__(self, name):
        self.name = name
        self.files = {}          # path in the app folder -> text
        self.warnings = []
        self.services = []       # [{service, unit, image, ports, ...}]
        self.secrets = {}        # secret name -> recipe
        self.config = {}         # file in the folder -> where it is copied on the host
        self.main = None


def _lista(v):
    if v is None:
        return []
    return v if isinstance(v, list) else [v]


def _env_map(service, unset):
    e = service.get("environment")
    saida = {}
    if isinstance(e, dict):
        for k, v in e.items():
            saida[str(k)] = "" if v is None else ("true" if v is True else "false" if v is False else expand(str(v), unset))
    else:
        for item in _lista(e):
            k, _, v = str(item).partition("=")
            saida[k] = expand(v, unset)
    return saida


def _exec_line(v, unset):
    """A command or an entrypoint as the text of a Quadlet `Exec=`, or None."""
    if v is None:
        return None
    args = v if isinstance(v, list) else shlex.split(str(v))
    args = [expand(str(a), unset).replace("%", "%%").replace("$", "$$") for a in args]
    return " ".join(shlex.quote(a) if re.search(r"[\s\"'\\;&|<>(){}*?\[\]~#]", a) or a == "" else a for a in args)


def _duration(v, default):
    if v is None:
        return default
    s = str(v).strip()
    return s if re.fullmatch(r"(\d+(\.\d+)?(ms|us|s|m|h))+", s) else (s + "s" if s.isdigit() else default)


def _seconds(d):
    total = 0.0
    for n, u in re.findall(r"(\d+(?:\.\d+)?)(ms|us|s|m|h)", d):
        total += float(n) * {"ms": 0.001, "us": 0.000001, "s": 1, "m": 60, "h": 3600}[u]
    return int(total + 0.999)


def _port(spec, container_port_default, taken, free):
    """`[ip:]host:container[/proto]` -> (publish text, host, container, proto), choosing a free host port."""
    if isinstance(spec, dict):
        spec = f"{spec.get('published', '')}:{spec.get('target', '')}" + (f"/{spec['protocol']}" if spec.get("protocol") else "")
    s = str(spec)
    proto = ""
    if "/" in s:
        s, _, proto = s.partition("/")
        proto = "/" + proto
    partes = s.split(":")
    ip = ""
    if len(partes) == 3:
        ip, host, cont = partes
    elif len(partes) == 2:
        host, cont = partes
    else:
        host, cont = "", partes[0]
    if not cont.isdigit() or (host and not host.isdigit()):
        raise Unsupported(f"port {spec}: only plain numbers are supported (no ranges)")
    p = int(host) if host else 8000 + int(cont) % 1000
    if p in taken or not free(p):
        q = p + 1
        while q in taken or not free(q):
            q += 1
        p = q
    taken.add(p)
    return (f"{ip}:" if ip else "") + f"{p}:{cont}{proto}", p, int(cont), proto


def convert(text, name, head=None, tags=None, taken=None, free=lambda p: True, lang="en"):
    """Compose text -> Result. Raises Unsupported with the reason when it cannot be done."""
    if not NAME.fullmatch(name or "") or len(name) > 30:
        raise Unsupported("the name is lowercase letters, digits and -, up to 30")
    doc = parse_yaml(text)
    if not isinstance(doc, dict) or not isinstance(doc.get("services"), dict) or not doc["services"]:
        raise Unsupported("no `services:` in the file")
    for k in ("secrets", "configs"):
        if doc.get(k):
            raise Unsupported(f"the top-level `{k}:` is not supported (Compose {k} are not Podman {k}): put the values in `environment`")
    r = Result(name)
    taken = set(taken or ())
    servicos = doc["services"]
    nomes = list(servicos)
    for n in nomes:
        if not isinstance(servicos[n], dict):
            raise Unsupported(f"service {n}: not a mapping")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", n):
            raise Unsupported(f"service name `{n}` is not usable")
        for proib, why in (("build", "it builds an image on the spot (there is no image to pin): use a published one"),
                           ("extends", "`extends` pulls in another file"), ("profiles", "profiles switch services on and off: keep the ones you want and drop the key"),
                           ("privileged", "a privileged container is not what rootless Podman gives; the app should be given the capability it needs"),
                           ("pid", "sharing the host's process space is refused"), ("ipc", "sharing the host's IPC is refused"),
                           ("secrets", "Compose service secrets are not supported: use `environment`"), ("configs", "Compose service configs are not supported")):
            if servicos[n].get(proib) not in (None, False, []):
                raise Unsupported(f"service {n}: `{proib}` is not supported: {why}")
        if not servicos[n].get("image"):
            raise Unsupported(f"service {n}: no `image`")
    multi = len(nomes) > 1
    # the main unit: the first service that publishes a port, else the first
    principal = next((n for n in nomes if servicos[n].get("ports")), nomes[0])
    r.main = principal
    unit_de = {n: (name if n == principal else f"{name}-{n}") for n in nomes}
    volume_users = {}
    for n in nomes:
        for v in _lista(servicos[n].get("volumes")):
            src = v.get("source") if isinstance(v, dict) else str(v).split(":")[0]
            if src and not src.startswith(("/", ".", "~")):
                volume_users.setdefault(src, set()).add(n)
            elif src and not src.startswith("/"):
                volume_users.setdefault(src, set()).add(n)
    values_seen = {}       # secret literal value -> secret name
    todos_valores = []

    unset_all = set()
    for n in nomes:
        s = servicos[n]
        for k, v in _env_map(s, set()).items():
            todos_valores.append(v)

    textos, env_files = {}, {}
    for n in nomes:
        s = servicos[n]
        unset = set()
        u = unit_de[n]
        linhas = {"U": [], "C": [], "S": []}
        c = linhas["C"]
        imagem = pin_image(expand(str(s["image"]), unset), head, tags)
        if head is None:
            r.warnings.append(f"{n}: the image is `{imagem}` and is not pinned (no registry to ask)")
        c.append(f"Image={imagem}")
        c.append(f"ContainerName={u}")
        if s.get("hostname"):
            c.append(f"HostName={expand(str(s['hostname']), unset)}")
        ep = s.get("entrypoint")
        if ep is not None:
            if isinstance(ep, list) and len(ep) > 1:
                c.append("Entrypoint=" + json.dumps([expand(str(a), unset) for a in ep]).replace("%", "%%").replace("$", "$$"))
            else:
                c.append("Entrypoint=" + (_exec_line(ep, unset) or ""))
        cmd = _exec_line(s.get("command"), unset)
        if cmd:
            c.append(f"Exec={cmd}")
        if s.get("working_dir"):
            c.append(f"WorkingDir={expand(str(s['working_dir']), unset)}")
        if s.get("init") is True:
            c.append("RunInit=true")
        if s.get("stop_signal"):
            c.append(f"StopSignal={s['stop_signal']}")
        # network
        modo = str(s.get("network_mode") or "")
        publica = []
        if modo == "host":
            c.append("Network=host")
            r.warnings.append(f"{n}: network_mode host: the container shares the host's network, there is no port mapping and no tailnet address")
        elif modo:
            raise Unsupported(f"service {n}: network_mode `{modo}` is not supported")
        else:
            main_ports = bool(s.get("ports")) and n == principal
            if main_ports:
                c.append("Network=tsdproxy-net.network")
            if multi:
                c.append(f"Network={name}-net.network")
                c.append(f"NetworkAlias={n}")
            for dns in _lista(s.get("dns")):
                c.append(f"DNS={dns}")
            for eh in _lista(s.get("extra_hosts")):
                c.append(f"AddHost={str(eh).replace('=', ':', 1) if ':' not in str(eh) else eh}")
            for p in _lista(s.get("ports")):
                texto, host, cont, proto = _port(p, 0, taken, free)
                c.append(f"PublishPort={texto}")
                publica.append((host, cont))
            for p in _lista(s.get("expose")):
                pass
        # configuration
        envmap = _env_map(s, unset)
        for f in _lista(s.get("env_file")):
            r.warnings.append(f"{n}: env_file `{f if not isinstance(f, dict) else f.get('path')}` is not read: put its variables in `environment` or in the app's .env after the install")
        seg_linhas, ordinarias = [], {}
        for k, v in envmap.items():
            literal_dentro = any(v and v != o and v in o for o in todos_valores)
            if SECRET_NAME.search(k) and v and not literal_dentro:
                sn = values_seen.get(v)
                if not sn:
                    sn = f"{name}-{n}-{re.sub(r'[^a-z0-9]+', '-', k.lower()).strip('-')}"
                    values_seen[v] = sn
                    r.secrets[sn] = "rand-hex 32"
                    r.warnings.append(f"{n}: {k} became the secret `{sn}` (a new random value; the one in the compose is not used)")
                seg_linhas.append(f"Secret={sn},type=env,target={k}")
            elif SECRET_NAME.search(k) and not v:
                sn = f"{name}-{n}-{re.sub(r'[^a-z0-9]+', '-', k.lower()).strip('-')}"
                r.secrets[sn] = "rand-hex 32"
                seg_linhas.append(f"Secret={sn},type=env,target={k}")
                r.warnings.append(f"{n}: {k} is empty in the compose: a random secret `{sn}` is made")
            else:
                if SECRET_NAME.search(k):
                    r.warnings.append(f"{n}: {k} looks like a secret but its value is inside another variable, so it stays as written in the .env: change it there")
                ordinarias[k] = v
        for nome_var in sorted(unset):
            if nome_var not in ordinarias and not any(nome_var in x for x in seg_linhas):
                r.warnings.append(f"{n}: `${{{nome_var}}}` has no default in the compose and is empty")
        if ordinarias:
            arq = ".env.example" if u == name else f"{u}.env.example"
            env_files[arq] = "".join(f"{k}={v}\n" for k, v in ordinarias.items())
            r.config[arq] = f"{ENVS}/{u}.env"
            c.append(f"EnvironmentFile={ENVS}/{u}.env")
        c.extend(seg_linhas)
        # data
        tmpfs = []
        for v in _lista(s.get("volumes")):
            if isinstance(v, dict):
                src, dst, ro = v.get("source") or "", v.get("target") or "", bool(v.get("read_only"))
                if v.get("type") == "tmpfs":
                    tmpfs.append(dst)
                    continue
            else:
                p = str(v).split(":")
                src, dst, ro = (p[0], p[1], (len(p) > 2 and "ro" in p[2].split(","))) if len(p) >= 2 else ("", p[0], False)
            if not dst.startswith("/"):
                raise Unsupported(f"service {n}: volume `{v}` has no absolute path inside the container")
            if "docker.sock" in src or "podman.sock" in src:
                raise Unsupported(f"service {n}: it mounts a container-engine socket, which would give the container the whole engine: not translated")
            if not src:
                tmpfs.append(dst)
                continue
            partilha = len(volume_users.get(src, ())) > 1
            flag = ("z" if partilha else "Z")
            if src.startswith("/") or src.startswith("~"):
                if any(src == d or src.startswith(d + "/") for d in HOST_DENY) or src == "/":
                    raise Unsupported(f"service {n}: it mounts the host's `{src}`, which is refused")
                alvo = src.replace("~", "%h", 1)
                r.warnings.append(f"{n}: `{src}` is a folder of the host, mounted as it is (shared with anything else that uses it): its owner and permissions are yours to check")
                flag = "z"
            elif src.startswith("."):
                rel = src.lstrip("./") or "data"
                alvo = f"{VOLUMES}/{name}/{rel}"
                r.warnings.append(f"{n}: `{src}` (next to the compose) became `{alvo.replace('%h', '~')}`; what was in that folder is not copied")
            else:
                alvo = f"{VOLUMES}/{name}/{src}"
            c.append(f"Volume={alvo}:{dst}:{'ro,' if ro else ''}{flag}")
        # host
        for d in _lista(s.get("devices")):
            r.warnings.append(f"{n}: device `{d}` is passed through; rootless Podman can only give what your user may open")
            c.append(f"AddDevice={str(d).split(':')[0] if str(d).count(':') > 1 and str(d).split(':')[-1] in ('rwm','r','rw','w') else d}")
        if s.get("shm_size"):
            c.append(f"ShmSize={s['shm_size']}")
        for k in ("sysctls",):
            sy = s.get(k)
            items = sy.items() if isinstance(sy, dict) else [x.split("=", 1) for x in _lista(sy)]
            for a, b in items:
                c.append(f"Sysctl={a}={b}")
        if s.get("mem_limit"):
            c.append(f"PodmanArgs=--memory={s['mem_limit']}")
        if s.get("cpus") not in (None, "", False):
            if not re.fullmatch(r"\d+(\.\d+)?", str(expand(str(s["cpus"]), [])).strip()):
                raise Unsupported(f"service {n}: cpus `{s['cpus']}` is not a number")
            c.append(f"PodmanArgs=--cpus={str(s['cpus']).strip()}")
        # hardening: the base only; the probe (5.1.4) measures the rest
        if s.get("read_only") is True:
            c.append("ReadOnly=true")
        for t in tmpfs:
            c.append(f"Tmpfs={t}")
        for cap in _lista(s.get("cap_drop")):
            c.append(f"DropCapability={cap}")
        for cap in _lista(s.get("cap_add")):
            c.append(f"AddCapability={cap}")
        if s.get("user"):
            c.append(f"User={expand(str(s['user']), unset)}")
        c.append("PidsLimit=512")
        c.append("NoNewPrivileges=true")
        # health
        hc = s.get("healthcheck") or {}
        teste = hc.get("test") if isinstance(hc, dict) else None
        if hc.get("disable") is True if isinstance(hc, dict) else False:
            teste = None
        if teste:
            if isinstance(teste, list):
                if teste[0] == "NONE":
                    teste = None
                elif teste[0] in ("CMD", "CMD-SHELL"):
                    cmdh = (" ".join(shlex.quote(a) if teste[0] == "CMD" and re.search(r"\s", str(a)) else str(a) for a in teste[1:]))
                    teste = ("CMD " if teste[0] == "CMD" else "CMD-SHELL ") + cmdh
                else:
                    teste = "CMD " + " ".join(map(str, teste))
            else:
                teste = "CMD-SHELL " + str(teste)
        if teste:
            teste = expand(teste, unset).replace("$", "$$").replace("%", "%%")
            intervalo = _duration(hc.get("interval"), "30s")
            tempo = _duration(hc.get("timeout"), "10s")
            inicio = _duration(hc.get("start_period"), "30s")
            c += [f"HealthCmd={teste}", f"HealthInterval={intervalo}", f"HealthTimeout={tempo}",
                  f"HealthRetries={hc.get('retries') or 3}", f"HealthStartPeriod={inicio}", "HealthOnFailure=kill", "Notify=healthy"]
            espera = max(_seconds(inicio), _seconds(intervalo) + _seconds(tempo)) + 15
        else:
            espera = 60
        # labels: the tailnet name for the main service
        if n == principal and publica:
            c.append("Label=tsdproxy.enable=true")
            c.append("Label=tsdproxy.autodetect=true")
            c.append(f"Label=tsdproxy.name={name}")
            c.append(f"Label=tsdproxy.port.web=443/https:{publica[0][1]}/http")
        if s.get("labels"):
            r.warnings.append(f"{n}: the compose's labels are not carried over")
        for k in ("deploy", "links", "networks", "ulimits", "cpu_shares", "mem_reservation", "logging", "tty", "stdin_open", "dns_search",
                  "container_name", "security_opt", "ports_mode", "stop_grace_period", "platform", "pull_policy", "environment_files"):
            if s.get(k) not in (None, False, [], {}):
                if k not in ("container_name", "networks", "links", "logging", "tty", "stdin_open", "stop_grace_period", "platform", "pull_policy"):
                    r.warnings.append(f"{n}: `{k}` is not carried over")
                elif k == "container_name":
                    r.warnings.append(f"{n}: container_name `{s[k]}` is replaced by `{u}`")
                elif k in ("networks", "links"):
                    r.warnings.append(f"{n}: `{k}` is replaced by the app's own network (services reach each other by service name)")
        known = {"image", "container_name", "hostname", "entrypoint", "command", "working_dir", "init", "stop_signal", "network_mode", "dns", "extra_hosts",
                 "ports", "expose", "environment", "env_file", "volumes", "devices", "shm_size", "sysctls", "mem_limit", "read_only", "tmpfs", "cap_drop",
                 "cap_add", "user", "healthcheck", "labels", "restart", "depends_on", "deploy", "links", "networks", "ulimits", "cpus", "cpu_shares",
                 "mem_reservation", "logging", "tty", "stdin_open", "dns_search", "security_opt", "stop_grace_period", "platform", "pull_policy"}
        for k in s:
            if k not in known:
                r.warnings.append(f"{n}: `{k}` is not understood and was left out")
        for t in _lista(s.get("tmpfs")):
            c.append(f"Tmpfs={str(t).split(':')[0]}")
        # unit
        desc = f"{name.replace('-', ' ').title()} ({n})" if multi else name.replace("-", " ").title()
        U = ["[Unit]", f"Description={desc}"]
        if not teste:
            U.append("# check: ignore health the compose has no healthcheck for this service")
        deps = s.get("depends_on")
        dn = list(deps) if isinstance(deps, dict) else [str(x) for x in _lista(deps)]
        for d in dn:
            if d not in unit_de:
                raise Unsupported(f"service {n}: depends_on `{d}` is not a service of this file")
        if dn:
            U.append("After=" + " ".join(unit_de[d] + ".service" for d in dn))
            U.append("Requires=" + " ".join(unit_de[d] + ".service" for d in dn))
        rst = s.get("restart")
        if rst in (None, "no", "never"):
            r.warnings.append(f"{n}: restart `{rst or 'none'}`: units here always restart (Restart=always)")
        S = ["[Service]", "Restart=always", f"TimeoutStartSec={espera}"]
        unit = "\n".join(U) + "\n\n[Container]\n" + "\n".join(c) + "\n\n" + "\n".join(S) + "\n\n[Install]\nWantedBy=default.target\n"
        textos[f"{u}.container"] = unit
        r.services.append({"service": n, "unit": u, "image": imagem, "ports": publica})
        unset_all |= unset
    if multi:
        textos[f"{name}-net.network"] = f"[Unit]\nDescription={name.replace('-', ' ').title()} network\n\n[Network]\nNetworkName={name}-net\n"
    import qhui
    for arq, t in textos.items():
        r.files[arq] = qhui.format_unit(t) if arq.endswith(".container") else t
    r.files.update(env_files)
    titulo = name.replace("-", " ").title()
    manifesto = {
        "$schema": "../app-schema.json",
        "title": titulo,
        "short_desc": {"en": "Imported from a compose file.", "pt": "Importado de um arquivo compose."},
        "description": {"en": f"{titulo}, imported from a Docker Compose file: {', '.join(nomes)}.",
                        "pt": f"{titulo}, importado de um arquivo Docker Compose: {', '.join(nomes)}."},
        "author": "compose import", "category": "Miscellaneous", "architectures": ["amd64", "arm64"],
        "tags": [], "backup": {"mode": "stop"},
        "units": {unit_de[n]: {"upstream": "-"} for n in nomes},
    }
    if r.secrets:
        manifesto["secrets"] = r.secrets
    if r.config:
        manifesto["config"] = r.config
    letra = (titulo[:1] or "?").upper()
    r.files["icon.svg"] = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#475569"/>'
                           f'<text x="32" y="43" font-family="sans-serif" font-size="32" font-weight="700" text-anchor="middle" fill="#fff">{letra}</text></svg>\n')
    r.files["app.json"] = json.dumps(manifesto, indent=2, ensure_ascii=False) + "\n"
    r.compose = text
    return r


def _q(v):
    """A value as a double-quoted YAML scalar (what parse_yaml reads back)."""
    return '"' + str(v).replace("\\", "\\\\").replace('"', '\\"') + '"'


def compose_from_image(image, ports=(), volumes=(), env=(), restart="unless-stopped", memory="", cpus=""):
    """The one-service compose of the image form. Raises Unsupported on a value that cannot be a compose line."""
    for v in (image, *ports, *volumes, *env, restart, memory, cpus):
        if not isinstance(v, str) or "\n" in v or "\r" in v:
            raise Unsupported("a value is not a single line of text")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/:@-]*", image or ""):
        raise Unsupported("the image is a name like `nginx:1.27` or `ghcr.io/org/app:1.2`")
    if restart not in ("no", "always", "on-failure", "unless-stopped"):
        raise Unsupported("restart is no, always, on-failure or unless-stopped")
    if memory and not re.fullmatch(r"\d+[kmgKMG]?", memory):
        raise Unsupported("memory is a number with k, m or g (512m)")
    if cpus and not re.fullmatch(r"\d+(\.\d+)?", cpus):
        raise Unsupported("cpus is a number (0.5, 2)")
    out = ["services:", "  app:", f"    image: {_q(image)}", f"    restart: {restart}"]
    for chave, itens, ok in (("ports", ports, r"(\d{1,5}:)?\d{1,5}(/(tcp|udp))?"),
                             ("volumes", volumes, r"[A-Za-z0-9._-]+:/[^\s:]*(:(ro|rw|z|Z))?"),
                             ("environment", env, r"[A-Za-z_][A-Za-z0-9_]*=.*")):
        itens = [i.strip() for i in itens if i.strip()]
        for i in itens:
            if not re.fullmatch(ok, i):
                raise Unsupported(f"{chave}: `{i}` is not valid" + (" (a volume is NAME:/path inside the container)" if chave == "volumes" else ""))
        if itens:
            out.append(f"    {chave}:")
            out += [f"      - {_q(i)}" for i in itens]
    if memory:
        out.append(f"    mem_limit: {_q(memory)}")
    if cpus:
        out.append(f"    cpus: {_q(cpus)}")
    top = sorted({v.split(":")[0] for v in volumes if v.strip()})
    if top:
        out += ["volumes:", *[f"  {t}:" for t in top]]
    return "\n".join(out) + "\n"


def hub_search(query, fetch):
    """Docker Hub search -> [{name, description, stars, official}]. `fetch(url)` returns the JSON text (injected: the selftest has no network)."""
    from urllib.parse import quote
    q = (query or "").strip()
    if not q or len(q) > 100:
        raise Unsupported("type what to search for")
    d = json.loads(fetch("https://hub.docker.com/v2/search/repositories/?page_size=20&query=" + quote(q)))
    return [{"name": x.get("repo_name", ""), "description": (x.get("short_description") or "")[:200], "stars": x.get("star_count", 0),
             "official": bool(x.get("is_official"))} for x in d.get("results", []) if x.get("repo_name")]


def render(r, lang="en"):
    """The preview of a conversion, as text."""
    saida = [f"{r.name}: {len(r.services)} service(s), main unit `{r.name}`"]
    for s in r.services:
        saida.append(f"  {s['unit']}: {s['image']}" + (f"  ports {', '.join(str(h) + '->' + str(c) for h, c in s['ports'])}" if s["ports"] else ""))
    if r.secrets:
        saida.append("  secrets: " + ", ".join(sorted(r.secrets)))
    for w in r.warnings:
        saida.append(f"  warning: {w}")
    return "\n".join(saida)


def selftest():
    t = compose_from_image("nginx:1.27", ["8080:80"], ["data:/data"], ["A=b c", 'Q="x"'], "always", "512m", "1.5")
    d = parse_yaml(t)["services"]["app"]
    assert d["ports"] == ["8080:80"] and d["environment"] == ["A=b c", 'Q="x"'] and d["mem_limit"] == "512m" and d["restart"] == "always", d
    rr = convert(t, "img")
    assert "PodmanArgs=--cpus=1.5" in rr.files["img.container"] and "PodmanArgs=--memory=512m" in rr.files["img.container"]
    for ruim in (dict(image="a b"), dict(image="x", volumes=["/etc:/x"]), dict(image="x", ports=["a"]), dict(image="x", memory="9x"), dict(image="x", env=["1A=b"])):
        try:
            compose_from_image(**ruim)
        except Unsupported:
            pass
        else:
            raise AssertionError(ruim)
    assert hub_search("ng", lambda u: '{"results":[{"repo_name":"nginx","short_description":"web","star_count":9,"is_official":true}]}')[0]["official"]
    # the YAML reader
    y = parse_yaml("""
services:
  web:
    image: nginx:1.27   # the web
    ports: ["8080:80", '127.0.0.1:9000:90']
    environment:
      A: "x y"
      B: 2
      EMPTY:
    command: ["nginx", "-g", "daemon off;"]
    volumes:
      - data:/var/data
      - ./conf:/etc/conf:ro
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost"]
      interval: 30s
  db:
    image: postgres
    environment:
      - POSTGRES_PASSWORD=secret
    script: |
      line one
      line two
volumes:
  data: {}
""")
    assert y["services"]["web"]["ports"] == ["8080:80", "127.0.0.1:9000:90"]
    assert y["services"]["web"]["environment"] == {"A": "x y", "B": "2", "EMPTY": None}
    assert y["services"]["web"]["volumes"][1] == "./conf:/etc/conf:ro"
    assert y["services"]["db"]["script"] == "line one\nline two", y["services"]["db"]["script"]
    assert y["volumes"] == {"data": {}}
    for ruim in ("a: &x 1\nb: *x\n", "a:\n  <<: {b: 1}\n"):
        try:
            parse_yaml(ruim)
        except Unsupported:
            pass
        else:
            raise AssertionError("anchors must be refused")
    # interpolation
    u = set()
    assert expand("${A:-d}/$${B}/${C}", u) == "d/${B}/" and u == {"C"}
    try:
        expand("${A:?x}", set())
    except Unsupported:
        pass
    else:
        raise AssertionError("complex interpolation must be refused")
    # images
    assert split_image("nginx") == ("docker.io/library/nginx", None, None)
    assert split_image("ghcr.io/a/b:1.2") == ("ghcr.io/a/b", "1.2", None)
    assert split_image("localhost:5000/x:1")[0] == "localhost:5000/x"
    heads = {("docker.io/library/nginx", "latest"): {"Docker-Content-Digest": "sha256:" + "a" * 64},
             ("docker.io/library/nginx", "1.27.1"): {"Docker-Content-Digest": "sha256:" + "a" * 64},
             ("docker.io/library/nginx", "1.27.0"): {"Docker-Content-Digest": "sha256:" + "b" * 64}}
    p = pin_image("nginx", lambda i, t: heads.get((i, t)), lambda i: ["latest", "1.27.0", "1.27.1", "alpine"])
    assert p == "docker.io/library/nginx:1.27.1@sha256:" + "a" * 64, p
    try:
        pin_image("nginx:9", lambda i, t: None)
    except Unsupported:
        pass
    else:
        raise AssertionError("an unreachable registry must refuse")
    # the conversion
    r = convert("""
services:
  app:
    image: ghcr.io/x/app:2.1.0
    ports: ["8080:80"]
    environment:
      DB_PASSWORD: hunter2
      DATABASE_URL: postgres://u:hunter2@db/app
      MODE: prod
    depends_on: [db]
    restart: unless-stopped
    volumes: [data:/data]
  db:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: pgsecret
    volumes: [pg:/var/lib/postgresql/data]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER}"]
      interval: 5s
volumes:
  data:
  pg:
""", "demo", free=lambda p: p != 8080)
    app, db = r.files["demo.container"], r.files["demo-db.container"]
    assert "ContainerName=demo" in app and "NetworkAlias=app" in app and "Network=demo-net.network" in app
    assert "PublishPort=8081:80" in app, app                      # 8080 was taken
    assert "Requires=demo-db.service" in app and "After=demo-db.service" in app
    assert "Label=tsdproxy.name=demo" in app and "Label=tsdproxy.port.web=443/https:80/http" in app
    assert "NoNewPrivileges=true" in app and "PidsLimit=512" in app and "Restart=always" in app and "WantedBy=default.target" in app
    assert "# check: ignore health" in app and "HealthCmd=" not in app
    assert "HealthCmd=CMD-SHELL pg_isready -U $${POSTGRES_USER}" in db and "HealthOnFailure=kill" in db and "Notify=healthy" in db
    assert "TimeoutStartSec=" in db and int(re.search(r"TimeoutStartSec=(\d+)", db).group(1)) >= 45
    assert "Volume=%h/.config/containers/volumes/demo/data:/data:Z" in app
    assert "DATABASE_URL=postgres://u:hunter2@db/app" in r.files[".env.example"] and "DB_PASSWORD=hunter2" in r.files[".env.example"]
    assert "Secret=demo-app-db-password" not in app, "a password written inside a URL stays where it is"
    assert any("inside another variable" in w for w in r.warnings)
    assert "MODE=prod" in r.files[".env.example"]
    assert "Secret=demo-db-postgres-password,type=env,target=POSTGRES_PASSWORD" in db and "demo-db-postgres-password" in r.secrets
    assert json.loads(r.files["app.json"])["units"] == {"demo": {"upstream": "-"}, "demo-db": {"upstream": "-"}}
    assert "demo-net.network" in "".join(r.files) and "NetworkName=demo-net" in r.files["demo-net.network"]
    assert any("restart" in w for w in r.warnings)
    # one service: no network, no suffix
    r1 = convert("services:\n  solo:\n    image: busybox:1.36\n    command: sleep 100\n", "solo")
    assert set(r1.files) == {"solo.container", "icon.svg", "app.json"}, list(r1.files)
    assert "Exec=sleep 100" in r1.files["solo.container"]
    # refusals
    for ruim, trecho in (("services:\n  a:\n    build: .\n", "build"), ("services:\n  a:\n    image: x\n    privileged: true\n", "privileged"),
                         ("services:\n  a:\n    image: x\n    profiles: [p]\n", "profiles"),
                         ("services:\n  a:\n    image: x\n    volumes:\n      - /var/run/docker.sock:/var/run/docker.sock\n", "socket"),
                         ("services:\n  a:\n    image: x\n    volumes:\n      - /etc:/host\n", "/etc"),
                         ("services:\n  a:\n    image: x\n    environment:\n      A: ${B:?need}\n", "interpolation"),
                         ("services:\n  a:\n    image: x\n    depends_on: [zzz]\n", "depends_on"),
                         ("services:\n  a:\n    extends:\n      file: x.yml\n", "extends")):
        try:
            convert(ruim, "bad")
        except Unsupported as e:
            assert trecho in str(e), (trecho, str(e))
        else:
            raise AssertionError(f"{trecho} must be refused")
    print("selftest: ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        print(__doc__)
