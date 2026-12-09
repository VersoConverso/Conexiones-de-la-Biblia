import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
rep("- Se practica en cuatro niveles, uno tras otro (con **Siguiente nivel** y **←**):",
    "- Se practica en cinco niveles, uno tras otro (con **Siguiente nivel** y **←**; donde el navegador no reconoce la voz, en cuatro, sin el último):")
rep("    - **Decirlo en voz alta** (en «De memoria», si el navegador tiene reconocimiento de voz: Chrome y Safari; no Firefox): ",
    "  - **En voz alta** (el último nivel, aparte de «De memoria», si el navegador tiene reconocimiento de voz: Chrome y Safari; no Firefox): todo oculto otra vez y, en lugar de escribir, el botón **Decirlo en voz alta**: ")
open(p, 'w', encoding='utf-8').write(s); print('ok')
