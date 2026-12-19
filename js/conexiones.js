'use strict';
/* ---------- lista de conexiones del capítulo, agrupada por versículo ---------- */
const ls = { sort: 'votos', book: 'all', cur: null, open: true, view: null, mode: 'txt', showAll: new Set(), full: false };
/* open: «Expandir/Contraer todo» se conserva al reordenar o filtrar; book: 'all', 'g:<sección>' o 'b:<libro>';
   mode: la vista de las búsquedas nuevas, 'txt' (con textos) al abrir la página o la última elegida en el menú ⋮;
   view: la vista elegida para el resultado actual (la conservan las flechas y «Volver»), o null para seguir a mode; showAll: versículos con «Ver las N» abierto */
const nav = { stack: [], fwd: [] };                    /* stack: de dónde se vino, para «←»; fwd: lo que se dejó al volver, para «→» */
const pas = { blocks: [], text: '', search: null, word: null, label: null };   /* consulta actual de «Pasajes»; search: palabras buscadas (o null);
                                                         word: concordancia de un número Strong ({ s: 'H1121' }); label: cómo se nombra en «← volver» */
let lsQueued = false;
function scheduleLista() { if (lsQueued) return; lsQueued = true; requestAnimationFrame(() => { lsQueued = false; renderLista(); }); }
const refreshView = () => scheduleLista();

/* referencias de los versículos consultados. g = versículo consultado bajo el que se muestra; si el lado propio es un
   rango (mx), va bajo el primer versículo consultado que cae dentro. Una conexión entre dos versículos consultados sale en ambos. */
function pasItems(blocks) {
  if (refsState !== 'ready') return [];                 /* (quien la llama espera a loadRefs) */
  const minV = minVotes(), mask = new Uint8Array(TOTAL);
  for (const b of blocks) mask.fill(1, b.v0, b.v1 + 1);
  const pre = new Int32Array(TOTAL + 1), nxt = new Int32Array(TOTAL + 1);
  for (let i = 0; i < TOTAL; i++) pre[i + 1] = pre[i] + mask[i];
  nxt[TOTAL] = -1; for (let i = TOTAL - 1; i >= 0; i--) nxt[i] = mask[i] ? i : nxt[i + 1];
  const out = [];
  for (let i = 0; i < nrefs; i++) {
    if (rv[i] < minV) continue;
    const a = rf[i], b0 = rt[i], e = Math.min(TOTAL - 1, b0 + rr[i]);
    const fromHit = mask[a] === 1, toHit = pre[e + 1] - pre[b0] > 0;
    if (!fromHit && !toHit) continue;
    const ty = typeOf(cf[i], ct[i]);
    if (fromHit) out.push({ g: a, mv: a, mx: 0, ov: b0, ox: rr[i], oc: ct[i], votes: rv[i], type: ty, k: tk[i] });
    if (toHit) out.push({ g: nxt[b0], mv: b0, mx: rr[i], ov: a, ox: 0, oc: cf[i], votes: rv[i], type: ty, k: tk[i] });
  }
  for (let i = 0; i < qN; i++) {                        /* dentro de un mismo capítulo */
    if (qv[i] < minV) continue;
    const a = qf[i], b0 = qt[i], e = Math.min(TOTAL - 1, b0 + qr[i]);
    const fromHit = mask[a] === 1, toHit = pre[e + 1] - pre[b0] > 0;
    if (!fromHit && !toHit) continue;
    const ch = verseChap[a], ty = typeOf(ch, ch);
    if (fromHit) out.push({ g: a, mv: a, mx: 0, ov: b0, ox: qr[i], oc: ch, votes: qv[i], type: ty, same: true, k: qk[i] });
    if (toHit) out.push({ g: nxt[b0], mv: b0, mx: qr[i], ov: a, ox: 0, oc: ch, votes: qv[i], type: ty, same: true, k: qk[i] });
  }
  return out;
}
/* ¿palabras del texto en vez de una cita? Entre comillas, siempre; sin números, si no es el nombre de un libro
   («Romanos», «Judas», «San Juan» siguen siendo citas). Devuelve las palabras o null. */
