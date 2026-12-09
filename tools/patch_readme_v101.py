import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'README.md'
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido: ' + a[:60])
    s = s.replace(a, b)
rep("**Al bajar, esta barra y la de abajo se esconden** para dejar más lugar al texto; al subir un poco, vuelven (también arriba del todo y al final de la página).",
    "**Al bajar, esta barra y la de abajo se esconden** para dejar más lugar al texto; al subir un poco, vuelven (también arriba del todo y al final de la página). Mientras están escondidas, la página pasa a pantalla completa y se oculta también la barra del teléfono (la hora y la batería), donde el navegador lo permite (si el navegador pide un toque, al primer toque); al volver las barras, sale. Si sales tú (con «atrás», el gesto del sistema o Esc), no se vuelve a pedir hasta la siguiente vez que se escondan.")
rep("- **Sin distracciones:** no usa la pantalla completa del navegador, que siempre muestra un aviso para salir. A los 3 segundos",
    "- **Sin distracciones:** al abrirse, pasa a pantalla completa y oculta también la barra del teléfono (la hora y la batería), donde el navegador lo permite (en el iPhone y dentro de otra página, no: se ve igual que antes). El navegador muestra un momento su aviso para salir. Se mantiene al pasar de nivel y en la configuración, y sale al cerrar la práctica; si sales tú de la pantalla completa, la práctica sigue abierta. A los 3 segundos")
open(p, 'w', encoding='utf-8').write(s)
print('README OK')
