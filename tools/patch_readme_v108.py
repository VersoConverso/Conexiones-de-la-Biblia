import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)
rep("en «De memoria», el último, en su lugar va **Listo**", "en el último nivel, en su lugar va **Listo**")
rep("**Pista** muestra la que sigue (en amarillo). Al final dice cómo te fue y cuándo es el repaso siguiente; **Otra vez** empieza de nuevo.",
    "**Pista** muestra la que sigue (en amarillo). Al final dice cómo te fue; **Otra vez** empieza de nuevo. Si es el último nivel, dice también cuándo es el repaso siguiente; si después viene «En voz alta», solo invita a seguir con **Siguiente nivel** (el repaso ya cuenta) y el aviso del repaso siguiente sale al terminar «En voz alta».")
rep("con lo más reciente arriba (lo último que se repasó, agregó o cambió; un grupo cuenta por su pasaje más reciente).",
    "primero los que ya tienen algún repaso (calificado, bien o mal), el repasado más recientemente arriba; un grupo sube por su pasaje repasado más reciente. Después, los que aún no se repasan, con lo último que se agregó o cambió arriba.")
rep("el más nuevo va arriba, y sus versículos, un poco a la derecha, en el orden en que se agregaron.",
    "sus versículos van un poco a la derecha: arriba los que ya tienen algún repaso (el más reciente primero) y después los demás, en el orden en que se agregaron.")
open(p, 'w', encoding='utf-8').write(s); print('OK')
