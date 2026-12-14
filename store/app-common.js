"use strict";

// A message inside a card: yellow for a warning, blue for information, with its icon (instead of a loose grey line).
const callout = (tipo, ...conteudo) => h("div", { class: `callout ${tipo}`, role: "note" }, icone(tipo === "warn" ? "alert" : "info"), h("div", {}, ...conteudo));
const ICONE_DO_GLIFO = { "↯": "activity", "⇄": "swap", "⇅": "updown", "∿": "wave", "⌁": "zap", "⌂": "home", "⌗": "grid", "⌫": "eraser", "⌬": "chip", "⏲": "clock",
  "▤": "layers", "▦": "memory", "◔": "gauge", "♨": "flame", "❖": "stack" };

// Something is loading and there is nothing yet to show: grey bars, not a line of words (it shimmers, unless the person asked for less motion).
function esqueleto(linhas = 3) {
  return h("div", { class: "skeleton", "aria-busy": "true", role: "status", "aria-label": t("resLoading") },
    ...Array.from({ length: linhas }, (_, i) => h("i", { class: i % 3 === 2 ? "short" : "" })));
}

// An empty place says what goes here and what to do about it, not only that it is empty.
function vazio(texto, ajuda, rotulo, acao) {
  return h("div", { class: "vazio" }, h("b", {}, texto), ajuda ? h("p", { class: "muted" }, ajuda) : null,
    rotulo ? h("button", { type: "button", class: "ghost", onclick: acao }, rotulo) : null);
}

// Below 720 px a table becomes cards: each cell carries its column's name (CSS draws it).
function rotularTabelas(el) {
  for (const tb of el.querySelectorAll("table.stg, table.hist")) {
    const nomes = [...tb.querySelectorAll("th")].map((x) => x.textContent.trim());
    for (const tr of tb.querySelectorAll("tr")) [...tr.children].forEach((td, i) => { if (td.tagName === "TD") td.setAttribute("data-label", nomes[i] || ""); });
  }
}

// -- Metrics: one page for the state of the server, and what happened in the last hour -------------------------------------

const nivelPressao = (v) => (v >= 40 ? "bad" : v >= 10 ? "warn" : "ok");

function desde(seg) {
  const n = Math.max(0, Math.round(Date.now() / 1000 - seg));
  return n < 60 ? t("wNow") : n < 3600 ? t("wAgo")(`${Math.floor(n / 60)} min`) : t("wAgo")(`${Math.floor(n / 3600)} h`);
}

// The events, the way a person reads them: one line for each app, the newest first, saying what it did and how many times
// ("Navidrome: fell 6× (exit 1), started 6×"), not a line for every start and every fall of a crash loop.
function eventosAgrupados(lista) {
  const porUnit = new Map();
  for (const e of lista || []) {                    // the list is newest first
    if (!porUnit.has(e.unit)) porUnit.set(e.unit, { unit: e.unit, t: e.t, kind: e.kind, partes: new Map() });
    const g = porUnit.get(e.unit);
    const k = g.partes.get(e.kind) || { kind: e.kind, n: 0, text: e.text };
    k.n += 1;
    g.partes.set(e.kind, k);
  }
  return [...porUnit.values()].sort((x, y) => y.t - x.t);
}

// "3 days 4 h", "5 h 12 min": how long, in the two biggest units.
function tempoLongo(seg) {
  const dias = Math.floor(seg / 86400), horas = Math.floor((seg % 86400) / 3600), min = Math.floor((seg % 3600) / 60);
  return dias ? `${dias} d ${horas} h` : horas ? `${horas} h ${min} min` : `${min} min`;
}

// The last backups of an app and the button to make one, in the card of its data (the Backups tab has the whole list).
function cartaoBackups(a) {
  const lista = h("div", { class: "cfg-bks" });
  const cartao = h("div", { class: "cust-group" }, h("h4", {}, t("backups")), lista,
    h("div", { class: "row" },
      h("button", { type: "button", class: "ghost", onclick: () => { $("custom").close(); setTab("backups"); plan("backup"); } }, t("bkCardNow")),
      h("button", { type: "button", class: "link", onclick: () => { $("custom").close(); setTab("backups"); } }, t("bkCardAll"))));
  api(`/api/backups?app=${encodeURIComponent(a.id)}`).then((b) => {
    const poucos = (b.backups || []).slice(0, 3);
    fill(lista, ...(poucos.length ? poucos.map((x) => h("div", { class: "cfg-bk" },
      h("span", {}, new Date(x.date * 1000).toLocaleString(S.lang === "pt" ? "pt-BR" : "en")), h("span", { class: "muted" }, tamanho(x.size))))
      : [h("p", { class: "muted" }, t("bkCardNone"))]));
  }).catch(() => fill(lista, h("p", { class: "muted" }, t("bkCardNone"))));
  return cartao;
}
let newsTimer = null;
function haTempo(ts) {
  const seg = Math.max(0, Date.now() / 1000 - ts);
  if (!ts) return t("newsNever");
  return seg < 3600 ? t("newsMinutes")(Math.max(1, Math.round(seg / 60))) : seg < 86400 ? t("newsHours")(Math.round(seg / 3600)) : t("newsDays")(Math.round(seg / 86400));
}
function newsItem(i, a) {
  const aberto = !!S.news.aberto[i.app];
  const corpo = h("div", { class: "md" }, i.body ? md(i.body) : "—");
  const cartao = h("article", { class: `newsitem${aberto ? " open" : ""}` });
  const mais = h("button", { type: "button", class: "link" }, t(aberto ? "relLess" : "relMore"));
  mais.onclick = () => { const x = cartao.classList.toggle("open"); S.news.aberto[i.app] = x; mais.textContent = t(x ? "relLess" : "relMore"); };
  const dias = Math.floor((Date.now() - new Date(`${i.date}T12:00:00`).getTime()) / 86400000);
  const quando = `${dataCurta(i.date)} · ${dias <= 0 ? t("newsToday") : t("newsDays")(dias)}`;
  fill(cartao, iconPlate(a, "sm"),
    h("div", {}, h("div", { class: "nh" },
        h("h3", {}, h("a", { class: "name", onclick: () => openPanel(a.id) }, a.name)),
        h("span", { class: "ver" }, i.tag), h("span", { class: "when" }, quando),
        h("span", { class: "tags" }, a.installed ? h("span", { class: "tag" }, t("installedBadge")) : null, a.installed && hasUpdate(a) ? h("span", { class: "tag up" }, t("newsHasUpdate")) : null)),
      corpo,
      h("div", { class: "nlinks" }, mais, h("a", { href: i.url, target: "_blank", rel: "noopener noreferrer" }, `${t("relGithub")} ↗`), h("a", { onclick: () => openPanel(a.id) }, t("newsOpenApp")))));
  // the fade and the "show more" only where the notes are longer than the box
  requestAnimationFrame(() => { const cortado = corpo.scrollHeight > corpo.clientHeight + 4 || cartao.classList.contains("open"); corpo.classList.toggle("cut", cortado && !cartao.classList.contains("open")); mais.hidden = !(corpo.scrollHeight > 150 || cartao.classList.contains("open")); });
  return cartao;
}

// -- history: what was done, when, and how it ended, kept on disk -----------------

const appName = (id) => id === "_host" ? t("hostName") : (S.apps.find((a) => a.id === id) || { name: id }).name;

function grupo(nome, titulo, dica, itens, cab = null, fixos = []) {
  const rows = [], caixa = h("div");
  // Column titles above the rows, as in CasaOS: what each box is, said once instead of in every row.
  const mostrar = () => fill(caixa, ...(rows.length || fixos.length
    ? [cab ? h("div", { class: "cust-head", "data-kind": nome, "aria-hidden": "true" }, ...cab.map((x) => h("span", {}, x))) : null, ...fixos.map((f) => f.row), ...rows.map((r) => r.row)]
    : [h("p", { class: "cust-empty" }, `ⓘ ${t("emptyRows")}`)]));
  const juntar = (it) => {
    const r = linhas[nome](it);
    r.row = h("div", { class: "cust-row", "data-kind": nome }, ...r.els,
      h("button", { type: "button", class: "x", title: t("removeRow"), "aria-label": t("removeRow"),
                    onclick: () => { rows.splice(rows.indexOf(r), 1); mostrar(); } }, "✕"));
    rows.push(r);
  };
  itens.forEach(juntar);
  mostrar();
  return { el: h("div", { class: "cust-group" },
      h("h4", {}, titulo, h("button", { type: "button", class: "ghost", onclick: () => { juntar(null); mostrar(); } }, `+ ${t("add")}`)),
      dica && h("p", { class: "cust-note" }, dica), caixa),
    read: () => rows.map((r) => r.read()).filter(Boolean),
    add: (it) => { juntar(it); mostrar(); },
    restaurar: () => { rows.length = 0; itens.forEach(juntar); mostrar(); },
    set: (novos) => { rows.length = 0; novos.forEach(juntar); mostrar(); } };
}

// A slider with the stops written under it, as in CasaOS; the last stop is "no limit". It only changes the
// value once moved, so a limit the unit already has that is not one of the stops is kept as it is.
function limiteDeslizante(paradas, rotulos, atual, aoMudar, ligado) {
  const mem = rotulos.tipo === "mem";
  // The number a typed value stands for (bytes for memory, cores for CPU), to put the slider on the nearest stop; null when it is not one.
  const valor = (txt) => {
    const m = (mem ? /^(\d+(?:\.\d+)?)\s*([kmg])?b?$/i : /^(\d+(?:\.\d+)?)()$/).exec(String(txt).trim());
    if (!m || !Number(m[1])) return null;
    return Number(m[1]) * (mem ? { "": 1, k: 1024, m: 1024 ** 2, g: 1024 ** 3 }[m[2].toLowerCase()] : 1);
  };
  const i0 = atual === "" ? paradas.length - 1 : Math.max(0, paradas.findIndex((p, i) => i < paradas.length - 1 && p.v === atual));
  // Where a typed value sits between the stops (they double each time, so the scale is a log one); the last stop is "no limit".
  const fins = paradas.slice(0, -1).map((p) => valor(p.v));
  const posicao = (n) => {
    if (n <= fins[0]) return 0;
    for (let i = 1; i < fins.length; i++) if (n <= fins[i]) return i - 1 + Math.log(n / fins[i - 1]) / Math.log(fins[i] / fins[i - 1]);
    return Math.min(paradas.length - 1.1, fins.length - 1 + Math.log(n / fins[fins.length - 1]) / Math.log(2));
  };
  // The words for a typed size: "5g" is 5 GB, "1536m" is 1536 MB; a CPU count is the number.
  const rotuloDe = (v) => {
    const parada = paradas.find((p) => p.v === v);
    if (parada) return parada.rotulo;
    const m = mem ? /^(\d+(?:\.\d+)?)([kmg])?$/.exec(v) : null;
    return m && m[2] ? `${m[1]} ${m[2].toUpperCase()}B` : v;
  };
  const r = h("input", { type: "range", min: 0, max: paradas.length - 1, step: "any", value: i0, disabled: !ligado, "aria-label": rotulos.nome });
  r.value = String(atual !== "" && i0 === 0 && valor(atual) !== null && valor(atual) !== fins[0] ? posicao(valor(atual)) : i0);
  const texto0 = atual === "" ? t("noLimit") : rotuloDe(atual);
  // The value is a box too: a size the stops do not have (1536m, 3g, 2.5) is written here.
  const lido = h("input", { type: "text", class: "slider-val", value: texto0, disabled: !ligado, autocomplete: "off", spellcheck: "false",
    "aria-label": `${rotulos.nome} (${t("typeValue")})`, title: t("typeValue") });
  let corrente = atual;
  r.addEventListener("input", () => {
    r.value = String(Math.round(Number(r.value)));                   // dragged, it moves from stop to stop
    const p = paradas[Number(r.value)];
    corrente = p.v;
    aoMudar(p.v);
    lido.value = p.v === "" ? t("noLimit") : p.rotulo;
    lido.removeAttribute("aria-invalid");
  });
  const aceitar = () => {
    const txt = lido.value.trim();
    if (txt === "" || txt === "∞" || txt.toLowerCase() === t("noLimit").toLowerCase()) {
      corrente = ""; aoMudar(""); r.value = String(paradas.length - 1); lido.value = t("noLimit"); lido.removeAttribute("aria-invalid"); return;
    }
    const n = valor(txt);
    if (n === null) { lido.setAttribute("aria-invalid", "true"); return; }
    lido.removeAttribute("aria-invalid");
    const v = txt.replace(/\s+/g, "").replace(/b$/i, "").toLowerCase();      // "2 GB" and "2gb" are 2g
    corrente = v; aoMudar(v);
    r.value = String(posicao(n));
    lido.value = rotuloDe(v);
  };
  lido.addEventListener("change", aceitar);
  lido.addEventListener("keydown", (ev) => { if (ev.key === "Enter") { ev.preventDefault(); aceitar(); } });
  const caixa = h("div", { class: "slider" }, h("div", { class: "slider-head" }, h("span", {}, rotulos.nome), lido), r,
    h("div", { class: "slider-ticks", "aria-hidden": "true" }, ...paradas.map((p) => h("span", {}, p.v === "" ? "∞" : p.rotulo))));
  caixa.mudou = () => corrente !== atual;
  caixa.definir = (v) => { lido.value = v; aceitar(); };
  caixa.restaurar = () => {
    corrente = atual; aoMudar(atual);
    r.value = String(atual !== "" && i0 === 0 && valor(atual) !== null && valor(atual) !== fins[0] ? posicao(valor(atual)) : i0);
    lido.value = atual === "" ? t("noLimit") : rotuloDe(atual); lido.removeAttribute("aria-invalid");
  };
  return caixa;
}
const PARADAS_MEM = [["256m", "256 MB"], ["512m", "512 MB"], ["1g", "1 GB"], ["2g", "2 GB"], ["4g", "4 GB"], ["8g", "8 GB"], ["", ""]]
  .map(([v, rotulo]) => ({ v, rotulo }));
