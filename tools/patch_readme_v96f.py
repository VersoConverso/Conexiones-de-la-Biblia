import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
rep('En **Editar** (en el ⋮ del estudio, o con el lápiz junto a cada uno en «Mis estudios»)',
    'En **Editar** (en el ⋮ del estudio, o en el **⋮** de cada uno en «Mis estudios», que también trae **Compartir** —con pulsación larga, solo el enlace— y **Borrar**, que pregunta antes y luego ofrece «Deshacer»)')
rep('y se quitan con el **lápiz** de cada uno (a la derecha de compartir), que abre su configuración, con «Quitar de mis versículos» (lo que se quitó se puede deshacer).',
    'Cada uno tiene un **⋮** con **Editar** (abre su configuración: grupo, nota, texto y «Quitar de mis versículos»), **Compartir** (con pulsación larga, solo el enlace) y **Borrar**, que pregunta antes, debajo de la fila; lo que se quitó se puede deshacer.')
rep('Cada grupo tiene **compartir** (con pulsación larga, copia solo el enlace) y un **lápiz** que abre **Editar el grupo**',
    'Cada grupo tiene un **⋮** con **Editar**, **Compartir** (con pulsación larga, copia solo el enlace) y **Borrar** (el grupo y sus versículos; pregunta antes y se puede deshacer). **Editar** abre **Editar el grupo**')
open(p, 'w', encoding='utf-8').write(s); print('ok')