const QUOTED = /^\s*["“«']\s*(.*?)\s*["”»']\s*$/;
function textQuery(raw) {
  const t = String(raw || '').trim(), m = QUOTED.exec(t);
  if (m) return m[1].trim() || null;
  if (!t || /\d/.test(t)) return null;
  const q = normQuery(t);
  if (!q || (q.indexOf(' ') < 0 && resolveBook(q) >= 0)) return null;
  if (parsePassages(t).blocks.length) return null;
  return t.replace(/\s+/g, ' ');
}
function runPassages(text, opts) {
  const wq = wordQuery(text);
  if (wq) return runWord(wq, opts || {});
  const sq = textQuery(text);
  if (sq) return runSearch(sq, opts || {});
  const o = opts || {}, r = parsePassages(text, true), msg = $('jumpMsg');
  if (!r.blocks.length) {
    msg.textContent = r.errors.length ? r.errors.join(' ') : 'Escribe al menos un pasaje; por ejemplo, «Juan 3» o «Juan 3:16».';
    if (r.errors.length && !/\d/.test(text)) msg.textContent += ' Si buscabas esa palabra en el texto, escríbela entre comillas: "' + String(text).trim() + '".';
    msg.classList.add('err');
    return false;
  }
  pas.blocks = r.blocks; pas.text = pasLabel(r.blocks); pas.search = null; pas.word = null; pas.label = null; pas.focus = !o.restore && rd.on;   /* (Lectura: ir al primer versículo, salvo al volver atrás; en Estudio no queda pendiente para cuando se cambie a Lectura) */
  msg.textContent = r.errors.concat(r.notes).join(' '); msg.classList.toggle('err', r.errors.length > 0);
  if (!r.errors.length) $('jump').value = pas.text;     /* el texto buscado, ya corregido; si hubo un error, queda el original */
  syncClear();
  if (ls.book.startsWith('b:')) ls.book = 'all';        /* un libro suelto se quita con cada pasaje nuevo; las secciones se conservan */
  if (o.restore) { ls.showAll = new Set(o.restore.showAll); ls.view = o.restore.view; ls.open = o.restore.open; }
  else { ls.showAll = new Set(); ls.open = true; if (!o.keepView) ls.view = null; }   /* una búsqueda nueva sigue la vista elegida (mode) */
  if (o.clearNav) { nav.stack = []; nav.fwd = []; }
  state.sel = verseChap[r.blocks[0].v0];
  renderLista();
  if (!o.noHash) syncHash();
  return true;
}
/* un capítulo completo (en libros de un solo capítulo, solo el nombre: «Judas 1» sería el versículo 1) */
function goChapter(c) {
  c = Math.max(0, Math.min(NCH - 1, c | 0));
  const b = chapBook[c];
  runPassages(BOOKS[b][4] === 1 ? BOOKS[b][0] : chapLabel(c), { keepView: true });
}
function goVerse(v) { runPassages(refText(Math.max(0, Math.min(TOTAL - 1, v | 0)), 0), { keepView: true }); }
/* flechas: con un solo versículo van al anterior o al siguiente; si no, al capítulo anterior o al siguiente */
function step(d) { const cur = ls.cur; if (cur && cur.step === 'verse') goVerse(pas.blocks[0].v0 + d); else goChapter(state.sel + d); }

/* ---------- ir a un pasaje y volver ----------
   «Ir» agrega una entrada al historial del navegador (así también funciona su botón de atrás) y guarda dónde estabas. */
const navSnap = () => ({ text: pas.text, label: pas.label, y: window.scrollY, showAll: [...ls.showAll], view: ls.view, open: ls.open });
function setHash(h, push) {
  try {
    if (push) history.pushState({ cdb: 1 }, '', h); else history.replaceState(history.state, '', h);
  } catch (_) {
    try { if (push) location.hash = h; else location.replace(h); } catch (e) { /* sin enlace */ }
  }
}
function scrollToResults() {
  const r = $('resCard').getBoundingClientRect();
  if (r.top < 0 || r.top > window.innerHeight * 0.6) window.scrollTo(0, Math.max(0, window.scrollY + r.top - 8));
}
function syncBack() {
  const b = $('lsBack'), f = $('lsFwd'), top = nav.stack[nav.stack.length - 1], nx = nav.fwd[nav.fwd.length - 1];
  const on = pas.blocks.length > 0 || pas.search != null || !!pas.word;
  b.hidden = !top || !on; f.hidden = !nx || !on;
  if (top) { const n = top.label || top.text; b.textContent = '← ' + n; b.title = 'Volver a ' + n; b.setAttribute('aria-label', 'Volver a ' + n); }
  if (nx) { const n = nx.label || nx.text; f.textContent = n + ' →'; f.title = 'Avanzar a ' + n; f.setAttribute('aria-label', 'Avanzar a ' + n); }
  b.parentNode.classList.toggle('two', !b.hidden && !f.hidden);
}
function goTo(text) {
  if (!ready || !text) return;
  const r = parsePassages(text, true);
  if (!r.blocks.length) return;
  const canon = pasLabel(r.blocks);
  if (canon === pas.text) { scrollToResults(); return; }
  const had = !!pas.text;
  if (had) { nav.stack.push(navSnap()); if (nav.stack.length > 60) nav.stack.shift(); }
  if (!runPassages(canon, { noHash: true })) { if (had) nav.stack.pop(); syncBack(); return; }
  nav.fwd = [];                                         /* un camino nuevo: lo que había adelante ya no sigue */
  setHash('#' + pasHash(pas.blocks), true);
  scrollToResults();
  syncBack();
}
/* concordancia de un número Strong, como «ir» a un pasaje (agrega una entrada al historial) */
function goWord(s, id) {
  if (!ready || !s) return;
  if (pas.word && pas.word.s === s) { scrollToResults(); return; }
  const had = !!pas.text;
  if (had) { nav.stack.push(navSnap()); if (nav.stack.length > 60) nav.stack.shift(); }
  runWord(s, { noHash: true, id });
  nav.fwd = [];
  setHash('#palabra=' + s, true);
  scrollToResults();
  syncBack();
}
function restoreFrom(top) {
  runPassages(top.text, { restore: top });
  window.scrollTo(0, top.y);
  requestAnimationFrame(() => window.scrollTo(0, top.y));
  syncBack();
}
/* volver: lo que se deja queda para «→» */
function backTo(top) {
  nav.fwd.push(navSnap()); if (nav.fwd.length > 60) nav.fwd.shift();
  nav.stack.pop(); restoreFrom(top);
}
function goBack() {
  const top = nav.stack[nav.stack.length - 1];
  if (!top) return;
  let st = null; try { st = history.state; } catch (_) { /* sin historial */ }
  if (st && st.cdb) {                                   /* la entrada actual la agregó «ir»: atrás vuelve al pasaje anterior */
    history.back();
    setTimeout(() => { if (nav.stack[nav.stack.length - 1] === top) backTo(top); }, 700);
  } else backTo(top);
}
/* avanzar a lo que se dejó al volver, en el mismo lugar de la lista */
function goForward() {
  const nx = nav.fwd.pop();
  if (!nx) return;
  nav.stack.push(navSnap()); if (nav.stack.length > 60) nav.stack.shift();
  runPassages(nx.text, { restore: nx, noHash: true });
  setHash(curHash(), true);
  window.scrollTo(0, nx.y);
  requestAnimationFrame(() => window.scrollTo(0, nx.y));
  syncBack();
}
function onHashChange() {
  if (location.hash === '#fuentes') { openSources(); return; }
  if (ADD_RE.test(location.hash)) { addOpen(); return; }
  if (/^#estudio=/.test(location.hash)) { stFromHash(); return; }
  if (/^#memorizar=/.test(location.hash)) { mzFromHash(); return; }
  if (/^#[me]=/.test(location.hash)) { linkOpen(); return; }
  const pt = pasHashText(); if (!pt) return;
  const hm = hashMode(), mch = !!hm && (hm === 'lectura') !== rd.on;   /* …/lectura o …/estudio */
  if (mch) setMode(hm === 'lectura', false);
  const wq = wordQuery(pt), sq = wq ? null : textQuery(pt), r = sq || wq ? null : parsePassages(pt, true);
  const canon = wq || (sq ? '«' + sq + '»' : r.blocks.length ? pasLabel(r.blocks) : '');
  if (!canon || canon === pas.text) { if (mch && canon) renderLista(); return; }
  const top = nav.stack[nav.stack.length - 1], nx = nav.fwd[nav.fwd.length - 1];
  if (top && top.text === canon) { backTo(top); return; }                                /* atrás */
  if (nx && nx.text === canon) {                                                           /* adelante, con el botón del navegador */
    nav.fwd.pop(); nav.stack.push(navSnap()); if (nav.stack.length > 60) nav.stack.shift();
    restoreFrom(nx); return;
  }
  nav.fwd = [];
  if (pas.text) { nav.stack.push(navSnap()); if (nav.stack.length > 60) nav.stack.shift(); }   /* enlace nuevo o cambiado a mano */
  runPassages(canon);
  scrollToResults();
  syncBack();
}
/* fila de la RV1909 que contiene al versículo v (a veces junta varios versículos de la King James) */
function rowAt(v) {                                    /* (antes de que llegue todo, con lo que hay: la hoja de un versículo) */
  const T = vtext || txOf(mainVer()) || [];
  let s = v; while (s > 0 && !T[s] && v - s < 14) s--;
  let j = s + 1; while (j < TOTAL && !T[j]) j++;
  return { s, e: j - 1, text: T[s] || '' };
}
function ownTag(mv, mx) {
  const e = Math.min(TOTAL - 1, mv + mx), c1 = verseChap[mv], c2 = verseChap[e];
  return verseNo(mv) + '–' + (c2 === c1 ? '' : chapNum[c2] + ':') + verseNo(e);
}
function fillOwn(span) {
  const v = +span.dataset.v, r = rowAt(v), two = verPref === 'ambas' && span.classList.contains('lv-vt');
  span.textContent = '';
  const nx = span.nextElementSibling;
  if (nx && nx.classList.contains('lv-vt2')) nx.remove();
  if (!r.text) return;
  if (two) span.append(el('span', 'vt-lb', 'RV1909'));
  if (r.s !== v || r.e !== v) span.append(el('em', null, rowLabel(r.s, r.e, verseChap[v])));
  span.append(wjNodes(mainVer(), r.s, [r.text]));
  if (two && VT.bes) {                                  /* «Las dos»: la BES debajo, con los mismos versículos */
    const p = el('p', 'lv-vt2');
    p.append(el('span', 'vt-lb', 'BES'));
    for (let i = r.s; i <= r.e; i++) {
      if (r.e > r.s) p.append(el('sup', null, rowLabel(i, i, verseChap[v])));
      p.append(wjNodes('bes', i, [VT.bes[i]]), i < r.e ? ' ' : '');
    }
    span.after(p);
  }
  if (span.classList.contains('lv-vt')) { const x = mkGet(v); vtNote(span, v, !!(x && x.n && x.n.trim()), false); vtStudy(span, v, stCovers(v), false); }
}
function vtNote(vt, v, has, on) {                     /* el ícono de la nota al final del texto del versículo (en Estudio) */
  let a = vt.querySelector(':scope > .lv-vnt');
  if (!has || vt.classList.contains('wait')) { if (a) a.remove(); return; }
  if (!a) {
    a = el('a', 'lv-vnt'); a.innerHTML = NOTE_SVG; a.href = '#'; a.setAttribute('role', 'button'); a.dataset.v = String(v);
    a.setAttribute('aria-label', 'Tu nota en ' + refText(v, 0)); vt.append('\u00a0', a);
  } else if (a !== vt.lastElementChild) vt.append(a);
  a.setAttribute('aria-expanded', String(!!on));
}
function vtStudy(vt, v, has, on) {                    /* el ícono de «está en un estudio», al final del texto, después del de la nota */
  let a = vt.querySelector(':scope > .lv-vst');
  if (!has || vt.classList.contains('wait')) { if (a) a.remove(); return; }
  if (!a) {
    a = el('a', 'lv-vst'); a.innerHTML = LV_ST_ICON; a.href = '#'; a.setAttribute('role', 'button'); a.dataset.v = String(v);
    a.setAttribute('aria-label', 'En qué estudios está ' + refText(v, 0));
  }
  if (a !== vt.lastElementChild) vt.append(a);
  a.setAttribute('aria-expanded', String(!!on));
}
const fillOwnAll = () => document.querySelectorAll('#listBody .ls-vt').forEach(fillOwn);
function listRef(it) {
  const li = el('li');
  if (it.mx > 0) {
    const tg = ownTag(it.mv, it.mx), o = el('span', 'ls-own');
    o.title = 'Esta conexión abarca los versículos ' + tg + ' de ' + chapLabel(verseChap[it.mv]) + '.';
    const vis = el('span', null, tg + ' ↔'); vis.setAttribute('aria-hidden', 'true');
    o.append(vis, el('span', 'sr', 'Versículos ' + tg + ' de este capítulo, conectados con '));
    li.append(o);
  }
  const a = citeLink(it.oc, it.ov, it.ox);
  a.dataset.pv = String(it.mv); a.dataset.px = String(it.mx);       /* para comparar con el versículo del capítulo */
  if (it.g !== undefined && it.mx > 0 && it.g !== it.mv) a.dataset.gv = String(it.g);
  a.classList.add('ls-ref');
  a.dataset.k = String(it.k || 0);     /* clase de la conexión (cita, paralelo, eco verbal o temática) */
  a.append(el('small', null, fmt(it.votes)), el('span', 'sr', it.votes === 1 ? ' voto' : ' votos'));
  if (tipState === 'ready' && it.k) a.append(tagFor(it.k));
  li.append(a);
  return li;
}
const activeFilters = () => (state.kinds.every(Boolean) || tipState !== 'ready' ? 0 : 1) + (ls.book !== 'all' ? 1 : 0) + (state.minIdx !== DEFAULTS.minIdx ? 1 : 0);
/* «Quitar filtros»: votos mínimos, relación y libros como al abrir la página */
function resetFilters() {
  const fromPanel = document.activeElement === $('fltReset');
  state.minIdx = DEFAULTS.minIdx; $('votes').value = String(DEFAULTS.minIdx); renderPlotHead();
  state.kinds.fill(true); ls.book = 'all';
  renderKinds(); renderLista();
  if (fromPanel) $('fltBtn').focus();
  sr.textContent = 'Filtros quitados.';
}
function syncFlt() {
  const n = activeFilters();
  $('fltFoot').hidden = !n;
  const fb = $('fltBtn');
  fb.textContent = 'Filtros';
  if (n) { const c = el('span', 'flt-n', '(' + n + ')'); c.setAttribute('aria-hidden', 'true'); fb.append(c, el('span', 'sr', n === 1 ? ' (1 activo)' : ' (' + n + ' activos)')); }
  $('fltBtn').title = n ? (n === 1 ? 'Hay 1 filtro activo' : 'Hay ' + n + ' filtros activos') : 'Votos mínimos, relación y libros';
  fshSyncAll(n);
}
/* ---------- filtros en una hoja desde abajo ----------
   El embudo de la barra (con el número de filtros activos) la abre; los cambios se ven al momento en la lista.
   Debajo de la barra, un chip por filtro activo; su × lo quita. */
const FSH_BOOKS = [['all', 'Toda la Biblia'], ['g:at', 'AT'], ['g:nt', 'NT'], ['g:evan', 'Evangelios']];
function fshKindsText() {                              /* «Sin temáticas» o «Solo citas y paralelos» */
  const off = KINDS.filter((k) => !state.kinds[k.id]), on = KINDS.filter((k) => state.kinds[k.id]);
  return off.length === 1 ? 'Sin ' + off[0].plural : 'Solo ' + joinY(on.map((k) => k.plural));
}
function fshSyncAll(n) {
  const fb = $('rdFlt'); if (!fb) return;
  const c = $('rdFltN'); c.textContent = n ? String(n) : ''; c.hidden = !n;
  const lab = n ? 'Filtros (' + (n === 1 ? '1 activo' : n + ' activos') + ')' : 'Filtros';
  fb.setAttribute('aria-label', lab); fb.title = lab;
  const box = $('fltChips'); box.textContent = '';
  const chip = (t, f, lab2) => { const b = el('button', 'flt-chip'); b.type = 'button'; b.append(el('span', null, t), el('i', null, '×')); b.setAttribute('aria-label', 'Quitar el filtro: ' + (lab2 || t)); b.addEventListener('click', f); box.append(b); };
  if (state.minIdx !== DEFAULTS.minIdx) chip('Votos ' + minVotes() + '+', () => fshVotes(DEFAULTS.minIdx), minVotes() + ' votos o más');
  if (tipState === 'ready' && !state.kinds.every(Boolean)) chip(fshKindsText(), () => { state.kinds.fill(true); renderKinds(); refreshView(); });
  if (ls.book !== 'all') chip(bookLabel(ls.book), () => fshBook('all'));
  box.hidden = !n;
  if ($('fltSh').open) fshSync();
}
function fshVotes(i) { state.minIdx = i; $('votes').value = String(i); renderPlotHead(); refreshView(); }
function fshBook(k) { const sb = $('lsBook'); ls.book = k; if ([...sb.options].some((o) => o.value === k)) sb.value = k; renderLista(); }
function fshSync() {
  for (const b of $('fshSort').children) b.setAttribute('aria-checked', String(b.dataset.v === ls.sort));
  for (const b of $('fshVot').children) b.setAttribute('aria-checked', String(+b.dataset.i === state.minIdx));
  const kb = $('fshKind'); kb.textContent = ''; $('fshKindBox').hidden = tipState !== 'ready';
  for (const k of KINDS) {
    const b = el('button', 'fsh-c'); b.type = 'button'; b.dataset.k = String(k.id); b.setAttribute('aria-pressed', String(state.kinds[k.id]));
    b.title = k.name + ': ' + k.txt;
    if (k.tag) b.append(el('span', 'km k' + k.id));
    b.append(el('span', null, k.name), el('small', null, fmt(kindCounts[k.id])));
    kb.append(b);
  }
  const sb = $('lsBook'), opt = (v) => [...sb.options].find((o) => o.value === v), num = (o) => { const m = o && /\((\d[\d\s.,]*)\)\s*$/.exec(o.textContent); return m ? m[1] : ''; };
  const bb = $('fshBook'); bb.textContent = '';
  for (const [v, name] of FSH_BOOKS) {
    const o = opt(v); if (!o && ls.book !== v) continue;
    const b = el('button', 'fsh-c'); b.type = 'button'; b.dataset.b = v; b.setAttribute('aria-pressed', String(ls.book === v));
    b.append(el('span', null, name)); const nn = num(o); if (nn) b.append(el('small', null, nn));
    bb.append(b);
  }
  const other = !FSH_BOOKS.some(([v]) => v === ls.book);   /* otro libro o sección: el chip «Elegir libros…» lo dice y queda marcado */
  const wrap = el('label', 'fsh-c fsh-sel'); wrap.setAttribute('aria-pressed', String(other));
  const sel = sb.cloneNode(true); sel.removeAttribute('id'); sel.value = ls.book;
  const first = new Option('Elegir libros…', ''); sel.insertBefore(first, sel.firstChild); if (!other) sel.value = '';
  wrap.append(el('span', null, other ? bookLabel(ls.book) : 'Elegir libros…'), sel);
  sel.setAttribute('aria-label', 'Elegir libros');
  sel.addEventListener('change', () => { if (sel.value) fshBook(sel.value); });
  bb.append(wrap);
  const n = ls.cur && ls.cur.items ? ls.cur.items.length : 0;
  $('fshGo').textContent = n === 1 ? 'Ver 1 resultado' : 'Ver ' + fmt(n) + ' resultados';
  $('fshClr').disabled = !activeFilters();
}
function fshOpen() {
  const d = $('fltSh'); setMenu(false); hideVtip(); fshSync();
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
}
function fshClose() { const d = $('fltSh'); d.style.transform = ''; if (d.close) d.close(); else d.removeAttribute('open'); }
function wireFsh() {
  const d = $('fltSh');
  $('rdFlt').addEventListener('click', fshOpen);
  $('fshGo').addEventListener('click', () => { fshClose(); scrollToResults(); });
  $('fshClr').addEventListener('click', () => { resetFilters(); fshSync(); });
  $('fshKindI').addEventListener('click', () => { fshClose(); openSources(); });
  $('fshSort').addEventListener('click', (e) => { const b = e.target.closest('button'); if (!b || b.dataset.v === ls.sort) return; $('lsort').value = b.dataset.v; $('lsort').dispatchEvent(new Event('change')); fshSync(); });
  $('fshVot').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) fshVotes(+b.dataset.i); });
  $('fshKind').addEventListener('click', (e) => { const b = e.target.closest('.fsh-c'); if (!b) return; const r = $('kinds').querySelector('.chip[data-k="' + b.dataset.k + '"]'); if (r) r.click(); fshSync(); });
  $('fshBook').addEventListener('click', (e) => { const b = e.target.closest('button.fsh-c'); if (b) fshBook(b.dataset.b); });
  d.addEventListener('click', (e) => { if (e.target === d) fshClose(); });      /* tocar fuera: se cierra */
  let y0 = null, dy = 0;                                 /* deslizar hacia abajo desde arriba de la hoja: se cierra */
  const top = d.querySelector('.fsh-top');
  top.addEventListener('touchstart', (e) => { y0 = e.touches[0].clientY; dy = 0; d.style.transition = 'none'; }, { passive: true });
  top.addEventListener('touchmove', (e) => { if (y0 == null) return; dy = Math.max(0, e.touches[0].clientY - y0); d.style.transform = 'translateY(' + dy + 'px)'; }, { passive: true });
  const end = () => { if (y0 == null) return; y0 = null; d.style.transition = ''; if (dy > 80) fshClose(); else d.style.transform = ''; };
  top.addEventListener('touchend', end); top.addEventListener('touchcancel', end);
}
/* la × del buscador solo aparece cuando hay texto */
function syncClear() { $('jumpClear').hidden = !$('jump').value; }
function syncCopy() {
  if (rd.on) {
    const b = $('lsCopy'), ok = vstate === 'ready' && !!$('listBody').querySelector('.rd-v');
    b.disabled = !ok; b.title = ok ? 'Copiar el texto de la lectura, con la cita y los números de versículo' : 'Se activa cuando termina de cargar el texto.';
    return;
  }
  const b = $('lsCopy'), ok = !!(ls.cur && ls.cur.items.length) && vstate === 'ready';
  b.disabled = !ok;
  b.title = ok ? 'Copiar lista: todas las referencias según los filtros, con el texto de cada pasaje'
    : (vstate === 'error' ? 'No se pudo cargar el texto de los versículos.' : 'Se activa cuando termina de cargar el texto.');
}
const VIEW_ICONS = {
  txt: '<path d="M4 6h16M4 10h16M4 14h16M4 18h10"/>',
  chips: '<rect x="3.5" y="5" width="7" height="5" rx="1.5"/><rect x="13.5" y="5" width="7" height="5" rx="1.5"/><rect x="3.5" y="14" width="7" height="5" rx="1.5"/><rect x="13.5" y="14" width="7" height="5" rx="1.5"/>'
};
function syncViewItem() {
  const b = $('lsView'), cur = ls.cur, next = cur && cur.view === 'txt' && !cur.cmp ? 'chips' : 'txt';
  b.disabled = !cur;
  b.querySelector('span').textContent = next === 'txt' ? 'Ver con textos' : 'Ver compacto';
  b.querySelector('svg').innerHTML = VIEW_ICONS[next];
  syncFullItem();
}
/* «Contraer/Expandir todo» y la flecha de cada versículo */
function setGroup(g, open) { g.classList.toggle('closed', !open); for (const t of g.querySelectorAll('.ls-tog')) if (t.closest('.ls-grp') === g) t.setAttribute('aria-expanded', String(open)); }   /* también la de su copia fija */
function setAllGroups(open) {
  ls.open = open; hideVtip();
  document.querySelectorAll('#listBody .ls-grp').forEach((g) => setGroup(g, open));
  if (open) requestAnimationFrame(remeasure);
}
function toggleGroup(g) {
  hideVtip();
  const open = g.classList.contains('closed');
  setGroup(g, open);
  if (open) { if (g.classList.contains('lv')) requestAnimationFrame(() => measureRows(g)); }
  else if (g.getBoundingClientRect().top < RUNH) window.scrollTo(0, Math.max(0, g.getBoundingClientRect().top + window.scrollY - RUNH));
}

