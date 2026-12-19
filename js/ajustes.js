'use strict';
/* ---------- la configuración (el engrane de abajo): el tamaño de letra, la versión de la Biblia, las palabras de Dios en rojo
   y el tema (el del sistema, claro u oscuro). Con la sesión iniciada, todo viaja con tu cuenta (cuenta.js, parte «ajustes») ---------- */
const SIZES = [['s', 'Pequeña', 0.88], ['m', 'Normal', 1], ['l', 'Grande', 1.15], ['xl', 'Muy grande', 1.32]];
const SIZE_KEY = 'conexiones-biblia-tamano';
function savedSize() {
  try { const v = localStorage.getItem(SIZE_KEY); return SIZES.some((s) => s[0] === v) ? v : 'm'; } catch (_) { return 'm'; }
}
function applySize(v, save) {
  if (v === 'm') delete document.documentElement.dataset.tam; else document.documentElement.dataset.tam = v;
  if (save) { try { localStorage.setItem(SIZE_KEY, v); } catch (_) { /* sin memoria: vale solo mientras la página esté abierta */ } }
  document.querySelectorAll('#cfgSize input').forEach((i) => { i.checked = i.value === v; });
  requestAnimationFrame(remeasure);                     /* cambian las filas que no caben en 3 líneas */
}
const VER_BTN = { rv: ['RV1909', 'RV'], bes: ['BES', 'BES'], ambas: ['Las dos', 'Ambas'] };   /* (el nombre corto: en el reporte de un error) */
const VER_OPTS = [['rv', 'Reina-Valera 1909', ''], ['bes', 'Español Sencillo', 'BES, en español actual'], ['ambas', 'Las dos', 'el versículo que estudias, en ambas']];
const THEME_KEY = 'conexiones-biblia-tema';            /* 'claro' u 'oscuro'; sin guardar, el del sistema (en <head> se pone antes de pintar) */
function savedTheme() { try { const t = localStorage.getItem(THEME_KEY); return t === 'claro' || t === 'oscuro' ? t : 'sistema'; } catch (_) { return 'sistema'; } }
function applyTheme(t, save) {
  const r = document.documentElement;
  if (t === 'claro') r.dataset.theme = 'light'; else if (t === 'oscuro') r.dataset.theme = 'dark'; else delete r.dataset.theme;
  for (const m of document.querySelectorAll('meta[name="theme-color"]'))   /* la barra del teléfono, del mismo color */
    m.setAttribute('content', t === 'oscuro' || (t === 'sistema' && /dark/.test(m.getAttribute('media') || '')) ? '#0b0b0b' : '#f9f9f9');
  if (save) { try { if (t === 'sistema') localStorage.removeItem(THEME_KEY); else localStorage.setItem(THEME_KEY, t); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ } }
  document.querySelectorAll('#cfgTheme input').forEach((i) => { i.checked = i.value === t; });
}
/* ---------- las pistas ----------
   Una burbuja de un renglón junto al lugar del gesto, que se va sola (a los 6 s, o al tocar o desplazar). Sale hasta 3
   veces (una por visita) y ya no vuelve en cuanto se usa ese gesto (hintDone). Por dispositivo. En Perfil, «Volver a ver
   las pistas» las trae todas otra vez. Si encima hay otra ventana, espera a la siguiente ocasión. */
