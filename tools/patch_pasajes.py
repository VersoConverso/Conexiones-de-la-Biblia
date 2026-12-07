"""Vista «Pasajes», navegación ‹ › en la ventana y nuevo orden de «Vista». Parche atómico: si algo no cuadra, no escribe nada."""
import re, sys
P = '../build/index.html'
s = open(P, encoding='utf-8').read()


def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, (n, old[:100])
    s = s.replace(old, new)


def between(start, end, new):
    """reemplaza desde `start` (incluido) hasta `end` (excluido)"""
    global s
    assert s.count(start) == 1, ('start', s.count(start), start[:80])
    i = s.index(start)
    j = s.index(end, i)
    s = s[:i] + new + s[j:]


# =====================================================================  HTML
rep('<p class="lede">Cada arco une dos capítulos que se citan, se parecen o se explican entre sí. Pasa el cursor por el diagrama para ver las conexiones de un capítulo y haz clic para fijarlo. Con «Lista» ves, versículo por versículo, todos los pasajes conectados de un capítulo.</p>',
    '<p class="lede">Referencias cruzadas de toda la Biblia. En «Pasajes» escribe uno o varios versículos (por ejemplo, Juan 1:1-5; Hch 5:14) y ve con qué pasajes se conectan; «Lista» hace lo mismo con un capítulo entero, el «Diagrama» une con arcos los capítulos que se citan, se parecen o se explican entre sí, y la «Tabla» ordena las conexiones más fuertes.</p>')
rep('<form class="card toolbar" id="toolbar" autocomplete="off" aria-label="Controles del diagrama">',
    '<form class="card toolbar" id="toolbar" autocomplete="off" aria-label="Controles">')
rep('    <div class="field grow">\n      <label for="jump">Ir a un pasaje</label>',
    '    <div class="field grow chap">\n      <label for="jump">Ir a un pasaje</label>')
rep('    <div class="field"><label for="selBook">Libro</label><select id="selBook"></select></div>\n    <div class="field"><label for="selCh">Capítulo</label><select id="selCh"></select></div>',
    '    <div class="field chap"><label for="selBook">Libro</label><select id="selBook"></select></div>\n    <div class="field chap"><label for="selCh">Capítulo</label><select id="selCh"></select></div>')
rep('''        <input type="radio" name="vw" id="vw-diag" value="diagrama" checked><label for="vw-diag">Diagrama</label>
        <input type="radio" name="vw" id="vw-tabla" value="tabla"><label for="vw-tabla">Tabla</label>
        <input type="radio" name="vw" id="vw-lista" value="lista"><label for="vw-lista">Lista</label>''',
    '''        <input type="radio" name="vw" id="vw-pas" value="pasajes" checked><label for="vw-pas">Pasajes</label>
        <input type="radio" name="vw" id="vw-lista" value="lista"><label for="vw-lista">Lista</label>
        <input type="radio" name="vw" id="vw-diag" value="diagrama"><label for="vw-diag">Diagrama</label>
        <input type="radio" name="vw" id="vw-tabla" value="tabla"><label for="vw-tabla">Tabla</label>''')
rep('''      <div id="listArea" hidden>
        <div class="ls-head">''',
    '''      <div id="listArea" hidden>
        <form class="ps-form" id="psForm" autocomplete="off" hidden>
          <label for="psIn">Versículos o pasajes que quieres analizar</label>
          <div class="jumprow ps-row">
            <input id="psIn" type="text" spellcheck="false" autocapitalize="off" enterkeyhint="search" placeholder="Ej.: Juan 1:1-5, Hechos 5:14 y Ap 21:10" aria-describedby="psHelp psMsg">
            <button class="btn" type="submit">Analizar</button>
          </div>
          <p class="ps-help" id="psHelp">Separa con coma, punto y coma o «y»; también sirven abreviaturas como Gn, Mt, Jn, Hch o Ap. Ejemplos:
            <button type="button" class="ps-ex">Juan 1:1</button><button type="button" class="ps-ex">Juan 1:1-5</button><button type="button" class="ps-ex">Juan 1:1-5, Hechos 5:14 y Ap 21:10</button></p>
          <p class="ps-msg" id="psMsg" role="status"></p>
        </form>
        <div class="ls-head">''')

# =====================================================================  CSS
rep('''  .toolbar .segbtns { display: flex; }
  .toolbar .segbtns label { flex: 1 1 0; height: 36px; padding: 0 8px; }''',
    '''  .toolbar .segbtns { display: flex; flex-wrap: wrap; }
  .toolbar .segbtns label { flex: 1 1 auto; height: 36px; padding: 0 8px; }''')
