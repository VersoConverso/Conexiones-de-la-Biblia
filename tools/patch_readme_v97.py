import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
old = 'Cerrado, ya no sale en ese dispositivo; en la configuración, **Volver a mostrar las ayudas** (aparece solo si cerraste alguno) los trae todos otra vez.'
assert s.count(old) == 1
s = s.replace(old, 'Cerrado, ya no sale en ese dispositivo. En la configuración, **Mantener los mensajes de ayuda** (también por dispositivo) los deja siempre a la vista y sin la ×; al encenderlo vuelven los que habías cerrado. Con la ayuda cerrada, la lista de Mis estudios o de Memorizar sube hasta arriba.')
open(p, 'w', encoding='utf-8').write(s); print('ok')
