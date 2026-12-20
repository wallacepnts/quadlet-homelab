"use strict";

// The Sandboxes page: coding agents in a microVM (sandbox.py). Built once; the list refreshes by itself while the page is open, the form and the
// console are left alone. Every action is a job of `qh --sandbox …` (POST /api/sandboxes), shown in the job window like an install.

const SBX_T = {
  pt: {
    intro: "Agentes de código (o Claude Code) numa microVM: kernel próprio, uma pasta própria e uma rede sem saída. Só o gateway dele sai, e só para os hosts da lista; a chave de verdade fica no gateway.",
    krunTitle: "Falta o krun", krunMissing: "O handler `krun` não está instalado neste host, e sem ele um sandbox não sobe. No Tumbleweed: sudo zypper in crun-krun (num host imutável é transactional-update e reboot).",
    credTitle: "Credencial", credDesc: "Uma chave de API, ou um token de `claude setup-token`, guardada como secret do Podman e entregue só ao gateway (o sandbox nunca a vê). Sem ela, o sandbox é criado em modo login: você entra por dentro (/login, uma assinatura serve) e o login fica na pasta dele.",
    credKept: "guardada", credNone: "não guardada", credVar: "Variável", credPlaceholder: "Chave ou token (fica só no Podman)", credSave: "Guardar a credencial",
    listTitle: "Sandboxes", none: "Nenhum sandbox ainda: crie um abaixo.",
    mode: { inject: "inject", login: "login" },
    modeTip: { inject: "O gateway guarda a credencial; o sandbox só tem um token dele.", login: "Sem credencial guardada: você entrou por dentro e o login está na pasta do sandbox." },
    state: { active: "rodando", inactive: "parado", failed: "falhou", activating: "subindo", "-": "—", unknown: "?" },
    ownFolder: "pasta própria", handed: "pasta sua",
    start: "Ligar", stop: "Parar", console: "Console", logs: "Logs", gwLogs: "Logs do gateway", hosts: "Hosts", remove: "Apagar",
    hostsDesc: "Hosts a que um túnel (CONNECT, porta 443) pode chegar. Vale na hora; `*.exemplo.org` é uma entrada à parte de `exemplo.org`.",
    hostAdd: "Permitir", hostPlaceholder: "exemplo.org",
    rmDesc: "Para o sandbox e tira as units, a rede e o gateway. As pastas dele ficam; marcando abaixo elas são apagadas (a pasta que você entregou nunca é).",
    rmPurge: "Apagar também a pasta própria do sandbox e a imagem (se for o último do kit)", rmConfirm: "Digite o nome para confirmar", rmGo: "Remover",
    newTitle: "Novo sandbox", nName: "Nome", nNameHint: "letras minúsculas, números e -; dá nome às units e às pastas", nKit: "Kit",
    nWorkspace: "Pasta de trabalho", nOwn: "Uma pasta própria do sandbox (recomendado)", nHand: "Entregar uma pasta minha",
    nPath: "Caminho da pasta", nPathHint: "o agente a escreve por inteiro, hooks e arquivos de build inclusos, e o rótulo SELinux dela muda (:z) e fica assim depois",
    nMode: "Credencial", nInject: "Usar a credencial guardada (modo inject)", nLogin: "Entrar por dentro (modo login)",
    nAllow: "Hosts a mais (um por linha)", nAllowHint: "além de npm, GitHub e PyPI, que já vêm no kit",
    nCpus: "CPUs", nRam: "Memória (MiB)", nCreate: "Criar sandbox",
    creating: (n) => `Criando o sandbox ${n}`, starting: (n) => `Ligando o sandbox ${n} (a primeira vez constrói a imagem, minutos)`, stopping: (n) => `Parando o sandbox ${n}`,
    removing: (n) => `Removendo o sandbox ${n}`, allowing: (n) => `Permitindo hosts em ${n}`, saving: "Guardando a credencial",
    consoleTitle: (n) => `Console de ${n}`, consoleOff: "Ligue o sandbox para abrir o console.", close: "Fechar o console",
    needName: "Dê um nome ao sandbox.", needPath: "Diga o caminho da pasta.",
    mcpDesc: "Servidores MCP remotos (HTTPS). A credencial fica no gateway; o sandbox nunca a vê. A lista de ferramentas, se preenchida, é o que pode ser chamado; as chamadas aparecem nos Logs do gateway. Vale depois de parar e ligar o sandbox.",
    mcpNone: "Nenhum servidor MCP.", mcpName: "Nome", mcpUrl: "https://…", mcpTools: "Ferramentas permitidas (vírgulas; vazio = todas)", mcpToken: "Token do servidor (opcional)", mcpAdd: "Adicionar", mcpDel: "Tirar", mcpAll: "todas as ferramentas", mcpHasToken: "com token",
    mcpLocal: "Servidor local (stdio)", mcpLocalTag: "local", mcpLocalDesc: "Um servidor MCP que fala por stdio roda num container próprio, de uma imagem com versão fixa, atrás de uma ponte HTTP que só o gateway alcança (o sandbox não está nessa rede). O servidor tem saída para a internet: o que o agente manda às ferramentas dele pode sair da máquina. A imagem precisa ter Python 3.",
    mcpImage: "Imagem (nome:versão ou @sha256)", mcpCmd: "Comando do servidor (ex.: mcp-server-fetch)", mcpEnv: "Variável do token (opcional, ex.: API_TOKEN)", mcpEnvValue: "Valor do token (opcional)",
    mcpAdding: (n) => `Adicionando um servidor MCP em ${n}`, mcpRemoving: (n) => `Tirando um servidor MCP de ${n}`,
    nEngine: "Docker Engine privado (Podman dentro da microVM; `docker` funciona)", nEngineHint: "um disco próprio de até 20 GiB (ocupa o que usar). Os registries de imagens entram na lista de hosts; a primeira ligada constrói a imagem (minutos)", engineTag: "motor",
    nClone: "Trabalhar numa cópia de uma pasta minha (um repositório git é clonado)", nCloneHint: "o agente nunca vê a original; o trabalho volta só quando você pede (Trazer mudanças)",
    cloneOf: "cópia de", changes: "Mudanças", pullDesc: "Traz o trabalho do agente de volta. Num repositório git, os commits dele entram na original como refs/sandbox/<nome>/<branch> (nenhuma branch sua se mexe); numa pasta comum, os arquivos novos e alterados são copiados por cima. Veja primeiro.",
    pullSee: "Ver o que mudou", pullGo: "Trazer", pulling: (n) => `Mudanças de ${n}`, pullingApply: (n) => `Trazendo as mudanças de ${n}`, noModel: "Este kit é só um shell: sem agente, sem credencial.",
    credKit: (t) => `${t}`,
  },
  en: {
    intro: "Coding agents (Claude Code) in a microVM: a kernel of its own, a folder of its own and a network with no way out. Only its gateway goes out, and only to the hosts on the list; the real key stays in the gateway.",
    krunTitle: "krun is missing", krunMissing: "The `krun` handler is not installed on this host, and a sandbox does not start without it. On Tumbleweed: sudo zypper in crun-krun (on an immutable host it is transactional-update and a reboot).",
    credTitle: "Credential", credDesc: "An API key, or a token from `claude setup-token`, kept as a Podman secret and handed to the gateway only (the sandbox never sees it). Without one the sandbox is made in login mode: you sign in inside (/login, a subscription works) and the sign-in lives in its folder.",
    credKept: "kept", credNone: "not kept", credVar: "Variable", credPlaceholder: "Key or token (stays in Podman only)", credSave: "Keep the credential",
    listTitle: "Sandboxes", none: "No sandbox yet: make one below.",
    mode: { inject: "inject", login: "login" },
    modeTip: { inject: "The gateway holds the credential; the sandbox only has a token of its own.", login: "No credential kept: you signed in inside and the sign-in is in the sandbox's folder." },
    state: { active: "running", inactive: "stopped", failed: "failed", activating: "starting", "-": "—", unknown: "?" },
    ownFolder: "its own folder", handed: "your folder",
    start: "Start", stop: "Stop", console: "Console", logs: "Logs", gwLogs: "Gateway logs", hosts: "Hosts", remove: "Delete",
    hostsDesc: "Hosts a tunnel (CONNECT, port 443) may reach. It takes effect at once; `*.example.org` is an entry apart from `example.org`.",
    hostAdd: "Allow", hostPlaceholder: "example.org",
    rmDesc: "Stops the sandbox and takes away its units, network and gateway. Its folders stay; ticking below deletes them (a folder you handed over never is).",
    rmPurge: "Also delete the sandbox's own folder and the image (when it is the last of the kit)", rmConfirm: "Type the name to confirm", rmGo: "Remove",
    newTitle: "New sandbox", nName: "Name", nNameHint: "lower case letters, digits and -; it names the units and the folders", nKit: "Kit",
    nWorkspace: "Workspace", nOwn: "A folder of the sandbox's own (recommended)", nHand: "Hand over a folder of mine",
    nPath: "Folder path", nPathHint: "the agent can write all of it, hooks and build files included, and its SELinux label changes (:z) and stays that way afterwards",
    nMode: "Credential", nInject: "Use the kept credential (inject mode)", nLogin: "Sign in inside (login mode)",
    nAllow: "More hosts (one per line)", nAllowHint: "besides npm, GitHub and PyPI, which the kit already has",
    nCpus: "CPUs", nRam: "Memory (MiB)", nCreate: "Create sandbox",
    creating: (n) => `Creating the sandbox ${n}`, starting: (n) => `Starting the sandbox ${n} (the first time it builds the image, minutes)`, stopping: (n) => `Stopping the sandbox ${n}`,
    removing: (n) => `Removing the sandbox ${n}`, allowing: (n) => `Allowing hosts in ${n}`, saving: "Keeping the credential",
    consoleTitle: (n) => `Console of ${n}`, consoleOff: "Start the sandbox to open the console.", close: "Close the console",
    needName: "Give the sandbox a name.", needPath: "Say the path of the folder.",
    mcpDesc: "Remote MCP servers (HTTPS). The credential stays in the gateway; the sandbox never sees it. The tool list, if filled, is what may be called; calls show in the gateway's logs. It takes effect after stopping and starting the sandbox.",
    mcpNone: "No MCP server.", mcpName: "Name", mcpUrl: "https://…", mcpTools: "Allowed tools (commas; empty = all)", mcpToken: "Server token (optional)", mcpAdd: "Add", mcpDel: "Remove", mcpAll: "all tools", mcpHasToken: "with token",
    mcpLocal: "Local server (stdio)", mcpLocalTag: "local", mcpLocalDesc: "An MCP server that speaks stdio runs in a container of its own, from a pinned image, behind an HTTP bridge only the gateway reaches (the sandbox is not on that network). The server has a route out to the internet: what the agent sends to its tools can leave the machine. The image needs Python 3.",
    mcpImage: "Image (name:version or @sha256)", mcpCmd: "Server command (e.g. mcp-server-fetch)", mcpEnv: "Token variable (optional, e.g. API_TOKEN)", mcpEnvValue: "Token value (optional)",
    mcpAdding: (n) => `Adding an MCP server to ${n}`, mcpRemoving: (n) => `Removing an MCP server from ${n}`,
    nEngine: "A private Docker Engine (Podman inside the microVM; `docker` works)", nEngineHint: "a disk of its own, up to 20 GiB (it takes what is used). Image registries are added to the hosts list; the first start builds the image (minutes)", engineTag: "engine",
    nClone: "Work on a copy of a folder of mine (a git repository is cloned)", nCloneHint: "the agent never sees the original; the work comes back only when you ask (Bring the changes)",
    cloneOf: "copy of", changes: "Changes", pullDesc: "Brings the agent's work back. In a git repository its commits go into the original as refs/sandbox/<name>/<branch> (no branch of yours moves); in a plain folder the new and changed files are copied over. Look first.",
    pullSee: "See what changed", pullGo: "Bring them", pulling: (n) => `Changes of ${n}`, pullingApply: (n) => `Bringing the changes of ${n}`, noModel: "This kit is only a shell: no agent, no credential.",
    credKit: (t) => `${t}`,
  },
};
const ts = (k) => (SBX_T[S.lang] || SBX_T.en)[k];