const PARADAS_CPU = [["0.25", "¼"], ["0.5", "½"], ["1", "1"], ["2", "2"], ["4", "4"], ["8", "8"], ["", ""]]
  .map(([v, rotulo]) => ({ v, rotulo }));

// What a helper container of an app is, by its name and its image: a database, a cache, a queue, a search index. Those keep data (or sit
// beside the app's), so the sheet is more careful with them.
const PAPEIS = [[/postgres|postgis|pgvector|timescale|mariadb|mysql|mongo|cockroach|clickhouse|(?:^|[-_\s])(?:db|database)(?:[-_\s:]|$)/i, "db"], [/redis|valkey|memcached|dragonfly/i, "cache"],
  [/rabbit|nats|kafka|mosquitto/i, "queue"], [/meili|elastic|typesense|opensearch|solr/i, "search"]];
// The program behind a database, cache, queue or search container, by its image and its name: what the tab of that container says.
const MOTORES = [[/timescale/i, "TimescaleDB"], [/postgis/i, "PostGIS"], [/postgres|pgvector/i, "PostgreSQL"], [/mariadb/i, "MariaDB"], [/mysql/i, "MySQL"],
  [/mongo/i, "MongoDB"], [/cockroach/i, "CockroachDB"], [/clickhouse/i, "ClickHouse"], [/valkey/i, "Valkey"], [/redis/i, "Redis"], [/memcached/i, "Memcached"],
  [/dragonfly/i, "Dragonfly"], [/rabbit/i, "RabbitMQ"], [/nats/i, "NATS"], [/kafka/i, "Kafka"], [/mosquitto/i, "Mosquitto"], [/meili/i, "Meilisearch"],
  [/opensearch/i, "OpenSearch"], [/elastic/i, "Elasticsearch"], [/typesense/i, "Typesense"], [/solr/i, "Solr"]];
const motorDe = (...textos) => { const txt = textos.join(" "); const m = MOTORES.find(([r]) => r.test(txt)); return m ? m[1] : null; };
const papelDe = (unit, imagem = "") => { const txt = `${unit} ${imagem}`; const m = PAPEIS.find(([r]) => r.test(txt)); return m ? m[1] : null; };
// The main number of a version tag ("16-alpine" → 16, "v17.2" → 17), or null.
const maiorDe = (tag) => { const m = /(\d+)/.exec(String(tag || "")); return m ? Number(m[1]) : null; };

