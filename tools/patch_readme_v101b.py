import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'README.md'
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido: ' + a[:60])
    s = s.replace(a, b)
rep("Un estudio reúne pasajes en orden, con un título, una descripción y, en cada pasaje, un título o una pregunta y una nota, para una clase, un sermón o un estudio bíblico.",
    "Un estudio reúne pasajes en orden, con un título, una descripción y, en cada pasaje, un título o una pregunta y una nota, para una clase, un sermón o un estudio bíblico. Un mismo título puede tener varias citas, cada una con su nota.")
rep("se cambian el título, la descripción y, en cada pasaje, su **título o pregunta** y su nota, los pasajes se suben o se bajan con ↑ ↓ y se quitan con el cesto («Deshacer» los vuelve a poner),",
    "se cambian el título, la descripción y, en cada pasaje, su **título o pregunta** (arriba de su cita) y su nota, los pasajes se suben o se bajan con ↑ ↓ y se quitan con el cesto («Deshacer» los vuelve a poner),")
rep("- **Ver el texto de un pasaje al editar:**",
    "- **Varias citas con un mismo título:** en Editar, debajo de cada título está **Otra cita con este título**: abre un cuadro (con el libro a la izquierda, como los demás) para escribir o elegir una o varias citas, que quedan con ese título, cada una con su nota (el cursor pasa a la nota de la nueva). La misma cita no se repite con el mismo título. Con varias citas, las ↑ ↓ de cada cita la mueven entre ellas; desde la primera hacia arriba o la última hacia abajo, sale del título y queda aparte, sin título («Deshacer» la regresa). Las ↑ ↓ junto al título mueven el título con todas sus citas. Al quitar la primera, la siguiente se queda con el título. Al ver el estudio, el título va una vez, arriba de sus citas, y los pasajes siguen numerados de corrido («Pasaje 3 de 5» en la barra). Al compartir y al copiar, el título va una vez y sus citas debajo. Los estudios y los enlaces de antes se ven igual; si alguien con una versión anterior de la página abre un enlace nuevo, ve cada cita aparte.\n- **Ver el texto de un pasaje al editar:**")
rep("- **Ver un estudio:** cada pasaje con su título o pregunta (en negritas, debajo de la cita),",
    "- **Ver un estudio:** cada pasaje con su título o pregunta (en negritas, arriba de la cita),")
open(p, 'w', encoding='utf-8').write(s)
print('README OK')