// A job of the engine, in the job window; the page redraws when it ends.
async function sbxJob(titulo, corpo) {
  await jobWindow(titulo, () => api("/api/sandboxes", corpo));
  S.sbxLast = null;
  await sbxRefresh(true);
}

function sbxStateDot(estado) {
  const bom = estado === "active", ruim = estado === "failed";
  return h("span", { class: `dot ${bom ? "ok" : ruim ? "off" : "warn"}`, title: (ts("state")[estado] || estado) });
}

function sbxCard(b) {
  const aberto = (S.sbxOpen || {})[b.name];
  const ativo = b.state === "active";
  const painelHosts = h("div", { class: "sbx-panel" },
    h("p", { class: "muted" }, ts("hostsDesc")),
    h("div", { class: "sbx-chips" }, ...b.egress.map((x) => h("code", {}, x))),
    (() => {
      const campo = h("input", { type: "text", placeholder: ts("hostPlaceholder"), spellcheck: "false", autocomplete: "off", "aria-label": ts("hosts") });
      const ir = () => { const v = campo.value.trim().toLowerCase(); if (!v) return; campo.value = ""; sbxJob(ts("allowing")(b.name), { action: "allow", name: b.name, allow: [v] }); };
      campo.addEventListener("keydown", (ev) => { if (ev.key === "Enter") { ev.preventDefault(); ir(); } });
      return h("div", { class: "row" }, campo, h("button", { type: "button", onclick: ir }, ts("hostAdd")));
    })());
  const painelRm = (() => {
    const purge = h("input", { type: "checkbox" });
    const nome = h("input", { type: "text", placeholder: ts("rmConfirm"), spellcheck: "false", autocomplete: "off", "aria-label": ts("rmConfirm") });
    const go = h("button", { type: "button", class: "danger", onclick: () => {
      if (purge.checked && nome.value.trim() !== b.name) { nome.focus(); return; }
      sbxJob(ts("removing")(b.name), { action: "rm", name: b.name, purge: purge.checked, confirm: nome.value.trim() });
    } }, ts("rmGo"));
    const confirma = h("label", { class: "field", hidden: true }, ts("rmConfirm"), nome);
    purge.addEventListener("change", () => { confirma.hidden = !purge.checked; });
    return h("div", { class: "sbx-panel" }, h("p", { class: "muted" }, ts("rmDesc")), h("label", { class: "check" }, purge, ` ${ts("rmPurge")}`), confirma, go);
  })();
  const painelMud = h("div", { class: "sbx-panel" }, h("p", { class: "muted" }, ts("pullDesc")),
    h("div", { class: "row" }, h("button", { type: "button", class: "ghost", onclick: () => sbxJob(ts("pulling")(b.name), { action: "pull", name: b.name }) }, ts("pullSee")),
      h("button", { type: "button", onclick: () => sbxJob(ts("pullingApply")(b.name), { action: "pull", name: b.name, apply: true }) }, ts("pullGo"))));
  const painelMcp = (() => {
    const campo = (rotulo, extra = {}) => h("input", { type: "text", placeholder: rotulo, "aria-label": rotulo, spellcheck: "false", autocomplete: "off", ...extra });
    const nm = campo(ts("mcpName")), url = campo(ts("mcpUrl")), tools = campo(ts("mcpTools")), token = campo(ts("mcpToken"), { type: "password", autocomplete: "new-password" });
    const add = h("button", { type: "button", onclick: () => {
      const corpo = { action: "mcp", name: b.name, alias: nm.value.trim(), url: url.value.trim(), tools: tools.value.trim(), token: token.value.trim() };
      if (!corpo.alias || !corpo.url) { (corpo.alias ? url : nm).focus(); return; }
      token.value = "";
      sbxJob(ts("mcpAdding")(b.name), corpo);
    } }, ts("mcpAdd"));
    // a local server (stdio): its own container from a pinned image, behind a bridge; only the gateway reaches it
    const lnm = campo(ts("mcpName")), limg = campo(ts("mcpImage")), lcmd = campo(ts("mcpCmd")), lenv = campo(ts("mcpEnv")), ltools = campo(ts("mcpTools")), ltok = campo(ts("mcpEnvValue"), { type: "password", autocomplete: "new-password" });
    const ladd = h("button", { type: "button", onclick: () => {
      const corpo = { action: "mcp_stdio", name: b.name, alias: lnm.value.trim(), image: limg.value.trim(), command: lcmd.value.trim(), env: lenv.value.trim(), tools: ltools.value.trim(), token: ltok.value.trim() };
      if (!corpo.alias || !corpo.image || !corpo.command) { (!corpo.alias ? lnm : !corpo.image ? limg : lcmd).focus(); return; }
      ltok.value = "";
      sbxJob(ts("mcpAdding")(b.name), corpo);
    } }, ts("mcpAdd"));
    const local = h("details", { class: "sbx-mcplocal" }, h("summary", {}, ts("mcpLocal")), h("p", { class: "muted" }, ts("mcpLocalDesc")),
      h("div", { class: "sbx-mcpform" }, lnm, limg, lcmd, lenv, ltok, ltools, ladd));
    return h("div", { class: "sbx-panel" }, h("p", { class: "muted" }, ts("mcpDesc")),
      ...((b.mcp || []).length ? b.mcp.map((m) => h("div", { class: "sbx-mcp" }, h("strong", {}, m.name), h("code", {}, m.local ? `${ts("mcpLocalTag")}: ${m.local}` : m.url), h("span", { class: "muted" }, `${m.tools ? m.tools.join(", ") : ts("mcpAll")}${m.token ? ` · ${ts("mcpHasToken")}` : ""}`),
        h("button", { type: "button", class: "ghost danger", onclick: () => sbxJob(ts("mcpRemoving")(b.name), { action: "mcp_rm", name: b.name, alias: m.name }) }, ts("mcpDel")))) : [h("p", { class: "muted" }, ts("mcpNone"))]),
      h("div", { class: "sbx-mcpform" }, nm, url, tools, token, add), local);
  })();
  const alterna = (qual) => { S.sbxOpen = { ...(S.sbxOpen || {}), [b.name]: (S.sbxOpen || {})[b.name] === qual ? null : qual }; sbxDrawList(); };
  return h("div", { class: "sbx-card" },
    h("div", { class: "sbx-head" }, sbxStateDot(b.state), h("strong", {}, b.name), h("span", { class: "muted" }, `${b.kit} ${b.agent}`),
      h("span", { class: `badge ${b.mode === "inject" ? "ok" : "warn"}`, title: (ts("modeTip")[b.mode] || "") }, ts("mode")[b.mode] || b.mode || "?"),
      b.engine ? h("span", { class: "badge plain" }, ts("engineTag")) : null,
      h("span", { class: "muted" }, `${ts("state")[b.state] || b.state}`)),
    h("p", { class: "muted sbx-meta" }, `${b.workspace ? `${ts("handed")}: ${b.workspace}` : b.clone ? `${ts("cloneOf")}: ${b.clone}` : ts("ownFolder")} · ${b.cpus} CPU · ${b.ram_mib} MiB`),
    h("div", { class: "row sbx-actions" },
      h("button", { type: "button", disabled: ativo, onclick: () => sbxJob(ts("starting")(b.name), { action: "start", name: b.name }) }, ts("start")),
      h("button", { type: "button", class: "ghost", disabled: !ativo, onclick: () => sbxJob(ts("stopping")(b.name), { action: "stop", name: b.name }) }, ts("stop")),
      h("button", { type: "button", class: "ghost", onclick: () => sbxConsole(b) }, ts("console")),
      h("button", { type: "button", class: "ghost", onclick: () => abrirRegistros(`ctr:sandbox-${b.name}`) }, ts("logs")),
      h("button", { type: "button", class: "ghost", onclick: () => abrirRegistros(`ctr:sandbox-${b.name}-gw`) }, ts("gwLogs")),
      b.clone ? h("button", { type: "button", class: "ghost", "aria-pressed": String(aberto === "pull"), onclick: () => alterna("pull") }, ts("changes")) : null,
      h("button", { type: "button", class: "ghost", "aria-pressed": String(aberto === "mcp"), onclick: () => alterna("mcp") }, "MCP"),
      h("button", { type: "button", class: "ghost", "aria-pressed": String(aberto === "hosts"), onclick: () => alterna("hosts") }, ts("hosts")),
      h("button", { type: "button", class: "ghost danger", "aria-pressed": String(aberto === "rm"), onclick: () => alterna("rm") }, ts("remove"))),
    aberto === "hosts" ? painelHosts : null, aberto === "pull" && b.clone ? painelMud : null, aberto === "mcp" ? painelMcp : null, aberto === "rm" ? painelRm : null);
}

