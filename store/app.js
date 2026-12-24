// The store's page. Every string the server sends goes in through textContent:
// descriptions and command output come from files and processes, not from us.
"use strict";

// The pages and dialogs used less often live in their own files (app-<name>.js), fetched the first time they are needed; `app-common.js` carries what
// two or more of them share and always comes first. Plain scripts, one global scope: a function declared there replaces the stand-in of the same name
// below, so a call made before the file arrives waits for it (the stand-ins are async) and a call made after it reaches the real function.
const CARREGADOS = new Set();
const __chunk = (nome) => CARREGADOS.add(nome);
const CARREGANDO = {};
function carrega(nome) {
  if (CARREGADOS.has(nome)) return Promise.resolve();
  if (!CARREGANDO[nome]) {
    CARREGANDO[nome] = (nome === "common" ? Promise.resolve() : carrega("common")).then(() => new Promise((ok, mal) => {
      const el = document.createElement("script");
      el.src = `/app-${nome}.js`;
      el.onload = () => ok();
      el.onerror = () => { delete CARREGANDO[nome]; el.remove(); mal(new Error(`app-${nome}.js`)); };
      document.head.append(el);
    }));
    CARREGANDO[nome].catch(() => { delete CARREGANDO[nome]; });
  }
  return CARREGANDO[nome];
}
async function renderMetrics(...a) { await carrega("metrics"); return renderMetrics(...a); }
async function showNotes(...a) { await carrega("dialogs"); return showNotes(...a); }
async function loadNews(...a) { await carrega("news"); return loadNews(...a); }
async function renderNews(...a) { await carrega("news"); return renderNews(...a); }
async function showDrift(...a) { await carrega("dialogs"); return showDrift(...a); }
async function showCustom(...a) { await carrega("dialogs"); return showCustom(...a); }
async function showEnv(...a) { await carrega("dialogs"); return showEnv(...a); }
async function showLogin(...a) { await carrega("dialogs"); return showLogin(...a); }
async function showBackups(...a) { await carrega("dialogs"); return showBackups(...a); }
async function openSettings(...a) { await carrega("settings"); return openSettings(...a); }
async function showHealth(...a) { await carrega("dialogs"); return showHealth(...a); }
async function showRuntime(...a) { await carrega("dialogs"); return showRuntime(...a); }
async function showInstanceSheet(...a) { await carrega("dialogs"); return showInstanceSheet(...a); }
async function showDbCreds(...a) { await carrega("dialogs"); return showDbCreds(...a); }
async function showLogs(...a) { await carrega("logs"); return showLogs(...a); }
async function showHistory(...a) { await carrega("logs"); return showHistory(...a); }
async function renderLogsPage(...a) { await carrega("logs"); return renderLogsPage(...a); }
async function showConsole(...a) { await carrega("logs"); return showConsole(...a); }
async function loadStorage(...a) { await carrega("storage"); return loadStorage(...a); }
async function renderStorage(...a) { await carrega("storage"); return renderStorage(...a); }
async function renderSandboxes(...a) { await carrega("sandboxes"); return renderSandboxes(...a); }
async function openBackups(...a) { await carrega("backups"); return openBackups(...a); }
async function openFiles(...a) { await carrega("files"); return openFiles(...a); }
async function renderFiles(...a) { await carrega("files"); return renderFiles(...a); }



const S = {
  lang: localStorage.getItem("qh-lang") || (navigator.language.startsWith("pt") ? "pt" : "en"),
  backupFirst: localStorage.getItem("qh-backup-first") === "1",   // the box next to Update, remembered
  rule: "tailnet",          // the host's access rule (qh --set-access)
  apps: [], sel: null, tree: [], filter: null, search: "", current: null, preCustom: {}, preAccess: {}, preLook: {}, preUnit: {}, preUnitAck: {}, preDrop: {}, preDropAck: {}, portaOk: {}, mh: {},
  order: ["name", "state", "recent", "cpu", "mem", "update"].includes(localStorage.getItem("qh-order")) ? localStorage.getItem("qh-order") : "name",
  recent: (() => { try { const r = JSON.parse(localStorage.getItem("qh-recent") || "[]"); return Array.isArray(r) ? r.slice(0, 8) : []; } catch (e) { return []; } })(),
  storeOrder: ["name", "installed", "notinstalled", "category", "added", "popular", "update"].includes(localStorage.getItem("qh-store-order")) ? localStorage.getItem("qh-store-order") : "name",
  storeFilter: "all",       // the store: all, installed, notinstalled
  storeCols: [1, 2, 3].includes(Number(localStorage.getItem("qh-store-cols"))) ? Number(localStorage.getItem("qh-store-cols")) : 2,
  respostas: {},            // the install questions answered in the custom sheet, per app ({app: {"unit|key": value}})
  opcoes: {},               // the install choices made in the custom sheet, per app ({app: {option: value}})
  abertos: (() => { try { const r = JSON.parse(localStorage.getItem("qh-groups-open") || "[]"); return new Set(Array.isArray(r) ? r : []); } catch (e) { return new Set(); } })(),   // the groups open in the store's side bar
  cat: null,                // the category chosen in the title of My apps: its English name, or "g:" and a group's (null = all)    // how My apps is sorted
  view: null,               // "apps" (what is installed) or "store" (the catalog); kept in the URL hash
  stats: {},                // unit -> {cpu, mem}, from /api/stats
  upd: {}, checked: null,   // unit -> qh-updates --host row; when it was asked
};
// The words come from lang-<code>.js, which the server puts in the page before this file, following the cookie written here.
document.cookie = `qh-lang=${S.lang}; path=/; max-age=31536000; SameSite=Lax`;
if (!T[S.lang]) {                 // the page came with the other one (the choice is older than the cookie): ask for it again
  if (document.cookie.includes(`qh-lang=${S.lang}`)) location.reload();
  S.lang = Object.keys(T)[0];     // for this run, or for good where cookies are refused
}
function carregaLingua(lingua) {
  if (T[lingua]) return Promise.resolve();
  return new Promise((ok, mal) => {
    const el = document.createElement("script");
    el.src = `/lang-${lingua}.js`;
    el.onload = () => ok();
    el.onerror = () => { el.remove(); mal(new Error(el.src)); };
    document.head.append(el);
  });
}
const t = (k) => T[S.lang][k];
const $ = (id) => document.getElementById(id);

// Stale while revalidate: the last answers are kept in the browser and painted at once on a reload, then asked again. Nothing is
// repainted when the new answer says the same as the old one, so the page does not blink (the catalog alone takes over a second).
const CACHE_PREFIX = "qh-c:", cacheTexto = {};
function cacheLer(k) {
  try { const v = localStorage.getItem(CACHE_PREFIX + k); if (v) { cacheTexto[k] = v; return JSON.parse(v); } } catch (e) { /* no cache */ }
  return null;
}
function cacheGuardar(k, v, texto) {
  try {
    const txt = texto || JSON.stringify(v);
    if (cacheTexto[k] === txt) return;
    cacheTexto[k] = txt;
    localStorage.setItem(CACHE_PREFIX + k, txt);
  } catch (e) { /* a full or blocked storage only costs the head start */ }
}

// h("div", {class: "x"}, "text", child) — strings become text nodes, never HTML.
function h(tag, attrs = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === null || v === undefined || v === false) continue;
    if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids.flat()) {
    if (kid === null || kid === undefined || kid === false) continue;
    el.append(kid instanceof Node ? kid : document.createTextNode(String(kid)));
  }
  return el;
}

// -- Markdown, for release notes ---------------------------------------------
// Headings, lists, quotes, code and links, built as DOM nodes — never as HTML:
// the notes are someone else's text. Raw HTML in them (badges, store buttons)
// is stripped to its text, and images are dropped.

function mdInline(text) {
  const out = [];
  const re = /(`[^`]+`)|\[((?:[^\[\]]|\[[^\]]*\])+)\]\((https?:\/\/[^)\s]+)[^)]*\)|\*\*([^*]+)\*\*|__([^_]+)__|(https?:\/\/[^\s<>)\]]+)/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(text.slice(last, m.index));
    const link = (href, label) => h("a", { href, target: "_blank", rel: "noopener noreferrer" }, label);
    if (m[1]) out.push(h("code", {}, m[1].slice(1, -1)));
    else if (m[2]) out.push(link(m[3], m[2]));
    else if (m[4] || m[5]) out.push(h("strong", {}, m[4] || m[5]));
    else if (m[6]) out.push(link(m[6], m[6]));
    last = re.lastIndex;
  }
  if (last < text.length) out.push(text.slice(last));
  return out;
}

function md(src) {
  const text = (src || "").replace(/\r/g, "")
    .replace(/<!--[\s\S]*?-->/g, "")
    .replace(/<br\s*\/?>/gi, "\n")
    .replace(/<\/?(p|div|h[1-6]|ul|ol|li|details|summary|table|tr|td|th|picture)\b[^>]*>/gi, "\n")
    .replace(/<[^>]+>/g, "")
    .replace(/!\[[^\]]*\]\([^)]*\)/g, "")
    .replace(/\[\s*\]\([^)]*\)/g, "")
    .replace(/&nbsp;/g, " ").replace(/&lt;/g, "<").replace(/&gt;/g, ">")
    .replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, "&");
  const nodes = [];
  let para = [], list = null, code = null;
  const flushPara = () => { if (para.length) nodes.push(h("p", {}, mdInline(para.join(" ")))); para = []; };
  const flushList = () => { if (list) nodes.push(list); list = null; };
  const flush = () => { flushPara(); flushList(); };
  for (const line of text.split("\n")) {
    if (code) {
      if (/^\s*```/.test(line)) { nodes.push(h("pre", { class: "code" }, code.join("\n"))); code = null; }
      else code.push(line);
      continue;
    }
    let m;
    if (/^\s*```/.test(line)) { flush(); code = []; }
    else if (!line.trim()) flush();
    else if ((m = line.match(/^\s{0,3}(#{1,6})\s+(.*?)[\s#]*$/))) {
      flush();
      nodes.push(h("p", { class: `md-h md-h${m[1].length}` }, mdInline(m[2])));
    } else if (/^\s{0,3}([-*_])(\s*\1){2,}\s*$/.test(line)) { flush(); nodes.push(h("hr")); }
    else if ((m = line.match(/^(\s*)([-*+]|\d+[.)])\s+(.*)$/))) {
      flushPara();
      if (!list) list = h("ul", {});
      const nivel = Math.min(3, Math.floor(m[1].replace(/\t/g, "  ").length / 2));
      list.append(h("li", { class: `md-l${nivel}` }, mdInline(m[3])));
    } else if ((m = line.match(/^\s*>\s?(.*)$/))) { flush(); nodes.push(h("blockquote", {}, mdInline(m[1]))); }
    else if (list && /^\s+\S/.test(line)) list.lastChild.append(" ", ...mdInline(line.trim()));
    else { flushList(); para.push(line.trim()); }
  }
  if (code) nodes.push(h("pre", { class: "code" }, code.join("\n")));
  flush();
  return nodes;
}

// The README descriptions carry markdown links; the text is what reads well here.
const plain = (s) => (s || "").replace(/\[([^\]]+)\]\([^)]*\)/g, "$1").replace(/`/g, "");

// replaceChildren turns a null or false argument into the words "null" and "false"
// (h() skips them): every fill of a container goes through here.
const fill = (el, ...kids) => el.replaceChildren(...kids.filter((k) => k !== null && k !== undefined && k !== false));

async function api(path, body) {
  const opts = body === undefined ? {} : {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-QH-Store": "1" },
    body: JSON.stringify({ ...body, lang: S.lang }),
  };
  const r = await fetch(path, opts);
  if (r.status === 401) { location.href = "/login"; throw new Error("login"); }
  const data = await r.json();
  if (!r.ok) throw Object.assign(new Error(data.error || r.status), { status: r.status });
  if (data && data.job && typeof pollJobs === "function") setTimeout(() => pollJobs(true), 200);       // a job began: the badge, without waiting for the next poll
  return data;
}

// -- state of an app --------------------------------------------------------

// The tag of an image reference; a digest-only reference has none to show.
function tagOf(image) {
  if (!image) return "";
  const s = image.split("@")[0];
  const i = s.lastIndexOf(":");
  if (i > s.lastIndexOf("/")) return s.slice(i + 1);
  return image.includes("@") ? "digest" : "latest";
}

function mainUnit(app) {
  const inst = app.units.filter((u) => u.installed);
  return inst.find((u) => u.unit === app.main_unit) || inst[0];
}

// Order is priority: a broken service matters more than a new release.
// What systemd knows about a unit that is not simply running: restarts, exit code, last failure.
function failText(u) {
  const f = u.failure;
  const quando = f.last ? new Date(f.last * 1000).toLocaleString(S.lang === "pt" ? "pt-BR" : "en") : null;
  return [`${u.unit}:`, f.state === "failed" ? t("failFailed") : f.sub === "auto-restart" ? t("failLoop") : t("failRestarted"),
    f.restarts ? `${f.restarts}×` : null, `${t("failExit")} ${f.exit}`, f.result !== "success" ? `(${f.result})` : null,
    quando ? `· ${t("failLast")} ${quando}` : null].filter(Boolean).join(" ");
}

function failBadge(inst) {
  const com = inst.filter((u) => u.failure && !u.stopped);
  if (!com.length) return null;
  const laco = com.find((u) => u.failure.sub === "auto-restart");
  const caiu = com.find((u) => u.failure.state === "failed");
  const mais = Math.max(...com.map((u) => u.failure.restarts));
  const titulo = com.map(failText).join("\n");
  if (laco) return ["bad", t("loopBadge")(laco.failure.restarts), titulo];
  if (caiu) return ["bad", t("failedBadge")(caiu.failure.exit), titulo];
  return mais ? ["warn", t("restartedBadge")(mais), titulo] : null;
}

function health(app) {
  const inst = app.units.filter((u) => u.installed);
  if (!inst.length) return null;
  // Stopped on purpose (masked): not an alarm, and it will stay so after a reboot.
  if (inst.every((u) => u.stopped)) return ["plain", t("stoppedBadge")];
  const falha = failBadge(inst);
  if (falha && falha[0] === "bad") return falha;
  if (inst.some((u) => u.service !== "active" || ["unhealthy", "down"].includes(u.container)))
    return ["bad", t("attention")];
  const rows = inst.map((u) => S.upd[u.unit]).filter(Boolean);
  if (rows.some((r) => r.bucket === "GONE")) return ["bad", t("gone")];
  if (inst.some((u) => u.container === "paused")) return ["warn", t("pausedBadge")];
  if (app.deprecated) return ["warn", t("deprecatedBadge")];
  if (app.trial) return ["warn", t("trialBadge")];
  if (falha) return falha;
  const venc = app.secret_alerts || [];
  if (venc.some((x) => x.refused)) return ["bad", t("secretBadgeBad")];
  if (venc.length) return ["warn", t("secretBadge")];
  const atras = rows.find((r) => r.bucket === "BEHIND");
  if (atras) return ["warn", `${t("newVersion")} ${atras.there}`];
  if (inst.some((u) => u.drift)) return ["warn", t("changed")];
  return ["ok", t("running")];
}

// The upstream cell: what upstream released, coloured by whether it asks anything.
function upstreamCell(u) {
  const r = S.upd[u.unit];
  if (!r) return ["", S.checked ? "—" : "…"];
  if (r.bucket === "BEHIND") return ["warn", r.there];
  if (r.bucket === "GONE") return ["bad", t("gone")];
  if (r.bucket === "up to date") return ["ok", t("upToDate")];
  if (r.bucket === "PENDING") return ["warn", `${r.there} (${t("pending")})`];
  return ["", r.status];
}

// Marked in app.json (deprecated): why a service is discontinued, in the page's language.
// "ends in 5 h 20 min" / "ends at the next reboot", from the record the catalog carries.
function trialWhen(tr) {
  if (tr.expires === null || tr.expires === undefined) return t("trialAtReboot");
  const min = Math.max(1, Math.round((tr.expires - Date.now() / 1000) / 60));
  const q = min < 60 ? `${min} min` : min < 2880 ? `${Math.floor(min / 60)} h ${String(min % 60).padStart(2, "0")} min`
    : `${Math.round(min / 1440)} ${t("trialUnits").d}`;
  return t("trialIn")(q);
}
const depReason = (a) => (a.deprecated ? a.deprecated[S.lang] || a.deprecated.en : null);

const groupOf = (app) => (app.category ? app.category[S.lang] : t("other"));
// "Group › Category" as one line (the category alone for an app with no group, "Other" for one with none).
const trilha = (a) => (a.category ? [a.group, a.parent, a.category].filter(Boolean).map(nomeDe).join(" › ") : t("other"));
// Where the app's category sits in the awesome-selfhosted order (the side bar's), the apps with none last.
const posCategoria = (a) => { let i = 0; for (const g of S.tree) for (const c of g.categories) for (const n of [c, ...c.children]) { if (a.category && n.en === a.category.en) return i; i += 1; } return 1e6; };
// The choice in the store's side bar: null (all), {g: group} (every category of a group), {c: category} or {none: true} (the apps with no
// category). The names are the English ones, so the choice survives a change of language.
const nomeDe = (o) => o[S.lang] || o.en;
// "New on the list": the apps that entered the catalog in the last 30 days (`added` is the epoch of the commit that brought them).
const ehNovo = (a) => !!a.added && a.added * 1000 >= Date.now() - 30 * 864e5;
// "Trending": the 30 apps that gained the most GitHub stars since `trending_since` (stars.json's history), the biggest gain first.
const emAlta = () => {
  if (S._altaDe !== S.apps) {
    S._altaDe = S.apps;
    S._alta = S.apps.filter((a) => !a.instance_of && a.stars_delta > 0 && !a.deprecated).sort((x, y) => y.stars_delta - x.stars_delta).slice(0, 30).map((a) => a.id);
  }
  return S._alta;
};
const casaSel = (a, sel = S.sel) => !sel || (sel.trend ? emAlta().includes(a.id) : sel.novos ? ehNovo(a) : sel.none ? !a.category : sel.c ? !!a.category && (a.category.en === sel.c || (!!a.parent && a.parent.en === sel.c)) : sel.g ? !!a.group && a.group.en === sel.g : true);
// What the title of My apps has chosen (S.cat) as a choice of the side bar.
const selDeCat = () => (!S.cat ? null : S.cat === "none" ? { none: true } : S.cat.startsWith("g:") ? { g: S.cat.slice(2) } : { c: S.cat });
const mesmaSel = (x, y) => JSON.stringify(x || null) === JSON.stringify(y || null);
// The category a choice sits under: itself, or its category when it is a kind (the site's third level).
const catDaSel = (sel) => (sel && sel.c ? ((S.tree.flatMap((g) => g.categories).find((c) => c.children.some((k) => k.en === sel.c)) || {}).en || sel.c) : null);
const grupoDaSel = (sel) => (sel && sel.g) || (sel && sel.c && (S.tree.find((g) => g.categories.some((c) => c.en === catDaSel(sel))) || {group: {}}).group.en) || null;
function rotuloSel(sel = S.sel) {
  if (!sel) return t("allApps");
  if (sel.novos) return t("newOnList");
  if (sel.trend) return t("trending");
  if (sel.none) return t("other");
  if (sel.g) return nomeDe((S.tree.find((g) => g.group.en === sel.g) || {group: {en: sel.g}}).group);
  for (const g of S.tree) for (const c of g.categories) { const n = [c, ...c.children].find((x) => x.en === sel.c); if (n) return nomeDe(n); }
  return sel.c;
}
const guardarAbertos = () => { try { localStorage.setItem("qh-groups-open", JSON.stringify([...S.abertos])); } catch (e) { /* session only */ } };
// The Store is the catalog of the repository, untouched: an instance (another copy of an app, made by the person) lives in My apps only.
const daLoja = () => S.apps.filter((a) => !a.instance_of);

// -- grid -------------------------------------------------------------------

function renderChrome() {
  document.documentElement.lang = S.lang === "pt" ? "pt-BR" : "en";
  $("search").placeholder = t("search");
  $("search").setAttribute("aria-label", t("search"));
  // Icon buttons: the glyph is drawn in CSS; the words are the accessible name and the tooltip.
  $("lang").textContent = t("lang");
  for (const [id, key] of [["recheck", "recheck"]]) {
    $(id).textContent = "";
    $(id).title = t(key);
    $(id).setAttribute("aria-label", t(key));
  }
  for (const [id, key] of [["backups-btn", "backupsNav"], ["files-btn", "files"], ["settings-btn", "settings"]]) {
    fill($(id), h("span", { class: "nl" }, t(key)));
    $(id).title = t(key);
  }
  renderHead();
  fill($("more-btn"), h("span", { class: "nl" }, t("navMore")));
  $("more-btn").title = t("navMore");
  const fechada = document.body.dataset.nav === "collapsed";
  $("nav-toggle").textContent = fechada ? "⇥" : "⇤";
  $("nav-toggle").title = $("nav-toggle").getAttribute && fechada ? t("navExpand") : t("navCollapse");
  $("nav-toggle").setAttribute("aria-label", fechada ? t("navExpand") : t("navCollapse"));
  $("p-close").setAttribute("aria-label", t("closeLabel"));
  $("p-tech-title").textContent = t("techDetails");
  $("p-log-title").textContent = t("logTitle");
  renderTabs();
}

// The page title and the tabs: cheap, so the grid may call it at every refresh.
function renderHead() {
  $("page-title").textContent = S.view === "store" ? t("tabStore") : S.view === "news" ? t("tabNews") : S.view === "metrics" ? t("tabMetrics") : S.view === "logs" ? t("tabLogs") : S.view === "storage" ? t("tabStorage") : S.view === "sandboxes" ? t("tabSandboxes") : S.view === "files" ? t("files") : S.view === "backups" ? t("backupsNav") : S.view === "settings" ? t("settings") : t("pageApps");
  $("search-box").hidden = ["metrics", "logs", "storage", "sandboxes", "files", "backups", "settings", "news"].includes(S.view);
  renderTabs();
  renderBell();
}

const installed = () => S.apps.filter((a) => a.installed);

// On a narrow screen the bottom bar holds four destinations; the rest open from "More". The entries press the
// real buttons of the sidebar, so there is one place that knows what each of them does.
const MORE = ["tab-news", "tab-storage", "tab-sandboxes", "backups-btn", "files-btn", "settings-btn"];
function closeMore() {
  $("more-menu").hidden = true;
  $("more-btn").setAttribute("aria-expanded", "false");
}
function toggleMore() {
  if (!$("more-menu").hidden) return closeMore();
  fill($("more-menu"), ...MORE.map((id) => $(id)).filter((b) => !b.hidden).map((b) =>
    h("button", { type: "button", "aria-current": b.getAttribute("aria-selected") === "true" ? "page" : null,
      onclick: () => { closeMore(); b.click(); } }, b.title)));
  $("more-menu").hidden = false;
  $("more-btn").setAttribute("aria-expanded", "true");
}

// Two screens, as CasaOS has them: what is installed (a launcher) and the catalog
// (somewhere to find and install). The choice lives in the URL hash, so a reload
// or a bookmark lands on the same one.
function renderTabs() {
  const aba = (id, key, view, n) => {
    fill($(id), h("span", { class: "nl" }, t(key)), h("span", { class: "count" }, String(n)));
    $(id).title = t(key);
    $(id).setAttribute("aria-selected", String(S.view === view));
  };
  aba("tab-apps", "tabApps", "apps", installed().length);
  aba("tab-store", "tabStore", "store", daLoja().length);
  fill($("tab-news"), h("span", { class: "nl" }, t("tabNews")));
  $("tab-news").title = t("tabNews");
  $("tab-news").setAttribute("aria-selected", String(S.view === "news"));
  fill($("tab-metrics"), h("span", { class: "nl" }, t("tabMetrics")));
  $("tab-metrics").title = t("tabMetrics");
  $("tab-metrics").setAttribute("aria-selected", String(S.view === "metrics"));
  fill($("tab-logs"), h("span", { class: "nl" }, t("tabLogs")));
  $("tab-logs").title = t("tabLogs");
  $("tab-logs").setAttribute("aria-selected", String(S.view === "logs"));
  fill($("tab-storage"), h("span", { class: "nl" }, t("tabStorage")));
  $("tab-storage").title = t("tabStorage");
  $("tab-storage").setAttribute("aria-selected", String(S.view === "storage"));
  fill($("tab-sandboxes"), h("span", { class: "nl" }, t("tabSandboxes")));
  $("tab-sandboxes").title = t("tabSandboxes");
  $("tab-sandboxes").setAttribute("aria-selected", String(S.view === "sandboxes"));
  $("files-btn").setAttribute("aria-selected", String(S.view === "files"));
  $("more-btn").setAttribute("aria-selected", String(["news", "storage", "sandboxes", "backups", "files", "settings"].includes(S.view)));
  $("backups-btn").setAttribute("aria-selected", String(S.view === "backups"));
  $("settings-btn").setAttribute("aria-selected", String(S.view === "settings"));
}

function setView(view) {
  S.view = view;
  S.sel = null;
  S.filter = null;
  if (typeof history !== "undefined" && history.replaceState) history.replaceState(null, "", `#${view}`);
  renderTabs();
  renderGroups();
  renderGrid();
  if (view !== "logs") closeLogs();
  if (view === "storage") { if (!S.st.images) S.st.loaded = false; S.st.painted = false; renderStorage(); loadStorage(); }
  if (view === "sandboxes") { S.sbxAsked = true; renderSandboxes(); }
  if (view === "metrics") { pollPerf(); pollWidgets(); }
  if (view === "news") loadNews();
}

// What needs a look among the installed: something newer to take (a release upstream, or the
// repository changed since the install), and anything the badge calls a problem.
const hasUpdate = (a) => behind(a).length > 0 || a.units.some((u) => u.installed && u.drift);
const hasProblem = (a) => { const st = health(a); return !!st && st[0] === "bad"; };
const FILTERS = { updates: hasUpdate, problems: hasProblem };

// Meus apps has no chips or summary line any more: updates and problems live in the bell (renderBell).
function renderFilters() {
  $("groups").hidden = true;
  $("summary").hidden = true;
}