rep('.vtip .vsrc a { color: var(--ink); text-underline-offset: 3px; text-decoration-color: var(--axis); }\n',
    '''.vtip .vsrc a { color: var(--ink); text-underline-offset: 3px; text-decoration-color: var(--axis); }
/* navegación dentro de la ventana: ‹ anterior · posición · siguiente ›, y cerrar */
.vtip .vnav { display: flex; align-items: center; gap: 6px; margin: -4px -6px 8px 0; }
.vtip .vnb, .vtip .vx { display: inline-grid; place-items: center; height: 30px; min-width: 36px; padding: 0 8px; border: 1px solid var(--axis); border-radius: 8px; background: var(--surface); color: var(--ink); font: 600 18px/1 var(--font-body); cursor: pointer; }
.vtip .vnb:hover:not(:disabled), .vtip .vx:hover { background: var(--grid); }
.vtip .vnb:disabled { opacity: 0.35; cursor: default; }
.vtip .vpos { min-width: 64px; text-align: center; font-size: 12px; color: var(--ink-2); font-variant-numeric: tabular-nums; }
.vtip .vx { margin-left: auto; border-color: transparent; background: transparent; color: var(--ink-2); font-size: 22px; font-weight: 400; }
.vtip .vnote { margin: -3px 0 6px; font-size: 12px; }
@media (any-pointer: coarse) { .vtip .vnb, .vtip .vx { height: 38px; min-width: 46px; } }
''')
rep('''@media (max-width: 640px) {
  .ls-head h3 { font-size: 26px; }''',
    '''/* ---------- vista «Pasajes» ---------- */
.toolbar.is-pas .chap { display: none; }
.ps-form { padding: 16px 16px 12px; border-bottom: 1px solid var(--grid); }
.ps-form[hidden] { display: none; }
.ps-form > label { display: block; margin-bottom: 6px; font-size: 12px; color: var(--ink-2); }
.ps-row input { flex: 1 1 auto; width: auto; font-size: 15px; }
.ps-help { margin: 8px 0 0; font-size: 12px; color: var(--ink-2); }
.ps-ex { height: 26px; margin: 5px 6px 0 0; padding: 0 10px; border: 1px solid var(--axis); border-radius: 999px; background: var(--surface); color: var(--ink); font-size: 12px; cursor: pointer; }
.ps-ex:hover { background: var(--grid); }
.ps-msg { margin: 8px 0 0; font-size: 12.5px; color: var(--ink-2); }
.ps-msg:empty { display: none; }
.ps-msg.err { color: var(--ink); }
.ps-msg.err::before { content: '⚠ '; }
.ls-head h3.long { font-size: 22px; line-height: 1.2; }
.ps-h { margin: 14px 0 0; font: 600 20px/1.2 var(--font-display); }
.ps-h small { margin-left: 8px; font: 400 12.5px var(--font-body); color: var(--ink-2); }
.ps-h + .ls-grp { border-top: 0; }
.ls-vn.wide { flex-basis: 46px; }
.ls-none { margin: 6px 0 0 40px; color: var(--ink-2); font-size: 12.5px; }
@media (max-width: 640px) {
  .ls-head h3 { font-size: 26px; }''')
rep('''  .ls-ctl .field { flex: 1 1 100%; }
}''',
    '''  .ls-ctl .field { flex: 1 1 100%; }
  .ps-form { padding: 14px 12px 10px; }
  .ps-row input { font-size: 16px; }                 /* 16 px: el iPhone no acerca la página al escribir */
  .ps-h { font-size: 18px; }
  .ls-none { margin-left: 32px; }
}''')

# =====================================================================  JS: valores por omisión
rep("const DEFAULTS = { minIdx: 2, mode: 'tipo', view: 'diagrama' };",
    "const DEFAULTS = { minIdx: 2, mode: 'tipo', view: 'pasajes' };")

