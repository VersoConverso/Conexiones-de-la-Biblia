'use strict';
/* ---------- estudios: una lista de pasajes con título y notas ----------
   Para una clase, un sermón o un estudio bíblico: un título, una descripción y los pasajes en orden, cada uno con su nota.
   Se guardan en el dispositivo y se comparten con un enlace que lleva todo el estudio (#estudio=…, en base64): quien lo
   abre lo ve y queda en sus estudios. Si lo cambia, pasa a ser suyo (con otro nombre interno), y un enlace más nuevo de
   quien lo compartió llega como otro estudio. Al recorrer sus pasajes, una barra arriba de la lista dice cuál es
   («2 de 5») y pasa al anterior o al siguiente.
   Un título puede tener varias citas, cada una con su nota: siguen siendo una sola lista de pasajes, y el que va con el
   título del de arriba lleva g: 1 (sin título propio). Así los estudios y los enlaces de antes se ven igual, y una versión
   anterior de la página que abra un enlace nuevo muestra cada cita aparte. */
const ST_KEY = 'conexiones-biblia-estudios', ST_MAXP = 60, ST_MAXN = 2000, ST_MAXQ = 200;   /* q: el título o la pregunta de un pasaje */
const ST_TXSHORT = 260, stOpenTx = new Set();   /* el texto de una cita al editar: hasta 260 letras, debajo de ella; más largo, en una hoja encima */
let stEditCit = null, stMoveAct = null; const stExt = new WeakMap();   /* stEditCit: la cita que se cambia en su lugar; stMoveAct(a, k): subir, bajar o quitar; stExt: por cita, el contexto: cuántos versículos de más se ven (b antes, a después), si se ve todo el medio (m), si está abierto (o) y qué filas están marcadas (sel; rowE: dónde termina cada fila) */
let stBack = null;   /* editando un estudio que se estaba viendo: la × vuelve a la vista, en su lugar */
let ST = null, stCur = null, stCtx = '', stEditing = false, stSaveT = 0, stDelT = 0, stPickItems = null, stUndo = null, stCover = null, stMore = null;   /* stMore: el título con el cuadro «Otra cita» abierto */
function stCovers(v) {                                  /* ¿el versículo está en algún estudio? */
  if (!stCover) { stCover = new Set(); for (const x of stLoad()) for (const p of x.it) for (let i = p.v; i <= p.v + p.x; i++) stCover.add(i); }
  return stCover.has(v);
}
function stClean(x) {                                   /* un estudio bien formado, o null */
  if (!x || typeof x !== 'object' || typeof x.id !== 'string' || !/^[a-z0-9]{4,16}$/.test(x.id)) return null;
  const it = []; let g0 = 0;                            /* g0: dónde empieza el título de ahora */
  for (const p of Array.isArray(x.it) ? x.it : []) {
    const a = Array.isArray(p) ? p : [p && p.v, p && p.x, p && p.n, p && p.q, p && p.g];
    const v = Math.floor(+a[0]), w = Math.floor(+a[1] || 0), g = +a[4] === 1 && it.length > 0;
    if (!(v >= 0 && w >= 0 && v + w < TOTAL)) continue;
    if (g && it.slice(g0).some((q) => q.v === v && q.x === w)) continue;   /* no se repite con el mismo título */
    if (!g) g0 = it.length;
    const o = { v, x: w, n: typeof a[2] === 'string' ? a[2].slice(0, ST_MAXN) : '', q: !g && typeof a[3] === 'string' ? a[3].replace(/\s+/g, ' ').trim().slice(0, ST_MAXQ) : '' };
    if (g) o.g = 1;
    it.push(o);
    if (it.length >= ST_MAXP) break;
  }
  const s = { id: x.id, t: Math.max(0, Math.floor(+x.t) || 0), ti: typeof x.ti === 'string' ? x.ti.slice(0, 120) : '', de: typeof x.de === 'string' ? x.de.slice(0, ST_MAXN) : '', it };
  if (x.rec) s.rec = 1;
  return s;
}
function stLoad() {
  if (ST) return ST;
  if (!TOTAL) return [];
  let a = [];
  try { a = JSON.parse(localStorage.getItem(ST_KEY) || '[]'); } catch (_) { a = []; }
  ST = (Array.isArray(a) ? a : []).map(stClean).filter(Boolean);
  return ST;
}
function stStore() {
  stCover = null; Promise.resolve().then(mkPaintAll);   /* el listón de los versículos que entran o salen */
  try { localStorage.setItem(ST_KEY, JSON.stringify(stLoad())); return true; } catch (_) { toast('No se pudo guardar en este dispositivo.'); return false; }
}
const stGet = (id) => stLoad().find((x) => x.id === id) || null;
/* los títulos de un estudio: [desde, hasta) en su lista de pasajes; y la lista por títulos ({ q, ps }) y de vuelta */
function stGroups(it) { const out = []; it.forEach((p, k) => { if (!p.g || !out.length) out.push([k, k + 1]); else out[out.length - 1][1] = k + 1; }); return out; }
function stGrp(it) { const G = []; for (const p of it) { if (!p.g || !G.length) G.push({ q: p.q || '', ps: [p] }); else G[G.length - 1].ps.push(p); } return G; }
function stFlat(G) {
  const it = [];
  for (const g of G) g.ps.forEach((p, j) => { if (j) { p.g = 1; p.q = ''; } else { delete p.g; p.q = g.q; } it.push(p); });
  return it;
}
const stNewId = () => (Date.now().toString(36) + Math.random().toString(36).slice(2, 6)).slice(-10);
const stTitle = (x) => x.ti.trim() || 'Estudio sin título';
const stEmpty = (x) => !x.ti.trim() && !x.de.trim() && !x.it.length;
function stDate(t) {
  const d = new Date(t), o = { day: 'numeric', month: 'long' };
  if (d.getFullYear() !== new Date().getFullYear()) o.year = 'numeric';
  try { return d.toLocaleDateString('es-MX', o); } catch (_) { return d.toLocaleDateString(); }
}
/* la cita de un pasaje: capítulos completos por su nombre («Juan 3», «Judas», «Juan 3-4») */
function stLabel(v, x) {
  const e = Math.min(TOTAL - 1, v + x), c1 = verseChap[v], c2 = verseChap[e], b = chapBook[c1];
  if (v === chapStart[c1] && e === chapStart[c2] + chapVerses[c2] - 1 && chapBook[c2] === b) {
    if (BOOKS[b][4] === 1) return BOOKS[b][0];
    return c1 === c2 ? chapLabel(c1) : BOOKS[b][0] + ' ' + chapNum[c1] + '-' + chapNum[c2];
  }
  return refText(v, x);
}
/* el texto de un pasaje con sus números: para verlo (nodos) o para copiarlo (texto) */
function stRows(v, x, max, each) {
  const e = Math.min(TOTAL - 1, v + x);
  const T = vtext || txOf(mainVer()) || [];
  let i = rowAt(v).s, pc = verseChap[v], n = 0;
  while (i <= e) {
    let j = i + 1; while (j < TOTAL && !T[j]) j++;
    const t = T[i];
    if (t) {
      if (n >= max) { each(null, '[…]'); break; }
      each(x > 0 ? rowLabel(i, j - 1, pc) : '', t, i, j - 1); n++; pc = verseChap[j - 1];
    }
    i = j;
  }
}
function stLabEl(lab) {                                 /* la cita, con capítulo y versículos juntos */
  const b = el('b'), i = lab.lastIndexOf(' ');
  if (i > 0 && /\d/.test(lab.slice(i))) b.append(lab.slice(0, i + 1), el('span', 'nw', lab.slice(i + 1))); else b.textContent = lab;
  return b;
}
function stTextPlain(v, x, max) { const out = []; stRows(v, x, max, (num, t) => out.push((num ? num + ' ' : '') + t)); return out.join(' '); }
function stTextNodes(v, x, max) {
  const f = document.createDocumentFragment();
  stRows(v, x, max, (num, t, i) => { if (f.childNodes.length) f.append(' '); if (num) f.append(el('span', 'std-vn', num)); f.append(i === undefined ? t : wjNodes(mainVer(), i, [t])); });
  return f;
}
/* el enlace lleva todo el estudio: { v: 1, id, t, ti, de, it: [[v, x, nota, título, 1 si va con el título de arriba]] } en JSON y base64 (para URL) */
function stB64(str) {
  const u = new TextEncoder().encode(str); let b = '';
  for (let i = 0; i < u.length; i += 0x8000) b += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
  return btoa(b).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}
