'use strict';
/* ---------- el buscador desde la barra de arriba ----------
   La cita de la barra (con su lupa) o la tecla «/» abren el buscador de arriba encima de la página, sin perder el lugar:
   otro pasaje o palabras, el modo, el orden y los filtros. Se cierra al buscar, al cambiar de modo,
   con Esc o tocando fuera (ese toque no hace nada más). Mientras flota, un espacio igual guarda su lugar. */
let qSp = null;
const qOn = () => $('toolbar').classList.contains('flot');
function qOpen() {
  const tb = $('toolbar'), j = $('jump');
  if (!qOn()) {
    setMenu(false); hideVtip();
    const hid = !tb.offsetHeight;                                   /* en Lectura el buscador no ocupa lugar, no hace falta guardárselo */
    tb.style.setProperty('--qw', (tb.offsetWidth || $('rdRun').offsetWidth + 32) + 'px');
    if (!hid) { qSp = el('div', 'tb-space'); qSp.style.height = tb.offsetHeight + 'px'; qSp.setAttribute('aria-hidden', 'true'); tb.before(qSp); }
    tb.classList.add('flot'); $('qVeil').hidden = false;
  }
  try { j.focus({ preventScroll: true }); j.select(); } catch (_) { /* sin foco */ }
}
function qClose() {
  if (!qOn()) return;
  const tb = $('toolbar');
  tb.classList.remove('flot'); tb.style.removeProperty('--qw');
  if (qSp) { qSp.remove(); qSp = null; }
  $('qVeil').hidden = true;
  showRecent(false);
}
function wireQ() {
  $('rdRunQ').addEventListener('click', () => (qOn() ? qClose() : qOpen()));
  window.addEventListener('pointerdown', (e) => {         /* tocar fuera lo cierra, y ese toque no hace nada más (como los menús) */
    if (!qOn() || $('toolbar').contains(e.target) || $('rdRunQ').contains(e.target) || (e.target.closest && e.target.closest('#lpMenu'))) return;
    qClose(); menuEat = performance.now(); e.stopImmediatePropagation();
    if (e.pointerType === 'mouse') e.preventDefault();
  }, true);
  window.addEventListener('keydown', (e) => {            /* Esc: primero lo de dentro (la lista de recientes), luego el buscador */
    if (e.key === 'Escape' && qOn()) { if ($('recent').hidden) qClose(); return; }
  }, true);
  document.addEventListener('keydown', (e) => {
    if (e.key !== '/' || e.ctrlKey || e.metaKey || e.altKey || document.querySelector('dialog[open]')) return;
    const t = e.target; if (t && t.closest && t.closest('input, textarea, select, [contenteditable]')) return;
    e.preventDefault();
    const r = $('toolbar').getBoundingClientRect();
    if (!qOn() && r.bottom > 40 && r.top < innerHeight) { const j = $('jump'); j.focus(); j.select(); } else qOpen();   /* «/»: el buscador (si no se ve, flotando) */
  });
  window.addEventListener('resize', () => { if (qOn()) $('toolbar').style.setProperty('--qw', (qSp ? qSp.offsetWidth : $('rdRun').offsetWidth + 32) + 'px'); });
  for (const t of ['popstate', 'hashchange']) window.addEventListener(t, qClose);   /* atrás o adelante del navegador: se cierra */
}
/* ---------- mantener el lugar al cambiar todo de una vez ----------
   «Ver todas las conexiones», «Ver solo los versículos», «Ver textos completos» y «Ver textos en 3 líneas» cambian el alto
   de la página arriba y abajo de lo que se está viendo. Antes del cambio se toma un punto (el versículo o la conexión de
   la flecha que se presionó; desde el menú ⋮, lo primero que se ve debajo de la barra) y, ya acomodada la página, se deja
   donde estaba. Si ese versículo se cierra o esa conexión se acorta, su principio queda a la vista. */
