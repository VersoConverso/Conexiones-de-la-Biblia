#!/usr/bin/env python3
# v15: los botones de «Orden» (Por votos · Orden bíblico · Relación) del mismo ancho y llenando toda la barra.
SRC = '../index.v14_published.html'
DST = '../build/index.html'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (n, count, old[:110]); s = s.replace(old, new)
# rejilla de columnas iguales: en el celular la barra ocupa todo el ancho y se reparte en tercios;
# en la computadora cada botón mide lo que el más largo. nowrap: ninguna opción se parte en dos renglones.
rep(".segbtns { display: inline-flex; border: 1px solid var(--axis); border-radius: 8px; overflow: hidden; }",
    ".segbtns { display: inline-grid; grid-auto-flow: column; grid-auto-columns: 1fr; border: 1px solid var(--axis); border-radius: 8px; overflow: hidden; }")
rep(".segbtns label { height: 32px; display: grid; place-items: center; padding: 0 13px; cursor: pointer; font-size: 13px; background: var(--surface); }",
    ".segbtns label { height: 32px; display: grid; place-items: center; padding: 0 13px; cursor: pointer; font-size: 13px; white-space: nowrap; background: var(--surface); }")
rep("""  .toolbar .segbtns { display: flex; flex-wrap: wrap; }
  .toolbar .segbtns label { flex: 1 1 auto; height: 36px; padding: 0 8px; }""",
    """  .segbtns label { height: 36px; padding: 0 6px; }""")
open(DST, 'w', encoding='utf-8').write(s)
print('ok', len(s))