# =====================================================================  JS: intérprete de pasajes
rep('/* ---------- tokens de color (desde el CSS) ---------- */',
    r'''/* ---------- consulta de pasajes: «Juan 1:1-5, Hechos 5:14 y Ap. 21:10» ----------
   Cada trozo (separado por coma, punto y coma, «y» o «e») puede traer libro o heredar el anterior:
   «Juan 3:16-18, 36» = Juan 3:16-18 y Juan 3:36; «Mt 5:3-12; 6:9-13» = dos pasajes de Mateo; «Judas 3» = Judas 1:3. */
const PAS_MAX = 300, PAS_KEY = 'conexiones-biblia:pasajes', PAS_DEFAULT = 'Isaías 53:4-6';
const BOOK_ALIAS = { mc: 'Marcos', mrc: 'Marcos', flp: 'Filipenses', jc: 'Jueces', sl: 'Salmos', jr: 'Jeremías', jb: 'Job', rm: 'Romanos', gl: 'Gálatas', hb: 'Hebreos', stgo: 'Santiago' };
const PAS_SPLIT = /\s*(?:[;,]|\by\b|\be\b)\s*/i;
const SEG_RE = /^(?:((?:[1-3]\s*(?:ra|era|a|o|ro|er)?|i{1,3}\s)\s*[a-z]+|[a-z]+)\s*)?(.*)$/;
const NUM_RE = /^(\d{1,3})(?::(\d{1,3}))?(?:-(\d{1,3})(?::(\d{1,3}))?)?$/;
function normQuery(t) {
  return t.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/cantar de los cantares/g, 'cantares').replace(/\b(?:san|s)\.?\s+(juan|mateo|marcos|lucas)\b/g, '$1')
    .replace(/[–—−]/g, '-').replace(/(\d)\s*\.\s*(\d)/g, '$1:$2')
    .replace(/[^a-z0-9:\-\s]/g, ' ').replace(/\s+/g, ' ').trim();
}
function resolveBook(t) {
  if (BOOK_ALIAS[t]) return BOOKS.findIndex((b) => b[0] === BOOK_ALIAS[t]);
  if (t.replace(/^\d/, '').length < 2 && !bookKeys.some((k) => k.abbr === t)) return -1;
  return findBook(t);
}
function parsePassages(text) {
  const out = { blocks: [], errors: [], notes: [] };
  let ctx = null;
  for (const raw of String(text || '').split(PAS_SPLIT)) {
    const seg = raw.trim(), q = normQuery(seg);
    if (!q) continue;
    const m = SEG_RE.exec(q);
    let b = -1;
    if (m[1]) {
      const t = m[1].replace(/^(i{1,3})\s+/, (_, r) => String(r.length)).replace(/^([1-3])\s*(?:ra|era|a|o|ro|er)?\s*/, '$1').replace(/\s+/g, '');
      b = resolveBook(t);
      if (b < 0) { out.errors.push('No reconozco el libro en «' + seg + '».'); ctx = null; continue; }
    } else if (!ctx) { out.errors.push('Falta el libro en «' + seg + '».'); continue; }
    else b = ctx.b;
    const spec = (m[2] || '').replace(/\s+/g, ''), nCh = BOOKS[b][4], name = BOOKS[b][0];
    let c1, c2, v1 = 0, v2 = 0, verse = false;
    if (!spec) {
      if (nCh !== 1) { out.errors.push('Falta el capítulo en «' + seg + '» (por ejemplo, «' + name + ' 1»).'); continue; }
      c1 = c2 = 1;                                                     /* Abdías, Filemón, 2 y 3 Juan, Judas */
    } else {
      const k = NUM_RE.exec(spec);
      if (!k) { out.errors.push('No entendí «' + seg + '».'); continue; }
      const n1 = +k[1], n3 = k[3] ? +k[3] : 0;
      if (k[2]) { c1 = n1; v1 = +k[2]; verse = true; if (k[4]) { c2 = n3; v2 = +k[4]; } else if (k[3]) { c2 = c1; v2 = n3; } else { c2 = c1; v2 = v1; } }
      else if (k[4]) { c1 = n1; v1 = 1; c2 = n3; v2 = +k[4]; verse = true; }
      else if (!m[1] && ctx && ctx.verse) { c1 = c2 = ctx.c; v1 = n1; v2 = k[3] ? n3 : n1; verse = true; }   /* «…3:16, 18» */
      else if (nCh === 1) { c1 = c2 = 1; v1 = n1; v2 = k[3] ? n3 : n1; verse = true; }                   /* «Judas 3» */
      else { c1 = n1; c2 = k[3] ? n3 : n1; }                                                              /* capítulos */
    }
    if (c2 < c1 || (c2 === c1 && v2 < v1)) { [c1, c2] = [c2, c1]; [v1, v2] = [v2, v1]; }
    if (c1 < 1 || c1 > nCh) { out.errors.push('«' + seg + '» no existe: ' + name + ' tiene ' + plural(nCh, 'capítulo', 'capítulos') + '.'); continue; }
    if (c2 > nCh) { out.notes.push(name + ' tiene ' + plural(nCh, 'capítulo', 'capítulos') + '; se tomó hasta el ' + nCh + '.'); c2 = nCh; if (verse) v2 = chapVerses[bookFirst[b] + nCh - 1]; }
    const h1 = bookFirst[b] + c1 - 1, h2 = bookFirst[b] + c2 - 1;
    let a, z;
    if (verse) {
      if (v1 < 1 || v1 > chapVerses[h1]) { out.errors.push('«' + seg + '» no existe: ' + chapLabel(h1) + ' tiene ' + plural(chapVerses[h1], 'versículo', 'versículos') + '.'); continue; }
      if (v2 > chapVerses[h2]) { out.notes.push(chapLabel(h2) + ' tiene ' + plural(chapVerses[h2], 'versículo', 'versículos') + '; se tomó hasta el ' + chapVerses[h2] + '.'); v2 = chapVerses[h2]; }
      a = chapStart[h1] + v1 - 1; z = chapStart[h2] + v2 - 1;
    } else { a = chapStart[h1]; z = chapStart[h2] + chapVerses[h2] - 1; }
    const label = verse ? refText(a, z - a) : nCh === 1 ? name : c1 === c2 ? chapLabel(h1) : name + ' ' + c1 + '-' + c2;
    if (!out.blocks.some((x) => x.v0 === a && x.v1 === z)) out.blocks.push({ v0: a, v1: z, label, whole: !verse });
    ctx = { b, c: c2, verse };
  }
  let total = 0; const kept = [];
  for (const blk of out.blocks) {
    const n = blk.v1 - blk.v0 + 1;
    if (total + n > PAS_MAX) {
      const left = PAS_MAX - total;
      if (left > 0) kept.push({ v0: blk.v0, v1: blk.v0 + left - 1, label: refText(blk.v0, left - 1), whole: false });
      out.notes.push('La consulta es muy larga: se analizan los primeros ' + PAS_MAX + ' versículos.');
      break;
    }
    kept.push(blk); total += n;
  }
  out.blocks = kept;
  return out;
}
const pasLabel = (blocks) => blocks.map((b) => b.label).join('; ');
/* enlace: #pasajes/juan-1:1-5,hechos-5:14 */
const PAS_RE = /^#pasajes(?:\/(.*))?$/;
function pasHash(blocks) {
  return blocks.map((b) => {
    const name = BOOKS[chapBook[verseChap[b.v0]]][0], spec = b.label.length > name.length ? b.label.slice(name.length + 1) : '';
    return strip(name).replace(/ /g, '-') + (spec ? '-' + spec : '');
  }).join(',');
}
function pasHashText() {
  const m = PAS_RE.exec(location.hash || '');
  if (!m) return null;
  let t = m[1] || '';
  try { t = decodeURIComponent(t); } catch (_) { /* se usa tal cual */ }
  return t.split(',').map((p) => { const k = /^([a-z0-9-]+?)(?:-(\d[\d:-]*))?$/.exec(p.trim()); return k ? k[1].replace(/-/g, ' ') + (k[2] ? ' ' + k[2] : '') : p.trim(); }).filter(Boolean).join('; ');
}

/* ---------- tokens de color (desde el CSS) ---------- */''')

