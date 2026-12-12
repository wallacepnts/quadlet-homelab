"use strict";


async function openFiles(path = "") {
  if (S.view !== "files") setView("files");
  S.fsel = new Set();
  try { S.floc = (await api("/api/files?path=")).entries; } catch (e) { S.floc = []; }     // the places on the left
  await renderFiles(path);
}

async function renderFiles(path, msg = "") {
  S.fpath = path;
  $("f-view").hidden = true;
  const partes = path.split("/").filter(Boolean);
  const nomeApp = fsName;
  fill($("f-crumb"), h("button", { type: "button", onclick: () => openFiles("") }, t("filesRoot")),
    ...partes.flatMap((p, i) => [h("span", { class: "sep" }, "/"),
      h("button", { type: "button", onclick: () => openFiles(partes.slice(0, i + 1).join("/")) }, i === 0 && (!p.startsWith("@") || FS_RO.includes(p)) ? nomeApp(p) : p)]));
  let r;
  try { r = await api(`/api/files?path=${encodeURIComponent(path)}`); }
  catch (e) { fill($("f-body"), h("p", { class: "bad" }, e.status === 403 ? t("filesDenied") : String(e.message))); fill($("f-bar")); return; }
  S.flimits = r.limits || null;
  const gravavel = fsCanWrite(partes);
  const quais = r.entries.filter((e) => S.fsel.has(e.name));
  const nSel = quais.length;
  const caminhoDe = (e) => fsJoin(path, e.name);
  const refresca = (m = "") => renderFiles(path, m);
  const erro = (e) => refresca(e.status === 409 && /running/.test(e.message) ? t("fLocked") : e.status === 409 ? t("fExists")
    : e.status === 413 ? t("fTooBig")(bytes(((S.flimits || {}).upload_max) || 0)) : e.status === 507 ? t("fNoSpace") : String(e.message));

  // The bar: what can be done here and with the selection.
  const barra = [];
  const campo = (rotulo, inicial, feito) => {            // an inline question that replaces the bar
    const entrada = h("input", { type: "text", value: inicial, "aria-label": rotulo, autocomplete: "off" });
    const ok = async () => { const v = entrada.value.trim(); if (v) { try { await feito(v); } catch (e) { return erro(e); } } refresca(); };
    entrada.addEventListener("keydown", (ev) => { if (ev.key === "Enter") { ev.preventDefault(); ok(); } else if (ev.key === "Escape") refresca(); });
    fill($("f-bar"), h("label", {}, `${rotulo} `, entrada), h("button", { type: "button", onclick: ok }, t("fOk")),
      h("button", { type: "button", class: "ghost", onclick: () => refresca() }, t("fCancel")));
    return entrada;
  };
  if (gravavel) {
    const escolher = h("input", { type: "file", multiple: true, hidden: true, id: "f-pick" });
    escolher.addEventListener("change", () => uploadFiles([...(escolher.files || [])]));
    barra.push(escolher, h("button", { type: "button", onclick: () => escolher.click() }, t("fUpload")),
      h("button", { type: "button", class: "ghost", onclick: () => campo(t("fName"), "", (v) => fsPost({ op: "mkdir", path, name: v })) }, t("fNewFolder")));
    if (S.fclip)
      barra.push(h("button", { type: "button", class: "ghost", onclick: async () => {
        try { for (const p of S.fclip.paths) await fsPost({ op: S.fclip.mode, path: p, to: path }); if (S.fclip.mode === "move") S.fclip = null; }
        catch (e) { return erro(e); }
        refresca();
      } }, `${t("fPaste")} (${S.fclip.paths.length})`));
  }
  if (nSel) {
    barra.push(h("span", { class: "muted" }, t("fSel")(nSel)),
      h("a", { class: "btn ghost", download: "", href: `/api/files/zip?path=${encodeURIComponent(path)}&${quais.map((e) => `name=${encodeURIComponent(e.name)}`).join("&")}` }, t("fZip")));
    if (gravavel) {
      barra.push(h("button", { type: "button", class: "ghost", onclick: () => { S.fclip = { mode: "copy", paths: quais.map(caminhoDe) }; refresca(); } }, t("fCopy")),
        h("button", { type: "button", class: "ghost", onclick: () => { S.fclip = { mode: "move", paths: quais.map(caminhoDe) }; refresca(); } }, t("fCut")));
      if (nSel === 1) barra.push(h("button", { type: "button", class: "ghost", onclick: () => campo(t("fName"), quais[0].name, (v) => fsPost({ op: "rename", path: caminhoDe(quais[0]), name: v })) }, t("fRename")));
      let pediu = false;
      const apagar = h("button", { type: "button", class: "danger", onclick: () => {
        if (!pediu) { pediu = true; apagar.textContent = t("fSure")(nSel); return; }
        (async () => { try { for (const e of quais) await fsPost({ op: "delete", path: caminhoDe(e) }); } catch (e) { return erro(e); } S.fsel = new Set(); refresca(); })();
      } }, t("fDelete"));
      barra.push(apagar);
    }
  }
  if (r.running && gravavel) barra.push(h("span", { class: "note", title: t("fRunning") }, t("fRunning")));
  if (partes.length) {
    const busca = h("input", { type: "search", class: "fsearch", placeholder: t("fSearch"), "aria-label": t("fSearch"), autocomplete: "off" });
    busca.addEventListener("keydown", (ev) => { if (ev.key === "Enter") { ev.preventDefault(); const v = busca.value.trim(); if (v) searchFiles(path, v); } });
    barra.push(busca);
  }
  if (S.fclip && !gravavel) barra.push(h("span", { class: "muted" }, t("fClip")(S.fclip.paths.length, S.fclip.mode)));
  barra.push(h("button", { type: "button", class: "ghost push", onclick: () => { S.fview = S.fview === "grid" ? "list" : "grid"; localStorage.setItem("qh-fview", S.fview); refresca(); } },
    S.fview === "grid" ? t("fList") : t("fGrid")),
    h("button", { type: "button", class: "ghost", onclick: () => refresca() }, t("fRefresh")));
  fill($("f-bar"), ...barra);

  const todos = h("input", { type: "checkbox", "aria-label": t("fSelectAll"), checked: r.entries.length > 0 && nSel === r.entries.length });
  todos.addEventListener("change", () => { S.fsel = todos.checked ? new Set(r.entries.map((e) => e.name)) : new Set(); refresca(); });
  const topo = !partes.length;
  const caixa = (e) => {
    const c = h("input", { type: "checkbox", "aria-label": e.name, checked: S.fsel.has(e.name) });
    c.addEventListener("change", () => { c.checked ? S.fsel.add(e.name) : S.fsel.delete(e.name); refresca(); });
    return c;
  };
  // Drag: what is picked (the selection if the dragged item is in it) goes into a folder of this list by a move.
  const arraste = (el, e) => {
    if (!gravavel) return el;
    el.draggable = true;
    el.addEventListener("dragstart", (ev) => {
      const nomes = S.fsel.has(e.name) ? quais.map((x) => x.name) : [e.name];
      ev.dataTransfer.setData("application/x-qh-files", JSON.stringify(nomes.map((n) => fsJoin(path, n))));
      ev.dataTransfer.effectAllowed = "move";
    });
    return el;
  };
  const solta = (el, destino) => {
    if (!gravavel) return el;
    const nosso = (ev) => [...((ev.dataTransfer || {}).types || [])].includes("application/x-qh-files");
    el.addEventListener("dragover", (ev) => { if (nosso(ev)) { ev.preventDefault(); ev.stopPropagation(); el.classList.add("dropt"); } });
    el.addEventListener("dragleave", () => el.classList.remove("dropt"));
    el.addEventListener("drop", async (ev) => {
      if (!nosso(ev)) return;
      ev.preventDefault(); ev.stopPropagation(); el.classList.remove("dropt");
      const caminhos = JSON.parse(ev.dataTransfer.getData("application/x-qh-files") || "[]")
        .filter((p) => p !== destino && !destino.startsWith(p + "/") && p.split("/").slice(0, -1).join("/") !== destino);
      if (!caminhos.length) return;
      try { for (const p of caminhos) await fsPost({ op: "move", path: p, to: destino }); } catch (er) { return erro(er); }
      S.fsel = new Set();
      refresca(t("fMoved")(caminhos.length, destino.split("/").pop()));
    });
    return el;
  };
  const alvo = (el, e) => (e.type === "dir" ? solta(arraste(el, e), caminhoDe(e)) : arraste(el, e));
  const nome = (e) => (topo && (!e.name.startsWith("@") || FS_RO.includes(e.name)) ? nomeApp(e.name) : e.name);
  const abrir = (e) => e.type === "dir"
    ? h("button", { type: "button", class: "fname dir", onclick: () => openFiles(fsJoin(path, e.name)) }, fsIcon(e, topo), h("span", { class: "nm" }, nome(e)))
    : e.type === "link"
      ? h("button", { type: "button", class: "fname", disabled: true, title: t("filesLink") }, fsIcon(e), h("span", { class: "nm" }, e.name))
      : h("button", { type: "button", class: "fname", onclick: () => showFile(fsJoin(path, e.name), e, gravavel) }, fsIcon(e), h("span", { class: "nm" }, e.name));
  const dataDe = (e) => (e.mtime ? new Date(e.mtime * 1000).toLocaleDateString(S.lang === "pt" ? "pt-BR" : "en-GB") : "");
  const lista = S.fview === "grid"
    ? h("div", { class: "fgrid" }, ...r.entries.map((e) => alvo(h("div", { class: `fcard${S.fsel.has(e.name) ? " sel" : ""}` },
        gravavel ? h("span", { class: "chk" }, caixa(e)) : null, abrir(e)), e)))
    : h("table", { class: "hist" },
        h("tr", {}, gravavel ? h("th", { class: "chk" }, todos) : null, h("th", {}, t("fColName")), h("th", { class: "num" }, t("fColSize")), h("th", { class: "num" }, t("fColDate"))),
        ...r.entries.map((e) => alvo(h("tr", {}, gravavel ? h("td", { class: "chk" }, caixa(e)) : null, h("td", {}, abrir(e)),
          h("td", { class: "num" }, e.size === null || e.size === undefined ? "" : bytes(e.size)), h("td", { class: "num" }, dataDe(e))), e)));
  fsSide(partes);
  fill($("f-body"),
    h("p", { class: "muted" }, gravavel ? t("filesNote") : FS_RO.includes(partes[0]) ? t("filesRO") : t("fReadHere")),
    msg ? h("p", { class: "note" }, msg) : null,
    r.entries.length ? lista : h("p", { class: "muted" }, partes.length ? t("filesEmpty") : t("filesNone")),
    r.truncated ? h("p", { class: "note" }, t("filesMore")) : null);
}

__chunk("files");
