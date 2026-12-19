'use strict';
/* ---------- la hoja de un versículo ---------- */
let rdsCur = null, rdsStack = [];
const RDS_POS = /^(sustantivo|verbo|adjetivo|nombre|título|gentilicio)/;
function rdsMore(on) {
  const bx = $('rdsMoreBox'), bt = $('rdsMoreBtn'); bx.hidden = !on; bt.setAttribute('aria-expanded', String(!!on));
}
function rdSheetClose() { mkNoteFlush(); const d = $('rdSheet'); if (d.open) { if (d.close) d.close(); else d.removeAttribute('open'); } rdsCur = null; rdsStack = []; }
/* La hoja de un versículo: la misma en Estudio y en Lectura. o.ctx dice de dónde se abrió: 'rd' (un versículo de la
   Lectura), 'head' (el versículo que se estudia), 'row' (una cita de la lista: conexión, resultado de búsqueda o ficha)
   o 'in' (una conexión tocada en la misma hoja, o una nota de «Mis notas y marcadores»). o.tts: desde dónde leería la
   voz; o.meta: una línea bajo la cita; o.keep: no olvidar las hojas anteriores (para «‹»). */
function rdSheetOpen(v, e, span, note, o) {
  hintDone('vtap'); hintDone('vlong');
  o = o || {};
  const d = $('rdSheet'), ctx = o.ctx || 'rd', x = e - v;
  if (!o.keep) rdsStack = [];
  rdsCur = { v, e, span, ctx, tts: o.tts || span || null, meta: o.meta || '' };
  d.classList.toggle('mk-only', !!o.mk); d.classList.toggle('lite', !!o.lite);
  mkSheetSync(v);
  $('rdsTitle').textContent = refText(v, x);
  $('rdsBack').hidden = !rdsStack.length;
  const mt = $('rdsMeta'); mt.textContent = rdsCur.meta; mt.hidden = !rdsCur.meta;
  $('rdsSt').textContent = '';
  rdsFillText(v, x, true);                              /* siempre: en el teléfono, la hoja tapa el versículo de la página */
  const bl = pas.blocks, plain = pas.search == null && !pas.word && bl.length === 1, c = verseChap[v];
  const hg = ctx === 'head' && !rd.on ? $('listBody').querySelector('.ls-grp[data-v="' + v + '"]') : null;   /* el versículo que se estudia, en la página */
  $('rdsStudy').hidden = false;                          /* en Lectura, «Conexiones» (Estudio en este versículo); en Estudio, «Ver en el capítulo» (Lectura ahí) */
  $('rdsStudyT').textContent = rd.on ? 'Conexiones' : 'Ver en el capítulo'; $('rdsStudyN').textContent = '';
  rdsMore(false);
  $('rdsWordsSec').hidden = !!hg && !!hg.querySelector(':scope > .og');   /* sus palabras originales ya están abiertas en la página */
  if (hg && !o.mk && !note) {                            /* lo que ya se ve debajo del versículo no se repite en la hoja: */
    if (hg.querySelector(':scope > .lv-ntp')) { $('rdsNote').hidden = true; mkNoteLabel('x'); }   /* su nota: solo «Editar la nota» */
    if (hg.querySelector(':scope > .lv-stp')) $('rdsIn').hidden = true;   /* ni en qué estudios está */
  }
  if (ctx === 'rd' && rd.on && !o.mk && !note && $('listBody').querySelector('.rd-ntp[data-v="' + v + '"]')) {   /* en Lectura, su nota ya se ve debajo */
    $('rdsNote').hidden = true; mkNoteLabel('x');
  }
  $('rdsChap').hidden = !rd.on || (plain && bl[0].v0 === chapStart[c] && bl[0].v1 === chapStart[c] + chapVerses[c] - 1);   /* ya se lee el capítulo (en Estudio lo hace el botón de arriba) */
  const tt = rdsCur.tts;
  $('rdsListen').hidden = !TTS_OK || !tt || !tt.isConnected || !ttsItems().some((it) => it.e === tt);
  $('rdsRefsSec').hidden = ctx === 'head' && !rd.on;   /* en Estudio, sus conexiones ya están abajo */
  $('rdsRefsSec').classList.toggle('no-lab', rd.on);   /* en Lectura, el renglón «Conexiones» ya es su título */
  rdsFillRefs(v, e);
  const t = ogTest(v), wb = $('rdsWords'), wa = $('rdsWordsAll'), la = ogLangAttr(v);
  $('rdsWordsH').textContent = ogLang(v);
  wb.textContent = ''; wb.dir = t === 'H' ? 'rtl' : 'ltr'; wa.hidden = true;
  wb.append(el('p', 'rds-wait', 'Cargando…'));
  if (t === 'H') ogHebFont();
  Promise.all([ogLex(t), ogBook(chapBook[verseChap[v]])]).then(() => {
    if (!rdsCur || rdsCur.v !== v) return;
    const L = OG.lex[t], picks = [];
    let total = 0;
    for (let k = v; k <= e; k++) for (const w of ogWords(k)) {
      total++;
      const en = L.e[w.ids[w.mi]], pos = en ? L.pos[en[3]] || '' : '';
      if (picks.length < 8 && RDS_POS.test(pos)) picks.push([k, w]);
    }
    wb.textContent = '';
    for (const [k, w] of picks) {
      const wo = w.o.split('/').join('').replace(/[\s,.;:·\u0387\u037e\u05be\u05c3]+$/u, '');   /* sin la puntuación del final */
      const b = el('button', 'rds-w'), o = el('span', 'rds-wo', wo), g = el('span', 'rds-wg', w.g);
      b.type = 'button'; o.lang = la; o.dir = t === 'H' ? 'rtl' : 'ltr'; g.dir = 'ltr';
      b.append(o, g); b.setAttribute('aria-label', wo + ', ' + w.tr + ': ' + w.g);
      b.addEventListener('click', () => { rdSheetClose(); ogShow(k, w.i); });
      wb.append(b);
    }
    if (!picks.length) wb.append(el('p', 'rds-wait', 'Sin palabras originales para este versículo.'));
    wa.hidden = total <= picks.length; wa.textContent = 'Las ' + total + ' palabras';
  }, () => { if (rdsCur && rdsCur.v === v) { wb.textContent = ''; wb.append(el('p', 'rds-wait', 'No se pudieron cargar las palabras originales. Revisa la conexión.')); } });
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
  d.scrollTop = 0; d.classList.remove('scrolled');
  if (note) mkNoteEdit();
}
/* sus conexiones más votadas (las tres primeras), con su texto: si todavía no han llegado, «Cargando las conexiones…» y
   se ponen al llegar; el texto de cada una, cuando llega el de toda la Biblia */