// The bell in the corner: what needs a look (updates, problems) and the update-all button.
function renderBell() {
  const mine = installed(), subir = mine.filter(hasUpdate), mal = mine.filter(hasProblem), n = subir.length + mal.length;
  const rodando = mine.filter((a) => runState(a) === "running").length, pausados = mine.filter((a) => runState(a) === "paused").length;
  const bell = $("bell");
  fill(bell, n ? h("span", { class: "bell-n" }, String(n)) : null);
  bell.title = t("bellLabel"); bell.setAttribute("aria-label", n ? `${t("bellLabel")} (${n})` : t("bellLabel"));
  const lista = (titulo, apps) => apps.length ? h("div", { class: "notif-sec" }, h("h4", {}, titulo, h("span", { class: "count" }, String(apps.length))),
    ...apps.map((a) => h("button", { type: "button", class: "notif-it", onclick: () => { fecharBell(); openPanel(a.id); } }, iconPlate(a, "xs"), h("span", {}, a.name)))) : null;
  fill($("notif"), h("h3", {}, t("bellLabel")),
    n ? null : h("p", { class: "muted" }, t("bellEmpty")),
    lista(t("filterUpdates"), subir),
    subir.length ? h("button", { type: "button", id: "update-all", class: "ghost",
      onclick: (ev) => {
        const b = ev.target;
        if (!b.dataset.sure) { b.dataset.sure = "1"; b.textContent = t("updateAllSure"); return; }
        fecharBell();
        jobWindow(t("updatingAll"), () => api("/api/update-all", {}));
      } }, t("updateAll")(subir.length)) : null,
    lista(t("filterProblems"), mal),
    mine.length ? h("p", { class: "muted notif-foot" }, t("summaryLine")(rodando, mine.length - rodando - pausados, pausados)) : null);
}
function fecharBell() { $("notif").hidden = true; $("bell").setAttribute("aria-expanded", "false"); }
$("bell").addEventListener("click", (ev) => {
  ev.stopPropagation();
  const abrir = $("notif").hidden;
  $("notif").hidden = !abrir; $("bell").setAttribute("aria-expanded", String(abrir));
});
document.addEventListener("click", (ev) => { if (!$("notif").hidden && !(ev.target.closest && ev.target.closest("#notif"))) fecharBell(); });
document.addEventListener("keydown", (ev) => { if (ev.key === "Escape") fecharBell(); });

function renderGroups() {
  if (S.view === "apps") return renderFilters();
  $("summary").hidden = true;
  $("groups").hidden = S.view !== "store";
  const loja = daLoja();
  const escolher = (sel) => {
    S.sel = sel;
    const g = grupoDaSel(sel);
    if (g) { S.abertos.add(g); if (catDaSel(sel) !== (sel && sel.c)) S.abertos.add(`c:${catDaSel(sel)}`); guardarAbertos(); }          // choosing a category opens its group, and a kind its category
    renderGroups(); renderGrid();
  };
  const botao = (rotulo, n, sel, classe, icon) => h("button", {
    type: "button", class: classe, "aria-pressed": String(mesmaSel(S.sel, sel)), onclick: () => escolher(sel),
  }, icon ? icone(`ph-${icon}`) : null, h("span", { class: "label" }, rotulo), " ", h("span", { class: "count" }, String(n)));
  const conta = (en) => loja.filter((a) => a.category && a.category.en === en).length;
  const alternar = (chave, aberto) => () => { if (aberto) S.abertos.delete(chave); else S.abertos.add(chave); guardarAbertos(); renderGroups();
    const r = $("groups").querySelector(`.chev[data-k="${chave.replace(/"/g, "")}"]`); if (r) r.focus(); };
  const grupos = S.tree.map(({ group, categories }) => {
    // a category counts its kinds; a kind or category with no app here is not shown, and neither is a group of none
    const cats = categories.map((c) => {
      const filhos = c.children.map((k) => [k, conta(k.en)]).filter(([, n]) => n);
      return [c, conta(c.en) + filhos.reduce((x, [, n]) => x + n, 0), filhos];
    }).filter(([, n]) => n);
    if (!cats.length) return null;
    const aberto = S.abertos.has(group.en);
    const escolhido = !!S.sel && grupoDaSel(S.sel) === group.en;
    return h("div", { class: "grp" },
      h("div", { class: "grp-row" },
        h("button", { type: "button", class: "chev", "data-k": group.en, "aria-expanded": String(aberto), "aria-label": t("groupToggle")(nomeDe(group)), onclick: alternar(group.en, aberto) }, icone("chevron-right")),
        botao(nomeDe(group), cats.reduce((x, [, n]) => x + n, 0), { g: group.en }, "grp-name", group.icon)),
      h("div", { class: `grp-body${aberto ? "" : " closed"}${escolhido ? " on" : ""}` }, ...cats.map(([c, n, filhos]) => {
        if (!filhos.length) return botao(nomeDe(c), n, { c: c.en }, "cat", c.icon);
        const chave = `c:${c.en}`, abre = S.abertos.has(chave), minha = catDaSel(S.sel) === c.en && !!S.sel;
        return h("div", { class: "kinds" },
          h("div", { class: "cat-row" }, botao(nomeDe(c), n, { c: c.en }, "cat", c.icon),
            h("button", { type: "button", class: "chev", "data-k": chave, "aria-expanded": String(abre), "aria-label": t("kindToggle")(nomeDe(c)), onclick: alternar(chave, abre) }, icone("chevron-right"))),
          h("div", { class: `sub-body${abre ? "" : " closed"}${minha ? " on" : ""}` }, ...filhos.map(([k, m]) => botao(nomeDe(k), m, { c: k.en }, "kind"))));
      })));
  }).filter(Boolean);
  const sem = loja.filter((a) => !a.category).length;
  const novos = loja.filter(ehNovo).length;
  $("groups").classList.add("rail");            // a column beside the grid on a wide screen, the row of chips on a narrow one
  fill($("groups"),
    h("div", { class: "rail-h" }, h("small", {}, t("categories")), h("b", {}, t("tabStore"))),
    botao(t("allApps"), loja.length, null, "all", "squares-four"),
    novos ? botao(t("newOnList"), novos, { novos: true }, "all novos", "sparkle") : null,
    emAlta().length ? botao(t("trending"), emAlta().length, { trend: true }, "all trend", "trend-up") : null, ...grupos, sem ? botao(t("other"), sem, { none: true }, "grp-name") : null);
}

// Search: lower case, no accents, hyphens as spaces ("midia" finds Mídia, "home assistant" finds home-assistant); every word has to be somewhere in
// the name, id, description (both languages), category or developer.
const norm = (s) => String(s || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[-_.]+/g, " ");
const palheiro = (a) => (a._busca ||= norm(`${a.name} ${a.id} ${a.description.en} ${a.description.pt} ${(a.category && (a.category.en + " " + a.category.pt)) || ""} ${(a.parent && (a.parent.en + " " + a.parent.pt)) || ""} ${(a.group && (a.group.en + " " + a.group.pt)) || ""} ${(a.tags || []).map((x) => x.en + " " + x.pt).join(" ")} ${a.author || ""}`));
const matches = (a, q) => {
  if (!q) return true;
  const alvo = palheiro(a);
  return norm(q).split(/\s+/).filter(Boolean).every((p) => alvo.includes(p));
};
// What the name says about the search: starts with it (0), has it (1), only the rest does (2): the apps named for it come first.
const nomeBate = (a, q) => { const n = norm(a.name), p = norm(q).trim(); return !p ? 0 : n.startsWith(p) ? 0 : n.includes(p) ? 1 : 2; };

// The page of an installed app, when there is exactly one to open: the tile goes
// straight to it. A stack with a dozen web UIs has no single answer, and the tile
// opens its panel instead.
// The mode an app is reached in: its own exception to the rule, else the rule (local, tailnet, or both).
const acessoDe = (a) => (a.access && (a.access.exception || a.access.mode)) || S.rule || "tailnet";

// The address of one web interface by the mode: the tailnet's, the local one, or (both) the tailnet's first. Never the network the mode excludes.
const urlDaRegra = (a, w) => { const m = acessoDe(a); return m === "local" ? w.local : m === "tailnet" ? w.tailnet : (w.tailnet || w.local); };

// The Web UI the person set, one address for each network: {tailnet: {scheme, host, port, path}, local: {…}}. The first version kept a
// single address, which is read as the main network's.
function webuiDe(a) {
  const w = (a.look || {}).webui || {};
  if (w.tailnet || w.local) return w;
  return w.scheme || w.host || w.port || w.path ? { [acessoDe(a) === "local" ? "local" : "tailnet"]: w } : {};
}

// An address with the parts the person set laid over it; each part left empty stays what it was.
function aplicaPartes(base, p) {
  if (!p || !base) return base;
  try {
    const u = new URL(base);
    if (p.scheme) u.protocol = `${p.scheme}:`;
    if (p.host) u.hostname = p.host;
    if (p.port) u.port = String(p.port);
    if (p.path) u.pathname = p.path;
    return u.toString();
  } catch (e) { return base; }
}

// The addresses Open can go to, by the mode: only the tailnet's, only the local one, or both, each with its own Web UI laid over it.
// The other network is not a way in: with the tailnet only, the LAN port is closed, and with the local network only, the tailnet name
// is not served. An app with several web interfaces has none here (its units list their own links).
function enderecosAbrir(a) {
  const instaladas = new Set(a.units.filter((u) => u.installed).map((u) => u.unit));
  const webs = a.web.filter((w) => instaladas.has(w.unit));
  if (webs.length !== 1) return [];
  const w = webs[0], modo = acessoDe(a), mia = webuiDe(a), saida = [];
  if (modo !== "local" && w.tailnet) saida.push([t("lkOpenTailnet"), aplicaPartes(w.tailnet, mia.tailnet)]);
  if (modo !== "tailnet" && w.local) saida.push([t("lkOpenLocal"), aplicaPartes(w.local, mia.local)]);
  return saida;
}

const openUrl = (a) => (enderecosAbrir(a)[0] || [])[1] || null;

// With both networks on, Open has two ways to go.
const opcoesAbrir = (a) => { const e = enderecosAbrir(a); return e.length > 1 ? e : []; };

// Where an installed app is: running, paused (frozen, still "active" to systemd), or stopped.
function runState(a) {
  const inst = a.units.filter((u) => u.installed);
  if (inst.some((u) => u.container === "paused")) return "paused";
  return inst.some((u) => u.service === "active") ? "running" : "stopped";
}

// ▶ ⏸ ■ for a whole app. Each is enabled only where it does something.
function controls(a) {
  const st = runState(a);
  const u = mainUnit(a);
  // An icon with the name as a tooltip (and as the accessible name): the bar is the actions of the app in one row.
  const icone1 = (nome, titulo, ligado, acao, classe = "") => h("button", {
    type: "button", class: `ctl ico ${classe}`.trim(), "data-tip": titulo, "aria-label": `${titulo} ${a.name}`, disabled: !ligado, onclick: acao }, icone(nome));
  return h("div", { class: "controls" },
    icone1("play", t("play"), st !== "running", () => control(a, "play")),
    icone1("pause", t("pause"), st === "running", () => control(a, "pause")),
    icone1("stop", t("stopApp"), st !== "stopped", () => control(a, "stop")),
    icone1("restart", t("restart"), st === "running", () => restartApp(a)),
    u ? icone1("logs", t("tabLogsOnly"), true, () => emSecao(() => showLogs(u.unit))) : null,
    u ? icone1("terminal", t("console"), st === "running", () => emSecao(() => showConsole(u.unit))) : null,
    a.notes ? icone1("note", t("notes"), true, () => { const d = $("p-notes"); d.open = true; d.scrollIntoView({ block: "center", behavior: "smooth" }); }) : null,
    icone1("gear", t("customize"), true, () => showCustom(a)),
    icone1("trash", t("remove"), true, () => plan("remove"), "danger"));
}

// Restart the app's main unit in the background, like control(): only a failure is worth a word.
async function restartApp(a) {
  const u = mainUnit(a);
  if (!u) return;
  try {
    const { job } = await api("/api/unit", { unit: u.unit, verb: "restart" });
    let st;
    do {
      await new Promise((r2) => setTimeout(r2, 600));
      st = await api(`/api/job/${job}?from=0`);
    } while (st.rc === null);
    if (st.rc !== 0) toast(`${t("ctlFailed")} ${a.name} — ${(st.output || "").trim().split("\n").pop()}`);
  } catch (e) { toast(e.status === 409 ? t("busy") : `${t("ctlFailed")} ${e.message}`); }
  await load();
}

// An icon of the one set (22.4): a mask in the text colour, hidden from a screen reader (the button or the text beside it names it).
const icone = (nome) => h("span", { class: `i i-${nome}`, "aria-hidden": "true" });

// `acao`: a button in the notice, for the thing a person may want to take back (stop → Undo) while it is still on screen.
// A file saved by the browser: the text, under a name.
function baixar(nome, texto) {
  const url = URL.createObjectURL(new Blob([texto], { type: "application/json" }));
  const a = h("a", { href: url, download: nome });
  try { document.body.append(a); a.click(); a.remove(); } catch (e) { /* the page has no DOM click (tests) */ }
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function toast(texto, acao) {
  const el = $("toast");
  el.textContent = texto;
  if (acao) {
    const b = h("button", { type: "button", class: "link", onclick: () => { el.hidden = true; acao.fazer(); } }, acao.rotulo);
    el.append(" ", b);
  }
  el.hidden = false;
  clearTimeout(toast.fim);
  toast.fim = setTimeout(() => { el.hidden = true; }, acao ? 9000 : 6000);
}

// Runs in the background and refreshes the grid; only a failure is worth a word.
async function control(a, verb) {
  try {
    const { job } = await api("/api/control", { app: a.id, verb });
    let st;
    do {
      await new Promise((r) => setTimeout(r, 600));
      st = await api(`/api/job/${job}?from=0`);
    } while (st.rc === null);
    if (st.rc !== 0) toast(`${t("ctlFailed")} ${a.name} — ${(st.output || "").trim().split("\n").pop()}`);
    else if (verb === "stop") toast(t("ctlStopped")(a.name), { rotulo: t("undo"), fazer: () => control(a, "play") });
  } catch (e) { toast(e.status === 409 ? t("busy") : `${t("ctlFailed")} ${e.message}`); }
  await load();
}

// Running, paused and stopped are told by one coloured dot, nothing written; a newer version by a small
// arrow on the icon. Only what needs a decision (a failure, discontinued, a trial) keeps its words.
function runDot(a, curto = false) {          // `curto`: the card on hover has one line to say it ("rodando · 63 ms")
  const st = health(a);
  if (st && st[0] === "bad") return ["bad", st[1]];
  const r = runState(a);
  // The site monitor: a running container whose app does not answer is a red dot, not a green one.
  const m = (S.mon || {})[a.id];
  if (r === "running" && m && !m.ok) return ["bad", m.status ? t("monStatus")(m.status) : t("monDown")];
  if (r === "running" && m && m.ok && m.tailnet_down) return ["warn", `${t("running")} · ${t("monLocalOnly")}`];
  if (r === "running") return ["ok", m && m.ok ? `${t("running")} · ${curto ? `${m.ms} ms` : t("monMs")(m.ms)}` : t("running")];
  return r === "paused" ? ["warn", t("pausedBadge")] : ["off", t("stoppedBadge")];
}

async function pollMonitor() {
  if (document.hidden || !S.apps.some((a) => a.installed)) return;
  try {
    S.mon = (await api("/api/monitor")).apps;
    if (S.view === "apps") renderGrid();
  } catch (e) { /* next turn */ }
}


// -- icon plates ----------------------------------------------------------------------------
// The logo sits on a squircle plate whose tone comes from the logo itself: read once from the image the server
// already serves (same origin, so the canvas may read it) — its hue, whether it is a full square, mostly white,
// vivid or grey, and how much room it takes, so every logo weighs the same. app.json `icon` overrides any of it.
let ICON_INFO = {};
try { ICON_INFO = JSON.parse(localStorage.getItem("qh-icons7")) || {}; } catch (e) { ICON_INFO = {}; }
const hueDe = (txt) => { let n = 0; for (const c of String(txt)) n = (n * 31 + c.charCodeAt(0)) % 360; return n; };
const preso = (v, lo, hi) => Math.min(hi, Math.max(lo, v));

// Some browsers (Firefox with anti-fingerprinting, Brave) scramble what a canvas gives back: the analysis would read noise, and the tile
// cut would leave a made-up picture on the plate (a grid of dots, a letter). A known colour is drawn and read twice: if it does not come
// back exactly, the canvas is not trusted and the icons are shown as they are.
let CANVAS_FIEL = null;
function canvasFiel() {
  if (CANVAS_FIEL !== null) return CANVAS_FIEL;
  try {
    const cv = document.createElement("canvas");
    cv.width = cv.height = 16;
    const cx = cv.getContext("2d", { willReadFrequently: true });
    cx.fillStyle = "rgb(37, 99, 235)"; cx.fillRect(0, 0, 16, 16);
    cx.fillStyle = "rgb(250, 190, 20)"; cx.fillRect(0, 0, 8, 8);
    const le = () => cx.getImageData(0, 0, 16, 16).data;
    const a = le(), b = le();
    const ok = (d, i, r, g, bl) => d[i] === r && d[i + 1] === g && d[i + 2] === bl && d[i + 3] === 255;
    CANVAS_FIEL = ok(a, 0, 250, 190, 20) && ok(a, (15 * 16 + 15) * 4, 37, 99, 235) && a.every((v, i) => v === b[i]);
  } catch (e) { CANVAS_FIEL = false; }
  return CANVAS_FIEL;
}
function analyseImage(img) {
  if (!canvasFiel()) return { h: hueDe(img.src || ""), fit: 1, tone: "light" };
  const N = 96, cv = document.createElement("canvas");
  cv.width = cv.height = N;
  const cx = cv.getContext("2d", { willReadFrequently: true });
  const ar = img.naturalWidth / img.naturalHeight || 1;
  let W = N, H = N;
  if (ar > 1) H = N / ar; else W = N * ar;
  cx.drawImage(img, (N - W) / 2, (N - H) / 2, W, H);
  let d;
  try { d = cx.getImageData(0, 0, N, N).data; } catch (e) { return null; }
  let x0 = N, y0 = N, x1 = -1, y1 = -1, n = 0, lum = 0, sat = 0, branco = 0, hx = 0, hy = 0;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const i = (y * N + x) * 4, a = d[i + 3];
    if (a <= 24) continue;
    n++; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y);
    const r = d[i] / 255, g = d[i + 1] / 255, b = d[i + 2] / 255, mx = Math.max(r, g, b), mn = Math.min(r, g, b), s = mx ? (mx - mn) / mx : 0;
    const l = 0.2126 * r + 0.7152 * g + 0.0722 * b;
    lum += l; sat += s;
    if (l > 0.9 && s < 0.12) branco++;
    if (s > 0.25 && a > 128) {
      const h = Math.atan2(Math.sqrt(3) * (g - b), 2 * r - g - b);
      hx += Math.cos(h) * s; hy += Math.sin(h) * s;
    }
  }
  if (!n) return null;
  const area = n / (N * N), caixa = Math.max(x1 - x0 + 1, y1 - y0 + 1) / N;
  const cantos = [[0, 0], [N - 1, 0], [0, N - 1], [N - 1, N - 1]].filter(([x, y]) => d[(y * N + x) * 4 + 3] > 200).length;
  const mLum = lum / n, mSat = sat / n, mBranco = branco / n;
  const matiz = hx || hy ? Math.round(((Math.atan2(hy, hx) * 180) / Math.PI + 360) % 360) : 220;
  // A rounded tile (the icon is its own coloured square, corners transparent): it fills the cover, the corners painted with the colour of its edge.
  const meio = [[N >> 1, 3], [N >> 1, N - 4], [3, N >> 1], [N - 4, N >> 1]].map(([x, y]) => (y * N + x) * 4);
  const ladoOpaco = meio.every((i) => d[i + 3] > 230);
  let tile = null, gcaixa = 0;
  if (ladoOpaco && cantos < 3 && caixa > 0.92 && area > 0.8) {
    const m = (k) => Math.round(meio.reduce((acc, i) => acc + d[i + k], 0) / 4);
    const spread = Math.max(...[0, 1, 2].map((k) => Math.max(...meio.map((i) => d[i + k])) - Math.min(...meio.map((i) => d[i + k]))));
    if (spread < 40) {
      tile = `rgb(${m(0)}, ${m(1)}, ${m(2)})`;
      // the size of the drawing itself, off the tile: it is what is made the same size in every icon
      const bg = [m(0), m(1), m(2)];
      let gx0 = N, gy0 = N, gx1 = -1, gy1 = -1;
      for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
        const i = (y * N + x) * 4;
        if (d[i + 3] < 128 || Math.hypot(d[i] - bg[0], d[i + 1] - bg[1], d[i + 2] - bg[2]) < 48) continue;
        gx0 = Math.min(gx0, x); gx1 = Math.max(gx1, x); gy0 = Math.min(gy0, y); gy1 = Math.max(gy1, y);
      }
      gcaixa = gx1 >= 0 ? Math.max(gx1 - gx0 + 1, gy1 - gy0 + 1) / N : 0;
      if (gcaixa < 0.1) tile = null;
    }
  }
  let tone = "light";
  if (tile) tone = "tile";
  else if (area > 0.9 || cantos >= 3) tone = "full";
  else if (mBranco > 0.2 || mLum > 0.82 || (mSat < 0.15 && mLum > 0.3 && mLum < 0.75)) tone = "dark";
  else if (mSat > 0.5) tone = "color";
  const reforco = preso(Math.pow(0.6 / area, 0.18), 0.95, 1.18);
  // Every drawing is made to fill the same share of its plate (ALVO), whatever the file's own margins are.
  const ALVO = 0.66, fit = tone === "full" ? 1 : tone === "tile" ? +preso(ALVO / (0.7 * gcaixa), 0.8, 1.7).toFixed(2) : +preso(ALVO / (0.7 * caixa), 0.9, 1.5).toFixed(2);
  return { tone, ...(tile ? { tile } : {}), h: matiz, fit };
}

// A tile icon (its own coloured square) with the colour taken out, so the colour chosen for the cover replaces the whole background:
// what is near the tile colour turns transparent, and the soft edge of what stays is un-mixed from it.
function semFundoTile(img, tile) {
  if (!canvasFiel()) return null;
  const m = /rgb\((\d+), (\d+), (\d+)\)/.exec(tile || "");
  if (!m || !img.naturalWidth) return null;
  const bg = [+m[1], +m[2], +m[3]], N = Math.min(256, img.naturalWidth), cv = document.createElement("canvas");
  cv.width = cv.height = N;
  const cx = cv.getContext("2d", { willReadFrequently: true });
  cx.drawImage(img, 0, 0, N, N);
  let im;
  try { im = cx.getImageData(0, 0, N, N); } catch (e) { return null; }
  const d = im.data;
  // The colour to take off is the picture's own at its edges, not what a cache says it was: a stale reading must not take the drawing off instead.
  const borda = [[N >> 1, 3], [N >> 1, N - 4], [3, N >> 1], [N - 4, N >> 1]].map(([x, y]) => (y * N + x) * 4);
  if (borda.every((i) => d[i + 3] > 230)) {
    const real = [0, 1, 2].map((k) => Math.round(borda.reduce((acc, i) => acc + d[i + k], 0) / 4));
    if (Math.hypot(real[0] - bg[0], real[1] - bg[1], real[2] - bg[2]) > 24) { bg[0] = real[0]; bg[1] = real[1]; bg[2] = real[2]; }
  }
  for (let i = 0; i < d.length; i += 4) {
    if (!d[i + 3]) continue;
    const dist = Math.hypot(d[i] - bg[0], d[i + 1] - bg[1], d[i + 2] - bg[2]);
    const k = preso((dist - 16) / 80, 0, 1);
    if (k < 1) for (let c = 0; c < 3; c++) d[i + c] = k ? preso((d[i + c] - (1 - k) * bg[c]) / k, 0, 255) : d[i + c];
    d[i + 3] = Math.round(d[i + 3] * k);
  }
  cx.putImageData(im, 0, 0);
  return cv.toDataURL("image/png");
}
// On a tile icon, a chosen background replaces the tile's own; without one the original comes back.
function trocaFundoTile(p, img) {
  // Whatever happens below, the picture is never left invisible: a load that never comes (a lazy image in a dialog, a cache that moved on) must not hide the logo.
  clearTimeout(img._seguro); img._seguro = setTimeout(() => { if (img.style.opacity === "0") img.style.opacity = ""; }, 2500);
  // Until the tile is taken off the picture, the picture stays invisible: its own (black, rounded) tile must not show for a moment on the plate.
  if (!p._tile) { img.style.opacity = ""; return; }
  if (!img.naturalWidth) { img.style.opacity = "0"; img.addEventListener("load", () => trocaFundoTile(p, img), { once: true }); return; }
  if (img._cut === undefined) img._cut = semFundoTile(img, p._tile);
  if (!img._cut) { p.setAttribute("data-tone", "full"); img.style.opacity = ""; return; }          // it could not be read: the whole tile, as it is
  if (!img._orig) img._orig = img.src;
  if (img.src !== img._cut) { img.style.opacity = "0"; img.addEventListener("load", () => { img.style.opacity = ""; }, { once: true }); img.src = img._cut; }
  else img.style.opacity = "";
}

// The background behind an icon: one colour, or a gradient from the first to the second.
const fundoIcone = (c1, c2) => (c2 ? `linear-gradient(160deg, ${c1}, ${c2})` : c1);

function decoratePlate(p, a, img) {
  const cfg = a.icon_cfg || {};
  const aplica = (info) => {
    img._info = info;                                // the last reading, so a colour chosen later (the sheet) can redraw the plate
    p.style.setProperty("--h", String(info.h));
    p.style.setProperty("--fit", String(cfg.fit || info.fit));
    // A logo that fills its whole plate (the four squares of Windows) has no plate colour to change: once a colour is chosen it sits on a plate.
    const tone0 = cfg.tone || info.tone, tone = tone0 === "full" && p._cor ? "light" : tone0;
    if (tone && tone !== "light") p.setAttribute("data-tone", tone); else p.removeAttribute("data-tone");
    if (tone === "tile" && info.tile) p.style.setProperty("--tilec", info.tile);
    p._tile = tone === "tile" ? info.tile : null;
    trocaFundoTile(p, img);
    // A full-bleed picture with see-through parts (the mascot cut out of its background) shows the colour the manifest gives behind it: that is `data-fullbg`, not a plate chosen over a logo.
    p.removeAttribute("data-fullbg");
    if (cfg.bg && tone !== "full") { p.setAttribute("data-custom", "1"); p.style.setProperty("--bgc", fundoIcone(cfg.bg, cfg.bg2)); }
    else { p.removeAttribute("data-custom"); if (cfg.bg && tone === "full") { p.setAttribute("data-fullbg", "1"); p.style.setProperty("--bgc", fundoIcone(cfg.bg, cfg.bg2)); } }
  };
  p.style.setProperty("--h", String(hueDe(a.id)));
  img._aplica = aplica;                              // the plate that holds this image now: a kept image moves from plate to plate
  const conhecida = ICON_INFO[a.icon];
  if (conhecida) return aplica(conhecida);
  aplica({ h: hueDe(a.id), fit: 1, tone: "light" });
  if (cfg.bg) { img.style.opacity = "0"; clearTimeout(img._seguro); img._seguro = setTimeout(() => { if (img.style.opacity === "0") img.style.opacity = ""; }, 2500); }   // a chosen plate and a picture not read yet: it may carry a tile of its own, so it waits for the reading (never for long)
  if (img._lendo) return;                            // one read per image: a second one would read the picture already cut and keep the wrong tone
  img._lendo = true;
  const ler = () => {
    img._lendo = false;
    if (img._orig) return;                           // already cut (the tile taken off): it is another picture now
    const info = analyseImage(img);
    if (!info) { img.style.opacity = ""; return; }
    ICON_INFO[a.icon] = info;
    try { localStorage.setItem("qh-icons7", JSON.stringify(ICON_INFO)); } catch (e) { /* the cache is a courtesy */ }
    img._aplica(info);
  };
  if (img.complete && img.naturalWidth) ler(); else img.addEventListener("load", ler, { once: true });
}

