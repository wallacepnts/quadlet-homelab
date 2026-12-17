"use strict";


async function showNotes(a) {
  section(h("p", { class: "muted" }, t("checking")));
  const blocos = [h("h3", {}, t("notesFrom"))];
  for (const u of behind(a)) {
    try {
      const n = await api(`/api/notes?unit=${encodeURIComponent(u.unit)}`);
      if (behind(a).length > 1) blocos.push(h("h4", {}, u.unit));
      if (!n.releases.length) blocos.push(h("p", { class: "muted" }, n.reason || t("noNotes")));
      n.releases.forEach((r, i) => blocos.push(
        h("details", { open: i === 0 },
          h("summary", {}, `${r.tag}${r.name && r.name !== r.tag ? ` — ${r.name}` : ""}  ·  ${r.date}`),
          h("div", { class: "md" }, r.body ? md(r.body) : "—"),
          r.url && h("a", { href: r.url, target: "_blank", rel: "noopener noreferrer" }, `${t("onGithub")} ↗`))));
    } catch (e) { blocos.push(h("p", { class: "note" }, String(e.message))); }
  }
  section(...blocos);
}

// A unit the repository changed after the install counts as an update; this says what changed, before it is applied.
async function showDrift(a, unidades) {
  $("p-drift-title").textContent = t("driftTitle")(unidades.map((u) => u.unit).join(", "));
  $("p-drift-hint").textContent = t("driftHint");
  const partes = [];
  for (const u of unidades) {
    try {
      const d = await api(`/api/drift?unit=${encodeURIComponent(u.unit)}`);
      if (a.id !== S.current) return;                           // the person went elsewhere meanwhile
      if (unidades.length > 1) partes.push(h("b", {}, u.unit), "\n");
      for (const linha of (d.diff || t("driftNone")).split("\n"))
        partes.push(h("span", { class: linha.startsWith("+") && !linha.startsWith("+++") ? "add" : linha.startsWith("-") && !linha.startsWith("---") ? "del" : "ctx" }, `${linha}\n`));
    } catch (e) { partes.push(String(e.message), "\n"); }
  }
  fill($("p-drift-diff"), ...partes);
}

