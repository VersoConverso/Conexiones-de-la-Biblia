import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
rep('quítalas con ×', 'quítalas con el cesto')
rep('los pasajes se suben o se bajan con ↑ ↓ y se quitan con ×', 'los pasajes se suben o se bajan con ↑ ↓ y se quitan con el cesto')
rep('la × dentro del cuadro, a la derecha, quita ese pasaje', 'el cesto dentro del cuadro, a la derecha, quita ese pasaje')
rep('quitar pasajes con × (se quitan al guardar', 'quitar pasajes con el cesto (se quitan al guardar')
s = s.rstrip('\n') + '\n'
open(p, 'w', encoding='utf-8').write(s); print('ok')
