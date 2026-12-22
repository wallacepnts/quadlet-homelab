// Drives a real Chromium through the store over the DevTools protocol, takes screenshots and
// reports anything the browser logged (errors, CSP violations). No dependencies: Node's own WebSocket.
//
//     node store/test/browser.js <base-url> <credentials-file> <out-dir> [real|sandbox]   (the file: user name on line 1, password on line 2)
//
//   real     (default) reads and previews only — it never applies a customization, installs or removes.
//   sandbox  also applies and reverts a customization; point it ONLY at a store started with --prefix.
//
// Screenshots go to <out-dir>. Hostnames of the tailnet are masked in what is printed.
const { spawn } = require("child_process");
const fs = require("fs");
const http = require("http");
const [BASE, TOKEN_FILE, OUT, MODO = "real"] = process.argv.slice(2);
const PORT = 9333, PERFIL = fs.mkdtempSync("/tmp/qh-browser-");
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));
const getJSON = (url) => new Promise((res, rej) => http.get(url, (r) => { let d = ""; r.on("data", (c) => d += c); r.on("end", () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on("error", rej));
const mascara = (s) => String(s).replace(/[a-z0-9-]+\.ts\.net/g, "<your-tailnet>.ts.net");

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const chrome = spawn("/usr/bin/chromium", ["--headless=new", `--remote-debugging-port=${PORT}`, `--user-data-dir=${PERFIL}`,
    "--window-size=1280,900", "--no-first-run", "--disable-gpu", "--hide-scrollbars", "about:blank"], { stdio: "ignore" });
  let alvos;
  for (let i = 0; i < 50; i++) { try { alvos = await getJSON(`http://127.0.0.1:${PORT}/json/list`); if (alvos.length) break; } catch (e) {} await esperar(200); }
  const ws = new WebSocket(alvos.find((a) => a.type === "page").webSocketDebuggerUrl);
  await new Promise((r) => (ws.onopen = r));
  let id = 0; const pend = new Map(); const erros = [];
  ws.onmessage = (m) => {
    const d = JSON.parse(m.data);
    if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); return; }
    if (d.method === "Runtime.exceptionThrown") erros.push("EXCEÇÃO: " + (d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text));
    if (d.method === "Runtime.consoleAPICalled" && ["error", "warning"].includes(d.params.type)) erros.push(`console.${d.params.type}: ` + d.params.args.map((a) => a.value ?? a.description).join(" "));
    if (d.method === "Log.entryAdded" && ["error", "warning"].includes(d.params.entry.level)) erros.push(`log ${d.params.entry.level}: ${d.params.entry.text.slice(0, 110)} @ ${d.params.entry.url || ""}:${d.params.entry.lineNumber ?? ""}`.slice(0, 260));
  };
  const send = (method, params = {}) => new Promise((res) => { const i = ++id; pend.set(i, res); ws.send(JSON.stringify({ id: i, method, params })); });
  const ev = async (expr) => { const r = await send("Runtime.evaluate", { expression: expr, returnByValue: true, awaitPromise: true }); return r.result?.result?.value; };
  const ate = async (expr, ms = 20000) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { if (await ev(expr)) return true; await esperar(250); } return false; };
  const foto = async (nome) => { const r = await send("Page.captureScreenshot", { format: "png" }); fs.writeFileSync(`${OUT}/${nome}.png`, Buffer.from(r.result.data, "base64")); console.log("foto", nome); };
  const ir = async (url) => { await send("Page.navigate", { url }); await esperar(400); await ate("document.readyState === 'complete'"); };
  const fim = async () => { console.log("\n=== erros e avisos do navegador:", erros.length); [...new Set(erros)].forEach((e) => console.log(" ", e)); ws.close(); chrome.kill(); await esperar(800); fs.rmSync(PERFIL, { recursive: true, force: true, maxRetries: 5 }); process.exit(0); };
  for (const d of ["Page", "Runtime", "Log", "Network"]) await send(d + ".enable");

  const abrir = (nome) => ev(`(() => { const c = [...document.querySelectorAll('.card')].find((x) => x.querySelector('h3').textContent === ${JSON.stringify(nome)}); if (!c) return false; const m = c.querySelector('.more'); if (m) { m.click(); const g = [...document.querySelectorAll('#ctx .it')].find((x) => x.textContent === 'Gerenciar'); if (g) { g.click(); return true; } } (c.querySelector('.store-open, .tile-open') || c).click(); return true; })()`);
  const botao = (texto) => ev(`(() => { const b = [...document.querySelectorAll('#panel button')].find((x) => x.textContent === ${JSON.stringify(texto)}); if (!b) return false; b.click(); return true; })()`);
  const tab = async (idt) => { await ev(`document.getElementById('${idt}').click()`); await esperar(500); };
  const grupo = (titulo) => `[...document.querySelectorAll('.cust-group')].find((x) => x.querySelector('h4').textContent.startsWith(${JSON.stringify(titulo)}))`;
  const maisLinha = (titulo) => ev(`(() => { const g = ${grupo(titulo)}; g.querySelector('h4 button').click(); return g.querySelectorAll('.cust-row').length; })()`);
  const poeLinha = (titulo, i, valores) => ev(`(() => { const r = ${grupo(titulo)}.querySelectorAll('.cust-row')[${i}]; const ins = r.querySelectorAll('input'); ${JSON.stringify(valores)}.forEach((v, k) => { ins[k].value = v; ins[k].dispatchEvent(new Event('input', { bubbles: true })); ins[k].dispatchEvent(new Event('change', { bubbles: true })); }); return ins.length; })()`);
  const clicaForm = (texto) => ev(`(() => { const b = [...document.querySelectorAll('#custom button')].find((x) => x.textContent === ${JSON.stringify(texto)}); if (!b) return false; b.click(); return true; })()`);
  // the preview button turns into "Hide" once it is open: hide first, so that each call shows what the form holds now
  const previa = async () => { await clicaForm("Esconder o que será escrito"); await esperar(200); return clicaForm("Ver o que será escrito"); };
  const formTexto = () => ev("document.getElementById('custom').textContent");

  // login: a wrong password first, through the real form, then the real one; a panel with no account yet asks to make it
  await ir(`${BASE}/login`);
  const [usuario, senha] = fs.readFileSync(TOKEN_FILE, "utf8").trim().split("\n");
  const preenche = (campos) => ev(`(() => { const c = ${JSON.stringify(campos)}; for (const [k, v] of Object.entries(c)) document.getElementById(k).value = v; document.querySelector('form').submit(); })()`);
  if (await ev("!!document.getElementById('password2')")) {
    await preenche({ username: usuario, password: senha, password2: senha });
  } else {
    await preenche({ username: usuario, password: "errada-errada" });
    await esperar(1800); await ate("document.readyState === 'complete'");
    console.log("após senha errada:", await ev("location.pathname + location.search"), "| aviso:", await ev("(document.querySelector('.erro')||{}).textContent"));
    await preenche({ username: usuario, password: senha });
  }
  await esperar(800);
  console.log("grade carregou:", await ate("document.querySelectorAll('.card').length > 0"), "| azulejos:", await ev("document.querySelectorAll('.tile').length"));
  await esperar(2500);

  if (MODO === "progresso") {
    // sandbox only: installs HomeBox through the panel and looks at the progress
    await esperar(1500);
    await ev("location.hash = '#store'"); await esperar(800);
    await ev("(() => { const c = [...document.querySelectorAll('.card, #grid button, #grid .row, #grid > *')].find((x) => /HomeBox/i.test(x.textContent)); (c.querySelector('.store-open, .tile-open') || c).click(); })()"); await esperar(1500);
    await ev("[...document.querySelectorAll('#p-actions button')].find((b) => b.textContent.trim().startsWith('Instalar')).click()"); await esperar(1500);
    await ev("(() => { for (const i of document.querySelectorAll('#p-form input[data-secret]')) i.value = 'tskey-auth-test'; })()");
    await ev("[...document.querySelectorAll('#p-form button')].find((b) => /Instalar agora/.test(b.textContent)).click()"); await esperar(4500);
    await foto("98-instalando");
    console.log("janela:", await ev("(() => { const d = document.getElementById('install'); return d.open + ' | ' + document.getElementById('i-title').textContent + ' | ' + document.getElementById('i-progress').textContent.replace(/\\s+/g, ' ').slice(0, 160) + ' | ' + document.getElementById('i-bg').textContent; })()"));
    console.log("progresso:", await ev("document.getElementById('p-progress').hidden ? 'oculto' : document.getElementById('p-progress').textContent.replace(/\\s+/g, ' ').slice(0, 300)"));
    await ev("document.getElementById('p-progress').scrollIntoView()"); await esperar(300);
    await foto("98-progresso");
  }

  if (MODO === "fase15") {
    // reads only: health tab, what really runs, the list of images
    await ate("document.querySelectorAll('.tile').length > 0", 15000); await esperar(2000);
    await ev("(() => { const t = [...document.querySelectorAll('.tile')].find((x) => /Actual/.test(x.textContent)); t.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, clientX: 300, clientY: 300 })); })()"); await esperar(400);
    await ev("[...document.querySelectorAll('#ctx button')].find((b) => /Gerenciar/.test(b.textContent)).click()"); await esperar(1200);
    console.log("botões da unit:", await ev("[...document.querySelectorAll('#p-units button')].map((b) => b.textContent.trim()).join(' | ')"));
    await ev("[...document.querySelectorAll('#p-units button')].find((b) => b.textContent.trim() === 'Saúde').click()"); await esperar(1200);
    console.log("saúde:", await ev("document.getElementById('p-section').textContent.replace(/\\s+/g, ' ').slice(0, 260)"));
    await ev("document.getElementById('p-section').scrollIntoView()"); await esperar(300); await foto("95-saude");
    await ev("[...document.querySelectorAll('#p-units button')].find((b) => b.textContent.trim() === 'Detalhes').click()"); await esperar(1200);
    console.log("detalhes:", await ev("document.getElementById('p-section').textContent.replace(/\\s+/g, ' ').slice(0, 300)"));
    await ev("document.getElementById('p-section').scrollIntoView()"); await esperar(300); await foto("96-detalhes");
    await ev("document.getElementById('p-close').click()"); await esperar(300);
    await ev("document.getElementById('tab-storage').click()"); await esperar(3500);
    console.log("imagens:", await ev("document.querySelectorAll('#storage-page table.stg tr').length + ' linhas'"));
    await ev("document.querySelector('#storage-page .stg-tabs').scrollIntoView()"); await esperar(300); await foto("97-imagens");
  }

  if (MODO === "abas") {
    // reads only: the manager of an installed app, tab by tab
    await ate("document.querySelectorAll('.tile').length > 0", 15000); await esperar(2000);
    await ev("(() => { const t = [...document.querySelectorAll('.tile')].find((x) => /Actual/.test(x.textContent)); t.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, clientX: 300, clientY: 300 })); })()"); await esperar(400);
    await ev("[...document.querySelectorAll('#ctx button')].find((b) => /Gerenciar/.test(b.textContent)).click()"); await esperar(1200);
    console.log("topo:", await ev("[...document.querySelectorAll('#p-actions button, #p-actions a')].map((b) => b.textContent.trim()).join(' | ')"));
    console.log("abas:", await ev("[...document.querySelectorAll('#p-tabs button')].map((b) => b.textContent.trim()).join(' | ')"));
    await foto("98-aba-resumo");
    await ev("[...document.querySelectorAll('#p-tabs button')].find((b) => b.textContent.trim() === 'Configurar').click()"); await esperar(600); await foto("99-aba-configurar");
    await ev("[...document.querySelectorAll('#p-tabs button')].find((b) => b.textContent.trim() === 'Backups').click()"); await esperar(1500); await foto("99-aba-backups");
  }

  if (MODO === "categorias") {
    // reads only: the store's side bar of groups and categories, with the mouse, the keyboard and in both colour schemes
    await esperar(2500);
    await ev("[...document.querySelectorAll('nav button, aside button, .side button')].find((b) => /^Loja/.test(b.textContent.trim())).click()"); await esperar(1500);
    const rail = (js) => ev(js);
    const total = await rail("document.querySelectorAll('#grid .card').length");
    console.log("grupos:", await rail("[...document.querySelectorAll('#groups .grp-name:not(.all)')].map((b) => b.textContent.trim()).join(' | ')"));
    console.log("todos fechados:", await rail("[...document.querySelectorAll('#groups .chev')].every((b) => b.getAttribute('aria-expanded') === 'false')"), "| cartões:", total);
    // the keyboard: focus the first arrow, Enter opens its group, Tab reaches the group's name, then its categories
    const tecla = async (key, code, vk) => { await send("Input.dispatchKeyEvent", { type: "keyDown", key, code, windowsVirtualKeyCode: vk, text: key === "Enter" ? "\r" : undefined }); await send("Input.dispatchKeyEvent", { type: "keyUp", key, code, windowsVirtualKeyCode: vk }); await esperar(200); };
    await rail("document.querySelector('#groups .chev').focus()");
    await tecla("Enter", "Enter", 13);
    console.log("Enter na seta abre o grupo:", await rail("document.querySelector('#groups .chev').getAttribute('aria-expanded')"));
    await tecla("Tab", "Tab", 9);
    console.log("Tab leva ao nome do grupo:", await rail("document.activeElement.className + ' | ' + document.activeElement.textContent.trim().replace(/\\s+/g, ' ')"));
    await tecla("Tab", "Tab", 9);
    console.log("Tab leva à primeira categoria:", await rail("document.activeElement.className + ' | ' + document.activeElement.textContent.trim().replace(/\\s+/g, ' ')"));
    await tecla("Enter", "Enter", 13); await esperar(400);
    const filtrados = await rail("document.querySelectorAll('#grid .card').length");
    console.log("Enter na categoria filtra:", filtrados, "cartões (de", total + ") sob", JSON.stringify(await rail("document.querySelector('#home .title-text').textContent")), "| marcada:", await rail("document.querySelector('#groups .cat[aria-pressed=true]') ? 'sim' : 'não'"));
    console.log("nomes acessíveis (botões sem texto nem aria-label):", await rail("[...document.querySelectorAll('#groups button')].filter((b) => !b.textContent.trim() && !b.getAttribute('aria-label')).length"));
    console.log("seta:", await rail("(() => { const b = document.querySelector('#groups .chev'); return b.getAttribute('aria-label') + ' | ' + Math.round(b.getBoundingClientRect().width) + 'x' + Math.round(b.getBoundingClientRect().height); })()"));
    for (const esquema of ["light", "dark"]) {
      await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: esquema }] }); await esperar(500);
      await foto(`99-loja-categorias-${esquema}`);
    }
    await send("Emulation.setEmulatedMedia", { features: [] });
    await rail("document.querySelector('#groups .all').click()"); await esperar(300);
    console.log("Todos os apps volta a", await rail("document.querySelectorAll('#grid .card').length"), "cartões");
  }

  if (MODO === "loja") {
    // reads only: the store screen of an app that is not installed
    await esperar(2500);
    await ev("[...document.querySelectorAll('nav button, aside button, .side button')].find((b) => /^Loja/.test(b.textContent.trim())).click()"); await esperar(1500);
    console.log("cartões:", await ev("document.querySelectorAll('#grid .card, .card').length"));
    await ev("(() => { const c = [...document.querySelectorAll('.card')].find((x) => x.querySelector('.get:not(.got)') && /Copyparty/i.test(x.textContent)); (c.querySelector('.store-open, .tile-open') || c).click(); })()"); await esperar(4000);
    console.log("filhos:", await ev("[...document.getElementById('panel').children].map((e) => { const r = e.getBoundingClientRect(); return e.id + ':' + Math.round(r.top) + '-' + Math.round(r.bottom); }).filter((x) => !/:0-0$/.test(x)).join(' ')"));
    console.log("grade:", await ev("(() => { const d = document.getElementById('panel'), c = getComputedStyle(d); const r = d.getBoundingClientRect(); return c.gridTemplateRows + ' | ' + Math.round(r.top) + '-' + Math.round(r.bottom) + ' | pad ' + c.paddingBottom + ' | minH ' + c.minHeight + ' | h ' + c.height + ' | over ' + d.scrollHeight; })()"));
    await foto("97-loja-app");
    await ev("document.querySelector('#p-actions .split-arrow').click()"); await esperar(400); await foto("97-setinha");
    await ev("document.body.click()"); await esperar(200);
    console.log("galeria:", await ev("(() => { const f = document.querySelector('#p-shots .shots'); return 'barra: ' + (f.offsetHeight - f.clientHeight) + ' | setas visíveis: ' + [...document.querySelectorAll('#p-shots .g-arrow')].filter((b) => !b.hidden).length; })()"));
    await ev("document.querySelector('#p-shots .g-right').click()"); await esperar(900); await foto("97-galeria-seta");
    console.log("seta:", await ev("(() => { const r = document.querySelector('#p-shots .g-arrow:not([hidden])').getBoundingClientRect(); return Math.round(r.width) + 'x' + Math.round(r.height); })()"));
    await foto("97-seta-circulo");
    console.log("seta centro:", await ev("(() => { const b = document.querySelector('#p-shots .g-arrow:not([hidden])'); const r = b.getBoundingClientRect(); return Math.round(r.left + r.width / 2) + ',' + Math.round(r.top + r.height / 2); })()"));
    { const r = await ev("(() => { const b = document.querySelector('#p-shots .g-arrow:not([hidden])').getBoundingClientRect(); return { x: b.left - 12, y: b.top - 12, width: b.width + 24, height: b.height + 24 }; })()");
      const c = await send("Page.captureScreenshot", { format: "png", clip: { ...r, scale: 6 } }); fs.writeFileSync(`${OUT}/97-seta-zoom.png`, Buffer.from(c.result.data, "base64")); }
    await ev("document.querySelector('#p-shots .shots a').click()"); await esperar(800); await foto("97-lightbox");
    console.log("lightbox:", await ev("document.getElementById('lightbox').open + ' ' + document.getElementById('lb-count').textContent"));
    await ev("document.getElementById('lb-close').click()"); await esperar(300);
    await send("Input.dispatchMouseEvent", { type: "mousePressed", x: 20, y: 400, button: "left", clickCount: 1 }); await send("Input.dispatchMouseEvent", { type: "mouseReleased", x: 20, y: 400, button: "left", clickCount: 1 }); await esperar(400);
    console.log("painel aberto depois do clique fora:", await ev("document.getElementById('panel').open"));
  }

  if (MODO === "remover") {
    // reads only: opens the removal form of an installed app and looks at it; never confirms
    await esperar(2500);
    await ev("(() => { const t = [...document.querySelectorAll('.tile')].find((x) => /Copyparty/i.test(x.textContent)); t.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, clientX: 300, clientY: 300 })); })()"); await esperar(400);
    await ev("[...document.querySelectorAll('#ctx button')].find((b) => /Gerenciar/.test(b.textContent)).click()"); await esperar(1200);
    await ev("document.querySelector('#p-danger button').click()"); await esperar(1500);
    console.log("form:", await ev("(() => { const f = document.getElementById('p-form'); const r = f.getBoundingClientRect(); return 'hidden=' + f.hidden + ' | ' + Math.round(r.top) + '-' + Math.round(r.bottom) + ' | ' + f.textContent.replace(/\\s+/g, ' ').slice(0, 200); })()"));
    console.log("status:", await ev("document.getElementById('p-status').hidden ? 'oculto' : document.getElementById('p-status').textContent"));
    await foto("96-remover");
    await ev("document.getElementById('purge').click()"); await esperar(300);
    console.log("confirmar desligado:", await ev("[...document.querySelectorAll('#p-form button')].find((b) => /Confirmar/.test(b.textContent)).disabled"));
    await foto("96-remover-purge-real");
  }

  if (MODO === "remover-sandbox") {
    // sandbox only: removes an installed app with its data, typing the name
    await esperar(2500);
    await ev("(() => { const t = [...document.querySelectorAll('.tile')].find((x) => /HomeBox/i.test(x.textContent)); t.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, clientX: 300, clientY: 300 })); })()"); await esperar(400);
    await ev("[...document.querySelectorAll('#ctx button')].find((b) => /Gerenciar/.test(b.textContent)).click()"); await esperar(1200);
    await ev("document.querySelector('#p-danger button').click()"); await esperar(1200);
    await ev("document.getElementById('purge').click()"); await esperar(300);
    await ev("(() => { const i = document.getElementById('purge-confirm'); i.value = 'homebox'; i.dispatchEvent(new Event('input', { bubbles: true })); })()");
    await foto("96-remover-purge");
    await ev("[...document.querySelectorAll('#p-form button')].find((b) => /Confirmar/.test(b.textContent)).click()"); await esperar(4000);
    console.log("status:", await ev("document.getElementById('p-status').hidden ? 'oculto' : document.getElementById('p-status').textContent"));
    console.log("saida:", await ev("document.getElementById('p-out').textContent.slice(-300)"));
    await foto("96-removido");
  }

  if (MODO === "loja-instalado") {
    // reads only: an installed app opened from the Store
    await esperar(2500);
    await ev("[...document.querySelectorAll('nav button, aside button, .side button')].find((b) => /^Loja/.test(b.textContent.trim())).click()"); await esperar(1500);
    await ev("(() => { const c = [...document.querySelectorAll('.card')].find((x) => x.querySelector('.get.got') && /Actual/.test(x.textContent)); (c.querySelector('.store-open, .tile-open') || c).click(); })()"); await esperar(2500);
    console.log("acoes:", await ev("[...document.querySelectorAll('#p-actions button, #p-actions a')].map((b) => b.textContent.trim()).join(' | ')"));
    await foto("97-loja-instalado");
    console.log("alinhamento:", await ev("(() => { const k = [...document.querySelectorAll('#p-actions .facts .kv')]; return k.map((r) => getComputedStyle(r.lastChild).textAlign + ':' + Math.round(r.lastChild.getBoundingClientRect().right)).join(' '); })()"));
    console.log("cartao:", await ev("document.getElementById('p-actions').textContent.replace(/\\s+/g, ' ').slice(-170)"));
    await ev("document.getElementById('p-close').click()"); await esperar(300);
    await ev("(() => { const c = [...document.querySelectorAll('.card')].find((x) => /Vaultwarden|Immich/i.test(x.textContent)); (c.querySelector('.store-open, .tile-open') || c).click(); })()"); await esperar(3500);
    console.log("cartao2:", await ev("document.getElementById('p-name').textContent + ' | ' + document.getElementById('p-actions').textContent.replace(/\\s+/g, ' ').slice(-190)"));
    await foto("97-loja-requer");
    await ev("document.getElementById('p-close').click()"); await esperar(300);
    await ev("(() => { const c = [...document.querySelectorAll('.card')].find((x) => /Actual/.test(x.textContent)); (c.querySelector('.store-open, .tile-open') || c).click(); })()"); await esperar(1500);
    await ev("document.querySelector('#p-actions .split-arrow').click()"); await esperar(400);
    await ev("[...document.querySelectorAll('.split-menu button')].find((b) => /^Nova inst/.test(b.textContent)).click()"); await esperar(500);
    console.log("instancia:", await ev("(() => { const i = document.querySelector('#p-section input'); return i.value + ' | ' + document.querySelector('#p-section .help').textContent; })()"));
    await foto("97-instancia-nome");
  }

  if (MODO === "fechar") {
    // reads only: where the close button sits in each window
    await esperar(2500);
    const pos = async (dlg, btn) => ev(`(() => { const d = document.getElementById('${dlg}'), b = document.getElementById('${btn}'); const r = d.getBoundingClientRect(), x = b.getBoundingClientRect(); return '${dlg}: topo +' + Math.round(x.top - r.top) + ' direita -' + Math.round(r.right - x.right) + ' (' + Math.round(x.width) + 'x' + Math.round(x.height) + ')'; })()`);
    await ev("[...document.querySelectorAll('nav button, aside button, .side button')].find((b) => /^Loja/.test(b.textContent.trim())).click()"); await esperar(1200);
    await ev("(() => { const c = [...document.querySelectorAll('.card')].find((x) => x.querySelector('.get:not(.got)')); (c.querySelector('.store-open') || c).click(); })()"); await esperar(2500);
    console.log(await pos("panel", "p-close")); await foto("95-fechar-loja");
    await ev("document.getElementById('p-close').click()"); await esperar(300);
    await ev("[...document.querySelectorAll('nav button, aside button, .side button')].find((b) => /^Meus/.test(b.textContent.trim())).click()"); await esperar(800);
    await ev("(() => { const t = [...document.querySelectorAll('.tile')][0]; t.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, clientX: 300, clientY: 300 })); })()"); await esperar(400);
    await ev("[...document.querySelectorAll('#ctx button')].find((b) => /Gerenciar/.test(b.textContent)).click()"); await esperar(1500);
    console.log(await pos("panel", "p-close")); await foto("95-fechar-gerenciar");
    await ev("document.getElementById('p-close').click()"); await esperar(300);
    await ev("document.getElementById('files-btn').click()"); await esperar(2500); await foto("95-pagina-arquivos");
    await ev("document.getElementById('settings-btn').click()"); await esperar(2000); await foto("95-pagina-configuracoes");
    console.log("paginas:", await ev("document.getElementById('files-page').hidden + ' | ' + document.getElementById('settings-page').hidden + ' | ' + document.getElementById('page-title').textContent"));
  }

  if (MODO === "estilo") {
    await esperar(2000);
    for (const id of ["panel", "bulk", "install"]) {
      console.log(id, await ev(`(() => { const c = getComputedStyle(document.getElementById('${id}')); return [c.width, c.maxHeight, c.borderTopWidth, c.borderRadius, c.padding, c.overflowY, c.boxShadow.slice(0, 40)].join(' | '); })()`));
    }
  }

  if (MODO === "instancia-fechar") {
    // reads only: open the new-instance sheet and close it; the draft must be gone from the cache
    await esperar(2500);
    await ev("(() => { const a = S.apps.find((x) => x.id === 'any-sync-bundle'); S.current = a.id; showInstanceSheet(a); })()"); await esperar(4000);
    console.log("aberto:", await ev("document.getElementById('custom').open"));
    await ev("document.getElementById('custom').close()"); await esperar(2500);
  }

  if (MODO === "instancia-env") {
    // reads only: the new-instance sheet of any-sync-bundle (a draft in the user's cache, dropped on close), the mode chosen, the .env it would write
    await esperar(2500);
    await ev("(() => { const a = S.apps.find((x) => x.id === 'any-sync-bundle'); S.current = a.id; showInstanceSheet(a); })()"); await esperar(5000);
    console.log("select:", await ev("[...document.querySelectorAll('#custom select')].map((s) => s.getAttribute('aria-label')).join(' | ')"));
    await ev("(() => { const s = [...document.querySelectorAll('#custom select')].find((x) => /rodar|run/i.test(x.getAttribute('aria-label'))); s.value = 'external'; s.dispatchEvent(new Event('change', { bubbles: true })); })()"); await esperar(5000);
    console.log("containers:", await ev("[...document.querySelectorAll('#c-tabs button')].map((b) => b.textContent).join(' | ')"));
    await ev("[...document.querySelectorAll('#custom .cust-secs button')].find((b) => b.textContent === 'Dados').click()"); await esperar(500);
    console.log("env:", await ev("[...document.querySelectorAll('#custom .env-name')].map((i) => i.value).join(' | ')"));
    await foto("99-instancia-env");
    await ev("[...document.querySelectorAll('#custom .cust-secs button')].find((b) => b.textContent === 'Avançado').click()"); await esperar(500);
    console.log("modo acrescenta:", await ev("(document.querySelector('#custom .mode-text') || {}).textContent"));
    await foto("99-instancia-modo");
    await ev("document.getElementById('custom').close()"); await esperar(800);
  }

  if (MODO === "secoes") {
    // reads only: the sections of the custom install sheet of an app that is not installed (never saves)
    await esperar(2500);
    await ev("(() => { const a = S.apps.find((x) => x.id === (window.__app || 'immich') && !x.instance_of) || S.apps.find((x) => !x.installed && !x.instance_of && !x.deprecated && x.id !== 'tsdproxy'); S.current = a.id; showCustom(a, null, true); })()"); await esperar(4000);
    console.log("abas:", await ev("[...document.querySelectorAll('#custom .cust-secs button')].map((b) => b.textContent).join(' | ')"));
    for (const nome of ["Geral", "Acesso", "Dados", "Recursos", "Avançado"]) {
      await ev(`[...document.querySelectorAll('#custom .cust-secs button')].find((b) => b.textContent === '${nome}').click()`); await esperar(500);
      await foto(`98-secao-${nome.toLowerCase()}`);
    }
    // a change: the image field, then the dot, the bar and the count
    await ev("[...document.querySelectorAll('#custom .cust-secs button')].find((b) => b.textContent === 'Geral').click()"); await esperar(300);
    await ev("(() => { const i = document.querySelector('#custom input[aria-label=\"Versão (tag)\"]'); i.value = '1.0.0-teste'; i.dispatchEvent(new Event('input', { bubbles: true })); })()"); await esperar(1500);
    await ev("[...document.querySelectorAll('#c-tabs button')][1] && [...document.querySelectorAll('#c-tabs button')][1].click()"); await esperar(500);
    console.log("containers:", await ev("[...document.querySelectorAll('#c-tabs button')].map((b) => b.textContent).join(' | ')"));
    await foto("98-containers");
    await ev("(() => { const i = document.querySelector('#custom input[aria-label=\"Versão (tag)\"]'); i.value = '99'; i.dispatchEvent(new Event('input', { bubbles: true })); })()"); await esperar(1200);
    await foto("98-container-aviso");
    await foto("98-secao-alterada");
    console.log("rodapé:", await ev("document.getElementById('c-foot').textContent"));
    await ev("document.getElementById('custom').close()");
  }

  if (MODO === "personalizada") {
    // reads only: the custom install sheet of an app that is not installed (never saves)
    await esperar(2500);
    await ev("[...document.querySelectorAll('nav button, aside button, .side button')].find((b) => /^Loja/.test(b.textContent.trim())).click()"); await esperar(1200);
    await ev("(() => { const c = [...document.querySelectorAll('.card')].find((x) => x.querySelector('.get:not(.got)')); (c.querySelector('.store-open, .tile-open') || c).click(); })()"); await esperar(2500);
    await ev("document.querySelector('#p-actions .split-arrow').click()"); await esperar(300);
    await ev("[...document.querySelectorAll('.split-menu button')].find((b) => /personalizada/i.test(b.textContent)).click()"); await esperar(4000);
    // the sections of the sheet: each tab, one at a time (a photo of each)
    console.log("abas:", await ev("[...document.querySelectorAll('#custom .cust-secs button')].map((b) => b.textContent).join(' | ')"));
    for (const nome of ["Geral", "Acesso", "Dados", "Recursos", "Avançado"]) {
      await ev(`[...document.querySelectorAll('#custom .cust-secs button')].find((b) => b.textContent === '${nome}').click()`); await esperar(500);
      await foto(`97-secao-${nome.toLowerCase()}`);
    }
    await ev("[...document.querySelectorAll('#custom .cust-secs button')].find((b) => b.textContent === 'Acesso').click()"); await esperar(300);
    console.log("web-ui:", await ev("[...document.querySelectorAll('#custom .web-net')].map((e) => e.textContent).join(' | ')"));
    await ev("document.querySelector('#custom .web-ui').scrollIntoView({block: 'center'})"); await esperar(300);
    await foto("97-webui-duas");
    console.log("rede:", await ev("(() => { const i = document.querySelector('#custom input[aria-label=\"Rede\"]'); return i ? i.value + ' | combo ' + !!i.closest('.combo') : 'sem campo'; })()"));
    await ev("document.querySelector('#custom input[aria-label=\"Rede\"]').scrollIntoView({block: 'center'})"); await esperar(300);
    await foto("97-rede-combo");
    await ev("[...document.querySelectorAll('#custom .cust-secs button')].find((b) => b.textContent === 'Geral').click()"); await esperar(400);   // the image field is on the General tab
    { // real clicks: after the text (at the top, at the bottom) the caret goes to the end; on the text it stays where it was clicked
      const caixa = await ev("(() => { const i = document.querySelector('#custom input[aria-label=\"Imagem do contêiner\"]'); i.scrollIntoView({block: 'center'}); const r = i.getBoundingClientRect(); return { l: r.left, t: r.top, w: r.width, h: r.height, n: i.value.length }; })()");
      const clique = async (x, y) => { await send("Input.dispatchMouseEvent", { type: "mousePressed", x, y, button: "left", clickCount: 1 }); await send("Input.dispatchMouseEvent", { type: "mouseReleased", x, y, button: "left", clickCount: 1 }); await esperar(150); };
      const pos = async () => ev("document.querySelector('#custom input[aria-label=\"Imagem do contêiner\"]').selectionStart");
      await clique(caixa.l + caixa.w - 12, caixa.t + 3);
      console.log("caret depois do texto, no alto:", await pos(), "de", caixa.n);
      await clique(caixa.l + 20, caixa.t + caixa.h / 2);
      console.log("caret sobre o texto (início):", await pos());
      await clique(caixa.l + caixa.w - 12, caixa.t + caixa.h - 3);
      console.log("caret depois do texto, embaixo:", await pos(), "de", caixa.n);
    }
    console.log("tags:", await ev("[...document.querySelectorAll('#custom datalist option')].slice(0, 6).map((o) => o.value).join(' ') + ' (' + document.querySelectorAll('#custom datalist option').length + ')'"));
    console.log("campos:", await ev("[...document.querySelectorAll('#custom input[aria-label=\"Imagem do contêiner\"], #custom input[aria-label=\"Versão (tag)\"]')].map((i) => i.value + '|' + i.placeholder + '|' + i.readOnly).join(' ; ')"));
    await ev("document.querySelector('#custom .combo-arrow').click()"); await esperar(400);
    console.log("lista:", await ev("document.querySelectorAll('#custom .combo-list li').length + ' versões; campo = ' + document.querySelector('#custom input[aria-label=\"Versão (tag)\"]').value"));
    await ev("document.documentElement.setAttribute('data-theme', 'dark')"); await esperar(400);
    console.log("estilos:", await ev("[...document.querySelectorAll('#custom form.cust > .cust-two input, #custom form.cust > label input, #custom .look > label input')].slice(0, 4).map((i) => { const c = getComputedStyle(i); return (i.getAttribute('aria-label') || i.value) + ' => bg ' + c.backgroundColor + ' | borda ' + c.borderTopColor + ' ' + c.borderTopWidth + ' | cor ' + c.color + ' | h ' + c.height + ' | raio ' + c.borderRadius; }).join('\\n')"));
    await foto("97-personalizada");
    await ev("document.querySelector('#custom .combo-arrow').click()"); await esperar(200);
    await ev("document.getElementById('c-body').scrollTo(0, 0)"); await esperar(300);
    await foto("97-personalizada-topo");
  }

  if (MODO === "aparencia") {
    // reads only: the Appearance tab of an installed app (nothing is saved)
    await esperar(2500);
    await ev("(() => { const t = [...document.querySelectorAll('.tile')].find((x) => /Actual/.test(x.textContent)); t.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, clientX: 300, clientY: 300 })); })()"); await esperar(400);
    await ev("[...document.querySelectorAll('#ctx button')].find((b) => /Gerenciar/.test(b.textContent)).click()"); await esperar(1200);
    await ev("[...document.querySelectorAll('#p-tabs button')].find((b) => b.textContent.trim() === 'Configurar').click()"); await esperar(500);
    await ev("[...document.querySelectorAll('#p-section button')].find((b) => /^Personalizar/.test(b.textContent)).click()"); await esperar(2500);
    console.log("abas:", await ev("[...document.querySelectorAll('#c-tabs button')].map((b) => b.textContent).join(' | ')"));
    await ev("document.querySelector('#c-body select[aria-label=\"Abrir por\"]').scrollIntoView()"); await esperar(300);
    console.log("abrir por:", await ev("[...document.querySelectorAll('#c-body select[aria-label=\"Abrir por\"] option')].map((o) => o.textContent).join(' | ')"));
    await foto("97-webui");
    console.log("icone:", await ev("document.querySelector('#c-body input[aria-label=\"URL do ícone\"]').value"));
    await foto("97-aparencia");
    console.log("rede:", await ev("(() => { const s = document.querySelector('#c-body select[aria-label=\"Rede\"]'); return s ? s.value + ' (' + s.options.length + ' redes)' : 'sem seletor'; })()"));
    await ev("document.getElementById('c-body').scrollTo(0, 0)"); await foto("97-rede");
  }

  if (MODO === "acesso") {
    // reads only: the access rule in Settings, and the Open button of an app in the current mode
    await esperar(2500);
    await ev("document.getElementById('settings-btn') && document.getElementById('settings-btn').click()"); await esperar(1500);
    console.log("regra:", await ev("(() => { const h3 = [...document.querySelectorAll('#s-body h3')].find((x) => /acessados/.test(x.textContent)); if (!h3) return 'sem seção'; return [...h3.parentElement.querySelectorAll('label')].map((l) => (l.querySelector('input').checked ? '(x) ' : '( ) ') + l.textContent.trim()).join(' | '); })()"));
    console.log("falta no host:", await ev("/Falta no host/.test(document.getElementById('s-body').textContent)"));
    await foto("97-regra-acesso");
    await ev("document.getElementById('tab-apps').click()"); await esperar(300);
    await ev("(() => { const t = [...document.querySelectorAll('.tile')].find((x) => /Actual/.test(x.textContent)); t.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, clientX: 300, clientY: 300 })); })()"); await esperar(400);
    await ev("[...document.querySelectorAll('#ctx button')].find((b) => /Gerenciar/.test(b.textContent)).click()"); await esperar(1500);
    console.log("topo:", await ev("[...document.querySelectorAll('#p-actions button, #p-actions a')].map((b) => b.textContent.trim()).filter(Boolean).join(' | ')"));
  }

  if (MODO === "selo") {
    // only the look of the badge: it is shown by hand, nothing runs
    await esperar(2500);
    await ev("(() => { const b = document.getElementById('job-badge'); document.getElementById('job-badge-text').textContent = 'Instalando Copyparty… · 3/8 Reiniciar copyparty · 41s'; b.hidden = false; })()"); await esperar(300);
    await foto("97-selo");
    await ev("(() => { document.documentElement.setAttribute('data-theme', 'dark'); })()"); await esperar(300);
    await foto("97-selo-escuro");
  }

  if (MODO === "barra-apps") {
    // only the look: a job over several apps is fed to the progress by hand, nothing runs
    await esperar(2500);
    await ev("(() => { document.getElementById('b-title').textContent = 'Aplicar aos instalados'; document.getElementById('bulk').showModal(); const p = jobProgress(document.getElementById('b-progress')); p.reset(); document.getElementById('b-out').textContent = 'jellyfin: atualização, 6 passos\\n[5/6] systemctl --user restart jellyfin'; p.feed('\\n=== [3/11] jellyfin ===\\njellyfin: atualização, 6 passos\\n  -> mkdir -p /h\\n  -> keep the current units and version pin (to roll back to)\\n  -> cp apps/jellyfin/jellyfin.container -> /h/x\\n  -> systemctl --user daemon-reload\\n  -> systemctl --user restart jellyfin  (acompanha o log enquanto sobe)\\n  -> wait until it is healthy (up to 120s), or put the previous version back\\n[1/6] mkdir -p /h\\n[2/6] keep the current units and version pin (to roll back to)\\n[3/6] cp apps/jellyfin/jellyfin.container -> /h/x\\n[4/6] systemctl --user daemon-reload\\n[5/6] systemctl --user restart jellyfin  (acompanha o log enquanto sobe)\\n'); })()"); await esperar(600);
    await foto("97-barra-apps");
  }

  if (MODO === "loja-instancia") {
    await esperar(2500);
    await ev("[...document.querySelectorAll('nav button, aside button, .side button')].find((b) => /^Loja/.test(b.textContent.trim())).click()"); await esperar(1500);
    console.log("cartões:", await ev("document.querySelectorAll('.card').length"), "| com (2):", await ev("[...document.querySelectorAll('.card')].filter((c) => /\\(2\\)/.test(c.textContent)).length"), "| aba:", await ev("document.getElementById('tab-store').textContent.trim()"));
  }

  if (MODO === "home") {
    await esperar(3500);
    console.log("widgets:", await ev("document.querySelectorAll('#home .widget').length + ' cartões: ' + [...document.querySelectorAll('#home .widget .w-title b')].map((b) => b.textContent).join(' | ')"));
    await ev("document.querySelector('#home .widgets').scrollIntoView({block: 'start'})"); await esperar(400);
    await foto("97-home-widgets");
  }

  if (MODO === "metricas") {
    await esperar(2500);
    await ev("[...document.querySelectorAll('nav button, aside button, .side button')].find((b) => /^M[eé]tricas/.test(b.textContent.trim())).click()"); await esperar(9000);
    console.log("cartões:", await ev("document.querySelectorAll('#metrics .mcard').length + ': ' + [...document.querySelectorAll('#metrics .mc-head b')].map((b) => b.textContent).join(' | ')"));
    await foto("97-metricas-topo");
    await ev("window.scrollTo(0, 700); document.querySelector('#metrics').scrollIntoView(false)"); await esperar(400);
    await foto("97-metricas-fim");
  }

  if (MODO === "logs") {
    await esperar(2500);
    await ev("[...document.querySelectorAll('nav button, aside button, .side button')].find((b) => /^Logs/.test(b.textContent.trim())).click()"); await esperar(2500);
    console.log("linhas:", await ev("document.querySelector('#logs-page pre.logs').textContent.split('\\n').length"));
    await foto("98-logs-pagina");
    await ev("document.querySelector('#logs-page .seg button:last-child').click()"); await esperar(300);
    await foto("98-logs-erros");
  }

  if (MODO === "armazenamento") {
    await esperar(2500);
    await ev("[...document.querySelectorAll('nav button, aside button, .side button')].find((b) => /^Armazenamento/.test(b.textContent.trim())).click()"); await esperar(4000);
    console.log("contadores:", await ev("[...document.querySelectorAll('#storage-page .stg-c')].map((c) => c.textContent).join(' | ')"));
    await foto("100-armazenamento");
    await ev("[...document.querySelectorAll('#storage-page [role=tab]')].find((b) => /^Containers/.test(b.textContent)).click()"); await esperar(400);
    await ev("document.querySelector('#storage-page .stg-tabs').scrollIntoView()"); await esperar(300);
    await foto("100-armazenamento-containers");
    await ev("[...document.querySelectorAll('#storage-page [role=tab]')].find((b) => /^Redes/.test(b.textContent)).click()"); await esperar(300);
    console.log("redes:", await ev("document.querySelector('#storage-page .stg-table').textContent.slice(0, 120)"));
    await ev("[...document.querySelectorAll('#storage-page [role=tab]')].find((b) => /^Imagens ativas/.test(b.textContent)).click()"); await esperar(300);
    await ev("[...document.querySelectorAll('#storage-page .stg-table button')].find((b) => b.textContent === 'Detalhes').click()"); await esperar(1500);
    await foto("100-armazenamento-detalhes");
  }

  if (MODO === "console") {
    await esperar(2500);
    await ev("[...document.querySelectorAll('nav button, aside button, .side button')].find((b) => /^Logs/.test(b.textContent.trim())).click()"); await esperar(800);
    await ev("[...document.querySelectorAll('#logs-page [role=tab]')].find((b) => /Console do servidor/.test(b.textContent)).click()"); await esperar(2000);
    await ev("document.querySelector('#logs-page pre.term').focus()"); await esperar(300);
    console.log("cursor:", await ev("(() => { const c = document.querySelector('#logs-page pre.term .cur'); return c ? getComputedStyle(c).backgroundColor + ' | ' + JSON.stringify(c.textContent) : 'nenhum'; })()"));
    await foto("101-console-cursor");
  }

  if (MODO === "registros") {
    await esperar(2500);
    await ev("[...document.querySelectorAll('nav button, aside button, .side button')].find((b) => /^Registros/.test(b.textContent.trim())).click()"); await esperar(1500);
    console.log("origens:", await ev("[...document.querySelectorAll('#logs-page option')].map((o) => o.value).filter((v) => /^ctr:/.test(v)).slice(0, 4).join(',')"));
    await ev("[...document.querySelectorAll('#logs-page [role=tab]')].find((b) => /^Opera/.test(b.textContent)).click()"); await esperar(1200);
    await foto("102-registros-operacoes");
    await ev("document.querySelector('#logs-page tr.run').click()"); await esperar(800);
    await foto("102-registros-operacao-detalhe");
    await ev("[...document.querySelectorAll('#logs-page [role=tab]')].find((b) => /^Eventos/.test(b.textContent)).click()"); await esperar(1200);
    await foto("102-registros-eventos");
    console.log("sidebar:", await ev("[...document.querySelectorAll('#nav .nav .nl')].map((e) => e.textContent).join(' | ')"));
  }

  if (MODO === "recarregar") {
    await esperar(6000);                                   // a first visit fills the cache
    const contar = "document.querySelectorAll('#grid .tile').length + ' tiles; recentes ' + document.querySelectorAll('#home .grid .tile').length";
    console.log("antes:", await ev(contar));
    await ev("location.reload()"); await esperar(350);
    console.log("350 ms depois de recarregar:", await ev(contar));
    await foto("103-recarregar-350ms");
    await esperar(3000);
    console.log("3 s depois:", await ev(contar));
  }

  if (MODO === "armazenar-recarregar") {
    await esperar(2500);
    await ev("document.getElementById('tab-storage').click()"); await esperar(4000);
    await ev("location.reload()"); await esperar(400);
    console.log("400 ms depois de recarregar:", await ev("document.getElementById('storage-page').textContent.replace(/\\s+/g, ' ').slice(0, 120)"));
    await foto("104-armazenamento-recarregar");
  }

  if (MODO === "janela-logs") {
    await esperar(2500);
    await ev("document.getElementById('tab-storage').click()"); await esperar(2500);
    await ev("[...document.querySelectorAll('#storage-page [role=tab]')].find((b) => /^Containers/.test(b.textContent)).click()"); await esperar(400);
    await ev("[...document.querySelectorAll('#storage-page .stg-table button')].find((b) => b.textContent === 'Logs').click()"); await esperar(2500);
    console.log("janela:", await ev("document.getElementById('logwin').open + ' | ' + document.getElementById('lw-title').textContent + ' | ' + document.querySelector('#lw-body pre.logs').textContent.split('\\n').length + ' linhas'"));
    await foto("105-janela-logs");
    await ev("document.getElementById('lw-close').click()"); await esperar(300);
    console.log("fechou:", await ev("!document.getElementById('logwin').open"));
  }

  if (MODO === "volumes-sem-uso") {
    await esperar(2500);
    await ev("document.getElementById('tab-storage').click()"); await esperar(2500);
    await ev("[...document.querySelectorAll('#storage-page [role=tab]')].find((b) => /^Volumes sem uso/.test(b.textContent)).click()"); await esperar(400);
    await ev("document.querySelector('#storage-page .stg-tabs').scrollIntoView()"); await esperar(300);
    await foto("106-volumes-sem-uso");
  }

  if (MODO === "dbg-arquivos") {
    await esperar(2500);
    await ev("document.getElementById('files-btn').click()"); await esperar(3000);
    console.log("estado:", await ev("JSON.stringify({hidden: document.getElementById('files-page').hidden, disp: getComputedStyle(document.getElementById('files-page')).display, h: document.getElementById('files-page').getBoundingClientRect().height, side: document.getElementById('f-side').textContent.slice(0, 60), body: document.getElementById('f-body').textContent.slice(0, 80), state: document.getElementById('f-state').textContent})"));
    console.log("caixas:", await ev("['files-page','f-layout','f-side','f-main','f-body'].map((id) => { const e = document.getElementById(id); const r = e.getBoundingClientRect(); const c = getComputedStyle(e); return id + ' ' + [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)].join(',') + ' op=' + c.opacity + ' vis=' + c.visibility + ' col=' + c.color; }).join(' || ')"));
    await foto("107-arquivos-pagina");
  }

  if (MODO === "volumes-form") {
    await esperar(2500);
    await ev("[...document.querySelectorAll('nav button, aside button, .side button')].find((b) => /^Loja/.test(b.textContent.trim())).click()"); await esperar(1200);
    await ev("(() => { const c = [...document.querySelectorAll('.card')].find((x) => x.querySelector('.get:not(.got)')); (c.querySelector('.store-open, .tile-open') || c).click(); })()"); await esperar(2500);
    await ev("document.querySelector('#p-actions .split-arrow').click()"); await esperar(300);
    await ev("[...document.querySelectorAll('.split-menu button')].find((b) => /personalizada/i.test(b.textContent)).click()"); await esperar(4000);
    console.log("linhas de volume:", await ev("document.querySelectorAll('#custom .cust-row[data-kind=volumes]').length"));
    await ev("document.querySelector('#custom .cust-row[data-kind=volumes]').scrollIntoView({block: 'center'})"); await esperar(400);
    await foto("108-volumes-linha");
    await ev("document.querySelector('#custom .vol-gear').click()"); await esperar(300);
    await foto("108-volumes-engrenagem");
    await ev("document.querySelector('#custom .pick-in').click()"); await esperar(1200);
    await foto("108-volumes-selecionar");
  }

  if (MODO === "fuso") {
    await esperar(2500);
    await ev("document.getElementById('settings-btn').click()"); await esperar(2500);
    await ev("document.querySelector('#s-body input[aria-label=\"Fuso horário\"]').scrollIntoView({block: 'start'})"); await esperar(300);
    await ev("document.querySelector('#s-body input[aria-label=\"Fuso horário\"]').closest('.combo').querySelector('.combo-arrow').click()"); await esperar(400);
    console.log("lista:", await ev("document.querySelectorAll('#s-body .tz-list button').length + ' sugeridos'"));
    await foto("109-fuso-lista");
    const alvo = await ev("(() => { const r = document.querySelector('#s-body input[aria-label=\"Fuso horário\"]').getBoundingClientRect(); return [Math.round(r.left + 40), Math.round(r.top + 15)]; })()");
    await ev("(() => { const i = document.querySelector('#s-body input[aria-label=\"Fuso horário\"]'); i.value = 'sao'; i.dispatchEvent(new Event('input', { bubbles: true })); })()"); await esperar(300);
    console.log("digitando sao:", await ev("[...document.querySelectorAll('#s-body .tz-list button')].map((b) => b.textContent).join(', ')"));
    await foto("109-fuso-busca");
  }

  if (MODO === "env-instalar") {
    await esperar(2500);
    await ev("[...document.querySelectorAll('nav button, aside button, .side button')].find((b) => /^Loja/.test(b.textContent.trim())).click()"); await esperar(1200);
    await ev("(() => { const c = [...document.querySelectorAll('.card')].find((x) => x.querySelector('.get:not(.got)') && /Bazarr|Jellyfin|Deluge|Sonarr|Radarr|Prowlarr|Lidarr/.test(x.textContent)); (c.querySelector('.store-open, .tile-open') || c).click(); })()"); await esperar(2500);
    console.log("app:", await ev("document.querySelector('#p-title, #panel h2').textContent"));
    await ev("document.querySelector('#p-actions .split-arrow').click()"); await esperar(300);
    await ev("[...document.querySelectorAll('.split-menu button')].find((b) => /personalizada/i.test(b.textContent)).click()"); await esperar(4000);
    console.log("linhas .env:", await ev("[...document.querySelectorAll('#custom .cust-row.env-file')].map((r) => r.querySelector('.env-name').value + '=' + r.querySelectorAll('input')[1].value).join(' | ')"));
    await ev("[...document.querySelectorAll('#custom .cust-group')].find((g) => /Variáveis de ambiente/.test(g.textContent)).scrollIntoView({block: 'center'})"); await esperar(400);
    await foto("110-env-instalar");
  }

  if (MODO === "design-audit") {
    // Read only: computed-style checks over every page, in both themes: contrast, tiny text, small targets, missing names.
    const auditoria = `(() => {
      const num = (c) => { const v = (c.match(/[\\d.]+/g) || []).map(Number); return c.startsWith("color(") ? [v[0] * 255, v[1] * 255, v[2] * 255, v.length > 3 ? v[3] : 1] : v; };
      const lum = ([r, g, b]) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
      const mistura = (fg, bg) => [0, 1, 2].map((i) => fg[i] * fg[3] + bg[i] * (1 - fg[3]));
      const fundo = (el) => { let pilha = []; for (let e = el; e; e = e.parentElement) { const c = num(getComputedStyle(e).backgroundColor); if (c.length === 3) c.push(1); if (c[3] > 0) pilha.push(c); if (c[3] >= 0.99) break; }
        let base = [255, 255, 255]; for (const c of pilha.reverse()) base = mistura(c, base); return base; };
      const caminho = (e) => { const p = []; for (let x = e; x && p.length < 3; x = x.parentElement) p.unshift(x.tagName.toLowerCase() + (x.id ? "#" + x.id : x.className && typeof x.className === "string" ? "." + x.className.trim().split(/\\s+/)[0] : "")); return p.join(" > "); };
      const visivel = (e) => { const r = e.getBoundingClientRect(); const c = getComputedStyle(e); return r.width > 0 && r.height > 0 && c.visibility !== "hidden" && c.display !== "none" && e.closest("[hidden]") === null; };
      const saida = { contraste: [], pequeno: [], alvos: [], semNome: [] };
      const vistos = new Set();
      for (const e of document.querySelectorAll("body *")) {
        if (!visivel(e)) continue;
        const temTexto = [...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim().length > 1);
        if (temTexto) {
          const c = getComputedStyle(e); const px = parseFloat(c.fontSize); const peso = parseInt(c.fontWeight, 10) || 400;
          let op = 1; for (let x = e; x; x = x.parentElement) op *= parseFloat(getComputedStyle(x).opacity);
          const fg = num(c.color); if (fg.length === 3) fg.push(1); fg[3] *= op;
          const bg = fundo(e); const f = mistura(fg, bg);
          const L1 = lum(f), L2 = lum(bg); const razao = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
          const grande = px >= 24 || (px >= 18.66 && peso >= 700);
          const chave = caminho(e) + "|" + e.textContent.trim().slice(0, 24);
          if (!vistos.has(chave)) {
            vistos.add(chave);
            if (razao < (grande ? 3 : 4.5) && !e.disabled && !e.closest("[disabled]")) saida.contraste.push({ r: +razao.toFixed(2), px, t: e.textContent.trim().slice(0, 28), c: caminho(e) });
            if (px < 12) saida.pequeno.push({ px: +px.toFixed(1), t: e.textContent.trim().slice(0, 28), c: caminho(e) });
          }
        }
        if (e.matches("button, a[href], [role=tab], [role=menuitem], summary, select, input:not([type=hidden]), textarea") && !e.disabled) {
          const r = e.getBoundingClientRect();
          if (!(e.matches("input[type=checkbox], input[type=radio]") && e.closest("label")) && (r.width < 24 || r.height < 24)) saida.alvos.push({ w: Math.round(r.width), h: Math.round(r.height), t: (e.textContent || e.getAttribute("aria-label") || e.type || "").trim().slice(0, 24), c: caminho(e) });
        }
        if (e.matches("button, a[href], [role=tab], [role=menuitem]") && !(e.textContent.trim() || e.getAttribute("aria-label") || e.getAttribute("title"))) saida.semNome.push({ c: caminho(e) });
        if (e.matches("input:not([type=hidden]):not([type=checkbox]):not([type=radio]), select, textarea") && !(e.getAttribute("aria-label") || e.getAttribute("aria-labelledby") || e.closest("label") || (e.id && document.querySelector("label[for=" + e.id + "]")))) saida.semNome.push({ c: caminho(e), campo: e.type || e.tagName });
        if (e.tagName === "IMG" && !e.hasAttribute("alt")) saida.semNome.push({ c: caminho(e), img: true });
      }
      return JSON.stringify(saida);
    })()`;
    const vistas = ["Meus apps", "Loja", "Métricas", "Registros", "Armazenamento", "Arquivos", "Configurações"];
    for (const tema of ["light", "dark"]) {
      await ev(`document.documentElement.dataset.theme = '${tema}'`);
      const todos = { contraste: [], pequeno: [], alvos: [], semNome: [] };
      for (const v of vistas) {
        await ev(`[...document.querySelectorAll('#nav .nav, nav button, aside button')].find((b) => b.textContent.trim().replace(/[0-9]+$/, '').trim() === '${v}').click()`); await esperar(v === "Configurações" || v === "Armazenamento" ? 3000 : 1800);
        if (v === "Loja") { await ev("document.querySelector('#groups .chev') && document.querySelector('#groups .chev').click()"); await esperar(200); await ev("document.querySelector('#groups .grp-body .cat') && document.querySelector('#groups .grp-body .cat').click()"); await esperar(400); await ev("document.querySelector('#groups .kinds .chev') && document.querySelector('#groups .kinds .chev').click()"); await esperar(200); }     // the side bar open, a category chosen: those states are audited too
        const r = JSON.parse(await ev(auditoria));
        for (const k of Object.keys(todos)) todos[k].push(...r[k].map((x) => ({ ...x, v })));
      }
      const unico = (lista, chave) => [...new Map(lista.map((x) => [chave(x), x])).values()];
      console.log(`=== tema ${tema}: contraste ${unico(todos.contraste, (x) => x.c + x.t).length}, texto <12px ${unico(todos.pequeno, (x) => x.c + x.t).length}, alvos pequenos ${unico(todos.alvos, (x) => x.c + x.t).length}, sem nome ${unico(todos.semNome, (x) => x.c).length}`);
      console.log("  contraste (pior, sem a barra lateral):", unico(todos.contraste, (x) => x.c + x.t).filter((x) => !/#tabs|#nav|aside/.test(x.c)).sort((a, b) => a.r - b.r).slice(0, 14).map((x) => `${x.r}:1 "${x.t}" ${x.px}px [${x.v}] ${x.c}`).join(" || "));
      console.log("  texto pequeno:", unico(todos.pequeno, (x) => x.c + x.t).slice(0, 6).map((x) => `${x.px}px "${x.t}" [${x.v}]`).join(" || "));
      console.log("  alvos:", unico(todos.alvos, (x) => x.c + x.t).slice(0, 6).map((x) => `${x.w}x${x.h} "${x.t}" [${x.v}] ${x.c}`).join(" || "));
      console.log("  sem nome:", unico(todos.semNome, (x) => x.c).slice(0, 6).map((x) => `${x.c}${x.campo ? " (" + x.campo + ")" : ""}`).join(" || "));
      // The bar (docs/design.md): nothing under 4.5:1, no text under 12 px, no target under 24 px, nothing without a name. A regression fails the run.
      const contagem = { contraste: unico(todos.contraste, (x) => x.c + x.t).length, pequeno: unico(todos.pequeno, (x) => x.c + x.t).length,
                         alvos: unico(todos.alvos, (x) => x.c + x.t).length, semNome: unico(todos.semNome, (x) => x.c).length };
      const passou = Object.values(contagem).every((n) => n === 0);
      console.log(`  design-audit ${tema}: ${passou ? "OK" : "FALHOU " + JSON.stringify(contagem)}`);
      if (!passou) process.exitCode = 1;
    }
  }

  if (MODO === "paginas") {
    await esperar(2500);
    for (const [v, n] of [["Meus apps", "111-meus-apps"], ["Loja", "111-loja"], ["Métricas", "111-metricas"], ["Armazenamento", "111-armazenamento"], ["Configurações", "111-configuracoes"]]) {
      await ev(`[...document.querySelectorAll('#nav .nav, nav button, aside button')].find((b) => b.textContent.trim().replace(/[0-9]+$/, '').trim() === '${v}').click()`); await esperar(2800);
      await foto(n);
    }
  }

  if (MODO === "celular-tabelas") {
    await esperar(2500);
    await send("Emulation.setDeviceMetricsOverride", { width: 390, height: 844, deviceScaleFactor: 2, mobile: true }); await esperar(800);
    await ev("location.hash = '#storage'; document.getElementById('tab-storage') && document.getElementById('tab-storage').click()"); await esperar(3500);
    await ev("document.querySelector('#storage-page .stg-tabs').scrollIntoView()"); await esperar(300);
    console.log("celular: scrollWidth", await ev("document.documentElement.scrollWidth"), "innerWidth", await ev("innerWidth"));
    await foto("112-celular-armazenamento");
    await ev("[...document.querySelectorAll('#storage-page [role=tab]')].find((b) => /^Containers/.test(b.textContent)).click()"); await esperar(500);
    await ev("document.querySelector('#storage-page .stg-table').scrollIntoView()"); await esperar(300);
    await foto("112-celular-containers");
    await send("Emulation.setDeviceMetricsOverride", { width: 900, height: 900, deviceScaleFactor: 1, mobile: false }); await esperar(800);
    await foto("112-tablet-armazenamento");
    console.log("tablet: scrollWidth", await ev("document.documentElement.scrollWidth"), "innerWidth", await ev("innerWidth"));
    console.log("largos:", await ev("[...document.querySelectorAll('#storage-page *')].filter((e) => e.getBoundingClientRect().right > innerWidth + 1 && e.getBoundingClientRect().width > 0).slice(0, 6).map((e) => e.tagName + '.' + (e.className || '').toString().slice(0, 30) + ' ' + Math.round(e.getBoundingClientRect().right)).join(' | ')"));
  }

  if (MODO === "legado") {
    // reads only: the banner of an old media-stack install, and what the new apps look like in the store
    await ate("document.querySelectorAll('.tile').length > 0", 15000); await esperar(2000);
    console.log("aviso:", await ev("(() => { const e = document.getElementById('legacy'); return e.hidden ? 'oculto' : e.textContent.trim().slice(0, 160); })()"));
    await foto("90-aviso-migracao");
    await tab("tab-store"); await esperar(900);
    console.log("loja tem:", await ev("['Jellyfin','Sonarr','Radarr','Deluge','Gluetun','Seerr'].filter((n) => document.body.textContent.includes(n)).join(', ')"));
    await foto("91-loja-novos-apps");
  }

  if (MODO === "cinza") {
    // reads only: a stopped or paused app's icon is grey and a little transparent
    await ate("document.querySelectorAll('.tile').length > 0", 15000); await esperar(2500);
    console.log("estados:", await ev("[...document.querySelectorAll('.tile')].map((t) => t.dataset.run + ':' + t.querySelector('h3').textContent).join(', ')"));
    console.log("estilo parado:", await ev("(() => { const t = document.querySelector('.tile:not([data-run=running]) .plate'); if (!t) return 'nenhum parado'; const c = getComputedStyle(t); return c.filter + ' / opacity ' + c.opacity; })()"));
    console.log("estilo rodando:", await ev("(() => { const t = document.querySelector('.tile[data-run=running] .plate'); const c = getComputedStyle(t); return c.filter + ' / opacity ' + c.opacity; })()"));
    await foto("80-parados-cinza");
  }

  if (MODO === "drift") {
    // reads only: does a changed .container count as an update?
    await ate("document.querySelectorAll('.tile').length > 0", 15000); await esperar(2500);
    console.log("chips:", await ev("[...document.querySelectorAll('#groups button')].map((b) => b.textContent.trim()).join(' | ')"));
    console.log("resumo:", await ev("document.getElementById('summary').textContent.trim()"));
    await ev("[...document.querySelectorAll('#groups button')].find((b) => /atualização/.test(b.textContent)).click()"); await esperar(600);
    console.log("com atualização:", await ev("[...document.querySelectorAll('.tile h3, .tile .name')].map((x) => x.textContent.trim()).join(', ') || document.getElementById('grid').textContent.slice(0, 200)"));
    await foto("70-filtro-atualizacao");
    await ev("[...document.querySelectorAll('#groups button')][0].click()"); await esperar(300);
    await ev("(() => { const t = [...document.querySelectorAll('.tile')].find((x) => /Actual/.test(x.textContent)); t.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, clientX: 300, clientY: 300 })); })()"); await esperar(400);
    console.log("menu:", await ev("document.getElementById('ctx').textContent.trim().slice(0, 300)"));
    await foto("71-menu-actual");
    await ev("[...document.querySelectorAll('#ctx button')].find((b) => /Gerenciar/.test(b.textContent)).click()"); await esperar(1200);
    console.log("acoes:", await ev("[...document.querySelectorAll('#p-actions button, #p-actions a')].map((b) => b.textContent.trim()).join(' | ')"));
    await ev("document.getElementById('p-drift').open = true"); await esperar(300);
    console.log("drift:", await ev("document.getElementById('p-drift-title').textContent + ' || ' + document.getElementById('p-drift-diff').textContent.trim()"));
    await foto("72-actual-gerenciar");
  }

  if (MODO === "unit") {
    // reads only: Customize → the .container as text (nothing is saved)
    await ate("document.querySelectorAll('.tile').length > 0", 15000); await esperar(1500);
    await ev("(() => { const t = [...document.querySelectorAll('.tile')].find((x) => /Actual/.test(x.textContent)); t.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, clientX: 300, clientY: 300 })); })()"); await esperar(400);
    await ev("[...document.querySelectorAll('#ctx button')].find((b) => /Gerenciar/.test(b.textContent)).click()"); await esperar(1200);
    await ev("[...document.querySelectorAll('#p-actions button')].find((b) => b.textContent.trim().startsWith('Personalizar')).click()"); await esperar(1500);
    await ev("document.querySelector('.raw-sec').open = true"); await esperar(400);
    await ev("document.querySelector('.raw-sec').scrollIntoView()"); await esperar(300);
    await foto("60-unit-codigo");
    console.log("texto no editor:", (await ev("document.querySelector('textarea.raw').value.slice(0, 80)")));
    await ev("(() => { const a = document.querySelector('textarea.raw'); a.value = a.value + 'PodmanArgs=--privileged\\n'; a.dispatchEvent(new Event('input')); })()");
    await ev("[...document.querySelectorAll('.raw-sec button')].find((b) => b.textContent.trim() === 'Verificar').click()"); await esperar(2500);
    await ev("document.querySelector('.raw-sec').scrollIntoView()");
    await foto("61-unit-verificar");
    console.log("avisos:", await ev("[...document.querySelectorAll('.raw-sec .cust-warn li, .raw-sec .cust-errors li')].map((x) => x.textContent).join(' | ')"));
  }

  if (MODO === "arquivos") {
    // writes, then undoes: a folder "qh-teste" is made inside the first app's volume and deleted again
    const clicar = (txt) => ev(`(() => { const b = [...document.querySelectorAll('#files button')].find((x) => x.textContent.trim().startsWith(${JSON.stringify(txt)})); if (!b) return false; b.click(); return true; })()`);
    await ev("document.getElementById('files-btn').click()"); await esperar(1200);
    await foto("50-arquivos-apps");
    console.log("entrou no app:", await ev("(() => { const b = document.querySelector('#f-body .fname.dir'); if (!b) return false; b.click(); return true; })()"), await esperar(800));
    console.log("entrou no volume:", await ev("(() => { const b = document.querySelector('#f-body .fname.dir'); if (!b) return false; b.click(); return true; })()"), await esperar(800));
    await foto("51-arquivos-volume");
    console.log("barra:", await ev("[...document.querySelectorAll('#f-bar button')].map((b) => b.textContent).join(' | ')"));
    await clicar("Nova pasta"); await esperar(200);
    await ev("(() => { const i = document.querySelector('#f-bar input'); i.value = 'qh-teste'; i.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter' })); })()"); await esperar(1500);
    console.log("criou:", await ev("[...document.querySelectorAll('#f-body .fname')].some((b) => b.textContent.includes('qh-teste'))"));
    await ev("(() => { const c = [...document.querySelectorAll('#f-body input[type=checkbox]')].find((x) => x.getAttribute('aria-label') === 'qh-teste'); c.checked = true; c.dispatchEvent(new Event('change')); })()"); await esperar(800);
    await foto("52-arquivos-selecionado");
    await clicar("Apagar"); await esperar(200); await clicar("Confirmar"); await esperar(1500);
    console.log("apagou:", !(await ev("[...document.querySelectorAll('#f-body .fname')].some((b) => b.textContent.includes('qh-teste'))")));
    await foto("53-arquivos-depois");
    await ev("(() => { const b = [...document.querySelectorAll('#f-bar button')].find((x) => x.textContent.trim() === 'Grade'); if (b) b.click(); })()"); await esperar(800);
    await foto("54-arquivos-grade");
    await ev("document.getElementById('f-side').querySelector('button').click()"); await esperar(1000);
    await foto("55-arquivos-raiz-grade");
    await ev("localStorage.setItem('qh-fview','list')");
  }

  if (MODO === "tema") {
    // reads only: the Clean theme — the home, the store, the right-click menu, Appearance
    await ate("document.querySelectorAll('.tile').length > 0", 15000); await esperar(2500);
    await foto("40-inicio");
    await ev("(() => { const t = document.querySelectorAll('.tile')[1].getBoundingClientRect(); document.querySelectorAll('.tile')[1].dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, clientX: t.left + 40, clientY: t.top + 40 })); })()"); await esperar(400);
    await foto("41-menu-de-contexto");
    await ev("document.body.click()"); await esperar(200);
    await tab("tab-store"); await esperar(800); await foto("42-loja");
    await tab("tab-apps"); await ev("document.getElementById('nav-toggle').click()"); await esperar(300); await foto("43-barra-recolhida");
    await ev("document.getElementById('nav-toggle').click()"); await esperar(200);
    await ev("document.getElementById('settings-btn').click()"); await esperar(1500); await foto("44-configuracoes");
    await ev("document.getElementById('tab-apps').click()"); await esperar(200);
    await send("Emulation.setDeviceMetricsOverride", { width: 390, height: 844, deviceScaleFactor: 2, mobile: true }); await esperar(800);
    await foto("45-celular-inicio");
    console.log("celular: scrollWidth", await ev("document.documentElement.scrollWidth"), "innerWidth", await ev("innerWidth"));
    return fim();
  }

  // Meus apps: the launcher
  console.log("aba ativa:", await ev("document.querySelector('#tabs [aria-selected=true]').textContent"), "| com link:", await ev("document.querySelectorAll('.tile a.tile-open').length"), "| com engrenagem:", await ev("document.querySelectorAll('.tile .gear').length"));
  console.log("exemplo de link:", mascara(await ev("(document.querySelector('.tile a.tile-open')||{}).href")).slice(0, 60), "| 'null' solto:", await ev("/null|undefined/.test(document.getElementById('grid').textContent)"));
  await foto("01-meus-apps");

  if (MODO === "deprecated") {
    // needs a store whose repository marks one installed and one uninstalled service as deprecated
    console.log("selos 'descontinuado' em Meus apps:", await ev("[...document.querySelectorAll('.tile .badge')].filter((b) => b.textContent === 'descontinuado').length"));
    await foto("01-meus-apps-descontinuado");
    await tab("tab-store");
    console.log("cartões com o selo na Loja:", await ev("[...document.querySelectorAll('#grid .card')].filter((c) => /descontinuado/.test(c.textContent)).map((c) => c.querySelector('h3').textContent).join(', ')"));
    await foto("02-loja-descontinuado");
    console.log("abrir Gitea:", await abrir("Gitea")); await esperar(1200);
    console.log("painel aberto:", await ev("document.getElementById('panel').open"), "| nome:", await ev("document.getElementById('p-name').textContent"));
    console.log("painel de um não instalado → aviso:", await ev("document.getElementById('p-notice').textContent"), "| botões:", await ev("[...document.querySelectorAll('#p-actions button')].map((b) => b.textContent).join(' | ')"));
    await foto("03-painel-descontinuado");
    await ev("document.getElementById('p-close').click()"); await esperar(300);
    await abrir("HomeBox"); await esperar(1200);
    console.log("painel de um instalado → aviso:", await ev("document.getElementById('p-notice').textContent"), "| botões:", await ev("[...document.querySelectorAll('#p-actions button')].map((b) => b.textContent).join(' | ')"));
    await foto("04-painel-instalado-descontinuado");
    await send("Emulation.setDeviceMetricsOverride", { width: 390, height: 844, deviceScaleFactor: 2, mobile: true });
    await esperar(800); await ev("document.getElementById('p-close').click()"); await esperar(300);
    console.log("celular: scrollWidth", await ev("document.documentElement.scrollWidth"), "innerWidth", await ev("innerWidth"));
    await foto("05-celular-descontinuado");
    return fim();
  }

  if (MODO === "f9") {
    // reads only: Quick Launch, Settings → Appearance (looked at, nothing picked) is NOT created
    await ev("document.dispatchEvent(new KeyboardEvent('keydown', { key: 'v', bubbles: true }))"); await esperar(500);
    console.log("quick launch aberto:", await ev("document.getElementById('ql').open"), "| itens:", await ev("document.querySelectorAll('#ql-list li').length"));
    await foto("30-quick-launch");
    await ev("document.getElementById('ql').close()"); await esperar(200);
    await ev("document.getElementById('settings-btn').click()"); await esperar(1500);
    await ev("document.getElementById('s-body').scrollTo(0, 0)"); await foto("31-aparencia");
    await ev("document.getElementById('tab-apps').click()"); await esperar(200);
    await ev("document.documentElement.setAttribute('data-theme','dark'); document.documentElement.setAttribute('data-accent','teal')"); await esperar(300);
    await foto("32-escuro-petroleo");
    await ev("document.documentElement.setAttribute('data-theme','light'); document.documentElement.setAttribute('data-accent','orange'); document.documentElement.setAttribute('data-density','compact'); document.documentElement.setAttribute('data-card','hairline')"); await esperar(300);
    await foto("33-compacto-borda");
    return fim();
  }
  if (MODO === "abas-loja") {
    await tab("tab-store");
    await abrir("Immich"); await esperar(1500);
    await botao("Personalizar"); await ate("document.querySelectorAll('#c-body .cust').length > 0", 15000); await esperar(400);
    console.log("abas:", await ev("[...document.querySelectorAll('#c-tabs button')].map((b) => b.textContent).join(' | ')"), "| visíveis:", await ev("!document.getElementById('c-tabs').hidden"));
    await foto("23-abas-loja");
    await ev("[...document.querySelectorAll('#c-tabs button')][1].click()"); await esperar(300);
    console.log("aba:", await ev("document.querySelector('#c-tabs [aria-selected=true]').textContent"), "| imagem:", await ev("document.querySelector('#c-body .cust-two .field.ro input').value"));
    return fim();
  }
  if (MODO === "abas") {
    // reads only: a stack opens Customize with a tab per container
    await abrir("Media Stack"); await esperar(1500);
    await botao("Personalizar"); await ate("document.querySelectorAll('#c-body .cust').length > 0", 15000); await esperar(400);
    console.log("abas:", await ev("[...document.querySelectorAll('#c-tabs button')].map((b) => b.textContent).join(' | ')"));
    await ev("[...document.querySelectorAll('#c-tabs button')][2].click()"); await esperar(300);
    console.log("aba ativa:", await ev("document.querySelector('#c-tabs [aria-selected=true]').textContent"), "| contêiner:", await ev("document.querySelector('#c-body .field.ro:nth-of-type(2) input, #c-body .cust > .field.ro input').value"));
    await ev("document.querySelector('#c-body details.adv').scrollIntoView()"); await ev("document.querySelector('#c-body details.adv > summary').click()"); await esperar(300);
    await foto("22-abas");
    return fim();
  }

  if (MODO === "portas") {
    // reads only: opens Customize and adds empty rows to look at the layout; never saves
    await abrir("Actual Budget"); await esperar(1500);
    await botao("Personalizar"); await ate("!!document.querySelector('#custom .cust, #c-body .cust')", 10000); await esperar(400);
    for (const t of ["Portas", "Portas", "Variáveis", "Volumes"]) await maisLinha(t);
    await poeLinha("Portas", 0, ["", "5335", "53"]);
    await ev("document.getElementById('c-body').scrollTo(0, 280)"); await esperar(300);
    await foto("20-portas");
    await send("Emulation.setDeviceMetricsOverride", { width: 390, height: 844, deviceScaleFactor: 2, mobile: true });
    await esperar(600); await ev("document.getElementById('c-body').scrollTo(0, 500)"); await esperar(300);
    await foto("21-portas-celular");
    return fim();
  }

  if (MODO === "install") {
    // reads only: opens an uninstalled app and asks for the plan; never confirms
    await tab("tab-store");
    console.log("abrir Mailpit:", await abrir("Mailpit")); await esperar(1500);
    await foto("10-loja-detalhe");
    console.log("Instalar:", await botao("Instalar")); await esperar(2500);
    await foto("11-instalar-plano");
    console.log("status:", await ev("document.getElementById('p-status').textContent"), "| form:", await ev("document.getElementById('p-form').textContent.slice(0, 120)"));
    await send("Emulation.setDeviceMetricsOverride", { width: 390, height: 844, deviceScaleFactor: 2, mobile: true });
    await esperar(800); await foto("12-celular-instalar");
    await ev("document.getElementById('p-close').click()"); await esperar(300);
    await foto("13-celular-loja");
    return fim();
  }

  // Customize, on the first installed app that offers it
  const app = MODO === "sandbox" ? "HomeBox" : "Actual Budget";
  // the installed app's tile in My apps (the store grid is paginated and its cards are not where the app is): right click → Manage
  await tab("tab-apps"); await ate("document.querySelectorAll('.tile').length > 0", 15000); await esperar(800);
  await ev(`(() => { const t = [...document.querySelectorAll('.tile')].find((x) => ${MODO === "sandbox" ? "/HomeBox/" : "/Actual/"}.test(x.textContent)); if (!t) return false; t.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, clientX: 300, clientY: 300 })); return true; })()`); await esperar(400);
  console.log("abrir", app + ":", await ev("(() => { const g = [...document.querySelectorAll('#ctx button')].find((b) => /Gerenciar/.test(b.textContent)); if (!g) return false; g.click(); return true; })()")); await esperar(1200);
  await ate("document.getElementById('p-info').textContent.includes('Disco') && !document.getElementById('p-info').textContent.includes('calculando')", 25000);
  console.log("botões:", await ev("[...document.querySelectorAll('#p-actions button')].map(b=>b.textContent).join(' | ')"));
  await ate("document.querySelectorAll('#p-project a').length > 2", 8000);
  console.log("links do projeto:", mascara(await ev("[...document.querySelectorAll('#p-project a')].map((a) => a.textContent.replace(' ↗', '') + '=' + a.href).join('  |  ')")));
  await foto("00-painel-links");
  await ev("[...document.querySelectorAll('#p-tabs button')].find((b) => b.textContent.trim() === 'Configurar').click()"); await esperar(600);   // Customize lives in the Configure tab
  console.log("Personalizar:", await ev("(() => { const b = [...document.querySelectorAll('#p-section button, #p-actions button')].find((x) => /^Personalizar/.test(x.textContent.trim())); if (!b) return false; b.click(); return true; })()")); await ate("!!document.querySelector('#custom .cust')", 10000); await esperar(400);
  console.log("grupos:", await ev("[...document.querySelectorAll('.cust-group h4')].map(h => h.firstChild.textContent).join(' | ')"));
  console.log("linhas:", await ev("[...document.querySelectorAll('.cust-group')].map((g) => { const h = g.querySelector('h4'); return (h ? h.textContent.replace('+ Adicionar', '').trim() : '?') + '=' + g.querySelectorAll('.cust-row').length; }).join(' ')"), "| restart:", await ev("(() => { const g = [...document.querySelectorAll('#custom .cust-group')].find((x) => /^Política de reinício/.test(x.textContent)); const sel = g && g.querySelector('select'); return sel ? sel.value : 'sem select'; })()"));
  console.log("limites avisados:", await ev("/indisponível aqui/.test(document.getElementById('custom').textContent)"), "| 'null' solto:", await ev("/null|undefined/.test(document.getElementById('custom').textContent)"));
  await ev("document.getElementById('custom').scrollIntoView()"); await esperar(300); await foto("02-personalizar");
  await previa(); await esperar(1500);
  console.log("pré-visualização sem mudança:", (await formTexto()).includes("Nada diferente da unit do repositório."));
  // a port and a variable, previewed: the file that would be written, and what Quadlet makes of it
  await maisLinha("Portas"); if (process.env.QH_DEBUG) console.log("PORTAS>>", await ev(`${grupo("Portas")}.outerHTML.replace(/\\s+/g, " ").slice(0, 1400)`));
  await poeLinha("Portas", await ev(`${grupo("Portas")}.querySelectorAll('.cust-row').length - 1`), ["", "8199", "3000"]);
  await maisLinha("Variáveis"); await poeLinha("Variáveis", await ev(`${grupo("Variáveis")}.querySelectorAll('.cust-row').length - 1`), ["NOVA", 'a b $x 100%']);
  await previa(); await esperar(2000);
  const t1 = await formTexto();
  if (process.env.QH_DEBUG) console.log("PREVIA>>", t1.replace(/\s+/g, " ").slice(-900));
  console.log("prévia com porta e variável:", "PublishPort=8199:3000:", t1.includes("PublishPort=8199:3000"), "| escape:", t1.includes('NOVA="a b $$x 100%%"'), "| aviso da rede local:", t1.includes("rede local"), "| comando gerado:", /--publish 8199:3000/.test(t1));
  await ev("document.querySelector('.cust-out').scrollIntoView()"); await esperar(300); await foto("03-personalizar-previa");
  // a refusal: a folder outside the permitted roots
  await maisLinha("Volumes"); await poeLinha("Volumes", await ev(`${grupo("Volumes")}.querySelectorAll('.cust-row').length - 1`), ["/etc", "/e"]);
  await previa(); await esperar(1500);
  console.log("volume em /etc recusado:", (await formTexto()).includes("fora das pastas permitidas"));
  await foto("04-personalizar-recusa");

  if (MODO === "sandbox") {
    // remove the /etc row, then really apply and revert — in the sandbox only
    await ev(`(() => { const rows = ${grupo("Volumes")}.querySelectorAll('.cust-row'); rows[rows.length - 1].querySelector('.x').click(); })()`);
    await clicaForm("Salvar e aplicar"); await ate("/Reverter ao padrão/.test(document.getElementById('custom').textContent)", 20000); await esperar(800);
    console.log("aplicado — botão Reverter:", (await formTexto()).includes("Reverter ao padrão"), "| arquivo:", (await formTexto()).includes("50-store.conf"), "| saída:", (await ev("document.getElementById('p-out').textContent")).replace(/\n+/g, " / ").slice(0, 120));
    console.log("selo 'personalizado' no painel:", await ev("document.getElementById('p-info').textContent.includes('personalizado')"));
    await foto("05-aplicado");
    await clicaForm("Reverter ao padrão"); await ate("!/Reverter ao padrão/.test(document.getElementById('custom').textContent)", 20000); await esperar(800);
    console.log("revertido — sem o botão:", !(await formTexto()).includes("Reverter ao padrão"));
  }
  await ev("document.getElementById('p-close').click()"); await esperar(300);

  // Loja, reload, phone
  await tab("tab-store");
  console.log("Loja → hash:", await ev("location.hash"), "| cartões:", await ev("document.querySelectorAll('#grid .card').length"), "| categorias visíveis:", await ev("getComputedStyle(document.getElementById('groups')).display !== 'none'"));
  await foto("06-loja");
  // the side bar: open a group, choose one of its categories, and see the list narrow to it
  const grupos0 = await ev("document.querySelectorAll('#groups .grp').length");
  await ev("document.querySelector('#groups .chev').click()"); await esperar(300);
  const aberto = await ev("document.querySelector('#groups .chev').getAttribute('aria-expanded') + '|' + getComputedStyle(document.querySelector('#groups .grp-body')).display");
  await ev("document.querySelector('#groups .grp-body .cat').click()"); await esperar(500);
  console.log("lateral da loja:", grupos0, "grupos | primeiro aberto:", aberto, "| lista filtrada:", await ev("document.querySelectorAll('#grid .card').length"), "cartões sob", JSON.stringify(await ev("document.querySelector('#home .title-text').textContent")));
  await foto("06b-loja-categoria");
  // the third level: the arrow of a category with kinds opens them under it, and a kind narrows the list to itself
  const tipos0 = await ev("document.querySelectorAll('#groups .kinds').length");
  await ev("document.querySelector('#groups .kinds .chev').click()"); await esperar(300);
  const nTipos = await ev("[...document.querySelectorAll('#groups .sub-body:not(.closed) .kind')].filter((b) => b.getBoundingClientRect().height > 0).length");
  await foto("06c-loja-tipos");
  await ev("document.querySelector('#groups .sub-body:not(.closed) .kind').click()"); await esperar(500);
  console.log("tipos: categorias com tipos", tipos0, "| tipos visíveis", nTipos, "| lista", await ev("document.querySelectorAll('#grid .card').length"), "cartões sob", JSON.stringify(await ev("document.querySelector('#home .title-text').textContent")), "| ícones na lateral:", await ev("document.querySelectorAll('#groups button > .i').length"));
  await foto("06d-loja-tipo");
  await ev("document.querySelector('#groups .trend') && document.querySelector('#groups .trend').click()"); await esperar(500);
  console.log("em alta:", await ev("document.querySelectorAll('#grid .card').length"), "cartões sob", JSON.stringify(await ev("document.querySelector('#home .title-text').textContent")), "| primeiros:", await ev("[...document.querySelectorAll('#grid .card h3, #grid .card .name')].slice(0, 4).map((e) => e.textContent.trim()).join(', ')"));
  await foto("06e-loja-em-alta");
  await ev("document.querySelector('#groups .all').click()"); await esperar(300);
  await ev("document.getElementById('tab-sandboxes').click()"); await esperar(1500);
  console.log("sandboxes:", await ev("document.querySelectorAll('#sandboxes-page .sbx-card').length + ' cartões, form ' + !!document.getElementById('sbx-name')"));
  await foto("98-sandboxes");
  await send("Page.reload"); await esperar(600); await ate("document.querySelectorAll('.card').length > 10");
  console.log("após recarregar com #store → aba:", await ev("document.querySelector('#tabs [aria-selected=true]').textContent"));
  await tab("tab-apps");
  await send("Emulation.setDeviceMetricsOverride", { width: 390, height: 844, deviceScaleFactor: 2, mobile: true });
  await esperar(800);
  console.log("celular Meus apps: scrollWidth", await ev("document.documentElement.scrollWidth"), "innerWidth", await ev("innerWidth"));
  await tab("tab-store"); await esperar(500);
  await ev("document.querySelector('#groups .grp-name:not(.all)').click()"); await esperar(500);
  console.log("celular Loja: scrollWidth", await ev("document.documentElement.scrollWidth"), "| fichas visíveis:", await ev("[...document.querySelectorAll('#groups button')].filter((b) => b.offsetParent).length"), "| setas escondidas:", await ev("[...document.querySelectorAll('#groups .chev')].every((b) => !b.offsetParent)"));
  await foto("07b-celular-loja");
  await ev("document.querySelector('#groups .all').click()"); await tab("tab-apps"); await esperar(300);
  await abrir(app); await esperar(2500); await botao("Personalizar"); await ate("!!document.querySelector('#custom .cust')", 10000); await esperar(600);
  await ev("document.getElementById('custom').scrollIntoView()"); await esperar(300);
  console.log("celular Personalizar: scrollWidth", await ev("document.documentElement.scrollWidth"), "| diálogo cabe:", await ev("(() => { const r = document.getElementById('panel').getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth; })()"));
  await foto("07-celular-personalizar");
  return fim();
})().catch((e) => { console.error("FALHOU:", e); process.exit(1); });
