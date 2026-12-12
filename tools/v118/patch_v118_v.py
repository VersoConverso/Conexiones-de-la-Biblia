"""v118: versión, fecha y novedades."""
import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(p, encoding='utf-8').read()
a = s.index("  version: 117, fecha"); b = s.index("  ]\n};", a)
s = s[:a] + """  version: 118, fecha: '12 de diciembre de 2026',         /* sube de uno en uno con cada versión publicada */
  consejos: [   /* solo lo nuevo de esta versión; como máximo 5 puntos (quita los de la anterior) */
    ['Barra de arriba fija:', ' en Lectura y en Estudio, la barra con la cita está siempre arriba en lugar del buscador y no tapa el subtítulo. Tócala para buscar.'],
    ['Filtros:', ' el embudo de la barra (con el número de filtros activos) abre una hoja desde abajo: orden, votos, relación y libros, con los resultados al momento.'],
    ['Filtros activos:', ' se ven en chips debajo de la barra; la × de cada uno lo quita.'],
    ['Un versículo en Estudio:', ' pestañas Conexiones, Griego y Mis notas debajo del texto. Desliza tu nota a la izquierda para borrarla (con «Deshacer»).'],
    ['Griego y hebreo:', ' sin recuadros. Toca una palabra para ver su significado; mantenla pulsada para ver dónde aparece.'],
""" + s[b:]
open(p, 'w', encoding='utf-8').write(s)
print('ok')
