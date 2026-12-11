"""v115: cuadro «Versión nueva» con máximo 5 puntos (solo lo nuevo); subtítulos bíblicos más grandes, cursiva y serif."""
import sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: sys.exit(f'ERROR: se esperaba {n} y hay {c}: {old[:70]!r}')
    s = s.replace(old, new)

# Fuente Literata con cursiva (los subtítulos la usan en cursiva)
rep('family=Literata:opsz,wght@7..72,400;7..72,600&display=swap',
    'family=Literata:ital,opsz,wght@0,7..72,400;0,7..72,600;1,7..72,400;1,7..72,600&display=swap')

# Subtítulos de sección: más grandes, cursiva y serif
rep('.rd-sub { margin: 1.15em 0 0.35em; font: 600 0.84em/1.3 var(--font-body); color: var(--ink); letter-spacing: 0.005em; }',
    '.rd-sub { margin: 1.15em 0 0.35em; font: italic 600 1.06em/1.3 var(--font-display); color: var(--ink); letter-spacing: 0.005em; }')
rep('.rd-sub.s2 { margin-top: 0.9em; font-weight: 500; color: var(--ink-2); }',
    '.rd-sub.s2 { margin-top: 0.9em; font-weight: 400; font-size: 0.94em; color: var(--ink-2); }')

# Cuadro «Versión nueva»: solo lo nuevo, máximo cinco puntos
rep('/* tres consejos la primera vez que se abre una versión nueva */',
    '/* lo nuevo, la primera vez que se abre una versión nueva (máximo 5 puntos) */')
a = s.index('  consejos: [\n'); b = s.index('\n  ]\n};\nconst SEEN_KEY', a)
s = s[:a] + ('  consejos: [   /* solo lo nuevo de esta versión; como máximo 5 puntos (quita los de la anterior) */\n'
    "    ['Subtítulos:', ' en Lectura, son más grandes, en cursiva y con letra serif, para que se distingan del texto.'],\n"
    "    ['Versión nueva:', ' esta ventana trae solo lo que cambió en cada versión, en cinco puntos como máximo.'],") + s[b:]
rep('/* ---------- versión nueva: tres consejos la primera vez que se abre ----------',
    '/* ---------- versión nueva: lo nuevo (máximo 5 puntos) la primera vez que se abre ----------')
rep("  version: 114, fecha:", "  version: 115, fecha:")
rep("' · tres consejos:';", "' · lo nuevo:';")
open(F, 'w', encoding='utf-8').write(s); print('ok v115')
