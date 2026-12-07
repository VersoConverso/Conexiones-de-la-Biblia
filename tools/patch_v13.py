#!/usr/bin/env python3
# v13: el cuadro de búsqueda no trae texto: vacío al abrir y después de cada búsqueda correcta (el título de la lista dice qué se ve).
SRC = '../index.v12_published.html'
DST = '../build/index.html'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (n, count, old[:110]); s = s.replace(old, new)
rep("  if (!r.errors.length) $('jump').value = pas.text;     /* muestra cómo se entendió la consulta */",
    "  if (!r.errors.length) $('jump').value = '';           /* listo para la siguiente; si hubo un error, queda el texto para corregirlo */")
rep("  pas.blocks = pr.blocks; pas.text = pasLabel(pr.blocks); $('jump').value = pas.text;",
    "  pas.blocks = pr.blocks; pas.text = pasLabel(pr.blocks);")
open(DST, 'w', encoding='utf-8').write(s)
print('ok', len(s))
