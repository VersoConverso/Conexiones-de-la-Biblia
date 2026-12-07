"""v37: palabras en hebreo, arameo y griego de cada versículo, ficha de cada palabra y concordancia por número Strong."""
import re
W = '..'
s = open(f'{W}/index.v36_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:120])
    s = s.replace(old, new)

# ---------- CSS ----------
rep('''  --font-display: "Literata", "Iowan Old Style", Georgia, serif;''',
'''  --font-display: "Literata", "Iowan Old Style", Georgia, serif;
  --font-heb: "Noto Serif Hebrew", "SBL Hebrew", "Ezra SIL", "Taamey Frank CLM", "Times New Roman", serif;
  --font-grc: "Literata", "Gentium Plus", "SBL Greek", "Noto Serif", "Times New Roman", serif;''')
rep('''.sr-list { max-width: 920px; margin: 0; padding: 0; list-style: none; }''',
'''.sr-list { max-width: 920px; margin: 0; padding: 0; list-style: none; }
/* ---------- hebreo, arameo y griego ---------- */
.lv-hl { display: flex; align-items: center; gap: 8px; min-width: 0; }
.og-btn { flex: none; height: 26px; padding: 0 10px; border: 1px solid var(--axis); border-radius: 13px; background: var(--surface); color: var(--ink-2); font: 600 calc(12px * var(--fsr))/1 var(--font-body); cursor: pointer; }
.og-btn:hover { color: var(--ink); background: var(--grid); }
.og-btn[aria-expanded="true"] { border-color: var(--ink); background: var(--ink); color: var(--surface); }
.og { max-width: 860px; padding: 10px 0 12px; border-bottom: 1px solid var(--grid); }
.og-ws { display: flex; flex-wrap: wrap; gap: 6px; }
.og-w { display: inline-flex; flex-direction: column; align-items: center; gap: 1px; min-width: 44px; padding: 5px 8px 7px; border: 1px solid var(--grid); border-radius: 8px; background: var(--page); color: var(--ink); font: inherit; text-align: center; cursor: pointer; }
.og-w:hover, .og-w:focus-visible { border-color: var(--axis); }
.og-o { font: 400 calc(22px * var(--fs))/1.4 var(--font-heb); }
.og-ws[lang="grc"] .og-o { font: 400 calc(19px * var(--fs))/1.4 var(--font-grc); }
.og-af { color: var(--ink-2); }
.og-tr { font: italic 400 calc(12px * var(--fsr))/1.25 var(--font-body); color: var(--ink-2); unicode-bidi: isolate; }
.og-g { unicode-bidi: isolate; max-width: 14em; font: 400 calc(12.5px * var(--fsr))/1.25 var(--font-body); color: var(--ink); overflow-wrap: break-word; }
.og-vn { align-self: center; padding: 0 2px; font: 600 11px/1 var(--font-body); color: var(--ink-2); }
.og-hint { margin: 8px 0 0; max-width: 70ch; color: var(--ink-2); font-size: calc(12.5px * var(--fsr)); line-height: 1.4; }
.og-wait { margin: 2px 0; color: var(--ink-2); font-size: 13px; }
.ls-lemma { font-family: var(--font-heb); font-weight: 400; }
.ls-lemma:lang(grc) { font-family: var(--font-grc); }
.ls-ltr { font: italic 400 0.55em/1 var(--font-body); color: var(--ink-2); }
.wd-more { margin: 12px 0 4px; }
.wd { width: min(460px, calc(100vw - 20px)); max-height: calc(100vh - 20px); padding: 0; border: 1px solid var(--axis); border-radius: 12px; background: var(--surface); color: var(--ink); box-shadow: 0 16px 48px rgba(0, 0, 0, 0.3); overscroll-behavior: contain; }
.wd::backdrop { background: rgba(0, 0, 0, 0.45); }
.wd-head { position: sticky; top: 0; z-index: 1; display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; padding: 12px 14px 10px 18px; background: var(--surface); border-bottom: 1px solid var(--grid); }
.wd-word { display: block; font: 400 34px/1.35 var(--font-heb); text-align: left; }
.wd-word:lang(grc) { font: 400 30px/1.35 var(--font-grc); }
.wd-tr { display: block; color: var(--ink-2); font-size: 14px; }
.wd-tr i { font-size: 15px; }
.wd-body { padding: 4px 18px 18px; font-size: 14.5px; line-height: 1.5; }
.wd-body h3 { margin: 14px 0 4px; font: 600 12px/1.3 var(--font-body); letter-spacing: 0.03em; text-transform: uppercase; color: var(--ink-2); }
.wd-body p { margin: 4px 0; }
.wd-here { margin-top: 10px !important; }
.wd-parts { margin: 2px 0; padding: 0; list-style: none; }
.wd-parts li { display: flex; align-items: baseline; gap: 12px; padding: 6px 0; border-top: 1px solid var(--grid); }
.wd-parts li:first-child { border-top: 0; }
.wd-po { flex: none; min-width: 2.4em; font: 400 22px/1.3 var(--font-heb); text-align: right; }
.wd-pg small { display: block; color: var(--ink-2); font-size: 12.5px; line-height: 1.4; }
.wd-lex { display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 10px; }
.wd-lemma { font: 400 28px/1.3 var(--font-heb); }
.wd-lemma:lang(grc) { font-family: var(--font-grc); font-size: 26px; }
.wd-ltr { font-style: italic; color: var(--ink-2); }
.wd-note { color: var(--ink-2); font-size: 12.5px; }
.wd-go { margin-top: 10px; }
@media (max-width: 640px) {
  .wd { width: 100vw; max-width: 100vw; margin: auto 0 0; border-radius: 14px 14px 0 0; border-bottom: 0; max-height: 86vh; }
  .og-w { padding: 4px 7px 6px; }
}''')

# ---------- diálogo de la palabra ----------
rep('''<div class="sr" id="sr" aria-live="polite"></div>''',
'''<dialog class="wd" id="wd" aria-labelledby="wdWord">
  <div class="wd-head">
    <div><span class="wd-word" id="wdWord"></span><span class="wd-tr" id="wdTr"></span></div>
    <button class="src-x" type="button" id="wdX" aria-label="Cerrar">×</button>
  </div>
  <div class="wd-body" id="wdBody"></div>
</dialog>
<div class="sr" id="sr" aria-live="polite"></div>''')

# ---------- estado ----------
rep('''const pas = { blocks: [], text: '', search: null };    /* consulta actual de «Pasajes»; search: palabras buscadas (o null) */''',
'''const pas = { blocks: [], text: '', search: null, word: null, label: null };   /* consulta actual de «Pasajes»; search: palabras buscadas (o null);
                                                         word: concordancia de un número Strong ({ s: 'H1121' }); label: cómo se nombra en «← volver» */''')

# ---------- encabezado de cada versículo: botón «Hebreo» / «Arameo» / «Griego» ----------
rep('''  const head = el('div', 'lv-head'), h1 = el('div', 'lv-h1');
  h1.append(el('span', 'lv-hr', refText(v, 0)), groupToggle(arr.length, boxId));
  const vt = el('p', 'ls-vt lv-vt'); vt.dataset.v = String(v);
  head.append(h1, vt);''',
'''  const head = el('div', 'lv-head'), h1 = el('div', 'lv-h1'), hl = el('span', 'lv-hl');
  const ob = el('button', 'og-btn', ogLang(v)); ob.type = 'button'; ob.dataset.v = String(v);
  ob.setAttribute('aria-expanded', String(ogOpen.has(v))); ob.title = 'Ver las palabras de ' + refText(v, 0) + ' en ' + ogLang(v).toLowerCase();
  hl.append(el('span', 'lv-hr', refText(v, 0)), ob);
  h1.append(hl, groupToggle(arr.length, boxId));
  const vt = el('p', 'ls-vt lv-vt'); vt.dataset.v = String(v);
  head.append(h1, vt);''')
rep('''  sec.append(head, box);
  return sec;
}
/* vista compacta''', '''  sec.append(head);
  if (ogOpen.has(v)) sec.append(ogPanel(v));
  sec.append(box);
  return sec;
}
/* vista compacta''')

# ---------- clics en la lista ----------
rep('''function onListClick(e) {
  const t = e.target; if (!t || !t.closest) return;''',
'''function onListClick(e) {
  const t = e.target; if (!t || !t.closest) return;
  const ob = t.closest('.og-btn'); if (ob) { ogToggle(ob); return; }
  const ow = t.closest('.og-w'); if (ow) { ogShow(+ow.dataset.v, +ow.dataset.i); return; }''')

# ---------- lista: concordancia ----------
rep('''  if (pas.search != null) { renderSearch(); return; }
  $('lsMenuBtn').hidden = false;''', '''  if (pas.word) { renderWord(); return; }
  if (pas.search != null) { renderSearch(); return; }
  $('lsMenuBtn').hidden = false;''')

# ---------- consultas: número Strong ----------
rep('''function runPassages(text, opts) {
  const sq = textQuery(text);''', '''function runPassages(text, opts) {
  const wq = wordQuery(text);
  if (wq) return runWord(wq, opts || {});
  const sq = textQuery(text);''')
rep('''  pas.blocks = r.blocks; pas.text = pasLabel(r.blocks); pas.search = null;
  msg.textContent''', '''  pas.blocks = r.blocks; pas.text = pasLabel(r.blocks); pas.search = null; pas.word = null; pas.label = null;
  msg.textContent''')
rep('''  pas.blocks = []; pas.search = query; pas.text = '«' + query + '»';''',
'''  pas.blocks = []; pas.search = query; pas.text = '«' + query + '»'; pas.word = null; pas.label = null;''')

# ---------- historial ----------
rep('''const navSnap = () => ({ text: pas.text, y: window.scrollY, showAll: [...ls.showAll], view: ls.view, open: ls.open });''',
'''const navSnap = () => ({ text: pas.text, label: pas.label, y: window.scrollY, showAll: [...ls.showAll], view: ls.view, open: ls.open });''')
rep('''  const on = pas.blocks.length > 0 || pas.search != null;
  b.hidden = !top || !on; f.hidden = !nx || !on;
  if (top) { b.textContent = '← ' + top.text; b.title = 'Volver a ' + top.text; b.setAttribute('aria-label', 'Volver a ' + top.text); }
  if (nx) { f.textContent = nx.text + ' →'; f.title = 'Avanzar a ' + nx.text; f.setAttribute('aria-label', 'Avanzar a ' + nx.text); }''',
'''  const on = pas.blocks.length > 0 || pas.search != null || !!pas.word;
  b.hidden = !top || !on; f.hidden = !nx || !on;
  if (top) { const n = top.label || top.text; b.textContent = '← ' + n; b.title = 'Volver a ' + n; b.setAttribute('aria-label', 'Volver a ' + n); }
  if (nx) { const n = nx.label || nx.text; f.textContent = n + ' →'; f.title = 'Avanzar a ' + n; f.setAttribute('aria-label', 'Avanzar a ' + n); }''')
rep('''function restoreFrom(top) {''', '''/* concordancia de un número Strong, como «ir» a un pasaje (agrega una entrada al historial) */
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
function restoreFrom(top) {''')
rep('''  const sq = textQuery(pt), r = sq ? null : parsePassages(pt);
  const canon = sq ? '«' + sq + '»' : r.blocks.length ? pasLabel(r.blocks) : '';''',
'''  const wq = wordQuery(pt), sq = wq ? null : textQuery(pt), r = sq || wq ? null : parsePassages(pt);
  const canon = wq || (sq ? '«' + sq + '»' : r.blocks.length ? pasLabel(r.blocks) : '');''')
rep('''  if (/^buscar=/.test(t)) { const q = t.slice(7).trim(); return q ? '«' + q + '»' : null; }   /* búsqueda de palabras */''',
'''  if (/^buscar=/.test(t)) { const q = t.slice(7).trim(); return q ? '«' + q + '»' : null; }   /* búsqueda de palabras */
  if (/^palabra=/.test(t)) return wordQuery(t.slice(8));                                    /* concordancia: #palabra=H1121 */''')
rep('''const curHash = () => (pas.search != null ? '#buscar=' + encodeURIComponent(pas.search) : pas.blocks.length ? '#' + pasHash(pas.blocks) : '');''',
'''const curHash = () => (pas.word ? '#palabra=' + pas.word.s : pas.search != null ? '#buscar=' + encodeURIComponent(pas.search) : pas.blocks.length ? '#' + pasHash(pas.blocks) : '');''')
rep('''  const fromHash = pasHashText(), sq0 = fromHash ? textQuery(fromHash) : null;
  const pr = fromHash && !sq0 ? parsePassages(fromHash) : { blocks: [], errors: [] };''',
'''  const fromHash = pasHashText(), wq0 = fromHash ? wordQuery(fromHash) : null, sq0 = fromHash && !wq0 ? textQuery(fromHash) : null;
  const pr = fromHash && !sq0 && !wq0 ? parsePassages(fromHash) : { blocks: [], errors: [] };''')
rep('''  if (sq0) { pas.search = sq0; pas.text = '«' + sq0 + '»'; $('jump').value = sq0; syncClear(); }   /* enlace a una búsqueda de palabras */''',
'''  if (sq0) { pas.search = sq0; pas.text = '«' + sq0 + '»'; $('jump').value = sq0; syncClear(); }   /* enlace a una búsqueda de palabras */
  if (wq0) { pas.word = { s: wq0 }; pas.text = wq0; $('jump').value = wq0; syncClear(); }           /* enlace a una concordancia */''')

# ---------- menú ⋮ y compartir en la concordancia ----------
rep('''  if (pas.search != null || !bl.length) return -1;''', '''  if (pas.search != null || pas.word || !bl.length) return -1;''')
rep('''  const words = pas.search != null, c = wholeChapterOf();''', '''  const words = pas.search != null || !!pas.word, c = wholeChapterOf();''')
rep('''function shareMessage() {
  if (pas.search != null) {''', '''function shareMessage() {
  if (pas.word) {
    const w = wdLast && wdLast.s === pas.word.s ? wdLast : null, out = [pas.label || pas.word.s];
    if (w) {
      out[0] += ' — «' + w.meaning + '» (Strong ' + w.s + '): ' + plural(w.n, 'vez', 'veces') + ' en ' + plural(w.nv, 'versículo', 'versículos') + ' del texto ' + w.lang + '.';
      out.push(w.refs.join(' · ') + (w.nr > w.refs.length ? ' y ' + fmt(w.nr - w.refs.length) + ' más' : ''));
    }
    out.push('', SITE + curHash());
    return out.join('\\n');
  }
  if (pas.search != null) {''')
rep('''  const data = { title: (pas.search != null ? '«' + pas.search + '»' : pasLabel(pas.blocks)) + ' · Conexiones de la Biblia', text };''',
'''  const data = { title: (pas.word ? pas.label || pas.word.s : pas.search != null ? '«' + pas.search + '»' : pasLabel(pas.blocks)) + ' · Conexiones de la Biblia', text };''')

# ---------- novedades ----------
rep('''  id: '2026-11-29.2', fecha: '29 de noviembre de 2026',
  consejos: [
    ['Toca una referencia', ' para estudiarla; mantenla pulsada para copiarla.'],
    ['¿No recuerdas la cita?', ' Escribe palabras del versículo. Al tocar el cuadro vacío verás tus búsquedas recientes.'],
    ['En el menú ⋮', ' puedes compartir (por WhatsApp o cualquier app del teléfono) y ver el capítulo completo.']
  ]''', '''  id: '2026-11-29.3', fecha: '29 de noviembre de 2026',
  consejos: [
    ['Nuevo: hebreo y griego.', ' Junto a cada versículo, toca «Hebreo» o «Griego» para ver sus palabras originales, con su pronunciación y su significado.'],
    ['Toca una palabra original', ' para ver su forma gramatical, su significado y en qué otros versículos aparece.'],
    ['¿Conoces el número Strong?', ' Escríbelo en el cuadro de búsqueda; por ejemplo, G26 (ἀγάπη, amor) o H2617 (חֶסֶד, misericordia).']
  ]''')

# ---------- el código nuevo, antes de «búsqueda de palabras en la RV1909» ----------
CODE = r'''/* ---------- hebreo, arameo y griego: las palabras originales de cada versículo ----------
   Datos de STEPBible (Tyndale House, CC BY 4.0), en data/orig/, con la numeración de la King James que usa la página.
   bNN.txt: una línea por versículo; palabras separadas por tabulador: original|transliteración|significado|gramática|ids.
   En el hebreo, «/» separa prefijos, palabra y sufijos, y en ids la palabra principal lleva «*».
   lexH.json y lexG.json: palabra de diccionario, transliteración, significado y clase de cada id; etiquetas de gramática;
   número Strong con cuántas veces aparece. concH.txt y concG.txt: versículos de cada número Strong (diferencias en base 36).
   Se bajan solo al abrirlos (el libro que se consulta), y el service worker los guarda para usarlos sin conexión. */
const OG = { lex: {}, lexP: {}, book: {}, bookP: {}, conc: {}, concP: {}, heb: false };
const ogOpen = new Set();                               /* versículos con las palabras originales abiertas (se conservan al redibujar) */
const OG_ARAM = [[26, 2, 4, 7, 28], [14, 4, 8, 6, 18], [14, 7, 12, 7, 26], [23, 10, 11, 10, 11]];   /* Daniel, Esdras y Jeremías en arameo */
const ogTest = (v) => (chapBook[verseChap[v]] < NT_FIRST ? 'H' : 'G');
function ogAram(v) {
  const c = verseChap[v], b = chapBook[c], ch = chapNum[c], vn = verseNo(v);
  return OG_ARAM.some(([bb, c1, v1, c2, v2]) => b === bb && (ch > c1 || (ch === c1 && vn >= v1)) && (ch < c2 || (ch === c2 && vn <= v2)));
}
const ogLang = (v) => (ogTest(v) === 'G' ? 'Griego' : ogAram(v) ? 'Arameo' : 'Hebreo');
const ogLangAttr = (v) => (ogTest(v) === 'G' ? 'grc' : ogAram(v) ? 'arc' : 'he');
function ogFetch(url, json) {
  return fetch(url).then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status); return json ? r.json() : r.text(); });
}
function ogLoad(kind, key, url, json, parse) {
  const P = OG[kind + 'P'];
  if (!P[key]) P[key] = ogFetch(url, json).then((d) => { OG[kind][key] = parse ? parse(d) : d; return OG[kind][key]; }, (e) => { P[key] = null; throw e; });
  return P[key];
}
const ogLex = (t) => ogLoad('lex', t, 'data/orig/lex' + t + '.json', true);
const ogBook = (b) => ogLoad('book', b, 'data/orig/b' + String(b + 1).padStart(2, '0') + '.txt', false, (x) => x.split('\n'));
const ogConc = (t) => ogLoad('conc', t, 'data/orig/conc' + t + '.txt', false, (x) => x.split('\n'));
function ogHebFont() {                                  /* la letra hebrea con vocales se pide solo cuando hace falta */
  if (OG.heb) return;
  OG.heb = true;
  const l = document.createElement('link');
  l.rel = 'stylesheet'; l.href = 'https://fonts.googleapis.com/css2?family=Noto+Serif+Hebrew:wght@400;600&display=swap';
  document.head.append(l);
}
function ogWords(v) {
  const b = chapBook[verseChap[v]], lines = OG.book[b], line = lines ? lines[v - chapStart[bookFirst[b]]] : '';
  if (!line) return [];
  return line.split('\t').map((w, i) => {
    const f = w.split('|'), raw = (f[4] || '').split(',');
    const mi = Math.max(0, raw.findIndex((x) => x[0] === '*'));
    return { i, o: f[0], tr: f[1] || '', g: f[2] || '', gi: parseInt(f[3], 36), ids: raw.map((x) => parseInt(x.replace('*', ''), 36)), mi };
  });
}
/* «mano: poder» (sentido de la palabra en ese número Strong) → «mano, en el sentido de «poder»» */
function ogMeaning(g) {
  const k = g.indexOf(': ');
  return g[0] !== '[' && k > 0 ? g.slice(0, k) + ', en el sentido de «' + g.slice(k + 2) + '»' : g;
}
function ogPanel(v) {
  const t = ogTest(v), box = el('div', 'og');
  box.dataset.v = String(v);
  box.append(el('p', 'og-wait', 'Cargando las palabras en ' + ogLang(v).toLowerCase() + '…'));
  if (t === 'H') ogHebFont();
  Promise.all([ogLex(t), ogBook(chapBook[verseChap[v]])]).then(() => ogFill(box, v), () => {
    box.textContent = '';
    box.append(el('p', 'og-wait', 'No se pudieron cargar las palabras originales. Revisa la conexión y vuelve a intentarlo.'));
  });
  return box;
}
function ogFill(box, v) {
  const t = ogTest(v), r = rowAt(v), s0 = r.text ? r.s : v, e0 = r.text ? r.e : v;
  const ws = el('div', 'og-ws');
  ws.dir = t === 'H' ? 'rtl' : 'ltr'; ws.lang = ogLangAttr(v);
  for (let k = s0; k <= e0; k++) {                       /* si la RV1909 junta versículos, van todos, cada uno con su número */
    if (e0 > s0) ws.append(el('span', 'og-vn', String(verseNo(k))));
    for (const w of ogWords(k)) ws.append(ogCard(w, k, t));
  }
  box.textContent = '';
  box.append(ws, el('p', 'og-hint', (t === 'H' ? 'Debajo de cada palabra va su significado básico, no la traducción del versículo.'
    : 'Debajo de cada palabra va una traducción literal.') + ' Toca una palabra para ver su forma, su significado y dónde más aparece.'));
}
function ogCard(w, k, t) {
  const b = el('button', 'og-w'), o = el('span', 'og-o'), parts = w.o.split('/');
  b.type = 'button'; b.dataset.v = String(k); b.dataset.i = String(w.i);
  if (parts.length > 1 && parts.length === w.ids.length) parts.forEach((p, j) => o.append(j === w.mi ? document.createTextNode(p) : el('span', 'og-af', p)));
  else o.textContent = parts.join('');
  const tr = el('span', 'og-tr', w.tr), g = el('span', 'og-g', w.g);
  tr.dir = 'ltr'; g.dir = 'ltr';                        /* sin esto, en el hebreo (de derecha a izquierda) el apóstrofo de «'elohím» se va al otro lado */
  b.append(o, tr, g);
  b.setAttribute('aria-label', parts.join('') + ', ' + w.tr + ': ' + w.g);
  return b;
}
function ogToggle(btn) {
  const sec = btn.closest('.ls-grp'), v = +btn.dataset.v;
  if (!sec) return;
  const cur = sec.querySelector(':scope > .og');
  if (cur) { cur.remove(); ogOpen.delete(v); btn.setAttribute('aria-expanded', 'false'); return; }
  ogOpen.add(v); btn.setAttribute('aria-expanded', 'true');
  sec.querySelector(':scope > .lv-head').after(ogPanel(v));
}
/* ficha de una palabra: cómo está escrita aquí (partes y gramática) y la palabra de diccionario, con cuántas veces aparece */
function ogShow(v, i) {
  const t = ogTest(v), L = OG.lex[t], w = ogWords(v)[i];
  if (!L || !w) return;
  const id = w.ids[w.mi], en = L.e[id], lang = ogLangAttr(v), dir = t === 'H' ? 'rtl' : 'ltr';
  const labs = String(L.gram[w.gi] || '').slice(2).split(' + '), parts = w.o.split('/');
  const word = $('wdWord');
  word.textContent = parts.join(''); word.lang = lang; word.dir = dir;
  const tr = $('wdTr'); tr.textContent = ''; tr.append(el('i', null, w.tr), ' · ' + refText(v, 0));
  const body = $('wdBody'); body.textContent = '';
  const here = el('p', 'wd-here');
  here.append(t === 'H' ? 'Significado básico: ' : 'Traducción literal aquí: ', el('b', null, w.g));
  body.append(here, el('h3', null, 'Forma'));
  if (parts.length > 1 && parts.length === w.ids.length && labs.length === parts.length) {
    const ul = el('ul', 'wd-parts');
    parts.forEach((p, j) => {
      const li = el('li'), po = el('span', 'wd-po', p), g = el('span', 'wd-pg'), ej = L.e[w.ids[j]];
      po.lang = lang; po.dir = dir;
      g.append(el('b', null, j === w.mi ? (ej ? ogMeaning(ej[2]) : '') : (ej ? ej[2] : '')), el('small', null, labs[j]));
      li.append(po, g); ul.append(li);
    });
    body.append(ul);
  } else body.append(el('p', null, labs.join(' + ')));
  if (!en) { wdOpen(); return; }
  body.append(el('h3', null, 'Palabra de diccionario'));
  const lx = el('p', 'wd-lex'), lm = el('span', 'wd-lemma', en[0]);
  lm.lang = lang; lm.dir = dir;
  lx.append(lm, el('span', 'wd-ltr', en[1]));
  body.append(lx, el('p', null, ogMeaning(en[2]) + (L.pos[en[3]] ? ' · ' + L.pos[en[3]] : '')));
  const base = en[4] >= 0 ? L.base[en[4]] : null;
  if (base) {
    body.append(el('p', null, 'Aparece ' + plural(base[1], 'vez', 'veces') + ' en ' + plural(base[2], 'versículo', 'versículos') + ' · número Strong ' + base[0]));
    const go = el('button', 'btn wd-go', 'Ver dónde aparece'); go.type = 'button';
    go.addEventListener('click', () => { wdClose(); goWord(base[0], id); });
    body.append(go);
  } else body.append(el('p', 'wd-note', 'Es un prefijo o un sufijo: se une a otras palabras y no tiene número Strong propio.'));
  wdOpen();
}
function wdOpen() {
  const d = $('wd'); hideVtip();
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
  $('wdBody').scrollTop = 0; d.scrollTop = 0;
}
function wdClose() { const d = $('wd'); if (d.close) d.close(); else d.removeAttribute('open'); }
function wireWord() {
  const d = $('wd');
  $('wdX').addEventListener('click', wdClose);
  d.addEventListener('click', (e) => { if (e.target === d) wdClose(); });      /* clic en el fondo */
}

/* ---------- concordancia: versículos donde aparece un número Strong ----------
   «H1121», «h 1121» o «G26» en el cuadro de búsqueda; enlace #palabra=H1121. Se cuentan juntos todos sus sentidos. */
const WD_PAGE = 50;
let wdGen = 0, wdLast = null;
function wordQuery(text) {
  const m = /^\s*([hg])\s*0*(\d{1,4})\s*$/i.exec(String(text || ''));
  return m && +m[2] > 0 ? m[1].toUpperCase() + (+m[2]) : null;
}
function runWord(s, o) {
  const msg = $('jumpMsg');
  msg.textContent = ''; msg.classList.remove('err');
  const keep = pas.word && pas.word.s === s ? pas.label : null;
  pas.blocks = []; pas.search = null; pas.word = { s, id: o.id }; pas.text = s; pas.label = keep || s;
  if (o.clearNav) { nav.stack = []; nav.fwd = []; }
  if ($('jump').value.trim() !== s) $('jump').value = s;
  syncClear();
  renderLista();
  if (!o.noHash) syncHash();
  return true;
}
function concRow(i) {
  const r = rowAt(i), x = r.text ? r.e - r.s : 0, v = r.text ? r.s : i, full = refText(v, x), bk = chapBook[verseChap[v]];
  const li = el('li', 'sr-row'), a = el('a', 'lv-go');
  a.href = hashFor(v, x); a.dataset.go = full; a.dataset.v = String(v); a.dataset.x = String(x); a.title = 'Estudiar ' + full;
  const ref = el('span', 'lv-ref'), rv = el('span', 'lv-rv');
  rv.setAttribute('aria-hidden', 'true');
  rv.append(el('b', null, BOOKS[bk][1]), el('span', null, full.slice(BOOKS[bk][0].length + 1)));
  ref.append(el('span', 'sr', full + '. '), rv);
  const tx = el('span', 'lv-txt', r.text || 'La RV1909 no tiene texto propio para este versículo.'); tx.dataset.done = '1';
  a.append(ref, tx); li.append(a);
  return li;
}
function renderWord() {
  const wq = pas.word, s = wq.s, t = s[0], body = $('listBody'), title = $('lsTitle'), sub = $('lsSub');
  $('resCard').hidden = false; document.body.classList.add('has-res');
  $('lsFallback').hidden = true; $('lsMsg').textContent = '';
  body.textContent = '';
  ls.cur = null; $('chNav').hidden = true; $('lsMenuBtn').hidden = false;
  title.textContent = s; title.classList.remove('long');
  syncBack(); syncFlt(); syncCopy(); syncViewItem(); syncMenuItems();
  sub.textContent = 'Cargando la concordancia…';
  if (t === 'H') ogHebFont();
  const gen = ++wdGen;
  if (vstate === 'error') vprom = null;
  Promise.all([ogLex(t), ogConc(t), loadVerseText()]).then(() => {
    if (gen !== wdGen || pas.word !== wq) return;
    if (vstate !== 'ready') throw new Error('texto');
    const L = OG.lex[t], bi = L.base.findIndex((x) => x[0] === s);
    if (bi < 0) { sub.textContent = 'Ninguna palabra de ' + (t === 'H' ? 'Antiguo' : 'Nuevo') + ' Testamento tiene el número Strong ' + s + '.'; return; }
    const id = wq.id != null && L.e[wq.id] && L.e[wq.id][4] === bi ? wq.id : L.e.findIndex((x) => x[4] === bi), en = L.e[id], base = L.base[bi];
    title.textContent = '';
    const lm = el('span', 'ls-lemma', en[0]); lm.lang = t === 'G' ? 'grc' : 'he'; lm.dir = t === 'G' ? 'ltr' : 'rtl';
    title.append(lm, ' ', el('span', 'ls-ltr', en[1]));
    pas.label = en[0] + ' · ' + s; syncBack();
    sub.textContent = ogMeaning(en[2]) + ' · Strong ' + s + ' · ' + plural(base[1], 'vez', 'veces') + ' en ' + plural(base[2], 'versículo', 'versículos');
    const vs = [], seen = new Set(); let acc = 0;
    for (const d of (OG.conc[t][bi] || '').split(',')) {
      if (!d) continue;
      acc += parseInt(d, 36);
      const r = rowAt(acc), k = r.text ? r.s : acc;       /* si la RV1909 junta versículos, el pasaje va una vez */
      if (!seen.has(k)) { seen.add(k); vs.push(acc); }
    }
    wdLast = { s, meaning: en[2].split(':')[0], n: base[1], nv: base[2], nr: vs.length, lang: t === 'H' ? 'hebreo o arameo' : 'griego',
      refs: vs.slice(0, 10).map((i) => { const r = rowAt(i); return r.text ? refText(r.s, r.e - r.s) : refText(i, 0); }) };
    body.append(el('p', 'sr-note', 'Pasajes de la Reina-Valera 1909 donde el texto ' + (t === 'H' ? 'hebreo (o arameo)' : 'griego') + ' usa esta palabra, en cualquiera de sus formas'
      + (t === 'H' ? ' y con prefijos o sufijos' : '') + '. La traducción española puede decirlo con otras palabras.'));
    const ul = el('ul', 'sr-list'); body.append(ul);
    let shown = 0;
    const more = el('button', 'btn wd-more'); more.type = 'button';
    const page = () => {
      for (const i of vs.slice(shown, shown + WD_PAGE)) ul.append(concRow(i));
      shown = Math.min(vs.length, shown + WD_PAGE);
      more.hidden = shown >= vs.length;
      more.textContent = 'Ver ' + fmt(Math.min(WD_PAGE, vs.length - shown)) + ' más (de ' + fmt(vs.length - shown) + ')';
    };
    more.addEventListener('click', page);
    body.append(more);
    page();
    syncMenuItems();
    sr.textContent = en[0] + ', ' + ogMeaning(en[2]) + ': ' + plural(vs.length, 'pasaje', 'pasajes') + '.';
  }).catch(() => { if (gen === wdGen) sub.textContent = 'No se pudo cargar la concordancia. Revisa la conexión y vuelve a intentarlo.'; });
}

/* ---------- búsqueda de palabras en la RV1909 ----------'''
rep('''/* ---------- búsqueda de palabras en la RV1909 ----------''', CODE)

# ---------- arranque ----------
rep('''  readTokens();
  wireCites();''', '''  readTokens();
  wireCites();
  wireWord();''')

# ---------- Fuentes y método ----------
rep('''    <h3>Para un trabajo formal</h3>''', '''    <h3>Palabras en hebreo, arameo y griego</h3>
    <p>Junto a cada versículo, el botón «Hebreo», «Arameo» o «Griego» muestra sus palabras en el idioma original. Los datos son de <a href="https://STEPBible.github.io/STEPBible-Data/" target="_blank" rel="noopener noreferrer">STEPBible-Data</a> (Tyndale House, Cambridge, y STEPBible.org; licencia Creative Commons Attribution 4.0):</p>
    <ul>
      <li><b>Antiguo Testamento:</b> TAHOT, el texto masorético del Códice de Leningrado con sus vocales, con las lecturas que los escribas indicaron leer (<i>qeré</i>). Se quitaron los acentos de cantilación.</li>
      <li><b>Nuevo Testamento:</b> TAGNT, solo con las palabras del Texto Recibido (Scrivener, 1894), el texto griego que tradujo la Reina-Valera.</li>
      <li><b>Gramática:</b> los códigos de STEPBible (los del Open Scriptures Hebrew Bible para el hebreo y los de Robinson para el griego), expresados en español.</li>
      <li><b>Significados:</b> en el AT, debajo de cada palabra va su significado básico, armado con el de sus partes («y-a-su-hijo»); en el NT, la traducción literal palabra por palabra de la columna española de TAGNT, del Proyecto GALEED (E. Barrientos) según el <a href="https://github.com/eliranwong/OpenGNT" target="_blank" rel="noopener noreferrer">Open Greek New Testament</a> (Eliran Wong, licencia CC BY-SA 4.0). Los significados de diccionario son una traducción al español, hecha para esta página, de las glosas inglesas de los léxicos breves de Tyndale (TBESH y TBESG); cuando el léxico distingue un sentido, se indica («mano, en el sentido de «poder»»). Los nombres propios llevan la forma de la RV1909, buscada automáticamente en los versículos donde aparecen.</li>
      <li><b>Pronunciación:</b> la transliteración del hebreo es la de STEPBible, con una tilde en la sílaba tónica; la del griego sigue el uso de la Concordancia Strong en español («j» para la χ y para la aspiración: <i>Jristós</i>, <i>jágios</i>).</li>
      <li><b>Dónde aparece:</b> cuenta cada palabra por su número Strong, con todos sus sentidos y formas; en el hebreo, la palabra principal (no los prefijos ni los sufijos). Se usa la numeración de la King James, como en el resto de la página; los títulos de los salmos se cuentan en el versículo 1, como en la RV1909.</li>
    </ul>
    <p>Los archivos derivados (en la carpeta <code>data/orig</code> del repositorio) se ofrecen con las mismas licencias. Son una ayuda para el estudio, no un análisis gramatical revisado palabra por palabra.</p>

    <h3>Para un trabajo formal</h3>''')
rep('''Última actualización: 27 de noviembre de 2026.''', '''Última actualización: 29 de noviembre de 2026.''')
rep('''Texto y clasificación automática: Reina-Valera 1909. Consultado el ' + hoy + '.';''',
'''Texto y clasificación automática: Reina-Valera 1909. Palabras originales: STEPBible-Data (Tyndale House, CC BY 4.0). Consultado el ' + hoy + '.';''')

open(f'{W}/build/index.html', 'w', encoding='utf-8').write(s)
print('ok', len(s))
