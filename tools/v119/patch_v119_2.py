# v119 partes 2 y 3: deslizar para quitar en «Agregados» (con «Deshacer») y botones con cesto que confirman con «¿…?»
import sys
P = sys.argv[1]
s = open(P, encoding='utf-8').read()
def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('NO (%d): %s' % (c, a[:90]))
    s = s.replace(a, b)

# ---- CSS
R(""".mzl-sw:not(.sw-on) > .mzl-del { visibility: hidden; }""",
""".mzl-sw:not(.sw-on) > .mzl-del { visibility: hidden; }
/* Agregados (Memorizar → Agregar pasajes): deslizar la fila a la izquierda, como en la lista de Memorizar */
.mzpd-ad.mzl-sw { position: relative; overflow: hidden; touch-action: pan-y; }
.mzpd-ad.mzl-sw > :not(.mzl-del) { transform: translateX(var(--sx, 0px)); }
.mzpd-ad.mzl-sw.sw-anim > * { transition: transform 0.2s ease, width 0.2s ease; }
/* un botón con cesto: el primer toque cambia su texto a «¿Quitar?» (o «¿Borrar?», «¿Eliminar?»); el segundo, lo hace */
.tsure:not(.mzl-del) { width: auto !important; min-width: 38px; padding: 0 12px !important; border-color: var(--danger) !important; background: var(--danger) !important; color: var(--surface) !important; font: 600 14px/1 var(--font-body) !important; white-space: nowrap; }
.mzl-del.tsure { font: 600 14px/1 var(--font-body); white-space: nowrap; }
.mzgd-row.mzge-old, .std .mzgd-row.mzge-old { grid-template-columns: minmax(0, 1fr) auto; }""")

# ---- el ayudante: dos toques
R("""const TRASH_SVG = '""", """/* botones con cesto: el primer toque pregunta en el mismo botón («¿Quitar?»); el segundo hace la acción.
   Se deshace solo a los 4 s o al tocar en otro lado. trashSure(b, palabra) devuelve true en el segundo toque. */
const TS = { b: null, t: 0 };
function trashReset() {
  const b = TS.b; if (!b) return;
  clearTimeout(TS.t); TS.b = null; b.classList.remove('tsure');
  b.innerHTML = b._tsH; if (b._tsA) b.setAttribute('aria-label', b._tsA); else b.removeAttribute('aria-label');
  if (b._tsT != null) b.title = b._tsT;
}
function trashSure(b, word) {
  if (TS.b === b) { trashReset(); return true; }
  trashReset();
  b._tsH = b.innerHTML; b._tsA = b.getAttribute('aria-label'); b._tsT = b.getAttribute('title');
  TS.b = b; b.classList.add('tsure'); b.textContent = '¿' + word + '?';
  b.setAttribute('aria-label', '¿' + word + '? Toca otra vez para confirmar'); b.title = 'Toca otra vez para confirmar';
  TS.t = setTimeout(trashReset, 4000);
  return false;
}
document.addEventListener('pointerdown', (e) => { if (TS.b && !(e.target.closest && e.target.closest('.tsure'))) trashReset(); }, true);
const TRASH_SVG = '""")

# ---- Eliminar estudio
R("""function stDelReset() { clearTimeout(stDelT); const b = $('stDel'); if (!b.classList.contains('sure') && b.querySelector('svg')) return; b.classList.remove('sure'); b.innerHTML = TRASH_SVG; b.setAttribute('aria-label', 'Eliminar estudio'); }""",
"""function stDelReset() { clearTimeout(stDelT); if (TS.b === $('stDel')) trashReset(); }""")
R("""    if (!b.classList.contains('sure')) {                /* dos toques: el primero pregunta */
      b.classList.add('sure'); b.textContent = '¿Eliminarlo? Toca otra vez'; b.setAttribute('aria-label', '¿Eliminar el estudio? Toca otra vez');
      clearTimeout(stDelT); stDelT = setTimeout(stDelReset, 4000); return;
    }""",
"""    if (!trashSure(b, 'Eliminar')) return;               /* dos toques: el primero pregunta en el botón */""")

# ---- lista de Memorizar: el cesto rojo al deslizar también pregunta; hasta el fondo, quita ya (con «Deshacer»)
R("""  del.setAttribute('aria-label', 'Quitar ' + lab); del.addEventListener('click', () => mzRemove(it));
  li.append(del); mzSwWire(li);""",
"""  del.setAttribute('aria-label', 'Quitar ' + lab); del.addEventListener('click', () => { if (trashSure(del, 'Quitar')) mzRemove(it); });
  li._swGone = () => mzRemove(it);
  li.append(del); mzSwWire(li);""")
