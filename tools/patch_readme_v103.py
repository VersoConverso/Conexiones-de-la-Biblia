import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'README.md'
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:60]))
    s = s.replace(a, b)
rep("los pasajes se suben o se bajan con ↑ ↓ y se quitan con el cesto (en el mismo lugar de la cita sale",
    "los pasajes se suben, se bajan o se quitan desde el **⋮** de cada cita (en el mismo lugar de la cita sale")
rep("a la derecha, van la **×** (borra lo escrito; solo se ve si hay texto) y, a su derecha, la **lupa** (agrega el pasaje; también Intro).",
    "a la derecha, van la **×** (borra lo escrito; solo se ve si hay texto) y, a su derecha, la **✓** (agrega el pasaje; también Intro).")
rep("Con varias citas, las ↑ ↓ de cada cita la mueven entre ellas; desde la primera hacia arriba o la última hacia abajo, sale del título y queda aparte, sin título («Deshacer» la regresa). Las ↑ ↓ junto al título mueven el título con todas sus citas.",
    "Con varias citas, **Subir** y **Bajar** del ⋮ de cada cita la mueven entre ellas; desde la primera hacia arriba o la última hacia abajo, sale del título y queda aparte, sin título («Deshacer» la regresa). El ⋮ junto al título (con varias citas) sube o baja el título con todas sus citas.")
rep("- **Ver el texto de un pasaje al editar:** toca su cita (tiene una flecha ⌄). Si el texto es corto (hasta 260 letras), se despliega debajo de la cita, sin salir de la hoja; si es más largo, se abre una hoja encima, con **←** para volver y **×**, que cierran solo esa hoja: lo que escribías en el estudio queda como estaba. Se vuelve a tocar la cita para cerrar el texto corto. En «Editar el estudio», la cita",
    "- **Cambiar la cita en su lugar:** en Editar el estudio, toca el nombre de la cita (por ejemplo, «Juan 3:16»): se vuelve un cuadro de texto, en el mismo lugar y con todo el ancho de la fila, con el libro a la izquierda y la × y la ✓ a la derecha. Escribe o elige la nueva cita y toca ✓ (o Intro); la nota y el título se quedan. Esc, o ✓ sin cambios, la deja como estaba; la misma cita no se repite con su título, y el cuadro es de una sola cita (para otra está «Otra cita con este título»).\n- **Ver el texto de un pasaje y ampliarlo:** toca la flecha ⌄ junto a la cita: el texto se despliega debajo, sin salir de la hoja, y en gris salen unos versículos de antes y de después (del mismo libro). Para cuando el orador amplía la cita sin decir hasta dónde: toca un versículo gris y la cita llega hasta él; toca el primero o el último de la cita (lleva un −) y lo quita; **Ver más**, arriba y abajo, suma cuatro versículos más. Una cita larga muestra sus tres primeros y tres últimos versículos, y «Mostrar los del medio» enseña el resto. La nota y el título se quedan, y el cambio se guarda solo. Se vuelve a tocar la flecha para cerrar el texto. En «Editar el estudio», la cita")
open(p, 'w', encoding='utf-8').write(s)
print('README OK')
