"""v113, parte Haiku (1, 8, 9): «Pasaje(s)» → «Pasajes» en Memorizar; franja «Libro N» de Lectura más alta, +2 pt y sans serif; placeholder del buscador."""
import sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
REPL = [
    # 1. Memorizar: «Pasaje(s)» → «Pasajes»
    ('<button type="button" role="menuitem" data-k="p">Pasaje(s)</button>', '<button type="button" role="menuitem" data-k="p">Pasajes</button>', 1),
    ('<h2 id="mzPDTitle">Agregar pasaje(s)</h2>', '<h2 id="mzPDTitle">Agregar pasajes</h2>', 1),
    ('/* la pantalla de pasaje(s): se escribe', '/* la pantalla de pasajes: se escribe', 1),
    # 8. franja «Libro N» abajo en Lectura: más alta
    ('.rd-chap { position: fixed; left: 0; right: 0; bottom: 0; z-index: 57; display: flex; align-items: center; justify-content: center; gap: 8px; height: calc(42px + env(safe-area-inset-bottom, 0px));',
     '.rd-chap { position: fixed; left: 0; right: 0; bottom: 0; z-index: 57; display: flex; align-items: center; justify-content: center; gap: 8px; height: calc(52px + env(safe-area-inset-bottom, 0px));', 1),
    ('body.rd-on:not(.tts-on) .wrap, body.rdc-on:not(.tts-on) .wrap { padding-bottom: calc(86px + var(--tabh) + var(--tail, 0px)); }',
     'body.rd-on:not(.tts-on) .wrap, body.rdc-on:not(.tts-on) .wrap { padding-bottom: calc(96px + var(--tabh) + var(--tail, 0px)); }', 1),
    # 8. letra +2 pt (17px → 19.67px) y sans serif (--font-body)
    ('.rdc-t { display: inline-flex; align-items: center; gap: 4px; min-width: 0; height: 36px; padding: 0 12px; border: 0; border-radius: 999px; background: none; color: var(--ink); font: 600 17px/1 var(--font-display);',
     '.rdc-t { display: inline-flex; align-items: center; gap: 4px; min-width: 0; height: 36px; padding: 0 12px; border: 0; border-radius: 999px; background: none; color: var(--ink); font: 600 19.67px/1 var(--font-body);', 1),
    # 9. placeholder del buscador
    ('<input id="jump" type="text" placeholder="Busca un pasaje, una palabra o Strong"',
     '<input id="jump" type="text" placeholder="Cita, palabra o Strong"', 1),
]
for old, new, n in REPL:
    c = s.count(old)
    if c != n: sys.exit(f'ERROR: se esperaba {n} y hay {c}: {old[:70]}…')
    s = s.replace(old, new)
open(F, 'w', encoding='utf-8').write(s)
print('ok parte Haiku (1, 8, 9)')
