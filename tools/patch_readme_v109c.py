import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)
rep("En esa semana sube como mucho a «En repaso». Desde el domingo siguiente sigue la secuencia de siempre, desde donde se quedó: cada vez que lo dices bien, el repaso siguiente se aleja (si lo practicaste toda la semana, a los 4 días, luego 7, 15, 30, 60 y 120); si no, se queda para hoy. Lo que eliges a mano como «Memorizado» no entra en el repaso diario.",
    "De domingo a jueves sube como mucho a «En repaso»; el viernes o el sábado, si ya iba «En repaso» y lo dices bien, queda **Memorizado**. Desde el domingo siguiente sigue la secuencia de siempre, desde donde se quedó: cada vez que lo dices bien, el repaso siguiente se aleja (ya memorizado, a los 30 días, luego 60 y 120; si no llegó, a los 2, 4, 7 o 15 días); si no, se queda para hoy.")
open(p, 'w', encoding='utf-8').write(s); print('OK')
