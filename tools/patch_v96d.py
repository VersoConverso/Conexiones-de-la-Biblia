"""v96 (d): Mis estudios y Memorizar, vacíos o no.
Vacíos: un botón grande en la página («+ Nuevo estudio» / «+ Nuevo pasaje a memorizar»), sin + arriba.
Con uno o más: el + arriba, a la izquierda de la ×, y sin el botón grande. Cambia al momento al crear el primero o quitar el último."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)
PLUS = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 5v14M5 12h14"/></svg>'

# ---------- CSS ----------
rep('#mzList .mz-pmenu { left: auto; right: 0; }',
    '#mzList .mz-pmenu { left: auto; right: 0; }\n'
    '#mzList .mz-new .mz-pmenu { left: 0; right: auto; top: 48px; }   /* vacío: el menú baja del botón grande */\n'
    '.mz-plus[hidden], .mz-new[hidden], .stl-new[hidden] { display: none; }\n'
    '.mz-new { position: relative; display: inline-block; }\n'
    '#stList .src-head h2 { margin-right: auto; }\n'
    '#stList .src-head { justify-content: flex-start; }')

# ---------- Mis estudios ----------
rep('''    <h2 id="stLTitle">Mis estudios</h2>
''', '''    <h2 id="stLTitle">Mis estudios</h2>
    <div class="mz-plus" id="stLPlusW" hidden><button class="src-x mz-plusb" type="button" id="stLPlus" aria-label="Nuevo estudio" title="Nuevo estudio">''' + PLUS + '''</button></div>
''')
rep('''function stListRender() {
  const ul = $('stUl'), list = stLoad().slice().sort((a, b) => b.t - a.t);
''', '''function stListRender() {
  const ul = $('stUl'), list = stLoad().slice().sort((a, b) => b.t - a.t);
  $('stLNew').hidden = !!list.length; $('stLPlusW').hidden = !list.length;   /* vacío: el botón grande; con estudios: el + de arriba */
''')
rep("  $('stLNew').addEventListener('click', () => stNew());",
    "  $('stLNew').addEventListener('click', () => stNew());\n  $('stLPlus').addEventListener('click', () => stNew());")

# ---------- Memorizar ----------
rep('''    <div class="mz-plus">
      <button class="src-x mz-plusb" type="button" id="mzPlus"''', '''    <div class="mz-plus" id="mzPlusW">
      <button class="src-x mz-plusb" type="button" id="mzPlus"''')
rep('''    <button class="btn pri stl-new" type="button" id="mzGo" hidden>''',
    '''    <div class="mz-new" id="mzNewW" hidden><button class="btn pri stl-new" type="button" id="mzNew" aria-haspopup="menu" aria-expanded="false" aria-controls="mzPM">''' + PLUS + '''<span>Nuevo pasaje a memorizar</span></button></div>
    <button class="btn pri stl-new" type="button" id="mzGo" hidden>''')
rep('''  ul.textContent = '';
  if (!L.length) { ul.append(el('li', 'stl-empty', 'Todavía no tienes versículos de memoria. Escribe uno aquí arriba, o toca un versículo y elige «Memorizar».')); return; }''',
    '''  ul.textContent = '';
  mzPlusShow(L.length);
  if (!L.length) { ul.append(el('li', 'stl-empty', 'Todavía no tienes versículos de memoria. Toca «Nuevo pasaje a memorizar», o toca un versículo y elige «Memorizar».')); return; }''')
rep('''function mzListRender() {''', '''/* vacío: «+ Nuevo pasaje a memorizar» en la página; con versículos o grupos: el + de arriba. Los dos abren el mismo menú. */
function mzPlusShow(n) {
  const w = $('mzPlusW'), nw = $('mzNewW'), pm = $('mzPM');
  if (w.hidden === !n && nw.hidden === !!n) return;
  if (!pm.hidden) { pm.hidden = true; $('mzPlus').setAttribute('aria-expanded', 'false'); $('mzNew').setAttribute('aria-expanded', 'false'); }
  w.hidden = !n; nw.hidden = !!n;
  (n ? w : nw).append(pm);                              /* el menú va junto al botón que se ve */
}
const mzTrig = () => ($('mzPlusW').hidden ? $('mzNew') : $('mzPlus'));   /* adonde vuelve el foco */
function mzListRender() {''')
rep('''  const pm = $('mzPM'), plus = $('mzPlus');
  const pmShut = () => { pm.hidden = true; plus.setAttribute('aria-expanded', 'false'); };
  plus.addEventListener('click', (e) => { e.stopPropagation(); const on = pm.hidden; pm.hidden = !on; plus.setAttribute('aria-expanded', String(on)); if (on) pm.querySelector('button').focus(); });
  document.addEventListener('click', (e) => { if (!pm.hidden && !pm.contains(e.target) && e.target !== plus) pmShut(); });
  pm.addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.stopPropagation(); pmShut(); plus.focus(); } });''',
'''  const pm = $('mzPM'), plus = $('mzPlus');
  const pmShut = () => { pm.hidden = true; plus.setAttribute('aria-expanded', 'false'); $('mzNew').setAttribute('aria-expanded', 'false'); };
  for (const b of [plus, $('mzNew')]) b.addEventListener('click', (e) => { e.stopPropagation(); const on = pm.hidden; pm.hidden = !on; b.setAttribute('aria-expanded', String(on)); if (on) pm.querySelector('button').focus(); });
  document.addEventListener('click', (e) => { if (!pm.hidden && !pm.contains(e.target) && !(e.target.closest && e.target.closest('#mzPlus, #mzNew'))) pmShut(); });
  pm.addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.stopPropagation(); pmShut(); mzTrig().focus(); } });''')
rep("  const pdClose = () => { stDlgHide(pd); plus.focus(); };", "  const pdClose = () => { stDlgHide(pd); mzTrig().focus(); };")
rep("  const gdClose = () => { stDlgHide(gd); gb.setAttribute('aria-expanded', 'false'); gb.focus(); };",
    "  const gdClose = () => { stDlgHide(gd); gb.setAttribute('aria-expanded', 'false'); mzTrig().focus(); };")

# ---------- el menú del + tenía el borde con una variable que no existe (--line): no se veía en modo oscuro ----------
rep('.mz-pmenu { position: absolute; z-index: 3; left: 0; top: 44px; min-width: 190px; display: grid; padding: 4px; background: var(--surface); border: 1px solid var(--line);',
    '.mz-pmenu { position: absolute; z-index: 3; left: 0; top: 44px; min-width: 190px; display: grid; padding: 4px; background: var(--surface); border: 1px solid var(--axis);')

# ---------- novedades ----------
rep("    ['Elegir la cita:', ' el mismo libro está dentro de los cuadros donde escribes una cita: al agregar a un estudio y en Memorizar. Toca un versículo (o el primero y el último de varios) y luego «Usar».']",
    "    ['Mis estudios y Memorizar:', ' vacíos, muestran un botón para empezar («Nuevo estudio», «Nuevo pasaje a memorizar»); con uno o más, el + está arriba, junto a la ×.']")
open(out, 'w', encoding='utf-8').write(s)
print('ok')
