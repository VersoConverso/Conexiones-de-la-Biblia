'use strict';
/* ---- los grupos ---- */
function mzGroups(L = mzLoad()) {                       /* [{ g, items, t, a }]: el de actividad más reciente primero (a); dentro, en el orden en que entraron */
  const m = new Map();
  for (const it of L) {
    if (!it.g) continue;
    let G = m.get(it.g); if (!G) m.set(it.g, G = { g: it.g, items: [], t: Infinity, a: 0 });
    G.items.push(it); G.t = Math.min(G.t, it.gt || it.t || 0); G.a = Math.max(G.a, mzAct(it));
  }
  const gs = [...m.values()];
  for (const G of gs) G.items.sort((a, b) => (a.gt || a.t || 0) - (b.gt || b.t || 0) || a.v - b.v || a.x - b.x);
  return gs.sort((a, b) => b.a - a.a || a.g.localeCompare(b.g, 'es'));
}
function mzShutGet() {
  let a = []; try { a = JSON.parse(localStorage.getItem(MZ_SHUT) || '[]'); } catch (_) { a = []; }
  return new Set(Array.isArray(a) ? a.filter((x) => typeof x === 'string') : []);
}
function mzShutSet(g, on) {
  const s = mzShutGet(); if (s.has(g) === !!on) return;
  if (on) s.add(g); else s.delete(g);
  try { localStorage.setItem(MZ_SHUT, JSON.stringify([...s].slice(-200))); } catch (_) { /* sin memoria */ }
}
const MZ_GI = {
  chev: '<svg class="mzg-ch" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 5.5l6.5 6.5L9 18.5"/></svg>',
  share: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="18" cy="5.5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="M8.2 10.8l7.6-4.1M8.2 13.2l7.6 4.1"/></svg>',
  edit: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 20l4.2-1 10-10-3.2-3.2-10 10z"/><path d="M13.6 6.2l3.2 3.2"/></svg>'
};
function mzGHead(G, shut, t) {                          /* el renglón del grupo: abrirlo o cerrarlo, compartir y editar */
  const li = el('li', 'mzg'), h = el('div', 'mzg-h'), tb = el('button', 'mzg-t'), n = G.items.length, due = G.items.filter((it) => mzDue(it, t)).length;
  li.dataset.g = G.g;
  tb.type = 'button'; tb.setAttribute('aria-expanded', String(!shut)); tb.innerHTML = MZ_GI.chev;
  const tt = el('span', 'mzg-tt');
  tt.append(el('span', 'mzg-n', G.g), el('span', 'mzg-c' + (due ? ' hoy' : ''), plural(n, 'versículo', 'versículos') + (due ? ' · ' + fmt(due) + ' para hoy' : '')));
  tb.append(tt);
  tb.addEventListener('click', () => { mzShutSet(G.g, !shut); mzListRender(); mzGFocus(G.g, '.mzg-t'); });
  h.append(tb, rowMenuBtnMake('«' + G.g + '»', () => [   /* el ⋮: Editar, Compartir y Borrar */
    ['Editar', ROW_IC.edit, () => window.mzGEOpen && window.mzGEOpen(G.g)],
    ['Compartir', ROW_IC.share, () => mzGShare(G.g), false, () => mzGLink(G.g)],
    ['Borrar', ROW_IC.del, () => rowAsk(li, '¿Borrar «' + G.g + '» y ' + (n === 1 ? 'su versículo' : 'sus ' + n + ' versículos') + '? Se pierde lo que llevas de ' + (n === 1 ? 'él.' : 'cada uno.'), () => mzGDelete(G.g), () => li.querySelector('.row-mb').focus()), true]
  ]));
  li.append(h);
  return li;
}
function mzGFocus(g, sel) {
  const li = [...$('mzUl').querySelectorAll('li.mzg')].find((x) => x.dataset.g === g); if (!li) return;
  const f = li.querySelector(sel) || li.querySelector('.mzg-t');
  try { f.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
  const d = $('mzList'), r = li.getBoundingClientRect(), dr = d.getBoundingClientRect();
  if (r.top < dr.top + 70 || r.top > dr.bottom - 160) d.scrollTop += r.top - dr.top - 80;   /* que se vea el grupo */
}
function mzListMsg(t, err) { const m = $('mzMsg'); m.textContent = t || ''; m.classList.toggle('err', !!err); }
function mzUndoMsg(msg, fn) {                           /* el aviso, con «Deshacer» */
  const m = $('mzMsg'), u = el('button', 'linkbtn', 'Deshacer'), tok = {};
  m.classList.remove('err'); m.textContent = msg + ' '; u.type = 'button'; m.append(u);
  mz.undo = tok;
  u.addEventListener('click', () => { if (mz.undo !== tok) return; mz.undo = null; fn(); });
  try { u.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
}
function mzGUngroup(g) {                                /* los versículos se quedan, sin grupo */
  const was = mzLoad().filter((it) => it.g === g).map((it) => [it, it.gt]); if (!was.length) return;
  for (const [it] of was) { delete it.g; delete it.gt; }
  mzStore(); mzListRender();
  mzUndoMsg('Se desagrupó «' + g + '»: ' + (was.length === 1 ? 'su versículo sigue' : 'sus ' + was.length + ' versículos siguen') + ' en tu lista.', () => {
    for (const [it, gt] of was) if (mzLoad().includes(it) && !it.g) { it.g = g; it.gt = gt || Date.now(); }
    mzStore(); mzListRender(); mzListMsg('Se volvió a hacer el grupo «' + g + '».');
  });
}
function mzGDelete(g) {                                 /* el grupo y sus versículos, con «Deshacer» */
  const L = mzLoad(), gone = [];
  for (let i = L.length - 1; i >= 0; i--) if (L[i].g === g) gone.unshift([i, L.splice(i, 1)[0]]);
  if (!gone.length) return;
  mzStore(); mzListRender();
  mzUndoMsg('Se borró «' + g + '» (' + plural(gone.length, 'versículo', 'versículos') + ').', () => {
    const M = mzLoad();
    for (const [i, it] of gone) if (!mzFind(it.v, it.x, it.k) && M.length < MZ_MAXN) M.splice(Math.min(i, M.length), 0, it);
    mzStore(); mzListRender(); mzListMsg('Se volvió a poner «' + g + '».');
  });
}
function mzLoadMiss() {                                 /* el texto de los que se agregaron: sus libros */
  const li = $('mzList'), miss = mzLoad().filter((it) => !mzHas(it));
  if (miss.length) Promise.all(miss.map((it) => loadBooks(it.k, booksOf(it.v, it.v + it.x), true))).then(() => { if (li.open) mzListRender(); }, () => {});
}
/* lo escrito para agregar: «Juan 3:16 = Jóvenes; Salmos 23:1-3 = Adultos» (o uno por renglón) → [{ q, nt }]. Sin «=», el
   renglón entero es una búsqueda de pasajes, como siempre («Juan 3:16; 5:24») */
function mzEntries(text) {
  const out = [];
  for (const line of String(text || '').split(/\r?\n/)) {
    for (const p of line.includes('=') ? line.split(';') : [line]) {
      const i = p.indexOf('='), q = (i < 0 ? p : p.slice(0, i)).trim();
      if (q) out.push({ q, nt: i < 0 ? '' : mzTxt(p.slice(i + 1), MZ_NMAX) });
    }
  }
  return out;
}
function mzAddText(text, g) {                           /* agrega los pasajes (g: a ese grupo; los que ya estaban, pasan a él) */
  const k = mainVer(), added = [], items = [], had = [], moved = [], noted = [], long = [], errs = [], t0 = Date.now();
  let full = false, n = 0, seq = 0;                     /* (seq: en el grupo, en el orden en que se escribieron) */
  for (const en of mzEntries(text)) {
    const r = parsePassages(en.q);
    errs.push(...r.errors);
    for (const b of r.blocks) {
      const x = b.v1 - b.v0;
      if (x >= MZ_MAXV) { long.push(refText(b.v0, x)); continue; }
      const old = mzFind(b.v0, x, k);
      if (!old) {
        const [it] = mzAdd(b.v0, x, k, g);
        if (!it) { full = true; continue; }
        if (g) it.gt = t0 + seq++;
        if (en.nt) it.nt = en.nt;
        added.push(mzLabel(it)); items.push(it); n++; continue;
      }
      let ch = false;
      if (g && old.g !== g) { old.g = g; old.gt = t0 + seq++; moved.push(mzLabel(old)); ch = true; }
      if (en.nt && old.nt !== en.nt) { old.nt = en.nt; if (!ch) noted.push(mzLabel(old)); ch = true; }
      if (ch) n++; else had.push(mzLabel(old));
    }
  }
  if (n) mzStore();
  const parts = [];
  if (added.length) parts.push('Se agregó ' + added.join('; ') + '.');
  if (had.length) parts.push((had.length === 1 ? 'Ya estaba ' : 'Ya estaban ') + had.join('; ') + '.');
  if (moved.length) parts.push((moved.length === 1 ? 'Ya estaba ' : 'Ya estaban ') + moved.join('; ') + (moved.length === 1 ? '; ahora está' : '; ahora están') + ' en «' + g + '».');
  if (noted.length) parts.push('Se cambió la nota de ' + noted.join('; ') + '.');
  if (long.length) parts.push('Para memorizar, elige hasta ' + MZ_MAXV + ' versículos (' + long.join('; ') + (long.length === 1 ? ' tiene más).' : ' tienen más).'));
  if (full) parts.push('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.');
  parts.push(...errs);
  if (!parts.length) parts.push('Escribe un versículo o un pasaje; por ejemplo, «Salmos 23:1».');
  return { n, added, items, had, msg: parts.join(' ') };
}
/* agregar lo que trae un enlace (un grupo compartido o un enlace que agrega): los nuevos, con su nota; los que ya estaban,
   con su avance (pasan al grupo, y les queda su nota si ya tenían una) */
function mzImport(g, its) {
  const L = mzLoad(), now = Date.now(), add = [], had = [];
  let full = false;
  its.forEach((q, i) => {
    let it = mzFind(q.v, q.x, q.k);
    if (it) {
      if (g && it.g !== g) { it.g = g; it.gt = now + i; }
      if (q.nt && !it.nt) it.nt = q.nt;
      had.push(mzLabel(it)); return;
    }
    if (L.length >= MZ_MAXN) { full = true; return; }
    it = { v: q.v, x: q.x, k: q.k, t: now + i, b: 0, d: mzToday(), r: -1, f: -1, n: 0, ...(g ? { g, gt: now + i } : {}), ...(q.nt ? { nt: q.nt } : {}), ...(q.c ? { c: q.c, cv: q.cv || '' } : {}) };
    L.push(it); add.push(mzLabel(it));
  });
  mzStore();
  if (g) mzShutSet(g, false);
  const parts = [];
  if (add.length) parts.push((g ? 'Se agregó al grupo «' + g + '»: ' : 'Se agregó ') + add.join('; ') + '.');
  if (had.length) parts.push('Ya tenías ' + had.join('; ') + (g ? (had.length === 1 ? '; ahora está en el grupo.' : '; ahora están en el grupo.') : '.'));
  if (full) parts.push('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.');
  return parts.join(' ');
}
/* compartir un grupo: un mensaje con cada cita (su nota y su texto) y un enlace que lleva el grupo (#memorizar=… con G y la
   lista; con la sesión iniciada, uno corto: #m=…). Al abrirlo, se ve qué trae y se pregunta antes de agregarlo */
const mzGHash = (g, its, own) => '#memorizar=' + stB64(JSON.stringify({ v: 1, G: g, it: its.map((it) => { const a = [it.v, it.x, it.k, it.nt || '']; if (own && it.c) a.push(it.c, it.cv || ''); return a; }) }));
async function mzGLink(g) {                            /* el enlace del grupo (corto, si hay sesión) */
  const G = mzGroups().find((x) => x.g === g); if (!G) return SITE;
  let h = mzGHash(g, G.items, true); if (h.length > 90000) h = mzGHash(g, G.items, false);   /* (muy largo: sin los textos propios) */
  const id = await linkShort('m', h.slice(11), 1500);
  return id ? SITE + '#m=' + id : SITE + h;
}
async function mzGShare(g) {
  const G = mzGroups().find((x) => x.g === g); if (!G) return;
  const url = await mzGLink(g);
  const out = ['«' + g + '»'];
  for (const it of G.items) { const tx = mzFullText(it); out.push('', mzLabel(it) + (it.nt ? ' · ' + it.nt : '')); if (tx) out.push(tx); }
  out.push('', 'Apréndelos de memoria en Conexiones de la Biblia:', url);
  const text = out.join('\n'), data = { title: g + ' · Conexiones de la Biblia', text };
  let can = false;
  try { can = !!navigator.share && (!navigator.canShare || navigator.canShare(data)); } catch (_) { can = false; }
  if (can) {
    try { await navigator.share(data); return; }
    catch (e) { if (e && e.name === 'AbortError') return; }
  }
  const ok = await copyText(text);
  mzNote(ok ? 'Se copió el mensaje con el enlace del grupo: pégalo donde quieras compartirlo.' : 'No se pudo compartir.');
}
function mzGAsk(o) {                                    /* abrir un grupo compartido: qué trae y, si se acepta, agregarlo */
  const g = mzTxt(o.G, MZ_GMAX) || 'Grupo compartido', its = [];
  for (const a of o.it.slice(0, 100)) {
    if (!Array.isArray(a)) continue;
    const n = mzClean({ v: a[0], x: a[1], k: a[2], nt: a[3], c: a[4], cv: a[5] });
    if (n && !its.some((q) => mzId(q) === mzId(n))) its.push(n);
  }
  if (!its.length) { toast('No se pudo abrir el grupo: el enlace está incompleto.'); return; }
  addAsk({ title: 'Versículos de memoria', lead: 'Te compartieron el grupo «' + g + '», con ' + plural(its.length, 'pasaje', 'pasajes') + ':',
    rows: its.map((it) => [mzLabel(it), it.nt]), ok: 'Agregar',
    go: () => { const msg = mzImport(g, its); mzListOpen(); mzListMsg(msg); mzGFocus(g, '.mzg-t'); } });
}
function wireMz() {
  const d = $('mzDlg'), li = $('mzList'), inp = $('mzIn');
  $('lsMz').addEventListener('click', () => { const b = pas.blocks[0]; if (b && pas.blocks.length === 1 && pas.search == null && !pas.word) mzFrom(b.v0, b.v1 - b.v0); });
  $('rdsMz').addEventListener('click', () => {
    if (!rdsCur) return;
    const v = rdsCur.v, x = Math.max(0, (rdsCur.e || v) - v);
    if (x >= MZ_MAXV) { $('rdsSt').textContent = 'Para memorizar, elige hasta ' + MZ_MAXV + ' versículos.'; return; }
    rdsCloseAll(); mzFrom(v, x);
  });
  $('mzLX').addEventListener('click', () => stDlgHide(li));
  $('mzX').addEventListener('click', () => { mzFocus(false); stDlgHide(d); });
  $('mzShare').addEventListener('click', () => mzShare(mz.it));
  for (const g of [d, li]) g.addEventListener('click', (e) => { if (e.target === g) stDlgHide(g); });   /* clic en el fondo */
  d.addEventListener('close', () => { fsWant('mz', false); mz.manual = false; clearTimeout(mz.calmT); mzRateMenu(false); mzFocus(false); mzHush(); $('mzIn').blur(); mz.queue = []; if (li.open) mzListRender(); tabSync(); });
  $('mzFull').addEventListener('click', () => {
    mzFocus(!mzFocusOn());
    if (mz.p === 'memoria' && !mz.done) try { inp.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }   /* de memoria: seguir escribiendo */
  });
  $('mzWake').addEventListener('click', mzShowByHand);   /* la rayita de abajo */
  /* Gestos, sin chocar: hacia arriba desde abajo (la línea de gestos del teléfono), con los controles escondidos, los
     trae; hacia abajo, desde la franja de abajo o desde los controles, los esconde; de lado, en cualquier parte, cambia de
     nivel (a la izquierda, el siguiente; a la derecha, el anterior). Vale empezar en la franja de abajo (no solo en la orilla),
     porque el sistema a veces se queda con la orilla. Cada gesto se decide a los 10 px, por su dirección; lo demás se desplaza. */
  const sw = { g: false, m: '', z: false, x: 0, y: 0, t: 0 };   /* g: se sigue el dedo; m: '' (sin decidir), 'h', 'v' o 'x' (nada); z: empezó abajo */
  const swZone = () => Math.max(56, innerHeight * 0.18);
  const mzStepBy = (dir) => { const i = MZ_STEPS.indexOf(mz.p), j = i + dir; if (mz.ws.length && i >= 0 && j >= 0 && j < MZ_STEPS.length) mzStep(MZ_STEPS[j]); };
  d.addEventListener('touchstart', (e) => {
    sw.g = false; sw.m = '';
    if (e.touches.length !== 1 || !mzFocusOn()) return;
    const t = e.target, p = e.touches[0];
    if (t.closest && t.closest('#mzRates, #mzEd, #mzDelR, select, #mzSl')) return;
    sw.g = true; sw.x = p.clientX; sw.y = p.clientY;
    sw.z = p.clientY >= innerHeight - swZone() || !!(t.closest && t.closest('#mzFoot, #mzTop'));
  }, { passive: true });
  d.addEventListener('touchmove', (e) => {
    if (!sw.g || e.touches.length !== 1) return;
    const p = e.touches[0], dx = p.clientX - sw.x, dy = p.clientY - sw.y, ax = Math.abs(dx), ay = Math.abs(dy);
    if (!sw.m) {
      if (Math.max(ax, ay) < 10) return;
      sw.m = ax > ay * 1.4 ? 'h' : ay > ax * 1.4 && sw.z ? 'v' : 'x';
    }
    if (sw.m === 'x') return;
    if (e.cancelable) e.preventDefault();               /* el texto no se mueve con el dedo */
    if (sw.m === 'h') {
      if (ax < 60) return;
      sw.g = false; sw.t = Date.now(); hintDone('mzswipe'); mzStepBy(dx < 0 ? 1 : -1);
    } else if (dy < 0 && -dy >= 24 && d.classList.contains('mz-calm')) {
      sw.g = false; sw.t = Date.now(); hintDone('mzswipe'); mzShowByHand();
    } else if (dy > 0 && dy >= 40 && !d.classList.contains('mz-calm')) {
      sw.g = false; sw.t = Date.now(); clearTimeout(mz.calmT); mzCalm(true);
    }
  }, { passive: false });
  for (const k of ['touchend', 'touchcancel']) d.addEventListener(k, () => { sw.g = false; sw.m = ''; }, { passive: true });
  $('mzExit').addEventListener('click', () => stDlgHide(d));   /* la x de arriba: cierra la práctica */
  $('mzTitle').addEventListener('click', () => {         /* otro versículo (editando el texto sin cambios, se deja de editar; con cambios, antes pregunta) */
    if (!mz.it) return;
    if (d.classList.contains('mz-editing')) mzEdClose();
    pkOpen('cap', { v: mz.it.v, go: mzPick });
  });
  $('mzCfg').addEventListener('click', () => mzFocus(false));   /* la configuración: la misma ventana, sin pantalla completa */
  d.addEventListener('pointerdown', (e) => {            /* tocar un control: siguen a la vista, y se cuenta otra vez */
    if (mzFocusOn() && !d.classList.contains('mz-calm') && e.target.closest && e.target.closest('#mzTop, #mzFoot')) mzWake();
  });
  d.addEventListener('mousedown', (e) => {              /* escribiendo de memoria, tocar para mostrar u ocultar no cierra el teclado */
    if (mzFocusOn() && document.activeElement === inp && mzTapKind(e.target) === 'tog') e.preventDefault();
  });
  d.addEventListener('click', (e) => { mz.tap = mzFocusOn() ? mzTapKind(e.target) : ''; }, true);   /* antes de que responda la palabra o el texto */
  d.addEventListener('click', () => {                   /* tocar cualquier parte: muestra u oculta los controles */
    const k = mz.tap; mz.tap = '';
    if (k !== 'tog' || !mzFocusOn() || Date.now() - sw.t < 600) return;   /* (recién deslizado: no se esconden otra vez) */
    if (d.classList.contains('mz-calm')) mzShowByHand(); else { clearTimeout(mz.calmT); mzCalm(true); }
  });
  d.addEventListener('keydown', (e) => { if (e.key === 'Tab' && mzFocusOn()) { if (d.classList.contains('mz-calm')) mzShowByHand(); else mzWake(); } });
  const rm = $('mzRates'), rb = $('mzRate');
  rb.addEventListener('click', () => mzRateMenu(rm.hidden));
  rm.addEventListener('click', (e) => {
    const a = e.target.closest && e.target.closest('[data-act]');
    if (a) { mzRateMenu(false); $(a.dataset.act === 'share' ? 'mzShare' : 'mzCfg').click(); return; }
    const b = e.target.closest && e.target.closest('[data-rate]'); if (!b) return;
    TTS.rate = +b.dataset.rate;
    try { localStorage.setItem(TTS_RATE_KEY, String(TTS.rate)); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ }
    mzRateMenu(false); if (document.activeElement !== inp) rb.focus({ preventScroll: true });
    ttsUi(); mzRateUi();
    if (mz.talk && mz.parts) mzSay(mz.parts, Math.max(0, mz.at || 0));   /* la frase de ahora, ya con la nueva velocidad */
  });
  ttsMenuKeys(rm, () => mzRateMenu(false), rb);
  MENUS.push(['mzRates', () => mzRateMenu(false)]);   /* tocar fuera lo cierra (y ese toque no hace nada más) */
  document.addEventListener('click', (e) => { if (!rm.hidden && !(e.target.closest && e.target.closest('.mz-rbox'))) mzRateMenu(false); });
  $('mzCtl').addEventListener('mousedown', (e) => {     /* escribiendo de memoria: la bocina, la velocidad o «Iniciar» no cierran el teclado */
    if (document.activeElement === inp && e.target.closest && e.target.closest('#mzListen, #mzRate, #mzRates, #mzFull')) e.preventDefault();
  });
  $('mzCtl').classList.toggle('mz-novoz', !TTS_OK);
  $('mzTop').addEventListener('mousedown', (e) => {     /* escribiendo de memoria, el ⋮ no cierra el teclado */
    if (document.activeElement === inp && e.target.closest && e.target.closest('#mzRate, #mzRates')) e.preventDefault();
  });
  window.addEventListener('resize', () => {             /* otro ancho (girar el teléfono) o más alto: otra vez; el teclado, no */
    if (!d.open) return;
    const w = mzVW, h = mzVH; mzScreenH();
    if (mzVW !== w || mzVH !== h) requestAnimationFrame(mzFit);
    requestAnimationFrame(mzCtlFit);                     /* otro ancho: ¿caben los nombres de los botones? */
  });
  for (const p of MZ_STEPS) { const b = el('button', 'mz-dt'); b.type = 'button'; b.dataset.p = p; b.setAttribute('aria-label', MZ_NAME[p][1]); b.title = MZ_NAME[p][0]; $('mzDots').append(b); }
  $('mzDots').addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('button[data-p]'); if (b && mz.ws.length) mzStep(b.dataset.p); });
  $('mzNx').addEventListener('click', () => $(mzFin() ? 'mzOk' : 'mzOn').click());
  $('mzSeg').addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('button[data-p]'); if (b && mz.ws.length) mzStep(b.dataset.p); });
  $('mzOn').addEventListener('click', () => { const i = MZ_STEPS.indexOf(mz.p); if (mz.ws.length && i >= 0 && i < MZ_STEPS.length - 1) mzStep(MZ_STEPS[i + 1]); });
  $('mzBack').addEventListener('click', () => { const i = MZ_STEPS.indexOf(mz.p); if (mz.ws.length && i > 0) mzStep(MZ_STEPS[i - 1]); });
  $('mzListen').addEventListener('click', mzSpeak);
  $('mzSl').addEventListener('input', () => mzLevel(+$('mzSl').value));
  $('mzTx').addEventListener('click', (e) => {
    if (mz.p === 'voz') {                                /* en lo dicho en voz alta, una palabra en rosa se da por dicha (y al revés) */
      if (!mz.voz) return;
      const w = e.target.closest && e.target.closest('.mz-w'), v = mz.voz; if (!w || v.state !== 'review') return;
      const i = mz.ws.findIndex((x) => x.e === w); if (v.ok.has(i)) v.ok.delete(i); else v.ok.add(i);
      mzVozShow(); return;
    }
    if (mz.p === 'memoria') { if (!mz.done && !mz.voz) inp.focus(); return; }   /* tocar el texto: el teclado */
    const w = e.target.closest && e.target.closest('.mz-w'); if (!w) return;
    if (mz.p === 'letras' || (mz.p === 'ocultar' && w.classList.contains('h'))) w.classList.toggle('v');   /* ver la palabra (y ocultarla otra vez) */
  });
  /* De memoria: cada letra escrita es la primera de la palabra que sigue. Con los teclados que van armando la palabra
     (Gboard), el cuadro crece letra por letra: se toman solo las letras nuevas al final; si el teclado cambia lo escrito
     (una sugerencia, una corrección) o se borra, no cuenta. Se vacía cuando el teclado termina la palabra */
  inp.addEventListener('input', (e) => {
    const val = inp.value, prev = mz.val;
    mz.val = val;
    if (val.length > prev.length && mzFold(val).startsWith(mzFold(prev))) for (const ch of val.slice(prev.length)) mzKey(ch);
    if (!e.isComposing) { inp.value = ''; mz.val = ''; }   /* sin teclado que arme palabras: vacío otra vez */
  });
  inp.addEventListener('compositionend', () => setTimeout(() => { inp.value = ''; mz.val = ''; }, 0));
  inp.addEventListener('keydown', (e) => { if (e.key === 'Enter') e.preventDefault(); });
  $('mzHint').addEventListener('mousedown', (e) => e.preventDefault());   /* el cuadro no pierde el foco (ni el teclado se cierra) */
  $('mzHint').addEventListener('click', () => { if (mz.p !== 'memoria' || mz.done) return; if (mz.voz) { mzVozHint(); return; } mz.hint++; mzReveal('pista'); if (!mz.done) inp.focus(); });
  $('mzAgain').addEventListener('click', () => { if (mz.ws.length) mzStep(mzMemo() ? mz.p : 'memoria'); });   /* la misma etapa, otra vez */
  $('mzVoz').hidden = !MZ_SR; $('mzMic').hidden = !MZ_SR;   /* sin reconocimiento de voz (Firefox), no se ofrece */
  $('mzKb').addEventListener('click', () => { if (mz.p !== 'memoria' || mz.done) return; if (mz.voz) mzVozAbort(); try { inp.focus({ preventScroll: true }); } catch (_) { /* sin foco */ } });
  inp.addEventListener('focus', mzTipSync); inp.addEventListener('blur', mzTipSync);   /* escribiendo o no: cambia lo de abajo */
  $('mzSeg').querySelector('[data-p="voz"]').hidden = !MZ_SR; $('mzSeg').classList.toggle('mz-5', !!MZ_SR);
  $('mzMic').addEventListener('click', () => { const v = mz.voz; if (v && v.state === 'on') mzVozEnd(v); else mzVozStart(); });
  $('mzVozAg').addEventListener('click', () => { if (mz.voz && mz.voz.mode === 'mark') mzVozAbort(); else if (mz.ws.length) mzStep(mz.p); });   /* en Ocultar, Iniciales y De memoria, solo se quita lo marcado */
  $('mzVozOk').addEventListener('click', mzVozGrade);
  $('mzVrAg').addEventListener('click', () => mzVozAbort());   /* otra vez: se quita lo marcado */
  $('mzVrNx').addEventListener('click', () => { mzVozAbort(); $('mzOn').click(); });
  $('mzAddR').addEventListener('click', mzAddCur);
  $('mzFewer').addEventListener('click', () => mzExtent(-1, $('mzFewer')));
  $('mzMoreV').addEventListener('click', () => mzExtent(1, $('mzMoreV')));
  $('mzCite').addEventListener('change', () => {
    mz.cite = $('mzCite').checked;
    try { localStorage.setItem(MZ_CITE, mz.cite ? '1' : '0'); } catch (_) { /* sin memoria */ }
    if (mz.it) { const k = mzKeepFrom($('mzCite').closest('label')); mzRebuild(); mzKeepTo(k); }
  });
  $('mzEdNo').addEventListener('click', () => { mzEdClose(); try { $('mzVerSel').focus({ preventScroll: true }); } catch (_) { /* sin foco */ } });
  $('mzEdOk').addEventListener('click', mzEdSave);
  d.addEventListener('cancel', (e) => {                /* Esc o «atrás»: primero cierra un menú o el texto que se edita; si no, la ventana (como la x) */
    if (!$('mzRates').hidden) { e.preventDefault(); mzRateMenu(false); }
    else if (!$('mzEd').hidden) { e.preventDefault(); mzEdClose(); }
  });
  $('mzOk').addEventListener('click', () => {
    const nx = mz.queue.shift();
    if (nx && mzLoad().includes(nx)) mzOpen(nx, { queue: mz.queue }); else { mzFocus(false); stDlgHide(d); }
  });
  $('mzGo').addEventListener('click', () => {
    const t = mzToday(), q = mzLoad().filter((it) => mzDue(it, t)).sort((a, b) => mzDay(a, t) - mzDay(b, t) || a.v - b.v || a.x - b.x);
    if (q.length) mzOpen(q[0], { queue: q.slice(1) });
  });
  /* el botón +: dos opciones */
  const pm = $('mzPM'), plus = $('mzPlus');
  const pmShut = () => { pm.hidden = true; plus.setAttribute('aria-expanded', 'false'); $('mzNew').setAttribute('aria-expanded', 'false'); };
  for (const b of [plus, $('mzNew')]) b.addEventListener('click', (e) => { e.stopPropagation(); const on = pm.hidden; pm.hidden = !on; b.setAttribute('aria-expanded', String(on)); if (on) pm.querySelector('button').focus(); });
  document.addEventListener('click', (e) => { if (!pm.hidden && !pm.contains(e.target) && !(e.target.closest && e.target.closest('#mzPlus, #mzNew'))) pmShut(); });
  pm.addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.stopPropagation(); pmShut(); mzTrig().focus(); } });
  MENUS.push(['mzPM', pmShut]);                          /* tocar fuera lo cierra (y ese toque no hace nada más) */
  pm.addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('button[data-k]'); if (!b) return;
    pmShut();
    if (b.dataset.k === 'g') gdOpen(); else if (b.dataset.k === 't') pgOpen('g'); else pdOpen();
  });

  /* la pantalla de pasajes: se escribe con los criterios de la búsqueda principal (pasajes o palabras del versículo), o se elige */
  const pd = $('mzPDlg'), pdIn = $('mzPDIn'), pdRes = $('mzPDRes'), pdAd = $('mzPDAd');
  let pdIts = [];                                          /* los que se agregaron en esta pantalla: arriba, con su nota y el cesto */
  const pdMsg = (t, err) => { const m = $('mzPDMsg'); m.textContent = t || ''; m.classList.toggle('err', !!err); };
  const pdAdRow = (it) => {
    const r = el('div', 'mzgd-row mzge-old mzpd-ad'); r._it = it;
    const c = el('span', 'mzge-c', mzLabel(it) + ' (' + mzVer(it) + ')');
    const ni = document.createElement('input'); ni.type = 'text'; ni.className = 'mzgd-n'; ni.maxLength = MZ_NMAX; ni.placeholder = 'Nota (si quieres), ej. Jóvenes';
    ni.setAttribute('aria-label', 'Nota de ' + mzLabel(it)); ni.value = it.nt || ''; ni.enterKeyHint = 'done'; ni.autocomplete = 'off';
    const del = el('button', 'mzgd-del'); del.type = 'button'; del.innerHTML = TRASH_SVG;
    del.setAttribute('aria-label', 'Quitar ' + mzLabel(it)); del.title = 'Quitar';
    const sw = el('button', 'mzl-del'); sw.type = 'button'; sw.innerHTML = TRASH_SVG; sw.tabIndex = -1; sw.setAttribute('aria-label', 'Quitar ' + mzLabel(it));
    r.classList.add('mzl-sw'); r._swGone = () => pdGone(r);
    r.append(sw, c, del, ni); mzSwWire(r); return r;
  };
  const pdList = () => {                                   /* «Agregados (N)» (las filas que ya estaban se quedan: no se pierde el foco) */
    pdIts = pdIts.filter((it) => mzLoad().includes(it));
    const keep = new Map([...pdAd.children].map((r) => [r._it, r]));
    pdAd.replaceChildren(...pdIts.map((it) => keep.get(it) || pdAdRow(it)));
    $('mzPDAdH').textContent = 'Agregados (' + fmt(pdIts.length) + ')';
    $('mzPDAdW').hidden = !pdIts.length;
    pdCount();
  };
  const pdSync = () => {                                   /* los resultados: «Ya está» según la lista de ahora */
    for (const li of pdRes.querySelectorAll('.mzpd-row')) {
      const c = li.querySelector('.mzpd-ck'), p = parsePassages(c.dataset.ref).blocks[0];
      if (p && mzFind(p.v0, p.v1 - p.v0, mainVer())) pdHad(li);
      else if (li.classList.contains('had')) { li.classList.remove('had'); c.checked = false; c.disabled = false; const h = li.querySelector('.mzpd-had'); if (h) h.remove(); }
    }
    pdCount();
  };
  const pdNote = (ni) => {                                 /* la nota se guarda sola */
    const r = ni.closest('.mzpd-ad'), it = r && r._it; if (!it || !mzLoad().includes(it)) return;
    const nt = mzTxt(ni.value, MZ_NMAX);
    if (nt === (it.nt || '')) return;
    if (nt) it.nt = nt; else delete it.nt;
    mzStore(); mzListRender(); savedFlash(pd);
  };
  let pdNoteT = 0;
  pdAd.addEventListener('input', (e) => { if (!e.target.classList.contains('mzgd-n')) return; clearTimeout(pdNoteT); const ni = e.target; pdNoteT = setTimeout(() => pdNote(ni), 600); });
  pdAd.addEventListener('change', (e) => { if (!e.target.classList.contains('mzgd-n')) return; clearTimeout(pdNoteT); e.target.value = mzTxt(e.target.value, MZ_NMAX); pdNote(e.target); });
  pdAd.addEventListener('keydown', (e) => { if (e.key === 'Enter' && e.target.classList.contains('mzgd-n')) { e.preventDefault(); e.target.blur(); } });
  pdAd.addEventListener('click', (e) => {                  /* el cesto (o el rojo, al deslizar): pregunta y lo quita de Memorizar (con «Deshacer») */
    const x = e.target.closest && e.target.closest('.mzgd-del, .mzl-del'); if (!x) return;
    const r = x.closest('.mzpd-ad');
    if (!x.classList.contains('mzl-del') && r.classList.contains('sw-open')) mzSwSet(r, 0);
    if (trashSure(x, 'Quitar')) pdGone(r);
  });
  pdAd.addEventListener('click', (e) => {                  /* tocar la fila abierta (no sus botones ni la nota) la cierra */
    const r = e.target.closest && e.target.closest('.mzpd-ad.sw-open');
    if (r && !e.target.closest('button, input')) mzSwSet(r, 0);
  });
  function pdGone(r) {
    const it = r._it, L = mzLoad(), i = L.indexOf(it), k = pdIts.indexOf(it);
    clearTimeout(pdNoteT); pdNote(r.querySelector('.mzgd-n'));
    if (i >= 0) { L.splice(i, 1); mzStore(); }
    pdList(); pdSync(); mzListRender();
    const m = $('mzPDMsg'), u = el('button', 'linkbtn', 'Deshacer'); u.type = 'button';
    m.classList.remove('err'); m.textContent = 'Se quitó ' + mzLabel(it) + '. '; m.append(u);
    u.addEventListener('click', () => {
      if (!mzFind(it.v, it.x, it.k)) { const M = mzLoad(); if (M.length < MZ_MAXN) { M.splice(Math.min(i < 0 ? M.length : i, M.length), 0, it); mzStore(); } }
      if (mzLoad().includes(it) && !pdIts.includes(it)) pdIts.splice(Math.min(k < 0 ? pdIts.length : k, pdIts.length), 0, it);
      pdList(); pdSync(); mzListRender(); pdMsg('Se volvió a poner ' + mzLabel(it) + '.');
    });
    const nx = pdAd.querySelectorAll('.mzgd-del')[Math.min(k, pdIts.length - 1)];
    try { (nx || u).focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
  }
  const pdAdd = (text) => {
    mz.undo = null;
    const r = mzAddText(text, '');
    pdMsg(r.msg, !r.added.length && !r.n);
    if (r.items.length) { for (const it of r.items) if (!pdIts.includes(it)) pdIts.push(it); }
    if (r.added.length) mzLoadMiss();
    pdList(); mzListRender();
    return r;
  };
  const pdOpen = () => { pdIn.value = ''; pdIts = []; pdList(); pdRes.replaceChildren(); pdCount(); pdMsg(''); stDlgShow(pd); pd.scrollTop = 0; try { pdIn.focus(); } catch (_) { /* sin foco */ } };
  /* la cita de un resultado: el nombre completo si cabe en su columna; si no, el corto («Deuteronomio» → «Deut» → «Dt») */
  const pdFit = (span, v, x) => { for (const t of refVariants(v, x)) { span.textContent = t; if (span.scrollWidth <= span.clientWidth + 0.5) return; } };
  const pdHad = (li) => {                                 /* ya está en tu lista: marcado, sin poder cambiarlo */
    li.classList.add('had'); const c = li.querySelector('.mzpd-ck'); c.checked = true; c.disabled = true;
    if (!li.querySelector('.mzpd-had')) li.querySelector('.lv-ref').append(el('span', 'mzpd-had', 'Ya está'));   /* debajo de la cita */
  };
  const pdSel = () => [...pdRes.querySelectorAll('.mzpd-ck:checked:not(:disabled)')];
  const pdCount = () => {                                 /* abajo, un botón: «Agregar (N)» con algo marcado; si no, «Listo» si ya agregaste algo */
    const n = pdSel().length, b = $('mzPDGo'), ok = $('mzPDOk');
    b.hidden = !n; b.disabled = !n; b.textContent = 'Agregar (' + fmt(n) + ')';
    ok.hidden = !!n || !pdIts.length; ok.classList.add('pri');
    $('mzPDFoot').hidden = b.hidden && ok.hidden;
  };
  pdRes.addEventListener('change', (e) => { if (e.target.classList && e.target.classList.contains('mzpd-ck')) pdCount(); });
  pdRes.addEventListener('click', (e) => {                /* tocar la fila marca o desmarca su casilla */
    const li = e.target.closest && e.target.closest('.mzpd-row'); if (!li || e.target.classList.contains('mzpd-ck')) return;
    const c = li.querySelector('.mzpd-ck'); if (!c || c.disabled) return;
    c.checked = !c.checked; pdCount();
  });
  $('mzPDGo').addEventListener('click', () => {
    const cs = pdSel(); if (!cs.length) return;
    const r = pdAdd(cs.map((c) => c.dataset.ref).join('; '));
    pdSync();
    if (r.added.length) { const m = $('mzPDMsg'); m.scrollIntoView({ block: 'nearest' }); }
  });
  const pdClose = () => { clearTimeout(pdNoteT); for (const ni of pdAd.querySelectorAll('.mzgd-n')) pdNote(ni); stDlgHide(pd); mzTrig().focus(); };
  $('mzPDX').addEventListener('click', pdClose);
  $('mzPDOk').addEventListener('click', pdClose);
  pd.addEventListener('cancel', (e) => { e.preventDefault(); pdClose(); });
  const pdRows = (q) => {                                  /* palabras: los versículos que las tienen, para elegir cuál agregar */
    const show = () => {
      if (pdIn.value.trim() !== q) return;
      const r = searchVerses(q), list = r.full.length ? r.full : r.part, relax = !r.full.length;
      pdRes.replaceChildren();
      if (!list.length) { pdMsg('Ningún versículo tiene esas palabras. Prueba con menos palabras o con otras.', true); return; }
      pdMsg((relax ? plural(list.length, 'versículo tiene', 'versículos tienen') + ' algunas de las palabras' : plural(list.length, 'versículo', 'versículos') + ' con esas palabras') + (list.length > SR_MAX ? ' · se ven los primeros ' + SR_MAX : '') + '. Marca los que quieras y toca «Agregar».');
      for (const it of list.slice(0, SR_MAX)) {
        const i = it.i, x = rowAt(i).e - i, ref = refText(i, x), li = el('li', 'mzpd-row'), d = el('div'), rs = el('span', 'lv-ref', ref);
        d.append(rs);
        const t = el('span', 'lv-txt'); t.append(wjNodes(mainVer(), i, markWords(vtext[i].normalize('NFC'), vnorm[i], r.words, relax))); t.dataset.done = '1'; d.append(t);
        const c = document.createElement('input'); c.type = 'checkbox'; c.className = 'mzpd-ck'; c.dataset.ref = ref; c.setAttribute('aria-label', ref);
        li.append(d, c); pdRes.append(li);
        pdFit(rs, i, x);
        if (mzFind(i, x, mainVer())) pdHad(li);
      }
      pdCount();
    };
    pdMsg('Buscando…'); pdRes.replaceChildren(); pdCount();
    loadVerseText().then(() => { if (vstate !== 'ready') pdMsg('No se pudo cargar el texto para buscar. Revisa la conexión y vuelve a intentarlo.', true); else show(); });
  };
  $('mzPDF').addEventListener('submit', (e) => {
    e.preventDefault();
    const t = pdIn.value.trim(); if (!t) { pdMsg('Escribe un pasaje o palabras del versículo.', true); return; }
    if (wordQuery(t)) { pdMsg('Aquí no se busca por número Strong: escribe un pasaje o palabras del versículo.', true); return; }
    const sq = textQuery(t);
    if (sq) { pdRows(sq); return; }
    pdRes.replaceChildren(); pdCount();
    const r = pdAdd(t);
    if (r.added.length) pdIn.value = '';
  });
  bkField(pdIn, { max: MZ_MAXV, words: true });
  {                                                        /* la lupa, dentro del cuadro a la derecha: busca (o agrega el pasaje escrito) */
    const go = el('button', 'bkgo bkmag'); go.type = 'submit'; go.title = 'Buscar'; go.setAttribute('aria-label', 'Buscar o agregar');
    go.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5"/></svg>';
    pdIn.classList.add('has-go'); pdIn.parentNode.append(go);
  }

  const gd = $('mzGDlg'), gb = $('mzPlus'), gdRows = $('mzGDRows');
  const gdRow = (c, n) => {
    const r = document.createElement('div'); r.className = 'mzgd-row';
    const ci = document.createElement('input'); ci.type = 'text'; ci.className = 'mzgd-c'; ci.placeholder = 'Cita, ej. Juan 3:16';
    ci.setAttribute('aria-label', 'Cita del pasaje'); ci.spellcheck = false; ci.value = c;
    const ni = document.createElement('input'); ni.type = 'text'; ni.className = 'mzgd-n'; ni.maxLength = 80; ni.placeholder = 'Nota, ej. Jóvenes';
    ni.setAttribute('aria-label', 'Nota del pasaje'); ni.value = n;
    const del = document.createElement('button'); del.type = 'button'; del.className = 'mzgd-del'; del.innerHTML = TRASH_SVG;
    del.setAttribute('aria-label', 'Quitar este pasaje'); del.title = 'Quitar este pasaje'; del.innerHTML = XI_SVG;   /* dentro del cuadro: la × (nunca el cesto) */
    const box = bkField(ci, { max: MZ_MAXV, keep: true, one: true }); ci.classList.add('has-go'); box.append(del);   /* el cesto, dentro del cuadro a la derecha */
    r.append(box, ni); return r;
  };
  const gdOpen = () => {
    $('mzGDName').value = ''; gdRows.replaceChildren(gdRow('', ''));
    $('mzGDMsg').textContent = ''; $('mzGDMsg').classList.remove('err');
    gb.setAttribute('aria-expanded', 'true'); stDlgShow(gd);
    try { $('mzGDName').focus(); } catch (_) { /* sin foco */ }
  };
  const gdClose = () => { stDlgHide(gd); gb.setAttribute('aria-expanded', 'false'); mzTrig().focus(); };
  $('mzGDX').addEventListener('click', gdClose);
  $('mzGDNo').addEventListener('click', gdClose);
  gd.addEventListener('cancel', (e) => { e.preventDefault(); gdClose(); });   /* Escape: como la ×, sin perder lo escrito en la lista */
  $('mzGDAdd').addEventListener('click', () => { const r = gdRow('', ''); gdRows.append(r); r.querySelector('.mzgd-c').focus(); });
  $('mzGDName').addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); gdRows.querySelector('.mzgd-c').focus(); } });   /* Intro: a la primera cita */
  gdRows.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && e.target.classList.contains('mzgd-c')) { e.preventDefault(); e.target.closest('.mzgd-row').querySelector('.mzgd-n').focus(); }
    else if (e.key === 'Enter' && e.target.classList.contains('mzgd-n')) { e.preventDefault(); const nx = e.target.closest('.mzgd-row').nextElementSibling; if (nx) nx.querySelector('.mzgd-c').focus(); else $('mzGDAdd').click(); }
  });
  gdRows.addEventListener('click', (e) => {
    const x = e.target.closest && e.target.closest('.mzgd-del'); if (!x) return;
    const row = x.closest('.mzgd-row');
    if (gdRows.querySelectorAll('.mzgd-row').length > 1) row.remove();
    else { row.querySelector('.mzgd-c').value = ''; row.querySelector('.mzgd-n').value = ''; row.querySelector('.mzgd-c').focus(); }
  });
  $('mzGDF').addEventListener('submit', (e) => {
    e.preventDefault();
    const msg = $('mzGDMsg'), fail = (t, f) => { msg.textContent = t; msg.classList.add('err'); if (f) f.focus(); };
    const name = mzTxt($('mzGDName').value, MZ_GMAX);
    const parts = [...gdRows.querySelectorAll('.mzgd-row')].map((r) => [r.querySelector('.mzgd-c').value.trim(), r.querySelector('.mzgd-n').value.trim()]).filter((p) => p[0]);
    if (!name) return fail('Escribe el nombre del grupo.', $('mzGDName'));
    if (!parts.length) return fail('Escribe al menos un pasaje para el grupo.', gdRows.querySelector('.mzgd-c'));
    mz.undo = null;
    const r = mzAddText(parts.map(([c, n]) => (n ? c + ' = ' + n : c)).join('; '), name);
    if (!r.n) return fail(r.msg, gdRows.querySelector('.mzgd-c'));
    msg.classList.remove('err'); stDlgHide(gd); gb.setAttribute('aria-expanded', 'false');
    mzShutSet(name, false);
    mzListRender(); mzListMsg(r.msg); mzLoadMiss();
    mzGFocus(name, '.mzg-t');
  });
  /* editar un grupo: su nombre, la nota de cada pasaje, quitar pasajes y agregar otros; practicar, desagrupar o borrar */
  const ge = $('mzGEDlg'), geRows = $('mzGERows'), geQ = $('mzGEQ');
  let geG = '';
  const geMsg = (t, err) => { const m = $('mzGEMsg'); m.textContent = t || ''; m.classList.toggle('err', !!err); };
  const geClose = (back) => { stDlgHide(ge); geQ.hidden = true; if (back) mzGFocus(back, '.row-mb'); };   /* al ⋮ del grupo */
  window.mzGEOpen = (g) => {
    const items = mzGroups().find((x) => x.g === g); if (!items) return;
    geG = g; $('mzGEName').value = g; geMsg(''); geQ.hidden = true; geRows.replaceChildren();
    for (const it of items.items) {
      const r = document.createElement('div'); r.className = 'mzgd-row mzge-old'; r.dataset.id = mzId(it);
      const c = document.createElement('span'); c.className = 'mzge-c'; c.textContent = mzLabel(it) + ' (' + mzVer(it) + ')';
      const ni = document.createElement('input'); ni.type = 'text'; ni.className = 'mzgd-n'; ni.maxLength = MZ_NMAX; ni.placeholder = 'Nota, ej. Jóvenes';
      ni.setAttribute('aria-label', 'Nota de ' + mzLabel(it)); ni.value = it.nt || '';
      const del = document.createElement('button'); del.type = 'button'; del.className = 'mzgd-del'; del.innerHTML = TRASH_SVG; del.setAttribute('aria-pressed', 'false');
      del.setAttribute('aria-label', 'Quitar ' + mzLabel(it) + ' al guardar'); del.title = 'Quitar al guardar';
      r.append(c, del, ni); geRows.append(r);
    }
    stDlgShow(ge); try { $('mzGEName').focus(); } catch (_) { /* sin foco */ }
  };
  $('mzGEX').addEventListener('click', () => geClose(geG));
  $('mzGENo').addEventListener('click', () => geClose(geG));
  ge.addEventListener('cancel', (e) => { e.preventDefault(); geClose(geG); });
  $('mzGEAdd').addEventListener('click', () => { const r = gdRow('', ''); geRows.append(r); r.querySelector('.mzgd-c').focus(); });
  $('mzGEName').addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); const f = geRows.querySelector('input'); if (f) f.focus(); } });
  geRows.addEventListener('click', (e) => {
    const x = e.target.closest && e.target.closest('.mzgd-del'); if (!x) return;
    const row = x.closest('.mzgd-row');
    if (row.classList.contains('mzge-old')) {             /* uno de los que ya estaban: se quita al guardar (marcarlo pregunta en el botón) */
      if (!row.classList.contains('gone') && !trashSure(x, 'Quitar')) return;
      const on = row.classList.toggle('gone'); x.setAttribute('aria-pressed', String(on)); return;
    }
    row.remove();
  });
  geRows.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter') return;
    if (e.target.classList.contains('mzgd-c')) { e.preventDefault(); e.target.closest('.mzgd-row').querySelector('.mzgd-n').focus(); }
    else if (e.target.classList.contains('mzgd-n')) { e.preventDefault(); e.target.blur(); }
  });
  $('mzGEPr').addEventListener('click', () => {
    const G = mzGroups().find((x) => x.g === geG); if (!G) return;
    const q = G.items.slice(); geClose(); mzOpen(q[0], { queue: q.slice(1) });
  });
  $('mzGEUn').addEventListener('click', () => { const g = geG; geClose(); mzGUngroup(g); });
  $('mzGEDel').addEventListener('click', () => {
    const G = mzGroups().find((x) => x.g === geG); if (!G) return;
    const n = G.items.length;
    $('mzGEQt').textContent = '¿Borrar «' + geG + '» y ' + (n === 1 ? 'su versículo' : 'sus ' + n + ' versículos') + '? Se pierde lo que llevas de ' + (n === 1 ? 'él.' : 'cada uno.');
    geQ.hidden = false; try { $('mzGEQyes').focus(); } catch (_) { /* sin foco */ }
  });
  $('mzGEQno').addEventListener('click', () => { geQ.hidden = true; $('mzGEDel').focus(); });
  $('mzGEQyes').addEventListener('click', () => { const g = geG; geClose(); mzGDelete(g); });
  $('mzGEF').addEventListener('submit', (e) => {
    e.preventDefault();
    const fail = (t, f) => { geMsg(t, true); if (f) f.focus(); };
    const g = geG, nw = mzTxt($('mzGEName').value, MZ_GMAX);
    if (!nw) return fail('Escribe el nombre del grupo.', $('mzGEName'));
    const L = mzLoad(), mine = L.filter((it) => it.g === g);
    if (!mine.length) { geClose(); mzListRender(); return; }
    const newRows = [...geRows.querySelectorAll('.mzgd-row:not(.mzge-old)')].map((r) => [r.querySelector('.mzgd-c').value.trim(), r.querySelector('.mzgd-n').value.trim()]).filter((p) => p[0]);
    const goneIds = new Set([...geRows.querySelectorAll('.mzge-old.gone')].map((r) => r.dataset.id));
    let added = null;
    if (newRows.length) {                               /* primero lo nuevo: si algo no se entiende, no se cambia nada */
      mz.undo = null;
      added = mzAddText(newRows.map(([c, n]) => (n ? c + ' = ' + n : c)).join('; '), g);
      if (!added.n && !added.had.length) return fail(added.msg, geRows.querySelector('.mzgd-c'));   /* (los que ya estaban en el grupo no lo impiden) */
    }
    for (const r of geRows.querySelectorAll('.mzge-old')) {   /* las notas */
      const it = L.find((q) => mzId(q) === r.dataset.id); if (!it || goneIds.has(r.dataset.id)) continue;
      const nt = mzTxt(r.querySelector('.mzgd-n').value, MZ_NMAX);
      if (nt) it.nt = nt; else delete it.nt;
    }
    const gone = [];                                    /* los que se quitan (con «Deshacer») */
    for (let i = L.length - 1; i >= 0; i--) if (L[i].g === g && goneIds.has(mzId(L[i]))) gone.unshift([i, L.splice(i, 1)[0]]);
    let join = false;
    if (nw !== g) {                                     /* otro nombre (si ya hay un grupo así, se juntan) */
      join = L.some((it) => it.g === nw);
      for (const it of L) if (it.g === g) it.g = nw;
      if (mzShutGet().has(g)) { mzShutSet(g, false); mzShutSet(nw, true); }
    }
    mzStore(); geClose(); mzListRender(); mzLoadMiss();
    const parts = [];
    if (nw !== g) parts.push(join ? 'Se juntó con el grupo «' + nw + '».' : 'Ahora se llama «' + nw + '».');
    if (added) parts.push(added.msg);
    const left = L.some((it) => it.g === nw);
    if (gone.length) {
      parts.push('Se quitó ' + gone.map(([, it]) => mzLabel(it)).join('; ') + '.');
      mzUndoMsg(parts.join(' '), () => {
        const M = mzLoad();
        for (const [i, it] of gone) if (!mzFind(it.v, it.x, it.k) && M.length < MZ_MAXN) M.splice(Math.min(i, M.length), 0, it);
        mzStore(); mzListRender(); mzListMsg('Se volvió a poner ' + gone.map(([, it]) => mzLabel(it)).join('; ') + '.');
      });
    } else mzListMsg(parts.join(' ') || 'Se guardó «' + nw + '».');
    mzGFocus(left ? nw : g, '.row-mb');
  });
  /* quitar el que se practica (si no tiene grupo, es la forma de borrarlo) */
  const delQ = (on) => { $('mzDelQ').hidden = !on; $('mzDel').parentNode.hidden = on; };
  $('mzDel').addEventListener('click', () => {
    const it = mz.it; if (!it || !mzLoad().includes(it)) return;
    if (trashSure($('mzDel'), 'Quitar de Memorizar')) $('mzDelOk').click();   /* dos toques: el primero pregunta en el botón */
  });
  $('mzDelNo').addEventListener('click', () => { delQ(false); $('mzDel').focus(); });
  $('mzDelQ').addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); $('mzDelNo').click(); } });
  $('mzDelOk').addEventListener('click', () => {
    delQ(false);
    const it = mz.it; if (!it || !mzLoad().includes(it)) return;
    $('mzX').click();
    if (li.open) mzRemove(it); else { const L = mzLoad(), i = L.indexOf(it); if (i >= 0) { L.splice(i, 1); mzStore(); toast('Se quitó ' + mzLabel(it) + ' de Memorizar.'); } }
  });
  $('mzVerSel').addEventListener('change', () => mzVerSet($('mzVerSel').value, $('mzVerSel')));
  $('mzEdBtn').addEventListener('click', () => mzEdOpen());
  {                                                      /* la ✓ (con cambios por guardar) y «Guardado» (lo que se guarda solo) */
    const vals = (box) => [...box.querySelectorAll('input')].map((i) => i.value.trim());
    dirtyWire(gd, 'mzGDX', () => JSON.stringify([$('mzGDName').value.trim(), ...vals(gdRows).filter(Boolean)]), () => $('mzGDF').requestSubmit());
    dirtyWire(ge, 'mzGEX', () => JSON.stringify([$('mzGEName').value.trim(), ...[...geRows.querySelectorAll('.mzgd-row')].map((r) => r.classList.contains('mzge-old')
      ? r.dataset.id + (r.classList.contains('gone') ? '-' : '+') + r.querySelector('.mzgd-n').value.trim() : vals(r).join('')).filter(Boolean)]), () => $('mzGEF').requestSubmit());
    dirtyWire(d, 'mzX', () => ($('mzEd').hidden ? '' : $('mzEdTx').value + '\n' + $('mzEdV').value), mzEdSave, [d, $('mzEd')],
      { sel: '#mzTitle', go: () => { mzEdClose(); $('mzTitle').click(); } });   /* el título (otro versículo), también */
    const op = $('mzOpts');
    op.addEventListener('change', (e) => { if (mz.it && mzLoad().includes(mz.it) && !e.target.closest('#mzDelR')) savedFlash(d); });
    op.addEventListener('click', (e) => { if (e.target.closest && e.target.closest('#mzSts button[data-s], #mzFewer, #mzMoreV') && mz.it && mzLoad().includes(mz.it)) savedFlash(d); });
  }
  $('mzPause').addEventListener('change', () => {
    const it = mz.it; if (!it || !mzLoad().includes(it)) return;
    if ($('mzPause').checked) it.pa = 1; else delete it.pa;
    mzStore(); mzMeta(); mzStSync(); if ($('mzList').open) mzListRender();
  });
  $('mzSts').addEventListener('keydown', (e) => {         /* flechas: otra etapa de la línea */
    const k = e.key, d = k === 'ArrowDown' || k === 'ArrowRight' ? 1 : k === 'ArrowUp' || k === 'ArrowLeft' ? -1 : 0; if (!d) return;
    const bs = [...$('mzSts').querySelectorAll('button')], i = bs.indexOf(document.activeElement); if (i < 0) return;
    e.preventDefault(); const n = bs[Math.max(0, Math.min(bs.length - 1, i + d))]; n.focus();
  });
  $('mzSts').addEventListener('click', (e) => {
    const b = e.target.closest('button[data-s]'), it = mz.it; if (!b || !it || !mzLoad().includes(it)) return;
    const old = { b: it.b, n: it.n, r: it.r, f: it.f, d: it.d, pa: it.pa };
    if (!mzStageSet(it, b.dataset.s)) return;
    mzStore(); mzMeta(); mzStSync();
    if ($('mzList').open) mzListRender();
    const u = el('button', 'linkbtn', 'Deshacer'); u.type = 'button';
    u.addEventListener('click', () => {
      Object.assign(it, old); if (!old.pa) delete it.pa;
      mzStore(); mzMeta(); mzStSync(); if ($('mzList').open) mzListRender();
      const s0 = $('mzSts').querySelector('[aria-checked="true"]'); if (s0) s0.focus();
    });
    $('mzStH').append(' ', u);
  });
  const gIn = $('mzG'), nIn = $('mzNt');                 /* en la configuración del versículo: su grupo y su nota */
  const keepIt = () => {                                 /* si no estaba en la lista, al ponerle grupo o nota se agrega */
    const was = !!mz.it && mzLoad().includes(mz.it), it = mz.it && mzKeep(mz.it);
    if (mz.it && !it) mzMeta('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.');
    return it ? [it, was ? '' : ' Se agregó a «Memorizar».'] : [null, ''];
  };
  gIn.addEventListener('change', () => {
    const g = mzTxt(gIn.value, MZ_GMAX); gIn.value = g;
    if (!mz.it || g === (mz.it.g || '') && mzLoad().includes(mz.it)) return;
    if (!g && !mzLoad().includes(mz.it)) { delete mz.it.g; return; }
    const [it, add] = keepIt(); if (!it) return;
    if (g) { it.g = g; it.gt = Date.now(); mzShutSet(g, false); } else { delete it.g; delete it.gt; }
    mzStore(); mzOptsSync(); mzMeta((g ? 'Ahora está en el grupo «' + g + '».' : 'Ya no está en un grupo.') + add);
  });
  nIn.addEventListener('change', () => {
    const nt = mzTxt(nIn.value, MZ_NMAX); nIn.value = nt;
    if (!mz.it || nt === (mz.it.nt || '')) return;
    const [it, add] = keepIt(); if (!it) return;
    if (nt) it.nt = nt; else delete it.nt;
    mzStore(); mzMeta(add ? add.trim() : '');
  });
  for (const x of [gIn, nIn]) x.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); x.blur(); } });
  window.addEventListener('storage', (e) => { if (e.key === MZ_KEY) { MZ = null; tabSync(); if (li.open) mzListRender(); } });   /* otra pestaña */
}
