# v119 revisión: detalles encontrados al revisar antes de publicar
import sys
P = sys.argv[1]
s = open(P, encoding='utf-8').read()
def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('NO (%d): %s' % (c, a[:90]))
    s = s.replace(a, b)
# el cesto rojo al deslizar recibe el foco por código: sin el contorno azul (no se llega a él con Tab)
R(""".mzl-sw:not(.sw-on) > .mzl-del { visibility: hidden; }""",
""".mzl-sw:not(.sw-on) > .mzl-del { visibility: hidden; }
.mzl-del:focus { outline: none; }   /* recibe el foco al deslizar; sin contorno (no se llega con Tab) */""")
# recientes para Agregar pasajes: citas y palabras, pero no números Strong (ahí no se buscan)
R("""recentList().filter((t) => !pk.pick || (pk.pick.fill && pk.pick.words) || pkIsPas(t));""",
"""recentList().filter((t) => !pk.pick || pkIsPas(t) || (pk.pick.fill && pk.pick.words && !wordQuery(t)));""")
# al abrir la ventana de Memorizar, «Quitar de Memorizar» vuelve a su cesto si se había quedado preguntando
R("""$('mzDelQ').hidden = true; $('mzDel').parentNode.hidden = false;
  stDlgShow(d);""",
"""$('mzDelQ').hidden = true; $('mzDel').parentNode.hidden = false; if (TS.b === $('mzDel')) trashReset();
  stDlgShow(d);""")
open(P, 'w', encoding='utf-8').write(s)
# README: espacio de más antes del punto y coma
P2 = sys.argv[2] if len(sys.argv) > 2 else None
if P2:
    r = open(P2, encoding='utf-8').read()
    a = "«Guardado» un momento) ; para quitar uno"
    if r.count(a) != 1: sys.exit('README NO: ' + a)
    r = r.replace(a, "«Guardado» un momento); para quitar uno")
    open(P2, 'w', encoding='utf-8').write(r)
print('ok revisión')
