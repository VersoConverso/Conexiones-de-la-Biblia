#!/usr/bin/env python3
# v21: «Libro capítulo versículo» con espacio: «Juan 3 16» = Juan 3:16 (también «1 Juan 4 8», «Gn 1 1-3»).
SRC = '../index.v20_published.html'
DST = '../build/index.html'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (n, count, old[:110]); s = s.replace(old, new)
rep("""    const spec = (m[2] || '').replace(/\\s+/g, ''), nCh = BOOKS[b][4], name = BOOKS[b][0];""",
    """    /* dos números separados por espacio = capítulo y versículo («Juan 3 16» = Juan 3:16); «3 - 4» sigue siendo un rango de capítulos */
    const spec = (m[2] || '').trim().replace(/^(\\d{1,3})\\s+(\\d{1,3})/, '$1:$2').replace(/\\s+/g, ''), nCh = BOOKS[b][4], name = BOOKS[b][0];""")
open(DST, 'w', encoding='utf-8').write(s)
print('ok', len(s))
