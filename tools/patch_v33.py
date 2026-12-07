"""v33: «Ordenar por» con opciones «Más votados», «Orden bíblico» y «Relación»; el número de filtros activos, discreto: «Filtros (2)» con el número en gris."""
SRC, OUT = '../index.v32_published.html', '../build/index.html'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:80]); s = s.replace(old, new)
rep('<div class="field"><label for="lsort">Ordenar</label>', '<div class="field"><label for="lsort">Ordenar por</label>')
rep('<option value="relacion">Por relación</option>', '<option value="relacion">Relación</option>')
rep(".ord-row #fltBtn { height: 34px; flex: none; display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; }",
    ".ord-row #fltBtn { height: 34px; flex: none; display: inline-flex; align-items: center; gap: .3em; white-space: nowrap; }")
i = s.index('.flt-n { display: inline-grid;'); j = s.index('\n', i)
s = s[:i] + '.flt-n { color: var(--ink-2); }' + s[j:]
rep("/* número de filtros activos: burbuja junto a «Filtros» (crece con la letra del teléfono) */", "/* número de filtros activos, en gris junto a «Filtros» */")
rep("const c = el('span', 'flt-n', String(n));", "const c = el('span', 'flt-n', '(' + n + ')');")
open(OUT, 'w', encoding='utf-8').write(s)
print('ok', len(s.encode('utf-8')))
