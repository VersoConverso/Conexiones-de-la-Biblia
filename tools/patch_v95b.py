"""v95 (parte 2): versión, novedades y README."""
import sys
html, readme = sys.argv[1], sys.argv[2]
s = open(html, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)
rep("  version: 94, fecha: '8 de diciembre de 2026',", "  version: 95, fecha: '8 de diciembre de 2026',")
rep("""    ['Buscar por libro y capítulo:', ' a la izquierda del buscador hay un libro abierto: tócalo para elegir libro, capítulo y versículo.'],
    ['Nombre del grupo:', ' en Grupo de pasajes y en Editar el grupo, el campo tiene la misma letra y el mismo borde que el título de Nuevo Estudio.'],
    ['Memorizar, ventanas nuevas:', ' Agregar pasaje(s), Grupo de pasajes, Editar el grupo y Editar pasaje tienen el diseño de Editar el estudio.']""",
"""    ['Buscar por libro y capítulo:', ' el libro abierto ahora está dentro del buscador, en el extremo izquierdo.'],
    ['Elegir la cita:', ' el mismo libro está dentro de los cuadros donde escribes una cita: al agregar a un estudio y en Memorizar. Toca un versículo (o el primero y el último de varios) y luego «Usar».'],
    ['Memorizar:', ' en Agregar pasaje(s), Grupo de pasajes y Editar el grupo, el libro está dentro de cada cuadro de la cita, en lugar del botón aparte.']""")
open(html, 'w', encoding='utf-8').write(s)
r = open(readme, encoding='utf-8').read()
def rr(old, new):
    global r
    c = r.count(old); assert c == 1, (c, old[:120]); r = r.replace(old, new)
rr("**Arriba**, solo el ícono y el nombre; luego el buscador, y debajo,",
   "**Arriba**, solo el ícono y el nombre; luego el buscador (dentro, a la izquierda, el **libro abierto** para elegir libro, capítulo y versículo; a la derecha, la × para borrar y la lupa), y debajo,")
rr("(escribe un pasaje, con la misma forma que en la búsqueda de Biblia; o palabras del versículo, y se muestran los que las tienen para elegir; o **Elegir libro, capítulo y versículo**)",
   "(escribe un pasaje, con la misma forma que en la búsqueda de Biblia; o palabras del versículo, y se muestran los que las tienen para elegir; o toca el libro abierto dentro del cuadro para elegirlo)")
rr("un cuadro para la cita (ej. `Juan 3:16`, o el botón del libro para elegirla)", "un cuadro para la cita (ej. `Juan 3:16`, o el libro abierto dentro del cuadro para elegirla)")
rr("- **Buscar por libro y capítulo:** a la izquierda del buscador hay un botón con un libro abierto y líneas de índice. Al tocarlo se abre la lista de libros; al elegir uno, sus capítulos; al elegir un capítulo, sus versículos, y al elegir uno, se abre el pasaje. Es el mismo ícono de «Buscar por libro y capítulo» en la lupa larga.",
   "- **Buscar por libro y capítulo:** dentro del buscador, en el extremo izquierdo, hay un libro abierto con líneas de índice, sin contorno. Al tocarlo se abre la lista de libros; al elegir uno, sus capítulos; al elegir un capítulo, sus versículos, y al elegir uno, se abre el pasaje. Es el mismo ícono de «Buscar por libro y capítulo» en la lupa larga.\n"
   "- **Elegir la cita en un cuadro:** el mismo libro está dentro de los cuadros donde se escribe una cita, también en el extremo izquierdo: **Agregar** en Editar el estudio, y en Memorizar, **Agregar pasaje(s)**, **Grupo de pasajes** y **Editar el grupo**. Abre la misma lista de libros; en los versículos, toca uno, o el primero y el último de varios seguidos (en Memorizar, hasta 12), y abajo se ve la cita; **Usar** la pone en el cuadro (tocar otra vez el único versículo lo quita). En los estudios también está «Todo el capítulo». Si el cuadro ya tiene una cita, la lista se abre en su libro.")
open(readme, 'w', encoding='utf-8').write(r)
print('ok')
