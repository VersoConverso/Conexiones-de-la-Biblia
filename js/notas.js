'use strict';
/* ---------- notas y marcadores ----------
   Cada versículo (por su número de la King James) puede llevar un color y una nota: { c, n, t } en el dispositivo. El color
   tiñe el texto (Lectura y el versículo que se estudia) y es un punto en las referencias; la nota se ve en Estudio debajo
   del versículo y en Lectura con ✎. «Mis notas y marcadores» los reúne. */
const MK_KEY = 'conexiones-biblia-notas';
const MK_COLORS = [['amarillo', 'Amarillo'], ['verde', 'Verde'], ['azul', 'Azul'], ['rosa', 'Rosa'], ['morado', 'Morado']];
const MK_ICON = '<svg class="mk-pl" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 5.5v13M5.5 12h13"/></svg>';
const LV_ST_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M3 7.5V18a1.5 1.5 0 0 0 1.5 1.5h15A1.5 1.5 0 0 0 21 18v-8a1.5 1.5 0 0 0-1.5-1.5h-7.2L10.4 6h-5.9A1.5 1.5 0 0 0 3 7.5z"/><path d="M3 11h18"/></svg>', LV_NT_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M5 4.5h14v9.5l-5.5 5.5H5z"/><path d="M13.5 19.5V14H19"/><path d="M8.5 8.5h7M8.5 11.5h4"/></svg>';
const NOTE_SVG = LV_NT_ICON;                             /* la nota: el mismo ícono en Lectura y en Estudio (antes, «✎») */
const lvNi = () => { const s = el('span', 'lv-ni'); s.innerHTML = NOTE_SVG; return s; };
const lvStOpen = new Set(), lvNtOpen = new Set();       /* versículos con sus estudios o su nota a la vista (se conservan al redibujar) */
const rdStOpen = new Set();                             /* en Lectura: versículos con sus estudios a la vista */
const rdNtOpen = new Set();                             /* en Lectura: versículos con su nota a la vista */
/* botones con cesto: el primer toque pregunta en el mismo botón («¿Quitar?»); el segundo hace la acción.
   Se deshace solo a los 4 s o al tocar en otro lado. trashSure(b, palabra) devuelve true en el segundo toque. */
const TS = { b: null, t: 0 };
function trashReset() {
  const b = TS.b; if (!b) return;
  clearTimeout(TS.t); TS.b = null; b.classList.remove('tsure');
  b.innerHTML = b._tsH; if (b._tsA) b.setAttribute('aria-label', b._tsA); else b.removeAttribute('aria-label');
  if (b._tsT != null) b.title = b._tsT;
}
function trashSure(b, word) {
  if (TS.b === b) { trashReset(); return true; }
  trashReset();
  b._tsH = b.innerHTML; b._tsA = b.getAttribute('aria-label'); b._tsT = b.getAttribute('title');
  TS.b = b; b.classList.add('tsure'); b.textContent = '¿' + word + '?';
  b.setAttribute('aria-label', '¿' + word + '? Toca otra vez para confirmar'); b.title = 'Toca otra vez para confirmar';
  TS.t = setTimeout(trashReset, 4000);
  return false;
}
document.addEventListener('pointerdown', (e) => { if (TS.b && !(e.target.closest && e.target.closest('.tsure'))) trashReset(); }, true);
const TRASH_SVG = '<svg class="tri" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4.5 7h15"/><path d="M9.5 7V4.5h5V7"/><path d="M6.5 7l1 12.5h9l1-12.5"/><path d="M10.5 11v5M13.5 11v5"/></svg>';   /* el cesto: borrar o quitar (la ×, XI_SVG, es para cerrar) */
const XI_SVG = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>';
const OK_SVG = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>';   /* la palomita: el mismo trazo que la × */
const chkEl = (c) => { const e = el('span', c); e.innerHTML = OK_SVG; return e; };
/* «Guardado», un momento, a la izquierda de la × (donde todo se guarda solo) */
function savedFlash(d) {
  const h = d && d.querySelector('.src-head, .rds-head'); if (!h) return;
  let t = h.querySelector(':scope > .sv-ok');
  if (!t) {
    t = el('span', 'sv-ok'); t.setAttribute('role', 'status'); t.innerHTML = OK_SVG + '<span>Guardado</span>';
    const xs = h.querySelectorAll(':scope > .src-x:not(.src-ok), :scope > .rds-x'), x = xs[xs.length - 1];
    const ok = h.querySelector(':scope > .src-ok');
    h.insertBefore(t, ok || x || null);
  }
  t.hidden = false; t.style.animation = 'none'; void t.offsetWidth; t.style.animation = '';
  clearTimeout(t._tm); t._tm = setTimeout(() => { t.hidden = true; }, 1800);
}
/* con cambios por guardar: la ✓ a la izquierda de la × (guarda y cierra); la ×, Esc o «atrás» preguntan antes de descartarlos.
   snap: lo que hay escrito (se compara con lo que había al abrir); save: guardar; watch: al abrirse o mostrarse, se toma de nuevo */
