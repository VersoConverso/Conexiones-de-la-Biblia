"""README para la v83: la práctica de Memorizar, con la x sin rojo y «Siguiente nivel» al centro de los botones de abajo."""
p = './README.md'
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:90]
    s = s.replace(a, b)
rep("""el pasaje, con la **x** para salir (en rojo) arriba, a la derecha, a un lado del primer renglón; abajo, el consejo del nivel, **Siguiente nivel** y los botones.""",
    """el pasaje, con la **x** para salir arriba, a la derecha, a un lado del primer renglón; abajo, el consejo del nivel y los botones, con **Siguiente nivel** al centro.""")
rep("""- **Abajo**, fijo (con el teclado abierto, justo arriba de él): **Siguiente nivel**, a lo ancho, pasa al nivel que sigue; desde el segundo, a su izquierda, **←** regresa al anterior, y en «De memoria», el último, en su lugar va **Listo** (en «Repasar los de hoy», «Listo» abre el que sigue). Debajo, los botones, en tres partes iguales: a la izquierda, la **bocina**,""",
    """- **Los botones de abajo**, fijos (con el teclado abierto, justo arriba de él), en tres partes: a la izquierda, la **bocina**,""")
rep("""y queda para la bocina de la página también; al centro, nada; y a la derecha, **Compartir** y la **configuración** (el engrane).""",
    """y queda para la bocina de la página también; al centro (un poco más ancho), **Siguiente nivel**, en verde, que pasa al nivel que sigue (desde el segundo, con **←** a su izquierda, que regresa al anterior; en «De memoria», el último, en su lugar va **Listo**, también verde; en «Repasar los de hoy», «Listo» abre el que sigue); y a la derecha, **Compartir** y la **configuración** (el engrane).""")
open(p, 'w', encoding='utf-8').write(s)
print('ok README v83')
