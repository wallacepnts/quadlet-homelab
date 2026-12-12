"use strict";

async function loadNews(forcar = false) {
  clearTimeout(newsTimer);
  try {
    const r = await api(`/api/news${forcar ? "?refresh=1" : ""}`);
    Object.assign(S.news, { items: r.items, updating: r.updating, checked: r.checked, done: r.done, total: r.total });
  } catch (e) { /* the page keeps what it had */ }
  if (S.view === "news") renderNews();
  if (S.news.updating && S.view === "news") newsTimer = setTimeout(() => loadNews(), 3000);
}
function renderNews() {
  const pg = $("news-page");
  const porId = new Map(S.apps.map((a) => [a.id, a]));
  const itens = S.news.items.filter((i) => porId.has(i.app)).filter((i) => S.news.only === "all" || porId.get(i.app).installed);
  const seg = (v, rot) => h("button", { type: "button", "aria-pressed": String(S.news.only === v), onclick: () => { S.news.only = v; renderNews(); } }, rot);
  const status = S.news.updating ? t("newsBusy")(S.news.done, S.news.total) : t("newsChecked")(haTempo(S.news.checked));
  fill(pg, h("div", { class: "newsbar" }, h("div", { class: "seg" }, seg("all", t("newsAll")), seg("installed", t("newsMine"))), h("span", { class: "sp" }),
      h("span", { class: "muted" }, status), h("button", { type: "button", class: "ghost", onclick: () => loadNews(true), disabled: S.news.updating }, t("newsRefresh"))),
    ...(itens.length ? itens.map((i) => newsItem(i, porId.get(i.app))) : [h("p", { class: "muted" }, S.news.updating ? t("newsBusy")(S.news.done, S.news.total) : t("newsEmpty"))]));
}

__chunk("news");