# =====================================================================  JS: ventana con navegación
rep('''function fillVtip(a) {
  vtip.textContent = '';
  const me = { v: +a.dataset.v, x: +a.dataset.x, t: a.dataset.t || a.textContent, cls: 'vblk me', own: !!a.dataset.mine };
  const parts = [me];
  if (a.dataset.pv !== undefined) {
    const pv = +a.dataset.pv, px = +a.dataset.px;
    const pair = { v: pv, x: px, t: refText(pv, px), cls: 'vblk pair', own: !a.dataset.mine };
    if (pair.own) parts.unshift(pair); else parts.push(pair);
  }''',
    '''function fillVtip(a) {
  vtip.textContent = '';
  /* barra: ‹ anterior · posición · siguiente › (entre las citas de la misma lista) y cerrar */
  const seq = navSeq(a), k = seq ? seq.indexOf(a) : -1, bar = el('div', 'vnav');
  if (seq && seq.length > 1 && k >= 0) {
    const pb = el('button', 'vnb', '‹'), nb = el('button', 'vnb', '›');
    pb.type = nb.type = 'button'; pb.dataset.d = '-1'; nb.dataset.d = '1';
    pb.setAttribute('aria-label', 'Cita anterior'); nb.setAttribute('aria-label', 'Cita siguiente');
    pb.disabled = k === 0; nb.disabled = k === seq.length - 1;
    bar.append(pb, el('span', 'vpos', fmt(k + 1) + ' de ' + fmt(seq.length)), nb);
  }
  const xb = el('button', 'vx', '×'); xb.type = 'button'; xb.setAttribute('aria-label', 'Cerrar');
  bar.append(xb); vtip.append(bar);
  const me = { v: +a.dataset.v, x: +a.dataset.x, t: a.dataset.t || a.textContent, cls: 'vblk me', own: !!a.dataset.mine };
  const parts = [me];
  if (a.dataset.pv !== undefined) {
    const pv = +a.dataset.pv, px = +a.dataset.px;
    const pair = { v: pv, x: px, t: refText(pv, px), cls: 'vblk pair', own: !a.dataset.mine };
    if (a.dataset.gv !== undefined) {           /* en «Pasajes»: se compara con el versículo consultado, aunque la conexión abarque más */
      const gv = +a.dataset.gv;
      Object.assign(pair, { v: gv, x: 0, t: refText(gv, 0), note: 'La conexión abarca ' + refText(pv, px) + '.' });
    }
    if (pair.own) parts.unshift(pair); else parts.push(pair);
  }''')
rep('''    d.append(el('div', 'vt', q.t));
    if (ready) d.append(q.own && q.x > 0 ? buildVerses(q.v, q.x, 3, 360) : buildVerses(q.v, q.x));''',
    '''    d.append(el('div', 'vt', q.t));
    if (q.note) d.append(el('p', 'vmsg vnote', q.note));
    if (ready) d.append(q.own && q.x > 0 ? buildVerses(q.v, q.x, 3, 360) : buildVerses(q.v, q.x));''')
