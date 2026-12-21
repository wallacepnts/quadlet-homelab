"use strict";


async function openSettings() {
  if (S.view !== "settings") setView("settings");
  await renderSettings();
}

// The time zone the apps run in: one choice here, saved by qh; installs follow it, and "Apply" writes it into the apps already there.
async function tzSection() {
  let z;
  try { z = await api("/api/tz"); } catch (e) { return h("section", {}, h("h3", {}, t("tzTitle")), h("p", { class: "bad" }, String(e.message))); }
  // A list of our own, short and searchable: the 490 names of the database would fill the screen. Empty, it offers a few common ones
  // (and the server's own); typing narrows it ("sao" finds America/Sao_Paulo, "lis" finds Europe/Lisbon), at most 60 shown, scrolling.
  const campo = h("input", { type: "text", value: z.saved || "", placeholder: z.host, role: "combobox", "aria-expanded": "false", spellcheck: "false", autocomplete: "off", "aria-label": t("tzField") });
  const lista = h("ul", { class: "combo-list tz-list", role: "listbox" });
  lista.hidden = true;
  const norm = (x) => x.toLowerCase().replace(/[_/]/g, " ");
  const COMUNS = [z.host, "UTC", "America/Sao_Paulo", "America/Manaus", "America/Fortaleza", "America/New_York", "America/Chicago", "America/Los_Angeles", "America/Mexico_City",
    "America/Argentina/Buenos_Aires", "Europe/Lisbon", "Europe/London", "Europe/Madrid", "Europe/Paris", "Europe/Berlin", "Asia/Tokyo", "Asia/Shanghai", "Asia/Kolkata", "Australia/Sydney"];
  const sugeridos = [...new Set(COMUNS)].filter((n) => z.zones.includes(n));
  const fecha = () => { lista.hidden = true; campo.setAttribute("aria-expanded", "false"); };
  const pintar = (filtrar) => {           // opened by a click or focus: the suggestions; narrowed only by what is being typed
    const q = filtrar ? norm(campo.value.trim()) : "";
    const achados = q ? z.zones.filter((n) => norm(n).includes(q)) : sugeridos;
    const botao = (n) => h("li", { role: "option" }, h("button", { type: "button", onclick: (ev) => { ev.stopPropagation(); campo.value = n; fecha(); } }, n,
      n === z.host ? h("small", { class: "muted" }, ` · ${t("tzHostTag")}`) : null));
    fill(lista, ...(achados.length ? achados.slice(0, 60).map(botao) : [h("li", { class: "tz-none" }, t("tzNoMatch"))]),
      ...(q && achados.length > 60 ? [h("li", { class: "tz-none" }, t("tzMore")(achados.length - 60))] : []),
      ...(!q ? [h("li", { class: "tz-none" }, t("tzType")(z.zones.length))] : []));
  };
  const abre = () => { pintar(false); lista.hidden = false; campo.setAttribute("aria-expanded", "true"); document.addEventListener("click", fecha, { once: true }); };
  campo.addEventListener("focus", abre);
  campo.addEventListener("click", (ev) => { ev.stopPropagation(); if (lista.hidden) abre(); });
  campo.addEventListener("input", () => { pintar(true); lista.hidden = false; campo.setAttribute("aria-expanded", "true"); document.addEventListener("click", fecha, { once: true }); });
  campo.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape") fecha();
    else if (ev.key === "Enter") {                                   // Enter takes the first match (or keeps a name that is already exact)
      ev.preventDefault();
      const q = norm(campo.value.trim());
      const exato = z.zones.find((n) => norm(n) === q);
      const primeiro = exato || (q ? z.zones.find((n) => norm(n).includes(q)) : null);
      if (primeiro) campo.value = primeiro;
      fecha();
    }
  });
  const seta = h("button", { type: "button", class: "combo-arrow", "aria-label": t("tzField"), onclick: (ev) => { ev.stopPropagation(); lista.hidden ? abre() : fecha(); } });
  const aviso = h("p", { class: "note" });
  aviso.hidden = true;
  const lido = () => campo.value.trim();
  const valido = () => lido() === "" || z.zones.includes(lido());
  const rodar = async (aplicar) => {
    if (!valido() || (aplicar && !lido())) { aviso.hidden = false; aviso.textContent = t("tzBad"); return; }
    aviso.hidden = true;
    await jobWindow(t("tzRunning"), () => api("/api/tz", { zone: lido(), ...(aplicar ? { apply: true } : {}) }));
    await renderSettings();
  };
  const proprios = z.saved ? z.apps : [];                  // the apps whose env file still carries a TZ of its own
  const nome = (id) => (S.apps.find((a) => a.id === id) || {}).name || id;
  return h("section", {}, h("h3", {}, t("tzTitle")), h("p", { class: "muted" }, t("tzDesc")),
    h("label", { class: "field" }, t("tzField"), h("div", { class: "combo" }, campo, seta, lista)),
    h("div", { class: "row" }, h("span", { class: "muted" }, t("tzHost")(z.host)),
      h("button", { type: "button", class: "link", onclick: () => { campo.value = z.host; fecha(); } }, t("tzUseHost"))),
    h("p", { class: "muted" }, z.saved ? t("tzSaved")(z.saved) : t("tzNone")),
    z.saved ? (proprios.length ? h("p", { class: "note" }, t("tzOwn")(proprios.length, proprios.slice(0, 6).map((a) => nome(a.app)).join(", ")))
      : h("p", { class: "muted" }, t("tzAllSame"))) : null,
    aviso,
    h("div", { class: "row" },
      h("button", { type: "button", onclick: () => rodar(false) }, t("tzSave")),
      h("button", { type: "button", class: "ghost", onclick: () => rodar(true) }, t("tzApply")),
      z.saved ? h("button", { type: "button", class: "link", onclick: async () => { campo.value = ""; await rodar(false); } }, t("tzDrop")) : null));
}

