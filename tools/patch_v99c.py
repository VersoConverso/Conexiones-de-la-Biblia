"""v99 (sin subir la versión): en «Agregar pasaje(s)», abajo un solo botón y solo cuando sirve: «Agregar (N)» con algo
marcado; si no, «Listo» cuando ya agregaste algo; si no hay nada, ninguno (la × cierra)."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)
rep("""  const pdCount = () => {                                 /* abajo: «Agregar (N)», con los marcados (si hay resultados), y «Listo» */
    const n = pdSel().length, b = $('mzPDGo'), res = !!pdRes.querySelector('.mzpd-ck');
    b.hidden = !res; $('mzPDOk').classList.toggle('pri', !res);
    b.disabled = !n; b.textContent = n ? 'Agregar (' + fmt(n) + ')' : 'Agregar';
  };""",
"""  const pdCount = () => {                                 /* abajo, un botón: «Agregar (N)» con algo marcado; si no, «Listo» si ya agregaste algo */
    const n = pdSel().length, b = $('mzPDGo'), ok = $('mzPDOk');
    b.hidden = !n; b.disabled = !n; b.textContent = 'Agregar (' + fmt(n) + ')';
    ok.hidden = !!n || !pdIts.length; ok.classList.add('pri');
    $('mzPDFoot').hidden = b.hidden && ok.hidden;
  };""")
rep("""    $('mzPDAdW').hidden = !pdIts.length;
  };""", """    $('mzPDAdW').hidden = !pdIts.length;
    pdCount();
  };""")
rep("""<div class="mzpd-foot" id="mzPDFoot"><button class="btn pri" type="button" id="mzPDGo" disabled hidden>Agregar</button><button class="btn" type="button" id="mzPDOk">Listo</button></div>""",
    """<div class="mzpd-foot" id="mzPDFoot" hidden><button class="btn pri" type="button" id="mzPDGo" disabled hidden>Agregar</button><button class="btn pri" type="button" id="mzPDOk" hidden>Listo</button></div>""")
rep(".mzpd-foot { display: flex; gap: 8px; }", ".mzpd-foot { display: flex; gap: 8px; }\n.mzpd-foot[hidden] { display: none; }")
open(out, 'w', encoding='utf-8').write(s); print('ok')