rep('''function showVtip(a) {
  clearTimeout(vTimer);
  if (vFor && vFor !== a) vFor.removeAttribute('aria-describedby');
  vFor = a; vShownAt = performance.now(); a.setAttribute('aria-describedby', 'vtip');
  if (vstate === 'error') vprom = null;                 /* si falló la descarga, se reintenta con la siguiente interacción */
  const p = loadVerseText();
  fillVtip(a); placeVtip(a);
  if (vstate !== 'ready') p.then(() => { if (vFor === a && !vtip.hidden) { fillVtip(a); placeVtip(a); } });
}''',
    '''/* keep: al pasar a la cita anterior o siguiente, la ventana se queda donde está (los botones no se mueven bajo el dedo) */
function showVtip(a, keep) {
  clearTimeout(vTimer);
  if (vFor && vFor !== a) vFor.removeAttribute('aria-describedby');
  vFor = a; vShownAt = performance.now(); a.setAttribute('aria-describedby', 'vtip');
  if (vstate === 'error') vprom = null;                 /* si falló la descarga, se reintenta con la siguiente interacción */
  const p = loadVerseText();
  const put = () => { fillVtip(a); if (keep) keepVtip(keep); else placeVtip(a); };
  put();
  if (vstate !== 'ready') p.then(() => { if (vFor === a && !vtip.hidden) put(); });
}
function keepVtip(keep) {
  const vw = document.documentElement.clientWidth, vh = window.innerHeight;
  vtip.hidden = false; vtip.style.maxHeight = ''; vtip.style.left = keep.left; vtip.style.top = keep.top;
  const w = vtip.offsetWidth, h = vtip.offsetHeight;
  let left = parseFloat(keep.left) || 8, top = parseFloat(keep.top) || 8;
  if (left + w > vw - 8) left = Math.max(8, vw - 8 - w);
  if (top + h > vh - 8) {                               /* más alta que el espacio de abajo: se acorta; si quedaría muy chica, sube */
    if (vh - 8 - top >= 220) vtip.style.maxHeight = (vh - 8 - top) + 'px';
    else { top = Math.max(8, vh - 8 - h); vtip.style.maxHeight = (vh - 16) + 'px'; }
  }
  vtip.style.left = left + 'px'; vtip.style.top = top + 'px';
}
/* citas visibles de la misma lista, en orden; en el panel, solo las del mismo lado (capítulo o conectadas) */
function navSeq(a) {
  const host = a && a.closest ? a.closest('#pTop, #listBody') : null;
  if (!host) return null;
  const mine = !!a.dataset.mine;
  return [...host.querySelectorAll('a.cite')].filter((x) => !!x.dataset.mine === mine && x.offsetParent !== null);
}
function navVtip(d) {
  if (!vFor || vtip.hidden) return;
  const seq = navSeq(vFor); if (!seq) return;
  const k = seq.indexOf(vFor), n = k + d;
  if (k < 0 || n < 0 || n >= seq.length) return;
  const a = seq[n], kb = document.activeElement === vFor;
  const keep = { left: vtip.style.left, top: vtip.style.top };
  a.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  showVtip(a, keep);
  if (kb) a.focus({ preventScroll: true });            /* con teclado, el foco acompaña a la ventana */
}''')
rep("  list.addEventListener('focusin', (e) => { const a = e.target.closest && e.target.closest('a.cite'); if (a && kbFocus(a)) showVtip(a); });",
    "  list.addEventListener('focusin', (e) => { const a = e.target.closest && e.target.closest('a.cite'); if (a && kbFocus(a)) { if (vFor === a && !vtip.hidden) clearTimeout(vTimer); else showVtip(a); } });")
rep('''  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && vFor) hideVtip(); });''',
    '''  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && vFor) { hideVtip(); return; }
    if ((e.key === 'ArrowRight' || e.key === 'ArrowLeft') && vFor && !vtip.hidden && !e.defaultPrevented && !e.altKey && !e.ctrlKey && !e.metaKey && !e.shiftKey) {
      if (e.target && e.target.closest && e.target.closest('input, select, textarea, [contenteditable], #plot')) return;
      e.preventDefault(); navVtip(e.key === 'ArrowRight' ? 1 : -1);
    }
  });
  /* botones de la ventana; stopPropagation: el contenido se rehace y el clic ya no estaría «dentro» */
  vtip.addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('button'); if (!b) return;
    e.stopPropagation();
    if (b.classList.contains('vx')) hideVtip(); else if (b.dataset.d) navVtip(+b.dataset.d);
  });''')

# =====================================================================  JS: lista y pasajes
rep('''const ls = { sort: 'votos', book: -1, cur: null };
let lsQueued = false;
function scheduleLista() { if (lsQueued) return; lsQueued = true; requestAnimationFrame(() => { lsQueued = false; renderLista(); }); }
const refreshView = () => { if (state.view === 'tabla') renderTable(); else if (state.view === 'lista') scheduleLista(); };''',
    '''const ls = { sort: 'votos', book: -1, cur: null };
const pas = { blocks: [], text: '' };                  /* consulta actual de «Pasajes» */
let lsQueued = false;
function scheduleLista() { if (lsQueued) return; lsQueued = true; requestAnimationFrame(() => { lsQueued = false; renderLista(); }); }
const isListy = (v) => v === 'lista' || v === 'pasajes';
const refreshView = () => { if (state.view === 'tabla') renderTable(); else if (isListy(state.view)) scheduleLista(); };

/* referencias de los versículos consultados. g = versículo consultado bajo el que se muestra; si el lado propio es un
   rango (mx), va bajo el primer versículo consultado que cae dentro. Una conexión entre dos versículos consultados sale en ambos. */
function pasItems(blocks) {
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
    if (!state.types[ty]) continue;
    if (fromHit) out.push({ g: a, mv: a, mx: 0, ov: b0, ox: rr[i], oc: ct[i], votes: rv[i], type: ty });
    if (toHit) out.push({ g: nxt[b0], mv: b0, mx: rr[i], ov: a, ox: 0, oc: cf[i], votes: rv[i], type: ty });
  }
  return out;
}
function runPassages(text, opts) {
  const o = opts || {}, r = parsePassages(text), msg = $('psMsg');
  if (!r.blocks.length) {
    msg.textContent = r.errors.length ? r.errors.join(' ') : 'Escribe al menos un pasaje, por ejemplo «Juan 3:16».';
    msg.classList.add('err');
    return false;
  }
  pas.blocks = r.blocks; pas.text = pasLabel(r.blocks);
  msg.textContent = r.errors.concat(r.notes).join(' '); msg.classList.toggle('err', r.errors.length > 0);
  if (!r.errors.length) $('psIn').value = pas.text;     /* muestra cómo se entendió la consulta */
  if (!o.noSave) { try { localStorage.setItem(PAS_KEY, pas.text); } catch (_) { /* sin almacenamiento */ } }
  ls.book = -1;
  const c = verseChap[r.blocks[0].v0];
  if (state.view !== 'pasajes') setView('pasajes', true); else renderLista();
  if (c !== state.sel) select(c, { noHash: true });     /* el panel muestra el capítulo del primer pasaje */
  syncHash();
  return true;
}
function wirePasajes() {
  $('psForm').addEventListener('submit', (e) => { e.preventDefault(); if (ready && runPassages($('psIn').value)) $('psIn').blur(); });
  $('psForm').querySelectorAll('.ps-ex').forEach((b) => b.addEventListener('click', () => { if (!ready) return; $('psIn').value = b.textContent; runPassages(b.textContent); }));
  $('psIn').addEventListener('input', () => { $('psMsg').textContent = ''; $('psMsg').classList.remove('err'); });
}''')
rep('''  a.dataset.pv = String(it.mv); a.dataset.px = String(it.mx);       /* para comparar con el versículo del capítulo */''',
    '''  a.dataset.pv = String(it.mv); a.dataset.px = String(it.mx);       /* para comparar con el versículo del capítulo */
  if (it.g !== undefined && it.mx > 0 && it.g !== it.mv) a.dataset.gv = String(it.g);''')