// The form of ONE unit (a container). `pre`: before an install — it works on the unit as it will be written
// and the choice is kept in S.preCustom; the install applies it once the unit exists.
async function formDaUnidade(a, u, pre, topo = null, extras = null, inst = null, modo = null) {
  const unit = u.unit;
  // The install mode being looked at: the .env the sheet shows is the one that mode would write.
  const modoPedido = pre ? (a.options || []).map((o) => `&option=${encodeURIComponent(`${o.key}=${(S.opcoes[a.id] || {})[o.key] || o.chosen}`)}`).join("") : "";
  let d = await api(`/api/custom?unit=${encodeURIComponent(unit)}${pre ? "&pre=1" : ""}${modoPedido}`);
  const guardada = pre && (S.preCustom[a.id] || {})[unit];
  if (guardada) {          // what was chosen before comes back in the form
    d = { ...d, effective: { ...d.effective, ports: guardada.ports, volumes: guardada.volumes, env: guardada.env,
                             devices: guardada.devices, caps: guardada.caps, groups: guardada.groups || d.effective.groups || [] },
          restart: guardada.restart || d.restart, limit_values: { memory: guardada.limits.memory, cpus: guardada.limits.cpus } };
  }
  // The variables of the `.env` the install is about to write, filled in with the example's values: a change here is written into that
  // .env (not into the unit), so the app starts the way it was set. The name is fixed; only the value is the person's to change.
  const envFile = (pre ? d.env_file || [] : []).map((v) => {
    const guardado = guardada && guardada.envfile && guardada.envfile[v.key];
    const valor = campo("text", guardado !== undefined && guardado !== false ? guardado : v.value, "", { "aria-label": v.key, spellcheck: "false" });
    // A value that is a global variable (`${TZ}`) is shown as the variable, as CasaOS shows `$TZ`: the install writes what it stands for
    // (the zone chosen in Settings). Writing another value gives this app one of its own.
    const resolvido = v.var ? h("span", { class: "env-resolved", title: t("envVarHint") }, `→ ${v.resolved}`) : null;
    const textoAjuda = S.lang === "pt" && v.help_pt ? v.help_pt : v.help;
    const ajuda = textoAjuda ? h("p", { class: "env-help", hidden: true }, plain(textoAjuda)) : null;
    const quePraQue = textoAjuda ? h("button", { type: "button", class: "env-q", title: t("envWhat"), "aria-label": `${t("envWhat")}: ${v.key}`, "aria-expanded": "false",
      onclick: () => alternaAjuda(ajuda, quePraQue) }, "?") : null;
    return { key: v.key, ini: v.value, valor, row: h("div", { class: "cust-row env-file", "data-kind": "env" },
      h("span", { class: "env-namebox" }, quePraQue || h("span", { class: "env-q-gap" }),
        h("input", { type: "text", value: v.key, readonly: true, class: "env-name", "aria-label": `${t("hKey")} ${v.key}` })), valor,
      h("span", { class: "env-tail" },
        h("span", { class: v.var ? "env-from env-global" : "env-from", title: v.var ? t("envVarHint") : t("envFromFile") }, v.var ? t("envVar") : ".env"),
        resolvido),
      ajuda) };
  });
  const envFileConfig = () => Object.fromEntries(envFile.filter((f) => f.valor.value !== f.ini).map((f) => [f.key, f.valor.value]));
  S.volKinds = d.volume_kinds || {};
  const G = {
    ports: grupo("ports", t("cPorts"), t("portsHint"), d.effective.ports, [t("hHost"), t("hContainer"), t("hProto"), t("hIp"), ""]),
    volumes: grupo("volumes", t("cVolumes"), t("volumesHint")(d.roots), d.effective.volumes, [t("hHost"), t("hContainer"), "", ""]),
    env: grupo("env", t("cEnv"), envFile.length ? t("custEnvFilled") : t("custEnvHint"), d.effective.env, [t("hKey"), t("hValue"), ""], envFile),
    devices: grupo("devices", t("cDevices"), t("devicesHint"), d.effective.devices),
    groups: grupo("groups", t("cGroups"), t("groupsHint"), d.effective.groups || []),
    sysctls: grupo("sysctls", t("cSysctls"), t("sysctlsHint"), d.effective.sysctls || [], [t("hKey"), t("hValue"), ""]),
  };
  // From a database's page: a published port for it, on this machine only, waiting for the person to read it and save.
  if (S.preAddPort && S.preAddPort.unit === unit) { G.ports.add({ bind: "127.0.0.1", host: S.preAddPort.host, container: S.preAddPort.container, proto: "tcp" }); S.preAddPort = null; }
  // The usual one: the video card for hardware transcoding. The render node, and the user's own groups following it in.
  const gpu = h("button", { type: "button", class: "ghost", onclick: () => {
    const tem = (g, f) => G[g].read().some(f);
    if (!tem("devices", (x) => x.path.startsWith("/dev/dri/renderD128"))) G.devices.add({ path: "/dev/dri/renderD128" });
    if (!tem("groups", (x) => x.name === "keep-groups")) G.groups.add({ name: "keep-groups" });
  } }, t("addGpu"));
  const tem = new Set(d.effective.caps.map((c) => c.name));
  const caps = [...new Set([...d.caps_ok, ...tem])].map((n) =>
    ({ n, box: h("input", { type: "checkbox", id: `cap-${unit}-${n}`, checked: tem.has(n) }) }));
  const reinicio = escolha(d.restarts.map((r) => [r, t("restartOpt")[r] ? `${t("restartOpt")[r]} (${r})` : r]), d.restart || "always");
  // Limits need the controllers delegated to the user; a field the host cannot honour is shown, disabled,
  // with the reason. Its value still goes back as it is, so what the unit already says is never "changed".
  const lv = d.limit_values || { memory: "", cpus: "" };
  let mem = lv.memory, cpus = lv.cpus;
  // The command the container runs (`Exec=`) and an init process in front of it (`RunInit=`): what the unit carries, or the person's own.
  const comando0 = d.command_override || d.command_base || "", init0 = d.init_override !== null && d.init_override !== undefined ? d.init_override : !!d.init_base;
  const campoComando = h("input", { type: "text", value: comando0, placeholder: d.command_base ? "" : t("cmdEmpty"), autocomplete: "off", spellcheck: "false", "aria-label": t("cCommand") });
  const caixaInit = h("input", { type: "checkbox", checked: init0, id: `init-${unit}` });
  const config = () => ({ ports: G.ports.read(), volumes: G.volumes.read(), env: G.env.read(), devices: G.devices.read(), groups: G.groups.read(),
    sysctls: G.sysctls.read(), command: campoComando.value.trim(), init: caixaInit.checked,
    caps: caps.filter((c) => c.box.checked).map((c) => ({ name: c.n })), restart: reinicio.value,
    limits: { memory: String(mem).trim(), cpus: String(cpus).trim() }, image: imagemConfig(), network: redeConfig(),
    ...(Object.keys(envFileConfig()).length ? { envfile: envFileConfig() } : {}) });
  // What the app uses now (when it is running here), and a limit of twice that to start from: a limit under the real use makes it restart.
  const uso = S.stats[unit];
  const usoAgora = uso && d.limits.memory ? h("p", { class: "cust-note" }, t("usingNow")(mib(uso.mem), uso.cpu.toFixed(1)), " ",
    h("button", { type: "button", class: "link", onclick: () => slMem.definir(`${Math.max(256, Math.ceil((uso.mem / 1048576) * 2 / 128) * 128)}m`) }, t("suggestLimit"))) : null;
  const slMem = limiteDeslizante(PARADAS_MEM, { nome: t("limMemory"), tipo: "mem" }, lv.memory, (v) => { mem = v; }, d.limits.memory);
  const slCpu = limiteDeslizante(PARADAS_CPU, { nome: t("limCpus"), tipo: "cpu" }, lv.cpus, (v) => { cpus = v; }, d.limits.cpu);
  const saida = h("div", { class: "cust-out", hidden: true });
  // The unit as text: what it is, and the person's own version of it. Saved as a whole file the install and every
  // update then use, instead of the repository's; the form above does not apply to a unit rewritten this way.
  const rawSec = rawUnit(a, unit, d, pre);
  const dropSec = dropinUnit(a, unit, d, pre);
  // One place to edit the unit, two ways: the person's own lines (a drop-in, the safe one, first) or the whole file (it stops following the repository).
  const editUnit = (() => {
    const abas = { drop: h("button", { type: "button", role: "tab" }, t("editMine")), raw: h("button", { type: "button", role: "tab" }, t("editWhole")) };
    const mostra = (k) => {
      dropSec.el.hidden = k !== "drop"; rawSec.el.hidden = k !== "raw";
      (k === "drop" ? dropSec.el : rawSec.el).open = true;
      for (const [x, b] of Object.entries(abas)) b.setAttribute("aria-selected", String(x === k));
    };
    abas.drop.onclick = () => mostra("drop"); abas.raw.onclick = () => mostra("raw");
    const abrirRaw = rawSec.open, abrirDrop = dropSec.open;
    rawSec.open = () => { mostra("raw"); abrirRaw(); };
    dropSec.open = () => { mostra("drop"); abrirDrop(); };
    mostra(d.custom_unit || (pre && (S.preUnit[a.id] || {})[unit] !== undefined && (S.preUnit[a.id] || {})[unit] !== false) ? "raw" : "drop");
    return h("div", { class: "cust-group tech edit-unit" }, h("h4", {}, t("editUnit")), h("div", { class: "seg", role: "tablist" }, abas.drop, abas.raw), dropSec.el, rawSec.el);
  })();
  // The image and its tag, both editable: what runs now (the drop-in's, else the version the host pinned, else the
  // repository's), and the tag a list of the registry's versions offers, or anything the person writes.
  // An install mode can run the main unit's image under a variant of the same tag ("-minimal"): the mode puts the suffix on by itself, so the
  // version here is the plain one, the list leaves the variants out, and a tag written here gets the suffix back.
  const sufixos = [...new Set((a.options || []).flatMap((o) => o.values.map((v) => v.image_suffix).filter(Boolean)))];
  const ehPrincipal = !a.main_unit || unit === a.main_unit;
  const escolhidas = Object.fromEntries((a.options || []).map((o) => [o.key, (S.opcoes[a.id] || {})[o.key] || o.chosen]));
  const sufixoAtivo = ehPrincipal ? ((a.options || []).flatMap((o) => o.values.filter((v) => v.value === escolhidas[o.key]).map((v) => v.image_suffix)).find(Boolean) || "") : "";
  const efetiva = (d.image_override || u.installed_image || u.image || "").replace(/@sha256:.*/, "");
  const [repoIni, tagIni0] = /^(.*?)(?::([^/:]+))?$/.exec(efetiva).slice(1).map((x) => x || "");
  const tagIni = sufixoAtivo && tagIni0.endsWith(sufixoAtivo) ? tagIni0.slice(0, -sufixoAtivo.length) : tagIni0;
  const lerLeitura = (rotulo, valor) => h("label", { class: "field ro" }, rotulo, h("input", { type: "text", value: valor, readonly: true }));
  const campoImagem = h("input", { type: "text", value: repoIni, spellcheck: "false", autocomplete: "off", "aria-label": t("dockerImage") });
  const campoTag = h("input", { type: "text", value: tagIni, spellcheck: "false", autocomplete: "off", role: "combobox", "aria-expanded": "false",
    placeholder: u.templated || !tagIni ? t("latestPinned") : "", "aria-label": t("dockerTag") });
  // The versions the registry offers: the newest few in a list of our own (a datalist only shows what matches what is typed,
  // which hides all but one once a version is in the field). Opening with no version chosen fills in the newest.
  const lista = h("ul", { class: "combo-list", role: "listbox" });
  lista.hidden = true;
  let tagBase = tagIni, automatica = !tagIni;       // `tagBase`: what the field says when untouched, so that is not a change
  const fecha = () => { lista.hidden = true; campoTag.setAttribute("aria-expanded", "false"); };
  let quantas = 0;
  const abre = () => { if (!quantas) return; lista.hidden = false; campoTag.setAttribute("aria-expanded", "true");
    document.addEventListener("click", fecha, { once: true }); };
  const seta = h("button", { type: "button", class: "combo-arrow", "aria-label": t("dockerTag"),
    onclick: (ev) => { ev.stopPropagation(); lista.hidden ? abre() : fecha(); } });
  campoTag.addEventListener("input", () => { automatica = false; });
  const carregaTags = async () => {
    let versoes = [];
    try { versoes = ((await api(`/api/tags?image=${encodeURIComponent(campoImagem.value.trim())}`)).tags || []).filter((v) => !(ehPrincipal && sufixos.some((sf) => v.endsWith(sf)))); }
    catch (e) { /* no list: the tag can still be typed */ }
    quantas = versoes.length;
    fill(lista, ...versoes.map((v) => h("li", { role: "option" }, h("button", { type: "button",
      onclick: (ev) => { ev.stopPropagation(); campoTag.value = v; automatica = false; fecha(); } }, v))));
    if (versoes.length && automatica && !campoTag.value.trim() || (versoes.length && automatica && campoImagem.value.trim() !== repoIni)) {
      campoTag.value = versoes[0];
      if (campoImagem.value.trim() === repoIni) tagBase = versoes[0];
    }
  };
  campoImagem.addEventListener("change", carregaTags);
  carregaTags();
  // The network: one of the `.network` units that exist; left as it was it writes nothing.
  // A combo, like the version's: pick one of the networks that exist, or write a name, and a new network is made for it.
  const redes = d.networks || [];
  const redeIni = d.network_override || d.network_base || "__default";
  const rotuloRede = (n) => (n === "__default" ? t("lkNetDefault") : n.replace(/\.network$/, ""));
  const rede = h("input", { type: "text", value: rotuloRede(redeIni), spellcheck: "false", autocomplete: "off", role: "combobox", "aria-expanded": "false", "aria-label": t("lkNetwork") });
  // What the field says, as a value for the unit: a listed name is its `.network`, a name of its own gets the suffix, empty is "as it was".
  const valorRede = () => {
    const txt = rede.value.trim();
    if (!txt) return redeIni;
    const achada = redes.find((n) => rotuloRede(n) === txt);
    if (achada) return achada;
    return /\.network$/.test(txt) ? txt : `${txt}.network`;
  };
  const redeNova = () => { const v = valorRede(); return v !== "__default" && !redes.includes(v) ? v : null; };
  const listaRede = h("ul", { class: "combo-list", role: "listbox" });
  listaRede.hidden = true;
  const fechaRede = () => { listaRede.hidden = true; rede.setAttribute("aria-expanded", "false"); };
  const abreRede = () => { listaRede.hidden = false; rede.setAttribute("aria-expanded", "true"); document.addEventListener("click", fechaRede, { once: true }); };
  fill(listaRede, ...redes.map((n) => h("li", { role: "option" }, h("button", { type: "button",
    onclick: (ev) => { ev.stopPropagation(); rede.value = rotuloRede(n); fechaRede(); avisoRede(); } }, rotuloRede(n)))));
  const setaRede = h("button", { type: "button", class: "combo-arrow", "aria-label": t("lkNetwork"),
    onclick: (ev) => { ev.stopPropagation(); listaRede.hidden ? abreRede() : fechaRede(); } });
  const notaRede = h("p", { class: "cust-note" }, t("lkNetworkHint"));
  function avisoRede() { const n = redeNova(); notaRede.textContent = n ? (pre ? t("lkNetworkNewPre") : t("lkNetworkNew")(n.replace(/\.network$/, ""))) : t("lkNetworkHint"); }
  rede.addEventListener("input", avisoRede);
  const redeConfig = () => { const v = valorRede(); return v !== redeIni || d.network_override ? v : ""; };
  const imagemConfig = () => {
    const tag = campoTag.value.trim();
    const ref = campoImagem.value.trim() + (tag ? `:${tag}${sufixoAtivo && !tag.endsWith(sufixoAtivo) ? sufixoAtivo : ""}` : "");
    const mudou = campoImagem.value.trim() !== repoIni || campoTag.value.trim() !== tagBase;
    return mudou || d.image_override ? ref : "";          // untouched: the unit, and its pinned version, are left alone
  };
  // A database, cache or queue beside the app: a new major version can leave its data unreadable, and its port is for the app, not the network.
  const aux = !!a.main_unit && unit !== a.main_unit, papel = aux ? papelDe(unit, repoIni) : null;
  const avisoMaior = h("p", { class: "cust-alert", role: "alert", hidden: true }), avisoPorta = h("p", { class: "cust-alert", role: "alert", hidden: true });
  const avisos = () => {
    if (!papel) return;
    const antes = maiorDe(tagBase), agora = maiorDe(campoTag.value);
    const muda = antes !== null && agora !== null && antes !== agora;
    avisoMaior.hidden = !muda; if (muda) avisoMaior.textContent = t("warnMajor")(t(`role_${papel}`), antes, agora);
    const aberta = G.ports.read().some((x) => !x.opaque && !x.raw && x.host);
    avisoPorta.hidden = !aberta; if (aberta) avisoPorta.textContent = t("warnDbPort")(t(`role_${papel}`));
  };
  // The screen in sections (Required, General, Access, Data, Resources, Advanced): one at a time, each with a dot when something in it
  // changed (or is wrong) and a bar that says what changed and puts it back.
  const iniG = Object.fromEntries(Object.keys(G).map((g) => [g, JSON.stringify(G[g].read())]));
  const gr = (g, r) => ({ r, alvo: G[g].el, mudou: () => JSON.stringify(G[g].read()) !== iniG[g], restaurar: () => G[g].restaurar() });
  const capsIni = JSON.stringify([...tem].sort()), reinicioIni = reinicio.value;
  const campos = {
    geral: [{ r: `${t("dockerImage")} · ${t("dockerTag")}`, alvo: campoImagem, mudou: () => campoImagem.value.trim() !== repoIni || campoTag.value.trim() !== tagBase,
      restaurar: () => { campoImagem.value = repoIni; campoTag.value = tagBase; } }, ...(topo ? topo.campos.look : [])],
    acesso: [...(topo ? topo.campos.web : []), { r: t("lkNetwork"), alvo: rede, mudou: () => valorRede() !== redeIni, restaurar: () => { rede.value = rotuloRede(redeIni); avisoRede(); } }, gr("ports", t("cPorts"))],
    dados: [gr("volumes", t("cVolumes")), gr("env", t("cEnv")), ...(envFile.length ? [{ r: ".env", alvo: envFile[0].valor, mudou: () => Object.keys(envFileConfig()).length > 0,
      restaurar: () => envFile.forEach((f) => { f.valor.value = f.ini; }) }] : [])],
    recursos: [{ r: t("limMemory"), alvo: slMem, mudou: () => slMem.mudou(), restaurar: () => slMem.restaurar() }, { r: t("limCpus"), alvo: slCpu, mudou: () => slCpu.mudou(), restaurar: () => slCpu.restaurar() },
      gr("devices", t("cDevices")), gr("groups", t("cGroups"))],
    avancado: [{ r: t("cCommand"), alvo: campoComando, mudou: () => campoComando.value.trim() !== comando0.trim(), restaurar: () => { campoComando.value = comando0; } },
      { r: t("cInit"), alvo: caixaInit, mudou: () => caixaInit.checked !== init0, restaurar: () => { caixaInit.checked = init0; } },
      gr("sysctls", t("cSysctls")),
      { r: t("cRestart"), alvo: reinicio, mudou: () => reinicio.value !== reinicioIni, restaurar: () => { reinicio.value = reinicioIni; } },
      { r: t("cCaps"), alvo: null, mudou: () => JSON.stringify(caps.filter((c) => c.box.checked).map((c) => c.n).sort()) !== capsIni, restaurar: () => caps.forEach((c) => { c.box.checked = tem.has(c.n); }) }],
  };
  // For a new instance the container name is the field that names it: written, it makes a new draft (`app-<what follows the base name>`).
  let nomeContainer = lerLeitura(t("containerName"), unit);
  if (inst && inst.renomear) {
    const entrada = h("input", { type: "text", value: unit, spellcheck: "false", autocomplete: "off", "aria-label": t("containerName") });
    const nota = h("p", { class: "cust-note" }, t("instNameHint")(inst.prefixo));
    entrada.addEventListener("change", async () => {
      const v = entrada.value.trim();
      if (v === unit) return;
      entrada.disabled = true;
      const erro = await inst.renomear(v);
      if (erro) { entrada.disabled = false; entrada.value = unit; nota.textContent = erro; nota.classList.add("bad"); }
    });
    nomeContainer = h("div", {}, h("label", { class: "field" }, t("containerName"), entrada), nota);
  }
  const paineis = {
    geral: [modo, d.base_changed ? callout("warn", t("baseChanged")) : null, d.pending ? callout("info", t("pendingNote")) : null, d.override ? h("p", { class: "cust-note" }, `${t("filePath")}: ${d.file}`) : null,
      h("div", { class: "cust-group" }, h("h4", {}, t("cImage")),
        h("div", { class: "cust-two" }, h("label", { class: "field" }, t("dockerImage"), campoImagem), h("label", { class: "field" }, t("dockerTag"), h("div", { class: "combo" }, campoTag, seta, lista))),
        h("p", { class: "cust-note" }, t("tagHint")), sufixoAtivo ? h("p", { class: "cust-note" }, t("suffixNote")(sufixoAtivo)) : null, avisoMaior, nomeContainer),
      topo ? topo.look : null],
    acesso: [topo ? topo.web : null, h("label", { class: "field" }, t("lkNetwork"), h("div", { class: "combo" }, rede, setaRede, listaRede)), notaRede, avisoPorta, G.ports.el,
      h("div", { class: "cust-presets" }, h("button", { type: "button", class: "ghost", title: t("onlyHereHint"), onclick: () => G.ports.set(G.ports.read().map((p) => (p.opaque || p.raw ? p : { ...p, bind: "127.0.0.1" }))) }, t("onlyHere")),
        h("span", { class: "cust-note" }, t("onlyHereHint")))],
    dados: [G.volumes.el, G.env.el, !pre && a.has_data ? cartaoBackups(a) : null],
    recursos: [G.devices.el, h("div", { class: "cust-presets" }, gpu), S.ociRuntime && S.ociRuntime !== "crun" ? callout("warn", t("gpuRuntime")(S.ociRuntime)) : null, G.groups.el,
      h("div", { class: "cust-group" }, h("h4", {}, t("cLimits")), h("p", { class: "cust-note" }, d.limits.memory && d.limits.cpu ? t("limitsHint") : t("limitsOff")),
        usoAgora, slMem, slCpu)],
    avancado: [d.mode_dropin ? h("details", { class: "cust-group tech mode-adds", open: true }, h("summary", {}, t("modeAdds")), h("p", { class: "cust-note" }, t("modeAddsHint")),
        h("pre", { class: "mode-text" }, d.mode_dropin.trim())) : null,
      editUnit,
      h("div", { class: "cust-group" }, h("h4", {}, t("cRun")),
        h("label", { class: "field" }, t("cCommand"), campoComando), h("p", { class: "cust-note" }, t("cmdHint")),
        h("label", { class: "check" }, caixaInit, ` ${t("cInit")}`), h("p", { class: "cust-note" }, t("initHint"))),
      h("div", { class: "cust-group" }, h("h4", {}, t("cRestart")), reinicio),
      G.sysctls.el,
      h("details", { class: "cust-group tech adv", open: caps.some((c) => c.box.checked) },
        h("summary", {}, t("cCaps")), h("p", { class: "cust-note" }, t("capsHint")),
        h("div", { class: "caps" }, ...caps.map((c) => h("label", { class: "check cap", for: `cap-${unit}-${c.n}`, title: t("capInfo")[c.n] || c.n },
          c.box, h("span", {}, c.n, t("capInfo")[c.n] ? h("small", {}, t("capInfo")[c.n]) : null))))),
      ],
  };
  const ordem = [...(extras && extras.length ? ["obrig"] : []), "geral", "acesso", "dados", "recursos", "avancado"];
  const nomes = { obrig: t("secObrig"), geral: t("secGeral"), acesso: t("secAcesso"), dados: t("secDados"), recursos: t("secRecursos"), avancado: t("secAvancado") };
  const erros = Object.fromEntries(ordem.map((k) => [k, []]));
  const uls = Object.fromEntries(ordem.map((k) => [k, h("ul", { class: "cust-errors cust-live", hidden: true })]));
  const caixas = Object.fromEntries(ordem.map((k) => [k, h("div", { class: "cust-sec", role: "tabpanel", hidden: true },
    uls[k], ...(k === "obrig" ? extras : paineis[k]))]));
  const abas = h("nav", { class: "cust-secs", role: "tablist" }), barra = h("div", { class: "cust-changes", hidden: true });
  let ativa = ordem[0];
  const botaoAba = Object.fromEntries(ordem.map((k) => [k, h("button", { type: "button", role: "tab", "data-sec": k, onclick: () => irPara(k) }, nomes[k])]));
  const faltam = () => (extras || []).filter((x) => String(x.tagName || x.tag || "").toLowerCase() === "input" && (x.required || (x.attrs && x.attrs.required !== undefined)) && !String(x.value || "").trim());
  const mudados = (k) => (campos[k] || []).filter((c) => c.mudou());
  const classe = (msg) => (/^(porta|port|PublishPort)|\b(porta|port)\b/i.test(msg) ? "acesso" : /rede|network/i.test(msg) ? "acesso" : /^volume|vari[aá]vel|\.env|env/i.test(msg) ? "dados"
    : /dispositivo|device|grupo|group|mem[oó]ria|memory|cpu/i.test(msg) ? "recursos" : /capabilit|permiss|rein[ií]cio|restart/i.test(msg) ? "avancado" : "geral");
  function pintaBarra() {
    const lista = mudados(ativa);
    barra.hidden = !lista.length;
    fill(barra, h("span", {}, t("changedHere")), ...lista.map((c) => h("button", { type: "button", class: "chg", title: t("restoreField"),
      onclick: () => { c.restaurar(); recalc(); } }, `${c.r} ↺`)));
  }
  function recalc() {
    for (const k of ordem) {
      const m = mudados(k);
      for (const c of campos[k] || []) if (c.alvo && c.alvo.classList) c.alvo.classList.toggle("changed", m.includes(c));
      botaoAba[k].classList.toggle("changed", m.length > 0);
      botaoAba[k].classList.toggle("bad", erros[k].length > 0 || (k === "obrig" && faltam().length > 0));
    }
    pintaBarra();
    avisos();
    if (api2.aoMudar) api2.aoMudar();
  }
  function irPara(k) {
    ativa = k;
    for (const x of ordem) { caixas[x].hidden = x !== k; botaoAba[x].setAttribute("aria-selected", String(x === k)); }
    pintaBarra();
  }
  const el = h("form", { class: "cust", onsubmit: (ev) => ev.preventDefault() }, abas, barra, ...ordem.map((k) => caixas[k]), saida);
  fill(abas, ...ordem.map((k) => botaoAba[k]));
  irPara(ordem[0]);
  // What is wrong, as the person types: the server's own check (the preview), a moment after the last change, shown at the top of the
  // section it belongs to and as a red dot on its tab.
  let espera = null, vez = 0;
  async function validaAgora() {
    if (!$("custom").open) return;                  // the sheet was closed (a draft goes with it): nothing to check
    const minha = ++vez;
    let r;
    try { r = await api("/api/custom/preview", { unit, config: config(), ...(pre ? { pre: true } : {}) }); } catch (e) { return; }
    if (minha !== vez) return;
    for (const k of ordem) erros[k] = [];
    for (const m of r.errors || []) erros[classe(m)].push(m);
    for (const k of ordem) {
      const ul = uls[k];
      ul.hidden = !erros[k].length;
      fill(ul, ...erros[k].map((m) => h("li", {}, m)));
    }
    recalc();
  }
  const agenda = () => { recalc(); clearTimeout(espera); espera = setTimeout(validaAgora, 700); };
  for (const ev of ["input", "change", "click"]) el.addEventListener(ev, agenda);
  const api2 = { aoMudar: null };

  async function previa() {
    saida.hidden = false;
    try {
      const r = await api("/api/custom/preview", { unit, config: config(), ...(pre ? { pre: true } : {}) });
      fill(saida,
        r.errors.length ? h("ul", { class: "cust-errors" }, ...r.errors.map((e) => h("li", {}, e))) : null,
        r.warnings.length ? h("ul", { class: "cust-warn" }, ...r.warnings.map((w) => h("li", {}, w))) : null,
        r.changed ? h("details", { open: true }, h("summary", {}, t("fileToWrite")), h("pre", {}, r.text))
                  : (r.errors.length ? null : h("p", { class: "cust-note" }, t("nothingChanged"))),
        r.generated ? h("details", {}, h("summary", {}, t("generated")), h("pre", {}, r.generated)) : null);
      if (r.errors.length) irPara(classe(r.errors[0]));
      return r;
    } catch (e) { fill(saida, h("p", { class: "note" }, String(e.message))); return { errors: [String(e.message)], changed: false }; }
  }
  // What an imported file puts in the form: each group of rows, the permissions, the restart policy, the limits, the image, the network.
  const importar = (c) => {
    const ignorados = [];
    if (!c || typeof c !== "object") return ignorados;
    for (const g of ["ports", "volumes", "env", "devices", "groups", "sysctls"]) if (Array.isArray(c[g])) G[g].set(c[g].filter((x) => x && typeof x === "object"));
    if (Array.isArray(c.caps)) {
      const nomes = new Set(c.caps.map((x) => x && x.name));
      caps.forEach((k) => { k.box.checked = nomes.has(k.n); });
      for (const n of nomes) if (n && !caps.some((k) => k.n === n)) ignorados.push(`${t("cCaps")}: ${n}`);
    }
    if (typeof c.restart === "string" && d.restarts.includes(c.restart)) reinicio.value = c.restart;
    if (c.limits && typeof c.limits === "object") {
      if (typeof c.limits.memory === "string") slMem.definir(c.limits.memory);
      if (typeof c.limits.cpus === "string") slCpu.definir(c.limits.cpus);
    }
    if (typeof c.image === "string" && c.image) { const m = /^(.*?)(?::([^/:]+))?$/.exec(c.image); campoImagem.value = m[1]; campoTag.value = m[2] || ""; }
    if (typeof c.network === "string" && c.network) { rede.value = rotuloRede(c.network); avisoRede(); }
    if (c.envfile && typeof c.envfile === "object") envFile.forEach((f) => { if (typeof c.envfile[f.key] === "string") f.valor.value = c.envfile[f.key]; });
    recalc(); agenda();
    return ignorados;
  };
  recalc();
  const restaurarTudo = () => { for (const k of ordem) for (const c of campos[k] || []) if (c.mudou()) c.restaurar(); recalc(); };
  const mudancas = () => ordem.flatMap((k) => mudados(k).map((c) => ({ sec: k, r: c.r })));
  return { unit, el, d, config, previa, saida, guardada: !!guardada, raw: rawSec, drop: dropSec, mudancas, restaurarTudo, faltam, irPara, recalc, importar, temErro: () => ordem.some((k) => erros[k].length) || faltam().length > 0, set aoMudar(f) { api2.aoMudar = f; } };
}

