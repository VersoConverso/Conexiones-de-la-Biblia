"""v52: la flecha para ir arriba.
En textos largos (más de tres pantallas), al subir con el dedo, la rueda o el teclado aparece unos segundos una flecha
abajo a la derecha que lleva hasta arriba de la página. No sale cuando la página se mueve sola (la voz, «Continuar»,
un enlace) ni en la primera pantalla; se va al bajar o a los 3 segundos."""
import os
W = '..'
s = open(f'{W}/index.v51_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

# ---------- estilos ----------
rep('''body.tts-on .toast { bottom: calc(84px + env(safe-area-inset-bottom, 0px)); }''', '''body.tts-on .toast { bottom: calc(84px + env(safe-area-inset-bottom, 0px)); }
/* ---------- la flecha para ir arriba (debajo del aviso, encima de la voz) ---------- */
.totop { position: fixed; right: calc(16px + env(safe-area-inset-right, 0px)); bottom: calc(18px + env(safe-area-inset-bottom, 0px)); z-index: 65; display: grid; place-items: center; width: 48px; height: 48px; padding: 0; border: 0; border-radius: 50%; background: var(--ink); color: var(--surface); box-shadow: 0 4px 14px rgba(0, 0, 0, 0.28); cursor: pointer; opacity: 0; visibility: hidden; transform: translateY(10px); transition: opacity 0.18s, transform 0.18s, visibility 0s linear 0.18s; }
.totop.on { opacity: 1; visibility: visible; transform: none; transition: opacity 0.18s, transform 0.18s; }
.totop svg { width: 22px; height: 22px; fill: none; stroke: currentColor; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; }
.totop:focus-visible { outline: 3px solid var(--focus); outline-offset: 3px; }
body.tts-on .totop { bottom: calc(84px + env(safe-area-inset-bottom, 0px)); }
@media print { .totop { display: none; } }''')

# ---------- el botón ----------
rep('''<div class="toast" id="toast" role="status" aria-live="polite" hidden></div>''',
    '''<div class="toast" id="toast" role="status" aria-live="polite" hidden></div>
<button type="button" class="totop" id="toTop" aria-label="Ir arriba" title="Ir arriba"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6 4.5h12"/><path d="M12 20V9.5"/><path d="M7 14l5-5 5 5"/></svg></button>''')

# ---------- el código ----------
rep('''/* ---------- continuar donde te quedaste ----------''', '''/* ---------- la flecha para ir arriba ----------
   En textos largos (más de tres pantallas), al subir con el dedo, la rueda o el teclado aparece unos segundos una flecha
   abajo a la derecha que lleva hasta arriba de la página. No sale cuando la página se mueve sola (la voz, «Continuar»,
   un enlace) ni en la primera pantalla; se va al bajar o a los 3 segundos. */
const TT = { y: 0, up: 0, down: 0, t: 0, inp: -1e9, q: false, busy: 0 };
function toTopSet(on) {
  const b = $('toTop'); clearTimeout(TT.t);
  if (on) { b.classList.add('on'); TT.t = setTimeout(() => toTopSet(false), 3000); }
  else b.classList.remove('on');
}
function toTopCheck() {
  TT.q = false;
  const y = scrollY, d = y - TT.y, h = innerHeight, on = $('toTop').classList.contains('on');
  TT.y = y;
  if (TT.busy) { if (y <= 2 || performance.now() > TT.busy) TT.busy = 0; else return; }   /* subiendo con la flecha */
  if (y < h || document.documentElement.scrollHeight < h * 3) { TT.up = TT.down = 0; if (on) toTopSet(false); return; }
  if (d < 0) {
    TT.down = 0; TT.up -= d;
    if (TT.up >= 30 && performance.now() - TT.inp < 1200) toTopSet(true);   /* solo si es la persona la que sube */
  } else if (d > 0) {
    TT.up = 0; TT.down += d;
    if (TT.down >= 30 && on) toTopSet(false);
  }
}
function wireToTop() {
  const b = $('toTop'), inp = () => { TT.inp = performance.now(); };
  window.addEventListener('wheel', inp, { passive: true });
  window.addEventListener('touchmove', inp, { passive: true });
  window.addEventListener('keydown', (e) => {          /* las teclas que suben la página (no dentro de un cuadro o un botón) */
    const t = e.target, ctl = t && t.closest && t.closest('input, textarea, select, button, a, [role="button"], [contenteditable]');
    if (!ctl && (e.key === 'ArrowUp' || e.key === 'PageUp' || e.key === ' ')) inp();
  });
  TT.y = scrollY;
  window.addEventListener('scroll', () => { if (!TT.q) { TT.q = true; requestAnimationFrame(toTopCheck); } }, { passive: true });
  b.addEventListener('click', () => {
    toTopSet(false); b.blur(); TT.busy = performance.now() + 2500; TT.up = 0;
    window.scrollTo({ top: 0, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  });
  b.addEventListener('pointerenter', () => clearTimeout(TT.t));          /* con el ratón encima no se va */
  b.addEventListener('pointerleave', () => { if (b.classList.contains('on')) toTopSet(true); });
}

/* ---------- continuar donde te quedaste ----------''')
rep('''wireSources(); wireReport(); wireMk(); wireSize();''', '''wireSources(); wireReport(); wireMk(); wireToTop(); wireSize();''')

# ---------- consejos ----------
rep("""  id: '2026-11-30.5', fecha: '30 de noviembre de 2026',
  consejos: [
    ['Nuevo: notas y marcadores.', ' En Lectura, toca el número de un versículo; en Estudio, el marcador junto a su cita. Elige un color o escribe una nota.'],
    ['«Mis notas y marcadores»,', ' en el menú ⋮ y al abrir la página, reúne todo lo que marcaste: búscalo, fíltralo por color y toca uno para ir a él.'],
    ['Guarda una copia:', ' se guardan solo en este dispositivo. En «Mis notas y marcadores», «Guardar copia» te permite pasarlas a otro teléfono.']
  ]""", """  id: '2026-11-30.6', fecha: '30 de noviembre de 2026',
  consejos: [
    ['Nuevo: notas y marcadores.', ' En Lectura, toca el número de un versículo; en Estudio, el marcador junto a su cita. Elige un color o escribe una nota; todo queda en «Mis notas y marcadores» (menú ⋮).'],
    ['Guarda una copia:', ' tus notas se guardan solo en este dispositivo. En «Mis notas y marcadores», «Guardar copia» te permite pasarlas a otro teléfono.'],
    ['Para volver arriba:', ' en textos largos, al subir aparece por unos segundos una flecha abajo a la derecha. Tócala y llegas al principio de la página.']
  ]""")

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
