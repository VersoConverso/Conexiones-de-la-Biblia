"""v113: versión, fecha y consejos de las novedades."""
import sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
OLD = "  version: 112, fecha: '10 de diciembre de 2026',         /* sube de uno en uno con cada versión publicada */\n  consejos: [\n"
NEW = OLD.replace("version: 112, fecha: '10 de diciembre de 2026',", "version: 113, fecha: '11 de diciembre de 2026',") + (
    "    ['Lectura y Estudio:', ' cambia de uno a otro con el ícono junto al capítulo, abajo, o pellizcando el texto (junta los dedos para Estudio; sepáralos para Lectura). Te quedas en el mismo versículo.'],\n"
    "    ['Subtítulos:', ' en Lectura, cada sección tiene su título, como «La creación» o «El buen samaritano».'],\n"
    "    ['Libros:', ' ahora en cuadrícula, con abreviaturas y un color por sección. Arriba escribe un libro o un pasaje; el reloj, a la derecha, abre las búsquedas recientes.'],\n"
    "    ['Medalla:', ' los botones de Memorizar llevan la medalla de la barra de abajo.'],\n")
c = s.count(OLD)
if c != 1: sys.exit(f'ERROR: se esperaba 1 y hay {c}')
s = s.replace(OLD, NEW)
open(F, 'w', encoding='utf-8').write(s)
print('ok versión 113')