function iconPlate(a, tam = "") {
  const img = h("img", { src: a.icon, alt: "", loading: "lazy", referrerpolicy: "no-referrer" });
  const p = h("span", { class: `plate ${tam}`.trim() }, img);
  decoratePlate(p, a, img);
  logoEscuro(p, a, img);
  return p;
}

// An app with a logo of its own for the dark theme (`icon-dark.*`): both are in the plate, and the CSS shows the one for the theme in use,
// so a change of theme needs no redraw. The plate's colour and tone are read from the main logo. Safe to call again on the same plate.
function logoEscuro(p, a, img) {
  for (const velho of p.querySelectorAll("img.dk")) velho.remove();
  img.classList.remove("lt");
  p.removeAttribute("data-dual"); p.removeAttribute("data-logo");
  if (!a.icon_dark) return;
  img.classList.add("lt");
  p.append(h("img", { class: "dk", src: a.icon_dark, alt: "", loading: "lazy", referrerpolicy: "no-referrer" }));
  p.setAttribute("data-dual", "1");
  // The version: what the person fixed, else the one that reads on the plate's colour (a dark plate takes the light drawing), else the theme's (CSS).
  const escolha = (a.look || {}).icon_theme, porFundo = logoPorFundo(a.icon_cfg || {});
  const v = escolha === "light" || escolha === "dark" ? escolha : porFundo;
  if (v) p.setAttribute("data-logo", v); else p.removeAttribute("data-logo");
}

// Which version of a two-logo icon reads on a plate colour: the dark-theme one (light drawing) on a dark plate, the other on a light one. "" when no colour is set.
function logoPorFundo(cfg) {
  const lum = (hex) => {
    const m = /^#?([0-9a-f]{6})$/i.exec(hex || "");
    if (!m) return null;
    const n = parseInt(m[1], 16), f = (c) => { c /= 255; return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); };
    return 0.2126 * f((n >> 16) & 255) + 0.7152 * f((n >> 8) & 255) + 0.0722 * f(n & 255);
  };
  const l1 = lum(cfg.bg), l2 = lum(cfg.bg2);
  if (l1 === null) return "";
  return (l2 === null ? l1 : (l1 + l2) / 2) < 0.2 ? "dark" : "light";
}

// -- recently used ----------------------------------------------------------------------------
function touchRecent(id) {
  S.recent = [id, ...(S.recent || []).filter((x) => x !== id)].slice(0, 8);
  try { localStorage.setItem("qh-recent", JSON.stringify(S.recent)); } catch (e) { /* kept for this session */ }
}

// -- the card over a cover: what the app is doing now, and the three things done most --------------------
// It opens when the pointer rests on a cover (a touch screen has the long-press menu instead), stays while the pointer is on it, and goes away on scroll.
const CARTAO_ABRE = 500, CARTAO_SOME = 300;          // ms: the pointer rests this long on a cover before its card opens, and is away this long before it goes
let cartaoFim = null, cartaoIni = null, cartaoAlvo = null;
function ocultarCartao() {
  clearTimeout(cartaoFim); clearTimeout(cartaoIni);
  const el = $("cap-tip"); if (el) el.hidden = true;
  if (cartaoAlvo && cartaoAlvo.classList) cartaoAlvo.classList.remove("tip-on");        // the cover keeps its hover look while the card is open
}
// Goes away at once when the pointer leaves both the cover and the card; moving from one to the other (the card reaches over the gap) keeps it.
function agendarOcultar(ev) {
  const para = ev && ev.relatedTarget, el = $("cap-tip");
  const dentro = (n, no) => !!(n && no && no.contains && no.contains(n));
  if (para && el && !el.hidden && (dentro(para, el) || dentro(para, cartaoAlvo))) { clearTimeout(cartaoFim); return; }
  clearTimeout(cartaoIni);                                  // not open yet: it never will be
  clearTimeout(cartaoFim);
  cartaoFim = setTimeout(ocultarCartao, CARTAO_SOME);               // a moment to come back before it goes
}
// Beside the cover, the top of the card level with the top of the cover as it looks in hover (bigger by a few pixels): measured in that final state.
function posicionarCartao(el, alvo, wPadrao, hPadrao) {
  const placa = (alvo.querySelector && alvo.querySelector(".plate")) || alvo;
  if (alvo.classList) {
    const t0 = placa.style.transition;
    placa.style.transition = "none";
    alvo.classList.add("tip-on");
    var r = placa.getBoundingClientRect ? placa.getBoundingClientRect() : { left: 0, right: 0, top: 0 };
    void placa.offsetWidth;
    placa.style.transition = t0;
  } else r = { left: 0, right: 0, top: 0 };
  const w = el.offsetWidth || wPadrao, vw = globalThis.innerWidth || 1200, vh = globalThis.innerHeight || 800;
  const folga = 2;                       // almost touching: a wider gap shows a sliver of the next cover between the two
  el.style.left = `${r.right + folga + w > vw ? Math.max(8, r.left - w - folga) : r.right + folga}px`;
  el.style.top = `${Math.max(8, Math.min(r.top, vh - (el.offsetHeight || hPadrao) - 8))}px`;
}
function mostrarCartao(alvo, a) {
  clearTimeout(cartaoFim); clearTimeout(cartaoIni);
  if (cartaoAlvo === alvo && $("cap-tip") && !$("cap-tip").hidden) return;           // already open for this cover: nothing to redraw
  if (cartaoAlvo && cartaoAlvo !== alvo && cartaoAlvo.classList) cartaoAlvo.classList.remove("tip-on");
  cartaoAlvo = alvo;
  cartaoIni = setTimeout(() => {
    if ($("ctx").classList.contains("open") || document.querySelector("dialog[open]")) return;
    if (alvo.isConnected === false) return;                       // the grid was redrawn meanwhile: this cover is gone
    $("cap-tip").className = "";
    const el = $("cap-tip"), principal = mainUnit(a), [cor, estado] = runDot(a, true), rodando = runState(a) !== "stopped";
    const novo = behind(a)[0], url = openUrl(a), res = resText(a);
    const linha = (k, v) => v ? [h("dt", {}, k), h("dd", {}, v)] : [];
    fill(el, h("h4", {}, a.name),
      h("dl", {}, ...linha(t("capState"), h("span", { class: "cap-state", title: runDot(a)[1] }, h("i", { class: `led ${cor}`, "aria-hidden": "true" }), ` ${estado}`)), ...linha(t("capUsing"), res),
        ...linha(t("capVersion"), principal ? `${tagOf(principal.installed_image)}${novo ? ` → ${S.upd[novo.unit].there}` : ""}` : ""), ...linha(t("capCategory"), trilha(a))),
      h("div", { class: "cap-btns" },
        h("button", { type: "button", class: "go", onclick: () => { ocultarCartao(); if (url) { touchRecent(a.id); window.open(url, "_blank", "noopener"); } else openPanel(a.id); } }, url ? t("open") : t("manage")),
        h("button", { type: "button", onclick: () => { ocultarCartao(); control(a, rodando ? "stop" : "play"); } }, rodando ? t("stopApp") : t("ctxStart")),
        h("button", { type: "button", title: t("customize"), "aria-label": t("customize"), onclick: () => { ocultarCartao(); openPanel(a.id); showCustom(current()); } }, icone("gear"))));
    el.onmouseenter = () => { clearTimeout(cartaoFim); }; el.onmouseleave = (ev) => agendarOcultar(ev);
    el.hidden = false;
    posicionarCartao(el, alvo, 262, 220);
  }, CARTAO_ABRE);
}
globalThis.addEventListener && addEventListener("scroll", ocultarCartao, true);

// -- the right-click menu of an app ----------------------------------------------------------
const hideCtx = () => $("ctx").classList.remove("open");
function ctxMenu(x, y, a) {
  const m = $("ctx"), [cls, estado] = runDot(a), rodando = runState(a) !== "stopped", pausado = runState(a) === "paused";
  const novo = behind(a)[0], mudou = a.units.find((u) => u.installed && u.drift), url = openUrl(a), principal = mainUnit(a);
  const item = (rotulo, acao, extra = "") => h("button", { type: "button", role: "menuitem", class: `it ${extra}`.trim(), onclick: () => { hideCtx(); acao(); } }, rotulo);
  const gerir = (f) => () => { openPanel(a.id); f(); };
  fill(m,
    h("div", { class: "hd" }, iconPlate(a, "xs"), h("div", {}, h("b", {}, a.name),
      h("small", {}, h("i", { class: `dot ${cls}` }), `${estado}${principal ? ` · ${tagOf(principal.installed_image)}` : ""}`))),
    novo ? item(`↑ ${t("upgradeTo")(S.upd[novo.unit].there)}`, gerir(() => updateNow("upgrade")), "up")
      : mudou ? item(`↑ ${t("update")}`, gerir(() => updateNow("update")), "up") : null,
    ...(opcoesAbrir(a).length ? opcoesAbrir(a).map(([rotulo, u]) => item(`${t("openVia")} ${rotulo.toLowerCase()}`, () => { touchRecent(a.id); window.open(u, "_blank", "noopener"); }))
      : [url ? item(t("open"), () => { touchRecent(a.id); window.open(url, "_blank", "noopener"); }) : null]),
    item(t("manage"), () => openPanel(a.id)),
    item(t("customize"), gerir(() => showCustom(current()))),
    h("div", { class: "sep" }),
    rodando ? item(t("restart"), () => restartApp(a)) : item(t("ctxStart"), () => control(a, "play")),
    rodando && !pausado ? item(t("ctxPause"), () => control(a, "pause")) : null,
    pausado ? item(t("ctxResume"), () => control(a, "play")) : null,
    rodando ? item(t("stopApp"), () => control(a, "stop")) : null,
    rodando && principal ? item(t("console"), gerir(() => showConsole(principal.unit))) : null,
    principal ? item(t("logs"), gerir(() => showLogs(principal.unit))) : null,
    h("div", { class: "sep" }),
    item(t("remove"), gerir(() => plan("remove")), "dn"));
  m.classList.add("open");
  const w = m.offsetWidth || 280, alt = m.offsetHeight || 360, vw = globalThis.innerWidth || 1200, vh = globalThis.innerHeight || 800;
  m.style.left = `${Math.max(8, Math.min(x, vw - w - 8))}px`;
  m.style.top = `${Math.max(8, Math.min(y, vh - alt - 8))}px`;
}
document.addEventListener("click", hideCtx);
document.addEventListener("scroll", hideCtx, true);
document.addEventListener("keydown", (ev) => { if (ev.key === "Escape") hideCtx(); });

// What a cover looks like, apart from its plate (which is drawn from the image): to tell a cover that changed from one that did not.
function assinatura(no) {
  const c = no.cloneNode(true), pl = c.querySelector(".plate"), a = no._app || {};
  if (pl) pl.remove();
  c.classList.remove("tip-on");
  return `${c.outerHTML}|${a.icon}|${a.icon_dark || ""}|${JSON.stringify(a.icon_cfg || null)}`;
}
// Puts `novos` (covers, each with its `_app`) in `pai`, leaving in place the ones that did not change: no new node, so no image to load again,
// no hover to restart under the pointer. Only what differs is replaced, moved or removed.
function reconciliar(pai, novos) {
  if (!pai.children || typeof pai.children[Symbol.iterator] !== "function" || !pai.insertBefore) { fill(pai, ...novos); return; }      // no real DOM (the tests)
  const velhos = new Map();
  for (const c of pai.children) if (c._app) velhos.set(c._app.id, c);
  const finais = novos.map((n) => {
    n._sig = assinatura(n);
    const o = velhos.get(n._app.id);
    if (o && o._sig === n._sig) { o._app = n._app; return o; }
    return n;
  });
  finais.forEach((no, i) => { const atual = pai.children[i]; if (atual !== no) pai.insertBefore(no, atual || null); });
  while (pai.children.length > finais.length) pai.lastElementChild.remove();
}
function tile(a) {
  const st = health(a), url = openUrl(a);
  const silencioso = !st || [t("running"), t("pausedBadge"), t("stoppedBadge"), t("changed")].includes(st[1]) || st[1].startsWith(t("newVersion"));
  let tempo;
  const [corLed, textoLed] = runDot(a);
  const corpo = [
    iconPlate(a),
    h("h3", {}, a.name),
    !silencioso && h("span", { class: `badge ${st[0]}`, title: st[2] || null }, st[1]),
    svcLine(a),
    h("span", { class: `led ${corLed}`, "aria-hidden": "true", title: textoLed }),         // the state, as a square lamp in the corner of the cover
    hasUpdate(a) ? h("span", { class: "cap-tag" }, t("updateTag")) : null,
  ];
  const abre = () => touchRecent(a.id);
  const carta = h("div", { class: "card tile", "data-run": runState(a),      // a stopped or paused app greys out (CSS)
    oncontextmenu: (ev) => { ev.preventDefault(); ev.stopPropagation(); ocultarCartao(); ctxMenu(ev.clientX, ev.clientY, carta._app); },
    onmouseenter: (ev) => mostrarCartao(ev.currentTarget || ev.target, carta._app), onmouseleave: (ev) => agendarOcultar(ev),
    ontouchstart: (ev) => { const p = ev.touches && ev.touches[0]; if (p) tempo = setTimeout(() => ctxMenu(p.clientX, p.clientY, carta._app), 550); },
    ontouchend: () => clearTimeout(tempo), ontouchmove: () => clearTimeout(tempo) },
    url
      ? h("a", { class: "tile-open", href: url, target: "_blank", rel: "noopener noreferrer", "aria-label": `${t("open")} ${a.name}`, onclick: abre }, ...corpo)
      : h("button", { class: "tile-open", type: "button", onclick: () => { abre(); openPanel(a.id); } }, ...corpo));
  carta._app = a;                     // the app it shows now: a cover that is kept across a redraw gets the new object (reconciliar)
  return carta;
}

// The "…" of a store row: a small menu beside the button, like the Steam list's.
// A square cover of a store app, for the "added recently" row.
const capaLoja = (a) => h("button", { type: "button", class: "card tile", "data-run": "running", onclick: () => openPanel(a.id, true, "store") }, iconPlate(a), h("h3", {}, a.name));

function storeMenu(btn, a) {
  const m = $("ctx"), gh = a.source && /^https:\/\/github\.com\//.test(a.source);
  const item = (rotulo, acao) => h("button", { type: "button", role: "menuitem", class: "it", onclick: () => { hideCtx(); acao(); } }, rotulo);
  const ext = (u) => () => window.open(u, "_blank", "noopener");
  fill(m, item(t("menuDetails"), () => openPanel(a.id, true, "store")),
    a.installed || a.deprecated ? null : item(t("installCustom"), () => { openPanel(a.id, false, "store"); showCustom(a, null, true); }),
    a.installed && !a.instance_of && !a.deprecated && !a.units.some((u) => u.only_unit) ? item(t("newCustomInstall"), () => { S.current = a.id; showInstanceSheet(a); }) : null,
    a.website ? item(t("lkSite"), ext(a.website)) : null,
    a.source ? item(t(gh ? "lkRepoGh" : "lkRepo"), ext(a.source)) : null,
    a.docs ? item(t("lkDocs"), ext(a.docs)) : null);
  m.classList.add("open");
  const r = btn.getBoundingClientRect ? btn.getBoundingClientRect() : { left: 0, bottom: 0, right: 0 };
  const w = m.offsetWidth || 220, vw = globalThis.innerWidth || 1200, vh = globalThis.innerHeight || 800;
  m.style.left = `${Math.max(8, Math.min(r.right - w, vw - w - 8))}px`;
  m.style.top = `${Math.max(8, Math.min(r.bottom + 4, vh - (m.offsetHeight || 160) - 8))}px`;
}