async function showCustom(a, unit, pre = false, inst = null, estado = null, soExportar = false) {
  // A new instance's container name is the main unit's: what the install mode picks (Toolbx: toolbx-<system>-<name>) changes its prefix.
  if (inst && inst.nome && a.main_unit && a.main_unit.endsWith(`-${inst.nome}`)) inst.prefixo = a.main_unit.slice(0, a.main_unit.length - inst.nome.length);
  const todas = pre ? a.units : a.units.filter((u) => u.installed);
  const principal = a.units.find((u) => u.unit === a.main_unit) || mainUnit(a);
  // The app itself first, then its helpers (database, cache, workers) in their own tabs.
  const unidades = [...todas].sort((x, y) => (y === principal) - (x === principal));
  unit = unit || (principal && unidades.includes(principal) ? principal : unidades[0]).unit;
  const aparencia = formAparencia(a);
  // What the install cannot go on without (a password the app asks for, a variable with no default): at the top of the sheet, marked as required,
  // and Install waits until it is filled in. Not for an instance (it has none of its own).
  const donos = pre && !inst ? needs(a) : [];
  const obrig = pre && !inst ? [...donos.flatMap((x) => { const c = asksFields(x); return c.length ? [h("h4", {}, t("requiredOf")(x.name)), ...c] : []; }), ...asksFields(a)] : [];
  // The install mode the app offers (app.json "options"): at the top of General, and choosing another redraws the containers it switches on.
  const escolhas = Object.fromEntries((a.options || []).map((o) => [o.key, (S.opcoes[a.id] || {})[o.key] || o.chosen]));
  const perguntas = pre && !inst ? (a.choices || []).map((c) => {
    const chave = `${c.unit || ""}|${c.key}`, sel = h("select", { "aria-label": choiceText(c.question) }, ...c.options.map((o) => h("option", { value: o.value }, o.label || o.value)));
    sel.value = (S.respostas[a.id] || {})[chave] || c.options[0].value;
    sel.addEventListener("change", () => { (S.respostas[a.id] = S.respostas[a.id] || {})[chave] = sel.value; mostra(); });
    const v = a.variants && a.variants.choice === c.key;
    const nota = h("p", { class: "cust-note" });
    const mostra = () => { const x = v && a.variants.values[sel.value]; nota.textContent = x ? t("variantNote")(x.title, `${a.id}-${x.name}`) : ""; };
    mostra();
    return [h("label", { class: "field" }, choiceText(c.question), sel), ...(a.own_iso && v ? [campoIso(a, sel)] : []), nota];
  }).flat() : [];
  const opcoesVivas = a.options_locked ? [] : a.options || [];
  const trocarOpcao = async (o, valor, volta) => {
    const novas = { ...escolhas, [o.key]: valor };
    const guardado = { look: aparencia.exportar(), units: Object.fromEntries(formas.map((f) => [chaveDe(f), f.config()])) };
    try {
      const r = await api(`/api/catalog-option?app=${encodeURIComponent(a.id)}&lang=${S.lang}&${Object.entries(novas).map(([k, v]) => `option=${encodeURIComponent(`${k}=${v}`)}`).join("&")}`);
      S.opcoes[a.id] = novas;
      await showCustom(r.app, null, true, inst, guardado);
    } catch (e) { toast(String(e.message)); volta(); }
  };
  // A grouped yes/no option is a checkbox under the group's title; the rest are lists.
  const comoCaixa = (o) => o.group && o.values.length === 2;
  const campoDe = (o) => {
    if (comoCaixa(o)) {
      const ligado = o.values.find((v) => v.value !== o.default) || o.values[1];
      const cx = h("input", { type: "checkbox", checked: escolhas[o.key] === ligado.value });
      const outro = o.values.find((v) => v !== ligado);
      cx.addEventListener("change", () => trocarOpcao(o, cx.checked ? ligado.value : outro.value, () => { cx.checked = !cx.checked; }));
      return h("label", { class: "check opt-check" }, cx, h("span", {}, h("strong", {}, askText(o.question)), h("small", { class: "muted" }, askText(ligado.label))));
    }
    const sel = h("select", { "aria-label": askText(o.question) }, ...o.values.map((v) => h("option", { value: v.value, selected: v.value === escolhas[o.key] }, askText(v.label))));
    sel.value = escolhas[o.key];
    sel.addEventListener("change", () => trocarOpcao(o, sel.value, () => { sel.value = escolhas[o.key]; }));
    return h("label", { class: "field" }, askText(o.question), sel);
  };
  const soltas = opcoesVivas.filter((o) => !comoCaixa(o)), caixas = opcoesVivas.filter(comoCaixa);
  const modo = pre && (opcoesVivas.length || (a.options || []).length && !a.options_locked || perguntas.length) ? h("div", { class: "cust-group install-mode" }, h("h4", {}, t("installMode")),
    ...perguntas, ...soltas.map(campoDe),
    ...(soltas.length ? [callout("info", t("installModeHint"))] : [])) : null;
  const conteudo = pre && caixas.length ? h("div", { class: "cust-group install-content" }, h("h4", {}, askText(caixas[0].group)), ...caixas.map(campoDe)) : null;
  // How this app is reached, when it has a page to reach: the same choice as on the installed app's panel.
  const acessoSel = pre && (a.web || []).length ? h("select", { "aria-label": t("access") },
    h("option", { value: "" }, t("followRule")(t("modes")[S.rule] || S.rule)),
    ...["local", "tailnet", "both"].map((m) => h("option", { value: m }, t("modes")[m] + (m === "local" && a.requires_https ? ` ⚠ ${t("httpsNeeded")}` : "")))) : null;
  if (acessoSel) acessoSel.value = S.preAccess[a.id] || "";
  const acesso = acessoSel ? h("div", { class: "cust-group install-access" }, h("h4", {}, t("access")),
    h("label", { class: "field" }, t("access"), acessoSel), h("p", { class: "cust-note" }, t("accessInstallHint"))) : null;
  if (acessoSel) acessoSel.addEventListener("change", () => { if (acessoSel.value) S.preAccess[a.id] = acessoSel.value; else delete S.preAccess[a.id]; });
  const partes = [modo, conteudo, acesso].filter(Boolean);
  const modoTudo = partes.length > 1 ? h("div", {}, ...partes) : partes[0] || null;
  const chaveDe = (f) => (principal && f.unit === principal.unit ? "main" : f.unit.startsWith(`${a.id}-`) ? f.unit.slice(a.id.length + 1) : f.unit);
  const formas = [];
  try { for (const u of unidades) formas.push(await formDaUnidade(a, u, pre, u === principal ? aparencia : null, u === principal ? obrig : null, u === principal ? inst : null, u === principal ? modoTudo : null)); }
  catch (e) { return section(h("p", { class: "note" }, String(e.message))); }
  if (estado) {
    aparencia.importar(estado.look);
    for (const f of formas) { const c = estado.units[chaveDe(f)]; if (c) f.importar(c); }
  }
  let ativa = formas.find((f) => f.unit === unit) || formas[0];
  const corpo = $("c-body"), abas = $("c-tabs");
  $("c-title").textContent = pre ? `${t("install")} ${a.name}` : `${t("customize")} · ${a.name}`;

  // Export and import: the choices of the sheet as a file (never the secrets typed under Required), and back.
  const baseId = inst ? inst.base.id : a.id;
  const chave = chaveDe;
  const exportar = () => {
    // What was written by hand goes too: the `.container` kept as the person's own, and the drop-in lines, per unit (only when they differ from the repository's).
    const proprio = {};
    for (const f of formas) {
      const x = {};
      if (f.raw && f.raw.difere()) x.container = f.raw.value();
      if (f.drop && f.drop.difere()) x.dropin = f.drop.value();
      if (Object.keys(x).length) proprio[chave(f)] = x;
    }
    const dados = { qh_custom: 1, app: baseId, name: a.name_default || a.name, look: aparencia.exportar(), units: Object.fromEntries(formas.map((f) => [chave(f), f.config()])),
      ...(Object.keys(proprio).length ? { own: proprio } : {}) };
    baixar(`${baseId}-${t("expFile")}.json`, JSON.stringify(dados, null, 2));
    toast(t("expDone"));
  };
  const arquivo = h("input", { type: "file", accept: "application/json,.json", hidden: true, "aria-hidden": "true", tabindex: "-1" });
  arquivo.addEventListener("change", async () => {
    const f = arquivo.files && arquivo.files[0];
    if (!f) return;
    if (f.size > 262144) return toast(t("impBad"));
    let dados;
    try { dados = JSON.parse(await f.text()); } catch (e) { return toast(t("impBad")); }
    if (!dados || dados.qh_custom !== 1 || !dados.units || typeof dados.units !== "object") return toast(t("impBad"));
    if (dados.app !== baseId) return toast(t("impWrongApp")(dados.app, baseId));
    const ignorados = []; let n = 0;
    aparencia.importar(dados.look);
    for (const fo of formas) { const c = dados.units[chave(fo)]; if (c) { ignorados.push(...fo.importar(c)); n++; } }
    for (const k of Object.keys(dados.units)) if (!formas.some((fo) => chave(fo) === k)) ignorados.push(`${t("expUnit")} ${k}`);
    // the hand-written parts come into the editors of the sheet, to be checked there like anything typed
    for (const [k, x] of Object.entries(dados.own && typeof dados.own === "object" ? dados.own : {})) {
      const fo = formas.find((q) => chave(q) === k);
      if (!fo || !x || typeof x !== "object") { ignorados.push(`${t("expUnit")} ${k}`); continue; }
      if (typeof x.container === "string" && fo.raw) fo.raw.colocar(x.container);
      if (typeof x.dropin === "string" && fo.drop) fo.drop.colocar(x.dropin);
    }
    atualiza();
    toast(ignorados.length ? t("impPartial")(n, ignorados.join(", ")) : t("impOk")(n));
    try { arquivo.value = ""; } catch (e) { /* the same file can be chosen again */ }
  });
  // The count of changes, a way back to the original, and the main button (Install waits for what is required).
  const cont = h("span", { class: "cust-count", role: "status" });
  const restaurarTudo = h("button", { type: "button", class: "link foot-link", onclick: () => { formas.forEach((f) => f.restaurarTudo()); atualiza(); } }, formas.length > 1 ? t("restoreEvery") : t("restoreAll"));
  const restaurarEste = h("button", { type: "button", class: "link foot-link", onclick: () => { ativa.restaurarTudo(); atualiza(); } }, t("restoreThis"));
  const principalBtn = h("button", { type: "button", onclick: () => (pre ? confirmarInstalacao() : aplicar()) }, pre ? t("install") : t("saveApply"));
  const salvarBtn = pre ? null : h("button", { type: "button", class: "ghost", title: t("saveOnlyHint"), onclick: () => aplicar(true) }, t("saveOnly"));
  function atualiza() {
    const n = formas.reduce((s, f) => s + f.mudancas().length, 0), falta = formas.some((f) => f.faltam().length);
    const por = formas.map((f) => [rotuloUnid(f), f.mudancas().length]).filter(([, k]) => k);
    cont.textContent = n ? (formas.length > 1 ? `${t("changesCount")(n)} (${por.map(([r, k]) => `${r} ${k}`).join(" · ")})` : t("changesCount")(n)) : "";
    restaurarTudo.hidden = !n;
    restaurarEste.hidden = formas.length < 2 || !ativa || !ativa.mudancas().length;
    if (typeof pintaChips === "function" && chipsUnid) pintaChips();
    principalBtn.disabled = !!(pre && falta);
    principalBtn.title = pre && falta ? t("fillRequired") : "";
  }
  // "See what will be written": a quiet link; the preview opens in the sheet, under the fields, and the link closes it again.
  const verEscrito = h("button", { type: "button", class: "link foot-link", onclick: async () => {
    if (!ativa.saida.hidden) { ativa.saida.hidden = true; } else { await ativa.previa(); ativa.saida.scrollIntoView && ativa.saida.scrollIntoView({ block: "nearest" }); }
    rotuloVer();
  } });
  const rotuloVer = () => { verEscrito.textContent = ativa && !ativa.saida.hidden ? t("previewHide") : t("previewBtn"); };
  // The containers: one chip each, "App" or the role and the name ("Database · postgres"), a dot when something in it changed (or is wrong).
  const nomeCurto = (x) => (x.unit.startsWith(`${a.id}-`) ? x.unit.slice(a.id.length + 1) : x.unit);
  const rotuloUnid = (x) => (x.unit === (principal && principal.unit) ? t("roleApp") : (() => { const p = papelDe(x.unit, (x.d && (x.d.image_override || "")) || ""); return p ? t(`role_${p}`) : t("roleHelper"); })());
  // A helper container is named by the program it runs ("PostgreSQL", "Redis"), short and telling; the role is in the tooltip. A program not on the
  // list falls back to the role ("Database" when it is the only one) or the role and the short name; two of the same program keep the short name.
  const ehApp = (x) => x.unit === (principal && principal.unit);
  const imagemDe = (x) => (x.d && x.d.image_override) || (a.units.find((u) => u.unit === x.unit) || {}).image || "";
  const papelUnid = (x) => (ehApp(x) ? null : papelDe(x.unit, imagemDe(x)));
  const motores = formas.map((x) => (ehApp(x) ? null : motorDe(imagemDe(x).replace(/@sha256:.*/, "").replace(/:[^/]*$/, ""), x.unit)));
  const bancos = formas.filter((x) => papelUnid(x) === "db").length;
  // The name the app gives the container itself (app.json units.<unit>.title), in the language of the panel.
  const tituloDe = (x) => { const tt = (a.units.find((u) => u.unit === x.unit) || {}).title; return tt ? (typeof tt === "string" ? tt : tt[S.lang] || tt.en || "") : ""; };
  // With no program and no title, the container is named by what its unit says, in words ("doory-api-2h" of the instance "2h" → "Api"), not by "Auxiliar".
  const nomeLegivel = (x) => { let n = nomeCurto(x); const sufixo = a.instance_of ? a.id.slice(a.instance_of.length) : ""; if (sufixo && n.endsWith(sufixo)) n = n.slice(0, -sufixo.length); n = n.replace(new RegExp(`^${(a.instance_of || a.id).replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}-`), ""); return n.replace(/[-_]+/g, " ").replace(/^\p{L}/u, (c) => c.toUpperCase()); };
  const nomeDeUnid = (x, i) => {
    if (ehApp(x)) return t("roleApp");
    if (tituloDe(x)) return tituloDe(x);
    if (motores[i]) return motores.filter((m) => m === motores[i]).length > 1 ? `${motores[i]} · ${nomeCurto(x)}` : motores[i];
    return papelUnid(x) === "db" && bancos === 1 ? t("role_db") : nomeLegivel(x);
  };
  const chipsUnid = formas.map((x, i) => h("button", { type: "button", role: "tab", onclick: () => mostrar(x),
    title: ehApp(x) ? "" : `${papelUnid(x) ? t(`role_${papelUnid(x)}`) : t("roleHelper")} · ${nomeCurto(x)}${imagemDe(x) ? ` · ${imagemDe(x).replace(/@sha256:.*/, "")}` : ""}` }, nomeDeUnid(x, i)));
  const pintaChips = () => formas.forEach((x, i) => {
    chipsUnid[i].setAttribute("aria-selected", String(x === ativa));
    chipsUnid[i].classList.toggle("changed", x.mudancas().length > 0);
    chipsUnid[i].classList.toggle("bad", x.temErro());
  });
  const mostrar = (f) => {
    ativa = f;
    rotuloVer();
    fill(abas, h("span", { class: "units-label" }, t("unitsLabel")), ...chipsUnid);
    pintaChips();
    atualiza();
    abas.hidden = formas.length < 2;
    fill(corpo, inst ? inst.linha : null, pre ? h("p", { class: "cust-note" }, t("preIntro")) : h("p", { class: "cust-note" }, t("custIntro")), f.el);
  };

  // Every unit with a change is checked first; the first with an error is brought forward and nothing goes on.
  const conferir = async () => {
    for (const f of formas) {
      const r = await f.previa();
      if (r.errors.length) { mostrar(f); return null; }
      f.r = r;
    }
    return formas.filter((f) => f.r.changed);
  };
  const confirmarInstalacao = async () => {      // not `instalar`: that name is the global one this ends in (instalar(id, values))
    if (a.variants && !inst) {
      // The system is chosen in the form (windows-11, windows-xp…), so the app the look belongs to does not exist yet: it goes with the install.
      const { icon, ...visual } = aparencia.exportar();
      const mudou = Object.entries(visual).some(([k, v]) => k !== "webui" && v) || Object.values(visual.webui || {}).some((w) => Object.values(w).some(Boolean));
      if (mudou) S.preLook[a.id] = visual; else delete S.preLook[a.id];
    } else {
      try { await aparencia.salvar(); } catch (e) { mostrar(formas.find((f) => f.unit === (principal && principal.unit)) || formas[0]); return; }
    }
    const mudadas = await conferir();
    if (!mudadas) return;
    if (mudadas.length && formas.some((f) => f.raw.difere() && mudadas.includes(f))) {   // both at once: the code wins
      const f = formas.find((x) => x.raw.difere() && mudadas.includes(x));
      mostrar(f); f.raw.open();
      fill(f.el.querySelector(".raw-sec .cust-out") || f.el, h("p", { class: "note" }, t("rawFormOff")));
    }
    // A unit rewritten whole is reviewed first; its form is not applied (the code is the change).
    const proprias = {};
    let precisaAck = false;
    for (const f of formas) {
      if (!f.raw.difere()) continue;
      const rv = await f.raw.revisar();
      if (rv.errors.length) { mostrar(f); f.raw.open(); return; }
      if (rv.warnings.length && !f.raw.ack()) { precisaAck = true; mostrar(f); f.raw.open(); }
      proprias[f.unit] = f.raw.value();
    }
    if (precisaAck) return;
    const proprios = {};
    for (const f of formas) {
      if (!f.drop.difere()) continue;
      const rv = await f.drop.revisar();
      if (rv.errors.length) { mostrar(f); f.drop.open(); return; }
      if (rv.warnings.length && !f.drop.ack()) { mostrar(f); f.drop.open(); return; }
      proprios[f.unit] = f.drop.value();
    }
    if (Object.keys(proprios).length) { S.preDrop[a.id] = proprios; S.preDropAck[a.id] = true; } else { delete S.preDrop[a.id]; delete S.preDropAck[a.id]; }
    S.preCustom[a.id] = {};
    for (const f of mudadas) if (!(f.unit in proprias)) S.preCustom[a.id][f.unit] = f.config();
    if (!Object.keys(S.preCustom[a.id]).length) delete S.preCustom[a.id];
    if (Object.keys(proprias).length) { S.preUnit[a.id] = proprias; S.preUnitAck[a.id] = true; } else { delete S.preUnit[a.id]; delete S.preUnitAck[a.id]; }
    if (inst) {
      const custom = S.preCustom[a.id] || null, unidades = S.preUnit[a.id] || null, ack = !!S.preUnitAck[a.id], linhas = S.preDrop[a.id] || null;
      inst.manter = true;
      $("custom").close();
      const acessoInst = S.preAccess[a.id] || null;
      await installFlow(inst.base, () => api("/api/run", { app: inst.base.id, action: "install", instance: inst.nome,
        ...(acessoInst ? { access: acessoInst } : {}),
        ...(Object.keys(escolhas).length ? { options: { ...escolhas } } : {}),
        ...(custom ? { custom } : {}), ...(unidades ? { custom_units: unidades, ack } : {}), ...(linhas ? { custom_dropins: linhas, ack_dropin: true } : {}) }), {});
      delete S.preCustom[a.id]; delete S.preUnit[a.id]; delete S.preUnitAck[a.id]; delete S.preDrop[a.id]; delete S.preDropAck[a.id]; delete S.preAccess[a.id];
      return;
    }
    const valores = { secrets: {}, vars: {}, options: { ...escolhas } };
    if (Object.keys(escolhas).length) S.opcoes[a.id] = { ...escolhas };
    for (const x of obrig) {
      if (x.dataset && x.dataset.secret && x.value) valores.secrets[x.dataset.secret] = x.value;
      else if (x.dataset && x.dataset.var && x.value) valores.vars[x.dataset.var] = x.value;
    }
    $("custom").close();
    if ($("panel").open) { await plan("install"); preencherForm(valores); } else await instalar(a.id, valores);
  };
  const aplicar = async (adiar = false) => {
    // A unit whose code was edited is saved as the person's own first (reviewed, and the warnings acknowledged).
    const editadas = formas.filter((f) => f.raw.editado());
    for (const f of editadas) {
      const rv = await f.raw.revisar();
      if (rv.errors.length || (rv.warnings.length && !f.raw.ack())) { mostrar(f); f.raw.open(); return; }
    }
    const linhasEditadas = formas.filter((f) => f.drop.difere());
    for (const f of linhasEditadas) {
      const rv = await f.drop.revisar();
      if (rv.errors.length || (rv.warnings.length && !f.drop.ack())) { mostrar(f); f.drop.open(); return; }
    }
    let olhou = false;
    try { olhou = await aparencia.salvar(); } catch (e) { mostrar(formas.find((f) => f.unit === (principal && principal.unit)) || formas[0]); return; }
    const mudadas = editadas.length ? [] : await conferir();
    if (!mudadas) return;
    if (!mudadas.length && !editadas.length && !linhasEditadas.length) { if (olhou) { $("custom").close(); await load(); } return; }
    $("custom").close();
    // A whole .container is written by qh with its own restart, so it cannot wait: then everything applies.
    const adia = adiar === true && !editadas.length;
    for (const f of editadas)
      await follow(() => api("/api/custom/unit-save", { unit: f.unit, text: f.raw.value(), ack: f.raw.ack() }));
    for (const f of mudadas) await follow(() => api("/api/custom/apply", { unit: f.unit, config: f.config(), ...(adia ? { defer: true } : {}) }));
    for (const f of linhasEditadas) await follow(() => api("/api/custom/dropin-save", { unit: f.unit, text: f.drop.value(), ack: f.drop.ack(), ...(adia ? { defer: true } : {}) }));
  };
  const reverter = async () => {
    $("custom").close();
    await follow(() => api("/api/custom/reset", { unit: ativa.unit }));
  };
  const descartar = () => {
    delete S.preCustom[a.id];
    delete S.preUnit[a.id];
    delete S.preUnitAck[a.id];
    delete S.preDrop[a.id]; delete S.preDropAck[a.id]; delete S.preAccess[a.id];
    $("custom").close();
    showCustom(a, ativa.unit, true);
  };

  fill($("c-foot"),
    verEscrito,
    h("button", { type: "button", class: "link foot-link", title: t("expHint"), onclick: exportar }, t("expBtn")),
    h("button", { type: "button", class: "link foot-link", title: t("impHint"), onclick: () => arquivo.click && arquivo.click() }, t("impBtn")),
    arquivo,
    pre && (S.preCustom[a.id] || S.preUnit[a.id] || S.preDrop[a.id] || S.preAccess[a.id]) ? h("button", { type: "button", class: "danger", onclick: descartar }, t("preDiscard")) : null,
    !pre && formas.some((f) => f.d.pending) ? h("button", { type: "button", class: "link foot-link", onclick: async () => {
      const f = formas.find((x) => x.d.pending); $("custom").close(); await follow(() => api("/api/custom/commit", { unit: f.unit })); } }, t("pendingApply")) : null,
    !pre && formas.some((f) => f.d.pending) ? h("button", { type: "button", class: "link foot-link", onclick: async () => {
      const f = formas.find((x) => x.d.pending); $("custom").close(); await follow(() => api("/api/custom/discard", { unit: f.unit })); } }, t("pendingDiscard")) : null,
    !pre && formas.some((f) => f.d.override) ? h("button", { type: "button", class: "danger", onclick: reverter }, t("revertBtn")) : null,
    !pre && formas.some((f) => f.d.custom_unit) ? h("button", { type: "button", class: "danger", title: t("rawUnitReset"), onclick: async () => {
      const f = formas.find((x) => x.d.custom_unit && x.unit === ativa.unit) || formas.find((x) => x.d.custom_unit);
      $("custom").close();
      await follow(() => api("/api/custom/unit-reset", { unit: f.unit }));
    } }, t("rawRestore")) : null,
    cont, restaurarEste, restaurarTudo,
    h("span", { class: "grow" }),
    h("button", { type: "button", class: "ghost", onclick: () => $("custom").close() }, t("cancel")),
    salvarBtn, principalBtn);
  formas.forEach((f) => { f.aoMudar = atualiza; });
  atualiza();
  $("custom").onkeydown = (ev) => { if ((ev.ctrlKey || ev.metaKey) && ev.key === "Enter" && !principalBtn.disabled) { ev.preventDefault(); principalBtn.click(); } };
  mostrar(ativa);
  if (soExportar) { exportar(); return; }           // the file of an installed app straight from Settings, without the sheet
  if (!$("custom").open) $("custom").showModal();
}

