"""v97 (c): los botones que borran o quitan llevan un cesto de basura en lugar de la ×: quitar un pasaje del estudio (al
editarlo), quitar un pasaje en Grupo de pasajes y Editar el grupo, y quitar una búsqueda reciente. La × se queda para
cerrar (hojas, ventanas, recuadros de ayuda), para borrar el texto de un cuadro y para ocultar la nota."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)
TR = '<svg class="tri" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4.5 7h15"/><path d="M9.5 7V4.5h5V7"/><path d="M6.5 7l1 12.5h9l1-12.5"/><path d="M10.5 11v5M13.5 11v5"/></svg>'

# el ícono y su estilo
rep("const XI_SVG = '<svg class=\"xi\"", "const TRASH_SVG = '" + TR + "';   /* el cesto: borrar o quitar (la ×, XI_SVG, es para cerrar) */\nconst XI_SVG = '<svg class=\"xi\"")
rep('.xi { display: block; width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; }',
    '.xi { display: block; width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; }\n'
    '.tri { display: block; width: 19px; height: 19px; fill: none; stroke: currentColor; stroke-width: 1.9; stroke-linecap: round; stroke-linejoin: round; }   /* el cesto de borrar */\n'
    '.rc-x .tri { width: 17px; height: 17px; }')
rep("  del: '" + TR.replace(' class="tri"', '') + "'", "  del: TRASH_SVG")

# 1. editar el estudio: quitar un pasaje
rep("['rm', XI_SVG, 'Quitar', false]", "['rm', TRASH_SVG, 'Quitar', false]")
# 2. Grupo de pasajes y Editar el grupo
rep("    const del = document.createElement('button'); del.type = 'button'; del.className = 'mzgd-del'; del.textContent = '×';\n",
    "    const del = document.createElement('button'); del.type = 'button'; del.className = 'mzgd-del'; del.innerHTML = TRASH_SVG;\n")
rep("      const del = document.createElement('button'); del.type = 'button'; del.className = 'mzgd-del'; del.textContent = '×'; del.setAttribute('aria-pressed', 'false');",
    "      const del = document.createElement('button'); del.type = 'button'; del.className = 'mzgd-del'; del.innerHTML = TRASH_SVG; del.setAttribute('aria-pressed', 'false');")
rep("/* un pasaje nuevo: la × dentro del cuadro de la cita, a la derecha */", "/* un pasaje nuevo: el cesto dentro del cuadro de la cita, a la derecha */")
rep("box.append(del);   /* la ×, dentro del cuadro a la derecha */", "box.append(del);   /* el cesto, dentro del cuadro a la derecha */")
rep('.mzgd-del { width: 36px; height: 36px;', '.mzgd-del { display: grid; place-items: center; padding: 0; width: 36px; height: 36px;')
rep('toca la × para quitarlo del grupo y de tu lista', 'toca el cesto para quitarlo del grupo y de tu lista')
# 3. las búsquedas recientes
rep("x = el('button', 'rc-x', '×');", "x = el('button', 'rc-x'); x.innerHTML = TRASH_SVG;")

open(out, 'w', encoding='utf-8').write(s)
print('ok')
