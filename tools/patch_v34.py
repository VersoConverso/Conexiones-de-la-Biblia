"""v34: datos rehechos sin perder versículos de los rangos al unir conexiones inversas (p. ej., Daniel 7:25 → Apocalipsis 11:3);
cifras de «Fuentes y método» al día; el service worker cambia de versión para que los teléfonos bajen los datos nuevos."""
SRC, OUT = '../index.v33_published.html', '../build/index.html'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:80]); s = s.replace(old, new)
rep("<li>Se unieron 40,023 conexiones repetidas en sentido inverso (A→B y B→A), conservando la de más votos. La página las lee en ambos sentidos y no indica cuál texto cita al otro.</li>",
    "<li>Se unieron 40,023 conexiones repetidas en sentido inverso (A→B y B→A), conservando la de más votos. Si la otra abarcaba más versículos, los que faltaban se conservaron como conexiones aparte, con sus propios votos: por ejemplo, de «Daniel 7:25 → Apocalipsis 11:2-3» queda también Daniel 7:25 con Apocalipsis 11:3. La página las lee en ambos sentidos y no indica cuál texto cita al otro.</li>")
rep("<li>Quedaron 288,507 conexiones entre capítulos distintos y 12,054 dentro de un mismo capítulo (de 15,078 filas se quitaron 2,958 repetidas en sentido inverso y 66 cuyo rango incluye al propio versículo).</li>",
    "<li>Quedaron 294,849 conexiones entre capítulos distintos y 12,349 dentro de un mismo capítulo (de 15,078 filas se unieron 2,958 repetidas en sentido inverso y se quitaron 66 cuyo rango incluye al propio versículo).</li>")
rep("En el segundo, los dos textos coinciden casi palabra por palabra. 258 conexiones.", "En el segundo, los dos textos coinciden casi palabra por palabra. 260 conexiones.")
rep("3,860 conexiones entre capítulos y 995 dentro de un mismo capítulo.", "3,954 conexiones entre capítulos y 1,009 dentro de un mismo capítulo.")
rep("el cálculo no lo distingue. 32,536 y 3,893.", "el cálculo no lo distingue. 33,679 y 3,988.")
rep("<b>Temática</b>: el resto (251,853 y 7,166).", "<b>Temática</b>: el resto (256,956 y 7,352).")
open(OUT, 'w', encoding='utf-8').write(s)
w = open('../build/sw.js', encoding='utf-8').read()
assert w.count("const VERSION = 'v1';") == 1
open('../build/sw.js', 'w', encoding='utf-8').write(w.replace("const VERSION = 'v1';", "const VERSION = 'v2';"))
print('ok', len(s.encode('utf-8')))
