"""v119: versión, fecha y novedades."""
import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(p, encoding='utf-8').read()
a = s.index("  version: 118, fecha"); b = s.index("  ]\n};", a)
s = s[:a] + """  version: 119, fecha: '12 de diciembre de 2026',         /* sube de uno en uno con cada versión publicada */
  consejos: [   /* solo lo nuevo de esta versión; como máximo 5 puntos (quita los de la anterior) */
    ['Libro, capítulo y versículo:', ' la pantalla de los libros es igual en todas partes, con el reloj de recientes junto al ⋮ y la lupa a la derecha del buscador.'],
    ['Elegir es usar:', ' al tocar el versículo, se usa en el momento. En Memorizar → Agregar pasajes entra directo a «Agregados», y en un estudio se agrega.'],
    ['Agregados:', ' desliza un pasaje a la izquierda para quitarlo (con «Deshacer»).'],
    ['Botones con cesto:', ' el primer toque pregunta en el mismo botón («¿Quitar?») y el segundo lo hace.'],
    ['Texto propio:', ' al memorizar con tu propio texto, «Editar el texto» debajo de Versión lo vuelve a abrir.'],
""" + s[b:]
open(p, 'w', encoding='utf-8').write(s)
print('ok versión')
