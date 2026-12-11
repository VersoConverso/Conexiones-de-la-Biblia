"""README de la v113 (partes 11 y 6). Uso: python3 patch_readme_v113.py README.md"""
import sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: sys.exit(f'ERROR: se esperaban {n} y hay {c}: {old[:90]!r}')
    s = s.replace(old, new)

rep("en Lectura, a su derecha, el menú **⋮** del pasaje. Debajo, **Lectura** y **Estudio**, dos palabras (la elegida, subrayada). En Estudio, el título del pasaje que se ve (`Juan 3 ⌄`) abre la lista de los libros para ir a otro; en Lectura, lo hace el capítulo de la franja de abajo.",
    "en Lectura, a su derecha, el menú **⋮** del pasaje. En Estudio, debajo, **Ordenar por** y **Filtros** (solo cuando hay conexiones o resultados que ordenar). El título del pasaje (`Juan 3 ⌄`, en Estudio) o el capítulo de la franja de abajo abren la lista de los libros para ir a otro.\n\n"
    "**Cambiar entre Lectura y Estudio**, siempre en el mismo pasaje y en el versículo que se ve:\n"
    "- el ícono junto al capítulo, en la franja de abajo: en Lectura, **tres puntos unidos** (pasa a Estudio); en Estudio, un **libro abierto** (pasa a Lectura);\n"
    "- **tocar otra vez Biblia** en la barra de abajo;\n"
    "- **pellizcar** el texto: juntar los dedos pasa a Estudio y separarlos, a Lectura, en el versículo que queda entre los dedos (por eso, en el texto, dos dedos ya no acercan la página: el tamaño de la letra está en la configuración);\n"
    "- en la hoja de un versículo: en Lectura, **Conexiones** abre Estudio en ese versículo, con sus conexiones desplegadas; en Estudio, **Ver en el capítulo** abre Lectura en ese versículo. El versículo parpadea un momento para ubicarlo.")
rep("- **Lectura:** el texto de corrido, como en una Biblia impresa, sin título ni botones encima (la versión se elige en la configuración o en el ⋮). El capítulo que lees va en una franja encima de la barra de abajo (`Juan 1 ⌄`; cambia al pasar a otro capítulo dentro del pasaje): tócalo para elegir otro libro, capítulo o versículo.",
    "- **Lectura:** el texto de corrido, como en una Biblia impresa, sin título ni botones encima (la versión se elige en la configuración o en el ⋮), con **subtítulos** que dicen de qué trata cada sección («La creación», «El buen samaritano»; ver «Fuentes y licencias»). El capítulo que lees va en una franja encima de la barra de abajo (`Juan 1 ⌄`; cambia al pasar a otro capítulo dentro del pasaje; también está en Estudio, con el versículo que estudias): tócalo para elegir otro libro, capítulo o versículo; a su lado, el ícono para pasar al otro modo.")
rep("- Al tocar un resultado se abre su hoja: **Ver sus conexiones** estudia ese versículo con sus referencias, y «←» regresa a la búsqueda.",
    "- Al tocar un resultado se abre su hoja: en Lectura, **Conexiones** estudia ese versículo con sus referencias; en Estudio, **Ver en el capítulo** lo abre en Lectura dentro de su capítulo y **Ver las …** muestra sus conexiones; «←» regresa a la búsqueda.")
rep("- **Tocar** una referencia abre su hoja, con su texto; **Ver sus conexiones** la abre como nuevo pasaje de estudio,",
    "- **Tocar** una referencia abre su hoja, con su texto; **Ver las …** (junto a sus conexiones más votadas) la abre como nuevo pasaje de estudio y **Ver en el capítulo**, en Lectura dentro de su capítulo;")
rep("- **Ver sus conexiones** estudia ese versículo con sus referencias. No aparece si ya están a la vista: en el versículo que estudias solo, o si sus conexiones están desplegadas en los resultados.\n- **Leer capítulo** lo abre en Lectura, dentro de su capítulo y marcado;",
    "- El botón grande cambia de modo en ese versículo: en Lectura, **Conexiones** (Estudio del mismo pasaje, en ese versículo y con sus conexiones desplegadas; si el versículo no es del pasaje, como en una búsqueda o una conexión, estudia ese versículo solo); en Estudio, **Ver en el capítulo** (Lectura, dentro de su capítulo y marcado).\n- En Lectura, **Leer capítulo** lo abre dentro de su capítulo completo y marcado, si lo que lees es otra cosa (en Estudio no hace falta: lo hace el botón grande);")
rep("- **Tipografía:**",
    "- **Subtítulos de sección (modo Lectura):** [Berean Standard Bible](https://bereanbible.com) (BSB), dedicada al dominio público, tomados de los archivos USFM de [usfm-bible/examples.bsb](https://github.com/usfm-bible/examples.bsb) (copia del texto del 26 de agosto de 2024). Son 3 095 (`\\s1` y `\\s2`), traducidos al español para esta página; cada uno va antes del versículo donde empieza su sección en la numeración de la King James que usa la página. Están dentro de `index.html` (`RD_SUBT`).\n- **Tipografía:**")
open(F, 'w', encoding='utf-8').write(s)
print('ok README v113')