function dirtyWire(d, xId, snap, save, watch, also) {   /* also: { sel, go }, otro botón que también pregunta (go: descartar y seguir) */
  const x = $(xId), h = x.parentNode;
  const ok = el('button', 'src-x src-ok'); ok.type = 'button'; ok.hidden = true; ok.innerHTML = OK_SVG;
  ok.setAttribute('aria-label', 'Guardar y cerrar'); ok.title = 'Guardar y cerrar';
  h.insertBefore(ok, x);
  const q = el('div', 'mzl-q dq'); q.hidden = true; q.setAttribute('role', 'alertdialog');
  const qt = el('span', 'mzl-qt', '¿Descartar los cambios?'), qb = el('span', 'mzl-qb');
  const no = el('button', 'btn', 'Seguir editando'), yes = el('button', 'btn mzl-yes', 'Descartar'); no.type = yes.type = 'button';
  qb.append(no, yes); q.append(qt, qb); h.append(q);
  let base = null, pass = false, then = null;
  const qShow = (on) => { q.hidden = !on; h.classList.toggle('dq-on', on); };   /* (la cabecera pasa la pregunta abajo) */
  const dirty = () => base != null && snap() !== base;
  const sync = () => { const on = dirty(); ok.hidden = !on; if (!on) qShow(false); else { const sv = h.querySelector(':scope > .sv-ok'); if (sv) sv.hidden = true; } };   /* (con la ✓, «Guardado» confundiría) */
  const rebase = () => { base = d.open ? snap() : null; qShow(false); sync(); };
  const ask = () => { qShow(true); try { yes.focus({ preventScroll: true }); } catch (_) { /* sin foco */ } };
  const mo = new MutationObserver(rebase);
  for (const w of watch || [d]) mo.observe(w, { attributes: true, attributeFilter: ['open', 'hidden'] });
  for (const ev of ['input', 'change']) d.addEventListener(ev, sync);
  d.addEventListener('click', (e) => {
    const hit = !pass && e.target.closest && (e.target.closest('#' + xId) ? 'x' : also && e.target.closest(also.sel) ? 'also' : '');
    if (hit && dirty()) { e.preventDefault(); e.stopImmediatePropagation(); then = hit === 'also' ? also.go : null; ask(); return; }
    setTimeout(sync, 0);                                 /* (agregar o quitar una fila) */
  }, true);
  d.addEventListener('cancel', (e) => {                  /* Esc o «atrás» */
    if (pass || !dirty()) return;
    e.preventDefault(); e.stopImmediatePropagation();
    if (q.hidden) { then = null; ask(); } else no.click();
  }, true);
  no.addEventListener('click', () => { qShow(false); try { x.focus({ preventScroll: true }); } catch (_) { /* sin foco */ } });
  yes.addEventListener('click', () => { qShow(false); const f = then; then = null; pass = true; try { if (f) f(); else x.click(); } finally { pass = false; } rebase(); });
  ok.addEventListener('click', () => { save(); setTimeout(sync, 0); });
  return { sync, rebase, dirty };
}
const ST_UP = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 19V5.5M6.5 11L12 5.5l5.5 5.5"/></svg>';
const ST_DN = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 5v13.5M6.5 13l5.5 5.5 5.5-5.5"/></svg>';
let MK = null, mkCur = -1, mkNoteT = 0;
const mkUI = { f: 'todos', q: '', sort: 'biblia' };
function mkLoad() {
  if (MK) return MK;
  try { const x = JSON.parse(localStorage.getItem(MK_KEY) || '{}'); MK = x && typeof x === 'object' && !Array.isArray(x) ? x : {}; } catch (_) { MK = {}; }
  return MK;
}
const mkGet = (v) => mkLoad()[v] || null;
const mkCount = () => Object.keys(mkLoad()).length;
const mkTag = (x) => (!x ? '' : x.c || (x.n && x.n.trim() ? 'nota' : ''));
const mkName = (c) => { const k = MK_COLORS.find((x) => x[0] === c); return k ? k[1] : ''; };
const mkFold = (t) => String(t).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
function mkSave() {
  try { localStorage.setItem(MK_KEY, JSON.stringify(MK)); return true; } catch (_) { toast('No se pudo guardar en este dispositivo.'); return false; }
}
function mkSet(v, patch) {
  const m = mkLoad(), cur = m[v] || {}, nx = { c: cur.c || '', n: cur.n || '', t: Date.now() };
  if (patch.c != null) nx.c = patch.c;
  if (patch.n != null) nx.n = String(patch.n).slice(0, 5000);
  if (patch.n != null && nx.n.trim() && !String(cur.n || '').trim()) lvNtOpen.add(v);   /* una nota nueva se ve debajo del versículo */
  if (!nx.c && !nx.n.trim()) delete m[v]; else m[v] = nx;
  mkSave(); mkPaintV(v);
  if ($('mkList').open) mkListRender();
}
function mkPaintEl(e, x, v) {
  const tag = mkTag(x), n = x && x.n && x.n.trim() ? x.n : '';
  if ((e.dataset.mk || '') !== tag) { if (tag) e.dataset.mk = tag; else delete e.dataset.mk; }
  e.classList.toggle('mk-on', !!tag);
  if (e.classList.contains('lv-head')) {
    const inSt = stCovers(v), has = !!n || inSt;       /* con nota o en un estudio: sus botones junto al «+» */
    e.classList.toggle('mk-has', has);
    const p = e.previousElementSibling, pin = p && p.classList.contains('lv-pin') ? p : null, g = e.parentElement;
    if (pin) { if (tag) pin.dataset.mk = tag; else delete pin.dataset.mk; pin.classList.toggle('mk-has', has); }
    const mb = e.querySelector('.lv-mk');
    if (mb) mb.setAttribute('aria-label', 'Agregar color, nota o estudio a ' + refText(v, 0) + (x && x.c ? ' (marcado en ' + mkName(x.c).toLowerCase() + ')' : ''));
    lvTabsSync(g, v, !!n, inSt);
    const stOn = inSt && lvStOpen.has(v), ntOn = !!n && lvNtOpen.has(v);
    const vtn = e.querySelector(':scope > .lv-vt'); if (vtn) { vtNote(vtn, v, !!n, ntOn); vtStudy(vtn, v, inSt, stOn); }
    for (const [cls, show, on] of [['lv-sb', inSt, stOn], ['lv-nb', !!n, ntOn]]) {   /* también en la copia fija del encabezado */
      for (const b of [e.querySelector('.' + cls), pin ? pin.querySelector('.' + cls) : null]) {
        if (!b) continue;
        b.hidden = !show; b.setAttribute('aria-expanded', String(on));
      }
    }
    const sp = g ? g.querySelector(':scope > .lv-stp') : null;   /* en qué estudios está, debajo del versículo */
    if (stOn && g) { const q = lvStudyPanel(v); if (sp) sp.replaceWith(q); else lvPlace(g, q); }
    else if (sp) sp.remove();
    let np = g ? g.querySelector(':scope > .lv-ntp') : null;    /* la nota, debajo del versículo */
    if (ntOn && g) {
      if (!np) { np = lvNotePanel(v); lvPlace(g, np); }
      if (tag) np.dataset.mk = tag; else delete np.dataset.mk;
      const nt = np.querySelector('.lv-nt'); if (nt.textContent !== n) nt.textContent = n;
      np.querySelector('.lv-note').setAttribute('aria-label', 'Tu nota en ' + refText(v, 0) + ': ' + n + ' (toca para cambiarla)');
    } else if (np) np.remove();
    let cl = g ? g.querySelector(':scope > .lv-clab') : null;   /* dónde empiezan sus conexiones, si arriba se ve su nota o sus estudios */
    if ((ntOn || stOn) && g) {
      if (!cl) { cl = el('p', 'lv-clab', 'Conexiones de ' + refText(v, 0)); const bx = g.querySelector(':scope > .ls-box'); if (bx) bx.before(cl); else g.append(cl); }
    } else if (cl) cl.remove();
  } else if (e.classList.contains('rd-v')) {
    let w = e.querySelector(':scope > .rd-ntw');
    const first = e.dataset.ver === (rdTwo() ? 'rv' : mainVer()), ref = refText(+e.dataset.v, +e.dataset.e - +e.dataset.v);
    const inSt = first && stCovers(v);
    if (!n) rdNtOpen.delete(v);
    if (!inSt) rdStOpen.delete(v);
    if ((n || inSt) && first) {                         /* la nota y el estudio, al final del versículo, solo en la primera columna */
      if (!w) { w = el('span', 'rd-ntw'); w.append('\u00a0'); e.append(w); }
      let a = w.querySelector('.rd-nt'), sa = w.querySelector('.rd-st');
      if (n) {
        if (!a) {
          a = el('a', 'rd-nt'); a.innerHTML = NOTE_SVG;
          a.href = '#'; a.setAttribute('role', 'button'); a.dataset.v = e.dataset.v; a.dataset.e = e.dataset.e;
          a.setAttribute('aria-label', 'Tu nota en ' + ref); w.insertBefore(a, sa);
        }
        a.setAttribute('aria-expanded', String(rdNtOpen.has(v)));
      } else if (a) a.remove();
      if (inSt) {
        if (!sa) {
          sa = el('a', 'rd-st'); sa.innerHTML = LV_ST_ICON;
          sa.href = '#'; sa.setAttribute('role', 'button'); sa.dataset.v = e.dataset.v; sa.dataset.e = e.dataset.e;
          sa.setAttribute('aria-label', 'En qué estudios está ' + ref); w.append(sa);
        }
        sa.setAttribute('aria-expanded', String(rdStOpen.has(v)));
      } else if (sa) sa.remove();
    } else if (w) w.remove();
    let np = e.nextElementSibling;                      /* su nota, debajo del versículo, si se pidió verla */
    if (np && !np.classList.contains('rd-ntp')) np = null;
    if (n && first && rdNtOpen.has(v)) {
      if (!np) { np = rdNotePanel(v, +e.dataset.e); e.after(np); }
      if (tag) np.dataset.mk = tag; else delete np.dataset.mk;
      const nt = np.querySelector('.lv-nt'); if (nt.textContent !== n) nt.textContent = n;
      np.querySelector('.rd-note').setAttribute('aria-label', 'Tu nota en ' + ref + ': ' + n + ' (toca para cambiarla)');
    } else if (np) np.remove();
    const an = e.nextElementSibling && e.nextElementSibling.classList.contains('rd-ntp') ? e.nextElementSibling : e;   /* sus estudios, debajo (después de la nota) */
    let sp = an.nextElementSibling; if (sp && !sp.classList.contains('rd-stp')) sp = null;
    if (inSt && rdStOpen.has(v)) { const q = rdStudyPanel(v); if (sp) sp.replaceWith(q); else an.after(q); }
    else if (sp) sp.remove();
  }
}
/* un solo versículo en Estudio = pestañas de texto bajo el versículo: Conexiones · Griego · Mis notas (solo se ve la elegida) */
const lvTab = new Map();                               /* la pestaña que cada versículo tenía (se conserva al redibujar) */
/* Estudio de un capítulo: un solo versículo activo (stAct), con pestañas y contenido; los demás, texto corrido.
   La pestaña elegida (o 'off', cerrada) es una para todo el capítulo y se recuerda. */
