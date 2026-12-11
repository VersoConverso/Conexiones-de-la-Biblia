"""v113, parte Haiku: README — «Pasaje(s)» → «Pasajes» en Memorizar; placeholder y franja."""
import sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
REPL = [
    ('**Pasaje(s)**', '**Pasajes**', 1),
    ('pasaje(s)', 'pasajes', 3),
]
for old, new, n in REPL:
    c = s.count(old)
    if c != n: sys.exit(f'ERROR: se esperaba {n} y hay {c}: {old}')
    s = s.replace(old, new)
open(F, 'w', encoding='utf-8').write(s)
print('ok README parte Haiku')
