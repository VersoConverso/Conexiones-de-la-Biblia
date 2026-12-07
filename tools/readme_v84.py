"""README de la v84: la configuración en el engrane de abajo; las barras que se esconden al leer; grupos y notas en
Memorizar; enlaces que agregan y enlaces con el modo."""
import sys
p = sys.argv[1] if len(sys.argv) > 1 else './README.md'
s = open(p, encoding='utf-8').read()
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:120])
    s = s.replace(old, new)

rep("""**Arriba**, el ícono y el nombre, con la versión, «Aa» y el botón de **Tu cuenta** a la derecha; luego el buscador, y debajo, **Lectura | Estudio**.""",
    """**Arriba**, solo el ícono y el nombre; luego el buscador, y debajo, **Lectura | Estudio**.""")
rep("""**Abajo**, siempre a la mano: **Biblia** (si ya estás en ella, sube al principio), **Notas y marcadores**, **Mis estudios** y **Memorizar** (con cuántos versículos hay para repasar hoy). En el teléfono, cada sección ocupa toda la pantalla, con la misma barra abajo para pasar a otra; en la computadora, se abre como ventana.""",
    """**Abajo**, siempre a la mano: **Biblia** (si ya estás en ella, sube al principio), **Notas y marcadores**, **Mis estudios**, **Memorizar** (con cuántos versículos hay para repasar hoy) y, a la derecha, el **engrane** de la configuración (ver «Configuración»), con tu foto o tu inicial encima, en su orilla de arriba a la derecha (sin la sesión iniciada, una silueta). En el teléfono, cada sección ocupa toda la pantalla, con la misma barra abajo para pasar a otra; en la computadora, se abre como ventana. Al leer, esta barra y la de arriba se esconden al bajar y vuelven al subir (ver «La barra de arriba»).

### Configuración

El engrane, abajo a la derecha, abre la configuración:

- **Tu cuenta:** iniciar sesión con Google, o tu nombre, sincronizar y cerrar sesión (ver «Tu cuenta»).
- **Texto:** el **tamaño de letra** (pequeña, normal, grande o muy grande), la **versión de la Biblia** (la Reina-Valera 1909, la Biblia en Español Sencillo o las dos) y **Palabras de Dios en rojo**.
- **Apariencia:** **Sistema** (claro u oscuro, según el teléfono o la computadora), **Claro** u **Oscuro**.

Cada cambio se ve en ese momento. El tamaño de letra y el tema son de cada dispositivo; la versión y el rojo también viajan con tu cuenta. La versión sigue también en el menú ⋮.""")
rep("""Desde ahí también se cambian el modo, la versión, «Aa», el orden y los filtros.""", """Desde ahí también se cambian el modo, el orden y los filtros.""")
rep("""Un enlace a un pasaje abre ese pasaje, en el modo que elegiste la última vez (si nunca lo elegiste, en Lectura).""",
    """Un enlace a un pasaje abre ese pasaje, en el modo que elegiste la última vez (si nunca lo elegiste, en Lectura), o en el que diga el enlace (ver «Enlaces»).""")
rep("""Arriba, junto al botón de la versión y a «Aa», se elige cómo se ven los pasajes, y cada dispositivo recuerda la elección:""",
    """Arriba, debajo del buscador, se elige cómo se ven los pasajes, y cada dispositivo recuerda la elección:""")
rep("""con solo el título arriba (la versión se ve en su botón).""", """con solo el título arriba (la versión se elige en la configuración).""")
rep("""y el menú ⋮, que también incluye el **tamaño de letra y la versión**.""",
    """y el menú ⋮, que también incluye la **versión**. **Al bajar, esta barra y la de abajo se esconden** para dejar más lugar al texto; al subir un poco, vuelven (también arriba del todo y al final de la página). Solo cuando eres tú quien mueve la página (con el dedo, la rueda del ratón o el teclado): ir a otro versículo o capítulo, o la voz, no las esconden; con un menú o el buscador abiertos tampoco. Mientras se escucha, los controles de la voz bajan hasta abajo.""")
rep("""Con un menú abierto (⋮, «Aa», la versión, la velocidad y la voz de la lectura en voz alta, o el de mantener presionada una flecha)""",
    """Con un menú abierto (⋮, la velocidad y la voz de la lectura en voz alta, o el de mantener presionada una flecha)""")
rep("""Se apaga y se vuelve a prender en «Aa», con **Palabras de Dios en rojo**, y cada dispositivo lo recuerda.""",
    """Se apaga y se vuelve a prender en la configuración (el engrane de abajo), con **Palabras de Dios en rojo**, y se recuerda.""")
