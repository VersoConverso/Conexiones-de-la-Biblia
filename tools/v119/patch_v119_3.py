# v119: con «Texto propio» elegido, un renglón «Editar el texto» abre el editor con lo que ya se escribió
import sys
P = sys.argv[1]
s = open(P, encoding='utf-8').read()
def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('NO (%d): %s' % (c, a[:90]))
    s = s.replace(a, b)
R("""      <select class="mz-vsel" id="mzVerSel" aria-label="Versión que se memoriza"></select>
""", """      <select class="mz-vsel" id="mzVerSel" aria-label="Versión que se memoriza"></select>
      <button class="mz-edtx" type="button" id="mzEdBtn" hidden><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 20l4.2-1 10-10-3.2-3.2-10 10z"/><path d="M13.6 6.2l3.2 3.2"/></svg><span>Editar el texto</span></button>
""")
R(""".mz-opts .mz-vsel:focus { outline: 2px solid var(--focus); outline-offset: 1px; }""",
""".mz-opts .mz-vsel:focus { outline: 2px solid var(--focus); outline-offset: 1px; }
.mz-edtx { display: inline-flex; align-items: center; gap: 8px; min-height: 40px; margin: 6px 0 0; padding: 0 4px; border: 0; background: none; color: var(--ink); font: 600 15px/1.2 var(--font-body); cursor: pointer; }
.mz-edtx[hidden] { display: none; }
.mz-edtx svg { flex: none; width: 20px; height: 20px; fill: none; stroke: currentColor; stroke-width: 1.9; stroke-linecap: round; stroke-linejoin: round; }
@media (hover: hover) { .mz-edtx:hover span { text-decoration: underline; } }
.mz-edtx:focus-visible { outline: 2px solid var(--focus); outline-offset: 1px; border-radius: 6px; }""")
R("""  sel.value = it.c ? MZ_OWN : it.k;
}""", """  sel.value = it.c ? MZ_OWN : it.k;
  $('mzEdBtn').hidden = !it.c;                          /* con texto propio: «Editar el texto» */
}""")
R("""  $('mzVerSel').addEventListener('change', () => mzVerSet($('mzVerSel').value, $('mzVerSel')));""",
"""  $('mzVerSel').addEventListener('change', () => mzVerSet($('mzVerSel').value, $('mzVerSel')));
  $('mzEdBtn').addEventListener('click', () => mzEdOpen());""")
open(P, 'w', encoding='utf-8').write(s)
print('ok texto propio')
