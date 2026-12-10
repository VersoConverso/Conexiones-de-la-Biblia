import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)

# ---- 1. Estudio ----
# contexto: 1 antes y 1 después; «Ver más», de 3 en 3
rep("S = stExt.get(p) || { b: 3, a: 3, m: false,", "S = stExt.get(p) || { b: 1, a: 1, m: false,")
rep("const STX_MORE = 4, STX_MID = 8;", "const STX_MORE = 3, STX_MID = 8;")
# en la vista: el título, con su índice (tocarlo lo edita)
rep("""    if (q) { const th = el('div', 'std-th'); th.append(el('span', 'std-n', String(gi + 1)), el('p', 'std-q', q)); li.append(th); }""",
    """    if (q) { const th = el('div', 'std-th'); th.dataset.k = String(k0); th.title = 'Toca para editarlo'; th.append(el('span', 'std-n', String(gi + 1)), el('p', 'std-q', q)); li.append(th); }""")
rep("""    const nt = e.target.closest && e.target.closest('.std-nt');
    if (nt && stCur) { stEditFocus(+nt.dataset.k); return; }   /* tocar una nota la edita */""",
"""    const nt = e.target.closest && e.target.closest('.std-nt');
    if (nt && stCur) { stEditFocus(+nt.dataset.k); return; }   /* tocar una nota la edita */
    const th = e.target.closest && e.target.closest('.std-th');
    if (th && stCur) { stEditFocus(+th.dataset.k, true); return; }   /* tocar un título: editar, en ese título */
    const tx = e.target.closest && e.target.closest('.std-tx');
    if (tx) {                                            /* tocar el texto: como «Ver completo» o «Ver menos» (si no se está seleccionando) */
      const b = tx.parentNode.querySelector('.std-vc'), sel = String(window.getSelection ? getSelection() : '');
      if (b && !b.hidden && !sel) { stVcToggle(b); return; }
    }""")
rep("""function stEditFocus(k) {                               /* editar, con el cursor en esa nota (o en la descripción, k < 0) */""",
    """function stEditFocus(k, q) {                            /* editar, con el cursor en esa nota (o en la descripción, k < 0; q: en el título del grupo que empieza en k) */""")
rep("""    const f = k < 0 ? $('stDeIn') : $('stEdOl').querySelectorAll('.std-nin')[k];""",
    """    const f = k < 0 ? $('stDeIn') : q ? $('stEdOl').querySelector('.std-qin[data-k="' + k + '"]') : $('stEdOl').querySelectorAll('.std-nin')[k];""")
rep(""".std-vc[hidden] { display: none; }""", """.std-vc[hidden] { display: none; }
.std-c:has(.std-vc:not([hidden])) > .std-tx, .src-body .std-th { cursor: pointer; }   /* el texto se abre o se cierra al tocarlo; el título se edita */""")

# ---- 2. Ventana de Memorizar ----
# la nota arriba: centrada en la ventana, sin llegar a la x
rep(""".mz-toast { position: fixed; z-index: 4; left: 14px; right: 66px;""", """.mz-toast { position: fixed; z-index: 4; left: 66px; right: 66px; overflow-wrap: anywhere;""")
# los controles: se esconden a los 12 s; mostrados otra vez, a los 30 s
rep("""   No usa la pantalla completa del navegador (que siempre muestra su aviso para salir). A los 3 segundos sin tocarlos se""",
    """   No usa la pantalla completa del navegador (que siempre muestra su aviso para salir). A los 12 segundos sin tocarlos (las veces
   siguientes, después de mostrarlos a mano, a los 30) se""")
rep("""const MZ_CALM_MS = 3000;""", """const MZ_CALM_MS = 12000, MZ_CALM_MS2 = 30000;""")
rep("""function mzShowByHand() { mz.manual = true; mzWake(); }   /* mostrados a mano: desde ahora, solo a mano (hasta cerrar la pantalla) */""",
    """function mzShowByHand() { mz.manual = true; mzWake(); }   /* mostrados a mano: desde ahora se esconden a los 30 s (hasta cerrar la pantalla) */""")
rep("""  if (!mzFocusOn() || mzStay() || mz.manual) return;    /* ya los mostró a mano: se quedan hasta otro toque */
  mz.calmT = setTimeout(() => { if (mzFocusOn() && !mzStay()) mzCalm(true); }, MZ_CALM_MS);""",
"""  if (!mzFocusOn() || mzStay()) return;
  mz.calmT = setTimeout(() => { if (mzFocusOn() && !mzStay()) mzCalm(true); }, mz.manual ? MZ_CALM_MS2 : MZ_CALM_MS);   /* la primera vez, 12 s; ya mostrados a mano, 30 s */""")
rep("""/* tocar un control: siguen a la vista otros 3 segundos */""", """/* tocar un control: siguen a la vista, y se cuenta otra vez */""")

# ---- 4. En el teléfono: Biblia sin recuadro ni márgenes; las ventanas de estudio y de grupos, a pantalla completa ----
rep("""#resCard[hidden] { display: none; }""", """#resCard[hidden] { display: none; }
@media (max-width: 640px) { #resCard { margin: 0 -16px; border: 0; border-radius: 0; background: transparent; box-shadow: none; } }   /* en el teléfono: de orilla a orilla, sin recuadro */""")
rep("""  .src.stl, .src.mkl, .src.mzl, .src.cfgd:not(.ask) { width: 100%;""", """  .src.stl, .src.mkl, .src.mzl, .src.std, .src.stp, .src.cfgd:not(.ask) { width: 100%;""")
rep("""  .src.stl[open], .src.mkl[open], .src.mzl[open], .src.cfgd:not(.ask)[open] { display: flex; flex-direction: column; }
  :is(.src.stl, .src.mkl, .src.mzl, .src.cfgd:not(.ask)) > .src-body { flex: 1 0 auto; }
  :is(.src.stl, .src.mkl, .src.mzl, .src.cfgd:not(.ask)) > .src-head { padding-top: calc(14px + env(safe-area-inset-top, 0px)); }""",
"""  .src.stl[open], .src.mkl[open], .src.mzl[open], .src.std[open], .src.stp[open], .src.cfgd:not(.ask)[open] { display: flex; flex-direction: column; }
  :is(.src.stl, .src.mkl, .src.mzl, .src.std, .src.stp, .src.cfgd:not(.ask)) > .src-body { flex: 1 0 auto; }
  :is(.src.stl, .src.mkl, .src.mzl, .src.std, .src.stp, .src.cfgd:not(.ask)) > .src-head { padding-top: calc(14px + env(safe-area-inset-top, 0px)); }""")
open(p, 'w', encoding='utf-8').write(s); print('OK')