async function showEnv(a) {
  try {
    const { files } = await api(`/api/env?app=${encodeURIComponent(a.id)}`);
    if (!files.length) return section(h("p", { class: "muted" }, t("noEnv")));
    const linhas = [];
    for (const f of files) {
      const campos = f.entries.map((e, i) => {
        const id = `e-${f.file}-${i}`;
        const caixa = h("input", { type: "checkbox", id: `${id}-on`, checked: e.active, "aria-label": t("active") });
        const { el: valor, read } = envInput(e, id);
        caixa.onchange = () => { valor.disabled = !caixa.checked; };
        return { e, caixa, valor, read, linha: h("div", { class: "env-row" },
          caixa, h("label", { for: id }, e.key), valor,
          e.type && e.type !== "text" ? h("span", { class: "muted env-type" }, t("envType")[e.type] || e.type) : null,
          envHelp(e) && h("button", { type: "button", class: "env-q", title: t("envWhat"), "aria-label": `${t("envWhat")}: ${e.key}`, "aria-expanded": "false",
            onclick: (ev) => alternaAjuda(ev.currentTarget.parentNode.querySelector(".help"), ev.currentTarget) }, "?"),
          envHelp(e) && h("p", { class: "help", hidden: true }, plain(envHelp(e)))) };
      });
      linhas.push(h("h4", {}, f.file), ...campos.map((c) => c.linha));
      f.campos = campos;
    }
    // The same files as text: one box for each, loaded when the person asks for it.
    const caixaTexto = h("div", { class: "env-text", hidden: true });
    const editores = [];
    let emTexto = false;
    const alterna = h("button", { type: "button", class: "ghost" }, t("envAsText"));
    const blocoLinhas = h("div", { class: "env-rows" }, ...linhas);
    alterna.onclick = async () => {
      emTexto = !emTexto;
      if (emTexto && !editores.length) {
        try {
          for (const f of files) {
            const { text } = await api(`/api/env/raw?app=${encodeURIComponent(a.id)}&file=${encodeURIComponent(f.file)}`);
            const ed = editorComNumeros(text);
            editores.push({ file: f.file, ...ed });
            caixaTexto.append(h("h4", {}, f.file), ed.el);
          }
          caixaTexto.append(callout("info", t("envTextHint")));
        } catch (e) { emTexto = false; toast(String(e.message)); return; }
      }
      blocoLinhas.hidden = emTexto; caixaTexto.hidden = !emTexto;
      alterna.textContent = emTexto ? t("envAsForm") : t("envAsText");
    };
    const form = h("form", { class: "env" }, h("h3", {}, t("configure")),
      h("p", { class: "help" }, `${t("envHint")} ${t("envNote")}`), h("div", { class: "row" }, alterna), blocoLinhas, caixaTexto,
      h("div", { class: "row" }, h("button", { type: "submit" }, t("envSave"))));
    form.onsubmit = async (ev) => {
      ev.preventDefault();
      if (emTexto) {
        for (const ed of editores) {
          if (ed.area.value === ed.valor0) continue;
          $("p-section").hidden = true;
          await follow(() => api("/api/env/raw/save", { app: a.id, file: ed.file, text: ed.area.value }));
        }
        return;
      }
      for (const f of files) {
        const mudar = {}, off = [];
        for (const { e, caixa, read } of f.campos) {
          const novo = read();
          if (caixa.checked && (!e.active || (e.type === "bool" ? novo.toLowerCase() !== unquote(e.value).toLowerCase() : novo !== e.value))) mudar[e.key] = novo;
          else if (!caixa.checked && e.active) off.push(e.key);
        }
        if (!Object.keys(mudar).length && !off.length) continue;
        $("p-section").hidden = true;
        await follow(() => api("/api/env/save", { app: a.id, file: f.file, set: mudar, off }));
      }
    };
    section(form);
  } catch (e) { section(h("p", { class: "note" }, String(e.message))); }
}

