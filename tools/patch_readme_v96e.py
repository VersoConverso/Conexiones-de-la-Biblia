import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
old = '**Pasaje(s)**, una pantalla para agregar pasajes (escribe un pasaje, con la misma forma que en la búsqueda de Biblia; o palabras del versículo, y se muestran los que las tienen para elegir; o toca el libro abierto dentro del cuadro para elegirlo)'
assert s.count(old) == 1
s = s.replace(old, '**Pasaje(s)**, una pantalla para agregar pasajes (escribe un pasaje, con la misma forma que en la búsqueda de Biblia, y toca la **lupa** dentro del cuadro, a la derecha, o Intro: se agrega; o toca el libro abierto dentro del cuadro, a la izquierda, para elegirlo; o escribe palabras del versículo y se muestran los que las tienen, cada uno con una **casilla**: marca los que quieras, tocando la casilla o la fila, y toca **Agregar (N)**, abajo; los que ya están en tu lista salen marcados con «Ya está». En el teléfono, si el nombre del libro no cabe junto al texto, va abreviado: «Deut 12:25»)')
open(p, 'w', encoding='utf-8').write(s); print('ok')
