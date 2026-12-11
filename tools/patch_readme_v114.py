"""v114: README — la hoja del versículo."""
import sys
F = sys.argv[1]; s = open(F, encoding='utf-8').read()
a = s.index('- Los colores, **Escribir una nota**'); b = s.index('\n', a)
new = ('- Debajo del texto, los **colores** (sin recuadro; para quitar el que tiene, toca otra vez ese color) y, en una sola fila sin recuadros, **Nota** (Escribir o Editar la nota, según tenga), **Estudio** (Agregar a un estudio), **Memorizar** (la medalla), **Compartir** y **Más** (ver «Notas y marcadores», «Estudios» y «Memorizar»). **Más** despliega debajo **Leer capítulo**, **Escuchar**, **Copiar** y **Proyectar**, los que haya. Mantener presionado **Compartir** copia solo el enlace. Al elegir un color, el texto de la hoja se tiñe para ver cómo queda. En una cita de varios versículos, el color se pone en todos.')
s = s[:a] + new + s[b:]
a = s.index('- Sus tres conexiones más votadas'); b = s.index('\n', a)
new = ('- **CONEXIONES** con su cantidad es un renglón (toca para abrir Estudio en ese versículo; en Estudio, el renglón dice **VER EN EL CAPÍTULO**). Debajo, sus tres conexiones más votadas: al tocar una, se abre la suya en la misma hoja, y ‹ regresa a la anterior. Abajo, **GRIEGO** (o **HEBREO**) con sus palabras en una sola línea que se desliza a un lado (tócalas para ver su ficha); si ya están abiertas en la página, no se repiten. Esos títulos van en mayúsculas, chicos y grises, como «PASAJES» en Grupo de pasajes.')
s = s[:a] + new + s[b:]
a = s.index('o toca ⊘)'); s = s.replace('o toca ⊘)', ')', 1).replace('(para quitarlo, tócalo otra vez )', '(para quitarlo, tócalo otra vez)')
for old, new in [("- El botón grande cambia de modo en ese versículo:", "- El renglón de abajo cambia de modo en ese versículo:"),
  ("(en Estudio no hace falta: lo hace el botón grande)", "(en Estudio no hace falta: lo hace el renglón «Ver en el capítulo»)"),
  ("- En Lectura, **Leer capítulo** lo abre", "- En **Más**, en Lectura, **Leer capítulo** lo abre")]:
    if s.count(old) != 1: sys.exit('ERROR ' + old)
    s = s.replace(old, new)
open(F, 'w', encoding='utf-8').write(s); print('ok README v114')
