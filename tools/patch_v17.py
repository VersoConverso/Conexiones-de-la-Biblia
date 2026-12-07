#!/usr/bin/env python3
# v17: Orden en una lista desplegable (junto a «Filtros»); al abrir sin enlace solo se ve la búsqueda:
# la tarjeta de resultados aparece con la primera búsqueda (o con un enlace a un pasaje).
SRC = '../index.v16_published.html'
DST = '../build/index.html'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (n, count, old[:110]); s = s.replace(old, new)
def cut(a, b, new=''):
    global s
    assert s.count(a) == 1, ('inicio', s.count(a), a[:90]); i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]

# ---------------- CSS
rep(".toolbar #fltBtn { align-self: flex-end; height: 34px; }", """.ord-row { display: flex; align-items: flex-end; gap: 8px; }
.ord-row #fltBtn { height: 34px; }
#resCard[hidden] { display: none; }""")
rep("""  .toolbar > * { grid-column: 1 / -1; }
  .toolbar #fltBtn { justify-self: start; }""", """  .toolbar > * { grid-column: 1 / -1; }
  .ord-row .field { flex: 1 1 auto; }
  .ord-row select { width: 100%; }""")

# ---------------- HTML: Orden como lista desplegable, en la misma fila que «Filtros»
cut("""    <fieldset class="field">
      <legend>Orden</legend>""", """    <div class="flt" id="fltBox" hidden>""", """    <div class="ord-row">
      <div class="field"><label for="lsort">Orden</label>
        <select id="lsort">
          <option value="votos" selected>Por votos</option>
          <option value="orden">Orden bíblico</option>
          <option value="relacion">Relación</option>
        </select>
      </div>
      <button class="btn" type="button" id="fltBtn" aria-expanded="false" aria-controls="fltBox">Filtros</button>
    </div>
""")
rep("""    <section class="card" aria-labelledby="lsTitle">""", """    <section class="card" id="resCard" aria-labelledby="lsTitle" hidden>""")

# ---------------- JS
rep("""  document.querySelectorAll('input[name="lsort"]').forEach((r) => r.addEventListener('change', () => { if (r.checked) { ls.sort = r.value; renderLista(); } }));""",
    """  $('lsort').addEventListener('change', () => { ls.sort = $('lsort').value; renderLista(); });""")
rep("const PAS_MAX = 300, PAS_DEFAULT = 'Juan 3:16';", "const PAS_MAX = 300;")
# la tarjeta de resultados solo se ve cuando hay una consulta
rep("""function renderLista() {
  if (!ready) return;
  hideVtip();""", """function renderLista() {
  if (!ready) return;
  hideVtip();
  $('resCard').hidden = !pas.blocks.length;""")
# búsqueda antes de que terminen de cargar los datos: se guarda y se hace al terminar
rep("""  $('toolbar').addEventListener('submit', (e) => { e.preventDefault(); if (ready && runPassages($('jump').value)) $('jump').blur(); });""",
    """  $('toolbar').addEventListener('submit', (e) => {
    e.preventDefault();
    if (!ready) { pending = $('jump').value; $('jumpMsg').classList.remove('err'); $('jumpMsg').textContent = 'Cargando las referencias…'; return; }
    if (runPassages($('jump').value)) $('jump').blur();
  });""")
rep("""async function init() {
  buildStaticUi();
  $('lsSub').textContent = 'Cargando 288,507 referencias…';""", """let pending = null;                                     /* búsqueda hecha mientras cargaban los datos */
async function init() {
  buildStaticUi();""")
rep("""  try { await loadData(); } catch (err) {
    $('lsTitle').textContent = 'No se pudieron cargar los datos';
    $('lsSub').textContent = 'Recarga la página. Si sigue igual, los datos no se pudieron cargar (' + err.message + ').';
    return;
  }""", """  try { await loadData(); } catch (err) {
    $('jumpMsg').classList.add('err');
    $('jumpMsg').textContent = 'No se pudieron cargar los datos. Recarga la página (' + err.message + ').';
    return;
  }""")
rep("""  /* el enlace manda (#juan-3, #juan-1:1-5,hechos-5:14 o los de antes); sin enlace, Juan 3:16 */
  const wantSrc = location.hash === '#fuentes';
  const fromHash = pasHashText();
  let pr = parsePassages(fromHash || PAS_DEFAULT);
  if (fromHash && pr.errors.length) { $('jumpMsg').textContent = pr.errors.join(' '); $('jumpMsg').classList.add('err'); }
  if (!pr.blocks.length) pr = parsePassages(PAS_DEFAULT);
  pas.blocks = pr.blocks; pas.text = pasLabel(pr.blocks);
  state.sel = verseChap[pas.blocks[0].v0];
  ready = true;
  renderPlotHead(); renderLegend(); renderLista();""", """  /* con un enlace a un pasaje (#juan-3, #juan-1:1-5,hechos-5:14 o los de antes) se muestra; sin enlace, solo la búsqueda */
  const wantSrc = location.hash === '#fuentes';
  const fromHash = pasHashText();
  const pr = fromHash ? parsePassages(fromHash) : { blocks: [], errors: [] };
  if (fromHash && pr.errors.length) { $('jumpMsg').textContent = pr.errors.join(' '); $('jumpMsg').classList.add('err'); }
  pas.blocks = pr.blocks; pas.text = pasLabel(pr.blocks);
  if (pas.blocks.length) state.sel = verseChap[pas.blocks[0].v0];
  ready = true;
  renderPlotHead(); renderLegend(); renderLista();
  if (pending !== null) { const t = pending; pending = null; if (runPassages(t)) $('jump').blur(); }""")

for bad in ['PAS_DEFAULT', 'name="lsort"', 'lsort-votos', 'lsort-rel', "Cargando 288,507"]:
    assert bad not in s, bad
open(DST, 'w', encoding='utf-8').write(s)
print('ok', len(s))
