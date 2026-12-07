"""v32: el botón «Filtros» ya no se parte en dos líneas: el número de filtros activos va en una burbuja y el selector de orden cede el espacio."""
SRC, OUT = '../index.v31_published.html', '../build/index.html'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:80]); s = s.replace(old, new)

rep(".ord-row #fltBtn { height: 34px; }",
    ".ord-row #fltBtn { height: 34px; flex: none; display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; }\n"
    ".ord-row .field, .ord-row select { min-width: 0; }   /* con letra grande, el orden se recorta antes que los botones */\n"
    "/* número de filtros activos: burbuja junto a «Filtros» (crece con la letra del teléfono) */\n"
    ".flt-n { display: inline-grid; place-items: center; min-width: 1.7em; height: 1.7em; padding: 0 .45em; border-radius: .85em; background: var(--ink); color: var(--surface); font-size: 11px; font-weight: 700; line-height: 1; }")
rep("""  $('fltBtn').textContent = n ? 'Filtros (' + n + ')' : 'Filtros';""",
    """  const fb = $('fltBtn');
  fb.textContent = 'Filtros';
  if (n) { const c = el('span', 'flt-n', String(n)); c.setAttribute('aria-hidden', 'true'); fb.append(c, el('span', 'sr', n === 1 ? ' (1 activo)' : ' (' + n + ' activos)')); }""")
rep("""$('lsSub').textContent = 'Escribe arriba uno o varios pasajes; por ejemplo, «Juan 3».';""",
    """$('lsSub').textContent = 'Escribe arriba uno o varios pasajes, por ejemplo «Juan 3», o palabras que recuerdes de un versículo.';""")
# nombres de orden más cortos: «Ordenar» ya está arriba, y así caben junto a «Filtros» con la letra grande del teléfono
rep('<option value="votos" selected>Más votados primero</option>', '<option value="votos" selected>Más votados</option>')
rep('<option value="relacion">Por tipo de relación</option>', '<option value="relacion">Por relación</option>')
rep(".ord-row .field, .ord-row select { min-width: 0; }", ".ord-row .field, .ord-row select { min-width: 0; }\n.ord-row select { text-overflow: ellipsis; }")
# ejemplo del cuadro más corto: con letra grande se cortaba antes de «o palabras»
rep('placeholder="Ej.: Juan 3 · Is 53:4 · o palabras"', 'placeholder="Ej.: Juan 3 · o palabras"')
open(OUT, 'w', encoding='utf-8').write(s)
print('ok', len(s.encode('utf-8')))