function placeRef(from) {                               /* { g: el versículo, li: la conexión (si hay) } */
  if (from) return { g: from.closest('.ls-grp'), li: from.classList.contains('lv-exp') ? from.closest('.lv-row') : null };
  const g = [...$('listBody').querySelectorAll('.ls-grp')].find((x) => x.getBoundingClientRect().bottom > RUNH + 2);
  if (!g) return null;
  const cov = RUNH + lvCover(g);
  const li = g.classList.contains('closed') ? null : [...g.querySelectorAll('.lv-row')].find((r) => r.getBoundingClientRect().bottom > cov + 4) || null;
  return { g, li: li && li.getBoundingClientRect().top < innerHeight ? li : null };
}
function keepPlace(ref, fn) {
  const g = ref && ref.g;
  if (!g || !g.isConnected) { fn(); return; }
  const li = ref.li && ref.li.isConnected && ref.li.offsetParent ? ref.li : null;
  const open0 = !g.classList.contains('closed'), gt0 = g.getBoundingClientRect().top;
  const y0 = open0 ? Math.max(gt0, RUNH) : gt0;          /* donde se ve el versículo (su encabezado fijo, si lo estaba) */
  const lt0 = li ? li.getBoundingClientRect().top : 0, lh0 = li ? li.offsetHeight : 0;
  const de = document.documentElement; de.style.overflowAnchor = 'none';   /* que el navegador no acomode por su cuenta */
  fn();
  const fix = () => {
    if (!g.isConnected) return;
    const open = !g.classList.contains('closed');
    let now, want;
    if (li && open && li.isConnected && li.offsetParent) {   /* la conexión: donde estaba; si se acortó, su principio a la vista */
      now = li.getBoundingClientRect().top;
      want = li.offsetHeight < lh0 - 1 ? Math.max(lt0, RUNH + lvCover(g) + 6) : lt0;
    } else {                                            /* el versículo: si sigue abierto, igual; si se cerró o se abrió, su encabezado donde se veía */
      now = g.getBoundingClientRect().top;
      want = open0 && open ? gt0 : y0;
    }
    if (Math.abs(now - want) > 0.5) window.scrollBy(0, now - want);
  };
  fix();
  requestAnimationFrame(() => requestAnimationFrame(() => { fix(); de.style.overflowAnchor = ''; }));
}
const openAll = () => { setAllGroups(true); remeasure(); };   /* ya medido, para acomodar la página de una vez */
/* ---------- mantener presionada una flecha: lo mismo para todos ----------
   La flecha de un versículo (mostrar u ocultar sus conexiones) y la ⌄ de una conexión (su texto completo o en 3 líneas):
   tocarlas cambia solo esa; mantenerlas presionadas (o con clic derecho) abre un menú corto que lo hace con todas, con
   solo las opciones que cambian algo. */
const LP_SEL = '.ls-tog, .lv-exp';
let lp = null;                                          /* { b, x, y, timer, done, until } */
function lpCancel() { if (lp && !lp.done) clearTimeout(lp.timer); if (!lp || !lp.done) lp = null; }
function lpItems(b) {
  if (b.id === 'jumpGo') return qmItems();
  const body = $('listBody'), out = [];
  if (b.classList.contains('ls-tog')) {
    const gs = [...body.querySelectorAll('.ls-grp')], closed = gs.filter((g) => g.classList.contains('closed')).length;
    if (gs.length < 2) return out;
    if (closed > 0) out.push(['Ver todas las conexiones', $('lsOpen').querySelector('svg').outerHTML, () => keepPlace(placeRef(b), openAll)]);
    if (closed < gs.length) out.push(['Ver solo los versículos', $('lsClose').querySelector('svg').outerHTML, () => keepPlace(placeRef(b), () => setAllGroups(false))]);
  } else {
    const rows = [...body.querySelectorAll('.lv-row')].filter((li) => !li.querySelector('.lv-exp').hidden), open = rows.filter((li) => li.classList.contains('open')).length;
    if (rows.length < 2) return out;
    const ic = (k) => '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + FULL_ICONS[k] + '</svg>';
    if (open < rows.length) out.push(['Ver textos completos', ic('on'), () => keepPlace(placeRef(b), () => setFull(true))]);
    if (open > 0) out.push(['Ver textos en 3 líneas', ic('off'), () => keepPlace(placeRef(b), () => setFull(false))]);
  }
  return out;
}
function lpClose() { const m = $('lpMenu'); if (m && !m.hidden) { m.hidden = true; m.textContent = ''; } }
/* ---- mantener presionada la lupa del buscador («Ver»): lo que se puede hacer con lo escrito ----
   Un pasaje: leerlo, estudiar sus conexiones, escucharlo, memorizarlo (si es corto), proyectarlo, agregarlo a un estudio,
   copiar su texto o compartirlo. Palabras: buscarlas (también en la otra versión) o compartir la búsqueda. Un número
   Strong: dónde aparece o compartirlo. Sin nada escrito: buscar por libro y capítulo, o las recientes. */
