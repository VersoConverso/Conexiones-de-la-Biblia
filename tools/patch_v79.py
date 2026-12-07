r"""v79: más ligera para teléfonos lentos. Al abrir ya no espera las conexiones (unos 3 MB que solo usa Estudio): la
estructura de la Biblia va en la página; el texto se baja por libros y lo que se lee (o se memoriza, o la hoja de un
versículo) solo espera a su libro; el resto del texto y las conexiones llegan después, en segundo plano (sin ahorro de
datos). Estudio y la hoja del versículo bajan las conexiones si todavía no están."""
import os, re, sys
W = '..'
s = open(f'{W}/index.v78_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:180])
    s = s.replace(old, new)

CHV = open(f'{W}/chv.b64').read().strip()
assert len(CHV) == 1588

rep("""  version: 78, fecha: '4 de diciembre de 2026',""", """  version: 79, fecha: '4 de diciembre de 2026',""")

# ======================= A. la estructura, en la página; las conexiones, cuando hacen falta =======================
a0 = s.index("async function loadData() {")
a1 = s.index("/* Referencias dentro de un mismo capítulo: archivo aparte y pequeño")
s = s[:a0] + """/* Cuántos versículos tiene cada capítulo (1189 bytes, en base64): con esto se arma lo demás al abrir, sin esperar a las
   conexiones (unos 3 MB que solo usa Estudio) */
const CHV = '""" + CHV + """';
function buildStructure() {
  const bin = atob(CHV);
  if (bin.length !== NCH) throw new Error('Capítulos inconsistentes');
  chapVerses = new Uint8Array(NCH);
  for (let c = 0; c < NCH; c++) chapVerses[c] = bin.charCodeAt(c);
  chapStart = new Uint32Array(NCH + 1);
  for (let c = 0; c < NCH; c++) chapStart[c + 1] = chapStart[c] + chapVerses[c];
  TOTAL = chapStart[NCH];
  verseChap = new Uint16Array(TOTAL);
  for (let c = 0; c < NCH; c++) verseChap.fill(c, chapStart[c], chapStart[c + 1]);
  chapBook = new Uint8Array(NCH); chapNum = new Uint8Array(NCH); bookFirst = new Uint16Array(NB + 1);
  let c = 0;
  for (let b = 0; b < NB; b++) {
    bookFirst[b] = c;
    for (let k = 1; k <= BOOKS[b][4]; k++) { chapBook[c] = b; chapNum[c] = k; c++; }
  }
  bookFirst[NB] = c;
  if (c !== NCH) throw new Error('Capítulos inconsistentes');
  NT_CH = bookFirst[NT_FIRST];
}
/* Las conexiones (data/refs.b64.txt; las de un mismo capítulo y la clase de cada una, en archivos aparte) se bajan cuando
   hacen falta: al estudiar un pasaje o al abrir la hoja de un versículo; y, sin ahorro de datos, en segundo plano después
   del texto. refsState: 'idle', 'loading', 'ready' o 'error' (se reintenta al volver a pedirlas). */
let refsState = 'idle', refsP = null;
const RF_HI = { priority: 'high' }, RF_LO = { priority: 'low' };   /* lo que se espera, primero; lo de segundo plano, después */
function loadRefs(hi) {
  if (!refsP) {
    refsState = 'loading';
    const o = hi ? RF_HI : RF_LO, get = (u) => fetch(u, o).then((r) => (r.ok ? r.text() : null)).catch(() => null);
    const capText = get('data/refs-cap.b64.txt'), tipText = get('data/refs-clase.b64.txt');
    refsP = fetch('data/refs.b64.txt', o)
      .then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.text(); })
      .then(async (t) => {
        parseRefs(t);
        parseSameChapter(await capText);
        parseClase(await tipText);
        refsState = 'ready';
        if (ready) renderLegend();                      /* el filtro por clase (cita, paralelo, eco) ya se puede usar */
      })
      .catch((e) => { refsState = 'error'; refsP = null; throw e; });
  }
  return refsP;
}
function parseRefs(text) {
  const bin = atob(text.trim());                        /* binario compacto en base64 */
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  const buf = bytes.buffer;
  const dv = new DataView(buf);
  if (dv.getUint32(0, true) !== 0x46455258) throw new Error('Formato inesperado');
  const n = dv.getUint32(8, true);
  for (let c = 0; c < NCH; c++) if (bytes[12 + c] !== chapVerses[c]) throw new Error('Capítulos inconsistentes');
  let off = 12 + NCH; off += (4 - off % 4) % 4;
  rf = new Uint16Array(buf, off, n); off += 2 * n;
  rt = new Uint16Array(buf, off, n); off += 2 * n;
  rv = new Uint16Array(buf, off, n); off += 2 * n;
  rr = new Uint8Array(buf, off, n);
  cf = new Uint16Array(n); ct = new Uint16Array(n); tk = new Uint8Array(n);
  for (let i = 0; i < n; i++) { cf[i] = verseChap[rf[i]]; ct[i] = verseChap[rt[i]]; }
  nrefs = n;
}
""" + s[a1:]
assert s.count('async function loadData') == 0

rep("""function pasItems(blocks) {
  const minV = minVotes(), mask = new Uint8Array(TOTAL);""", """function pasItems(blocks) {
  if (refsState !== 'ready') return [];                 /* (quien la llama espera a loadRefs) */
  const minV = minVotes(), mask = new Uint8Array(TOTAL);""")

# Estudio: si las conexiones no han llegado, el título y «Cargando las conexiones…»; al llegar, la lista
rep("""function renderLista() {
  if (!ready) return;
  if (pas.text) lastQ();""", """function renderLista() {
  if (!ready) return;
  ls.waitRefs = 0;
  if (pas.text) lastQ();""")
rep("""    kindCounts = [0, 0, 0, 0]; updateLegendCounts();
    syncFlt(); syncCopy(); syncViewItem(); return;
  }
  const raw = pasItems(pas.blocks), tipOn = tipState === 'ready';""", """    kindCounts = [0, 0, 0, 0]; updateLegendCounts();
    syncFlt(); syncCopy(); syncViewItem(); return;
  }
  if (refsState !== 'ready') { lsWaitRefs(false); return; }
  const raw = pasItems(pas.blocks), tipOn = tipState === 'ready';""")
rep("""/* ---------- modo Lectura: los mismos pasajes, búsquedas y números Strong, de corrido ----------""",
    """/* Estudio antes de que lleguen las conexiones: el pasaje arriba y «Cargando las conexiones…»; al llegar, la lista.
   failed: no llegaron (con «Reintentar») */
let lsWaitGen = 0;
function lsWaitRefs(failed) {
  const label = pas.blocks.map((b) => b.label).join(' · '), title = $('lsTitle'), sub = $('lsSub'), c = state.sel, bl = pas.blocks;
  const gen = ++lsWaitGen;
  ls.waitRefs = gen;
  const single = bl.length === 1 && bl[0].v0 === bl[0].v1, one = bl.every((b) => verseChap[b.v0] === c && verseChap[b.v1] === c);
  ls.cur = { mode: 'pasajes', view: effView(), c, groups: new Map(), items: [], blocks: bl, step: single ? 'verse' : 'chap' };
  title.textContent = label; title.classList.toggle('long', label.length > 32);
  $('chNav').hidden = !one;
  if (single) { const v = bl[0].v0; $('prev').disabled = v <= 0; $('next').disabled = v >= TOTAL - 1; }
  else { $('prev').disabled = c <= 0; $('next').disabled = c >= NCH - 1; }
  $('listBody').textContent = '';
  if (failed) {
    sub.textContent = 'No se pudieron cargar las conexiones. Revisa la conexión. ';
    const b = el('button', 'linkbtn', 'Reintentar'); b.type = 'button';
    b.addEventListener('click', () => { if (ls.waitRefs === gen) lsWaitRefs(false); });
    sub.append(b);
  } else {
    sub.textContent = 'Cargando las conexiones…';
    waitFirst(loadRefs(true)).then(() => { if (ls.waitRefs === gen && !rd.on) renderLista(); }, () => { if (ls.waitRefs === gen && !rd.on) lsWaitRefs(true); });
  }
  sr.textContent = label + (failed ? ': no se pudieron cargar las conexiones.' : ': cargando las conexiones.');
  syncFlt(); syncCopy(); syncViewItem(); syncMenuItems();
}

/* ---------- modo Lectura: los mismos pasajes, búsquedas y números Strong, de corrido ----------""")

# la hoja de un versículo: sus conexiones, cuando lleguen
o0 = s.index("""  const raw = pasItems([{ v0: v, v1: e }]), tipOn = tipState === 'ready';""")
o1 = s.index("""  const t = ogTest(v), wb = $('rdsWords'), wa = $('rdsWordsAll'), la = ogLangAttr(v);""")
blk = s[o0:o1]
assert blk.count("all.textContent = 'Ver las ' + fmt(items.length);") == 1
s = s[:o0] + "  rdsFillRefs(v, e);\n" + s[o1:]
blk = blk.replace("""  const ul = $('rdsRefs'); ul.textContent = '';
""", "")
assert "const ul = $('rdsRefs')" not in blk
rep("""/* el texto del versículo o del pasaje (con «Las dos», también el de la BES) */
function rdsFillText(v, x, show) {""", """/* sus conexiones más votadas (las tres primeras), con su texto: si todavía no han llegado, «Cargando las conexiones…» y
   se ponen al llegar; el texto de cada una, cuando llega el de toda la Biblia */
function rdsFillRefs(v, e) {
  const ul = $('rdsRefs'), here = () => !!rdsCur && rdsCur.v === v && rdsCur.e === e && $('rdSheet').open;
  ul.textContent = '';
  if (refsState !== 'ready') {
    $('rdsAll').hidden = true;
    const bad = rdsCur.refsBad;
    ul.append(el('li', 'rds-none', bad ? 'No se pudieron cargar las conexiones. Revisa la conexión.' : 'Cargando las conexiones…'));
    if (!bad) loadRefs(true).then(() => { if (here()) rdsFillRefs(v, e); }, () => { if (here()) { rdsCur.refsBad = true; rdsFillRefs(v, e); } });
    return;
  }
""" + blk + """  if (vstate !== 'ready' && top.length) loadVerseText().then(() => { if (here() && vstate === 'ready') rdsFillRefs(v, e); });
}
/* el texto del versículo o del pasaje (con «Las dos», también el de la BES) */
function rdsFillText(v, x, show) {""")

# ======================= B. el texto, por libros =======================
rep("""const VERS = { rv: { file: 'data/rv1909.txt', name: 'Reina-Valera 1909', short: 'RV1909' }, bes: { file: 'data/bes.txt', name: 'Biblia en Español Sencillo', short: 'BES' } };""",
    """const VERS = { rv: { dir: 'data/rv1909/', name: 'Reina-Valera 1909', short: 'RV1909' }, bes: { dir: 'data/bes/', name: 'Biblia en Español Sencillo', short: 'BES' } };""")
rep("""const VT = { rv: null, bes: null }, VP = { rv: null, bes: null };
function loadText(k) {
  if (!VP[k]) {
    VP[k] = fetch(VERS[k].file)
      .then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.text(); })
      .then((t) => { const a = t.split('\\n'); if (a.length !== TOTAL) throw new Error('texto incompleto'); VT[k] = a; return a; }, (e) => { VP[k] = null; throw e; });
  }
  return VP[k];
}""", """/* Cada versión se baja por libros (data/bes/01.txt … 66.txt): primero lo que se va a leer y después, en segundo plano y
   de cuatro en cuatro, los demás. VB: lo que ya llegó (cada versículo en su lugar); VT, cuando ya llegaron todos. Leer un
   pasaje, memorizarlo o ver la hoja de un versículo solo esperan a sus libros; buscar y lo demás, al texto completo. */
const VT = { rv: null, bes: null }, VP = { rv: null, bes: null }, VB = { rv: null, bes: null }, BK = { rv: null, bes: null }, BP = { rv: [], bes: [] };
const bookOfV = (v) => chapBook[verseChap[Math.max(0, Math.min(TOTAL - 1, v))]];
/* los libros de los versículos v0…v1 y, si el pasaje termina un libro, también el siguiente (para saber dónde termina el
   último renglón: la RV1909 a veces junta dos versículos en uno; ningún libro empieza con uno vacío) */
function booksOf(v0, v1) { const a = []; for (let b = bookOfV(v0); b <= bookOfV(v1 + 1); b++) a.push(b); return a; }
const hasBooks = (k, bs) => !!VT[k] || (!!BK[k] && bs.every((b) => BK[k][b] === 1));
const txOf = (k) => VT[k] || VB[k];
function loadBook(k, b, hi) {
  if (!BP[k][b]) {
    if (!VB[k]) { VB[k] = new Array(TOTAL); BK[k] = new Uint8Array(NB); }
    BP[k][b] = fetch(VERS[k].dir + String(b + 1).padStart(2, '0') + '.txt', hi ? RF_HI : RF_LO)
      .then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.text(); })
      .then((t) => {
        const a = t.split('\\n'), v0 = chapStart[bookFirst[b]], n = chapStart[bookFirst[b + 1]] - v0;
        if (a.length !== n) throw new Error('texto incompleto');
        const T = VB[k]; for (let i = 0; i < n; i++) T[v0 + i] = a[i];
        BK[k][b] = 1;
      }, (e) => { BP[k][b] = null; throw e; });
  }
  return BP[k][b];
}
const loadBooks = (k, bs, hi) => Promise.all(bs.map((b) => loadBook(k, b, hi)));
function loadText(k, first) {                           /* toda la versión; first: los libros que van primero */
  if (!VP[k]) {
    VP[k] = new Promise((ok, ko) => {
      const order = [...new Set([...(first || []), ...BOOKS.map((_, b) => b)])];
      let i = 0, busy = 0, bad = false;
      const next = () => {
        if (bad) return;
        if (i >= order.length) { if (!busy) { VT[k] = VB[k]; ok(VT[k]); } return; }
        const b = order[i++]; busy++;
        loadBook(k, b, false).then(() => { busy--; next(); }, (e) => { busy--; if (!bad) { bad = true; VP[k] = null; ko(e); } });
      };
      for (let j = 0; j < 4; j++) next();
    });
  }
  return VP[k];
}""")
rep("""let wjP = null, wjOn = (() => {""", """let wjP = null, wjSettled = false, wjOn = (() => {""")
rep("""      }, (e) => { wjP = null; throw e; });
  }
  return wjP;
}""", """      }, (e) => { wjP = null; throw e; });
    wjP.then(() => { wjSettled = true; }, () => { wjSettled = true; });   /* llegó (o no): lo que espera al texto ya no lo espera */
  }
  return wjP;
}""")
rep("""    vprom = Promise.all([loadText(k), wjLoad().catch(() => null)]).then(([a]) => { vtext = a; vstate = 'ready'; }).catch(() => { vstate = 'error'; });""",
    """    vprom = Promise.all([loadText(k, rdBooks()), wjLoad().catch(() => null)]).then(([a]) => { vtext = a; vstate = 'ready'; textReady(); }).catch(() => { vstate = 'error'; });""")
rep("""/* cambiar de versión: se baja si hace falta y se redibuja la lista en el mismo lugar */""",
    """/* llegó toda la Biblia: lo que solo esperaba por eso (Copiar el texto en Lectura; en Memorizar, «+» al final de un libro) */
function textReady() {
  if (!ready) return;
  if (rd.on) { syncCopy(); syncMenuItems(); }
  if ($('mzDlg').open && mz.it) mzOptsSync();
}
/* los libros del pasaje que se ve (para bajarlos primero) */
function rdBooks() {
  const a = [];
  for (const b of pas.blocks) for (const k of booksOf(b.v0, b.v1)) if (!a.includes(k)) a.push(k);
  return a;
}
/* cambiar de versión: se baja si hace falta y se redibuja la lista en el mismo lugar */""")

# Lectura: un pasaje en una sola versión espera solo a sus libros (y al rojo)
rep("""  const T = VT[k] || vtext, col = el('div', 'rd-col'), main = k === mainVer();""",
    """  const T = txOf(k) || vtext, col = el('div', 'rd-col'), main = k === mainVer();""")
rep("""  const t = pas.word ? pas.word.s[0] : '';
  if (vstate === 'ready' && (verPref !== 'ambas' || VT.bes) && (!t || (OG.lex[t] && OG.conc[t]))) { syncFlt(); syncViewItem(); fill(); return; }   /* ya está todo: sin esperas */
  if (!same) body.textContent = '';
  syncFlt(); syncCopy(); syncViewItem(); syncMenuItems(); rdRunSync();
  if (vstate === 'error') vprom = null;
  const need = [loadVerseText()];
  if (verPref === 'ambas' && !VT.bes) need.push(loadText('bes').catch(() => null));
  if (t) { need.push(ogLex(t), ogConc(t)); if (t === 'H') ogHebFont(); }
  Promise.all(need).then(() => {
    if (gen !== rd.gen || !rd.on) return;
    if (vstate !== 'ready') throw new Error('texto');
    fill();
  }).catch(() => {""", """  const t = pas.word ? pas.word.s[0] : '';
  const k = mainVer(), bks = !t && pas.search == null && verPref !== 'ambas' ? rdBooks() : null;   /* un pasaje en una sola versión: basta con sus libros */
  if (bks ? hasBooks(k, bks) && wjSettled : vstate === 'ready' && (verPref !== 'ambas' || VT.bes) && (!t || (OG.lex[t] && OG.conc[t]))) { syncFlt(); syncViewItem(); fill(); return; }   /* ya está todo: sin esperas */
  if (!same) body.textContent = '';
  syncFlt(); syncCopy(); syncViewItem(); syncMenuItems(); rdRunSync();
  if (vstate === 'error') vprom = null;
  const need = bks ? [loadBooks(k, bks, true), wjLoad().catch(() => null)] : [loadVerseText()];
  if (!bks && verPref === 'ambas' && !VT.bes) need.push(loadText('bes').catch(() => null));
  if (t) { need.push(ogLex(t), ogConc(t)); if (t === 'H') ogHebFont(); }
  const wait = waitFirst(Promise.all(need));
  wait.then(() => {
    if (gen !== rd.gen || !rd.on) return;
    if (bks ? !hasBooks(k, bks) : vstate !== 'ready') throw new Error('texto');
    fill();
  }).catch(() => {""")
rep("""function renderLectura() {
  const body = $('listBody'), title = $('lsTitle'), sub = $('lsSub');""", """/* lo que se espera al abrir (el libro que se lee, las conexiones de Estudio o el versículo de memoria): el resto se baja después */
const firstWaits = [];
let bgStarted = false;
function waitFirst(p) { if (!bgStarted) firstWaits.push(p.catch(() => null)); return p; }
function renderLectura() {
  const body = $('listBody'), title = $('lsTitle'), sub = $('lsSub');""")

# la hoja del versículo: su texto, en cuanto llega su libro
rep("""  if (vstate !== 'ready') {
    box.append(el('p', 'rds-wait', 'Cargando el texto…'));
    loadVerseText().then(() => { if (rdsCur && rdsCur.v === v && rdsCur.e === v + x) rdsFillText(v, x, true); });
    return;
  }
  const p = el('p', 'rds-tx'); p.append(stTextNodes(v, x, 14));""", """  const k = mainVer(), bs = verPref !== 'ambas' ? booksOf(v, v + x) : null, here = () => rdsCur && rdsCur.v === v && rdsCur.e === v + x;
  if (bs ? !(hasBooks(k, bs) && wjSettled) : vstate !== 'ready') {   /* en una sola versión, basta con su libro */
    box.append(el('p', 'rds-wait', 'Cargando el texto…'));
    (bs ? Promise.all([loadBooks(k, bs, true), wjLoad().catch(() => null)]) : loadVerseText()).then(() => { if (here()) rdsFillText(v, x, true); },
      () => { if (here()) { box.textContent = ''; box.append(el('p', 'rds-wait', 'No se pudo cargar el texto. Revisa la conexión.')); } });
    return;
  }
  const p = el('p', 'rds-tx'); p.append(stTextNodes(v, x, 14));""")
rep("""function rowAt(v) {
  let s = v; while (s > 0 && !vtext[s] && v - s < 14) s--;
  let j = s + 1; while (j < TOTAL && !vtext[j]) j++;
  return { s, e: j - 1, text: vtext[s] || '' };
}""", """function rowAt(v) {                                    /* (antes de que llegue todo, con lo que hay: la hoja de un versículo) */
  const T = vtext || txOf(mainVer()) || [];
  let s = v; while (s > 0 && !T[s] && v - s < 14) s--;
  let j = s + 1; while (j < TOTAL && !T[j]) j++;
  return { s, e: j - 1, text: T[s] || '' };
}""")
rep("""  let i = rowAt(v).s, pc = verseChap[v], n = 0;
  while (i <= e) {
    let j = i + 1; while (j < TOTAL && !vtext[j]) j++;
    const t = vtext[i];""", """  const T = vtext || txOf(mainVer()) || [];
  let i = rowAt(v).s, pc = verseChap[v], n = 0;
  while (i <= e) {
    let j = i + 1; while (j < TOTAL && !T[j]) j++;
    const t = T[i];""")

# Memorizar: solo sus libros
rep("""function mzRows(k, v, x) {
  const T = VT[k], out = []; if (!T) return out;""", """const mzHas = (it) => hasBooks(it.k, booksOf(it.v, it.v + it.x));   /* ya está el texto de sus libros */
function mzRows(k, v, x) {
  const T = txOf(k), out = []; if (!T) return out;""")
rep("""  const t = VT[k][r.s], tl = rd.titles && rd.titles.get(r.s);""", """  const t = txOf(k)[r.s], tl = rd.titles && rd.titles.get(r.s);""")
rep("""  if (it.c) return it.c.replace(/\\s+/g, ' ').slice(0, 300);
  if (!VT[it.k]) return '';""", """  if (it.c) return it.c.replace(/\\s+/g, ' ').slice(0, 300);
  if (!mzHas(it)) return '';""")
rep("""  const it = mz.it; if (!it || !VT[it.k]) return null;""", """  const it = mz.it; if (!it || !mzHas(it)) return null;""")
rep("""  const rows = VT[it.k] ? mzRows(it.k, it.v, it.x) : [], nx = mzSide(1);""", """  const rows = mzHas(it) ? mzRows(it.k, it.v, it.x) : [], nx = mzSide(1);""")
rep("""  const it = mz.it; if (!it || !VT[it.k]) return;""", """  const it = mz.it; if (!it || !mzHas(it)) return;""")
rep("""  const out = [];
  if (!VT[it.k]) return '';""", """  const out = [];
  if (!mzHas(it)) return '';""")
rep("""  if (it.c) return it.c;
  if (!VT[it.k]) return '';""", """  if (it.c) return it.c;
  if (!mzHas(it)) return '';""")
rep("""  const need = [];
  if (!VT[it.k]) need.push(loadText(it.k));
  if (!WJ[it.k]) need.push(wjLoad().catch(() => null));""", """  const need = [];
  if (!mzHas(it)) need.push(loadBooks(it.k, booksOf(it.v, it.v + it.x), true));   /* solo sus libros: lo demás, después */
  if (!WJ[it.k]) need.push(wjLoad().catch(() => null));""")
rep("""  if (need.length) Promise.all(need).then(go, () => { if (d.open && mz.it === it) $('mzTx').textContent = 'No se pudo cargar el texto. Revisa la conexión.'; });""",
    """  if (need.length) waitFirst(Promise.all(need)).then(go, () => { if (d.open && mz.it === it) $('mzTx').textContent = 'No se pudo cargar el texto. Revisa la conexión.'; });""")
rep("""  const ks = [...new Set(mzLoad().map((it) => it.k))].filter((k) => !VT[k]);
  if (ks.length) Promise.all(ks.map((k) => loadText(k).catch(() => null))).then(() => { if (d.open) mzListRender(); });   /* para el texto de cada uno */""",
    """  const miss = mzLoad().filter((it) => !mzHas(it));
  if (miss.length) Promise.all(miss.map((it) => loadBooks(it.k, booksOf(it.v, it.v + it.x), true).catch(() => null))).then(() => { if (d.open) mzListRender(); });   /* el texto de cada uno: sus libros */""")
rep("""    if (added.length) { box.value = ''; if (!VT[k]) loadText(k).then(() => { if (li.open) mzListRender(); }, () => {}); }""",
    """    if (added.length) { box.value = ''; const miss = mzLoad().filter((it) => !mzHas(it)); if (miss.length) Promise.all(miss.map((it) => loadBooks(it.k, booksOf(it.v, it.v + it.x), true))).then(() => { if (li.open) mzListRender(); }, () => {}); }""")

# escuchar en Lectura: en cuanto se ve el pasaje (no hace falta toda la Biblia)
rep("""  if (vstate !== 'ready') { toast('Todavía se está cargando el texto.'); return; }
  const items = ttsItems();""", """  if (vstate !== 'ready' && !(rd.on && $('listBody').querySelector('.rd-v'))) { toast('Todavía se está cargando el texto.'); return; }
  const items = ttsItems();""")
rep("""    const v = +it.e.dataset.v, x = +it.e.dataset.e - v, T = VT[it.e.dataset.ver] || vtext, tx = T[v] || '';""",
    """    const v = +it.e.dataset.v, x = +it.e.dataset.e - v, T = txOf(it.e.dataset.ver) || vtext || [], tx = T[v] || '';""")

# ======================= C. al abrir: sin esperar las conexiones; lo demás, en segundo plano =======================
rep("""async function init() {
  buildStaticUi();
  const capText = fetch('data/refs-cap.b64.txt').then((r) => (r.ok ? r.text() : null)).catch(() => null);     /* en paralelo */
  const tipText = fetch('data/refs-clase.b64.txt').then((r) => (r.ok ? r.text() : null)).catch(() => null);
  try { await loadData(); } catch (err) {
    $('jumpMsg').classList.add('err');
    $('jumpMsg').textContent = 'No se pudieron cargar los datos. Recarga la página (' + err.message + ').';
    return;
  }
  parseSameChapter(await capText);
  parseClase(await tipText);
  readTokens();""", """function init() {
  buildStaticUi();
  try { buildStructure(); } catch (err) {
    $('jumpMsg').classList.add('err');
    $('jumpMsg').textContent = 'No se pudieron cargar los datos. Recarga la página (' + err.message + ').';
    return;
  }
  readTokens();""")
rep("""/* El texto (unos 4 MB) se baja en segundo plano al abrir la página, porque la lista lo muestra; no en ahorro de datos ni en
   redes 2G (ahí se baja con la primera búsqueda). */
function prefetchVerseText() {
  const nc = navigator.connection;
  if (nc && (nc.saveData || /(^|-)2g$/.test(nc.effectiveType || ''))) return;
  setTimeout(loadVerseText, 700);
}""", """/* Después de lo que se ve al abrir (en Lectura, el libro del pasaje), en segundo plano: el resto del texto y luego las
   conexiones; no en ahorro de datos ni en redes 2G (ahí se baja cada cosa al usarla). bgDone: cuando terminó (o falló). */
let bgDone = null;
function prefetchVerseText() {
  const nc = navigator.connection;
  if (nc && (nc.saveData || /(^|-)2g$/.test(nc.effectiveType || ''))) return;
  bgStarted = true;
  bgDone = Promise.all(firstWaits).then(() => new Promise((ok) => setTimeout(ok, 300)))
    .then(() => loadVerseText())
    .then(() => (refsState === 'ready' ? null : loadRefs(false)))
    .catch(() => null);
}""")
rep("""/* Instalable como app: sw.js guarda la página y los datos para abrirla sin conexión. Se registra unos segundos
   después de cargar, cuando los datos ya están en la caché del navegador, para no bajarlos dos veces. */""",
    """/* Instalable como app: sw.js guarda la página y los datos para abrirla sin conexión. Se registra cuando la página ya bajó
   el texto y las conexiones (están en la caché del navegador), para no bajarlos dos veces; a más tardar, en medio minuto. */""")
rep("""window.addEventListener('load', () => setTimeout(registerOffline, 4000));""",
    """window.addEventListener('load', () => setTimeout(() => {
  Promise.race([bgDone || Promise.resolve(), new Promise((ok) => setTimeout(ok, 30000))]).then(registerOffline);
}, 4000));""")
rep("""  if (!ready) { pending = $('jump').value; $('jumpMsg').classList.remove('err'); $('jumpMsg').textContent = 'Cargando las referencias…'; return; }""",
    """  if (!ready) { pending = $('jump').value; $('jumpMsg').classList.remove('err'); $('jumpMsg').textContent = 'Cargando…'; return; }""")

# ======================= novedades =======================
rep("""    ['Proyectar', ' ocupa toda la ventana, sin el aviso del navegador para salir de la pantalla completa.'],
    ['Memorizar', ' siempre empieza en «Leer», y en «De memoria» los botones no se esconden mientras escribes.'],
    ['Griego y Hebreo:', ' al tocarlos, la página va a las palabras (también con los estudios y la nota del versículo).'],
    ['Íconos:', ' el mismo para lo mismo en toda la app; y en un estudio, Compartir, Proyectar, Copiar y Editar están en ⋮.']""",
    """    ['Abre más rápido:', ' baja primero solo el libro que vas a leer; el resto de la Biblia llega mientras lees.'],
    ['Las conexiones', ' se bajan la primera vez que estudias (o mientras lees, si no tienes activado el ahorro de datos).'],
    ['Con poca señal,', ' un versículo de memoria o un pasaje que te comparten se abre en segundos.']""")

for bad in ('loadData', "VERS[k].file", "'data/bes.txt'", "'data/rv1909.txt'"):
    assert bad not in s, bad
open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