function stUnB64(t) {
  const b = atob(t.replace(/-/g, '+').replace(/_/g, '/')), u = new Uint8Array(b.length);
  for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
  return new TextDecoder().decode(u);
}
const stHash = (x) => '#estudio=' + stB64(JSON.stringify({ v: 1, id: x.id, t: x.t, ti: x.ti, de: x.de || undefined, it: x.it.map((p) => (p.g ? [p.v, p.x, p.n || '', '', 1] : p.q ? [p.v, p.x, p.n || '', p.q] : p.n ? [p.v, p.x, p.n] : [p.v, p.x])) }));
const stLink = (x) => SITE + stHash(x);
function stDecode(h) {
  try { const x = stClean(JSON.parse(stUnB64(decodeURIComponent(h)))); return x && (x.ti.trim() || x.it.length) ? x : null; } catch (_) { return null; }
}
/* un cambio: la fecha y, si era un estudio recibido, desde ahora es tuyo */
function stTouch(x) {
  x.t = Date.now(); stDelVis();
  if (x.rec) { const old = x.id; delete x.rec; x.id = stNewId(); if (stCtx === old) stCtx = x.id; }
  clearTimeout(stSaveT); stSaveT = setTimeout(stFlush, 400);
}
function stFlush() {
  clearTimeout(stSaveT);
  if (!stSaveT) return;
  stSaveT = 0;
  stStore();
  if ($('stList').open) stListRender();
  if (stCur && $('stDlg').open && /^#estudio=/.test(location.hash)) setHash(stHash(stCur), false);   /* el enlace de arriba, al día */
  stBarSync();
}
function stRemove(id) {
  ST = stLoad().filter((x) => x.id !== id); stStore();
  if (stCtx === id) stCtx = '';
  stBarSync();
}
function stDlgShow(d) { if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', ''); }
function stDlgHide(d) { if (d.close) { if (d.open) d.close(); } else d.removeAttribute('open'); }
/* ---- al abrir la página ---- */
/* ---- la lista de estudios ---- */
function stRowDel(x) {                                 /* borrarlo desde la lista, con «Deshacer» */
  const name = stTitle(x); stRemove(x.id); stListRender();
  const m = $('stLSt'), u = el('button', 'linkbtn', 'Deshacer');
  m.textContent = 'Se borró «' + name + '». '; u.type = 'button'; m.append(u);
  u.addEventListener('click', () => {
    if (!stGet(x.id)) { ST = stLoad(); ST.push(x); stStore(); stBarSync(); }
    stListRender(); m.textContent = 'Se volvió a poner «' + name + '».';
  });
  try { u.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
}
function stListOpen() {
  $('stLSt').textContent = ''; stListRender(); stDlgShow($('stList'));
  setTimeout(() => {                                    /* la pista: para qué es un estudio */
    const n = $('stLNew'), p = $('stLPlus'), sg = $('stList').querySelector('.lm-seg');
    if (!$('stList').open) return;
    if (n.getClientRects().length) hintShow('st', n, 'Reúne pasajes con tus notas y compártelo');
    else if (p.getClientRects().length && sg) {        /* el + de arriba: la burbuja, debajo de Estudios y Notas (sin taparlas) */
      const r = p.getBoundingClientRect(), y = sg.getBoundingClientRect().bottom;
      hintShow('st', p, 'Reúne pasajes con tus notas y compártelo', { left: r.left, right: r.right, top: y, bottom: y, dn: true });
    }
  }, 500);
}
function stListRender() {
  const ul = $('stUl'), list = stLoad().slice().sort((a, b) => b.t - a.t);
  $('stLNew').hidden = !!list.length; $('stLPlusW').hidden = !list.length;   /* vacío: el botón grande; con estudios: el + de arriba */
  ul.textContent = '';
  if (!list.length) ul.append(el('li', 'stl-empty', 'Todavía no tienes estudios. Toca «Nuevo estudio», ponle un título y agrega los pasajes en el orden en que los vas a ver.'));
  for (const x of list) {
    const li = el('li'), b = el('button', 'stl-it'); b.type = 'button'; b.dataset.id = x.id;
    b.append(el('span', 'stl-t', stTitle(x)), el('span', 'stl-m', (x.rec ? 'Recibido · ' : '') + plural(x.it.length, 'pasaje', 'pasajes') + ' · ' + stDate(x.t)));
    li.append(b);
    li.append(rowMenuBtnMake('«' + stTitle(x) + '»', () => {   /* el ⋮: Editar, Compartir (si tiene pasajes) y Borrar */
      const its = [['Editar', ROW_IC.edit, () => stOpen(x, true)]];
      if (x.it.length) its.push(['Compartir', ROW_IC.share, () => stShare(x, $('stLSt')), false, () => stLinkOf(x)]);
      its.push(['Borrar', ROW_IC.del, () => rowAsk(li, '¿Borrar «' + stTitle(x) + '»?', () => stRowDel(x), () => li.querySelector('.row-mb').focus()), true]);
      return its;
    }));
    ul.append(li);
  }
}
/* ---- un estudio: verlo o editarlo ---- */
function stGoBack() {                                  /* de editar a la vista del mismo estudio, donde estaba */
  const t = stBack ? stBack.top : 0; stBack = null; stFlush(); stEditing = false; stUndo = null; stEditCit = null; stDelReset(); $('stSt').textContent = '';
  if (stCur && stEmpty(stCur)) { stDlgHide($('stDlg')); return; }
  stRender(); $('stDlg').scrollTop = t;
}
function stDelVis() { const x = stCur; $('stDel').style.display = x && !x.ti.trim() && !x.it.length ? 'none' : ''; }   /* sin título ni pasajes no hay nada que eliminar */
function stOpen(x, edit, msg) {
  stBack = null; stCur = x; stEditing = !!edit; stUndo = null; stMore = null; stEditCit = null; stOpenTx.clear();
  $('stSt').textContent = msg || ''; $('stAddMsg').textContent = ''; $('stAddMsg').classList.remove('err'); $('stAddIn').value = '';
  stDelReset();
  stRender();
  if (acct && x.it.length) linkShort('e', stHash(x).slice(9), 0);   /* su enlace corto, listo para compartir */
  const d = $('stDlg'); stDlgShow(d); d.scrollTop = 0;
  if (!edit) setTimeout(() => {                         /* la pista: mantener presionado para editar */
    if (!d.open || stCur !== x || stEditing) return;
    const de = $('stDe'), vis = (e) => { const r = e.getBoundingClientRect(); return r.width && r.top > 60 && r.bottom < innerHeight - 40; };
    const a = [...d.querySelectorAll('#stOl .std-th, #stOl .std-nt')].find(vis) || (de && de.textContent.trim() && vis(de) ? de : null);
    if (a) hintShow('stedit', a, 'Mantén presionado para editar');
  }, 800);
  if (edit && !x.ti.trim()) setTimeout(() => { try { $('stTi').focus(); } catch (_) { /* sin foco */ } }, 60);
  if (vstate !== 'ready') loadVerseText().then(() => { if (d.open && stCur === x && !stEditing) stRenderView(); });
}
function stRender() {
  $('stView').hidden = stEditing; $('stEditBox').hidden = !stEditing;
  $('stMenuBtn').hidden = stEditing; if (stEditing) stMenu(false);   /* editando: «Eliminar» y «Listo», abajo */
  if (stEditing) stRenderEdit(); else stRenderView();
}
function stRenderView() {
  const x = stCur, ol = $('stOl');
  $('stTitle').textContent = stTitle(x);
  $('stMeta').textContent = (x.rec ? 'Recibido por enlace · ' : '') + plural(x.it.length, 'pasaje', 'pasajes') + ' · ' + stDate(x.t);
  const de = $('stDe'); de.textContent = x.de.trim(); de.hidden = !x.de.trim();
  for (const id of ['stShare', 'stRead', 'stCopy', 'stProj']) $(id).disabled = !x.it.length;
  ol.textContent = '';
  if (!x.it.length) ol.append(el('li', 'std-empty', 'Este estudio todavía no tiene pasajes. Toca «Editar» para agregarlos.'));
  stGroups(x.it).forEach(([k0, k1], gi) => {            /* cada título con su número, arriba de sus citas (cada una con su texto y su nota) */
    const li = el('li', 'std-it' + (k1 - k0 > 1 ? ' std-grp' : '')), q = (x.it[k0].q || '').trim();
    if (q) { const th = el('div', 'std-th'); th.dataset.k = String(k0); th.title = 'Mantén presionado para editarlo'; th.append(el('span', 'std-n', String(gi + 1)), el('p', 'std-q', q)); li.append(th); }
    for (let k = k0; k < k1; k++) {
      const p = x.it[k], c = el('div', 'std-c'), a = el('a', 'std-ref'), lab = stLabel(p.v, p.x), num = !q && k === k0;   /* sin título: el número, en su primera cita */
      a.href = hashFor(p.v, p.x); a.dataset.k = String(k);
      a.setAttribute('aria-label', (num || (q && k === k0) ? (gi + 1) + ': ' : '') + lab);
      a.append(el('span', 'std-n' + (num ? '' : ' std-n0'), num ? String(gi + 1) : ''), stLabEl(lab));
      a.insertAdjacentHTML('beforeend', '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 5l7 7-7 7"/></svg>');
      c.append(a);
      if (vstate === 'ready') {                         /* el texto, en 4 renglones; si es más largo, «Ver completo» */
        const t = el('p', 'std-tx'); t.append(stTextNodes(p.v, p.x, 12));
        if (t.textContent) { const vc = el('button', 'std-vc', 'Ver completo'); vc.type = 'button'; vc.dataset.k = String(k); vc.hidden = true; vc.setAttribute('aria-expanded', 'false'); c.append(t, vc); }
      }
      if (p.n.trim()) { const nt = el('p', 'std-nt', p.n.trim()); nt.dataset.k = String(k); nt.title = 'Mantén presionado para editarla'; c.append(nt); }
      li.append(c);
    }
    ol.append(li);
  });
  stVcSync();
}
/* «Ver completo» solo donde el texto no cabe en sus 4 renglones (o pasa de 12 versículos) */
function stVcSync() {
  for (const b of $('stOl').querySelectorAll('.std-vc')) {
    const c = b.parentNode, t = c.querySelector('.std-tx'); if (!t || c.classList.contains('std-open')) continue;
    if (!t.clientHeight) continue;                       /* aún sin medidas: lo hace el ResizeObserver */
    b.hidden = !(t.scrollHeight > t.clientHeight + 2 || /\[…\]$/.test(t.textContent));
  }
}
function stVcToggle(b) {
  const c = b.parentNode, t = c.querySelector('.std-tx'), p = stCur && stCur.it[+b.dataset.k]; if (!t || !p) return;
  const open = !c.classList.contains('std-open');
  c.classList.toggle('std-open', open); t.textContent = ''; t.append(stTextNodes(p.v, p.x, open ? 400 : 12));
  b.textContent = open ? 'Ver menos' : 'Ver completo'; b.setAttribute('aria-expanded', String(open));
  if (!open) { const r = c.getBoundingClientRect(); if (r.top < 0 || r.top > innerHeight) c.scrollIntoView({ block: 'nearest' }); }   /* al cerrar, que no se pierda la cita */
}
/* la cita, al editar: el nombre completo si cabe en una línea; si no, el nombre corto («2 Tesalonicenses» → «2 Tes» → «2 Ts») */
function stCitFit(span) {
  const cit = span.closest('.std-cit'), p = stCur && cit && stCur.it[+cit.dataset.k]; if (!p) return;
  const vs = nameVariants(chapBook[verseChap[p.v]], stLabel(p.v, p.x)), fits = () => {
    if (span.scrollWidth > span.clientWidth) return false;
    const r = document.createRange(); r.selectNodeContents(span);   /* con fracciones de píxel: el ancho exacto del texto */
    return r.getBoundingClientRect().width <= span.getBoundingClientRect().width + 0.05;
  };
  cit.classList.remove('tight');
  for (const t of vs) { span.textContent = t; if (fits()) return; }
  cit.classList.add('tight');                            /* ni la abreviatura cabe: letra un poco menor y sin la flecha */
  for (const t of vs) { span.textContent = t; if (fits()) return; }
}
/* el texto de la cita, al editar: corto, debajo de ella (sin salir de la hoja); largo, en una hoja encima, con «volver» */
function stTxNode(p) { const n = el('p', 'std-ptx'); n.append(stTextNodes(p.v, p.x, 12)); return n; }
function stCitEdit(k) {                                 /* la cita se vuelve un cuadro, en su lugar (con libro, capítulo y versículo) */
  if (!stCur || !stCur.it[k]) return;
  const dl = $('stDlg'); stEditCit = stCur.it[k]; const st0 = dl.scrollTop; stRenderEdit(); dl.scrollTop = st0;
  const f = $('stEdOl').querySelector('.std-cin'); if (f) { try { f.focus({ preventScroll: true }); f.select(); } catch (_) { /* sin foco */ } }
}
function stCinRefocus() {                               /* tras la pulsación larga: al soltar, el cursor sigue en el cuadro (no en lo que quedó bajo el dedo) */
  const t0 = performance.now();
  const f = () => setTimeout(() => {
    const i = $('stEdOl').querySelector('.std-cin');
    if (i && performance.now() - t0 < 2500 && document.activeElement !== i) try { i.focus({ preventScroll: true }); i.select(); } catch (_) { /* sin foco */ }
  }, 60);
  document.addEventListener('touchend', f, { once: true, capture: true }); document.addEventListener('mouseup', f, { once: true, capture: true });
}
function stTxToggle(btn) {
  const k = +btn.dataset.k, p = stCur && stCur.it[k]; if (!p || btn.dataset.busy) return;
  const li = btn.closest('.std-ec'), key = p.v + ':' + p.x, old = li.querySelector('.std-ptx');
  if (old) {                                                                       /* cerrar: si el contexto estaba abierto, guarda lo marcado */
    const S = stExt.get(p); if (S && S.o && S.sel && stCtxApply(p, true)) return;
    old.remove(); stOpenTx.delete(key); stExt.delete(p); btn.setAttribute('aria-expanded', 'false'); stClSync(btn); return;
  }
  const go = () => {
    const t = stTextPlain(p.v, p.x, 12);
    if (!t) { const m = el('p', 'std-ptx', 'No se pudo cargar el texto.'); li.querySelector('.std-cmsg').after(m); setTimeout(() => m.remove(), 3000); return; }
    li.querySelector('.std-cmsg').after(stExtNode(p)); stOpenTx.add(key); btn.setAttribute('aria-expanded', 'true'); stClSync(btn);   /* siempre debajo de la cita, con sus versículos de antes y después */
  };
  if (vstate === 'ready') { go(); return; }
  btn.dataset.busy = '1';
  const w = el('p', 'std-ptx', 'Cargando el texto…'); li.querySelector('.std-cmsg').after(w);
  loadVerseText().then(() => { w.remove(); delete btn.dataset.busy; if (stCur && stCur.it[k] === p && $('stDlg').open) go(); }, () => { w.remove(); delete btn.dataset.busy; });
}
function stClSync(cx) { const cl = cx.parentElement && cx.parentElement.querySelector('.std-cl'); if (cl) cl.setAttribute('aria-expanded', cx.getAttribute('aria-expanded') || 'false'); }
function stGrow(ta) { ta.style.height = 'auto'; ta.style.height = Math.min(ta.scrollHeight + 2, 360) + 'px'; }
/* el aviso «Se quitó … Deshacer»: en el mismo lugar de la cita; se va con la siguiente acción (ver stGoneClear) */
function stGoneNode(asLi) {
  const d = el('div', 'std-gone'), b = el('button', 'std-undo', 'Deshacer');
  d.id = 'stGone'; d.setAttribute('role', 'status'); b.type = 'button'; b.id = 'stUndo';
  d.append(el('span', null, stUndo.msg), b);
  if (!asLi) return d;
  const li = el('li', 'std-ei std-gone-li'); li.append(d); return li;
}
function stGoneClear(t) {                               /* lo quita sin mover lo que la persona toca: se compensa el desplazamiento */
  const g = $('stGone'); stUndo = null; if (!g) return;
  const w = g.parentNode && g.parentNode.classList.contains('std-gone-li') ? g.parentNode : g, dl = $('stDlg');
  const a = t && t.closest ? (t.closest('button, textarea, input, select, a, label') || t) : null;
  const y0 = a && a.isConnected && !w.contains(a) ? a.getBoundingClientRect().top : null;
  w.remove();
  if (y0 !== null) { const d = a.getBoundingClientRect().top - y0; if (d) dl.scrollTop += d; }
}
function stRenderEdit() {
  const x = stCur, ol = $('stEdOl'), U = stUndo && stUndo.at ? stUndo.at : null;
  stDelVis();
  $('stTitle').textContent = x.ti.trim() ? 'Editar el estudio' : 'Nuevo estudio';
  if ($('stTi').value !== x.ti) $('stTi').value = x.ti;
  if ($('stDeIn').value !== x.de) $('stDeIn').value = x.de;
  ol.textContent = '';
  if (!x.it.length) ol.append(el('li', 'std-empty', 'Todavía no hay pasajes. Escríbelos abajo, uno o varios a la vez: «Juan 14:1-3; Hechos 1:9-11».'));
  const G = stGroups(x.it); $('stAddN').textContent = String(G.length + 1);
  if (stMore && (stMore.g || !x.it.includes(stMore))) stMore = null;
  if (stEditCit && !x.it.includes(stEditCit)) stEditCit = null;
  G.forEach(([k0, k1], gi) => {
    if (U && U.whole && U.gi === gi) ol.append(stGoneNode(true));
    const li = el('li', 'std-ei' + (k1 - k0 > 1 ? ' std-grp' : '')), many = k1 - k0 > 1, hp = x.it[k0], qh = el('div', 'std-qh');
    const qi = el('input', 'std-qin'); qi.type = 'text'; qi.dataset.k = String(k0); qi.maxLength = ST_MAXQ; qi.value = hp.q || '';
    qi.placeholder = 'Título o pregunta'; qi.autocomplete = 'off'; qi.enterKeyHint = 'next';
    qi.setAttribute('aria-label', 'Título o pregunta de ' + (many ? 'estas citas' : stLabel(hp.v, hp.x)));
    qh.append(el('span', 'std-n', String(gi + 1)), qi);
    if (many && G.length > 1) {                          /* el ⋮ del título: lo sube o lo baja con todas sus citas */
      const gb = rowMenuBtnMake('este título', () => {
        const o = [];
        if (gi > 0) o.push(['Subir el título con sus citas', ST_UP, () => stMoveAct('gup', k0)]);
        if (gi < G.length - 1) o.push(['Bajar el título con sus citas', ST_DN, () => stMoveAct('gdn', k0)]);
        return o;
      });
      gb.classList.add('std-gmb'); gb.dataset.k = String(k0); qh.append(gb);
    }
    li.append(qh);
    for (let k = k0; k < k1; k++) {
      const p = x.it[k], c = el('div', 'std-ec'), h = el('div', 'std-eh'), lab = stLabel(p.v, p.x);
      c.dataset.k = String(k);
      if (U && !U.whole && (U.it ? U.it === p : U.gi === gi && U.j === k - k0)) li.append(stGoneNode());
      if (stEditCit === p) {                             /* la cita se cambia en su lugar: un cuadro como los demás (libro, ×, ✓) */
        const f = el('form', 'std-add std-addc'), inp = el('input', 'std-cin');
        f.autocomplete = 'off'; f.dataset.k = String(k); inp.value = lab; inp.spellcheck = false; inp.enterKeyHint = 'done';
        inp.placeholder = 'Cita: Juan 14:1-3'; inp.setAttribute('aria-label', 'Cambiar la cita (por ejemplo, Juan 14:1-3)');
        f.append(inp); bkField(inp, { chap: true, one: true }); bkSearch(inp, 'Cambiar la cita');
        h.append(f);
      } else {
        const cit = el('div', 'std-cit'); cit.dataset.k = String(k);
        const cl = el('button', 'std-cl'); cl.type = 'button'; cl.dataset.k = String(k);
        cl.title = 'Ver el texto (mantenla presionada para cambiar la cita)'; cl.setAttribute('aria-label', 'Ver el texto de ' + lab); cl.append(el('span', 'std-cn', lab));
        cl.setAttribute('aria-expanded', String(stOpenTx.has(p.v + ':' + p.x))); cl.hold = () => { hintDone('stcit'); stCitEdit(k); stCinRefocus(); };
        const cx = el('button', 'std-cx'); cx.type = 'button'; cx.dataset.k = String(k);
        cx.title = 'Ver el texto del pasaje'; cx.setAttribute('aria-label', 'Ver el texto de ' + lab);
        cx.setAttribute('aria-expanded', String(stOpenTx.has(p.v + ':' + p.x)));
        cx.innerHTML = '<svg class="std-chv" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6 9l6 6 6-6"/></svg>';
        cit.append(cl, cx); h.append(cit);
        /* el ⋮: sola, la cita sube o baja con su título; con otras, se mueve entre ellas y, desde la orilla, sale y queda aparte */
        const mb = rowMenuBtnMake(lab, () => {
          const o = [], edge = (a) => many && ((a === 'up' && k === k0) || (a === 'dn' && k === k1 - 1)) ? ' (sale de este título)' : '';
          if (many || gi > 0) o.push(['Subir' + edge('up'), ST_UP, () => stMoveAct('up', k)]);
          if (many || gi < G.length - 1) o.push(['Bajar' + edge('dn'), ST_DN, () => stMoveAct('dn', k)]);
          o.unshift(['Cambiar la cita', ROW_IC.edit, () => stCitEdit(k)]);
          o.push(['Quitar', TRASH_SVG, () => stMoveAct('rm', k), true]);
          return o;
        });
        mb.classList.add('std-mb'); mb.dataset.k = String(k); h.append(mb);
      }
      const ta = el('textarea', 'std-nin'); ta.rows = 2; ta.dataset.k = String(k); ta.maxLength = ST_MAXN; ta.value = p.n;
      ta.placeholder = 'Nota'; ta.setAttribute('aria-label', 'Nota de ' + lab);
      const cm = el('p', 'std-msg std-cmsg'); cm.setAttribute('role', 'status');
      c.append(h, cm);
      if (stOpenTx.has(p.v + ':' + p.x) && vstate === 'ready') c.append(stExtNode(p));   /* sigue abierto al volver a dibujar la lista */
      c.append(ta); li.append(c);
    }
    if (U && !U.whole && !U.it && U.gi === gi && U.j >= k1 - k0) li.append(stGoneNode());
    const mb = el('button', 'std-more'); mb.type = 'button'; mb.dataset.k = String(k0);
    mb.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 5v14M5 12h14"/></svg>';
    mb.append(el('span', null, 'Otra cita')); mb.setAttribute('aria-label', 'Otra cita en este título'); mb.setAttribute('aria-expanded', String(stMore === hp));
    if (x.it.length >= ST_MAXP) mb.disabled = true;
    li.append(mb);
    if (stMore === hp) li.append(...stMoreForm());
    ol.append(li);
  });
  if (U && U.whole && U.gi >= G.length) ol.append(stGoneNode(true));
  requestAnimationFrame(() => { for (const ta of ol.querySelectorAll('textarea')) stGrow(ta); stGrow($('stDeIn')); for (const c of ol.querySelectorAll('.std-cn')) stCitFit(c); });
}
/* cambiar la cita de un pasaje (v, x) sin perder su nota ni su título; '' si se pudo, o el motivo */
function stSetCit(p, v, x) {
  const it = stCur.it, k = it.indexOf(p); let k0 = k, k1 = k + 1;
  while (k0 > 0 && it[k0].g) k0--;
  while (k1 < it.length && it[k1].g) k1++;
  if (it.slice(k0, k1).some((q) => q !== p && q.v === v && q.x === x)) return 'Ya está con este título.';
  const was = stOpenTx.delete(p.v + ':' + p.x); stExt.delete(p);
  p.v = v; p.x = x; if (was) stOpenTx.add(v + ':' + x);
  stTouch(stCur);
  return '';
}
function stCitChange(p, v, x) {                         /* la cambia y redibuja la lista en el mismo lugar */
  const err = stSetCit(p, v, x), k = stCur.it.indexOf(p), dl = $('stDlg');
  if (err) { const m = $('stEdOl').querySelector('.std-ec[data-k="' + k + '"] .std-cmsg'); if (m) m.textContent = err; return false; }
  stUndo = null; stEditCit = null;
  const st0 = dl.scrollTop; stRenderEdit(); dl.scrollTop = st0; savedFlash(dl);
  return true;
}
const STX_MORE = 3, STX_MID = 8;                       /* versículos grises que suma «Ver más»; desde cuántos de la cita se esconde el medio */
const STX_PLUS = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 5v14M5 12h14"/></svg>';
const STX_MINUS = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M5 12h14"/></svg>';
const STX_CTX = '<svg class="std-ctxi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M7 3h7.5L20 8.5V19a2 2 0 0 1-2 2H7a3 3 0 0 1-3-3V6a3 3 0 0 1 3-3z"/><path d="M14.5 3v5.5H20"/><path class="std-ctxl" d="M7.5 9.2h4.8M7.5 18.8h4.8"/><path d="M7.5 12.4h4.8M7.5 15.6h4.8"/><path d="M16.3 11v8M14.7 12.6l1.6-1.6 1.6 1.6M14.7 17.4l1.6 1.6 1.6-1.6"/></svg>';
/* el texto de la cita, al editar: solo la cita, con «Contexto» arriba a la derecha. Con «Contexto» salen versículos de antes y
   después del mismo libro, más claros, cada uno con su casilla (los de la cita, marcados); «Listo» guarda los marcados */
function stExtNode(p) {
  const T = vtext || txOf(mainVer()) || [], S = stExt.get(p) || { b: 1, a: 1, m: false, o: false, sel: null, rowE: null }; stExt.set(p, S);
  const bk = chapBook[verseChap[p.v]], c1 = bookFirst[bk + 1] - 1, lo = chapStart[bookFirst[bk]], hi = chapStart[c1] + chapVerses[c1] - 1;
  const next = (i) => { let j = i + 1; while (j <= hi && !T[j]) j++; return j; };      /* dónde empieza la fila siguiente */
  const startOf = (v) => { let q = v; while (q > lo && !T[q]) q--; return q; };         /* dónde empieza la fila de v */
  const e = Math.min(hi, p.v + p.x), inn = [];
  for (let i = startOf(p.v); i <= e && T[i];) { const j = next(i); inn.push({ s: i, e: j - 1, k: 'in' }); i = j; }
  const box = el('div', 'std-ptx std-ext');
  if (!inn.length) { box.textContent = 'No se pudo cargar el texto.'; return box; }
  if (!S.o) {                                                                      /* solo el texto de la cita */
    const cb = el('button', 'std-ctxb'); cb.type = 'button'; cb.title = 'Ver los versículos de antes y de después'; cb.setAttribute('aria-label', 'Contexto: versículos de antes y de después');
    cb.innerHTML = STX_CTX; cb.append(el('span', null, 'Contexto'));
    box.append(cb, stTextNodes(p.v, p.x, 40)); return box;
  }
  const pre = []; let q = inn[0].s - 1;
  for (let n = 0; n < S.b && q >= lo; n++) { const s0 = startOf(q); if (!T[s0]) { q = lo - 1; break; } pre.unshift({ s: s0, e: q, k: 'pre' }); q = s0 - 1; }
  const moreB = q >= lo && !!T[startOf(q)];
  const post = []; let r = inn[inn.length - 1].e + 1;
  for (let n = 0; n < S.a && r <= hi && T[r]; n++) { const j = next(r); post.push({ s: r, e: j - 1, k: 'post' }); r = j; }
  const moreA = r <= hi && !!T[r];
  if (!S.sel) S.sel = new Set(inn.map((x) => x.s));
  S.rowE = new Map([...pre, ...inn, ...post].map((x) => [x.s, x.e]));
  const nin = inn.length, hide = nin > STX_MID && !S.m;
  const ok = () => { const b = el('button', 'std-ctxok'); b.type = 'button'; b.innerHTML = OK_SVG; b.append(el('span', null, 'Listo')); b.setAttribute('aria-label', 'Listo: guardar los versículos marcados'); return b; };
  const hd = el('div', 'std-xh'); hd.append(el('span', null, 'Marca los versículos que quieras en la cita.'), ok()); box.append(hd);
  const more = (d, up) => {
    const b = el('button', 'std-vm std-vmore'); b.type = 'button'; b.dataset.d = d;
    b.setAttribute('aria-label', 'Ver más versículos ' + (up ? 'antes' : 'después'));
    b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="' + (up ? 'M6 15l6-6 6 6' : 'M6 9l6 6 6-6') + '"/></svg>';
    b.append(el('span', null, 'Ver más')); return b;
  };
  let pc = verseChap[p.v];
  const row = (rw) => {
    const on = S.sel.has(rw.s), d = el('label', 'std-vr ' + (on ? 'std-vi' : 'std-vg')), t = el('span', 'std-vt'), c = el('input', 'std-vck');
    t.append(el('span', 'std-vn', rowLabel(rw.s, rw.e, pc)), wjNodes(mainVer(), rw.s, [T[rw.s]])); pc = verseChap[rw.e];
    c.type = 'checkbox'; c.checked = on; c.dataset.s = String(rw.s); c.setAttribute('aria-label', refText(rw.s, rw.e - rw.s));
    d.append(t, c); return d;
  };
  if (moreB) box.append(more('b', true));
  for (const rw of pre) box.append(row(rw));
  inn.forEach((rw, i) => {
    if (hide && i >= 3 && i < nin - 3) {
      if (i === 3) { const m = el('button', 'std-vm std-vmid', 'Mostrar los ' + (nin - 6) + ' del medio'); m.type = 'button'; box.append(m); }
      return;
    }
    box.append(row(rw));
  });
  for (const rw of post) box.append(row(rw));
  if (moreA) box.append(more('a', false));
  const ft = el('div', 'std-xh std-xf'); ft.append(ok()); box.append(ft);
  return box;
}
/* «Listo»: las filas marcadas pasan a ser la cita. Si quedan huecos entre ellas, cada tramo seguido es una cita del mismo título */
function stCtxApply(p, closeTx) {
  const S = stExt.get(p), k = stCur ? stCur.it.indexOf(p) : -1, dl = $('stDlg'); if (!S || !S.sel || k < 0) return false;
  const ec = $('stEdOl').querySelector('.std-ec[data-k="' + k + '"]'), msg = (t) => { const m = ec && ec.querySelector('.std-cmsg'); if (m) m.textContent = t; };
  const rs = [...S.sel].filter((a) => S.rowE.has(a)).sort((a, b) => a - b), out = [];
  for (const a of rs) { const z = S.rowE.get(a), l = out[out.length - 1]; if (l && l.z + 1 === a) l.z = z; else out.push({ v: a, z }); }
  if (!out.length) return false;
  const it = stCur.it; let k0 = k, k1 = k + 1; while (k0 > 0 && it[k0].g) k0--; while (k1 < it.length && it[k1].g) k1++;
  const rest = out.slice(1).filter((r) => !it.slice(k0, k1).some((q) => q !== p && q.v === r.v && q.x === r.z - r.v));
  if (it.length + rest.length > ST_MAXP) { msg('Son demasiados pasajes en el estudio.'); return false; }
  const top0 = ec ? ec.getBoundingClientRect().top : 0;
  const was = stOpenTx.has(p.v + ':' + p.x), err = stSetCit(p, out[0].v, out[0].z - out[0].v);
  if (err) { msg(err); return false; }
  rest.forEach((r, i) => { it.splice(k + 1 + i, 0, { v: r.v, x: r.z - r.v, n: '', q: '', g: 1 }); if (was && !closeTx) stOpenTx.add(r.v + ':' + (r.z - r.v)); });
  stTouch(stCur); stExt.delete(p);
  if (closeTx) stOpenTx.delete(p.v + ':' + p.x);
  stUndo = null; stEditCit = null; stRenderEdit();
  const ec2 = $('stEdOl').querySelector('.std-ec[data-k="' + k + '"]');
  if (ec2) { dl.scrollTop += ec2.getBoundingClientRect().top - top0; if (rest.length) { const m = ec2.querySelector('.std-cmsg'); if (m) m.textContent = 'Quedaron ' + (rest.length + 1) + ' citas en este título, porque faltan versículos entre las marcadas.'; } }
  savedFlash(dl); return true;
}
/* «Otra cita en este título»: el cuadro (con el libro a la izquierda) y su aviso */
function stMoreForm() {
  const f = el('form', 'std-add std-addg'), inp = el('input', 'std-gin'), m = el('p', 'std-msg std-gmsg');
  f.autocomplete = 'off'; inp.placeholder = 'Otra cita: Juan 14:1-3'; inp.spellcheck = false; inp.enterKeyHint = 'done';
  inp.setAttribute('aria-label', 'Otra cita en este título (por ejemplo, Juan 14:1-3)'); m.setAttribute('role', 'status');
  f.append(inp); bkField(inp, { chap: true }); bkSearch(inp);
  const cl = el('label', 'std-gctx'), ck = el('input'); ck.type = 'checkbox'; ck.className = 'std-gck'; cl.append(ck, el('span', null, 'Con versículos de contexto (antes y después)'));
  f.append(cl);                                          /* marcada, la cita nueva se agrega con su contexto abierto para elegir los versículos */
  return [f, m];
}
function stAddTo(x, k0, items) {                         /* después de la última cita de ese título; devuelve las que se agregaron */
  let k1 = k0 + 1; while (k1 < x.it.length && x.it[k1].g) k1++;
  const out = [];
  for (const q of items) {
    if (x.it.length >= ST_MAXP) break;
    if (x.it.slice(k0, k1).some((p) => p.v === q.v && p.x === q.x)) continue;
    const p = { v: q.v, x: q.x, n: '', q: '', g: 1 }; x.it.splice(k1++, 0, p); out.push(p);
  }
  if (out.length) stTouch(x);
  return out;
}
function stAddItems(x, items) {                         /* sin repetir; devuelve cuántos se agregaron */
  let n = 0;
  for (const q of items) {
    if (x.it.length >= ST_MAXP) break;
    if (x.it.some((p) => p.v === q.v && p.x === q.x)) continue;
    x.it.push({ v: q.v, x: q.x, n: '', q: '' }); n++;
  }
  if (n) stTouch(x);
  return n;
}
function stNew(items) {
  hintDone('st');
  const x = { id: stNewId(), t: Date.now(), ti: '', de: '', it: [] };
  for (const q of items || []) if (!x.it.some((p) => p.v === q.v && p.x === q.x)) x.it.push({ v: q.v, x: q.x, n: '', q: '' });
  stLoad().unshift(x); stStore();
  stOpen(x, true);
}
function stEditFocus(k, q) {                            /* editar, con el cursor en esa nota (o en la descripción, k < 0; q: en el título del grupo que empieza en k) */
  if (!stEditing && $('stDlg').open) stBack = { top: $('stDlg').scrollTop };
  stEditing = true; stUndo = null; $('stAddMsg').textContent = ''; stRender();
  requestAnimationFrame(() => {
    const f = k < 0 ? $('stDeIn') : q ? $('stEdOl').querySelector('.std-qin[data-k="' + k + '"]') : $('stEdOl').querySelectorAll('.std-nin')[k];
    if (!f) return;
    try { f.focus({ preventScroll: true }); } catch (_) { f.focus(); }
    try { f.scrollIntoView({ block: 'center' }); f.setSelectionRange(f.value.length, f.value.length); } catch (_) { /* sin desplazar */ }
  });
}
function stDelReset() { clearTimeout(stDelT); if (TS.b === $('stDel')) trashReset(); }
/* ---- recorrer el estudio ---- */
function stGo(x, k) {
  const p = x && x.it[k];
  if (!p || !ready) return;
  stCtx = x.id;
  stDlgHide($('stDlg')); stDlgHide($('stList'));
  goTo(stLabel(p.v, p.x));
  stBarSync();
}
function stReadAll(x) {
  if (!x || !x.it.length || !ready) return;
  stCtx = x.id;
  stDlgHide($('stDlg')); stDlgHide($('stList'));
  goTo(x.it.map((p) => stLabel(p.v, p.x)).join('; '));
  stBarSync();
}
function stBarSync() {
  const bar = $('stBar'), x = stCtx ? stGet(stCtx) : null, bl = pas.blocks;
  let k = -2;
  if (x && x.it.length && bl.length && pas.search == null && !pas.word) {
    if (bl.length === 1) k = x.it.findIndex((p) => p.v === bl[0].v0 && p.v + p.x === bl[0].v1);
    if (k < 0) k = bl.length === x.it.length && bl.every((b, i) => b.v0 === x.it[i].v && b.v1 === x.it[i].v + x.it[i].x) ? -1 : -2;
  }
  if (k === -2) { bar.hidden = true; return; }
  const n = x.it.length;
  $('stBarName').textContent = stTitle(x);
  const G = stGroups(x.it), gi = k >= 0 ? G.findIndex(([a, z]) => k >= a && k < z) : -1;
  $('stBarPos').textContent = k < 0 ? 'Todos: ' + plural(n, 'pasaje', 'pasajes')
    : G.length === n ? 'Pasaje ' + (k + 1) + ' de ' + n                       /* cada pasaje con su título: como antes */
    : 'Título ' + (gi + 1) + ' de ' + G.length + (G[gi][1] - G[gi][0] > 1 ? ', cita ' + (k - G[gi][0] + 1) + ' de ' + (G[gi][1] - G[gi][0]) : '');
  $('stBarT').setAttribute('aria-label', 'Ver el estudio «' + stTitle(x) + '»' + (k >= 0 ? ': pasaje ' + (k + 1) + ' de ' + n : ''));
  $('stBarPrev').hidden = $('stBarNext').hidden = k < 0 || n < 2;
  $('stBarPrev').disabled = k <= 0; $('stBarNext').disabled = k < 0 || k >= n - 1;
  bar.dataset.k = String(k); bar.hidden = false;
}
/* ---- agregar el pasaje que se ve, o un versículo ---- */
function stPick(items, label) {
  if (!items.length) return;
  if (!stLoad().length) { if ($('rdSheet').open) rdSheetClose(); stNew(items); return; }   /* sin estudios: uno nuevo, ya con el pasaje */
  stPickItems = items;
  $('stPWhat').textContent = '¿A qué estudio quieres agregar ' + label + '?';
  const ul = $('stPUl'); ul.textContent = '';
  for (const x of stLoad().slice().sort((a, b) => b.t - a.t)) {
    const li = el('li'), b = el('button', 'stl-it'); b.type = 'button'; b.dataset.id = x.id;
    const has = items.every((q) => x.it.some((p) => p.v === q.v && p.x === q.x));
    b.append(el('span', 'stl-t', stTitle(x)), el('span', 'stl-m', plural(x.it.length, 'pasaje', 'pasajes') + (has ? ' · ya lo tiene' : '')));
    li.append(b); ul.append(li);
  }
  stDlgShow($('stPick'));
}
function stPickDone(id) {
  const x = stGet(id); if (!x || !stPickItems) return;
  const n = stAddItems(x, stPickItems);
  stFlush();
  stDlgHide($('stPick'));
  const msg = n ? 'Se agregó a «' + stTitle(x) + '».' : 'Ya estaba en «' + stTitle(x) + '».';
  if ($('rdSheet').open) { $('rdsNoteSt').textContent = msg; mkInSync(mkCur); } else toast(msg);   /* en la hoja, el aviso va en ella */
}
/* ---- compartir y copiar ---- */
function stShareText(x, link) {
  const out = [stTitle(x)];
  if (x.de.trim()) out.push(x.de.trim());
  out.push('');
  stGroups(x.it).forEach(([k0, k1], gi) => {
    const q = (x.it[k0].q || '').trim(), many = k1 - k0 > 1;
    if (many && q) out.push((gi + 1) + '. ' + q + ':');
    for (let k = k0; k < k1; k++) {
      const p = x.it[k], pre = k === k0 && !(many && q) ? (gi + 1) + '. ' : '   ';
      out.push(pre + stLabel(p.v, p.x) + (!many && q ? ' · ' + q : '') + (p.n.trim() ? ' — ' + p.n.trim() : ''));
    }
  });
  out.push('', 'Ábrelo en Conexiones de la Biblia:', link || stLink(x));
  return out.join('\n');
}
function stMenu(open, first) {
  const m = $('stMenu'), b = $('stMenuBtn');
  m.hidden = !open; b.setAttribute('aria-expanded', String(!!open));
  if (open && first) { const f = m.querySelector('button:not(:disabled):not([hidden])'); if (f) f.focus(); }
}
async function stShare(x0, msg) {                     /* el que se ve; o, desde la lista, ese (y el aviso, en la lista) */
  const x = x0 && x0.it ? x0 : stCur; if (!x || !x.it.length) return;
  if (x === stCur && $('stDlg').open) stFlush();
  const id = await linkShort('e', stHash(x).slice(9), 1500);   /* con la sesión iniciada, el enlace corto */
  const text = stShareText(x, id ? SITE + '#e=' + id : ''), data = { title: stTitle(x) + ' · Conexiones de la Biblia', text };
  let can = false;
  try { can = !!navigator.share && (!navigator.canShare || navigator.canShare(data)); } catch (_) { can = false; }
  if (can) {
    try { await navigator.share(data); return; }        /* en el mismo toque, sin esperar antes */
    catch (e) { if (e && e.name === 'AbortError') return; }
  }
  const ok = await copyText(text);
  (msg && msg.nodeType ? msg : $('stSt')).textContent = ok ? 'Se copió el mensaje con el enlace: pégalo donde quieras compartirlo.' : 'No se pudo compartir.';
}
async function stCopy() {
  const x = stCur; if (!x || !x.it.length) return;
  if (vstate !== 'ready') { $('stSt').textContent = 'Espera: el texto aún se está cargando.'; return; }
  const out = [stTitle(x)];
  if (x.de.trim()) out.push(x.de.trim());
  stGroups(x.it).forEach(([k0, k1], gi) => {
    const q = (x.it[k0].q || '').trim(), many = k1 - k0 > 1;
    if (many && q) out.push('', (gi + 1) + '. ' + q.toUpperCase());
    for (let k = k0; k < k1; k++) {
      const p = x.it[k];
      out.push('', (k === k0 && !(many && q) ? (gi + 1) + '. ' : '') + stLabel(p.v, p.x) + ' (' + verShort() + ')' + (!many && q ? ' · ' + q : ''));
      const t = stTextPlain(p.v, p.x, 80); if (t) out.push(t);
      if (p.n.trim()) out.push('Nota: ' + p.n.trim());
    }
  });
  out.push('', stLink(x));
  const ok = await copyText(out.join('\n'));
  $('stSt').textContent = ok ? 'Se copió el estudio con el texto de cada pasaje.' : 'No se pudo copiar el texto.';
}
/* ---- abrir un enlace #estudio=… ---- */
function stUnhash() { if (/^#(estudio|e)=/.test(location.hash)) setHash(curHash() || location.pathname + location.search, false); }
function stFromHash(raw) {                              /* raw: lo que va después de «#estudio=» (de un enlace corto) */
  const x = stDecode(raw != null ? raw : location.hash.slice(9));
  if (!x) { stUnhash(); toast('No se pudo abrir el estudio: el enlace está incompleto.'); return; }
  const list = stLoad(), cur = list.find((y) => y.id === x.id);
  let show = cur, msg = '';
  if (!cur) { x.rec = 1; list.unshift(x); stStore(); show = x; msg = 'Te compartieron este estudio y se guardó en «Mis estudios».'; }
  else if (x.t > cur.t) {                               /* el enlace trae una versión más nueva */
    const rec = cur.rec; Object.assign(cur, x); if (rec) cur.rec = 1; else delete cur.rec;
    stStore(); msg = 'Se actualizó con la versión del enlace.';
  }
  stOpen(show, false, msg);
}
function wireSt() {
  const dl = $('stDlg'), li = $('stList'), pk = $('stPick');
  $('lsStAdd').addEventListener('click', () => { if (pas.blocks.length && pas.search == null && !pas.word) stPick(pas.blocks.map((b) => ({ v: b.v0, x: b.v1 - b.v0 })), pas.text); });
  $('rdsStAdd').addEventListener('click', () => { if (!rdsCur) return; const v = rdsCur.v, w = Math.max(0, (rdsCur.e || v) - v); stPick([{ v, x: w }], refText(v, w)); });
  for (const [d, x] of [[li, 'stLX'], [dl, 'stX'], [pk, 'stPX']]) {
    $(x).addEventListener('click', () => { if (d === dl && stBack && stEditing) stGoBack(); else stDlgHide(d); });
    d.addEventListener('click', (e) => { if (e.target === d) stDlgHide(d); });     /* clic en el fondo */
  }
  $('stLNew').addEventListener('click', () => stNew());
  const lpm = $('stLPM'), lpb = $('stLPlus');             /* el +: Estudio nuevo, o pegar un bosquejo */
  const lpmShut = () => { lpm.hidden = true; lpb.setAttribute('aria-expanded', 'false'); };
  lpb.addEventListener('click', (e) => { e.stopPropagation(); const on = lpm.hidden; lpm.hidden = !on; lpb.setAttribute('aria-expanded', String(on)); if (on) lpm.querySelector('button').focus(); });
  lpm.addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('button[data-k]'); if (!b) return;
    lpmShut();
    if (b.dataset.k === 'p') pgOpen('t'); else stNew();
  });
  lpm.addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.stopPropagation(); lpmShut(); lpb.focus(); } });
  document.addEventListener('click', (e) => { if (!lpm.hidden && !lpm.contains(e.target) && e.target !== lpb) lpmShut(); });
  MENUS.push(['stLPM', lpmShut]);
  $('stUl').addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('.stl-it'); if (b) { const x = stGet(b.dataset.id); if (x) stOpen(x, false); }
  });
  $('stPUl').addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('.stl-it'); if (b) stPickDone(b.dataset.id); });
  $('stPNew').addEventListener('click', () => { const it = stPickItems; stDlgHide(pk); if ($('rdSheet').open) rdSheetClose(); stNew(it); });
  /* ver */
  if (window.ResizeObserver) new ResizeObserver(() => stVcSync()).observe($('stOl'));   /* al abrir, girar la pantalla o cambiar la letra */
  $('stOl').addEventListener('click', (e) => {
    const vc = e.target.closest && e.target.closest('.std-vc');
    if (vc) { stVcToggle(vc); return; }
    if (e.target.closest && e.target.closest('.std-nt, .std-th')) return;   /* título y nota: con pulsación larga (holdInit) */
    const tx = e.target.closest && e.target.closest('.std-tx');
    if (tx) {                                            /* tocar el texto: como «Ver completo» o «Ver menos» (si no se está seleccionando) */
      const b = tx.parentNode.querySelector('.std-vc'), sel = String(window.getSelection ? getSelection() : '');
      if (b && !b.hidden && !sel) { stVcToggle(b); return; }   /* (el botón ya no se ve: se abre y se cierra tocando el texto; sigue ahí para teclado y lectores de pantalla) */
    }
    const a = e.target.closest && e.target.closest('.std-ref'); if (!a || !stCur) return;
    if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;   /* con Ctrl o Cmd, en otra pestaña */
    e.preventDefault(); stGo(stCur, +a.dataset.k);
  });
  $('stShare').addEventListener('click', stShare);
  const smb = $('stMenuBtn'), sm = $('stMenu');          /* ⋮: Compartir, Proyectar, Copiar el texto y Editar */
  smb.addEventListener('click', (e) => stMenu(sm.hidden, e.detail === 0));   /* con el teclado entra a la primera opción */
  sm.addEventListener('click', (e) => { const b = e.target.closest('button'); if (b && !b.disabled) stMenu(false); });
  ttsMenuKeys(sm, () => stMenu(false), smb);
  MENUS.push(['stMenu', () => stMenu(false)]);
  dl.addEventListener('cancel', (e) => { if (!sm.hidden) { e.preventDefault(); stMenu(false); smb.focus({ preventScroll: true }); } else if (stBack && stEditing) { e.preventDefault(); stGoBack(); } });
  dl.addEventListener('close', () => { stMenu(false); stDlgHide($('stTx')); });
  $('stCopy').addEventListener('click', stCopy);
  $('stRead').addEventListener('click', () => stReadAll(stCur));
  $('stEdit').addEventListener('click', () => { if (!stEditing) stBack = { top: dl.scrollTop }; stEditing = true; stUndo = null; stEditCit = null; $('stAddMsg').textContent = ''; stRender(); dl.scrollTop = 0; });
  /* editar */
  $('stTi').addEventListener('input', () => { if (!stCur) return; stCur.ti = $('stTi').value.slice(0, 120); stTouch(stCur); });
  $('stDeIn').addEventListener('input', () => { if (!stCur) return; stCur.de = $('stDeIn').value.slice(0, ST_MAXN); stTouch(stCur); stGrow($('stDeIn')); });
  {                                                      /* se guarda solo: «Guardado» al dejar de escribir */
    let t = 0;
    $('stEditBox').addEventListener('input', (e) => { if (e.target.id === 'stAddIn' || e.target.classList.contains('std-gin') || e.target.classList.contains('std-cin') || !stCur) return; clearTimeout(t); t = setTimeout(() => { if (dl.open && stEditing) savedFlash(dl); }, 700); });
  }
  $('stEdOl').addEventListener('keydown', (e) => { if (e.key === 'Enter' && e.target.classList && e.target.classList.contains('std-qin')) { e.preventDefault(); const t = e.target.closest('li').querySelector('.std-nin'); if (t) t.focus(); } });
  $('stEdOl').addEventListener('click', (e) => {
    const t = e.target; if (!stCur || !t.closest) return;
    const cx = t.closest('.std-cx'); if (cx) { stTxToggle(cx); return; }          /* el ⌄: el texto de la cita */
    const cl = t.closest('.std-cl');
    if (cl) {                                                                      /* la cita: su texto, debajo (mantenerla presionada: cambiarla) */
      const cx = cl.parentElement.querySelector('.std-cx'); if (!cx) return;
      stTxToggle(cx); cl.setAttribute('aria-expanded', cx.getAttribute('aria-expanded') || 'false');
      setTimeout(() => { if (cl.isConnected) hintShow('stcit', cl, 'Mantén presionada la cita para cambiarla'); }, 900);
      return;
    }
    const ec = t.closest('.std-ec'), p = ec && stCur.it[+ec.dataset.k]; if (!p) return;
    const mo = t.closest('.std-vmore'), mi = t.closest('.std-vmid'), ex = ec.querySelector('.std-ext');
    if (t.closest('.std-ctxb') && ex) {                                            /* «Contexto»: salen los versículos de antes y de después */
      const S = stExt.get(p); if (!S) return;
      S.o = true; S.sel = null; ex.replaceWith(stExtNode(p));
      const f = ec.querySelector('.std-ctxok'); if (f) { try { f.focus({ preventScroll: true }); } catch (_) { /* sin foco */ } }
      return;
    }
    if (t.closest('.std-ctxok')) { stCtxApply(p); return; }                        /* «Listo»: guarda los marcados y vuelve al texto */
    if ((mo || mi) && ex) {                                                        /* «Ver más» y «Mostrar los del medio»: lo que se lee no se mueve */
      const S = stExt.get(p); if (!S) return;
      const a0 = ex.querySelector('.std-vck'), s0 = a0 && a0.dataset.s, y0 = a0 ? a0.getBoundingClientRect().top : 0;
      if (mo) S[mo.dataset.d] += STX_MORE; else S.m = true;
      const nn = stExtNode(p); ex.replaceWith(nn);
      const a1 = s0 && nn.querySelector('.std-vck[data-s="' + s0 + '"]'); if (a1) dl.scrollTop += a1.getBoundingClientRect().top - y0;
      const f = mo ? nn.querySelector('.std-vmore[data-d="' + mo.dataset.d + '"]') : nn.querySelector('.std-vck'); if (f) { try { f.focus({ preventScroll: true }); } catch (_) { /* sin foco */ } }
    }
  });
  $('stEdOl').addEventListener('change', (e) => {          /* una casilla: marca o desmarca sin tocar el resto (la pantalla no se mueve) */
    const c = e.target; if (!stCur || !c.classList || !c.classList.contains('std-vck')) return;
    const ec = c.closest('.std-ec'), p = ec && stCur.it[+ec.dataset.k], S = p && stExt.get(p), a = +c.dataset.s; if (!S || !S.sel) return;
    const m = ec.querySelector('.std-cmsg'); if (m) m.textContent = '';
    if (c.checked) S.sel.add(a);
    else if (S.sel.size <= 1) { c.checked = true; if (m) m.textContent = 'Deja al menos un versículo marcado.'; return; }
    else S.sel.delete(a);
    const r = c.closest('.std-vr'); r.classList.toggle('std-vi', c.checked); r.classList.toggle('std-vg', !c.checked);
  });
  $('stEdOl').addEventListener('keydown', (e) => {       /* Esc en el cuadro de la cita: solo lo cierra */
    if (e.key !== 'Escape' || !e.target.classList || !e.target.classList.contains('std-cin')) return;
    e.preventDefault(); e.stopPropagation();
    const k = stCur ? stCur.it.indexOf(stEditCit) : -1; stEditCit = null; stRenderEdit();
    const nb = $('stEdOl').querySelector('.std-cl[data-k="' + k + '"]'); if (nb) nb.focus();
  });
  $('stEdOl').addEventListener('submit', (e) => {        /* ✓ o Intro en el cuadro de la cita */
    const f = e.target.closest && e.target.closest('.std-addc'); if (!f || !stCur) return;
    e.preventDefault();
    const k = +f.dataset.k, p = stCur.it[k], inp = f.querySelector('.std-cin'), m = f.closest('.std-ec').querySelector('.std-cmsg'), t = inp.value.trim();
    if (!p) return;
    const close = () => { stEditCit = null; const st0 = dl.scrollTop; stRenderEdit(); dl.scrollTop = st0; const nb = $('stEdOl').querySelector('.std-cl[data-k="' + k + '"]'); if (nb) { try { nb.focus({ preventScroll: true }); } catch (_) { /* sin foco */ } } };
    m.textContent = '';
    if (!t) { close(); return; }                                                   /* vacío: queda como estaba */
    const r = parsePassages(t);
    if (r.errors.length || !r.blocks.length) { m.textContent = r.errors.join(' ') || 'Escribe una cita; por ejemplo, «Juan 14:1-3».'; return; }
    if (r.blocks.length > 1) { m.textContent = 'Escribe una sola cita. Para agregar otra, usa «Otra cita en este título».'; return; }
    const b = r.blocks[0], v = b.v0, x = b.v1 - b.v0;
    if (v === p.v && x === p.x) { close(); return; }
    if (stCitChange(p, v, x)) { const nb = $('stEdOl').querySelector('.std-cl[data-k="' + k + '"]'); if (nb) { try { nb.focus({ preventScroll: true }); } catch (_) { /* sin foco */ } } }
  });
  $('stEdOl').addEventListener('click', (e) => {         /* «Otra cita en este título»: abre o cierra su cuadro */
    const b = e.target.closest && e.target.closest('.std-more'); if (!b || b.disabled || !stCur) return;
    const hp = stCur.it[+b.dataset.k]; if (!hp) return;
    stMore = stMore === hp ? null : hp; stRenderEdit();
    const f = stMore && $('stEdOl').querySelector('.std-gin');
    if (f) { try { f.focus({ preventScroll: true }); f.closest('form').scrollIntoView({ block: 'nearest' }); } catch (_) { /* sin foco */ } }
    else { const nb = $('stEdOl').querySelector('.std-more[data-k="' + b.dataset.k + '"]'); if (nb) nb.focus(); }
  });
  $('stEdOl').addEventListener('keydown', (e) => {       /* Esc en ese cuadro: solo lo cierra */
    if (e.key !== 'Escape' || !e.target.classList || !e.target.classList.contains('std-gin')) return;
    e.preventDefault(); e.stopPropagation();
    const k = stMore && stCur ? stCur.it.indexOf(stMore) : -1; stMore = null; stRenderEdit();
    const nb = $('stEdOl').querySelector('.std-more[data-k="' + k + '"]'); if (nb) nb.focus();
  });
  $('stEdOl').addEventListener('submit', (e) => {
    const f = e.target.closest && e.target.closest('.std-addg'); if (!f || !stCur) return;
    e.preventDefault();
    const inp = f.querySelector('.std-gin'), m = f.nextElementSibling, t = inp.value.trim(), k0 = stCur.it.indexOf(stMore);
    if (!t || k0 < 0) return;
    const r = parsePassages(t);
    if (!r.blocks.length) { m.textContent = r.errors.join(' ') || 'Escribe un pasaje; por ejemplo, «Juan 14:1-3».'; m.classList.add('err'); return; }
    const add = stAddTo(stCur, k0, r.blocks.map((b) => ({ v: b.v0, x: b.v1 - b.v0 })));
    if (!add.length) { m.classList.add('err'); m.textContent = stCur.it.length >= ST_MAXP ? 'Un estudio puede tener hasta ' + ST_MAXP + ' pasajes.' : 'Ya está con este título.'; return; }
    const msg = $('stAddMsg'), withCtx = !!(f.querySelector('.std-gck') && f.querySelector('.std-gck').checked) && vstate === 'ready';
    stUndo = null; stMore = null;
    if (withCtx) for (const p of add) { stOpenTx.add(p.v + ':' + p.x); stExt.set(p, { b: 1, a: 1, m: false, o: true, sel: null, rowE: null }); }   /* el contexto abierto, para marcar los versículos */
    msg.classList.toggle('err', r.errors.length > 0);
    msg.textContent = 'Se agregó ' + add.map((p) => stLabel(p.v, p.x)).join('; ') + ' con este título.' + (r.errors.length ? ' ' + r.errors.join(' ') : '');
    stRenderEdit();
    const ta = withCtx ? $('stEdOl').querySelector('.std-ctxok') : $('stEdOl').querySelector('.std-nin[data-k="' + stCur.it.indexOf(add[0]) + '"]');   /* a elegir el contexto, o a escribir su nota */
    if (ta) { try { ta.focus({ preventScroll: true }); ta.scrollIntoView({ block: 'center' }); } catch (_) { /* sin foco */ } }
  });
  window.addEventListener('resize', () => { if ($('stDlg').open && stEditing) for (const c of $('stEdOl').querySelectorAll('.std-cn')) stCitFit(c); });
  if (window.ResizeObserver) {                            /* también si cambia el ancho de la lista (por ejemplo, al aparecer la barra de desplazamiento) */
    let w0 = 0;
    new ResizeObserver((es) => {
      const w = Math.round(es[0].contentRect.width); if (w === w0) return;
      const had = w0; w0 = w;
      if (had && w && $('stDlg').open && stEditing) for (const c of $('stEdOl').querySelectorAll('.std-cn')) stCitFit(c);
    }).observe($('stEdOl'));
  }
  const tx = $('stTx');                                  /* la hoja con el texto largo: «volver» y × cierran solo esta hoja; el estudio queda como estaba */
  for (const x of ['stTxBack', 'stTxX']) $(x).addEventListener('click', () => stDlgHide(tx));
  tx.addEventListener('click', (e) => { if (e.target === tx) stDlgHide(tx); });
  $('stEdOl').addEventListener('input', (e) => {
    const ta = e.target; if (!stCur || !ta.classList) return;
    const p = stCur.it[+ta.dataset.k]; if (!p) return;
    if (ta.classList.contains('std-qin')) { p.q = ta.value.replace(/\s+/g, ' ').slice(0, ST_MAXQ); stTouch(stCur); return; }   /* el título o la pregunta */
    if (!ta.classList.contains('std-nin')) return;
    p.n = ta.value.slice(0, ST_MAXN); stTouch(stCur); stGrow(ta);
  });
  stMoveAct = (a, k) => {                                /* Subir, Bajar o Quitar (del ⋮ de la cita o del título) */
    const msg = $('stAddMsg'), p = stCur && stCur.it[k];
    if (!p) return;
    const before = stCur.it.map((y) => [y, Object.assign({}, y)]);   /* para «Deshacer» (las notas que se escriban después se quedan) */
    const G = stGrp(stCur.it), gi = G.findIndex((g) => g.ps.includes(p)), g = G[gi], j = g.ps.indexOf(p), lab = stLabel(p.v, p.x);
    let sep = false, focus = p;
    if (a === 'rm') {
      g.ps.splice(j, 1); if (!g.ps.length) G.splice(gi, 1);
      focus = g.ps[Math.min(j, g.ps.length - 1)] || (G[Math.min(gi, G.length - 1)] || { ps: [] }).ps[0];
    } else if (a === 'gup' || a === 'gdn' || g.ps.length === 1) {   /* el título con sus citas (o la cita sola) */
      const t = gi + (a === 'up' || a === 'gup' ? -1 : 1); if (t < 0 || t >= G.length) return;
      [G[gi], G[t]] = [G[t], G[gi]];
    } else {                                             /* entre las citas del mismo título; desde la orilla, queda aparte */
      const t = j + (a === 'up' ? -1 : 1);
      if (t >= 0 && t < g.ps.length) [g.ps[j], g.ps[t]] = [g.ps[t], g.ps[j]];
      else { g.ps.splice(j, 1); G.splice(a === 'up' ? gi : gi + 1, 0, { q: '', ps: [p] }); sep = true; }
    }
    stCur.it = stFlat(G);
    msg.classList.remove('err'); msg.textContent = ''; stUndo = null;
    if (a === 'rm' || sep) {                             /* el aviso va en el lugar de la cita (no abajo): ver stGoneNode */
      stUndo = { its: before, rm: a === 'rm', msg: a === 'rm' ? 'Se quitó ' + lab + '.' : lab + ' quedó aparte, sin título.',
        at: a === 'rm' ? { gi, j, whole: !g.ps.length } : { it: p } };
    }
    const st0 = dl.scrollTop;
    stTouch(stCur); stRenderEdit(); dl.scrollTop = st0;
    const fk = focus ? stCur.it.indexOf(focus) : -1;
    const nb = fk < 0 ? null : $('stEdOl').querySelector('.std-mb[data-k="' + fk + '"]');
    const fo = nb || $('stUndo') || $('stAddIn');
    try { fo.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
  };
  $('stEdOl').addEventListener('click', (e) => {         /* «Deshacer», en el lugar de la cita */
    if (!e.target.closest || !e.target.closest('#stUndo') || !stCur) return;
    if (!stUndo) { stGoneClear(null); return; }
    stCur.it = stUndo.its.map(([o, old]) => { const n = o.n; Object.assign(o, old); o.n = n; if (!old.g) delete o.g; return o; }); stUndo = null;
    const st0 = dl.scrollTop; stTouch(stCur); stRenderEdit(); dl.scrollTop = st0;
  });
  document.addEventListener('click', (e) => { if ($('stGone') && !(e.target.closest && e.target.closest('#stUndo'))) stGoneClear(e.target); }, true);   /* la siguiente acción lo quita */
  document.addEventListener('keydown', (e) => {
    if (!$('stGone') || /^(Tab|Shift|Control|Alt|Meta|CapsLock)$/.test(e.key)) return;
    const a = document.activeElement; if (a && a.closest && a.closest('#stUndo')) return;
    stGoneClear(a);
  }, true);
  bkField($('stAddIn'), { chap: true }); bkSearch($('stAddIn'));
  $('stAddF').addEventListener('submit', (e) => {
    e.preventDefault();
    const inp = $('stAddIn'), t = inp.value.trim(), msg = $('stAddMsg'); if (!t || !stCur) return;
    stUndo = null;
    const r = parsePassages(t);
    if (!r.blocks.length) { msg.textContent = r.errors.join(' ') || 'Escribe un pasaje; por ejemplo, «Juan 14:1-3».'; msg.classList.add('err'); return; }
    const before = stCur.it.length, n = stAddItems(stCur, r.blocks.map((b) => ({ v: b.v0, x: b.v1 - b.v0 })));
    const full = stCur.it.length >= ST_MAXP && n < r.blocks.length;
    msg.classList.toggle('err', !n || r.errors.length > 0);
    msg.textContent = (n ? 'Se agregó ' + stCur.it.slice(before).map((p) => stLabel(p.v, p.x)).join('; ') + '.' : full ? 'Un estudio puede tener hasta ' + ST_MAXP + ' pasajes.' : 'Ya estaba en el estudio.')
      + (r.errors.length ? ' ' + r.errors.join(' ') : '');
    if (n) { inp.value = ''; inp.dispatchEvent(new Event('input', { bubbles: true })); stRenderEdit(); }
  });
  $('stDone').addEventListener('click', () => { stBack = null; stFlush(); stEditing = false; stUndo = null; stEditCit = null; stDelReset(); $('stSt').textContent = ''; stRender(); dl.scrollTop = 0; });
  $('stDel').addEventListener('click', () => {
    const b = $('stDel'); if (!stCur) return;
    if (!trashSure(b, 'Eliminar')) return;               /* dos toques: el primero pregunta en el botón */
    const name = stTitle(stCur); stDelReset();
    clearTimeout(stSaveT); stSaveT = 0; stRemove(stCur.id); stCur = null; stDlgHide(dl);
    if (li.open) { stListRender(); $('stLSt').textContent = 'Se eliminó «' + name + '».'; } else toast('Se eliminó «' + name + '».');
  });
  dl.addEventListener('close', () => {
    stFlush();
    const x = stCur;
    if (x && stEmpty(x)) stRemove(x.id);                /* un estudio nuevo que quedó vacío no se guarda */
    stCur = null; stEditing = false; stUndo = null; stBack = null; stDelReset();
    stUnhash();
    if (li.open) stListRender();
  });
  /* la barra del estudio */
  $('stBarT').addEventListener('click', () => { const x = stGet(stCtx); if (x) stOpen(x, false); });
  $('stBarPrev').addEventListener('click', () => { const x = stGet(stCtx); if (x) stGo(x, +$('stBar').dataset.k - 1); });
  $('stBarNext').addEventListener('click', () => { const x = stGet(stCtx); if (x) stGo(x, +$('stBar').dataset.k + 1); });
  $('stBarX').addEventListener('click', () => { stCtx = ''; stBarSync(); });
  window.addEventListener('pagehide', stFlush);
  window.addEventListener('storage', (e) => { if (e.key === ST_KEY) { ST = null; stCover = null; mkPaintAll(); if (li.open) stListRender(); stBarSync(); } });   /* otra pestaña */
}

