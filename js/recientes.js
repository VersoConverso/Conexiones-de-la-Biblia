'use strict';
/* ---------- búsquedas recientes: las últimas 8, guardadas en este teléfono ---------- */
const RECENT_KEY = 'conexiones-biblia-recientes', RECENT_MAX = 8;
let recentMem = null;
function recentList() {
  if (!recentMem) {
    let a = [];
    try { a = JSON.parse(localStorage.getItem(RECENT_KEY) || '[]'); } catch (_) { a = []; }
    recentMem = Array.isArray(a) ? a.filter((x) => typeof x === 'string' && x).slice(0, RECENT_MAX) : [];
  }
  return recentMem;
}
function saveRecent(list) {
  recentMem = list.slice(0, RECENT_MAX);
  try { localStorage.setItem(RECENT_KEY, JSON.stringify(recentMem)); } catch (_) { /* sin memoria: valen mientras la página esté abierta */ }
}
const addRecent = (t) => { if (t) saveRecent([t].concat(recentList().filter((x) => x !== t))); };
function renderRecent() {
  const box = $('recent'), list = recentList();
  box.textContent = '';
  const head = el('div', 'rc-head'), clr = el('button', 'linkbtn', 'Borrar todas');
  clr.type = 'button'; clr.dataset.rc = 'all';
  head.append(el('span', null, 'Búsquedas recientes'), clr);
  box.append(head);
  for (const t of list) {
    const row = el('div', 'rc-item'), go = el('button', 'rc-go', t), x = el('button', 'rc-x'); x.innerHTML = XI_SVG;
    go.type = 'button'; x.type = 'button'; go.dataset.t = t; x.dataset.t = t; x.dataset.rc = 'del';
    x.title = 'Quitar'; x.setAttribute('aria-label', 'Quitar «' + t + '» de las recientes');
    row.append(go, x); box.append(row);
  }
}
function recentFit() {                                   /* que quepa en lo que se ve: con el teclado abierto, sobre el teclado */
  const box = $('recent');
  if (box.hidden) return;
  const vv = window.visualViewport, bottom = vv ? vv.offsetTop + vv.height : innerHeight;
  box.style.setProperty('--rcmax', Math.max(110, Math.floor(bottom - box.getBoundingClientRect().top - 10)) + 'px');
}
function showRecent(on) {
  const box = $('recent'), want = !!on && ready && !$('jump').value && recentList().length > 0;
  if (want) renderRecent();
  box.hidden = !want;
  if (want) { recentFit(); requestAnimationFrame(recentFit); }
}
function wireRecent() {
  const jump = $('jump'), box = $('recent');
  if (window.visualViewport) { window.visualViewport.addEventListener('resize', recentFit); window.visualViewport.addEventListener('scroll', recentFit); }
  window.addEventListener('resize', recentFit);
  jump.addEventListener('focus', () => showRecent(true));
  jump.addEventListener('click', () => showRecent(true));
  jump.addEventListener('blur', () => setTimeout(() => { if (!box.contains(document.activeElement) && document.activeElement !== jump) showRecent(false); }, 120));
  jump.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowDown' && !box.hidden) { e.preventDefault(); const f = box.querySelector('.rc-go'); if (f) f.focus(); }
    else if (e.key === 'Escape' && !box.hidden) showRecent(false);
  });
  box.addEventListener('mousedown', (e) => { if (e.target.closest('button')) e.preventDefault(); });   /* que el cuadro no pierda el cursor */
  box.addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    if (b.dataset.rc === 'all') { saveRecent([]); showRecent(false); jump.focus(); return; }
    if (b.dataset.rc === 'del') { saveRecent(recentList().filter((x) => x !== b.dataset.t)); showRecent(true); jump.focus(); return; }
    showRecent(false);
    if (runPassages(b.dataset.t, { clearNav: true })) { addRecent(pas.text); jump.blur(); qClose(); }
  });
  box.addEventListener('keydown', (e) => {
    const items = [...box.querySelectorAll('.rc-go')], i = items.indexOf(document.activeElement);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      const j = i + (e.key === 'ArrowDown' ? 1 : -1);
      if (j < 0) jump.focus(); else if (j < items.length) items[j].focus();
    } else if (e.key === 'Escape') { e.preventDefault(); showRecent(false); jump.focus(); }
  });
  box.addEventListener('focusout', () => setTimeout(() => { if (!box.contains(document.activeElement) && document.activeElement !== jump) showRecent(false); }, 120));
  document.addEventListener('click', (e) => {          /* clic fuera las oculta (un botón ya redibujado no cuenta como «fuera») */
    const t = e.target;
    if (!box.hidden && t.isConnected && !(t.closest && t.closest('.jumpbox, #recent, #rdRunQ'))) showRecent(false);   /* el toque en la cita de la barra las abre */
  });
}

