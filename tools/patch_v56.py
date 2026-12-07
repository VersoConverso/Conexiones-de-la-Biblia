r"""v56: tocar un versículo o una cita abre su hoja (en Estudio y en Lectura); menú ⋮ por secciones; notas que se editan al tocarlas.
- La hoja del versículo es una sola: el texto (en las citas), «Ver sus conexiones», Leer capítulo, Escuchar, Copiar,
  Compartir, color, nota y estudio, sus conexiones más votadas (tocar una abre la suya; «‹» regresa) y sus palabras.
- Se abre al tocar: en Estudio, el versículo que se estudia (su texto o su cita), el «+», una conexión, un resultado de
  búsqueda o una ficha; en Lectura, cualquier parte de un versículo. Mantener presionado sigue copiando.
- El menú ⋮, por secciones: «Este pasaje», «Vista» (solo lo que sirve: contraer o expandir según cómo esté) y «Lo tuyo»;
  al final la letra, la versión y «Reportar un error».
- Tocar el texto de una nota la edita: en un estudio (o su descripción) y en «Mis notas y marcadores»."""
import os, re
W = '..'
s = open(f'{W}/index.v55_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

CHL = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M14.5 6l-6 6 6 6"/></svg>'
BOOK = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 5.5C6.5 4.5 9.5 4.6 12 6.2c2.5-1.6 5.5-1.7 8-.7V19c-2.5-1-5.5-.9-8 .7-2.5-1.6-5.5-1.7-8-.7z"/><path d="M12 6.2v13.5"/></svg>'
COPY = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1"/></svg>'
SHARE = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="18" cy="5.5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="M8.2 10.8l7.6-4.1M8.2 13.2l7.6 4.1"/></svg>'

# ================= la hoja =================
m = re.search(r'  <div class="rds-acts">\n    <button class="btn" type="button" id="rdsListen">(<svg.*?</svg>)<span>Escuchar desde aquí</span></button>\n    <button class="btn rds-go" type="button" id="rdsStudy"><span>Ver en Estudio</span><span aria-hidden="true">→</span></button>\n  </div>\n', s)
assert m, 'rds-acts'
SPEAK = m.group(1)
s = s.replace(m.group(0), '')
rep('''  <div class="rds-head"><h2 id="rdsTitle"></h2>''', '''  <div class="rds-head"><button class="btn rds-back" type="button" id="rdsBack" aria-label="Volver al versículo anterior" title="Volver" hidden>''' + CHL + '''</button><h2 id="rdsTitle"></h2>''')
rep('''  <section class="rds-mk" aria-label="Marcador, nota y estudio">''', '''  <p class="rds-meta" id="rdsMeta" hidden></p>
  <div class="rds-txt" id="rdsTxt" hidden></div>
  <button class="btn rds-main" type="button" id="rdsStudy"><span>Ver sus conexiones</span><span aria-hidden="true">→</span></button>
  <div class="rds-acts" role="group" aria-label="Acciones con el versículo">
    <button class="rds-i" type="button" id="rdsChap">''' + BOOK + '''<span>Leer capítulo</span></button>
    <button class="rds-i" type="button" id="rdsListen" aria-label="Escuchar desde aquí">''' + SPEAK + '''<span>Escuchar</span></button>
    <button class="rds-i" type="button" id="rdsCopy">''' + COPY + '''<span>Copiar</span></button>
    <button class="rds-i" type="button" id="rdsShare">''' + SHARE + '''<span>Compartir</span></button>
  </div>
  <p class="rds-st" id="rdsSt" role="status"></p>
  <section class="rds-mk" aria-label="Marcador, nota y estudio">''')
rep('''  <section class="rds-sec" aria-labelledby="rdsRefsH">''', '''  <section class="rds-sec" id="rdsRefsSec" aria-labelledby="rdsRefsH">''')

rep('''.rds-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; }''',
    '''.rds-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
.rds-head h2 { flex: 1 1 auto; min-width: 0; }
.btn.rds-back { flex: none; display: grid; place-items: center; width: 36px; padding: 0; }
.btn.rds-back[hidden] { display: none; }
.rds-meta { margin: 3px 0 0; color: var(--ink-2); font-size: 13px; }
.rds-txt { margin-top: 8px; }
.rds-tx { margin: 0; font: 400 calc(16.5px * var(--fsr)) / 1.5 var(--font-display); overflow-wrap: anywhere; }
.rds-tx + .rds-tx { margin-top: 8px; }
.rds-tl { display: inline-block; margin-right: 6px; padding: 0 5px; border: 1px solid var(--axis); border-radius: 4px; color: var(--ink-2); font: 600 11px/1.5 var(--font-body); vertical-align: 0.15em; }
.btn.rds-main { display: flex; align-items: center; justify-content: center; gap: 8px; width: 100%; height: 46px; margin-top: 12px; border-color: var(--ink); border-radius: 10px; background: var(--ink); color: var(--surface); font-weight: 600; }
.btn.rds-main:hover { background: var(--ink); opacity: 0.88; }
.btn.rds-main[hidden] { display: none; }
.rds-i { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px; min-width: 0; min-height: 60px; padding: 6px 2px; border: 1px solid var(--axis); border-radius: 10px; background: var(--surface); color: var(--ink); font: 600 12.5px/1.2 var(--font-body); cursor: pointer; }
.rds-i:hover { background: var(--grid); }
.rds-i[hidden] { display: none; }
.rds-i svg { width: 21px; height: 21px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linejoin: round; stroke-linecap: round; }
.rds-i svg .f { fill: currentColor; stroke: none; }
.rds-i span { max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.rds-st { margin: 6px 2px 0; color: var(--ink-2); font-size: 13px; }
.rds-st:empty { display: none; }''')
rep('''.rds-acts { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; margin: 12px 0 4px; }''',
    '''.rds-acts { display: grid; grid-auto-flow: column; grid-auto-columns: minmax(0, 1fr); gap: 6px; margin: 10px 0 0; }''')
rep('''.rds.mk-only .rds-acts, .rds.mk-only .rds-sec { display: none; }
''', '')
rep('''.mkl-nt { display: -webkit-box;''', '''.mkl-nt, .std .std-nt, .std #stDe { cursor: pointer; }
.mkl-nt { display: -webkit-box;''')

# ---- el código de la hoja ----
i = s.index('function rdSheetOpen(v, e, span, note) {')
j = s.index('/* pasar a estudiar el versículo')
old = s[i:j]
# lo que se conserva de la función anterior: las conexiones más votadas y las palabras
k1 = old.index('  const raw = pasItems([{ v0: v, v1: e }])')
k2 = old.index('  if (d.showModal) { if (!d.open) d.showModal(); }')
body = old[k1:k2]
body = body.replace('''    a.addEventListener('click', (ev) => {
      if (ev.button !== 0 || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
      ev.preventDefault(); rdSheetClose(); goTo(full);
    });''', '''    a.addEventListener('click', (ev) => {                 /* tocar una conexión abre la suya en la misma hoja; «‹» regresa */
      if (ev.button !== 0 || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
      ev.preventDefault(); mkNoteFlush();
      rdsStack.push(rdsCur);
      rdSheetOpen(it.ov, it.ov + it.ox, null, false, { ctx: 'in', keep: true, meta: 'Conexión de ' + refText(v, e - v) + ' · ' + plural(it.votes, 'voto', 'votos') });
    });''')
assert 'rdsStack.push' in body
new_open = r'''/* La hoja de un versículo: la misma en Estudio y en Lectura. o.ctx dice de dónde se abrió: 'rd' (un versículo de la
   Lectura), 'head' (el versículo que se estudia), 'row' (una cita de la lista: conexión, resultado de búsqueda o ficha)
   o 'in' (una conexión tocada en la misma hoja, o una nota de «Mis notas y marcadores»). o.tts: desde dónde leería la
   voz; o.meta: una línea bajo la cita; o.keep: no olvidar las hojas anteriores (para «‹»). */
function rdSheetOpen(v, e, span, note, o) {
  o = o || {};
  const d = $('rdSheet'), ctx = o.ctx || 'rd', x = e - v;
  if (!o.keep) rdsStack = [];
  rdsCur = { v, e, span, ctx, tts: o.tts || span || null, meta: o.meta || '' };
  mkSheetSync(v);
  $('rdsTitle').textContent = refText(v, x);
  $('rdsBack').hidden = !rdsStack.length;
  const mt = $('rdsMeta'); mt.textContent = rdsCur.meta; mt.hidden = !rdsCur.meta;
  $('rdsSt').textContent = '';
  rdsFillText(v, x, ctx === 'row' || ctx === 'in');      /* en Lectura y en el versículo que se estudia, ya está a la vista */
  const bl = pas.blocks, plain = pas.search == null && !pas.word && bl.length === 1, c = verseChap[v];
  $('rdsStudy').hidden = ctx === 'head' && !rd.on && plain && bl[0].v0 === v && bl[0].v1 === e;   /* sus conexiones ya están abajo */
  $('rdsChap').hidden = rd.on && plain && bl[0].v0 === chapStart[c] && bl[0].v1 === chapStart[c] + chapVerses[c] - 1;   /* ya se lee el capítulo */
  const tt = rdsCur.tts;
  $('rdsListen').hidden = !TTS_OK || !tt || !tt.isConnected || !ttsItems().some((it) => it.e === tt);
  $('rdsRefsSec').hidden = ctx === 'head' && !rd.on;    /* en Estudio, sus conexiones ya están abajo */
''' + body + r'''  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
  d.scrollTop = 0;
  if (note) mkNoteEdit();
}
/* el texto del versículo o del pasaje (con «Las dos», también el de la BES) */
function rdsFillText(v, x, show) {
  const box = $('rdsTxt'); box.textContent = ''; box.hidden = !show;
  if (!show) return;
  if (vstate !== 'ready') {
    box.append(el('p', 'rds-wait', 'Cargando el texto…'));
    loadVerseText().then(() => { if (rdsCur && rdsCur.v === v && rdsCur.e === v + x) rdsFillText(v, x, true); });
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
      q.append(t);
    }
    box.append(q);
  }
}
function rdsCloseAll() { rdSheetClose(); for (const id of ['mkList', 'stList', 'stDlg', 'stPick']) stDlgHide($(id)); }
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
  const x = c.e - c.v, ref = refText(c.v, x), out = [ref + ' (' + verShort() + ')'];
  if (vstate === 'ready') { out.push(passageText(c.v, x)); if (rdTwo()) out.push('', ref + ' (BES)', besText(c.v, x)); }
  out.push('', SITE + hashFor(c.v, x));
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
'''
s = s[:i] + new_open + s[j:]
rep('''let rdsCur = null;''', '''let rdsCur = null, rdsStack = [];''')
rep('''function rdSheetClose() { mkNoteFlush(); const d = $('rdSheet'); if (d.open) { if (d.close) d.close(); else d.removeAttribute('open'); } rdsCur = null; }''',
    '''function rdSheetClose() { mkNoteFlush(); const d = $('rdSheet'); if (d.open) { if (d.close) d.close(); else d.removeAttribute('open'); } rdsCur = null; rdsStack = []; }''')
rep('''function rdStudy(withOg) {
  const c = rdsCur; if (!c) return;
  rdSheetClose();''', '''function rdStudy(withOg) {
  const c = rdsCur; if (!c) return;
  rdsCloseAll();''')
rep('''function rdListenHere() {
  const c = rdsCur; if (!c) return;
  rdSheetClose();
  ttsStartAt(c.span && c.span.isConnected ? c.span : $('listBody').querySelector('.rd-v[data-v="' + c.v + '"]'));
}''', '''function rdListenHere() {
  const c = rdsCur; if (!c) return;
  const t = c.tts && c.tts.isConnected ? c.tts : c.span && c.span.isConnected ? c.span : $('listBody').querySelector('.rd-v[data-v="' + c.v + '"]');
  rdSheetClose();
  ttsStartAt(t);
}''')
rep('''  $('rdsListen').addEventListener('click', rdListenHere);''', '''  $('rdsListen').addEventListener('click', rdListenHere);
  $('rdsChap').addEventListener('click', rdsReadChapter);
  $('rdsCopy').addEventListener('click', rdsCopy);
  $('rdsShare').addEventListener('click', rdsShare);
  $('rdsBack').addEventListener('click', () => {
    const p = rdsStack.pop(); if (!p) return;
    mkNoteFlush();
    rdSheetOpen(p.v, p.e, p.span, false, { ctx: p.ctx, tts: p.tts, meta: p.meta, keep: true });
  });''')
# el «+» y la nota del versículo que se estudia: la misma hoja
rep('''function mkSheetOpen(v, note) {
  const d = $('rdSheet'); rdsCur = { v, e: v, span: null };
  d.classList.add('mk-only');
  $('rdsTitle').textContent = refText(v, 0);
  mkSheetSync(v);
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
  d.scrollTop = 0;
  if (note) mkNoteEdit();
}''', '''function mkSheetOpen(v, note) {                        /* el versículo que se estudia (su «+», su nota, su texto o su cita) */
  const g = $('listBody').querySelector('.ls-grp[data-v="' + v + '"]');
  rdSheetOpen(v, v, null, note, { ctx: 'head', tts: g ? g.querySelector('.ls-vt[data-v]') : null });
}''')
# el color, en todos los versículos de la cita (una conexión puede abarcar varios)
rep('''    mkSet(mkCur, { c: k === c ? '' : k });               /* tocar el color que ya tiene lo quita */''',
    '''    const nc = k === c ? '' : k, last = rdsCur && rdsCur.v === mkCur ? rdsCur.e : mkCur;   /* tocar el color que ya tiene lo quita */
    for (let i = mkCur; i <= last; i++) mkSet(i, { c: nc });''')

# ================= los toques =================
# Estudio: el versículo que se estudia, las conexiones, los resultados y la vista compacta
rep('''  const ob = t.closest('.og-btn'); if (ob) { ogToggle(ob); return; }
  const ow = t.closest('.og-w'); if (ow) { ogShow(+ow.dataset.v, +ow.dataset.i); return; }
  const go = t.closest('a.lv-go, a.ls-go');
  if (go) {
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;   /* con Ctrl o Cmd se abre en otra pestaña */
    e.preventDefault(); goTo(go.dataset.go); return;
  }''', '''  const ob = t.closest('.og-btn'); if (ob) { ogToggle(ob); return; }
  const ow = t.closest('.og-w'); if (ow) { ogShow(+ow.dataset.v, +ow.dataset.i); return; }
  const hv = t.closest('.lv-head .lv-vt, .lv-head .lv-vt2, .lv-head .lv-hr');   /* el versículo que se estudia: su texto o su cita */
  if (hv && !e.defaultPrevented) { const g = hv.closest('.ls-grp[data-v]'); if (g) { mkSheetOpen(+g.dataset.v, false); return; } }
  const go = t.closest('a.lv-go, a.ls-go');
  if (go) {                                             /* una cita: su hoja («Ver sus conexiones» lleva a ella) */
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;   /* con Ctrl o Cmd se abre en otra pestaña */
    e.preventDefault();
    const v = +go.dataset.v, x = +go.dataset.x || 0, g = go.closest('.ls-grp[data-v]'), vt = go.querySelector('.lv-meta small');
    const conn = go.classList.contains('lv-go') && g && !go.closest('.sr-row');
    rdSheetOpen(v, v + x, null, false, { ctx: 'row', tts: go.classList.contains('ls-go') ? go.querySelector('.ls-vt[data-v]') : go,
      meta: conn ? 'Conexión de ' + refText(+g.dataset.v, 0) + (vt ? ' · ' + vt.textContent : '') : '' });
    return;
  }''')
# Lectura: tocar cualquier parte de un versículo
rep('''  $('listBody').addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('.rd-n, .rd-cn, .rd-nt'); if (!b) return;
    const nt = b.classList.contains('rd-nt');
    if (!nt && (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey)) return;   /* con Ctrl o Cmd, el versículo en otra pestaña */
    e.preventDefault();
    rdSheetOpen(+b.dataset.v, +b.dataset.e, b.closest('.rd-v'), nt);
  });''', '''  $('listBody').addEventListener('click', (e) => {     /* Lectura: tocar un versículo (su número, su texto o su ✎) abre su hoja */
    const t = e.target; if (!t || !t.closest) return;
    const b = t.closest('.rd-n, .rd-cn, .rd-nt'), sp = b ? b.closest('.rd-v[data-v]') : t.closest('.rd-v[data-v]');
    if (!sp || e.defaultPrevented) return;
    const nt = !!b && b.classList.contains('rd-nt');
    if (b && !nt && (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey)) return;   /* con Ctrl o Cmd, el versículo en otra pestaña */
    if (!b) { let sel = ''; try { sel = String(window.getSelection() || ''); } catch (_) { sel = ''; } if (sel.trim()) return; }   /* si se está seleccionando texto, no */
    e.preventDefault();
    rdSheetOpen(+sp.dataset.v, +sp.dataset.e, sp, nt, { ctx: 'rd' });
  });''')
# fichas (vista compacta): su hoja, con el dedo o con el ratón
rep('''    if (isChip(t.a) && e.cancelable) { e.preventDefault(); doneSeq = seq; toggleVtip(t.a); }   /* sin clic: no se abre el enlace externo */''',
    '''    if (isChip(t.a) && e.cancelable) { e.preventDefault(); doneSeq = seq; citeSheet(t.a); }   /* sin clic: no se abre el enlace externo */''')
rep('''    if (!a || e.detail === 0 || !byTouch(e)) return;      /* ratón o teclado (Enter): el enlace funciona como siempre */''',
    '''    if (!a || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;   /* con Ctrl o Cmd: el sitio externo, en otra pestaña */''')
rep('''    if (doneSeq === seq) { doneSeq = -1; return; }        /* ese toque ya se atendió al levantar el dedo */
    toggleVtip(a);''', '''    if (doneSeq === seq) { doneSeq = -1; if (performance.now() - lastTouch < 1000) return; }   /* ese toque ya se atendió al levantar el dedo */
    citeSheet(a);''')

# ================= notas: tocar el texto para editarlo =================
rep('''    if (p.n.trim()) li.append(el('p', 'std-nt', p.n.trim()));''', '''    if (p.n.trim()) { const nt = el('p', 'std-nt', p.n.trim()); nt.dataset.k = String(k); nt.title = 'Toca para editarla'; li.append(nt); }''')
rep('''  $('stOl').addEventListener('click', (e) => {
    const a = e.target.closest && e.target.closest('.std-ref'); if (!a || !stCur) return;''', '''  $('stOl').addEventListener('click', (e) => {
    const nt = e.target.closest && e.target.closest('.std-nt');
    if (nt && stCur) { stEditFocus(+nt.dataset.k); return; }   /* tocar una nota la edita */
    const a = e.target.closest && e.target.closest('.std-ref'); if (!a || !stCur) return;''')
rep('''  $('stShare').addEventListener('click', stShare);''', '''  $('stShare').addEventListener('click', stShare);
  $('stDe').addEventListener('click', () => { if (stCur) stEditFocus(-1); });   /* la descripción, también */''')
rep('''function stDelReset() {''', '''function stEditFocus(k) {                               /* editar, con el cursor en esa nota (o en la descripción, k < 0) */
  stEditing = true; stUndo = null; $('stAddMsg').textContent = ''; stRender();
  requestAnimationFrame(() => {
    const f = k < 0 ? $('stDeIn') : $('stEdOl').querySelectorAll('.std-nin')[k];
    if (!f) return;
    try { f.focus({ preventScroll: true }); } catch (_) { f.focus(); }
    try { f.scrollIntoView({ block: 'center' }); f.setSelectionRange(f.value.length, f.value.length); } catch (_) { /* sin desplazar */ }
  });
}
function stDelReset() {''')
rep('''    a.addEventListener('click', (ev) => {
      if (ev.button !== 0 || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
      ev.preventDefault(); mkListClose(); goTo(full);
    });''', '''    a.addEventListener('click', (ev) => {
      if (ev.button !== 0 || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
      ev.preventDefault();
      if (ev.target.closest && ev.target.closest('.mkl-nt')) { rdSheetOpen(v, v, null, true, { ctx: 'in' }); return; }   /* tocar la nota la edita */
      mkListClose(); goTo(full);
    });''')

# ================= el menú ⋮, por secciones =================
def cut(id_):
    global s
    mm = re.search(r'                  <button type="button" role="menuitem" id="' + id_ + r'"[^\n]*</button>\n', s)
    assert mm, id_
    s = s.replace(mm.group(0), '', 1)
    return mm.group(0)
order = ['lsChap', 'lsShare', 'lsStAdd', 'lsClose', 'lsOpen', 'lsCopy', 'lsView', 'lsFull', 'lsMkList', 'lsStList', 'lsRep']
lines = {k: cut(k) for k in order}
LAB = lambda i, t: '                  <div class="mn-lab" id="%s" role="presentation">%s</div>\n' % (i, t)
rep('''                <div class="menu-pop" id="lsMenu" role="menu" aria-label="Opciones de la lista" hidden>
''', '''                <div class="menu-pop" id="lsMenu" role="menu" aria-label="Opciones de la lista" hidden>
''' + LAB('mnPas', 'Este pasaje') + lines['lsChap'] + lines['lsShare'] + lines['lsCopy'] + lines['lsStAdd']
    + LAB('mnView', 'Vista') + lines['lsClose'] + lines['lsOpen'] + lines['lsView'] + lines['lsFull']
    + LAB('mnMine', 'Lo tuyo') + lines['lsMkList'] + lines['lsStList'] + lines['lsRep'])
rep('''  lm.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[data-tam], [data-ver]'); if (!it) return;''', '''  const sp3 = el('div', 'mn-sep'); sp3.setAttribute('role', 'separator');
  lm.append(sp3, $('lsRep'));                           /* «Reportar un error», al final */
  lm.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[data-tam], [data-ver]'); if (!it) return;''')
rep('''  $('lsStAdd').hidden = words || !pas.blocks.length;
}''', '''  $('lsStAdd').hidden = words || !pas.blocks.length;
  $('mnPas').textContent = words ? 'Esta búsqueda' : 'Este pasaje';
  if (!words && !rd.on) {                                /* contraer o expandir: solo lo que cambia algo */
    const gs = [...$('listBody').querySelectorAll('.ls-grp')], closed = gs.filter((g) => g.classList.contains('closed')).length;
    $('lsClose').hidden = gs.length < 2 || closed === gs.length;
    $('lsOpen').hidden = gs.length < 2 || closed === 0;
  }
  $('mnView').hidden = ['lsClose', 'lsOpen', 'lsView', 'lsFull'].every((id) => $(id).hidden);
}''')
rep('''  m.hidden = !open;
  b.setAttribute('aria-expanded', String(open && menuSrc === 'head'));''', '''  if (open) syncMenuItems();                            /* lo que aplica ahora (p. ej., si ya todo está contraído) */
  m.hidden = !open;
  b.setAttribute('aria-expanded', String(open && menuSrc === 'head'));''')

# ================= consejos =================
rep("""  id: '2026-11-30.7', fecha: '30 de noviembre de 2026',
  consejos: [
    ['Nuevo: estudios.', ' Reúne pasajes en orden, con un título y tus notas, para una clase, un sermón o un estudio bíblico: menú ⋮ → «Mis estudios».'],
    ['Agrega pasajes mientras estudias:', ' «Agregar a un estudio» está en el menú ⋮ (el pasaje que ves) y en la hoja de cada versículo.'],
    ['Compártelo con un enlace:', ' quien lo abre ve los pasajes con tus notas. Al recorrerlos, la barra de arriba de la lista pasa al anterior o al siguiente.']
  ]""", """  id: '2026-12-01.1', fecha: '1 de diciembre de 2026',
  consejos: [
    ['Nuevo: toca un versículo o una cita.', ' Se abre su hoja: «Ver sus conexiones», leer su capítulo, escuchar, copiar, compartir, color, nota y estudio.'],
    ['¿Quieres solo copiar?', ' En Estudio, mantén presionado un versículo o una cita y se copia con su texto, como antes.'],
    ['El menú ⋮, por secciones:', ' este pasaje, la vista y lo tuyo (notas, marcadores y estudios). «Reportar un error» quedó al final.']
  ]""")

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