const HINT_KEY = 'conexiones-biblia-pistas', HINT_MAX = 3;
const hint = { el: null, k: '', t: 0, at: 0, seen: new Set() };
function hintsGet() { try { const o = JSON.parse(localStorage.getItem(HINT_KEY) || '{}'); return o && typeof o === 'object' && !Array.isArray(o) ? o : {}; } catch (_) { return {}; } }
function hintsPut(o) { try { if (Object.keys(o).length) localStorage.setItem(HINT_KEY, JSON.stringify(o)); else localStorage.removeItem(HINT_KEY); } catch (_) { /* sin almacenamiento: solo por ahora */ } }
function hintHide() { clearTimeout(hint.t); if (hint.el) hint.el.remove(); hint.el = null; hint.k = ''; }
function hintDone(k) {                                  /* se usó el gesto: esa pista ya no sale */
  if (hint.k === k) hintHide();
  const o = hintsGet(); if (o[k] === -1) return;
  o[k] = -1; hintsPut(o);
}
function hintShow(k, a, text, r0) {                     /* a: junto a qué; r0: el lugar exacto (si no, el de a; con dn, debajo) */
  if (hint.el || hint.seen.has(k) || !a || !a.isConnected) return false;
  const o = hintsGet(), n = +o[k] || 0; if (n < 0 || n >= HINT_MAX) return false;
  const dl = [...document.querySelectorAll('dialog[open]')], top = dl[dl.length - 1];
  if (top && !top.contains(a)) return false;            /* encima hay otra ventana */
  const r = r0 || a.getBoundingClientRect();
  if (!r0 && (!r.width || r.bottom < 0 || r.top > innerHeight)) return false;
  hint.seen.add(k); o[k] = n + 1; hintsPut(o);
  const b = el('div', 'hint-b', text); b.setAttribute('role', 'status');
  (a.closest('dialog') || document.body).append(b);     /* dentro de la ventana, para quedar encima de ella */
  const w = b.offsetWidth, h = b.offsetHeight, cx = (r.left + r.right) / 2;
  const up = !r.dn && r.top - 10 - h >= 8, y = up ? r.top - 10 - h : Math.min(innerHeight - 8 - h, r.bottom + 10);
  const x = Math.max(8, Math.min(innerWidth - 8 - w, cx - w / 2));
  b.classList.add(up ? 'up' : 'dn');
  b.style.left = Math.round(x) + 'px'; b.style.top = Math.round(y) + 'px';
  b.style.setProperty('--ax', Math.round(Math.max(14, Math.min(w - 14, cx - x))) + 'px');   /* el piquito, hacia el lugar */
  hint.el = b; hint.k = k; hint.at = performance.now(); hint.t = setTimeout(hintHide, 6000);
  return true;
}
function hintsReset() { hintHide(); hint.seen.clear(); try { localStorage.removeItem(HINT_KEY); } catch (_) { /* sin almacenamiento */ } }
let hintBibT = 0;
function hintBibSoon() {                                /* en la Biblia, un rato después de mostrar un pasaje: mantener presionado un versículo */
  clearTimeout(hintBibT);
  hintBibT = setTimeout(() => {                         /* en Lectura, tocarlo abre sus opciones; en Estudio, mantenerlo presionado lo copia */
    const V = '#listBody .rd-v[data-v]', H = '#listBody .lv-head .lv-vt', tabs = stMulti() && !stAll(), C = rd.on ? [['vlong', V, 'Mantén presionado un versículo para ver sus opciones'], ['dtap', V, 'Toca dos veces un versículo para marcarlo']]
      : [...(tabs ? [['stact', H, 'Toca un versículo para ver sus conexiones'], ['vlong', H, 'Mantén presionado un versículo para ver sus opciones']] : []),
        ['vhold', '#listBody a.lv-go, #listBody a.ls-go', 'Mantén presionada una conexión para copiarla']];
    const lim = innerHeight - ($('tabbar').offsetHeight || 0) - 8;   /* (encima de la barra de abajo) */
    for (const [k, sel, tx] of C) {
      for (const a of document.querySelectorAll(sel)) {
        const r = a.getClientRects()[0];
        if (r && r.width && r.top > 120 && r.top + 28 < lim) { if (hintShow(k, a, tx, { left: r.left, right: Math.min(r.right, r.left + 200), top: r.top, bottom: r.top + 28 })) return; break; }
      }
    }
    const ch = $('rdcT');                               /* en el teléfono: deslizar para cambiar de capítulo */
    if (rd.on && !$('rdChap').hidden && !$('chNav').hidden && matchMedia('(pointer: coarse)').matches) hintShow('swipe', ch, 'Desliza a un lado para cambiar de capítulo');
  }, 2500);
}
function wireTips() {
  try { localStorage.removeItem('conexiones-biblia-ayudas-cerradas'); localStorage.removeItem('conexiones-biblia-ayudas-fijas'); } catch (_) { /* los recuadros de antes */ }
  document.addEventListener('pointerdown', () => { if (hint.el) hintHide(); }, true);
  document.addEventListener('scroll', () => { if (hint.el && performance.now() - hint.at > 600) hintHide(); }, true);
  document.addEventListener('close', (e) => { if (hint.el && e.target.contains && e.target.contains(hint.el)) hintHide(); }, true);
  window.addEventListener('resize', () => { if (hint.el && performance.now() - hint.at > 600) hintHide(); });
  const b = document.getElementById('cfgHints');
  if (b) b.addEventListener('click', () => { hintsReset(); toast('Las pistas volverán a salir.'); });
}
function wireCfg() {
  wireTips();
  /* la versión, también en el menú ⋮ (el del título y el de la barra de arriba) */
  const lm = $('lsMenu'), lab2 = (t) => { const d = el('div', 'mn-lab', t); d.setAttribute('role', 'presentation'); return d; };
  const sp2 = el('div', 'mn-sep');
  sp2.setAttribute('role', 'separator');
  lm.append(sp2, lab2('Versión'));                      /* después de «Este pasaje» y «Vista» */
  for (const [k, name] of VER_OPTS) {
    const it = el('button'), chk = chkEl('mn-chk');
    it.type = 'button'; it.dataset.ver = k; it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', String(k === verPref));
    chk.setAttribute('aria-hidden', 'true'); it.append(chk, el('span', null, name)); lm.append(it);
  }
  const sp3 = el('div', 'mn-sep'); sp3.setAttribute('role', 'separator');
  lm.append(sp3, $('lsRep'));                           /* «Reportar un error», al final */
  lm.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[data-ver]'); if (!it) return;
    applyVer(it.dataset.ver, true);
  });
  /* la ventana de la configuración */
  const cs = $('cfgSize');
  for (const [k, name, f] of SIZES) {
    const lb = el('label'), r = el('input'), aa = el('span', 'cfg-aa', 'Aa');
    r.type = 'radio'; r.name = 'cfgSize'; r.value = k;
    aa.style.fontSize = Math.round(17 * f) + 'px'; aa.setAttribute('aria-hidden', 'true');
    lb.append(r, aa, el('span', 'cfg-sn', name)); cs.append(lb);
  }
  cs.addEventListener('change', (e) => { if (e.target.name === 'cfgSize') applySize(e.target.value, true); });
  const cv = $('cfgVer');
  for (const [k, name, hint] of VER_OPTS) {
    const lb = el('label', 'cfg-opt'), r = el('input'), tx = el('span', 'cfg-ot');
    r.type = 'radio'; r.name = 'cfgVer'; r.value = k; r.checked = k === verPref;
    tx.append(el('b', null, name)); if (hint) tx.append(el('small', null, hint));
    lb.append(r, tx); cv.append(lb);
  }
  cv.addEventListener('change', (e) => { if (e.target.name === 'cfgVer') applyVer(e.target.value, true); });
  const wj = $('cfgWj'); wj.checked = wjOn;
  wj.addEventListener('change', () => applyWj(wj.checked, true));
  { const c = $('cfgRdNl'); c.checked = nlOn(); c.addEventListener('change', () => applyNl(c.checked, true)); }
  for (const [id, k] of [['cfgIcoNt', 'nt'], ['cfgIcoSt', 'st']]) { const c = $(id); c.checked = icoOn(k); c.addEventListener('change', () => applyIco(k, c.checked, true)); }
  $('cfgTheme').addEventListener('change', (e) => { if (e.target.name === 'cfgTheme') applyTheme(e.target.value, true); });
  $('acctDlg').addEventListener('change', (e) => { if (e.target.closest && e.target.closest('.cfg-more')) savedFlash($('acctDlg')); });   /* se guarda solo */
  applyTheme(savedTheme(), false);
  applySize(savedSize(), false);
}

