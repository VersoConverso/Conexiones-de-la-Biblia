"""v99 (sin subir la versión): sin el texto de ayuda debajo del cuadro de «Agregar pasaje(s)»."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
old = """    <p class="mzg-hint">Escribe un pasaje y toca la lupa para agregarlo (varios, separados con punto y coma), o palabras que recuerdes del versículo: te muestro los que las tienen para que marques los que quieras.</p>
"""
assert s.count(old) == 1; s = s.replace(old, "")
open(out, 'w', encoding='utf-8').write(s); print('ok')
