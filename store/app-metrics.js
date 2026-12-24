"use strict";


function renderMetrics() {
  const el = $("metrics");
  if (S.view !== "metrics") return;
  const d = S.hostData || {}, M = S.mh || {};
  const pct = (v, casas = 0) => (v === undefined || v === null ? "—" : `${v.toFixed(casas)}%`);
  const barras = (arr, escala) => h("div", { class: "spark big" }, ...(arr || []).map((v) => {
    const b = h("i");
    b.style.height = `${Math.max(3, Math.min(100, escala ? (v / escala) * 100 : v))}%`;
    return b;
  }));
  const barra = (valor, nivel) => { const i = h("i", { class: nivel || "" }); i.style.width = `${Math.max(2, Math.min(100, valor))}%`; return h("div", { class: "bar" }, i); };
  const card = (glifo, titulo, sub, corpo, extra = "") => h("div", { class: `mcard ${extra}`.trim() },
    h("div", { class: "mc-head" }, h("span", { class: "mc-ico", "aria-hidden": "true" }, icone(ICONE_DO_GLIFO[glifo] || "dot")),
      h("div", {}, h("b", {}, titulo), sub ? h("small", {}, sub) : null)), corpo);
  const linha = (rotulo, valor, extra) => h("div", { class: "w-row" }, h("span", {}, rotulo), h("b", {}, valor), extra || null);
  const grande = (valor, legenda) => h("div", { class: "mc-big" }, h("b", {}, valor), legenda ? h("small", {}, legenda) : null);
  const appDeUnit = (u) => S.apps.find((a) => a.units.some((x) => x.unit === u));
  const nomeDe = (u) => (appDeUnit(u) || {}).name || u;
  const mbps = (v) => (v === null || v === undefined ? "—" : `${((v * 8) / 1e6).toFixed(v * 8 < 1e7 ? 1 : 0)} Mb/s`);
  const cartoes = [];
  const vivo = t("mLive");
  // Performance: the processor, as a number and a chart, with the load the kernel reports
  cartoes.push(card("∿", t("mPerformance"), vivo, h("div", {},
    grande(d.cpu && d.cpu.pct !== undefined ? pct(d.cpu.pct) : "—", "CPU"), barras(M.cpu),
    h("div", { class: "mc-foot" }, linha(t("mLoad"), d.loads ? d.loads.map((x) => x.toFixed(2)).join(" · ") : "—"), linha(t("mCores"), String(d.cpus || "—"))))));
  if (d.mem) {
    const usada = (d.mem.used / d.mem.total) * 100;
    cartoes.push(card("▦", t("hStat").mem, vivo, h("div", {}, grande(pct(usada), `${mib(d.mem.used)} / ${mib(d.mem.total)}`), barra(usada, usada > 90 ? "bad" : usada > 75 ? "warn" : ""),
      h("div", { class: "mc-chips" }, d.mem.cached ? h("span", {}, `${t("mCached")} ${mib(d.mem.cached)}`) : null, d.mem.slab ? h("span", {}, `Slab ${mib(d.mem.slab)}`) : null))));
  }
  if (d.swap) {
    const sw = d.swap.total ? (d.swap.used / d.swap.total) * 100 : 0;
    cartoes.push(card("⇄", t("wSwap"), vivo, d.swap.total ? h("div", {}, grande(pct(sw), `${mib(d.swap.used)} / ${mib(d.swap.total)}`), barra(sw, sw > 75 ? "bad" : sw > 40 ? "warn" : ""))
      : h("p", { class: "muted" }, t("wNoSwap"))));
  }
  // What happened in the last hour: starts, stops, crashes (with the exit code), health that failed and came back.
  const ev = eventosAgrupados(S.events);
  cartoes.push(card("↯", t("mActivity"), t("mActivityHint"), ev.length
    ? h("div", { class: "w-events" }, ...ev.slice(0, 8).map((e) => {
      const app = appDeUnit(e.unit);
      const dito = [...e.partes.values()].map((k) => `${t("wEv")[k.kind] || k.kind}${k.n > 1 ? ` ${k.n}×` : ""}${k.text ? ` (${k.text})` : ""}`).join(", ");
      return h("button", { type: "button", class: `w-ev ev-${e.kind}`, onclick: () => app && openPanel(app.id) },
        h("span", { class: "ev-when" }, desde(e.t)), h("b", {}, nomeDe(e.unit)), h("span", {}, dito));
    }), h("button", { type: "button", class: "link", onclick: () => { S.logTab = "events"; S.logMounted = null; setView("logs"); } }, t("seeAll")))
    : h("p", { class: "muted" }, S.events ? t("wEventsNone") : t("working")), "wide"));
  // The busiest containers, from the per-app numbers the panel already polls.
  const gastam = S.apps.filter((a) => a.installed).map((a) => ({ a, r: resources(a) })).filter((x) => x.r).sort((x, y) => y.r.cpu - x.r.cpu).slice(0, 6);
  cartoes.push(card("♨", t("wTop"), t("mTopHint"), gastam.length
    ? h("div", { class: "mc-tiles" }, ...gastam.map((x) => h("button", { type: "button", class: "mc-tile", onclick: () => openPanel(x.a.id) },
      h("b", {}, x.a.name), h("span", { class: x.r.cpu >= 50 ? "bad" : "" }, `${x.r.cpu.toFixed(1)}%`), h("small", {}, mib(x.r.mem)), barra(x.r.cpu, x.r.cpu >= 50 ? "bad" : "")))) : h("p", { class: "muted" }, t("working")), "wide"));
  if (d.pressure) {
    cartoes.push(card("◔", t("wPressure"), t("wPressureHint"), h("div", {}, ...["cpu", "memory", "io"].filter((k) => d.pressure[k]).map((k) => {
      const some = d.pressure[k].some, full = d.pressure[k].full;
      return h("div", { class: "w-pr" }, linha(t("wPr")[k], pct(some.avg10, some.avg10 < 10 ? 1 : 0)), barra(some.avg10, nivelPressao(some.avg10)),
        h("small", { class: "muted" }, `1 min ${some.avg60.toFixed(1)}% · 5 min ${some.avg300.toFixed(1)}%${full ? ` · full ${full.avg10.toFixed(1)}%` : ""}`));
    }))));
  }
  if (d.io) {
    cartoes.push(card("⇅", t("mDiskIo"), vivo, h("div", {}, linha(t("mRead"), d.io.read_rate === null ? "—" : `${bytes(d.io.read_rate)}/s`), linha(t("mWrite"), d.io.write_rate === null ? "—" : `${bytes(d.io.write_rate)}/s`),
      barras(M.read, Math.max(1, ...(M.read || [1]), ...(M.write || [1]))),
      d.io.busy !== null && d.io.busy !== undefined ? h("div", { class: "w-pr" }, linha(t("mBusy"), pct(d.io.busy)), barra(d.io.busy, d.io.busy > 90 ? "bad" : d.io.busy > 60 ? "warn" : "")) : null)));
  }
  if (d.net) {
    cartoes.push(card("⌗", t("hStat").net, vivo, h("div", {}, grande(`↓ ${mbps(d.net.rx_rate)}`, t("mReceived")), barras(M.rx), linha("↑", mbps(d.net.tx_rate)))));
  }
  if (d.links && d.links.length) {
    const principal = d.links.find((l) => l.state === "up") || d.links[0];
    const outros = d.links.filter((l) => l !== principal);
    cartoes.push(card("⌁", t("wLink"), vivo, h("div", {},
      h("div", { class: "mc-iface" }, h("b", {}, principal.name), h("span", { class: principal.state === "up" ? "ok" : "bad" }, principal.state === "up" ? t("wUp") : t("wDown")),
        h("small", {}, [principal.wireless ? "Wi-Fi" : "Ethernet", principal.speed ? `${principal.speed} Mb/s` : ""].filter(Boolean).join(" · "))),
      ...outros.map((l) => linha(l.name, l.state === "up" ? t("wUp") : t("wDown"))))));
  }
  if (d.disk || (d.filesystems && d.filesystems.length)) {
    const dd = d.disk ? (d.disk.used / d.disk.total) * 100 : null;
    cartoes.push(card("▤", t("mStorage"), t("mStorageHint"), h("div", {},
      d.disk ? h("div", {}, grande(pct(dd), `${bytes(d.disk.total - d.disk.used)} ${t("mFree")}`), barra(dd, dd > 90 ? "bad" : dd > 75 ? "warn" : "")) : null,
      ...(d.filesystems || []).map((f) => { const u = (f.used / f.total) * 100; return h("div", { class: "w-pr" }, linha(f.mount, pct(u), h("small", { class: "muted" }, `${f.type} · ${bytes(f.total)}`)), barra(u, u > 90 ? "bad" : u > 75 ? "warn" : "")); }))));
  }
  if (d.temp !== null && d.temp !== undefined) {
    cartoes.push(card("♨", t("mEnvironment"), vivo, h("div", {}, grande(`${d.temp.toFixed(0)}°C`, t("mTemp")), barra((d.temp / 100) * 100, d.temp >= 85 ? "bad" : d.temp >= 70 ? "warn" : ""),
      linha(t("mFans"), d.fans ? d.fans.map((r) => `${r} rpm`).join(" · ") : t("mUnavailable")))));
  }
  const tn = S.tailnetHealth;
  if (tn && tn.mode !== "local") {
    const sim = (v) => (v === null || v === undefined ? "—" : v ? t("tnYes") : t("tnNo"));
    const marca = (texto, nivel) => h("span", { class: nivel }, texto);
    const corpo = !tn.available ? h("p", { class: "muted" }, t("tnNone")) : h("div", {},
      linha(t("tnState"), marca(tn.state === "Running" ? t("tnConnected") : tn.state, tn.state === "Running" ? "ok" : "bad")),
      linha(t("tnKey"), tn.key_days === null ? t("tnNoExpiry") : marca(t("tnDays")(tn.key_days), tn.key_days <= 14 ? "bad" : "")),
      linha("MagicDNS", sim(tn.magic_dns)), linha("UDP", marca(sim(tn.udp), tn.udp === false ? "bad" : "")), linha("IPv6", sim(tn.ipv6)),
      linha("Relay (DERP)", [tn.relay, tn.latency_ms === null ? "" : `${tn.latency_ms} ms`].filter(Boolean).join(" · ") || "—"),
      tn.https === null ? null : linha(t("tnHttps"), marca(sim(tn.https), tn.https ? "" : "bad")), linha("Tailscale SSH", sim(tn.ssh)),
      tn.certs.length || tn.missing.length ? h("div", { class: "w-pr" }, h("small", { class: "muted" }, t("tnCerts")),
        ...tn.missing.map((n) => linha(n, marca(t("tnMissing"), "bad"))),
        ...tn.certs.map((c) => linha(c.name, marca(c.days !== null ? t("tnDays")(c.days) : c.retry ? t("tnLimit")(c.retry * 1000 > Date.now() ? new Date(c.retry * 1000).toLocaleString() : "") : c.error, c.days === null || c.days <= 14 ? "bad" : "")))) : null,
      ...tn.warnings.map((w) => h("p", { class: "muted" }, w)),
      h("div", { class: "w-foot" }, h("span", { class: "muted" }, S.tailnetBusy ? t("working") : ""),
        h("button", { type: "button", class: "link", onclick: () => { pollTailnet(true); renderMetrics(); } }, t("tnAgain"))));
    cartoes.push(card("⌗", t("tnTitle"), t("tnHint"), corpo));
  }
  const hw = d.host || {};
  cartoes.push(card("⌬", t("mHardware"), null, h("div", {}, linha(t("mCores"), String(d.cpus || "—")), linha("CPU", hw.cpu_model || "—"), linha(t("mBoard"), hw.board || "—"),
    d.mem ? linha(t("hStat").mem, bytes(d.mem.total)) : null)));
  cartoes.push(card("⌂", t("mHost"), null, h("div", {}, linha(t("mName"), hw.name || "—"), linha(t("mSystem"), hw.os || "—"), linha("Kernel", hw.kernel || "—"), linha(t("mArch"), hw.arch || "—"),
    linha("Uptime", d.uptime ? tempoLongo(d.uptime) : "—"))));
  const mine = S.apps.filter((a) => a.installed), st = S.stack || {};
  cartoes.push(card("❖", t("mStack"), S.podman ? `Podman ${S.podman}` : null, h("div", { class: "mc-grid4" },
    ...[[t("tabApps"), mine.length], [t("mRunning"), st.running ?? "—"], [t("mStopped"), st.stopped ?? "—"], [t("mImages"), st.images ?? "—"], [t("mVolumes"), st.volumes ?? "—"], [t("mContainers"), st.containers ?? "—"]]
      .map(([r, v]) => h("div", { class: "mc-num" }, h("small", {}, r), h("b", {}, String(v)))))));
  const vencem = mine.filter((a) => a.trial);
  cartoes.push(card("⏲", t("wTrials"), t("mTrialsHint"), vencem.length ? h("div", {}, ...vencem.map((a) => linha(a.name, trialWhen(a.trial)))) : h("p", { class: "muted" }, t("mNoTrials"))));
  cartoes.push(card("⌫", t("wUnused"), t("mBiggest"), S.unused && S.unused.total
    ? h("div", {}, ...S.unused.images.map((i) => linha(String(i.name).replace(/^(docker\.io|ghcr\.io|lscr\.io|quay\.io)\//, ""), mib(i.size))),
      h("div", { class: "w-foot" }, h("span", { class: "muted" }, t("wUnusedTotal")(S.unused.total, mib(S.unused.rec))), h("button", { type: "button", class: "link", onclick: () => abrirArmazenamento("imgUnused") }, t("cleanOpen"))))
    : h("p", { class: "muted" }, S.unused ? t("mNoUnused") : t("working")), "wide"));
  fill(el, h("div", { class: "mcards" }, ...cartoes));
}

__chunk("metrics");
