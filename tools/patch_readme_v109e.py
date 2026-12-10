import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)
rep("La página se puede instalar en el teléfono o en la computadora, con su propio ícono.",
    "La página se puede instalar en el teléfono o en la computadora, con su propio ícono: la Biblia abierta con sus conexiones (los arcos de colores) y una franja dorada por debajo, como la pasta de un libro grueso.")
open(p, 'w', encoding='utf-8').write(s); print('OK')
