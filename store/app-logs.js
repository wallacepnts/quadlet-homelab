"use strict";


function showLogs(unit) {
  closeLogs();
  section(h("h3", {}, unit), unitTabs(unit, "logs"), miniGraficos(unit), logPane(unit));
}

function showHistory(unit) {
  closeLogs();
  const app = S.apps.find((a) => a.units.some((u) => u.unit === unit));
  section(h("h3", {}, unit), unitTabs(unit, "history"), opsPane(app ? app.id : null, false));
}

function renderLogsPage() {
  if (S.view !== "logs") return;
  const aba = S.logTab || "logs";
  const chave = aba === "logs" ? `logs:${S.logSrc || "qh-store"}` : aba === "ops" ? `ops:${S.histApp || ""}` : aba;
  if (S.logMounted === chave) return;
  closeLogs();
  S.logMounted = chave;
  if (aba === "console") { fill($("logs-page"), pageTabs(aba), consolePane("host")); return; }
  if (aba === "ops") { fill($("logs-page"), pageTabs(aba), opsPane(S.histApp, true)); return; }
  if (aba === "events") { fill($("logs-page"), pageTabs(aba), eventsPane()); return; }
  const fonte = S.logSrc || "qh-store";
  const fontes = () => [["qh-store", t("logPanel")], ["system", t("logSystem")],
    ...installed().flatMap((a) => a.units.filter((u) => u.installed).map((u) => [u.unit, a.units.length > 1 ? `${a.name} · ${u.unit}` : a.name]))];
  const sel = h("select", { "aria-label": t("logSource") });
  // The containers of the host come from Podman, once: the list paints at once, and the select takes them in when they arrive
  // (the stream already open is left alone).
  const pintarOpcoes = () => {
    fill(sel, ...fontes().map(([v, r]) => h("option", { value: v }, r)),
      ...((S.ctrNomes || []).length ? [h("optgroup", { label: t("logContainers") }, ...S.ctrNomes.map((n) => h("option", { value: `ctr:${n}` }, n)))] : []));
    sel.value = fonte;
  };
  if (!S.ctrNomes) {
    S.ctrNomes = [];
    api("/api/containers").then((r) => {
      S.ctrNomes = (r.containers || []).filter((c) => c.origin === "external").map((c) => c.name);
      if (S.logMounted === chave) pintarOpcoes();
    }).catch(() => {});
  }
  pintarOpcoes();
  sel.addEventListener("change", () => { S.logSrc = sel.value; S.logMounted = null; renderLogsPage(); });
  fill($("logs-page"), pageTabs("logs"), h("div", { class: "row logsrc" }, h("label", {}, `${t("logSource")} `), sel), logPane(fonte));
}

function showConsole(unit) {
  closeLogs();
  section(h("h3", {}, unit), unitTabs(unit, "console"), consolePane(unit));
}

__chunk("logs");
