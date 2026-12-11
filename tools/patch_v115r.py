"""v115 (revisión): texto del punto «Subtítulos»; el cuadro «Versión nueva» nunca muestra más de cinco puntos, aunque la lista traiga más."""
import sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: sys.exit(f'ERROR: se esperaba {n} y hay {c}: {old[:70]!r}')
    s = s.replace(old, new)
rep("of NOVEDADES.consejos) {", "of NOVEDADES.consejos.slice(0, 5)) {")
rep("ol.append(li); }   /* alt: donde no hay voces */", "ol.append(li); }   /* alt: donde no hay voces; nunca más de cinco puntos */")
# el texto de Lectura ya es serif: el punto no debe decir que la serif los distingue
rep("' en Lectura, son más grandes, en cursiva y con letra serif, para que se distingan del texto.'",
    "' en Lectura, son más grandes y van en cursiva, con la misma letra serif del texto.'")
open(F, 'w', encoding='utf-8').write(s); print('ok v115r')
