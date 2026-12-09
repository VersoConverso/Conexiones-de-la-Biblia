import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
old = 'Tocar cualquier parte de la pantalla los muestra u oculta'
assert s.count(old) == 1
s = s.replace(old, 'Si los vuelves a mostrar tocando la pantalla (o la rayita, o con Tab), ya no se esconden solos: desde ahí todo es a mano, hasta que cierres la pantalla. Tocar cualquier parte de la pantalla los muestra u oculta')
open(p, 'w', encoding='utf-8').write(s); print('ok')
