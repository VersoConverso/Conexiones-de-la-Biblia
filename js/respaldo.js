'use strict';
/* ---------- tus datos: descargarlos en un archivo y restaurar una copia ----------
   El archivo es JSON: { app, formato, version, fecha, datos, textos }. En «datos» va cada cosa guardada en el dispositivo
   (claves conexiones-biblia-*, sin ese prefijo) que es JSON, ya leída (para que se entienda al abrir el archivo); en «textos»,
   lo que no lo es, tal cual. No van la sesión ni lo que solo sirve en este dispositivo (RS_SKIP).
   Restaurar REEMPLAZA lo de este dispositivo (y, con la sesión iniciada, lo de la nube: gana lo restaurado). Antes se guarda
   lo que había (RS_PREV), y «Volver a lo de antes» lo restaura igual. */
const RS_PRE = 'conexiones-biblia-', RS_APP = 'conexiones-de-la-biblia', RS_FMT = 1, RS_MAX = 20 * 1024 * 1024;
const RS_PREV = RS_PRE + 'respaldo-anterior', RS_DONE = RS_PRE + 'restaurado';   /* (RS_DONE en sessionStorage: el aviso tras recargar) */
const RS_SKIP = new Set(['cuenta', 'sincronizacion', 'enlaces', 'pedir-sesion', 'version', 'respaldo-anterior', 'restaurado']);
const RS_NAME = /^[a-z0-9][a-z0-9-]{0,47}$/;
function rsKeys() {                                     /* las claves que van en la copia (con su prefijo) */
  const out = [];
  try {
    for (let i = 0; i < localStorage.length; i++) {
      const k = localStorage.key(i);
      if (k && k.startsWith(RS_PRE) && !RS_SKIP.has(k.slice(RS_PRE.length))) out.push(k);
    }
  } catch (_) { /* sin memoria */ }
  return out.sort();
}
function rsBuild() {                                    /* lo de este dispositivo, como objeto de copia */
  const datos = {}, textos = {};
  for (const k of rsKeys()) {
    const raw = syRaw(k); if (raw == null) continue;
    const n = k.slice(RS_PRE.length);
    let v, ok = false;
    try { v = JSON.parse(raw); ok = (v !== null && typeof v === 'object') || JSON.stringify(v) === raw; } catch (_) { ok = false; }   /* (listas y objetos: la app los lee con JSON.parse; lo demás, solo si vuelve igual) */
    if (ok) datos[n] = v; else textos[n] = raw;
  }
  return { app: RS_APP, formato: RS_FMT, version: NOVEDADES.version, fecha: new Date().toISOString(), datos, textos };
}
const rsDay = (d) => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
function rsDownload() {
  let txt;
  try { txt = JSON.stringify(rsBuild(), null, 1); } catch (_) { toast('No se pudo preparar el archivo.'); return false; }
  const name = 'conexiones-biblia-' + rsDay(new Date()) + '.json';
  try {
    const url = URL.createObjectURL(new Blob([txt], { type: 'application/json' }));
    const a = el('a'); a.href = url; a.download = name; a.hidden = true;
    document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 60000);
  } catch (_) { toast('No se pudo descargar el archivo.'); return false; }
  toast('Se descargó «' + name + '».');
  return true;
}
/* lee una copia (texto del archivo): { items: Map clave → texto, fecha, version } o lanza Error con el porqué */
function rsParse(txt) {
  let o;
  try { o = JSON.parse(txt); } catch (_) { throw new Error('El archivo no es una copia de la app (no se pudo leer).'); }
  if (!o || typeof o !== 'object' || o.app !== RS_APP) throw new Error('El archivo no es una copia de Conexiones de la Biblia.');
  if (!(+o.formato >= 1)) throw new Error('El archivo no es una copia de la app (no se pudo leer).');
  if (+o.formato > RS_FMT) throw new Error('La copia es de una versión más nueva de la app: actualízala y vuelve a intentarlo.');
  const items = new Map(), obj = (x) => x && typeof x === 'object' && !Array.isArray(x) ? x : {};
  for (const [n, v] of Object.entries(obj(o.datos))) {
    if (!RS_NAME.test(n) || RS_SKIP.has(n) || v === undefined) continue;
    items.set(RS_PRE + n, JSON.stringify(v));
  }
  for (const [n, v] of Object.entries(obj(o.textos))) {
    if (!RS_NAME.test(n) || RS_SKIP.has(n) || typeof v !== 'string') continue;
    items.set(RS_PRE + n, v);
  }
  if (!items.size) throw new Error('La copia está vacía.');
  const f = new Date(o.fecha);
  return { items, fecha: isNaN(f) ? null : f, version: typeof o.version === 'string' ? o.version.slice(0, 30) : '' };
}
function rsCount(items) {                               /* cuántas notas, estudios y versículos de memoria trae */
  const get = (k) => { try { return JSON.parse(items.get(k) || 'null'); } catch (_) { return null; } };
  const mk = get(MK_KEY), st = get(ST_KEY), mzx = get(MZ_KEY);
  return { notas: mk && typeof mk === 'object' && !Array.isArray(mk) ? Object.keys(mk).length : 0,
    estudios: Array.isArray(st) ? st.length : 0, memorizar: Array.isArray(mzx) ? mzx.length : 0 };
}
const rsN = (n, uno, varios) => n + ' ' + (n === 1 ? uno : varios);
function rsSummary(c) {
  return [rsN(c.notas, 'versículo con nota o color', 'versículos con nota o color'), rsN(c.estudios, 'estudio', 'estudios'),
    rsN(c.memorizar, 'versículo de Memorizar', 'versículos de Memorizar')].join(', ');
}
const rsDate = (d) => d ? d.toLocaleDateString('es-MX', { day: 'numeric', month: 'long', year: 'numeric' }) : '';