// The registries Podman is logged in to, and a form to log in to another (a private image): host and user only, never a password.
async function registriesSection() {
  const secao = h("section", {}, h("h3", {}, t("regTitle")), h("p", { class: "muted" }, t("regDesc")));
  const lista = h("div", { class: "reg-list" });
  const aviso = h("p", { class: "muted", role: "status" });
  const desenha = (regs) => fill(lista, ...(regs.length ? regs.map((r) => h("div", { class: "cfg-row" },
    h("code", {}, r.host), h("span", { class: "muted" }, r.user),
    h("button", { type: "button", class: "ghost", onclick: async () => {
      try { desenha((await api("/api/registries/logout", { host: r.host })).registries); } catch (e) { aviso.textContent = String(e.message); } } }, t("regLogout"))))
    : [h("p", { class: "muted" }, t("regNone"))]));
  try { desenha((await api("/api/registries")).registries); } catch (e) { desenha([]); }
  const host = h("input", { type: "text", placeholder: "ghcr.io", autocomplete: "off", spellcheck: "false", "aria-label": t("regHost") });
  const user = h("input", { type: "text", autocomplete: "off", spellcheck: "false", "aria-label": t("regUser") });
  const pass = h("input", { type: "password", autocomplete: "new-password", "aria-label": t("regPass") });
  const entrar = h("button", { type: "button", onclick: async () => {
    aviso.textContent = "";
    try {
      const r = await api("/api/registries/login", { host: host.value.trim(), user: user.value.trim(), password: pass.value });
      pass.value = ""; host.value = ""; user.value = "";
      desenha(r.registries); aviso.textContent = t("regDone");
    } catch (e) { aviso.textContent = String(e.message); }
  } }, t("regLogin"));
  secao.append(lista,
    h("div", { class: "cust-two reg-form" },
      h("label", { class: "field" }, h("span", { class: "req" }, t("regHost")), host, h("small", { class: "hint" }, t("regHostHint"))),
      h("label", { class: "field" }, h("span", { class: "req" }, t("regUser")), user)),
    h("label", { class: "field" }, h("span", { class: "req" }, t("regPass")), pass, h("small", { class: "hint" }, t("regPassHint"))),
    h("div", { class: "row" }, entrar), aviso);
  return secao;
}

async function renderSettings() {
  $("s-out").hidden = true;
  let c;
  try { c = await api("/api/settings"); }
  catch (e) { return fill($("s-body"), h("p", { class: "bad" }, String(e.message))); }
  let escolhido = c.access;
  // Step 2 depends on step 1: with no tailnet the only way is the local network; with one, the local-only choice is not on offer.
  const opcoes = {};
  const ordem = ["tailnet", "both", "local"].filter((m) => c.modes.includes(m)).concat(c.modes.filter((m) => !["tailnet", "both", "local"].includes(m)));
  const radios = ordem.map((m) => {
    const entrada = h("input", { type: "radio", name: "access", value: m, checked: m === c.access, onchange: () => { escolhido = m; } });
    const dica = h("div", { class: "muted" });
    const caixa = h("label", { class: "radio" }, entrada, h("div", {}, t("accessOpt")[m] || m, dica));
    opcoes[m] = { entrada, dica, caixa };
    return caixa;
  });
  const ajustaRadios = (modoRede) => {
    const semTailnet = modoRede === "local";
    for (const [m, o] of Object.entries(opcoes)) {
      const ruim = semTailnet ? m !== "local" : m === "local";
      o.caixa.classList.toggle("dis", ruim);
      o.entrada.disabled = ruim;
      o.dica.textContent = m === "local" ? (semTailnet ? t("accessLocalOnly") : t("accessLocalNeedNone")) : t("accessDesc")[m];
    }
    if (semTailnet) escolhido = "local";
    else if (escolhido === "local") escolhido = opcoes.both ? "both" : "tailnet";
    for (const [m, o] of Object.entries(opcoes)) o.entrada.checked = m === escolhido;
  };
  let rede = null;
  try { rede = await networkSection((m) => ajustaRadios(m)); } catch (e) { rede = null; }
  if (rede) ajustaRadios(rede.modo());
  // One Save for both steps: the tailnet first (it may change the rule by itself), then the rule. `aplicar` also brings the installed apps along.
  const rodar = async (aplicar) => {
    const pre = $("s-out");
    pre.hidden = false;
    pre.textContent = `${t("working")}\n`;
    try {
      if (rede && rede.mudou()) {
        const ok = await rede.aplicar(pre);
        if (!ok) { await renderSettings(); $("s-out").hidden = false; $("s-out").textContent = pre.textContent; return; }
      }
      const { job } = await api("/api/settings", { access: escolhido, ...(aplicar ? { apply: true } : {}) });
      let next = 0, st;
      do {
        await new Promise((r) => setTimeout(r, 700));
        st = await api(`/api/job/${job}?from=${next}`);
        next = st.next;
        if (st.output) pre.textContent += st.output;
      } while (st.rc === null);
      pre.textContent += `\n${st.rc === 0 ? t("ruleSaved") : `${t("failed")} (${st.rc}).`}\n`;
    } catch (e) { pre.textContent += e.status === 409 ? t("busy") : String(e.message); }
    const texto = pre.textContent;
    await renderSettings();
    $("s-out").hidden = false;
    $("s-out").textContent = texto;
    await load();
  };
  const todas = [
    h("section", {}, h("h3", {}, t("accessRule")),
      rede ? h("h4", { class: "step" }, t("accessStep1")) : null,
      rede ? rede.el : null,
      rede ? h("h4", { class: "step" }, t("accessStep2")) : null,
      ...radios, c.default ? h("p", { class: "muted" }, t("ruleDefault")) : null,
      c.drift.length ? h("p", { class: "note" }, t("ruleDrift")(c.drift.length, c.drift.slice(0, 6).join(", "))) : null,
      h("div", { class: "row" },
        h("button", { type: "button", onclick: () => rodar(false) }, t("saveRule")),
        h("button", { type: "button", class: "ghost", onclick: () => rodar(true) }, t("applyRule")))),
    await accountSection(),
    await tzSection(),
    await appearanceSection(),
    await alertsSection(),
    podmanSection(),
    await registriesSection(),
    await powerSection(),
    h("p", { class: "muted" }, c.tailnet ? t("tailnetOn") : t("tailnetOff"))];
  // Layout: an index on the left (one entry per card, sticky) and one card per section on the right. The loose tailnet line moves into the first card.
  const nota = todas.pop();
  const cartoes = todas.filter(Boolean);
  cartoes[0].append(nota);
  const colunas = h("div", { class: "set-cards" });
  const indice = h("nav", { class: "set-index", "aria-label": t("settings") || "Configurações" });
  cartoes.forEach((e, i) => {
    e.classList.add("set-card"); e.id = `set-${i}`;
    colunas.append(e);
    const titulo = e.querySelector("h3");
    if (titulo) indice.append(h("a", { href: `#set-${i}`, onclick: (ev) => { ev.preventDefault(); e.scrollIntoView({ behavior: "smooth", block: "start" }); } }, titulo.textContent));
  });
  $("s-body").classList.add("set-layout");
  fill($("s-body"), indice, colunas);
}