// The `.container` as text, in the Customize screen: read it, change it, check it, keep it as the person's own.
function rawUnit(a, unit, d, pre) {
  d = { unit_source: "", repo_text: "", ...d };
  const salvo = pre && (S.preUnit[a.id] || {})[unit];
  const inicial = salvo !== undefined && salvo !== false ? salvo : d.unit_source;
  const area = h("textarea", { class: "raw", rows: 18, spellcheck: false, "aria-label": `${unit}.container`, id: `raw-${unit}` });
  area.value = inicial;
  const saida = h("div", { class: "cust-out" });
  const ack = h("input", { type: "checkbox", id: `rawack-${unit}` });
  const ackLinha = h("label", { class: "check", hidden: true }, ack, ` ${t("rawAck")}`);
  const estado = h("p", { class: "cust-note" });
  const atual = () => area.value;
  const difere = () => area.value.trim() !== d.repo_text.trim();
  const editado = () => area.value !== d.unit_source;          // against what is saved (installed) now
  const marca = () => { estado.textContent = difere() ? t("rawDiff") : t("rawSame"); };
  area.addEventListener("input", marca);
  marca();
  async function revisar() {
    let r;
    try { r = await api("/api/custom/unit-check", { unit, text: area.value }); }
    catch (e) { fill(saida, h("p", { class: "note" }, String(e.message))); return { errors: [String(e.message)], warnings: [] }; }
    fill(saida,
      r.errors.length ? h("ul", { class: "cust-errors" }, ...r.errors.map((x) => h("li", {}, x))) : null,
      r.warnings.length ? h("ul", { class: "cust-warn" }, ...r.warnings.map((x) => h("li", {}, x))) : null,
      !r.errors.length && !r.warnings.length ? h("p", { class: "cust-note" }, t("rawOk")) : null);
    ackLinha.hidden = !r.warnings.length;
    return r;
  }
  const el = h("details", { class: "cust-group tech raw-sec", open: !!d.custom_unit || (salvo !== undefined && salvo !== false) },
    h("summary", {}, t("rawTitle")),
    h("p", { class: "cust-note" }, d.custom_unit ? t("rawCustom") : t("rawRepo")),
    callout("warn", t("rawWarn")),
    area, estado,
    h("div", { class: "row" },
      h("button", { type: "button", class: "ghost", onclick: revisar }, t("rawCheck")),
      h("button", { type: "button", class: "ghost", onclick: () => { area.value = d.repo_text; marca(); } }, t("rawRestore")),
      h("button", { type: "button", class: "ghost", onclick: async () => {
        try { await navigator.clipboard.writeText(area.value); estado.textContent = t("rawCopied"); } catch (e) { /* no clipboard here */ }
      } }, t("rawCopy"))),
    saida, ackLinha,
    d.installed_text ? h("details", {}, h("summary", {}, t("rawRunning")),
      h("pre", {}, d.installed_text + (d.text ? `\n# ---- ${d.file} ----\n${d.text}` : ""))) : null);
  return { el, value: atual, difere, editado, revisar, ack: () => ack.checked, open: () => { el.open = true; }, colocar: (texto) => { area.value = texto; marca(); el.open = true; } };
}

// The person's own lines for a unit, as a Quadlet drop-in (`60-custom.conf`) beside the generated ones: they win over the mode's and the form's, and
// survive an update. Nothing in the repository changes. Saved with the install (before it) or at once (after it).
function dropinUnit(a, unit, d, pre) {
  const salvo = pre && (S.preDrop[a.id] || {})[unit];
  const guardado = d.custom_dropin || "";
  const inicial = salvo !== undefined && salvo !== false ? salvo : guardado;
  const area = h("textarea", { class: "raw drop", rows: 8, spellcheck: false, "aria-label": t("dpTitle"), id: `drop-${unit}`, placeholder: "[Container]\nEnvironment=KEY=value\n" });
  area.value = inicial;
  const saida = h("div", { class: "cust-out" });
  const ack = h("input", { type: "checkbox", id: `dropack-${unit}` });
  const ackLinha = h("label", { class: "check", hidden: true }, ack, ` ${t("rawAck")}`);
  const difere = () => area.value.trim() !== guardado.trim();
  async function revisar() {
    let r;
    try { r = await api("/api/custom/dropin-check", { unit, text: area.value }); }
    catch (e) { fill(saida, h("p", { class: "note" }, String(e.message))); return { errors: [String(e.message)], warnings: [] }; }
    fill(saida,
      r.errors.length ? h("ul", { class: "cust-errors" }, ...r.errors.map((x) => h("li", {}, x))) : null,
      r.warnings.length ? h("ul", { class: "cust-warn" }, ...r.warnings.map((x) => h("li", {}, x))) : null,
      !r.errors.length && !r.warnings.length ? h("p", { class: "cust-note" }, r.empty ? t("dpEmpty") : t("rawOk")) : null);
    ackLinha.hidden = !r.warnings.length;
    return r;
  }
  const el = h("details", { class: "cust-group tech drop-sec", open: !!guardado || (salvo !== undefined && salvo !== false) },
    h("summary", {}, t("dpTitle")),
    h("p", { class: "cust-note" }, t("dpHint")),
    area,
    h("div", { class: "row" },
      h("button", { type: "button", class: "ghost", onclick: revisar }, t("rawCheck")),
      h("button", { type: "button", class: "ghost", onclick: () => { area.value = guardado; saida.textContent = ""; } }, t("dpUndo"))),
    saida, ackLinha);
  return { el, value: () => area.value, difere, revisar, ack: () => ack.checked, open: () => { el.open = true; }, colocar: (texto) => { area.value = texto; el.open = true; } };
}

