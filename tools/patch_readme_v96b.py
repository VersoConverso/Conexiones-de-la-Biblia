import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
old = 'a un tercio de la pantalla contando desde abajo (cerca del pulgar, sin tocar la barra de abajo), que lleva'
assert s.count(old) == 1
s = s.replace(old, 'a un tercio de la pantalla contando desde abajo (cerca del pulgar, sin tocar la barra de abajo; con el teclado abierto, hasta abajo, justo arriba de la barra o del teclado), que lleva')
open(p, 'w', encoding='utf-8').write(s); print('ok')
