"""v96 (g), revisión: con el ⋮ en lugar del lápiz, el foco vuelve al ⋮ del grupo al cerrar «Editar el grupo»
(antes buscaba el lápiz, que ya no existe), y se quita el manejo del lápiz de la lista de estudios, que ya no existe."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)
rep("  const geClose = (back) => { stDlgHide(ge); geQ.hidden = true; if (back) mzGFocus(back, '.mzg-ed'); };",
    "  const geClose = (back) => { stDlgHide(ge); geQ.hidden = true; if (back) mzGFocus(back, '.row-mb'); };   /* al ⋮ del grupo */")
rep("    mzGFocus(left ? nw : g, '.mzg-ed');", "    mzGFocus(left ? nw : g, '.row-mb');")
rep("    const ed = e.target.closest && e.target.closest('.stl-ed'); if (ed) { const x = stGet(ed.dataset.id); if (x) stOpen(x, true); return; }\n", "")
open(out, 'w', encoding='utf-8').write(s)
print('ok')