rep("""- Se busca en la versión elegida en su botón (con «Las dos», en la Reina-Valera 1909).""", """- Se busca en la versión elegida en la configuración (con «Las dos», en la Reina-Valera 1909).""")
rep("""- **Versión (el botón que dice «RV1909», «BES» o «Las dos», junto a «Aa»):** la Reina-Valera 1909, la Biblia en Español Sencillo (BES) o las dos (el versículo que estudias se ve en ambas y lo demás en la RV1909). El botón siempre muestra la versión que se está usando. Con la BES,""",
    """- **Versión (en la configuración y en el menú ⋮):** la Reina-Valera 1909, la Biblia en Español Sencillo (BES) o las dos (el versículo que estudias se ve en ambas y lo demás en la RV1909). Con la BES,""")
rep("""- **Aa:** el tamaño de letra (pequeña, normal, grande o muy grande; cada dispositivo lo recuerda) y **Palabras de Dios en rojo**.\n""",
    """- **Tamaño de letra y palabras en rojo:** en la configuración (ver «Configuración»).\n""")
rep("""Después, la versión (lo mismo que su botón) y, al final, «Reportar un error». El tamaño de letra y las palabras de Dios en rojo están en «Aa», y tus listas, abajo""",
    """Después, la versión (lo mismo que en la configuración) y, al final, «Reportar un error». El tamaño de letra, las palabras de Dios en rojo y el tema están en la configuración (el engrane de abajo), y tus listas, abajo""")
rep("""Nunca baja de la letra que se lee en la página (la que se elige con «Aa»):""", """Nunca baja de la letra que se lee en la página (la del tamaño elegido en la configuración):""")
rep("""  - **Editar el texto del pasaje:** para aprenderlo con el texto de otra versión.""",
    """  - **Grupo** y **Nota:** el grupo al que pertenece (escribe uno nuevo o elige uno que ya tienes; vacío, sin grupo) y una nota corta para saber de quién o de qué es («Menores, de 10 a 15 años», «Jóvenes», «Adultos»). La nota se ve en la lista, arriba en esta ventana y, al empezar a practicar, unos segundos arriba. Si el versículo no estaba en tu lista, al ponerle grupo o nota se agrega.
  - **Editar el texto del pasaje:** para aprenderlo con el texto de otra versión.""")
rep("""- **Mis versículos de memoria** (abajo, en «Memorizar», con cuántos hay para hoy): primero los que tocan hoy y luego los demás, cada uno con el principio de su texto, su versión y su repaso siguiente. **Repasar los de hoy** los abre uno tras otro (cada uno empieza en «Leer»). Ahí mismo se agregan escribiendo la cita, también de varios versículos seguidos (`Salmos 23:1-3; Juan 14:1-3`) y se quitan con × (primero pregunta «¿Quitar … de tu lista?», y «Deshacer» los vuelve a poner).""",
    """- **Mis versículos de memoria** (abajo, en «Memorizar», con cuántos hay para hoy): primero los grupos y luego los que no tienen grupo («Sin grupo»: primero los que tocan hoy y luego los demás), cada uno con su nota, el principio de su texto, su versión y su repaso siguiente. **Repasar los de hoy** los abre uno tras otro (cada uno empieza en «Leer»). Ahí mismo se agregan escribiendo la cita, también de varios versículos seguidos (`Salmos 23:1-3; Juan 14:1-3`), con su nota después de «=» si quieres (`Romanos 8:28 = Para todos`), y se quitan con × (primero pregunta «¿Quitar … de tu lista?», y «Deshacer» los vuelve a poner).
- **Grupos:** listas de versículos de memoria; por ejemplo, los de la semana de Escuela Sabática para cada departamento. **Nuevo grupo** pide su nombre y sus pasajes, cada uno con su nota (`Juan 3:16 = Menores; Salmos 23:1-3 = Jóvenes; Isaías 41:10 = Adultos`, o uno por renglón). En la lista, cada grupo dice cuántos versículos tiene y cuántos tocan hoy; el más nuevo va arriba, y sus versículos, un poco a la derecha, en el orden en que se agregaron. Tocar el grupo lo cierra o lo abre (cada dispositivo lo recuerda); **+** agrega pasajes al grupo, y su **⋮** tiene **Practicar** (todos, uno tras otro), **Compartir**, **Cambiar el nombre**, **Desagrupar** (los versículos se quedan, sin grupo) y **Borrar** (el grupo y sus versículos; primero pregunta, y «Deshacer» los vuelve a poner). Un versículo está en un solo grupo: si ya lo tenías, pasa al grupo con su avance.
- **Compartir un grupo** manda su nombre, cada cita con su nota y su texto, y un enlace que lleva el grupo (con la sesión iniciada, uno corto: `#m=…`). Quien lo abre ve qué trae y, si acepta, lo recibe en sus versículos de memoria, con el mismo grupo y las mismas notas.""")
rep("""- **Compartir** (abajo a la derecha en la práctica, y junto a cada uno en la lista): manda la cita,""", """- **Compartir un versículo** (abajo a la derecha en la práctica, y junto a cada uno en la lista): manda la cita,""")
rep("""Arriba, junto a «Aa», el botón de la cuenta (una persona; con la sesión iniciada, tu foto o tu inicial) abre **Tu cuenta**.""",
    """La cuenta está en la configuración (el engrane, abajo a la derecha; encima, tu foto o tu inicial, o una silueta sin la sesión iniciada). Al abrir la app sin la sesión iniciada, una ventana pequeña pide solo eso: **Inicia sesión**.""")
