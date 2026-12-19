'use strict';
/* ---------- hebreo, arameo y griego: las palabras originales de cada versículo ----------
   Datos de STEPBible (Tyndale House, CC BY 4.0), en data/orig/, con la numeración de la King James que usa la página.
   bNN.txt: una línea por versículo; palabras separadas por tabulador: original|transliteración|significado|gramática|ids.
   En el hebreo, «/» separa prefijos, palabra y sufijos, y en ids la palabra principal lleva «*».
   lexH.json y lexG.json: palabra de diccionario, transliteración, significado y clase de cada id; etiquetas de gramática;
   número Strong con cuántas veces aparece. concH.txt y concG.txt: versículos de cada número Strong (diferencias en base 36).
   alH-rv.txt, alG-rv.txt, alH-bes.txt y alG-bes.txt: en el mismo orden que concH y concG, qué palabras de la fila de la
   RV1909 (o del versículo de la BES) traducen esa palabra; índices de palabra en base 36 separados por «.», contados como OVW.
   Se bajan solo al abrirlos (el libro que se consulta), y el service worker los guarda para usarlos sin conexión. */
const OG = { lex: {}, lexP: {}, book: {}, bookP: {}, conc: {}, concP: {}, al: {}, alP: {}, heb: false };
const ogOpen = new Set();                               /* versículos con las palabras originales abiertas (se conservan al redibujar) */
const OG_ARAM = [[26, 2, 4, 7, 28], [14, 4, 8, 6, 18], [14, 7, 12, 7, 26], [23, 10, 11, 10, 11]];   /* Daniel, Esdras y Jeremías en arameo */
const ogTest = (v) => (chapBook[verseChap[v]] < NT_FIRST ? 'H' : 'G');
function ogAram(v) {
  const c = verseChap[v], b = chapBook[c], ch = chapNum[c], vn = verseNo(v);
  return OG_ARAM.some(([bb, c1, v1, c2, v2]) => b === bb && (ch > c1 || (ch === c1 && vn >= v1)) && (ch < c2 || (ch === c2 && vn <= v2)));
}
const ogLang = (v) => (ogTest(v) === 'G' ? 'Griego' : ogAram(v) ? 'Arameo' : 'Hebreo');
function ogSym(b, v) {                                 /* el idioma como símbolo: Ω griego, א hebreo, א con «AR» arameo */
  const l = ogLang(v); b.textContent = '';
  b.append(l === 'Griego' ? 'Ω' : 'א'); if (l === 'Arameo') b.append(el('small', 'og-ar', 'AR'));
  b.setAttribute('aria-label', l);
}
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
const ogAlign = (t, m) => ogLoad('al', t + '-' + m, 'data/orig/al' + t + '-' + m + '.txt', false, (x) => x.split('\n'));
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
  if (t === 'H') ogHebFont();
  if (OG.lex[t] && OG.book[chapBook[verseChap[v]]]) { ogFill(box, v); return box; }   /* ya cargado: sale al momento (sin «Cargando…» ni saltos) */
  box.append(el('p', 'og-wait', 'Cargando las palabras en ' + ogLang(v).toLowerCase() + '…'));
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
  box.append(ws);
  setTimeout(() => { const a = ws.querySelector('.og-w'); if (a) hintShow('og', a, 'Toca una palabra para ver su significado'); }, 600);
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
function ogToggle(btn, still) {
  const sec = btn.closest('.ls-grp'), v = +btn.dataset.v;
  if (!sec) return;
  const cur = sec.querySelector(':scope > .og');
  if (cur) {
    const top0 = sec.getBoundingClientRect().top;
    cur.remove(); ogOpen.delete(v); btn.setAttribute('aria-expanded', 'false');
    if (!still && top0 < RUNH) window.scrollTo({ top: Math.max(0, grpTop(sec) - RUNH), behavior: 'auto' });   /* al cerrarlo estando abajo, la página se encoge: el versículo se queda arriba */
    return;
  }
  ogOpen.add(v); btn.setAttribute('aria-expanded', 'true');
  (sec.querySelector(':scope > .lv-stp') || sec.querySelector(':scope > .lv-ntp') || sec.querySelector(':scope > .lv-tabs') || sec.querySelector(':scope > .lv-head')).after(ogPanel(v));   /* después de la nota y los estudios */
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
/* el texto con las palabras de los índices js (contadas con OVW) resaltadas; las seguidas van en un solo resaltado */
function markIdx(text, js) {
  const frag = document.createDocumentFragment();
  let last = 0, k = 0, cur = null;
  for (const m of text.matchAll(OVW)) {
    if (js.has(k)) {
      const gap = text.slice(last, m.index);
      if (cur && /^\s+$/.test(gap)) cur.textContent += gap + m[0];
      else { frag.append(gap); cur = el('mark', 'hl', m[0]); frag.append(cur); }
      last = m.index + m[0].length;
    } else cur = null;
    k++;
  }
  frag.append(text.slice(last));
  return frag;
}
/* hl: fila → índices de las palabras que traducen la palabra original (llega después que la lista) */
function hlRow(tx, hl) {
  const k = +tx.dataset.k, js = hl && hl.get(k), text = vtext[k] || '';
  if (!js || !js.size || !text) return;
  tx.textContent = '';
  tx.append(wjNodes(mainVer(), k, [markIdx(text, js)]));
}
function concRow(i, hl) {
  const r = rowAt(i), x = r.text ? r.e - r.s : 0, v = r.text ? r.s : i, full = refText(v, x), bk = chapBook[verseChap[v]];
  const li = el('li', 'sr-row'), a = el('a', 'lv-go');
  a.href = hashFor(v, x); a.dataset.go = full; a.dataset.v = String(v); a.dataset.x = String(x); a.title = 'Estudiar ' + full;
  const ref = el('span', 'lv-ref'), rv = el('span', 'lv-rv');
  rv.setAttribute('aria-hidden', 'true');
  rv.append(el('b', null, BOOKS[bk][1]), el('span', null, full.slice(BOOKS[bk][0].length + 1)));
  ref.append(el('span', 'sr', full + '. '), rv);
  const tx = el('span', 'lv-txt', r.text ? '' : 'La ' + verShort() + ' no tiene texto propio para este versículo.'); tx.dataset.done = '1';
  if (r.text) tx.append(wjNodes(mainVer(), v, [r.text]));
  if (r.text) { tx.dataset.k = String(v); hlRow(tx, hl); }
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
    const vs = [], seen = new Set(), all = []; let acc = 0;
    for (const d of (OG.conc[t][bi] || '').split(',')) {
      if (!d) continue;
      acc += parseInt(d, 36);
      all.push(acc);
      const r = rowAt(acc), k = r.text ? r.s : acc;       /* si la RV1909 junta versículos, el pasaje va una vez */
      if (!seen.has(k)) { seen.add(k); vs.push(acc); }
    }
    wdLast = { s, meaning: en[2].split(':')[0], n: base[1], nv: base[2], nr: vs.length, lang: t === 'H' ? 'hebreo o arameo' : 'griego',
      refs: vs.slice(0, 10).map((i) => { const r = rowAt(i); return r.text ? refText(r.s, r.e - r.s) : refText(i, 0); }) };
    body.append(el('p', 'sr-note', 'Pasajes de la ' + verName() + ' donde el texto ' + (t === 'H' ? 'hebreo (o arameo)' : 'griego') + ' usa esta palabra, en cualquiera de sus formas'
      + (t === 'H' ? ' y con prefijos o sufijos' : '') + '. Va resaltada la traducción de la ' + verShort() + ': se calculó automáticamente y en algunos versículos puede faltar o no ser exacta.'));
    const ul = el('ul', 'sr-list'); body.append(ul);
    let shown = 0, hl = null;
    const more = el('button', 'btn wd-more'); more.type = 'button';
    const page = () => {
      for (const i of vs.slice(shown, shown + WD_PAGE)) ul.append(concRow(i, hl));
      shown = Math.min(vs.length, shown + WD_PAGE);
      more.hidden = shown >= vs.length;
      more.textContent = 'Ver ' + fmt(Math.min(WD_PAGE, vs.length - shown)) + ' más (de ' + fmt(vs.length - shown) + ')';
    };
    more.addEventListener('click', page);
    body.append(more);
    page();
    syncMenuItems();
    const mv = mainVer();                                 /* la palabra resaltada: se pide aparte y, si falla, la lista queda igual */
    ogAlign(t, mv).then((A) => {
      if (gen !== wdGen || pas.word !== wq || mainVer() !== mv) return;
      const line = (A[bi] || '').split(',');
      if (line.length !== all.length) return;              /* archivo de otra edición de los datos: mejor sin resaltar */
      const m = new Map();
      all.forEach((v, n) => {
        if (!line[n]) return;
        const r = rowAt(v), k = r.text ? r.s : v;
        let js = m.get(k);
        if (!js) m.set(k, (js = new Set()));
        for (const x of line[n].split('.')) js.add(parseInt(x, 36));
      });
      hl = m;
      for (const tx of ul.querySelectorAll('.lv-txt[data-k]')) hlRow(tx, hl);
    }).catch(() => {});
    sr.textContent = en[0] + ', ' + ogMeaning(en[2]) + ': ' + plural(vs.length, 'pasaje', 'pasajes') + '.';
  }).catch(() => { if (gen === wdGen) sub.textContent = 'No se pudo cargar la concordancia. Revisa la conexión y vuelve a intentarlo.'; });
}