async function showLogin(a) {
  try {
    const l = await api(`/api/login?app=${encodeURIComponent(a.id)}`);
    if (!l.available) return section(h("p", { class: "muted" }, t("noLogin")));
    const senha = h("input", { type: "password", readonly: true, value: l.password });
    const copiar = (valor, botao) => navigator.clipboard.writeText(valor)
      .then(() => { botao.textContent = t("copied"); });
    const linhas = [h("h3", {}, t("login"))];
    if (l.user) {
      const b = h("button", { type: "button", class: "ghost" }, t("copy"));
      b.onclick = () => copiar(l.user, b);
      linhas.push(h("div", { class: "cred" }, h("label", {}, t("user")),
                    h("input", { type: "text", readonly: true, value: l.user }), b));
    }
    const ver = h("button", { type: "button", class: "ghost" }, t("show"));
    ver.onclick = () => {
      const oculto = senha.type === "password";
      senha.type = oculto ? "text" : "password";
      ver.textContent = oculto ? t("hide") : t("show");
    };
    const cp = h("button", { type: "button", class: "ghost" }, t("copy"));
    cp.onclick = () => copiar(l.password, cp);
    linhas.push(h("div", { class: "cred" }, h("label", {}, t("password")), senha, ver, cp));
    section(...linhas);
  } catch (e) { section(h("p", { class: "note" }, String(e.message))); }
}