R("""    S = null; if (e.touches.length !== 1 || e.target.closest('.mzl-del, .row-mb')) return;
    for (const o of li.parentNode ? li.parentNode.querySelectorAll('li.sw-open') : []) if (o !== li) mzSwSet(o, 0);""",
"""    S = null; if (e.touches.length !== 1 || e.target.closest('.mzl-del, .row-mb, input, textarea, .mzgd-del')) return;
    for (const o of li.parentNode ? li.parentNode.querySelectorAll(':scope > .sw-open') : []) if (o !== li) mzSwSet(o, 0);""")
R("""    if (x < -li.offsetWidth * 0.6) { mzSwSet(li, -li.offsetWidth); setTimeout(() => li.querySelector('.mzl-del').click(), 180); return; }   /* hasta el fondo */""",
"""    if (x < -li.offsetWidth * 0.6) { mzSwSet(li, -li.offsetWidth); setTimeout(() => li._swGone(), 180); return; }   /* hasta el fondo: se quita ya */""")

# ---- Agregados: deslizar (cesto rojo) y el cesto de la fila, los dos con «¿Quitar?» y luego «Deshacer»
R("""    del.setAttribute('aria-label', 'Quitar ' + mzLabel(it)); del.title = 'Quitar';
    r.append(c, del, ni); return r;""",
"""    del.setAttribute('aria-label', 'Quitar ' + mzLabel(it)); del.title = 'Quitar';
    const sw = el('button', 'mzl-del'); sw.type = 'button'; sw.innerHTML = TRASH_SVG; sw.tabIndex = -1; sw.setAttribute('aria-label', 'Quitar ' + mzLabel(it));
    r.classList.add('mzl-sw'); r._swGone = () => pdGone(r);
    r.append(sw, c, del, ni); mzSwWire(r); return r;""")
R("""  pdAd.addEventListener('click', (e) => {                  /* el cesto: lo quita de Memorizar (con «Deshacer») */
    const x = e.target.closest && e.target.closest('.mzgd-del'); if (!x) return;
    const r = x.closest('.mzpd-ad'), it = r._it, L = mzLoad(), i = L.indexOf(it), k = pdIts.indexOf(it);""",
"""  pdAd.addEventListener('click', (e) => {                  /* el cesto (o el rojo, al deslizar): pregunta y lo quita de Memorizar (con «Deshacer») */
    const x = e.target.closest && e.target.closest('.mzgd-del, .mzl-del'); if (!x) return;
    const r = x.closest('.mzpd-ad');
    if (!x.classList.contains('mzl-del') && r.classList.contains('sw-open')) mzSwSet(r, 0);
    if (trashSure(x, 'Quitar')) pdGone(r);
  });
  pdAd.addEventListener('click', (e) => {                  /* tocar la fila abierta (no sus botones ni la nota) la cierra */
    const r = e.target.closest && e.target.closest('.mzpd-ad.sw-open');
    if (r && !e.target.closest('button, input')) mzSwSet(r, 0);
  });
  function pdGone(r) {
    const it = r._it, L = mzLoad(), i = L.indexOf(it), k = pdIts.indexOf(it);""")
R("""    const nx = pdAd.querySelectorAll('.mzgd-del')[Math.min(k, pdIts.length - 1)];
    try { (nx || u).focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
  });""",
"""    const nx = pdAd.querySelectorAll('.mzgd-del')[Math.min(k, pdIts.length - 1)];
    try { (nx || u).focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
  }""")

# ---- Editar el grupo: marcar un pasaje para quitarlo también pregunta (desmarcarlo, no)
R("""    if (row.classList.contains('mzge-old')) { const on = row.classList.toggle('gone'); x.setAttribute('aria-pressed', String(on)); return; }   /* uno de los que ya estaban: se quita al guardar */""",
"""    if (row.classList.contains('mzge-old')) {             /* uno de los que ya estaban: se quita al guardar (marcarlo pregunta en el botón) */
      if (!row.classList.contains('gone') && !trashSure(x, 'Quitar')) return;
      const on = row.classList.toggle('gone'); x.setAttribute('aria-pressed', String(on)); return;
    }""")

# ---- panel de configuración del versículo: «Quitar de Memorizar» pregunta en el mismo botón
R("""    $('mzDelQt').textContent = '¿Quitar ' + mzLabel(it) + ' de Memorizar? Se pierde lo que llevas de él.';
    delQ(true); $('mzDelOk').focus({ preventScroll: true });
    try { $('mzDelQ').scrollIntoView({ block: 'center' }); } catch (_) { /* sin desplazar */ }   /* que no quede detrás de «Iniciar» */""",
"""    if (trashSure($('mzDel'), 'Quitar de Memorizar')) $('mzDelOk').click();   /* dos toques: el primero pregunta en el botón */""")

R("""(por ejemplo, Jóvenes); el cesto lo quita.</p>""", """(por ejemplo, Jóvenes). Para quitar uno, deslízalo a la izquierda o toca el cesto.</p>""")
open(P, 'w', encoding='utf-8').write(s)
print('ok partes 2 y 3')
