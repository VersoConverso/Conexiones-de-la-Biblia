"""v86 (parte 1): «Tus ajustes» -> «Mis ajustes» (también el título de la sección) y «Ej.» en las sugerencias de los cuadros de texto."""
import sys, re
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)
rep('<span>Tus ajustes</span>', '<span>Mis ajustes</span>')
rep('<h2 id="acTitle" tabindex="-1">Configuración</h2>', '<h2 id="acTitle" tabindex="-1">Mis ajustes</h2>')
# sugerencias de los cuadros de texto: solo los atributos placeholder
def ph(m):
    t = m.group(1)
    t = t.replace('Por ejemplo:', 'Ej.:').replace('Por ejemplo,', 'Ej.,').replace('Por ejemplo ', 'Ej. ')
    t = t.replace('por ejemplo', 'ej.').replace('Ejemplo', 'Ej.').replace('ejemplo', 'ej.')
    return 'placeholder="' + t + '"'
s, n = re.subn(r'placeholder="([^"]*)"', ph, s)
print('placeholders revisados:', n)
open(out, 'w', encoding='utf-8').write(s)
print('ok', len(s))