// The account of the panel: your name, the password, and the way out. A session opened with the token (the way back in when the password is lost) makes or resets accounts instead.
async function accountSection() {
  let a;
  try { a = await api("/api/account"); } catch (e) { return null; }
  const msg = h("p", { class: "muted", role: "status" });
  const campo = (rotulo, tipo, nome, auto) => [h("label", { for: `ac-${nome}` }, rotulo), h("input", { id: `ac-${nome}`, name: nome, type: tipo, autocomplete: auto, required: true })];
  const val = (f, n) => f.elements[n].value;
  const enviar = (caminho, corpo, ok) => async (ev) => {
    ev.preventDefault();
    const f = ev.target;
    msg.className = "muted";
    if (val(f, "p1") !== val(f, "p2")) { msg.className = "bad"; msg.textContent = t("accMismatch"); return; }
    try { const r = await api(caminho, corpo(f)); msg.textContent = t(ok); f.reset(); return r; }
    catch (e) { msg.className = "bad"; msg.textContent = String(e.message); }
  };
  const form = h("form", { class: "stack", onsubmit: enviar("/api/account/password", (f) => ({ current: val(f, "current"), new: val(f, "p1") }), "accSaved") },
    ...campo(t("accCurrent"), "password", "current", "current-password"), ...campo(t("accNew"), "password", "p1", "new-password"), ...campo(t("accNew2"), "password", "p2", "new-password"),
    h("div", { class: "row" }, h("button", { type: "submit" }, t("accSave"))));
  // The other accounts of this panel: they are all equals (each one runs the panel), so a signed-in account makes them and resets their password or two-factor.
  const outras = h("details", { class: "tfa" }, h("summary", {}, `${t("accOthers")} (${a.users.length})`),
    h("p", { class: "muted" }, a.users.join(", ")),
    h("form", { class: "stack", onsubmit: enviar("/api/account/user", (f) => ({ username: val(f, "username"), password: val(f, "p1") }), "accMade") },
      ...campo(t("accUserName"), "text", "username", "off"), ...campo(t("accNew"), "password", "p1", "new-password"), ...campo(t("accNew2"), "password", "p2", "new-password"),
      h("div", { class: "row" }, h("button", { type: "submit", class: "ghost" }, t("accMake")))),
    h("form", { class: "stack", onsubmit: async (ev) => {
      ev.preventDefault();
      try { await api("/api/account/totp/reset", { username: ev.target.elements.who.value }); msg.className = "muted"; msg.textContent = t("tfaResetDone"); ev.target.reset(); }
      catch (e) { msg.className = "bad"; msg.textContent = String(e.message); }
    } }, h("p", { class: "muted" }, t("tfaReset")), h("label", { for: "ac-who" }, t("accUserName")), h("input", { id: "ac-who", name: "who", type: "text", autocomplete: "off", required: true }),
      h("div", { class: "row" }, h("button", { type: "submit", class: "ghost" }, t("tfaResetBtn")))));
  return h("section", {}, h("h3", {}, t("account")),
    h("p", { class: "muted" }, t("accSignedAs")(a.user)),
    form, msg,
    twoFactorBlock(a), outras,
    h("div", { class: "row" }, h("a", { href: "/logout", class: "button ghost" }, t("accSignOut"))));
}

// The QR code of the otpauth link, drawn from the rows of 0 and 1 the server sends (SVG built node by node: nothing inline, nothing from outside).
function qrSvg(rows) {
  const n = rows.length, q = 4, ns = "http://www.w3.org/2000/svg";
  const mk = (tag, attrs) => { const e = document.createElementNS(ns, tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); return e; };
  const svg = mk("svg", { viewBox: `0 0 ${n + 2 * q} ${n + 2 * q}`, width: "220", height: "220", role: "img", "aria-label": "QR code", class: "qr" });
  let d = "";
  rows.forEach((r, y) => { for (let x = 0; x < r.length; x++) if (r[x] === "1") d += `M${x + q} ${y + q}h1v1h-1z`; });
  svg.append(mk("rect", { width: "100%", height: "100%", fill: "#fff" }), mk("path", { d, fill: "#000" }));
  return svg;
}

