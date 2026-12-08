"""v97 (b): en Grupo de pasajes y Editar el grupo (Memorizar), la × que quita un pasaje nuevo va dentro del cuadro de su cita,
a la derecha (el libro sigue a la izquierda), en lugar de un botón aparte."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)
rep("    r.append(bkField(ci, { max: MZ_MAXV }), del, ni); return r;",
    "    const box = bkField(ci, { max: MZ_MAXV }); ci.classList.add('has-go'); box.append(del);   /* la ×, dentro del cuadro a la derecha */\n"
    "    r.append(box, ni); return r;")
rep('.std .mzge-old.gone .mzgd-del { background: var(--grid); }',
    '.std .mzge-old.gone .mzgd-del { background: var(--grid); }\n'
    '/* un pasaje nuevo: la × dentro del cuadro de la cita, a la derecha */\n'
    '.mzgd-row:not(.mzge-old), .std .mzgd-row:not(.mzge-old) { grid-template-columns: minmax(0, 1fr); }\n'
    '.bkbox > .mzgd-del, .std .bkbox > .mzgd-del { position: absolute; top: 50%; right: 3px; transform: translateY(-50%); display: grid; place-items: center; width: 32px; height: 32px; padding: 0; border: 0; border-radius: 8px; background: transparent; color: var(--ink); font: 500 22px/1 var(--font-body); }\n'
    '.bkbox > .mzgd-del:hover { background: var(--grid); }\n'
    '.bkbox > .mzgd-del:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }')
open(out, 'w', encoding='utf-8').write(s)
print('ok')