async function showBackups(a) {
  try {
    const b = await api(`/api/backups?app=${encodeURIComponent(a.id)}`);
    const arquivo = h("input", { type: "file", accept: ".gz,.tar.gz,application/gzip" });
    const enviar = h("button", { type: "button", class: "ghost" }, t("upload"));
    enviar.onclick = () => upload(a, arquivo);
    section(
      h("h3", {}, t("backups")),
      h("p", { class: "muted" }, `${t("backupDir")}: ${b.dir}`),
      b.backups.length
        ? h("table", { class: "backups" }, ...b.backups.map((x) => h("tr", {},
            h("td", {}, x.file),
            h("td", {}, new Date(x.date * 1000).toLocaleString(S.lang === "pt" ? "pt-BR" : "en")),
            h("td", {}, tamanho(x.size)),
            h("td", {},
              h("a", { href: `/api/backup/file?app=${encodeURIComponent(a.id)}&file=${encodeURIComponent(x.file)}`,
                       download: x.file }, t("download")), " ",
              h("button", { type: "button", class: "ghost", onclick: () => plan("restore", x.file) },
                t("restoreAction"))))))
        : h("p", { class: "muted" }, t("noBackups")),
      h("div", { class: "row" },
        h("button", { type: "button", onclick: () => plan("backup") }, t("backupNow")), arquivo, enviar));
  } catch (e) { section(h("p", { class: "note" }, String(e.message))); }
}