between('function renderLista() {', 'const setAllGroups = ', '''function renderLista() {
  if (!ready || !isListy(state.view)) return;
  hideVtip();
  const pasMode = state.view === 'pasajes', c = state.sel, minV = minVotes(), vtxt = minV === 1 ? '1 voto' : minV + ' votos';
  $('lsFallback').hidden = true; $('lsMsg').textContent = '';
  const body = $('listBody'), title = $('lsTitle'), sb = $('lsBook');
  body.textContent = ''; sb.textContent = '';
  if (pasMode && !pas.blocks.length) {
    ls.cur = null; title.textContent = 'Pasajes'; title.classList.remove('long');
    $('lsSub').textContent = 'Escribe arriba uno o varios versículos para ver con qué pasajes se conectan.';
    $('lsNote').hidden = true; sb.append(new Option('Todos los libros', '-1'));
    syncCopy(); return;
  }
  const all = pasMode ? pasItems(pas.blocks) : listItems(c);
  const counts = new Map();
  for (const it of all) { const b = chapBook[it.oc]; counts.set(b, (counts.get(b) || 0) + 1); }
  if (ls.book >= 0 && !counts.has(ls.book)) ls.book = -1;
  sb.append(new Option('Todos los libros (' + fmt(all.length) + ')', '-1'));
  for (const b of [...counts.keys()].sort((x, y) => x - y)) sb.append(new Option(BOOKS[b][0] + ' (' + fmt(counts.get(b)) + ')', String(b)));
  sb.value = String(ls.book);
  const items = ls.book < 0 ? all : all.filter((it) => chapBook[it.oc] === ls.book);
  const groups = new Map();
  for (const it of items) { const k = pasMode ? it.g : it.mv, g = groups.get(k); if (g) g.push(it); else groups.set(k, [it]); }
  const cmp = ls.sort === 'orden' ? (x, y) => x.ov - y.ov || y.votes - x.votes : (x, y) => y.votes - x.votes || x.ov - y.ov;
  for (const g of groups.values()) g.sort(cmp);
  const keys = pasMode ? null : [...groups.keys()].sort((x, y) => x - y);
  const cur = { mode: pasMode ? 'pasajes' : 'lista', c, keys, groups, items, blocks: pasMode ? pas.blocks : null };
  ls.cur = cur;
  const inBook = ls.book >= 0 ? ' en ' + BOOKS[ls.book][0] : '';
  if (pasMode) {
    const label = pas.blocks.map((b) => b.label).join(' · ');
    title.textContent = label; title.classList.toggle('long', label.length > 32);
    let nv = 0, none = 0;
    for (const b of pas.blocks) for (let v = b.v0; v <= b.v1; v++) { nv++; if (!groups.has(v)) none++; }
    $('lsSub').textContent = plural(items.length, 'referencia', 'referencias') + ' con ' + vtxt + ' o más' + inBook + ' · '
      + plural(nv, 'versículo', 'versículos') + (none ? ' (' + fmt(none) + ' sin conexiones)' : '');
  } else {
    title.textContent = chapLabel(c); title.classList.remove('long');
    $('lsSub').textContent = plural(items.length, 'referencia', 'referencias') + ' con ' + vtxt + ' o más' + inBook
      + ' · ' + fmt(keys.length) + ' de ' + plural(chapVerses[c], 'versículo', 'versículos') + ' con conexiones';
  }
  const note = $('lsNote'), hasOwn = items.some((it) => it.mx > 0);
  note.hidden = !hasOwn;
  if (hasOwn) note.textContent = pasMode
    ? 'Una marca como «1–12 ↔» antes de una cita significa que la conexión abarca esos versículos del capítulo, no solo el que se analiza.'
    : 'Una marca como «1–12 ↔» antes de una cita significa que la conexión abarca todos esos versículos de este capítulo; se muestra bajo el primero.';
  const group = (v, arr, vn, wide) => {
    const n = arr ? arr.length : 0, d = el('details', 'ls-grp'); d.open = true;
    const sm = el('summary'), vt = el('span', 'ls-vt'); vt.dataset.v = String(v);
    const vc = el('span', 'ls-vc', fmt(n));
    vc.append(el('span', 'sr', n === 1 ? ' referencia' : ' referencias'), el('i', 'ls-chev'));
    sm.append(el('span', 'ls-vn' + (wide ? ' wide' : ''), vn), vt, vc);
    d.append(sm);
    if (n) { const ul = el('ul', 'ls-refs'); for (const it of arr) ul.append(listRef(it)); d.append(ul); }
    else d.append(el('p', 'ls-none', 'Sin conexiones con estos filtros.'));
    return d;
  };
  const frag = document.createDocumentFragment();
  if (pasMode) {
    for (const b of pas.blocks) {
      const sec = el('section', 'ps-blk'), wide = verseChap[b.v0] !== verseChap[b.v1];
      let n = 0; for (let v = b.v0; v <= b.v1; v++) n += (groups.get(v) || []).length;
      const h = el('h4', 'ps-h', b.label); h.append(el('small', null, plural(n, 'referencia', 'referencias')));
      sec.append(h);
      for (let v = b.v0; v <= b.v1; v++) sec.append(group(v, groups.get(v), wide ? chapNum[verseChap[v]] + ':' + verseNo(v) : String(verseNo(v)), wide));
      frag.append(sec);
    }
    body.append(frag);
  } else if (!items.length) {
    body.append(el('p', 'empty', 'Sin conexiones con estos filtros. Baja los votos mínimos o muestra más tipos.'));
  } else {
    for (const mv of keys) frag.append(group(mv, groups.get(mv), String(verseNo(mv)), false));
    body.append(frag);
  }
  if (vstate === 'error') vprom = null;                 /* reintenta la descarga del texto al volver a dibujar */
  const p = loadVerseText();
  const done = () => {
    if (ls.cur !== cur) return;
    if (vstate === 'ready') fillOwnAll();               /* sin texto (error de red) los encabezados quedan vacíos, pero la lista funciona */
    syncCopy();
    $('lsMsg').textContent = vstate === 'error' ? 'No se pudo cargar el texto de los versículos; los enlaces siguen funcionando.' : '';
  };
  if (vstate === 'ready') done(); else p.then(done);
  syncCopy();
}
''')
between('function listAsText() {', 'async function copyText(t) {', '''function listAsText() {
  const cur = ls.cur, minV = minVotes();
  const out = [(cur.mode === 'pasajes' ? pasLabel(cur.blocks) : chapLabel(cur.c)) + ' · referencias cruzadas con ' + (minV === 1 ? '1 voto' : minV + ' votos') + ' o más'
    + (ls.book >= 0 ? ' · solo ' + BOOKS[ls.book][0] : ''), ''];
  const verse = (v, arr) => {
    const r = rowAt(v);
    out.push(refText(v, 0) + (r.text ? ' — ' + r.text : ''));
    if (!arr || !arr.length) out.push('  (sin conexiones con estos filtros)');
    else for (const it of arr) out.push('  • ' + refText(it.ov, it.ox) + ' (' + it.votes + (it.votes === 1 ? ' voto' : ' votos') + (it.mx > 0 ? '; abarca ' + refText(it.mv, it.mx) : '') + '): ' + passageText(it.ov, it.ox));
    out.push('');
  };
  if (cur.mode === 'pasajes') { for (const b of cur.blocks) for (let v = b.v0; v <= b.v1; v++) verse(v, cur.groups.get(v)); }
  else for (const mv of cur.keys) verse(mv, cur.groups.get(mv));
  out.push('Texto: Reina-Valera 1909 (dominio público). Conexiones: OpenBible.info (CC BY).');
  return out.join('\\n');
}
''')

