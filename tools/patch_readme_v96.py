import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
old = 'aparece por unos segundos una flecha a la derecha, a media pantalla, que lleva hasta arriba de la página.'
assert s.count(old) == 1
s = s.replace(old, 'aparece por unos segundos una flecha a la derecha, a un tercio de la pantalla contando desde abajo (cerca del pulgar, sin tocar la barra de abajo), que lleva hasta arriba de la página.')
open(p, 'w', encoding='utf-8').write(s); print('ok')
