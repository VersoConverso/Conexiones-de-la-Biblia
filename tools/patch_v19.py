#!/usr/bin/env python3
# v19: nombres elegidos para «Ordenar»: Más votados primero · Orden bíblico · Por tipo de relación.
SRC = '../index.v18_published.html'
DST = '../build/index.html'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (n, count, old[:110]); s = s.replace(old, new)
rep('<option value="votos" selected>Más votadas primero</option>', '<option value="votos" selected>Más votados primero</option>')
rep('<option value="orden">De Génesis a Apocalipsis</option>', '<option value="orden">Orden bíblico</option>')
rep('<option value="relacion">Citas y paralelos primero</option>', '<option value="relacion">Por tipo de relación</option>')
open(DST, 'w', encoding='utf-8').write(s)
print('ok', len(s))