// Two-factor sign-in (TOTP): turn on (QR code, then a code to prove the app has it, then recovery codes), turn off (password and code),
// or, from a session opened with the token, take it off an account whose phone was lost.
function twoFactorBlock(a) {
  const out = h("div", { class: "tfa" });
  const msg = h("p", { class: "muted", role: "status" });
  const erro = (e) => { msg.className = "bad"; msg.textContent = String(e.message); };
  const campo = (rotulo, nome, tipo, auto) => [h("label", { for: `tf-${nome}` }, rotulo), h("input", { id: `tf-${nome}`, name: nome, type: tipo || "text", autocomplete: auto || "off", required: true })];
  const refaz = () => { api("/api/account").then((x) => fill(out, ...twoFactorParts(x))).catch(erro); };
  function twoFactorParts(x) {
    if (x.totp && x.totp.enabled) {
      return [h("h4", {}, t("tfaTitle")), h("p", { class: "muted" }, t("tfaOn")(x.totp.recovery_left)),
        h("form", { class: "stack", onsubmit: async (ev) => {
          ev.preventDefault();
          const f = ev.target;
          try { await api("/api/account/totp/disable", { password: f.elements.password.value, code: f.elements.code.value }); refaz(); } catch (e) { erro(e); }
        } }, ...campo(t("tfaPassword"), "password", "password", "current-password"), ...campo(t("tfaCode"), "code", "text", "one-time-code"),
          h("div", { class: "row" }, h("button", { type: "submit", class: "danger" }, t("tfaDisableBtn")))), msg];
    }
    return [h("h4", {}, t("tfaTitle")), h("p", { class: "muted" }, t("tfaOff")),
      h("div", { class: "row" }, h("button", { type: "button", onclick: async () => {
        try {
          const b = await api("/api/account/totp/begin", {});
          fill(out, h("h4", {}, t("tfaTitle")), h("p", { class: "muted" }, t("tfaScan")), qrSvg(b.qr), h("p", {}, h("code", { class: "tfa-key" }, b.secret)),
            h("form", { class: "stack", onsubmit: async (ev) => {
              ev.preventDefault();
              try {
                const r = await api("/api/account/totp/enable", { code: ev.target.elements.code.value });
                fill(out, h("h4", {}, t("tfaCodesTitle")), h("p", { class: "note" }, t("tfaCodesNote")), h("pre", { class: "tfa-codes" }, r.codes.join("\n")),
                  h("div", { class: "row" }, h("button", { type: "button", onclick: refaz }, t("tfaDone"))));
              } catch (e) { erro(e); }
            } }, ...campo(t("tfaCode"), "code", "text", "one-time-code"), h("div", { class: "row" }, h("button", { type: "submit" }, t("tfaConfirm")))), msg);
        } catch (e) { erro(e); }
      } }, t("tfaTurnOn"))), msg];
  }
  fill(out, ...twoFactorParts(a));
  return out;
}

// Restart or shut down the machine: each button asks once more, and a restart waits for the panel to answer again.
function podmanSection() {
  if (!S.podman) return null;
  return h("section", {}, h("h3", {}, t("podmanTitle")), h("p", { class: "muted" }, t("podmanLine")(S.podman)),
    S.podmanOutdated ? h("p", { class: "note" }, t("podmanLate")(S.podman, S.podmanRec)) : h("p", { class: "muted" }, t("podmanOk")(S.podmanRec)));
}

async function powerSection() {
  const msg = h("p", { class: "muted" }), linha = h("div", { class: "row" }), agenda = h("div", { class: "row" }), quando = h("p", { class: "muted" });
  const botoes = () => {
    fill(linha,
      h("button", { type: "button", class: "ghost", onclick: () => pergunta("reboot") }, t("powerReboot")),
      h("button", { type: "button", class: "ghost", onclick: () => pergunta("poweroff") }, t("powerOff")));
  };
  const pergunta = (acao) => fill(linha,
    h("button", { type: "button", class: "danger", onclick: () => fazer(acao) }, `${t("powerSure")}: ${t(acao === "reboot" ? "powerReboot" : "powerOff")}`),
    h("button", { type: "button", class: "ghost", onclick: botoes }, t("powerCancel")));
  const fazer = async (acao) => {
    try { await api("/api/power", { action: acao }); }
    catch (e) { msg.textContent = e.status === 409 ? t("busy") : String(e.message); msg.className = "bad"; return botoes(); }
    fill(linha, agenda);
    msg.className = "muted";
    if (acao === "poweroff") { msg.textContent = t("powerOffDone"); return; }
    msg.textContent = t("powerRebooting");
    let caiu = false;                       // reload once it has gone away and come back
    const olhar = async () => {
      try { await api("/api/host"); if (caiu) return location.reload(); } catch (e) { caiu = true; }
      setTimeout(olhar, 4000);
    };
    setTimeout(olhar, 4000);
  };
  // Scheduled: what, and when (a delay, or the next time of day); one at a time, cancellable.
  const mostra = (ag) => {
    if (!ag) { fill(quando); return; }
    const hora = new Date(ag.at * 1000).toLocaleString(S.lang === "pt" ? "pt-BR" : "en-GB", { weekday: "short", hour: "2-digit", minute: "2-digit" });
    fill(quando, t("powerScheduled")(ag.action, hora), " ",
      h("button", { type: "button", class: "ghost", onclick: async () => { await api("/api/power", { action: "cancel" }); mostra(null); } }, t("powerUnschedule")));
  };
  const oque = h("select", { "aria-label": t("powerAction") },
    h("option", { value: "reboot" }, t("powerReboot")), h("option", { value: "poweroff" }, t("powerOff")));
  const espera = h("select", { "aria-label": t("powerLater") },
    ...["15", "60", "240", "at"].map((k) => h("option", { value: k }, t("powerWhen")[k])));
  const hora = h("input", { type: "time", value: "03:30", "aria-label": t("powerWhen").at });
  hora.hidden = true;
  espera.onchange = () => { hora.hidden = espera.value !== "at"; };
  fill(agenda, oque, espera, hora, h("button", { type: "button", onclick: async () => {
    const corpo = { action: oque.value, ...(espera.value === "at" ? { at: hora.value } : { minutes: Number(espera.value) }) };
    try { mostra((await api("/api/power", corpo)).scheduled); msg.textContent = ""; }
    catch (e) { msg.textContent = String(e.message); msg.className = "bad"; }
  } }, t("powerSchedule")));
  botoes();
  try { mostra((await api("/api/power")).scheduled); } catch (e) { /* no schedule shown */ }
  return h("section", {}, h("h3", {}, t("power")), h("p", { class: "muted" }, t("powerDesc")), linha, agenda, quando, msg);
}

