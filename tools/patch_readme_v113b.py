"""README de la v113, fase 2 (partes 10, 7, 4, 5 y 2). Uso: python3 patch_readme_v113b.py README.md"""
import sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: sys.exit(f'ERROR: se esperaban {n} y hay {c}: {old[:90]!r}')
    s = s.replace(old, new)

rep("tócalas para repetirlas o quítalas con la ×.",
    "tócalas para repetirlas o quítalas con la ×. La lista cabe en lo que se ve (con el teclado abierto, queda sobre el teclado) y se desplaza si son más; también en el buscador que aparece al tocar la barra de arriba.")
rep("se abre la lista de los libros, con el del pasaje abierto y su capítulo marcado.",
    "se abre la pantalla **Libros**: arriba, un cuadro para escribir un pasaje (`Juan 3:16`, y **Ir a …** lo abre) o para filtrar los libros por su nombre (con un solo libro a la vista, Enter abre sus capítulos); debajo, los 66 libros en una **cuadrícula de abreviaturas** (Gén, Éxo, 1 Sam, Sal, Hech…), cada sección con su color (la ley, la historia, la poesía, los profetas mayores y los menores; los evangelios, Hechos, las cartas de Pablo, las cartas generales y Apocalipsis), con el libro del pasaje marcado.")
rep("Toca un libro para ver sus capítulos, un capítulo para ver sus versículos y un versículo para abrirlo",
    "Toca un libro para ver sus capítulos (en su propia pantalla), un capítulo para ver sus versículos y un versículo para abrirlo")
rep("En **⋮**: **Recientes** (tus búsquedas) y **Orden del libro**",
    "A la derecha del título, el **⋮** (**Orden del libro**")
rep("(tradicional, por testamentos, o alfabético, con «1 Corintios» en la C; se recuerda en el dispositivo). «Atrás», Esc o la flecha regresan a los libros.",
    "tradicional, por testamentos, o alfabético, con «1 Corintios» en la C; se recuerda en el dispositivo) y, a su derecha, el **reloj** de **Recientes** (tus búsquedas; no aparece al elegir un versículo para Memorizar). «Atrás», Esc o la flecha regresan un paso: versículos, capítulos, libros.")
rep("**Buscar sin volver arriba.** En medio de los resultados (en Estudio o en Lectura), toca la cita de la barra de arriba",
    "**Buscar sin volver arriba.** En **Lectura**, la barra de arriba (el buscador) se sube y desaparece junto con la de abajo al bajar, sin lupa ni nada suelto, y vuelve con ella al subir. En **Estudio** la barra queda completa aunque la de abajo se esconda. En medio de los resultados (en Estudio, o en Lectura con la barra a la vista), toca la cita de la barra de arriba")
rep("vuelve al subir, junto con el buscador de arriba (ver «La barra de arriba»).",
    "vuelve al subir, junto con el buscador de arriba (ver «La barra de arriba»). Esa misma **medalla** va en todo botón que lleva a Memorizar: en la hoja de un versículo, en el ⋮ de Lectura y en el menú de la lupa.")
open(F, 'w', encoding='utf-8').write(s)
print('ok README v113b')