/* ---------- selección ---------- */
const sr = $('sr');
/* ---------- controles ---------- */
function buildStaticUi() {
  wireMode(); wireLista(); wireSources(); wireReport(); wireMk(); wireSt(); wireToTop(); wireBars(); wireFs(); wireKeyboard(); wireCfg(); wireRecent(); wireTts(); wireAdd(); showNews();
  $('toolbar').addEventListener('submit', (e) => {
    e.preventDefault();
    if (!ready) { pending = $('jump').value; $('jumpMsg').classList.remove('err'); $('jumpMsg').textContent = 'Cargando…'; return; }
    if (runPassages($('jump').value, { clearNav: true })) { addRecent(pas.text); $('jump').blur(); qClose(); }
  });
  $('jump').addEventListener('input', () => { $('jumpMsg').textContent = ''; $('jumpMsg').classList.remove('err'); syncClear(); showRecent(true); });
  $('jumpBook').addEventListener('click', () => { pkOpen(); });   /* libro, capítulo y versículo */
  $('jumpClear').addEventListener('click', () => {
    $('jump').value = ''; syncClear(); $('jumpMsg').textContent = ''; $('jumpMsg').classList.remove('err'); $('jump').focus(); showRecent(true);
  });
  $('votes').addEventListener('input', () => { state.minIdx = +$('votes').value; renderPlotHead(); refreshView(); });
  $('prev').addEventListener('click', () => step(-1));
  $('next').addEventListener('click', () => step(1));
}
const curHash = () => (pas.word ? '#palabra=' + pas.word.s : pas.search != null ? '#buscar=' + encodeURIComponent(pas.search) : pas.blocks.length ? '#' + pasHash(pas.blocks) : '');
function syncHash() {
  const h = curHash();
  if (h && location.hash !== h) setHash(h, false);      /* sin agregar entradas al historial; conserva la marca de «ir» */
}
const defaultChapter = () => bookFirst[BOOKS.findIndex((b) => b[0] === 'Isaías')] + 52;