// What the person sees: a sheet over the page, a tab per container, the fields of the chosen one, and the
// one thing to do at the bottom — Install (before the install) or Save and apply.
// Appearance and address, at the top of the app's own tab in the Customize sheet: the name the app shows, its icon (the address the
// icon comes from, which the field shows, or a path to a file on this server) and the colour behind it, and where Open goes. Everything
// is saved with the sheet, and anything left empty is the app's own default.
function formAparencia(a) {
  const lk = a.look || {};
  const campo = (rotulo, el) => h("label", { class: "field" }, rotulo, el);
  // The name shows as the field's own text, like the image's: written back as it is, it is no custom title at all.
  const nomeOriginal = a.name_default || a.name;
  const titulo = h("input", { type: "text", value: lk.title || nomeOriginal, placeholder: nomeOriginal, maxlength: "60", "aria-label": t("lkTitle") });
  // The icon in use: where it came from when the person set it, else the manifest's own (a path on this panel).
  const semV = (u) => String(u || "").replace(/\?v=\d+$/, "");        // the `?v=` is the file's date, there for the browser's cache: not for the person to read
  const iconeIni = semV(lk.icon_src || (a.icon_default || a.icon || ""));
  const campoIcone = h("input", { type: "text", value: iconeIni, spellcheck: "false", autocomplete: "off", "aria-label": t("lkIconUrl") });
  const img = h("img", { src: a.icon || "", alt: "", referrerpolicy: "no-referrer" });
  const placa = h("span", { class: "plate lg" }, img);
  decoratePlate(placa, a, img);
  // The logo for the theme: only an app with an `icon-dark.*` has the choice. The preview shows it at once.
  let tema = (lk.icon_theme === "light" || lk.icon_theme === "dark") ? lk.icon_theme : "";
  const tema0 = tema;
  const aplicaTema = () => logoEscuro(placa, { ...a, icon_cfg: { ...(a.icon_cfg || {}), bg: cor, bg2: cor2 }, look: { ...lk, icon_theme: tema } }, img);
  const campoTema = a.icon_dark ? h("select", { "aria-label": t("lkLogoTheme") },
    h("option", { value: "" }, t("lkLogoAuto")), h("option", { value: "light" }, t("lkLogoLight")), h("option", { value: "dark" }, t("lkLogoDark"))) : null;
  if (campoTema) { campoTema.value = tema; campoTema.addEventListener("change", () => { tema = campoTema.value; aplicaTema(); }); }
  // The colour: the swatch and the hex beside it say the same thing, and either one sets it.
  // The colour: a swatch and its hexadecimal, and optionally a second pair, which makes a gradient. Either of a pair sets it.
  const padraoApp = a.icon_cfg || {};          // the colours the app's manifest asks for: where the sheet starts, until the person picks others
  let cor0 = lk.icon_bg || padraoApp.bg || "", cor = cor0, cor20 = lk.icon_bg ? lk.icon_bg2 || "" : (padraoApp.bg2 || ""), cor2 = cor20;
  const par = (valor, rotulo, aoMudar) => {
    const seletor = h("input", { type: "color", value: valor || "#ffffff", "aria-label": rotulo });
    const hex = h("input", { type: "text", value: valor, placeholder: "#rrggbb", maxlength: "7", spellcheck: "false", autocomplete: "off", class: "hex", "aria-label": `${rotulo} (hex)` });
    seletor.addEventListener("input", () => { hex.value = seletor.value; aoMudar(seletor.value); });
    hex.addEventListener("input", () => {
      const v = hex.value.trim();
      if (/^#[0-9a-fA-F]{6}$/.test(v)) { seletor.value = v.toLowerCase(); aoMudar(v.toLowerCase()); } else if (!v) aoMudar("");
    });
    return { seletor, hex };
  };
  const pinta = () => {
    placa._cor = !!cor;
    if (img._info) img._aplica(img._info);         // the tone may change with the colour (a full-bleed logo takes a plate)
    if (cor) { placa.setAttribute("data-custom", "1"); placa.style.setProperty("--bgc", fundoIcone(cor, cor2)); } else placa.removeAttribute("data-custom");
    aplicaTema();                                  // the logo version follows the colour chosen
  };
  aplicaTema();
  // With no colour chosen, the swatch and the hint show the icon's own default (a tile icon's colour), not a blank.
  const rgbHex = (txt) => { const m = /rgb\((\d+), (\d+), (\d+)\)/.exec(txt || ""); return m ? `#${[1, 2, 3].map((i) => (+m[i]).toString(16).padStart(2, "0")).join("")}` : ""; };
  const c1 = par(cor, t("lkIconBg"), (v) => { cor = v; if (!cor) cor2 = ""; mostra(); pinta(); mostraPadrao(); });
  function mostraPadrao() {
    const p = rgbHex(placa._tile);
    c1.hex.placeholder = p || "#rrggbb";
    if (!cor && p) { c1.seletor.value = p; c1.hex.value = p; }       // the default is real text, to select and copy; it is not a chosen colour until it is changed
    c1.hex.classList.toggle("is-default", !cor && !!p);
  }
  mostraPadrao();
  img.addEventListener("load", mostraPadrao);
  const c2 = par(cor2, t("lkIconBg2"), (v) => { cor2 = v; pinta(); });
  const campoCor = c1.seletor, campoHex = c1.hex;
  const grupo2 = h("span", { class: "look-color-2" }, h("span", { class: "look-color-label" }, "→"), c2.seletor, c2.hex);
  const degrade = h("button", { type: "button", class: "link", onclick: () => {
    if (cor2 || !cor) { cor2 = ""; c2.hex.value = ""; } else { cor2 = "#7b9bff"; c2.hex.value = cor2; c2.seletor.value = cor2; }
    mostra(); pinta(); } }, "");
  const semCor = h("button", { type: "button", class: "link", onclick: () => { cor = ""; cor2 = ""; c1.hex.value = ""; c2.hex.value = ""; mostra(); pinta(); mostraPadrao(); } }, t("lkIconBgNone"));
  // The second pair and the gradient button follow the first colour: with none there is nothing to blend.
  function mostra() {
    grupo2.hidden = !cor2;
    degrade.hidden = !cor;
    degrade.textContent = cor2 ? t("lkNoGradient") : t("lkGradient");
  }
  mostra();
  // The Web UI: a row for each network the app is reached on (the tailnet's, the local one, or both), with that address as the hint.
  const w0 = webuiDe(a), modo = acessoDe(a), x0 = a.web[0] || {};
  const alvos = [];
  if (modo !== "local") alvos.push(["tailnet", t("lkOpenTailnet"), x0.tailnet || ""]);
  if (modo !== "tailnet") alvos.push(["local", t("lkOpenLocal"), x0.local || ""]);
  const linhas = alvos.map(([id, rotulo, url]) => {
    let u = null;
    try { u = new URL(url); } catch (e) { /* no usable address */ }
    const p0 = w0[id] || {};
    const nome = (r) => `${r} (${rotulo})`;
    const esquema = h("select", { "aria-label": nome(t("lkScheme")) }, h("option", { value: "" }, `${u ? u.protocol.replace(":", "") : "http"} (${t("lkDefault")})`),
      h("option", { value: "http" }, "http"), h("option", { value: "https" }, "https"));
    esquema.value = p0.scheme || "";
    // The fields hold the address Open goes to, as real text (selectable, copyable): what is set, or else the app's own default.
    // What equals the default is read back as "not set", so the default is never saved as if it were a choice.
    const dHost = u ? u.hostname : "", dPorta = u ? (u.port || (u.protocol === "https:" ? "443" : "80")) : "80", dCaminho = u ? (u.pathname || "/") : "/";
    const host = h("input", { type: "text", value: p0.host || dHost, placeholder: dHost || "host", spellcheck: "false", autocomplete: "off", "aria-label": nome(t("lkHost")) });
    const porta = h("input", { type: "text", inputmode: "numeric", value: p0.port ? String(p0.port) : dPorta, placeholder: dPorta, "aria-label": nome(t("lkPort")) });
    const caminho = h("input", { type: "text", value: p0.path || dCaminho, placeholder: dCaminho, spellcheck: "false", autocomplete: "off", "aria-label": nome(t("lkPath")) });
    const sem = (v, padrao) => (v.trim() === padrao ? "" : v.trim());
    const ler = () => ({ scheme: esquema.value, host: sem(host.value, dHost), port: sem(porta.value, dPorta), path: sem(caminho.value, dCaminho) });
    const el = h("div", { class: "web-row" }, h("div", { class: "web-net" }, rotulo),
      h("div", { class: "web-ui" }, esquema, host, h("span", { class: "web-colon" }, ":"), porta, caminho));
    const aplicar = (w) => { esquema.value = (w && w.scheme) || ""; host.value = (w && w.host) || dHost; porta.value = w && w.port ? String(w.port) : dPorta; caminho.value = (w && w.path) || dCaminho; };
    const reset = () => { esquema.value = p0.scheme || ""; host.value = p0.host || dHost; porta.value = p0.port ? String(p0.port) : dPorta; caminho.value = p0.path || dCaminho; };
    return { id, el, ler, reset, aplicar, inicial: { scheme: p0.scheme || "", host: p0.host || "", port: p0.port ? String(p0.port) : "", path: p0.path || "" } };
  });
  const aviso = h("p", { class: "cust-note", role: "status" });
  const look = h("div", { class: "look cust-group" },
    h("h4", {}, t("tabLook")),
    campo(t("lkTitle"), titulo),
    h("div", { class: "look-icon" }, placa,
      h("div", { class: "look-icon-fields" },
        campo(t("lkIconUrl"), campoIcone),
        ...(campoTema ? [campo(t("lkLogoTheme"), campoTema)] : []),
        h("div", { class: "look-color" }, h("span", { class: "look-color-label" }, t("lkIconBg")), campoCor, campoHex, grupo2, degrade, semCor))),
    h("p", { class: "cust-note" }, t("lkIconHint")),
    aviso);
  const web = h("div", { class: "cust-group" }, h("h4", {}, t("lkWebUi")),
    ...linhas.map((l) => l.el),
    h("p", { class: "cust-note" }, t("lkWebHint")));
  const el = h("div", { class: "look" }, look, web);
  // A network not shown now (the rule changed) keeps what was saved for it.
  const webui = () => ({ ...Object.fromEntries(["tailnet", "local"].filter((id) => w0[id] && !linhas.some((l) => l.id === id)).map((id) => [id, w0[id]])),
    ...Object.fromEntries(linhas.map((l) => [l.id, l.ler()])) });
  const tituloProprio = () => (titulo.value.trim() === nomeOriginal ? "" : titulo.value.trim());
  const atual = () => ({ title: tituloProprio(), icon_bg: cor, icon_bg2: cor2, icon_theme: tema, webui: webui() });
  const inicial = JSON.stringify({ title: lk.title || "", icon_bg: cor0, icon_bg2: cor20, icon_theme: tema0, webui: { ...Object.fromEntries(["tailnet", "local"].filter((id) => w0[id] && !linhas.some((l) => l.id === id)).map((id) => [id, w0[id]])),
    ...Object.fromEntries(linhas.map((l) => [l.id, l.inicial])) } });
  // True when something was saved (so the screen knows to reload). An icon field left as it was is no change; the manifest's own
  // address written back puts the original icon again; anything else is fetched (https://…) or read (a path), and an error stops the save.
  const salvar = async () => {
    let mudou = false;
    const ic = campoIcone.value.trim();
    if (ic !== iconeIni.trim()) {
      mudou = true;
      aviso.textContent = t("working");
      try {
        if (!ic || ic === semV(a.icon_default)) await api("/api/look/icon", { app: a.id, remove: true });
        else await api("/api/look/icon", { app: a.id, url: ic });
        aviso.textContent = "";
      } catch (e) { aviso.textContent = String(e.message); throw e; }
    }
    if (JSON.stringify(atual()) !== inicial) { await api("/api/look", { app: a.id, ...atual() }); mudou = true; }
    return mudou;
  };
  // What the "changes" bar of the sheet follows: each part of the look, what it was, and how to put it back.
  const iniWeb = JSON.stringify(webui());
  const campos = {
    look: [
      { r: t("lkTitle"), alvo: titulo, mudou: () => titulo.value.trim() !== (lk.title || nomeOriginal).trim(), restaurar: () => { titulo.value = lk.title || nomeOriginal; } },
      { r: t("lkIconUrl"), alvo: campoIcone, mudou: () => campoIcone.value.trim() !== iconeIni.trim(), restaurar: () => { campoIcone.value = iconeIni; } },
      ...(campoTema ? [{ r: t("lkLogoTheme"), alvo: campoTema, mudou: () => tema !== tema0, restaurar: () => { tema = tema0; campoTema.value = tema0; aplicaTema(); } }] : []),
      { r: t("lkIconBg"), alvo: campoHex, mudou: () => cor !== cor0 || cor2 !== cor20,
        restaurar: () => { cor = cor0; cor2 = cor20; c1.hex.value = cor0; c2.hex.value = cor20; if (cor0) c1.seletor.value = cor0; mostra(); pinta(); mostraPadrao(); } }],
    web: [{ r: t("lkWebUi"), alvo: web, mudou: () => JSON.stringify(webui()) !== iniWeb, restaurar: () => linhas.forEach((l) => l.reset()) }],
  };
  // The look as a file (export) and from a file (import).
  const exportar = () => ({ ...atual(), icon: campoIcone.value.trim() });
  const importar = (l) => {
    if (!l || typeof l !== "object") return;
    titulo.value = typeof l.title === "string" && l.title ? l.title : (lk.title || nomeOriginal);
    campoIcone.value = typeof l.icon === "string" && l.icon ? l.icon : iconeIni;
    cor = /^#[0-9a-fA-F]{6}$/.test(l.icon_bg || "") ? l.icon_bg.toLowerCase() : ""; cor2 = cor && /^#[0-9a-fA-F]{6}$/.test(l.icon_bg2 || "") ? l.icon_bg2.toLowerCase() : "";
    c1.hex.value = cor; c2.hex.value = cor2; if (cor) c1.seletor.value = cor; if (cor2) c2.seletor.value = cor2;
    mostra(); pinta(); mostraPadrao();
    if (campoTema) { tema = l.icon_theme === "light" || l.icon_theme === "dark" ? l.icon_theme : ""; campoTema.value = tema; aplicaTema(); }
    if (l.webui && typeof l.webui === "object") for (const r of linhas) if (l.webui[r.id] && typeof l.webui[r.id] === "object") r.aplicar(l.webui[r.id]);
  };
  return { el, look, web, campos, salvar, exportar, importar };
}

// The settings of a service: its .env, as the .example files lay it out. An
// optional setting ships commented out; ticking it turns it on, unticking an
// active one comments it out again. Only what changed is sent.
// The box for one setting, by the type its .env.example declares (`# type: number`): the right input
// for the browser to validate, and `read()` for what goes back. A value the type would not hold
// (the file says `4G` for a number) stays a text box, so opening the form never blanks it.
const unquote = (v) => String(v).trim().replace(/^["']|["']$/g, "");
function envInput(e, id) {
  const tipo = e.type || "text";
  if (tipo === "bool" && e.bool) {
    const [on, off] = e.bool;
    const el = h("input", { id, type: "checkbox", checked: unquote(e.value).toLowerCase() === on.toLowerCase(), disabled: !e.active });
    return { el, read: () => (el.checked ? on : off) };
  }
  const v = unquote(e.value);
  const servePara = { number: v === "" || (v.trim() !== "" && !Number.isNaN(Number(v))),
                      email: true, url: true, ip: true, password: true }[tipo];
  const html = !servePara ? (e.sensitive ? "password" : "text")
    : { password: "password", number: "number", email: "email", url: "url" }[tipo] || (e.sensitive ? "password" : "text");
  const el = h("input", { id, type: html, value: e.value, autocomplete: "off", disabled: !e.active,
                          step: html === "number" ? "any" : null,
                          pattern: tipo === "ip" && servePara ? "[0-9A-Fa-f:.]+" : null,
                          title: tipo === "ip" ? "IPv4 / IPv6" : null });
  return { el, read: () => el.value };
}

// The "?" of an env variable: one explanation open at a time (opening another closes the previous one).
let ajudaAberta = null;
function alternaAjuda(texto, botao) {
  if (ajudaAberta && ajudaAberta.texto !== texto) { ajudaAberta.texto.hidden = true; ajudaAberta.botao.setAttribute("aria-expanded", "false"); }
  texto.hidden = !texto.hidden;
  botao.setAttribute("aria-expanded", String(!texto.hidden));
  ajudaAberta = texto.hidden ? null : { texto, botao };
}

const envHelp = (e) => (S.lang === "pt" && e.help_pt ? e.help_pt : e.help);

// A text box with the line numbers beside it (the .env as text): the numbers follow what is typed and the scroll.
function editorComNumeros(valor) {
  const numeros = h("pre", { class: "ed-nums", "aria-hidden": "true" });
  const area = h("textarea", { class: "ed-area", spellcheck: "false", autocomplete: "off", wrap: "off", rows: 12 });
  area.value = valor;
  const conta = () => { numeros.textContent = Array.from({ length: Math.max(area.value.split("\n").length, 1) }, (_, i) => i + 1).join("\n"); };
  area.addEventListener("input", conta);
  area.addEventListener("scroll", () => { numeros.scrollTop = area.scrollTop; });
  conta();
  return { el: h("div", { class: "ed" }, numeros, area), area, valor0: valor };
}

async function upload(a, input) {
  const f = input.files[0];
  if (!f) return;
  busy(true);
  out(`${t("working")}\n`);
  try {
    const r = await fetch(`/api/backup/upload?app=${encodeURIComponent(a.id)}`, {
      method: "POST", body: f,
      headers: { "X-QH-Store": "1", "Content-Type": "application/octet-stream" },
    });
    const d = await r.json();
    out(r.ok ? `${d.file}\n${t("done")}\n` : `${d.error}\n`, true);
  } catch (e) { out(String(e.message), true); }
  finally { busy(false); showBackups(a); }
}

const fsTime = (iso) => (iso ? new Date(iso).toLocaleString(S.lang === "pt" ? "pt-BR" : "en-GB") : "—");

// The name an instance would get: the pattern the others already follow, one step on. Instances end in a number
// ("casa2" → "casa3"), else the first free number from 2 (`memos` → `memos-2`). It is a suggestion, in the field.
// Only an instance that exists counts: the unrecorded draft of an earlier sheet (listed by the catalog, not installed) does not use a name up.
function suggestInstanceName(a) {
  const reais = S.apps.filter((x) => x.installed || !x.instance_of);
  const ids = new Set(reais.map((x) => x.id));
  const usados = reais.filter((x) => x.instance_of === a.id).map((x) => x.id.slice(a.id.length + 1));
  const alvo = usados.map((n) => /^(.*?)(\d+)$/.exec(n)).filter(Boolean).sort((x, y) => Number(y[2]) - Number(x[2]))[0];
  let prefixo = alvo ? alvo[1] : "", n = alvo ? Number(alvo[2]) + 1 : 2;
  while (ids.has(`${a.id}-${prefixo}${n}`)) n++;
  return `${prefixo}${n}`;
}

// The two tabs of an app's window: the log and the console, as CasaOS has them.
// The unit as the catalog knows it, and the app it belongs to.
const unidadeInfo = (unit) => { for (const a of S.apps) { const u = a.units.find((x) => x.unit === unit); if (u) return { a, u }; } return null; };

function unitTabs(unit, ativa) {
  const aba = (k, rotulo, abrir) => h("button", { type: "button", role: "tab", "aria-selected": String(ativa === k), onclick: () => { if (ativa !== k) abrir(unit); } }, rotulo);
  const info = unidadeInfo(unit);
  const banco = info && info.u.db;
  return h("div", { class: "unit-tabs", role: "tablist" }, aba("console", t("console"), showConsole), aba("logs", t("logs"), showLogs),
    banco ? aba("db", t("dbCreds"), showDbCreds) : null, aba("history", t("history"), showHistory));
}

// A read-only field with its copy button, and an eye when it is a secret.
function campoCopiavel(rotulo, valor, secreto = false) {
  const entrada = h("input", { type: secreto ? "password" : "text", readonly: true, value: valor, "aria-label": rotulo });
  const copiar = h("button", { type: "button", class: "ghost", title: t("copy"), onclick: () => navigator.clipboard.writeText(valor).then(() => { copiar.textContent = t("copied"); setTimeout(() => { copiar.textContent = t("copy"); }, 1500); }) }, t("copy"));
  const olho = secreto ? h("button", { type: "button", class: "ghost", onclick: () => { const oculto = entrada.type === "password"; entrada.type = oculto ? "text" : "password"; olho.textContent = oculto ? t("hide") : t("show"); } }, t("show")) : null;
  return h("div", { class: "cred db-cred" }, h("label", {}, rotulo), entrada, olho, copiar);
}

// The dumps of a database: the list, the button to take one while it runs, and the restore that asks for the database name.
async function cartaoDumps(unit, c) {
  let lista = [];
  try { lista = (await api(`/api/dumps?unit=${encodeURIComponent(unit)}`)).dumps || []; } catch (e) { lista = []; }
  const linhas = lista.slice(0, 8).map((x) => {
    const confirma = h("input", { type: "text", placeholder: c.database, autocomplete: "off", "aria-label": t("dumpType") });
    const ir = h("button", { type: "button", class: "danger", disabled: true, onclick: async () => {
      await follow(() => api("/api/db/restore", { unit, file: x.file, confirm: confirma.value.trim() }));
    } }, t("dumpRestoreNow"));
    confirma.addEventListener("input", () => { ir.disabled = confirma.value.trim() !== c.database; });
    const caixa = h("div", { class: "dump-confirm", hidden: true }, h("p", { class: "cust-note" }, t("dumpRestoreNote")(c.database)), confirma, ir);
    return h("div", { class: "dump-row" },
      h("div", { class: "cfg-bk" },
        h("span", {}, new Date(x.date * 1000).toLocaleString(S.lang === "pt" ? "pt-BR" : "en")), h("span", { class: "muted" }, tamanho(x.size)),
        h("a", { class: "button ghost", href: `/api/db/dump/file?unit=${encodeURIComponent(unit)}&file=${encodeURIComponent(x.file)}`, download: x.file }, `⬇ ${t("download")}`),
        h("button", { type: "button", class: "ghost", onclick: () => { caixa.hidden = !caixa.hidden; } }, t("dumpRestore"))), caixa);
  });
  return h("div", { class: "cust-group" }, h("h4", {}, t("dumpTitle")), h("p", { class: "cust-note" }, t("dumpNote")),
    ...(linhas.length ? linhas : [h("p", { class: "muted" }, t("dumpNone"))]),
    h("div", { class: "row" }, h("button", { type: "button", onclick: async () => { await follow(() => api("/api/db/dump", { unit })); showDbCreds(unit); } }, t("dumpNow"))));
}

// -- Operations (the history of what the panel and `qh` did) and Events (what the containers did), as panes ----------

const quandoDe = (seg) => fsTime(new Date(seg * 1000).toISOString());

// The history, newest first; a click opens the output of that run in the same viewer the logs use. `pagina` adds the app filter.
function opsPane(appId, pagina) {
  const lista = h("div", { class: "ops-list" }), detalhe = h("div", { class: "ops-detail" });
  let filtro = appId;
  const abrir = async (e) => {
    try {
      const d = await api(`/api/history/${encodeURIComponent(e.id)}`);
      fill(detalhe, h("p", { class: "muted" }, `${t("act")[d.action] || d.action} · ${appName(d.app)} · ${t("from")} ${d.from || "?"}`),
        logPane(d.id || e.id, { texto: d.output || "—", nome: `${d.action}-${d.app}` }));
    } catch (err) { fill(detalhe, h("p", { class: "bad" }, String(err.message))); }
  };
  const desenhar = (entries) => {
    const linha = (e) => {
      const tr = h("tr", { tabindex: "0", class: "run" },
        h("td", {}, quandoDe(e.start)),
        !filtro && h("td", {}, appName(e.app)),
        h("td", {}, t("act")[e.action] || e.action, e.unit && e.unit !== e.app ? ` (${e.unit})` : ""),
        h("td", { class: e.rc === 0 ? "ok" : "bad" }, e.rc === 0 ? "✓" : `✗ ${e.rc ?? "?"}${e.rolled_back ? ` ↩ ${t("rolledBack")}` : ""}`),
        h("td", {}, `${Math.max(0, Math.round(e.end - e.start))}s`));
      tr.onclick = () => abrir(e);
      tr.onkeydown = (ev) => { if (ev.key === "Enter") abrir(e); };
      return tr;
    };
    fill(lista, entries.length
      ? h("table", { class: "hist" }, h("tr", {}, h("th", {}, t("when")), !filtro && h("th", {}, "App"), h("th", {}, t("what")), h("th", {}, t("result")), h("th", {}, t("took"))), ...entries.map(linha))
      : vazio(t("noHistory"), t("opsEmptyHelp"), t("goStore"), () => setView("store")));
    rotularTabelas(lista);
  };
  const carregar = async () => {
    fill(detalhe);
    S.opsUltimo = S.opsUltimo || {};
    if (!S.opsUltimo[filtro || ""]) fill(lista, esqueleto(4));
    const chave = filtro || "";
    const antes = S.opsUltimo[chave];
    if (antes) desenhar(antes.entries);                 // the last answer at once; the new one replaces it only if it differs
    try {
      const resp = await api(`/api/history?limit=200${filtro ? `&app=${encodeURIComponent(filtro)}` : ""}`);
      S.opsUltimo[chave] = resp;
      if (!antes || JSON.stringify(antes.entries) !== JSON.stringify(resp.entries)) desenhar(resp.entries);
    } catch (e) { fill(lista, h("p", { class: "note" }, String(e.message))); }
  };
  const apps = [["", t("allApps")], ["_host", t("hostName")], ...installed().map((a) => [a.id, a.name])];
  const sel = h("select", { "aria-label": "App" }, ...apps.map(([v, r]) => h("option", { value: v }, r)));
  sel.value = filtro || "";
  sel.addEventListener("change", () => { filtro = sel.value || null; S.histApp = filtro; carregar(); });
  carregar();
  return h("div", { class: "opspane" }, pagina ? h("div", { class: "row logsrc" }, h("label", {}, "App "), sel) : null, detalhe, lista);
}

// The container events of the last hour, newest first, in the same viewer.
function eventsPane() {
  const corpo = h("div", {}, esqueleto(4));
  let mostrado = null;
  // what the page already knows is shown at once; the answer that follows replaces it only when it says something else
  const pintar = (eventos) => {
    const nome = (e) => { const a = S.apps.find((x) => x.units.some((u) => u.unit === e.unit)); return a ? a.name : e.container; };
    const linhas = (eventos || []).map((e) => `${new Date(e.t * 1000).toLocaleTimeString(S.lang === "pt" ? "pt-BR" : "en-GB")}  ${nome(e)}  ${t("wEv")[e.kind] || e.kind}${e.text ? ` (${e.text})` : ""}`);
    const chave = linhas.join("\n");
    if (chave === mostrado) return;
    mostrado = chave;
    fill(corpo, linhas.length ? logPane("events", { texto: chave, nome: "events" }) : vazio(t("wEventsNone"), t("evEmptyHelp")));
  };
  if (S.events) pintar(S.events);
  api("/api/events").then((r) => { S.events = r.events; pintar(r.events); }).catch((e) => { if (mostrado === null) fill(corpo, h("p", { class: "bad" }, String(e.message))); });
  return h("div", {}, h("p", { class: "muted" }, t("mActivityHint")), corpo);
}

// The Records page: the log of a source, the operations, the events, the server's own console.
function pageTabs(ativa) {
  const aba = (k, rotulo) => h("button", { type: "button", role: "tab", "aria-selected": String(ativa === k),
    onclick: () => { if (ativa !== k) { S.logTab = k; S.logMounted = null; renderLogsPage(); } } }, rotulo);
  return h("div", { class: "unit-tabs", role: "tablist" }, aba("logs", t("tabLogsOnly")), aba("ops", t("opsTab")), aba("events", t("eventsTab")), aba("console", t("consoleServer")));
}

// The log of a source in a window over the page (nothing is navigated away from): the same viewer, live, closed with the window.
function abrirJanelaLogs(fonte, titulo) {
  closeLogs();
  $("lw-title").textContent = titulo || fonte;
  fill($("lw-body"), logPane(fonte));
  $("logwin").showModal();
}

// -- console ------------------------------------------------------------------
// A terminal over a WebSocket, with no library: the pty on the server does the line editing, and
// this keeps the screen. It understands what a shell with TERM=dumb sends — \r, \n, backspace, tab
// — and drops the colour and cursor sequences. Full-screen programs (vim, top) are out of reach.

const ANSI = /\x1b\[[0-9;?]*[ -\/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[@-Z\\-_]/g;
const TERM_LINES = 2000;

function termNew() { return { lines: [""], row: 0, col: 0, pend: "" }; }

function termFeed(term, chunk) {
  let s = term.pend + chunk;
  term.pend = "";
  // An escape sequence cut by the end of a chunk waits for the next one.
  const i = s.lastIndexOf("\x1b");
  if (i >= 0 && i > s.length - 16 && !/^(\x1b\[[0-9;?]*[ -\/]*[@-~]|\x1b\][^\x07]*\x07|\x1b[@-Z\\-_])/.test(s.slice(i))) {
    term.pend = s.slice(i);
    s = s.slice(0, i);
  }
  s = s.replace(ANSI, "");
  const put = (ch) => {
    const l = term.lines[term.row];
    term.lines[term.row] = l.slice(0, term.col).padEnd(term.col, " ") + ch + l.slice(term.col + 1);
    term.col++;
  };
  for (const ch of s) {
    if (ch === "\n") {
      term.row++;
      if (term.row >= term.lines.length) term.lines.push("");
    } else if (ch === "\r") term.col = 0;
    else if (ch === "\b") term.col = Math.max(0, term.col - 1);
    else if (ch === "\t") { do put(" "); while (term.col % 8); }
    else if (ch >= " " && ch !== "\x7f") put(ch);
  }
  if (term.lines.length > TERM_LINES) {
    const cortar = term.lines.length - TERM_LINES;
    term.lines.splice(0, cortar);
    term.row = Math.max(0, term.row - cortar);
  }
  return term;
}


// -- the screen grid: for what draws the whole screen (tmux, and the agent inside it) ----------------------------------
// The line engine above drops every cursor sequence, which is right for a shell and wrong for a program that paints. This one keeps a
// rows x cols grid of cells (a character and a style) and understands the usual xterm subset: cursor moves, erase, insert/delete,
// scroll regions, the alternate screen, colours (16, 256 and 24-bit), save/restore, bracketed paste and the answers a program asks for.
const TERM_PAL = ["#000000", "#cd3131", "#0dbc79", "#e5e510", "#2472c8", "#bc3fbc", "#11a8cd", "#e5e5e5",
                  "#666666", "#f14c4c", "#23d18b", "#f5f543", "#3b8eea", "#d670d6", "#29b8db", "#ffffff"];
const TERM_DEF = "00000||";
const TERM_CSI = /\x1b\[([?>!=<]?)([0-9;:]*)([ -\/]*)([@-~])/y;
const TERM_OSC = /\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)/y;
const TERM_ESC = /\x1b([()#*+][ -~]|[^\[\]()#*+])/y;
const TERM_FULL = /^(?:\x1b\[[0-9;:?<>!=]*[ -\/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[()#*+][ -~]|\x1b[^\[\]()#*+])/;

function termColor(n) {
  if (n < 16) return TERM_PAL[n] || "";
  if (n < 232) { n -= 16; const v = [0, 95, 135, 175, 215, 255]; return `rgb(${v[Math.floor(n / 36) % 6]},${v[Math.floor(n / 6) % 6]},${v[n % 6]})`; }
  const g = 8 + (n - 232) * 10;
  return `rgb(${g},${g},${g})`;
}

function termGridNew(rows, cols) {
  const t = { g: true, rows, cols, pend: "", row: 0, col: 0, wrap: false, a: { b: 0, d: 0, i: 0, u: 0, r: 0, f: "", g: "" }, key: TERM_DEF, bg: TERM_DEF,
              saved: null, main: null, curOn: true, app: false, bp: false, top: 0, bot: rows - 1, reply: null, cells: [] };
  t.cells = Array.from({ length: rows }, () => termBlank(t));
  return t;
}
const termBlank = (t) => Array.from({ length: t.cols }, () => [" ", t.bg]);

function termGridResize(t, rows, cols) {
  if (rows === t.rows && cols === t.cols) return;
  t.rows = rows; t.cols = cols;
  while (t.cells.length > rows) t.cells.shift();
  while (t.cells.length < rows) t.cells.push(termBlank(t));
  for (let r = 0; r < rows; r++) {
    const l = t.cells[r];
    if (l.length > cols) l.length = cols;
    while (l.length < cols) l.push([" ", t.bg]);
  }
  t.row = Math.min(t.row, rows - 1); t.col = Math.min(t.col, cols - 1); t.wrap = false;
  t.top = 0; t.bot = rows - 1; t.main = null;
}

function termSgr(t, ps) {
  const a = t.a;
  if (!ps.length) ps = [0];
  for (let i = 0; i < ps.length; i++) {
    const p = ps[i] | 0;
    if (p === 0) Object.assign(a, { b: 0, d: 0, i: 0, u: 0, r: 0, f: "", g: "" });
    else if (p === 1) a.b = 1; else if (p === 2) a.d = 1; else if (p === 3) a.i = 1; else if (p === 4) a.u = 1; else if (p === 7) a.r = 1;
    else if (p === 22) { a.b = 0; a.d = 0; } else if (p === 23) a.i = 0; else if (p === 24) a.u = 0; else if (p === 27) a.r = 0;
    else if (p >= 30 && p <= 37) a.f = termColor(p - 30); else if (p === 39) a.f = "";
    else if (p >= 40 && p <= 47) a.g = termColor(p - 40); else if (p === 49) a.g = "";
    else if (p >= 90 && p <= 97) a.f = termColor(p - 90 + 8); else if (p >= 100 && p <= 107) a.g = termColor(p - 100 + 8);
    else if (p === 38 || p === 48) {
      const k = p === 38 ? "f" : "g";
      if (ps[i + 1] === 5) { a[k] = termColor(ps[i + 2] | 0); i += 2; }
      else if (ps[i + 1] === 2) { a[k] = `rgb(${ps[i + 2] | 0},${ps[i + 3] | 0},${ps[i + 4] | 0})`; i += 4; }
    }
  }
  t.key = `${a.b}${a.d}${a.i}${a.u}${a.r}|${a.f}|${a.g}`;
  t.bg = `00000||${a.g}`;
}

function termScroll(t, n, up) {
  for (let k = 0; k < n; k++) {
    if (up) { t.cells.splice(t.top, 1); t.cells.splice(t.bot, 0, termBlank(t)); }
    else { t.cells.splice(t.bot, 1); t.cells.splice(t.top, 0, termBlank(t)); }
  }
}
function termLf(t) {
  t.wrap = false;
  if (t.row === t.bot) termScroll(t, 1, true);
  else if (t.row < t.rows - 1) t.row++;
}
function termPut(t, ch) {
  if (t.wrap) { t.col = 0; termLf(t); }
  t.cells[t.row][t.col] = [ch, t.key];
  if (t.col >= t.cols - 1) t.wrap = true; else t.col++;
}
function termFill(t, r, from, to) {
  const l = t.cells[r];
  for (let c = Math.max(0, from); c <= Math.min(t.cols - 1, to); c++) l[c] = [" ", t.bg];
}
function termAlt(t, on) {
  if (on && !t.main) {
    t.main = { cells: t.cells, row: t.row, col: t.col, top: t.top, bot: t.bot };
    t.cells = Array.from({ length: t.rows }, () => termBlank(t)); t.row = 0; t.col = 0; t.top = 0; t.bot = t.rows - 1;
  } else if (!on && t.main) {
    const m = t.main; t.main = null;
    t.cells = m.cells; t.row = Math.min(m.row, t.rows - 1); t.col = Math.min(m.col, t.cols - 1); t.top = 0; t.bot = t.rows - 1;
  }
  t.wrap = false;
}

function termCsi(t, pre, params, f) {
  const ps = params ? params.replace(/:/g, ";").split(";").map((x) => (x === "" ? 0 : parseInt(x, 10) || 0)) : [];
  const n = ps[0] || 1;
  if (pre === "?") {
    if (f !== "h" && f !== "l") return;
    const on = f === "h";
    for (const p of ps) {
      if (p === 1049 || p === 1047 || p === 47) { if (p === 1049 && on) t.saved = { row: t.row, col: t.col, a: { ...t.a } }; termAlt(t, on); if (p === 1049 && !on && t.saved) { t.row = Math.min(t.saved.row, t.rows - 1); t.col = Math.min(t.saved.col, t.cols - 1); } }
      else if (p === 25) t.curOn = on; else if (p === 1) t.app = on; else if (p === 2004) t.bp = on;
    }
    return;
  }
  if (pre) return;
  const clampR = (r) => Math.max(0, Math.min(t.rows - 1, r)), clampC = (c) => Math.max(0, Math.min(t.cols - 1, c));
  switch (f) {
    case "A": t.row = clampR(t.row - n); t.wrap = false; break;
    case "B": case "e": t.row = clampR(t.row + n); t.wrap = false; break;
    case "C": case "a": t.col = clampC(t.col + n); t.wrap = false; break;
    case "D": t.col = clampC(t.col - n); t.wrap = false; break;
    case "E": t.row = clampR(t.row + n); t.col = 0; t.wrap = false; break;
    case "F": t.row = clampR(t.row - n); t.col = 0; t.wrap = false; break;
    case "G": case "`": t.col = clampC(n - 1); t.wrap = false; break;
    case "d": t.row = clampR(n - 1); t.wrap = false; break;
    case "H": case "f": t.row = clampR((ps[0] || 1) - 1); t.col = clampC((ps[1] || 1) - 1); t.wrap = false; break;
    case "J": {
      const m = ps[0] || 0;
      if (m === 0) { termFill(t, t.row, t.col, t.cols); for (let r = t.row + 1; r < t.rows; r++) termFill(t, r, 0, t.cols); }
      else if (m === 1) { for (let r = 0; r < t.row; r++) termFill(t, r, 0, t.cols); termFill(t, t.row, 0, t.col); }
      else for (let r = 0; r < t.rows; r++) termFill(t, r, 0, t.cols);
      break;
    }
    case "K": { const m = ps[0] || 0; if (m === 0) termFill(t, t.row, t.col, t.cols); else if (m === 1) termFill(t, t.row, 0, t.col); else termFill(t, t.row, 0, t.cols); break; }
    case "L": if (t.row >= t.top && t.row <= t.bot) for (let k = 0; k < n; k++) { t.cells.splice(t.bot, 1); t.cells.splice(t.row, 0, termBlank(t)); } break;
    case "M": if (t.row >= t.top && t.row <= t.bot) for (let k = 0; k < n; k++) { t.cells.splice(t.row, 1); t.cells.splice(t.bot, 0, termBlank(t)); } break;
    case "P": { const l = t.cells[t.row]; l.splice(t.col, n); while (l.length < t.cols) l.push([" ", t.bg]); break; }
    case "@": { const l = t.cells[t.row]; l.splice(t.col, 0, ...Array.from({ length: n }, () => [" ", t.bg])); l.length = t.cols; break; }
    case "X": termFill(t, t.row, t.col, t.col + n - 1); break;
    case "S": termScroll(t, n, true); break;
    case "T": termScroll(t, n, false); break;
    case "m": termSgr(t, ps); break;
    case "r": { const a = (ps[0] || 1) - 1, b = (ps[1] || t.rows) - 1; if (a < b && b < t.rows) { t.top = a; t.bot = b; } t.row = 0; t.col = 0; t.wrap = false; break; }
    case "s": t.saved = { row: t.row, col: t.col, a: { ...t.a } }; break;
    case "u": if (t.saved) { t.row = Math.min(t.saved.row, t.rows - 1); t.col = Math.min(t.saved.col, t.cols - 1); } break;
    case "c": if (t.reply) t.reply("\x1b[?62;c"); break;
    case "n": if (t.reply) t.reply(ps[0] === 6 ? `\x1b[${t.row + 1};${t.col + 1}R` : "\x1b[0n"); break;
    default: break;
  }
}

function termGridFeed(t, chunk) {
  let s = t.pend + chunk;
  t.pend = "";
  const m0 = s.lastIndexOf("\x1b");
  if (m0 >= 0 && m0 > s.length - 256 && !TERM_FULL.test(s.slice(m0))) { t.pend = s.slice(m0); s = s.slice(0, m0); }
  let i = 0;
  while (i < s.length) {
    const ch = s[i];
    if (ch === "\x1b") {
      let m;
      TERM_CSI.lastIndex = i;
      if ((m = TERM_CSI.exec(s))) { termCsi(t, m[1], m[2], m[4]); i = TERM_CSI.lastIndex; continue; }
      TERM_OSC.lastIndex = i;
      if (TERM_OSC.exec(s)) { i = TERM_OSC.lastIndex; continue; }
      TERM_ESC.lastIndex = i;
      if ((m = TERM_ESC.exec(s))) {
        const c = m[1];
        if (c === "7") t.saved = { row: t.row, col: t.col, a: { ...t.a } };
        else if (c === "8") { if (t.saved) { t.row = Math.min(t.saved.row, t.rows - 1); t.col = Math.min(t.saved.col, t.cols - 1); } }
        else if (c === "M") { if (t.row === t.top) termScroll(t, 1, false); else if (t.row > 0) t.row--; }
        else if (c === "D") termLf(t);
        else if (c === "E") { t.col = 0; termLf(t); }
        else if (c === "c") { t.cells = Array.from({ length: t.rows }, () => termBlank(t)); t.row = 0; t.col = 0; t.main = null; }
        i = TERM_ESC.lastIndex; continue;
      }
      i++; continue;
    }
    const cp = s.codePointAt(i), c = String.fromCodePoint(cp);
    i += c.length;
    if (c === "\n" || c === "\x0b" || c === "\x0c") termLf(t);
    else if (c === "\r") { t.col = 0; t.wrap = false; }
    else if (c === "\b") { t.col = Math.max(0, t.col - 1); t.wrap = false; }
    else if (c === "\t") { t.col = Math.min(t.cols - 1, (Math.floor(t.col / 8) + 1) * 8); t.wrap = false; }
    else if (c >= " " && c !== "\x7f") termPut(t, c);
  }
  return t;
}

// Paints the grid into the <pre>: runs of the same style share one span; the cursor is a span of its own.
function termGridPaint(tela, t) {
  const out = [];
  const run = (txt, key) => {
    if (!txt) return;
    if (key === TERM_DEF) { out.push(txt); return; }
    const [fl, f, g] = key.split("|");
    const el = document.createElement("span");
    el.textContent = txt;
    let fg = f, bg = g;
    if (fl[4] === "1") { const x = fg; fg = bg || "#000"; bg = x || "#ddd"; }
    if (fg) el.style.color = fg;
    if (bg) el.style.backgroundColor = bg;
    if (fl[0] === "1") el.style.fontWeight = "700";
    if (fl[1] === "1") el.style.opacity = ".65";
    if (fl[2] === "1") el.style.fontStyle = "italic";
    if (fl[3] === "1") el.style.textDecoration = "underline";
    out.push(el);
  };
  for (let r = 0; r < t.rows; r++) {
    const l = t.cells[r];
    let fim = l.length - 1;
    while (fim >= 0 && l[fim][0] === " " && l[fim][1] === TERM_DEF) fim--;
    if (t.curOn && r === t.row) fim = Math.max(fim, t.col);
    let txt = "", key = null;
    for (let c = 0; c <= fim; c++) {
      if (t.curOn && r === t.row && c === t.col) {
        run(txt, key); txt = ""; key = null;
        const el = document.createElement("span"); el.className = "cur"; el.textContent = l[c][0]; out.push(el);
        continue;
      }
      if (l[c][1] !== key) { run(txt, key); txt = ""; key = l[c][1]; }
      txt += l[c][0];
    }
    run(txt, key);
    if (r < t.rows - 1) out.push("\n");
  }
  fill(tela, ...out);
}

// What a key sends to a terminal, or null when it is not ours (a shortcut of the browser's).
function termKey(ev, app) {
  const k = ev.key;
  if (ev.ctrlKey && !ev.altKey && !ev.metaKey && k.length === 1 && /[a-z]/i.test(k)) {
    if (k.toLowerCase() === "c" && typeof getSelection === "function" && String(getSelection()).length) return null;   // a copy
    if (k.toLowerCase() === "v") return null;                                                            // a paste
    return String.fromCharCode(k.toUpperCase().charCodeAt(0) - 64);
  }
  if (ev.ctrlKey || ev.metaKey || ev.altKey) return null;
  if (k === "Tab" && ev.shiftKey) return "\x1b[Z";
  const seta = app ? "O" : "[";
  return { Enter: "\r", Backspace: "\x7f", Tab: "\t", Escape: "\x1b", ArrowUp: `\x1b${seta}A`, ArrowDown: `\x1b${seta}B`,
           ArrowRight: `\x1b${seta}C`, ArrowLeft: `\x1b${seta}D`, Home: app ? "\x1bOH" : "\x1b[H", End: app ? "\x1bOF" : "\x1b[F", Delete: "\x1b[3~",
           PageUp: "\x1b[5~", PageDown: "\x1b[6~", Insert: "\x1b[2~" }[k]
    ?? (k.length === 1 ? k : null);
}

// A terminal on a WebSocket: `unit` is an app's unit, or "host" for the server itself.
function consolePane(unit) {
  const grade = unit.startsWith("sandbox-");                  // a sandbox runs tmux and the agent: a program that paints the whole screen
  const term = grade ? termGridNew(28, 100) : termNew();
  const tela = h("pre", { class: grade ? "term grid" : "term", tabindex: "0", "aria-label": t("console") });
  const estado = h("span", { class: "muted" }, t("logConnecting"));
  const enviar = (d) => { if (S.termWs && S.termWs.readyState === 1) S.termWs.send(JSON.stringify({ t: "in", d })); };
  const pintar = () => {
    S.termTimer = null;
    if (grade) { termGridPaint(tela, term); return; }
    // The caret: a block over the character under it (or an empty one at the end of the line), so the text itself is unchanged.
    const ls = term.lines, r = Math.min(term.row, ls.length - 1), c = term.col, linha = ls[r];
    const antes = ls.slice(0, r).concat([linha.slice(0, c)]).join("\n");
    const depois = linha.slice(c + 1) + (r < ls.length - 1 ? "\n" + ls.slice(r + 1).join("\n") : "");
    fill(tela, antes, h("span", { class: "cur" }, linha.slice(c, c + 1)), depois);
    tela.scrollTop = tela.scrollHeight;
  };
  tela.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape" && quadro.classList.contains("term-full")) { ev.preventDefault(); cheia.click(); return; }
    const d = termKey(ev, grade && term.app);
    if (d === null || d === undefined) return;
    ev.preventDefault();
    enviar(d);
  });
  tela.addEventListener("paste", (ev) => {
    ev.preventDefault();
    const texto = ((ev.clipboardData || {}).getData || (() => ""))("text").replace(/\r?\n/g, "\r");
    enviar(grade && term.bp ? `\x1b[200~${texto}\x1b[201~` : texto);      // bracketed paste: the agent takes a paste as one block, not as many Enter
  });
  const atalho = (rotulo, d) => h("button", { type: "button", class: "ghost", onclick: () => { enviar(d); tela.focus(); } }, rotulo);
  const shell = S.termShell || "auto";
  const escolha = h("span", { class: "seg shell-pick", role: "group", "aria-label": t("consoleShell") },
    ...[["auto", t("consoleShellAuto")], ["sh", "Sh"], ["bash", "Bash"]].map(([v, r]) =>
      h("button", { type: "button", class: shell === v ? "on" : "", "aria-pressed": String(shell === v),
                    onclick: () => { if (shell !== v) { S.termShell = v; showConsole(unit); } } }, r)));
  const cheia = h("button", { type: "button", class: "ghost", onclick: () => {
    const ligada = quadro.classList.toggle("term-full");
    cheia.textContent = ligada ? t("consoleFullExit") : t("consoleFull");
    tela.focus();
    setTimeout(ajusta, 60);
  } }, t("consoleFull"));
  // The commands the app declares (app.json scripts) for this container: a click types the line into the terminal and runs it.
  const dono = S.apps.find((x) => x.units.some((u) => u.unit === unit));
  const scripts = ((dono && dono.scripts) || []).filter((x) => x.unit === unit);
  const botoesScripts = scripts.length ? h("div", { class: "row scripts-row" }, h("span", { class: "muted" }, t("scriptsLabel")),
    ...scripts.map((x) => h("button", { type: "button", class: "ghost", title: x.command, onclick: () => { enviar(`${x.command}\r`); tela.focus(); } }, askText(x.name)))) : null;
  const quadro = h("div", { class: "consolepane" },
    h("div", { class: "row" }, unit.startsWith("sandbox-") ? null : escolha, atalho("Ctrl-C", "\x03"), atalho("Ctrl-D", "\x04"), atalho("Tab", "\t"), cheia, estado),
    botoesScripts, h("p", { class: "help" }, unit === "host" ? t("consoleHostHint") : grade ? t("consoleHintGrid") : t("consoleHint")), tela);
  const proto = (typeof location !== "undefined" && location.protocol === "https:") ? "wss" : "ws";
  const ws = new WebSocket(`${proto}://${(typeof location !== "undefined" && location.host) || ""}/api/shell?unit=${encodeURIComponent(unit)}&shell=${shell}`);
  S.termWs = ws;
  // The grid follows the pane: columns from its width, rows from its height when full screen (28 otherwise); the pty is told, and tmux redraws.
  const ajusta = () => {
    if (!grade || !tela.isConnected || typeof tela.clientWidth !== "number") return;
    const sonda = h("pre", { class: "term term-probe", "aria-hidden": "true" }, "0".repeat(20));
    quadro.append(sonda);
    const caixa = sonda.getBoundingClientRect();
    sonda.remove();
    const cw = caixa.width / 20, ch = caixa.height;
    if (!(cw > 1 && ch > 1)) return;
    const cs = getComputedStyle(tela), folgaX = (parseFloat(cs.paddingLeft) || 0) + (parseFloat(cs.paddingRight) || 0), folgaY = (parseFloat(cs.paddingTop) || 0) + (parseFloat(cs.paddingBottom) || 0);
    const cols = Math.max(40, Math.min(300, Math.floor((tela.clientWidth - folgaX) / cw)));
    const rows = quadro.classList.contains("term-full") ? Math.max(10, Math.min(90, Math.floor((tela.clientHeight - folgaY) / ch))) : 28;
    if (cols === term.cols && rows === term.rows) return;
    termGridResize(term, rows, cols);
    if (ws.readyState === 1) { ws.send(JSON.stringify({ t: "size", c: cols, r: rows })); redesenha(); }
    pintar();
  };
  // In the microVM the pty's new size does not reach tmux as a signal, so it is asked to look again: its prefix plus r (refresh-client).
  // Harmless when it already knows; tmux eats the keys, so the agent under it never sees them.
  const redesenha = () => { clearTimeout(S.termRedraw); S.termRedraw = setTimeout(() => enviar("\x02r"), 250); };
  if (grade) {
    term.reply = enviar;
    if (S.termResize) window.removeEventListener("resize", S.termResize);
    S.termResize = () => { if (tela.isConnected) ajusta(); };
    window.addEventListener("resize", S.termResize);
  }
  ws.onopen = () => {
    estado.textContent = t("logLive");
    if (grade) ajusta();
    ws.send(JSON.stringify({ t: "size", c: term.cols || 100, r: term.rows || 28 }));
    if (grade && (term.cols !== 100 || term.rows !== 28)) redesenha();
    tela.focus();
    // a command another page asked for (Settings → Network: install Tailscale): typed and run once the shell is up
    if (unit === "host" && S.termPreload) { const c = S.termPreload; S.termPreload = null; setTimeout(() => enviar(`${c}\r`), 400); }
  };
  ws.onmessage = (ev) => { (grade ? termGridFeed : termFeed)(term, String(ev.data)); if (!S.termTimer) S.termTimer = setTimeout(pintar, 30); };
  ws.onclose = () => { estado.textContent = t("logEnded"); if (S.termWs === ws) S.termWs = null; pintar(); };
  ws.onerror = () => { estado.textContent = t("consoleFailed"); };
  return quadro;
}

const dia = (iso) => (iso ? fsTime(iso).split(",")[0] : "—");
const nomeDoApp = (id) => (S.apps.find((a) => a.id === id) || {}).name || id;
const fsJoin = (a, b) => (a ? `${a}/${b}` : b);
const fsPost = (body) => api("/api/files/op", body);

// The icon of an entry: an app's own logo at the top, a folder, or a file by what it is.
function fsIcon(e, noTopo) {
  if (noTopo) {
    const a = S.apps.find((x) => x.id === e.name);
    if (a && a.icon) return iconPlate(a, "sm");
  }
  const tipo = e.type === "dir" ? "dir" : e.type === "link" ? "link" : FS_IMAGES.test(e.name) ? "img" : FS_TEXT.test(e.name) ? "txt" : "file";
  return h("span", { class: `fi ${tipo}`, "aria-hidden": "true" });
}

function fsSide(partes) {
  const atual = partes[0] || "";
  const nomeApp = fsName;
  fill($("f-side"), h("h4", {}, t("fPlaces")),
    h("button", { type: "button", "aria-current": String(!atual), onclick: () => openFiles("") }, h("span", { class: "fi dir", "aria-hidden": "true" }), t("filesRoot")),
    ...(S.floc || []).map((e) => h("button", { type: "button", "aria-current": String(atual === e.name), onclick: () => openFiles(e.name) },
      fsIcon(e, true), nomeApp(e.name))));
}
const fsName = (id) => (id === "@systemd" ? t("filesUnits") : id === "@env" ? t("filesEnv") : (S.apps.find((a) => a.id === id) || {}).name || id);

// A search by name under the folder on screen (at an app's level, across its volumes); a result opens its folder or its file.
async function searchFiles(path, q) {
  let r;
  try { r = await api(`/api/files/search?path=${encodeURIComponent(path)}&q=${encodeURIComponent(q)}`); }
  catch (e) { return renderFiles(path, String(e.message)); }
  fill($("f-bar"), h("button", { type: "button", class: "ghost", onclick: () => renderFiles(path) }, t("filesBack")), h("span", { class: "muted" }, t("fSearchIn")(q)));
  const dataDe = (e) => (e.mtime ? new Date(e.mtime * 1000).toLocaleDateString(S.lang === "pt" ? "pt-BR" : "en-GB") : "");
  const linha = (e) => {
    const cheio = fsJoin(path, e.path);
    const abre = e.type === "dir" ? () => openFiles(cheio) : () => showFile(cheio, e, fsCanWrite(cheio.split("/").filter(Boolean)));
    const botao = e.type === "link"
      ? h("button", { type: "button", class: "fname", disabled: true, title: t("filesLink") }, fsIcon(e), h("span", { class: "nm" }, e.name))
      : h("button", { type: "button", class: `fname${e.type === "dir" ? " dir" : ""}`, onclick: abre }, fsIcon(e), h("span", { class: "nm" }, e.name), h("small", { class: "muted" }, ` ${e.path}`));
    return h("tr", {}, h("td", {}, botao), h("td", { class: "num" }, e.size === null || e.size === undefined ? "" : bytes(e.size)), h("td", { class: "num" }, dataDe(e)));
  };
  fill($("f-body"), r.truncated ? h("p", { class: "note" }, t("fSearchMore")) : null,
    r.entries.length ? h("table", { class: "hist" }, h("tr", {}, h("th", {}, t("fColName")), h("th", { class: "num" }, t("fColSize")), h("th", { class: "num" }, t("fColDate"))), ...r.entries.map(linha))
      : h("p", { class: "muted" }, t("fSearchNone")));
}

const FS_IMAGES = /\.(png|jpe?g|gif|webp|bmp)$/i;
const FS_TEXT = /\.(txt|md|json|ya?ml|toml|ini|conf|cfg|env|log|csv|xml|html?|css|js|py|sh|sql|container|network|service)$/i;
async function showFile(path, e, gravavel) {
  const pasta = path.split("/").slice(0, -1).join("/");
  const url = `/api/files/download?path=${encodeURIComponent(path)}`;
  const baixar = h("a", { class: "btn", href: url, download: e.name }, t("filesDownload"));
  const voltar = h("button", { type: "button", class: "ghost", onclick: () => renderFiles(pasta) }, t("filesBack"));
  fill($("f-bar"));
  fsSide(path.split("/").filter(Boolean));
  const corpo = [h("h3", {}, e.name), h("div", { id: "f-actions" }, baixar, voltar), h("p", { class: "muted" }, bytes(e.size || 0))];
  fill($("f-body"), ...corpo);
  const pre = $("f-view");
  if (FS_IMAGES.test(e.name)) {
    pre.hidden = true;
    $("f-body").append(h("img", { class: "fimg", src: `${url}&inline=1`, alt: e.name }));
    return;
  }
  pre.hidden = false;
  pre.textContent = "";
  try {
    const v = await api(`/api/files/preview?path=${encodeURIComponent(path)}`);
    pre.textContent = v.text;
    if (v.truncated) $("f-body").append(h("p", { class: "note" }, t("filesCut")(bytes(v.text.length))));
    else if (gravavel) {                                      // a whole text file can be edited here and saved over itself
      const area = h("textarea", { id: "f-edit", rows: 16, "aria-label": e.name, spellcheck: false });
      area.value = v.text;
      const salvar = h("button", { type: "button", onclick: async () => {
        const r = await fetch(`/api/files/upload?path=${encodeURIComponent(pasta)}&name=${encodeURIComponent(e.name)}&overwrite=1`,
          { method: "POST", headers: { "X-QH-Store": "1" }, body: area.value });
        $("f-state").textContent = r.ok ? t("fSaved") : String(r.status);
      } }, t("fSave"));
      pre.hidden = true;
      $("f-body").append(area, h("div", { id: "f-actions" }, salvar));
    }
  } catch (err) {
    pre.hidden = true;
    $("f-body").append(h("p", { class: "muted" }, err.status === 415 ? t("filesBinary") : err.status === 403 ? t("filesDenied") : String(err.message)));
  }
}

__chunk("common");
