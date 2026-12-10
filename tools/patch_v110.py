"""v110: en la ventana de Memorizar, con los controles escondidos, deslizar hacia arriba desde abajo los trae:
la barra de abajo sube desde la orilla y la fila de arriba (con la ×) baja desde arriba."""
import sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO (o repetido): ' + a[:80])
    s = s.replace(a, b)
rep(""".mzd.mz-focus :is(#mzTop, #mzFoot) { transition: opacity 0.4s ease; }
.mzd.mz-focus.mz-calm :is(#mzTop, #mzFoot) { opacity: 0; pointer-events: none; }
""", """.mzd.mz-focus :is(#mzTop, #mzFoot) { transition: opacity 0.4s ease, transform 0.35s ease; }
.mzd.mz-focus.mz-calm :is(#mzTop, #mzFoot) { opacity: 0; pointer-events: none; }
/* al esconderse, la fila de arriba (con la ×) sale hacia arriba y la barra de abajo hacia abajo; al volver, entran desde ahí */
.mzd.mz-focus.mz-calm #mzTop { transform: translateY(calc(-100% - 12px - env(safe-area-inset-top, 0px))); }
.mzd.mz-focus.mz-calm #mzFoot { transform: translateY(100%); }
""")
rep("""  $('mzWake').addEventListener('click', mzShowByHand);   /* la rayita de abajo */
""", """  $('mzWake').addEventListener('click', mzShowByHand);   /* la rayita de abajo */
  /* deslizar hacia arriba desde abajo (la línea de gestos del teléfono), con los controles escondidos: aparecen.
     Vale empezar en la franja de abajo (no solo en la orilla), porque el sistema a veces se queda con la orilla. */
  const sw = { on: false, g: false, x: 0, y: 0, t: 0 };   /* g: el gesto sigue (hasta soltar), on: aún sin traerlos */
  const swZone = () => Math.max(56, innerHeight * 0.18);
  d.addEventListener('touchstart', (e) => {
    sw.on = sw.g = false;
    if (e.touches.length !== 1 || !mzFocusOn() || !d.classList.contains('mz-calm')) return;
    const p = e.touches[0];
    if (p.clientY < innerHeight - swZone()) return;
    sw.on = sw.g = true; sw.x = p.clientX; sw.y = p.clientY;
  }, { passive: true });
  d.addEventListener('touchmove', (e) => {
    if (!sw.g || e.touches.length !== 1) return;
    if (e.cancelable) e.preventDefault();               /* el texto no se mueve con el dedo */
    if (!sw.on) return;
    const p = e.touches[0], dy = sw.y - p.clientY, dx = Math.abs(p.clientX - sw.x);
    if (dy >= 24 && dy > dx) { sw.on = false; sw.t = Date.now(); if (d.classList.contains('mz-calm')) mzShowByHand(); }
  }, { passive: false });
  for (const k of ['touchend', 'touchcancel']) d.addEventListener(k, () => { sw.on = sw.g = false; }, { passive: true });
""")
rep("""    if (k !== 'tog' || !mzFocusOn()) return;
    if (d.classList.contains('mz-calm')) mzShowByHand();""", """    if (k !== 'tog' || !mzFocusOn() || Date.now() - sw.t < 600) return;   /* (recién deslizado: no se esconden otra vez) */
    if (d.classList.contains('mz-calm')) mzShowByHand();""")
# versión y novedades
rep("""  version: 109, fecha: '10 de diciembre de 2026',""", """  version: 110, fecha: '10 de diciembre de 2026',""")
rep("""  consejos: [
    ['Pantalla completa:',""", """  consejos: [
    ['Memorizar, deslizar:', ' con los controles escondidos, desliza hacia arriba desde abajo de la pantalla y aparecen: los de abajo suben y la × baja desde arriba.'],
    ['Pantalla completa:',""")
open(F, 'w', encoding='utf-8').write(s)
print('ok')