const LVT_KEY = 'conexiones-biblia-pestana';
let stAct = -1, lvTabG = 'con';
try { const s = localStorage.getItem(LVT_KEY); if (s === 'con' || s === 'gr' || s === 'no' || s === 'off') lvTabG = s; } catch (_) { /* sin memoria */ }
const lvTabGSave = () => { try { localStorage.setItem(LVT_KEY, lvTabG); } catch (_) { /* sin memoria */ } };
const stMulti = () => document.body.classList.contains('st-multi');
/* un capítulo en Estudio, de dos maneras: 'tab' (un versículo activo con pestañas) o 'all' (todo a la vista, como antes: la hoja con el toque
   y los botones del versículo de arriba en la barra). Se cambia en el ⋮ y se recuerda. */
const STV_KEY = 'conexiones-biblia-vista-capitulo';
let stView = 'tab';
try { if (localStorage.getItem(STV_KEY) === 'all') stView = 'all'; } catch (_) { /* sin memoria */ }
const stAll = () => stView === 'all' && stMulti();
function stActPos() {                                  /* el alto del versículo fijo: las pestañas se pegan debajo (también con un solo versículo) */
  const lb = $('listBody'), g = lb.querySelector('.ls-grp.act') || (document.body.classList.contains('st-one') && lb.querySelector('.ls-grp.lv[data-v]')); if (g) g.style.setProperty('--hh', lvCover(g) + 'px');
}
function stActSet(v, how) {                            /* activa el versículo v (o ninguno, con -1); 'go': lo deja arriba */
  const lb = $('listBody'), old = lb.querySelector('.ls-grp.act'), g = v >= 0 ? lb.querySelector('.ls-grp.lv[data-v="' + v + '"]') : null;
  if (v >= 0 && (!g || stAll())) return;
  const hd = g && g.querySelector(':scope > .lv-head'), y0 = hd ? hd.getBoundingClientRect().top : 0;
  if (old && old !== g) {                              /* el anterior vuelve a ser texto corrido */
    old.classList.remove('act'); old.style.minHeight = '';
    if (old._shut) { setGroup(old, false); old._shut = false; }   /* si lo abrió el activar, vuelve a quedar cerrado */
    const ov = +old.dataset.v, ob = old.querySelector(':scope > .lv-head .og-btn');
    if (ob && old.querySelector(':scope > .og')) ogToggle(ob, true);
    lvNtOpen.delete(ov); lvStOpen.delete(ov); mkPaintV(ov);
  }
  stAct = g ? v : -1;
  if (g) {
    g.classList.add('act'); g._tabY = {};
    if (g.classList.contains('closed')) { setGroup(g, true); g._shut = true; requestAnimationFrame(() => measureRows(g)); }   /* con las conexiones cerradas, el versículo activo las abre */
    lvTabSet(g, lvTabG); hintDone('stact');
  }
  stActPos(); rd.runKey = null; rdRunLabel();
  if (!g) return;
  if (how === 'go') window.scrollTo({ top: Math.max(0, grpTop(g) - RUNH), behavior: 'auto' });
  else if (how !== 'keep') { const dy = hd.getBoundingClientRect().top - y0; if (Math.abs(dy) > 0.5) window.scrollBy(0, dy); }   /* el versículo tocado se queda donde estaba */
}
function stViewItemSync() {                            /* el renglón del ⋮: solo en un capítulo en Estudio */
  const b = $('lsStView'); if (!b) return;
  const show = !rd.on && stMulti() && pas.search == null && !pas.word;
  b.hidden = !show;
  if (show) { b.querySelector('span').textContent = stAll() ? 'Ver con pestañas' : 'Ver todo a la vista'; $('mnView').hidden = false; }
}
function stViewSet(v) {
  if (v === stView) return;
  stView = v;
  try { localStorage.setItem(STV_KEY, v); } catch (_) { /* sin memoria */ }
  if (ls.cur && ls.cur.mode === 'pasajes' && !!ls.cur.cmp !== (effView() === 'chips')) {
    keepPlace(placeRef(null), () => { if (v === 'all') stActSet(-1); renderLista(); });
    stViewItemSync(); syncMenuItems(); return;
  }
  keepPlace(placeRef(null), () => {                    /* lo que se ve se queda en su lugar */
    if (v === 'all') stActSet(-1);
    rdMirSync(); rd.runKey = null; rdRunLabel(); checkSticky($('listBody'));
  });
  stViewItemSync();
}
function stActStep(d) {                                /* deslizar de lado sobre el activo: el versículo siguiente (1) o el anterior (-1) */
  let n = $('listBody').querySelector('.ls-grp.act'); if (!n) return;
  do { n = d > 0 ? n.nextElementSibling : n.previousElementSibling; } while (n && !n.matches('.ls-grp.lv[data-v]'));
  if (n) stActSet(+n.dataset.v, 'go');
}
function lvTabsEl(v, n) {
  const d = el('div', 'lv-tabs'); d.setAttribute('role', 'tablist');
  const cur = stAct === v ? lvTabG : (lvTab.get(v) || 'con');
  for (const [t, name] of [['con', 'Conexiones'], ['gr', 'Griego'], ['no', 'Mis notas']]) {
    const b = el('button', 'lv-tab'); b.type = 'button'; b.dataset.t = t; b.dataset.v = String(v);
    b.setAttribute('role', 'tab'); b.setAttribute('aria-selected', String(t === cur));
    b.append(name); if (t !== 'gr') { const c = el('small', null, t === 'con' ? String(n) : ''); c.dataset.c = t; b.append(' ', c); }
    d.append(b);
  }
  return d;
}
function lvAddRow(v) {                                  /* «Agregar nota o estudio» (en la pestaña Mis notas) */
  const b = el('button', 'lv-addrow'); b.type = 'button'; b.dataset.v = String(v);
  b.append(el('i', null, '+'), 'Agregar nota o estudio');
  return b;
}
function lvTabsSync(g, v, hasNote, inSt) {
  const t = g && g.querySelector(':scope > .lv-tabs .lv-tab[data-t="no"] small'); if (!t) return;
  const ns = inSt ? stLoad().filter((x) => x.it.some((q) => v >= q.v && v <= q.v + q.x)).length : 0, c = (hasNote ? 1 : 0) + ns;
  t.textContent = c ? String(c) : '';
}
function lvTabSet(g, t) {
  if (!g) return;
  const v = +g.dataset.v; if (t !== 'off') lvTab.set(v, t); g.dataset.tab = t;
  for (const b of g.querySelectorAll(':scope > .lv-tabs .lv-tab')) b.setAttribute('aria-selected', String(b.dataset.t === t));
  const gone = g.querySelector(':scope > .lv-gone'); if (gone) gone.remove();
  if (t === 'off') return;
  if (t === 'gr') { const ob = g.querySelector(':scope > .lv-head .og-btn'); if (ob && !g.querySelector(':scope > .og')) ogToggle(ob); }
  else if (t === 'no') { lvNtOpen.add(v); lvStOpen.add(v); mkPaintV(v); }
}
/* deslizar la nota a la izquierda la borra, con «Deshacer» */
let lvGoneT = 0;
function lvNoteGone(v, g) {
  const x = mkGet(v); if (!x || !x.n || !x.n.trim()) return;
  const old = x.n; mkSet(v, { n: '' });
  const d = el('div', 'lv-gone'), u = el('button', 'linkbtn', 'Deshacer'); u.type = 'button';
  d.append('Se borró la nota. ', u);
  const at = g.querySelector(':scope > .lv-tabs'); at.after(d);
  const done = () => { clearTimeout(lvGoneT); d.remove(); };
  u.addEventListener('click', () => { done(); lvNtOpen.add(v); mkSet(v, { n: old }); });
  clearTimeout(lvGoneT); lvGoneT = setTimeout(done, 8000);
}
function wireNoteSwipe() {
  const lb = $('listBody'); let box = null, sx = 0, sy = 0, dx = 0, mode = 0;
  lb.addEventListener('touchstart', (e) => {
    box = (document.body.classList.contains('st-one') || stMulti()) && e.touches.length === 1 && e.target.closest ? e.target.closest('.lv-ntp .lv-nbox') : null;
    if (!box) return;
    sx = e.touches[0].clientX; sy = e.touches[0].clientY; dx = 0; mode = 0;
  }, { passive: true });
  lb.addEventListener('touchmove', (e) => {
    if (!box) return;
    const x = e.touches[0].clientX - sx, y = e.touches[0].clientY - sy;
    if (!mode) { if (Math.abs(x) < 8 && Math.abs(y) < 8) return; mode = Math.abs(x) > Math.abs(y) * 1.4 && x < 0 ? 1 : 2; }
    if (mode !== 1) return;
    dx = Math.max(x, -110); box.style.transition = 'none'; box.style.transform = 'translateX(' + dx + 'px)';
  }, { passive: true });
  const end = () => {
    if (!box) return;
    const b = box, g = b.closest('.ls-grp'); box = null;
    b.style.transition = ''; b.style.transform = '';
    if (mode === 1 && dx < -72 && g) lvNoteGone(+g.dataset.v, g);
  };
  lb.addEventListener('touchend', end); lb.addEventListener('touchcancel', end);
}
/* mantener pulsada una palabra del original: los versículos donde aparece */
function ogGo(v, i) {
  const t = ogTest(v), L = OG.lex[t], w = ogWords(v)[i]; if (!L || !w) return false;
  const id = w.ids[w.mi], en = L.e[id], base = en && en[4] >= 0 ? L.base[en[4]] : null;
  if (!base) return false;
  goWord(base[0], id); return true;
}
function wireOgHold() {
  let tm = 0, fired = false;
  const lb = $('listBody');
  lb.addEventListener('pointerdown', (e) => {
    const w = e.target.closest && e.target.closest('.og-w'); fired = false; clearTimeout(tm);
    if (!w || !(document.body.classList.contains('st-one') || stMulti()) || (e.pointerType === 'mouse' && e.button !== 0)) return;
    tm = setTimeout(() => { fired = ogGo(+w.dataset.v, +w.dataset.i); }, 550);
  });
  for (const t of ['pointerup', 'pointercancel', 'pointerleave', 'scroll']) lb.addEventListener(t, () => clearTimeout(tm), true);
  lb.addEventListener('click', (e) => { if (fired && e.target.closest && e.target.closest('.og-w')) { fired = false; e.stopImmediatePropagation(); e.preventDefault(); } }, true);
  lb.addEventListener('contextmenu', (e) => { if (e.target.closest && e.target.closest('.og-w')) e.preventDefault(); });
}
/* debajo del versículo que se estudia: su nota, sus estudios y después las palabras originales (que son largas) */
function lvPlace(g, p) {
  let at = g.querySelector(':scope > .lv-tabs') || g.querySelector(':scope > .lv-head');
  if (p.classList.contains('lv-stp')) { const q = g.querySelector(':scope > .lv-ntp'); if (q) at = q; }
  at.after(p);
}
function lvHideBtn(v, label) {                         /* la × que oculta la nota o «En tu estudio» */
  const x = el('button', 'lv-px'); x.type = 'button'; x.dataset.v = String(v); x.innerHTML = XI_SVG; x.setAttribute('aria-label', label); x.title = label;
  return x;
}
function rdNotePanel(v, e) {                            /* Lectura: la nota debajo del versículo, como en Estudio (tocarla la cambia; × la oculta) */
  const p = el('span', 'rd-ntp'), bx = el('span', 'rd-nbx'), b = el('button', 'rd-note'), x = el('button', 'rd-npx');
  p.dataset.v = String(v);
  b.type = 'button'; b.dataset.v = String(v); b.dataset.e = String(e); b.title = 'Toca para cambiar la nota';
  b.append(lvNi(), el('span', 'lv-nt'));
  x.type = 'button'; x.dataset.v = String(v); x.innerHTML = XI_SVG; x.setAttribute('aria-label', 'Ocultar la nota'); x.title = 'Ocultar la nota';
  bx.append(b, x); p.append(bx);
  return p;
}
function rdStudyPanel(v) {                              /* Lectura: en qué estudios está, debajo del versículo (como en Estudio) */
  const p = el('span', 'rd-stp'); p.dataset.v = String(v); p.append(lvStudyPanel(v));
  return p;
}
function lvNotePanel(v) {
  const p = el('div', 'lv-ntp'), bx = el('div', 'lv-nbox'), b = el('button', 'lv-note'); b.type = 'button'; b.dataset.v = String(v);
  b.append(lvNi(), el('span', 'lv-nt'));
  bx.append(b, lvHideBtn(v, 'Ocultar la nota'));
  p.append(bx);
  return p;
}
function lvStudyPanel(v) {                              /* cada estudio: su título (lo abre), qué pasaje es y su nota (tocarla la cambia) */
  const p = el('div', 'lv-stp'), sts = stLoad().filter((x) => x.it.some((q) => v >= q.v && v <= q.v + q.x)), ul = el('ul');
  const hd = el('div', 'lv-phd'); hd.append(el('p', 'lv-plab', sts.length === 1 ? 'En tu estudio' : 'En tus estudios'), lvHideBtn(v, 'Ocultar en qué estudios está'));
  p.append(hd);
  for (const x of sts) {
    const k = x.it.findIndex((q) => v >= q.v && v <= q.v + q.x), q = x.it[k], li = el('li'), b = el('button', 'lv-sti');
    b.type = 'button'; b.dataset.id = x.id; b.title = 'Abrir el estudio';
    b.append(el('b', null, stTitle(x)), el('span', null, 'Pasaje ' + fmt(k + 1) + ' de ' + fmt(x.it.length) + (q.v !== v || q.x ? ' · ' + stLabel(q.v, q.x) : '')));
    li.append(b);
    if (q.n && q.n.trim()) { const nb = el('button', 'lv-stn', q.n); nb.type = 'button'; nb.dataset.id = x.id; nb.dataset.k = String(k); nb.title = 'Toca para cambiar la nota'; li.append(nb); }
    ul.append(li);
  }
  p.append(ul);
  return p;
}
/* lo que se acaba de abrir de un versículo (sus palabras en el original, sus estudios o su nota) va justo debajo de su encabezado;
   si se leía más abajo, el encabezado está fijo arriba y eso queda oculto: la página va a verlo */
