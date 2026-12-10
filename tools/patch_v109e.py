import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)
# novedades del lote
rep("""    ['Repasos de la semana:',""", """    ['En el teléfono:', ' la Biblia va de orilla a orilla, sin recuadro, y un estudio abierto ocupa toda la pantalla. En tablet y computadora, todo sigue igual.'],
    ['Estudio:', ' toca el texto de un pasaje largo para verlo completo, y otra vez para ver menos; toca un título para editarlo. «Contexto» empieza con un versículo antes y uno después, y «Ver más» suma tres.'],
    ['Memorizar:', ' la nota sale centrada arriba, sin tapar la ×. Los controles se esconden a los 12 segundos; si los vuelves a mostrar, a los 30.'],
    ['Repasos de la semana:',""")
open(p, 'w', encoding='utf-8').write(s); print('OK')
