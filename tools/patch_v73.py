r"""v73: en Memorizar, la letra del pasaje crece hasta llenar la ventana (sin bajar de la letra que se lee en la página, la de
«Aa»; un pasaje largo que no cabe ni así sigue abajo), igual en todos los pasos; y «Pantalla completa», sin distracciones:
solo los pasos, el consejo, el texto y sus botones, con la letra aún más grande (se sale con el mismo botón o con «atrás»)."""
import os
W = '..'
s = open(f'{W}/index.v72_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

rep("""  version: 72, fecha: '2 de diciembre de 2026',""", """  version: 73, fecha: '2 de diciembre de 2026',""")

# ---------- el marcado: una caja dentro de la ventana (lo que se pone en pantalla completa) y el botón junto al consejo ----------
FS_IN = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/></svg>'
rep("""<dialog class="src mzd" id="mzDlg" aria-labelledby="mzTitle">
  <div class="src-head">""", """<dialog class="src mzd" id="mzDlg" aria-labelledby="mzTitle">
<div class="mz-box" id="mzBox">
  <div class="src-head">""")
rep("""  <div class="src-body">
    <p class="mz-meta" id="mzMeta"></p>""", """  <div class="src-body" id="mzBody">
    <p class="mz-meta" id="mzMeta"></p>""")
rep("""    <p class="mz-tip" id="mzTip"></p>
    <div class="mz-tx" id="mzTx"></div>""", """    <div class="mz-tiprow"><p class="mz-tip" id="mzTip"></p><button class="src-x mz-fs" type="button" id="mzFull" aria-pressed="false" aria-label="Pantalla completa, sin distracciones" title="Pantalla completa, sin distracciones">""" + FS_IN + """</button></div>
    <div class="mz-tx" id="mzTx"></div>""")
rep("""    </div>
  </div>
</dialog>
<dialog class="src rep" id="repDlg\"""", """    </div>
  </div>
</div>
</dialog>
<dialog class="src rep" id="repDlg\"""")

# ---------- estilo ----------
rep(""".src-body .mz-tip { margin: 10px 2px 0; color: var(--ink-2); font-size: 13.5px; line-height: 1.45; }""",
    """.src-body .mz-tip { margin: 10px 2px 0; color: var(--ink-2); font-size: 13.5px; line-height: 1.45; }
.mz-tiprow { display: flex; align-items: flex-start; gap: 10px; margin: 10px 0 0 2px; }   /* el consejo y, a su lado, «Pantalla completa» */
.src-body .mz-tiprow .mz-tip { flex: 1 1 auto; min-width: 0; margin: 0; padding-top: 3px; }
.mz-fs { flex: none; width: 36px; height: 36px; color: var(--ink); }
.mz-fs svg { display: block; width: 20px; height: 20px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.mz-fs:focus-visible { outline: 2px solid var(--focus); outline-offset: 1px; }
/* pantalla completa, sin distracciones: solo los pasos, el consejo, el texto y sus botones */
.mz-box:fullscreen { overflow-y: auto; overscroll-behavior: contain; background: var(--surface); }
.mz-box::backdrop { background: var(--surface); }
.mzd.mz-focus { width: 100%; max-width: none; height: 100%; max-height: none; margin: 0; border: 0; border-radius: 0; box-shadow: none; }
.mzd.mz-focus :is(.src-head, #mzMeta, #mzOpts, #mzEd) { display: none; }
.mzd.mz-focus .mz-box { display: flex; flex-direction: column; min-height: 100%; }
.mzd.mz-focus .src-body { flex: 1 0 auto; display: flex; flex-direction: column; width: 100%; max-width: 980px; margin: 0 auto; padding-top: 14px; }
.mzd.mz-focus .src-body > * { flex: none; }
.mzd.mz-focus #mzTx { margin-bottom: auto; }   /* el texto arriba; sus botones (y lo de escribir), abajo */
.mzd.mz-meas .mz-box { min-height: 0 !important; }   /* al medir (mzFit): lo que ocupa, sin estirarse */
.mzd.mz-meas .src-body { flex: none !important; }
.mzd.mz-meas #mzTx { margin-bottom: 4px !important; }""")
rep(""".mz-tx { margin: 10px 0 4px; font: 400 calc(20px * var(--fs))/1.85 var(--font-display); overflow-wrap: break-word; }""",
    """.mz-tx { margin: 10px 0 4px; font: 400 calc(20px * var(--fs))/1.6 var(--font-display); overflow-wrap: break-word; }   /* el tamaño lo ajusta mzFit */""")

rep(""".mzd.mz-editing :is(#mzSeg, #mzTip, #mzTx, #mzLeer, #mzOcultar, #mzLetras, #mzMem, #mzOpts) { display: none; }""",
    """.mzd.mz-editing :is(#mzSeg, .mz-tiprow, #mzTx, #mzLeer, #mzOcultar, #mzLetras, #mzMem, #mzOpts) { display: none; }""")

# ---------- el código ----------
rep("""/* escuchar el pasaje con la voz y la velocidad de «Escuchar» */""", r"""/* ---- la letra del pasaje: lo más grande que quepa ----
   Se busca el tamaño más grande con el que el pasaje, con lo de arriba (la cita y los pasos; en pantalla completa, solo
   los pasos y el consejo) y los botones de abajo, cabe en la pantalla sin desplazarse. Se aparta lo más alto de los
   botones de los cuatro pasos, para que la letra no cambie de un paso a otro (las opciones de «Leer» quedan debajo, si no
   caben). Nunca baja de la letra que se lee en la página (la de «Aa»): si un pasaje largo no cabe ni así, se queda en
   esa y el texto sigue abajo. El alto de la pantalla es el más alto visto con ese ancho: al abrirse el teclado, la letra
   no cambia. */
let mzVW = 0, mzVH = 0;
function mzScreenH() {
  if (innerWidth !== mzVW) { mzVW = innerWidth; mzVH = 0; }
  return (mzVH = Math.max(mzVH, innerHeight));
}
function mzFit() {
  const d = $('mzDlg'), tx = $('mzTx'), box = $('mzBox');
  if (!d.open || !mz.it || !mz.ws || !mz.ws.length || d.classList.contains('mz-editing')) return;
  const full = document.fullscreenElement === box, focus = d.classList.contains('mz-focus'), sc = full ? box : d;
  const fsv = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--fs')) || 1;
  const floor = (innerWidth <= 480 ? 17 : 18) * fsv, cap = floor * (focus ? 3.6 : 2.6);   /* la letra de la página (Lectura), y el tope */
  const H = full ? box.clientHeight : mzScreenH() - (focus ? 0 : 22);   /* la ventana: hasta 20 px menos que la pantalla, y su borde */
  const ids = ['mzLeer', 'mzOcultar', 'mzLetras', 'mzMem'], keep = [...ids, 'mzOpts', 'mzType', 'mzRes'].map((id) => [$(id), $(id).hidden]);
  try {
    d.classList.add('mz-meas');                        /* sin estirarse (en pantalla completa, los botones van abajo) */
    tx.style.overflowWrap = 'normal';                  /* para notar una palabra que no quepa a lo ancho */
    $('mzOpts').hidden = true; $('mzType').hidden = false; $('mzRes').hidden = true;
    const org = sc.getBoundingClientRect().top + sc.clientTop - sc.scrollTop;
    const above = tx.getBoundingClientRect().top - org;
    let below = 0;
    for (const id of ids) {                             /* lo más alto de abajo, en cualquiera de los pasos */
      for (const k of ids) $(k).hidden = k !== id;
      below = Math.max(below, $('mzBody').getBoundingClientRect().bottom - tx.getBoundingClientRect().bottom);
    }
    const room = H - above - below;
    const fits = (f) => { tx.style.fontSize = f + 'px'; return tx.offsetHeight <= room && tx.scrollWidth <= tx.clientWidth + 1; };
    let f = floor;
    if (fits(cap)) f = cap;
    else if (fits(floor)) { let lo = floor, hi = cap; for (let i = 0; i < 12; i++) { const m = (lo + hi) / 2; if (fits(m)) lo = m; else hi = m; } f = lo; }
    tx.style.fontSize = Math.floor(f * 4) / 4 + 'px';
  } finally {
    for (const [e, h] of keep) e.hidden = h;
    tx.style.overflowWrap = ''; d.classList.remove('mz-meas');
  }
}
/* ---- pantalla completa, sin distracciones ----
   El botón junto al consejo deja solo los pasos, el consejo, el texto y sus botones, en toda la pantalla (sin las barras
   del navegador, donde se puede), con la letra aún más grande. Se sale con el mismo botón, con «atrás» o Esc; al cerrar
   la ventana, también. Al pasar al siguiente de «Repasar los de hoy», sigue así. */
const MZ_FS_IN = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/></svg>';
const MZ_FS_OUT = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 4v5H4M20 9h-5V4M15 20v-5h5M4 15h5v5"/></svg>';
const mzFocusOn = () => $('mzDlg').classList.contains('mz-focus');
function mzFocus(on) {
  const d = $('mzDlg'), box = $('mzBox'), b = $('mzFull');
  if (on === mzFocusOn()) return;
  d.classList.toggle('mz-focus', on);
  const t = on ? 'Salir de la pantalla completa' : 'Pantalla completa, sin distracciones';
  b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', t); b.title = t; b.innerHTML = on ? MZ_FS_OUT : MZ_FS_IN;
  if (on) { if (document.fullscreenEnabled && box.requestFullscreen) box.requestFullscreen({ navigationUI: 'hide' }).catch(() => { /* sin pantalla completa: solo la vista */ }); }
  else if (document.fullscreenElement === box) document.exitFullscreen().catch(() => { /* ya había salido */ });
  mzVW = 0; requestAnimationFrame(() => mzFit());
}
/* escuchar el pasaje con la voz y la velocidad de «Escuchar» */""")
# al abrir (o al cambiar el texto): ajustar la letra
rep("""  const go = () => { if (!d.open || mz.it !== it) return; mzBuild(); mzNavSync(); mzOptsSync(); mzStep(o.step || (it.n ? 'memoria' : 'leer')); };""",
    """  const go = () => {
    if (!d.open || mz.it !== it) return;
    mzBuild(); mzNavSync(); mzOptsSync(); mzStep(o.step || (it.n ? 'memoria' : 'leer')); mzFit();
    if (document.fonts && document.fonts.status !== 'loaded') document.fonts.ready.then(() => { if (mz.it === it) mzFit(); });
  };""")
rep("""  stDlgShow(d); d.scrollTop = 0;
  const go = () => {""", """  stDlgShow(d); d.scrollTop = 0; $('mzBox').scrollTop = 0;
  const go = () => {""")
rep("""function mzRebuild() { mzHush(); mzBuild(); mzOptsSync(); mzStep('leer'); }""",
    """function mzRebuild() { mzHush(); mzBuild(); mzOptsSync(); mzStep('leer'); mzFit(); }""")
# cerrar: primero salir de la pantalla completa
rep("""  $('mzX').addEventListener('click', () => stDlgHide(d));""", """  $('mzX').addEventListener('click', () => { mzFocus(false); stDlgHide(d); });""")
rep("""    if (nx && mzLoad().includes(nx)) mzOpen(nx, { queue: mz.queue }); else stDlgHide(d);""",
    """    if (nx && mzLoad().includes(nx)) mzOpen(nx, { queue: mz.queue }); else { mzFocus(false); stDlgHide(d); }""")
rep("""  d.addEventListener('close', () => { mzHush(); $('mzIn').blur(); mz.queue = []; if (li.open) mzListRender(); mzHomeSync(); });""",
    """  d.addEventListener('close', () => { mzFocus(false); mzHush(); $('mzIn').blur(); mz.queue = []; if (li.open) mzListRender(); mzHomeSync(); });
  $('mzFull').addEventListener('click', () => {
    mzFocus(!mzFocusOn());
    if (mz.p === 'memoria' && !mz.done) try { inp.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }   /* de memoria: seguir escribiendo */
  });
  document.addEventListener('fullscreenchange', () => {
    if (document.fullscreenElement === $('mzBox')) mz.fs = true;
    else if (mz.fs) { mz.fs = false; mzFocus(false); }   /* salió de la pantalla completa («atrás» o Esc): también de la vista */
    if (!d.open) return;
    mzVW = 0; requestAnimationFrame(() => requestAnimationFrame(mzFit)); setTimeout(mzFit, 400);
  });
  window.addEventListener('resize', () => {             /* otro ancho (girar el teléfono) o más alto: otra vez; el teclado, no */
    if (!d.open) return;
    const w = mzVW, h = mzVH; mzScreenH();
    if (mzVW !== w || mzVH !== h) requestAnimationFrame(mzFit);
  });""")
rep("""  d.addEventListener('cancel', (e) => { if (!$('mzEd').hidden) { e.preventDefault(); mzEdClose(); } });   /* Esc: primero cierra el texto */""",
    """  d.addEventListener('cancel', (e) => {                /* Esc: primero cierra el texto o sale de la pantalla completa */
    if (!$('mzEd').hidden) { e.preventDefault(); mzEdClose(); }
    else if (mzFocusOn()) { e.preventDefault(); mzFocus(false); }
  });""")

# ---------- novedades ----------
rep("""    ['Memorizar, con más opciones:', ' varios versículos seguidos (con − y +), la cita al final para memorizarla también, y «Cambiar el texto» para aprenderlo de otra versión. Al escucharlo, la cita se dice al principio y al final.'],
    ['La hoja del versículo:', ' «Escribir una nota», «Agregar a un estudio» y «Memorizar», en una fila pareja.'],
    ['Ver todas o solo los versículos:', ' al mostrar u ocultar todas las conexiones o los textos, lo que estabas viendo se queda en su lugar.']""",
    """    ['Memorizar, en grande:', ' la letra del pasaje crece hasta llenar la ventana, igual en todos los pasos. Nunca baja de tu tamaño de letra: si un pasaje largo no cabe, sigue abajo.'],
    ['Pantalla completa:', ' en Memorizar, el botón junto al consejo deja solo los pasos, el texto y sus botones, con la letra aún más grande. Se sale con el mismo botón o con «atrás».'],
    ['También en Memorizar:', ' − y + para varios versículos seguidos, la cita al final y «Cambiar el texto» para usar otra versión.']""")

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
