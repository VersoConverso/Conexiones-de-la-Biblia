"""v113: pellizcar el texto cambia el tamaño de letra (ya no Lectura/Estudio)."""
import sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
def rep(old, new):
    global s
    c = s.count(old)
    if c != 1: sys.exit(f'ERROR: se esperaba 1 y hay {c}: {old[:70]!r}')
    s = s.replace(old, new)
rep("/* Lectura | Estudio: se cambia con Biblia, la franja, la hoja o pellizcando */",
    "/* Lectura | Estudio: se cambia con Biblia, la franja o la hoja */")
rep("""/* pellizcar el texto: juntar los dedos lleva a Estudio; separarlos, a Lectura (en el versículo que queda entre los dedos) */
const PZ = { d0: 0, x: 0, y: 0, done: false };""",
"""/* pellizcar el texto: separar los dedos agranda la letra y juntarlos la achica, un tamaño a la vez (los mismos cuatro de la
   configuración, y se guarda ahí). Sigue el gesto: cada tramo más da otro paso. El versículo entre los dedos se queda en su lugar.
   El navegador no acerca la página (touch-action pan-y); con la página ya acercada, los dedos son del navegador. */
const PZ = { d0: 0, x: 0, y: 0, lim: false };""")
rep("""    PZ.d0 = d; PZ.done = false;""", """    PZ.d0 = d; PZ.lim = false;""")
rep("""    if (PZ.done) return;
    const r = dist(e.touches) / PZ.d0;
    if (r < 0.72 && rd.on) { PZ.done = true; modeSwitch(false, pinchV()); toast('Ahora en Estudio.'); }
    else if (r > 1.4 && !rd.on) { PZ.done = true; modeSwitch(true, pinchV()); toast('Ahora en Lectura.'); }
  }, { passive: false });""",
"""    const d = dist(e.touches), r = d / PZ.d0;
    if (r < 1.4 && r > 0.72) return;                    /* un paso cada 40 % más (o 28 % menos) de distancia */
    PZ.d0 = d;                                          /* el siguiente paso, desde aquí */
    const i = SIZES.findIndex((x) => x[0] === savedSize()), j = i + (r > 1 ? 1 : -1);
    if (j < 0 || j >= SIZES.length) { if (!PZ.lim) { PZ.lim = true; toast(j < 0 ? 'Ya es la letra más pequeña.' : 'Ya es la letra más grande.'); } return; }
    const a = pinchEl(), y0 = a && a.getBoundingClientRect().top;
    applySize(SIZES[j][0], true);
    const keep = () => { if (a && a.isConnected) window.scrollBy(0, a.getBoundingClientRect().top - y0); };
    keep(); requestAnimationFrame(keep);                /* (otra vez después de remeasure) */
    toast('Letra: ' + SIZES[j][1] + '.');
  }, { passive: false });""")
rep("""function pinchV() {                                  /* el versículo entre los dedos (o el más cercano a esa altura) */""",
    """function pinchEl() {                                 /* el versículo entre los dedos (o el más cercano a esa altura) */""")
rep("""    if (sp && $('listBody').contains(sp)) return modeCurV(sp);""",
    """    if (sp && $('listBody').contains(sp)) return sp;""")
rep("""cambia de uno a otro con el ícono junto al capítulo, abajo, o pellizcando el texto (junta los dedos para Estudio; sepáralos para Lectura). Te quedas en el mismo versículo.'],""",
    """cambia de uno a otro con el ícono junto al capítulo, abajo, o tocando otra vez Biblia. Te quedas en el mismo versículo.'],
    ['Pellizcar:', ' separa los dedos sobre el texto para agrandar la letra y júntalos para achicarla. Se guarda en Perfil, en el tamaño de letra.'],""")
open(F, 'w', encoding='utf-8').write(s)
print('ok pellizco = tamaño de letra')