function rdsFillRefs(v, e) {
  const ul = $('rdsRefs'), here = () => !!rdsCur && rdsCur.v === v && rdsCur.e === e && $('rdSheet').open;
  ul.textContent = '';
  if (refsState !== 'ready') {
    $('rdsAll').hidden = true; $('rdsStudyN').textContent = '';
    const bad = rdsCur.refsBad;
    ul.append(el('li', 'rds-none', bad ? 'No se pudieron cargar las conexiones. Revisa la conexión.' : 'Cargando las conexiones…'));
    if (!bad) loadRefs(true).then(() => { if (here()) rdsFillRefs(v, e); }, () => { if (here()) { rdsCur.refsBad = true; rdsFillRefs(v, e); } });
    return;
  }
  const raw = pasItems([{ v0: v, v1: e }]), tipOn = tipState === 'ready';
  const items = (tipOn ? raw.filter((it) => state.kinds[it.k || 0]) : raw).sort((a, b) => b.votes - a.votes);
  const seen = new Set(), top = [];
  for (const it of items) { const k = it.ov + ':' + it.ox; if (seen.has(k)) continue; seen.add(k); if (top.length < 3) top.push(it); }
  for (const it of top) {
    const full = refText(it.ov, it.ox), li = el('li'), a = el('a'), h = el('span', 'rds-rh'), kt = KBY[it.k || 0] ? KBY[it.k || 0].tag : '';
    a.href = hashFor(it.ov, it.ox);
    h.append(el('b', null, full), el('span', null, plural(it.votes, 'voto', 'votos') + (kt ? ' · ' + kt : '')));
    a.append(h, el('span', 'rds-rt', vstate === 'ready' ? passageText(it.ov, it.ox) : ''));
    a.addEventListener('click', (ev) => {                 /* tocar una conexión abre la suya en la misma hoja; «‹» regresa */
      if (ev.button !== 0 || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
      ev.preventDefault(); mkNoteFlush();
      rdsStack.push(rdsCur);
      rdSheetOpen(it.ov, it.ov + it.ox, null, false, { ctx: 'in', keep: true, meta: 'Conexión de ' + refText(v, e - v) + ' · ' + plural(it.votes, 'voto', 'votos') });
    });
    li.append(a); ul.append(li);
  }
  if (!top.length) ul.append(el('li', 'rds-none', 'No tiene conexiones con ' + plural(minVotes(), 'voto', 'votos') + ' o más.'));
  const all = $('rdsAll'); all.hidden = rd.on || !items.length || (items.length <= top.length && rdsCur.ctx === 'head'); all.textContent = 'Ver las ' + fmt(items.length);
  if (rd.on) $('rdsStudyN').textContent = items.length ? fmt(items.length) : '';   /* las mismas que en Estudio */
  if (vstate !== 'ready' && top.length) loadVerseText().then(() => { if (here() && vstate === 'ready') rdsFillRefs(v, e); });
}
/* el texto del versículo o del pasaje (con «Las dos», también el de la BES) */
function rdsFillText(v, x, show) {
  const box = $('rdsTxt'); box.textContent = ''; box.hidden = !show;
  if (!show) return;
  const k = mainVer(), bs = verPref !== 'ambas' ? booksOf(v, v + x) : null, here = () => rdsCur && rdsCur.v === v && rdsCur.e === v + x;
  if (bs ? !(hasBooks(k, bs) && wjSettled) : vstate !== 'ready') {   /* en una sola versión, basta con su libro */
    box.append(el('p', 'rds-wait', 'Cargando el texto…'));
    (bs ? Promise.all([loadBooks(k, bs, true), wjLoad().catch(() => null)]) : loadVerseText()).then(() => { if (here()) rdsFillText(v, x, true); },
      () => { if (here()) { box.textContent = ''; box.append(el('p', 'rds-wait', 'No se pudo cargar el texto. Revisa la conexión.')); } });
    return;
  }
  const p = el('p', 'rds-tx'); p.append(stTextNodes(v, x, 14));
  if (rdTwo()) p.prepend(el('span', 'rds-tl', 'RV1909'));
  box.append(p);
  if (rdTwo()) {
    const q = el('p', 'rds-tx'), end = Math.min(TOTAL - 1, v + x);
    q.append(el('span', 'rds-tl', 'BES'));
    let n = 0;
    for (let i = v; i <= end; i++) {
      const t = VT.bes[i]; if (!t) continue;
      if (n >= 14) { q.append(' […]'); break; }
      if (n++) q.append(' ');
      if (x > 0) q.append(el('span', 'std-vn', rowLabel(i, i, verseChap[v])));
      q.append(wjNodes('bes', i, [t]));
    }
    box.append(q);
  }
}
/* la barrita (o el encabezado) de la hoja: deslizarla hacia abajo la cierra; si no se baja lo suficiente, regresa */
function wireSheetDrag() {
  const d = $('rdSheet'), top = d.querySelector('.rds-top');
  let id = null, y0 = 0, dy = 0, pts = [];
  const reset = () => { d.style.transition = ''; d.style.transform = ''; d.style.removeProperty('--rds-drag'); };
  top.addEventListener('pointerdown', (e) => {
    if (id !== null || (e.pointerType === 'mouse' && e.button !== 0) || e.target.closest('button, a, input, textarea')) return;   /* «×» y «‹» siguen siendo botones */
    id = e.pointerId; y0 = e.clientY; dy = 0; pts = [[e.timeStamp, e.clientY]];
    try { top.setPointerCapture(id); } catch (_) { /* sin captura */ }
    d.style.transition = 'none';
  });
  top.addEventListener('pointermove', (e) => {
    if (e.pointerId !== id) return;
    dy = Math.max(0, e.clientY - y0);
    d.style.transform = dy ? 'translateY(' + dy + 'px)' : '';
    d.style.setProperty('--rds-drag', String(Math.min(1, dy / Math.max(1, d.offsetHeight))));
    pts.push([e.timeStamp, e.clientY]); if (pts.length > 5) pts.shift();
  });
  const end = (e) => {
    if (e.pointerId !== id) return;
    id = null;
    const a = pts[0], b = pts[pts.length - 1], vel = b[0] > a[0] ? (b[1] - a[1]) / (b[0] - a[0]) : 0, h = d.offsetHeight;   /* px/ms */
    if (e.type === 'pointerup' && (dy > Math.min(140, h * 0.3) || (vel > 0.5 && dy > 24))) {   /* lo bastante abajo, o un tirón rápido: se cierra */
      d.style.transition = 'transform .18s ease-in'; d.style.transform = 'translateY(' + (h + 24) + 'px)'; d.style.setProperty('--rds-drag', '1');
      setTimeout(() => { rdSheetClose(); reset(); }, 180);
    } else if (dy) {
      d.style.transition = 'transform .2s ease-out'; d.style.transform = ''; d.style.removeProperty('--rds-drag');
      setTimeout(reset, 220);
    } else reset();
  };
  top.addEventListener('pointerup', end);
  top.addEventListener('pointercancel', end);
  d.addEventListener('scroll', () => d.classList.toggle('scrolled', d.scrollTop > 2), { passive: true });   /* una línea bajo el encabezado fijo */
}
function rdsCloseAll() { rdSheetClose(); for (const id of ['mkList', 'stList', 'stDlg', 'stPick']) stDlgHide($(id)); }
