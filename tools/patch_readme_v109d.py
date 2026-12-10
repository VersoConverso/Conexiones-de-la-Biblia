import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)
rep("salen versículos de antes y de después (del mismo libro)", "sale un versículo de antes y uno de después (del mismo libro)")
rep("Ver más**, arriba y abajo, suma cuatro versículos más;", "Ver más**, arriba y abajo, suma tres versículos más;")
rep("(en 4 renglones; si es más largo, debajo sale **Ver completo**, que lo muestra todo, y luego **Ver menos**), y su nota (toca la nota o la descripción para cambiarla).",
    "(en 4 renglones; si es más largo, debajo sale **Ver completo**, que lo muestra todo, y luego **Ver menos**; tocar el texto hace lo mismo), y su nota (toca la nota o la descripción para cambiarla; toca un título y se abre Editar, con el cursor en ese título).")
rep("A los 3 segundos sin tocarlos, la x, el consejo y los botones se desvanecen", "A los 12 segundos sin tocarlos, la x, el consejo y los botones se desvanecen")
rep("Si los vuelves a mostrar tocando la pantalla (o la rayita, o con Tab), ya no se esconden solos: desde ahí todo es a mano, hasta que cierres la pantalla.",
    "Si los vuelves a mostrar tocando la pantalla (o la rayita, o con Tab), desde ahí se esconden a los 30 segundos, hasta que cierres la pantalla.")
rep("unos segundos arriba.", "unos segundos arriba, centrada y sin tapar la x.")
rep("## Instalar como app\n", "## En el teléfono\n\nEn pantallas de teléfono (hasta 640 px de ancho), la Biblia va de orilla a orilla, sin recuadro ni márgenes de más, y las secciones de abajo y un estudio abierto ocupan toda la pantalla, en vez de verse como ventanas. En tablet y computadora se ven como antes.\n\n## Instalar como app\n")
open(p, 'w', encoding='utf-8').write(s); print('OK')
