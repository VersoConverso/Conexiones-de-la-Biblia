import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)
rep("Para aprender versículos de memoria (los de la Escuela Sabática, los del club o los tuyos), con repasos cada vez más espaciados.\n",
    "Para aprender versículos de memoria (los de la Escuela Sabática, los del club o los tuyos), con repasos cada vez más espaciados.\n\n**Por semanas (de domingo a sábado):** lo que agregas se repasa cada día hasta el sábado de esa semana (si lo agregas el martes, de martes a sábado). En esa semana sube como mucho a «En repaso». Desde el domingo siguiente sigue la secuencia de siempre, desde donde se quedó: cada vez que lo dices bien, el repaso siguiente se aleja (si lo practicaste toda la semana, a los 4 días, luego 7, 15, 30, 60 y 120); si no, se queda para hoy. Lo que eliges a mano como «Memorizado» no entra en el repaso diario.\n")
open(p, 'w', encoding='utf-8').write(s); print('OK')