/* ---------- fuentes y método ---------- */
function openSources() {
  const dlg = $('fuentes');
  hideVtip();
  const hoy = new Date().toLocaleDateString('es-MX', { day: 'numeric', month: 'long', year: 'numeric' });
  $('srcCite').textContent = 'Pérez Valdez, I. Conexiones de la Biblia [herramienta web]. Conexiones: OpenBible.info, Cross References (CC BY), versión de febrero de 2016, basadas en el Treasury of Scripture Knowledge. Texto: Reina-Valera 1909 y Biblia en Español Sencillo 2026 (AudioBiblia.org). Clasificación automática: Reina-Valera 1909. Palabras originales: STEPBible-Data (Tyndale House, CC BY 4.0). Consultado el ' + hoy + '.';
  if (dlg.showModal) { if (!dlg.open) dlg.showModal(); } else dlg.setAttribute('open', '');
}
function closeSources() { const dlg = $('fuentes'); if (dlg.close) dlg.close(); else dlg.removeAttribute('open'); }
function wireSources() {
  const dlg = $('fuentes');
  document.querySelectorAll('[data-src]').forEach((b) => b.addEventListener('click', openSources));
  $('srcX').addEventListener('click', closeSources);
  dlg.addEventListener('click', (e) => { if (e.target === dlg) closeSources(); });     /* clic en el fondo */
  dlg.addEventListener('close', () => { if (location.hash === '#fuentes') syncHash(); });
  $('srcCopy').addEventListener('click', async () => {
    const b = $('srcCopy'), t = $('srcCite').textContent;
    if (await copyText(t)) { b.textContent = 'Copiada'; setTimeout(() => { b.textContent = 'Copiar cita'; }, 2200); }
    else { const r = document.createRange(); r.selectNodeContents($('srcCite')); const sel = getSelection(); sel.removeAllRanges(); sel.addRange(r); b.textContent = 'Selecciona y copia'; }
  });
}

/* ---------- reportar un error ----------
   Abre un mensaje para el autor, por WhatsApp (con su formato: *negritas* y _cursivas_) o por correo (el mismo mensaje en
   texto simple): dos preguntas para contar el error y los datos que hacen falta para reproducirlo. */
