import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'README.md'
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:60]))
    s = s.replace(a, b)
rep("toca la flecha ⌄ junto a la cita: el texto se despliega debajo, sin salir de la hoja, y en gris salen unos versículos de antes y de después (del mismo libro). Para cuando el orador amplía la cita sin decir hasta dónde: toca un versículo gris y la cita llega hasta él; toca el primero o el último de la cita (lleva un −) y lo quita; **Ver más**, arriba y abajo, suma cuatro versículos más. Una cita larga muestra sus tres primeros y tres últimos versículos, y «Mostrar los del medio» enseña el resto. La nota y el título se quedan, y el cambio se guarda solo. Se vuelve a tocar la flecha para cerrar el texto.",
    "toca la flecha ⌄ junto a la cita: el texto se despliega debajo, sin salir de la hoja, y arriba a la derecha del texto está el botón **Contexto** (una hoja con líneas y una flecha vertical). Para cuando el orador amplía la cita sin decir hasta dónde: toca **Contexto** y salen versículos de antes y de después (del mismo libro) en un tono de letra más claro, cada uno con su casilla; los de la cita ya vienen marcados. Marca o desmarca los que quieras (la pantalla no se mueve) y **Listo** (arriba y abajo) guarda los marcados y vuelve a mostrar solo el texto elegido. Si entre los marcados queda un hueco, cada tramo seguido pasa a ser una cita del mismo título (la nota y el título se quedan en la primera). **Ver más**, arriba y abajo, suma cuatro versículos más; una cita larga muestra sus tres primeros y tres últimos versículos, y «Mostrar los del medio» enseña el resto. Siempre queda al menos un versículo marcado. Si cierras con la ⌄ teniendo el contexto abierto, se guarda lo marcado. Es igual en «Nuevo estudio» y en «Editar el estudio».")
open(p, 'w', encoding='utf-8').write(s)
print('README OK')
