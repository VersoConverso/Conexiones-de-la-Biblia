"""v116: README."""
import sys
F = sys.argv[1]; s = open(F, encoding='utf-8').read()
def rep(old, new):
    global s
    if s.count(old) != 1: sys.exit('ERROR ' + str(s.count(old)) + ' ' + old[:80])
    s = s.replace(old, new)
rep('en Estudio, además, las flechas del capítulo y la bocina, que **lee desde ese versículo**.',
    'en Estudio con un solo versículo, además, a la derecha de la píldora: el botón del **idioma original**, el **+**, el contador de conexiones y el ⋮ (la bocina, que **lee desde ese versículo**, está en el ⋮; para pasar al versículo o capítulo de al lado, se **desliza a un lado**). Así la cita no se repite en el encabezado.')
rep('el botón **Hebreo**, **Arameo** o **Griego** muestra', 'el botón de idioma, sin contorno (**Ω** para el griego, **א** para el hebreo y **א** con una «AR» pequeña para el arameo), muestra')
rep('**Pellizcar** el texto', '**La franja de abajo** (alta, con letra grande y el libro y el capítulo en el centro): toca el **libro** para elegir otro libro y el **capítulo** para ir a los capítulos.\n\n**Pellizcar** el texto')
rep('- **Estudio:** cada versículo con sus conexiones, para escudriñar (como se describe abajo).',
    '- **Estudio:** cada versículo con sus conexiones, para escudriñar (como se describe abajo). Cada conexión lleva la cita en un renglón, una **barrita** para los votos (más larga, más votos) y un **punto** para su clase (al tocarlo, dice cuál es).')
open(F, 'w', encoding='utf-8').write(s); print('ok README v116')
