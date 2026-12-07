"""v39: en la concordancia por número Strong se resalta, en cada versículo, la palabra española que traduce
la palabra hebrea, aramea o griega (alineación automática, data/orig/alH-rv.txt y demás; ver scripts/orig/align.py)."""
W = '..'
s = open(f'{W}/index.v38_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:140])
    s = s.replace(old, new)

# ---------- Fuentes y método ----------
rep('''      <li><b>Dónde aparece:</b> cuenta cada palabra por su número Strong, con todos sus sentidos y formas; en el hebreo, la palabra principal (no los prefijos ni los sufijos). Se usa la numeración de la King James, como en el resto de la página; los títulos de los salmos se cuentan en el versículo 1, como en la RV1909.</li>
    </ul>''', '''      <li><b>Dónde aparece:</b> cuenta cada palabra por su número Strong, con todos sus sentidos y formas; en el hebreo, la palabra principal (no los prefijos ni los sufijos). Se usa la numeración de la King James, como en el resto de la página; los títulos de los salmos se cuentan en el versículo 1, como en la RV1909.</li>
      <li><b>Palabra resaltada:</b> en esa lista va resaltada la palabra española que traduce la original. No existe una correspondencia hecha a mano entre el original y la RV1909 o la BES, así que se calculó con un modelo estadístico de traducción entrenado con toda la Biblia (el modelo 1 de IBM, con preferencia por el orden de las palabras, en las dos direcciones; como el programa fast_align). Acierta en la gran mayoría de los versículos, pero a veces falta o marca una palabra vecina. Los artículos, las preposiciones y otras palabras pequeñas solo se resaltan cuando son la traducción habitual, como «y» para καί o «en» para ἐν.</li>
    </ul>''')

# ---------- carga de la alineación ----------
rep('''   número Strong con cuántas veces aparece. concH.txt y concG.txt: versículos de cada número Strong (diferencias en base 36).''',
    '''   número Strong con cuántas veces aparece. concH.txt y concG.txt: versículos de cada número Strong (diferencias en base 36).
   alH-rv.txt, alG-rv.txt, alH-bes.txt y alG-bes.txt: en el mismo orden que concH y concG, qué palabras de la fila de la
   RV1909 (o del versículo de la BES) traducen esa palabra; índices de palabra en base 36 separados por «.», contados como OVW.''')
rep('''const OG = { lex: {}, lexP: {}, book: {}, bookP: {}, conc: {}, concP: {}, heb: false };''',
    '''const OG = { lex: {}, lexP: {}, book: {}, bookP: {}, conc: {}, concP: {}, al: {}, alP: {}, heb: false };''')
rep('''const ogConc = (t) => ogLoad('conc', t, 'data/orig/conc' + t + '.txt', false, (x) => x.split('\\n'));''',
    '''const ogConc = (t) => ogLoad('conc', t, 'data/orig/conc' + t + '.txt', false, (x) => x.split('\\n'));
const ogAlign = (t, m) => ogLoad('al', t + '-' + m, 'data/orig/al' + t + '-' + m + '.txt', false, (x) => x.split('\\n'));''')

# ---------- filas de la concordancia con la palabra resaltada ----------
rep('''function concRow(i) {
  const r = rowAt(i), x = r.text ? r.e - r.s : 0, v = r.text ? r.s : i, full = refText(v, x), bk = chapBook[verseChap[v]];''',
    '''/* el texto con las palabras de los índices js (contadas con OVW) resaltadas; las seguidas van en un solo resaltado */
function markIdx(text, js) {
  const frag = document.createDocumentFragment();
  let last = 0, k = 0, cur = null;
  for (const m of text.matchAll(OVW)) {
    if (js.has(k)) {
      const gap = text.slice(last, m.index);
      if (cur && /^\\s+$/.test(gap)) cur.textContent += gap + m[0];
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
  tx.append(markIdx(text, js));
}
function concRow(i, hl) {
  const r = rowAt(i), x = r.text ? r.e - r.s : 0, v = r.text ? r.s : i, full = refText(v, x), bk = chapBook[verseChap[v]];''')
rep('''  const tx = el('span', 'lv-txt', r.text || 'La ' + verShort() + ' no tiene texto propio para este versículo.'); tx.dataset.done = '1';
  a.append(ref, tx); li.append(a);''', '''  const tx = el('span', 'lv-txt', r.text || 'La ' + verShort() + ' no tiene texto propio para este versículo.'); tx.dataset.done = '1';
  if (r.text) { tx.dataset.k = String(v); hlRow(tx, hl); }
  a.append(ref, tx); li.append(a);''')
rep('''    const vs = [], seen = new Set(); let acc = 0;
    for (const d of (OG.conc[t][bi] || '').split(',')) {
      if (!d) continue;
      acc += parseInt(d, 36);
      const r = rowAt(acc), k = r.text ? r.s : acc;       /* si la RV1909 junta versículos, el pasaje va una vez */''',
    '''    const vs = [], seen = new Set(), all = []; let acc = 0;
    for (const d of (OG.conc[t][bi] || '').split(',')) {
      if (!d) continue;
      acc += parseInt(d, 36);
      all.push(acc);
      const r = rowAt(acc), k = r.text ? r.s : acc;       /* si la RV1909 junta versículos, el pasaje va una vez */''')
rep('''      + (t === 'H' ? ' y con prefijos o sufijos' : '') + '. La traducción española puede decirlo con otras palabras.'));''',
    '''      + (t === 'H' ? ' y con prefijos o sufijos' : '') + '. Va resaltada la traducción de la ' + verShort() + ': se calculó automáticamente y en algunos versículos puede faltar o no ser exacta.'));''')
rep('''    let shown = 0;
    const more = el('button', 'btn wd-more'); more.type = 'button';
    const page = () => {
      for (const i of vs.slice(shown, shown + WD_PAGE)) ul.append(concRow(i));''', '''    let shown = 0, hl = null;
    const more = el('button', 'btn wd-more'); more.type = 'button';
    const page = () => {
      for (const i of vs.slice(shown, shown + WD_PAGE)) ul.append(concRow(i, hl));''')
rep('''    more.addEventListener('click', page);
    body.append(more);
    page();
    syncMenuItems();''', '''    more.addEventListener('click', page);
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
    }).catch(() => {});''')

# ---------- novedades: el consejo del número Strong menciona el resaltado (sin volver a mostrar el aviso) ----------
rep('''    ['¿Conoces el número Strong?', ' Escríbelo en el cuadro de búsqueda; por ejemplo, G26 (ἀγάπη, amor) o H2617 (חֶסֶד, misericordia).']''',
    '''    ['¿Conoces el número Strong?', ' Escríbelo en el cuadro de búsqueda; por ejemplo, G26 (ἀγάπη, amor) o H2617 (חֶסֶד, misericordia). En los resultados va resaltada la palabra española que la traduce.']''')

open(f'{W}/build/index.html', 'w', encoding='utf-8').write(s)
print('ok')
