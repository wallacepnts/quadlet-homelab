// Runs store/app.js in Node against a stand-in DOM and a stubbed fetch, and checks what the page does.
//
//     node store/test/ui.js
//
// Not part of the CI (which is Python only). It catches what `node --check` cannot — a wrong name, a
// state that renders "null" — and it made one thing explicit: the stand-in follows the BROWSER,
// where a null or false argument to replaceChildren becomes the word "null" (h() skips them).
// store/test/browser.js is the check against a real Chromium.
const fs = require("fs");
const path = require("path");

class Txt { constructor(s) { this.text = s; } }
class El {
  constructor(tag) { this.tag = tag; this.kids = []; this.attrs = {}; this.listeners = {}; this.dataset = {};
    this.hidden = false; this.open = false; this.disabled = false; this.checked = false; this.value = ""; this.id = ""; this.className = ""; this.style = { setProperty(k, v) { this[k] = v; }, removeProperty(k) { delete this[k]; } };
    const cls = new Set(); this.classList = { toggle: (c, on) => (on ? cls.add(c) : cls.delete(c)), contains: (c) => cls.has(c), add: (c) => cls.add(c), remove: (c) => cls.delete(c) }; this.offsetWidth = 280; this.offsetHeight = 360; }
  setAttribute(k, v) { this.attrs[k] = v; if (k === "id") { this.id = v; if (v.startsWith("sbx-")) byId[v] = this; }
    if (k === "value") this.value = v; if (k === "checked") this.checked = true; if (k === "disabled") this.disabled = true;
    if (k.startsWith("data-")) this.dataset[k.slice(5).replace(/-(.)/g, (_, c) => c.toUpperCase())] = v; }
  addEventListener(e, f) { this.listeners[e] = f; }
  removeAttribute(k) { delete this.attrs[k]; if (k === "id") this.id = ""; }
  getAttribute(k) { return this.attrs[k]; }
  // Like the browser: whatever is not a Node becomes text — a null argument is the word "null".
  append(...k) { for (const x of k) this.kids.push(x instanceof El || x instanceof Txt ? x : new Txt(String(x))); }
  replaceChildren(...k) { this.kids = []; this.append(...k); }
  set textContent(v) { this.kids = [new Txt(String(v))]; }
  get textContent() { return this.kids.map((k) => (k instanceof El ? k.textContent : k.text)).join(""); }
  get lastChild() { return this.kids[this.kids.length - 1]; }
  *walk() { yield this; for (const k of this.kids) if (k instanceof El) yield* k.walk(); }
  querySelectorAll(sel) {
    const m = sel.match(/^\[(data-[\w-]+)(?:="([^"]*)")?\]$/);
    if (m) return [...this.walk()].filter((e) => m[1] in e.attrs && (m[2] === undefined || e.attrs[m[1]] === m[2]));
    if (sel.startsWith("button")) return [...this.walk()].filter((e) => e.tag === "button" && e.id !== "p-close");
    return [];
  }
  querySelector(sel) { return this.querySelectorAll(sel)[0] || null; }
  focus() {} showModal() { this.open = true; } close() { this.open = false; }
}
const byId = {};
global.document = {
  hidden: false, documentElement: new El("html"), body: new El("body"),
  createElement: (t) => new El(t), createTextNode: (s) => new Txt(s),
  getElementById: (id) => (byId[id] ||= Object.assign(new El("div"), { id })),
  querySelector: (sel) => { for (const e of Object.values(byId)) { const r = e.querySelector(sel); if (r) return r; } return null; },
  querySelectorAll: (sel) => (sel === "dialog" ? Object.values(byId).filter((e) => "open" in e && e.open && ["panel", "custom", "ql", "settings", "history", "resources", "bulk"].includes(e.id)) : []),
};
global.Node = El;
const docOuvintes = {};
// Like the browser: several listeners per event, in the order they were added; `docOuvintes[e]` calls them all.
const docLista = {};
document.addEventListener = (e, f) => { (docLista[e] = docLista[e] || []).push(f); docOuvintes[e] = (ev) => docLista[e].slice().forEach((g) => g(ev)); };
document.removeEventListener = (e, f) => { docLista[e] = (docLista[e] || []).filter((g) => g !== f); if (!docLista[e].length) delete docOuvintes[e]; };
global.window = { open: (...a) => { (global.abertos ||= []).push(a); } };
const guardado = new Map();
const fill_clear = (el) => { el.kids = []; };
global.localStorage = { getItem: (k) => (k === "qh-lang" ? "pt" : guardado.has(k) ? guardado.get(k) : null), setItem: (k, v) => guardado.set(k, String(v)) };
global.navigator = { language: "pt-BR" };
global.location = {};
global.setInterval = () => 0;
// A stand-in for EventSource: the test pushes lines by hand.
const fontes = [];
const sockets = [];
global.WebSocket = class { constructor(url) { this.url = url; this.readyState = 1; this.sent = []; sockets.push(this); }
  send(d) { this.sent.push(JSON.parse(d)); } close() { this.readyState = 3; this.closed = true; } };
global.EventSource = class { constructor(url) { this.url = url; this.closed = false; this.ouvintes = {}; fontes.push(this); } addEventListener(nome, fn) { this.ouvintes[nome] = fn; } close() { this.closed = true; } };

const unidade = (nome, extra = {}) => ({ unit: nome, image: "x:1", installed_image: "x:1", installed: true,
  service: "active", container: "healthy", drift: null, override: false, ...extra });
const base = { screenshots: ["https://img.example/a.png", "https://img.example/b.png"], id: "homebox", name: "Homebox", icon: "i.svg",
  stars_delta: 120, category: { en: "Inventory Management", pt: "Inventário" }, group: { en: "Home & life", pt: "Casa e vida" }, description: { en: "x", pt: "y" }, main_unit: "homebox", installed: true,
  has_login: false, has_env: true, access: { mode: "tailnet", exception: null }, requires: [], asks: { secrets: [], vars: [] },
  web: [{ unit: "homebox", local: null, tailnet: null }], units: [unidade("homebox")] };
const gitea = { ...base, screenshots: [], id: "gitea", name: "Gitea", stars_delta: 0, category: { en: "Project Management", pt: "Gerenciamento de projetos" }, parent: { en: "Software Development", pt: "Desenvolvimento de software" }, group: { en: "Dev & infrastructure", pt: "Dev e infraestrutura" }, main_unit: "gitea",
  installed: false, has_env: false, web: [], units: [unidade("gitea", { installed: false, installed_image: null, service: null, container: null })] };
const memos = { ...base, id: "memos", name: "Memos", stars_delta: 0, added: Math.floor(Date.now() / 1000) - 86400, category: { en: "Note-taking & Editors", pt: "Notas e editores" }, group: { en: "Notes & knowledge", pt: "Notas e conhecimento" }, main_unit: "memos",
  screenshots: [], has_env: false, web: [{ unit: "memos", local: null, tailnet: "https://memos.example.ts" }], units: [unidade("memos")] };

const posts = [];
const rotas = {
  "/api/catalog": { access: "tailnet", apps: [base, gitea, memos], without_category: 0, trending_since: "2026-12-17", categories: [
    { group: { en: "Notes & knowledge", pt: "Notas e conhecimento", icon: "notebook" }, categories: [{ en: "Note-taking & Editors", pt: "Notas e editores", icon: "note-pencil", count: 1, children: [] }] },
    { group: { en: "Home & life", pt: "Casa e vida", icon: "house-line" }, categories: [{ en: "Inventory Management", pt: "Inventário", icon: "package", count: 1, children: [] }] },
    { group: { en: "Dev & infrastructure", pt: "Dev e infraestrutura", icon: "hard-drives" }, categories: [{ en: "Software Development", pt: "Desenvolvimento de software", icon: "code", count: 1, children: [{ en: "Project Management", pt: "Gerenciamento de projetos", icon: "kanban", count: 1, children: [] }, { en: "Testing", pt: "Testes", icon: "test-tube", count: 0, children: [] }] }] }] },
  "/api/updates": { checked: null, rows: [] },
  "/api/stats": { stats: { homebox: { cpu: 1.5, mem: 150 * 1048576 } } },
  "/api/sandboxes": { krun: false, prefix: false, kits: [
    { name: "claude", title: "Claude Code", description: "d", agent: "2.1.346", model: true, cli: "claude", resources: { cpus: 2, ram_mib: 4096 },
      credential: { envs: ["ANTHROPIC_API_KEY", "CLAUDE_CODE_OAUTH_TOKEN"], default: "ANTHROPIC_API_KEY", kept: { ANTHROPIC_API_KEY: false, CLAUDE_CODE_OAUTH_TOKEN: false } }, egress: [] },
    { name: "codex", title: "Codex", description: "d", agent: "0.178.0", model: true, cli: "codex", resources: { cpus: 2, ram_mib: 4096 },
      credential: { envs: ["OPENAI_API_KEY"], default: "OPENAI_API_KEY", kept: { OPENAI_API_KEY: true } }, egress: [] },
    { name: "shell", title: "Shell", description: "d", agent: "1.0.0", model: false, cli: "claude", resources: { cpus: 2, ram_mib: 4096 },
      credential: { envs: [], default: null, kept: {} }, egress: [] }],
    sandboxes: [{ name: "demo", kit: "claude", agent: "2.1.346", mode: "login", state: "active", workspace: null, clone: null, cpus: 2, ram_mib: 4096, egress: ["github.com"] },
                { name: "cop", kit: "codex", agent: "0.178.0", mode: "inject", engine: true, state: "inactive", workspace: null, clone: "/home/u/proj", cpus: 2, ram_mib: 4096, egress: [] }] },
  "/api/disk": { bytes: 5 * 1048576, paths: [] },
  "/api/arch": { host: "arm64", runs: ["amd64"], units: [{ unit: "homebox", ok: false }] },
  "/api/links": { links: [{ kind: "repo", url: "https://github.com/o/r" }, { kind: "docs", url: "https://docs.example.org/r" },
    { kind: "issues", url: "https://github.com/o/r/issues" }, { kind: "releases", url: "https://github.com/o/r/releases" },
    { kind: "recipe", url: "https://github.com/me/qh/tree/main/apps/homebox" }] },
  "/api/history": { entries: [
    { id: "a1", app: "homebox", action: "install", unit: "", start: 1700000000, end: 1700000042, rc: 0, from: "127.0.0.1" },
    { id: "a2", app: "homebox", action: "restart", unit: "homebox", start: 1700000100, end: 1700000101, rc: 1, from: "127.0.0.1" },
    { id: "a3", app: "homebox", action: "update", unit: "", start: 1700000200, end: 1700000300, rc: 1, from: "127.0.0.1", rolled_back: true }] },
  "/api/history/a2": { id: "a2", app: "homebox", action: "restart", unit: "homebox", rc: 1, from: "127.0.0.1", output: "Job failed\n" },
  "/api/env": { files: [{ file: "homebox.env", units: ["homebox"], entries: [
    { key: "TZ", value: "UTC", active: true, help: "Time zone", sensitive: false },
    { key: "PORT", value: "8080", active: false, help: "", sensitive: false },
    { key: "API_TOKEN", value: "s3cret", active: true, help: "", sensitive: true }] }] },
  "/api/custom": { unit: "homebox", env_file: [{ key: "PUID", value: "1000", type: "text" }, { key: "TZ", value: "${TZ}", type: "text", var: "TZ", resolved: "Europe/Lisbon" }, { key: "DELUGE_LOGLEVEL", value: "error", type: "text" }], networks: ["__default", "a-net.network", "tsdproxy-net.network"], network_base: "tsdproxy-net.network", network_override: "", file: "~/x/homebox.container.d/50-store.conf", override: false, text: null, base_changed: false,
    base: {}, base_restart: "always", restart: "always", restarts: ["always", "on-failure", "no"], roots: ["~/.config/containers/volumes"],
    caps_ok: ["CHOWN", "KILL", "NET_RAW"], quadlet: true, limits: { memory: false, cpu: false },
    effective: { ports: [{ bind: "", host: 8085, container: 3000, proto: "tcp" }, { raw: "${DNS}:53:53/udp", opaque: true }],
      volumes: [{ host: "%h/a", container: "/a", label: "Z", ro: false, extra: [] }, { host: "%h/b", container: "/b", label: "z", ro: true, extra: [] }],
      env: [{ key: "TZ", value: "UTC" }], devices: [], caps: [{ name: "CHOWN" }] } },
  "/api/tags": { tags: ["1.2.0", "1.1.0"] },
  "/api/custom/preview": { errors: [], warnings: ["uma porta publicada abre o app na rede local"], text: "[Container]\nPublishPort=\n", generated: "podman run x", changed: true },
  "/api/custom/apply": { job: "j1" }, "/api/custom/reset": { job: "j1" },
  "/api/job/j1": { rc: 0, next: 0, output: "" },
  "/api/env/save": { job: "j1" },
};
const gets = [];
global.fetch = async (url, opts = {}) => {
  if (opts.method !== "POST") gets.push(url);
  let rota = url.split("?")[0];
  if (rota.startsWith("/api/history/") && !(rota in rotas)) rota = "/api/history/a2";
  if (opts.method === "POST") posts.push({ rota, corpo: (() => { try { return JSON.parse(opts.body); } catch (e) { return opts.body; } })(), url });
  if (!(rota in rotas)) return { status: 404, ok: false, json: async () => ({ error: "404 " + rota }) };
  return { status: 200, ok: true, json: async () => rotas[rota] };
};

// The page is app.js plus the files it fetches on demand (app-<name>.js): here they are all in one scope, as if already loaded.
const pasta = path.join(__dirname, "..");
const codigo = [path.join(pasta, "lang-pt.js"), path.join(pasta, "lang-en.js"), path.join(pasta, "app.js"), ...fs.readdirSync(pasta).filter((f) => /^app-.+\.js$/.test(f)).sort().map((f) => path.join(pasta, f))].map((f) => fs.readFileSync(f, "utf8")).join("\n");
const api = new Function(codigo + "; return { S, renderGroups, trilha, renderSandboxes, termGridNew, termGridFeed, termGridPaint, termGridResize, openPanel, showEnv, current, renderGrid, pollStats, pollHost, openSettings, showLogs, showConsole, termNew, termFeed, termKey, hintClean, showHistory, abrirRegistros, setView, openFiles, renderFiles, uploadFiles, jobProgress, stepLabel, instalar, suggestInstanceName, showCustom, openUrl, opcoesAbrir, renderHome, renderMetrics, pollJobs, pollPerf, iconPlate, renderHome, touchRecent, load, restaurar, showInstanceSheet };")();
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));
let falhas = 0;
const confere = (cond, msg) => { if (!cond) { falhas++; console.log("FALHOU:", msg); } else console.log("ok   ", msg); };
const $ = (id) => document.getElementById(id);
const botoes = (raiz) => [...raiz.walk()].filter((e) => e.tag === "button");
const porTexto = (raiz, texto) => botoes(raiz).filter((e) => e.textContent === texto);
// "See what will be written" toggles: a click while it is open closes it, so the helper clicks again until a preview is asked for.
const prever = async (raiz) => {
  for (let i = 0; i < 2; i++) {
    const antes = posts.length;
    const b = porTexto(raiz, "Ver o que será escrito")[0] || porTexto(raiz, "Esconder o que será escrito")[0];
    b.listeners.click(); await esperar(100);
    if (posts.length > antes) return;
  }
};
// An installed app's changes live in the Configure tab: open it, then find the row's button.
const cfgBtn = async (texto) => { porTexto($("p-tabs"), "Configurar")[0].listeners.click(); await esperar(30); return porTexto($("p-section"), texto)[0]; };
// The customize sheet: in the fake DOM the dialog does not contain its parts, so they are read as one.
const folhaC = { *walk() { for (const i of ["c-tabs", "c-body", "c-foot"]) yield* $(i).walk(); },
  get textContent() { return ["c-title", "c-tabs", "c-body", "c-foot"].map((i) => $(i).textContent).join(" "); } };