function sbxConsole(b) {
  const area = $("sbx-console");
  if (S.termWs) { try { S.termWs.close(); } catch (e) { /* already closed */ } }
  if (b.state !== "active") { fill(area, h("p", { class: "note" }, ts("consoleOff"))); return; }
  fill(area, h("div", { class: "row" }, h("h3", {}, ts("consoleTitle")(b.name)), h("button", { type: "button", class: "ghost", onclick: () => { if (S.termWs) S.termWs.close(); fill(area); } }, ts("close"))),
    consolePane(`sandbox-${b.name}`));
  area.scrollIntoView({ block: "start" });
}

function sbxDrawList() {
  const d = S.sbx;
  if (!d) return;
  fill($("sbx-warn"), d.krun ? null : h("div", { class: "sbx-alert", role: "alert" }, h("strong", {}, ts("krunTitle")), h("p", {}, ts("krunMissing"))));
  fill($("sbx-list"), ...(d.sandboxes.length ? d.sandboxes.map(sbxCard) : [h("p", { class: "sbx-empty" }, ts("none"))]));
  sbxCredRows();
}

// One row per kit that takes a credential: which variable is kept, and where to keep one. Built once (a typed key is not lost to a refresh); only the badges follow the state.
function sbxCredRows() {
  const d = S.sbx, alvo = $("sbx-credrows");
  if (!d || !alvo) return;
  const com = d.kits.filter((k) => k.model);
  const assinatura = com.map((k) => k.name + k.credential.envs.join()).join("|");
  if (S.sbxCredSig !== assinatura || !alvo.firstChild) {
    S.sbxCredSig = assinatura;
    fill(alvo, ...com.map((k) => {
      const sel = h("select", { "aria-label": ts("credVar") }, ...k.credential.envs.map((e) => h("option", { value: e, selected: e === k.credential.default }, e)));
      const campo = h("input", { type: "password", autocomplete: "new-password", spellcheck: "false", placeholder: ts("credPlaceholder"), "aria-label": `${k.title}: ${ts("credPlaceholder")}` });
      const go = h("button", { type: "button", onclick: async () => {
        const valor = campo.value.trim(); campo.value = "";
        if (!valor) return;
        await sbxJob(ts("saving"), { action: "credential", kit: k.name, credential_env: sel.value, value: valor });
      } }, ts("credSave"));
      return h("div", { class: "sbx-credkit" }, h("div", { class: "sbx-head" }, h("strong", {}, k.title), h("span", { class: "muted" }, k.agent), h("span", { class: "sbx-kept", "data-kit": k.name })),
        h("div", { class: "sbx-cred" }, sel, campo, go));
    }));
  }
  for (const k of com) {
    const el = alvo.querySelector(`[data-kit="${k.name}"]`);
    if (el) fill(el, ...k.credential.envs.map((e) => h("span", { class: `badge ${k.credential.kept[e] ? "ok" : "plain"}` }, `${e}: ${k.credential.kept[e] ? ts("credKept") : ts("credNone")}`)));
  }
}

