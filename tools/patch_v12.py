#!/usr/bin/env python3
# v12: en la búsqueda quedan solo «Pasajes a estudiar» y «Votos mínimos» (sin Libro, Capítulo, Color ni Restablecer).
# Aplicar UNA sola vez: index.v11_published.html -> build/index.html
SRC = '../index.v11_published.html'
DST = '../build/index.html'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (n, count, old[:110]); s = s.replace(old, new)
def cut(a, b, new=''):
    global s
    assert s.count(a) == 1, ('inicio', s.count(a), a[:90]); i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]

# CSS: el buscador ocupa el espacio que dejan los controles quitados
rep("#jump { width: 360px; }", ".toolbar .field.grow { flex: 1 1 380px; max-width: 680px; }\n#jump { flex: 1 1 auto; width: auto; }\n#jumpMsg:empty { display: none; }   /* sin aviso no deja hueco bajo el buscador */")
rep(".toolbar .reset { align-self: flex-end; }\n", "")
rep("  .field.grow, .slider, .toolbar .reset { grid-column: 1 / -1; }\n  .toolbar .reset { justify-self: start; }\n", "  .field.grow, .slider { grid-column: 1 / -1; }\n")
# HTML
rep("""    <div class="field"><label for="selBook">Libro</label><select id="selBook"></select></div>
    <div class="field"><label for="selCh">Capítulo</label><select id="selCh"></select></div>
""", "")
cut("""    <fieldset class="field">
      <legend>Color</legend>""", "  </form>")
# JS
rep("  state.sel = verseChap[r.blocks[0].v0]; syncSelects();", "  state.sel = verseChap[r.blocks[0].v0];")
cut("function syncSelects() {", "/* ---------- controles ---------- */")
rep("""  const sb = $('selBook');
  const gAT = document.createElement('optgroup'); gAT.label = 'Antiguo Testamento';
  const gNT = document.createElement('optgroup'); gNT.label = 'Nuevo Testamento';
  BOOKS.forEach((b, i) => (i < NT_FIRST ? gAT : gNT).append(new Option(b[0], String(i))));
  sb.append(gAT, gNT);
  sb.addEventListener('change', () => { if (ready) goChapter(bookFirst[+sb.value]); });
  $('selCh').addEventListener('change', () => { if (ready) goChapter(bookFirst[+sb.value] + (+$('selCh').value) - 1); });
""", "")
cut("""  document.querySelectorAll('input[name="cm"]').forEach((r) => r.addEventListener('change', () => {""", """  $('prev').addEventListener('click', () => goChapter(state.sel - 1));""")
cut("""  $('reset').addEventListener('click', () => {""", "function syncHash() {", "}\n")
cut("""  if (state.mode === 'fuerza') {
    const sc = el('div', 'scale');""", """  if (hadFocus != null) { const nb = box.querySelector('.chip[data-t="' + hadFocus + '"]'); if (nb) nb.focus(); }""")
rep("  renderPlotHead(); renderLegend(); syncSelects(); renderLista();", "  renderPlotHead(); renderLegend(); renderLista();")
for bad in ['selBook', 'selCh', 'syncSelects', 'name="cm"', 'cm-tipo', 'cm-fuerza', "$('reset')", 'id="reset"', 'Restablecer', "'fuerza'"]:
    assert bad not in s, bad
open(DST, 'w', encoding='utf-8').write(s)
print('ok', len(s))
