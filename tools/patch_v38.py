"""v38: Biblia en Español Sencillo (BES 2026, dominio público) como segunda versión: en «Aa» se elige
Reina-Valera 1909, Español Sencillo o las dos (el versículo que se estudia, en ambas)."""
W = '..'
s = open(f'{W}/index.v37_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:140])
    s = s.replace(old, new)

# ---------- textos fijos ----------
rep('''<meta name="description" content="Referencias cruzadas de toda la Biblia con el texto de la Reina-Valera 1909.">''',
    '''<meta name="description" content="Referencias cruzadas de toda la Biblia con el texto de la Reina-Valera 1909 y de la Biblia en Español Sencillo.">''')
rep('''Texto: Reina-Valera 1909 (dominio público) · <button type="button" class="linkbtn" data-src>Fuentes y método</button>''',
    '''Texto: Reina-Valera 1909 y Biblia en Español Sencillo (dominio público) · <button type="button" class="linkbtn" data-src>Fuentes y método</button>''')
rep('''    <h3>Texto de las citas</h3>''', '''    <h3>Texto de las citas</h3>
    <p>En «Aa» se elige la versión del texto: la Reina-Valera 1909, la Biblia en Español Sencillo o las dos. Con «Las dos», el versículo que estudias se ve en ambas versiones y lo demás en la RV1909. La búsqueda por palabras, el resaltado de las palabras en común, copiar y compartir usan la versión que se ve; la clasificación de las conexiones se calculó siempre con la RV1909.</p>''')
rep('''Los enlaces abren la RVR1960 en BibleGateway; esa versión tiene derechos de autor, por eso solo se enlaza.</p>''',
    '''Los enlaces abren la RVR1960 en BibleGateway; esa versión tiene derechos de autor, por eso solo se enlaza.</p>
    <p>La <b>Biblia en Español Sencillo</b> 2026, traducida y editada por Irma Flores para <a href="https://audiobiblia.org" target="_blank" rel="noopener noreferrer">AudioBiblia.org</a>, es de dominio público; se tomó de los archivos de <a href="https://ebible.org" target="_blank" rel="noopener noreferrer">eBible.org</a> del 30 de octubre de 2026. Se quitaron las marcas de palabra y los nombres de quien habla en el Cantar de los Cantares, y se conserva «Selah». Como en la RV1909, los títulos de los salmos van al principio del versículo 1. Usa la misma numeración de la King James que la página, así que no hubo que realinearla.</p>''')
rep('''Texto y clasificación automática: Reina-Valera 1909. Palabras originales''',
    '''Texto: Reina-Valera 1909 y Biblia en Español Sencillo 2026 (AudioBiblia.org). Clasificación automática: Reina-Valera 1909. Palabras originales''')

# ---------- CSS ----------
rep('''#sizeMenu .sz-demo {''', '''#sizeMenu .sz-lab { padding: 8px 10px 4px; font: 600 11px/1.2 var(--font-body); letter-spacing: 0.04em; text-transform: uppercase; color: var(--ink-2); }
#sizeMenu .sz-sep { height: 1px; margin: 6px 4px 2px; background: var(--grid); }
#sizeMenu button[data-ver] { height: auto; min-height: 44px; padding-top: 5px; padding-bottom: 5px; }
#sizeMenu .sz-name small { display: block; margin-top: 1px; font-size: 12px; color: var(--ink-2); }
#sizeMenu .sz-demo {''')
rep('''.lv-vt { display: block; max-width: 860px;''', '''.vt-lb { display: inline-block; margin-right: 7px; padding: 2px 5px; border: 1px solid var(--axis); border-radius: 4px; font: 600 10.5px/1.2 var(--font-body); letter-spacing: 0.02em; color: var(--ink-2); vertical-align: 3px; }
.lv-vt2 { max-width: 860px; margin: 8px 0 0; padding-left: 10px; border-left: 2px solid var(--axis); font: 400 calc(16px * var(--fs)) /1.45 var(--font-display); color: var(--ink); }
.lv-vt2 sup { margin-right: 3px; font: 600 11px/1 var(--font-body); color: var(--ink-2); }
.lv-vt { display: block; max-width: 860px;''')

# ---------- las dos versiones ----------
rep('''/* ---------- texto de las citas (Reina-Valera 1909, dominio público) ---------- */
let vtext = null, vstate = 'idle', vprom = null;
function loadVerseText() {
  if (!vprom) {
    vstate = 'loading';
    vprom = fetch('data/rv1909.txt')
      .then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.text(); })
      .then((t) => { const a = t.split('\\n'); if (a.length !== TOTAL) throw new Error('texto incompleto'); vtext = a; vstate = 'ready'; })
      .catch(() => { vstate = 'error'; });
  }
  return vprom;
}''', '''/* ---------- texto de las citas: Reina-Valera 1909 o Biblia en Español Sencillo (las dos de dominio público) ----------
   Las dos tienen una línea por versículo con la numeración de la King James. vtext es el texto que se ve: el de la versión
   elegida en «Aa»; con «Las dos», la RV1909, y bajo el versículo que se estudia también la BES. Cada versión se baja una vez. */
const VERS = { rv: { file: 'data/rv1909.txt', name: 'Reina-Valera 1909', short: 'RV1909' }, bes: { file: 'data/bes.txt', name: 'Biblia en Español Sencillo', short: 'BES' } };
const VER_KEY = 'conexiones-biblia-traduccion';
function savedVer() {
  try { const v = localStorage.getItem(VER_KEY); return v === 'bes' || v === 'ambas' ? v : 'rv'; } catch (_) { return 'rv'; }
}
let verPref = savedVer();
const mainVer = () => (verPref === 'bes' ? 'bes' : 'rv');
const verShort = () => VERS[mainVer()].short, verName = () => VERS[mainVer()].name;
const VT = { rv: null, bes: null }, VP = { rv: null, bes: null };
function loadText(k) {
  if (!VP[k]) {
    VP[k] = fetch(VERS[k].file)
      .then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.text(); })
      .then((t) => { const a = t.split('\\n'); if (a.length !== TOTAL) throw new Error('texto incompleto'); VT[k] = a; return a; }, (e) => { VP[k] = null; throw e; });
  }
  return VP[k];
}
let vtext = null, vstate = 'idle', vprom = null;
function loadVerseText() {
  if (!vprom) {
    vstate = 'loading';
    const k = mainVer();
    if (verPref === 'ambas') loadText('bes').then(() => { if (vstate === 'ready') fillOwnAll(); }, () => {});   /* la segunda versión no detiene a la primera */
    vprom = loadText(k).then((a) => { vtext = a; vstate = 'ready'; }).catch(() => { vstate = 'error'; });
  }
  return vprom;
}
/* cambiar de versión: se baja si hace falta y se redibuja la lista en el mismo lugar */
function applyVer(k, save) {
  if (save) { try { localStorage.setItem(VER_KEY, k); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ } }
  document.querySelectorAll('#sizeMenu [data-ver]').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.ver === k)));
  if (k === verPref) return;
  verPref = k;
  const m = mainVer();
  hideVtip();
  const done = () => {
    if (verPref !== k || mainVer() !== m) return;
    const same = vtext === VT[m];
    vtext = VT[m]; vstate = 'ready'; vprom = Promise.resolve();
    if (!same) { vnorm = null; vflat = null; }          /* la búsqueda se hace en la versión que se ve */
    if (!ready || !(pas.text || ls.cur)) return;
    const y = window.scrollY;
    renderLista();
    window.scrollTo(0, y);
    sr.textContent = 'Texto: ' + (k === 'ambas' ? 'Reina-Valera 1909 y Biblia en Español Sencillo' : verName()) + '.';
  };
  if (k === 'ambas') loadText('bes').then(() => { if (verPref === 'ambas' && vstate === 'ready') fillOwnAll(); }, () => toast('No se pudo cargar la Biblia en Español Sencillo. Revisa la conexión.'));
  if (VT[m]) done();
  else {
    toast('Cargando la ' + VERS[m].name + '…');
    loadText(m).then(done, () => toast('No se pudo cargar la ' + VERS[m].name + '. Revisa la conexión.'));
  }
}
/* texto de la BES de un pasaje (para «Las dos» al compartir) */
function besText(v, x) {
  const e = Math.min(TOTAL - 1, v + x), parts = [];
  let used = 0;
  for (let i = v; i <= e; i++) {
    const t = VT.bes && VT.bes[i];
    if (!t) continue;
    if (parts.length && (parts.length >= 8 || used + t.length > 700)) { parts.push('[…]'); break; }
    parts.push((e > v ? '[' + rowLabel(i, i, verseChap[v]) + '] ' : '') + t);
    used += t.length;
  }
  return parts.join(' ');
}''')
rep('''  if (!shown) frag.append(el('p', 'vmsg', 'La RV1909 no tiene texto propio para este versículo.'));''',
    '''  if (!shown) frag.append(el('p', 'vmsg', 'La ' + verShort() + ' no tiene texto propio para este versículo.'));''')
rep('''  src.append(el('span', null, 'Reina-Valera 1909 · dominio público'), link);''',
    '''  src.append(el('span', null, verName() + ' · dominio público'), link);''')

# el versículo que se estudia: con «Las dos», también en la BES
rep('''function fillOwn(span) {
  const v = +span.dataset.v, r = rowAt(v);
  span.textContent = '';
  if (!r.text) return;
  if (r.s !== v || r.e !== v) span.append(el('em', null, rowLabel(r.s, r.e, verseChap[v])));
  span.append(document.createTextNode(r.text));
}''', '''function fillOwn(span) {
  const v = +span.dataset.v, r = rowAt(v), two = verPref === 'ambas' && span.classList.contains('lv-vt');
  span.textContent = '';
  const nx = span.nextElementSibling;
  if (nx && nx.classList.contains('lv-vt2')) nx.remove();
  if (!r.text) return;
  if (two) span.append(el('span', 'vt-lb', 'RV1909'));
  if (r.s !== v || r.e !== v) span.append(el('em', null, rowLabel(r.s, r.e, verseChap[v])));
  span.append(document.createTextNode(r.text));
  if (two && VT.bes) {                                  /* «Las dos»: la BES debajo, con los mismos versículos */
    const p = el('p', 'lv-vt2');
    p.append(el('span', 'vt-lb', 'BES'));
    for (let i = r.s; i <= r.e; i++) {
      if (r.e > r.s) p.append(el('sup', null, rowLabel(i, i, verseChap[v])));
      p.append(document.createTextNode(VT.bes[i] + (i < r.e ? ' ' : '')));
    }
    span.after(p);
  }
}''')
rep('''    if (!shown) t.textContent = 'La RV1909 no tiene texto propio para este versículo.';''',
    '''    if (!shown) t.textContent = 'La ' + verShort() + ' no tiene texto propio para este versículo.';''')
rep('''  const tx = el('span', 'lv-txt', r.text || 'La RV1909 no tiene texto propio para este versículo.'); tx.dataset.done = '1';''',
    '''  const tx = el('span', 'lv-txt', r.text || 'La ' + verShort() + ' no tiene texto propio para este versículo.'); tx.dataset.done = '1';''')
rep('''    body.append(el('p', 'sr-note', 'Pasajes de la Reina-Valera 1909 donde el texto ' + (t === 'H' ? 'hebreo (o arameo)' : 'griego') + ' usa esta palabra, en cualquiera de sus formas\'''',
    '''    body.append(el('p', 'sr-note', 'Pasajes de la ' + verName() + ' donde el texto ' + (t === 'H' ? 'hebreo (o arameo)' : 'griego') + ' usa esta palabra, en cualquiera de sus formas\'''')

# resaltado: palabras muy frecuentes en la BES que no se resaltan
rep('''hubie sido habei asimi hoy fuera senor dicie dice dicho dijer esa ese esos esas'.split(' ')]);''',
    '''hubie sido habei asimi hoy fuera senor dicie dice dicho dijer esa ese esos esas pero usted eso'.split(' ')]);''')

# búsqueda: en la versión que se ve
rep('''/* ---------- búsqueda de palabras en la RV1909 ----------''', '''/* ---------- búsqueda de palabras en la versión que se ve (RV1909 o BES) ----------''')
rep('''    if (r.missing.length && (n || m)) body.append(el('p', 'sr-note', (r.missing.length > 1 ? 'No aparecen' : 'No aparece') + ' en la Reina-Valera 1909: \'''',
    '''    if (r.missing.length && (n || m)) body.append(el('p', 'sr-note', (r.missing.length > 1 ? 'No aparecen' : 'No aparece') + ' en la ' + verName() + ': \'''')
rep('''    const note = !n ? 'Se busca en la Reina-Valera 1909, que a veces dice las cosas con otras palabras: prueba con menos palabras o con otras.\'''',
    '''    const note = !n ? 'Se busca en la ' + verName() + (mainVer() === 'rv' ? ', que a veces dice las cosas con otras palabras: prueba con menos palabras o con otras. También puedes elegir la Biblia en Español Sencillo en «Aa».'
      : ', que a veces dice las cosas con otras palabras: prueba con menos palabras o con otras. También puedes buscar en la Reina-Valera 1909 (en «Aa»).')''')

# copiar y compartir: con la versión que se ve
rep('''  copyText(ref + ' — ' + passageText(v, x) + ' (RV1909)').then((ok) => {''',
    '''  copyText(ref + ' — ' + passageText(v, x) + ' (' + verShort() + ')').then((ok) => {''')
rep('''  out.push('Texto: Reina-Valera 1909 (dominio público). Conexiones: OpenBible.info (CC BY).''',
    '''  out.push('Texto: ' + verName() + ' (dominio público). Conexiones: OpenBible.info (CC BY).''')
rep('''      out[0] += ' — ' + plural(s.total, 'versículo', 'versículos') + (s.some ? ' con algunas de esas palabras' : '') + ' en la Reina-Valera 1909:';''',
    '''      out[0] += ' — ' + plural(s.total, 'versículo', 'versículos') + (s.some ? ' con algunas de esas palabras' : '') + ' en la ' + verName() + ':';''')
rep('''  const out = [pasLabel(pas.blocks) + ' (RV1909)'];
  let nv = 0; for (const b of pas.blocks) nv += b.v1 - b.v0 + 1;
  if (nv <= 3 && vstate === 'ready') for (const b of pas.blocks) out.push(passageText(b.v0, b.v1 - b.v0));''',
    '''  const out = [pasLabel(pas.blocks) + ' (' + verShort() + ')'];
  let nv = 0; for (const b of pas.blocks) nv += b.v1 - b.v0 + 1;
  if (nv <= 3 && vstate === 'ready') {
    for (const b of pas.blocks) out.push(passageText(b.v0, b.v1 - b.v0));
    if (verPref === 'ambas' && VT.bes) { out.push('', pasLabel(pas.blocks) + ' (BES)'); for (const b of pas.blocks) out.push(besText(b.v0, b.v1 - b.v0)); }
  }''')

# ---------- «Aa»: tamaño de letra y versión ----------
rep('''        <button class="btn" type="button" id="sizeBtn" aria-haspopup="menu" aria-expanded="false" aria-controls="sizeMenu" aria-label="Tamaño de letra" title="Tamaño de letra">Aa</button>
        <div class="menu-pop" id="sizeMenu" role="menu" aria-label="Tamaño de letra" hidden></div>''',
    '''        <button class="btn" type="button" id="sizeBtn" aria-haspopup="menu" aria-expanded="false" aria-controls="sizeMenu" aria-label="Tamaño de letra y versión" title="Tamaño de letra y versión">Aa</button>
        <div class="menu-pop" id="sizeMenu" role="menu" aria-label="Tamaño de letra y versión" hidden></div>''')
rep('''  document.querySelectorAll('#sizeMenu [role="menuitemradio"]').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.tam === v)));''',
    '''  document.querySelectorAll('#sizeMenu [data-tam]').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.tam === v)));''')
rep('''function wireSize() {
  const m = $('sizeMenu'), b = $('sizeBtn');
  for (const [k, name, f] of SIZES) {''', '''const VER_OPTS = [['rv', 'Reina-Valera 1909', ''], ['bes', 'Español Sencillo', 'BES, en español actual'], ['ambas', 'Las dos', 'el versículo que estudias, en ambas']];
function wireSize() {
  const m = $('sizeMenu'), b = $('sizeBtn'), lab = (t) => { const d = el('div', 'sz-lab', t); d.setAttribute('role', 'presentation'); return d; };
  m.append(lab('Tamaño de letra'));
  for (const [k, name, f] of SIZES) {''')
rep('''    it.append(chk, el('span', 'sz-name', name), demo);
    m.append(it);
  }
  applySize(savedSize(), false);''', '''    it.append(chk, el('span', 'sz-name', name), demo);
    m.append(it);
  }
  const sep = el('div', 'sz-sep'); sep.setAttribute('role', 'separator');
  m.append(sep, lab('Versión del texto'));
  for (const [k, name, hint] of VER_OPTS) {
    const it = el('button'); it.type = 'button'; it.dataset.ver = k;
    it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', String(k === verPref));
    const chk = el('span', 'sz-chk', '✓'), nm = el('span', 'sz-name', name);
    chk.setAttribute('aria-hidden', 'true');
    if (hint) nm.append(el('small', null, hint));
    it.append(chk, nm);
    m.append(it);
  }
  applySize(savedSize(), false);''')
rep('''    const it = e.target.closest && e.target.closest('[role="menuitemradio"]'); if (!it) return;
    applySize(it.dataset.tam, true); setSizeMenu(false);''', '''    const it = e.target.closest && e.target.closest('[role="menuitemradio"]'); if (!it) return;
    if (it.dataset.ver) applyVer(it.dataset.ver, true); else applySize(it.dataset.tam, true);
    setSizeMenu(false);''')

# ---------- novedades ----------
rep('''  id: '2026-11-29.3', fecha: '29 de noviembre de 2026',
  consejos: [
    ['Nuevo: hebreo y griego.', ' Junto a cada versículo, toca «Hebreo» o «Griego» para ver sus palabras originales, con su pronunciación y su significado.'],
    ['Toca una palabra original', ' para ver su forma gramatical, su significado y en qué otros versículos aparece.'],''',
    '''  id: '2026-11-29.4', fecha: '29 de noviembre de 2026',
  consejos: [
    ['Nuevo: Biblia en Español Sencillo.', ' En «Aa» elige «Español Sencillo» para leer en español actual, o «Las dos» para compararla con la Reina-Valera 1909.'],
    ['Nuevo: hebreo y griego.', ' Junto a cada versículo, toca «Hebreo» o «Griego» para ver sus palabras originales; toca una para ver su significado y dónde más aparece.'],''')

open(f'{W}/build/index.html', 'w', encoding='utf-8').write(s)
print('ok')
