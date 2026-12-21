"use strict";


async function loadStorage() {
  const st = S.st;
  try {
    // all four at once: the networks (`/api/resources`) no longer wait for the other three
    const [im, vo, co, rec] = await Promise.all([api("/api/images"), api("/api/volumes"), api("/api/containers"),
      api("/api/resources").catch(() => ({ networks: [] }))]);
    const redes = rec.networks || [];
    const novo = JSON.stringify([im.images, vo.volumes, co.containers, redes]);
    const igual = st.loaded && st.json === novo && !st.error;
    st.images = im.images; st.vols = vo.volumes; st.ctrs = co.containers; st.redes = redes; st.error = null; st.json = novo;
    cacheGuardar("storage", { images: st.images, vols: st.vols, ctrs: st.ctrs, redes });
    st.disks = await api("/api/disks").catch(() => st.disks || null);
    if (igual && JSON.stringify(st.disks) === st.disksJson) return;      // the same as what is on the screen
    st.disksJson = JSON.stringify(st.disks);
  } catch (e) { st.error = String(e.message); }
  st.loaded = true;
  renderStorage();
}

async function loadStorageUsage() {
  try { S.st.usage = (await api("/api/usage")).apps; } catch (e) { S.st.usage = []; }
  renderStorage();
}

function renderStorage() {
  if (S.view !== "storage") return;
  const st = S.st;
  if (!st.loaded) { fill($("storage-page"), esqueleto(3), esqueleto(6)); return; }
  if (st.error) { fill($("storage-page"), h("p", { class: "bad" }, st.error)); return; }
  const imgAtivas = st.images.filter((i) => !i.removable), imgLivres = st.images.filter((i) => i.removable);
  const volAtivos = st.vols.filter((v) => v.in_use), volLivres = st.vols.filter((v) => !v.in_use);
  const livres = imgLivres.reduce((n, i) => n + i.size, 0);
  const contador = (rotulo, valor, aviso, extra) => h("div", { class: `stg-c ${aviso ? "warn" : ""}`.trim() },
    h("small", {}, rotulo), h("b", {}, String(valor)), extra ? h("span", { class: "muted" }, extra) : null);
  const contadores = h("div", { class: "stg-counters" },
    contador(t("stImages"), st.images.length), contador(t("stImagesUnused"), imgLivres.length, imgLivres.length > 0, livres ? sizeOf(livres) : null),
    contador(t("stVolumes"), st.vols.length), contador(t("stVolumesUnused"), volLivres.length, volLivres.length > 0));

  // The chart: one bar per image, or per app (its data, plus its share of the images it uses).
  let linhas;
  if (st.chart === "apps") {
    const usos = {};
    for (const im of st.images) {
      const apps = [...new Set(im.used_by.map((u) => u.app).filter(Boolean))];
      for (const a of apps) usos[a] = (usos[a] || 0) + im.size / apps.length;
    }
    const dados = {};
    for (const x of st.usage || []) dados[x.app] = x.bytes;
    const ids = [...new Set([...Object.keys(usos), ...Object.keys(dados)])];
    linhas = ids.map((a) => ({ nome: nomeDoApp(a), total: (usos[a] || 0) + (dados[a] || 0), ok: true,
                               detalhe: `${bytes(usos[a] || 0)} + ${bytes(dados[a] || 0)}` })).sort((a, b) => b.total - a.total).slice(0, 18);
  } else {
    linhas = st.images.slice(0, 18).map((im) => ({ nome: im.names[0], total: im.size, ok: !im.removable, detalhe: im.names.length > 1 ? `+${im.names.length - 1}` : "" }));
  }
  const maior = Math.max(1, ...linhas.map((l) => l.total));
  const barraDe = (l) => { const i = h("i", { class: l.ok ? "" : "bad" }); i.style.width = `${Math.max(1, (l.total / maior) * 100)}%`; return h("span", { class: "stg-track" }, i); };
  const modo = (k, rotulo) => h("button", { type: "button", "aria-pressed": String(st.chart === k),
    onclick: () => { st.chart = k; if (k === "apps" && !st.usage) loadStorageUsage(); else renderStorage(); } }, rotulo);
  const grafico = h("section", { class: st.chart === "apps" ? "stg-chart apps" : "stg-chart" },
    h("div", { class: "stg-chart-h" }, h("b", {}, t("stDist")), h("span", { class: "seg", role: "group" }, modo("images", t("stByImage")), modo("apps", t("stByApp"))),
      h("span", { class: "stg-legend" }, h("i", {}), t("stInUse"), h("i", { class: "bad" }), t("stFree"))),
    st.chart === "apps" ? h("p", { class: "muted" }, t("stByAppNote"), " ", h("button", { type: "button", class: "link", onclick: async () => {
      st.usage = null; renderStorage();
      try { st.usage = (await api("/api/usage?refresh=1")).apps; } catch (e) { st.usage = []; }
      renderStorage();
    } }, t("resUsageRefresh"))) : null,
    st.chart === "apps" && !st.usage ? h("p", { class: "muted" }, t("resUsageLoading"))
      : h("div", {}, ...linhas.map((l) => h("div", { class: "stg-row" }, h("span", { class: "stg-name", title: l.nome }, l.nome), barraDe(l),
          h("span", { class: "stg-size" }, h("span", { class: "stg-tot" }, bytes(l.total)), l.detalhe ? h("small", { class: "muted" }, l.detalhe) : null)))));

  // The tabs and the search.
  const abas = [["imgActive", t("stTabImgActive"), imgAtivas.length], ["imgUnused", t("stTabImgUnused"), imgLivres.length],
                ["volActive", t("stTabVolActive"), volAtivos.length], ["volUnused", t("stTabVolUnused"), volLivres.length], ["netUnused", t("stTabNetUnused"), (st.redes || []).length], ["ctrs", t("stTabCtrs"), st.ctrs.length]];
  const barraAbas = h("div", { class: "unit-tabs stg-tabs", role: "tablist" }, ...abas.map(([k, r, n]) =>
    h("button", { type: "button", role: "tab", "aria-selected": String(st.tab === k), onclick: () => { st.tab = k; renderStorage(); } }, r, " ", h("span", { class: "count" }, String(n)))));
  const busca = h("input", { type: "search", placeholder: t("stSearch"), "aria-label": t("stSearch"), value: st.q });
  busca.addEventListener("input", () => { st.q = busca.value; renderTabela(); });
  const quadro = h("div", { class: "stg-table" });
  const semResultado = () => (st.q.trim()
    ? vazio(t("stNone"), t("stNoneSearch"), t("stClearSearch"), () => { st.q = ""; renderStorage(); })
    : vazio(t("stNone"), t("stNoneHelp")));
  const casa = (...campos) => !st.q.trim() || campos.join(" ").toLowerCase().includes(st.q.trim().toLowerCase());

  // Sorting: a click on a header orders the table by it, a second click reverses it. One choice per table, kept while the page is open.
  st.ordem = st.ordem || {};
  const comparar = (a, b) => {
    if (a === b) return 0;
    if (a === null || a === undefined || a === "") return 1;               // what has no value goes last, either way
    if (b === null || b === undefined || b === "") return -1;
    return typeof a === "number" && typeof b === "number" ? a - b : String(a).localeCompare(String(b), S.lang, { numeric: true, sensitivity: "base" });
  };
  const ordenar = (tabela, lista, colunas, padrao) => {
    const o = st.ordem[tabela] || padrao;
    const col = colunas.find((c) => c.k === o.k);
    if (!col) return lista;
    return lista.map((x, i) => [x, i]).sort((x, y) => {
      const va = col.v(x[0]), vb = col.v(y[0]);
      const vazio = (v) => v === null || v === undefined || v === "";
      if (vazio(va) || vazio(vb)) return comparar(va, vb) || x[1] - y[1];     // empty values last, whatever the direction
      return (comparar(va, vb) * (o.dir === "desc" ? -1 : 1)) || x[1] - y[1];
    }).map((x) => x[0]);
  };
  const cabecalho = (tabela, colunas, padrao) => {
    const o = st.ordem[tabela] || padrao;
    return h("tr", {}, ...colunas.map((c) => {
      if (!c.k) return h("th", {});
      const ativa = o.k === c.k;
      const th = h("th", { class: c.num ? "num" : "", "aria-sort": ativa ? (o.dir === "desc" ? "descending" : "ascending") : "none" },
        h("button", { type: "button", class: "sort", title: t("stSortBy")(c.rot), onclick: () => {
          st.ordem[tabela] = ativa ? { k: c.k, dir: o.dir === "desc" ? "asc" : "desc" } : { k: c.k, dir: c.primeiro || "asc" };
          renderTabela();
        } }, c.rot, h("span", { class: "sort-i", "aria-hidden": "true" }, ativa ? (o.dir === "desc" ? " ▼" : " ▲") : "")));
      return th;
    }));
  };
  const estadoImg = (im) => (im.removable ? [t("stFree"), "off"] : im.in_use ? [t("stInUse"), "on"] : [t("stWanted"), "wait"]);
  const pilula = (txt, k) => h("span", { class: `pill ${k}` }, txt);
  // A button that asks twice: the first click only says "Confirm".
  const duplo = (rotulo, acao, classe = "ghost force") => {
    let pediu = false;
    const b = h("button", { type: "button", class: classe }, rotulo);
    b.addEventListener("click", () => { if (!pediu) { pediu = true; b.textContent = t("resSure"); return; } acao(); });
    return b;
  };
  const limpar = (tipo, palavra) => async () => {
    await jobWindow(t("resWorking"), () => api("/api/prune", { kind: tipo, confirm: palavra ? palavra() : undefined }));
    loadStorage();
  };
  const detalheImagem = async (im, cel) => {
    const linhasK = Object.entries(im.labels || {}).map(([k, v]) => h("tr", {}, h("th", {}, k), h("td", {}, v)));
    const topo = h("table", { class: "hist kv" }, h("tr", {}, h("th", {}, "id"), h("td", {}, im.id)), ...linhasK);
    fill(cel, topo, h("p", { class: "muted" }, t("resUsageLoading")));
    try {
      const hs = await api(`/api/images/history?id=${im.id}`);
      fill(cel, topo, h("h4", {}, t("imgHistory")), h("table", { class: "hist" }, ...hs.layers.map((c) => h("tr", {},
        h("td", { class: "muted" }, fsTime(c.created)), h("td", {}, h("code", {}, c.by || "—")), h("td", { class: "num" }, c.size ? bytes(c.size) : "")))));
    } catch (e) { fill(cel, h("p", { class: "bad" }, String(e.message))); }
  };
  const quemUsa = (im) => [...new Set(im.used_by.map((u) => (u.app ? nomeDoApp(u.app) : u.container)))].join(", ");
  const colsImg = () => [{ k: "name", rot: t("stColImage"), v: (im) => im.names[0] }, { k: "id", rot: t("stColId"), v: (im) => im.short },
    { k: "size", rot: t("stColSize"), num: true, primeiro: "desc", v: (im) => im.size }, { k: "created", rot: t("stColCreated"), primeiro: "desc", v: (im) => im.created },
    { k: "used", rot: t("stColUsedBy"), v: quemUsa }, { k: "status", rot: t("stColStatus"), v: (im) => estadoImg(im)[0] }, { v: () => null }];
  const tabelaImagens = (lista) => {
    const padrao = { k: "size", dir: "desc" };
    const vistas = ordenar("img", lista.filter((im) => casa(im.names.join(" "), im.id)), colsImg(), padrao);
    return vistas.length ? h("table", { class: "hist stg" },
      cabecalho("img", colsImg(), padrao),
      ...vistas.flatMap((im) => {
        const quem = [...new Set(im.used_by.map((u) => (u.app ? nomeDoApp(u.app) : u.container)))];
        const [txt, k] = estadoImg(im);
        const cel = h("td", { colspan: "7" });
        const detalhes = h("tr", { hidden: true }, cel);
        let aberto = false;
        const acoes = [h("button", { type: "button", class: "ghost", onclick: () => {
          aberto = !aberto; detalhes.hidden = !aberto;
          if (aberto) detalheImagem(im, cel);
        } }, t("imgDetails"))];
        if (im.removable) acoes.push(duplo(t("imgRemove"), async () => {
          await jobWindow(t("imgRemove"), () => api("/api/images/rm", { id: im.id }));
          loadStorage();
        }));
        return [h("tr", {}, h("td", {}, ...im.names.map((n) => h("div", {}, n))), h("td", {}, h("code", {}, im.short)), h("td", { class: "num" }, bytes(im.size)),
          h("td", {}, dia(im.created)), h("td", {}, quem.length ? quem.join(", ") : h("span", { class: "muted" }, "—")), h("td", {}, pilula(txt, k)),
          h("td", { class: "stg-actions" }, ...acoes)), detalhes];
      })) : semResultado();
  };
  const colsVol = () => [{ k: "name", rot: t("stColName"), v: (v) => v.name }, { k: "driver", rot: t("stColDriver"), v: (v) => v.driver },
    { k: "created", rot: t("stColCreated"), primeiro: "desc", v: (v) => v.created }, { k: "status", rot: t("stColStatus"), v: (v) => (v.in_use ? t("stInUse") : t("stFree")) }];
  const tabelaVolumes = (lista) => {
    const padrao = { k: "name", dir: "asc" };
    const vistos = ordenar("vol", lista.filter((v) => casa(v.name)), colsVol(), padrao);
    return vistos.length ? h("table", { class: "hist stg" },
      cabecalho("vol", colsVol(), padrao),
      ...vistos.map((v) => h("tr", {}, h("td", {}, h("code", {}, v.name)), h("td", {}, v.driver), h("td", {}, dia(v.created)),
        h("td", {}, pilula(v.in_use ? t("stInUse") : t("stFree"), v.in_use ? "on" : "off"))))) : semResultado();
  };
  const appDaUnit = (u) => S.apps.find((a) => a.units.some((x) => x.unit === u));
  const colsCtr = () => [{ k: "name", rot: t("stColName"), v: (c) => c.name }, { k: "image", rot: t("stColImage"), v: (c) => c.image },
    { k: "state", rot: t("stColStatus"), v: (c) => c.state }, { k: "origin", rot: t("stColOrigin"), v: (c) => (c.origin === "qh" ? t("stOriginQh") : t("stOriginExt")) },
    { k: "created", rot: t("stColCreated"), primeiro: "desc", v: (c) => c.created }, { v: () => null }];
  const tabelaContainers = () => {
    const padrao = { k: "origin", dir: "asc" };           // the others first; the sort is stable, so the server's order holds inside each group
    const vistos = st.ctrs.filter((c) => casa(c.name, c.image));
    const ordem = ordenar("ctr", vistos, colsCtr(), padrao);
    const agir = async (c, acao, confirm) => {
      await jobWindow(t({ start: "ctrBtnStart", stop: "ctrBtnStop", remove: "ctrRemove" }[acao]), () => api("/api/containers/action", { name: c.name, action: acao, confirm }));
      loadStorage();
    };
    return h("div", {}, h("p", { class: "muted" }, t("stForeignNote")),
      vistos.length ? h("table", { class: "hist stg" },
        cabecalho("ctr", colsCtr(), padrao),
        ...ordem.flatMap((c) => {
          const dono = c.origin === "qh" ? appDaUnit(c.unit) : null;
          let confirmando = false;
          const campo = h("input", { type: "text", autocomplete: "off", placeholder: t("stTypeName"), "aria-label": t("stTypeName") });
          const rodando = c.state === "running";
          const acoes = [h("button", { type: "button", class: "ghost", onclick: () => abrirJanelaLogs(`ctr:${c.name}`, `${t("logs")} — ${c.name}`) }, t("logs"))];
          const verbo = rodando ? "stop" : "start";
          // A container of the repository is the unit's: starting and stopping go through systemd (a plain `podman stop` would be
          // undone by the restart policy). One of somebody else's is Podman's own.
          acoes.push(h("button", { type: "button", class: "ghost", onclick: async () => {
            if (c.origin === "external") return agir(c, verbo);
            await jobWindow(rodando ? t("ctrBtnStop") : t("ctrBtnStart"), () => api("/api/unit", { unit: c.unit, verb: verbo }));
            loadStorage();
          } }, rodando ? t("ctrBtnStop") : t("ctrBtnStart")));
          if (c.origin === "external") {
            // removing asks for the name, and only a stopped container can go
            const apagar = h("button", { type: "button", class: "ghost force", disabled: rodando, title: rodando ? t("ctrStopFirst") : "", onclick: () => {
              if (rodando) return;
              if (!confirmando) { confirmando = true; campo.hidden = false; apagar.textContent = t("confirm"); return; }
              agir(c, "remove", campo.value);
            } }, t("ctrRemove"));
            campo.hidden = true;
            acoes.push(campo, apagar);
          } else if (dono) {
            // the container is the app's: removing it is removing the app, which has its own confirmation (and what to do with the data)
            acoes.push(h("button", { type: "button", class: "ghost force", title: t("ctrRemoveApp"), onclick: () => { openPanel(dono.id); plan("remove"); } }, `${t("ctrRemove")}…`));
          }
          return [h("tr", {}, h("td", {}, c.name), h("td", {}, h("code", {}, c.image)), h("td", {}, pilula(c.state || "—", rodando ? "on" : "off")),
            h("td", {}, c.origin === "qh"
              ? (dono ? h("button", { type: "button", class: "link", onclick: () => openPanel(dono.id) }, dono.name) : pilula(t("stOriginQh"), "on"))
              : pilula(t("stOriginExt"), "wait")),
            h("td", {}, dia(c.created)), h("td", { class: "stg-actions" }, ...acoes))];
        })) : semResultado());
  };
  const tabelaRedes = () => (st.redes || []).length
    ? h("table", { class: "hist stg" }, cabecalho("net", [{ k: "name", rot: t("stColName"), v: (n) => n.name }], { k: "name", dir: "asc" }),
      ...ordenar("net", st.redes.filter((n) => casa(n.name)), [{ k: "name", v: (n) => n.name }], { k: "name", dir: "asc" }).map((n) => h("tr", {}, h("td", {}, h("code", {}, n.name)))))
    : semResultado();
  // What the tab can clear all at once: the unused images, volumes or networks. A volume is data, so it asks for the word.
  const palavraV = h("input", { type: "text", autocomplete: "off", "aria-label": "volumes", placeholder: "volumes" });
  const apagarVol = duplo(t("stDeleteAll"), limpar("volumes", () => palavraV.value));
  apagarVol.disabled = true;                              // only once the word is typed
  palavraV.addEventListener("input", () => { apagarVol.disabled = palavraV.value.trim() !== "volumes"; });
  const limpeza = () => {
    if (st.tab === "imgUnused" && imgLivres.length)
      return h("div", { class: "stg-clean" }, h("p", {}, t("resImagesNote")(imgLivres.length, sizeOf(livres))),
        duplo(`${t("stDeleteAll")} (${sizeOf(livres)})`, limpar("images")));
    if (st.tab === "volUnused" && volLivres.length)
      return h("div", { class: "stg-clean danger" }, h("p", {}, h("b", {}, icone("alert"), ` ${t("resVolumesTitle")}`), " ", t("resVolumesWarn")),
        h("div", { class: "stg-confirm" }, palavraV, apagarVol));
    if (st.tab === "netUnused" && (st.redes || []).length)
      return h("div", { class: "stg-clean" }, h("p", {}, t("stNetNote")), duplo(t("stDeleteAll"), limpar("networks")));
    return null;
  };
  function renderTabela() {
    fill(quadro, st.tab === "imgActive" ? tabelaImagens(imgAtivas) : st.tab === "imgUnused" ? tabelaImagens(imgLivres)
      : st.tab === "volActive" ? tabelaVolumes(volAtivos) : st.tab === "volUnused" ? tabelaVolumes(volLivres)
      : st.tab === "netUnused" ? tabelaRedes() : tabelaContainers());
    rotularTabelas(quadro);
  }
  renderTabela();
  S.st.painted = true;
  const uso = (m) => {
    if (!m) return h("span", { class: "muted" }, t("stNotMounted"));
    const u = m.total ? (m.used / m.total) * 100 : null;
    return h("div", { class: "dsk-m" }, h("code", {}, m.mount), " ", h("small", { class: "muted" }, m.type),
      u === null ? null : h("div", { class: "bar" + (u > 90 ? " bad" : u > 75 ? " warn" : "") }, ((i) => { i.style.width = `${u.toFixed(0)}%`; return i; })(h("i"))),   // not a style="" attribute: the CSP (style-src 'self') refuses it
      u === null ? null : h("small", { class: "muted" }, `${bytes(m.total - m.used)} ${t("stFreeOf")} ${bytes(m.total)}`));
  };
  const dk = st.disks;
  const discos = h("section", { class: "dsk" }, h("h3", {}, t("stDisks")),
    dk && dk.disks.length ? h("div", { class: "dsk-g" }, ...dk.disks.map((d) => h("div", { class: "dsk-c" },
      h("div", { class: "dsk-h" }, h("b", {}, d.name), " ", h("span", { class: "tag" }, d.type.toUpperCase()),
        d.removable ? h("span", { class: "tag" }, t("stRemovable")) : null, d.readonly ? h("span", { class: "tag" }, t("stReadOnly")) : null),
      h("small", { class: "muted" }, [d.vendor, d.model, bytes(d.size)].filter(Boolean).join(" · ")),
      ...(d.mounted ? [uso(d.mounted)] : []),
      ...d.partitions.map((p) => h("div", { class: "dsk-p" }, h("small", {}, `${p.name} · ${bytes(p.size)}`), uso(p.mounted)))))) : h("p", { class: "muted" }, t("stDisksNone")),
    dk && dk.network.length ? h("div", {}, h("h4", {}, t("stNetShares")), ...dk.network.map((n) => h("div", { class: "dsk-p" }, h("small", {}, `${n.source}`), uso(n)))) : null);
  fill($("storage-page"), discos, contadores, grafico, barraAbas, limpeza(), h("div", { class: "row stg-bar" }, busca,
    h("button", { type: "button", class: "ghost", onclick: () => { S.st.loaded = false; renderStorage(); loadStorage(); } }, t("stRefresh"))), quadro);
}

__chunk("storage");