# =====================================================================  JS: controles, vistas, enlace y arranque
rep('''function buildStaticUi() {
  wireLista();''', '''function buildStaticUi() {
  wireLista(); wirePasajes();''')
rep('''  $('toolbar').addEventListener('submit', (e) => {
    e.preventDefault();
    const c = parseJump($('jump').value);''',
    '''  $('toolbar').addEventListener('submit', (e) => {
    e.preventDefault();
    if (!ready) return;
    /* con versículos o varios pasajes («Juan 3:16», «Rom 8:28, 38-39») se analizan en «Pasajes»; un capítulo solo, se elige */
    const r = parsePassages($('jump').value);
    const one = r.blocks.length === 1 && r.blocks[0].whole && !r.errors.length && verseChap[r.blocks[0].v0] === verseChap[r.blocks[0].v1];
    if (r.blocks.length && !one) { $('jumpMsg').textContent = ''; $('jump').blur(); runPassages($('jump').value); return; }
    const c = one ? verseChap[r.blocks[0].v0] : parseJump($('jump').value);''')
rep('''    $('votes').value = String(state.minIdx); $('cm-tipo').checked = true; $('vw-diag').checked = true;
    ls.sort = 'votos'; ls.book = -1; $('lsort-votos').checked = true;
    aggregate(minVotes()); setView(DEFAULTS.view, true);
    renderPlotHead(); renderLegend(); drawArcs(); select(defaultChapter());''',
    '''    $('votes').value = String(state.minIdx); $('cm-tipo').checked = true;
    ls.sort = 'votos'; ls.book = -1; $('lsort-votos').checked = true;
    aggregate(minVotes()); setView(DEFAULTS.view, true);
    renderPlotHead(); renderLegend(); drawArcs();
    select(pas.blocks.length ? verseChap[pas.blocks[0].v0] : defaultChapter());''')