async function sbxRefresh(forcar) {
  let d;
  try { d = await api("/api/sandboxes"); } catch (e) { return; }
  const chave = JSON.stringify(d);
  if (!forcar && chave === S.sbxLast) return;
  S.sbxLast = chave;
  S.sbx = d;
  sbxDrawList();
  sbxFormKit();
}

// The form follows the kit chosen: which credential variables it takes, and whether one is kept (inject needs it).
function sbxFormKit() {
  const d = S.sbx, sel = $("sbx-kit");
  if (!d || !sel) return;
  const kit = d.kits.find((k) => k.name === sel.value) || d.kits[0];
  if (!kit) return;
  const ctl = $("sbx-credvar");
  const atual = ctl.value;
  $("sbx-modegroup").hidden = !kit.model;
  $("sbx-nomodel").hidden = !!kit.model;
  ctl.hidden = kit.credential.envs.length < 2;
  fill(ctl, ...kit.credential.envs.map((e) => h("option", { value: e, selected: (atual || kit.credential.default) === e }, e)));
  const guardada = !!kit.model && !!kit.credential.kept[ctl.value || kit.credential.default];
  $("sbx-inject").disabled = !guardada;
  if (!guardada) $("sbx-login").checked = true;
  else if (!S.sbxModoEscolhido) $("sbx-inject").checked = true;       // a kept credential is the better default, until the person picks
  $("sbx-cpus").placeholder = String(kit.resources.cpus);
  $("sbx-ram").placeholder = String(kit.resources.ram_mib);
}

