import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'README.md'
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:60]))
    s = s.replace(a, b)
rep("Debajo del versículo, a la derecha, van la cita y la versión («Juan 3:16 · RV1909»), a la mitad",
    "Debajo del versículo, a la derecha, va la cita («Juan 3:16»), sin la versión, a la mitad")
rep("**Ver los pasajes** los abre todos juntos (en Lectura, de corrido).", "**Ver los pasajes**, en el menú ⋮ del estudio, los abre todos juntos (en Lectura, de corrido).")
rep("⋮** tiene **Compartir**, **Proyectar** (el título", "⋮** tiene **Ver los pasajes**, **Compartir**, **Proyectar** (el título")
open(p, 'w', encoding='utf-8').write(s)
print('README OK')