// Health: the status, the probe's own settings and what the last runs printed (the answer to "why is it unhealthy").
async function showHealth(unit, resultado = null) {
  if (!resultado) section(h("p", { class: "muted" }, t("checking")));
  let d;
  try { d = await api(`/api/health?unit=${encodeURIComponent(unit)}`); }
  catch (e) { return section(h("p", { class: "bad" }, String(e.message))); }
  const msg = h("p", { class: "muted" }, resultado ? resultado.texto : "");
  if (resultado) msg.className = resultado.rc === 0 ? "ok" : "bad";
  const cfg = d.config || {};
  const rodar = h("button", { type: "button", disabled: !d.running, onclick: async () => {
    rodar.textContent = t("hRunning");
    try {
      const r = await api("/api/health/run", { unit });
      return showHealth(unit, { rc: r.rc, texto: `${t("hResult")(r.rc)} ${r.output || ""}`.trim() });
    } catch (e) { msg.textContent = String(e.message); msg.className = "bad"; rodar.textContent = t("hRun"); }
  } }, t("hRun"));
  const linhas = (d.runs || []).map((r) => h("tr", {}, h("td", {}, fsTime(r.start)), h("td", { class: r.exit === 0 ? "ok" : "bad" }, String(r.exit)), h("td", {}, h("pre", { class: "mini" }, r.output || "—"))));
  const ok = d.status === "healthy" ? "ok" : d.status === "unhealthy" ? "bad" : "muted";
  section(h("h3", {}, `${unit} · ${t("hTab")}`),
    h("p", {}, h("span", { class: `badge ${ok}` }, t("hStatus")[d.status] || d.status), d.streak ? ` ${t("hStreak")(d.streak)}` : "", !d.running ? ` · ${t("hNotRunning")}` : ""),
    cfg.test ? h("p", { class: "muted" }, `${t("hEvery")} ${cfg.interval}s · ${t("hTimeout")} ${cfg.timeout}s · ${cfg.retries} ${t("hRetries")} · ${t("hStartPeriod")} ${cfg.start_period || 0}s`) : null,
    cfg.test ? h("p", {}, h("b", {}, `${t("hCommand")}: `), h("code", {}, cfg.test)) : null,
    cfg.test ? h("p", { class: "muted" }, `${t("hOnFail")}: ${cfg.on_failure || t("hOnFailNone")}`) : null,
    cfg.test ? h("div", { class: "row" }, rodar) : null, msg,
    linhas.length ? h("div", {}, h("h4", {}, t("hRuns")), h("table", { class: "hist" }, h("tr", {}, h("th", {}, t("hStartedAt")), h("th", {}, t("hExit")), h("th", {}, t("hOutput"))), ...linhas))
      : h("p", { class: "muted" }, t("hNoRuns")));
}