// Why an app cannot be installed here, or null: a Podman older than it needs, or an architecture it does not publish.
const ARQ_HOST = { x86_64: "amd64", aarch64: "arm64", arm64: "arm64", amd64: "amd64" };
function indisponivel(a) {
  if (a.podman_too_old) return t("podmanOld")(a.min_podman, S.podman);
  const host = ARQ_HOST[(((S.hostData || {}).host || {}).arch) || ""];
  const lista = (a.architectures || []).map((x) => String(x).replace(/^linux\//, ""));
  if (host && lista.length && !lista.includes(host)) return t("archNo")(host);
  return null;
}
// The button of a store row: what it can do now (install, update, wait, or nothing, with the reason).
function botaoLoja(a) {
  const ocupado = S.activeApp === a.id ? S.activeAction : null;
  if (ocupado) return h("span", { class: "get got", "aria-live": "polite" }, ocupado === "install" ? t("installingNow") : t("updatingNow"));
  if (a.installed) return h("span", { class: "get got", "aria-hidden": "true" }, t("installedBadge"));      // updating is done from My apps and the bell, not here
  const motivo = indisponivel(a);
  if (motivo) return h("button", { type: "button", class: "get", disabled: true, title: motivo, "aria-label": `${t("unavailable")}: ${motivo}` }, t("unavailable"));
  return h("button", { type: "button", class: "get", onclick: () => instalar(a.id) }, t("getApp"));
}
// The labels under a row's description: its category, what it needs that is not installed, a database of its own.
function etiquetasLoja(a) {
  const banco = a.units.some((u) => /(postgres|mariadb|mysql|mongo|redis|valkey|memcached)/.test(u.unit));
  return [groupOf(a), ...(a.installed ? [] : needs(a).map((x) => t("needsTag")(x.name))), ...(banco ? [t("tagDb")] : [])].slice(0, 3);
}

// 25414 -> "25k", 1530 -> "1.5k" (the card is narrow; the facts of the app give the whole number).
const estrelasCurtas = (n) => new Intl.NumberFormat(S.lang === "pt" ? "pt-BR" : "en", { notation: "compact", maximumFractionDigits: 1 }).format(n);

function storeCard(a) {
  const motivo = a.installed || a.deprecated ? null : indisponivel(a);
  return h("div", { class: `card store${motivo ? " off" : ""}`,
    onmouseenter: (ev) => mostrarCartaoLoja(ev.currentTarget || ev.target, a), onmouseleave: (ev) => agendarOcultar(ev) },
    h("button", { type: "button", class: "store-open", "aria-label": a.name, onclick: () => { ocultarCartao(); openPanel(a.id, true, "store"); } }),
    iconPlate(a, "lg"),
    h("div", { class: "tx" }, h("h3", { class: "with-stars" }, h("span", { class: "nm" }, a.name), a.stars ? h("span", { class: "stars-n", title: `${t("factStars")}: ${new Intl.NumberFormat(S.lang === "pt" ? "pt-BR" : "en").format(a.stars)}` }, icone("ph-star"), estrelasCurtas(a.stars)) : null, a.deprecated ? h("span", { class: "badge warn" }, a.installed ? `${t("deprecatedBadge")} · ${t("installedBadge")}` : t("deprecatedBadge")) : null),
      h("p", { class: "desc" }, plain(a.description[S.lang] || a.description.en))),
    h("div", { class: "tags" }, ...etiquetasLoja(a).map((x) => h("span", { class: "tag", title: x }, x))),
    h("button", { type: "button", class: "more", title: t("moreLabel"), "aria-label": `${t("moreLabel")} ${a.name}`, onclick: (ev) => { ev.stopPropagation(); ocultarCartao(); storeMenu(ev.currentTarget || ev.target, a); } }, "···"),
    a.deprecated ? null : botaoLoja(a));
}

// The card over a store row, after a second: the first screenshot, the whole description and who makes it.
function mostrarCartaoLoja(alvo, a) {
  clearTimeout(cartaoFim); clearTimeout(cartaoIni);
  if (cartaoAlvo === alvo && $("cap-tip") && !$("cap-tip").hidden) return;           // already open for this cover: nothing to redraw
  if (cartaoAlvo && cartaoAlvo !== alvo && cartaoAlvo.classList) cartaoAlvo.classList.remove("tip-on");
  cartaoAlvo = alvo;
  cartaoIni = setTimeout(() => {
    if ($("ctx").classList.contains("open") || document.querySelector("dialog[open]")) return;
    if (alvo.isConnected === false) return;                       // the grid was redrawn meanwhile: this cover is gone
    const el = $("cap-tip"), foto = (a.screenshots || [])[0];
    const linha = (k, v) => v ? [h("dt", {}, k), h("dd", {}, v)] : [];
    el.className = "wide";
    fill(el, foto ? h("img", { class: "shot", src: foto, alt: "", loading: "lazy" }) : null, h("h4", {}, a.name),
      h("p", { class: "cap-desc" }, plain(a.description[S.lang] || a.description.en)),
      h("dl", {}, ...linha(t("capCategory"), groupOf(a)), ...linha(t("factAuthor"), a.author), ...linha(t("factLicense"), a.license), ...linha(t("factArch"), (a.architectures || []).join(", "))));
    el.onmouseenter = () => { clearTimeout(cartaoFim); }; el.onmouseleave = (ev) => agendarOcultar(ev);
    el.hidden = false;
    posicionarCartao(el, alvo, 320, 260);
  }, CARTAO_ABRE);
}

// -- home: greeting, the server at a glance, what you used last --------------------------------------
S.hist = { cpu: [], mem: [], disk: [], net: [] };
function pushHist(d) {
  const poe = (k, v) => { if (v === null || v === undefined || Number.isNaN(v)) return; S.hist[k].push(v); if (S.hist[k].length > 24) S.hist[k].shift(); };
  poe("cpu", d.cpu && d.cpu.pct !== null && d.cpu.pct !== undefined ? d.cpu.pct : (d.load !== null && d.cpus ? Math.min(100, (d.load / d.cpus) * 100) : null));
  poe("mem", d.mem ? (d.mem.used / d.mem.total) * 100 : null);
  poe("disk", d.disk ? (d.disk.used / d.disk.total) * 100 : null);
  poe("net", d.net && d.net.rx_rate !== null && d.net.rx_rate !== undefined ? d.net.rx_rate : null);
}
const MH_MAX = 90;                   // the points the charts keep: 90 readings of 5 s, seven and a half minutes

// The readings the charts draw: a longer tail than the Home's four little sparklines.
function pushMetricas(d) {
  const poe = (k, v) => { if (v === null || v === undefined || Number.isNaN(v)) return; (S.mh[k] = S.mh[k] || []).push(v); if (S.mh[k].length > MH_MAX) S.mh[k].shift(); };
  poe("cpu", d.cpu && d.cpu.pct);
  poe("read", d.io && d.io.read_rate);
  poe("write", d.io && d.io.write_rate);
  poe("rx", d.net && d.net.rx_rate);
  poe("tx", d.net && d.net.tx_rate);
}

async function pollWidgets() {
  if (document.hidden || S.view !== "metrics") return;
  const pedidos = [api("/api/events").then((r) => { S.events = r.events; }), api("/api/stack").then((r) => { S.stack = r.stack; })];
  if (!S.unusedAt || Date.now() - S.unusedAt > 300000) {
    pedidos.push(api("/api/resources").then((r) => { S.unused = { images: (r.images || []).slice(0, 3), total: (r.images || []).length, rec: r.reclaimable || 0 }; S.unusedAt = Date.now(); }));
  }
  pollTailnet();          // on its own: netcheck and the certificates take seconds, and the other cards need not wait
  await Promise.allSettled(pedidos);
  for (const [chave, campo] of [["events", "events"], ["stack", "stack"], ["unused", "unused"]]) if (S[campo] !== undefined && S[campo] !== null) cacheGuardar(chave, S[campo]);
  renderMetrics();
}

async function pollTailnet(forcar) {
  if (!forcar && S.tailnetAt && Date.now() - S.tailnetAt < 300000) return;
  S.tailnetAt = Date.now();
  S.tailnetBusy = true;
  try { S.tailnetHealth = (await api(`/api/tailnet-health${forcar ? "?refresh=1" : ""}`)).health; } catch (e) { S.tailnetAt = 0; }
  S.tailnetBusy = false;
  renderMetrics();
}

const ORDENS_LOJA = ["name", "installed", "notinstalled", "category", "added", "popular", "update"];
const FILTROS_LOJA = { all: () => true, installed: (a) => a.installed, notinstalled: (a) => !a.installed };
const lojaMostrada = () => daLoja().filter((a) => casaSel(a) && (FILTROS_LOJA[S.storeFilter] || FILTROS_LOJA.all)(a));
const ORDENS = ["name", "state", "recent", "cpu", "mem", "update"];
function renderHome() {
  const el = $("home");
  const filtrando = !!S.search.trim() || !!S.filter;
  if (S.view === "store" && !S.search.trim()) {
    const prateleiras = !S.sel && S.storeFilter === "all" ? [
      ["sort_added", daLoja().filter((a) => a.added && !a.deprecated).sort((x, y) => y.added - x.added).slice(0, 8)],
      ["sort_popular", daLoja().filter((a) => a.stars && !a.deprecated).sort((x, y) => y.stars - x.stars).slice(0, 8)]].filter(([, l]) => l.length) : [];
    const faixa = ([titulo, lista]) => {
      const fila = h("div", { class: "row-scroll" }, ...lista.map(capaLoja));
      const rolar = (d) => () => fila.scrollBy({ left: d * fila.clientWidth * .9, behavior: "smooth" });
      return h("div", {}, h("div", { class: "sect" }, t(titulo), h("span", { class: "rule" }),
        h("button", { type: "button", class: "arrow", "aria-label": t("scrollLeft"), onclick: rolar(-1) }, icone("chevron-left")),
        h("button", { type: "button", class: "arrow", "aria-label": t("scrollRight"), onclick: rolar(1) }, icone("chevron-right"))), fila);
    };
    const seg = (valor, atual, rotulo, ao) => h("button", { type: "button", "aria-pressed": String(valor === atual), onclick: () => ao(valor) }, rotulo);
    fill(el,
      ...prateleiras.map(faixa),
      h("div", { class: "sect" }, h("span", { class: "title-text" }, rotuloSel()), h("small", {}, `(${lojaMostrada().length})`),
        h("div", { class: "seg", role: "group", "aria-label": t("filterLabel") },
          ...[["all", t("all")], ["installed", t("fInstalled")], ["notinstalled", t("fNot")]].map(([k, r]) => seg(k, S.storeFilter, r, (v) => { S.storeFilter = v; renderGrid(); }))),
        h("label", { class: "order" }, t("sortBy"), h("select", { "aria-label": t("sortBy"), onchange: (ev) => { S.storeOrder = ev.target.value; try { localStorage.setItem("qh-store-order", S.storeOrder); } catch (e) { /* session only */ } renderGrid(); } },
          ...ORDENS_LOJA.map((k) => h("option", { value: k, selected: S.storeOrder === k }, t(`sort_${k}`))))),
        h("span", { class: "rule" }),
        h("div", { class: "seg cols", role: "group", "aria-label": t("colsGroup") },
          ...[1, 2, 3].map((n) => h("button", { type: "button", "aria-pressed": String(S.storeCols === n), title: t("colsLabel")(n), "aria-label": t("colsLabel")(n),
            onclick: () => { S.storeCols = n; try { localStorage.setItem("qh-store-cols", String(n)); } catch (e) { /* session only */ } renderGrid(); } }, String(n))))));
    return;
  }
  if (S.view !== "apps" || !installed().length || filtrando) { fill(el); return; }
  const mine = installed();
  const recentes = (S.recent || []).map((id) => mine.find((a) => a.id === id)).filter(Boolean).slice(0, 8);
  const grupos = S.tree.map(({ group, categories }) => ({ group, categories: categories.filter((c) => mine.some((a) => casaSel(a, { c: c.en }))).map((c) => ({ ...c, children: c.children.filter((k) => mine.some((a) => casaSel(a, { c: k.en }))) })) })).filter((g) => g.categories.length);
  const semCat = mine.some((a) => !a.category);
  let fila = el.querySelector && el.querySelector(".row-scroll[data-recentes]");       // the same row as before, so its covers (and the scroll) stay
  if (fila) reconciliar(fila, recentes.map(tile));
  else { fila = h("div", { class: "row-scroll", "data-recentes": "1" }); reconciliar(fila, recentes.map(tile)); }
  const rolar = (d) => () => fila.scrollBy({ left: d * fila.clientWidth * .9, behavior: "smooth" });
  fill(el,
    recentes.length ? h("div", {}, h("div", { class: "sect" }, t("recent"), h("span", { class: "rule" }),
      h("button", { type: "button", class: "arrow", "aria-label": t("scrollLeft"), onclick: rolar(-1) }, icone("chevron-left")),
      h("button", { type: "button", class: "arrow", "aria-label": t("scrollRight"), onclick: rolar(1) }, icone("chevron-right"))), fila) : null,
    h("div", { class: "sect" }, h("select", { class: "title-select", "aria-label": t("allApps"), onchange: (ev) => { S.cat = ev.target.value || null; renderGrid(); } },
        h("option", { value: "", selected: !S.cat }, t("allApps")),
        ...grupos.map(({ group, categories }) => h("optgroup", { label: nomeDe(group) },
          h("option", { value: `g:${group.en}`, selected: S.cat === `g:${group.en}` }, t("allOf")(nomeDe(group))),
          ...categories.flatMap((c) => [c, ...c.children.map((k) => ({ ...k, kind: true }))].map((n) => h("option", { value: n.en, selected: S.cat === n.en }, (n.kind ? "\u00a0\u00a0" : "") + nomeDe(n)))))),
        semCat ? h("option", { value: "none", selected: S.cat === "none" }, t("other")) : null),
      h("small", {}, `(${mine.length})`), h("label", { class: "order" }, t("sortBy"),
      h("select", { "aria-label": t("sortBy"), onchange: (ev) => { S.order = ev.target.value; try { localStorage.setItem("qh-order", S.order); } catch (e) { /* session only */ } renderGrid(); } },
        ...ORDENS.map((k) => h("option", { value: k, selected: S.order === k }, t(`sort_${k}`))))), h("span", { class: "rule" })));
}

// An install made under an app the repository split (media-stack): said above everything, with the way to move it.
function renderLegacy() {
  const el = $("legacy"), achados = S.legacy || [];
  el.hidden = !achados.length;
  fill(el, ...achados.flatMap((x) => [
    h("b", {}, t("legacyTitle")(x.from, x.units.length)),
    h("p", { class: "muted" }, t("legacyBody")),
    h("button", { type: "button", onclick: () => jobWindow(t("legacyRunning"), () => api("/api/migrate", { from: x.from })) }, t("legacyButton"))]));
}

function renderGrid() {
  const metricas = S.view === "metrics";
  $("grid").hidden = metricas;
  $("home").hidden = metricas;
  $("metrics").hidden = !metricas;
  $("logs-page").hidden = S.view !== "logs";
  $("storage-page").hidden = S.view !== "storage";
  $("sandboxes-page").hidden = S.view !== "sandboxes";
  $("files-page").hidden = S.view !== "files";
  $("settings-page").hidden = S.view !== "settings";
  $("backups-page").hidden = S.view !== "backups";
  $("news-page").hidden = S.view !== "news";
  if (S.view === "news") { $("grid").hidden = true; $("home").hidden = true; $("empty").hidden = true; renderNews(); renderHead(); return; }
  if (S.view === "files" || S.view === "settings" || S.view === "backups") { $("grid").hidden = true; $("home").hidden = true; $("empty").hidden = true; renderHead(); return; }
  if (S.view === "storage") { $("grid").hidden = true; $("home").hidden = true; $("empty").hidden = true; if (!S.st.painted) renderStorage(); renderHead(); return; }
  if (S.view === "sandboxes") { $("grid").hidden = true; $("home").hidden = true; $("empty").hidden = true; if (!S.sbxBuilt && !S.sbxAsked) { S.sbxAsked = true; renderSandboxes(); } renderHead(); return; }
  if (S.view === "logs") { $("grid").hidden = true; $("home").hidden = true; $("empty").hidden = true; renderLogsPage(); renderHead(); return; }
  if (metricas) { $("empty").hidden = true; renderMetrics(); renderHead(); return; }
  renderLegacy();
  const q = S.search.trim().toLowerCase();
  const meus = S.view === "apps";
  const pool = meus ? installed().filter(FILTERS[S.filter] || (() => true)).filter((a) => casaSel(a, selDeCat()))
                    : lojaMostrada();
  const shown = pool.filter((a) => matches(a, q));
  if (!meus) {
    const chave = { installed: (a) => (a.installed ? 0 : 1), notinstalled: (a) => (a.installed ? 1 : 0), category: () => 0,
      added: (a) => -(a.added || 0), popular: (a) => -(a.stars || 0), update: (a) => (hasUpdate(a) ? 0 : 1) }[S.storeOrder] || (() => 0);
    const alta = S.sel && S.sel.trend ? (a) => emAlta().indexOf(a.id) : () => 0;        // the trending list is in the order of the gain
    shown.sort((x, y) => alta(x) - alta(y) || chave(x) - chave(y) || (S.storeOrder === "category" ? posCategoria(x) - posCategoria(y) : 0) || x.name.localeCompare(y.name, S.lang));
  }
  if (meus) {
    const uso = (a, k) => { const r = resources(a); return r ? r[k] : -1; };
    const chave = {
      state: (a) => ({ running: 0, paused: 1 }[runState(a)] ?? 2),
      recent: (a) => { const i = (S.recent || []).indexOf(a.id); return i < 0 ? 99 : i; },
      cpu: (a) => -uso(a, "cpu"), mem: (a) => -uso(a, "mem"), update: (a) => (hasUpdate(a) ? 0 : 1),
    }[S.order] || (() => 0);
    shown.sort((x, y) => chave(x) - chave(y) || x.name.localeCompare(y.name, S.lang));
  }
  if (q) shown.sort((x, y) => nomeBate(x, q) - nomeBate(y, q));       // stable: the chosen order stays inside each group
  $("grid").className = meus ? "apps" : "";
  if (meus) $("grid").removeAttribute("data-cols"); else $("grid").setAttribute("data-cols", String(S.storeCols));
  if (meus) reconciliar($("grid"), shown.map(tile));       // a cover that did not change stays where it is: the hover on it is not restarted
  else fill($("grid"), ...shown.map(storeCard));
  renderHome();
  renderHead();
  $("empty").hidden = shown.length > 0;
  if (!S.loaded) fill($("empty"), t("loadingApps"));                    // not "none installed" before the catalog answers
  else if (!shown.length) {
    const semApps = meus && !installed().length && !q;
    fill($("empty"), semApps ? t("noneInstalled") : t("none"),
      semApps ? h("button", { type: "button", onclick: () => setView("store") }, t("goStore")) : null);
  }
}

function aplicarCatalogo(cat) {
  S.loaded = true;
  S.apps = cat.apps;
  S.rule = cat.access;
  S.podman = cat.podman;
  S.podmanRec = cat.podman_recommended;
  S.podmanOutdated = !!cat.podman_outdated;
  S.ociRuntime = cat.oci_runtime || "";
  S.legacy = cat.legacy || [];
  S.trendSince = cat.trending_since || null;
  S.tree = cat.categories || [];             // the groups and their categories, in the awesome-selfhosted order
  if (!S.view) {
    const hash = (location.hash || "").slice(1);
    S.view = ["apps", "store", "news", "metrics", "logs", "storage", "sandboxes"].includes(hash) ? hash : (installed().length ? "apps" : "store");
    setTimeout(pollWidgets, 0);          // the cards of the Metrics page that come from the server, now that there is a view to draw them in
  }
}

function pintarTudo(painel = true) {
  renderTabs();
  renderGroups();
  renderGrid();
  if (painel && S.current && $("panel").open) renderPanel();
}

// The last session's answers, before anything is asked: the grid, the update marks and the numbers are there on the first paint.
function restaurar() {
  const cat = cacheLer(`catalog:${S.lang}`);
  if (!cat || !Array.isArray(cat.apps)) return;
  S.catJson = cacheTexto[`catalog:${S.lang}`];
  aplicarCatalogo(cat);
  const u = cacheLer("upd");
  if (u && u.upd) { S.upd = u.upd; S.checked = u.checked; S.updJson = cacheTexto.upd; }
  for (const [chave, campo] of [["stats", "stats"], ["host", "hostData"], ["events", "events"], ["stack", "stack"], ["unused", "unused"]]) {
    const v = cacheLer(chave);
    if (v !== null) S[campo] = v;
  }
  const arm = cacheLer("storage");              // the Storage page, too: a reload on it shows the last lists at once
  if (arm && Array.isArray(arm.images)) {
    Object.assign(S.st, { images: arm.images, vols: arm.vols, ctrs: arm.ctrs, redes: arm.redes || [], loaded: true, error: null });
    S.st.json = JSON.stringify([arm.images, arm.vols, arm.ctrs, arm.redes || []]);
  }
  if (S.hostData && typeof pushHist === "function") pushHist(S.hostData);       // the four numbers have a value before the first reading
  pintarTudo();
  if (S.checked) $("checked").textContent = `${t("checked")} ${new Date(S.checked * 1000).toLocaleTimeString(S.lang === "pt" ? "pt-BR" : "en")}`;
}

async function load({ deEvento = false } = {}) {
  const antes = JSON.stringify(current() || null);
  const cat = await api(`/api/catalog?lang=${S.lang}`);
  const texto = JSON.stringify(cat);
  const igual = S.catJson === texto;
  S.catJson = texto;
  aplicarCatalogo(cat);
  cacheGuardar(`catalog:${S.lang}`, cat, texto);
  // The same answer as the one on the screen: nothing to redraw. After a Podman event the open panel is redrawn only if its own
  // app changed: a form being filled in there must not be wiped because another app restarted.
  if (!igual || !S.pintado) pintarTudo(!deEvento || JSON.stringify(current() || null) !== antes);
  S.pintado = true;
  loadUpdates(false);
  pollStats();
}

// Asked after the catalog, never before it: the grid does not wait on GitHub.
async function loadUpdates(refresh) {
  if (refresh || !S.checked) $("checked").textContent = t("checking");      // asking again in the background keeps the last time shown
  $("recheck").disabled = true;
  try {
    const u = await api(`/api/updates${refresh ? "?refresh=1" : ""}`);
    const novo = JSON.stringify(u.rows);
    S.upd = Object.fromEntries(u.rows.map((r) => [r.unit, r]));
    S.checked = u.checked;
    cacheGuardar("upd", { upd: S.upd, checked: S.checked });
    if (novo !== S.updJson) {
      S.updJson = novo;
      renderGroups();
      renderGrid();
      if (S.current && $("panel").open) renderPanel();
    }
  } catch (e) { /* the store works without it */ }
  finally {
    $("recheck").disabled = false;
    $("checked").textContent = S.checked
      ? `${t("checked")} ${new Date(S.checked * 1000).toLocaleTimeString(S.lang === "pt" ? "pt-BR" : "en")}`
      : "";
  }
}

// -- panel ------------------------------------------------------------------

// Two screens for an installed app: the manager (from My apps) and the store page (from the Store), where the only
// difference from an app that is not installed is Open in place of Install. `gerenciando` says which one is on.
const gerenciando = (a) => !!a.installed && S.panelMode !== "store";

function openPanel(id, mostrar = true, modo = "manage") {
  closeLogs();
  S.current = id;
  S.panelMode = modo;
  S.info = { disk: null, arch: null };       // asked per app, when its panel opens
  renderPanel();
  loadInfo(id);
  $("p-form").hidden = true;
  $("p-out").hidden = true;
  if ($("p-out")._visor) visorSaida("p-out").set("");
  $("p-log").hidden = true;
  $("p-log").open = false;
  $("p-progress").hidden = true;             // the previous app's steps must not show on this one
  S.tab = "resumo";
  for (const n of TABS) $("panel").classList.toggle(`tab-${n}`, n === "resumo");
  if (current()) renderCharts(current());
  setStatus(null);
  $("p-tech").open = false;
  $("p-clean").hidden = true;
  $("p-section").hidden = true;
  if (mostrar) $("panel").showModal();
}

const current = () => S.apps.find((a) => a.id === S.current);


// Disk and architecture are not in the catalog: they cost a walk of the volumes
// and a registry lookup, so they are asked for when someone opens the panel.
// The links at the end of an app's store page, each named by what it is: the project's site, its repository, the
// documentation, a live demo, a video. They come from the manifest (website, source, docs, demo, video).
function renderStoreLinks(a) {
  const gh = a.source && /^https:\/\/github\.com\//.test(a.source);
  const itens = [["lkSite", a.website], [gh ? "lkRepoGh" : "lkRepo", a.source], ["lkDocs", a.docs], ["lkDemo", a.demo], ["lkVideo", a.video]]
    .filter(([, url]) => url);
  $("p-project").hidden = !itens.length;
  fill($("p-project"), ...(itens.length ? [h("div", { class: "linklist" },
    ...itens.map(([k, url]) => h("div", { class: "kv" }, h("span", {}, t(k)),
      h("a", { href: url, target: "_blank", rel: "noopener noreferrer" }, url.replace(/^https:\/\//, "").replace(/\/$/, "")))))] : []));
}

async function loadInfo(id) {
  const a = current();
  const pedidos = [];
  if (gerenciando(a)) pedidos.push(api(`/api/disk?app=${encodeURIComponent(id)}`).then((d) => { S.info.disk = d; }));
  pedidos.push(api(`/api/arch?app=${encodeURIComponent(id)}`).then((d) => { S.info.arch = d; }));
  if (!gerenciando(a)) renderStoreLinks(a);
  else api(`/api/links?app=${encodeURIComponent(id)}`).then(({ links }) => {
    if (S.current !== id) return;
    const site = a.website && !links.some((l) => l.url === a.website) ? [{ kind: "project", url: a.website }] : [];
    fill($("p-project"), ...site.concat(links).map((l) =>
      h("a", { href: l.url, target: "_blank", rel: "noopener noreferrer" }, `${t("link")[l.kind]} ↗`)));
  }).catch(() => {});
  if (gerenciando(a)) fill($("p-project"));
  renderInfo();
  await Promise.allSettled(pedidos);
  if (S.current === id && $("panel").open) renderInfo();
}

const dataCurta = (iso) => new Date(`${iso}T12:00:00`).toLocaleDateString(S.lang === "pt" ? "pt-BR" : "en-US", { day: "numeric", month: "short", year: "numeric" });

// What an app needs besides itself, for its card: the other apps whose network it joins and the containers its stack
// brings (a database, a cache). The tailnet proxy is not in it: with the network set to local only it is stopped and the
// app still works, so it is a way to reach the app, shown as Access. An app made of alternatives has no such list.
function requer(a) {
  if (a.units.some((u) => u.only_unit)) return null;
  const apps = (a.depends || []).filter((id) => id !== "tsdproxy").map((id) => { const x = S.apps.find((y) => y.id === id); return x ? x.name : id; });
  const prefixo = `${a.id}-`;
  const partes = a.units.filter((u) => u.unit !== a.main_unit && u.unit.startsWith(prefixo))
    .map((u) => { const n = u.unit.slice(prefixo.length).replace(/-/g, " "); return n.charAt(0).toUpperCase() + n.slice(1); });
  const todos = [...apps, ...partes];
  return todos.length ? todos.join(", ") : null;
}

// The card beside an app in the store: what is known before installing it. The size and the architectures come from
// the registry (asked when the panel opens), so this is painted again when they arrive. Memory is not here: nobody
// publishes it, and a made-up number is worse than none.
// Only the exception is worth a row: an app that insists on HTTPS needs the tailnet (the same line would otherwise read the
// same on every app).
const acesso = (a) => (a.requires_https ? t("accessTailnetHttps") : null);

function renderFacts() {
  const a = current(), caixa = S.factsEl;
  if (!a || !caixa) return;
  const info = S.info || {}, arq = info.arch || {};
  const ordem = ["amd64", "arm64", "arm", "386"];
  const roda = (arq.runs || a.architectures || []).map((x) => x.replace(/^linux\//, ""));   // the registry's answer, else what the manifest says
  const todas = [...ordem.filter((x) => roda.includes(x)), ...roda.filter((x) => !ordem.includes(x)).sort()];   // the usual ones first, then the rest
  const principal = a.units.find((u) => u.unit === a.main_unit) || a.units[0];
  const v = principal && tagOf(principal.image), versao = arq.version || (v && v !== "latest" ? v : null);   // the project's latest release, else the tag the unit pins
  const ICONE = { factCategory: "folders", factAuthor: "user", factLicense: "scales", factStars: "star", factSize: "download-simple", factArch: "cpu", factVersion: "tag",
    factUpdated: "clock-counter-clockwise", factRequires: "plugs", factAccess: "lock-simple", factTags: "hash" };      // qhui.ICONES_FICHA
  const fato = (k, v) => v ? h("div", { class: "kv" }, h("span", { class: "k" }, ICONE[k] ? icone(`ph-${ICONE[k]}`) : null, t(k)), h("span", {}, v)) : null;
  fill(caixa,
    fato("factCategory", a.category && trilha(a)),
    fato("factAuthor", a.author),
    fato("factLicense", a.license),
    fato("factStars", a.stars ? new Intl.NumberFormat(S.lang === "pt" ? "pt-BR" : "en").format(a.stars) + (a.stars_delta > 0 ? ` (+${a.stars_delta}${S.trendSince ? ` · ${t("since")(S.trendSince)}` : ""})` : "") : null),
    fato("factSize", arq.download ? `${sizeOf(arq.download)}` : null),
    fato("factArch", roda.length ? todas.join(", ") : null),
    fato("factVersion", versao),
    fato("factUpdated", arq.updated ? dataCurta(arq.updated) : null),
    fato("factRequires", requer(a)),
    fato("factAccess", acesso(a)),
    a.tags && a.tags.length ? h("div", { class: "kv tags-kv" }, h("span", { class: "k" }, icone("ph-hash"), t("factTags")),
      h("span", { class: "tag-chips" }, ...a.tags.map((x) => h("button", { type: "button", class: "tag tag-chip", title: t("tagSearch"), onclick: () => buscarTag(x) }, x[S.lang] || x.en)))) : null);
}
// A tag chip searches the store for that tag: the panel closes and the list shows the apps that carry it.
function buscarTag(x) {
  const termo = x[S.lang] || x.en;
  $("panel").close();
  if (S.view !== "store") setView("store");
  $("search").value = termo;
  S.search = termo;
  renderGrid();
}

function renderInfo() {
  const a = current(), info = S.info || {};
  if (!a) return;
  // No CPU or memory here: the Resources screen and the top bar have them, and a store page is not a monitor.
  const partes = [];
  if (gerenciando(a)) partes.push(`${t("disk")} ${info.disk ? (info.disk.bytes === null ? "—" : mib(info.disk.bytes)) : t("counting")}`);
  if (a.units.some((u) => u.installed && u.override)) partes.push(t("customizedBadge"));
  if (a.units.some((u) => u.installed && u.pending)) partes.push(t("pendingBadge"));
  const arq = info.arch;
  if (gerenciando(a) && arq && arq.runs && arq.runs.length) partes.push(`${t("runsOn")} ${arq.runs.join(", ")}`);
  renderFacts();
  const sem = arq ? arq.units.filter((u) => u.ok === false).map((u) => u.unit) : [];
  fill($("p-info"),
    partes.join(" · "),
    sem.length ? h("span", { class: "note" }, " ", t("noArm")(arq.host, sem.join(", "))) : null);
}

// The page before the install: what the app brings (its containers, the optional ones marked with what switches them on)
// and what the install will ask or decide, with the defaults.
function renderContents(a) {
  const caixa = $("p-contents");
  caixa.hidden = true;
  if (!a || gerenciando(a) || a.installed) return;
  const todas = [...(a.units || []), ...(a.off_units || [])];
  const unidades = [...todas.filter((u) => u.unit === a.main_unit), ...todas.filter((u) => u.unit !== a.main_unit)];
  const ops = a.options || [];
  const ligadaPor = (u) => {      // [option, value] pairs that name the unit
    const r = [];
    for (const o of ops) for (const v of o.values) if ((v.units || []).includes(u.unit)) r.push([o, v]);
    return r;
  };
  const nome = (u) => {
    if (u.unit === a.main_unit) return a.name;
    const ti = u.title && (typeof u.title === "object" ? (u.title[S.lang] || u.title.en) : u.title);
    if (ti) return ti;
    const base = u.unit.replace(new RegExp(`^${a.id}-?`), "") || a.name;
    return base.charAt(0).toUpperCase() + base.slice(1).replace(/-/g, " ");
  };
  const imagem = (u) => (/\.build$/.test(u.image || "") ? t("contBuilt") : String(u.image || "").replace(/^(docker\.io|ghcr\.io|quay\.io|lscr\.io)\//, "").replace(/^library\//, ""));
  const linhas = unidades.map((u) => {
    const por = ligadaPor(u);
    const padrao = por.some(([o, v]) => v.value === o.default);
    return h("div", { class: "cont-row" },
      h("span", { class: "cont-name" }, nome(u)),
      u.unit === a.main_unit ? h("span", { class: "tag" }, t("contMain")) : null,
      u.optional ? h("span", { class: `tag ${padrao ? "" : "off"}` }, padrao ? t("contOptOn") : t("contOptOff")) : null,
      h("span", { class: "muted cont-img" }, imagem(u)));
  });
  const ajustes = [];
  for (const o of ops) {
    const padrao = o.values.find((v) => v.value === o.default) || o.values[0];
    ajustes.push(h("div", { class: "cont-set" }, h("span", {}, askText(o.question)),
      h("span", { class: "muted" }, `${t("contDefault")}: ${askText(padrao.label)}`)));
  }
  for (const v of (a.asks && a.asks.vars) || []) {
    const rot = v.field && v.field.label ? (v.field.label[S.lang] || v.field.label.en) : v.name;
    ajustes.push(h("div", { class: "cont-set" }, h("span", {}, rot), h("span", { class: "muted" }, v.default ? `${t("contDefault")}: ${v.default}` : "")));
  }
  for (const m of (a.asks && a.asks.secrets) || []) {
    const rot = m.field && m.field.label ? (m.field.label[S.lang] || m.field.label.en) : m.secret;
    ajustes.push(h("div", { class: "cont-set" }, h("span", {}, rot), h("span", { class: "muted" }, t("contManual"))));
  }
  if (a.secrets_generated) ajustes.push(h("div", { class: "cont-set" }, h("span", { class: "muted" }, t("contGenerated")(a.secrets_generated))));
  if (!linhas.length && !ajustes.length) return;
  caixa.hidden = false;
  fill(caixa, h("h3", {}, t("contTitle")),
    linhas.length ? h("div", { class: "cont-list" }, h("strong", {}, t("contContainers")(linhas.length)), ...linhas) : null,
    ajustes.length ? h("div", { class: "cont-list" }, h("strong", {}, t("contSettings")), ...ajustes) : null);
}

function stateClass(v) {
  if (v === "paused") return "warn";
  if (["active", "healthy", "up"].includes(v)) return "ok";
  if (["failed", "unhealthy", "down", "inactive"].includes(v)) return "bad";
  if (v === "changed" || v === "duplicated") return "warn";
  return null;
}

// The manager of an installed app is split by what you are doing: Summary (what it is and how it runs), Configure,
// Files, Backups, History. Files and History are screens of their own and open over the panel.
const TABS = ["resumo", "config", "env", "files", "backups", "history"];

// A container's own page (logs, console, credentials) opens over the overview, which steps out of the way: no overview blocks under it.
function emSecao(abrir) {
  S.tab = "unit";
  for (const n of TABS) $("panel").classList.remove(`tab-${n}`);
  $("p-form").hidden = true;
  clearInterval(S.chartTimer); S.chartTimer = null;
  const a = current();
  if (a) renderPanelTabs(a);
  return abrir();
}

// The name of a container in words: the title the app gives it, else what follows the app's name in its unit's.
function nomeUnid(a, u) {
  if (u.unit === a.main_unit) return a.name;
  const ti = u.title && (typeof u.title === "object" ? (u.title[S.lang] || u.title.en) : u.title);
  if (ti) return ti;
  const base = u.unit.replace(new RegExp(`^${a.id}-?`), "") || a.name;
  return base.charAt(0).toUpperCase() + base.slice(1).replace(/-/g, " ");
}

// The Customize sheet opened at one of its sections (the side navigation links straight to them).
async function abrirPersonalizar(a, aba, unit = null) {
  await showCustom(a, unit);
  const b = document.querySelector(`.cust-secs button[data-sec="${aba}"]`);
  if (b) b.click();
}

// The side navigation of an installed app: its containers (a dot for the state, a tooltip with what each is) and its pages.
function renderPanelTabs(a) {
  const barra = $("p-tabs");
  barra.hidden = !gerenciando(a);
  $("p-danger").hidden = !gerenciando(a);
  if (!gerenciando(a)) { fill(barra); fill($("p-danger")); return; }
  const item = (chave, rotulo, acao, ligado = S.tab === chave) =>
    h("button", { type: "button", role: "tab", class: "tab" + (ligado ? " on" : ""), "aria-selected": String(ligado), onclick: acao }, rotulo);
  const unidades = a.units.filter((u) => u.installed);
  const dica = (u) => `${nomeUnid(a, u)} · ${u.service || "—"} · ${String(u.installed_image || u.image || "").replace(/^(docker\.io|ghcr\.io|quay\.io|lscr\.io)\//, "")}`
    + (u.optional ? ` · ${t("contOptOn").split(" · ")[0]}` : "") + (u.pending ? ` · ${t("pendingBadge")}` : "");
  const containers = unidades.length > 1 ? h("div", { class: "side-sec" }, h("small", { class: "side-title" }, t("sideContainers")),
    ...unidades.map((u) => h("button", { type: "button", class: "side-ctr", title: dica(u), "aria-label": dica(u), onclick: () => emSecao(() => (u.db ? showDbCreds(u.unit) : showLogs(u.unit))) },
      h("span", { class: `dot ${stateClass(u.service) || ""}` }), h("span", { class: "side-name" }, nomeUnid(a, u)),
      u.db ? h("span", { class: "tag side-kind" }, u.db.kind.toUpperCase()) : null))) : null;
  const secoes = { acesso: t("secAcesso"), dados: t("secDados"), recursos: t("secRecursos"), avancado: t("secAvancado") };
  const nav = h("div", { class: "side-sec" }, h("small", { class: "side-title" }, t("sideApp")),
    item("resumo", t("tabOverview"), () => setTab("resumo")),
    item("config", t("tabConfig"), () => setTab("config")),
    a.has_env ? item("env", t("sideEnv"), () => setTab("env")) : null,
    ...Object.entries(secoes).map(([k, r]) => item(`c-${k}`, r, () => abrirPersonalizar(a, k), false)),
    a.has_data ? item("files", `${t("files")} ↗`, () => setTab("files")) : null,
    item("backups", t("backups"), () => setTab("backups")),
    item("history", t("history"), () => setTab("history")));
  fill(barra, containers, nav);
  fill($("p-danger"),
    h("span", {}, t("removeHint")),
    h("button", { type: "button", class: "danger", onclick: () => plan("remove") }, t("remove")));
}

function setTab(k) {
  const a = current();
  if (k === "files") { $("panel").close(); openFiles(a.id); return; }
  if (k === "history") { const u = mainUnit(a); if (u) showHistory(u.unit); return; }
  S.tab = k;
  const p = $("panel");
  for (const n of TABS) p.classList.toggle(`tab-${n}`, n === k);
  $("p-form").hidden = true;
  if (k !== "resumo") { clearInterval(S.chartTimer); S.chartTimer = null; }
  if (k === "resumo") { $("p-section").hidden = true; renderCharts(a); }
  else if (k === "backups") showBackups(a);
  else if (k === "config") showConfigTab(a);
  else if (k === "env") showEnv(a);
  renderPanelTabs(a);
}

// What can be changed on an installed app, one row each; picking one opens its own editor in this same place.
function showConfigTab(a) {
  const caixaBk = h("div", { class: "cfg-bks" });
  const linha = (titulo, dica, acao) => h("div", { class: "cfg-row" },
    h("button", { type: "button", class: "ghost", onclick: acao }, titulo), h("span", { class: "muted" }, dica));
  section(
    ...(a.has_env ? [linha(t("configure"), t("cfgEnvHint"), () => showEnv(a))] : []),
    ...(a.has_login ? [linha(t("login"), t("cfgLoginHint"), () => showLogin(a))] : []),
    linha(t("customize"), t("cfgCustomHint"), () => showCustom(a)),
    linha(t("expBtn"), t("cfgExportHint"), () => showCustom(a, null, false, null, null, true)),
    ...a.units.filter((u) => u.installed && u.pending).map((u) => h("div", { class: "cfg-row pending-row" },
      h("button", { type: "button", onclick: () => follow(() => api("/api/custom/commit", { unit: u.unit })) }, `${t("pendingApply")} · ${u.unit}`),
      h("button", { type: "button", class: "ghost", onclick: () => follow(() => api("/api/custom/discard", { unit: u.unit })) }, t("pendingDiscard")),
      h("span", { class: "muted" }, t("cfgPendingHint")))),
    ...(!a.instance_of && !a.deprecated && !a.units.some((u) => u.only_unit)
      ? [linha(t("newInstance"), t("cfgInstanceHint"), () => { S.current = a.id; showInstanceSheet(a); })] : []),
    h("h4", { class: "cfg-bk-title" }, t("backups")), caixaBk);
  api(`/api/backups?app=${encodeURIComponent(a.id)}`).then((b) => {
    const poucos = b.backups.slice(0, 5);
    fill(caixaBk, ...(poucos.length ? poucos.map((x) => h("div", { class: "cfg-bk" },
        h("span", {}, new Date(x.date * 1000).toLocaleString(S.lang === "pt" ? "pt-BR" : "en")), h("span", { class: "muted" }, tamanho(x.size)),
        h("a", { class: "button ghost", href: `/api/backup/file?app=${encodeURIComponent(a.id)}&file=${encodeURIComponent(x.file)}`, download: x.file }, `⬇ ${t("download")}`),
        h("button", { type: "button", onclick: () => { setTab("backups"); plan("restore", x.file); } }, t("restoreAction"))))
      : [h("p", { class: "muted" }, t("noBackups"))]),
      h("div", { class: "row" }, h("button", { type: "button", class: "ghost", onclick: () => { setTab("backups"); plan("backup"); } }, t("backupNow")),
        b.backups.length > poucos.length ? h("button", { type: "button", class: "ghost", onclick: () => setTab("backups") }, t("backupsSeeAll")(b.backups.length)) : null));
  }).catch(() => {});
}

// The lightbox: one screenshot large, with arrows (and the arrow keys) to walk through them. Esc, the ✕ or a click outside close it.
function openLightbox(urls, i) {
  S.lb = { urls, i };
  paintLightbox();
  if (!$("lightbox").open) $("lightbox").showModal();
}

function paintLightbox() {
  const { urls, i } = S.lb;
  $("lb-img").src = urls[i];
  $("lb-count").textContent = `${i + 1} / ${urls.length}`;
  $("lb-prev").hidden = $("lb-next").hidden = urls.length < 2;
}

function lightboxGo(passo) {
  if (!S.lb) return;
  S.lb.i = (S.lb.i + passo + S.lb.urls.length) % S.lb.urls.length;
  paintLightbox();
}

// A pill with a small arrow inside: the main part acts at once, the arrow opens a menu of the other ways. `principal` is
// the element of the main part (a button or a link); `itens` are [label, action].
function splitButton(principal, itens, rotuloSeta) {
  const menu = h("div", { class: "split-menu", role: "menu" },
    ...itens.map(([rotulo, acao]) => h("button", { type: "button", role: "menuitem", onclick: acao }, rotulo)));
  menu.hidden = true;
  const seta = h("button", { type: "button", class: "split-arrow", "aria-haspopup": "menu", "aria-expanded": "false", "aria-label": rotuloSeta,
    onclick: (ev) => {
      ev.stopPropagation();
      menu.hidden = !menu.hidden;
      seta.setAttribute("aria-expanded", String(!menu.hidden));
      if (!menu.hidden) document.addEventListener("click", () => { menu.hidden = true; seta.setAttribute("aria-expanded", "false"); }, { once: true });
    } });
  return h("div", { class: "split" }, principal, seta, menu);
}

// On the store page of an installed app: Open (a pill with an arrow) whose menu makes another instance of it. An app that
// cannot be instanced, or has no address, gets the part it can.
function novaInstancia(a, abrir) {
  const pode = !a.instance_of && !a.deprecated && !a.units.some((u) => u.only_unit);
  const abre = abrir ? h("a", { class: "btn split-main", href: abrir, target: "_blank", rel: "noopener noreferrer" }, t("open")) : null;
  const vias = abre ? opcoesAbrir(a).map(([rotulo, url]) => [`${t("openVia")} ${rotulo.toLowerCase()} — ${url.replace(/^https?:\/\//, "").replace(/\/$/, "")}`, () => window.open(url, "_blank", "noopener")]) : [];
  if (!pode) return abre ? (vias.length ? splitButton(abre, vias, t("openVia")) : abre) : h("span", {});
  const nova = () => { S.current = a.id; showInstanceSheet(a); };
  if (!abre) return h("button", { type: "button", class: "split-main", onclick: nova }, t("newCustomInstall").replace("…", ""));
  return splitButton(abre, [...vias, [t("newCustomInstall"), nova]], t("newCustomInstall").replace("…", ""));
}

// What's new: the latest release of the project as GitHub publishes it, on the store screen (the manager's screen has the update notes). Asked
// once the screen is up, so a slow GitHub never holds the panel; the answer is dropped when the person has moved to another app.
const NOVIDADES = {};
const RELEASE_BOX = $("p-new");                                             // it moves into #p-actions, whose refill would lose it
async function novidades(a) {
  const caixa = RELEASE_BOX;
  caixa.hidden = true;
  if (gerenciando(a)) return;
  const mostra = (r) => {
    if (!r || !r.tag || current().id !== a.id) return;
    const corpo = h("div", { class: "md" }, r.body ? md(r.body) : "—");
    const mais = h("button", { type: "button", class: "link" }, t("relMore"));
    mais.onclick = () => { const aberto = caixa.classList.toggle("open"); mais.textContent = aberto ? t("relLess") : t("relMore"); };
    fill(caixa, h("h4", {}, t("whatsNew")), h("p", { class: "rel-meta" }, `${t("relOn")(r.tag, r.date)}${r.name && r.name !== r.tag ? ` — ${r.name}` : ""}`), corpo,
      h("div", { class: "rel-links" }, mais, r.url && h("a", { href: r.url, target: "_blank", rel: "noopener noreferrer" }, `${t("relGithub")} ↗`)));
    caixa.classList.remove("open");
    caixa.hidden = false;
    corpo.classList.toggle("cut", corpo.scrollHeight > corpo.clientHeight + 4);
    mais.hidden = !corpo.classList.contains("cut");
  };
  if (a.id in NOVIDADES) return mostra(NOVIDADES[a.id]);
  try { const r = (await api(`/api/whatsnew?app=${encodeURIComponent(a.id)}`)).release; NOVIDADES[a.id] = r; mostra(r); }
  catch (e) { /* no notes to show: the section stays out */ }
}

function renderPanel() {
  const a = current();
  $("p-icon").src = a.icon || "";
  decoratePlate($("p-plate"), a, $("p-icon"));
  logoEscuro($("p-plate"), a, $("p-icon"));
  $("p-name").textContent = a.name;
  $("p-meta").textContent = [gerenciando(a) ? runDot(a)[1] : "", (a.category && trilha(a)) || "", gerenciando(a) ? a.author : ""].filter(Boolean).join(" · ");   // the store card has the developer
  // Two screens for one app. The store's (not installed) is about the app itself and about installing it: the long
  // description and the screenshots. The manager's (installed) is about running it: the short description, no screenshots.
  $("panel").classList.toggle("manage", gerenciando(a));
  $("panel").classList.toggle("store", !gerenciando(a));     // the store screen: content on the left, a card with Install on the right
  const sobre = !gerenciando(a) && a.about && (a.about[S.lang] || a.about.en);
  const deInst = a.instance_of ? ` — ${t("instanceOf")(a.instance_of)}` : "";
  $("p-desc").textContent = plain(sobre || a.description[S.lang] || a.description.en)
    + deInst;

  renderSvc(a);
  // Images the project hosts (app.json, screenshots): a strip with an arrow on each side (no scrollbar); a click opens
  // the lightbox. The link stays a real one, so a middle click still opens the image in a tab.
  const fotos = a.screenshots || [];
  const faixa = h("div", { class: "shots" }, ...fotos.map((u, i) =>
    h("a", { href: u, target: "_blank", rel: "noopener noreferrer", "aria-label": `${t("shots")} ${i + 1}`,
             onclick: (ev) => { ev.preventDefault(); openLightbox(fotos, i); } },
      h("img", { src: u, alt: "", loading: "lazy", referrerpolicy: "no-referrer" }))));
  const seta = (dir, rotulo) => h("button", { type: "button", class: `g-arrow ${dir < 0 ? "g-left" : "g-right"}`, "aria-label": rotulo,
    onclick: () => faixa.scrollBy({ left: dir * Math.max(200, faixa.clientWidth * 0.8), behavior: "smooth" }) });
  const esq = seta(-1, t("lbPrev")), dir = seta(1, t("lbNext"));
  const setas = () => {      // an arrow shows only where there is more to see
    const fim = faixa.scrollWidth - faixa.clientWidth - 2;
    esq.hidden = !(faixa.scrollLeft > 2);
    dir.hidden = !(faixa.scrollLeft < fim);
  };
  faixa.addEventListener("scroll", setas);
  fill($("p-shots"), faixa, esq, dir);
  setTimeout(setas, 60); setTimeout(setas, 600);       // after the images give the strip its width
  $("p-shots").hidden = gerenciando(a) || !(a.screenshots || []).length;
  novidades(a);

  const instaladas = new Set(a.units.filter((u) => u.installed).map((u) => u.unit));
  // With a single address the primary "Open" button already goes there; the list is for stacks with several.
  fill($("p-links"), ...a.web
    .filter((w) => a.web.length > 1 && instaladas.has(w.unit) && urlDaRegra(a, w))
    .map((w) => h("a", { href: urlDaRegra(a, w), target: "_blank", rel: "noopener noreferrer" },
      `${t("open")} ${a.web.length > 1 ? w.unit : ""}`.trim() + " ↗")));

  const linhas = a.units.filter((u) => u.installed);
  $("p-units").hidden = !linhas.length;
  $("p-tech").hidden = !gerenciando(a);          // the units table has nothing to say before the install
  fill($("p-units"), 
    h("tr", {}, ...["unit", "service", "container", "installedTag", "upstream", "repo", ""]
      .map((k) => h("th", {}, k ? t(k) : ""))),
    ...linhas.map((u) => h("tr", {},
      h("td", {}, u.unit),
      h("td", { class: stateClass(u.service) }, u.service || "—"),
      h("td", { class: stateClass(u.container) }, u.container || "—"),
      h("td", {}, tagOf(u.installed_image)),
      h("td", { class: upstreamCell(u)[0] || null }, upstreamCell(u)[1]),
      h("td", { class: u.drift ? stateClass(u.drift) : "ok" }, `${u.templated ? t("pinnedOnHost") : tagOf(u.image)} · ${t(u.drift || "synced")}`),
      h("td", {},
        ...(u.service === "active" ? ["restart", "stop"] : ["start"]).map((v) =>
          h("button", { type: "button", class: "ghost", onclick: () => unitVerb(u.unit, v) }, t(v))),
        h("button", { type: "button", class: "ghost", onclick: () => showLogs(u.unit) }, t("logs")),
        u.service === "active" && (u.container || "—") !== "—"
          ? h("button", { type: "button", class: "ghost", onclick: () => showConsole(u.unit) }, t("console")) : null,
        (u.container || "—") !== "—" ? h("button", { type: "button", class: "ghost", onclick: () => showHealth(u.unit) }, t("hTab")) : null,
        (u.container || "—") !== "—" ? h("button", { type: "button", class: "ghost", onclick: () => showRuntime(u.unit) }, t("rtTab")) : null,
        u.service === "active" ? forceButton(u.unit, "force-restart", "forceRestart") : null,
        u.service === "active" ? forceButton(u.unit, "force-stop", "forceStop") : null))));

  // The reason, where it is read; and a service that is discontinued is not offered for install.
  const motivo = depReason(a);
  const trial = gerenciando(a) && a.trial ? t("trialEnds")(trialWhen(a.trial), a.trial.purge) : null;
  const caidas = a.units.filter((u) => u.installed && u.failure && !u.stopped);
  $("p-fail").hidden = !caidas.length;
  fill($("p-fail"), ...caidas.map((u) => h("p", {}, failText(u))));
  const mudaram = gerenciando(a) ? a.units.filter((u) => u.installed && u.drift === "changed") : [];
  $("p-drift").hidden = !mudaram.length;
  if (mudaram.length) showDrift(a, mudaram);
  const vencidos = gerenciando(a) ? (a.secret_alerts || []) : [];
  const chaves = gerenciando(a) ? secretKeys(a) : [];
  $("p-secret").hidden = !vencidos.length && !chaves.length;
  fill($("p-secret"), ...(vencidos.length ? secretAlert(a, vencidos) : []), ...chaves);
  const velho = a.podman_too_old ? t("podmanOld")(a.min_podman, S.podman) : null;
  // What to do at the first run and what is odd about the app: the notes that live beside its unit (no README per app).
  const notas = a.notes && (a.notes[S.lang] || a.notes.en);
  $("p-notes").hidden = !notas;
  $("p-notes-title").textContent = t("notes");
  fill($("p-notes-body"), ...(notas ? md(notas) : []));
  // What the unit asks for beyond its own container, read from the unit itself: seen before the click.
  const perms = a.permissions || [];
  // The install options, read-only once chosen.
  const ops = gerenciando(a) ? (a.options || []) : [];
  $("p-options").hidden = !ops.length;
  fill($("p-options"), ...(ops.length ? [h("strong", {}, t("optionsTitle"))] : []),
    ...ops.map((o) => h("div", {}, `${askText(o.question)} ${askText((o.values.find((v) => v.value === o.chosen) || {}).label) || o.chosen}`)),
    ...(ops.length && a.options_locked ? [h("div", { class: "muted" }, t("optionLocked"))] : []));
  // Files the app makes for its clients (the any-sync client config): one click to download from the app's own data folder.
  const baixas = gerenciando(a) && a.installed ? (a.downloads || []) : [];
  $("p-downloads").hidden = !baixas.length;
  fill($("p-downloads"), ...(baixas.length ? [h("strong", {}, t("downloadsTitle"))] : []),
    ...baixas.map((b) => h("div", { class: "dl-row" },
      h("a", { class: "button dl-btn", href: `/api/files/download?path=${encodeURIComponent(`${a.id}/${b.file}`)}`, download: "" }, `⬇ ${b.label[S.lang] || b.label.en}`),
      b.hint && (b.hint[S.lang] || b.hint.en) ? h("span", { class: "muted" }, b.hint[S.lang] || b.hint.en) : null)));
  renderContents(a);
  if (!S.tab || S.tab === "resumo" || !gerenciando(a)) renderCharts(a);
  $("p-perms").hidden = !perms.length;
  fill($("p-perms"), ...(perms.length ? [h("strong", {}, t("permsTitle"))] : []),
    ...perms.map((p) => h("div", { class: `perm perm-${p.kind}` },
      t("perm")[p.kind] + (p.kind === "devices" || p.kind === "capabilities" ? `: ${p.items.join(", ")}` : ""))));
  // Over plain HTTP (the local-only rule or exception) an app that needs HTTPS breaks silently.
  const httpsRisco = a.requires_https && (a.access.exception || S.rule) === "local";
  $("p-notice").hidden = !motivo && !trial && !velho && !httpsRisco;
  if (motivo) $("p-notice").textContent = `${t("deprecatedNote")} ${motivo}${a.installed ? "" : ` ${t("noInstall")}`}`;
  else if (velho) $("p-notice").textContent = velho;
  else if (httpsRisco) $("p-notice").textContent = t("httpsWarn");
  else if (trial) $("p-notice").textContent = trial;
  // The thing most people came for goes first and is the loudest: open the app.
  const abrir = a.installed ? openUrl(a) : null;
  const botaoAbrir = () => {
    const ops = opcoesAbrir(a);
    if (!abrir) return null;
    const link = h("a", { class: ops.length ? "btn split-main" : "btn", href: abrir, target: "_blank", rel: "noopener noreferrer" }, t("open"));
    return ops.length ? splitButton(link, ops.map(([rotulo, url]) => [`${t("openVia")} ${rotulo.toLowerCase()} — ${url.replace(/^https?:\/\//, "").replace(/\/$/, "")}`, () => window.open(url, "_blank", "noopener")]), t("openVia")) : link;
  };
  // Saved changes the container does not use yet: the main button of the bar, as "Deploy" is in Easypanel.
  const pendente = gerenciando(a) ? a.units.find((u) => u.installed && u.pending) : null;
  const botoesPendente = pendente ? [h("div", { class: "pending-strip" }, h("span", {}, t("pendingNote")),
    h("button", { type: "button", class: "pending-apply", title: t("cfgPendingHint"), onclick: () => follow(() => api("/api/custom/commit", { unit: pendente.unit })) }, t("pendingApply")),
    h("button", { type: "button", class: "ghost", onclick: () => follow(() => api("/api/custom/discard", { unit: pendente.unit })) }, t("pendingDiscard")))] : [];
  const acoes = gerenciando(a) ? [botaoAbrir(), ...botoesPendente, controls(a)].filter(Boolean)
    : a.installed ? [novaInstancia(a, abrir)]       // the store page of an installed app: Open, and the arrow for another copy
    : [];
  if (!a.installed) {
    if (!a.deprecated) {
      const deps = needs(a);
      // One button that installs; the arrow opens the install that needs a say first.
      acoes.push(splitButton(
        h("button", { type: "button", class: "split-main", onclick: () => instalar(a.id) },
          deps.length ? t("installWith")(deps.map((x) => x.name).join(", ")) : t("install")),
        [[S.preCustom[a.id] || S.preUnit[a.id] || S.preAccess[a.id] ? `${t("installCustom")} ✓` : t("installCustom"), () => showCustom(a, null, true)]],
        t("installMore")));
    }
  }
  else if (gerenciando(a)) {
    // One update button, and only when there is something to update: a newer
    // upstream release than what runs (bump the repository if it is behind
    // too, then update — the bump is a no-op when the repository already has
    // it), or a repository that changed since the install (update). Its label
    // says where it goes, and clicking it does it — no plan, no Confirm.
    const novo = behind(a)[0];
    const mudou = a.units.find((u) => u.installed && u.drift);
    if (novo)
      acoes.push(h("button", { type: "button", onclick: () => updateNow("upgrade") },
        t("upgradeTo")(S.upd[novo.unit].there)));
    else if (mudou) {
      const alvo = !mudou.templated && tagOf(mudou.image) !== tagOf(mudou.installed_image) ? tagOf(mudou.image) : null;
      acoes.push(h("button", { type: "button", onclick: () => updateNow("update") },
        alvo ? t("upgradeTo")(alvo) : t("update")));
    }
    if (a.trial)
      acoes.push(h("button", { type: "button", onclick: () => keepTrial() }, t("trialKeep")));
    if (a.has_data && (novo || mudou))
      acoes.push(h("label", { class: "check" },
        h("input", { id: "backup-first", type: "checkbox", checked: S.backupFirst,
                     onchange: (ev) => { S.backupFirst = ev.target.checked; localStorage.setItem("qh-backup-first", S.backupFirst ? "1" : ""); } }),
        " " + t("backupFirst")));
  }
  // A not-installed app has no history and no second copy to make: those are in the tabs of an installed one.
  renderPanelTabs(a);
  $("p-actions").classList.toggle("act-bar", gerenciando(a));
  fill($("p-actions"), ...acoes, gerenciando(a) && a.web.length ? accessPicker(a) : null,
    ...(gerenciando(a) ? [] : [(S.factsEl = h("div", { class: "facts" })), RELEASE_BOX]));       // the news of the release sit under the facts, in the side card
  if (gerenciando(a)) S.factsEl = null;
  renderFacts();
}

// One plain line says how it is going; the raw output is there for whoever wants it, one click away.
function setStatus(kind, texto) {
  const el = $("p-status");
  el.hidden = !kind;
  el.className = kind ? `status-line ${kind}` : "status-line";
  el.textContent = texto || "";
}

function out(text, append = false) {
  $("p-out").hidden = false;
  $("p-log").hidden = false;
  const v = visorSaida("p-out");
  if (append) v.add(text); else v.set(text);
}

function busy(on) {
  for (const b of $("panel").querySelectorAll("button:not(#p-close)")) b.disabled = on;
}

// "Install" installs: no second confirmation. Only what cannot be guessed (a secret to paste, a variable, a choice the
// developer offers) or a reason not to (discontinued, Podman too old) brings the panel up first.
// What the custom-install sheet asked (a secret, a variable) goes into the install form, so it is not asked twice.
function preencherForm(v) {
  if (!v) return;
  for (const i of $("p-form").querySelectorAll("[data-option]")) if (v.options && v.options[i.dataset.option]) { i.value = v.options[i.dataset.option]; i.dataset.feito = "1"; }
  for (const i of $("p-form").querySelectorAll("[data-secret]")) if (v.secrets && v.secrets[i.dataset.secret]) i.value = v.secrets[i.dataset.secret];
  for (const i of $("p-form").querySelectorAll("[data-var]")) if (v.vars && v.vars[i.dataset.var]) i.value = v.vars[i.dataset.var];
}
async function instalar(id, valores = null) {
  const aberto = $("panel").open && S.current === id;
  if (!aberto) openPanel(id, false, "store");
  const a = current();
  if (!a.deprecated && !a.podman_too_old) await plan("install");
  preencherForm(valores);
  // With the answers already given, only what is still empty (and required), or a choice to make, keeps the panel in front.
  const falta = valores
    ? [...$("p-form").querySelectorAll("[data-option],[data-choice]")].some((i) => !i.dataset.feito) || [...$("p-form").querySelectorAll("[data-secret],[data-var]")].some((i) => i.required && !i.value)
    : ["secret", "var", "option", "choice"].some((k) => $("p-form").querySelector(`[data-${k}]`));
  if (!a.deprecated && !a.podman_too_old && !$("p-form").hidden && !falta) { await run("install"); return; }
  if (!$("panel").open) $("panel").showModal();
}

async function plan(action, file = "") {
  const a = current();
  busy(true);
  if (!["restore", "backup"].includes(action)) $("p-section").hidden = true;
  try {
    const escolhas = action === "install" ? Object.entries(S.opcoes[a.id] || {}).map(([k, v]) => `&option=${encodeURIComponent(`${k}=${v}`)}`).join("") : "";
    const p = await api(`/api/plan?app=${encodeURIComponent(a.id)}&action=${action}` +
                        `&file=${encodeURIComponent(file)}&lang=${S.lang}${escolhas}`);
    $("p-log-title").textContent = t("planTitle");
    out(`# ${t("plan")}\n\n${p.output}`);
    if (p.nothing) {
      // No Confirm for a plan with no steps: it would run and change nothing.
      $("p-form").hidden = true;
      out(`\n${t("nothingToDo")}\n`, true);
    } else buildForm(a, action, file);
  } catch (e) { out(String(e.message)); }
  finally { busy(false); }
}

// -- sections: what's new, login, backups ------------------------------------

const behind = (a) => a.units.filter((u) => u.installed && S.upd[u.unit] && S.upd[u.unit].bucket === "BEHIND");

function section(...kids) {
  fill($("p-section"), ...kids);
  $("p-section").hidden = false;
}

// -- What's new, for the whole store: the newest release of each app that has a GitHub repository (the server reads their feeds in the background) -----------
S.news = { items: [], updating: false, checked: 0, done: 0, total: 0, only: "all", aberto: {} };

// -- Customize: a drop-in beside the unit, the way CasaOS lets you edit an app -------------
// The unit stays the repository's. Each group is shown as the unit carries it now (with
// any earlier customization applied); what the person edits is sent whole, and the
// server decides what differs from the unit, checks it, and writes only that.

const campo = (type, value, placeholder, extra = {}) =>
  h("input", { type, value: value ?? "", placeholder, autocomplete: "off", ...extra });
const escolha = (opcoes, atual) => {
  const s = h("select", {}, ...opcoes.map(([v, rotulo]) => h("option", { value: v, selected: v === atual }, rotulo)));
  s.value = atual;
  return s;
};

const linhas = {
  ports(it) {
    if (it && it.opaque) return opaca(it);
    const bind = campo("text", it && it.bind, t("ipOpt")), host = campo("number", it ? it.host : "", t("hostPort"));
    const cont = campo("number", it ? it.container : "", t("contPort"));
    const proto = escolha([["tcp", "TCP"], ["udp", "UDP"]], (it && it.proto) || "tcp");
    return { els: [bind, host, cont, proto], read: () => host.value === "" ? null :
      { bind: bind.value.trim(), host: Number(host.value), container: Number(cont.value), proto: proto.value } };
  },
  volumes(it) {
    if (it && it.opaque) return opaca(it);
    const host = campo("text", it && it.host, t("hostPath")), cont = campo("text", it && it.container, t("contPath"));
    const escolher = dirPicker(host);
    const rotulo = escolha([["Z", t("labelZ")], ["z", t("labelz")], ["", t("labelNone")]], it ? it.label : "Z");
    const ro = h("input", { type: "checkbox", checked: !!(it && it.ro), "aria-label": t("readOnly") });
    // The two settings few people touch sit behind a gear on the row: the common line is just Host and Container, as in CasaOS.
    const mais = h("div", { class: "vol-more" }, h("label", { class: "check" }, ro, ` ${t("readOnly")}`),
      h("label", { class: "vol-label" }, `${t("hLabel")} `, rotulo), h("span", { class: "cust-note" }, t("labelHint")));
    mais.hidden = true;
    let aberto = false;
    const engrenagem = h("button", { type: "button", class: "vol-gear", title: t("volMore"), "aria-label": t("volMore"), "aria-expanded": "false",
      onclick: () => { aberto = !aberto; mais.hidden = !aberto; engrenagem.setAttribute("aria-expanded", String(aberto)); } }, icone("gear"));
    const marca = () => engrenagem.classList.toggle("on", ro.checked || rotulo.value !== "Z");     // a mark when a row is not the plain default
    ro.addEventListener("change", marca);
    rotulo.addEventListener("change", marca);
    marca();
    // What the host side is: a named volume (no path), a folder or a file, as a small tag on the row.
    const tipo = h("span", { class: "tag vol-kind" });
    const marcaTipo = () => {
      const v = host.value.trim();
      const k = !v ? "" : !/^[/%~$]/.test(v) ? "volume" : ((S.volKinds || {})[v] === "file" ? "file" : "folder");
      tipo.textContent = k ? t("volKind")[k] : ""; tipo.hidden = !k;
      host.classList.toggle("with-kind", !!k);
    };
    host.addEventListener("input", marcaTipo);
    marcaTipo();
    return { els: [h("div", { class: "host-wrap" }, host, tipo, escolher.btn), cont, engrenagem, mais],
      read: () => host.value.trim() === "" ? null :
        { host: host.value.trim(), container: cont.value.trim(), label: rotulo.value, ro: ro.checked, extra: (it && it.extra) || [] } };
  },
  env(it) {
    if (it && it.opaque) return opaca(it);
    const k = campo("text", it && it.key, t("envKey")), v = campo("text", it && it.value, t("envValue"));
    return { els: [k, v], read: () => k.value.trim() === "" ? null : { key: k.value.trim(), value: v.value } };
  },
  devices(it) {
    if (it && it.opaque) return opaca(it);
    const d = campo("text", it && it.path, t("devPath"));
    return { els: [d], read: () => d.value.trim() === "" ? null : { path: d.value.trim() } };
  },
  groups(it) {
    if (it && it.opaque) return opaca(it);
    const g = campo("text", it && it.name, t("groupName"));
    return { els: [g], read: () => g.value.trim() === "" ? null : { name: g.value.trim() } };
  },
  sysctls(it) {
    if (it && it.opaque) return opaca(it);
    const k = campo("text", it && it.key, "net.ipv4.ip_forward"), v = campo("text", it && it.value, "1");
    return { els: [k, v], read: () => k.value.trim() === "" ? null : { key: k.value.trim(), value: v.value.trim() } };
  },
};

// The folder picker beside a volume's host path (what CasaOS has): the folders inside the permitted roots,
// by the server's own list, so it cannot lead anywhere the form would refuse. A new sub-folder is typed
// and created when the customization is applied.
function dirPicker(campoHost) {
  const NOVA = /^[A-Za-z0-9._@+-]+$/;
  let atual = null, novaIn = null;
  async function ir(caminho) {
    let r;
    try { r = await api(`/api/dirs?path=${encodeURIComponent(caminho || "")}`); }
    catch (e) { return caminho ? ir("") : fill($("pk-body"), h("p", { class: "note" }, String(e.message))); }
    atual = r;
    novaIn = h("input", { type: "text", placeholder: t("newFolder"), "aria-label": t("newFolder"), autocomplete: "off" });
    fill($("pk-body"),
      h("div", { class: "picker-bar" },
        r.path ? h("button", { type: "button", class: "ghost", title: t("up"), "aria-label": t("up"), onclick: () => ir(r.parent || "") }, "↑") : null,
        h("code", {}, r.shown || t("roots"))),
      r.dirs.length
        ? h("ul", { class: "picker-list" }, ...r.dirs.map((d) =>
            h("li", {}, h("button", { type: "button", class: "ghost", onclick: () => ir(d.path) }, icone("folder"), ` ${d.name}`))))
        : h("p", { class: "cust-note" }, r.path ? t("noSubfolders") : t("noRoots")),
      r.path ? novaIn : null);
    $("pk-ok").disabled = !r.path;                    // the list of roots is not a folder to pick
  }
  const usar = () => {
    if (!atual || !atual.path) return;
    const nome = novaIn ? novaIn.value.trim() : "";
    if (nome && !NOVA.test(nome)) return novaIn.setAttribute("aria-invalid", "true");
    campoHost.value = atual.value + (nome ? `/${nome}` : "");
    $("pickdlg").close();
  };
  const abrir = () => {
    $("pk-ok").onclick = usar;
    $("pk-cancel").onclick = () => $("pickdlg").close();
    $("pk-title").textContent = t("pickTitle");
    $("pk-ok").textContent = t("pickOk");
    $("pk-cancel").textContent = t("cancel");
    $("pickdlg").showModal();
    ir(campoHost.value.trim().includes("$") ? "" : campoHost.value.trim());
  };
  // The folder icon sits inside the Host field.
  const btn = h("button", { type: "button", class: "pick-in", title: t("pickFolder"), "aria-label": t("pickFolder"), onclick: abrir }, icone("folder"));
  return { btn };
}

// An entry that is not a plain shape (a ${VAR} in a port, say): shown, kept as it is, removable.
const opaca = (it) => ({ els: [h("code", {}, it.raw), h("span", { class: "cust-note" }, t("fromUnit"))],
                         read: () => ({ raw: it.raw, opaque: true }) });

const mib = (n) => n >= 1 << 30 ? `${(n / (1 << 30)).toFixed(1)} GB` : `${Math.round(n / (1 << 20))} MB`;

// CPU and memory of an app: the sum over its units that are running.
function resources(a) {
  const us = a.units.filter((u) => u.installed && S.stats[u.unit]).map((u) => S.stats[u.unit]);
  if (!us.length) return null;
  return { cpu: us.reduce((s, x) => s + x.cpu, 0), mem: us.reduce((s, x) => s + x.mem, 0) };
}

const resText = (a) => { const r = resources(a); return r ? `${r.cpu.toFixed(1)}% · ${mib(r.mem)}` : ""; };

// In place, not a re-render: it runs every few seconds and must not reset hover or focus.
function updateResources() {
  for (const a of S.apps) {
    const el = document.querySelector(`[data-res="${a.id}"]`);
    if (el) el.textContent = resText(a);
  }
  if (S.current && $("panel").open) renderInfo();
}

async function pollStats() {
  if (document.hidden || streamVivo() || !S.apps.some((a) => a.installed)) return;
  try { aplicaStats((await api("/api/stats")).stats); } catch (e) { /* next turn */ }
}
function aplicaStats(stats) {
  if (!S.apps.some((a) => a.installed)) return;
  S.stats = stats;
  cacheGuardar("stats", S.stats);
  updateResources();
}

const tamanho = (n) => n > 1 << 30 ? `${(n / (1 << 30)).toFixed(1)} GB`
  : n > 1 << 20 ? `${(n / (1 << 20)).toFixed(1)} MB` : `${Math.ceil(n / 1024)} KB`;

// The person's own ISO, chosen in the browser: sent as it is picked to where the install will look for it (the instance's storage folder).
// Shown only while the question's "my own ISO" value is the one selected; `sel` is that question's select.
function campoIso(a, sel) {
  const arquivo = h("input", { type: "file", accept: ".iso,.img", "aria-label": t("isoPick") });
  const estado = h("p", { class: "cust-note" });
  const caixa = h("div", { class: "iso-pick" }, h("label", { class: "field" }, t("isoPick"), arquivo), estado);
  const mostra = () => { caixa.hidden = sel.value !== a.own_iso; };
  sel.addEventListener("change", mostra); mostra();
  arquivo.addEventListener("change", () => {
    const f = arquivo.files[0];
    if (!f) return;
    const x = new XMLHttpRequest();
    x.open("POST", `/api/iso/upload?app=${encodeURIComponent(a.id)}`);
    x.setRequestHeader("X-QH-Store", "1");
    x.setRequestHeader("Content-Type", "application/octet-stream");
    x.upload.onprogress = (e) => { if (e.lengthComputable) estado.textContent = t("isoSending")(Math.round(100 * e.loaded / e.total)); };
    x.onload = () => {
      let d = {};
      try { d = JSON.parse(x.responseText); } catch (e) { /* not JSON */ }
      estado.textContent = x.status === 201 ? t("isoSent")(f.name, tamanho(f.size)) : `${t("isoFail")}: ${d.error || x.status}`;
    };
    x.onerror = () => { estado.textContent = t("isoFail"); };
    estado.textContent = t("isoSending")(0);
    x.send(f);
  });
  return caixa;
}

// What the terminal would have asked: `manual` secrets and unset [vars].
function buildForm(a, action, file = "") {
  const form = $("p-form");
  const campos = [];
  if (action === "backup") campos.push(h("p", { class: "help" }, t("backupNote")));
  if (action === "restore") {
    // The same guard as the terminal: the name, typed. qh checks it again.
    campos.push(h("p", { class: "note" }, t("restoreNote")));
    campos.push(h("label", { for: "confirm" }, `${t("typeToConfirm")} ${a.id}`));
    campos.push(h("input", { id: "confirm", type: "text", "data-confirm": "1", autocomplete: "off" }));
  }
  if (action === "install") {
    // The services it needs come first, and so do their questions.
    const deps = needs(a);
    campos.push(h("p", { class: "lead" }, t("readyToInstall")(a.name)));
    if (deps.length) campos.push(h("p", { class: "note" }, t("requiresNote")(deps.map((x) => x.name).join(", "))));
    for (const x of [...deps, a]) campos.push(...asksFields(x));
  }
  if (action === "install") {
    // What the developer offers at the first install (a database, say): chosen here, read-only afterwards.
    for (const o of a.options || []) {
      const sel = h("select", { "data-option": o.key, "aria-label": askText(o.question) },
        ...o.values.map((v) => h("option", { value: v.value, selected: v.value === o.chosen }, askText(v.label))));
      sel.value = o.chosen;
      campos.push(h("label", {}, `${askText(o.question)} `, sel));
      // A value that needs something of the host (an NVIDIA GPU set up for containers) warns while the host lacks it
      const falta = h("p", { class: "note warn", role: "alert", hidden: true }, t("hostLacks")(o.values.map((v) => v.requires).find(Boolean)));
      const confere = () => { const v = o.values.find((x) => x.value === sel.value); falta.hidden = !(v && v.requires && v.available === false); };
      sel.addEventListener("change", confere); confere();
      campos.push(falta);
    }
  }
  if (action === "install") {
    // What the app asks once, at the first install, and keeps in its .env (the Windows edition, the Linux to download): the first one on the
    // list is the default. The question and the labels come from the project's own list, in English.
    for (const c of a.choices || []) {
      const sel = h("select", { "data-choice": c.key, "data-choice-unit": c.unit || "", "aria-label": choiceText(c.question) },
        ...c.options.map((o) => h("option", { value: o.value }, o.label || o.value)));
      sel.value = (S.respostas[a.id] || {})[`${c.unit || ""}|${c.key}`] || c.options[0].value;
      campos.push(h("label", {}, `${choiceText(c.question)} `, sel));
      if (a.own_iso && a.variants && a.variants.choice === c.key) campos.push(campoIso(a, sel));
      // An app whose answers are systems of their own is installed as the one chosen: its name, title and logo
      if (a.variants && a.variants.choice === c.key) {
        const nota = h("p", { class: "cust-note", id: "variant-note" });
        const mostra = () => { const v = a.variants.values[sel.value]; nota.textContent = v ? t("variantNote")(v.title, `${a.id}-${v.name}`) : ""; };
        sel.addEventListener("change", mostra); mostra();
        campos.push(nota);
      }
    }
  }
  if (action === "install") {
    // Trying an app for a while is for people who know they want it: tucked away, not in the way of the install.
    campos.push(h("details", { class: "tech adv" }, h("summary", {}, t("advanced")),
      h("label", { for: "trial" }, t("trialLabel")),
      h("select", { id: "trial", "data-trial": "1" },
        ...[["", t("trialNone")], ["1h", "1 h"], ["6h", "6 h"], ["1d", "1 d"], ["7d", "7 d"], ["reboot", t("trialReboot")]]
          .map(([v, r]) => h("option", { value: v }, r))),
      h("label", { class: "check" }, h("input", { id: "trial-purge", type: "checkbox" }), " " + t("trialPurge")),
      h("p", { class: "help" }, t("trialHint"))));
  }
  if (action === "install" && (S.preCustom[a.id] || S.preUnit[a.id]))
    campos.push(h("p", { class: "note" }, t("preRides")([...Object.keys(S.preCustom[a.id] || {}), ...Object.keys(S.preUnit[a.id] || {})].join(", "))));
  if (action === "remove") {
    campos.push(h("p", { class: "note" }, t("removeNote")));
    // Deleting the data is its own, typed, step — the same guard a restore has.
    const confirma = h("input", { id: "purge-confirm", type: "text", "data-confirm": "1", autocomplete: "off" });
    const bloco = h("div", { class: "purge" }, h("p", { class: "note bad" }, t("purgeWarn")),
      h("label", { for: "purge-confirm" }, `${t("typeToConfirm")} ${a.id}`), confirma);
    bloco.hidden = true;
    // Deleting the data needs the name typed: until it is, Confirm stays off, so there is no round trip to an error.
    const valida = () => { if (botaoOk) botaoOk.disabled = !!caixa.checked && confirma.value.trim() !== a.id; };
    const caixa = h("input", { id: "purge", "data-purge": "1", type: "checkbox", onchange: (ev) => { bloco.hidden = !ev.target.checked; valida(); } });
    confirma.addEventListener("input", valida);
    campos.push(h("label", { class: "check" }, caixa, ` ${t("purgeData")}`), bloco);
  }
  const botaoOk = h("button", { type: "submit", class: ["remove", "restore"].includes(action) ? "danger" : null },
    action === "install" ? t("installNow") : t("confirm"));
  campos.push(h("div", {},
    botaoOk, " ",
    h("button", { type: "button", class: "ghost", onclick: () => { form.hidden = true; } }, t("cancel"))));
  fill(form, ...campos);
  form.onsubmit = (ev) => { ev.preventDefault(); run(action, file); };
  form.hidden = false;
}

async function keepTrial() {
  const a = current();
  await follow(() => api("/api/run", { app: a.id, action: "trial-keep" }));
}

// Before an install: a port the app would publish that something already holds ("address already in use" is what the install would say,
// a minute later, with the app half in place). Says which, who has it, and offers the next free one.
async function conflitosDePorta(a) {
  try { return (await api(`/api/ports?app=${encodeURIComponent(a.id)}`)).conflicts || []; } catch (e) { return []; }
}

async function avisoPorta(a, conflitos) {
  if (!$("panel").open) $("panel").showModal();
  const dono = (c) => (c.taken_by ? S.apps.find((x) => x.id === c.taken_by) || { name: c.taken_by } : null);
  const linhas = conflitos.map((c) => h("li", {}, t("portTaken")(c.host, c.proto, c.unit, dono(c) ? dono(c).name : null), " ", t("portSuggest")(c.suggest)));
  // Moving to the free port is a customization of the install (the ports of the unit, with that one changed), kept until it is made.
  const usar = async () => {
    const porUnit = {};
    for (const c of conflitos) (porUnit[c.unit] = porUnit[c.unit] || []).push(c);
    const cfg = {};
    for (const [unit, cs] of Object.entries(porUnit)) {
      const d = await api(`/api/custom?unit=${encodeURIComponent(unit)}&pre=1`);
      const troca = new Map(cs.map((c) => [c.host, c.suggest]));
      cfg[unit] = { ports: (d.effective.ports || []).map((p) => (p.opaque || !troca.has(p.host) ? p : { ...p, host: troca.get(p.host) })) };
    }
    S.preCustom[a.id] = { ...(S.preCustom[a.id] || {}), ...cfg };
    $("p-section").hidden = true;
    await run("install");
  };
  section(h("p", { class: "note bad" }, t("portConflict")), h("ul", {}, ...linhas),
    h("div", { class: "row" },
      h("button", { type: "button", onclick: usar }, t("portUse")(conflitos[0].suggest)),
      h("button", { type: "button", class: "ghost", onclick: async () => { S.portaOk[a.id] = true; $("p-section").hidden = true; await run("install"); } }, t("portAnyway")),
      h("button", { type: "button", class: "ghost", onclick: () => { $("p-section").hidden = true; $("p-form").hidden = true; } }, t("cancel"))));
}

async function run(action, file = "") {
  const a = current();
  if (action === "install" && !S.preCustom[a.id] && !S.preUnit[a.id] && !S.portaOk[a.id]) {     // the person's own ports are theirs to have checked
    const conf = await conflitosDePorta(a);
    if (conf.length) { await avisoPorta(a, conf); return; }
  }
  const secrets = {}, vars = {};
  const confirm = ($("p-form").querySelector("[data-confirm]") || {}).value || "";
  for (const i of $("p-form").querySelectorAll("[data-secret]")) if (i.value) secrets[i.dataset.secret] = i.value;
  for (const i of $("p-form").querySelectorAll("[data-var]")) if (i.value) vars[i.dataset.var] = i.value;
  const options = {};
  if (action === "install") for (const i of $("p-form").querySelectorAll("[data-option]")) options[i.dataset.option] = i.value;
  const respostas = action === "install" ? [...$("p-form").querySelectorAll("[data-choice]")].map((i) => ({ unit: i.dataset.choiceUnit || "", key: i.dataset.choice, value: i.value })) : [];
  const trial = action === "install" ? ($("trial") || {}).value || "" : "";
  const trial_purge = !!trial && !!($("trial-purge") || {}).checked;
  $("p-form").hidden = true;
  const custom = action === "install" && S.preCustom[a.id] ? S.preCustom[a.id] : null;
  const unidades = action === "install" && S.preUnit[a.id] ? S.preUnit[a.id] : null;
  const linhas = action === "install" && S.preDrop[a.id] ? S.preDrop[a.id] : null;
  const visual = action === "install" && a.variants && S.preLook[a.id] ? S.preLook[a.id] : null;
  const acesso = action === "install" ? S.preAccess[a.id] : null;
  const purge = action === "remove" && !!($("p-form").querySelector("[data-purge]") || {}).checked;
  const iniciar = () => api("/api/run", { app: a.id, action, secrets, vars, file, confirm,
                                       ...(trial ? { trial, trial_purge } : {}), ...(custom ? { custom } : {}),
                                       ...(unidades ? { custom_units: unidades, ack: !!S.preUnitAck[a.id] } : {}),
                                       ...(linhas ? { custom_dropins: linhas, ack_dropin: true } : {}),
                                       ...(visual ? { look: visual } : {}),
                                       ...(acesso ? { access: acesso } : {}),
                                       ...(purge ? { purge: true } : {}), ...(Object.keys(options).length ? { options } : {}), ...(respostas.length ? { choices: respostas } : {}) });
  await (action === "install" ? installFlow(a, iniciar) : follow(iniciar));
  if (custom) delete S.preCustom[a.id];
  if (unidades) { delete S.preUnit[a.id]; delete S.preUnitAck[a.id]; }
  if (linhas) { delete S.preDrop[a.id]; delete S.preDropAck[a.id]; }
  if (visual) delete S.preLook[a.id];
  if (acesso) delete S.preAccess[a.id];
  if (action === "backup" || action === "restore") showBackups(a);
}

// Updating is one click: it runs right away, with the release notes of what it
// brings shown above the output while it works.
// The services an install of `a` takes along: the owners of the networks it
// needs that are not installed, theirs first.
function needs(a, vistos = new Set()) {
  const saida = [];
  for (const id of a.requires || []) {
    const dono = S.apps.find((x) => x.id === id);
    if (!dono || vistos.has(id)) continue;
    vistos.add(id);
    saida.push(...needs(dono, vistos), dono);
  }
  return saida;
}

// What the terminal would have asked for one service: `manual` secrets and unset [vars]. The manifest's `ask`
// says how: a label, a hint, the kind of input and its limits (the browser checks them; the server checks again).
// The questions of an app's install `choices` come from the manifest in English only; the panel says them in Portuguese when it is the language.
const CHOICE_PT = {
  "Which Windows to install (downloaded on first boot)": "Qual Windows instalar (baixado no primeiro início)",
  "Which ARM64 Windows to install (downloaded on first boot)": "Qual Windows ARM64 instalar (baixado no primeiro início)",
  "Which macOS to install (downloaded on first boot)": "Qual macOS instalar (baixado no primeiro início)",
  "Which OS to install (downloaded on first boot)": "Qual sistema instalar (baixado no primeiro início)",
  "Which ChromeOS Flex channel to track": "Qual canal do ChromeOS Flex acompanhar",
  "Installation language — also sets the region and the keyboard of that language": "Idioma da instalação — define também a região e o teclado desse idioma",
  "Installation language — also sets the region and the keyboard of that language. Older systems (Windows 2000 and before, and some others) exist only in English: the project then downloads the English one":
    "Idioma da instalação — define também a região e o teclado desse idioma. Os sistemas mais antigos (Windows 2000 e anteriores, e alguns outros) existem só em inglês: o projeto então baixa o inglês",
};
const choiceText = (q) => (S.lang === "pt" && CHOICE_PT[q]) || q;
const askText = (v) => (v && typeof v === "object" ? (v[S.lang] || v.en || "") : v || "");
function askInput(id, nome, f, base) {
  const tipo = { password: "password", email: "email", number: "number", url: "url" }[f.type] || (base || "text");
  const num = f.type === "number", at = { id, type: tipo, autocomplete: tipo === "password" ? "new-password" : "off" };
  if (f.placeholder) at.placeholder = askText(f.placeholder);
  if (f.required) at.required = true;
  if (f.min !== undefined) at[num ? "min" : "minlength"] = f.min;
  if (f.max !== undefined) at[num ? "max" : "maxlength"] = f.max;
  if (f.regex) { at.pattern = f.regex; at.title = askText(f.pattern_error) || f.regex; }
  return at;
}
// A typed secret that stops working on its own (app.json `expires`): why it is flagged, and a field to replace it.
// qh checks the new value with the app's own `validate` before storing it, and restarts what uses it.
function secretAlert(a, alertas) {
  const partes = [];
  for (const al of alertas) {
    const s = ((a.asks && a.asks.secrets) || []).find((x) => x.secret === al.secret) || {};
    const f = s.field || {}, nome = askText(f.label) || al.secret, id = `sa-${al.secret}`;
    const campo = h("input", { ...askInput(id, al.secret, { ...f, required: true }, "password") });
    partes.push(h("p", { class: "cust-alert", role: "alert" }, al.refused ? t("secretRefused")(nome) : t("secretExpiring")(nome, al.days_left)),
      h("label", { for: id }, `${nome} — ${t("secretNew")}`), campo,
      h("p", { class: "help" }, s.instruction ? `${plain(s.instruction)} ` : null, t("secretCheck")),
      h("div", { class: "row" }, h("button", { type: "button", onclick: async () => {
        if (!campo.reportValidity()) return;
        const valor = campo.value;
        campo.value = "";            // not left in the page while the job runs
        await follow(() => api("/api/secret", { app: a.id, secret: al.secret, value: valor }));
      } }, t("secretSave"))));
  }
  return partes;
}
// Optional typed secrets (`ask.default`: an API key that may be left out), to set or change on the app's page.
function secretKeys(a) {
  return ((a.asks && a.asks.secrets) || []).filter((s) => s.field && s.field.default).flatMap((s) => {
    const f = s.field, nome = askText(f.label) || s.secret, id = `sk-${s.secret}`;
    const campo = h("input", { ...askInput(id, s.secret, f, "password") });
    return [h("label", { for: id }, nome), campo,
      h("p", { class: "help" }, askText(f.hint) ? `${askText(f.hint)} ` : null, t("secretEmpty")),
      h("div", { class: "row" }, h("button", { type: "button", onclick: async () => {
        if (!campo.reportValidity()) return;
        const valor = campo.value;
        campo.value = "";
        await follow(() => api("/api/secret", { app: a.id, secret: s.secret, value: valor }));
      } }, `${t("secretKeySave")}: ${nome}`))];
  });
}
function asksFields(x) {
  const campos = [];
  for (const s of x.asks.secrets) {
    const f = s.field || {};
    campos.push(h("label", { for: `s-${s.secret}`, class: f.required && !s.exists ? "req" : "" }, askText(f.label) || s.secret));
    campos.push(h("input", { ...askInput(`s-${s.secret}`, s.secret, { ...f, required: f.required && !s.exists }, "password"), "data-secret": s.secret }));
    campos.push(h("p", { class: "help" }, askText(f.hint) ? `${askText(f.hint)} ` : null, plain(s.instruction) + " — " +
                  (s.exists ? t("exists") : f.default ? t("secretOptional") : t("secretHint"))));
  }
  for (const v of x.asks.vars.filter((y) => !y.set)) {
    const f = v.field || {};
    campos.push(h("label", { for: `v-${v.name}`, class: f.required ? "req" : "" }, askText(f.label) || v.name));
    campos.push(h("input", { ...askInput(`v-${v.name}`, v.name, f), "data-var": v.name, value: v.default }));
    if (askText(f.hint)) campos.push(h("p", { class: "help" }, askText(f.hint)));
  }
  return campos;
}

// How the service is reached. Choosing applies it at once: the exception is
// saved beside the rule, and the update writes it into the unit.
function accessPicker(a) {
  const atual = a.access.exception || "default";
  const sel = h("select", { "aria-label": t("access") },
    h("option", { value: "default", selected: atual === "default" }, t("followRule")(t("modes")[S.rule] || S.rule)),
    ...["local", "tailnet", "both"].map((m) => h("option", { value: m, selected: atual === m },
      t("modes")[m] + (m === "local" && a.requires_https ? ` ⚠ ${t("httpsNeeded")}` : ""))));
  sel.onchange = () => follow(() => api("/api/run", { app: a.id, action: "access", mode: sel.value }));
  return h("label", { class: "access" }, `${t("access")}: `, sel);
}

async function updateNow(action) {
  const a = current();
  $("p-form").hidden = true;
  if (behind(a).length) showNotes(a);
  else $("p-section").hidden = true;
  const antes = !!($("backup-first") || {}).checked && a.has_data;
  await follow(() => api("/api/run", { app: a.id, action, ...(antes ? { backup_first: true } : {}) }));
  await hintClean();
}

// After an update the old image is still on the disk: say how much, and where to clear it.
async function hintClean() {
  try {
    const r = await api("/api/resources");
    const p = $("p-clean");
    p.hidden = !r.images.length;
    if (r.images.length)
      fill(p, t("cleanHint")(r.images.length, sizeOf(r.reclaimable)), " ",
        h("button", { type: "button", class: "ghost", onclick: () => { $("panel").close(); abrirArmazenamento("imgUnused"); } }, t("cleanOpen")));
  } catch (e) { /* the hint is a courtesy */ }
}

const sizeOf = (b) => b >= 2 ** 30 ? `${(b / 2 ** 30).toFixed(1)} GB` : `${Math.max(1, Math.round(b / 2 ** 20))} MB`;

// A job shown in its own window: what an update of everything, or a rule applied to all, prints. The job
// runs on the server, so closing the window does not stop it: the chip in the top bar brings it back.
async function jobWindow(titulo, start) {
  $("b-title").textContent = titulo;
  visorSaida("b-out").set(`${t("working")}\n`);
  $("bulk").showModal();
  try { await watchJob(titulo, (await start()).job); }
  catch (e) { visorSaida("b-out").add(e.status === 409 ? t("busy") : String(e.message)); await load(); }
}

async function watchJob(titulo, job) {
  const eu = (S.watch = Symbol("watch"));          // reopening starts a new loop and ends the old one
  $("b-title").textContent = titulo;
  visorSaida("b-out").set("");
  if (!$("bulk").open) $("bulk").showModal();
  const prog = jobProgress($("b-progress"));
  prog.reset();
  try {
    let next = 0, st;
    do {
      st = await api(`/api/job/${job}?from=${next}`);
      next = st.next;
      if (S.watch !== eu) { prog.reset(); return; }
      if (st.output) { visorSaida("b-out").add(st.output); prog.feed(st.output); }
      if (st.rc === null) await new Promise((r) => setTimeout(r, 700));
    } while (st.rc === null);
    prog.finish(st.rc);
    visorSaida("b-out").add(`\n${st.rc === 0 ? t("done") : `${t("failed")} (${st.rc}).`}\n`);
  } catch (e) { if (S.watch === eu) visorSaida("b-out").add(String(e.message)); }
  await load();
}

// The chip: shown while something runs on the server, whoever started it and whether or not a window is open.
// The badge at the foot of the page: shown while something runs on the server, whoever started it and whether or not a window is open.
// It says what, on which app, the step it is on and for how long; a click brings the job's window back.
// What a job is doing, in words: "Installing Copyparty", "Applying the access rule". The title of its window and the start of the badge.
function tituloJob(j) {
  const verbo = t("jobVerbs")[j.action] || j.action;
  const dono = j.app === "_host" ? "" : ` ${((S.apps.find((x) => x.id === j.app) || {}).name) || j.app}`;
  return `${verbo}${dono}`;
}

function textoJob(j) {
  // A job over several apps counts the apps ("2/19 actual"), then says what it is doing there; a single one counts its steps.
  const passo = j.apps ? ` · ${j.apps.n}/${j.apps.of} ${((S.apps.find((x) => x.id === j.apps.name) || {}).name) || j.apps.name}${j.step ? ` · ${stepLabel(j.step.text)}` : ""}`
    : j.step ? ` · ${j.step.n}/${j.step.of} ${stepLabel(j.step.text)}` : "";
  const seg = Math.max(0, Math.round(Date.now() / 1000 - j.started));
  const tempo = j.started ? ` · ${seg >= 60 ? `${Math.floor(seg / 60)}min ${seg % 60}s` : `${seg}s`}` : "";
  return `${tituloJob(j)}…${passo}${tempo}`;
}

async function pollJobs(forcar) {
  if (!forcar && streamVivo()) return;           // the stream brings it
  let j = null;
  try { j = (await api("/api/jobs/active")).job; } catch (e) { return; }
  await aplicaJob(j);
}
async function aplicaJob(j) {
  const selo = $("job-badge"), antes = S.activeJob;
  S.activeJob = j ? j.id : null;
  const app0 = S.activeApp, acao0 = S.activeAction;
  S.activeApp = j && j.app ? j.app : null; S.activeAction = j && j.app ? j.action : null;
  if ((S.activeApp !== app0 || S.activeAction !== acao0) && S.view === "store") renderGrid();
  selo.hidden = !j;
  if (j) {
    $("job-badge-text").textContent = textoJob(j);
    selo.onclick = () => { if (S.installJob === j.id && $("install")) $("install").showModal(); else watchJob(tituloJob(j), j.id); };
  } else if (antes) await load();
}

// Kill the container at once, then stop or restart the unit: asked twice, since what was not written is lost.
function forceButton(unit, verbo, rotulo) {
  let pediu = false;
  const b = h("button", { type: "button", class: "ghost force", title: t("forceHint"), onclick: () => {
    if (!pediu) { pediu = true; b.textContent = t("forceSure"); return; }
    unitVerb(unit, verbo);
  } }, t(rotulo));
  return b;
}

async function unitVerb(unit, verb) {
  $("p-form").hidden = true;
  await follow(() => api("/api/unit", { unit, verb }));
}

// -- the progress of a job: the plan, which step is under way and for how long ---------------------------------
// qh prints its plan (`  -> step`), then `[n/N] step` just before it runs each one. This reads that as it arrives and draws the
// steps (done, under way with a clock, waiting, failed) and a bar, so an install or an update is not a spinner and a log.
const STEP_RE = /^\[(\d+)\/(\d+)\] (.+)$/, PLAN_RE = /^ {2}-> (.+)$/, RECEIPT_RE = /^ {6}\((<?[0-9.]+s|[0-9]+min [0-9]+s)\)$/, APP_RE = /^=== \[(\d+)\/(\d+)\] (.+?) ===$/;     // APP_RE: a job over several apps (update everything, apply the rule)

function stepLabel(desc) {
  const casa = (x) => x.replace(/^.*\/\.config\/containers\//, "~/.config/containers/");
  let m;
  if (/^mkdir -p .*\/volumes\//.test(desc)) return t("stMkdirData");
  if (/^mkdir -p .*\/containers\/systemd/.test(desc)) return t("stMkdirUnits");
  if (/^mkdir -p /.test(desc)) return t("stMkdir");
  if (/^cp .*\.container /.test(desc)) return t("stCopyUnit");
  if (/^cp .*(\.env|\.example)/.test(desc)) return t("stCopyEnv");
  if (/^podman secret create/.test(desc)) return t("stSecret");
  if (/^podman unshare chown/.test(desc)) return t("stChown");
  if (/^systemctl --user daemon-reload/.test(desc)) return t("stReload");
  if ((m = /^systemctl --user restart (\S+)/.exec(desc))) return t("stRestart")(m[1]);
  if ((m = /^systemctl --user start (\S+)/.exec(desc))) return t("stStart")(m[1]);
  if ((m = /^systemctl --user (?:stop|mask --now) (\S+)/.exec(desc))) return t("stStop")(m[1]);
  if ((m = /^wait until it is healthy \(up to (\d+)s\)/.exec(desc))) return t("stHealthy")(m[1]);
  if (/^keep the current units/.test(desc)) return t("stKeep");
  if (/^podman pull/.test(desc)) return t("stPull");
  if (/^rm .*\.container/.test(desc)) return t("stRemoveUnit");
  if (/^tar .*(czf|cf)/.test(desc)) return t("stBackup");
  if (/^tar .*x/.test(desc)) return t("stRestore");
  return casa(desc);
}

// Two ways to show it, kept in this browser: the steps with a bar (default), or the terminal, which is the output as it comes.
function jobProgress(host, opcoes = {}) {
  let plano = [], atual = 0, total = 0, falhou = false, fim = null, buf = "", rodando = false, relogio = null;
  let durs = [];                                    // what each finished step took, from the receipt line `qh` prints under it
  let appN = 0, appDe = 0, appNome = "";           // which app of how many, when the job goes over several
  const inicio = Date.now();
  let passoInicio = inicio, tFim = null;
  const seg = (ms) => { const n = Math.max(0, Math.round(ms / 1000)); return n >= 60 ? `${Math.floor(n / 60)}min ${n % 60}s` : `${n}s`; };
  const tempoEl = h("span", { class: "muted" });
  // The steps only: the output itself is shown by the window under them, so a second view of it here would say the same twice.
  const cabeca = (estado) => h("div", { class: "pr-head" }, h("b", {}, estado), tempoEl);
  // The whole run: "App 2 of 5 · name" and a bar that moves with each app and, inside the current one, with its steps.
  const barraApps = () => {
    if (appDe < 2) return null;
    const dentro = fim === 0 ? 1 : total ? Math.max(0, atual - 1) / total : 0;
    const pctA = fim === 0 ? 100 : Math.min(99, Math.round(((appN - 1 + dentro) / appDe) * 100));
    const cheio = h("i", {});
    cheio.style.width = `${pctA}%`;
    return h("div", { class: "pr-apps" }, h("div", { class: "pr-apps-head" }, h("b", {}, fim === 0 ? t("prAppsDone")(appDe) : t("prApp")(appN, appDe, appNome)), h("span", { class: "pr-pct" }, `${pctA}%`)),
      h("div", { class: "bar" }, cheio));
  };
  const desenha = () => {
    host.hidden = !plano.length && !appDe;
    if (!plano.length && !appDe) return;
    const feitos = fim === 0 ? total : Math.max(0, atual - 1);
    const pct = total ? Math.round((feitos / total) * 100) : 0;
    const estado = fim === 0 ? t("prDone") : falhou || (fim !== null && fim !== 0) ? t("prFailed") : t("prStep")(Math.min(atual || 1, total), total);
    tempoEl.textContent = `${t("prElapsed")} ${seg((tFim === null ? Date.now() : tFim) - inicio)}`;
    const cheio = h("i", {});
    const barra = h("div", { class: "bar" }, cheio);
    cheio.style.width = `${pct}%`;                // through the CSSOM: the CSP forbids a style attribute
    const pctEl = opcoes.janela ? h("span", { class: "pr-pct" }, `${pct}%`) : null;
    fill(host, barraApps(), cabeca(estado), opcoes.janela ? h("div", { class: "bar-row" }, barra, pctEl) : barra,
      h("ol", { class: "pr-steps" }, ...plano.map((d, i) => {
        const n = i + 1;
        const ruim = (falhou || (fim !== null && fim !== 0)) && n === atual;
        const feito = fim === 0 || n < atual;
        const agora = !feito && !ruim && n === atual && fim === null;
        return h("li", { class: `pr-step ${ruim ? "bad" : feito ? "done" : agora ? "now" : "wait"}`, title: d },
          h("span", { class: "pr-ico", "aria-hidden": "true" }, ruim ? "✗" : feito ? "✓" : agora ? "▶" : "○"),
          h("span", { class: "pr-txt" }, stepLabel(d)),
          agora ? h("span", { class: "muted pr-time" }, ` ${seg(Date.now() - passoInicio)}`) : feito && durs[i] ? h("span", { class: "muted pr-time" }, ` ${durs[i]}`) : null);
      })));
  };
  const linha = (l) => {
    let m;
    if ((m = APP_RE.exec(l))) {
      appN = Number(m[1]); appDe = Number(m[2]); appNome = m[3];
      plano = []; durs = []; atual = 0; total = 0; falhou = false; rodando = false;        // a new app: its own plan starts fresh
    } else if ((m = PLAN_RE.exec(l))) {
      if (rodando) { plano = []; durs = []; atual = 0; total = 0; falhou = false; rodando = false; }   // a second plan: another app of the same job
      plano.push(m[1]);
    } else if ((m = STEP_RE.exec(l))) {
      rodando = true;
      atual = Number(m[1]); total = Number(m[2]); passoInicio = Date.now();
      if (plano.length !== total) plano = Array.from({ length: total }, (_, i) => plano[i] || (i + 1 === atual ? m[3] : `#${i + 1}`));
      else plano[atual - 1] = plano[atual - 1] || m[3];
    } else if ((m = RECEIPT_RE.exec(l))) {
      if (atual > 0) durs[atual - 1] = m[1];
    } else if (/^(FALHOU em:|FAILED at:)/.test(l)) falhou = true;
    total = Math.max(total, plano.length);
  };
  return {
    feed(texto) {
      buf += texto;
      const partes = buf.split(/\r?\n/);
      buf = partes.pop();
      partes.forEach(linha);
      if (!relogio && plano.length && fim === null) relogio = setInterval(desenha, 1000);
      desenha();
    },
    finish(rc) {
      if (buf) { linha(buf); buf = ""; }
      fim = rc; tFim = Date.now();
      if (rc !== 0 && atual === 0) atual = 1;
      if (relogio) { clearInterval(relogio); relogio = null; }
      desenha();
    },
    reset() { appN = 0; appDe = 0; appNome = ""; plano = []; durs = []; atual = 0; total = 0; falhou = false; fim = null; tFim = null; buf = ""; rodando = false; if (relogio) { clearInterval(relogio); relogio = null; } host.hidden = true; fill(host); },
  };
}

// Installing, in a window of its own: the whole bar with its percentage, every step, and the console under them.
// Closing it ("Continue in the background") does not stop the job: it runs on the server, and the chip in the top bar
// brings the progress back.
async function installFlow(a, start, opcoes = {}) {
  const pronto = $("i-bg");
  $("i-title").textContent = t("installing")(a.name);
  visorSaida("i-out").set("");
  $("i-result").textContent = "";
  $("i-open").hidden = true;
  $("i-custom").hidden = true;
  $("i-custom").textContent = t("customizeInstance");
  $("i-spin").hidden = false;
  pronto.textContent = t("inBackground");
  const prog = jobProgress($("i-progress"), { janela: true });
  prog.reset();
  $("panel").close();
  $("install").showModal();
  const cancelar = $("i-cancel");
  cancelar.textContent = t("cancel");
  cancelar.disabled = false;
  cancelar.hidden = true;
  cancelar.onclick = null;
  const fim = (rc, msg) => {
    cancelar.hidden = true;
    $("i-spin").hidden = true;
    $("i-result").textContent = msg;
    $("i-result").className = rc === 0 ? "ok" : "bad";
    pronto.textContent = t("closeLabel");
  };
  try {
    const { job } = await start();
    S.installJob = job;
    cancelar.hidden = false;
    cancelar.onclick = async () => {
      cancelar.disabled = true;
      cancelar.textContent = t("cancelling");
      try { await api(`/api/job/${job}/cancel`, {}); } catch (e) { cancelar.disabled = false; cancelar.textContent = t("cancel"); }
    };
    let next = 0, st;
    do {
      await new Promise((r) => setTimeout(r, 700));
      st = await api(`/api/job/${job}?from=${next}`);
      next = st.next;
      if (st.output) {
        visorSaida("i-out").add(st.output);
        prog.feed(st.output);
        $("i-spin").hidden = !$("i-progress").hidden;
      }
    } while (st.rc === null);
    prog.finish(st.rc);
    fim(st.rc, st.rc === 0 ? t("done") : st.cancelled ? t("installCancelled") : `${t("failed")} (${st.rc})`);
    await load();
    const b = S.apps.find((x) => x.id === a.id), url = st.rc === 0 && b ? openUrl(b) : null;
    if (url) { $("i-open").href = url; $("i-open").hidden = false; }
    // A new instance that was to be customized: the install is done, so its own Customize opens on the instance (the units now exist).
    if (st.rc === 0 && opcoes.personalizar) {
      const nova = S.apps.find((x) => x.id === opcoes.personalizar);
      if (nova) $("i-custom").onclick = () => { $("install").close(); openPanel(nova.id); showCustom(nova); };
      $("i-custom").hidden = !nova;
    }
  } catch (e) {
    prog.finish(1);
    const msg = e.status === 409 ? t("busy") : String(e.message);
    visorSaida("i-out").add(msg);
    fim(1, msg);
  }
}

async function follow(start) {
  busy(true);
  setStatus("busy", t("working"));
  $("p-log-title").textContent = t("logTitle");
  out(`${t("working")}\n`);
  const prog = jobProgress($("p-progress"));
  prog.reset();
  const dono = S.current;                    // the panel may be closed or reopened on another app meanwhile
  const aqui = () => S.current === dono;
  try {
    const { job } = await start();
    $("p-log").open = true;                           // the output is open while it runs
    let next = 0, st;
    do {
      await new Promise((r) => setTimeout(r, 700));
      st = await api(`/api/job/${job}?from=${next}`);
      next = st.next;
      if (st.output && aqui()) { out(st.output, true); prog.feed(st.output); }
    } while (st.rc === null);
    if (!aqui()) return;
    prog.finish(st.rc);
    out(`\n${st.rc === 0 ? t("done") : `${t("failed")} (${st.rc}).`}\n`, true);
    setStatus(st.rc === 0 ? "ok" : "bad", st.rc === 0 ? t("done") : `${t("failed")} (${st.rc})`);
    if (st.rc !== 0) $("p-log").open = true;
  } catch (e) {
    if (!aqui()) return;
    prog.finish(1);
    out(e.status === 409 ? t("busy") : String(e.message), true);
    setStatus("bad", e.status === 409 ? t("busy") : String(e.message));
  } finally {
    busy(false);
    await load();
  }
}

// Live logs: the unit's last 200 lines, then `journalctl -f` as Server-Sent Events. The filter is
// applied here, to what has arrived (5000 lines kept), so changing it needs no new request.
const LOG_MAX = 5000;
function closeLogs() {
  if (S.logSource) { S.logSource.close(); S.logSource = null; }
  clearTimeout(S.logTimer);
  S.logTimer = null;          // a cleared timer left set would stop every later repaint
  S.logMounted = null;
  clearInterval(S.chartTimer);
  S.chartTimer = null;
  closeConsole();
}

// What a line says about itself, from its words: the level filter works on this. A line that says nothing is "unknown".
const NIVEIS = ["debug", "error", "fatal", "info", "trace", "unknown", "warn"];
const nivelDe = (l) => (/\b(fatal|panic|critical|emerg(ency)?)\b/i.test(l) ? "fatal"
  : /\b(error|erro|err|fail(ed|ure)?|exception|denied)\b/i.test(l) ? "error"
  : /\bwarn(ing)?\b/i.test(l) ? "warn"
  : /\bdebug\b/i.test(l) ? "debug"
  : /\btrace\b/i.test(l) ? "trace"
  : /\b(info|notice)\b/i.test(l) ? "info" : "unknown");

// A menu of boxes: "all", then one box for each option; `marcadas` is the Set of the keys ticked, and `aoMudar` runs after a change.
function menuMulti(rotulo, todosRotulo, opcoes, marcadas, aoMudar) {
  const caixas = new Map();
  const todos = h("input", { type: "checkbox", checked: true });
  const sincroniza = () => { todos.checked = marcadas.size === opcoes.length; };
  todos.addEventListener("change", () => {
    marcadas.clear();
    if (todos.checked) opcoes.forEach(([k]) => marcadas.add(k));
    caixas.forEach((c, k) => { c.checked = marcadas.has(k); });
    aoMudar();
  });
  const itens = opcoes.map(([k, r]) => {
    const c = h("input", { type: "checkbox", checked: marcadas.has(k) });
    c.addEventListener("change", () => { if (c.checked) marcadas.add(k); else marcadas.delete(k); sincroniza(); aoMudar(); });
    caixas.set(k, c);
    return h("label", { class: "check" }, c, ` ${r}`);
  });
  return h("details", { class: "ctl-menu" }, h("summary", {}, rotulo),
    h("div", { class: "ctl-menu-list" }, h("label", { class: "check" }, todos, ` ${todosRotulo}`), h("hr", {}), ...itens));
}
// A menu left open closes with a click anywhere else.
if (typeof document !== "undefined") document.addEventListener("click", (ev) => {
  document.querySelectorAll("details.ctl-menu[open]").forEach((d) => { if (!d.contains(ev.target)) d.open = false; });
});

// The log of one source (an app's unit, "qh-store" or "system") as a toolbar, the lines and a footer.
function logPane(unit, opcoes = {}) {
  const estatico = typeof opcoes.texto === "string";
  const manual = opcoes.manual === true;      // no source: whoever opened it feeds it (a job running on the server)
  // A journal source of an app comes with the priority of each line (stderr is kept as 3): that is what the streams menu filters.
  const comMeta = !estatico && !manual && !String(unit).startsWith("ctr:");
  const linhas = [];                 // {t: the line, p: its priority, when the journal gave one}
  let pausado = false;
  const niveis = new Set(NIVEIS), fluxos = new Set(["stdout", "stderr"]);
  const filtro = h("input", { type: "search", placeholder: t("logFilter"), "aria-label": t("logFilter") });
  const seguir = h("input", { type: "checkbox", checked: !estatico });
  const quebra = h("input", { type: "checkbox", checked: true });
  const estado = h("span", { class: "muted" }, estatico || manual ? "" : t("logConnecting"));
  const total = h("span", { class: "muted" }, "");
  const area = h("pre", { class: "logs" });
  const fluxoDe = (l) => (l.p !== undefined && l.p <= 3 ? "stderr" : "stdout");
  const passa = (l) => niveis.has(nivelDe(l.t)) && (!comMeta || fluxos.has(fluxoDe(l)));
  function pintar() {
    if (pausado) return;
    const f = filtro.value.trim().toLowerCase();
    const vistas = linhas.filter((l) => passa(l) && (!f || l.t.toLowerCase().includes(f)));
    area.textContent = vistas.length ? vistas.map((l) => l.t).join("\n") : (linhas.length ? t("logNoMatch") : "");
    total.textContent = `${vistas.length}/${linhas.length} ${t("logLines")}`;
    if (seguir.checked) area.scrollTop = area.scrollHeight;
  }
  const menuNiveis = menuMulti(t("lvLabel"), t("lvAll"), NIVEIS.map((k) => [k, k.toUpperCase()]), niveis, pintar);
  const menuFluxos = comMeta ? menuMulti(t("stLabel"), t("stAll"), [["stdout", "STDOUT"], ["stderr", "STDERR"]], fluxos, pintar) : null;
  const agendar = () => { if (!S.logTimer) S.logTimer = setTimeout(() => { S.logTimer = null; pintar(); }, 150); };
  filtro.addEventListener("input", pintar);
  seguir.addEventListener("change", pintar);
  quebra.addEventListener("change", () => area.classList.toggle("nowrap", !quebra.checked));
  const engrenagem = h("details", { class: "ctl-menu ctl-menu-right" }, h("summary", { "aria-label": t("logSettings"), title: t("logSettings") }, icone("gear")),
    h("div", { class: "ctl-menu-list" }, h("label", { class: "check" }, quebra, ` ${t("logWrap")}`)));
  const pausa = h("button", { type: "button", class: "ghost", "aria-pressed": "false" }, t("logPause"));
  pausa.addEventListener("click", () => {
    pausado = !pausado;
    pausa.setAttribute("aria-pressed", String(pausado));
    pausa.textContent = pausado ? t("logResume") : t("logPause");
    pintar();
  });
  const limpar = h("button", { type: "button", class: "ghost", onclick: () => { linhas.length = 0; pintar(); } }, t("logClear"));
  const baixar = h("button", { type: "button", class: "ghost", onclick: () => {
    if (typeof Blob === "undefined") return;
    const a = h("a", { href: URL.createObjectURL(new Blob([linhas.map((l) => l.t).join("\n") + "\n"], { type: "text/plain" })), download: `${opcoes.nome || unit}.log` });
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  } }, t("logDownload"));
  const cheia = h("button", { type: "button", class: "ghost", title: t("consoleFull"), "aria-label": t("consoleFull"), onclick: () => {
    const ligada = painel.classList.toggle("log-full");
    cheia.title = cheia.ariaLabel = ligada ? t("consoleFullExit") : t("consoleFull");
  } }, "⛶");
  if (typeof document !== "undefined") document.addEventListener("keydown", function sai(ev) {
    if (!painel.isConnected) { document.removeEventListener("keydown", sai); return; }
    if (ev.key === "Escape" && painel.classList.contains("log-full")) { painel.classList.remove("log-full"); cheia.title = cheia.ariaLabel = t("consoleFull"); }
  });
  if (estatico) { opcoes.texto.split("\n").forEach((l) => linhas.push({ t: l })); pintar(); }
  else if (!manual) {
    const es = new EventSource(`/api/logs/stream?unit=${encodeURIComponent(unit)}${comMeta ? "&meta=1" : ""}`);
    S.logSource = es;
    es.onopen = () => { estado.textContent = t("logLive"); };
    es.onmessage = (ev) => {
      let linha = { t: ev.data };
      if (comMeta) { try { const d = JSON.parse(ev.data); if (d && typeof d.l === "string") linha = { t: d.l, p: d.p }; } catch (e) { /* a plain line */ } }
      linhas.push(linha);
      if (linhas.length > LOG_MAX) linhas.splice(0, linhas.length - LOG_MAX);
      agendar();
    };
    es.onerror = () => {         // the server ended it (journalctl stopped) or the connection dropped
      estado.textContent = t("logEnded");
      es.close();
      if (S.logSource === es) S.logSource = null;
    };
  }
  const painel = h("div", { class: "logpane" },
    h("div", { class: "row logbar" }, filtro, menuFluxos, menuNiveis, engrenagem,
      h("label", { class: "check" }, seguir, ` ${t("logFollow")}`), pausa, limpar, baixar, cheia, estado),
    area, h("div", { class: "logfoot" }, total));
  // What a job prints arrives in chunks that cut lines anywhere: the open line waits for the rest, and a carriage return (a
  // progress line rewriting itself) keeps only what comes after it, as a terminal would show it.
  let aberta = "";
  painel.feed = (texto) => {
    const partes = (aberta + texto).split("\n");
    aberta = partes.pop();
    for (const p of partes) linhas.push({ t: p.slice(p.lastIndexOf("\r") + 1) });
    if (linhas.length > LOG_MAX) linhas.splice(0, linhas.length - LOG_MAX);
    agendar();
  };
  painel.finish = () => { if (aberta) { linhas.push({ t: aberta.slice(aberta.lastIndexOf("\r") + 1) }); aberta = ""; } pintar(); };
  painel.reset = () => { linhas.length = 0; aberta = ""; pintar(); };
  return painel;
}

// The output of a job in the log viewer (filter, levels, pause, download), in the place of a plain <pre>: `visorSaida(id)` is
// its host element's viewer, made on the first use. `.set(text)` replaces the content, `.add(text)` appends.
function visorSaida(id) {
  const caixa = $(id);
  if (!caixa._visor) {
    caixa._visor = logPane("", { manual: true, nome: id });
    fill(caixa, caixa._visor);
  }
  const v = caixa._visor;
  return {
    set(texto) { v.reset(); if (texto) { v.feed(texto); v.finish(); } },
    add(texto) { v.feed(texto); v.finish(); },
  };
}

// The overview of an installed app: the four tiles for all its running containers together, above the description.
function renderCharts(a) {
  const caixa = $("p-charts");
  clearInterval(S.chartTimer); S.chartTimer = null;
  const ativas = gerenciando(a) ? a.units.filter((u) => u.installed).map((u) => u.unit) : [];
  caixa.hidden = !ativas.length;
  if (ativas.length) fill(caixa, miniGraficos(ativas));
}

// CPU, memory and network of one container as four tiles with a line each: read from /api/stats every few seconds while the log is open.
function miniGraficos(unidades) {
  const lista = Array.isArray(unidades) ? unidades : [unidades];
  const N = 60;
  const serie = { cpu: [], mem: [], rx: [], tx: [] };
  const bps = (n) => (n >= 2 ** 20 ? `${(n / 2 ** 20).toFixed(1)} MB/s` : n >= 1024 ? `${(n / 1024).toFixed(1)} KB/s` : `${Math.round(n)} B/s`);
  const defs = [["cpu", t("chCpu"), "#e8a34a", (v) => `${v.toFixed(1)}%`], ["mem", t("chMem"), "#6cb4ff", (v) => mib(v)],
    ["rx", t("chNetIn"), "#38c6c0", bps], ["tx", t("chNetOut"), "#b07cf0", bps]];
  const tiles = defs.map(([k, rotulo]) => ({ k, valor: h("b", {}, "—"), linha: h("span", { class: "spark" }), el: null, rotulo }));
  tiles.forEach((x) => { x.el = h("div", { class: "chart-tile" }, h("small", {}, x.rotulo), x.valor, x.linha); });
  const desenha = () => {
    defs.forEach(([k, , cor, fmt], i) => {
      const v = serie[k], max = Math.max(...v, k === "cpu" ? 1 : 1);
      tiles[i].valor.textContent = v.length ? fmt(v[v.length - 1]) : "—";
      const pts = v.map((y, j) => `${(j / (N - 1)) * 100},${26 - (y / max) * 24}`).join(" ");
      tiles[i].linha.innerHTML = v.length > 1 ? `<svg viewBox="0 0 100 28" preserveAspectRatio="none" aria-hidden="true"><polyline points="${pts}" fill="none" stroke="${cor}" stroke-width="1.6" vector-effect="non-scaling-stroke" stroke-linejoin="round"/></svg>` : "";
    });
  };
  const ler = async () => {
    try {
      const todas = (await api("/api/stats")).stats || {};
      const rodando = lista.map((u) => todas[u]).filter(Boolean);
      if (rodando.length) {
        for (const k of Object.keys(serie)) { serie[k].push(rodando.reduce((n, x) => n + (Number(x[k]) || 0), 0)); if (serie[k].length > N) serie[k].shift(); }
        desenha();
      }
    } catch (e) { /* the next reading tries again */ }
  };
  clearInterval(S.chartTimer);
  S.chartTimer = setInterval(ler, 3000);
  ler();
  return h("div", { class: "chart-row" }, ...tiles.map((x) => x.el));
}

// Open the Records page on a log source (an app's unit, "qh-store", "system" or "ctr:<container>").
function abrirRegistros(fonte) { S.logTab = "logs"; S.logSrc = fonte; S.logMounted = null; setView("logs"); }

function closeConsole() {
  if (S.termWs) { try { S.termWs.close(); } catch (e) { /* already gone */ } S.termWs = null; }
  clearTimeout(S.termTimer);
}

// -- Storage: the disk at a glance (images, volumes, containers) ------------------------------------------------

S.st = { tab: "imgActive", q: "", chart: "images", loaded: false };

function abrirArmazenamento(tab) { S.st.tab = tab; setView("storage"); }

// -- wiring -----------------------------------------------------------------

$("search").addEventListener("input", (e) => { S.search = e.target.value; renderGrid(); });
$("tab-apps").addEventListener("click", () => setView("apps"));
$("tab-store").addEventListener("click", () => setView("store"));
$("tab-metrics").addEventListener("click", () => setView("metrics"));
$("tab-news").addEventListener("click", () => setView("news"));
$("tab-logs").addEventListener("click", () => setView("logs"));
$("tab-storage").addEventListener("click", () => setView("storage"));
$("tab-sandboxes").addEventListener("click", () => setView("sandboxes"));
$("lang").addEventListener("click", async () => {
  const nova = S.lang === "pt" ? "en" : "pt";
  try { await carregaLingua(nova); } catch (e) { return; }      // offline: the page stays in the language it has
  S.lang = nova;
  localStorage.setItem("qh-lang", S.lang);
  document.cookie = `qh-lang=${S.lang}; path=/; max-age=31536000; SameSite=Lax`;
  renderChrome();
  load();
});
$("p-close").addEventListener("click", () => $("panel").close());
$("c-close").addEventListener("click", () => $("custom").close());
$("panel").addEventListener("close", () => { closeLogs(); renderLogsPage(); });
$("files-btn").addEventListener("click", () => openFiles(""));
$("lw-close").addEventListener("click", () => $("logwin").close());
$("logwin").addEventListener("close", () => { closeLogs(); fill($("lw-body")); });      // the stream ends with the window
$("files-page").addEventListener("dragover", (ev) => {
  if (![...((ev.dataTransfer || {}).types || [])].includes("Files")) return;          // a move inside the list is not an upload
  ev.preventDefault(); $("files-page").classList.add("drop");
});
$("files-page").addEventListener("dragleave", () => $("files-page").classList.remove("drop"));
$("files-page").addEventListener("drop", (ev) => {
  ev.preventDefault();
  $("files-page").classList.remove("drop");
  uploadFiles([...((ev.dataTransfer || {}).files || [])]);
});
$("settings-btn").addEventListener("click", openSettings);
$("more-btn").addEventListener("click", toggleMore);
document.addEventListener("click", (ev) => { if (!ev.target.closest("#more-btn, #more-menu")) closeMore(); });
document.addEventListener("keydown", (ev) => { if (ev.key === "Escape") closeMore(); });
$("backups-btn").addEventListener("click", openBackups);
$("b-close").addEventListener("click", () => $("bulk").close());
$("i-close").addEventListener("click", () => $("install").close());
// A click on the dim area around a window closes it, as a click on the ✕ does. Not the code editor (an edit could be lost), and only when
// the press and the release were both out there, so selecting text and letting go outside does not close it.
for (const id of ["panel", "install", "bulk", "logwin"]) {
  const d = $(id);
  const fora = (ev) => { const r = d.getBoundingClientRect(); return ev.target === d && (ev.clientX < r.left || ev.clientX > r.right || ev.clientY < r.top || ev.clientY > r.bottom); };
  let apertou = false;
  d.addEventListener("mousedown", (ev) => { apertou = fora(ev); });
  d.addEventListener("click", (ev) => { if (apertou && fora(ev)) d.close(); apertou = false; });
}
// In the customization sheet, a click in the empty part of a text field, after its text, puts the caret at the end of the text, wherever
// across the field's height it landed (the top and bottom edges used to send it to the start or to the end, depending on where). A click on
// the text itself puts the caret there, as usual, and a selection (a drag, a double click) is left alone.
let medidor = null;
function fimDoTexto(i) {          // the x, on the page, where the text of a field ends
  const c = getComputedStyle(i);
  medidor = medidor || document.createElement("canvas").getContext("2d");
  medidor.font = c.font || `${c.fontSize} ${c.fontFamily}`;
  const r = i.getBoundingClientRect();
  return r.left + (parseFloat(c.borderLeftWidth) || 0) + (parseFloat(c.paddingLeft) || 0) - (i.scrollLeft || 0) + medidor.measureText(i.value).width;
}
$("custom").addEventListener("mouseup", (ev) => {
  const i = ev.target;
  if (!i || i.tagName !== "INPUT" || !["text", "search", "password"].includes(i.type) || i.selectionStart !== i.selectionEnd) return;
  if (ev.clientX > fimDoTexto(i)) i.setSelectionRange(i.value.length, i.value.length);
});
$("lb-close").addEventListener("click", () => $("lightbox").close());
$("lb-prev").addEventListener("click", () => lightboxGo(-1));
$("lb-next").addEventListener("click", () => lightboxGo(1));
$("lightbox").addEventListener("click", (ev) => { if (ev.target === $("lightbox")) $("lightbox").close(); });   // the empty space around the image
$("lightbox").addEventListener("keydown", (ev) => {
  if (ev.key === "ArrowLeft") { ev.preventDefault(); lightboxGo(-1); }
  else if (ev.key === "ArrowRight") { ev.preventDefault(); lightboxGo(1); }
});
$("i-bg").addEventListener("click", () => $("install").close());
$("recheck").addEventListener("click", () => loadUpdates(true));
renderChrome();
load();
setInterval(pollStats, 10000);

// The host in one line, at the top: load over the CPUs, memory used, hottest sensor, uptime.
// A few file reads on the server; a field the host does not report is simply left out.
const duracao = (seg) => (seg >= 86400 ? `${Math.floor(seg / 86400)} d` : seg >= 3600 ? `${Math.floor(seg / 3600)} h` : `${Math.max(1, Math.floor(seg / 60))} min`);
function hostLine(h) {
  const gb = (b) => (b / 2 ** 30).toFixed(1);
  const up = h.uptime === null ? null : duracao(h.uptime);
  const partes = [
    h.load === null ? null : `${t("hostCpu")} ${Math.round((h.load / h.cpus) * 100)}%`,
    h.mem ? `${t("hostMem")} ${gb(h.mem.used)}/${gb(h.mem.total)} GB` : null,
    h.temp === null ? null : `${h.temp} °C`,
    up ? `${t("hostUp")} ${up}` : null,
  ].filter(Boolean);
  return partes.join(" · ");
}

// -- service widgets -------------------------------------------------------------------------
// Numbers from inside an app (photos in Immich, blocked queries in AdGuard...), read by the server with a
// key typed here and kept there. The tile shows the first two; the panel shows them all.
const compacto = (n) => (n === null || n === undefined ? "—" : Math.abs(n) >= 1e6 ? `${(n / 1e6).toFixed(1)}M` : Math.abs(n) >= 1e4 ? `${Math.round(n / 1e3)}k`
  : Math.abs(n) >= 1e3 ? `${(n / 1e3).toFixed(1)}k` : String(n));
const valorSvc = (x) => (x.kind === "bytes" ? bytes(x.value || 0) : x.kind === "ms" ? `${x.value} ms` : x.kind === "pct" ? `${x.value}%` : compacto(x.value));

function svcLine(a) {
  const ws = (S.svc || {})[a.id] || [];
  const com = ws.find((w) => w.fields && w.fields.length);
  const erro = ws.find((w) => w.error);
  if (!com) return erro ? h("p", { class: "svc-line muted", title: erro.error }, icone("alert")) : null;
  return h("p", { class: "svc-line" }, ...com.fields.slice(0, 2).flatMap((x, i) => [i ? " · " : null,
    h("span", { class: x.level ? `lv-${x.level}` : null }, h("strong", {}, valorSvc(x)), ` ${t("svcField")[x.key] || x.key}`)]).filter(Boolean));
}

function renderSvc(a) {
  const ws = (S.svc || {})[a.id] || [];
  $("p-svc").hidden = !a.installed || !ws.length;
  fill($("p-svc"), ws.length ? h("h3", {}, t("svcTitle")) : null, ...ws.map((w) => h("div", { class: "svc-block" },
    h("div", { class: "svc-head" }, h("strong", {}, t("svcNames")[w.type] || w.type),
      h("button", { type: "button", class: "ghost", onclick: () => svcForm(a, w) }, t("svcSetup"))),
    w.fields ? h("div", { class: "svc-stats" }, ...w.fields.map((x) => h("div", { class: `svc-stat${x.level ? ` lv-${x.level}` : ""}` },
      h("span", { class: "svc-val" }, valorSvc(x)), h("span", { class: "svc-lbl" }, t("svcField")[x.key] || x.key))))
      : w.error ? h("p", { class: "note" }, w.error)
      : h("p", { class: "muted" }, w.url ? t("svcConnect") : t("svcNoUrl")))));
}

function svcForm(a, w) {
  const rotulo = { key: t("svcKey"), user: t("svcUser"), password: t("svcPassword"), slug: t("svcSlug") };
  const campos = w.auth.map((k) => [k, h("input", { type: k === "key" || k === "password" ? "password" : "text", autocomplete: "off",
    placeholder: w.configured && (k === "key" || k === "password") ? t("svcKeyKept") : "", "aria-label": rotulo[k] })]);
  const url = h("input", { type: "text", autocomplete: "off", placeholder: "https://…", "aria-label": t("svcUrl") });
  const aviso = h("p", { class: "muted" });
  const enviar = async (valores) => {
    try { S.svc = (await api("/api/svc/config", { app: a.id, slot: w.slot, values: valores })).apps; renderSvc(a); renderGrid(); $("p-section").hidden = true; }
    catch (e) { aviso.textContent = String(e.message); }
  };
  section(h("h3", {}, `${t("svcSetup")} · ${t("svcNames")[w.type] || w.type}`),
    h("p", { class: "help" }, t("svcHelp")[w.type] || ""),
    ...campos.map(([k, el]) => h("label", { class: "field" }, rotulo[k], el)),
    h("label", { class: "field" }, t("svcUrl"), url),
    h("p", { class: "help" }, t("svcSecure")),
    h("div", { class: "row" },
      h("button", { type: "button", onclick: () => enviar({ ...Object.fromEntries(campos.map(([k, el]) => [k, el.value])), ...(url.value.trim() ? { url: url.value } : {}) }) }, t("svcSave")),
      w.configured ? h("button", { type: "button", class: "danger", onclick: () => enviar({ clear: true }) }, t("svcForget")) : null),
    aviso);
}

async function pollSvc() {
  if (document.hidden || !S.apps.some((a) => a.installed)) return;
  try {
    S.svc = (await api("/api/svc")).apps;
    if (S.view === "apps") renderGrid();
    const a = S.current && current();
    if (a && $("panel").open) renderSvc(a);
  } catch (e) { /* next turn */ }
}

// -- appearance -----------------------------------------------------------------------------
// Theme, accent, card style, density and a background image: kept on the server (/api/ui), applied as
// data attributes on <html> and CSS variables, so the stylesheet does all the drawing.
const ACCENT_SWATCH = { blue: "#2b59ff", orange: "#c2410c", green: "#15803d", teal: "#0f766e", purple: "#7e22ce", pink: "#be185d", red: "#b91c1c", slate: "#334155" };

const ACCENT_SWATCH_DARK = { blue: "#7b9bff", orange: "#fb923c", green: "#4ade80", teal: "#2dd4bf", purple: "#c084fc", pink: "#f472b6", red: "#f87171", slate: "#cbd5e1" };
// The swatches show the colour the accent really takes in the theme in use (lighter on the dark ones).
function repaintSwatches() {
  const tema = document.documentElement.getAttribute("data-theme");
  const escuro = tema === "dark" || tema === "petroleo" || (tema === "system" && window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches);
  for (const b of document.querySelectorAll(".swatch[data-k]")) b.style.background = (escuro ? ACCENT_SWATCH_DARK : ACCENT_SWATCH)[b.getAttribute("data-k")];
}

function applyUi(u) {
  S.ui = u;
  const raiz = document.documentElement;
  raiz.setAttribute("data-theme", u.theme);
  raiz.setAttribute("data-accent", u.accent);
  if (document.querySelectorAll) repaintSwatches();
  raiz.setAttribute("data-card", u.card);
  raiz.setAttribute("data-density", u.density);
  raiz.setAttribute("data-isize", u.icon_size || "medium");
  raiz.setAttribute("data-depth", u.depth || "flat");
  document.body.classList.toggle("has-bg", !!u.background);
  const st = document.body.style;
  if (st.setProperty) {
    if (u.background) st.setProperty("--bg-img", `url("/ui/background?v=${u.bg_version}")`);
    st.setProperty("--bg-blur", `${u.bg_blur}px`);
    st.setProperty("--bg-dim", String(u.bg_dim / 100));
  }
}

async function loadUi() {
  try { applyUi(await api("/api/ui")); } catch (e) { /* the defaults in the stylesheet */ }
}

// -- Files: a file manager for the folders of the apps --------------------------------------------
// The path is "app/volume/sub/dir" (or "@NAME" for a folder of the person's own). The server lists, previews, streams
// downloads and uploads, and makes the changes; it refuses anything outside those folders and any link. Selection,
// copy/cut/paste, rename, new folder and delete (asked twice) happen here; a drop of files uploads them.
S.fsel = new Set();
S.fclip = null;          // {mode: "copy"|"move", paths: [...]}

S.fview = localStorage.getItem("qh-fview") === "grid" ? "grid" : "list";

// Writable below the volume level: "app/volume/..." or "@NAME/...", not in the list of apps or of one app's volumes.
const FS_RO = ["@systemd", "@env"];                      // the units and the .env files: to look at, not to change
const fsCanWrite = (partes) => !FS_RO.includes(partes[0]) && (partes.length >= 2 || (partes.length === 1 && partes[0].startsWith("@")));

// Files sent one after the other into the folder on screen; a name already there is kept, the new one gets (1).
async function uploadFiles(arquivos, path = S.fpath) {
  const partes = (path || "").split("/").filter(Boolean);
  if (!arquivos.length || !fsCanWrite(partes)) return;
  let feitos = 0;
  for (const [i, f] of arquivos.entries()) {
    $("f-state").textContent = t("fSending")(i + 1, arquivos.length, f.name);
    const lim = S.flimits;
    if (lim && f.size > lim.upload_max) { $("f-state").textContent = ""; return renderFiles(path, `${f.name}: ${t("fTooBig")(bytes(lim.upload_max))}`); }
    if (lim && lim.free !== null && lim.free !== undefined && f.size > lim.free) { $("f-state").textContent = ""; return renderFiles(path, `${f.name}: ${t("fNoSpace")}`); }
    try {
      const r = await fetch(`/api/files/upload?path=${encodeURIComponent(path)}&name=${encodeURIComponent(f.name)}`,
        { method: "POST", headers: { "X-QH-Store": "1" }, body: f });
      if (!r.ok) {
        const msg = ((await r.json().catch(() => ({}))).error) || r.status;
        throw new Error(r.status === 413 ? t("fTooBig")(bytes((lim || {}).upload_max || 0)) : r.status === 507 ? t("fNoSpace") : msg);
      }
      feitos += 1;
    } catch (e) { $("f-state").textContent = `${f.name}: ${e.message}`; return renderFiles(path, `${f.name}: ${e.message}`); }
  }
  $("f-state").textContent = "";
  await renderFiles(path, t("fSent")(feitos));
}

// -- Quick Launch ---------------------------------------------------------------------------
// Start typing anywhere and a search opens over the page: the installed apps first, then the store's.
// Enter takes the highlighted one (open the app, or its page when it is not installed); the last line
// searches the web. No shortcut to learn: any letter starts it, and "/" opens it empty.
const QL = { sel: 0, itens: [] };

function qlResults(q) {
  const termo = q.trim().toLowerCase();
  if (!termo) return [];
  const casa = (a) => `${a.name} ${a.id}`.toLowerCase();
  const nota = (a) => (casa(a).startsWith(termo) ? 0 : casa(a).includes(termo) ? 1 : 2);
  const achados = S.apps.filter((a) => (!a.instance_of || a.installed) && matches(a, termo))      // an instance that is not installed is not in the store either
    .sort((x, y) => (y.installed - x.installed) || (nota(x) - nota(y)) || x.name.localeCompare(y.name));
  return achados.slice(0, 8).map((a) => {
    const url = a.installed ? openUrl(a) : null;
    return { app: a, rotulo: a.installed ? (url ? t("qlOpen") : t("qlManage")) : t("qlStore"),
      ir: () => { if (url) window.open(url, "_blank", "noopener"); else { if (!a.installed) setView("store"); openPanel(a.id); } } };
  }).concat([{ web: true, rotulo: t("qlWeb")(q.trim()),
    ir: () => window.open(`https://duckduckgo.com/?q=${encodeURIComponent(q.trim())}`, "_blank", "noopener") }]);
}

function qlRender() {
  const campo = $("ql-input");
  QL.itens = qlResults(campo.value);
  QL.sel = Math.min(QL.sel, Math.max(0, QL.itens.length - 1));
  const lista = QL.itens.map((it, i) => h("li", { role: "option", "aria-selected": String(i === QL.sel), class: it.web ? "ql-web" : null,
    onclick: () => { $("ql").close(); if (it.app) touchRecent(it.app.id); it.ir(); } },
    it.web ? h("span", { class: "ico sm ql-g", "aria-hidden": "true" }, "↗")
      : iconPlate(it.app, "xs"),
    h("span", { class: "ql-name" }, it.web ? it.rotulo : it.app.name,
      it.web ? null : h("small", {}, plain(it.app.description[S.lang] || it.app.description.en))),
    it.web ? null : h("span", { class: "ql-act" }, it.rotulo)));
  fill($("ql-list"), ...(QL.itens.length > 1 || !campo.value.trim() ? lista : [h("li", { class: "ql-none" }, t("qlNone")), ...lista]));
}

function quickLaunch(inicial = "") {
  const campo = $("ql-input");
  campo.placeholder = t("qlPlaceholder");
  campo.value = inicial;
  QL.sel = 0;
  qlRender();
  if (!$("ql").open) $("ql").showModal();
  campo.focus();
}

$("ql-input").addEventListener("input", () => { QL.sel = 0; qlRender(); });
$("ql-input").addEventListener("keydown", (ev) => {
  if (ev.key === "ArrowDown" || ev.key === "ArrowUp") {
    ev.preventDefault();
    QL.sel = (QL.sel + (ev.key === "ArrowDown" ? 1 : -1) + QL.itens.length) % Math.max(1, QL.itens.length);
    qlRender();
  } else if (ev.key === "Enter") {
    ev.preventDefault();
    const it = QL.itens[QL.sel];
    if (it) { $("ql").close(); it.ir(); }
  }
});
document.addEventListener("keydown", (ev) => {
  if ((ev.ctrlKey || ev.metaKey) && !ev.altKey && String(ev.key).toLowerCase() === "k") {   // Ctrl+K: the search of the page, or the launcher
    if ([...document.querySelectorAll("dialog")].some((d) => d.open)) return;
    ev.preventDefault();
    if (S.view === "store" && !$("search-box").hidden) { $("search").focus(); $("search").select(); } else quickLaunch("");
    return;
  }
  if (ev.ctrlKey || ev.metaKey || ev.altKey || ev.defaultPrevented) return;
  const alvo = ev.target || {};
  if (/^(INPUT|TEXTAREA|SELECT)$/.test(alvo.tagName || "") || alvo.isContentEditable) return;
  if ([...document.querySelectorAll("dialog")].some((d) => d.open)) return;
  if (ev.key === "/") { ev.preventDefault(); quickLaunch(""); }
  else if (ev.key.length === 1 && /\S/.test(ev.key)) { ev.preventDefault(); quickLaunch(ev.key); }
});

const bytes = (n) => n >= 2 ** 40 ? `${(n / 2 ** 40).toFixed(1)} TB` : n >= 2 ** 30 ? `${(n / 2 ** 30).toFixed(1)} GB`
  : n >= 2 ** 20 ? `${(n / 2 ** 20).toFixed(1)} MB` : `${Math.max(0, Math.round(n / 1024))} KB`;

// Server numbers for the home tiles; the rates need two readings, so the second comes soon after the first.
async function pollPerf() {
  if (document.hidden || streamVivo() || (S.view !== "apps" && S.view !== "metrics")) return;
  try { aplicaHost(await api("/api/host")); } catch (e) { /* next turn */ }
}
function aplicaHost(dados) {
  if (S.view !== "apps" && S.view !== "metrics") return;
  S.hostData = dados;
  cacheGuardar("host", S.hostData);
  pushHist(S.hostData);
  pushMetricas(S.hostData);
  if (S.view === "metrics") renderMetrics();
}

// Something happened in Podman (the `containers` number moved): the lists are asked again, at most every 5 s.
let esperaEvento = null;
function aplicaEventos(v) {
  const antes = S.eventos;
  S.eventos = v;
  if (antes === undefined || antes === v || esperaEvento) return;
  esperaEvento = setTimeout(async () => {
    esperaEvento = null;
    S.eventoEm = Date.now();
    try {
      await load({ deEvento: true });
      if (S.view === "storage") await loadStorage();
    } catch (e) { /* the next event, or the next action */ }
  }, Math.max(0, 5000 - (Date.now() - (S.eventoEm || 0))));
}

// One Server-Sent Events connection (/api/stream) carries the host numbers, the running job, what changed in Podman and the per-app
// numbers, in place of the polling loops. The polls above stay as the fallback: they skip a turn only while the stream has spoken in the last 15 s, so a proxy
// that holds the stream back, or a browser without EventSource, changes nothing but the number of requests.
function streamVivo() { return Date.now() - (S.streamAt || 0) < 15000; }
function abreStream() {
  if (S.stream || document.hidden || typeof EventSource === "undefined") return;
  const es = new EventSource("/api/stream");
  S.stream = es;
  const ouve = (nome, fn) => es.addEventListener(nome, (ev) => {
    S.streamAt = Date.now();
    try { fn(JSON.parse(ev.data)); } catch (e) { /* a broken message: the next one */ }
  });
  ouve("host", aplicaHost);
  ouve("jobs", (d) => aplicaJob(d.job));
  ouve("containers", (d) => aplicaEventos(d.v));
  ouve("stats", (d) => aplicaStats(d.stats));
  es.onerror = () => { if (es.readyState === EventSource.CLOSED) { S.stream = null; S.streamAt = 0; } };   // refused (a login to redo, say): the polls go on; an open one the browser reconnects by itself
}
function fechaStream() {
  if (S.stream) S.stream.close();
  S.stream = null; S.streamAt = 0;
}
document.addEventListener("visibilitychange", () => { if (document.hidden) fechaStream(); else abreStream(); });

// The navigation starts open and folds to icons; the choice is kept.
document.body.dataset.nav = localStorage.getItem("qh-nav") === "collapsed" ? "collapsed" : "open";
$("nav-toggle").addEventListener("click", () => {
  document.body.dataset.nav = document.body.dataset.nav === "collapsed" ? "open" : "collapsed";
  localStorage.setItem("qh-nav", document.body.dataset.nav);
  renderChrome();
});
loadUi();
setTimeout(pollMonitor, 3000);
setTimeout(pollSvc, 2000);
setInterval(pollSvc, 60000);
setInterval(pollMonitor, 60000);
pollJobs();
setInterval(pollJobs, 2000);
pollPerf().then(() => setTimeout(pollPerf, 1200));
setInterval(pollPerf, 5000);
abreStream();

async function pollHost() {
  try { $("host").textContent = hostLine(await api("/api/host")); } catch (e) { /* the line just stays */ }
}
pollHost();
setInterval(pollHost, 30000);
pollWidgets();
setInterval(pollWidgets, 30000);

// The last session's answers, once everything above is defined (the first paint uses all of it).
restaurar();
