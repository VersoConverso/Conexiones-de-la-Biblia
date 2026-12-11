"""v113, parte 7: en Lectura la barra de arriba (el buscador) se sube y desaparece junto con la de abajo, sin lupa, y vuelve con ella;
en Estudio queda completa."""
import sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: sys.exit(f'ERROR: se esperaban {n} y hay {c}: {old[:90]!r}')
    s = s.replace(old, new)

rep("""body.bars-hid .rd-run { background: transparent; box-shadow: none; pointer-events: none; filter: drop-shadow(0 2px 6px rgba(0, 0, 0, 0.22)); }
body.bars-hid .rd-run-b { opacity: 0; visibility: hidden; }
body.bars-hid .rd-run-t { opacity: 0; }
body.bars-hid .rd-run-q { pointer-events: auto; background: var(--surface); clip-path: inset(0 0 0 calc(100% - 40px) round 999px); transform: translateX(var(--rbw, 0px)); }""",
    """body.rd-on.bars-hid .rd-run { transform: translateY(calc(-100% - 12px)); box-shadow: none; pointer-events: none; }   /* en Lectura, sube y se va con la barra de abajo; en Estudio queda completa */""")
open(F, 'w', encoding='utf-8').write(s)
print('ok parte 7')