const REP_MAIL = 'isperval@gmail.com', REP_WA = '526421043307', REP_LINE = '━━━━━━━━━━━━━━';
function repDevice() {
  const ua = navigator.userAgent || '';
  if (/Android/i.test(ua)) return 'Android';
  if (/iPhone|iPod/.test(ua)) return 'iPhone';
  if (/iPad/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1)) return 'iPad';   /* el iPad se presenta como Mac */
  if (/CrOS/.test(ua)) return 'ChromeOS';
  if (/Windows/.test(ua)) return 'Windows';
  if (/Macintosh|Mac OS X/.test(ua)) return 'Mac';
  if (/Linux/.test(ua)) return 'Linux';
  return 'Sin identificar';
}
/* el navegador y su versión; también si es la app instalada, si está dentro de otra app o dentro de otra página */
function repBrowser() {
  const ua = navigator.userAgent || '';
  const tests = [[/SamsungBrowser\/(\d+)/, 'Samsung Internet'], [/EdgA?\/(\d+)|EdgiOS\/(\d+)/, 'Edge'], [/OPR\/(\d+)|OPT\/(\d+)/, 'Opera'],
    [/FxiOS\/(\d+)|Firefox\/(\d+)/, 'Firefox'], [/CriOS\/(\d+)|Chrome\/(\d+)/, 'Chrome'], [/Version\/(\d+)[\d.]*(?: Mobile\/\S+)? Safari\//, 'Safari']];
  let name = 'Sin identificar';
  for (const [re, n] of tests) { const m = re.exec(ua); if (m) { name = n + ' ' + m.slice(1).find(Boolean); break; } }
  const where = [];
  let app = false, framed = false;
  try { app = matchMedia('(display-mode: standalone)').matches || navigator.standalone === true; } catch (_) { /* sin dato */ }
  try { framed = window.top !== window.self; } catch (_) { framed = true; }
  if (app) where.push('app instalada');
  else if (/; wv\)|FBA[NV]|Instagram/.test(ua)) where.push('dentro de otra app');
  if (framed) where.push('dentro de otra página');
  return name + (where.length ? ' · ' + where.join(' · ') : '');
}
function repData() {
  const tam = SIZES.find((x) => x[0] === (document.documentElement.dataset.tam || 'm'));
  return [['Pasaje o búsqueda', pas.text ? pas.label || pas.text : 'Ninguno'],
    ['Modo', rd.on ? 'Lectura' : 'Estudio'],
    ['Versión bíblica', (VER_BTN[verPref] || VER_BTN.rv)[0]],
    ['Tamaño de letra', tam ? tam[1] : 'Normal'],
    ['Versión de la aplicación', NOVEDADES.version],
    ['Dispositivo', repDevice()],
    ['Navegador', repBrowser()],
    ['Enlace', SITE + curHash()]];
}
/* wa: con el formato de WhatsApp; sin él, el mismo mensaje para el correo */
function repText(wa) {
  const b = (t) => (wa ? '*' + t + '*' : t), i = (t) => (wa ? '_' + t + '_' : t);
  return [b('CONEXIONES DE LA BIBLIA'), i('Reporte de error'), '',
    b('¿Qué problema encontraste?'), 'Describe brevemente lo sucedido:', '', '',
    b('¿Qué esperabas que sucediera?'), i('Opcional:'), '', '',
    i('Si es posible, adjunta una captura de pantalla.'), '',
    REP_LINE, b('INFORMACIÓN DEL REPORTE'), i('Datos generados automáticamente'), '',
    ...repData().map(([k, v]) => '• ' + b(k + ':') + ' ' + v),
    REP_LINE, '',
    i('¡Gracias por ayudarnos a mejorar Conexiones de la Biblia!')].join('\n');
}
/* en Android, el enlace pide el WhatsApp de siempre (com.whatsapp): si el teléfono también tiene WhatsApp Business y
   este se queda con los enlaces de wa.me, se abriría ahí aunque no se use. Si no está WhatsApp, el navegador sigue a wa.me.
   Dentro de otra app (vista web) o en otros sistemas, wa.me como siempre. */
function repWaHref(text) {
  const t = encodeURIComponent(text), web = 'https://wa.me/' + REP_WA + '?text=' + t, ua = navigator.userAgent || '';
  if (!/Android/i.test(ua) || /; wv\)/.test(ua)) return web;
  return 'intent://send?phone=' + REP_WA + '&text=' + t + '#Intent;scheme=whatsapp;package=com.whatsapp;S.browser_fallback_url=' + encodeURIComponent(web) + ';end';
}
function openReport() {
  $('repMail').href = 'mailto:' + REP_MAIL + '?subject=' + encodeURIComponent('Reporte de error · Conexiones de la Biblia') + '&body=' + encodeURIComponent(repText(false));
  $('repWa').href = repWaHref(repText(true));
  const d = $('repDlg');
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
}
function closeReport() { const d = $('repDlg'); if (d.close) d.close(); else d.removeAttribute('open'); }
/* el nombre del autor, al pie: un correo con asunto y un saludo ya escritos */
const CONTACT_SUBJ = 'Comentario sobre Conexiones de la Biblia';
const CONTACT_BODY = ['Hola, Ismael:', '', 'Te escribo porque uso Conexiones de la Biblia y quiero compartirte lo siguiente:', '', '', '', 'Bendiciones,', ''].join('\n');
function wireReport() {
  $('authorMail').href = 'mailto:' + REP_MAIL + '?subject=' + encodeURIComponent(CONTACT_SUBJ) + '&body=' + encodeURIComponent(CONTACT_BODY);
  document.querySelectorAll('[data-rep]').forEach((b) => b.addEventListener('click', openReport));
  $('repX').addEventListener('click', closeReport);
  const d = $('repDlg');
  d.addEventListener('click', (e) => { if (e.target === d) closeReport(); });       /* clic en el fondo */
  for (const id of ['repMail', 'repWa']) $(id).addEventListener('click', () => setTimeout(closeReport, 300));
}