rep('''function setView(v, silent) {
  state.view = v;
  $('plotArea').hidden = v !== 'diagrama'; $('tableArea').hidden = v !== 'tabla'; $('listArea').hidden = v !== 'lista';
  hideVtip();
  if (v === 'tabla') renderTable(); else if (v === 'lista') renderLista(); else relayout();
  renderPlotHead(); syncHash();
  if (!silent) scheduleTop();
}
function syncHash() {
  try { const h = '#' + slug(state.sel) + (state.view === 'lista' ? '/lista' : ''); if (location.hash !== h) location.replace(h); } catch (e) { /* sin hash */ }
}''',
    '''function setView(v, silent, noHash) {
  state.view = v;
  const radio = document.querySelector('input[name="vw"][value="' + v + '"]'); if (radio) radio.checked = true;
  $('plotArea').hidden = v !== 'diagrama'; $('tableArea').hidden = v !== 'tabla'; $('listArea').hidden = !isListy(v);
  $('psForm').hidden = v !== 'pasajes';
  $('toolbar').classList.toggle('is-pas', v === 'pasajes');   /* en «Pasajes» sobran «Ir a un pasaje», Libro y Capítulo */
  hideVtip();
  if (v === 'tabla') renderTable(); else if (isListy(v)) renderLista(); else relayout();
  renderPlotHead();
  if (!noHash) syncHash();
  if (!silent) scheduleTop();
}
function syncHash() {
  try {
    const h = state.view === 'pasajes' ? (pas.blocks.length ? '#pasajes/' + pasHash(pas.blocks) : '#pasajes')
      : '#' + slug(state.sel) + (state.view === 'lista' ? '/lista' : '');
    if (location.hash !== h) location.replace(h);
  } catch (e) { /* sin hash */ }
}''')
rep('''  const fromHash = parseHash(), wantLista = hashWantsLista();     /* se lee antes de select(), que reescribe el hash */
  state.sel = fromHash >= 0 ? fromHash : defaultChapter();
  ready = true;
  layout(); drawBase(); drawArcs();
  renderPlotHead(); renderLegend();
  select(state.sel, { noHash: fromHash < 0 || wantLista });
  if (wantLista) { $('vw-lista').checked = true; setView('lista', true); }''',
    '''  /* el enlace manda: #pasajes/…, #capítulo/lista o #capítulo; sin enlace, «Pasajes» con la última consulta (o una de ejemplo) */
  const pasText = pasHashText();
  const fromHash = pasText === null ? parseHash() : -1, wantLista = pasText === null && hashWantsLista();
  const startView = pasText !== null ? 'pasajes' : fromHash >= 0 ? (wantLista ? 'lista' : 'diagrama') : DEFAULTS.view;
  let saved = '';
  try { saved = localStorage.getItem(PAS_KEY) || ''; } catch (_) { /* sin almacenamiento */ }
  let pr = parsePassages(pasText || saved || PAS_DEFAULT);
  if (pasText && pr.errors.length) $('psMsg').textContent = pr.errors.join(' ');
  if (!pr.blocks.length) pr = parsePassages(PAS_DEFAULT);
  pas.blocks = pr.blocks; pas.text = pasLabel(pr.blocks); $('psIn').value = pas.text;
  state.sel = fromHash >= 0 ? fromHash : (startView === 'pasajes' ? verseChap[pas.blocks[0].v0] : defaultChapter());
  ready = true;
  layout(); drawBase(); drawArcs();
  renderPlotHead(); renderLegend();
  select(state.sel, { noHash: true });
  setView(startView, true, !location.hash);''')
rep('''  const retheme = () => { readTokens(); renderLegend(); renderPanel(); if (state.view === 'diagrama') relayout(); else if (state.view === 'lista') renderLista(); };''',
    '''  const retheme = () => { readTokens(); renderLegend(); renderPanel(); if (state.view === 'diagrama') relayout(); else if (isListy(state.view)) renderLista(); };''')
rep('''  window.addEventListener('hashchange', () => {
    const c = parseHash(); if (c < 0) return;
    if (c !== state.sel) select(c, { noHash: true });
    const want = hashWantsLista() ? 'lista' : (state.view === 'lista' ? 'diagrama' : state.view);
    if (want !== state.view) { $(want === 'lista' ? 'vw-lista' : 'vw-diag').checked = true; setView(want, true); }
  });''',
    '''  window.addEventListener('hashchange', () => {
    const pt = pasHashText();
    if (pt !== null) {
      const r = pt ? parsePassages(pt) : null, canon = r && r.blocks.length ? pasLabel(r.blocks) : '';
      if (canon && canon !== pas.text) runPassages(canon);
      else if (state.view !== 'pasajes') setView('pasajes', true);
      return;
    }
    const c = parseHash(); if (c < 0) return;
    if (c !== state.sel) select(c, { noHash: true });
    const want = hashWantsLista() ? 'lista' : (isListy(state.view) ? 'diagrama' : state.view);
    if (want !== state.view) setView(want, true);
  });''')

assert 'vw-diag\').checked = true; setView' not in s
open(P, 'w', encoding='utf-8').write(s)
m = re.search(r'<script>\n(.*)</script>', s, re.S)
open('./page.js', 'w', encoding='utf-8').write(m.group(1))
print('parche aplicado:', len(s), 'caracteres')