function sbxBuildPage() {
  const page = $("sandboxes-page");
  const kitSel = h("select", { id: "sbx-kit", "aria-label": ts("nKit") });
  kitSel.addEventListener("change", sbxFormKit);
  const credVar = h("select", { id: "sbx-credvar", "aria-label": ts("credVar") });
  credVar.addEventListener("change", sbxFormKit);
  const nome = h("input", { id: "sbx-name", type: "text", spellcheck: "false", autocomplete: "off", placeholder: "demo", "aria-label": ts("nName") });
  const own = h("input", { type: "radio", name: "sbx-ws", id: "sbx-own", checked: true });
  const hand = h("input", { type: "radio", name: "sbx-ws", id: "sbx-hand" });
  const clone = h("input", { type: "radio", name: "sbx-ws", id: "sbx-clone" });
  const caminho = h("input", { id: "sbx-path", type: "text", spellcheck: "false", autocomplete: "off", placeholder: "/home/…/projeto", "aria-label": ts("nPath") });
  const dica = h("small", { class: "muted" }, ts("nPathHint"));
  const caminhoBox = h("label", { class: "field", hidden: true }, ts("nPath"), caminho, dica);
  for (const r of [own, hand, clone]) r.addEventListener("change", () => { caminhoBox.hidden = own.checked; dica.textContent = clone.checked ? ts("nCloneHint") : ts("nPathHint"); });
  const inject = h("input", { type: "radio", name: "sbx-cred", id: "sbx-inject" });
  const login = h("input", { type: "radio", name: "sbx-cred", id: "sbx-login", checked: true });
  for (const r of [inject, login]) r.addEventListener("change", () => { S.sbxModoEscolhido = true; });
  const motor = h("input", { type: "checkbox", id: "sbx-engine" });
  const allow = h("textarea", { id: "sbx-allow", rows: "3", spellcheck: "false", placeholder: "example.org\n*.example.net", "aria-label": ts("nAllow") });
  const cpus = h("input", { id: "sbx-cpus", type: "number", min: "1", step: "1", "aria-label": ts("nCpus") });
  const ram = h("input", { id: "sbx-ram", type: "number", min: "512", step: "256", "aria-label": ts("nRam") });
  const aviso = h("p", { class: "bad", role: "alert" });
  const criar = h("button", { type: "button", onclick: async () => {
    aviso.textContent = "";
    const n = nome.value.trim();
    if (!n) { aviso.textContent = ts("needName"); nome.focus(); return; }
    if (!own.checked && !caminho.value.trim()) { aviso.textContent = ts("needPath"); caminho.focus(); return; }
    const corpo = { action: "create", name: n, kit: kitSel.value, credential_env: credVar.value, no_credential: !inject.checked,
                    allow: allow.value.split("\n").map((x) => x.trim().toLowerCase()).filter(Boolean) };
    if (hand.checked) corpo.workspace = caminho.value.trim();
    if (clone.checked) corpo.clone = caminho.value.trim();
    if (motor.checked) corpo.engine = true;
    if (cpus.value) corpo.cpus = Number(cpus.value);
    if (ram.value) corpo.ram_mib = Number(ram.value);
    try { await sbxJob(ts("creating")(n), corpo); nome.value = ""; } catch (e) { aviso.textContent = String(e.message); }
  } }, ts("nCreate"));
  fill(page,
    h("p", { class: "sbx-intro" }, ts("intro")),
    h("div", { id: "sbx-warn" }),
    h("section", { class: "sbx-sec" }, h("h3", {}, ts("credTitle")), h("p", { class: "muted" }, ts("credDesc")), h("div", { id: "sbx-credrows", class: "sbx-credrows" })),
    h("section", { class: "sbx-sec" }, h("h3", {}, ts("listTitle")), h("div", { id: "sbx-list" })),
    h("div", { id: "sbx-console" }),
    h("section", { class: "sbx-sec sbx-form" }, h("h3", {}, ts("newTitle")),
      h("label", { class: "field" }, ts("nName"), nome, h("small", { class: "muted" }, ts("nNameHint"))),
      h("label", { class: "field" }, ts("nKit"), kitSel),
      h("div", { class: "sbx-group" }, h("strong", {}, ts("nWorkspace")), h("label", { class: "check sbx-opt" }, own, ` ${ts("nOwn")}`), h("label", { class: "check sbx-opt" }, clone, ` ${ts("nClone")}`), h("label", { class: "check sbx-opt" }, hand, ` ${ts("nHand")}`), caminhoBox),
      h("div", { class: "sbx-group", id: "sbx-modegroup" }, h("strong", {}, ts("nMode")), credVar, h("label", { class: "check sbx-opt" }, inject, ` ${ts("nInject")}`), h("label", { class: "check sbx-opt" }, login, ` ${ts("nLogin")}`)),
      h("p", { class: "muted", id: "sbx-nomodel", hidden: true }, ts("noModel")),
      h("div", { class: "sbx-group" }, h("label", { class: "check sbx-opt" }, motor, ` ${ts("nEngine")}`), h("small", { class: "muted" }, ts("nEngineHint"))),
      h("label", { class: "field" }, ts("nAllow"), allow, h("small", { class: "muted" }, ts("nAllowHint"))),
      h("div", { class: "sbx-two" }, h("label", { class: "field" }, ts("nCpus"), cpus), h("label", { class: "field" }, ts("nRam"), ram)),
      aviso, h("div", { class: "sbx-go" }, criar)));
  S.sbxBuilt = S.lang;
}

async function renderSandboxes() {
  if (!$("sbx-list") || S.sbxBuilt !== S.lang) {
    sbxBuildPage();
    S.sbxLast = null;
  }
  await sbxRefresh(true);
  const d = S.sbx;
  if (d) fill($("sbx-kit"), ...d.kits.map((k) => h("option", { value: k.name }, `${k.title} ${k.agent}`)));
  sbxFormKit();
  // refreshes itself while the page is open: only the list redraws, and only when something changed
  if (!S.sbxTimer) S.sbxTimer = setInterval(() => { if (S.view === "sandboxes" && !document.hidden) sbxRefresh(false); }, 5000);
}

__chunk("sandboxes");
