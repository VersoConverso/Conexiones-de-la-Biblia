"""v23: tipografía Literata (en lugar de EB Garamond) en títulos y textos bíblicos."""
SRC = '../index.v22_published.html'
DST = '../build/index.html'
h = open(SRC, encoding='utf-8').read()
def rep(old, new, count=1):
    global h
    n = h.count(old); assert n == count, f'{n} coincidencias para {old[:80]!r}'
    h = h.replace(old, new)
rep('<link href="https://fonts.googleapis.com/css2?family=EB+Garamond:wght@500;600&display=swap" rel="stylesheet">',
    '<link href="https://fonts.googleapis.com/css2?family=Literata:opsz,wght@7..72,400;7..72,600&display=swap" rel="stylesheet">')
rep('--font-display: "EB Garamond", "Iowan Old Style", Georgia, serif;', '--font-display: "Literata", "Iowan Old Style", Georgia, serif;')
import sys
for old, new in [tuple(x.split('|||')) for x in sys.argv[1:]]:
    rep(old, new)
assert 'Garamond' not in h
open(DST, 'w', encoding='utf-8').write(h)
print('ok', len(h.encode('utf-8')))
