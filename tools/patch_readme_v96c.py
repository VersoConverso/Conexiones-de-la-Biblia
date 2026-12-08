import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
old = 'Cada cambio se ve en ese momento. El tamaño de letra y el tema son de cada dispositivo; la versión y el rojo también viajan con tu cuenta. La versión sigue también en el menú ⋮.'
assert s.count(old) == 1
s = s.replace(old, old + '\n\n**Las ayudas.** Los textos que explican una parte (en Mis estudios, en Mis versículos de memoria, en Apariencia y debajo de las palabras del griego o del hebreo) van en un recuadro redondeado, con un título corto y una **×** para cerrarlo. Cerrado, ya no sale en ese dispositivo; en la configuración, **Volver a mostrar las ayudas** (aparece solo si cerraste alguno) los trae todos otra vez.')
open(p, 'w', encoding='utf-8').write(s); print('ok')