rep("""Al abrir la app sin la sesión iniciada, se pide (**Ahora no** o la x lo dejan para la próxima vez que la abras; si la abre un enlace a un estudio o a un versículo de memoria, se pide al cerrarlo).""",
    """**Ahora no** o la x lo dejan para la próxima vez que la abras; si la abre un enlace a un estudio, a un versículo de memoria o un enlace que agrega, se pide al cerrarlo.""")
rep("""- Sin conexión todo sigue igual; lo pendiente se sube cuando vuelve. Mientras sincroniza, el botón lleva un punto; si algo falla, el punto cambia de color y «Tu cuenta» dice por qué.""",
    """- Sin conexión todo sigue igual; lo pendiente se sube cuando vuelve. Mientras sincroniza, tu foto o tu inicial (sobre el engrane) lleva un anillo verde; si algo falla, el anillo es naranja y «Tu cuenta» dice por qué.""")
rep("""- **Enlaces cortos:** con la sesión iniciada, al compartir un versículo de memoria o un estudio, el enlace es corto""",
    """- **Enlaces cortos:** con la sesión iniciada, al compartir un versículo de memoria, un grupo o un estudio, el enlace es corto""")
rep("""### Reportar un error
""", """### Enlaces

- **Un pasaje o varios:** `…/#juan-3`, `…/#juan-3:16-18`, `…/#juan-1:1-5,hechos-5:14` (separados con comas). Con **`/lectura`** o **`/estudio`** al final, se abre en ese modo sin cambiar el que elegiste: `…/#salmos-23/lectura`, `…/#juan-3:16,romanos-5:8/estudio`. Los que compartes desde la app lo llevan.
- **Enlaces que agregan,** para escribirlos a mano (por ejemplo, en la guía de estudio de la semana):
  - `…/#agregar-estudio/La-salvación/juan-3:16=El-amor-de-Dios,romanos-5:8,efesios-2:8-9` agrega a «Mis estudios» el estudio «La salvación», con esos pasajes en ese orden y, después de «=», la nota de cada uno.
  - `…/#agregar-memorizar/Escuela-Sabática/juan-3:16=Menores,salmos-23:1-3=Jóvenes` agrega esos versículos de memoria al grupo «Escuela Sabática», cada uno con su nota (sin grupo: `…/#agregar-memorizar/juan-3:16`).
  - Los pasajes se escriben como en los demás enlaces (`libro-capítulo:versículos`, con los libros sin acentos o con ellos: `1-corintios-13:4-7`, `génesis-1:1`) y se separan con comas. En el título, el grupo y las notas, `-` y `+` son espacios.
  - **Seguridad:** antes de agregar, la app siempre muestra lo que trae el enlace (el título o el grupo, los pasajes y sus notas, y lo que no entendió) y pregunta (**Agregar** o **Cancelar**). Solo agrega: no borra nada (un versículo de memoria que ya tenías conserva su avance y su nota, y pasa al grupo del enlace). Todo va como texto simple, con límites (de largo del enlace, hasta 60 pasajes en un estudio y 40 versículos de memoria, de hasta 12 versículos cada uno), y el enlace se quita de la dirección al abrirlo: al recargar, no vuelve a preguntar. El mismo estudio no se repite.

### Reportar un error
""")
rep("""El tamaño de letra y la voz son de cada dispositivo.""", """El tamaño de letra, el tema y la voz son de cada dispositivo.""")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