// Alerts to an ntfy topic: opt-in; the token is write-only (the server never sends it back).
async function alertsSection() {
  let r;
  try { r = await api("/api/alerts"); } catch (e) { return null; }
  const c = r.config, msg = h("p", { class: "muted" });
  const caixa = (marcada) => h("input", { type: "checkbox", checked: marcada });
  const entrada = (tipo, valor, extra = {}) => h("input", { type: tipo, value: valor ?? "", autocomplete: "off", ...extra });
  const on = caixa(c.enabled), server = entrada("text", c.server), topic = entrada("text", c.topic);
  const token = entrada("password", "", { placeholder: c.has_token ? t("alertTokenSet") : "" });
  const cool = entrada("number", c.cooldown_hours, { min: 1, max: 168 }), disk = entrada("number", c.disk_percent, { min: 50, max: 99 });
  const kinds = Object.fromEntries(r.kinds.map((k) => [k, caixa(c.kinds[k])]));
  const campo = (rotulo, el) => h("label", { class: "field" }, `${rotulo} `, el);
  const corpo = () => ({
    enabled: on.checked, server: server.value.trim(), topic: topic.value.trim(),
    cooldown_hours: Number(cool.value), disk_percent: Number(disk.value),
    kinds: Object.fromEntries(r.kinds.map((k) => [k, kinds[k].checked])),
    ...(token.value ? { token: token.value } : {}),
  });
  const guardar = async () => {
    try { await api("/api/alerts", corpo()); msg.textContent = t("alertSaved"); msg.className = "muted"; return true; }
    catch (e) { msg.textContent = String(e.message); msg.className = "bad"; return false; }
  };
  const testar = async () => {
    if (!(await guardar())) return;
    try { await api("/api/alerts/test", {}); msg.textContent = t("alertTested"); msg.className = "muted"; }
    catch (e) { msg.textContent = String(e.message); msg.className = "bad"; }
  };
  return h("section", {}, h("h3", {}, t("alerts")), h("p", { class: "muted" }, t("alertsDesc")),
    h("label", { class: "check" }, on, ` ${t("alertsOn")}`),
    campo(t("alertServer"), server), campo(t("alertTopic"), topic), campo(t("alertToken"), token),
    campo(t("alertCooldown"), cool), campo(t("alertDisk"), disk),
    ...r.kinds.map((k) => h("label", { class: "check" }, kinds[k], ` ${t("alertKinds")[k]}`)),
    h("div", { class: "row" }, h("button", { type: "button", onclick: guardar }, t("alertSave")),
      h("button", { type: "button", class: "ghost", onclick: testar }, t("alertTest"))), msg);
}

