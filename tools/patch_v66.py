r"""v66 (sin publicar todavía): las palabras de Dios, del Ángel de Jehová y de Jesús, en rojo (RV1909 y BES).
Los datos (data/rojo.txt) salen de scripts/rojo/build_rojo.py. Se pueden apagar en «Aa» y en el menú ⋮."""
import os
W = '..'
s = open(f'{W}/index.v65_build.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

# ---------- estilos ----------
rep('''  --focus: #257de0;
''', '''  --focus: #257de0;
  --wj: #b3261e; /* palabras de Dios y de Jesús */
''')
rep('''    --focus: #338ced;
''', '''    --focus: #338ced;
    --wj: #ff9a92;
''')
rep('''  --focus: #338ced;
  --mk-amarillo: rgba(255, 205, 0, 0.24)''', '''  --focus: #338ced;
  --wj: #ff9a92;
  --mk-amarillo: rgba(255, 205, 0, 0.24)''')
rep('''@media (prefers-reduced-motion: reduce) { * { transition: none !important; animation: none !important; } }''',
    '''/* lo que dicen Dios, el Ángel de Jehová y Jesús: en rojo (se apaga en «Aa» y en el menú ⋮) */
.wj { color: var(--wj); }
:root.wj-off .wj { color: inherit; }
#sizeMenu button[data-wj] { height: auto; min-height: 44px; padding-top: 5px; padding-bottom: 5px; }
@media (prefers-reduced-motion: reduce) { * { transition: none !important; animation: none !important; } }''')

# ---------- datos y dibujo ----------
rep('''let vtext = null, vstate = 'idle', vprom = null;
function loadVerseText() {''', '''/* Palabras de Dios, del Ángel de Jehová y de Jesús en rojo. data/rojo.txt: un renglón por versión («rv:…», «bes:…»);
   cada entrada, separada por «;», es el salto desde el versículo anterior (base 36) y, si no es el versículo entero,
   «:inicio-fin,…» (posiciones de letras en base 36, fin exclusivo). Lo armó un programa con Glyssen (SIL y Faith Comes
   By Hearing, MIT) y MACULA Quotation and Speaker Data (Clear Bible, CC BY 4.0): en los diálogos es aproximado.
   El rojo se pinta siempre (si llegaron los datos) y se apaga con una clase en <html>: así el cambio es inmediato. */
const WJ_KEY = 'conexiones-biblia-letra-roja';
const WJ = { rv: null, bes: null };
let wjP = null, wjOn = (() => { try { return localStorage.getItem(WJ_KEY) !== '0'; } catch (_) { return true; } })();
function wjLoad() {
  if (!wjP) {
    wjP = fetch('data/rojo.txt')
      .then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.text(); })
      .then((t) => {
        for (const line of t.split('\\n')) {
          const c = line.indexOf(':'), k = line.slice(0, c);
          if (c < 0 || !(k in WJ)) continue;
          const m = new Map(); let v = 0;
          for (const e of line.slice(c + 1).split(';')) {
            if (!e) continue;
            const j = e.indexOf(':');
            v += parseInt(j < 0 ? e : e.slice(0, j), 36);
            m.set(v, j < 0 ? 1 : e.slice(j + 1).split(',').map((x) => x.split('-').map((y) => parseInt(y, 36))));
          }
          WJ[k] = m;
        }
      }, (e) => { wjP = null; throw e; });
  }
  return wjP;
}
/* el texto del versículo v (versión k) en nodos, con lo que dice Dios en <span class="wj">. nodes: el texto tal cual o
   ya con sus marcas (<mark>), desde la letra off del versículo */
function wjNodes(k, v, nodes, off = 0) {
  const f = document.createDocumentFragment();
  f.append(...nodes);
  const m = WJ[k], sp = m && m.get(v);
  if (!sp) return f;
  const tw = document.createTreeWalker(f, NodeFilter.SHOW_TEXT), ns = [];
  for (let n = tw.nextNode(); n; n = tw.nextNode()) ns.push(n);
  let pos = off;
  for (const n of ns) {
    const s = n.nodeValue, a0 = pos, b0 = pos + s.length;
    pos = b0;
    const cuts = sp === 1 ? [[a0, b0]] : sp.map(([a, b]) => [Math.max(a, a0), Math.min(b, b0)]).filter(([a, b]) => b > a);
    if (!cuts.length) continue;
    const g = document.createDocumentFragment(); let last = a0;
    for (const [a, b] of cuts) {
      if (a > last) g.append(s.slice(last - a0, a - a0));
      g.append(el('span', 'wj', s.slice(a - a0, b - a0)));
      last = b;
    }
    if (last < b0) g.append(s.slice(last - a0));
    n.replaceWith(g);
  }
  return f;
}
function applyWj(on, save) {
  wjOn = on;
  document.documentElement.classList.toggle('wj-off', !on);
  if (save) { try { localStorage.setItem(WJ_KEY, on ? '1' : '0'); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ } }
  document.querySelectorAll('[data-wj]').forEach((b) => b.setAttribute('aria-checked', String(on)));
}
applyWj(wjOn, false);
let vtext = null, vstate = 'idle', vprom = null;
function loadVerseText() {''')
rep('''    vprom = loadText(k).then((a) => { vtext = a; vstate = 'ready'; }).catch(() => { vstate = 'error'; });''',
    '''    vprom = Promise.all([loadText(k), wjLoad().catch(() => null)]).then(([a]) => { vtext = a; vstate = 'ready'; }).catch(() => { vstate = 'error'; });   /* el rojo llega junto con el texto (si falla, el texto va sin él) */''')

# la ventana de la conexión
rep('''    p.append(el('sup', null, rowLabel(i, j - 1, prevCh)), document.createTextNode(txt));''',
    '''    p.append(el('sup', null, rowLabel(i, j - 1, prevCh)), wjNodes(mainVer(), i, [txt]));''')
# el versículo que se estudia (y, con «Las dos», la BES debajo)
rep('''  span.append(document.createTextNode(r.text));''', '''  span.append(wjNodes(mainVer(), r.s, [r.text]));''')
rep('''      p.append(document.createTextNode(VT.bes[i] + (i < r.e ? ' ' : '')));''',
    '''      p.append(wjNodes('bes', i, [VT.bes[i]]), i < r.e ? ' ' : '');''')
# las palabras en común se buscan también dentro del rojo (sin tocar los números)
rep('''function markNodes(t, shared) {
  if (!shared.size) return;
  for (const n of [...t.childNodes]) {
    if (n.nodeType !== 3) continue;''', '''function markNodes(t, shared) {
  if (!shared.size) return;
  const tw = document.createTreeWalker(t, NodeFilter.SHOW_TEXT), ns = [];
  for (let n = tw.nextNode(); n; n = tw.nextNode()) if (n.parentNode.nodeName !== 'SUP') ns.push(n);
  for (const n of ns) {''')
rep('''        t.append(document.createTextNode(txt + ' '));''', '''        t.append(wjNodes(mainVer(), i, [txt]), ' ');''')
# «Mis notas»
rep('''    if (tx(v)) a.append(el('span', 'mkl-t', tx(v)));''',
    '''    if (tx(v)) { const st = el('span', 'mkl-t'); st.append(wjNodes(mainVer(), v, [tx(v)])); a.append(st); }''')
# estudios y la hoja del versículo
rep('''      each(x > 0 ? rowLabel(i, j - 1, pc) : '', t); n++; pc = verseChap[j - 1];''',
    '''      each(x > 0 ? rowLabel(i, j - 1, pc) : '', t, i); n++; pc = verseChap[j - 1];''')
rep('''  stRows(v, x, max, (num, t) => { if (f.childNodes.length) f.append(' '); if (num) f.append(el('span', 'std-vn', num)); f.append(t); });''',
    '''  stRows(v, x, max, (num, t, i) => { if (f.childNodes.length) f.append(' '); if (num) f.append(el('span', 'std-vn', num)); f.append(i === undefined ? t : wjNodes(mainVer(), i, [t])); });''')
rep('''      if (x > 0) q.append(el('span', 'std-vn', rowLabel(i, i, verseChap[v])));
      q.append(t);''', '''      if (x > 0) q.append(el('span', 'std-vn', rowLabel(i, i, verseChap[v])));
      q.append(wjNodes('bes', i, [t]));''')
# Lectura (cada columna con su versión; el título de un salmo no cuenta)
rep('''    if (o.hl && main) span.append(...o.hl(v, e)); else span.append(text);''',
    '''    if (o.hl && main) span.append(wjNodes(k, v, o.hl(v, e))); else span.append(wjNodes(k, v, [text], t.length - text.length));''')
rep('''      sp.append(...mark(+sp.dataset.v));''', '''      sp.append(wjNodes(mv, +sp.dataset.v, mark(+sp.dataset.v)));''')
# palabras Strong y búsquedas
rep('''  tx.textContent = '';
  tx.append(markIdx(text, js));''', '''  tx.textContent = '';
  tx.append(wjNodes(mainVer(), k, [markIdx(text, js)]));''')
rep('''  const tx = el('span', 'lv-txt', r.text || 'La ' + verShort() + ' no tiene texto propio para este versículo.'); tx.dataset.done = '1';''',
    '''  const tx = el('span', 'lv-txt', r.text ? '' : 'La ' + verShort() + ' no tiene texto propio para este versículo.'); tx.dataset.done = '1';
  if (r.text) tx.append(wjNodes(mainVer(), v, [r.text]));''')
rep('''  t.append(...markWords(vtext[i].normalize('NFC'), vnorm[i], words, relax)); t.dataset.done = '1';''',
    '''  t.append(wjNodes(mainVer(), i, markWords(vtext[i].normalize('NFC'), vnorm[i], words, relax))); t.dataset.done = '1';''')

# ---------- el interruptor: en «Aa» y en el menú ⋮ ----------
rep('''    it.append(chk, el('span', 'sz-name', name), demo);
    m.append(it);
  }''', '''    it.append(chk, el('span', 'sz-name', name), demo);
    m.append(it);
  }
  const wsp = el('div', 'sz-sep'), wjb = el('button'), wjc = el('span', 'sz-chk', '✓'), wjn = el('span', 'sz-name', 'Palabras de Dios en rojo');
  wsp.setAttribute('role', 'separator'); wjc.setAttribute('aria-hidden', 'true');
  wjb.type = 'button'; wjb.dataset.wj = '1'; wjb.setAttribute('role', 'menuitemcheckbox'); wjb.setAttribute('aria-checked', String(wjOn));
  wjn.append(el('small', null, 'Dios, el Ángel de Jehová y Jesús'));
  wjb.append(wjc, wjn); m.append(wsp, wjb);''')
rep('''  const sp3 = el('div', 'mn-sep'); sp3.setAttribute('role', 'separator');
  lm.append(sp3, $('lsRep'));                           /* «Reportar un error», al final */
  lm.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[data-tam], [data-ver]'); if (!it) return;
    if (it.dataset.ver) applyVer(it.dataset.ver, true); else applySize(it.dataset.tam, true);
  });''', '''  const wj2 = el('button'), wj2c = el('span', 'mn-chk', '✓');
  wj2.type = 'button'; wj2.dataset.wj = '1'; wj2.setAttribute('role', 'menuitemcheckbox'); wj2.setAttribute('aria-checked', String(wjOn));
  wj2c.setAttribute('aria-hidden', 'true'); wj2.append(wj2c, el('span', null, 'Palabras de Dios en rojo'));
  const sp4 = el('div', 'mn-sep'); sp4.setAttribute('role', 'separator');
  lm.append(sp4, wj2);
  const sp3 = el('div', 'mn-sep'); sp3.setAttribute('role', 'separator');
  lm.append(sp3, $('lsRep'));                           /* «Reportar un error», al final */
  lm.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[data-tam], [data-ver], [data-wj]'); if (!it) return;
    if (it.dataset.wj) applyWj(!wjOn, true); else if (it.dataset.ver) applyVer(it.dataset.ver, true); else applySize(it.dataset.tam, true);
  });''')
rep('''  m.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[role="menuitemradio"]'); if (!it) return;
    applySize(it.dataset.tam, true);
    setSizeMenu(false);
    if (e.detail === 0) b.focus();
  });''', '''  m.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[role="menuitemradio"], [data-wj]'); if (!it) return;
    if (it.dataset.wj) applyWj(!wjOn, true); else applySize(it.dataset.tam, true);
    setSizeMenu(false);
    if (e.detail === 0) b.focus();
  });''')

# ---------- «Fuentes y método» ----------
rep('''    <h3>Palabras en hebreo, arameo y griego</h3>''', '''    <h3>Palabras de Dios en rojo</h3>
    <p>Lo que dicen Dios, el Ángel de Jehová y Jesús va en rojo, en las dos versiones (se apaga en «Aa» o en el menú ⋮). Quién habla en cada versículo viene de <a href="https://github.com/sillsdev/Glyssen" target="_blank" rel="noopener noreferrer">Glyssen</a> (Copyright © 2014-2020 SIL LSDev y Faith Comes By Hearing, licencia MIT), y dónde empieza y termina cada cita en el texto original y a quién se atribuye, de «MACULA Quotation and Speaker Data, © 2023 by Clear Bible, Inc, available at <a href="https://github.com/Clear-Bible/speaker-quotations/" target="_blank" rel="noopener noreferrer">https://github.com/Clear-Bible/speaker-quotations/</a>» (licencia <a href="http://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener noreferrer">Creative Commons Attribution 4.0</a>); para pasarlos a la numeración de la King James se usó la correspondencia de versículos del <a href="https://github.com/Copenhagen-Alliance/versification-specification" target="_blank" rel="noopener noreferrer">Copenhagen Alliance</a> (CC BY-SA 4.0). Con esos datos, un programa ubicó cada cita en el texto español por los dos puntos después de «dijo», «respondió», etc., las comillas « » y la puntuación, y en los diálogos, por el nombre en la frase que introduce cada parte («Y Jesús le dijo:», «Y ella respondió:»). Va en rojo también lo que otros citan de Dios (como los Diez Mandamientos que repite Moisés en Deuteronomio 5) y lo que dicen los profetas cuando Dios habla en primera persona; las parábolas van completas. No va en rojo lo que responden las personas. Es aproximado: en los diálogos y en los textos sin comillas a veces falta o sobra una parte, y cuando no se puede saber quién habla, se deja sin color. Juan 3:16-21, Hechos 20:35 y Lucas 9:55-56 se ajustaron a mano.</p>

    <h3>Palabras en hebreo, arameo y griego</h3>''')

# ---------- novedades ----------
rep('''  id: '2026-12-01.2', fecha: '1 de diciembre de 2026',
  consejos: [
    ['Nuevo: toca un versículo o una cita.', ' Se abre su hoja: «Ver sus conexiones», leer su capítulo, escuchar, copiar, compartir, color, nota y estudio.'],
    ['Tu nota y tus estudios, ahí mismo:', ' en Estudio, junto a «Griego», el lápiz muestra tu nota y el ícono de estudio, en cuáles está el versículo. El «+» agrega color, nota o estudio.'],
    ['¿Quieres solo copiar?', ' En Estudio, mantén presionado un versículo o una cita y se copia con su texto, como antes.']
  ]''', '''  id: '2026-12-01.3', fecha: '1 de diciembre de 2026',
  consejos: [
    ['Nuevo: palabras de Dios en rojo.', ' Lo que dicen Dios, el Ángel de Jehová y Jesús va en rojo, en las dos versiones. Si lo prefieres sin color, apágalo en «Aa».'],
    ['Toca un versículo o una cita.', ' Se abre su hoja: «Ver sus conexiones», leer su capítulo, escuchar, copiar, compartir, color, nota y estudio.'],
    ['Tu nota y tus estudios, ahí mismo:', ' en Estudio, junto a «Griego», el lápiz muestra tu nota y el ícono de estudio, en cuáles está el versículo. El «+» agrega color, nota o estudio.']
  ]''')

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')

# el service worker guarda también los datos del rojo
sw = open(f'{W}/sw.v65.js', encoding='utf-8').read()
a, b = "const VERSION = 'v2';", "const VERSION = 'v3';"
assert sw.count(a) == 1; sw = sw.replace(a, b)
a, b = "'data/rv1909.txt', 'data/bes.txt'];", "'data/rv1909.txt', 'data/bes.txt', 'data/rojo.txt'];"
assert sw.count(a) == 1; sw = sw.replace(a, b)
open(f'{W}/build/sw.js.tmp', 'w', encoding='utf-8').write(sw); os.replace(f'{W}/build/sw.js.tmp', f'{W}/build/sw.js')
print('ok')