const QM_IC = {
  leer: '<path d="M4 5.5C6.5 4.5 9.5 4.6 12 6.2c2.5-1.6 5.5-1.7 8-.7V19c-2.5-1-5.5-.9-8 .7-2.5-1.6-5.5-1.7-8-.7z"/><path d="M12 6.2v13.5"/>',
  estudio: '<circle cx="6" cy="6" r="2.2"/><circle cx="18" cy="9" r="2.2"/><circle cx="8" cy="18" r="2.2"/><path d="M8 7l8 1.6M7.4 8.1l.4 7.7M16.3 10.6l-6.6 6"/>',
  bocina: '<path class="f" d="M4 9.5h3.5L12 6v12l-4.5-3.5H4z"/><path d="M15.5 9.5a3.5 3.5 0 0 1 0 5"/><path d="M18 7a7 7 0 0 1 0 10"/>',
  memorizar: '<path d="M5 4a1.4 1.4 0 0 1 1.4-1.4h11.2A1.4 1.4 0 0 1 19 4v2.9l-5.9 4.6a1.8 1.8 0 0 1-2.2 0L5 6.9z"/><path d="M9.5 2.6v7M14.5 2.6v7"/><path d="M12 11.7l1.53 3.29 3.6.43-2.66 2.47.7 3.56L12 19.69l-3.17 1.76.7-3.56-2.66-2.47 3.6-.43z"/>',
  proyectar: '<path d="M3 4.5h18"/><path d="M4.5 4.5v10h15v-10"/><path d="M12 14.5V18"/><path d="M8.5 21l3.5-3 3.5 3"/>',
  estudios: '<path d="M12.5 19.5h-8A1.5 1.5 0 0 1 3 18V7.5A1.5 1.5 0 0 1 4.5 6h5.9l1.9 2.5h7.2A1.5 1.5 0 0 1 21 10v2.5"/><path d="M18 14.5v6M15 17.5h6"/>',
  copiar: '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1"/>',
  compartir: '<circle cx="18" cy="5.5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="M8.2 10.8l7.6-4.1M8.2 13.2l7.6 4.1"/>',
  lupa: '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5"/>',
  version: '<path d="M4 6h10M4 10h7M4 14h10M4 18h7"/><path d="M17 8l3 3-3 3"/>',
  libros: '<path d="M12 6.5C10 5 7 4.6 3.5 5.2V19c3.5-.6 6.5-.2 8.5 1.3 2-1.5 5-1.9 8.5-1.3V5.2C17 4.6 14 5 12 6.5z"/><path d="M12 6.5v13.8"/><path d="M6 9.2h3M6 12.2h3M6 15.2h3"/><path d="M15 9.2h3M15 12.2h3M15 15.2h3"/>',
  reloj: '<path d="M4.5 12a7.5 7.5 0 1 0 2.2-5.3"/><path d="M4.5 4.5v3.2h3.2"/><path d="M12 8v4.2l2.8 1.8"/>'
};
const qmIc = (k) => '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + QM_IC[k] + '</svg>';
function qmItems() {
  const t = $('jump').value.trim(), out = [];
  if (!ready) return out;
  if (!t) {
    out.push(['Buscar por libro y capítulo', qmIc('libros'), () => { qClose(); pkOpen(); }]);
    if (recentList().length) out.push(['Búsquedas recientes', qmIc('reloj'), () => { qClose(); pkOpen('recientes'); }]);
    return out;
  }
  const wq = wordQuery(t);
  if (wq) {
    out.push(['Ver dónde aparece ' + wq, qmIc('lupa'), () => qmRun(t)]);
    out.push(['Compartir el enlace', qmIc('compartir'), () => qmLink(wq + ' · Conexiones de la Biblia', SITE + '#palabra=' + wq)]);
    return out;
  }
  const sq = textQuery(t);
  if (sq) {
    out.push(['Buscar «' + sq + '»', qmIc('lupa'), () => qmRun(t)]);
    for (const k of ['rv', 'bes']) if (k !== mainVer()) out.push(['Buscarlo en la ' + VERS[k].name, qmIc('version'), () => { applyVer(k, true); qmRun(t); }]);
    out.push(['Compartir la búsqueda', qmIc('compartir'), () => qmLink('«' + sq + '» · Conexiones de la Biblia', SITE + '#buscar=' + encodeURIComponent(sq))]);
    return out;
  }
  const bl = parsePassages(t, true).blocks;
  if (!bl.length) return out;
  const one = bl.length === 1, x = bl[0].v1 - bl[0].v0;
  out.push(['Leer', qmIc('leer'), () => qmRun(t, true)]);
  out.push(['Estudiar sus conexiones', qmIc('estudio'), () => qmRun(t, false)]);
  if (TTS_OK) out.push(['Escuchar', qmIc('bocina'), () => qmListen(t)]);
  if (one && x < MZ_MAXV) out.push(['Memorizar', qmIc('memorizar'), () => { qClose(); mzFrom(bl[0].v0, x); }]);
  out.push(['Proyectar', qmIc('proyectar'), () => { qClose(); pjOpen(() => { let rows = []; for (const b of bl) rows = rows.concat(pjRows(b.v0, b.v1)); return rows.length === 1 ? pjChapter(rows[0].s) : rows; }, bl[0].v0); }]);
  out.push(['Agregar a un estudio', qmIc('estudios'), () => { qClose(); stPick(bl.map((b) => ({ v: b.v0, x: b.v1 - b.v0 })), pasLabel(bl)); }]);
  out.push(['Copiar el texto', qmIc('copiar'), () => qmCopy(bl)]);
  out.push(['Compartir', qmIc('compartir'), () => qmShare(bl)]);
  return out;
}
function qmRun(t, lectura) {                            /* buscarlo (en Lectura o en Estudio, si se pidió) */
  const was = rd.on;
  if (lectura != null && lectura !== rd.on) setMode(lectura, true);
  $('jump').value = t; syncClear();
  if (runPassages(t, { clearNav: true })) { addRecent(pas.text); $('jump').blur(); qClose(); return true; }
  if (rd.on !== was) renderLista();
  return false;
}
function qmListen(t) {                                  /* leerlo en voz alta, desde el principio */
  if (!qmRun(t, true)) return;
  let n = 0;
  const go = () => { if (vstate === 'ready' && $('listBody').querySelector('.rd-v')) { ttsStart(); return; } if (++n < 240) requestAnimationFrame(go); };
  loadVerseText().then(() => requestAnimationFrame(go), () => {});
}
function qmText(bl, nov) {                              /* «Juan 3:16 (RV1909)» y su texto, de cada pasaje (nov: sin la versión, para compartir) */
  const out = [];
  for (const b of bl) {
    const x = b.v1 - b.v0, ref = refText(b.v0, x);
    if (out.length) out.push('');
    out.push(nov ? ref : ref + ' (' + verShort() + ')', passageText(b.v0, x));
    if (rdTwo()) out.push(...(nov ? [''] : ['', ref + ' (BES)']), besText(b.v0, x));
  }
  return out;
}
async function qmCopy(bl) {
  qClose();
  if (vstate !== 'ready') { try { await loadVerseText(); } catch (_) { toast('No se pudo cargar el texto.'); return; } }
  const ok = await copyText(qmText(bl).join('\n'));
  toast(ok ? 'Se copió ' + pasLabel(bl) + ' con su texto.' : 'No se pudo copiar.');
}
async function qmShare(bl) {
  qClose();
  const out = vstate === 'ready' ? qmText(bl, true) : [pasLabel(bl)];
  out.push('', SITE + '#' + pasHash(bl) + modeSfx());
  await qmSend(pasLabel(bl) + ' · Conexiones de la Biblia', out.join('\n'));
}
function qmLink(title, url) { qClose(); qmSend(title, title.replace(/ · Conexiones de la Biblia$/, '') + '\n' + url); }
async function qmSend(title, text) {
  const data = { title, text };
  let can = false;
  try { can = !!navigator.share && (!navigator.canShare || navigator.canShare(data)); } catch (_) { can = false; }
  if (can) {
    try { await navigator.share(data); return; }        /* en el mismo toque, sin esperar antes */
    catch (e) { if (e && e.name === 'AbortError') return; }
  }
  const ok = await copyText(text);
  toast(ok ? 'Se copió el mensaje con el enlace: pégalo donde quieras compartirlo.' : 'No se pudo compartir.');
}
function wireQm() {                                     /* la lupa: un toque busca; mantenerla presionada (o clic derecho), el menú */
  const g = $('jumpGo');
  g.addEventListener('pointerdown', (e) => {
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    lp = null;
    const p = { b: g, x: e.clientX, y: e.clientY, done: false, until: 0, timer: 0 };
    p.timer = setTimeout(() => {
      if (lp !== p) return;
      if (lpOpen(g)) { p.done = true; p.until = performance.now() + 4000; try { if (navigator.vibrate) navigator.vibrate(12); } catch (_) { /* sin vibración */ } }
      else lp = null;
    }, PRESS_MS);
    lp = p;
  });
  g.addEventListener('contextmenu', (e) => {
    e.preventDefault();
    const m = $('lpMenu');
    if (m && !m.hidden && lp && lp.b === g) return;     /* ya lo abrió el mantener presionado */
    if (lp) clearTimeout(lp.timer);
    if (lpOpen(g)) lp = { b: g, done: true, until: performance.now() + 700 }; else lp = null;
  });
  g.addEventListener('click', (e) => {                    /* el toque que abrió el menú no busca */
    if (e.detail !== 0 && lp && lp.done && lp.b === g && performance.now() < lp.until) { e.preventDefault(); e.stopImmediatePropagation(); }   /* (Intro: detail 0) */
    if (lp && lp.b === g) lp = null;
  }, true);
}
function lpOpen(b) {
  const items = lpItems(b); if (!items.length) return false;
  setMenu(false); hideVtip();
  let m = $('lpMenu');
  if (!m) { m = el('div', 'menu-pop lp-menu'); m.id = 'lpMenu'; m.setAttribute('role', 'menu'); m.setAttribute('aria-label', 'Para todos'); document.body.append(m); }
  m.textContent = '';
  for (const [t, svg, fn] of items) {
    const it = el('button'); it.type = 'button'; it.setAttribute('role', 'menuitem');
    it.innerHTML = svg; it.append(el('span', null, t));
    it.addEventListener('click', () => { lpClose(); lp = null; fn(); });
    m.append(it);
  }
  m.hidden = false;
  const r = b.getBoundingClientRect(), h = m.offsetHeight, w = m.offsetWidth;
  const top = r.bottom + 6 + h <= innerHeight - 8 ? r.bottom + 6 : Math.max(8, r.top - 6 - h);
  m.style.top = Math.round(top) + 'px'; m.style.left = Math.round(Math.max(8, Math.min(innerWidth - 8 - w, r.right - w))) + 'px';
  const f = m.querySelector('button'); if (f) try { f.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
  return true;
}
function wireLp() {
  const body = $('listBody');
  MENUS.push(['lpMenu', lpClose]);                      /* tocar fuera lo cierra (y ese toque no hace nada más) */
  body.addEventListener('pointerdown', (e) => {
    const b = e.target.closest && e.target.closest(LP_SEL);
    if (!b || (e.pointerType === 'mouse' && e.button !== 0)) return;
    lp = null;
    const p = { b, x: e.clientX, y: e.clientY, done: false, until: 0, timer: 0 };
    p.timer = setTimeout(() => {
      if (lp !== p) return;
      if (lpOpen(b)) { p.done = true; p.until = performance.now() + 4000; try { if (navigator.vibrate) navigator.vibrate(12); } catch (_) { /* sin vibración */ } }
      else lp = null;
    }, PRESS_MS);
    lp = p;
  });
  window.addEventListener('pointermove', (e) => { if (lp && !lp.done && Math.hypot(e.clientX - lp.x, e.clientY - lp.y) > 10) lpCancel(); }, true);
  const up = () => { if (!lp) return; if (lp.done) lp.until = performance.now() + 700; else lpCancel(); };
  window.addEventListener('pointerup', up, true);
  window.addEventListener('pointercancel', up, true);
  body.addEventListener('contextmenu', (e) => {           /* mantener presionado (o clic derecho): el menú, no el del navegador */
    const b = e.target.closest && e.target.closest(LP_SEL); if (!b) return;
    e.preventDefault();
    if (lp && lp.done && lp.b === b) return;
    if (lp) clearTimeout(lp.timer);
    if (lpOpen(b)) lp = { b, done: true, until: performance.now() + 700 }; else lp = null;
  });
  body.addEventListener('click', (e) => {                 /* el toque que abrió el menú no cambia esa flecha */
    if (!lp || !lp.done) return;
    const b = e.target.closest && e.target.closest(LP_SEL);
    if (b === lp.b && performance.now() < lp.until) { e.preventDefault(); e.stopImmediatePropagation(); }
    lp = null;
  }, true);
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') lpClose(); });
  window.addEventListener('scroll', () => { if (!lp || !lp.done || performance.now() > lp.until) lpClose(); }, { passive: true });   /* fijo junto a la flecha: si la página se mueve, se cierra */
}
/* leer el capítulo del versículo: Lectura, con el versículo a la vista y marcado un momento */
function rdsReadChapter() {
  const c = rdsCur; if (!c) return;
  const v = c.v, was = rd.on;
  rdsCloseAll();
  setMode(true, true);
  const before = pas.text;
  goTo(chapterName(verseChap[v]));
  if (pas.text === before && !was) { renderLista(); scrollToResults(); }
  let n = 0;
  const seek = () => {
    const sp = [...$('listBody').querySelectorAll('.rd-v[data-v]')].find((t) => +t.dataset.v <= v && v <= +t.dataset.e);
    if (!sp) { if (++n < 90) requestAnimationFrame(seek); return; }
    window.scrollTo(0, Math.max(0, sp.getBoundingClientRect().top + window.scrollY - 72));
    sp.classList.add('flash'); setTimeout(() => sp.classList.remove('flash'), 1900);
  };
  requestAnimationFrame(seek);
}
function rdsVerseText(c) {                              /* «Juan 3:16 — Porque de tal manera… (RV1909)» (y la BES, con «Las dos») */
  const x = c.e - c.v, ref = refText(c.v, x);
  let t = ref + ' — ' + passageText(c.v, x) + ' (' + verShort() + ')';
  if (rdTwo()) t += '\n' + ref + ' — ' + besText(c.v, x) + ' (BES)';
  return t;
}
function rdsCopy() {
  const c = rdsCur; if (!c) return;
  if (vstate !== 'ready') { $('rdsSt').textContent = 'Espera: el texto aún se está cargando.'; return; }
  const ref = refText(c.v, c.e - c.v);
  copyText(rdsVerseText(c)).then((ok) => { if (rdsCur === c) $('rdsSt').textContent = ok ? 'Se copió ' + ref + ' con su texto.' : 'No se pudo copiar.'; });
}
async function rdsShare() {
  const c = rdsCur; if (!c) return;
  const x = c.e - c.v, ref = refText(c.v, x), out = [ref];
  if (vstate === 'ready') { out.push(passageText(c.v, x)); if (rdTwo()) out.push('', besText(c.v, x)); }
  out.push('', SITE + hashFor(c.v, x) + modeSfx());
  const text = out.join('\n'), data = { title: ref + ' · Conexiones de la Biblia', text };
  let can = false;
  try { can = !!navigator.share && (!navigator.canShare || navigator.canShare(data)); } catch (_) { can = false; }
  if (can) {
    try { await navigator.share(data); return; }        /* en el mismo toque, sin esperar antes */
    catch (err) { if (err && err.name === 'AbortError') return; }
  }
  const ok = await copyText(text);
  if (rdsCur === c) $('rdsSt').textContent = ok ? 'Se copió el mensaje con el enlace: pégalo donde quieras compartirlo.' : 'No se pudo compartir.';
}
/* una ficha (vista compacta): su hoja */
function citeSheet(a) {
  hideVtip();
  const v = +a.dataset.v, x = +a.dataset.x || 0, g = a.closest('.ls-grp[data-v]');
  rdSheetOpen(v, v + x, null, false, { ctx: 'row', meta: g ? 'Conexión de ' + refText(+g.dataset.v, 0) : '' });
}
/* pasar a estudiar el versículo (con sus palabras originales abiertas, si se pidió) */
function rdStudy(withOg) {
  const c = rdsCur; if (!c) return;
  rdsCloseAll();
  if (withOg) ogOpen.add(c.v);
  if (rd.on && pkHas() && pas.blocks.some((b) => b.v0 <= c.v && c.v <= b.v1)) { modeSwitch(false, c.v, true); return; }   /* en el mismo pasaje, en ese versículo */
  setMode(false, true);
  const before = pas.text;
  goTo(refText(c.v, c.e - c.v));
  if (pas.text === before) { renderLista(); scrollToResults(); }
}
function rdListenHere() {
  const c = rdsCur; if (!c) return;
  const t = c.tts && c.tts.isConnected ? c.tts : c.span && c.span.isConnected ? c.span : $('listBody').querySelector('.rd-v[data-v="' + c.v + '"]');
  rdSheetClose();
  ttsStartAt(t);
}
/* el texto de la lectura, para copiar: la cita arriba y cada versículo con su número */
function rdAsText() {
  const out = [$('lsTitle').textContent + ' (' + (rdTwo() ? 'RV1909 y BES' : verShort()) + ')'];
  const line = (p) => [...p.querySelectorAll('.rd-v')].map((sp) => {
    const nb = sp.querySelector(':scope > .rd-n, :scope > .rd-cn'), v = +sp.dataset.v, e = +sp.dataset.e;
    return (e > v ? verseNo(v) + '-' + verseNo(e) : verseNo(v)) + ' ' + [...sp.childNodes].filter((x) => x !== nb && !(x.classList && x.classList.contains('rd-ntw'))).map((x) => x.textContent).join('').trim();
  }).join(' ');
  for (const sec of $('listBody').querySelectorAll('.rd-blk')) {
    if (sec.querySelector('.rd-h')) out.push('', sec.dataset.label);
    for (const col of sec.querySelectorAll('.rd-col')) {
      for (const n of col.children) {
        if (n.classList.contains('rd-p')) out.push('', line(n));
        else if (n.classList.contains('rd-poem')) { out.push(''); for (const q of n.children) out.push(line(q)); }
        else out.push('', n.textContent);
      }
    }
  }
  return out.join('\n').replace(/\n{3,}/g, '\n\n').trim();
}
function wireMode() {
  let saved = '';
  try { saved = localStorage.getItem(RD_KEY) || ''; } catch (_) { /* sin memoria */ }
  setMode(saved !== 'estudio', false);                  /* Lectura, si no se eligió Estudio */
  $('modeSeg').addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('button[data-mode]'); if (!b) return;
    modeSwitch(b.dataset.mode === 'lectura');
  });
  $('listBody').addEventListener('click', (e) => {     /* Lectura: tocar un versículo (su número o su texto) abre su hoja; su ✎ muestra u oculta su nota */
    const t = e.target; if (!t || !t.closest) return;
    const q = t.closest('.rd-ntp .rd-note, .rd-ntp .rd-npx');
    if (q) {                                            /* la nota de abajo: tocarla la cambia; su × la oculta */
      e.preventDefault();
      const v = +q.dataset.v;
      if (q.classList.contains('rd-npx')) {
        rdNtOpen.delete(v); mkPaintV(v);
        const a = $('listBody').querySelector('.rd-v[data-v="' + v + '"] .rd-nt'); if (a) a.focus({ preventScroll: true });
      } else rdSheetOpen(v, +q.dataset.e, $('listBody').querySelector('.rd-v[data-v="' + v + '"]'), true, { ctx: 'rd', mk: true });
      return;
    }
    const sb = t.closest('.rd-st');
    if (sb) { e.preventDefault(); const v = +sb.dataset.v; if (rdStOpen.has(v)) rdStOpen.delete(v); else rdStOpen.add(v); mkPaintV(v); return; }   /* el estudio: en qué estudios está, ahí mismo */
    const b = t.closest('.rd-n, .rd-cn, .rd-nt'), sp = b ? b.closest('.rd-v[data-v]') : t.closest('.rd-v[data-v]');
    if (!sp || e.defaultPrevented) return;
    const nt = !!b && b.classList.contains('rd-nt');
    if (nt) {                                           /* el ✎: la nota, ahí mismo (para cambiarla, se toca la nota) */
      e.preventDefault();
      const v = +sp.dataset.v;
      if (rdNtOpen.has(v)) rdNtOpen.delete(v); else rdNtOpen.add(v);
      mkPaintV(v);
      return;
    }
    if (DT.t && +sp.dataset.v === DT.v && performance.now() - DT.at < 350) {   /* el segundo toque: el marcador */
      e.preventDefault(); clearTimeout(DT.t); DT.t = 0;
      try { const se = window.getSelection(); if (se) se.removeAllRanges(); } catch (_) { /* sin selección */ }
      rdMkQuick(sp, e); return;
    }
    if (b && !nt && (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey)) return;   /* con Ctrl o Cmd, el versículo en otra pestaña */
    if (!b) { let sel = ''; try { sel = String(window.getSelection() || ''); } catch (_) { sel = ''; } if (sel.trim()) return; }   /* si se está seleccionando texto, no */
    e.preventDefault();
    clearTimeout(DT.t); DT.v = +sp.dataset.v; DT.at = performance.now();
    if (!b) { DT.t = setTimeout(() => { DT.t = 0; if (sp.isConnected) rdSheetOpen(+sp.dataset.v, +sp.dataset.e, sp, false, { ctx: 'rd', mk: false, lite: true }); }, 300); return; }   /* el texto: espera un segundo toque (el marcador); si no, la hoja reducida. La completa, con pulsación larga o el número */
    if (e.detail === 0) { DT.t = 0; rdSheetOpen(+sp.dataset.v, +sp.dataset.e, sp, false, { ctx: 'rd', mk: false }); return; }   /* con el teclado: ya */
    DT.t = setTimeout(() => { DT.t = 0; if (sp.isConnected) rdSheetOpen(+sp.dataset.v, +sp.dataset.e, sp, false, { ctx: 'rd', mk: false }); }, 300);   /* por si es un doble toque */
  });
  $('listBody').addEventListener('click', (e) => {
    const p = e.target.closest && e.target.closest('.lv-pin.on'); if (!p) return;
    const hd = p.nextElementSibling, vi = e.target.closest('.lv-vnt, .lv-vst');
    if (vi && hd) { const r = hd.querySelector(':scope > .lv-vt .' + (vi.classList.contains('lv-vst') ? 'lv-vst' : 'lv-vnt')); if (r) { r.click(); return; } }
    const b = e.target.closest('.og-btn, .ls-tog, .lv-mk, .lv-sb, .lv-nb');
    const cls = b ? ['og-btn', 'lv-mk', 'lv-sb', 'lv-nb', 'ls-tog'].find((c) => b.classList.contains(c)) : '';
    const o = cls && hd ? hd.querySelector('.' + cls) : null;
    if (o) {
      o.click();
      if (!/^(og-btn|lv-sb|lv-nb)$/.test(cls) || o.getAttribute('aria-expanded') !== 'true') return;
      const q = p.parentElement.querySelector(':scope > ' + (cls === 'og-btn' ? '.og' : cls === 'lv-sb' ? '.lv-stp' : '.lv-ntp'));   /* las palabras, los estudios o la nota: sube a verlos, debajo de la copia */
      if (q) { window.scrollTo({ top: Math.max(0, q.getBoundingClientRect().top + window.scrollY - RUNH - p.offsetHeight - 8), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); return; }
    }
    window.scrollTo({ top: Math.max(0, grpTop(p.parentElement) - RUNH), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  });
  $('listBody').addEventListener('keydown', (e) => {   /* como botón: también con la barra espaciadora */
    if (e.key !== ' ' || !e.target.matches || !e.target.matches('.rd-n, .rd-cn')) return;
    e.preventDefault(); e.target.click();
  });
  $('rdsClose').addEventListener('click', rdSheetClose);
  wireSheetDrag();
  $('rdsStudy').addEventListener('click', () => { if (rd.on) rdStudy(false); else rdsReadChapter(); });
  $('rdsAll').addEventListener('click', () => rdStudy(false));
  $('rdsMoreBtn').addEventListener('click', () => rdsMore($('rdsMoreBox').hidden));
  $('rdsWordsAll').addEventListener('click', () => rdStudy(true));
  $('rdsListen').addEventListener('click', rdListenHere);
  $('rdsCopyL').addEventListener('click', rdsCopy);
  $('rdsChap').addEventListener('click', rdsReadChapter);
  $('rdsCopy').addEventListener('click', rdsCopy);
  $('rdsShare').addEventListener('click', rdsShare);
  $('rdsBack').addEventListener('click', () => {
    const p = rdsStack.pop(); if (!p) return;
    mkNoteFlush();
    rdSheetOpen(p.v, p.e, p.span, false, { ctx: p.ctx, tts: p.tts, meta: p.meta, keep: true });
  });
  const d = $('rdSheet');
  d.addEventListener('click', (e) => { if (e.target === d) rdSheetClose(); });   /* toque afuera de la hoja */
  d.addEventListener('close', () => { rdsCur = null; });
  wireMir();
  $('rdPrev').addEventListener('click', () => { $('prev').click(); rdNavScroll(); });   /* el capítulo nuevo, desde su principio */
  $('rdNext').addEventListener('click', () => { $('next').click(); rdNavScroll(); });
  $('rdListen').addEventListener('click', rdRunListen);
  $('rdcB').addEventListener('click', () => { if (pkHas()) pkOpen('libros'); });
  $('rdcN').addEventListener('click', () => { if (pkHas()) pkOpen('cap'); });
  $('rdcMode').addEventListener('click', () => modeSwitch(!rd.on));
  $('rdcPrev').addEventListener('click', () => rdSwipeGo(-1));
  $('rdcNext').addEventListener('click', () => rdSwipeGo(1));
  wireSwipe(); wirePinch();
  window.addEventListener('scroll', () => {              /* la barra aparece cuando el título ya quedó debajo de ella */
    if (rd.runQ) return;
    rd.runQ = true;
    requestAnimationFrame(() => { rd.runQ = false; const was = rd.headSeen; rdHeadSeen(); if (was !== rd.headSeen) rdRunSync(); else { if (!$('rdRun').hidden) rdRunLabel(); rdChapSync(); } pinSync(); lastQ(); });
  }, { passive: true });
  if ('ResizeObserver' in window) new ResizeObserver(rdLayoutQ).observe(document.querySelector('.wrap'), { box: 'border-box' });   /* también su relleno de abajo */
  window.addEventListener('resize', () => { rd.runKey = ''; rdLayoutQ(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(rdLayoutQ);
}

