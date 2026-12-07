"""README para la v82: el menú ⋮ sin «Lo tuyo», el tamaño de letra ni las palabras en rojo; sin la copia de seguridad;
Memorizar: la práctica sin los pasos («Siguiente nivel», la x arriba, compartir y la configuración abajo a la derecha);
después del capítulo, el versículo; y al abrir sin sesión, se pide."""
p = './README.md'
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:90]
    s = s.replace(a, b)

# el título del pasaje: después del capítulo, el versículo
rep("""Toca un libro para ver sus capítulos y un capítulo para abrirlo. En **⋮**: **Recientes** (tus búsquedas), **Orden del libro** (tradicional, por testamentos, o alfabético, con «1 Corintios» en la C) y **Selección de versículo**: activada, después del capítulo se elige el versículo (en Lectura, se abre el capítulo en ese versículo; en Estudio, el versículo). «Atrás», Esc o la flecha regresan a los libros. Se recuerda en el dispositivo.""",
    """Toca un libro para ver sus capítulos, un capítulo para ver sus versículos y un versículo para abrirlo (en Lectura, el capítulo en ese versículo; en Estudio, el versículo); **Todo el capítulo** abre el capítulo completo. En **⋮**: **Recientes** (tus búsquedas) y **Orden del libro** (tradicional, por testamentos, o alfabético, con «1 Corintios» en la C; se recuerda en el dispositivo). «Atrás», Esc o la flecha regresan a los libros.""")
# las palabras en rojo y «Aa»
rep("""Se apaga y se vuelve a prender en «Aa» o en el menú ⋮, con **Palabras de Dios en rojo**, y cada dispositivo lo recuerda.""",
    """Se apaga y se vuelve a prender en «Aa», con **Palabras de Dios en rojo**, y cada dispositivo lo recuerda.""")
rep("""- **Aa:** el tamaño de letra (pequeña, normal, grande o muy grande); cada dispositivo lo recuerda.""",
    """- **Aa:** el tamaño de letra (pequeña, normal, grande o muy grande; cada dispositivo lo recuerda) y **Palabras de Dios en rojo**.""")
# el menú ⋮
rep("""**Lo tuyo:** «Mis notas y marcadores», «Mis estudios» y «Mis versículos de memoria» (con cuántos hay para repasar hoy). """, "")
rep("""Después, el texto: el tamaño de letra, la versión y las palabras de Dios en rojo (lo mismo que «Aa» y el botón de la versión) y, al final, «Reportar un error». El orden va de lo que más se usa a lo que menos: lo que se hace con el pasaje, tus listas, cómo se ve la lista y lo que casi siempre se elige una sola vez.""",
    """Después, la versión (lo mismo que su botón) y, al final, «Reportar un error». El tamaño de letra y las palabras de Dios en rojo están en «Aa», y tus listas, abajo («Notas y marcadores», «Mis estudios» y «Memorizar»). El orden va de lo que más se usa a lo que menos: lo que se hace con el pasaje, cómo se ve la lista y lo que casi siempre se elige una sola vez.""")
# sin copia de seguridad
rep("""- **Mis notas y marcadores** (abajo, en «Notas y marcadores», y en el menú ⋮) los reúne todos""", """- **Mis notas y marcadores** (abajo, en «Notas y marcadores») los reúne todos""")
rep(""" **Guardar copia** crea un archivo (`conexiones-copia-AAAA-MM-DD.json`, que lleva también los estudios y los versículos de memoria) para pasarlos a otro teléfono sin iniciar sesión o por si se borran los datos del navegador; **Recuperar copia** lo lee y lo junta con lo que ya hay (si un versículo está en los dos, queda lo más reciente).""", "")
rep("""- **Mis estudios** (abajo y en el menú ⋮):""", """- **Mis estudios** (abajo):""")
rep("""- Se guardan en el dispositivo (y en tu cuenta, con la sesión iniciada), y la copia de seguridad («Guardar copia» y «Recuperar copia», en «Mis estudios» o en «Mis notas y marcadores») los guarda junto con las notas.""",
    """- Se guardan en el dispositivo (y en tu cuenta, con la sesión iniciada).""")
rep("""- Se guardan en el dispositivo (y en tu cuenta, con la sesión iniciada, con sus repasos), y la copia de seguridad («Guardar copia» y «Recuperar copia») los guarda junto con las notas y los estudios (también el texto propio de cada uno).""",
    """- Se guardan en el dispositivo (y en tu cuenta, con la sesión iniciada, con sus repasos y el texto propio de cada uno).""")
