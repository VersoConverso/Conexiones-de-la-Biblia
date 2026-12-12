"""v119: README."""
import sys
r = open('README.md', encoding='utf-8').read()
def rr(a, b):
    global r
    if r.count(a) != 1: sys.exit('README NO ENCONTRADO: ' + a[:60])
    r = r.replace(a, b)
rr("arriba, un cuadro para escribir un pasaje (`Juan 3:16`, y **Ir a …** lo abre)",
   "arriba, un cuadro para escribir un pasaje (`Juan 3:16`; **Ir a …**, la lupa de la derecha o Intro lo abren)")
rr("el **reloj** de **Recientes** (tus búsquedas; no aparece al elegir un versículo para Memorizar).",
   "el **reloj** de **Recientes** (tus búsquedas; está en todas las pantallas de libros; al elegir una cita para un cuadro, solo salen las que son citas).")
rr("En ningún cuadro de texto hay un cesto: para borrar o quitar lo escrito siempre es una ×.",
   "En ningún cuadro de texto hay un cesto: para borrar o quitar lo escrito siempre es una ×.\n\n**Botones con cesto.** El primer toque cambia el texto del botón a una pregunta en rojo (**¿Quitar?**, **¿Eliminar?**, **¿Quitar de Memorizar?**) y el segundo lo hace. Si no se toca otra vez en 4 segundos, o se toca en otro lado, vuelve el cesto.")
rr("toca uno y la cita queda en el cuadro;",
   "toca uno y se usa en el momento, como al tocar la ✓ o la lupa del cuadro: en Agregar pasajes entra directo a **Agregados**; en Editar el estudio se agrega (o se cambia la cita). En Grupo de pasajes y Editar el grupo solo se llena la fila, porque el grupo se guarda completo. Lo elegido queda también en Recientes;")
rr("y el **cesto** para quitarlo (con «Deshacer»).",
   "; para quitar uno, **deslízalo a la izquierda** (sale el cesto rojo; hasta el fondo, se quita ya) o toca su **cesto**, siempre con «Deshacer».")
rr("  - **Quitar de Memorizar** (con el cesto, en rojo, al final): pregunta antes de quitarlo.",
   "  - **Quitar de Memorizar** (con el cesto, en rojo, al final): el primer toque cambia el botón a «¿Quitar de Memorizar?»; el segundo lo quita.")
r = r.replace("Todas las pantallas de libros", "Todas las pantallas de libros")
open('README.md', 'w', encoding='utf-8').write(r)
print('ok README')
# --- texto propio (parte 4)
r = open('README.md', encoding='utf-8').read()
a = "al elegirla se abre el editor del texto (lo que escribas se guarda con el versículo);"
if r.count(a) != 1: sys.exit('README texto propio no encontrado')
r = r.replace(a, "al elegirla se abre el editor del texto (lo que escribas se guarda con el versículo); con Texto propio elegido, debajo del combo aparece **Editar el texto** (con un lápiz), que vuelve a abrir el editor con lo que ya escribiste;")
open('README.md', 'w', encoding='utf-8').write(r)
print('ok README texto propio')
