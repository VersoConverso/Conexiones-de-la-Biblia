import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)
rep("Si los vuelves a mostrar tocando la pantalla (o la rayita, o con Tab), desde ahí se esconden a los 30 segundos, hasta que cierres la pantalla.",
    "Al esconderse, la fila de arriba (con la x) sale hacia arriba y los botones de abajo hacia abajo. En el teléfono, deslizar hacia arriba desde la parte de abajo de la pantalla (la línea de gestos o un poco más arriba) los trae: los botones suben desde abajo y la x baja desde arriba. Si los vuelves a mostrar así, tocando la pantalla (o la rayita, o con Tab), desde ahí se esconden a los 30 segundos, hasta que cierres la pantalla.")
open(p, 'w', encoding='utf-8').write(s); print('OK')
