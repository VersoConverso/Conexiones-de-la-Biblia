r"""v74: Memorizar: «Editar el texto del pasaje» (antes «Cambiar el texto»); al escuchar, la velocidad ahí mismo (la de la
bocina); la pantalla completa ya no usa la del navegador (sin su aviso), y a los 3 segundos se esconden los pasos, el
consejo y los botones (queda «Salir» y una rayita abajo para traerlos). Datos: en la BES, Apocalipsis 1:11 y diez
versículos de los profetas ya no pintan de rojo «que decía:» o «Así dice el Señor:» (data/rojo.txt)."""
import os
W = '..'
s = open(f'{W}/index.v73_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

rep("""  version: 73, fecha: '2 de diciembre de 2026',""", """  version: 74, fecha: '2 de diciembre de 2026',""")

# ---------- 1. «Editar el texto del pasaje» ----------
rep("""<span>Cambiar el texto</span></button>""", """<span>Editar el texto del pasaje</span></button>""")
rep("""'. Puedes escribirlo con «Cambiar el texto».'""", """'. Puedes escribirlo con «Editar el texto del pasaje».'""")
rep("""   «Cambiar el texto»: el suyo (por ejemplo, de otra versión), que se guarda con el versículo; «Volver al texto de…» lo quita. */""",
    """   «Editar el texto del pasaje»: el suyo (por ejemplo, de otra versión), que se guarda con el versículo; «Volver al texto
   de…» lo quita. */""")

# ---------- 2. la velocidad, mientras se escucha ----------
rep("""      <button class="btn pri" type="button" data-go="ocultar"><span>Ocultar palabras</span><span aria-hidden="true">→</span></button>
    </div>""", """      <button class="btn pri" type="button" data-go="ocultar"><span>Ocultar palabras</span><span aria-hidden="true">→</span></button>
      <div class="seg mz-rates" id="mzRates" role="group" aria-label="Velocidad de la voz" hidden></div>
    </div>""")
rep("""function mzListenUi() { const b = $('mzListen'); b.setAttribute('aria-pressed', String(mz.talk)); b.querySelector('span').textContent = mz.talk ? 'Detener' : 'Escuchar'; }""",
    """function mzListenUi() { const b = $('mzListen'); b.setAttribute('aria-pressed', String(mz.talk)); b.querySelector('span').textContent = mz.talk ? 'Detener' : 'Escuchar'; mzRatesUi(); }
function mzRatesUi() {                                  /* las velocidades de la bocina, solo mientras se escucha */
  const box = $('mzRates');
  box.hidden = !mz.talk;
  if (!box.firstChild) for (const [r, name] of TTS_SPEEDS) {
    const b = el('button', null, r + '×'); b.type = 'button'; b.dataset.rate = String(r);
    b.setAttribute('aria-label', 'Velocidad ' + r + '×, ' + name); b.title = 'Velocidad ' + r + '× (' + name + ')';
    box.append(b);
  }
  for (const b of box.children) b.setAttribute('aria-pressed', String(+b.dataset.rate === TTS.rate));
}""")
rep("""  if (!TTS.voice) ttsPickVoice();
  const ref = ttsRef(mz.it.v, mz.it.x) + '.', parts = [ref, ...ttsChunks(mz.plain), ref], g = ++mz.gen;   /* la cita, al principio y al final */
  let i = 0;
  const say = () => {
    if (g !== mz.gen) return;
    if (i >= parts.length) { mz.talk = false; mzListenUi(); return; }
    const u = new SpeechSynthesisUtterance(parts[i++]);""", """  if (!TTS.voice) ttsPickVoice();
  const ref = ttsRef(mz.it.v, mz.it.x) + '.';
  mzSay([ref, ...ttsChunks(mz.plain), ref], 0);        /* la cita, al principio y al final */
}
function mzSay(parts, from) {                           /* decir parts desde from, con la velocidad de ahora */
  const g = ++mz.gen;
  let i = from;
  mz.parts = parts;
  const say = () => {
    if (g !== mz.gen) return;
    if (i >= parts.length) { mz.talk = false; mzListenUi(); return; }
    mz.at = i;
    const u = new SpeechSynthesisUtterance(parts[i++]);""")
rep(""".mz-prog { flex: 1 1 auto; text-align: right; color: var(--ink-2); font-size: 13.5px; font-variant-numeric: tabular-nums; }""",
    """.mz-prog { flex: 1 1 auto; text-align: right; color: var(--ink-2); font-size: 13.5px; font-variant-numeric: tabular-nums; }
.mz-rates { flex: 1 0 100%; grid-template-columns: repeat(5, minmax(0, 1fr)); }   /* la velocidad, mientras se escucha */
.mz-rates[hidden] { display: none; }
.mz-rates button { height: 32px; padding: 0 2px; font-size: 13.5px; font-variant-numeric: tabular-nums; }""")

# ---------- 3. pantalla completa: sin la del navegador, y los controles se esconden solos ----------
rep("""    </div>
  </div>
</div>
</dialog>
<dialog class="src rep" id="repDlg\"""", """    </div>
    <button class="mz-wake" type="button" id="mzWake" aria-label="Mostrar los controles" title="Mostrar los controles"></button>
  </div>
</div>
</dialog>
<dialog class="src rep" id="repDlg\"""")
rep("""/* pantalla completa, sin distracciones: solo los pasos, el consejo, el texto y sus botones */
.mz-box:fullscreen { overflow-y: auto; overscroll-behavior: contain; background: var(--surface); }
.mz-box::backdrop { background: var(--surface); }
""", """/* pantalla completa, sin distracciones: solo los pasos, el consejo, el texto y sus botones (en toda la ventana) */
""")
rep(""".mzd.mz-meas #mzTx { margin-bottom: 4px !important; }""", """.mzd.mz-meas #mzTx { margin-bottom: 4px !important; }
/* a los pocos segundos se esconde todo menos el texto y «Salir»; la rayita de abajo lo trae otra vez */
.mzd.mz-focus :is(#mzSeg, #mzTip, #mzLeer, #mzOcultar, #mzLetras, #mzMem) { transition: opacity 0.4s ease; }
.mzd.mz-focus.mz-calm :is(#mzSeg, #mzTip, #mzLeer, #mzOcultar, #mzLetras, #mzMem) { opacity: 0; pointer-events: none; }
.mz-wake { display: none; }
.mzd.mz-focus.mz-calm .mz-wake { display: grid; place-items: center; position: fixed; z-index: 3; left: 50%; bottom: calc(4px + env(safe-area-inset-bottom, 0px)); width: 120px; height: 40px; margin-left: -60px; padding: 0; border: 0; border-radius: 20px; background: none; cursor: pointer; }
.mz-wake::before { content: ""; width: 48px; height: 5px; border-radius: 3px; background: var(--axis); }
.mz-wake:hover::before { background: var(--ink-2); }
.mz-wake:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }
@media (prefers-reduced-motion: reduce) { .mzd.mz-focus :is(#mzSeg, #mzTip, #mzLeer, #mzOcultar, #mzLetras, #mzMem) { transition: none; } }""")
rep("""/* ---- pantalla completa, sin distracciones ----
   El botón junto al consejo deja solo los pasos, el consejo, el texto y sus botones, en toda la pantalla (sin las barras
   del navegador, donde se puede), con la letra aún más grande. Se sale con el mismo botón, con «atrás» o Esc; al cerrar
   la ventana, también. Al pasar al siguiente de «Repasar los de hoy», sigue así. */""",
    """/* ---- pantalla completa, sin distracciones ----
   El botón junto al consejo deja solo los pasos, el consejo, el texto y sus botones, en toda la ventana, con la letra aún
   más grande. No usa la pantalla completa del navegador (que siempre muestra su aviso para salir). A los 3 segundos sin
   tocarlos se desvanecen los pasos, el consejo y los botones (el texto y «Salir» se quedan); la rayita de abajo (o mover el
   ratón, o Tab) los trae otra vez. Con el resultado de «De memoria» a la vista no se esconden. Se sale con el mismo botón,
   con «atrás» o Esc; al cerrar la ventana, también. Al pasar al siguiente de «Repasar los de hoy», sigue así. */
const MZ_CALM_MS = 3000;
function mzCalm(on) { $('mzDlg').classList.toggle('mz-calm', !!on); }
function mzWake() {                                     /* los controles a la vista, y contar otra vez */
  clearTimeout(mz.calmT); mzCalm(false);
  if (!mzFocusOn() || (mz.p === 'memoria' && !$('mzRes').hidden)) return;
  mz.calmT = setTimeout(() => { if (mzFocusOn() && !(mz.p === 'memoria' && !$('mzRes').hidden)) mzCalm(true); }, MZ_CALM_MS);
}""")
rep("""  if (on) { if (document.fullscreenEnabled && box.requestFullscreen) box.requestFullscreen({ navigationUI: 'hide' }).catch(() => { /* sin pantalla completa: solo la vista */ }); }
  else if (document.fullscreenElement === box) document.exitFullscreen().catch(() => { /* ya había salido */ });
  mzVW = 0; requestAnimationFrame(() => mzFit());""", """  if (on) mzWake(); else { clearTimeout(mz.calmT); mzCalm(false); }
  requestAnimationFrame(() => mzFit());""")
rep("""  const d = $('mzDlg'), box = $('mzBox'), b = $('mzFull');
  if (on === mzFocusOn()) return;""", """  const d = $('mzDlg'), b = $('mzFull');
  if (on === mzFocusOn()) return;""")
rep("""  document.addEventListener('fullscreenchange', () => {
    if (document.fullscreenElement === $('mzBox')) mz.fs = true;
    else if (mz.fs) { mz.fs = false; mzFocus(false); }   /* salió de la pantalla completa («atrás» o Esc): también de la vista */
    if (!d.open) return;
    mzVW = 0; requestAnimationFrame(() => requestAnimationFrame(mzFit)); setTimeout(mzFit, 400);
  });""", """  $('mzWake').addEventListener('click', () => mzWake());
  d.addEventListener('pointerdown', (e) => {            /* tocar un control: siguen a la vista otros 3 segundos */
    if (mzFocusOn() && !d.classList.contains('mz-calm') && e.target.closest && e.target.closest('#mzSeg, .mz-tiprow, #mzLeer, #mzOcultar, #mzLetras, #mzMem')) mzWake();
  });
  d.addEventListener('pointermove', (e) => {            /* con ratón, moverlo los trae */
    if (e.pointerType !== 'mouse' || !mzFocusOn()) return;
    const t = performance.now(); if (t - (mz.wakeAt || 0) < 300) return;
    mz.wakeAt = t; mzWake();
  });
  d.addEventListener('keydown', (e) => { if (e.key === 'Tab' && mzFocusOn()) mzWake(); });
  $('mzRates').addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('[data-rate]'); if (!b) return;
    TTS.rate = +b.dataset.rate;
    try { localStorage.setItem(TTS_RATE_KEY, String(TTS.rate)); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ }
    ttsUi(); mzRatesUi();
    if (mz.talk && mz.parts) mzSay(mz.parts, Math.max(0, mz.at || 0));   /* la frase de ahora, ya con la nueva velocidad */
  });""")
# los controles a la vista al cambiar de paso, al empezar otra vez y con el resultado
rep("""  if (p === 'memoria' && ok) mzRound(); else $('mzIn').blur();
}""", """  if (p === 'memoria' && ok) mzRound(); else $('mzIn').blur();
  if (mzFocusOn()) mzWake();
}""")
rep("""  mzMeta();
  requestAnimationFrame(() => { try { $('mzRes').scrollIntoView({ block: 'nearest' }); } catch (_) { /* sin desplazar */ } });
}""", """  mzMeta();
  if (mzFocusOn()) mzWake();                            /* el resultado: a la vista (no se esconde) */
  requestAnimationFrame(() => { try { $('mzRes').scrollIntoView({ block: 'nearest' }); } catch (_) { /* sin desplazar */ } });
}""")
rep("""  try { inp.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
}
function mzProg() {""", """  try { inp.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
  if (mzFocusOn()) mzWake();
}
function mzProg() {""")

# ---------- novedades ----------
rep("""    ['Memorizar, en grande:', ' la letra del pasaje crece hasta llenar la ventana, igual en todos los pasos. Nunca baja de tu tamaño de letra: si un pasaje largo no cabe, sigue abajo.'],
    ['Pantalla completa:', ' en Memorizar, el botón junto al consejo deja solo los pasos, el texto y sus botones, con la letra aún más grande. Se sale con el mismo botón o con «atrás».'],
    ['También en Memorizar:', ' − y + para varios versículos seguidos, la cita al final y «Cambiar el texto» para usar otra versión.']""",
    """    ['Pantalla completa, sin distracciones:', ' en Memorizar, a los pocos segundos se esconden los pasos, el consejo y los botones; la rayita de abajo los trae otra vez. Ya no sale el aviso del navegador.'],
    ['Memorizar:', ' al escuchar, la velocidad está ahí mismo; y «Editar el texto del pasaje» (antes «Cambiar el texto») para aprenderlo de otra versión.'],
    ['Palabras en rojo:', ' en la BES, Apocalipsis 1:11 y diez versículos de los profetas ya no pintan de rojo «que decía:» o «Así dice el Señor:».']""")

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
