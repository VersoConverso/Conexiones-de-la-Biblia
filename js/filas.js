'use strict';
/* ---------- el ⋮ de cada fila: Editar, Compartir y Borrar ----------
   Un solo menú, que se pone dentro de la ventana del botón (para quedar encima de ella) y fijo junto a él: abajo y a la
   derecha si cabe; si no, arriba. Borrar no borra todavía: abre la pregunta debajo de la fila. */
const ROW_DOTS = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle fill="currentColor" cx="12" cy="5.5" r="1.8"/><circle fill="currentColor" cx="12" cy="12" r="1.8"/><circle fill="currentColor" cx="12" cy="18.5" r="1.8"/></svg>';
const ROW_IC = {
  edit: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 20l4.2-1 10-10-3.2-3.2-10 10z"/><path d="M13.6 6.2l3.2 3.2"/></svg>',
  share: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="18" cy="5.5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="M8.2 10.8l7.6-4.1M8.2 13.2l7.6 4.1"/></svg>',
  del: TRASH_SVG
};
let rowMenuBtn = null, rowMenuT = 0;
function rowMenuClose(back) {
  const m = document.getElementById('rowMenu'); if (!m || m.hidden) return;
  m.hidden = true; m.textContent = '';
  if (rowMenuBtn) { rowMenuBtn.setAttribute('aria-expanded', 'false'); if (back) try { rowMenuBtn.focus({ preventScroll: true }); } catch (_) { /* sin foco */ } }
  rowMenuBtn = null;
}
function rowMenuBtnMake(label, items) {                  /* items: () => [[texto, ícono, función, borrar?, enlace?], …] */
  const b = el('button', 'row-mb'); b.type = 'button'; b.innerHTML = ROW_DOTS;
  b.setAttribute('aria-haspopup', 'menu'); b.setAttribute('aria-expanded', 'false');
  b.setAttribute('aria-label', 'Opciones de ' + label); b.title = 'Más opciones';
  b.addEventListener('click', (e) => { e.stopPropagation(); if (rowMenuBtn === b) { rowMenuClose(); return; } rowMenuOpen(b, items(), e.detail === 0); });
  return b;
}
function rowMenuOpen(b, items, kb) {
  rowMenuClose();
  let m = document.getElementById('rowMenu');
  if (!m) {
    m = el('div', 'menu-pop'); m.id = 'rowMenu'; m.setAttribute('role', 'menu'); m.hidden = true;
    m.addEventListener('keydown', (e) => {
      const bs = [...m.querySelectorAll('button')], i = bs.indexOf(document.activeElement);
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); bs[(i + (e.key === 'ArrowDown' ? 1 : bs.length - 1)) % bs.length].focus(); }
      else if (e.key === 'Tab') rowMenuClose();
    });
    window.addEventListener('keydown', (e) => {          /* Esc, con el menú abierto: cierra solo el menú (no la ventana) */
      if (e.key !== 'Escape' || m.hidden) return;
      e.preventDefault(); e.stopPropagation(); rowMenuClose(true);
    }, true);
    window.addEventListener('resize', () => rowMenuClose());
    document.addEventListener('scroll', () => { if (performance.now() - rowMenuT > 350) rowMenuClose(); }, true);   /* al desplazar la lista, se cierra (no se queda suelto); no por el desplazamiento que venía de antes */
    MENUS.push(['rowMenu', () => rowMenuClose()]);     /* tocar fuera lo cierra (y ese toque no hace nada más) */
  }
  (b.closest('dialog') || document.body).append(m);    /* dentro de la ventana, para quedar encima de ella */
  m.setAttribute('aria-label', b.getAttribute('aria-label'));
  for (const [t, ic, fn, del, hold] of items) {
    const it = el('button', del ? 'rm-del' : ''); it.type = 'button'; it.setAttribute('role', 'menuitem');
    if (hold) it.hold = holdLink(hold);                  /* Compartir: con pulsación larga, solo el enlace */
    it.innerHTML = ic; it.append(el('span', '', t));
    it.addEventListener('click', (e) => { e.stopPropagation(); rowMenuClose(); fn(); });
    m.append(it);
  }
  m.hidden = false; rowMenuBtn = b; rowMenuT = performance.now(); b.setAttribute('aria-expanded', 'true');
  const r = b.getBoundingClientRect(), mw = m.offsetWidth, mh = m.offsetHeight, vw = innerWidth, vh = (window.visualViewport ? visualViewport.height : innerHeight);
  const bar = document.getElementById('tabbar'), bt = bar && bar.getBoundingClientRect().top < vh && b.closest('dialog') && !b.closest('dialog').contains(bar) ? Math.min(vh, bar.getBoundingClientRect().top) : vh;
  const left = Math.max(8, Math.min(r.right - mw, vw - mw - 8));
  let top = r.bottom + 4;
  if (top + mh > bt - 8) top = Math.max(8, r.top - mh - 4);   /* no cabe abajo: arriba del botón */
  m.style.left = left + 'px'; m.style.top = top + 'px';
  if (kb) m.querySelector('button').focus();
}
/* Borrar: la pregunta, debajo de la fila (como al borrar un grupo) */
function rowAsk(li, q, yes, focusBack) {
  const ul = li.parentNode; if (!ul) return;
  for (const x of ul.querySelectorAll('.mzl-q.row-q')) { x.parentNode.classList.remove('mzl-ask'); x.remove(); }
  const box = el('div', 'mzl-q row-q'), bs = el('span', 'mzl-qb'), no = el('button', 'btn', 'Cancelar'), ok = el('button', 'btn mzl-yes', 'Borrar');
  no.type = ok.type = 'button'; box.setAttribute('role', 'alertdialog'); box.setAttribute('aria-label', q);
  bs.append(no, ok); box.append(el('span', 'mzl-qt', q), bs);
  const host = li;
  host.classList.add('mzl-ask'); host.append(box);
  no.addEventListener('click', () => { host.classList.remove('mzl-ask'); box.remove(); if (focusBack) focusBack(); });
  ok.addEventListener('click', () => { box.remove(); host.classList.remove('mzl-ask'); yes(); });
  box.addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); no.click(); } });
  try { ok.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
  box.scrollIntoView({ block: 'nearest' });
}
const holdLink = (fn) => Object.assign(async () => { hintDone('share'); const u = await fn(); const ok = await copyText(u); toast(ok ? 'Enlace copiado: pégalo donde quieras.' : 'No se pudo copiar el enlace.'); }, { link: true });
async function stLinkOf(x) {                          /* el enlace de un estudio (corto, si hay sesión) */
  if (!x || !x.it || !x.it.length) return SITE;
  const id = await linkShort('e', stHash(x).slice(9), 1500);
  return id ? SITE + '#e=' + id : SITE + stHash(x);
}
async function mzLinkOf(it) {                         /* el enlace de un versículo de memoria (corto, si hay sesión) */
  if (!it) return SITE;
  const h = mzHash(it), id = await linkShort('m', h.slice(11), 1500);
  return id ? SITE + '#m=' + id : SITE + h;
}
function holdInit() {
  const hit = (t) => {
    const se = t.closest && t.closest('#stOl .std-nt, #stOl .std-th, #stDe');   /* en el estudio: título, nota o descripción */
    if (se && stCur && !stEditing) return { fn: () => { hintDone('stedit'); stEditFocus(se.id === 'stDe' ? -1 : +se.dataset.k, se.classList.contains('std-th')); } };
    const hv = t.closest && t.closest('.lv-head .lv-vt, .lv-head .lv-vt2, .lv-pin .lv-pt, .lv-pin .lv-pt2');   /* Estudio: el texto del versículo */
    if (hv) { const g = hv.closest('.ls-grp[data-v]'); if (g) return { verse: true, fn: () => { hintDone('vlong'); mkSheetOpen(+g.dataset.v, false); } }; }
    const rv = t.closest && t.closest('.rd-v[data-v]');                      /* Lectura: el texto (su número, su nota y sus botones se tocan) */
    if (rv && !t.closest('.rd-n, .rd-cn, .rd-nt, .rd-st, .rd-ntp')) return { verse: true, fn: () => { hintDone('vlong'); rdSheetOpen(+rv.dataset.v, +rv.dataset.e, rv, false, { ctx: 'rd', mk: false }); } };
    const b = t.closest && t.closest('button');
    return b && b.hold ? { fn: b.hold } : null;
  };
  const setHold = (id, fn) => { const e = document.getElementById(id); if (e) e.hold = holdLink(fn); };
  setHold('lsShare', () => SITE + curHash() + (pas.word || pas.search != null ? '' : modeSfx()));
  setHold('rdsShare', () => (rdsCur ? SITE + hashFor(rdsCur.v, rdsCur.e - rdsCur.v) + modeSfx() : SITE));
  setHold('stShare', () => stLinkOf(stCur));
  setHold('mzShare', () => mzLinkOf(mz.it));
  const stop = () => { clearTimeout(holdT); holdT = 0; };
  document.addEventListener('pointerdown', (e) => {
    if (e.button > 0) return;
    stop(); holdDone = false; holdHit = hit(e.target); holdAt = [e.clientX, e.clientY];
    if (!holdHit) return;
    holdT = setTimeout(() => { holdT = 0; try { navigator.vibrate && navigator.vibrate(18); } catch (_) { /* sin vibración */ } try { holdHit.fn(); } finally { holdDone = true; } }, HOLD_MS);   /* (el clic que hace la acción, antes de marcar el toque como largo) */
  }, true);
  document.addEventListener('pointermove', (e) => {       /* si se mueve (o la página se desplaza), no es una pulsación */
    if (holdT && holdAt && Math.hypot(e.clientX - holdAt[0], e.clientY - holdAt[1]) > 10) stop();
  }, true);
  document.addEventListener('pointerup', stop, true);
  document.addEventListener('keydown', () => { holdDone = false; }, true);   /* (Enter en el cuadro de la cita: su envío no es el toque largo) */
  document.addEventListener('pointercancel', stop, true);
  document.addEventListener('click', (e) => {            /* un toque en Compartir: la pista de la pulsación larga */
    if (holdDone) return;
    const b = e.target.closest && e.target.closest('button'); if (!b || !b.hold || !b.hold.link) return;
    setTimeout(() => hintShow('share', b, 'Mantén presionado para copiar solo el enlace'), 1200);
  }, true);
  document.addEventListener('click', (e) => { if (holdDone) { holdDone = false; e.preventDefault(); e.stopPropagation(); } }, true);
  document.addEventListener('touchend', (e) => { if (holdDone && e.cancelable) e.preventDefault(); }, { capture: true, passive: false });   /* al soltar, nada debajo del dedo se toca (ni toma el foco) */
  document.addEventListener('contextmenu', (e) => {
    if (!holdT && !holdDone) { const h = hit(e.target); if (h && h.verse) { e.preventDefault(); h.fn(); return; } }   /* clic derecho: la hoja */
    if (holdHit || holdDone) e.preventDefault();
  }, true);   /* (el menú del toque largo, fuera) */
}
function wireTabs() {
  holdInit();
  const bar = $('tabbar'), root = document.documentElement;
  const tabH = () => root.style.setProperty('--tabh', bar.getBoundingClientRect().height + 'px');   /* con «Notas y marcadores» en dos líneas */
  if (window.ResizeObserver) new ResizeObserver(tabH).observe(bar);
  tabH();
  const mo = new MutationObserver(tabCur);
  for (const [id] of Object.values(TABS)) mo.observe($(id), { attributes: true, attributeFilter: ['open'] });
  for (const [k, [id]] of Object.entries(TABS)) {            /* la misma barra, dentro de cada ventana */
    const c = bar.cloneNode(true); c.removeAttribute('id'); c.classList.add('in-dlg');
    for (const b of c.querySelectorAll('.tab')) { if (b.dataset.tab === tabOf(k)) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current'); }
    $(id).append(c);
  }
  document.addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('.tab[data-tab]'); if (b) tabGo(b.dataset.tab); });
  document.addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('.lm-seg [data-lm]'); if (b && b.getAttribute('aria-selected') !== 'true') lmGo(b.dataset.lm); });
}
function mzListOpen() {
  const d = $('mzList'), m = $('mzMsg');
  m.textContent = ''; m.classList.remove('err'); mz.undo = null;
  mzListRender(); stDlgShow(d); d.scrollTop = 0;
  setTimeout(() => { const a = d.querySelector('.mzl-it'); if (a && d.open) hintShow('mz', a, 'Toca uno para practicarlo'); }, 500);
  const miss = mzLoad().filter((it) => !mzHas(it));
  if (miss.length) Promise.all(miss.map((it) => loadBooks(it.k, booksOf(it.v, it.v + it.x), true).catch(() => null))).then(() => { if (d.open) mzListRender(); });   /* el texto de cada uno: sus libros */
}
function mzItemLi(it, t) {                              /* un versículo de la lista, con su nota (si tiene) */
  const li = el('li'), b = el('button', 'stl-it mzl-it'), lab = mzLabel(it);
  b.type = 'button';
  const ti = el('span', 'stl-t'), sg = mzStage(it), dot = el('span', 'mz-dot mz-dot-' + sg);
  dot.title = MZ_ST[sg]; ti.append(dot, el('span', 'sr', MZ_ST[sg] + ': '), lab);   /* la etapa: un punto de color */
  if (it.nt) ti.append(' ', el('span', 'mzl-nt', it.nt));
  b.append(ti);
  const pv = mzPreview(it); if (pv) b.append(el('span', 'mzl-tx', pv));
  const dt = mzDueTxt(it, t), mt = [];
  if (it.k !== mainVer()) mt.push(mzVer(it));          /* la versión, solo si no es la de siempre */
  if (dt) mt.push(dt);
  if (mt.length) b.append(el('span', 'stl-m' + (mzDue(it, t) ? ' mzl-hoy' : ''), mt.join(' · ')));
  b.addEventListener('click', () => { if (li.classList.contains('sw-open')) { mzSwSet(li, 0); return; } mzOpen(it); });
  li.classList.add('mzl-sw');
  const del = el('button', 'mzl-del'); del.type = 'button'; del.innerHTML = TRASH_SVG; del.tabIndex = -1;
  del.setAttribute('aria-label', 'Quitar ' + lab); del.addEventListener('click', () => { if (trashSure(del, 'Quitar')) mzRemove(it); });
  li._swGone = () => mzRemove(it);
  li.append(del); mzSwWire(li);
  li.append(b, rowMenuBtnMake(lab, () => [           /* el ⋮: Editar, Compartir y Borrar */
    ['Editar', ROW_IC.edit, () => { mzOpen(it); mzFocus(false); }],   /* su configuración: grupo, nota y texto */
    ['Compartir', ROW_IC.share, () => mzShare(it), false, () => mzLinkOf(it)],
    ['Borrar', ROW_IC.del, () => rowAsk(li, '¿Quitar ' + lab + ' de tus versículos de memoria? Se pierde lo que llevas de él.', () => mzRemove(it), () => li.querySelector('.row-mb').focus()), true]
  ]));
  return li;
}
/* deslizar una fila a la izquierda: sale el cesto rojo (tocarlo la quita, con «Deshacer»); hasta el fondo, la quita ya */
const MZ_SWW = 84;
function mzSwSet(li, x, anim = true) {
  li.classList.toggle('sw-anim', anim); li.style.setProperty('--sx', x + 'px');
  li.classList.toggle('sw-open', x <= -MZ_SWW); li.classList.toggle('sw-on', x < 0);
  if (anim) setTimeout(() => { li.classList.remove('sw-anim'); if (!li.classList.contains('sw-open') && !li.classList.contains('sw-mv')) li.classList.remove('sw-on'); }, 220);
}
function mzSwWire(li) {
  let S = null;
  li.addEventListener('touchstart', (e) => {
    S = null; if (e.touches.length !== 1 || e.target.closest('.mzl-del, .row-mb, input, textarea, .mzgd-del')) return;
    for (const o of li.parentNode ? li.parentNode.querySelectorAll(':scope > .sw-open') : []) if (o !== li) mzSwSet(o, 0);
    const t = e.touches[0]; S = { x: t.clientX, y: t.clientY, b: li.classList.contains('sw-open') ? -MZ_SWW : 0, h: false, dx: 0 };
  }, { passive: true });
  li.addEventListener('touchmove', (e) => {
    if (!S) return;
    const t = e.touches[0], dx = t.clientX - S.x, dy = t.clientY - S.y;
    if (!S.h) {
      if (Math.abs(dy) > 12 && Math.abs(dy) >= Math.abs(dx)) { S = null; return; }
      if (Math.abs(dx) > 12 && Math.abs(dx) > 1.5 * Math.abs(dy)) { S.h = true; li.classList.add('sw-mv', 'sw-on'); } else return;
    }
    S.dx = dx; mzSwSet(li, Math.min(0, Math.max(-li.offsetWidth, S.b + dx)), false);
  }, { passive: true });
  const end = () => {
    const s = S; S = null; if (!s || !s.h) return;
    li.classList.remove('sw-mv');
    const x = s.b + s.dx;
    if (x < -li.offsetWidth * 0.6) { mzSwSet(li, -li.offsetWidth); setTimeout(() => li._swGone(), 180); return; }   /* hasta el fondo: se quita ya */
    mzSwSet(li, x < -MZ_SWW / 2 ? -MZ_SWW : 0);
    if (x < -MZ_SWW / 2) try { li.querySelector('.mzl-del').focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
  };
  li.addEventListener('touchend', end, { passive: true });
  li.addEventListener('touchcancel', () => { if (S && S.h) { S = null; li.classList.remove('sw-mv'); mzSwSet(li, 0); } }, { passive: true });
}
/* la lista: los grupos (cada uno se abre o se cierra) y los pasajes sin grupo, por lo último que se repasó, agregó o cambió */
/* vacío: «+ Nuevo pasaje a memorizar» en la página; con versículos o grupos: el + de arriba. Los dos abren el mismo menú. */
function mzPlusShow(n) {
  const w = $('mzPlusW'), nw = $('mzNewW'), pm = $('mzPM');
  if (w.hidden === !n && nw.hidden === !!n) return;
  if (!pm.hidden) { pm.hidden = true; $('mzPlus').setAttribute('aria-expanded', 'false'); $('mzNew').setAttribute('aria-expanded', 'false'); }
  w.hidden = !n; nw.hidden = !!n;
  (n ? w : nw).append(pm);                              /* el menú va junto al botón que se ve */
}
const mzTrig = () => ($('mzPlusW').hidden ? $('mzNew') : $('mzPlus'));   /* adonde vuelve el foco */
/* cuándo se repasó por última vez (0: nunca se calificó): el día del último intento (bien o mal) y, dentro del día, la hora */
function mzPr(it) {
  if (!(it.r >= 0 || it.f >= 0 || it.n > 0)) return 0;
  const d = Math.max(mzDayMs(it.r), mzDayMs(it.f));
  return Math.max(d, Math.min(it.u || 0, d + 864e5 - 1)) || 1;
}
function mzListRender() {
  const L = mzLoad(), t = mzToday(), ul = $('mzUl'), due = L.filter((it) => mzDue(it, t)).length, go = $('mzGo');
  go.hidden = !due; go.querySelector('span').textContent = 'Repasar ' + fmt(due); go.setAttribute('aria-label', 'Repasar los de hoy: ' + fmt(due));
  const fa = document.activeElement, fl = fa && ul.contains(fa) && fa.tagName === 'INPUT' ? fa.closest('li.mzg') : null;   /* lo que se escribe en un grupo no se pierde */
  const keep = fl ? { g: fl.dataset.g, c: fa.className, v: fa.value, a: fa.selectionStart, b: fa.selectionEnd } : null;
  ul.textContent = '';
  mzPlusShow(L.length);
  if (!L.length) { ul.append(el('li', 'stl-empty', 'Todavía no tienes versículos de memoria. Toca «Nuevo pasaje a memorizar», o toca un versículo y elige «Memorizar».')); return; }
  const shut = mzShutGet(), rows = [];   /* los grupos y los que no tienen grupo, juntos: primero los que ya tienen algún repaso (el más
                                           reciente arriba; un grupo, por el suyo); después, lo último que se agregó o cambió */
  for (const G of mzGroups(L)) rows.push({ p: Math.max(0, ...G.items.map(mzPr)), a: G.a, G, n: G.g });
  for (const it of L) if (!it.g) rows.push({ p: mzPr(it), a: mzAct(it), it, n: mzLabel(it) });
  rows.sort((p, q) => q.p - p.p || q.a - p.a || (p.it ? 1 : 0) - (q.it ? 1 : 0) || (p.it && q.it ? p.it.v - q.it.v || p.it.x - q.it.x : 0) || p.n.localeCompare(q.n, 'es'));   /* (empatados: los grupos primero) */
  for (const r of rows) {
    if (r.it) { ul.append(mzItemLi(r.it, t)); continue; }
    const G = r.G, sh = shut.has(G.g);
    ul.append(mzGHead(G, sh, t));
    if (!sh) for (const it of G.items.slice().sort((a, b) => mzPr(b) - mzPr(a))) { const li = mzItemLi(it, t); li.classList.add('mzl-ing'); ul.append(li); }
  }
  if (keep) {
    const li = [...ul.querySelectorAll('li.mzg')].find((x) => x.dataset.g === keep.g), i = li && li.querySelector('input.' + keep.c.split(' ')[0]);
    if (i) { i.value = keep.v; try { i.focus({ preventScroll: true }); i.setSelectionRange(keep.a, keep.b); } catch (_) { /* sin foco */ } }
  }
}
function mzRemove(it) {                                 /* quitarlo, con «Deshacer» */
  const L = mzLoad(), i = L.indexOf(it); if (i < 0) return;
  L.splice(i, 1); mzStore(); mz.undo = { it, i };
  const m = $('mzMsg'), u = el('button', 'linkbtn', 'Deshacer');
  m.classList.remove('err'); m.textContent = 'Se quitó ' + mzLabel(it) + '. '; u.type = 'button'; m.append(u);
  u.addEventListener('click', () => {
    const z = mz.undo; if (!z) return; mz.undo = null;
    if (!mzFind(z.it.v, z.it.x, z.it.k)) { const M = mzLoad(); M.splice(Math.min(z.i, M.length), 0, z.it); mzStore(); }
    m.textContent = 'Se volvió a poner ' + mzLabel(z.it) + '.';
    mzListRender();
  });
  mzListRender();
  try { u.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
}
