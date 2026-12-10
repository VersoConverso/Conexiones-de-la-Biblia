import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)
rep("**Notas y marcadores**, **Mis estudios**, **Memorizar** (con cuántos versículos hay para repasar hoy) y, a la derecha, el **engrane**, que dice «Mis ajustes» y abre la configuración (ver «Configuración»), con tu foto o tu inicial encima, en su orilla de arriba a la derecha (sin la sesión iniciada, una silueta).",
    "**Lo mío** (tus estudios y tus notas y marcadores: arriba, dos pestañas, **Estudios** y **Notas**, para pasar de uno a otro; abre la última que viste), **Memorizar** (con cuántos versículos hay para repasar hoy) y **Perfil**, con tu foto o tu inicial (sin la sesión iniciada, una silueta), que abre la configuración (ver «Configuración»). Cada una con una sola palabra.")
rep("El engrane, abajo a la derecha, abre la configuración:", "**Perfil**, abajo a la derecha, abre la configuración:")
rep("**Mantener los mensajes de ayuda** y **Pantalla completa**.", "**Pantalla completa** y **Volver a ver las pistas**.")
rep("la hoja del versículo y Mis ajustes)", "la hoja del versículo y Perfil)")
rep("si no la apagaste en Mis ajustes)", "si no la apagaste en Perfil)")
i = s.index("**Las ayudas.** Los textos que explican"); j = s.index("\n", i)
s = s[:i] + "**Las pistas.** En lugar de recuadros de ayuda, una burbuja pequeña de un renglón aparece junto a un gesto la primera vez que conviene (tocar un versículo en Lectura, mantenerlo presionado en Estudio, mantener presionada la pestaña Biblia después de cambiar de modo, mantener presionado un título o una nota del estudio, para qué es un estudio, tocar un versículo de Memorizar, deslizar desde abajo en la ventana de Memorizar, tocar una palabra del griego o del hebreo y mantener presionado Compartir). Se va sola a los pocos segundos o al tocar la pantalla, sale como mucho tres veces y ya no vuelve en cuanto usas ese gesto. Es de cada dispositivo. En Perfil, **Volver a ver las pistas** las trae todas otra vez." + s[j:]
rep("La cuenta está en la configuración (el engrane, abajo a la derecha; encima, tu foto o tu inicial, o una silueta sin la sesión iniciada).",
    "La cuenta está en **Perfil** (abajo a la derecha, con tu foto o tu inicial, o una silueta sin la sesión iniciada).")
rep("tu foto o tu inicial (sobre el engrane) lleva", "tu foto o tu inicial (en Perfil, abajo) lleva")
rep("- **Mis notas y marcadores** (abajo, en «Notas y marcadores»)", "- **Mis notas y marcadores** (abajo, en «Lo mío», pestaña **Notas**)")
rep("- **Mis estudios** (abajo):", "- **Mis estudios** (abajo, en «Lo mío», pestaña **Estudios**):")
if s.count('la configuración (el engrane de abajo)') != 2: sys.exit('engrane')
s = s.replace('la configuración (el engrane de abajo)', 'Perfil (abajo a la derecha)')
rep('abajo («Notas y marcadores», «Mis estudios» y «Memorizar»)', 'abajo («Lo mío» y «Memorizar»)')
open(p, 'w', encoding='utf-8').write(s); print('OK')
