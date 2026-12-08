import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
rep('- **Mis estudios** (abajo): toca **Nuevo estudio**, ponle',
    '- **Mis estudios** (abajo): toca **Nuevo estudio** (si aún no tienes ninguno, es el botón grande de la página; si ya tienes, el **+** de arriba, a la izquierda de la ×), ponle')
rep('El botón **+**, a la izquierda de la ×, tiene dos opciones:',
    'El botón **+**, a la izquierda de la × (sin versículos ni grupos todavía, en su lugar va el botón **Nuevo pasaje a memorizar** en la página), tiene dos opciones:')
open(p, 'w', encoding='utf-8').write(s); print('ok')
