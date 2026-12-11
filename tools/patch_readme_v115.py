"""v115: README — subtítulos en cursiva y serif; cuadro «Versión nueva» con cinco puntos como máximo."""
import sys
F = sys.argv[1]; s = open(F, encoding='utf-8').read()
def rep(old, new):
    global s
    if s.count(old) != 1: sys.exit('ERROR ' + old[:80])
    s = s.replace(old, new)
rep('con **subtítulos** que dicen de qué trata cada sección', 'con **subtítulos** en cursiva y letra serif que dicen de qué trata cada sección')
rep('la página lo avisa con su número y tres consejos.', 'la página lo avisa con su número y lo nuevo de esa versión, en cinco puntos como máximo.')
rep('y se ponen la fecha y los consejos.', 'y se ponen la fecha y los puntos nuevos (solo lo de esa versión; se quitan los de la anterior).')
open(F, 'w', encoding='utf-8').write(s); print('ok README v115')