function lvSee(g, q) {
  if (!g || !q) return;
  const lim = RUNH + lvCover(g), top = q.getBoundingClientRect().top;
  if (top >= lim - 1 && top < innerHeight - 120) return;
  window.scrollTo({ top: Math.max(0, top + window.scrollY - lim), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
}
function lvToggle(b) {                                  /* estudios o nota: mostrar u ocultar ahí mismo */
  const v = +b.dataset.v, set = b.classList.contains('lv-sb') ? lvStOpen : lvNtOpen;
  if (set.has(v)) set.delete(v); else set.add(v);
  mkPaintV(v);
}
function mkPaintV(v) {
  const b = $('listBody'); if (!b) return;
  const x = mkGet(v);
  for (const h of b.querySelectorAll('.ls-grp[data-v="' + v + '"] > .lv-head')) mkPaintEl(h, x, v);
  for (const e of b.querySelectorAll('.rd-v[data-v="' + v + '"], a.lv-go[data-v="' + v + '"]')) mkPaintEl(e, x, v);
}
/* todo lo que se ve: después de dibujar la lista y cuando cambia su tamaño (cuando llega el texto, por ejemplo) */
function mkPaintAll() {
  const b = $('listBody'); if (!b || !ready) return;
  const m = mkLoad(), anySt = stLoad().length > 0;
  if (!Object.keys(m).length && !anySt && !b.querySelector('.mk-on, .mk-has')) return;
  for (const h of b.querySelectorAll('.ls-grp[data-v] > .lv-head')) {
    const v = +h.parentElement.dataset.v;
    if (m[v] || h.classList.contains('mk-on') || h.classList.contains('mk-has') || (anySt && stCovers(v))) mkPaintEl(h, m[v] || null, v);
  }
  for (const e of b.querySelectorAll('.rd-v[data-v], a.lv-go[data-v]')) { const v = +e.dataset.v; if (m[v] || e.classList.contains('mk-on') || (e.classList.contains('rd-v') && ((anySt && stCovers(v)) || e.querySelector(':scope > .rd-ntw')))) mkPaintEl(e, m[v] || null, v); }   /* en Lectura, también los que están en un estudio */
}
/* la hoja: en Lectura es la del versículo; en Estudio, solo el marcador y la nota */
function mkSwatchSync(v) {
  const x = mkGet(v), c = x ? x.c || '' : '';
  for (const b of $('rdsMk').querySelectorAll('[data-mk]:not([data-mk=""])')) b.setAttribute('aria-pressed', String(b.dataset.mk === c));
  const tx = $('rdsTxt'); if (c) tx.dataset.mk = c; else delete tx.dataset.mk;   /* el texto de la hoja, teñido de ese color */
}
function mkSheetSync(v) {
  mkNoteFlush();
  mkCur = v; mkSwatchSync(v);
  const x = mkGet(v), n = x ? x.n || '' : '', ta = $('rdsNote');
  ta.value = n; ta.hidden = !n.trim(); $('rdsNoteSt').textContent = '';
  mkNoteLabel(n);
  mkInSync(v);
}
function mkInSync(v) {                                  /* en qué estudios está el versículo: tocar uno lo abre */
  const p = $('rdsIn'), sts = v >= 0 ? stLoad().filter((x) => x.it.some((q) => v >= q.v && v <= q.v + q.x)) : [];
  p.textContent = '';
  if (!sts.length) { p.hidden = true; return; }
  p.append(sts.length === 1 ? 'Está en tu estudio ' : 'Está en tus estudios ');
  sts.forEach((x, i) => {
    if (i) p.append(i === sts.length - 1 ? ' y ' : ', ');
    const b = el('button', null, '«' + stTitle(x) + '»'); b.type = 'button'; b.dataset.id = x.id; p.append(b);
  });
  p.append('.');
  p.hidden = false;
}
function mkSheetOpen(v, note, mk) {                    /* el versículo que se estudia (su «+», su nota, su texto o su cita); mk: solo colores, nota y estudio */
  const g = $('listBody').querySelector('.ls-grp[data-v="' + v + '"]');
  rdSheetOpen(v, v, null, note, { ctx: 'head', tts: g ? g.querySelector('.ls-vt[data-v]') : null, mk: !!mk });
}
function mkNoteLabel(n) { const b = $('rdsNoteBtn'); b.hidden = false; b.title = b.ariaLabel = n.trim() ? 'Editar la nota' : 'Escribir una nota'; }   /* el rótulo es siempre «Nota» */
function mkNoteEdit() {                                 /* el cuadro de la nota, listo para escribir (el botón se queda: la fila no cambia) */
  const ta = $('rdsNote'); ta.hidden = false;
  try { ta.focus({ preventScroll: true }); ta.setSelectionRange(ta.value.length, ta.value.length); } catch (_) { ta.focus(); }
}
function mkNoteFlush() {
  clearTimeout(mkNoteT); mkNoteT = 0;
  if (mkCur < 0) return;
  const ta = $('rdsNote'); if (ta.hidden) return;
  const x = mkGet(mkCur), n = ta.value;
  if ((x ? x.n || '' : '') === n) return;
  mkSet(mkCur, { n });
  $('rdsNoteSt').textContent = n.trim() ? 'Nota guardada' : 'Nota borrada';
  mkNoteLabel(n);
}
/* al abrir la página sin un pasaje */
/* ---- la lista ---- */
function mkListOpen() {
  const d = $('mkList');
  mkListRender();
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
  if (vstate !== 'ready') loadVerseText().then(() => { if (d.open) mkListRender(); });
}
function mkListClose() { const d = $('mkList'); if (d.close) d.close(); else d.removeAttribute('open'); }
function mkListRender() {
  const m = mkLoad(), ul = $('mkUl'), all = Object.keys(m).map(Number).filter((v) => v >= 0 && v < TOTAL);
  let vs = all;
  if (mkUI.f === 'nota') vs = vs.filter((v) => m[v].n && m[v].n.trim());
  else if (mkUI.f !== 'todos') vs = vs.filter((v) => m[v].c === mkUI.f);
  const q = mkFold(mkUI.q.trim());
  const tx = (v) => (vtext && vtext[v]) || '';        /* el texto puede no haber llegado aún (al abrir la página) */
  if (q) vs = vs.filter((v) => mkFold(refText(v, 0) + ' ' + (m[v].n || '') + ' ' + tx(v)).includes(q));
  vs.sort(mkUI.sort === 'fecha' ? (a, b) => (m[b].t || 0) - (m[a].t || 0) || a - b : (a, b) => a - b);
  for (const b of $('mkF').querySelectorAll('button')) b.setAttribute('aria-pressed', String(b.dataset.f === mkUI.f));
  $('mkN').textContent = !all.length ? '' : vs.length === all.length ? plural(all.length, 'versículo', 'versículos') : vs.length + ' de ' + plural(all.length, 'versículo', 'versículos');
  ul.textContent = '';
  if (!all.length) ul.append(el('li', 'mkl-empty', 'Todavía no tienes notas ni marcadores. En Lectura, toca el número de un versículo; en Estudio, el marcador junto a su cita.'));
  else if (!vs.length) ul.append(el('li', 'mkl-empty', 'Ninguno coincide con lo que elegiste.'));
  for (const v of vs) {
    const x = m[v], li = el('li'), a = el('a', 'mkl-it'), h = el('span', 'mkl-h'), full = refText(v, 0);
    a.href = hashFor(v, 0);
    if (mkTag(x)) a.dataset.mk = mkTag(x);
    if (x.c) h.append(el('span', 'mk-dot'));
    h.append(el('b', null, full));
    if (x.c) h.append(el('span', 'mkl-c', mkName(x.c)));
    a.append(h);
    if (tx(v)) { const st = el('span', 'mkl-t'); st.append(wjNodes(mainVer(), v, [tx(v)])); a.append(st); }
    if (x.n && x.n.trim()) a.append(el('span', 'mkl-nt', x.n));
    a.addEventListener('click', (ev) => {
      if (ev.button !== 0 || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
      ev.preventDefault();
      if (ev.target.closest && ev.target.closest('.mkl-nt')) { rdSheetOpen(v, v, null, true, { ctx: 'in', mk: true }); return; }   /* tocar la nota la edita */
      mkListClose(); goTo(full);
    });
    li.append(a); ul.append(li);
  }
}
function wireMk() {
  $('mkX').addEventListener('click', mkListClose);
  const d = $('mkList');
  d.addEventListener('click', (e) => { if (e.target === d) mkListClose(); });       /* clic en el fondo */
  const f = $('mkF');
  for (const [k, name] of [['todos', 'Todos']].concat(MK_COLORS, [['nota', 'Con nota']])) {
    const b = el('button'); b.type = 'button'; b.dataset.f = k; b.setAttribute('aria-pressed', String(k === 'todos'));
    if (MK_COLORS.some((x) => x[0] === k)) { b.dataset.mk = k; b.append(el('span', 'mk-dot')); }
    b.append(document.createTextNode(name)); f.append(b);
  }
  f.addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('button[data-f]'); if (!b) return; mkUI.f = b.dataset.f; mkListRender(); });
  $('mkQ').addEventListener('input', () => { mkUI.q = $('mkQ').value; mkListRender(); });
  $('mkSort').addEventListener('change', () => { mkUI.sort = $('mkSort').value; mkListRender(); });
  $('rdsMk').addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('[data-mk]'); if (!b || b.disabled || mkCur < 0) return;
    const x = mkGet(mkCur), c = x ? x.c || '' : '', k = b.dataset.mk;
    const nc = k === c ? '' : k, last = rdsCur && rdsCur.v === mkCur ? rdsCur.e : mkCur;   /* tocar el color que ya tiene lo quita */
    for (let i = mkCur; i <= last; i++) mkSet(i, { c: nc });
    mkSwatchSync(mkCur); savedFlash($('rdSheet'));
  });
  $('rdsNoteBtn').addEventListener('click', mkNoteEdit);
  $('rdsIn').addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('button[data-id]'); if (!b) return;
    const x = stGet(b.dataset.id); if (!x) return;
    rdSheetClose(); stOpen(x, false);
  });
  $('rdsNote').addEventListener('input', () => { clearTimeout(mkNoteT); mkNoteT = setTimeout(mkNoteFlush, 500); $('rdsNoteSt').textContent = ''; });
  $('rdSheet').addEventListener('close', () => { mkNoteFlush(); mkCur = -1; });
  window.addEventListener('pagehide', mkNoteFlush);
  window.addEventListener('storage', (e) => { if (e.key === MK_KEY) { MK = null; mkPaintAll(); if (d.open) mkListRender(); } });   /* otra pestaña */
}