function rsWrite(items) { for (const k of rsKeys()) if (!items.has(k)) localStorage.removeItem(k); for (const [k, v] of items) localStorage.setItem(k, v); }
/* reemplaza lo de este dispositivo por `items`; con la sesión iniciada, lo sube antes de recargar */
let rsBusy = false;
async function rsApply(items, why) {
  if (rsBusy) return;
  rsBusy = true;
  const go = $('rsOk'); go.disabled = true; $('rsNo').disabled = true; $('rsMsg').textContent = 'Restaurando…'; $('rsMsg').classList.remove('err');
  const wait = (p, ms) => Promise.race([p.catch(() => null), new Promise((ok) => setTimeout(ok, ms))]);
  try {
    if (FB_HERE && acct) await wait(syncRun(), 8000);  /* primero, al día con la nube (si no, algo de otro dispositivo le ganaría) */
    const prev = JSON.stringify(rsBuild());
    try { localStorage.setItem(RS_PREV, prev); } catch (_) {
      if (why !== 'prev') throw new Error('No hay espacio para guardar lo que tienes ahora: descarga tus datos y vuelve a intentarlo.');
    }
    try { rsWrite(items); } catch (_) {                 /* sin espacio a medias: se vuelve a lo de antes */
      let back; try { back = rsParse(prev).items; } catch (_) { back = new Map(); }
      try { rsWrite(back); } catch (_) { /* sin memoria */ }
      throw new Error('No hay espacio en el dispositivo para esta copia.');
    }
    if (FB_HERE && acct) {
      for (const d of SY) if (!syDirty[d.c]) syDirty[d.c] = Date.now();
      await wait(syncRun(), 10000);
    }
    try { sessionStorage.setItem(RS_DONE, why === 'prev' ? '2' : '1'); } catch (_) { /* sin memoria */ }
    location.reload();
  } catch (e) {
    rsBusy = false; go.disabled = false; $('rsNo').disabled = false;
    $('rsMsg').textContent = (e && e.message) || 'No se pudo restaurar la copia.'; $('rsMsg').classList.add('err');
  }
}
/* la hoja «¿Restaurar esta copia?» */
let rsPend = null;
function rsAsk(p, why) {
  rsPend = { items: p.items, why };
  const c = rsCount(p.items), d = $('rsSh');
  $('rsT').textContent = why === 'prev' ? '¿Volver a lo de antes?' : '¿Restaurar esta copia?';
  $('rsWhat').textContent = (why === 'prev' ? 'Lo que tenías antes de restaurar la copia' : 'Copia' + (p.fecha ? ' del ' + rsDate(p.fecha) : ''))
    + (p.version && why !== 'prev' ? ' (versión ' + p.version + ')' : '') + ': ' + rsSummary(c) + '.';
  $('rsWarn').textContent = 'Reemplaza lo que tienes ahora en este dispositivo' + (FB_HERE && acct ? ' y en tu cuenta' : '')
    + '. Lo de ahora se guarda por si quieres volver a él.';
  $('rsOk').textContent = why === 'prev' ? 'Volver' : 'Restaurar';
  $('rsMsg').textContent = ''; $('rsMsg').classList.remove('err');
  $('rsOk').disabled = false; $('rsNo').disabled = false;
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
}
function rsClose() { if (rsBusy) return; const d = $('rsSh'); d.style.transform = ''; if (d.close) d.close(); else d.removeAttribute('open'); rsPend = null; }
function rsPick(file) {
  if (!file) return;
  if (file.size > RS_MAX) { toast('El archivo es demasiado grande para ser una copia de la app.'); return; }
  const r = new FileReader();
  r.onload = () => { try { rsAsk(rsParse(String(r.result || '')), 'file'); } catch (e) { toast(e.message); } };
  r.onerror = () => toast('No se pudo leer el archivo.');
  r.readAsText(file);
}
function rsPrevGet() { const t = syRaw(RS_PREV); if (!t) return null; try { return rsParse(t); } catch (_) { return null; } }
function rsUi() {
  const p = rsPrevGet(), b = $('cfgRsPrev');
  b.hidden = !p;
  if (p) $('cfgRsPrevS').textContent = 'Lo que tenías antes de restaurar' + (p.fecha ? ' (' + rsDate(p.fecha) + ')' : '');
}
function rsInit() {
  $('cfgRsDown').addEventListener('click', rsDownload);
  const inp = $('cfgRsFile');
  $('cfgRsUp').addEventListener('click', () => { inp.value = ''; inp.click(); });
  inp.addEventListener('change', () => { const f = inp.files && inp.files[0]; inp.value = ''; rsPick(f); });   /* (vaciarlo: el mismo archivo otra vez también avisa) */
  $('cfgRsPrev').addEventListener('click', () => { const p = rsPrevGet(); if (p) rsAsk(p, 'prev'); else rsUi(); });
  $('acctDlg').addEventListener('toggle', () => { if ($('acctDlg').open) rsUi(); });
  rsUi();
  const d = $('rsSh');
  $('rsNo').addEventListener('click', rsClose);
  $('rsOk').addEventListener('click', () => { if (rsPend) rsApply(rsPend.items, rsPend.why); });
  d.addEventListener('click', (e) => { if (e.target === d) rsClose(); });
  d.addEventListener('cancel', (e) => { if (rsBusy) e.preventDefault(); });
  sheetSwipe(d, d.querySelector('.sh-top'), rsClose);
  let done = null; try { done = sessionStorage.getItem(RS_DONE); sessionStorage.removeItem(RS_DONE); } catch (_) { done = null; }
  if (done) setTimeout(() => toast(done === '2' ? 'Volviste a lo que tenías antes de restaurar.' : 'Copia restaurada. Si no era la que querías: Perfil → «Volver a lo de antes».'), 600);
}
/* deslizar hacia abajo desde arriba de la hoja: se cierra (como la de Filtros) */
function sheetSwipe(d, top, close) {
  let y0 = null, dy = 0;
  top.addEventListener('touchstart', (e) => { y0 = e.touches[0].clientY; dy = 0; d.style.transition = 'none'; }, { passive: true });
  top.addEventListener('touchmove', (e) => { if (y0 == null) return; dy = Math.max(0, e.touches[0].clientY - y0); d.style.transform = 'translateY(' + dy + 'px)'; }, { passive: true });
  const end = () => { if (y0 == null) return; y0 = null; d.style.transition = ''; if (dy > 80) close(); d.style.transform = ''; };
  top.addEventListener('touchend', end); top.addEventListener('touchcancel', end);
}
