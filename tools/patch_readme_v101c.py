import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'README.md'
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido: ' + a[:60])
    s = s.replace(a, b)
rep("Al ver el estudio, el título va una vez, arriba de sus citas, y los pasajes siguen numerados de corrido («Pasaje 3 de 5» en la barra). Al compartir y al copiar, el título va una vez y sus citas debajo.",
    "El número va en cada título (también al editar, a la izquierda del título), no en cada cita; un pasaje sin título lleva el número en su cita. Al ver el estudio, el título va una vez, con su número, arriba de sus citas. Si el estudio tiene títulos con varias citas, la barra de arriba de la lista cuenta por títulos («Título 2 de 3, cita 2 de 3»); si no, como antes («Pasaje 3 de 5»). Al compartir y al copiar, el título va una vez, con su número, y sus citas debajo.")
open(p, 'w', encoding='utf-8').write(s)
print('README OK')
