"""v100: en la ventana de Memorizar, decirlo en voz alta es la última etapa, aparte: primero «De memoria» (escribir la
primera letra de cada palabra) y después «En voz alta» (el micrófono). Donde no hay reconocimiento de voz, no aparece."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)

# ---------- las etapas ----------
rep("""  memoria: 'Escribe la primera letra de cada palabra, en orden. Si no te acuerdas, toca «Pista».'
};
const MZ_STEPS = ['leer', 'ocultar', 'letras', 'memoria'];
const MZ_NAME = { leer: ['Leer', 'Leer'], ocultar: ['Ocultar', 'Ocultar palabras'], letras: ['Iniciales', 'Solo las iniciales'], memoria: ['De memoria', 'Decirlo de memoria'] };""",
"""  memoria: 'Escribe la primera letra de cada palabra, en orden. Si no te acuerdas, toca «Pista».',
  voz: 'Ahora dilo completo, de memoria y en voz alta: toca el micrófono para empezar y otra vez al terminar.'
};
/* la última etapa, decirlo en voz alta, solo donde el navegador reconoce la voz */
const MZ_STEPS = ['leer', 'ocultar', 'letras', 'memoria'].concat(window.SpeechRecognition || window.webkitSpeechRecognition ? ['voz'] : []);
const MZ_NAME = { leer: ['Leer', 'Leer'], ocultar: ['Ocultar', 'Ocultar palabras'], letras: ['Iniciales', 'Solo las iniciales'], memoria: ['De memoria', 'Decirlo de memoria'], voz: ['En voz alta', 'Decirlo en voz alta'] };
const mzMemo = (p = mz.p) => p === 'memoria' || p === 'voz';   /* las dos de memoria: el texto oculto y, al final, el resultado */""")
rep("""  $('mzOcultar').hidden = p !== 'ocultar'; $('mzMem').hidden = p !== 'memoria';""",
"""  $('mzOcultar').hidden = p !== 'ocultar'; $('mzMem').hidden = !mzMemo(p); $('mzMem').classList.toggle('mz-ov', p === 'voz');""")
rep("""  $('mzTx').className = 'mz-tx p-' + p;""", """  $('mzTx').className = 'mz-tx p-' + (p === 'voz' ? 'memoria p-voz' : p);""")
rep("""  if (p === 'memoria' && ok) mzRound(); else $('mzIn').blur();""", """  if (mzMemo(p) && ok) mzRound(); else $('mzIn').blur();""")
# mzRound: en voz alta, sin el teclado ni la raya de la palabra que sigue
rep("""  if (mz.ws[0]) mz.ws[0].e.classList.add('cur');
  mzProg();
  try { inp.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }""",
"""  if (mz.ws[0] && mz.p === 'memoria') mz.ws[0].e.classList.add('cur');
  mzProg();
  if (mz.p === 'memoria') try { inp.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
  else inp.blur();""")
rep("""  if (mz.done && mz.p === 'memoria' && mz.last != null) { $('mzRn').textContent = mzApply(got, mz.last); $('mzAddR').hidden = true; }""",
"""  if (mz.done && mzMemo() && mz.last != null) { $('mzRn').textContent = mzApply(got, mz.last); $('mzAddR').hidden = true; }""")
rep("""function mzStay() { return (mz.p === 'memoria' && mz.done)""", """function mzStay() { return (mzMemo() && mz.done)""")
rep("""    if (mz.p === 'memoria') return !mz.done && document.activeElement !== $('mzIn') ? 'act' : 'tog';   /* el texto trae el teclado */""",
"""    if (mz.p === 'memoria') return !mz.done && document.activeElement !== $('mzIn') ? 'act' : 'tog';   /* el texto trae el teclado */
    if (mz.p === 'voz') return mz.voz && mz.voz.state === 'review' && t.closest('.mz-w') ? 'act' : 'tog';   /* una palabra en rosa: dada por dicha */""")
rep("""  if (!MZ_SR || mz.p !== 'memoria' || mz.done) return;""", """  if (!MZ_SR || mz.p !== 'voz' || mz.done) return;""")
rep("""    if (mz.p === 'memoria' && mz.voz) {                  /* en lo dicho en voz alta, una palabra en rosa se da por dicha (y al revés) */""",
"""    if (mz.p === 'voz') {                                /* en lo dicho en voz alta, una palabra en rosa se da por dicha (y al revés) */
      if (!mz.voz) return;""")
rep("""  $('mzAgain').addEventListener('click', () => { if (mz.ws.length) mzStep('memoria'); });""",
"""  $('mzAgain').addEventListener('click', () => { if (mz.ws.length) mzStep(mzMemo() ? mz.p : 'memoria'); });   /* la misma etapa, otra vez */""")
rep("""  $('mzVozAg').addEventListener('click', () => { if (mz.ws.length) mzStep('memoria'); });""",
"""  $('mzVozAg').addEventListener('click', () => { if (mz.ws.length) mzStep('voz'); });""")
rep("""  $('mzVoz').hidden = !MZ_SR;                           /* sin reconocimiento de voz (Firefox), no se ofrece */""",
"""  $('mzVoz').hidden = !MZ_SR;                           /* sin reconocimiento de voz (Firefox), no se ofrece */
  $('mzSeg').querySelector('[data-p="voz"]').hidden = !MZ_SR; $('mzSeg').classList.toggle('mz-5', !!MZ_SR);""")

# ---------- HTML y CSS ----------
rep("""<span class="mz-s" aria-hidden="true">Memoria</span></button>
      </div>""",
"""<span class="mz-s" aria-hidden="true">Memoria</span></button>
        <button type="button" data-p="voz" aria-pressed="false" aria-label="En voz alta"><span class="mz-l">En voz alta</span><span class="mz-s" aria-hidden="true">Voz</span></button>
      </div>""")
rep(""".mz-seg { grid-template-columns: repeat(4, minmax(0, 1fr)); }""",
""".mz-seg { grid-template-columns: repeat(4, minmax(0, 1fr)); }
.mz-seg.mz-5 { grid-template-columns: repeat(5, minmax(0, 1fr)); }
.mz-seg button[hidden] { display: none; }
/* las dos etapas de memoria: «De memoria» solo escribe las iniciales; «En voz alta» solo el micrófono */
.mz-mem:not(.mz-ov) .mz-voz { display: none; }
.mz-mem.mz-ov #mzType > .mz-in, .mz-mem.mz-ov #mzType > .mz-row { display: none; }
.mz-mem.mz-ov .mz-voz { margin-top: 0; padding-top: 0; border-top: 0; }""")


# mzFit: lo de abajo se mide también como en «En voz alta» (el micrófono y su nota), para que nada tape el texto
rep("""    for (const id of focus ? ids : [null]) {           /* lo más alto de abajo, en cualquiera de los pasos (en la configuración no hay pasos) */
      for (const k of ids) $(k).hidden = k !== id;
      below = Math.max(below, $('mzBody').getBoundingClientRect().bottom - tx.getBoundingClientRect().bottom);
    }""",
"""    const mem = $('mzMem'), ov = mem.classList.contains('mz-ov');
    for (const id of focus ? [...ids, 'voz'] : [null]) {   /* lo más alto de abajo, en cualquiera de los pasos (en la configuración no hay pasos) */
      for (const k of ids) $(k).hidden = k !== (id === 'voz' ? 'mzMem' : id);
      mem.classList.toggle('mz-ov', id === 'voz' || (id !== 'mzMem' && ov));
      below = Math.max(below, $('mzBody').getBoundingClientRect().bottom - tx.getBoundingClientRect().bottom);
    }
    mem.classList.toggle('mz-ov', ov);""")
rep("/* el consejo: el lugar del más largo de los cuatro (el texto no se mueve) */", "/* el consejo: el lugar del más largo de todos (el texto no se mueve) */")

# ---------- versión y novedades ----------
rep("  version: 99, fecha: '8 de diciembre de 2026',", "  version: 100, fecha: '9 de diciembre de 2026',")
rep("""    ['Controles a mano:', ' al practicar en Memorizar, los controles se esconden solos la primera vez; si tocas la pantalla para verlos, ya se quedan, y otro toque los oculta.']""",
"""    ['En voz alta, al final:', ' en Memorizar, después de «De memoria» (escribir la primera letra de cada palabra) viene una etapa aparte para decirlo con el micrófono.']""")
open(out, 'w', encoding='utf-8').write(s)
print('ok')
