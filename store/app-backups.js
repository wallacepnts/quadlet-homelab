"use strict";


// Every backup of every app in one place: filter by app, download, or start the restore (which opens the app's own confirmation).
async function openBackups() {
  if (S.view !== "backups") setView("backups");
  const corpo = $("b-body");
  let b;
  try { b = await api("/api/backups/all"); } catch (e) { return fill(corpo, h("p", { class: "bad" }, String(e.message))); }
  const apps = [...new Set(b.backups.map((x) => x.app))].sort();
  const filtro = h("select", { "aria-label": t("backupsApp") }, h("option", { value: "" }, t("backupsAll")), ...apps.map((id) => h("option", { value: id }, (S.apps.find((a) => a.id === id) || { name: id }).name)));
  const lista = h("div", { class: "bk-list" });
  const desenha = () => {
    const itens = b.backups.filter((x) => !filtro.value || x.app === filtro.value);
    fill(lista, ...(itens.length ? itens.map((x) => {
      const a = S.apps.find((y) => y.id === x.app);
      return h("div", { class: "bk-row" },
        h("div", { class: "bk-app" }, h("strong", {}, a ? a.name : x.app), h("small", { class: "muted" }, x.file)),
        h("span", { class: "muted" }, new Date(x.date * 1000).toLocaleString(S.lang === "pt" ? "pt-BR" : "en")),
        h("span", { class: "muted" }, tamanho(x.size)),
        h("span", { class: "bk-act" },
          h("a", { class: "button ghost", href: `/api/backup/file?app=${encodeURIComponent(x.app)}&file=${encodeURIComponent(x.file)}`, download: x.file }, `⬇ ${t("download")}`),
          a ? h("button", { type: "button", onclick: async () => { openPanel(a.id); await plan("restore", x.file); } }, t("restoreAction"))
            : h("span", { class: "muted", title: t("backupsNoApp") }, "—")));
    }) : [h("p", { class: "muted" }, t("noBackups"))]));
  };
  filtro.addEventListener("change", desenha);
  fill(corpo, h("div", { class: "bk-bar" }, h("label", {}, t("backupsApp"), " ", filtro), h("span", { class: "muted" }, `${t("backupDir")}: ${b.dir}`)), lista);
  desenha();
}

__chunk("backups");
