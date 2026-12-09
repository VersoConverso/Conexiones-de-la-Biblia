import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'README.md'
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido: ' + a[:60])
    s = s.replace(a, b)
rep("y se quitan con el cesto («Deshacer» los vuelve a poner), y abajo están «Eliminar estudio»",
    "y se quitan con el cesto (en el mismo lugar de la cita sale «Se quitó … Deshacer»: vuelve a poner la cita, y se va con tu siguiente toque o tecla, sin mover la pantalla), y abajo están «Eliminar estudio»")
rep("el cesto dentro del cuadro, a la derecha, quita ese pasaje)", "la × dentro del cuadro, a la derecha, quita ese pasaje)")
rep("también en el extremo izquierdo: **Agregar** en Editar el estudio, y en Memorizar,",
    "también en el extremo izquierdo: al agregar pasajes en Editar el estudio (y en «Otra cita con este título»), y en Memorizar,")
rep("en los versículos, toca uno, o el primero y el último de varios seguidos (en Memorizar, hasta 12), y abajo se ve la cita; **Usar** la pone en el cuadro (tocar otra vez el único versículo lo quita).",
    "en los versículos, toca uno y la cita queda en el cuadro; para varios seguidos (en Memorizar, hasta 12), mantén presionado el primero (en la computadora, Mayús + clic) y toca el último; tocar el mismo otra vez deja solo ese. No hay botón «Usar».")
rep("**Guardar o cerrar.**", "**Cuadros para escribir una cita.** En Editar el estudio (al agregar pasajes y en «Otra cita con este título») no hay botón «Agregar»: dentro del cuadro, a la derecha, van la **×** (borra lo escrito; solo se ve si hay texto) y, a su derecha, la **lupa** (agrega el pasaje; también Intro). En ningún cuadro de texto hay un cesto: para borrar o quitar lo escrito siempre es una ×.\n\n**Guardar o cerrar.**")
open(p, 'w', encoding='utf-8').write(s)
print('README OK')