// -- network: Tailscale, Headscale or none ---------------------------------------------------
// The tailnet is part of the project: one choice here, and `qh --network` does the rest (the host's client,
// the Headscale server, tsdproxy). What needs root on the host is only shown, as commands to copy.
// Step 1 of "How the apps are reached": which tailnet the host is on (none, Tailscale or Headscale), with what it needs and where it stands.
// Returns its parts: the pills, the detail, the state, whether the person changed anything, and the call that applies it (appending to `pre`).
async function networkSection(aoMudar) {
  let n;
  try { n = await api("/api/network"); } catch (e) { return null; }
  let modo = n.mode;
  const aviso = h("p", { class: "muted" });
  const nome = h("input", { type: "text", value: n.tailnet || "", placeholder: "casa", autocomplete: "off", "aria-label": t("netTailnet") });
  const url = h("input", { type: "text", value: n.server_url || "", placeholder: "http://192.168.1.10:8093", autocomplete: "off", "aria-label": t("netServer") });
  const detalhe = h("div", { class: "net-detail" });
  const estado = (ok, txt) => h("li", {}, h("span", { class: `dot ${ok === true ? "ok" : ok === false ? "off" : "warn"}` }), txt);
  const ts = n.tailscale, hs = n.headscale, tsd = n.tsdproxy;
  const lista = h("ul", { class: "net-state" },
    estado(ts.installed && ts.active && ts.backend === "Running", `${t("netTs")}: ${!ts.installed ? t("netNotInstalled") : !ts.active ? t("netNotRunning") : [ts.backend, ts.ip, ts.domain].filter(Boolean).join(" · ")}`),
    estado(hs.active, `${t("netHs")}: ${hs.active ? t("netRunning") : hs.installed ? t("netInstalledOnly") : t("netNotInstalled")}`),
    estado(tsd.active, `${t("netTsd")}: ${tsd.active ? t("netRunning") : tsd.installed ? t("netInstalledOnly") : t("netNotInstalled")}${tsd.authkey || !tsd.installed ? "" : ` · ${t("netNoKey")}`}`));
  // On Tailscale the name is the one the account's tailnet already has (read from the host's client): nothing to type, so the field is locked.
  // Headscale is the opposite: the name is the person's choice.
  const detectado = ((ts.domain || "").replace(/\.ts\.net$/, ""));
  const pastasComuns = () => {
    const caixa = h("div", {}), pre = h("pre", { class: "log", hidden: true });
    const carregar = async () => {
      let lista = [];
      try { lista = (await api("/api/vars")).vars; } catch (e) { return; }
      caixa.replaceChildren(...(lista.length ? lista.map((v) => {
        const campo = h("input", { type: "text", value: v.value || "", spellcheck: "false" });
        const copiar = h("input", { type: "checkbox" });
        const ir = h("button", { type: "button", onclick: async () => {
          ir.disabled = true; pre.hidden = false; pre.textContent = "";
          try {
            const { job } = await api("/api/vars", { name: v.name, value: campo.value.trim(), copy: copiar.checked });
            let next = 0, st;
            do {
              await new Promise((r) => setTimeout(r, 900));
              st = await api(`/api/job/${job}?from=${next}`);
              next = st.next;
              if (st.output) pre.textContent += st.output;
            } while (st.rc === null);
            if (st.rc !== 0) pre.textContent += `\n${t("failed")} (${st.rc}).\n`; else carregar();
          } catch (e) { pre.textContent += e.status === 409 ? t("busy") : String(e.message); }
          ir.disabled = false;
        } }, t("varsApply"));
        return h("div", { class: "field" }, h("strong", {}, v.name), h("small", { class: "muted" }, ` — ${t("varsUsed")}: ${v.apps.join(", ")}`),
          h("div", { class: "row" }, campo, h("label", {}, copiar, ` ${t("varsCopy")}`), ir));
      }) : [h("p", { class: "muted" }, t("varsNone"))]));
    };
    carregar();
    return h("div", { class: "note" }, h("strong", {}, t("varsTitle")), h("p", { class: "muted" }, t("varsDesc")), caixa, pre);
  };
  const importaCompose = () => {
    const pre = h("pre", { class: "log", hidden: true });
    const nome = h("input", { type: "text", spellcheck: "false", maxlength: "30", placeholder: t("impName"), "aria-label": t("impName") });
    const texto = h("textarea", { rows: "10", spellcheck: "false", class: "mono", placeholder: "services:\n  web:\n    image: nginx:1.27\n    ports: [\"8080:80\"]", "aria-label": t("impCompose") });
    const corpo = () => ({ compose: texto.value, name: nome.value.trim() });
    // the image form: it only writes the compose into the box; preview and install are the same as for a pasted file
    const linhas = (el) => el.value.split("\n").map((x) => x.trim()).filter(Boolean);
    const campo = (rot, el) => h("label", { class: "field" }, rot, el);
    const imagem = h("input", { type: "text", spellcheck: "false", placeholder: "nginx:1.27", "aria-label": t("impImage") });
    const portas = h("textarea", { rows: "2", spellcheck: "false", placeholder: "8080:80", "aria-label": t("impPorts") });
    const volumes = h("textarea", { rows: "2", spellcheck: "false", placeholder: "data:/data", "aria-label": t("impVolumes") });
    const vars = h("textarea", { rows: "3", spellcheck: "false", placeholder: "KEY=value", "aria-label": t("impEnv") });
    const reinicio = h("select", { "aria-label": t("impRestart") }, ...["unless-stopped", "always", "on-failure", "no"].map((v) => h("option", { value: v }, v)));
    const mem = h("input", { type: "text", spellcheck: "false", placeholder: "512m", "aria-label": t("impMemory") });
    const cpu = h("input", { type: "text", spellcheck: "false", placeholder: "1.5", "aria-label": t("impCpus") });
    const busca = h("input", { type: "search", spellcheck: "false", placeholder: t("impSearch"), "aria-label": t("impSearch") });
    const achados = h("div", { class: "muted" });
    const procura = h("button", { type: "button", class: "ghost", onclick: async () => {
      procura.disabled = true;
      try {
        const { results } = await api("/api/import/search", { q: busca.value.trim() });
        fill(achados, ...(results.length ? results.map((x) => h("button", { type: "button", class: "ghost", title: x.description,
          onclick: () => { imagem.value = x.name + ":latest"; if (!nome.value) nome.value = x.name.split("/").pop().toLowerCase().replace(/[^a-z0-9-]+/g, "-").slice(0, 30); } },
          `${x.name} ★${x.stars}${x.official ? " ✓" : ""}`)) : [h("span", {}, t("impNone"))]));
      } catch (e) { fill(achados, h("span", {}, String(e.message))); }
      procura.disabled = false;
    } }, t("impSearchGo"));
    const gera = h("button", { type: "button", onclick: async () => {
      gera.disabled = true;
      try {
        const r = await api("/api/import/compose", { image: imagem.value.trim(), ports: linhas(portas), volumes: linhas(volumes), env: linhas(vars),
          restart: reinicio.value, memory: mem.value.trim(), cpus: cpu.value.trim() });
        texto.value = r.compose; pre.hidden = true;
      } catch (e) { pre.hidden = false; pre.textContent = String(e.message); }
      gera.disabled = false;
    } }, t("impMake"));
    const doImagem = h("details", {}, h("summary", {}, t("impFromImage")),
      h("div", { class: "row" }, busca, procura), achados,
      campo(t("impImage"), imagem), campo(t("impPorts"), portas), campo(t("impVolumes"), volumes), campo(t("impEnv"), vars),
      campo(t("impRestart"), reinicio), campo(t("impMemory"), mem), campo(t("impCpus"), cpu), h("div", { class: "row" }, gera));
    const ver = h("button", { type: "button", class: "ghost", onclick: async () => {
      ver.disabled = true; pre.hidden = false; pre.textContent = "";
      try { pre.textContent = (await api("/api/import/preview", corpo())).text; }
      catch (e) { pre.textContent = String(e.message); }
      ver.disabled = false;
    } }, t("impPreview"));
    const ir = h("button", { type: "button", onclick: async () => {
      ir.disabled = true; pre.hidden = false; pre.textContent = "";
      try {
        const { job } = await api("/api/import/install", corpo());
        let next = 0, st;
        do {
          await new Promise((r) => setTimeout(r, 900));
          st = await api(`/api/job/${job}?from=${next}`);
          next = st.next;
          if (st.output) pre.textContent += st.output;
        } while (st.rc === null);
        if (st.rc !== 0) pre.textContent += `\n${t("failed")} (${st.rc}).\n`;
      } catch (e) { pre.textContent += e.status === 409 ? t("busy") : (String(e.message)); }
      ir.disabled = false;
    } }, t("impRun"));
    const runJob = async (url, corpo2) => {
      pre.hidden = false; pre.textContent = "";
      try {
        const { job } = await api(url, corpo2);
        let next = 0, st;
        do {
          await new Promise((r) => setTimeout(r, 900));
          st = await api(`/api/job/${job}?from=${next}`);
          next = st.next;
          if (st.output) pre.textContent += st.output;
        } while (st.rc === null);
        if (st.rc !== 0) pre.textContent += `\n${t("failed")} (${st.rc}).\n`;
      } catch (e) { pre.textContent += e.status === 409 ? t("busy") : String(e.message); }
    };
    const sonda = h("button", { type: "button", class: "ghost", onclick: async () => {
      sonda.disabled = true; await runJob("/api/import/harden", { name: nome.value.trim() }); sonda.disabled = false;
    } }, t("impHarden"));
    return h("div", { class: "note" }, h("strong", {}, t("impTitle")), h("p", { class: "muted" }, t("impDesc")),
      nome, doImagem, texto, h("div", { class: "row" }, ver, ir, sonda), h("small", { class: "muted" }, t("impHardenHint")), pre);
  };
  const arrLigar = () => {
    const pre = h("pre", { class: "log", hidden: true });
    const usuario = h("input", { type: "text", autocomplete: "off", placeholder: t("arrLinkUser"), "aria-label": t("arrLinkUser") });
    const senha = h("input", { type: "password", autocomplete: "new-password", placeholder: t("arrLinkPass"), "aria-label": t("arrLinkPass") });
    const ir = h("button", { type: "button", onclick: async () => {
      ir.disabled = true; pre.hidden = false; pre.textContent = "";
      try {
        const { job } = await api("/api/arr-link", { user: usuario.value.trim(), password: senha.value });
        senha.value = "";
        let next = 0, st;
        do {
          await new Promise((r) => setTimeout(r, 900));
          st = await api(`/api/job/${job}?from=${next}`);
          next = st.next;
          if (st.output) pre.textContent += st.output;
        } while (st.rc === null);
        if (st.rc !== 0) pre.textContent += `\n${t("failed")} (${st.rc}).\n`;
      } catch (e) { pre.textContent += e.status === 409 ? t("busy") : String(e.message); }
      ir.disabled = false;
    } }, t("arrLinkRun"));
    return h("div", { class: "note" }, h("strong", {}, t("arrLink")), h("p", { class: "muted" }, t("arrLinkDesc")),
      h("div", { class: "row" }, usuario, senha, ir), pre);
  };
  const limpaTailnet = () => {
    const pre = h("pre", { class: "log", hidden: true }), estado = h("p", { class: "muted" });
    const token = h("input", { type: "password", autocomplete: "new-password", spellcheck: "false", placeholder: t("tnKey"), "aria-label": t("tnKey") });
    const dias = h("input", { type: "number", class: "tn-days", min: "1", max: "365", step: "1", "aria-label": t("tnDays") });
    const roda = async (corpo) => {
      pre.hidden = false; pre.textContent = "";
      try {
        const { job } = await api("/api/tailnet-clean", corpo);
        let next = 0, st;
        do {
          await new Promise((r) => setTimeout(r, 900));
          st = await api(`/api/job/${job}?from=${next}`);
          next = st.next;
          if (st.output) pre.textContent += st.output;
        } while (st.rc === null);
        if (st.rc !== 0) pre.textContent += `\n${t("failed")} (${st.rc}).\n`;
        return st.rc === 0;
      } catch (e) { pre.textContent += e.status === 409 ? t("busy") : String(e.message); return false; }
    };
    const guardar = h("button", { type: "button", onclick: async () => {
      guardar.disabled = true;
      const valor = token.value.trim(); token.value = "";
      if (await roda({ action: "key", value: valor })) mostra();
      guardar.disabled = false;
    } }, t("tnKeySave"));
    const ver = h("button", { type: "button", class: "ghost", onclick: async () => { ver.disabled = true; await roda({ action: "plan", ...(dias.value ? { days: Number(dias.value) } : {}) }); ver.disabled = false; } }, t("tnPlan"));
    const apagar = h("button", { type: "button", onclick: async () => {
      if (!apagar.dataset.sure) { apagar.dataset.sure = "1"; apagar.textContent = t("tnApplySure"); return; }
      delete apagar.dataset.sure; apagar.textContent = t("tnApply"); apagar.disabled = true;
      await roda({ action: "apply", ...(dias.value ? { days: Number(dias.value) } : {}) });
      apagar.disabled = false;
    } }, t("tnApply"));
    const acoes = h("div", { class: "row" }, dias, ver, apagar);
    const mostra = async () => {
      let c = null;
      try { c = await api("/api/tailnet-clean"); } catch (e) { return; }
      dias.placeholder = `${c.days} ${t("tnDays")}`;
      estado.textContent = c.key ? t("tnKeyHave") : t("tnKeyNone");
      acoes.hidden = !c.key;
    };
    mostra();
    return h("div", { class: "note" }, h("strong", {}, t("tnClean")), h("p", { class: "muted" }, t("tnCleanDesc")), estado,
      h("div", { class: "row" }, token, guardar), acoes, pre);
  };
  const desenha = () => {
    const travado = modo === "tailscale" && !!detectado;
    nome.readOnly = travado; nome.classList.toggle("locked", travado);
    if (travado) nome.value = detectado;
    // The one-time sudo (`tailscale set --operator`) is only for the panel to sign the host in or change its network. A host already up on
    // the network it is chosen for needs nothing: reading its state works for any user.
    const jaNoar = modo === n.mode && ts.installed && ts.active && ts.backend === "Running";
    const faltaHost = modo !== "local" && !jaNoar && (!ts.installed || !ts.active || !ts.operator);
    const cmds = !ts.installed ? n.commands.install : !ts.active ? n.commands.service : n.commands.operator;
    fill(detalhe, h("p", { class: "muted" }, t("netDesc")[modo]),
      modo === "headscale" ? h("label", { class: "field" }, `${t("netServer")}`, url, h("small", { class: "muted" }, t("netServerHint"))) : null,
      modo !== "local" ? h("label", { class: "field" }, t("netTailnet"), nome, h("small", { class: "muted" }, t("netTailnetHint"))) : null,
      faltaHost ? h("div", { class: "note" }, h("strong", {}, t("netNeed")), h("pre", {}, cmds.join("\n")),
        !ts.installed ? h("div", { class: "row" }, h("button", { type: "button", onclick: () => {
          S.termPreload = n.commands.install[0].split("   #")[0]; S.logTab = "console"; S.logMounted = null; setView("logs"); } }, t("netInstallTs")),
          h("small", { class: "muted" }, t("netInstallTsHint"))) : null) : null,
      importaCompose(), arrLigar(), modo === "tailscale" ? limpaTailnet() : null, pastasComuns());
  };
  const botoes = ["local", "tailscale", "headscale"].map((m) => {
    const b = h("button", { type: "button", "aria-pressed": String(modo === m), onclick: () => {
      modo = m; for (const x of botoes) x.setAttribute("aria-pressed", String(x === b)); desenha(); if (aoMudar) aoMudar(modo); } }, t("netModes")[m]);
    return b;
  });
  const mudou = () => modo !== n.mode || (modo !== "local" && (nome.value.trim() !== (n.tailnet || "") || (modo === "headscale" && url.value.trim() !== (n.server_url || ""))));
  const aplicar = async (pre) => {
    if (modo !== "local") pre.textContent += `${t("netNowTs")}\n`;
    try {
      const { job } = await api("/api/network", { mode: modo, tailnet: nome.value.trim(), server_url: url.value.trim() });
      let next = 0, st;
      do {
        await new Promise((r) => setTimeout(r, 900));
        st = await api(`/api/job/${job}?from=${next}`);
        next = st.next;
        if (st.output) pre.textContent += st.output;
      } while (st.rc === null);
      pre.textContent += `\n${st.rc === 0 ? t("netDone") : `${t("failed")} (${st.rc}).`}\n`;
      return st.rc === 0;
    } catch (e) { pre.textContent += e.status === 409 ? t("busy") : String(e.message); return false; }
  };
  desenha();
  return { modo: () => modo, mudou, aplicar,
    el: h("div", {}, h("div", { class: "seg", role: "group", "aria-label": t("netTitle") }, ...botoes), detalhe, h("p", { class: "lead-sm" }, t("netState")), lista, aviso) };
}