/* ---------- versión nueva: lo nuevo (máximo 5 puntos) la primera vez que se abre ----------
   La versión es MAYOR.MENOR.PARCHE, con sufijo mientras es de prueba («1.0.0-beta»): MAYOR, un rediseño grande;
   MENOR, una función nueva (el PARCHE vuelve a 0); PARCHE, un arreglo o un cambio de texto.
   Al publicar una versión, sube version, pon la fecha y cambia los consejos. */
const NOVEDADES = {
  version: '1.5.0-beta', fecha: '19 de diciembre de 2026',
  consejos: [   /* solo lo nuevo de esta versión; como máximo 5 puntos (quita los de la anterior) */
    ['Citas seguidas:', ' «Mateo 2:5; Mat 2:6 y 7, Mat 2 8» se busca como «Mateo 2:5-8», aunque cruce de capítulo.'],
    ['Lectura:', ' un pasaje abre su capítulo completo, con el resto atenuado hasta que muevas la pantalla.'],
    ['Varios versículos:', ' en el selector, mantén presionado uno y toca los demás; luego «Ver (N)».'],
    ['Capítulos:', ' toca el nombre del libro, arriba, para ver todos los libros.'],
    ['Ajustes en tu cuenta:', ' con la sesión iniciada, el tema, la letra y la voz también llegan a tus otros dispositivos.'],
  ]
};
const SEEN_KEY = 'conexiones-biblia-version';
{ const av = document.getElementById('appVer'); if (av) av.textContent = 'Versión ' + NOVEDADES.version; }   /* en el pie de página */
/* «1.0.0-beta» → [1, 0, 0, ['beta']]. Lo guardado por la numeración anterior: un número solo (el 120 es esta misma
   1.0.0-beta; uno menor, anterior) o una fecha («2026-12-02.1»), también anterior. Lo que no se entiende: null. */
const VER_ANT = 120, VER_ANT_ES = '1.0.0-beta';
function verParse(s) {
  s = String(s == null ? '' : s).trim();
  if (/^\d+$/.test(s)) return +s >= VER_ANT ? verParse(VER_ANT_ES) : [0, 0, +s, []];
  if (/^\d{4}-\d\d-\d\d/.test(s)) return [0, 0, 0, []];
  const m = /^(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?$/.exec(s);
  return m ? [+m[1], +m[2], +m[3], m[4] ? m[4].split('.') : []] : null;
}
/* <0, 0 o >0, como en el versionado semántico: 1.0.0-alpha < 1.0.0-beta < 1.0.0-beta.2 < 1.0.0 < 1.0.1 < 1.1.0 */
function verCmp(a, b) {
  const x = verParse(a), y = verParse(b);
  if (!x || !y) return x ? 1 : y ? -1 : 0;               /* lo que no se entiende va antes de todo */
  for (let i = 0; i < 3; i++) if (x[i] !== y[i]) return x[i] < y[i] ? -1 : 1;
  const p = x[3], q = y[3];
  if (!p.length || !q.length) return q.length - p.length;   /* sin sufijo es más nueva que con sufijo */
  for (let i = 0; i < p.length && i < q.length; i++) {
    const np = /^\d+$/.test(p[i]), nq = /^\d+$/.test(q[i]);
    if (np && nq) { if (+p[i] !== +q[i]) return +p[i] < +q[i] ? -1 : 1; }
    else if (np !== nq) return np ? -1 : 1;
    else if (p[i] !== q[i]) return p[i] < q[i] ? -1 : 1;
  }
  return p.length - q.length;
}
function showNews() {
  let seen = null;
  try { seen = localStorage.getItem(SEEN_KEY); } catch (_) { /* sin memoria: se muestra cada vez */ }
  const c = seen ? verCmp(seen, NOVEDADES.version) : -1;
  try { if (c < 0 || (c === 0 && seen !== NOVEDADES.version)) localStorage.setItem(SEEN_KEY, NOVEDADES.version); } catch (_) { /* ídem */ }
  if (seen && c >= 0) return;                            /* ya se vio esta versión (o una más nueva; el 120 de antes es esta) */
  $('newsDate').textContent = 'Versión ' + NOVEDADES.version + ' · ' + NOVEDADES.fecha + ' · lo nuevo:';
  const ol = $('newsTips');
  ol.textContent = '';
  for (const [b, t, alt] of NOVEDADES.consejos.slice(0, 5)) { const li = el('li'); li.append(el('b', null, b), alt && !TTS_OK ? alt : t); ol.append(li); }   /* alt: donde no hay voces; nunca más de cinco puntos */
  const close = () => { $('news').hidden = true; };
  $('newsOk').addEventListener('click', close);
  $('newsX').addEventListener('click', close);
  $('news').hidden = false;
}

