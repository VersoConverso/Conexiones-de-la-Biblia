"""v116: versión 116 y lo nuevo (máximo 5 puntos)."""
import sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: sys.exit(f'ERROR: se esperaba {n} y hay {c}: {old[:70]!r}')
    s = s.replace(old, new)
rep("  version: 115, fecha: '11 de diciembre de 2026',", "  version: 116, fecha: '12 de diciembre de 2026',")
a = s.index("  consejos: [   /* solo lo nuevo"); b = s.index('\n  ]\n};\nconst SEEN_KEY', a)
s = s[:a] + ("  consejos: [   /* solo lo nuevo de esta versión; como máximo 5 puntos (quita los de la anterior) */\n"
    "    ['Estudio en una fila:', ' con un solo versículo, el buscador, el idioma, el + y el contador de conexiones van juntos arriba. Desliza a un lado para cambiar de versículo; la bocina está en el ⋮.'],\n"
    "    ['Idioma como símbolo:', ' Ω para el griego, א para el hebreo y א con AR para el arameo, sin contorno.'],\n"
    "    ['Referencias más angostas:', ' la cita en un renglón, una barrita para los votos y un punto para la clase (tócalo y dice cuál es).'],\n"
    "    ['Franja de abajo:', ' más alta, con letra grande y centrada. Toca el libro para elegir otro libro y el capítulo para ir a los capítulos.'],\n"
    "    ['Sin gris al tocar:', ' los botones ya no se ponen grises al presionarlos, y el reloj de recientes pasó a la izquierda del ⋮ en Libros.'],") + s[b:]
open(F, 'w', encoding='utf-8').write(s); print('ok v116 versión')
