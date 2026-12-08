import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
old = 'un cuadro para la cita (ej. `Juan 3:16`, o el libro abierto dentro del cuadro para elegirla)'
assert s.count(old) == 1
s = s.replace(old, 'un cuadro para la cita (ej. `Juan 3:16`, o el libro abierto dentro del cuadro, a la izquierda, para elegirla; la × dentro del cuadro, a la derecha, quita ese pasaje)')
open(p, 'w', encoding='utf-8').write(s); print('ok')