async function saveUi(mudanca, aviso) {
  applyUi({ ...S.ui, ...mudanca });                   // at once: what you pick is what you see
  try { applyUi(await api("/api/ui", mudanca)); if (aviso) aviso.textContent = t("apSaved"); }
  catch (e) { if (aviso) aviso.textContent = String(e.message); }
}

async function appearanceSection() {
  if (!S.ui) await loadUi();
  if (!S.ui) return null;
  const u = S.ui, aviso = h("p", { class: "muted" });
  const segmento = (chave, rotulos) => {
    const botoesSeg = Object.keys(rotulos).map((v) => {
      const b = h("button", { type: "button", "aria-pressed": String(u[chave] === v),
        onclick: async () => { for (const x of botoesSeg) x.setAttribute("aria-pressed", String(x === b)); await saveUi({ [chave]: v }, aviso); } }, rotulos[v]);
      return b;
    });
    return h("div", { class: "seg", role: "group" }, ...botoesSeg);
  };
  const cores = Object.keys(ACCENT_SWATCH).map((k) => {
    const b = h("button", { type: "button", class: "swatch", title: t("apAccents")[k], "aria-label": t("apAccents")[k], "aria-pressed": String(u.accent === k),
      onclick: async () => { for (const x of cores) x.setAttribute("aria-pressed", String(x === b)); await saveUi({ accent: k }, aviso); } });
    b.setAttribute("data-k", k); b.style.background = ACCENT_SWATCH[k];
    return b;
  });
  setTimeout(repaintSwatches, 0);
  const arquivo = h("input", { type: "file", accept: "image/png,image/jpeg,image/webp", "aria-label": t("apBgPick") });
  arquivo.addEventListener("change", async () => {
    const f = arquivo.files && arquivo.files[0];
    if (!f) return;
    try {
      const r = await fetch("/api/ui/background", { method: "POST", body: f, headers: { "X-QH-Store": "1", "Content-Type": "application/octet-stream" } });
      const d = await r.json();
      if (!r.ok) throw new Error(d.error);
      applyUi(d); aviso.textContent = t("apSaved"); renderSettings();
    } catch (e) { aviso.textContent = String(e.message); }
  });
  const deslize = (chave, max) => {
    const el = h("input", { type: "range", min: 0, max, step: 1, value: u[chave] });
    el.value = String(u[chave]);
    el.addEventListener("input", () => applyUi({ ...S.ui, [chave]: Number(el.value) }));
    el.addEventListener("change", () => saveUi({ [chave]: Number(el.value) }, aviso));
    return el;
  };
  return h("section", {}, h("h3", {}, t("appearance")),
    h("div", { class: "ap-grid" },
      h("label", {}, t("apTheme"), segmento("theme", t("apThemes"))),
      h("label", {}, t("apCard"), segmento("card", t("apCards"))),
      h("label", {}, t("apDensity"), segmento("density", t("apDensities"))),
      h("label", {}, t("apIconSize"), segmento("icon_size", t("apIconSizes"))),
      h("label", {}, t("apDepth"), segmento("depth", t("apDepths")))),
    h("p", { class: "lead-sm" }, t("apAccent")), h("div", { class: "swatches" }, ...cores),
    h("p", { class: "lead-sm" }, t("apBg")),
    h("div", { class: "row" }, arquivo,
      u.background ? h("button", { type: "button", class: "ghost", onclick: async () => {
        const r = await fetch("/api/ui/background", { method: "POST", body: "", headers: { "X-QH-Store": "1" } });
        applyUi(await r.json()); renderSettings(); } }, t("apBgRemove")) : null),
    h("p", { class: "help" }, t("apBgHint")),
    u.background ? h("div", { class: "ap-grid" }, h("label", {}, t("apBgBlur"), deslize("bg_blur", 20)), h("label", {}, t("apBgDim"), deslize("bg_dim", 80))) : null,
    aviso);
}

__chunk("settings");