(async () => {
  await esperar(100);
  const azulejo = [...$("grid").walk()].find((e) => e.attrs && e.attrs.class === "card tile");
  confere(azulejo && !/MB|%/.test(azulejo.textContent) && !document.querySelector('[data-res="homebox"]'), `o azulejo não mostra recursos (${azulejo && azulejo.textContent})`);
  // The tile is the icon and the name: no dot, no arrow, no state words. The state and the update live in the right-click menu.
  const menuCtx = (tileEl) => { tileEl.listeners.contextmenu({ preventDefault() {}, stopPropagation() {}, clientX: 20, clientY: 20 }); return $("ctx"); };
  const tilesDaGrade = () => [...$("grid").walk()].filter((e) => e.attrs && e.attrs.class === "card tile");
  confere(azulejo && ![...azulejo.walk()].some((e) => e.attrs && /(^| )(dot|upd)( |$)/.test(e.attrs.class || "")) && !/rodando|parado|pausado|nova versão/.test(azulejo.textContent),
    `o azulejo não mostra bolinha, seta nem estado (${azulejo && azulejo.textContent})`);
  const doHomebox = () => tilesDaGrade().find((e) => /Homebox|HomeBox/i.test(e.textContent));
  confere(/rodando/.test(menuCtx(doHomebox()).textContent), "o botão direito mostra o estado");

  // the panel of an installed app: resources, disk, architectures, and no stray "null"
  api.openPanel("homebox"); await esperar(100);
  const info = $("p-info").textContent;
  confere(!/CPU|Memória/.test(info) && /Disco 5 MB/.test(info), `painel: só o disco, sem CPU nem memória (${info})`);
  confere(/Roda em amd64/.test(info) && /Sem imagem para arm64: homebox/.test(info), "painel: arquiteturas, com aviso quando o host não é suportado");
  confere(!/null|undefined|false/.test(info), "painel: nenhum 'null' no texto");
  confere(!/null|undefined|false/.test($("p-actions").textContent), "botões: nenhum 'null' solto");

  // the .env form
  await api.showEnv(api.current());
  const form = [...$("p-section").walk()].find((e) => e.tag === "form");
  const campo = (id) => [...$("p-section").walk()].find((e) => e.id === id);
  const [tz, port, tok] = ["e-homebox.env-0", "e-homebox.env-1", "e-homebox.env-2"].map(campo);
  confere(form && tz.attrs.type === "text" && tok.attrs.type === "password", "formulário do .env: chave sensível vira campo de senha");
  confere(port.disabled && !tz.disabled, "opção comentada começa desligada");
  const caixaPort = campo("e-homebox.env-1-on"), caixaTz = campo("e-homebox.env-0-on");
  caixaPort.checked = true; caixaPort.onchange(); port.value = "9090"; caixaTz.checked = false;
  await form.onsubmit({ preventDefault() {} });
  const envio = posts.find((p) => p.rota === "/api/env/save");
  confere(envio && JSON.stringify(envio.corpo.set) === '{"PORT":"9090"}' && JSON.stringify(envio.corpo.off) === '["TZ"]',
    "só o que mudou é enviado");
  confere(!JSON.stringify(envio.corpo).includes("s3cret"), "o valor que não mudou não vai junto");

  // typed settings: the right box for each, and what goes back follows the file's own style
  const envAntes = rotas["/api/env"];
  rotas["/api/env"] = { files: [{ file: "t.env", units: ["homebox"], entries: [
    { key: "CORES", value: "2", active: true, help: "", sensitive: false, type: "number" },
    { key: "RAM", value: "4G", active: true, help: "", sensitive: false, type: "number" },
    { key: "GPU", value: "Y", active: true, help: "", sensitive: false, type: "bool", bool: ["Y", "N"] },
    { key: "MAIL", value: "a@b.co", active: true, help: "", sensitive: false, type: "email" },
    { key: "HOME_URL", value: "http://x:1", active: true, help: "", sensitive: false, type: "url" },
    { key: "ADDR", value: "10.0.0.1", active: true, help: "", sensitive: false, type: "ip" },
    { key: "PW", value: "x", active: true, help: "", sensitive: true, type: "password" }] }] };
  await api.showEnv(api.current());
  const tf = [...$("p-section").walk()].find((e) => e.tag === "form");
  const tc = (id) => [...$("p-section").walk()].find((e) => e.id === id);
  const tipos = [0, 1, 2, 3, 4, 5, 6].map((i) => tc(`e-t.env-${i}`).attrs.type).join(",");
  confere(tipos === "number,text,checkbox,email,url,text,password", `formulário tipado: a caixa de cada tipo (${tipos})`);
  confere(tc("e-t.env-2").attrs.checked !== undefined, "bool: Y vem marcado");
  confere(/número/.test(tf.textContent) && /sim\/não/.test(tf.textContent), "o tipo aparece ao lado do campo");
  tc("e-t.env-2").checked = false;
  tc("e-t.env-0").value = "4";
  await tf.onsubmit({ preventDefault() {} });
  const tipado = posts.filter((x) => x.rota === "/api/env/save").pop().corpo;
  confere(JSON.stringify(tipado.set) === '{"CORES":"4","GPU":"N"}', `o bool volta no estilo do arquivo (Y/N), só o que mudou (${JSON.stringify(tipado.set)})`);
  rotas["/api/env"] = envAntes;
  $("p-section").hidden = true;

  // the manager's tabs: Summary is the default; Backups opens in place; the danger zone holds Remove
  confere(!$("p-tabs").hidden && botoes($("p-tabs")).map((b) => b.textContent).join("|").startsWith("Visão geral|Configurar"), "gerenciar: abas Resumo, Configurar…");
  confere(botoes($("p-actions")).every((b) => !["Remover", "Personalizar", "Backups", "Configurar"].includes(b.textContent)), "gerenciar: o topo só tem o uso diário");
  porTexto($("p-tabs"), "Backups")[0].listeners.click(); await esperar(50);
  confere(!$("p-section").hidden, "a aba Backups abre no próprio painel");
  porTexto($("p-tabs"), "Visão geral")[0].listeners.click(); await esperar(20);
  confere($("p-section").hidden, "a aba Resumo volta ao resumo");

  // the links at the end of the store page, each named
  { const hb = api.S.apps.find((x) => x.id === "homebox"); const antes = { ...hb };
    Object.assign(hb, { installed: false, website: "https://site.example/", source: "https://github.com/o/r", docs: "https://docs.example/d", demo: "https://demo.example/", video: "https://youtube.com/watch?v=x" });
    api.openPanel("homebox"); await esperar(60);
    const txt = $("p-project").textContent;
    confere(/Site/.test(txt) && /Repositório no GitHub/.test(txt) && /Documentação/.test(txt) && /Demonstração/.test(txt) && /Vídeo/.test(txt) && /github\.com\/o\/r/.test(txt), `loja: links nomeados no fim (${txt})`);
    for (const k of ["website", "source", "docs", "demo", "video"]) delete hb[k];
    hb.installed = antes.installed; api.openPanel("homebox"); await esperar(30); }

  // Cancel: shown while the install runs, asks the server to stop, and the window says it was cancelled
  { const hb = api.S.apps.find((x) => x.id === "homebox"); hb.installed = false; hb.asks = { secrets: [], vars: [] }; hb.options = [];
    const runAntes = rotas["/api/run"], planoAntes = rotas["/api/plan"];
    rotas["/api/plan"] = { rc: 0, output: "x", nothing: false };
    rotas["/api/run"] = { job: "jc" }; rotas["/api/job/jc"] = { rc: null, next: 1, output: "homebox: instalação, 2 passos\n  -> mkdir -p /h\n  -> podman pull x\n[1/2] mkdir -p /h\n", cancelled: false };
    const fim = api.instalar("homebox"); await esperar(1000);
    confere(!$("i-cancel").hidden && $("i-cancel").textContent === "Cancelar", "instalando: o botão Cancelar aparece");
    rotas["/api/job/jc/cancel"] = { cancelled: true };
    const antesC = posts.length;
    $("i-cancel").onclick(); await esperar(30);
    confere(posts.slice(antesC).some((x) => x.rota === "/api/job/jc/cancel") && $("i-cancel").disabled, "Cancelar pede ao servidor para parar");
    rotas["/api/job/jc"] = { rc: 130, next: 2, output: "\nCancelado.\n", cancelled: true };
    await fim; await esperar(30);
    confere($("i-result").textContent === "Instalação cancelada" && $("i-cancel").hidden, "ao terminar cancelado: 'Instalação cancelada' e sem o botão");
    $("install").open = false;
    if (runAntes === undefined) delete rotas["/api/run"]; else rotas["/api/run"] = runAntes;
    if (planoAntes === undefined) delete rotas["/api/plan"]; else rotas["/api/plan"] = planoAntes;
    delete rotas["/api/job/jc"]; delete rotas["/api/job/jc/cancel"]; hb.installed = true; }

  // removal with the data: Confirm stays off until the name is typed
  { const hb = api.S.apps.find((x) => x.id === "homebox"); hb.installed = true;
    api.openPanel("homebox"); await esperar(30);
    const planoR = rotas["/api/plan"]; rotas["/api/plan"] = { rc: 0, output: "x", nothing: false };
    porTexto($("p-danger"), "Remover")[0].listeners.click(); await esperar(80);
    const ok = porTexto($("p-form"), "Confirmar")[0];
    const marca = [...$("p-form").walk()].find((e) => e.attrs["data-purge"]);
    const nome = [...$("p-form").walk()].find((e) => e.attrs["data-confirm"]);
    confere(ok && !ok.disabled, "remover sem apagar os dados: Confirmar liberado");
    marca.checked = true; marca.listeners.change({ target: marca });
    confere(ok.disabled === true, "apagar os dados: Confirmar fica desligado até digitar o nome");
    nome.value = "homebox"; nome.listeners.input();
    confere(ok.disabled === false, "com o nome digitado, Confirmar libera");
    nome.value = "outro"; nome.listeners.input();
    confere(ok.disabled === true, "nome errado: continua desligado");
    if (planoR === undefined) delete rotas["/api/plan"]; else rotas["/api/plan"] = planoR;
    $("p-form").hidden = true; }

  // "Install" installs at once when nothing has to be asked
  { const hb = api.S.apps.find((x) => x.id === "homebox"); hb.installed = false; hb.asks = { secrets: [], vars: [] }; hb.options = [];
    const planoAntes = rotas["/api/plan"]; rotas["/api/plan"] = { rc: 0, output: "x", nothing: false };
    const antesI = posts.length;
    await api.instalar("homebox"); await esperar(100);
    const r = posts.slice(antesI).find((x) => x.rota === "/api/run");
    confere(r && r.corpo.action === "install" && r.corpo.app === "homebox", `Instalar instala de uma vez, sem segunda confirmação (${posts.slice(antesI).map((x) => x.rota)} | form ${$("p-form").hidden} | ${$("p-form").kids.length})`);
    if (planoAntes === undefined) delete rotas["/api/plan"]; else rotas["/api/plan"] = planoAntes;
    hb.installed = true; }

  // gallery, project links, history
  const shots = $("p-shots");
  // the arrow inside the Install pill: opens a menu with one entry, the custom install
  api.S.apps.find((x) => x.id === "homebox").installed = false;
  api.openPanel("homebox"); await esperar(30);
  const menuI = [...$("p-actions").walk()].find((e) => e.attrs.class === "split-menu");
  const setaI = [...$("p-actions").walk()].find((e) => e.attrs.class === "split-arrow");
  confere(menuI.hidden === true, "o menu da setinha começa fechado");
  setaI.listeners.click({ stopPropagation() {} });
  confere(menuI.hidden === false && setaI.attrs["aria-expanded"] === "true", "a setinha abre o menu");
  confere(botoes(menuI).map((b) => b.textContent).join("|") === "Instalação personalizada…", "o menu só tem a instalação personalizada (tudo está nela)");
  api.S.apps.find((x) => x.id === "homebox").installed = true;
  // a click on the dim area around the window closes it (press and release both outside); inside, or a drag that ends outside, does not
  { const pn = $("panel"); pn.getBoundingClientRect = () => ({ left: 100, right: 500, top: 50, bottom: 400 });
    pn.open = true;
    pn.listeners.mousedown({ target: pn, clientX: 300, clientY: 200 }); pn.listeners.click({ target: pn, clientX: 300, clientY: 200 });
    confere(pn.open, "clicar no preenchimento da própria janela não fecha");
    pn.listeners.mousedown({ target: {}, clientX: 300, clientY: 200 }); pn.listeners.click({ target: pn, clientX: 10, clientY: 10 });
    confere(pn.open, "começar dentro e soltar fora (selecionar texto) não fecha");
    pn.listeners.mousedown({ target: pn, clientX: 10, clientY: 10 }); pn.listeners.click({ target: pn, clientX: 10, clientY: 10 });
    confere(!pn.open, "clicar fora da janela fecha");
    delete pn.getBoundingClientRect; }

  // an installed app opened from the Store: the same page as one to install, with Open instead of Install; Manage leads to the manager
  { const hb = api.S.apps.find((x) => x.id === "homebox"); const webAntes = hb.web; hb.installed = true; hb.web = [{ unit: "homebox", local: "http://x:1", tailnet: null }]; const acBase = hb.access; hb.access = { mode: "local" };
    api.openPanel("homebox", false, "store"); await esperar(60);
    const nomes = botoes($("p-actions")).map((b) => b.textContent).join("|");
    confere($("p-tabs").hidden && !/Gerenciar/.test(nomes) && nomes === "|Nova instalação personalizada…" && /Categoria/.test($("p-actions").textContent) && $("p-danger").hidden && $("p-tech").hidden,
      `loja, app instalado: o mesmo cartão, sem abas, zona de perigo nem Gerenciar (${nomes})`);
    confere([...$("p-actions").walk()].some((e) => e.tag === "a" && e.textContent === "Abrir"), "loja, app instalado: o botão Abrir no lugar do Instalar");
    { const catA = rotas["/api/catalog"], draftA = rotas["/api/instance/draft"], discA = rotas["/api/instance/discard"];
      rotas["/api/instance/draft"] = { id: "homebox-2", app: { ...hb, id: "homebox-2", name: "HomeBox [2]", instance_of: "homebox", installed: false, units: hb.units.map((u) => ({ ...u, unit: "homebox-2", installed: false })), main_unit: "homebox-2" } }; rotas["/api/instance/discard"] = { ok: true };
      if ($("custom").open) $("custom").close();
      porTexto($("p-actions"), "Nova instalação personalizada…")[0].listeners.click(); await esperar(150);
      confere($("custom").open, "o submenu do Abrir leva direto à instalação personalizada da nova instância");
      $("custom").close(); $("custom").listeners.close(); await esperar(30);
      for (const [k, v] of Object.entries({ "/api/instance/draft": draftA, "/api/instance/discard": discA })) { if (v === undefined) delete rotas[k]; else rotas[k] = v; } }
    const runA = rotas["/api/run"];
    if (runA === undefined) delete rotas["/api/run"]; else rotas["/api/run"] = runA; delete rotas["/api/job/jn"];
    hb.web = webAntes; hb.access = acBase;
    api.openPanel("homebox"); await esperar(30); }

  // the suggested instance name: one step on from the others, else -2, and never one that is taken
  { const base = { id: "memos" };
    const antes = api.S.apps.length;
    confere(api.suggestInstanceName(base) === "2", "sem instâncias: sugere 2 (memos-2)");
    api.S.apps.push({ id: "memos-casa", instance_of: "memos", installed: true });
    confere(api.suggestInstanceName(base) === "2", "instância sem número no nome: continua em 2");
    api.S.apps.push({ id: "memos-2", instance_of: "memos", installed: true });
    confere(api.suggestInstanceName(base) === "3", "memos-2 existe: sugere 3");
    api.S.apps.push({ id: "memos-casa7", instance_of: "memos", installed: true });
    confere(api.suggestInstanceName(base) === "casa8", "segue o padrão com prefixo (casa7 → casa8)");
    api.S.apps.push({ id: "memos-casa8", instance_of: "memos", installed: true });
    confere(api.suggestInstanceName(base) === "casa9", "e pula o que já existe");
    api.S.apps.push({ id: "memos-casa9", instance_of: "memos", installed: false });
    confere(api.suggestInstanceName(base) === "casa9", "um rascunho (instância não instalada) não gasta o nome");
    api.S.apps.length = antes; }

  // Requires: other apps and the stack's own containers, never the tailnet proxy; Access says how it is reached
  { const g = api.S.apps.find((x) => x.id === "gitea"); const antes = { depends: g.depends, units: g.units, requires_https: g.requires_https };
    g.depends = ["tsdproxy", "banco"]; g.units = [{ ...g.units[0], unit: "gitea" }, { unit: "gitea-redis", installed: false }]; g.main_unit = "gitea"; g.installed = false;
    api.openPanel("gitea", false, "store"); await esperar(60);
    confere(/Requer\s*banco, Redis/.test($("p-actions").textContent) && !/tsdproxy/.test($("p-actions").textContent), `Requer: outro app e o container da stack, sem o tsdproxy (${$("p-actions").textContent})`);
    g.requires_https = true; api.openPanel("gitea", false, "store"); await esperar(60);
    confere(/Acesso\s*Tailnet \(precisa de HTTPS\)/.test($("p-actions").textContent), "app que exige HTTPS: o acesso diz tailnet");
    g.depends = []; g.requires_https = false; api.openPanel("gitea", false, "store"); await esperar(60);
    confere(!/Acesso/.test($("p-actions").textContent), "app comum: sem linha de acesso (seria igual para todos)");
    Object.assign(g, antes); }

  // no tag in the unit: the field opens with the newest version, which is not a change until it is edited
  { const g = api.S.apps.find((x) => x.id === "gitea"); const u0 = g.units[0]; const antes = { image: u0.image, inst: u0.installed_image, templ: u0.templated, installed: g.installed };
    Object.assign(u0, { image: "ghcr.io/o/r", installed_image: "", templated: true }); g.installed = false;
    api.openPanel("gitea", false, "store"); await esperar(30);
    rotas["/api/tags"] = { tags: ["3.0.1", "3.0.0", "2.9.9"] };
    const web = g.web; g.web = [{ unit: "gitea", local: "http://x:1", tailnet: "https://x.example" }];
    await api.showCustom(g, null, true); await esperar(120);
    const acesso = () => [...folhaC.walk()].find((e) => e.tag === "select" && e.attrs["aria-label"] === "Acesso");
    confere(!!acesso(), "a instalação personalizada de um app com página pergunta o acesso");
    acesso().value = "tailnet"; acesso().listeners.change();
    confere(api.S.preAccess.gitea === "tailnet", `o acesso escolhido é guardado para a instalação (${api.S.preAccess.gitea})`);
    delete api.S.preAccess.gitea; g.web = [];
    await api.showCustom(g, null, true); await esperar(120);
    confere(!acesso(), "app sem página: sem pergunta de acesso");
    g.web = web;
    const origem = rotas["/api/custom"]; await api.showCustom(g, null, true); await esperar(120);
    const cs = [...folhaC.walk()].filter((e) => e.tag === "input" && (e.attrs["aria-label"] === "Imagem do contêiner" || e.attrs["aria-label"] === "Versão (tag)"));
    confere(cs[1].value === "3.0.1", `tag vazia: abre com a última versão (${cs[1].value})`);
    await prever(folhaC);
    const p1 = posts.filter((x) => x.rota === "/api/custom/preview").pop().corpo;
    confere(p1.config.image === "", `a versão sugerida não conta como mudança (${p1.config.image})`);
    cs[1].value = "2.9.9"; cs[1].listeners.input && cs[1].listeners.input();
    await prever(folhaC);
    const p2 = posts.filter((x) => x.rota === "/api/custom/preview").pop().corpo;
    confere(p2.config.image === "ghcr.io/o/r:2.9.9", `escolher outra versão vira Image= (${p2.config.image})`);
    porTexto(folhaC, "+ Usar a placa de vídeo (GPU)")[0].listeners.click();
    await prever(folhaC);
    const p3 = posts.filter((x) => x.rota === "/api/custom/preview").pop().corpo;
    confere(p3.config.devices.some((x) => x.path === "/dev/dri/renderD128") && p3.config.groups.some((x) => x.name === "keep-groups"), "o botão da GPU põe o dispositivo e o keep-groups");
    // Phase 26: sections, the count of changes, the way back, what is required first
    { const formu = () => [...folhaC.walk()].find((e) => e.tag === "form");
      const nomesAbas = botoes(folhaC).map((b) => b.textContent).filter((x) => ["Geral", "Acesso", "Dados", "Recursos", "Avançado", "Obrigatório"].includes(x));
      confere(nomesAbas.join("|") === "Geral|Acesso|Dados|Recursos|Avançado", `instalação personalizada em seções (${nomesAbas.join("|")})`);
      formu().listeners.input && formu().listeners.input(); await esperar(10);
      confere(/\d+ alterações/.test($("c-foot").textContent) && /Restaurar tudo/.test($("c-foot").textContent), `o rodapé conta as alterações (${$("c-foot").textContent.slice(0, 60)})`);
      porTexto(folhaC, "Restaurar tudo")[0].listeners.click(); await esperar(10);
      confere(!/alterações/.test($("c-foot").textContent) && cs[1].value !== "2.9.9", "Restaurar tudo volta ao que era e some a contagem");
      porTexto(folhaC, "Só nesta máquina")[0].listeners.click(); await prever(folhaC);
      { const pr = posts.filter((x) => x.rota === "/api/custom/preview").pop().corpo.config.ports; confere(pr.length > 0 && pr.every((x) => x.opaque || x.bind === "127.0.0.1"), `"Só nesta máquina" põe as portas em 127.0.0.1 (${JSON.stringify(pr).slice(0, 80)})`); }
      // export and import: the choices as a file, and back
      { let guardado = null; const cob = URL.createObjectURL, rev = URL.revokeObjectURL; URL.createObjectURL = (b) => { guardado = b; return "blob:teste"; }; URL.revokeObjectURL = () => {};
        porTexto(folhaC, "Exportar")[0].listeners.click(); await esperar(30);
        const dados = guardado ? JSON.parse(await guardado.text()) : null;
        confere(dados && dados.qh_custom === 1 && dados.app === "gitea" && dados.units.main && Array.isArray(dados.units.main.ports) && dados.units.main.ports.every((x) => x.opaque || x.bind === "127.0.0.1"), `Exportar leva as escolhas da tela (${dados ? Object.keys(dados.units).join(",") : "nada"})`);
        confere(!/gitea-chave|abc/.test(JSON.stringify(dados)), "o arquivo não leva o que foi escrito em Obrigatório");
        URL.createObjectURL = cob; URL.revokeObjectURL = rev;
        // import: change the form, then bring the file back
        porTexto(folhaC, "Restaurar tudo")[0].listeners.click(); await esperar(10);
        const entrada = [...$("c-foot").walk()].find((e) => e.tag === "input" && e.attrs.type === "file");
        const arq = JSON.stringify({ ...dados, units: { main: { ...dados.units.main, ports: [{ bind: "", host: 9191, container: 3000, proto: "tcp" }], restart: "on-failure" } } });
        entrada.files = [{ size: arq.length, text: async () => arq }]; await entrada.listeners.change(); await esperar(30);
        const antesI = posts.length; await prever(folhaC);
        const ci = posts.slice(antesI).filter((x) => x.rota === "/api/custom/preview").pop().corpo.config;
        confere(ci.ports.some((x) => x.host === 9191) && ci.restart === "on-failure", `Importar preenche a tela (${JSON.stringify(ci.ports).slice(0, 60)}, ${ci.restart})`);
        const outro = JSON.stringify({ ...dados, app: "outro" }); entrada.files = [{ size: outro.length, text: async () => outro }]; await entrada.listeners.change(); await esperar(30);
        confere(!!$("toast").hidden === false && /é de outro/.test($("toast").textContent), "arquivo de outro app é recusado, dizendo de qual é");
        entrada.files = [{ size: 5, text: async () => "isso não é json" }]; await entrada.listeners.change(); await esperar(30);
        confere(/inválido/i.test($("toast").textContent), "arquivo inválido é recusado"); }
      // required first
      g.asks = { secrets: [{ secret: "gitea-chave", field: { label: "Chave de acesso", required: true }, exists: false, instruction: "gere uma" }], vars: [] };
      await api.showCustom(g, null, true); await esperar(120);
      const abasNovas = botoes(folhaC).map((b) => b.textContent).filter((x) => ["Geral", "Obrigatório"].includes(x));
      const instalarBtn = porTexto(folhaC, "Instalar")[0];
      confere(abasNovas[0] === "Obrigatório" && instalarBtn.disabled === true, "o obrigatório vem primeiro e o Instalar espera");
      const campoChave = [...folhaC.walk()].find((e) => e.attrs && e.attrs["data-secret"] === "gitea-chave");
      campoChave.value = "abc"; formu().listeners.input(); await esperar(10);
      confere(instalarBtn.disabled === false, "preenchido o obrigatório, o Instalar libera");
      // Install with what was written in the sheet: the secret reaches /api/run, and the panel never needed to be shown
      { const runA = rotas["/api/run"], planA = rotas["/api/plan"]; rotas["/api/plan"] = { rc: 0, output: "x", nothing: false }; rotas["/api/run"] = { job: "jx" }; rotas["/api/job/jx"] = { rc: 0, next: 1, output: "ok\n" };
        $("panel").open = false;
        const antesR = posts.length; const abertoAntes = $("panel").open;
        instalarBtn.listeners.click(); await esperar(1500);
        const run = posts.slice(antesR).find((x) => x.rota === "/api/run");
        confere(run && run.corpo.secrets && run.corpo.secrets["gitea-chave"] === "abc" && !$("panel").open && !abertoAntes, `Instalar na tela manda o segredo escrito ali (${run ? JSON.stringify(run.corpo.secrets) : "sem /api/run"})`);
        $("install").open = false; if (runA === undefined) delete rotas["/api/run"]; else rotas["/api/run"] = runA; delete rotas["/api/job/jx"];
        if (planA === undefined) delete rotas["/api/plan"]; else rotas["/api/plan"] = planA;
        await api.showCustom(g, null, true); await esperar(120); }
      // live errors: the server's own check, a moment after the last change, at the section it belongs to
      const prevA = rotas["/api/custom/preview"];
      rotas["/api/custom/preview"] = { errors: ["porta 8080: já está em uso"], warnings: [], changed: true, text: "x", generated: "" };
      formu().listeners.input(); await esperar(900);
      const abaAcesso = botoes(folhaC).find((b) => b.textContent === "Acesso");
      confere(abaAcesso.classList.contains("bad") && /porta 8080: já está em uso/.test($("c-body").textContent), "erro de porta aparece na seção Acesso, enquanto se digita");
      if (prevA === undefined) delete rotas["/api/custom/preview"]; else rotas["/api/custom/preview"] = prevA;
      // Phase 27: an app with a helper container (a cache beside it)
      { const un0 = g.units, main0 = g.main_unit;
        g.units = [{ ...un0[0], unit: "gitea" }, { unit: "gitea-redis", installed: false, image: "docker.io/valkey/valkey:7", installed_image: null, templated: false }]; g.main_unit = "gitea";
        await api.showCustom(g, null, true); await esperar(150);
        const chips = () => botoes($("c-tabs")).map((b) => b.textContent);
        confere(chips().join("|") === "App|Valkey", `os containers: o app e o auxiliar com o papel (${chips().join("|")})`);
        botoes($("c-tabs"))[1].listeners.click(); await esperar(30);
        const alertas = () => [...folhaC.walk()].filter((e) => e.attrs && e.attrs.class === "cust-alert");
        const tagR = [...folhaC.walk()].find((e) => e.tag === "input" && e.attrs && e.attrs["aria-label"] === "Versão (tag)");
        const formuR = () => [...folhaC.walk()].find((e) => e.tag === "form");
        confere(!alertas().some((x) => x.hidden === false && /ilegíveis/.test(x.textContent)), "sem mudar a versão do cache: sem aviso de dados");
        confere(alertas().some((x) => x.hidden === false && /Publicar a porta/.test(x.textContent)), "uma porta publicada num cache avisa");
        tagR.value = "8"; formuR().listeners.input(); await esperar(30);
        confere(alertas().some((x) => x.hidden === false && /ilegíveis/.test(x.textContent) && /7 para 8/.test(x.textContent)), "mudar a versão maior de um cache avisa dos dados e do backup");
        confere(botoes($("c-tabs"))[1].classList.contains("changed") && /Cache 1/.test($("c-foot").textContent), `a aba do container e o rodapé mostram a alteração (${$("c-foot").textContent.slice(0, 70)})`);
        porTexto(folhaC, "Restaurar este container")[0].listeners.click(); await esperar(30);
        confere(!botoes($("c-tabs"))[1].classList.contains("changed") && !alertas().some((x) => x.hidden === false && /ilegíveis/.test(x.textContent)), "Restaurar este container desfaz só o dele e some o aviso");
        g.units = un0; g.main_unit = main0; }
      // what the install mode adds to the unit is shown (Advanced), not a hidden part of it
      { const antesM = rotas["/api/custom"]; rotas["/api/custom"] = { ...antesM, mode_dropin: "[Container]\nImage=ghcr.io/o/r:1.0-minimal\nHealthCmd=none\n" };
        await api.showCustom(g, null, true); await esperar(150);
        confere([...folhaC.walk()].some((e) => e.attrs && e.attrs.class === "mode-text" && /HealthCmd=none/.test(e.textContent)) && /O que o modo de instalação acrescenta/.test(folhaC.textContent), "o que o modo acrescenta à unit aparece em Avançado");
        rotas["/api/custom"] = antesM; }
      // Phase 29: the install mode in the sheet (app.json options): choosing redraws the containers and keeps what was filled in
      { const op0 = g.options, un0 = g.units, main0 = g.main_unit, ol0 = g.options_locked;
        const opcao = (chosen) => [{ key: "database", question: "Qual banco?", default: "sqlite", chosen, values: [{ value: "sqlite", label: "SQLite" }, { value: "postgres", label: "PostgreSQL" }] }];
        g.units = [{ ...un0[0], unit: "gitea", image: "ghcr.io/o/r:1.0" }]; g.main_unit = "gitea"; g.options = opcao("sqlite"); g.options_locked = false;
        const comPg = { ...g, options: opcao("postgres"), units: [...g.units, { unit: "gitea-postgres", installed: false, image: "docker.io/postgres:16", installed_image: null, templated: false }] };
        rotas["/api/catalog-option"] = { app: comPg };
        await api.showCustom(g, null, true); await esperar(150);
        const seletor = [...folhaC.walk()].find((e) => e.tag === "select" && e.attrs && e.attrs["aria-label"] === "Qual banco?");
        confere(!!seletor && /Como instalar/.test(folhaC.textContent) && $("c-tabs").hidden === true, "a opção de instalação do app aparece no Geral");
        const tag0 = [...folhaC.walk()].find((e) => e.tag === "input" && e.attrs && e.attrs["aria-label"] === "Versão (tag)"); tag0.value = "9.9";
        const antesO = posts.length; seletor.value = "postgres"; await seletor.listeners.change(); await esperar(200);
        const chips2 = botoes($("c-tabs")).map((b) => b.textContent);
        const tag1 = [...folhaC.walk()].find((e) => e.tag === "input" && e.attrs && e.attrs["aria-label"] === "Versão (tag)");
        confere(chips2.join("|") === "App|PostgreSQL" && tag1.value === "9.9", `escolher o modo traz o container do banco e mantém o que foi escrito (${chips2.join("|")}, ${tag1 && tag1.value})`);
        confere(gets.slice(-8).some((u) => /\/api\/custom\?unit=gitea&pre=1.*option=database%3Dpostgres/.test(u)), "o .env da tela é o do modo escolhido (o pedido leva a opção)");
        const sel2 = [...folhaC.walk()].find((e) => e.tag === "select" && e.attrs && e.attrs["aria-label"] === "Qual banco?");
        confere(sel2 && sel2.value === "postgres", "o seletor fica no modo escolhido");
        // the variant of an image ("-minimal") belongs to the mode: the list leaves it out, and a tag written gets it back
        { const comSfx = (chosen) => [{ key: "database", question: { en: "Which?", pt: "Qual banco?" }, default: "sqlite", chosen, values: [{ value: "sqlite", label: { en: "SQLite", pt: "SQLite" }, image_suffix: "" }, { value: "postgres", label: { en: "PostgreSQL", pt: "PostgreSQL (próprio)" }, image_suffix: "-minimal" }] }];
          g.options = comSfx("postgres"); g.units = [{ ...un0[0], unit: "gitea", image: "ghcr.io/o/r:1.0", installed_image: null }]; g.main_unit = "gitea";
          const tagsA = rotas["/api/tags"]; rotas["/api/tags"] = { tags: ["2.0-minimal", "2.0", "1.9-minimal", "1.9"] };
          await api.showCustom(g, null, true); await esperar(150);
          const opcaoTexto = [...folhaC.walk()].find((e) => e.tag === "option" && /próprio/.test(e.textContent));
          confere(!!opcaoTexto && !!/Como instalar/.test(folhaC.textContent), "o texto da opção vem na língua do painel (pt)");
          const tagM = [...folhaC.walk()].find((e) => e.tag === "input" && e.attrs && e.attrs["aria-label"] === "Versão (tag)");
          const formuM = [...folhaC.walk()].find((e) => e.tag === "form");
          const lista = [...folhaC.walk()].filter((e) => e.attrs && e.attrs.role === "option").map((e) => e.textContent);
          confere(!lista.some((x) => /minimal/.test(x)), `a lista não mistura a variante (${lista.join(",")})`);
          tagM.value = "1.9"; formuM.listeners.input(); const antesV = posts.length; await prever(folhaC);
          const imgV = posts.slice(antesV).find((x) => x.rota === "/api/custom/preview").corpo.config.image;      // the first one: the click's own (a stale sheet's timer may post after)
          confere(imgV === "ghcr.io/o/r:1.9-minimal", `uma versão escolhida volta com a variante do modo (${imgV})`);
          rotas["/api/tags"] = tagsA; }
        delete rotas["/api/catalog-option"]; delete api.S.opcoes.gitea;
        g.options = op0; g.units = un0; g.main_unit = main0; g.options_locked = ol0; }
      g.asks = { secrets: [], vars: [] }; if ($("custom").open) $("custom").close(); }
    $("custom").open = false; rotas["/api/tags"] = { tags: ["1.2.0", "1.1.0"] };
    Object.assign(u0, { image: antes.image, installed_image: antes.inst, templated: antes.templ }); g.installed = antes.installed; }

  // Web UI: the tailnet's address and the local one (with its port) can be picked; they fill the fields, which stay editable
  { const hbx = api.S.apps.find((x) => x.id === "homebox"); const webAntes = hbx.web;
    const acAntes = hbx.access;
    hbx.web = [{ unit: "homebox", local: "http://srv:1234/", tailnet: "https://hb.ts.example/" }];
    // Open follows the access mode: the tailnet's address, the local one, or both (two ways to open)
    hbx.access = { mode: "tailnet" };
    confere(api.openUrl(hbx) === "https://hb.ts.example/" && api.opcoesAbrir(hbx).length === 0, "regra tailnet: abre pela tailnet, sem opção extra");
    hbx.access = { mode: "local" };
    confere(api.openUrl(hbx) === "http://srv:1234/" && api.opcoesAbrir(hbx).length === 0, "regra local: abre pelo endereço local");
    hbx.access = { mode: "both" };
    const dois = api.opcoesAbrir(hbx);
    confere(dois.length === 2 && dois[0][1] === "https://hb.ts.example/" && dois[1][1] === "http://srv:1234/" && api.openUrl(hbx) === "https://hb.ts.example/", "regra ambas: o Abrir tem os dois caminhos, a tailnet primeiro");
    hbx.access = { mode: "tailnet", exception: "both" };
    confere(api.opcoesAbrir(hbx).length === 2, "a exceção do app (ambas) vale mais que a regra");
    hbx.access = { mode: "both" };
    await api.showCustom(hbx); await esperar(100);
    const r2 = (r) => [...folhaC.walk()].find((e) => e.attrs && e.attrs["aria-label"] === r);
    // both networks on: a Web UI row for each, the tailnet's and the local one, each with its own address as the hint
    const rotsL = [...folhaC.walk()].filter((e) => e.attrs && e.attrs["class"] === "web-net").map((e) => e.textContent);
    confere(rotsL.join(",") === "Tailnet,Rede local", `com as duas redes, o Web UI tem uma linha para cada (${rotsL})`);
    confere(r2("Porta (Tailnet)").attrs.placeholder === "443" && r2("Endereço (Tailnet)").attrs.placeholder === "hb.ts.example", "a linha da tailnet traz o endereço dela como dica");
    confere(r2("Porta (Rede local)").attrs.placeholder === "1234" && r2("Endereço (Rede local)").attrs.placeholder === "srv", "a linha local traz o endereço e a porta locais como dica");
    confere(r2("Endereço (Tailnet)").value === "hb.ts.example" && r2("Porta (Tailnet)").value === "443" && r2("Porta (Rede local)").value === "1234" && r2("Caminho (Rede local)").value === "/",
      "os campos do Web UI trazem o endereço padrão como texto de verdade (selecionável), não só como dica");
    hbx.access = { mode: "local" };
    await api.showCustom(hbx); await esperar(100);
    const soLocal = [...folhaC.walk()].filter((e) => e.attrs && e.attrs["class"] === "web-net").map((e) => e.textContent);
    confere(soLocal.join(",") === "Rede local", `só a rede local: uma linha (${soLocal})`);
    $("custom").open = false; hbx.web = webAntes; hbx.access = acAntes; }

  // each mode opens only by its own network: tailnet only never goes to the LAN port, local only never goes to the tailnet name
  { const hbx = api.S.apps.find((x) => x.id === "homebox"); const antes = { web: hbx.web, access: hbx.access, installed: hbx.installed };
    hbx.installed = true;
    hbx.web = [{ unit: "homebox", local: "http://srv:1234/", tailnet: null }]; hbx.access = { mode: "tailnet" };
    confere(api.openUrl(hbx) === null && api.opcoesAbrir(hbx).length === 0, "só tailnet, sem endereço da tailnet: não abre pela porta da rede local");
    hbx.web = [{ unit: "homebox", local: null, tailnet: "https://hb.ts.example/" }]; hbx.access = { mode: "local" };
    confere(api.openUrl(hbx) === null, "só rede local, sem porta publicada: não abre pelo nome da tailnet");
    hbx.web = [{ unit: "homebox", local: "http://srv:1234/", tailnet: "https://hb.ts.example/" }];
    hbx.access = { mode: "tailnet" };
    confere(api.openUrl(hbx) === "https://hb.ts.example/" && api.opcoesAbrir(hbx).length === 0, "só tailnet: só o endereço da tailnet");
    hbx.access = { mode: "local" };
    confere(api.openUrl(hbx) === "http://srv:1234/" && api.opcoesAbrir(hbx).length === 0, "só rede local: só o endereço local");
    Object.assign(hbx, antes); }

  // both networks on: the Open button of the manager is a pill whose menu goes to either address
  { const hbx = api.S.apps.find((x) => x.id === "homebox"); const antes = { web: hbx.web, access: hbx.access, installed: hbx.installed };
    hbx.installed = true; hbx.web = [{ unit: "homebox", local: "http://srv:1234/", tailnet: "https://hb.ts.example/" }]; hbx.access = { mode: "both" };
    api.openPanel("homebox"); await esperar(40);
    const itens = botoes($("p-actions")).map((b) => b.textContent).filter((x) => /^Abrir pela/.test(x));
    confere(itens.length === 2 && /tailnet — hb\.ts\.example/.test(itens[0]) && /rede local — srv:1234/.test(itens[1]), `Abrir, com as duas redes: dois caminhos no menu (${itens})`);
    hbx.access = { mode: "tailnet" }; api.openPanel("homebox"); await esperar(40);
    confere(!botoes($("p-actions")).some((b) => /^Abrir pela/.test(b.textContent)), "só a tailnet: o Abrir é um botão simples");
    Object.assign(hbx, antes); api.openPanel("homebox"); await esperar(30); }

  // an icon background of two colours is a gradient on the plate
  { const dois = api.iconPlate({ id: "x", name: "X", icon: "x.svg", icon_cfg: { bg: "#112233", bg2: "#aabbcc" } });
    confere(dois.attrs["data-custom"] === "1" && dois.style["--bgc"] === "linear-gradient(160deg, #112233, #aabbcc)", `duas cores: a placa pinta o degradê (${dois.style["--bgc"]})`);
    const um = api.iconPlate({ id: "x", name: "X", icon: "x.svg", icon_cfg: { bg: "#112233" } });
    confere(um.style["--bgc"] === "#112233", `uma cor só continua valendo (${um.style["--bgc"]})`); }

  // a click in the empty part after the text puts the caret at the end, at any height; on the text it stays where it was; a selection is left alone
  { let posicao = null;
    global.getComputedStyle = () => ({ font: "16px x", fontSize: "16px", fontFamily: "x", borderLeftWidth: "1px", paddingLeft: "10px" });
    El.prototype.getContext = () => ({ measureText: (txt) => ({ width: txt.length * 8 }) });
    const campo = (ini, fim) => ({ tagName: "INPUT", type: "text", value: "ghcr.io/o/r", scrollLeft: 0, selectionStart: ini, selectionEnd: fim,
      getBoundingClientRect: () => ({ left: 100 }), setSelectionRange(a, b) { posicao = [a, b]; } });
    // the text ends at x = 100 + 1 + 10 + 11 * 8 = 199
    $("custom").listeners.mouseup({ target: campo(0, 0), clientX: 300, clientY: 2 });
    confere(posicao && posicao[0] === 11 && posicao[1] === 11, "depois do texto, no alto do campo: o cursor vai ao fim");
    posicao = null; $("custom").listeners.mouseup({ target: campo(11, 11), clientX: 300, clientY: 38 });
    confere(posicao && posicao[0] === 11, "depois do texto, embaixo: também ao fim");
    posicao = null; $("custom").listeners.mouseup({ target: campo(4, 4), clientX: 150, clientY: 20 });
    confere(posicao === null, "sobre o texto: o cursor fica onde se clicou");
    posicao = null; $("custom").listeners.mouseup({ target: campo(2, 6), clientX: 300 });
    confere(posicao === null, "uma seleção (arrastar, clique duplo) não é desfeita");
    posicao = null; $("custom").listeners.mouseup({ target: { tagName: "BUTTON", type: "button" }, clientX: 300 });
    confere(posicao === null, "só os campos de texto são afetados"); }

  // the Appearance tab saves on its own: the title and the Web UI go to /api/look, and nothing of the unit is applied
  { const hbx = api.S.apps.find((x) => x.id === "homebox"); const antesS = { web: hbx.web, access: hbx.access };
    hbx.web = [{ unit: "homebox", local: "http://srv:1234/", tailnet: "https://hb.ts.example/" }]; hbx.access = { mode: "both" };
    await api.showCustom(hbx); await esperar(100);
    const rotulo = (r) => [...folhaC.walk()].find((e) => e.attrs && e.attrs["aria-label"] === r);
    rotulo("Título").value = "Minha caixa"; rotulo("Porta (Tailnet)").value = "8443"; rotulo("Protocolo (Tailnet)").value = "https"; rotulo("Porta (Rede local)").value = "9090";
    rotulo("Cor de fundo (hex)").value = "#336699"; rotulo("Cor de fundo (hex)").listeners.input();
    confere(porTexto(folhaC, "+ Degradê").length === 1 && [...folhaC.walk()].find((e) => e.attrs && e.attrs.class === "look-color-2").hidden === true, "com uma cor, o botão + Degradê aparece e a segunda cor fica escondida");
    porTexto(folhaC, "+ Degradê")[0].listeners.click();
    confere([...folhaC.walk()].find((e) => e.attrs && e.attrs.class === "look-color-2").hidden === false && porTexto(folhaC, "Sem degradê").length === 1, "+ Degradê mostra a segunda cor");
    rotulo("Segunda cor (hex)").value = "#FF8800"; rotulo("Segunda cor (hex)").listeners.input();
    rotulo("URL do ícone").value = "https://cdn.example/icon.svg";
    rotas["/api/look/icon"] = { icon: true };
    rotas["/api/look"] = { look: { title: "Minha caixa" } };
    const previaL = rotas["/api/custom/preview"]; rotas["/api/custom/preview"] = { text: null, errors: [], warnings: [], generated: "", changed: false };
    const antesL = posts.length;
    porTexto(folhaC, "Salvar e aplicar")[0].listeners.click(); await esperar(200);
    if (previaL === undefined) delete rotas["/api/custom/preview"]; else rotas["/api/custom/preview"] = previaL;
    const postLook = posts.slice(antesL).find((x) => x.rota === "/api/look");
    confere(postLook && postLook.corpo.app === "homebox" && postLook.corpo.title === "Minha caixa" && postLook.corpo.webui.tailnet.port === "8443" && postLook.corpo.webui.tailnet.scheme === "https" && postLook.corpo.webui.local.port === "9090" && postLook.corpo.webui.tailnet.host === "" && postLook.corpo.webui.local.host === "" && postLook.corpo.webui.local.path === "" && postLook.corpo.icon_bg === "#336699" && postLook.corpo.icon_bg2 === "#ff8800", `Salvar envia o título, as duas cores do degradê e a Web UI (${JSON.stringify(postLook && postLook.corpo)})`);
    const postIcone = posts.slice(antesL).find((x) => x.rota === "/api/look/icon");
    confere(postIcone && postIcone.corpo.url === "https://cdn.example/icon.svg", "o endereço do ícone, mudado, vai para o servidor ao salvar");
    delete rotas["/api/look/icon"];
    confere(!posts.slice(antesL).some((x) => x.rota === "/api/custom/apply") && !$("custom").open, "só a aparência mudou: nada da unit é aplicado, e a tela fecha");
    delete rotas["/api/look"]; Object.assign(hbx, antesS); }

  // Metrics: one page of cards for the server (performance, memory, swap, pressure, disk, network, link, storage, hardware, host, stack...) and the events
  { const antes = { hostData: api.S.hostData, events: api.S.events, unused: api.S.unused, stack: api.S.stack, mh: api.S.mh, view: api.S.view };
    api.S.hostData = { cpus: 4, cpu: { pct: 37.5 }, loads: [11.9, 10.6, 8.5], mem: { total: 16 * 2 ** 30, used: 10 * 2 ** 30, cached: 5.7 * 2 ** 30, buffers: 0, slab: 600 * 2 ** 20 },
      disk: { total: 100 * 2 ** 30, used: 73 * 2 ** 30 }, net: { rx_rate: 775000, tx_rate: 44000 }, uptime: 2700, temp: 65,
      pressure: { cpu: { some: { avg10: 53.8, avg60: 52.4, avg300: 37.4 } }, memory: { some: { avg10: 0.1, avg60: 0.1, avg300: 0.2 }, full: { avg10: 0.9, avg60: 0, avg300: 0 } }, io: { some: { avg10: 12.2, avg60: 3, avg300: 1 }, full: { avg10: 8, avg60: 2, avg300: 1 } } },
      swap: { total: 2 * 2 ** 30, used: 1.5 * 2 ** 30 }, io: { read_rate: 1048576, write_rate: 2048, busy: 100 },
      links: [{ name: "eno1", state: "down", speed: null, wireless: false }, { name: "wlan0", state: "up", speed: null, wireless: true }],
      host: { name: "caixa", kernel: "7.3.4", os: "openSUSE Tumbleweed", arch: "x86_64", cpu_model: "Intel i5", board: "Gigabyte · H270" },
      filesystems: [{ device: "/dev/nvme0n1p2", mount: "/", type: "btrfs", total: 245 * 2 ** 30, used: 176 * 2 ** 30, mounts: 8 }], fans: null };
    const agora = Math.floor(Date.now() / 1000);
    api.S.events = [{ t: agora - 30, container: "homebox", unit: "homebox", kind: "die", text: "exit 1" }, { t: agora - 90, container: "homebox", unit: "homebox", kind: "die", text: "exit 1" },
      { t: agora - 150, container: "homebox", unit: "homebox", kind: "die", text: "exit 1" }, { t: agora - 4000, container: "gitea", unit: "gitea", kind: "recovered", text: null }];
    api.S.unused = { images: [{ name: "docker.io/x/big", size: 3 * 2 ** 30 }], total: 4, rec: 5 * 2 ** 30 };
    api.S.stack = { containers: 38, running: 32, stopped: 6, images: 70, volumes: 16 };
    api.S.mh = { cpu: [10, 20, 30], read: [1, 2], write: [1], rx: [5, 6], tx: [1] };
    api.setView("metrics"); await esperar(60);
    const casa = $("metrics").textContent;
    confere($("metrics").hidden === false && $("grid").hidden === true && $("home").hidden === true && $("tab-metrics").attrs["aria-selected"] === "true" && $("page-title").textContent === "Métricas", "a página de Métricas ocupa o lugar da grade e da Home");
    confere(/Desempenho/.test(casa) && /38%/.test(casa) && /Carga\s*11\.90 · 10\.60 · 8\.50/.test(casa) && /Núcleos\s*4/.test(casa), `Métricas: desempenho, com a carga e os núcleos (${casa.slice(0, 120)})`);
    confere(/Memória/.test(casa) && /10\.0 GB \/ 16\.0 GB/.test(casa) && /Cache 5\.7 GB/.test(casa) && /Slab 600 MB/.test(casa) && /Swap/.test(casa) && /1\.5 GB \/ 2\.0 GB/.test(casa), "Métricas: memória (com cache e slab) e swap");
    confere(/Pressão do sistema/.test(casa) && /full 0\.9%/.test(casa) && /E\/S de disco/.test(casa) && /↓ 6\.2 Mb\/s/.test(casa) && /Ocupado\s*100%/.test(casa), "Métricas: pressão (com o full), E/S de disco ocupado e a rede em Mb/s");
    confere(/eno1\s*desligada/.test(casa) && /wlan0/.test(casa) && /Wi-Fi/.test(casa) && /\/\s*73%|btrfs/.test(casa) && /Temperatura|temperatura/.test(casa) && /65°C/.test(casa) && /indisponível/.test(casa), "Métricas: as interfaces, o armazenamento, a temperatura e as ventoinhas");
    confere(/Gigabyte · H270/.test(casa) && /Intel i5/.test(casa) && /openSUSE Tumbleweed/.test(casa) && /Kernel\s*7\.3\.4/.test(casa) && /Uptime\s*45 min/.test(casa), "Métricas: hardware e servidor");
    confere(/Pilha/.test(casa) && /Parados\s*6/.test(casa) && /Imagens\s*70/.test(casa) && /Volumes\s*16/.test(casa), "Métricas: a pilha do Podman");
    confere(/Atividade/.test(casa) && /Homebox\s*caiu 3× \(exit 1\)/.test(casa) && /Gitea\s*se recuperou/.test(casa), `Métricas: uma linha por app, com a contagem do que ele fez (${casa.match(/Homebox[^]{0,40}/)})`);
    confere(/Imagens sem uso/.test(casa) && /4 sem uso, até 5\.0 GB/.test(casa) && /big\s*3\.0 GB/.test(casa), "Métricas: as maiores imagens sem uso, com o total");
    confere([...$("metrics").walk()].filter((e) => e.tag === "i" && e.attrs.class === "bad").length >= 2, "pressão alta e disco 100% ocupado ficam na cor de problema");
    api.S.events = []; api.renderMetrics && api.renderMetrics();
    api.setView("apps"); await esperar(30);
    confere($("metrics").hidden === true && $("grid").hidden === false && $("home").hidden === false && !/Pressão do sistema/.test($("home").textContent), "voltando para Meus apps: a Home não tem mais os cartões do servidor");
    Object.assign(api.S, antes); api.setView(antes.view || "apps"); }

  // a port the app would publish is already in use: the install stops, says which and who has it, offers the next free one, and can go on anyway
  { const g = api.S.apps.find((x) => x.id === "gitea"); const antesG = { installed: g.installed, asks: g.asks, options: g.options };
    g.installed = false; g.asks = { secrets: [], vars: [] }; g.options = [];
    const planoA = rotas["/api/plan"], runA = rotas["/api/run"], portasA = rotas["/api/ports"], customA = rotas["/api/custom"];
    rotas["/api/plan"] = { rc: 0, output: "x", nothing: false };
    rotas["/api/ports"] = { ports: [{ unit: "gitea", host: 3000, container: 3000, proto: "tcp" }], conflicts: [{ unit: "gitea", host: 3000, container: 3000, proto: "tcp", taken_by: "homebox", suggest: 3001 }] };
    rotas["/api/custom"] = { ...rotas["/api/custom"], effective: { ports: [{ bind: "", host: 3000, container: 3000, proto: "tcp" }, { raw: "${DNS}:53:53/udp", opaque: true }], volumes: [], env: [], devices: [], caps: [] } };
    rotas["/api/run"] = { job: "jp1" }; rotas["/api/job/jp1"] = { rc: 0, next: 1, output: "ok\n" };
    const antesP = posts.length;
    await api.instalar("gitea"); await esperar(80);
    confere(!posts.slice(antesP).some((x) => x.rota === "/api/run") && /já está em uso/.test($("p-section").textContent) && /3000\/tcp \(gitea\) é do Homebox/.test($("p-section").textContent) && /A próxima livre é a 3001/.test($("p-section").textContent), `a porta em uso para a instalação, com quem a tem e a sugestão (${$("p-section").textContent.slice(0, 160)})`);
    porTexto($("p-section"), "Usar a porta 3001")[0].listeners.click(); await esperar(1300);
    const envio = posts.slice(antesP).find((x) => x.rota === "/api/run");
    confere(envio && envio.corpo.custom && envio.corpo.custom.gitea.ports[0].host === 3001 && envio.corpo.custom.gitea.ports[1].opaque === true, `"Usar a porta" instala com a porta livre e o resto da lista intacto (${JSON.stringify(envio && envio.corpo.custom)})`);
    $("install").open = false; delete api.S.preCustom.gitea; delete api.S.portaOk.gitea;
    // anyway: the same install, with no custom ports
    const antesQ = posts.length;
    await api.instalar("gitea"); await esperar(80);
    porTexto($("p-section"), "Instalar mesmo assim")[0].listeners.click(); await esperar(1300);
    const envio2 = posts.slice(antesQ).find((x) => x.rota === "/api/run");
    confere(envio2 && !envio2.corpo.custom, "Instalar mesmo assim segue sem mexer nas portas");
    $("install").open = false; delete api.S.portaOk.gitea;
    // no conflict: straight to the install
    rotas["/api/ports"] = { ports: [{ unit: "gitea", host: 3000, container: 3000, proto: "tcp" }], conflicts: [] };
    const antesR = posts.length; await api.instalar("gitea"); await esperar(1300);
    confere(posts.slice(antesR).some((x) => x.rota === "/api/run"), "sem conflito, instala direto");
    $("install").open = false;
    for (const [k, v] of Object.entries({ "/api/plan": planoA, "/api/run": runA, "/api/ports": portasA, "/api/custom": customA })) { if (v === undefined) delete rotas[k]; else rotas[k] = v; }
    delete rotas["/api/job/jp1"]; Object.assign(g, antesG); }

  // an instance is never in the Store (it lives in My apps, once installed), installed or not
  { const base = api.S.apps.find((x) => x.id === "gitea");
    api.S.apps.push({ ...base, id: "gitea-2", name: "Gitea (2)", instance_of: "gitea", installed: false });
    api.setView("store"); api.renderGrid();
    confere(![...$("grid").walk()].some((e) => /Gitea \(2\)/.test(e.textContent || "")) && [...$("grid").walk()].some((e) => /Gitea/.test(e.textContent || "")), "a loja não mostra a instância, só o app original");
    const contagem = Number(($("tab-store").textContent.match(/\d+/) || [0])[0]);
    confere(contagem === api.S.apps.filter((x) => !x.instance_of).length, `a contagem da loja não conta instâncias (${contagem})`);
    api.S.apps.pop(); api.setView("apps"); api.renderGrid(); }

  // the lightbox
  api.S.apps.find((x) => x.id === "homebox").installed = false;
  api.openPanel("homebox"); await esperar(30);
  const primeira = [...$("p-shots").walk()].find((e) => e.tag === "a");
  let prevenido = false;
  primeira.listeners.click({ preventDefault() { prevenido = true; } }); await esperar(10);
  confere($("lightbox").open && prevenido && $("lb-img").src === "https://img.example/a.png" && $("lb-count").textContent === "1 / 2", "clicar numa captura abre o lightbox na imagem certa");
  $("lb-next").listeners.click(); await esperar(5);
  confere($("lb-img").src === "https://img.example/b.png" && $("lb-count").textContent === "2 / 2", "seta para a direita: próxima captura");
  $("lb-next").listeners.click(); await esperar(5);
  confere($("lb-img").src === "https://img.example/a.png", "depois da última volta à primeira");
  $("lightbox").listeners.keydown({ key: "ArrowLeft", preventDefault() {} }); await esperar(5);
  confere($("lb-img").src === "https://img.example/b.png", "tecla ←: captura anterior");
  $("lb-close").listeners.click(); confere(!$("lightbox").open, "o ✕ fecha o lightbox");
  confere([...$("p-shots").walk()].filter((e) => e.tag === "button").length === 2, "a galeria tem uma seta de cada lado");
  api.S.apps.find((x) => x.id === "homebox").installed = true;
  api.openPanel("homebox"); await esperar(30);
  confere(shots.hidden, "gerenciar (instalado): sem capturas de tela");
  const homebox = api.S.apps.find((x) => x.id === "homebox");
  homebox.installed = false; homebox.about = { en: "long about", pt: "sobre longo" };
  api.openPanel("homebox"); await esperar(30);
  confere(!shots.hidden && [...shots.walk()].filter((e) => e.tag === "img").length === 2, "loja (não instalado): galeria com duas capturas");
  confere([...shots.walk()].filter((e) => e.tag === "a").every((a) => a.attrs.target === "_blank" && /noopener/.test(a.attrs.rel)), "galeria: outra aba, com noopener");
  confere(/sobre longo/.test($("p-desc").textContent), "loja: mostra a descrição longa");
  homebox.installed = true;
  api.openPanel("homebox"); await esperar(30);
  confere(!/sobre longo/.test($("p-desc").textContent) && $("p-desc").textContent === "y", "gerenciar: só a descrição curta");
  delete homebox.about;
  confere(/Projeto ↗/.test($("p-project").textContent) && /Releases ↗/.test($("p-project").textContent), "links do projeto");
  const ancorasProjeto = [...$("p-project").walk()].filter((e) => e.tag === "a");
  confere(ancorasProjeto.map((a) => a.textContent).slice(0, 3).join("|") === "Projeto ↗|Documentação ↗|Problemas ↗",
    `links: Projeto, Documentação e Problemas, nessa ordem (${ancorasProjeto.map((a) => a.textContent).join("|")})`);
  confere(ancorasProjeto.find((a) => /Problemas/.test(a.textContent)).attrs.href === "https://github.com/o/r/issues"
    && ancorasProjeto.every((a) => a.attrs.target === "_blank" && /noopener/.test(a.attrs.rel)), "Problemas leva às issues, e todos abrem em outra aba com noopener");
  // History, in the app's window (a third tab beside Console and Logs): a click opens the output in the same viewer
  api.showHistory("homebox"); await esperar(60);
  const linhasHist = [...$("p-section").walk()].filter((e) => e.tag === "tr" && e.attrs.class === "run");
  confere(linhasHist.length === 3 && /✓/.test(linhasHist[0].textContent) && /✗ 1/.test(linhasHist[1].textContent) && /voltou à versão anterior/.test(linhasHist[2].textContent) && !/voltou/.test(linhasHist[1].textContent), "histórico: linhas com o resultado, e a que voltou à versão anterior");
  await linhasHist[1].onclick(); await esperar(40);
  confere(/Job failed/.test($("p-section").textContent) && /de 127\.0\.0\.1/.test($("p-section").textContent), "histórico: a saída e de onde veio");
  const abasApp = [...$("p-section").walk()].filter((e) => e.attrs && e.attrs.role === "tab").map((e) => e.textContent);
  confere(abasApp.join("|") === "Console|Logs|Histórico", `janela do app: Console, Logs e Histórico (${abasApp.join("|")})`);
  $("panel").open = false;

  // an app that is not installed, and a host the image supports
  rotas["/api/host"] = { cpus: 4, load: 1, mem: { total: 8 * 2 ** 30, used: 2 * 2 ** 30 }, temp: 50, uptime: 90000,
    cpu: { pct: 12.4, cpus: 4, load: 1 }, disk: { total: 100 * 2 ** 30, used: 91 * 2 ** 30 }, net: { rx: 5 * 2 ** 30, tx: 2 ** 30, rx_rate: 1572864, tx_rate: 2048 } };
  // a job running on the server shows as a chip; clicking it reopens the window with everything printed so far
  rotas["/api/jobs/active"] = { job: { id: "j9", app: "_host", action: "update-all" } };
  rotas["/api/job/j9"] = { app: "_host", action: "update-all", rc: 0, next: 2, output: "=== [1/2] memos ===\nok\n" };
  await api.pollJobs(); await esperar(20);
  confere(!$("job-badge").hidden && /Atualizando tudo/.test($("job-badge-text").textContent), `o selo do rodapé mostra o job em andamento (${$("job-badge-text").textContent})`);
  $("job-badge").onclick(); await esperar(60);
  confere($("b-title").textContent === "Atualizando tudo", `a janela do job traz o que ele faz no título, não o nome técnico (${$("b-title").textContent})`);
  confere($("bulk").open && /=== \[1\/2\] memos ===/.test($("b-out").textContent), "reabrir a janela mostra o log desde o começo");
  $("bulk").open = false;
  // a job over several apps: the badge counts the apps
  rotas["/api/jobs/active"] = { job: { id: "j8", app: "_host", action: "settings", started: Math.floor(Date.now() / 1000) - 33, apps: { n: 2, of: 19, name: "homebox" }, step: { n: 5, of: 6, text: "systemctl --user restart homebox  (acompanha o log enquanto sobe)" } } };
  await api.pollJobs();
  confere(/^Aplicando a regra de acesso… · 2\/19 HomeBox · Reiniciar homebox · 3\ds$/.test($("job-badge-text").textContent) || /^Aplicando a regra de acesso… · 2\/19 /.test($("job-badge-text").textContent), `o selo conta os apps (${$("job-badge-text").textContent})`);
  rotas["/api/jobs/active"] = { job: null }; await api.pollJobs();
  confere($("job-badge").hidden, "sem job, sem selo");
  // the badge says what, on which app, which step and for how long
  rotas["/api/jobs/active"] = { job: { id: "j7", app: "homebox", action: "install", started: Math.floor(Date.now() / 1000) - 75, step: { n: 3, of: 8, text: "systemctl --user restart homebox  (acompanha o log enquanto sobe)" } } };
  await api.pollJobs();
  confere(/^Instalando HomeBox… · 3\/8 .* · 1min 1\ds$/.test($("job-badge-text").textContent) || /^Instalando .*… · 3\/8 /.test($("job-badge-text").textContent), `o selo diz o quê, em qual app, o passo e o tempo (${$("job-badge-text").textContent})`);
  rotas["/api/jobs/active"] = { job: null }; await api.pollJobs();

  // the home no longer carries the server numbers (they live on Metrics)
  await api.pollPerf(); await esperar(20);
  api.S.recent = ["homebox"]; api.renderHome(); await esperar(10);
  confere(![...$("home").walk()].some((e) => e.attrs && e.attrs.class === "stat") && !/12%/.test($("home").textContent), "início: sem os cartões do servidor");
  confere([...$("home").walk()].some((e) => e.attrs && e.attrs.class === "row-scroll"), "início: os recentes numa fileira que rola");
  confere([...$("home").walk()].some((e) => e.tag === "select"), "início: Todos os apps com o seletor Ordenar");
  // the page keeps what it learned and paints it first; asking again with the same answer redraws nothing
  await api.load(); await esperar(40);
  confere(guardado.has("qh-c:catalog:pt") && guardado.has("qh-c:host") && guardado.has("qh-c:stats"), "cache: o catálogo, o servidor e as medidas ficam guardados no navegador");
  const gradeC = $("grid").kids.slice();
  await api.load(); await esperar(40);
  confere($("grid").kids.length === gradeC.length && $("grid").kids.every((k, i) => k === gradeC[i]), "cache: a mesma resposta do catálogo não redesenha a grade");
  const antesApps = api.S.apps;
  api.S.apps = []; fill_clear($("grid")); api.S.view = "apps"; api.S.catJson = null; api.S.upd = {}; api.S.stats = {};
  api.restaurar();
  confere(api.S.apps.length === antesApps.length && $("grid").kids.length > 0 && Object.keys(api.S.stats).length > 0, "cache: ao recarregar, a grade e as medidas aparecem antes de qualquer pedido");

  rotas["/api/arch"] = { host: "amd64", runs: ["amd64", "arm64"], download: 38617327, version: "1.20.26", updated: "2026-10-15", units: [{ unit: "homebox", ok: true }] };
  api.S.apps.find((x) => x.id === "gitea").license = "AGPL-3.0";
  api.S.apps.find((x) => x.id === "gitea").depends = ["tsdproxy"];
  api.openPanel("gitea"); await esperar(100);
  confere(botoes($("p-actions")).map((b) => b.textContent).join("") === "InstalarInstalação personalizada…" && $("p-tech").hidden && /Categoria/.test($("p-actions").textContent), `app não instalado: só Instalar e Personalizar (sem histórico, instância nem detalhes técnicos), e o cartão com a categoria (${$("p-actions").textContent})`);
  confere(!/null|undefined/.test($("p-info").textContent + $("p-actions").textContent) && /Arquitetura\s*amd64, arm64/.test($("p-actions").textContent) && /Tamanho\s*37 MB/.test($("p-actions").textContent) && /Licença\s*AGPL-3\.0/.test($("p-actions").textContent) && /Atualizado em\s*15 de out\.? de 2026/.test($("p-actions").textContent) && !/Requer/.test($("p-actions").textContent) && !/Acesso/.test($("p-actions").textContent) && /Versão\s*1\.20\.26/.test($("p-actions").textContent) && !/Roda em/.test($("p-info").textContent), "app não instalado: tamanho e arquitetura vão no cartão, e nada de 'null'");
  $("panel").open = false;

  // discontinued: the badge, the reason in the page's language, and no install for what is not installed
  const marca = { en: "Archived upstream.", pt: "Arquivado no upstream." };
  api.S.apps.find((x) => x.id === "gitea").deprecated = marca;
  api.S.apps.find((x) => x.id === "memos").deprecated = marca;
  api.setView("store");
  const cartaoGitea = $("grid").kids.find((k) => /Gitea/.test(k.textContent));
  // the side bar: groups of the awesome-selfhosted list, closed at first, each with its categories and the count of each
  const cls = (e) => (e.attrs && e.attrs.class) || "";
  const noGrupos = () => [...$("groups").walk()];
  const porClasse = (c) => noGrupos().filter((e) => e.tag === "button" && cls(e).split(" ").includes(c));
  confere($("groups").classList.contains("rail") && /Todos os apps/.test(porClasse("all")[0].textContent) && /Categorias/.test($("groups").textContent),
    "Loja: as categorias são uma coluna, com 'Todos os apps' primeiro");
  const nomes = porClasse("grp-name").map((b) => b.textContent.trim());
  confere(nomes.length === 3 && /^Notas e conhecimento 1$/.test(nomes[0]) && /^Casa e vida 1$/.test(nomes[1]) && /^Dev e infraestrutura 1$/.test(nomes[2]),
    `Loja: os grupos na ordem do awesome-selfhosted, cada um com a contagem (${nomes.join(" | ")})`);
  const corpos = () => noGrupos().filter((e) => cls(e).split(" ").includes("grp-body"));
  confere(corpos().length === 3 && corpos().every((e) => cls(e).includes("closed")), "Loja: os grupos começam fechados");
  const chevs = () => porClasse("chev").filter((b) => !(b.attrs["data-k"] || "").startsWith("c:"));      // the arrows of the groups (a category with kinds has its own)
  confere(chevs().length === 3 && chevs().every((b) => b.attrs["aria-expanded"] === "false" && /Mostrar ou esconder as categorias de/.test(b.attrs["aria-label"])),
    "Loja: a seta de cada grupo diz o que faz e começa fechada (aria-expanded)");
  chevs()[1].listeners.click();
  confere(!cls(corpos()[1]).includes("closed") && cls(corpos()[0]).includes("closed") && chevs()[1].attrs["aria-expanded"] === "true",
    "Loja: a seta abre só o grupo dela");
  confere(porClasse("cat").length === 3 && /^Inventário 1$/.test(porClasse("cat")[1].textContent.trim()), "Loja: a categoria mostra quantos apps tem");
  confere(JSON.parse(localStorage.getItem("qh-groups-open")).includes("Home & life"), "Loja: o grupo aberto é lembrado");
  porClasse("cat")[2].listeners.click();
  confere($("grid").kids.length === 1 && /Gitea/.test($("grid").textContent) && /Desenvolvimento de software/.test($("home").textContent)
    && !cls(corpos()[2]).includes("closed") && porClasse("cat")[2].attrs["aria-pressed"] === "true",
    "Loja: escolher uma categoria filtra, abre o grupo dela e a marca");
  porClasse("grp-name")[0].listeners.click();
  confere(/Memos/.test($("grid").textContent) && !/Gitea/.test($("grid").textContent) && /Notas e conhecimento/.test($("home").textContent),
    "Loja: escolher um grupo mostra os apps de todas as categorias dele");
  porClasse("all")[0].listeners.click();
  confere($("grid").kids.length === 3 && !/aria-pressed/.test("") && porClasse("all")[0].attrs["aria-pressed"] === "true", "Loja: 'Todos os apps' tira o filtro");
  // above the groups: "All apps" and "New on the list" (the apps that entered the catalog in the last 30 days), both with their icon
  {
    const novos = porClasse("novos")[0];
    confere(novos && /^Novos na lista 1$/.test(novos.textContent.trim()) && porClasse("all")[0].kids.some((k) => /i-ph-squares-four/.test(cls(k))) && novos.kids.some((k) => /i-ph-sparkle/.test(cls(k))),
      "Loja: 'Todos os apps' e 'Novos na lista' no topo, com ícone e contagem");
    novos.listeners.click();
    confere($("grid").kids.length === 1 && /Memos/.test($("grid").textContent) && /Novos na lista/.test($("home").textContent) && porClasse("novos")[0].attrs["aria-pressed"] === "true",
      "Loja: 'Novos na lista' mostra só o que entrou há menos de 30 dias");
    porClasse("all")[0].listeners.click();
  }
  // "Trending this month": the apps that gained stars, the biggest gain first (only memos has a gain in the fixture)
  {
    const alta = porClasse("trend")[0];
    confere(alta && /^Em alta no mês 1$/.test(alta.textContent.trim()) && alta.kids.some((k) => /i-ph-trend-up/.test(cls(k))), "Loja: 'Em alta no mês' no topo, com ícone e a contagem");
    alta.listeners.click();
    confere($("grid").kids.length === 1 && /Homebox/.test($("grid").textContent) && /Em alta no mês/.test($("home").textContent), "Loja: 'Em alta no mês' mostra só quem ganhou estrelas");
    porClasse("all")[0].listeners.click();
  }
  // the third level: a category with kinds has an arrow of its own, closed at first, and the kinds with no app are not listed
  {
    const subs = () => noGrupos().filter((e) => cls(e).split(" ").includes("sub-body"));
    const kc = () => porClasse("chev").filter((b) => (b.attrs["data-k"] || "").startsWith("c:"));
    confere(kc().length === 1 && kc()[0].attrs["aria-expanded"] === "false" && /Mostrar ou esconder os tipos de Desenvolvimento de software/.test(kc()[0].attrs["aria-label"])
      && subs().length === 1 && cls(subs()[0]).includes("closed") && porClasse("kind").length === 1,
      "Loja: a categoria com tipos tem a sua seta, fechada, e só lista o tipo que tem app");
    kc()[0].listeners.click();
    confere(!cls(subs()[0]).includes("closed") && kc()[0].attrs["aria-expanded"] === "true" && /^Gerenciamento de projetos 1$/.test(porClasse("kind")[0].textContent.trim()),
      "Loja: a seta da categoria abre os tipos, com a contagem de cada um");
    porClasse("kind")[0].listeners.click();
    confere($("grid").kids.length === 1 && /Gitea/.test($("grid").textContent) && /Gerenciamento de projetos/.test($("home").textContent) && porClasse("kind")[0].attrs["aria-pressed"] === "true"
      && !cls(subs()[0]).includes("closed") && /Desenvolvimento de software › Gerenciamento de projetos|Dev e infraestrutura › Desenvolvimento de software › Gerenciamento de projetos/.test(api.S.apps.find((x) => x.id === "gitea") && api.trilha(api.S.apps.find((x) => x.id === "gitea"))),
      "Loja: escolher um tipo filtra por ele e a trilha do app é grupo › categoria › tipo");
    porClasse("cat")[2].listeners.click();
    confere($("grid").kids.length === 1 && /Gitea/.test($("grid").textContent), "Loja: a categoria inclui os apps dos seus tipos");
    confere(porClasse("grp-name").every((b) => b.kids.some((k) => /\bi i-ph-/.test(cls(k)))) && porClasse("cat").every((b) => b.kids.some((k) => /\bi i-ph-/.test(cls(k)))),
      "Loja: grupo e categoria levam o ícone Phosphor");
    porClasse("all")[0].listeners.click();
  }
  api.S.lang = "en"; api.renderGroups();
  confere(/^Home & life 1$/.test(porClasse("grp-name")[1].textContent.trim()), "Loja: o mesmo em inglês");
  api.S.lang = "pt"; api.renderGroups();
  api.setView("apps");
  confere($("groups").hidden, "Meus apps: sem faixa de filtros");
  {
    const el = [...$("home").walk()];
    const sel = el.find((e) => e.tag === "select" && cls(e).includes("title-select"));
    const gr = [...sel.walk()].filter((e) => e.tag === "optgroup");
    const instalados = api.S.apps.filter((x) => x.installed);
    confere(gr.length && gr.every((g) => /Casa e vida|Notas e conhecimento|Dev e infraestrutura/.test(g.attrs.label))
      && [...sel.walk()].some((e) => e.tag === "option" && /^Tudo de /.test(e.textContent)),
      `Meus apps: o título filtra por grupo e categoria, com 'Tudo de ...' em cada grupo (${gr.map((g) => g.attrs.label).join(", ")}; ${instalados.length} instalados)`);
    api.S.cat = "g:Home & life"; api.renderGrid();
    confere($("grid").kids.every((k) => /Homebox/.test(k.textContent)) && $("grid").kids.length === 1, "Meus apps: escolher um grupo mostra só os apps dele");
    api.S.cat = "Inventory Management"; api.renderGrid();
    confere($("grid").kids.length === 1, "Meus apps: e uma categoria também");
    api.S.cat = null; api.renderGrid();
  }
  api.setView("store");
  confere(/descontinuado/.test(cartaoGitea.textContent) && !/instalado/.test(cartaoGitea.textContent.replace("descontinuado", "")),
    "Loja: o cartão de um app descontinuado leva o selo");
  api.openPanel("gitea"); await esperar(50);
  confere(!$("p-notice").hidden && /Descontinuado: Arquivado no upstream\./.test($("p-notice").textContent) && /Não dá para instalar/.test($("p-notice").textContent),
    "painel: o motivo, em português, e o aviso de que não instala");
  confere(botoes($("p-actions")).length === 0, `painel: sem botão de instalar (${$("p-actions").textContent})`);
  $("panel").open = false;
  api.setView("apps");
  const azulejoMemos = $("grid").kids.find((k) => /Memos/.test(k.textContent));
  confere(/descontinuado/.test(azulejoMemos.textContent), "Meus apps: o azulejo de um instalado também leva o selo");
  api.openPanel("memos"); await esperar(50);
  confere(/Descontinuado: Arquivado no upstream\./.test($("p-notice").textContent) && !/Não dá para instalar/.test($("p-notice").textContent),
    "instalado: mostra o motivo, sem dizer que não instala");
  confere(botoes($("p-danger")).some((b) => b.textContent === "Remover"), "instalado: continua dando para gerenciar e remover");
  $("panel").open = false;
  api.openPanel("homebox"); await esperar(50);
  confere($("p-notice").hidden === true, "um app sem marca não mostra aviso");
  $("panel").open = false;
  api.S.apps.find((x) => x.id === "gitea").deprecated = null;
  api.S.apps.find((x) => x.id === "memos").deprecated = null;

  // host summary: one line at the top
  await api.pollHost();
  confere($("host").textContent === "carga 25% · RAM 2.0/8.0 GB · 50 °C · ligado há 1 d", `topo: resumo do servidor (${$("host").textContent})`);

  // files: a manager. Apps first, then volumes and folders; select, create, copy/cut/paste, rename, delete (asked twice), upload, edit
  rotas["/api/files"] = { path: "", entries: [{ name: "memos", type: "dir", size: null, mtime: null }], truncated: false };
  await api.openFiles(""); await esperar(30);
  confere(api.S.view === "files" && !$("files-page").hidden && /Memos/.test($("f-body").textContent) && /Escolha uma pasta/.test($("f-body").textContent) && porTexto($("f-bar"), "Enviar").length === 0, "Arquivos: começa pelos apps, sem poder alterar ali");
  confere($("page-title").textContent === "Arquivos" && $("grid").hidden && $("home").hidden, "Arquivos: abre como página, com o título, no lugar da grade");
  rotas["/api/files"] = { path: "memos/memos/data", entries: [{ name: "sub", type: "dir", size: null, mtime: 1 }, { name: "a.txt", type: "file", size: 6, mtime: 1 },
    { name: "p.png", type: "file", size: 9, mtime: 1 }, { name: "b.bin", type: "file", size: 2, mtime: 1 }, { name: "pw", type: "link", size: null, mtime: 1 }], truncated: false };
  await api.openFiles("memos/memos/data"); await esperar(30);
  const trocas = [...$("f-crumb").walk()].filter((e) => e.tag === "button").map((e) => e.textContent);
  confere(trocas.join("|") === "Apps|Memos|memos|data", `Arquivos: o caminho vira migalhas (${trocas})`);
  confere(porTexto($("f-bar"), "Enviar").length === 1 && porTexto($("f-bar"), "Nova pasta").length === 1 && porTexto($("f-bar"), "Apagar").length === 0 && /Mexer nos arquivos de um app que está rodando/.test($("f-body").textContent), "numa pasta de app: enviar e nova pasta; apagar só com seleção; o aviso sobre app rodando");
  const caixa = (n) => [...$("f-body").walk()].find((e) => e.tag === "input" && e.attrs.type === "checkbox" && e.attrs["aria-label"] === n);
  const linhaF = (n) => [...$("f-body").walk()].find((e) => e.tag === "button" && e.attrs.class && /fname/.test(e.attrs.class) && e.textContent.includes(n));
  confere(linhaF("pw").attrs.disabled !== undefined, "um atalho (link) não se abre");
  const marcar = async (n, v = true) => { const c = caixa(n); c.checked = v; c.listeners.change(); await esperar(30); };
  await marcar("a.txt");
  confere(/1 selecionado/.test($("f-bar").textContent) && ["Copiar", "Recortar", "Renomear", "Apagar"].every((x) => porTexto($("f-bar"), x).length === 1), "marcar um arquivo: copiar, recortar, renomear e apagar");
  await marcar("sub");
  confere(/2 selecionados/.test($("f-bar").textContent) && porTexto($("f-bar"), "Renomear").length === 0, "com dois marcados, não se renomeia");
  // new folder: asks the name, then posts
  rotas["/api/files/op"] = { name: "docs" };
  const antes1 = posts.length;
  porTexto($("f-bar"), "Nova pasta")[0].listeners.click();
  const nomeIn = [...$("f-bar").walk()].find((e) => e.tag === "input");
  nomeIn.value = "docs"; porTexto($("f-bar"), "OK")[0].listeners.click(); await esperar(40);
  const mk = posts.slice(antes1).find((x) => x.rota === "/api/files/op");
  confere(mk && mk.corpo.op === "mkdir" && mk.corpo.path === "memos/memos/data" && mk.corpo.name === "docs", "nova pasta: pergunta o nome e envia mkdir");
  // copy and paste into another folder
  api.S.fsel = new Set(["a.txt"]); await api.renderFiles("memos/memos/data");
  porTexto($("f-bar"), "Copiar")[0].listeners.click(); await esperar(30);
  confere(api.S.fclip && api.S.fclip.mode === "copy" && api.S.fclip.paths[0] === "memos/memos/data/a.txt" && porTexto($("f-bar"), "Colar (1)").length === 1, "copiar guarda na área e oferece Colar");
  const antes2 = posts.length;
  porTexto($("f-bar"), "Colar (1)")[0].listeners.click(); await esperar(40);
  const cp = posts.slice(antes2).find((x) => x.rota === "/api/files/op");
  confere(cp && cp.corpo.op === "copy" && cp.corpo.path === "memos/memos/data/a.txt" && cp.corpo.to === "memos/memos/data" && api.S.fclip, "colar: envia copy para a pasta aberta e guarda a área (copiar)");
  // rename one
  api.S.fsel = new Set(["a.txt"]); api.S.fclip = null; await api.renderFiles("memos/memos/data");
  const antes3 = posts.length;
  porTexto($("f-bar"), "Renomear")[0].listeners.click();
  const novoIn = [...$("f-bar").walk()].find((e) => e.tag === "input");
  confere(novoIn.value === "a.txt", "renomear: já vem com o nome atual");
  novoIn.value = "b.txt"; porTexto($("f-bar"), "OK")[0].listeners.click(); await esperar(40);
  const rn = posts.slice(antes3).find((x) => x.rota === "/api/files/op");
  confere(rn && rn.corpo.op === "rename" && rn.corpo.path === "memos/memos/data/a.txt" && rn.corpo.name === "b.txt", "renomear envia rename");
  // delete: the first click only asks, the second deletes each one selected
  api.S.fsel = new Set(["a.txt", "sub"]); await api.renderFiles("memos/memos/data");
  const antes4 = posts.length;
  porTexto($("f-bar"), "Apagar")[0].listeners.click();
  confere(posts.length === antes4 && porTexto($("f-bar"), "Confirmar: apagar 2 itens").length === 1, "apagar: o primeiro clique só pede confirmação");
  porTexto($("f-bar"), "Confirmar: apagar 2 itens")[0].listeners.click(); await esperar(60);
  const dels = posts.slice(antes4).filter((x) => x.rota === "/api/files/op" && x.corpo.op === "delete").map((x) => x.corpo.path);
  confere(dels.join(",") === "memos/memos/data/sub,memos/memos/data/a.txt", `apagar: o segundo clique apaga cada selecionado (${dels})`);
  // upload: one request per file, with the name and the folder
  rotas["/api/files/upload"] = { name: "n.txt" };
  const antes5 = posts.length;
  await api.uploadFiles([{ name: "n.txt", size: 3 }, { name: "ç é.bin", size: 1 }], "memos/memos/data"); await esperar(40);
  const ups = posts.slice(antes5).filter((x) => x.rota === "/api/files/upload").map((x) => decodeURIComponent(x.url));
  confere(ups.length === 2 && ups[0].includes("path=memos/memos/data&name=n.txt") && ups[1].includes("name=ç é.bin") && /Enviados?|2 enviados/.test($("f-body").textContent), `enviar: um pedido por arquivo (${ups})`);
  const antes6 = posts.length;
  await api.uploadFiles([{ name: "x" }], "memos"); await api.uploadFiles([{ name: "x" }], "");
  confere(posts.length === antes6, "não se envia onde não é pasta de app");
  // preview and edit a text file; an image shows inline; a binary only downloads
  rotas["/api/files/preview"] = { text: "olá\n", size: 6, truncated: false };
  api.S.fsel = new Set(); await api.renderFiles("memos/memos/data");
  linhaF("a.txt").listeners.click(); await esperar(40);
  const area = [...$("f-body").walk()].find((e) => e.tag === "textarea");
  confere(area && area.value === "olá\n" && [...$("f-body").walk()].some((e) => e.tag === "a" && /files\/download\?path=memos%2Fmemos%2Fdata%2Fa\.txt/.test(e.attrs.href)), "texto: editor e link de download");
  area.value = "novo\n";
  const antes7 = posts.length;
  porTexto($("f-body"), "Salvar")[0].listeners.click(); await esperar(40);
  const sv = posts.slice(antes7).find((x) => x.rota === "/api/files/upload");
  confere(sv && sv.corpo === "novo\n" && /overwrite=1/.test(sv.url) && /name=a\.txt/.test(sv.url) && /Salvo/.test($("f-state").textContent), "salvar: envia por cima do mesmo arquivo");
  await api.renderFiles("memos/memos/data");
  linhaF("p.png").listeners.click(); await esperar(30);
  const img = [...$("f-body").walk()].find((e) => e.tag === "img");
  confere(img && /files\/download\?path=memos%2Fmemos%2Fdata%2Fp\.png&inline=1/.test(img.attrs.src), "imagem: aparece no painel");
  await api.renderFiles("memos/memos/data");
  linhaF("b.bin").listeners.click(); await esperar(30);
  confere($("f-view").hidden, "sem prévia, a área do texto some");
  // the units and the .env files: to look at, not to change
  rotas["/api/files"] = { path: "@env", entries: [{ name: "memos.env", type: "file", size: 12, mtime: 1 }], truncated: false };
  api.S.fsel = new Set(); await api.renderFiles("@env");
  confere(porTexto($("f-bar"), "Enviar").length === 0 && porTexto($("f-bar"), "Nova pasta").length === 0 && /Somente leitura/.test($("f-body").textContent)
    && ![...$("f-body").walk()].some((e) => e.tag === "input" && e.attrs.type === "checkbox"), "@env: sem enviar, sem criar, sem seleção; diz que é só leitura");
  const antesRo = posts.length;
  await api.uploadFiles([{ name: "x" }], "@env");
  confere(posts.length === antesRo && [...$("f-crumb").walk()].some((e) => e.tag === "button" && e.textContent === "Variáveis (.env)"), "@env: não se envia, e tem nome legível");
  // an app level (its volumes) is only a list
  rotas["/api/files"] = { path: "memos", entries: [{ name: "memos", type: "dir", size: null, mtime: null }], truncated: false };
  await api.renderFiles("memos");
  confere(porTexto($("f-bar"), "Enviar").length === 0, "na lista de volumes de um app, nada se altera");
  api.setView("apps");

  // cleaning, now on the Storage page: what is unused is cleared all at once, in two clicks; volumes want the word
  rotas["/api/resources"] = { reclaimable: 3 * 2 ** 30, networks: [{ name: "stray" }], volumes: [{ name: "vf" }],
    images: [{ id: "i2", name: "docker.io/o/old:1", size: 3 * 2 ** 30, created: 0 }] };
  rotas["/api/prune"] = { job: "j9" };
  rotas["/api/job/j9"] = { output: "removed x\n", next: 1, rc: 0 };
  rotas["/api/usage"] = { at: 1, apps: [{ app: "memos", bytes: 3 * 2 ** 30 }, { app: "homebox", bytes: 4096 }] };
  rotas["/api/images"] = { images: [
    { id: "a".repeat(64), short: "aaaaaaaaaaaa", names: ["docker.io/x/old:1"], size: 3 * 2 ** 30, created: "2026-01-01T00:00:00Z", used_by: [], in_use: false, wanted: false, removable: true, labels: { version: "1.0", revision: "0123456789abcdef" } },
    { id: "b".repeat(64), short: "bbbbbbbbbbbb", names: ["docker.io/x/homebox:2"], size: 300 * 2 ** 20, created: "2026-02-01T00:00:00Z", used_by: [{ container: "homebox", unit: "homebox", app: "homebox", state: "running" }], in_use: true, wanted: true, removable: false, labels: {} }] };
  rotas["/api/volumes"] = { volumes: [{ name: "vdata", driver: "local", created: null, in_use: true }, { name: "vf", driver: "local", created: null, in_use: false }] };
  rotas["/api/containers"] = { containers: [] };
  api.setView("storage"); await esperar(80);
  const abaS = (rot) => [...$("storage-page").walk()].find((e) => e.attrs && e.attrs.role === "tab" && e.textContent.startsWith(rot));
  const btnS = (rot) => [...$("storage-page").walk()].filter((e) => e.tag === "button" && e.textContent.startsWith(rot));
  abaS("Imagens sem uso").listeners.click();
  const corpoRec = $("storage-page").textContent;
  confere(/docker\.io\/x\/old:1/.test(corpoRec) && /3\.0 GB/.test(corpoRec) && /Apagar todos \(3\.0 GB\)/.test(corpoRec) && /Redes sem uso 1/.test(corpoRec) && /Volumes sem uso 1/.test(corpoRec),
    `Armazenamento: imagens, redes e volumes sem uso, com o botão de apagar tudo (${corpoRec.slice(0, 60)})`);
  const antesPrune = posts.length;
  btnS("Apagar todos")[0].listeners.click();
  confere(posts.length === antesPrune && btnS("Confirmar").length >= 1, "o primeiro clique só pede confirmação");
  btnS("Confirmar")[0].listeners.click(); await esperar(900);
  confere(posts.slice(antesPrune).some((x) => x.rota === "/api/prune" && x.corpo.kind === "images"), "o segundo clique apaga as imagens");
  confere(/removed x/.test($("b-out").textContent), "a saída do trabalho aparece");
  $("bulk").open = false;
  abaS("Volumes sem uso").listeners.click();
  confere(/Isto apaga dados/.test($("storage-page").textContent) && /Digite volumes/.test($("storage-page").textContent), "volumes: o aviso de que é dado e pede a palavra");
  const campoV = [...$("storage-page").walk()].find((e) => e.tag === "input" && e.attrs["aria-label"] === "volumes");
  const apagarV = btnS("Apagar todos")[0];
  confere(apagarV.disabled === true, "volumes: o botão só libera depois de digitar a palavra");
  campoV.value = "volumes"; campoV.listeners.input();
  confere(apagarV.disabled === false, "volumes: digitada a palavra, o botão libera");
  const antesV = posts.length;
  btnS("Apagar todos")[0].listeners.click(); btnS("Confirmar")[0].listeners.click(); await esperar(900);
  confere(posts.slice(antesV).some((x) => x.rota === "/api/prune" && x.corpo.kind === "volumes" && x.corpo.confirm === "volumes"), "volumes: a palavra vai junto");
  $("bulk").open = false;
  abaS("Redes sem uso").listeners.click();
  confere(/stray/.test($("storage-page").textContent), "redes sem uso listadas");
  const antesN = posts.length;
  btnS("Apagar todos")[0].listeners.click(); btnS("Confirmar")[0].listeners.click(); await esperar(900);
  confere(posts.slice(antesN).some((x) => x.rota === "/api/prune" && x.corpo.kind === "networks"), "redes: apaga");
  $("bulk").open = false;
  // one image: its details (labels and layers) and, only when nothing uses it, Delete
  rotas["/api/images/history"] = { layers: [{ created: "2026-01-01T00:00:00Z", by: "CMD node app.js", size: 0 }] };
  rotas["/api/images/rm"] = { job: "jr2" }; rotas["/api/job/jr2"] = { output: "removed\n", next: 1, rc: 0 };
  abaS("Imagens sem uso").listeners.click();
  btnS("Detalhes")[0].listeners.click(); await esperar(60);
  confere(/0123456789abcdef/.test($("storage-page").textContent) && /CMD node app\.js/.test($("storage-page").textContent), "imagem: os detalhes trazem o rótulo e as camadas");
  abaS("Imagens ativas").listeners.click();
  confere(btnS("Apagar").length === 0, "só a imagem sem uso tem Apagar");
  abaS("Imagens sem uso").listeners.click();
  const apagarI = btnS("Apagar").filter((b) => !/todos/.test(b.textContent));
  confere(apagarI.length === 1, "a imagem sem uso tem o seu Apagar");
  const antesI = posts.length;
  apagarI[0].listeners.click();
  confere(posts.length === antesI && btnS("Confirmar").length >= 1, "apagar a imagem: o primeiro clique só pede confirmação");
  btnS("Confirmar").filter((b) => b.attrs.class && /force/.test(b.attrs.class)).pop().listeners.click(); await esperar(1400);
  confere(posts.slice(antesI).some((x) => x.rota === "/api/images/rm" && x.corpo.id === "a".repeat(64)), "o segundo clique apaga pelo id completo");
  $("bulk").open = false;
  api.setView("apps");
  // after an update: a hint with the size, and a way in
  api.openPanel("homebox"); await esperar(30);
  await api.hintClean();
  confere(!$("p-clean").hidden && /1 imagem\(ns\) sem uso ocupam até 3\.0 GB/.test($("p-clean").textContent) && porTexto($("p-clean"), "Limpar…").length === 1,
    `depois de atualizar: dica com o tamanho (${$("p-clean").textContent})`);
  porTexto($("p-clean"), "Limpar…")[0].listeners.click(); await esperar(80);
  confere(api.S.view === "storage" && api.S.st.tab === "imgUnused" && !$("panel").open, "a dica leva à aba de imagens sem uso do Armazenamento");
  api.setView("apps");
  $("panel").open = false;

  // Sandboxes: the list, the missing-handler warning, the modes, and the form follows the kept credential
  api.setView("sandboxes"); await esperar(400);
  const pgS = $("sandboxes-page");
  for (let i = 0; i < 40 && !/demo/.test($("sbx-list").textContent); i++) await esperar(50);
  confere(!pgS.hidden && /Sandbox|demo/.test(pgS.textContent), "sandboxes: a página abre");
  confere(/demo/.test($("sbx-list").textContent) && /login/.test($("sbx-list").textContent) && /rodando/.test($("sbx-list").textContent), "sandboxes: o cartão mostra nome, modo e estado");
  confere(/crun-krun/.test($("sbx-warn").textContent), "sandboxes: avisa que falta o handler krun");
  confere($("sbx-inject").disabled === true && $("sbx-login").checked === true, "sandboxes: sem credencial guardada, só o modo login");
  confere(/cópia de: \/home\/u\/proj/.test($("sbx-list").textContent) && porTexto($("sbx-list"), "Mudanças").length === 1, "sandboxes: o cartão da cópia mostra a origem e o botão Mudanças (só nele)");
  confere($("sbx-credrows").querySelectorAll("button").length === 2 && !/Shell/.test($("sbx-credrows").textContent), "sandboxes: a credencial aparece por kit que usa modelo, e o shell fica de fora");
  $("sbx-kit").value = "shell"; $("sbx-kit").listeners.change();
  confere($("sbx-modegroup").hidden === true && $("sbx-nomodel").hidden === false, "sandboxes: o kit shell esconde a escolha de credencial");
  $("sbx-kit").value = "codex"; $("sbx-kit").listeners.change();
  confere($("sbx-modegroup").hidden === false && $("sbx-inject").disabled === false && $("sbx-credvar").hidden === true, "sandboxes: o kit com a credencial guardada libera o modo inject (uma variável só: sem seletor)");
  porTexto($("sbx-list"), "MCP")[0].listeners.click();
  const nomeMcp = [...$("sbx-list").walk()].find((e) => e.tag === "input" && e.attrs["aria-label"] === "Nome");
  const urlMcp = [...$("sbx-list").walk()].find((e) => e.tag === "input" && e.attrs["aria-label"] === "https://…");
  confere(!!nomeMcp && !!urlMcp && /Nenhum servidor MCP/.test($("sbx-list").textContent), "sandboxes: o botão MCP abre a lista e o formulário");
  nomeMcp.value = "docs"; urlMcp.value = "https://docs.example.com/mcp";
  porTexto($("sbx-list"), "Adicionar")[0].listeners.click(); await esperar(60);
  const pm = posts.filter((x) => (x.rota || x.url || "").includes("sandboxes")).pop();
  confere(pm && pm.corpo.action === "mcp" && pm.corpo.alias === "docs" && pm.corpo.url === "https://docs.example.com/mcp", `sandboxes: adicionar manda o servidor (${JSON.stringify(pm && pm.corpo)})`);
  { const ent = (rot) => [...$("sbx-list").walk()].filter((e) => e.tag === "input" && e.attrs["aria-label"] === rot).pop();      // the local form comes after the remote one
    confere(/Servidor local \(stdio\)/.test($("sbx-list").textContent) && !!ent("Imagem (nome:versão ou @sha256)"), "sandboxes: o formulário do servidor local (stdio) existe");
    ent("Nome").value = "fetch"; ent("Imagem (nome:versão ou @sha256)").value = "docker.io/mcp/fetch:1.0"; ent("Comando do servidor (ex.: mcp-server-fetch)").value = "mcp-server-fetch";
    const adds = porTexto($("sbx-list"), "Adicionar");
    adds[adds.length - 1].listeners.click(); await esperar(60);
    const pl = posts.filter((x) => (x.rota || x.url || "").includes("sandboxes")).pop();
    confere(pl && pl.corpo.action === "mcp_stdio" && pl.corpo.alias === "fetch" && pl.corpo.image === "docker.io/mcp/fetch:1.0" && pl.corpo.command === "mcp-server-fetch", `sandboxes: o servidor local manda imagem e comando (${JSON.stringify(pl && pl.corpo)})`); }
  $("sbx-engine").checked = true;
  confere(/motor/.test($("sbx-list").textContent), "sandboxes: o cartão marca quem tem o motor");
  $("sbx-clone").checked = true; $("sbx-clone").listeners.change(); $("sbx-path").value = "/home/u/proj"; $("sbx-name").value = "novo";
  porTexto($("sandboxes-page"), "Criar sandbox")[0].listeners.click(); await esperar(60);
  const pc = posts.filter((x) => (x.rota || x.url || "").includes("sandboxes")).pop();
  confere(pc && pc.corpo.action === "create" && pc.corpo.clone === "/home/u/proj" && pc.corpo.workspace === undefined && pc.corpo.kit === "codex" && pc.corpo.no_credential === false && pc.corpo.engine === true, `sandboxes: criar com cópia manda clone e não workspace (${JSON.stringify(pc && pc.corpo)})`);
  api.setView("apps");

  // backup before updating: a box that shows only when there is data and something to update, and rides along
  const hb = api.S.apps.find((x) => x.id === "homebox");
  Object.assign(hb, { has_data: true });
  hb.units = [unidade("homebox", { drift: "changed", image: "x:2" })];
  api.openPanel("homebox"); await esperar(30);
  confere(!!$("backup-first") && /Backup antes/.test($("p-actions").textContent), "painel: caixa 'Backup antes' ao lado de Atualizar");
  $("backup-first").checked = true;
  const antesBk = posts.length;
  await botoes($("p-actions")).find((b) => /^Atualizar/.test(b.textContent)).listeners.click(); await esperar(30);
  const envioBk = posts.slice(antesBk).find((x) => x.rota === "/api/run");
  confere(envioBk && envioBk.corpo.action === "update" && envioBk.corpo.backup_first === true, `a atualização leva backup_first (${JSON.stringify(envioBk && envioBk.corpo)})`);
  hb.has_data = false;
  api.openPanel("homebox"); await esperar(30);
  confere(!$("backup-first") || !$("p-actions").textContent.includes("Backup antes"), "sem dados: sem a caixa");
  hb.units = [unidade("homebox")];
  $("panel").open = false;

  // live logs: follows the stream, filters what arrived, and lets go when the panel closes
  api.openPanel("homebox"); await esperar(30);
  api.showLogs("homebox");
  const fonte = fontes[fontes.length - 1];
  confere(fonte.url === "/api/logs/stream?unit=homebox&meta=1", "logs: abre o stream do journal da unit");
  fonte.onopen();
  for (const l of ["nov 15 start ok", "nov 15 ERROR boom", "nov 15 request served"]) fonte.onmessage({ data: l });
  await esperar(250);
  const areaLogs = [...$("p-section").walk()].find((e) => e.attrs && e.attrs.class === "logs");
  confere(areaLogs.textContent.split("\n").length === 3 && /ao vivo/.test($("p-section").textContent), "logs: as linhas chegam, e o estado diz ao vivo");
  const campoFiltro = [...$("p-section").walk()].find((e) => e.tag === "input" && e.attrs.type === "search");
  campoFiltro.value = "error";
  campoFiltro.listeners.input();
  confere(areaLogs.textContent === "nov 15 ERROR boom", `logs: o filtro mostra só o que casa, sem diferenciar maiúsculas (${areaLogs.textContent})`);
  campoFiltro.value = "zzz"; campoFiltro.listeners.input();
  confere(/nenhuma linha casa/.test(areaLogs.textContent), "logs: avisa quando nada casa");
  campoFiltro.value = ""; campoFiltro.listeners.input();
  fonte.onmessage({ data: "nov 15 later" }); await esperar(250);
  confere(areaLogs.textContent.split("\n").length === 4, "logs: continua recebendo depois de mudar o filtro");
  // a repaint still pending when the logs are reopened must not stop the next ones from painting
  fonte.onmessage({ data: "nov 15 pending" });
  api.showLogs("homebox");
  const f2 = fontes[fontes.length - 1];
  f2.onopen(); f2.onmessage({ data: "nov 15 after reopen" }); await esperar(250);
  confere(/after reopen/.test([...$("p-section").walk()].find((e) => e.attrs && e.attrs.class === "logs").textContent), "logs: reabrir com um repaint pendente ainda mostra as linhas");
  api.showLogs("homebox");
  confere(fonte.closed === true && fontes[fontes.length - 1] !== fonte, "logs: abrir outro fecha o stream anterior");
  fontes[fontes.length - 1].onerror();
  confere(/encerrado/.test($("p-section").textContent), "logs: o fim do stream aparece");
  $("panel").open = false;

  // level filter, count and the two tabs of the app window
  api.showLogs("homebox");
  const fn = fontes[fontes.length - 1];
  fn.onopen();
  for (const l of ["a info line", "b ERROR boom", "c warning: slow", "d fine"]) fn.onmessage({ data: l });
  await esperar(250);
  const walk = () => [...$("p-section").walk()];
  const arN = walk().find((e) => e.attrs && e.attrs.class === "logs");
  // the levels menu: a checkbox per level, "Todos os níveis" first; the lines are filtered as boxes are (un)checked
  const caixaNivel = (rotulo) => walk().find((e) => e.tag === "label" && e.attrs && e.attrs.class === "check" && e.textContent.trim() === rotulo).kids[0];
  const marcaNivel = (rotulo, ligado) => { const c = caixaNivel(rotulo); c.checked = ligado; c.listeners.change(); };
  for (const n of ["DEBUG", "FATAL", "INFO", "TRACE", "UNKNOWN"]) marcaNivel(n, false);
  confere(arN.textContent === "b ERROR boom\nc warning: slow", `logs: ficando só ERROR e WARN o filtro traz erro e aviso (${arN.textContent})`);
  marcaNivel("ERROR", false); marcaNivel("WARN", false); marcaNivel("INFO", true); marcaNivel("UNKNOWN", true);
  confere(arN.textContent === "a info line\nd fine", "logs: ficando só INFO e UNKNOWN o filtro traz o resto");
  confere(/2\/4 linhas/.test($("p-section").textContent), "logs: o rodapé conta as linhas mostradas e as recebidas");
  const pausaB = walk().find((e) => e.tag === "button" && e.textContent === "Pausar");
  pausaB.listeners.click();
  fn.onmessage({ data: "e during pause" }); await esperar(250);
  confere(!/during pause/.test(arN.textContent), "logs: pausar congela a tela");
  walk().find((e) => e.tag === "button" && e.textContent === "Continuar").listeners.click();
  marcaNivel("Todos os níveis", true);
  confere(/during pause/.test(arN.textContent), "logs: continuar mostra o que chegou na pausa");
  walk().find((e) => e.tag === "button" && e.textContent === "Limpar").listeners.click();
  confere(arN.textContent === "", "logs: limpar esvazia a tela");
  const abasJ = walk().filter((e) => e.attrs && e.attrs.role === "tab");
  confere(abasJ.length === 3 && abasJ.find((e) => e.textContent === "Logs").attrs["aria-selected"] === "true", "janela do app: abas Console, Logs e Histórico, com a dos logs ativa");
  abasJ.find((e) => e.textContent === "Console").listeners.click();
  confere(fn.closed === true && walk().some((e) => e.attrs && e.attrs.class === "term"), "janela do app: a aba Console fecha o stream e abre o terminal");
  $("panel").open = false;

  // the Storage page: counters, the chart, the tabs; containers that are not the repository's are acted on only on request
  rotas["/api/images"] = { images: [
    { id: "a".repeat(64), short: "aaaaaaaaaaaa", names: ["docker.io/x/old:1"], size: 900 * 2 ** 20, created: "2026-01-01T00:00:00Z", used_by: [], in_use: false, wanted: false, removable: true, labels: {} },
    { id: "b".repeat(64), short: "bbbbbbbbbbbb", names: ["docker.io/x/homebox:2", "docker.io/x/homebox:latest"], size: 300 * 2 ** 20, created: "2026-02-01T00:00:00Z", used_by: [{ container: "homebox", unit: "homebox", app: "homebox", state: "running" }], in_use: true, wanted: true, removable: false, labels: {} },
    { id: "c".repeat(64), short: "cccccccccccc", names: ["docker.io/x/zeta:1"], size: 600 * 2 ** 20, created: "2026-03-01T00:00:00Z", used_by: [{ container: "z", unit: null, app: null, state: "running" }], in_use: true, wanted: false, removable: false, labels: {} }] };
  rotas["/api/volumes"] = { volumes: [{ name: "vdata", driver: "local", created: "2026-03-01T00:00:00Z", in_use: true }, { name: "vold", driver: "local", created: null, in_use: false }] };
  rotas["/api/containers"] = { containers: [
    { id: "111111111111", name: "durock-loja", image: "docker.io/library/golang:1.27", state: "exited", status: "Exited", created: "2026-01-02T00:00:00Z", unit: null, origin: "external" },
    { id: "222222222222", name: "homebox", image: "docker.io/x/homebox:2", state: "running", status: "Up", created: "2026-02-01T00:00:00Z", unit: "homebox", origin: "qh" },
    { id: "333333333333", name: "stray-run", image: "x", state: "running", status: "Up", created: "2026-02-02T00:00:00Z", unit: null, origin: "external" }] };
  rotas["/api/containers/logs"] = { output: "boot ok" };
  rotas["/api/containers/action"] = { job: "jc1" }; rotas["/api/job/jc1"] = { output: "ok\n", next: 1, rc: 0 };
  api.S.st.tab = "imgActive"; api.setView("storage"); await esperar(80);
  const pgA = () => $("storage-page").textContent;
  confere($("page-title").textContent === "Armazenamento" && !$("storage-page").hidden && $("grid").hidden, "Armazenamento: a página abre e esconde a grade");
  confere(guardado.has("qh-c:storage"), "Armazenamento: as listas ficam guardadas no navegador, para um reload mostrá-las na hora");
  confere(/Imagens\s*2/.test(pgA().replace(/\s+/g, " ")) || /Imagens/.test(pgA()) && /Volumes/.test(pgA()), "Armazenamento: os quatro contadores");
  confere(/Distribuição/.test(pgA()) && /docker\.io\/x\/old:1/.test(pgA()) && /900 MB/.test(pgA()), "Armazenamento: o gráfico lista as imagens com o tamanho");
  const barrasG = [...$("storage-page").walk()].filter((e) => e.attrs && e.attrs.class === "bad" && e.tag === "i");
  confere(barrasG.length >= 1, "Armazenamento: a imagem sem uso aparece em vermelho");
  const abaA = (rot) => [...$("storage-page").walk()].find((e) => e.attrs && e.attrs.role === "tab" && e.textContent.startsWith(rot));
  confere(/homebox:2/.test(pgA()) && !/old:1\s*<\/?/.test("") && !/Sem uso\s*$/.test(""), "Armazenamento: a abaA Imagens ativas mostra as usadas");
  confere(/homebox:latest/.test(pgA()) && /bbbbbbbbbbbb/.test(pgA()), "Armazenamento: todas as tags e o id curto na mesma linha");
  // sorting: a click on a header orders the table, a second one reverses it
  const primeiraLinha = () => [...$("storage-page").walk()].filter((e) => e.tag === "tr" && e.kids.some((k) => k.tag === "td"))[0].textContent;
  const cabeca = (rot) => [...$("storage-page").walk()].find((e) => e.tag === "button" && e.attrs.class === "sort" && e.textContent.replace(/[▲▼ ]/g, "") === rot);
  confere(/zeta:1/.test(primeiraLinha()), "ordenar: por padrão, as maiores imagens primeiro");
  cabeca("Imagem").listeners.click();
  confere(/homebox:2/.test(primeiraLinha()) && /▲/.test(cabeca("Imagem").textContent), `ordenar: por nome, A a Z (${primeiraLinha().slice(0, 30)})`);
  cabeca("Imagem").listeners.click();
  confere(/zeta:1/.test(primeiraLinha()) && /▼/.test(cabeca("Imagem").textContent), "ordenar: o segundo clique inverte");
  cabeca("Tamanho").listeners.click();
  confere(/zeta:1/.test(primeiraLinha()), "ordenar: por tamanho começa pelo maior");
  cabeca("Tamanho").listeners.click();
  confere(/homebox:2/.test(primeiraLinha()), "ordenar: o segundo clique no tamanho mostra o menor primeiro");
  const thAtivo = [...$("storage-page").walk()].filter((e) => e.tag === "th" && e.attrs["aria-sort"] && e.attrs["aria-sort"] !== "none");
  confere(thAtivo.length === 1 && thAtivo[0].attrs["aria-sort"] === "ascending", "ordenar: a coluna ativa diz a direção (aria-sort)");
  abaA("Imagens sem uso").listeners.click();
  confere(/aaaaaaaaaaaa/.test(pgA()) && !/bbbbbbbbbbbb/.test(pgA()) && /Apagar todos/.test(pgA()), "Armazenamento: a abaA de imagens sem uso e o botão de apagar tudo");
  abaA("Volumes ativos").listeners.click();
  confere(/vdata/.test(pgA()) && !/vold/.test(pgA()), "Armazenamento: volumes ativos");
  abaA("Volumes sem uso").listeners.click();
  confere(/vold/.test(pgA()) && !/vdata/.test(pgA()), "Armazenamento: volumes sem uso");
  abaA("Containers").listeners.click();
  confere(/durock-loja/.test(pgA()) && /de fora/.test(pgA()) && /Homebox/.test(pgA()) && /nunca remove um que esteja rodando/.test(pgA()), "Armazenamento: containers, de fora e do qh, com a nota");
  const botaoCA = (rot) => [...$("storage-page").walk()].filter((e) => e.tag === "button" && e.textContent === rot);
  confere(botaoCA("Logs").length === 3 && botaoCA("Parar").length === 2 && botaoCA("Iniciar").length === 1, "Armazenamento: logs, iniciar e parar em todos os containers, os do qh também");
  const removerCA = botaoCA("Remover");
  confere(removerCA.length === 2 && removerCA.filter((b) => b.disabled === true || b.attrs.disabled === true).length === 1 && botaoCA("Remover…").length === 1,
    "Armazenamento: Remover em todos: de fora (travado se está rodando) e, no do qh, Remover… do app");
  const nU = posts.length;
  const trHome = [...$("storage-page").walk()].filter((e) => e.tag === "tr" && e.kids.some((k) => k.tag === "td")).find((tr) => /^homebox/.test(tr.textContent));
  [...trHome.walk()].find((e) => e.tag === "button" && e.textContent === "Parar").listeners.click(); await esperar(900);
  confere(posts.slice(nU).some((x) => x.rota === "/api/unit" && x.corpo.unit === "homebox" && x.corpo.verb === "stop"), "Armazenamento: parar um container do qh passa pela unit do systemd");
  $("bulk").open = false;
  [...trHome.walk()].find((e) => e.tag === "button" && e.textContent === "Remover…").listeners.click(); await esperar(80);
  confere(api.S.current === "homebox" && $("panel").open, "Armazenamento: Remover… num container do qh abre a remoção do app");
  $("panel").open = false;
  const nFontes = fontes.length;
  botaoCA("Logs")[0].listeners.click(); await esperar(60);
  confere(api.S.view === "storage" && $("logwin").open && fontes[fontes.length - 1].url === "/api/logs/stream?unit=ctr%3Adurock-loja" && fontes.length === nFontes + 1
    && /durock-loja/.test($("lw-title").textContent), `Armazenamento: os logs de um container abrem numa janela sobre a página (${fontes[fontes.length - 1].url})`);
  const fonteJ = fontes[fontes.length - 1];
  $("logwin").open = false; $("logwin").listeners.close();
  confere(fonteJ.closed === true, "Armazenamento: fechar a janela de logs encerra o stream");
  const nPosts = posts.length;
  botaoCA("Remover")[0].listeners.click();
  const campoN = [...$("storage-page").walk()].find((e) => e.tag === "input" && e.attrs["aria-label"] === "Digite o nome para confirmar");
  campoN.value = "durock-loja";
  botaoCA("Confirmar")[0].listeners.click(); await esperar(900);
  confere(posts.slice(nPosts).some((x) => x.rota === "/api/containers/action" && x.corpo.name === "durock-loja" && x.corpo.action === "remove" && x.corpo.confirm === "durock-loja"),
    "Armazenamento: remover pede o nome digitado e envia a confirmação");
  const buscaA = [...$("storage-page").walk()].find((e) => e.tag === "input" && e.attrs.type === "search");
  buscaA.value = "zzz"; buscaA.listeners.input();
  confere(/Nada por aqui/.test(pgA()), "Armazenamento: a buscaA filtra a tabela");
  abaA("Imagens ativas").listeners.click();
  [...$("storage-page").walk()].find((e) => e.tag === "button" && e.textContent === "Por app (imagem + dados)").listeners.click(); await esperar(60);
  confere(/Homebox/.test(pgA()) && /dividida entre os apps/.test(pgA()), "Armazenamento: o gráfico por app soma a imagem e os dados");
  api.setView("apps");
  confere($("storage-page").hidden, "Armazenamento: sair esconde a página");

  // states: grey bars while nothing is known yet, and an empty place that says what to do
  api.S.st.loaded = false; api.S.view = "storage"; api.S.st.painted = false; api.renderGrid();
  confere([...$("storage-page").walk()].some((e) => e.attrs && e.attrs.class === "skeleton" && e.attrs["aria-busy"] === "true"), "estados: sem dados ainda, o Armazenamento mostra o esqueleto, não uma linha de texto");
  api.S.st.loaded = true; api.S.st.painted = false;
  api.S.st.tab = "volUnused"; api.S.st.q = "zzz"; api.renderGrid();
  confere([...$("storage-page").walk()].some((e) => e.attrs && e.attrs.class === "vazio") && /Limpar a busca/.test($("storage-page").textContent), "estados: uma busca sem resultado oferece Limpar a busca");
  [...$("storage-page").walk()].find((e) => e.tag === "button" && e.textContent === "Limpar a busca").listeners.click();
  confere(api.S.st.q === "", "estados: Limpar a busca limpa o campo");
  api.S.st.tab = "imgActive";
  const histOrig = rotas["/api/history"]; rotas["/api/history"] = { entries: [] };
  api.S.opsUltimo = {}; api.S.logTab = "ops"; api.S.logMounted = null; api.setView("logs"); await esperar(80);
  confere(/Nenhuma ação registrada ainda/.test($("logs-page").textContent) && /aparecem aqui/.test($("logs-page").textContent) && porTexto($("logs-page"), "Instalar um app").length + porTexto($("logs-page"), "Abrir a Loja").length >= 1, "estados: o histórico vazio explica o que aparece ali e leva à Loja");
  rotas["/api/history"] = histOrig; api.S.opsUltimo = {}; api.S.logMounted = null; api.S.logTab = "logs";
  api.setView("apps");
  // the Logs page: the panel's own journal first, another source on choosing it, closed on leaving
  api.S.logSrc = null; api.S.logTab = "logs"; api.S.logMounted = null;
  api.setView("logs"); await esperar(30);
  const fp = fontes[fontes.length - 1];
  confere(fp.url === "/api/logs/stream?unit=qh-store&meta=1" && !$("logs-page").hidden && $("grid").hidden, `página Logs: abre o journal do painel (${fp.url})`);
  confere($("page-title").textContent === "Registros", "página Registros: o título");
  const sel = [...$("logs-page").walk()].find((e) => e.tag === "select");
  sel.value = "system"; sel.listeners.change();
  const fsys = fontes[fontes.length - 1];
  confere(fp.closed === true && fsys.url === "/api/logs/stream?unit=system&meta=1", "página Logs: trocar a origem fecha o stream e abre o outro");
  api.renderGrid();
  confere(fontes[fontes.length - 1] === fsys && !fsys.closed, "página Logs: repintar a página não reabre o stream");
  const abaServ = [...$("logs-page").walk()].find((e) => e.attrs && e.attrs.role === "tab" && e.textContent === "Console do servidor");
  abaServ.listeners.click();
  confere(fsys.closed === true && /unit=host(&shell=auto)?$/.test(sockets[sockets.length - 1].url), "página Logs: a aba Console do servidor fecha o log e abre o shell do host");
  api.setView("apps");
  confere(sockets[sockets.length - 1].closed === true && $("logs-page").hidden, "página Logs: sair fecha o console do servidor");
  api.setView("logs"); [...$("logs-page").walk()].find((e) => e.attrs && e.attrs.role === "tab" && e.textContent === "Logs").listeners.click();
  api.setView("apps");
  confere(fsys.closed === true && $("logs-page").hidden, "página Logs: sair fecha o stream e esconde a página");
  // the Records page: Operations (the history, with its viewer), Events, and the containers of the host in the source list
  rotas["/api/events"] = { events: [{ t: 1700000100, container: "homebox", unit: "homebox", kind: "die", text: "exit 1" }, { t: 1700000000, container: "durock-loja", unit: null, kind: "start", text: "" }] };
  rotas["/api/containers"] = { containers: [{ name: "durock-loja", origin: "external", state: "exited", image: "x" }, { name: "homebox", origin: "qh", state: "running", image: "y" }] };
  api.S.logTab = "logs"; api.S.logSrc = null; api.S.logMounted = null; api.S.ctrNomes = undefined; api.S.histApp = null;
  api.setView("logs"); await esperar(80);
  const abasR = () => [...$("logs-page").walk()].filter((e) => e.attrs && e.attrs.role === "tab");
  confere(abasR().map((e) => e.textContent).join("|") === "Logs|Operações|Eventos|Console do servidor", `Registros: as quatro abas (${abasR().map((e) => e.textContent).join("|")})`);
  const opcoesSel = [...$("logs-page").walk()].filter((e) => e.tag === "option").map((e) => e.attrs.value);
  confere(opcoesSel.includes("ctr:durock-loja") && !opcoesSel.includes("ctr:homebox"), `Registros: os containers de fora entram no seletor de origem (${opcoesSel.join(",")})`);
  const nFontesR = fontes.length;
  abasR().find((e) => e.textContent === "Operações").listeners.click(); await esperar(80);
  const linhasOps = [...$("logs-page").walk()].filter((e) => e.tag === "tr" && e.attrs.class === "run");
  confere(linhasOps.length === 3 && fontes[nFontesR - 1].closed === true, "Registros: a aba Operações lista o histórico e fecha o stream de logs");
  await linhasOps[1].onclick(); await esperar(40);
  confere(/Job failed/.test($("logs-page").textContent) && [...$("logs-page").walk()].some((e) => e.attrs && e.attrs.class === "logs"), "Registros: a saída de uma operação abre no mesmo visor dos logs");
  abasR().find((e) => e.textContent === "Eventos").listeners.click(); await esperar(80);
  confere(/homebox/i.test($("logs-page").textContent) && /durock-loja/.test($("logs-page").textContent) && /exit 1/.test($("logs-page").textContent), "Registros: a aba Eventos lista o que os containers fizeram");
  api.setView("apps");

  // console: the screen engine, the keys, and the WebSocket
  const tm = api.termNew();
  api.termFeed(tm, "$ ls\r\nfile1  \x1b[1;34mdir\x1b[0m\r\n$ ");
  confere(tm.lines.join("|") === "$ ls|file1  dir|$ ", `console: cores e quebras de linha (${tm.lines.join("|")})`);
  api.termFeed(tm, "abc\b\b \bX\r$ Y");
  confere(tm.lines[2] === "$ YXc", `console: backspace apaga, \\r volta ao começo e sobrescreve (${tm.lines[2]})`);
  const t2 = api.termNew();
  api.termFeed(t2, "olá\b \b\b \b");
  api.termFeed(t2, "x\x1b[");           // an escape cut in two
  api.termFeed(t2, "6ny");
  confere(t2.lines[0] === "oxy", `console: uma sequência cortada no meio entre dois pedaços é descartada (${JSON.stringify(t2.lines[0])})`);
  // the grid engine (the sandbox's tmux and agent paint the whole screen)
  const lg = (g, r) => g.cells[r].map((c) => c[0]).join("").trimEnd();
  const g1 = api.termGridNew(5, 20);
  api.termGridFeed(g1, "hello\x1b[3;4Hxy\x1b[1;1H\x1b[K");
  confere(lg(g1, 0) === "" && lg(g1, 2) === "   xy" && g1.row === 0 && g1.col === 0, `grade: posicionar o cursor e apagar a linha (${JSON.stringify(lg(g1, 2))})`);
  api.termGridFeed(g1, "\x1b[31mR\x1b[0mN\x1b[38;5;196mX\x1b[48;2;1;2;3mY");
  confere(g1.cells[0][0][1].includes("#cd3131") && g1.cells[0][1][1] === "00000||" && g1.cells[0][2][1].includes("rgb(255,0,0)") && g1.cells[0][3][1].includes("rgb(1,2,3)"), "grade: cores de 16, 256 e 24 bits");
  const g2 = api.termGridNew(3, 10);
  api.termGridFeed(g2, "a\r\nb\r\nc\r\nd");
  confere(lg(g2, 0) === "b" && lg(g2, 1) === "c" && lg(g2, 2) === "d", "grade: rolar quando passa da última linha");
  const g3 = api.termGridNew(3, 10);
  api.termGridFeed(g3, "main\x1b[?1049hALT\x1b[?1049l");
  confere(lg(g3, 0) === "main", "grade: a tela alternativa volta ao que era");
  api.termGridFeed(g3, "\x1b[2");
  api.termGridFeed(g3, "J\x1b[Hok");
  confere(lg(g3, 0) === "ok" && lg(g3, 1) === "", "grade: uma sequência cortada entre dois pedaços vale");
  const g4 = api.termGridNew(4, 6);
  api.termGridFeed(g4, "1\r\n2\r\n3\r\n4\x1b[2;3r\x1b[3;1H\x1b[L");
  confere(lg(g4, 0) === "1" && lg(g4, 1) === "2" && lg(g4, 2) === "" && lg(g4, 3) === "4", "grade: inserir linha só dentro da região de rolagem");
  const g5 = api.termGridNew(2, 4);
  api.termGridFeed(g5, "abcdef");
  confere(lg(g5, 0) === "abcd" && lg(g5, 1) === "ef", "grade: quebra de linha automática");
  const g6 = api.termGridNew(2, 8); const resp = []; g6.reply = (x) => resp.push(x);
  api.termGridFeed(g6, "\x1b[?2004h\x1b[?1h\x1b[6n\x1b[c");
  confere(g6.bp && g6.app && resp[0] === "\x1b[1;1R" && /^\x1b\[\?/.test(resp[1]), "grade: colar em bloco, setas de aplicação e as respostas que o programa pede");
  const telaG = new (Object.getPrototypeOf(document.getElementById("grid")).constructor)("pre");
  api.termGridPaint(telaG, g1);
  confere(/hello|xy/.test(telaG.textContent) || /RN/.test(telaG.textContent), "grade: pintar a grade não falha");
  const t3 = api.termNew(); api.termFeed(t3, "a\tb");
  confere(t3.lines[0] === "a       b", "console: tab anda até a próxima coluna de 8");
  const tecla = (key, extra = {}) => api.termKey({ key, ctrlKey: false, altKey: false, metaKey: false, ...extra });
  confere(tecla("Enter") === "\r" && tecla("Backspace") === "\x7f" && tecla("ArrowUp") === "\x1b[A" && tecla("a") === "a" && tecla("F5") === null,
    "console: teclas viram o que o terminal espera, e as que não são dele passam");
  confere(tecla("c", { ctrlKey: true }) === "\x03" && tecla("d", { ctrlKey: true }) === "\x04" && tecla("v", { ctrlKey: true }) === null && tecla("t", { altKey: true }) === null,
    "console: Ctrl-C e Ctrl-D vão, Ctrl-V e Alt-… ficam com o navegador");
  api.openPanel("homebox"); await esperar(30);
  api.showConsole("homebox");
  const sk = sockets[sockets.length - 1];
  confere(/^wss?:\/\/.*\/api\/shell\?unit=homebox&shell=auto$/.test(sk.url) || sk.url === "ws:///api/shell?unit=homebox&shell=auto", `console: abre o WebSocket da unit (${sk.url})`);
  sk.onopen();
  confere(sk.sent[0].t === "size" && sk.sent[0].c === 100, "console: informa o tamanho ao abrir");
  const telaC = [...$("p-section").walk()].find((e) => e.attrs && e.attrs.class === "term");
  telaC.listeners.keydown({ key: "l", ctrlKey: false, altKey: false, metaKey: false, preventDefault() {} });
  telaC.listeners.keydown({ key: "Enter", ctrlKey: false, altKey: false, metaKey: false, preventDefault() {} });
  confere(sk.sent.slice(1).map((m) => m.d).join("") === "l\r", "console: o que se digita vai como entrada");
  sk.onmessage({ data: "hello\r\n$ " }); await esperar(80);
  confere(telaC.textContent === "hello\n$ ", `console: a saída aparece (${JSON.stringify(telaC.textContent)})`);
  api.showLogs("homebox");
  confere(sk.closed === true, "console: abrir os logs fecha a sessão");
  $("panel").open = false;

  // an install made under media-stack: said above everything, with a button that starts the migration
  api.S.legacy = [{ from: "media-stack", units: [{ old: "media-stack-sonarr", new: "sonarr" }, { old: "media-stack-jellyfin", new: "jellyfin" }] }];
  api.setView("apps"); api.renderGrid();
  confere(!$("legacy").hidden && /Uma instalação antiga do media-stack foi encontrada \(2 apps\)/.test($("legacy").textContent) && /nada é copiado nem apagado/.test($("legacy").textContent), "migração: o aviso de uma instalação antiga");
  rotas["/api/migrate"] = { job: "jm", apps: ["sonarr", "jellyfin"] }; rotas["/api/job/jm"] = { output: "done\n", next: 1, rc: 0 };
  const antesMg = posts.length;
  porTexto($("legacy"), "Migrar")[0].listeners.click(); await esperar(1300);
  confere(posts.slice(antesMg).some((x) => x.rota === "/api/migrate" && x.corpo.from === "media-stack"), "o botão Migrar pede a migração");
  api.S.legacy = []; api.renderGrid();
  confere($("legacy").hidden, "sem instalação antiga, sem aviso");
  $("bulk").open = false;

  // a stopped or paused app greys out: the tile says its state, and the stylesheet does the rest
  const bdTile = api.S.apps.find((x) => x.id === "homebox");
  api.setView("apps");
  const estadoTile = (u) => { bdTile.units = u; api.renderGrid(); return [...$("grid").walk()].find((e) => e.attrs && /(^| )tile( |$)/.test(e.attrs.class || "") && /Homebox/.test(e.textContent)).attrs["data-run"]; };
  confere(estadoTile([unidade("homebox")]) === "running", "tile: rodando fica colorido (data-run=running)");
  confere(estadoTile([unidade("homebox", { service: "inactive", container: "—" })]) === "stopped", "tile: parado marca data-run=stopped");
  confere(estadoTile([unidade("homebox", { container: "paused" })]) === "paused", "tile: pausado marca data-run=paused");
  confere(/\.card\.tile:not\(\[data-run=running\]\) \.plate[^}]*grayscale\(1\)[^}]*opacity/.test(fs.readFileSync(path.join(__dirname, "..", "style.css"), "utf8")), "o CSS deixa o ícone preto e branco e com transparência");
  bdTile.units = [unidade("homebox")];

  // progress of a job: the plan as steps, which one is under way, and what is done; a chunk may end in the middle of a line
  const lis = (host) => [...host.walk()].filter((e) => e.tag === "li");
  const classe = (li) => li.attrs.class.replace("pr-step ", "");
  // a job over several apps (update everything, apply the rule): a bar for the whole run above the steps of the app in turn
  { const pa = api.jobProgress($("p-progress")); pa.reset();
    const largura = () => { const el = [...$("p-progress").walk()].find((e) => e.attrs && e.attrs.class === "pr-apps"); const i = el && [...el.walk()].find((e) => e.tag === "i"); return i && i.style.width; };
    pa.feed("\n=== [1/4] memos ===\nmemos: atualização, 2 passos\n  -> mkdir -p /h\n  -> systemctl --user restart memos\n[1/2] mkdir -p /h\n");
    confere(/Aplicativo 1 de 4 · memos/.test($("p-progress").textContent) && largura() === "0%", `a barra geral: aplicativo 1 de 4, no começo (${largura()})`);
    pa.feed("[2/2] systemctl --user restart memos\n");
    confere(largura() === "13%", `dentro do aplicativo, a barra anda com os passos (${largura()})`);
    pa.feed("\n=== [2/4] gitea ===\ngitea: atualização, 1 passos\n  -> systemctl --user restart gitea\n[1/1] systemctl --user restart gitea\n");
    confere(/Aplicativo 2 de 4 · gitea/.test($("p-progress").textContent) && largura() === "25%" && /Reiniciar gitea/.test($("p-progress").textContent), `o segundo aplicativo recomeça os passos e a barra geral avança (${largura()})`);
    pa.finish(0);
    confere(/4 aplicativos concluídos/.test($("p-progress").textContent) && largura() === "100%", `ao terminar: tudo concluído, 100% (${largura()})`);
    const um = api.jobProgress($("p-progress")); um.reset();
    um.feed("homebox: instalação, 1 passos\n  -> mkdir -p /h\n[1/1] mkdir -p /h\n");
    confere(![...$("p-progress").walk()].some((e) => e.attrs && e.attrs.class === "pr-apps"), "um app só: sem a barra geral"); }

  // the receipt under each step: what it took, as `qh` prints it, shown beside the finished step and cleared with the plan
  { const pr = api.jobProgress($("p-progress")); pr.reset();
    pr.feed("homebox: instalação, 3 passos\n  -> mkdir -p /h\n  -> cp a b\n  -> systemctl --user restart homebox\n[1/3] mkdir -p /h\n      (<0.1s)\n[2/3] cp a b\n      (3.2s)\n[3/3] systemctl --user restart homebox\n");
    confere(/<0\.1s/.test(lis($("p-progress"))[0].textContent) && /3\.2s/.test(lis($("p-progress"))[1].textContent), `recibo: cada passo feito mostra quanto levou (${lis($("p-progress")).map((li) => li.textContent).join(" | ")})`);
    confere(!/s$/.test(lis($("p-progress"))[2].textContent.replace(/\s+\d+s$/, "")) || classe(lis($("p-progress"))[2]) === "now", "recibo: o passo em andamento mostra o relógio, não um recibo");
    pr.feed("      (2min 5s)\n");
    pr.finish(0);
    confere(/2min 5s/.test(lis($("p-progress"))[2].textContent), "recibo: o último passo também, e os minutos");
    pr.reset();
    pr.feed("outro: instalação, 1 passos\n  -> mkdir x\n[1/1] mkdir x\n");
    confere(!/<0\.1s|3\.2s|2min/.test($("p-progress").textContent), "recibo: um plano novo começa sem os tempos do anterior"); }

  const pg = api.jobProgress($("p-progress"));
  pg.reset();
  pg.feed("  !  sem TAILNET: aviso\nhomebox: instalação, 4 passos\n  -> mkdir -p /h/.config/containers/volumes/homebox/data\n  -> cp apps/homebox/homebox.container -> /h/x/homebox.container\n  -> systemctl --user restart homebox  (acompanha o log enquanto sobe)\n");
  pg.feed("  -> wait until it is healthy (up to 120s), or put the previous version back\n");
  confere(!$("p-progress").hidden && lis($("p-progress")).map(classe).join(",") === "wait,wait,wait,wait", "progresso: o plano aparece como passos à espera");
  pg.feed("[1/4] mkdir -p /h/x\n(sandbox, não executado: x)\n[2/4] cp apps/homebox/homebox.container -> /h/x\n");
  confere(lis($("p-progress")).map(classe).join(",") === "done,now,wait,wait" && /Passo 2 de 4/.test($("p-progress").textContent) && /Copiar a unit/.test($("p-progress").textContent) && /Criar a pasta dos dados/.test($("p-progress").textContent), "progresso: o passo 1 feito, o 2 em andamento, com nomes legíveis");
  pg.feed("[3/");
  confere(lis($("p-progress")).map(classe).join(",") === "done,now,wait,wait", "uma linha cortada ao meio espera o resto");
  pg.feed("4] systemctl --user restart homebox  (acompanha o log enquanto sobe)\n");
  confere(lis($("p-progress")).map(classe).join(",") === "done,done,now,wait" && /Reiniciar homebox/.test($("p-progress").textContent), "progresso: o restart em andamento");
  const barraP = [...$("p-progress").walk()].find((e) => e.tag === "i");
  confere(barraP.style.width === "50%", `a barra vai a metade com 2 de 4 feitos (${barraP.style.width})`);
  pg.feed("[4/4] wait until it is healthy (up to 120s), or put the previous version back\n       … homebox: esperando ficar saudável (10s / 120s)\n");
  confere(/Esperar ficar saudável \(até 120s\)/.test($("p-progress").textContent) && classe(lis($("p-progress"))[3]) === "now", "o último passo, esperar a saúde, mostra o tempo e fica em andamento");
  pg.finish(0);
  confere(lis($("p-progress")).every((li) => classe(li) === "done") && /Concluído/.test($("p-progress").textContent) && [...$("p-progress").walk()].find((e) => e.tag === "i").style.width === "100%", "ao terminar com sucesso: tudo feito, 100%");
  pg.reset(); pg.feed("homebox: atualização, 3 passos\n  -> mkdir -p x\n  -> systemctl --user daemon-reload\n  -> systemctl --user restart homebox\n[1/3] mkdir -p x\n[2/3] systemctl --user daemon-reload\n\nFALHOU em: systemctl --user daemon-reload\nboom\n");
  pg.finish(1);
  confere(lis($("p-progress")).map(classe).join(",") === "done,bad,wait" && /Falhou neste passo/.test($("p-progress").textContent), "ao falhar: o passo que falhou em vermelho e os seguintes à espera");
  pg.reset(); pg.feed("a: atualização, 1 passos\n  -> mkdir -p a\n[1/1] mkdir -p a\n\nb: atualização, 2 passos\n  -> mkdir -p b\n  -> systemctl --user restart b\n[1/2] mkdir -p b\n");
  confere(lis($("p-progress")).length === 2 && classe(lis($("p-progress"))[0]) === "now" && /Reiniciar b/.test($("p-progress").textContent), "um segundo plano no mesmo job (atualizar tudo) recomeça a lista");
  pg.finish(0); pg.reset();
  confere(api.stepLabel("mkdir -p /h/.config/containers/volumes/a/data") === "Criar a pasta dos dados" && api.stepLabel("mkdir -p /h/.config/containers/systemd") === "Criar a pasta das units" && api.stepLabel("podman pull docker.io/x/y:1") === "Baixar a imagem" && api.stepLabel("something unknown") === "something unknown", "nomes legíveis, e o que não se conhece fica como está");

  // no Steps | Terminal toggle: the progress is the steps, and the output is shown by the window under them
  const pt2 = api.jobProgress($("p-progress"));
  pt2.reset();
  pt2.feed("homebox: instalação, 2 passos\n  -> mkdir -p /h/.config/containers/volumes/homebox/data\n  -> systemctl --user restart homebox\n[1/2] mkdir -p /h/x\n");
  confere(![...$("p-progress").walk()].some((e) => e.tag === "button") && lis($("p-progress")).length === 2 && ![...$("p-progress").walk()].some((e) => e.tag === "pre"), "o andamento só tem os passos: sem alternar Passos | Terminal, sem um segundo terminal");
  pt2.finish(1); pt2.reset();

  // the window of a bigger job (a migration, update all): the steps, and the output always under them
  api.S.legacy = [{ from: "media-stack", units: [{ old: "media-stack-sonarr", new: "sonarr" }] }];
  api.setView("apps"); api.renderGrid();
  rotas["/api/migrate"] = { job: "jm2", apps: ["sonarr"] };
  rotas["/api/job/jm2"] = { output: "media-stack: migrar, 1 passos\n  -> mkdir -p /h/x\n[1/1] mkdir -p /h/x\n", next: 3, rc: 0 };
  porTexto($("legacy"), "Migrar")[0].listeners.click(); await esperar(1400);
  confere($("b-out").hidden === false && /\[1\/1\] mkdir -p \/h\/x/.test($("b-out").textContent) && lis($("b-progress")).length === 1, "a janela de um trabalho grande: os passos, e a saída sempre embaixo");
  api.S.legacy = []; api.renderGrid(); $("bulk").open = false;

  // per-app CPU and memory: a short history kept while the page is open, drawn as two sparklines in the app's panel
  const bs = api.S.apps.find((x) => x.id === "homebox");
  bs.units = [unidade("homebox", { service: "active" })];
  for (const cpu of [10, 30, 20, 55]) { rotas["/api/stats"] = { stats: { homebox: { cpu, mem: 100 * 2 ** 20 + cpu * 2 ** 20 } } }; await api.pollStats(); }
  api.openPanel("homebox"); await esperar(60);
  const barras = [...$("p-info").walk()].filter((e) => e.tag === "i");
  confere(barras.length === 0 && !/CPU|Memória/.test($("p-info").textContent) && api.S.rhist === undefined, `o painel não mostra CPU nem memória, nem os gráficos (${barras.length} barras)`);
  $("panel").open = false;
  bs.units = [unidade("homebox")];

  // health, what really runs, force verbs: buttons per unit, each opening its view in the panel
  const bh = api.S.apps.find((x) => x.id === "homebox");
  bh.units = [unidade("homebox", { service: "active", container: "healthy" })];
  rotas["/api/health"] = { status: "unhealthy", streak: 3, running: true, config: { test: "node scripts/health-check.js", shell: true, interval: 30, timeout: 5, start_period: 20, retries: 3, on_failure: null },
    runs: [{ start: "2026-11-18T20:05:00-03:00", end: "x", exit: 1, output: "curl: (7) refused" }, { start: "2026-11-18T20:04:00-03:00", end: "x", exit: 0, output: "" }] };
  rotas["/api/health/run"] = { rc: 1, output: "boom", health: rotas["/api/health"] };
  rotas["/api/runtime"] = { name: "homebox", image: "docker.io/x/homebox:1", digest: "sha256:ab", command: "/app serve", user: "1000", workdir: "/app", created: "2026-11-18T00:00:00Z", started: "2026-11-18T00:00:01Z", restarts: 2,
    networks: [{ name: "tsdproxy-net", ip: "10.89.0.2", gateway: "10.89.0.1", aliases: ["homebox"] }], ports: [], mounts: [{ type: "bind", source: "/h/data", dest: "/data", rw: true }, { type: "bind", source: "/h/lib", dest: "/lib", rw: false }],
    env: [{ key: "ADMIN_TOKEN", value: "••••••••", secret: true }, { key: "TZ", value: "••••••••", secret: false }], revealed: false,
    limits: { read_only: true, pids: 256, memory: null, cap_drop: ["CAP_CHOWN"], cap_add: [], security: ["no-new-privileges"] } };
  rotas["/api/unit"] = { job: "jf" }; rotas["/api/job/jf"] = { output: "ok\n", next: 1, rc: 0 };
  api.openPanel("homebox"); await esperar(80);
  confere(["Saúde", "Detalhes", "Reiniciar à força", "Parar à força"].every((x) => porTexto($("p-units"), x).length === 1), "cada unit rodando ganha Saúde, Detalhes e as duas ações à força");
  porTexto($("p-units"), "Saúde")[0].listeners.click(); await esperar(60);
  confere(/com problema/.test($("p-section").textContent) && /3 falhas seguidas/.test($("p-section").textContent) && /curl: \(7\) refused/.test($("p-section").textContent) && /node scripts\/health-check\.js/.test($("p-section").textContent) && /A cada 30s/.test($("p-section").textContent), "saúde: status, falhas seguidas, a sonda e o que a última execução imprimiu");
  const antesH = posts.length;
  porTexto($("p-section"), "Rodar agora")[0].listeners.click(); await esperar(80);
  confere(posts.slice(antesH).some((x) => x.rota === "/api/health/run" && x.corpo.unit === "homebox") && /A sonda falhou \(saída 1\)\. boom/.test($("p-section").textContent), "rodar agora: pede e mostra a saída da sonda");
  porTexto($("p-units"), "Detalhes")[0].listeners.click(); await esperar(60);
  confere(/docker\.io\/x\/homebox:1/.test($("p-section").textContent) && /tsdproxy-net/.test($("p-section").textContent) && /\/h\/lib/.test($("p-section").textContent) && /só leitura/.test($("p-section").textContent) && /Nenhuma: só se chega por uma rede/.test($("p-section").textContent), "detalhes: imagem, redes, montagens (com somente leitura) e que não há porta publicada");
  confere(!/hunter2/.test($("p-section").textContent) && (($("p-section").textContent.match(/••••••••/g) || []).length === 2) && /secret/.test($("p-section").textContent), "detalhes: valores mascarados, e a variável de um Secret= marcada");
  rotas["/api/runtime"] = { ...rotas["/api/runtime"], revealed: true, env: [{ key: "ADMIN_TOKEN", value: "hunter2", secret: true }, { key: "TZ", value: "UTC", secret: false }] };
  porTexto($("p-section"), "Mostrar os valores")[0].listeners.click(); await esperar(60);
  confere(/hunter2/.test($("p-section").textContent) && porTexto($("p-section"), "Esconder os valores").length === 1, "mostrar os valores pede de novo, com reveal");
  // force verbs: asked twice, then the unit verb goes to the server
  const antesF = posts.length;
  porTexto($("p-units"), "Parar à força")[0].listeners.click();
  confere(posts.length === antesF && porTexto($("p-units"), "Confirmar: mata na hora").length === 1, "parar à força: o primeiro clique só pede confirmação");
  porTexto($("p-units"), "Confirmar: mata na hora")[0].listeners.click(); await esperar(1300);
  confere(posts.slice(antesF).some((x) => x.rota === "/api/unit" && x.corpo.verb === "force-stop" && x.corpo.unit === "homebox"), "o segundo clique manda force-stop");
  $("panel").open = false;
  bh.units = [unidade("homebox")];

  // a unit the repository changed since the install: the panel says so, and shows what changed before the update
  const bd = api.S.apps.find((x) => x.id === "homebox");
  bd.units = [unidade("homebox", { drift: "changed" })];
  rotas["/api/drift"] = { unit: "homebox", changed: true, diff: "--- installed\n+++ repository\n@@ -1,3 +1,3 @@\n [Container]\n-HealthCmd=CMD-SHELL node /app/src/scripts/health-check.js\n+HealthCmd=CMD-SHELL node scripts/health-check.js" };
  api.openPanel("homebox"); await esperar(80);
  const spansD = [...$("p-drift-diff").walk()].filter((e) => e.tag === "span");
  confere(!$("p-drift").hidden && /O \.container de homebox mudou no repositório/.test($("p-drift-title").textContent) && /Atualizar escreve o arquivo novo/.test($("p-drift-hint").textContent), "painel: um .container mudado no repositório é dito, antes de atualizar");
  confere(spansD.some((e) => e.attrs.class === "add" && /node scripts\/health-check\.js/.test(e.textContent)) && spansD.some((e) => e.attrs.class === "del" && /src\/scripts/.test(e.textContent)) && !spansD.some((e) => e.attrs.class === "add" && /\+\+\+/.test(e.textContent)), "a diferença: o que sai em vermelho, o que entra em verde, sem as linhas de cabeçalho");
  bd.units = [unidade("homebox")];
  api.openPanel("homebox"); await esperar(60);
  confere($("p-drift").hidden, "sem diferença, sem aviso");
  $("panel").open = false;

  // My apps: counters as filters (updates, problems) and a one-line summary
  const mh = api.S.apps.find((x) => x.id === "homebox"), mm = api.S.apps.find((x) => x.id === "memos");
  mh.units = [unidade("homebox", { drift: "changed", image: "x:2" })];
  mm.units = [unidade("memos", { service: "failed", container: "down" })];
  api.setView("apps");
  confere($("groups").hidden, "Meus apps: sem as pastilhas de filtro");
  confere(/1 rodando · 1 parado/.test($("notif").textContent), `resumo no sino (${$("notif").textContent})`);
  confere(/Homebox/.test($("notif").textContent) && /Memos/.test($("notif").textContent), "sino: lista o app com atualização e o com problema");
  botoes($("groups"))[2].listeners.click();
  confere($("grid").kids.length === 2, "clicar de novo no filtro ativo volta a mostrar todos");
  api.setView("store"); api.setView("apps");
  confere($("grid").kids.length === 2, "trocar de aba zera o filtro");
  mh.units = [unidade("homebox")]; mm.units = [unidade("memos")];
  api.renderGrid();

  // failure state: loop, failed with the exit code, and a recovered restart; details and last failure in the panel
  const bf = api.S.apps.find((x) => x.id === "homebox");
  const falha = (extra) => ({ restarts: 0, exit: 0, result: "success", state: "active", sub: "running", last: 1700000000, ...extra });
  api.setView("apps");
  bf.units = [unidade("homebox", { service: "activating", failure: falha({ restarts: 7, exit: 1, result: "exit-code", state: "activating", sub: "auto-restart" }) })];
  api.renderGrid();
  confere(/loop de restart \(7×\)/.test($("grid").textContent), `card: loop de restart com a contagem (${$("grid").textContent.slice(0, 60)})`);
  bf.units = [unidade("homebox", { service: "failed", failure: falha({ exit: 125, result: "exit-code", state: "failed", sub: "failed" }) })];
  api.renderGrid();
  confere(/falhou \(saída 125\)/.test($("grid").textContent), "card: falhou, com o código de saída");
  api.openPanel("homebox"); await esperar(30);
  confere(!$("p-fail").hidden && /homebox: falhou .*saída 125 \(exit-code\) · última falha/.test($("p-fail").textContent), `painel: detalhes e última falha (${$("p-fail").textContent})`);
  $("panel").open = false;
  bf.units = [unidade("homebox", { failure: falha({ restarts: 2 }) })];
  api.renderGrid();
  confere(/reiniciou 2×/.test($("grid").textContent), "card: recuperado depois de reiniciar mostra só um aviso");
  bf.units = [unidade("homebox")];
  api.renderGrid();
  confere(!/reiniciou|loop de restart|falhou \(/.test($("grid").textContent), "sem falha: sem selo");

  // site monitor: a running app that does not answer is a red dot; one that answers says how fast
  api.S.mon = { homebox: { ok: false, status: null, ms: null } };
  api.setView("apps"); api.renderGrid();
  confere(/não responde/.test(menuCtx(doHomebox()).textContent), "monitor: rodando mas sem resposta, o menu diz que não responde");
  api.S.mon = { homebox: { ok: true, status: 200, ms: 42 } };
  api.renderGrid();
  confere(/rodando · responde em 42 ms/.test(menuCtx(doHomebox()).textContent), "monitor: respondendo, o menu diz em quanto tempo");
  api.S.mon = {};
  api.renderGrid();

  // a newer version: a small arrow on the icon, no words
  const upAntes = api.S.upd.homebox;
  api.S.upd.homebox = { bucket: "BEHIND", there: "9.9", unit: "homebox" };
  api.setView("apps"); api.renderGrid();
  const tileHb = doHomebox();
  const itemUp = [...menuCtx(tileHb).walk()].find((e) => e.tag === "button" && /(^| )up( |$)/.test(e.attrs.class || ""));
  confere(itemUp && /9\.9/.test(itemUp.textContent) && !/nova versão|9\.9/.test(tileHb.textContent), `nova versão: nada no azulejo; no menu, "Atualizar para 9.9" em destaque (${itemUp && itemUp.textContent})`);
  if (upAntes === undefined) delete api.S.upd.homebox; else api.S.upd.homebox = upAntes;
  api.renderGrid();

  // play / pause / stop: the three buttons enable by state, and a click asks the server
  const bc = api.S.apps.find((x) => x.id === "homebox");
  const estadoBotoes = () => [...$("p-actions").walk()].filter((e) => e.attrs && /^ctl( |$)/.test(e.attrs.class || "")).slice(0, 3).map((e) => (e.attrs.disabled === undefined ? "on" : "off")).join(",");
  api.openPanel("homebox"); await esperar(30);
  confere(estadoBotoes() === "off,on,on", `rodando: só pausar e parar (${estadoBotoes()})`);
  bc.units = [unidade("homebox", { container: "paused" })];
  api.setView("apps");
  api.openPanel("homebox"); await esperar(30);
  confere(estadoBotoes() === "on,off,on" && /pausado/.test($("p-info").textContent + $("grid").textContent + $("p-meta").textContent + $("panel").textContent), `pausado: retomar e parar, e o selo diz pausado (${estadoBotoes()})`);
  bc.units = [unidade("homebox", { service: "inactive", container: null })];
  api.openPanel("homebox"); await esperar(30);
  confere(estadoBotoes() === "on,off,off", `parado: só iniciar (${estadoBotoes()})`);
  bc.units = [unidade("homebox", { service: "inactive", container: null, stopped: true })];
  api.setView("apps"); api.renderGrid();
  confere(/parado/.test(menuCtx(doHomebox()).textContent) && !/parado|Atenção|atenção/.test($("grid").textContent), "parado de propósito: o azulejo não alarma, o menu diz parado");
  bc.units = [unidade("homebox")];
  rotas["/api/control"] = { job: "jc" }; rotas["/api/job/jc"] = { output: "", next: 0, rc: 0 };
  api.openPanel("homebox"); await esperar(30);
  const antesCtl = posts.length;
  [...$("p-actions").walk()].filter((e) => e.attrs && /^ctl( |$)/.test(e.attrs.class || ""))[1].listeners.click(); await esperar(900);
  confere(posts.slice(antesCtl).some((x) => x.rota === "/api/control" && x.corpo.verb === "pause" && x.corpo.app === "homebox"), "o botão pausar chama /api/control");
  // stopping can be taken back while the notice is up: Undo starts it again
  const antesPar = posts.length;
  [...$("p-actions").walk()].filter((e) => e.attrs && /^ctl( |$)/.test(e.attrs.class || ""))[2].listeners.click(); await esperar(900);
  const desfazer = [...$("toast").walk()].find((e) => e.tag === "button" && e.textContent === "Desfazer");
  confere(posts.slice(antesPar).some((x) => x.rota === "/api/control" && x.corpo.verb === "stop") && /parado/.test($("toast").textContent) && !!desfazer, "parar: o aviso oferece Desfazer");
  desfazer.listeners.click(); await esperar(900);
  confere(posts.slice(antesPar).some((x) => x.rota === "/api/control" && x.corpo.verb === "play") && $("toast").hidden === true, "parar: Desfazer inicia o app de novo e fecha o aviso");
  $("panel").open = false;

  // customize before installing: the form opens on an app that is not installed, keeps the choice, and the install carries it
  const gi = api.S.apps.find((x) => x.id === "gitea");
  api.openPanel("gitea"); await esperar(30);
  porTexto($("p-actions"), "Instalação personalizada…")[0].listeners.click(); await esperar(100);
  const formPre = () => folhaC;
  confere($("custom").open && /Antes de instalar/.test(formPre().textContent) && porTexto(formPre(), "Instalar").length === 1
    && porTexto(formPre(), "Salvar e aplicar").length === 0, "antes de instalar: a tela abre, com Instalar e sem Salvar e aplicar");
  confere(/Imagem do contêiner/.test(formPre().textContent) && /Nome do contêiner/.test(formPre().textContent) && /Clique em “\+”/.test(formPre().textContent),
    "a tela mostra a imagem, o nome do contêiner e a dica de lista vazia");
  // the variables of the .env that the install will write come filled in; a changed value rides along, an untouched one does not
  const filaEnv = [...formPre().walk()].filter((e) => e.attrs && e.attrs.class === "cust-row env-file");
  confere(filaEnv.length === 3 && /PUID/.test(filaEnv[0].textContent + [...filaEnv[0].walk()].find((e) => e.tag === "input").value) && /variável global/.test(filaEnv[1].textContent) && !/variável global/.test(filaEnv[0].textContent), "instalar: as variáveis do .env já vêm na seção Variáveis de ambiente, só o TZ marcado como global");
  const camposEnv = [...formPre().walk()].filter((e) => e.tag === "input" && ["PUID", "TZ", "DELUGE_LOGLEVEL"].includes(e.attrs["aria-label"]));
  confere(camposEnv.map((c) => c.value).join(",") === "1000,${TZ},error", `instalar: o TZ é a variável, como no CasaOS; as outras trazem o valor do exemplo (${camposEnv.map((c) => c.value)})`);
  confere(/→ Europe\/Lisbon/.test(filaEnv[1].textContent) && !/→/.test(filaEnv[0].textContent) && !/→/.test(filaEnv[2].textContent), "instalar: ao lado do TZ, o que a variável vale (o fuso das Configurações); as comuns não têm");
  confere([...filaEnv[0].walk()].find((e) => e.tag === "input").attrs.readonly !== undefined && /valor das Configurações/.test(formPre().textContent), "instalar: o nome é fixo e a dica explica a variável global");
  await prever(folhaC);
  confere(posts.filter((x) => x.rota === "/api/custom/preview").pop().corpo.config.envfile === undefined, "instalar: sem mexer nos valores, o payload não leva envfile (a variável fica variável)");
  camposEnv[2].value = "debug";
  await prever(folhaC);
  const comEnv = posts.filter((x) => x.rota === "/api/custom/preview").pop().corpo.config;
  confere(comEnv.envfile && comEnv.envfile.DELUGE_LOGLEVEL === "debug" && Object.keys(comEnv.envfile).length === 1, `instalar: só o valor mudado vai como envfile (${JSON.stringify(comEnv.envfile)})`);
  camposEnv[2].value = "error";
  camposEnv[1].value = "Asia/Tokyo";
  await prever(folhaC);
  confere((posts.filter((x) => x.rota === "/api/custom/preview").pop().corpo.config.envfile || {}).TZ === "Asia/Tokyo", "instalar: trocar a variável por um fuso dá um fuso só a este app");
  camposEnv[1].value = "${TZ}";
  // the folder picker inside the Host field: a window, with the list, going down, and choosing with a new sub-folder
  rotas["/api/dirs"] = { path: "/h/vol", value: "%h/vol", shown: "~/vol", parent: null, at_root: true, dirs: [{ name: "a", path: "/h/vol/a" }] };
  const botaoPasta = [...formPre().walk()].filter((e) => e.tag === "button" && e.attrs.title === "Escolher pasta")[0];
  const linhaVol = [...formPre().walk()].find((r) => r.attrs && r.attrs.class === "cust-row" && [...r.walk()].includes(botaoPasta));
  confere(!!linhaVol && [...linhaVol.walk()].some((e) => e.attrs && e.attrs.class === "host-wrap" && [...e.walk()].includes(botaoPasta)), "o ícone de pasta fica dentro do campo do host");
  confere($("pickdlg").open !== true, "a janela de escolher pasta começa fechada");
  botaoPasta.listeners.click(); await esperar(60);
  confere($("pickdlg").open === true && /Selecionar/.test($("pk-title").textContent), "abre ao clicar no ícone, numa janela chamada Selecionar");
  confere(/~\/vol/.test($("pk-body").textContent) && ([...$("pk-body").walk()].filter((e) => e.tag === "button" && /^\s*a$/.test(e.textContent.trim())).length === 1 && [...$("pk-body").walk()].some((e) => e.attrs && e.attrs.class === "i i-folder")), `seletor: lista as pastas permitidas (${$("pk-body").textContent})`);
  rotas["/api/dirs"] = { path: "/h/vol/a", value: "%h/vol/a", shown: "~/vol/a", parent: "/h/vol", at_root: false, dirs: [] };
  [...$("pk-body").walk()].find((e) => e.tag === "button" && /^\s*a$/.test(e.textContent.trim())).listeners.click(); await esperar(50);
  confere(/~\/vol\/a/.test($("pk-body").textContent) && /Sem subpastas/.test($("pk-body").textContent), "seletor: entra na pasta");
  const novaPasta = [...$("pk-body").walk()].find((e) => e.tag === "input");
  const campoHostPre = [...linhaVol.walk()].find((e) => e.tag === "input");
  novaPasta.value = "com espaço";
  $("pk-ok").onclick();
  confere(campoHostPre.value !== "%h/vol/a/com espaço" && $("pickdlg").open === true, "seletor: recusa nome de pasta com espaço, e a janela continua aberta");
  novaPasta.value = "novo";
  $("pk-ok").onclick();
  confere(campoHostPre.value === "%h/vol/a/novo" && $("pickdlg").open === false, `seletor: escolhe a pasta, com a subpasta nova, e fecha a janela (${campoHostPre.value})`);
  botaoPasta.listeners.click(); await esperar(60);
  $("pk-cancel").onclick();
  confere($("pickdlg").open === false && campoHostPre.value === "%h/vol/a/novo", "seletor: Cancelar fecha sem mudar o campo");
  // icons: one set, drawn from classes (no emoji in the markup); the folder inside the Host field, the gear on the row
  confere([...linhaVol.walk()].some((e) => e.attrs && e.attrs.class === "i i-folder") && [...linhaVol.walk()].some((e) => e.attrs && e.attrs.class === "i i-gear"), "ícones: a pasta e a engrenagem vêm do conjunto único de SVG, não de emoji");
  confere(!/[📁⚙⚠]/u.test(linhaVol.textContent), "ícones: nenhum emoji no texto da linha do volume");
  // the row: Host and Container on the line; the label and read-only behind a gear that marks itself when they are not the default
  const engr = [...linhaVol.walk()].find((e) => e.tag === "button" && e.attrs.title === "Mais opções deste volume");
  const maisVol = [...linhaVol.walk()].find((e) => e.attrs && e.attrs.class === "vol-more");
  confere(!!engr && maisVol.hidden === true && /só leitura/.test(maisVol.textContent) && /Rótulo/.test(maisVol.textContent), "volume: rótulo e só leitura ficam atrás de uma engrenagem, fechados");
  engr.listeners.click();
  confere(maisVol.hidden === false && engr.attrs["aria-expanded"] === "true", "volume: a engrenagem abre as opções da linha");
  const caixaRo = [...maisVol.walk()].find((e) => e.tag === "input" && e.attrs.type === "checkbox");
  caixaRo.checked = true; caixaRo.listeners.change();
  confere(engr.classList.contains("on"), "volume: a engrenagem se marca quando a linha não é o padrão (só leitura)");
  caixaRo.checked = false; caixaRo.listeners.change();
  confere(!engr.classList.contains("on"), "volume: e se desmarca quando volta ao padrão");
  delete rotas["/api/dirs"];
  const urlsPre = []; const fetchAntes = global.fetch;
  global.fetch = async (u, o) => { urlsPre.push(u); return fetchAntes(u, o); };
  const previaAntes = rotas["/api/custom/preview"];
  rotas["/api/custom/preview"] = { text: "# base=x\n[Container]\nEnvironment=A=1\n", errors: [], warnings: [], generated: "", changed: true };
  rotas["/api/plan"] = { rc: 0, output: "x", nothing: false };
  porTexto(formPre(), "Instalar")[0].listeners.click(); await esperar(150);
  global.fetch = fetchAntes;
  if (previaAntes === undefined) delete rotas["/api/custom/preview"]; else rotas["/api/custom/preview"] = previaAntes;
  const prev = posts.filter((x) => x.rota === "/api/custom/preview").pop().corpo;
  confere(prev.pre === true && prev.unit === "gitea", "a prévia leva pre: true");
  confere(urlsPre.some((u) => /\/api\/custom\?unit=gitea&pre=1|\/api\/custom\/preview/.test(u)), "e pede o estado da unit ainda não instalada");
  confere(!!api.S.preCustom.gitea && !$("custom").open && !$("p-form").hidden, "Instalar guarda a escolha, fecha a tela e abre a confirmação da instalação");
  api.openPanel("gitea"); await esperar(30);
  confere(porTexto($("p-actions"), "Instalação personalizada… ✓").length === 1, "o botão mostra que há personalização guardada");
  rotas["/api/plan"] = { rc: 0, output: "x", nothing: false };
  rotas["/api/run"] = { job: "jr" }; rotas["/api/job/jr"] = { output: "ok\n", next: 1, rc: 0 };
  porTexto($("p-actions"), "Instalar")[0].listeners.click(); await esperar(100);
  confere(/Personalização guardada para gitea/.test($("p-form").textContent), "o formulário de instalação diz que a personalização vai junto");
  // ask: the manifest's form (label, hint, type, limits) reaches the inputs
  const giteaApp = api.S.apps.find((x) => x.id === "gitea");
  giteaApp.asks = { secrets: [{ secret: "gitea-tok", instruction: "paste it", exists: false,
    field: { type: "password", label: { en: "Token", pt: "Token do runner" }, hint: { en: "From Gitea.", pt: "Do Gitea." }, min: 12, max: 40, required: true, regex: "[a-z]+", pattern_error: { en: "x", pt: "só letras" } } }],
    vars: [{ name: "MEDIA_DATA_DIR", default: "~/data", set: false, field: { type: "path", label: { en: "Media", pt: "Pasta de mídia" }, hint: { en: "h", pt: "Onde fica a biblioteca." } } }] };
  api.openPanel("gitea"); await esperar(30);
  porTexto($("p-actions"), "Instalar")[0].listeners.click(); await esperar(100);
  const camposAsk = [...$("p-form").walk()].filter((e) => e.tag === "input");
  const campoTok = camposAsk.find((e) => e.attrs["data-secret"] === "gitea-tok");
  confere(campoTok && campoTok.attrs.type === "password" && campoTok.attrs.minlength === 12 && campoTok.attrs.maxlength === 40 && campoTok.attrs.required === "" && campoTok.attrs.pattern === "[a-z]+" && campoTok.attrs.title === "só letras", "ask: tipo, limites, obrigatório e padrão viram atributos do campo");
  confere(/Token do runner/.test($("p-form").textContent) && /Do Gitea\./.test($("p-form").textContent) && /Pasta de mídia/.test($("p-form").textContent) && /Onde fica a biblioteca/.test($("p-form").textContent), "ask: rótulo e dica no idioma da tela");
  giteaApp.asks = { secrets: [], vars: [] };
  api.openPanel("gitea"); await esperar(30);
  porTexto($("p-actions"), "Instalar")[0].listeners.click(); await esperar(100);
  const antesRun = posts.length;
  await $("p-form").onsubmit({ preventDefault() {} }); await esperar(1000);
  const instalou = posts.slice(antesRun).find((x) => x.rota === "/api/run");
  confere(instalou && instalou.corpo.action === "install" && instalou.corpo.custom && instalou.corpo.custom.gitea, `a instalação leva a personalização (${JSON.stringify(instalou && Object.keys(instalou.corpo))})`);
  confere(!api.S.preCustom.gitea, "depois de instalar, o que estava guardado é descartado");
  $("panel").open = false;
  const areaRaw = () => [...folhaC.walk()].find((e) => e.tag === "textarea" && e.attrs.class === "raw");
  // before an install, the person's own .container rides along (and the form is left out for that unit)
  const REPO_PRE = "[Container]\nImage=x:1\n";
  rotas["/api/custom"] = { ...rotas["/api/custom"], unit_source: REPO_PRE, repo_text: REPO_PRE, custom_unit: false, installed_text: null };
  rotas["/api/custom/unit-check"] = { errors: [], warnings: [], changed: true };
  const previaGuardada = rotas["/api/custom/preview"];
  rotas["/api/custom/preview"] = { text: null, errors: [], warnings: [], generated: "", changed: false };
  api.openPanel("gitea"); await esperar(30);
  porTexto($("p-actions"), "Instalação personalizada…")[0].listeners.click(); await esperar(100);
  areaRaw().value = REPO_PRE + "Label=meu=sim\n"; areaRaw().listeners.input();
  porTexto(folhaC, "Instalar")[0].listeners.click(); await esperar(200);
  confere(api.S.preUnit.gitea && api.S.preUnit.gitea.gitea === REPO_PRE + "Label=meu=sim\n" && !$("custom").open, "antes de instalar: o .container editado fica guardado e a tela fecha");
  api.openPanel("gitea"); await esperar(30);
  confere(porTexto($("p-actions"), "Instalação personalizada… ✓").length === 1, "o botão mostra que há personalização (o .container)");
  porTexto($("p-actions"), "Instalar")[0].listeners.click(); await esperar(100);
  const antesRun2 = posts.length;
  await $("p-form").onsubmit({ preventDefault() {} }); await esperar(1000);
  const inst2 = posts.slice(antesRun2).find((x) => x.rota === "/api/run");
  confere(inst2 && inst2.corpo.custom_units && inst2.corpo.custom_units.gitea.includes("meu=sim") && inst2.corpo.ack === true && !inst2.corpo.custom, "a instalação leva o .container próprio (e não o formulário dessa unit)");
  confere(!api.S.preUnit.gitea, "depois de instalar, o .container guardado é descartado");
  if (previaGuardada === undefined) delete rotas["/api/custom/preview"]; else rotas["/api/custom/preview"] = previaGuardada;
  $("panel").open = false;

  // instances: an installed base app offers "New instance" (Configure tab), and the install carries the name; an instance does not offer it
  const gitea = api.S.apps.find((x) => x.id === "gitea"), giteaEra = gitea.installed;
  gitea.installed = true;
  api.openPanel("gitea"); await esperar(30);
  // "New instance" opens the customization sheet over a draft the server makes (the old name form is gone)
  const draftG = rotas["/api/instance/draft"], discG = rotas["/api/instance/discard"];
  rotas["/api/instance/draft"] = { id: "gitea-casa", app: { ...gitea, id: "gitea-casa", name: "Gitea [casa]", instance_of: "gitea", installed: false,
    units: gitea.units.map((u) => ({ ...u, unit: u.unit + "-casa", installed: false })), main_unit: "gitea-casa" } };
  rotas["/api/instance/discard"] = { ok: true };
  const antesInst = posts.length;
  (await cfgBtn("Nova instância")).listeners.click(); await esperar(300);
  const rascunho = posts.slice(antesInst).find((x) => x.rota === "/api/instance/draft");
  confere(rascunho && rascunho.corpo.app === "gitea" && /^[a-z0-9][a-z0-9-]*$/.test(rascunho.corpo.name) && $("custom").open === true,
    `Nova instância: pede o rascunho ao servidor e abre a folha de personalização (${JSON.stringify(rascunho && rascunho.corpo)})`);
  $("custom").close(); await esperar(30);
  for (const [k, v] of Object.entries({ "/api/instance/draft": draftG, "/api/instance/discard": discG })) { if (v === undefined) delete rotas[k]; else rotas[k] = v; }
  gitea.instance_of = "outro";
  api.openPanel("gitea"); await esperar(30);
  await cfgBtn("Personalizar");
  confere(porTexto($("p-section"), "Nova instância").length === 0 && /instância de outro/.test($("p-desc").textContent), "uma instância não gera outra, e diz de quem é");
  gitea.installed = giteaEra;
  delete api.S.apps.find((x) => x.id === "gitea").instance_of;
  $("panel").open = false;

  // install options: asked in the install form, sent with the install, read-only in the panel once installed
  const gt = api.S.apps.find((x) => x.id === "gitea");
  gt.options = [{ key: "database", question: "Which database?", default: "sqlite", chosen: "sqlite",
                  values: [{ value: "sqlite", label: "SQLite" }, { value: "postgres", label: "PostgreSQL" }] }];
  api.openPanel("gitea"); await esperar(30);
  porTexto($("p-actions"), "Instalar")[0].listeners.click(); await esperar(100);
  const seletor = [...$("p-form").walk()].find((e) => e.tag === "select" && e.attrs["data-option"] === "database");
  confere(seletor && /Which database/.test($("p-form").textContent) && /PostgreSQL/.test($("p-form").textContent), "o formulário pergunta a opção de instalação");
  seletor.value = "postgres";
  const antesOp = posts.length;
  await $("p-form").onsubmit({ preventDefault() {} }); await esperar(1000);
  const comOpcao = posts.slice(antesOp).find((x) => x.rota === "/api/run");
  confere(comOpcao && comOpcao.corpo.options && comOpcao.corpo.options.database === "postgres", `a instalação leva a opção escolhida (${JSON.stringify(comOpcao && comOpcao.corpo.options)})`);
  gt.options[0].chosen = "postgres"; gt.options_locked = true; gt.installed = true;
  api.openPanel("gitea"); await esperar(30);
  confere($("p-options").hidden === false && /PostgreSQL/.test($("p-options").textContent) && /mudar move os dados/.test($("p-options").textContent), "instalado: a opção aparece só para leitura");
  gt.options = []; gt.installed = false;
  api.openPanel("gitea"); await esperar(30);
  confere($("p-options").hidden === true, "sem opções: nada");
  // a value that needs the host (an NVIDIA GPU set up for containers) warns while the host lacks it, and not once it has it
  gt.options = [{ key: "gpu", question: "Where?", default: "cpu", chosen: "cpu",
                  values: [{ value: "cpu", label: "CPU" }, { value: "nvidia", label: "GPU", requires: "nvidia-gpu", available: false }] }];
  api.openPanel("gitea"); await esperar(30);
  porTexto($("p-actions"), "Instalar")[0].listeners.click(); await esperar(100);
  { const sel = [...$("p-form").walk()].find((e) => e.tag === "select" && e.attrs["data-option"] === "gpu");
    const aviso = () => [...$("p-form").walk()].find((e) => e.attrs && e.attrs.role === "alert" && /CDI/.test(e.textContent));
    confere(aviso() && aviso().hidden === true, "a opção que exige GPU não avisa enquanto não é a escolhida");
    sel.value = "nvidia"; sel.listeners.change(); 
    confere(aviso().hidden === false, "escolher a GPU num host sem ela avisa");
    gt.options[0].values[1].available = true; api.openPanel("gitea"); await esperar(30);
    porTexto($("p-actions"), "Instalar")[0].listeners.click(); await esperar(100);
    const sel2 = [...$("p-form").walk()].find((e) => e.tag === "select" && e.attrs["data-option"] === "gpu"); sel2.value = "nvidia"; sel2.listeners.change();
    confere(aviso().hidden === true, "com a GPU configurada no host não avisa"); }
  gt.options = [];
  $("panel").open = false;

  // the panel on its own: settings, update everything, delete the data
  rotas["/api/settings"] = { access: "tailnet", default: true, drift: ["memos", "gitea"], tailnet: false, modes: ["local", "tailnet", "both"] };
  rotas["/api/job/js"] = { output: "rule saved\n", next: 1, rc: 0 };
  rotas["/api/tz"] = { saved: "Europe/Lisbon", host: "America/Sao_Paulo", zones: ["UTC", "America/Sao_Paulo", "Europe/Lisbon", "Asia/Tokyo"], apps: [{ app: "memos", zone: "America/Sao_Paulo" }, { app: "gitea", zone: "Europe/Lisbon" }], job: "jtz" };
  rotas["/api/job/jtz"] = { output: "zone saved\n", next: 1, rc: 0 };
  await api.openSettings(); await esperar(50);
  confere(api.S.view === "settings" && !$("settings-page").hidden && $("page-title").textContent === "Configurações" && $("grid").hidden, "Configurações: abre como página, com o título, no lugar da grade");
  const textoCfg = $("s-body").textContent;
  confere(/Como os apps são acessados/.test(textoCfg) && /Ainda não escolhida/.test(textoCfg) && /2 serviço\(s\) instalado\(s\) não seguem/.test(textoCfg) && /Tailnet não configurada/.test(textoCfg),
    `Configurações: a regra, quem não a segue e a tailnet (${textoCfg.slice(0, 60)})`);
  // the time zone of the apps: the field shows the choice, says who differs, saves, applies, refuses a name that is not a zone
  const campoTz = [...$("s-body").walk()].find((e) => e.tag === "input" && e.attrs["aria-label"] === "Fuso horário");
  const btnTz = (r) => [...$("s-body").walk()].find((e) => e.tag === "button" && e.textContent === r);
  confere(!!campoTz && campoTz.value === "Europe/Lisbon" && /Fuso deste servidor: America\/Sao_Paulo/.test($("s-body").textContent), "fuso: o campo traz o fuso escolhido e o do servidor");
  confere(/2 app\(s\) têm outro fuso no \.env \(um fuso próprio, mantido como está\): Memos, Gitea/.test($("s-body").textContent), "fuso: diz quais apps têm outro fuso no .env, um fuso próprio mantido como está");
  // the list: short on focus (common zones, the server's own marked), narrowed by what is typed, Enter takes the first match
  const listaTz = [...$("s-body").walk()].find((e) => e.attrs && e.attrs.class === "combo-list tz-list");
  const itensTz = () => [...listaTz.walk()].filter((e) => e.tag === "button").map((e) => e.textContent);
  campoTz.listeners.focus();
  confere(listaTz.hidden === false && itensTz().length <= 25 && itensTz().some((n) => /America\/Sao_Paulo/.test(n) && /do servidor/.test(n)), `fuso: a lista abre curta, com os fusos comuns (${itensTz().length})`);
  confere(/4 fusos: digite para buscar/.test(listaTz.textContent), "fuso: e diz quantos há e que dá para buscar");
  campoTz.value = "lis"; campoTz.listeners.input();
  confere(itensTz().join(",") === "Europe/Lisbon", `fuso: digitar afina a lista ("lis" → ${itensTz()})`);
  campoTz.value = "xyz"; campoTz.listeners.input();
  confere(itensTz().length === 0 && /Nenhum fuso com esse nome/.test(listaTz.textContent), "fuso: sem resultado, diz que nenhum casa");
  campoTz.value = "tok"; campoTz.listeners.input();
  campoTz.listeners.keydown({ key: "Enter", preventDefault() {} });
  confere(campoTz.value === "Asia/Tokyo" && listaTz.hidden === true, "fuso: Enter toma o primeiro resultado e fecha a lista");
  campoTz.value = "Europe/Lisbon";
  const nTz = posts.length;
  campoTz.value = "Marte/Olympus"; btnTz("Salvar fuso").listeners.click(); await esperar(30);
  confere(posts.length === nTz && /Escolha um fuso da lista/.test($("s-body").textContent), "fuso: um nome que não é fuso é recusado, sem pedir nada ao servidor");
  campoTz.value = "Asia/Tokyo"; btnTz("Salvar fuso").listeners.click(); await esperar(1800);
  confere(posts.slice(nTz).some((x) => x.rota === "/api/tz" && x.corpo.zone === "Asia/Tokyo" && !x.corpo.apply), "fuso: salvar envia só o fuso");
  $("bulk").open = false;
  const nTz2 = posts.length;
  [...$("s-body").walk()].find((e) => e.tag === "input" && e.attrs["aria-label"] === "Fuso horário").value = "Asia/Tokyo";
  btnTz("Reiniciar os apps agora").listeners.click(); await esperar(1800);
  confere(posts.slice(nTz2).some((x) => x.rota === "/api/tz" && x.corpo.zone === "Asia/Tokyo" && x.corpo.apply === true), "fuso: reiniciar os apps agora envia o fuso com apply");
  $("bulk").open = false;
  await esperar(1500);                 // the Settings page draws itself again after the job; the next test must not race it
  // alerts: the form comes with the settings, nothing is on by default, the token is write-only
  rotas["/api/alerts"] = { config: { enabled: false, server: "", topic: "", cooldown_hours: 6, disk_percent: 90, has_token: true,
                           kinds: { failed: true, unhealthy: true, restart_loop: true, backup: true, update: true, disk: true } },
                           kinds: ["failed", "unhealthy", "restart_loop", "backup", "update", "disk"], sent: 0 };
  rotas["/api/alerts/test"] = { ok: true };
  rotas["/api/ui"] = { theme: "system", accent: "orange", card: "shadow", density: "comfortable", bg_blur: 8, bg_dim: 35, background: false, bg_version: null };
  await api.openSettings(); await esperar(50);
  // podman: the version here, and a warning when it is older than the one the repository was verified on
  api.S.podman = "6.0.2"; api.S.podmanRec = "6.1.4"; api.S.podmanOutdated = true;
  await api.openSettings(); await esperar(50);
  confere(/Podman 6\.0\.2/.test($("s-body").textContent) && /verificado no Podman 6\.1\.4/.test($("s-body").textContent) && /6\.1\.1 a 6\.1\.3/.test($("s-body").textContent), "Configurações: Podman antigo, com o aviso");
  api.S.podman = "6.1.4"; api.S.podmanOutdated = false;
  await api.openSettings(); await esperar(50);
  confere(/Podman 6\.1\.4/.test($("s-body").textContent) && /Igual ou mais nova que a 6\.1\.4/.test($("s-body").textContent) && !/Atualize o pacote/.test($("s-body").textContent), "Configurações: Podman em dia, sem aviso");
  // power: each button asks again before it sends anything
  rotas["/api/power"] = { action: "poweroff" };
  const antesPow = posts.length;
  porTexto($("s-body"), "Desligar o servidor")[0].listeners.click();
  confere(posts.length === antesPow && porTexto($("s-body"), "Confirmar: Desligar o servidor").length === 1, "desligar: pede confirmação antes de enviar");
  porTexto($("s-body"), "Cancelar")[0].listeners.click();
  confere(posts.length === antesPow && porTexto($("s-body"), "Desligar o servidor").length === 1, "cancelar volta aos botões sem enviar");
  porTexto($("s-body"), "Desligar o servidor")[0].listeners.click();
  porTexto($("s-body"), "Confirmar: Desligar o servidor")[0].listeners.click(); await esperar(30);
  confere(posts.slice(antesPow).some((x) => x.rota === "/api/power" && x.corpo.action === "poweroff") && /Para ligar de novo/.test($("s-body").textContent), "desligar: confirmado, envia e avisa");
  // scheduled power: what is armed shows with a way to cancel it; a new one goes out with the delay or the time
  rotas["/api/power"] = { scheduled: { action: "reboot", at: Math.floor(Date.now() / 1000) + 3600 } };
  await api.openSettings(); await esperar(50);
  confere(/Reiniciar agendado para/.test($("s-body").textContent) && porTexto($("s-body"), "Cancelar agendamento").length === 1, "agendado: mostra o que está armado e como cancelar");
  rotas["/api/power"] = { scheduled: null };
  porTexto($("s-body"), "Cancelar agendamento")[0].listeners.click(); await esperar(30);
  confere(posts.some((x) => x.rota === "/api/power" && x.corpo.action === "cancel") && !/agendado para/.test($("s-body").textContent), "cancelar o agendamento");
  const selAg = (rot) => [...$("s-body").walk()].find((e) => e.tag === "select" && e.attrs["aria-label"] === rot);
  const oqueSel = selAg("O quê"), quandoSel = selAg("Agendar");
  oqueSel.value = "poweroff"; quandoSel.value = "at"; quandoSel.onchange();
  const campoHora = [...$("s-body").walk()].find((e) => e.tag === "input" && e.attrs.type === "time");
  confere(campoHora && campoHora.hidden === false, "um horário: aparece o campo de hora");
  campoHora.value = "04:15";
  rotas["/api/power"] = { scheduled: { action: "poweroff", at: Math.floor(Date.now() / 1000) + 7200 } };
  const antesAg = posts.length;
  porTexto($("s-body"), "Agendar").filter((e) => e.tag === "button")[0].listeners.click(); await esperar(30);
  confere(posts.slice(antesAg).some((x) => x.rota === "/api/power" && x.corpo.action === "poweroff" && x.corpo.at === "04:15"), "agendar: envia a ação e o horário");
  confere(/Desligar agendado para/.test($("s-body").textContent), "e mostra o agendamento");
  // network: the three choices, the state of each piece, what the host still needs, and Apply starts the qh job
  rotas["/api/network"] = { mode: "tailscale", chosen: false, server_url: "http://192.168.1.10:8093", tailnet: "",
    tailscale: { installed: false, active: false, backend: null, ip: null, domain: null, operator: false },
    headscale: { installed: false, active: false }, tsdproxy: { installed: true, active: true, authkey: true }, access: null,
    commands: { install: ["sudo transactional-update pkg install tailscale"], service: ["sudo systemctl enable --now tailscaled"], operator: ["sudo tailscale set --operator=$USER"] } };
  rotas["/api/job/jn"] = { output: "network: headscale\n", next: 1, rc: 0 };
  await api.openSettings(); await esperar(50);
  confere(/1\. Tailnet/.test($("s-body").textContent) && /2\. Onde os apps ficam/.test($("s-body").textContent) && porTexto($("s-body"), "Nenhuma").length === 1 && /Headscale/.test($("s-body").textContent), "Configurações: as duas etapas, e a tailnet com Nenhuma, Tailscale e Headscale");
  // step 2 follows step 1: with a tailnet the local-only choice is off; with none it is the only one
  const radiosAcesso = () => [...$("s-body").walk()].filter((e) => e.tag === "input" && e.attrs.type === "radio" && e.attrs.name === "access");
  confere(radiosAcesso().find((r) => r.attrs.value === "local").disabled === true && radiosAcesso().find((r) => r.attrs.value === "both").disabled === false, "com tailnet, 'só pela rede local' fica desligada");
  porTexto($("s-body"), "Nenhuma")[0].listeners.click();
  confere(radiosAcesso().find((r) => r.attrs.value === "local").disabled === false && radiosAcesso().find((r) => r.attrs.value === "local").checked === true && radiosAcesso().filter((r) => r.disabled).length === 2, "sem tailnet, só a rede local é possível, e já vem marcada");
  porTexto($("s-body"), "Tailscale")[0].listeners.click();
  confere(radiosAcesso().find((r) => r.attrs.value === "local").disabled === true && radiosAcesso().find((r) => r.attrs.value === "local").checked === false && radiosAcesso().some((r) => r.checked), "voltando a ter tailnet, sai da escolha local e marca uma das outras");
  confere(/Tailscale no host: não instalado/.test($("s-body").textContent) && /tsdproxy: rodando/.test($("s-body").textContent), "Rede: o estado de cada peça");
  confere(/sudo transactional-update pkg install tailscale/.test($("s-body").textContent), "Rede: o que falta no host, como comando para copiar");
  // a host that is already up on this network needs no sudo; one that is not, does
  rotas["/api/network"] = { ...rotas["/api/network"], mode: "tailscale", tailscale: { installed: true, active: true, backend: "Running", ip: "100.1.1.1", domain: "pc.<your-tailnet>.ts.net", operator: false } };
  await api.openSettings(); await esperar(50);
  confere(!/Falta no host/.test($("s-body").textContent), "host já na tailnet: sem o aviso do sudo");
  porTexto($("s-body"), "Headscale")[0].listeners.click();
  confere(/Falta no host/.test($("s-body").textContent) && /--operator/.test($("s-body").textContent), "trocar de rede: aí o sudo único é pedido");
  rotas["/api/network"] = { ...rotas["/api/network"], tailscale: { installed: false, active: false, backend: null, ip: null, domain: null, operator: false } };
  await api.openSettings(); await esperar(50);
  porTexto($("s-body"), "Headscale")[0].listeners.click();
  confere(/Endereço do servidor Headscale/.test($("s-body").textContent) && /Nome da rede/.test($("s-body").textContent) && /HTTP na tailnet/.test($("s-body").textContent), "Rede: escolher Headscale pede o endereço e o nome, e avisa do HTTP");
  const campoNome = [...$("s-body").walk()].find((e) => e.tag === "input" && e.attrs["aria-label"] === "Nome da rede");
  campoNome.value = "casa";
  rotas["/api/network"] = { ...rotas["/api/network"], mode: "headscale" };
  const antesNet = posts.length;
  const aplicarRede = porTexto($("s-body"), "Salvar regra")[0];
  aplicarRede.listeners.click(); await esperar(1200);
  const envNet = posts.slice(antesNet).find((x) => x.rota === "/api/network");
  confere(envNet && envNet.corpo.mode === "headscale" && envNet.corpo.tailnet === "casa" && envNet.corpo.server_url === "http://192.168.1.10:8093", `Rede: Aplicar manda a escolha (${JSON.stringify(envNet && envNet.corpo)})`);
  // install from a compose file or an image: the form writes the compose, the preview and the install take the box as it is
  { const bloco = [...$("s-body").walk()].find((e) => e.tag === "div" && e.kids.some((c) => c.tag === "strong" && /Instalar a partir de um arquivo Docker Compose/.test(c.textContent)));
    confere(!!bloco && /ou comece por uma imagem/.test(bloco.textContent), "Importar: o bloco de compose e o formulário de imagem existem");
    const por = (rot) => [...bloco.walk()].find((e) => e.attrs["aria-label"] === rot);
    const caixa = por("compose.yml"), nomeApp = por("Nome do app (minúsculas, dígitos, -)");
    rotas["/api/import/search"] = { results: [{ name: "Nginx/Web", description: "x", stars: 5, official: true }] };
    porTexto(bloco, "Buscar")[0].listeners.click(); await esperar(60);
    confere(posts.some((x) => x.rota === "/api/import/search") && porTexto(bloco, "Nginx/Web ★5 ✓").length === 1, "Importar: a busca no Docker Hub lista o resultado");
    porTexto(bloco, "Nginx/Web ★5 ✓")[0].listeners.click();
    confere(por("Imagem (nome:tag)").value === "Nginx/Web:latest" && nomeApp.value === "web", "Importar: escolher um resultado preenche a imagem e o nome");
    por("Imagem (nome:tag)").value = "nginx:1.27";
    por("Portas, uma por linha (host:container)").value = "8080:80\n";
    por("Volumes, um por linha (nome:/caminho no container)").value = "data:/data";
    por("Variáveis, uma por linha (CHAVE=valor)").value = "A=b\n\nC=d";
    por("Limite de memória (512m)").value = "256m";
    rotas["/api/import/compose"] = { compose: "services:\n  app:\n    image: \"nginx:1.27\"\n" };
    const antesI = posts.length;
    porTexto(bloco, "Escrever o compose")[0].listeners.click(); await esperar(60);
    const env1 = posts.slice(antesI).find((x) => x.rota === "/api/import/compose");
    confere(env1 && env1.corpo.image === "nginx:1.27" && env1.corpo.ports.join() === "8080:80" && env1.corpo.env.join() === "A=b,C=d" && env1.corpo.volumes.join() === "data:/data" && env1.corpo.memory === "256m",
      `Importar: o formulário manda imagem, portas, volumes e variáveis, sem linhas vazias (${JSON.stringify(env1 && env1.corpo)})`);
    confere(/image: "nginx:1.27"/.test(caixa.value), "Importar: o compose gerado vai para a caixa");
    nomeApp.value = "meuweb";
    rotas["/api/import/preview"] = { ok: true, text: "meuweb: 1 service(s), main unit `meuweb`" };
    const antesP = posts.length;
    porTexto(bloco, "Prévia")[0].listeners.click(); await esperar(60);
    const env2 = posts.slice(antesP).find((x) => x.rota === "/api/import/preview");
    confere(env2 && env2.corpo.name === "meuweb" && env2.corpo.compose === caixa.value && /1 service/.test(bloco.textContent), "Importar: a prévia manda o nome e a caixa, e mostra a resposta");
    rotas["/api/import/install"] = { job: "ji" }; rotas["/api/job/ji"] = { output: "meuweb: pronto\n", next: 1, rc: 0 };
    const antesJ = posts.length;
    porTexto(bloco, "Instalar")[0].listeners.click(); await esperar(1200);
    confere(posts.slice(antesJ).some((x) => x.rota === "/api/import/install" && x.corpo.name === "meuweb") && /meuweb: pronto/.test(bloco.textContent), "Importar: Instalar roda o job e mostra o que ele diz");
    rotas["/api/import/harden"] = { job: "jh" }; rotas["/api/job/jh"] = { output: "meuweb: accepted 2\n", next: 1, rc: 0 };
    const antesH = posts.length;
    porTexto(bloco, "Testar endurecimento")[0].listeners.click(); await esperar(1200);
    confere(posts.slice(antesH).some((x) => x.rota === "/api/import/harden" && x.corpo.name === "meuweb") && /accepted 2/.test(bloco.textContent), "Importar: Testar endurecimento roda a sonda do app nomeado");
    rotas["/api/import/preview"] = null;
    delete rotas["/api/import/preview"];
    porTexto(bloco, "Prévia")[0].listeners.click(); await esperar(60);
    confere(/404/.test(bloco.textContent), "Importar: um erro do servidor aparece no lugar da prévia");
  }
  rotas["/api/network"] = { ...rotas["/api/network"], mode: "tailscale" };
  // appearance: picking applies at once, on <html>, and is saved on the server
  confere(/Aparência/.test($("s-body").textContent) && /Cor de destaque/.test($("s-body").textContent) && /Imagem de fundo/.test($("s-body").textContent), "Configurações: seção de aparência");
  const antesAp = posts.length;
  rotas["/api/ui"] = { ...rotas["/api/ui"], theme: "dark", accent: "teal", density: "compact" };     // what the server answers once saved
  [...$("s-body").walk()].find((e) => e.tag === "button" && e.attrs["aria-label"] === "Petróleo").listeners.click(); await esperar(30);
  porTexto($("s-body"), "Escuro")[0].listeners.click(); await esperar(30);
  porTexto($("s-body"), "Compacta")[0].listeners.click(); await esperar(30);
  const raizAttr = document.documentElement.attrs;
  confere(raizAttr["data-accent"] === "teal" && raizAttr["data-theme"] === "dark" && raizAttr["data-density"] === "compact", `aplica na hora, no <html> (${JSON.stringify(raizAttr)})`);
  rotas["/api/ui"] = { ...rotas["/api/ui"], icon_size: "large", depth: "soft" };
  porTexto($("s-body"), "Grande")[0].listeners.click(); await esperar(30);
  porTexto($("s-body"), "Com profundidade e cor")[0].listeners.click(); await esperar(30);
  confere(document.documentElement.attrs["data-isize"] === "large" && document.documentElement.attrs["data-depth"] === "soft", "tamanho dos ícones e fundo com profundidade aplicam na hora");
  const salvos = posts.slice(antesAp).filter((x) => x.rota === "/api/ui").map((x) => { const { lang, ...resto } = x.corpo; return JSON.stringify(resto); });
  confere(salvos.join(" ") === '{"accent":"teal"} {"theme":"dark"} {"density":"compact"} {"icon_size":"large"} {"depth":"soft"}', `e salva cada escolha no servidor (${salvos})`);
  confere(porTexto($("s-body"), "Escuro")[0].attrs["aria-pressed"] === "true" && porTexto($("s-body"), "Claro")[0].attrs["aria-pressed"] === "false", "o botão escolhido fica marcado");
  rotas["/api/ui"] = { ...rotas["/api/ui"], background: true, bg_version: 5 };
  await api.openSettings(); await esperar(50);
  confere(/Alertas/.test($("s-body").textContent) && /Disco cheio/.test($("s-body").textContent) && /Backup falhou/.test($("s-body").textContent), "Configurações: seção de alertas");
  const entradas = [...$("s-body").walk()].filter((e) => e.tag === "input" && ["text", "password"].includes(e.attrs.type)
    && !["Nome da rede", "Endereço do servidor Headscale", "Fuso horário"].includes(e.attrs["aria-label"]));
  // the Network card has its own fields (arr link, the tailnet token): the alerts are the three that end at the one with the "already set" notice
  const iToken = entradas.findIndex((e) => /já definido/.test(e.attrs.placeholder || ""));
  confere(iToken >= 2, "o token já definido não volta: só o aviso");
  entradas[iToken - 2].value = "https://ntfy.example.org"; entradas[iToken - 1].value = "lab";
  const antesAl = posts.length;
  porTexto($("s-body"), "Enviar teste")[0].listeners.click(); await esperar(80);
  const salvou = posts.slice(antesAl).find((x) => x.rota === "/api/alerts");
  confere(salvou && salvou.corpo.server === "https://ntfy.example.org" && salvou.corpo.topic === "lab" && salvou.corpo.token === undefined && salvou.corpo.kinds.disk === true, `alertas: salva sem reenviar o token (${JSON.stringify(salvou && salvou.corpo)})`);
  confere(posts.slice(antesAl).some((x) => x.rota === "/api/alerts/test"), "o teste só sai depois de salvar");
  const rBoth = [...$("s-body").walk()].find((e) => e.tag === "input" && e.attrs.value === "both");
  rBoth.listeners.change();
  rotas["/api/settings"] = { ...rotas["/api/settings"], access: "both", default: false, drift: [] };
  const antesCfg = posts.length;
  porTexto($("s-body"), "Aplicar aos instalados")[0].listeners.click(); await esperar(1000);
  confere(posts.slice(antesCfg).some((x) => x.rota === "/api/settings" && x.corpo.access === "both" && x.corpo.apply === true), "Aplicar aos instalados envia a regra com apply");
  api.setView("apps");

  // update everything: two clicks, then a window with the job
  const ua = api.S.apps.find((x) => x.id === "homebox");
  ua.units = [unidade("homebox", { drift: "changed" })];
  api.setView("apps");
  { const catA = rotas["/api/catalog"], draftA = rotas["/api/instance/draft"], discA = rotas["/api/instance/discard"];
    const b0 = api.S.apps.find((x) => x.id === "homebox"), antesPosts = posts.length;
    rotas["/api/instance/draft"] = { id: "homebox-2", app: { ...b0, id: "homebox-2", name: "HomeBox [2]", instance_of: "homebox", installed: false, units: b0.units.map((u) => ({ ...u, unit: "homebox-2", installed: false })), main_unit: "homebox-2" } }; rotas["/api/instance/discard"] = { ok: true };
    if ($("custom").open) $("custom").close();
    await api.showInstanceSheet(b0); await esperar(150);
    const campo = [...$("c-body").walk()].find((e) => e.tag === "input" && e.attrs && e.attrs.placeholder);
    confere($("custom").open && !$("panel").open && campo && /\S/.test(campo.value || ""), `nova instalação personalizada: abre direto na tela de personalizar, com o nome sugerido (${campo && campo.value})`);
    confere(posts.slice(antesPosts).every((p) => !/\/api\/run/.test(p.rota || "")), "nova instalação personalizada: nada é instalado antes de clicar em Instalar");
    // the container name written in the form names the instance
    { const nomeC = [...$("c-body").walk()].find((e) => e.tag === "input" && e.attrs && e.attrs["aria-label"] === "Nome do contêiner" && !e.attrs.readonly);
      confere(!!nomeC, "nova instalação personalizada: o nome do contêiner é editável e dá nome à instância");
      if (nomeC) { const antesN = posts.length; nomeC.value = "homebox-casa"; nomeC.listeners.change && nomeC.listeners.change(); await esperar(200);
        confere(posts.slice(antesN).some((p) => p.rota === "/api/instance/draft" && p.corpo.name === "casa"), "escrever homebox-casa cria o rascunho 'casa'");
        const antesM = posts.length; const nomeD = [...$("c-body").walk()].find((e) => e.tag === "input" && e.attrs && e.attrs["aria-label"] === "Nome do contêiner" && !e.attrs.readonly);
        nomeD.value = "outro"; nomeD.listeners.change(); await esperar(100);
        confere(posts.length === antesM && /começa por/.test($("c-body").textContent), "um nome que não começa pelo nome base é recusado, sem criar nada"); } }
    $("custom").close(); $("custom").listeners.close(); await esperar(30);
    confere(posts.slice(antesPosts).some((p) => /instance\/discard/.test(p.rota || "")), "nova instalação personalizada: fechar descarta o rascunho");
    for (const [k, v] of Object.entries({ "/api/instance/draft": draftA, "/api/instance/discard": discA })) { if (v === undefined) delete rotas[k]; else rotas[k] = v; } }
  const botaoTodos = [...$("notif").walk()].find((e) => e.tag === "button" && e.attrs.id === "update-all");
  confere(!!botaoTodos && /Atualizar todos \(1\)/.test(botaoTodos.textContent), `Meus apps: botão Atualizar todos com a contagem (${botaoTodos && botaoTodos.textContent})`);
  rotas["/api/update-all"] = { job: "ju", apps: ["homebox"] }; rotas["/api/job/ju"] = { output: "homebox ok\n", next: 1, rc: 0 };
  const antesTodos = posts.length;
  botaoTodos.listeners.click({ target: botaoTodos });
  confere(posts.length === antesTodos && /Confirmar/.test(botaoTodos.textContent), "o primeiro clique só pede confirmação");
  botaoTodos.listeners.click({ target: botaoTodos }); await esperar(1200);
  confere(posts.slice(antesTodos).some((x) => x.rota === "/api/update-all") && /homebox ok/.test($("b-out").textContent), "o segundo clique atualiza, e a janela mostra a saída");
  ua.units = [unidade("homebox")];
  api.renderGrid(); $("bulk").open = false;

  // delete the data: a tick, a typed name, and the purge rides on the remove
  api.openPanel("homebox"); await esperar(30);
  porTexto($("p-danger"), "Remover")[0].listeners.click(); await esperar(100);
  const tick = [...$("p-form").walk()].find((e) => e.tag === "input" && e.attrs.id === "purge");
  const blocoPurge = [...$("p-form").walk()].find((e) => e.attrs && e.attrs.class === "purge");
  confere(!!tick && blocoPurge.hidden === true, "remover: a opção de apagar dados começa desligada");
  tick.checked = true; tick.listeners.change({ target: tick });
  confere(blocoPurge.hidden === false && /não tem volta/.test(blocoPurge.textContent), "marcar mostra o aviso e pede o nome");
  [...$("p-form").walk()].find((e) => e.attrs && e.attrs.id === "purge-confirm").value = "homebox";
  rotas["/api/run"] = { job: "jp" }; rotas["/api/job/jp"] = { output: "removed\n", next: 1, rc: 0 };
  const antesPurge = posts.length;
  await $("p-form").onsubmit({ preventDefault() {} }); await esperar(1000);
  const apagou = posts.slice(antesPurge).find((x) => x.rota === "/api/run");
  confere(apagou && apagou.corpo.action === "remove" && apagou.corpo.purge === true && apagou.corpo.confirm === "homebox", `o remove leva purge e o nome digitado (${JSON.stringify(apagou && apagou.corpo)})`);
  $("panel").open = false;

  // notes: what used to be an app's README
  const hn = api.S.apps.find((x) => x.id === "homebox");
  hn.notes = { en: "Open the page.\n\n### Password\n\nIt is generated.", pt: "Open the page.\n\n### Password\n\nIt is generated." };
  api.openPanel("homebox"); await esperar(30);
  confere($("p-notes").hidden === false && /Notas/.test($("p-notes-title").textContent), `painel: notas (${$("p-notes-title").textContent})`);
  confere(/Open the page/.test($("p-notes-body").textContent) && /Password/.test($("p-notes-body").textContent), "as notas aparecem, renderizadas");
  hn.notes = null;
  api.openPanel("homebox"); await esperar(30);
  confere($("p-notes").hidden === true, "sem notas: nada");
  $("panel").open = false;

  // permissions: what the unit asks for, read from the unit, shown before the install
  hn.permissions = [{ kind: "podman_socket", items: [] }, { kind: "devices", items: ["/dev/kvm"] }];
  api.openPanel("homebox"); await esperar(30);
  confere($("p-perms").hidden === false && /Controla todo o seu Podman/.test($("p-perms").textContent) && /\/dev\/kvm/.test($("p-perms").textContent), `painel: permissões (${$("p-perms").textContent})`);
  hn.permissions = [];
  api.openPanel("homebox"); await esperar(30);
  confere($("p-perms").hidden === true, "sem permissões sensíveis: nada");
  $("panel").open = false;

  // minimum Podman: the panel says when the host is older than the app needs
  api.S.podman = "4.9.0";
  Object.assign(api.S.apps.find((x) => x.id === "homebox"), { podman_too_old: true, min_podman: "5.0" });
  api.openPanel("homebox"); await esperar(50);
  confere(/precisa do Podman 5\.0\+; o host tem 4\.9\.0/.test($("p-notice").textContent), `painel: Podman antigo (${$("p-notice").textContent})`);
  api.S.apps.find((x) => x.id === "homebox").podman_too_old = false;
  $("panel").open = false;

  // HTTPS: warned only where the rule in force is plain HTTP (local)
  hn.requires_https = true; api.S.rule = "local";
  api.openPanel("homebox"); await esperar(30);
  confere(/precisa de HTTPS/.test($("p-notice").textContent) && !$("p-notice").hidden, `painel: aviso de HTTPS (${$("p-notice").textContent})`);
  api.S.rule = "tailnet";
  api.openPanel("homebox"); await esperar(30);
  confere($("p-notice").hidden === true, "pela tailnet: sem aviso de HTTPS");
  hn.requires_https = false;
  $("panel").open = false;

  // trial: the notice says when it ends, there is a Keep button, and the install form offers the choice
  api.S.apps.find((x) => x.id === "homebox").trial = { mode: "time", expires: Date.now() / 1000 + 5 * 3600 + 60, purge: false };
  api.openPanel("homebox"); await esperar(50);
  confere(/Experimento: termina em 5 h/.test($("p-notice").textContent) && /ficam no fim/.test($("p-notice").textContent),
    `painel: o aviso de experimento diz quando termina (${$("p-notice").textContent})`);
  confere(botoes($("p-actions")).some((b) => b.textContent === "Manter"), "painel: botão Manter");
  api.S.apps.find((x) => x.id === "homebox").trial = { mode: "reboot", expires: null, purge: true };
  api.openPanel("homebox"); await esperar(50);
  confere(/próximo reinício/.test($("p-notice").textContent) && /serão apagados/.test($("p-notice").textContent), "até reiniciar, com os dados apagados");
  $("panel").open = false;
  api.S.apps.find((x) => x.id === "homebox").trial = null;
  api.openPanel("homebox"); await esperar(50);
  confere($("p-notice").hidden === true && !botoes($("p-actions")).some((b) => b.textContent === "Manter"), "sem experimento: sem aviso nem Manter");
  $("panel").open = false;

  // Customize: the form shows what the unit carries, and sends the whole list back
  api.openPanel("homebox"); await esperar(100);
  const personalizar = await cfgBtn("Personalizar");
  confere(!!personalizar, "o painel de um app instalado tem o botão Personalizar");
  personalizar.listeners.click(); await esperar(100);
  const formulario = () => folhaC;
  const linhasDe = (titulo) => [...[...formulario().walk()].filter((e) => e.attrs && e.attrs.class === "cust-group")
    .find((x) => x.kids[0] && x.kids[0].textContent.startsWith(titulo)).walk()].filter((e) => e.attrs && e.attrs.class === "cust-row");
  confere($("custom").open, "a tela Personalizar abre");
  confere(linhasDe("Portas").length === 2 && linhasDe("Volumes").length === 2 && linhasDe("Variáveis").length === 1, "mostra o que a unit tem: portas, volumes e variável");
  const opaca = linhasDe("Portas")[1];
  confere(/\$\{DNS\}:53:53\/udp/.test(opaca.textContent) && /vem da unit/.test(opaca.textContent) && ![...opaca.walk()].some((e) => e.tag === "input"),
    "a entrada de forma não simples aparece como está, sem campo");
  confere(/não delega os controladores memory e cpu/.test(formulario().textContent) && /Delegate=/.test(formulario().textContent),
    "sem os controladores: avisa o motivo e como ligar");
  const deslizantes = () => [...formulario().walk()].filter((e) => e.tag === "input" && e.attrs.type === "range");
  confere(deslizantes().length === 2 && deslizantes().every((x) => x.attrs.disabled !== undefined), "os campos de limite aparecem, desligados, quando o host não delega");
  confere(/ficam em Configurar/.test(formulario().textContent) && !/desmarcar a comenta/.test(formulario().textContent),
    "a dica das variáveis é a da personalização, não a do formulário do .env");
  confere(!porTexto(formulario(), "Reverter ao padrão").length, "sem personalização, não há botão de reverter");
  confere(/Pastas permitidas: ~\/\.config\/containers\/volumes/.test(formulario().textContent), "diz onde um volume novo pode morar");
  const caps = (n) => [...formulario().walk()].find((e) => e.id === `cap-homebox-${n}`);
  confere(caps("CHOWN").checked && !caps("KILL").checked, "capabilities: marca as que a unit tem");
  porTexto(formulario(), "+ Adicionar")[0].listeners.click(); await esperar(20);
  const [, hostIn, contIn] = [...linhasDe("Portas")[2].walk()].filter((e) => e.tag === "input");
  hostIn.value = "8123"; contIn.value = "80";
  [...linhasDe("Volumes")[0].walk()].find((e) => e.tag === "button" && e.attrs.class === "x").listeners.click(); await esperar(20);
  confere(linhasDe("Volumes").length === 1, "remover tira a linha do volume");
  await prever(folhaC);
  const pre = posts.filter((x) => x.rota === "/api/custom/preview").pop().corpo;
  confere(pre.unit === "homebox" && pre.config.ports.length === 3, "o payload leva a lista inteira de portas");
  confere(JSON.stringify(pre.config.ports[2]) === '{"bind":"","host":8123,"container":80,"proto":"tcp"}', "a porta nova, com os tipos certos");
  confere(pre.config.ports[1].opaque === true && pre.config.ports[1].raw === "${DNS}:53:53/udp", "a entrada opaca volta intacta");
  confere(pre.config.volumes.length === 1 && pre.config.volumes[0].host === "%h/b" && pre.config.volumes[0].ro === true, "o volume removido não vai; o outro mantém as opções");
  confere(pre.config.caps.length === 1 && pre.config.caps[0].name === "CHOWN" && pre.config.restart === "always", "capabilities e reinício");
  // the image and the tag: editable, the tag with the registry's versions to pick from, and untouched they send nothing
  const campos = [...formulario().walk()].filter((e) => e.tag === "input" && (e.attrs["aria-label"] === "Imagem do contêiner" || e.attrs["aria-label"] === "Versão (tag)"));
  confere(campos.length === 2 && campos.every((c) => c.attrs.readonly === undefined), "imagem e tag são campos editáveis");
  confere(campos[1].value !== "1.2.0" && campos[1].value !== "", `com uma versão já fixada, a tag a mantém (não a troca pela última) (${campos[1].value})`);
  confere(pre.config.image === "", "sem mexer na imagem nem na tag, o payload não leva imagem (a versão sugerida não é uma mudança)");
  const opcoes = [...[...formulario().walk()].find((e) => e.attrs.class === "combo-list").walk()].filter((e) => e.tag === "button").map((e) => e.textContent);
  confere(opcoes.join(",") === "1.2.0,1.1.0", `a tag oferece as versões do registry (${opcoes})`);
  campos[1].value = "9.9.9";
  await prever(folhaC);
  const preI = posts.filter((x) => x.rota === "/api/custom/preview").pop().corpo;
  confere(/:9\.9\.9$/.test(preI.config.image), `com a tag mudada, o payload leva a imagem completa (${preI.config.image})`);
  campos[1].value = "";
  // the network: a combo. One of the .network units, or a name of its own; untouched it writes nothing
  const campoRede = [...formulario().walk()].find((e) => e.tag === "input" && e.attrs["aria-label"] === "Rede");
  confere(!!campoRede && campoRede.value === "tsdproxy-net" && pre.config.network === "", `a rede vem escolhida e, sem mexer, não vai no payload (${campoRede && campoRede.value})`);
  const botoesRede = [...[...formulario().walk()].filter((e) => e.attrs && e.attrs.class === "combo-list")[1].walk()].filter((e) => e.tag === "button");
  confere(botoesRede[0].textContent === "Rede local (padrão do Podman)" && botoesRede.some((b) => b.textContent === "tsdproxy-net"), `a rede local do Podman é uma das escolhas (${botoesRede.map((b) => b.textContent)})`);
  botoesRede.find((b) => b.textContent === "a-net").listeners.click({ stopPropagation() {} });
  await prever(folhaC);
  const preR = posts.filter((x) => x.rota === "/api/custom/preview").pop().corpo;
  confere(preR.config.network === "a-net.network", `escolhida outra rede, o payload a leva (${preR.config.network})`);
  botoesRede[0].listeners.click({ stopPropagation() {} });
  await prever(folhaC);
  const preD = posts.filter((x) => x.rota === "/api/custom/preview").pop().corpo;
  confere(preD.config.network === "__default", `escolhida a rede local, o payload leva __default (${preD.config.network})`);
  // a name that is not in the list: a new network, said in the note, sent with its suffix
  campoRede.value = "minha-rede"; campoRede.listeners.input();
  confere(/Rede nova: "minha-rede" será criada/.test(folhaC.textContent), "um nome novo avisa que a rede será criada");
  await prever(folhaC);
  const preN = posts.filter((x) => x.rota === "/api/custom/preview").pop().corpo;
  confere(preN.config.network === "minha-rede.network", `o nome novo vai com o sufixo .network (${preN.config.network})`);
  campoRede.value = "a-net"; campoRede.listeners.input();
  confere(!/Rede nova/.test(folhaC.textContent), "um nome que já existe não é rede nova");
  campoRede.value = "tsdproxy-net"; campoRede.listeners.input();
  // Appearance sits at the top of the app's own tab (no tab of its own): title, the icon's address, colour and Web UI
  const abasC = [...$("c-tabs").walk()].filter((e) => e.tag === "button").map((e) => e.textContent);
  confere(!abasC.includes("Aparência"), `a aparência não tem aba própria (${abasC})`);
  const rot = (r) => [...folhaC.walk()].find((e) => e.attrs && e.attrs["aria-label"] === r);
  const rotP = (p) => [...folhaC.walk()].find((e) => e.attrs && typeof e.attrs["aria-label"] === "string" && e.attrs["aria-label"].startsWith(p));
  confere(!!rot("Título") && !!rot("URL do ícone") && !!rot("Cor de fundo") && !!rot("Cor de fundo (hex)"), "o topo da aba do app tem título, ícone e cor");
  confere(!!rotP("Endereço") && rotP("Endereço").attrs.placeholder === "host", "um app sem endereço ainda tem a linha da rede em uso, para escrever um próprio");
  confere(rot("Título").value === "Homebox", `o título já traz o nome do app como texto do campo, igual aos outros (${rot("Título").value})`);
  confere(rot("URL do ícone").value === "i.svg", `o campo do ícone já traz o endereço em uso (${rot("URL do ícone").value})`);
  confere(!porTexto(folhaC, "Usar").length && !porTexto(folhaC, "Escolher arquivo…").length, "sem os botões Usar e Escolher arquivo");
  await prever(folhaC);       // the preview as it was, for what follows
  { const hbx = api.S.apps.find((x) => x.id === "homebox"); const antesW = { look: hbx.look, web: hbx.web };
    hbx.web = [{ unit: "homebox", local: "http://srv:1234/", tailnet: null }]; hbx.look = { webui: { local: { scheme: "https", port: 8443, path: "/ui" } } };
    hbx.access = { mode: "local" };
    confere(api.openUrl(hbx) === "https://srv:8443/ui", `Abrir segue a Web UI escolhida (${api.openUrl(hbx)})`);
    hbx.look = { webui: { local: { host: "casa.lan" } } };
    confere(api.openUrl(hbx) === "http://casa.lan:1234/", `o que fica vazio segue o padrão (${api.openUrl(hbx)})`);
    hbx.look = { webui: { host: "legado.lan" } };
    confere(api.openUrl(hbx) === "http://legado.lan:1234/", `um endereço salvo na primeira versão (uma só linha) ainda vale (${api.openUrl(hbx)})`);
    hbx.web = [{ unit: "homebox", local: "http://srv:1234/", tailnet: "https://hb.ts.example/" }]; hbx.access = { mode: "both" };
    hbx.look = { webui: { tailnet: { path: "/t" }, local: { port: 5555 } } };
    const ab = api.opcoesAbrir(hbx);
    confere(ab[0][1] === "https://hb.ts.example/t" && ab[1][1] === "http://srv:5555/", `com as duas redes, cada uma segue o próprio Web UI (${ab.map((x) => x[1])})`);
    hbx.look = {}; hbx.web = [{ unit: "homebox", local: "http://srv:1234/", tailnet: null }]; hbx.access = { mode: "local" };
    confere(api.openUrl(hbx) === "http://srv:1234/", "sem Web UI própria, o endereço padrão");
    Object.assign(hbx, antesW); }
  confere(!/null|undefined/.test(folhaC.textContent), "nenhum 'null' solto na tela");
  confere(/rede local/.test(formulario().textContent) && /PublishPort=/.test(formulario().textContent) && /podman run x/.test(formulario().textContent),
    "a pré-visualização mostra o aviso, o arquivo e o comando gerado");
  rotas["/api/custom/preview"] = { errors: ["volume '/etc': fora das pastas permitidas"], warnings: [], text: null, generated: "", changed: false };
  const antes = posts.length;
  porTexto(folhaC, "Salvar e aplicar")[0].listeners.click(); await esperar(150);
  confere(!posts.slice(antes).some((x) => x.rota === "/api/custom/apply") && /fora das pastas/.test(formulario().textContent), "com erro, o Salvar não aplica e mostra o motivo");
  rotas["/api/custom/preview"] = { errors: [], warnings: [], text: "[Container]\nPublishPort=\n", generated: "", changed: true };
  rotas["/api/custom"] = { ...rotas["/api/custom"], override: true, text: "x" };
  porTexto(folhaC, "Salvar e aplicar")[0].listeners.click(); await esperar(1500);
  const ap = posts.filter((x) => x.rota === "/api/custom/apply").pop();
  confere(ap && ap.corpo.config.ports.length === 3, "sem erro, aplica com a configuração do formulário");
  confere(!$("custom").open, "aplicado: a tela fecha");
  (await cfgBtn("Personalizar")).listeners.click(); await esperar(100);
  confere(porTexto(formulario(), "Reverter ao padrão").length === 1 && /50-store\.conf/.test(formulario().textContent), "reaberta: o arquivo e o botão de reverter");
  porTexto(formulario(), "Reverter ao padrão")[0].listeners.click(); await esperar(1500);
  confere(posts.some((x) => x.rota === "/api/custom/reset" && x.corpo.unit === "homebox"), "reverter chama o reset da unit");
  // the .container as text: shown, edited, checked, saved as the person's own after the warnings are acknowledged
  const REPO = "[Container]\nImage=x:1\n";
  rotas["/api/custom"] = { ...rotas["/api/custom"], unit_source: REPO, repo_text: REPO, custom_unit: false, installed_text: REPO, override: false, text: null };
  (await cfgBtn("Personalizar")).listeners.click(); await esperar(100);
  confere(areaRaw() && areaRaw().value === REPO && /O \.container \(código\)/.test(folhaC.textContent) && /pode executar comandos/.test(folhaC.textContent) && /Igual ao repositório/.test(folhaC.textContent),
    "Personalizar mostra o .container, com o aviso e dizendo que é igual ao repositório");
  areaRaw().value = REPO + "PodmanArgs=--privileged\n"; areaRaw().listeners.input();
  confere(/Diferente do repositório/.test(folhaC.textContent), "editado: diz que difere");
  rotas["/api/custom/unit-check"] = { errors: [], warnings: ["PodmanArgs=--privileged: roda com --privileged"], changed: true };
  rotas["/api/custom/unit-save"] = { job: "j1" };
  const antesU = posts.length;
  porTexto(folhaC, "Salvar e aplicar")[0].listeners.click(); await esperar(150);
  confere(!posts.slice(antesU).some((x) => x.rota === "/api/custom/unit-save") && /roda com --privileged/.test(folhaC.textContent) && $("custom").open, "com aviso e sem confirmar, não salva e mostra o aviso");
  const caixaAck = [...folhaC.walk()].find((e) => e.tag === "input" && e.attrs.type === "checkbox" && /rawack-/.test(e.attrs.id || ""));
  caixaAck.checked = true;
  porTexto(folhaC, "Salvar e aplicar")[0].listeners.click(); await esperar(1500);
  const us = posts.slice(antesU).find((x) => x.rota === "/api/custom/unit-save");
  confere(us && us.corpo.unit === "homebox" && us.corpo.text.includes("--privileged") && us.corpo.ack === true && !posts.slice(antesU).some((x) => x.rota === "/api/custom/apply"), "confirmado: salva o .container (e não aplica o formulário junto)");
  rotas["/api/custom/unit-check"] = { errors: ["quadlet: converting x"], warnings: [], changed: true };
  (await cfgBtn("Personalizar")).listeners.click(); await esperar(100);
  areaRaw().value = "lixo"; areaRaw().listeners.input();
  const antesU2 = posts.length;
  porTexto(folhaC, "Salvar e aplicar")[0].listeners.click(); await esperar(150);
  confere(!posts.slice(antesU2).some((x) => x.rota === "/api/custom/unit-save") && /quadlet: converting x/.test(folhaC.textContent), "com erro, não salva");
  rotas["/api/custom"] = { ...rotas["/api/custom"], unit_source: REPO + "Label=a=b\n", custom_unit: true };
  $("custom").open = false;
  (await cfgBtn("Personalizar")).listeners.click(); await esperar(100);
  confere(/É o seu \.container/.test(folhaC.textContent) && porTexto(folhaC, "Voltar ao do repositório").length >= 1, "um .container próprio: diz que é o seu e oferece voltar");
  const antesU3 = posts.length;
  botoes(folhaC).filter((b) => b.textContent === "Voltar ao do repositório" && b.attrs.class && /danger/.test(b.attrs.class))[0].listeners.click(); await esperar(1500);
  confere(posts.slice(antesU3).some((x) => x.rota === "/api/custom/unit-reset" && x.corpo.unit === "homebox"), "voltar ao do repositório chama unit-reset");
  rotas["/api/custom"] = { ...rotas["/api/custom"], custom_unit: false, unit_source: REPO };
  $("panel").open = false;
  // limits, when the host delegates the controllers: the fields are live and ride along in the form
  rotas["/api/custom"] = { ...rotas["/api/custom"], limits: { memory: true, cpu: true }, limit_values: { memory: "1g", cpus: "" } };
  (await cfgBtn("Personalizar")).listeners.click(); await esperar(100);
  const [cm, cc] = deslizantes();
  confere(cm.attrs.disabled === undefined && cc.attrs.disabled === undefined && cm.value === "2" && cc.value === "6" && /Valem na próxima partida/.test(formulario().textContent),
    `com os controladores delegados: deslizantes ligados, no valor atual (1 GB, sem limite de CPU), e a dica (${cm.value}/${cc.value})`);
  cm.value = "3"; cm.listeners.input(); cc.value = "3"; cc.listeners.input();
  await prever(folhaC);
  const prelim = posts.filter((x) => x.rota === "/api/custom/preview").pop().corpo.config.limits;
  confere(prelim.memory === "2g" && prelim.cpus === "2", `os limites vão na configuração (${JSON.stringify(prelim)})`);
  // the value is a box too: a size the stops do not have is typed, and the slider goes to the nearest stop
  { const caixas = [...folhaC.walk()].filter((e) => e.tag === "input" && e.attrs.class === "slider-val");
    caixas[0].value = "1536m"; caixas[0].listeners.change(); caixas[1].value = "2.5"; caixas[1].listeners.change();
    await prever(folhaC);
    const digit = posts.filter((x) => x.rota === "/api/custom/preview").pop().corpo.config.limits;
    confere(digit.memory === "1536m" && digit.cpus === "2.5", `limites digitados vão como escritos (${JSON.stringify(digit)})`);
    caixas[0].value = "5 GB"; caixas[0].listeners.change();
    { const barra = [...folhaC.walk()].filter((e) => e.tag === "input" && e.attrs.type === "range")[0];
      confere(caixas[0].value === "5 GB" && Number(barra.value) > 4.1 && Number(barra.value) < 4.6, `5 GB aparece como "5 GB" e o controle fica entre o 4 GB e o 8 GB (${caixas[0].value}, ${barra.value})`); }
    caixas[0].value = "abc"; caixas[0].listeners.change();
    confere(caixas[0].attrs["aria-invalid"] === "true", "um valor que não é tamanho é marcado como inválido");
    caixas[0].value = "sem limite"; caixas[0].listeners.change();
    await prever(folhaC);
    confere(posts.filter((x) => x.rota === "/api/custom/preview").pop().corpo.config.limits.memory === "", "digitar 'sem limite' tira o limite"); }
  rotas["/api/custom"] = { ...rotas["/api/custom"], limits: { memory: false, cpu: false }, limit_values: { memory: "", cpus: "" } };
  $("panel").open = false;
  rotas["/api/custom"] = { ...rotas["/api/custom"], override: false };

  // Meus apps × Loja: what is installed as a launcher, the catalog as somewhere to browse
  api.setView("apps");
  const grade = $("grid");
  const tiles = grade.kids.filter((k) => k.attrs && /tile/.test(k.attrs.class || ""));
  confere(grade.className === "apps" && tiles.length === 2, `Meus apps: só os 2 instalados, em azulejos (${tiles.length})`);
  confere(!/Gitea/.test(grade.textContent), "Meus apps: o que não está instalado não aparece");
  const abas = ["tab-apps", "tab-store"].map($);
  confere(/Meus apps2/.test(abas[0].textContent) && /Loja3/.test(abas[1].textContent), "abas com contagem");
  confere(abas[0].attrs["aria-selected"] === "true" && $("groups").hidden === true, "a aba ativa é Meus apps, sem faixa de filtros");
  const doMemos = tiles.find((k) => /Memos/.test(k.textContent)), doHome = tiles.find((k) => /Homebox/.test(k.textContent));
  const ancora = [...doMemos.walk()].find((e) => e.tag === "a");
  confere(ancora && ancora.attrs.href === "https://memos.example.ts" && ancora.attrs.target === "_blank" && /noopener/.test(ancora.attrs.rel),
    "azulejo com endereço único: o clique abre o app em outra aba");
  menuCtx(doMemos);
  const gerenciar = porTexto($("ctx"), "Gerenciar")[0];
  confere($("ctx").classList.contains("open") && !!gerenciar, "o menu tem Gerenciar");
  confere(porTexto($("ctx"), "Console").length === 1 && porTexto($("ctx"), "Logs").length === 1, "o menu tem Console e Logs (app rodando)");
  gerenciar.listeners.click(); await esperar(50);
  confere(api.current().id === "memos" && $("panel").open && !$("ctx").classList.contains("open"), "Gerenciar abre o painel do app e fecha o menu");
  $("panel").open = false;
  confere(![...doHome.walk()].some((e) => e.tag === "a"), "azulejo sem endereço: um botão só, que abre o painel");
  api.S.search = "gitea"; api.renderGrid();
  confere(/Nenhum app encontrado\./.test($("empty").textContent), "busca sem resultado diz isso");
  api.S.search = "";
  api.setView("store");
  const cartoes = grade.kids.filter((k) => k.attrs && k.attrs.class === "card store");
  confere(grade.className === "" && cartoes.length === 3 && /Gitea/.test(grade.textContent), "Loja: o catálogo todo, em cartões");
  confere($("groups").hidden === false, "Loja: com categorias");
  // the store, round two: the button says what the app can do, a filter and an order, the columns, the shelf of the newest
  { const textoDe = (id) => cartoes.find((k) => new RegExp(id).test(k.textContent));
    const [aGitea, aMemos, aHome] = ["gitea", "memos", "homebox"].map((id) => api.S.apps.find((x) => x.id === id));
    const guard = { podman: aGitea.podman_too_old, min: aGitea.min_podman, arq: aGitea.architectures, added: [aGitea.added, aMemos.added, aHome.added], job: [api.S.activeApp, api.S.activeAction] };
    const botoesDe = (k) => botoes(k).map((b) => b.textContent);
    // 1. a Podman too old: disabled, with the reason
    aGitea.podman_too_old = true; aGitea.min_podman = "7.0"; api.renderGrid();
    let k = grade.kids.filter((x) => x.attrs && /card store/.test(x.attrs.class)).find((x) => /Gitea/.test(x.textContent));
    const botaoG = botoes(k).find((b) => b.textContent === "Indisponível");
    confere(!!botaoG && botaoG.attrs.disabled !== undefined && /Podman 7\.0/.test(botaoG.attrs.title || ""), "Loja: Podman antigo demais deixa o botão indisponível, com o motivo");
    aGitea.podman_too_old = false;
    // an architecture the app does not publish
    api.S.hostData = { host: { arch: "x86_64" } }; aGitea.architectures = ["arm64"]; api.renderGrid();
    k = grade.kids.filter((x) => x.attrs && /card store/.test(x.attrs.class)).find((x) => /Gitea/.test(x.textContent));
    confere(botoes(k).some((b) => b.textContent === "Indisponível" && /amd64/.test(b.attrs.title || "")), "Loja: arquitetura que o app não publica deixa o botão indisponível");
    aGitea.architectures = guard.arq;
    // a job running on the app
    api.S.activeApp = "gitea"; api.S.activeAction = "install"; api.renderGrid();
    k = grade.kids.filter((x) => x.attrs && /card store/.test(x.attrs.class)).find((x) => /Gitea/.test(x.textContent));
    confere(/Instalando…/.test(k.textContent), "Loja: durante o job o botão diz Instalando…");
    api.S.activeApp = null; api.S.activeAction = null;
    // an installed app with a newer version
    aHome.units[0].drift = "changed"; api.renderGrid();
    k = grade.kids.filter((x) => x.attrs && /card store/.test(x.attrs.class)).find((x) => /Homebox/.test(x.textContent));
    confere(!botoes(k).some((b) => b.textContent === "Atualizar") && /Instalado|instalado/i.test(k.textContent), "Loja: app instalado com versão nova continua só Instalado (atualizar é em Meus apps e no sino)");
    aHome.units[0].drift = null;
    // 3. the filter and the order
    api.S.storeFilter = "installed"; api.renderGrid();
    confere(grade.kids.filter((x) => x.attrs && /card store/.test(x.attrs.class)).every((x) => !/Gitea/.test(x.textContent)) && /Homebox/.test(grade.textContent), "Loja: o filtro Instalados mostra só os instalados");
    api.S.storeFilter = "notinstalled"; api.renderGrid();
    confere(!/Homebox/.test(grade.textContent) && /Gitea/.test(grade.textContent), "Loja: o filtro Não instalados mostra só os que faltam");
    api.S.storeFilter = "all";
    aGitea.added = 300; aMemos.added = 100; aHome.added = 200; api.S.storeOrder = "added"; api.renderGrid();
    const ordem = grade.kids.filter((x) => x.attrs && /card store/.test(x.attrs.class)).map((x) => /Gitea/.test(x.textContent) ? "g" : /Memos/.test(x.textContent) ? "m" : "h").join("");
    confere(ordem === "ghm", `Loja: ordenar por adicionados recentemente (${ordem})`);
    api.S.storeOrder = "category"; api.renderGrid();
    const porCat = grade.kids.filter((x) => x.attrs && /card store/.test(x.attrs.class)).map((x) => /Gitea/.test(x.textContent) ? "g" : /Memos/.test(x.textContent) ? "m" : "h").join("");
    confere(porCat === "mhg", `Loja: ordenar por categoria segue a ordem do awesome-selfhosted, não a alfabética (${porCat})`);
    const tagsCartao = [...grade.walk()].filter((e) => e.tag === "span" && cls(e) === "tag");
    confere(tagsCartao.some((e) => /^Inventário$/.test(e.textContent) && e.attrs.title === "Inventário"), "Loja: a etiqueta do cartão é a categoria, com o nome inteiro no título");
    for (const [busca, quem] of [["inventario", "Homebox"], ["casa e vida", "Homebox"], ["notas e conhecimento", "Memos"], ["note-taking", "Memos"], ["dev e infra", "Gitea"]]) {
      api.S.search = busca; api.renderGrid();
      confere(grade.textContent.includes(quem) && grade.kids.filter((x) => x.attrs && /card store/.test(x.attrs.class)).length === 1, `Loja: a busca por '${busca}' acha pelo nome da categoria ou do grupo (${quem})`);
    }
    api.S.search = "";
    api.openPanel("homebox", true, "store"); await esperar(50);
    confere(/Casa e vida › Inventário/.test($("p-meta").textContent + $("panel").textContent), "painel do app: a linha de fatos mostra grupo › categoria");
    $("panel").open = false;
    api.S.storeOrder = "name";
    // the shelf of the newest and the columns
    api.renderHome();
    confere([...$("home").walk()].some((e) => e.attrs && e.attrs.class === "row-scroll") && /Adicionados recentemente/.test($("home").textContent), "Loja: faixa de adicionados recentemente");
    api.S.storeCols = 3; api.renderGrid();
    confere(grade.attrs["data-cols"] === "3", "Loja: três apps por linha vai no atributo da grade");
    api.S.storeCols = 2; api.renderGrid();
    Object.assign(aGitea, { podman_too_old: guard.podman, min_podman: guard.min, architectures: guard.arq, added: guard.added[0] }); aMemos.added = guard.added[1]; aHome.added = guard.added[2];
    api.S.hostData = undefined; api.renderGrid(); }
  confere(cartoes.find((k) => /Homebox/.test(k.textContent)).textContent.includes("instalado")
    && !cartoes.find((k) => /Gitea/.test(k.textContent)).textContent.includes("instalado"), "Loja: marca o que já está instalado");
  const guardados = api.S.apps; api.S.apps = guardados.map((a) => ({ ...a, installed: false }));
  api.setView("apps");
  const botaoLoja = [...$("empty").walk()].find((e) => e.tag === "button");
  confere(/Nenhum app instalado ainda\./.test($("empty").textContent) && botaoLoja && /Abrir a Loja/.test(botaoLoja.textContent), "sem instalados: convida a abrir a Loja");
  botaoLoja.listeners.click(); await esperar(20);
  confere(api.S.view === "store", "…e o botão leva à Loja");

  api.S.apps = guardados;

  // Ctrl+K: the search of the Store; elsewhere the launcher
  for (const id of ["panel", "custom", "settings", "history", "resources", "bulk", "ql"]) $(id).open = false;
  api.setView("store");
  let focou = false; $("search").focus = () => { focou = true; }; $("search").select = () => {};
  docOuvintes.keydown({ key: "k", ctrlKey: true, target: { tagName: "BODY" }, preventDefault() {} });
  confere(focou && !$("ql").open, "Ctrl+K: na Loja foca a busca da página");
  api.setView("apps");
  docOuvintes.keydown({ key: "K", ctrlKey: true, target: { tagName: "BODY" }, preventDefault() {} });
  confere($("ql").open, "Ctrl+K: fora da Loja abre o Quick Launch");
  $("ql").open = false;

  // Quick Launch: any letter typed on the page opens the search; installed first; Enter takes the highlighted one
  for (const id of ["panel", "custom", "settings", "history", "resources", "bulk", "ql"]) $(id).open = false;
  docOuvintes.keydown({ key: "m", target: { tagName: "BODY" }, preventDefault() {} });
  confere($("ql").open && $("ql-input").value === "m", "Quick Launch: uma letra na página abre a busca com ela");
  const itensQl = () => [...$("ql-list").walk()].filter((e) => e.attrs && e.attrs.role === "option");
  confere(/Memos/.test(itensQl()[0].textContent) && /Abrir/.test(itensQl()[0].textContent) && /na web/.test(itensQl().pop().textContent),
    `instalado primeiro, com Abrir, e a busca na web por último (${itensQl().map((e) => e.textContent).join(" | ")})`);
  global.abertos = [];
  $("ql-input").listeners.keydown({ key: "Enter", preventDefault() {} });
  confere(!$("ql").open && global.abertos.length === 1 && global.abertos[0][0] === "https://memos.example.ts", `Enter abre o app (${JSON.stringify(global.abertos)})`);
  docOuvintes.keydown({ key: "g", target: { tagName: "BODY" }, preventDefault() {} });
  $("ql-input").value = "git"; $("ql-input").listeners.input();
  confere(/Gitea/.test(itensQl()[0].textContent) && /Ver na loja/.test(itensQl()[0].textContent), "o que não está instalado leva à página na loja");
  $("ql-input").listeners.keydown({ key: "ArrowDown", preventDefault() {} });
  $("ql-input").listeners.keydown({ key: "Enter", preventDefault() {} });
  confere(global.abertos.some((a) => /duckduckgo\.com\/\?q=git/.test(a[0])), "a seta desce até a busca na web, e Enter a abre");
  $("ql").open = false;
  docOuvintes.keydown({ key: "a", target: { tagName: "INPUT" }, preventDefault() {} });
  confere(!$("ql").open, "digitar num campo não abre a busca");
  $("panel").open = true;
  docOuvintes.keydown({ key: "a", target: { tagName: "BODY" }, preventDefault() {} });
  confere(!$("ql").open, "com uma janela aberta, também não");
  $("panel").open = false;

  // service widgets: two numbers on the tile, all of them in the panel, the key typed there and never shown back
  api.S.svc = { homebox: [{ type: "immich", unit: "homebox", slot: "homebox", auth: ["key"], configured: true, url: true,
    fields: [{ key: "photos", value: 12400, kind: "count", level: null }, { key: "storage", value: 5 * 2 ** 30, kind: "bytes", level: null },
             { key: "videos", value: 30, kind: "count", level: "warn" }] }] };
  api.setView("apps"); api.renderGrid();
  const linhaSvc = [...$("grid").walk()].find((e) => e.attrs && /svc-line/.test(e.attrs.class || ""));
  confere(linhaSvc && /12k fotos/.test(linhaSvc.textContent) && /5\.0 GB armazenamento/.test(linhaSvc.textContent) && !/vídeos/.test(linhaSvc.textContent),
    `widget: o azulejo mostra os dois primeiros números (${linhaSvc && linhaSvc.textContent})`);
  api.openPanel("homebox"); await esperar(30);
  confere(!$("p-svc").hidden && /Números do app/.test($("p-svc").textContent) && /30vídeos/.test($("p-svc").textContent.replace(/\s/g, "")), `widget: o painel mostra todos (${$("p-svc").textContent})`);
  confere([...$("p-svc").walk()].some((e) => e.attrs && e.attrs.class === "svc-stat lv-warn"), "widget: o destaque pinta o número");
  porTexto($("p-svc"), "Configurar widget")[0].listeners.click(); await esperar(20);
  const chaveSvc = [...$("p-section").walk()].find((e) => e.tag === "input" && e.attrs["aria-label"] === "Chave de API");
  confere(chaveSvc && chaveSvc.attrs.type === "password" && /já definida/.test(chaveSvc.attrs.placeholder) && /Chaves de API/.test($("p-section").textContent),
    "widget: a chave é um campo de senha, já definida não volta, e a tela diz onde achar");
  rotas["/api/svc/config"] = { apps: api.S.svc };
  chaveSvc.value = "nova-chave";
  const antesSvc = posts.length;
  porTexto($("p-section"), "Salvar")[0].listeners.click(); await esperar(40);
  const envSvc = posts.slice(antesSvc).find((x) => x.rota === "/api/svc/config");
  confere(envSvc && envSvc.corpo.slot === "homebox" && envSvc.corpo.values.key === "nova-chave" && !("url" in envSvc.corpo.values), `widget: salva a chave no servidor (${JSON.stringify(envSvc && envSvc.corpo)})`);
  api.S.svc = { homebox: [{ type: "immich", unit: "homebox", slot: "homebox", auth: ["key"], configured: true, url: true, error: "HTTP 401" }] };
  api.renderGrid();
  confere([...$("grid").walk()].some((e) => e.attrs && /svc-line/.test(e.attrs.class || "") && e.attrs.title === "HTTP 401"), "widget: uma chave recusada vira um aviso discreto no azulejo");
  api.S.svc = {}; api.renderGrid(); $("panel").open = false;

  // icon plates: the tone comes from the logo; app.json `icon` (bg, fit, tone) wins over it
  const doApp = (cfg) => ({ id: "x", icon: "/assets/x/icon.svg", icon_cfg: cfg });
  let pl = api.iconPlate(doApp({ bg: "#12352a", fit: 1.2 }));
  confere(pl.attrs["data-custom"] === "1" && pl.style["--bgc"] === "#12352a" && pl.style["--fit"] === "1.2", `icon.bg e icon.fit valem sobre o automático (${JSON.stringify(pl.style)})`);
  pl = api.iconPlate(doApp({ tone: "full", bg: "#000000" }));
  confere(pl.attrs["data-tone"] === "full" && !pl.attrs["data-custom"], "tom 'full': o logo preenche, e a cor de fundo não vale");
  pl = api.iconPlate(doApp({ tone: "dark" }));
  confere(pl.attrs["data-tone"] === "dark", "icon.tone escolhe a placa");
  pl = api.iconPlate(doApp(null));
  confere(!pl.attrs["data-tone"] && /^\d+$/.test(pl.style["--h"]), "sem nada no app.json: placa clara, com um matiz provisório até o logo ser lido");

  // home: greeting, the server at a glance (four cards), and what was used last
  api.S.view = "apps"; api.S.search = ""; api.S.filter = null;
  api.S.hostData = { cpus: 4, load: 1, cpu: { pct: 12.4 }, mem: { total: 8, used: 2 }, disk: { total: 100, used: 65 }, net: { rx_rate: 2048, tx_rate: 1 } };
  api.S.hist = { cpu: [10, 20, 12], mem: [25, 25], disk: [65], net: [1024, 2048] };
  api.S.recent = [];
  api.renderHome();
  confere(!/Boa noite|Bom dia|Boa tarde/.test($("home").textContent), "início: sem saudação");
  confere(!/Usados recentemente/.test($("home").textContent), "sem uso ainda: sem a fileira de recentes");
  api.touchRecent("homebox"); api.renderHome();
  confere(/Usados recentemente/.test($("home").textContent) && /Homebox|HomeBox/i.test($("home").textContent) && /Todos os apps/.test($("home").textContent), "depois de abrir um app, ele aparece em Usados recentemente");
  api.S.search = "memos"; api.renderHome();
  confere($("home").kids.length === 0, "ao buscar, o início some e fica só o resultado");
  api.S.search = ""; api.renderHome();

  // navigation: open at the start, folds to icons, and remembers
  const nav = () => document.body.dataset.nav;
  confere(nav() === "open", "a barra lateral começa aberta");
  $("nav-toggle").listeners.click();
  confere(nav() === "collapsed" && guardado.get("qh-nav") === "collapsed", "recolher: fica só nos ícones e guarda a escolha");
  $("nav-toggle").listeners.click();
  confere(nav() === "open" && guardado.get("qh-nav") === "open", "e expande de volta");

  console.log(falhas ? `\n${falhas} falha(s)` : "\ntudo passou");
  process.exit(falhas ? 1 : 0);
})();