// What really runs: the container as Podman has it, variables masked until asked for.
async function showRuntime(unit, reveal = false) {
  section(h("p", { class: "muted" }, t("checking")));
  let d;
  try { d = await api(`/api/runtime?unit=${encodeURIComponent(unit)}${reveal ? "&reveal=1" : ""}`); }
  catch (e) { return section(h("p", { class: "bad" }, e.status === 404 ? t("hNotRunning") : String(e.message))); }
  const linha = (rotulo, v) => (v === null || v === undefined || v === "" ? null : h("tr", {}, h("th", {}, rotulo), h("td", {}, String(v))));
  const L = d.limits || {};
  section(h("h3", {}, `${unit} · ${t("rtTab")}`), h("p", { class: "muted" }, t("rtIntro")),
    h("table", { class: "hist kv" },
      linha(t("rtImage"), d.image), linha(t("rtDigest"), d.digest), linha(t("rtCommand"), d.command), linha(t("rtUser"), d.user), linha(t("rtWorkdir"), d.workdir),
      linha(t("rtCreated"), fsTime(d.created)), linha(t("rtStarted"), fsTime(d.started)), linha(t("rtRestarts"), d.restarts)),
    h("h4", {}, t("rtNetworks")),
    d.networks.length ? h("table", { class: "hist" }, ...d.networks.map((n) => h("tr", {}, h("td", {}, n.name), h("td", {}, n.ip || "—"), h("td", { class: "muted" }, (n.aliases || []).join(", ")))))
      : h("p", { class: "muted" }, "—"),
    h("h4", {}, t("rtPorts")),
    d.ports.length ? h("table", { class: "hist" }, ...d.ports.map((p) => h("tr", {}, h("td", {}, `${p.host_ip}:${p.host}`), h("td", {}, `→ ${p.container}/${p.proto}`)))) : h("p", { class: "muted" }, t("rtNoPorts")),
    h("h4", {}, t("rtMounts")),
    d.mounts.length ? h("table", { class: "hist" }, ...d.mounts.map((m) => h("tr", {}, h("td", {}, m.source || "—"), h("td", {}, `→ ${m.dest}`), h("td", { class: m.rw ? "" : "muted" }, m.rw ? t("rtRW") : t("rtRO"))))) : h("p", { class: "muted" }, "—"),
    h("h4", {}, t("rtLimits")),
    h("table", { class: "hist kv" },
      linha(t("rtReadOnly"), L.read_only ? "✓" : null), linha(t("rtPids"), L.pids), linha(t("rtMemory"), L.memory ? bytes(L.memory) : null),
      linha(t("rtCapsDrop"), (L.cap_drop || []).join(", ")), linha(t("rtCapsAdd"), (L.cap_add || []).join(", ")), linha(t("rtSecurity"), (L.security || []).join(", "))),
    h("h4", {}, t("rtEnv")), h("p", { class: "muted" }, t("rtRevealNote")),
    d.env.length ? h("table", { class: "hist" }, ...d.env.map((e) => h("tr", {}, h("td", {}, e.key), h("td", { class: "muted" }, e.value), h("td", {}, e.secret ? h("span", { class: "badge warn" }, t("rtSecret")) : null)))) : h("p", { class: "muted" }, "—"),
    h("button", { type: "button", class: "ghost", onclick: () => showRuntime(unit, !d.revealed) }, d.revealed ? t("rtHide") : t("rtShow")));
}