# Memorizar: la práctica
rep("""- **La práctica**, a pantalla completa: arriba, los cuatro pasos y **⋮** (**Configuración** y **Compartir**); en medio, el pasaje; abajo, el consejo del paso y sus botones. Ningún botón tapa el pasaje: su letra crece hasta llenar lo que queda libre, y es la misma en los cuatro pasos (las palabras no se mueven al pasar de uno a otro).""",
    """- **La práctica**, a pantalla completa: el pasaje, con la **x** para salir (en rojo) arriba, a la derecha, a un lado del primer renglón; abajo, el consejo del nivel, **Siguiente nivel** y los botones. Ningún botón tapa el pasaje: su letra crece hasta llenar lo que queda libre, y es la misma en los cuatro niveles (las palabras no se mueven al pasar de uno a otro).""")
rep("""- **Los botones de abajo**, fijos abajo de la ventana (con el teclado abierto, justo arriba de él), en tres partes iguales, cada uno con su icono arriba y su nombre abajo (si no caben los nombres, solo los iconos): a la izquierda, la **bocina**, que lee el pasaje en voz alta con la voz y la velocidad de la bocina de la página (mientras lee, su icono es el de detener), y a su lado la **velocidad** («1×»), que al tocarla abre las cinco (0.5× a 1.5×): al cambiarla, la frase de ese momento se repite ya con la nueva, y queda para la bocina de la página también; al centro, **Salir** (una x, en rojo), que cierra la práctica; y a la derecha, **Siguiente** (el paso que sigue). Desde el segundo paso, esa parte se divide en **Regresar** (al paso anterior) y **Siguiente**; en «De memoria», el último, en **Regresar** y **Listo** (en «Repasar los de hoy», «Listo» abre el que sigue).""",
    """- **Abajo**, fijo (con el teclado abierto, justo arriba de él): **Siguiente nivel**, a lo ancho, pasa al nivel que sigue; desde el segundo, a su izquierda, **←** regresa al anterior, y en «De memoria», el último, en su lugar va **Listo** (en «Repasar los de hoy», «Listo» abre el que sigue). Debajo, los botones, en tres partes iguales: a la izquierda, la **bocina**, que lee el pasaje en voz alta con la voz y la velocidad de la bocina de la página (mientras lee, su icono es el de detener), y a su lado la **velocidad** («1×»), que al tocarla abre las cinco (0.5× a 1.5×): al cambiarla, la frase de ese momento se repite ya con la nueva, y queda para la bocina de la página también; al centro, nada; y a la derecha, **Compartir** y la **configuración** (el engrane).""")
rep("""A los 3 segundos sin tocarlos, los pasos, ⋮, el consejo y los botones se desvanecen, también en «De memoria» (se sigue escribiendo): queda solo el texto y una rayita arriba y otra abajo; el texto no se mueve.""",
    """A los 3 segundos sin tocarlos, la x, el consejo y los botones se desvanecen, también en «De memoria» (se sigue escribiendo): queda solo el texto y una rayita abajo; el texto no se mueve.""")
rep("""El resultado de «De memoria», al terminar, se queda a la vista, y con un menú abierto tampoco se esconden. **Salir**, «atrás» o Esc cierran la práctica.""",
    """El resultado de «De memoria», al terminar, se queda a la vista, y con el menú de la velocidad abierto tampoco se esconden. **La x**, «atrás» o Esc cierran la práctica.""")
rep("""- **La configuración** (⋮ → **Configuración**):""", """- **La configuración** (el engrane, abajo a la derecha):""")
rep("""- Se practica en cuatro pasos, y se puede saltar de uno a otro:""", """- Se practica en cuatro niveles, uno tras otro (con **Siguiente nivel** y **←**):""")
rep("""- **Mis versículos de memoria** (abajo, en «Memorizar», con cuántos hay para hoy, y en el menú ⋮):""", """- **Mis versículos de memoria** (abajo, en «Memorizar», con cuántos hay para hoy):""")
rep("""- **Compartir** (en ⋮ de la práctica, y junto a cada uno en la lista):""", """- **Compartir** (abajo a la derecha en la práctica, y junto a cada uno en la lista):""")
# tu cuenta: se pide al abrir
rep("""Iniciar sesión es opcional: sin ella, todo se guarda solo en el dispositivo, como siempre.""",
    """Al abrir la app sin la sesión iniciada, se pide (**Ahora no** o la x lo dejan para la próxima vez que la abras; si la abre un enlace a un estudio o a un versículo de memoria, se pide al cerrarlo). Iniciar sesión es opcional: sin ella, todo se guarda solo en el dispositivo, como siempre.""")
rep("""el orden de los libros y la selección de versículo, si Memorizar""", """el orden de los libros, si Memorizar""")
rep("""- La sesión se inicia en la dirección de la página (versoconverso.github.io); en otra copia de la página, «Tu cuenta» lleva a ella.""",
    """- La sesión se inicia en la dirección de la página (versoconverso.github.io); en otra copia de la página no se pide, y «Tu cuenta» lleva a ella.""")

open(p, 'w', encoding='utf-8').write(s)
print('ok README')