// "New custom install" from the store menu: the custom-install sheet of the instance, on its own, with the suggested name
// at the top. The instance's folder is a draft (nothing installed, nothing recorded) so the sheet can read its units;
// the draft goes away if the sheet is closed, and the instance is created only by Install.
async function showInstanceSheet(a) {
  const est = { base: a, nome: suggestInstanceName(a), id: null, manter: false, linha: null };      // the form's own "container name" is the name the person sees
  const aviso = (txt) => {
    fill($("c-body"), h("p", { class: "note" }, txt));
    fill($("c-foot"), h("span", { class: "grow" }), h("button", { type: "button", class: "ghost", onclick: () => $("custom").close() }, t("cancel")));
    if (!$("custom").open) $("custom").showModal();
  };
  const descartar = async (id) => { if (id) { try { await api("/api/instance/discard", { id }); } catch (e) { /* the next qh run drops a stale draft */ } } };
  $("custom").addEventListener("close", () => { if (!est.manter) descartar(est.id); }, { once: true });
  S.current = a.id;
  // The container name written in the form names the instance: what follows the app's own name is the instance's.
  est.prefixo = `${a.main_unit || a.id}-`;
  est.renomear = async (nome) => {
    if (!nome.startsWith(est.prefixo)) return t("instNameHint")(est.prefixo);
    const suf = nome.slice(est.prefixo.length);
    if (!/^[a-z0-9][a-z0-9-]{0,30}$/.test(suf)) return t("instNameBad");
    let r;
    try { r = await api("/api/instance/draft", { app: a.id, name: suf, lang: S.lang }); } catch (e) { return String(e.message); }
    const velho = est.id;
    est.id = r.id; est.nome = suf;
    // The install mode already picked (the Toolbx system) goes with the new name, not back to the default
    const modo = velho && S.opcoes[velho] ? S.opcoes[velho] : null;
    let entrada = r.app;
    if (modo) {
      S.opcoes[r.id] = { ...modo };
      try { entrada = (await api(`/api/catalog-option?app=${encodeURIComponent(r.id)}&lang=${S.lang}&${Object.entries(modo).map(([k, v]) => `option=${encodeURIComponent(`${k}=${v}`)}`).join("&")}`)).app; }
      catch (e) { entrada = r.app; }
    }
    if (velho) { await descartar(velho); delete S.opcoes[velho]; delete S.preCustom[velho]; delete S.preUnit[velho]; delete S.preUnitAck[velho]; delete S.preDrop[velho]; delete S.preDropAck[velho]; delete S.preAccess[velho]; }
    await showCustom(entrada, null, true, est);        // the draft's entry comes with the answer: the catalog never lists it
    return null;
  };
  // The server says no to a name that is taken (an instance recorded but not installed, say): go one number up.
  let erro = null, d = null;
  for (let i = 0; i < 20 && !est.id; i++) {
    try { const r = await api("/api/instance/draft", { app: a.id, name: est.nome, lang: S.lang }); est.id = r.id; d = r.app; }
    catch (e) { erro = e; est.nome = est.nome.replace(/(\d+)?$/, (n) => String((Number(n) || 1) + 1)); }
  }
  if (!est.id) { aviso(String(erro && erro.message)); return; }
  await showCustom(d, null, true, est);
}

// How to connect to a database container: user, password, database, the host it has on the app's network, the port and the URL.
async function showDbCreds(unit) {
  closeLogs();
  const info = unidadeInfo(unit);
  let c;
  try { c = await api(`/api/db?unit=${encodeURIComponent(unit)}`); }
  catch (e) { return section(h("h3", {}, unit), unitTabs(unit, "db"), h("p", { class: "note" }, String(e.message))); }
  const redis = c.kind === "redis" || c.kind === "valkey";
  const exporPorta = h("button", { type: "button", class: "ghost", onclick: () => {
    S.preAddPort = { unit, host: c.port, container: c.port };
    abrirPersonalizar(info.a, "acesso", unit);
  } }, t("dbExpose"));
  section(h("h3", {}, unit), unitTabs(unit, "db"),
    callout("info", t("dbInternalNote")),
    h("div", { class: "cust-group" }, h("h4", {}, `${t("dbCreds")} · ${c.kind.toUpperCase()}`),
      ...(redis ? [] : [campoCopiavel(t("dbUser"), c.user), ...(c.database ? [campoCopiavel(t("dbName"), c.database)] : [])]),
      ...(c.password ? [campoCopiavel(t("dbPassword"), c.password, true)] : [h("p", { class: "cust-note" }, t("dbNoPassword"))]),
      campoCopiavel(t("dbHost"), c.host), campoCopiavel(t("dbPort"), String(c.port)),
      campoCopiavel(t("dbUrl"), c.url, !!c.password)),
    h("div", { class: "cust-group" }, h("h4", {}, t("dbExposeTitle")), h("p", { class: "cust-note" }, t("dbExposeNote")), h("div", { class: "row" }, exporPorta)),
    ["postgres", "mariadb", "mysql"].includes(c.kind) ? await cartaoDumps(unit, c) : null);
}

__chunk("dialogs");
