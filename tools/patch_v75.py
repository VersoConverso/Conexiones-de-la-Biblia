r"""v75: Memorizar: los botones de abajo en tres partes iguales (icono arriba y nombre abajo; si no caben, solo los iconos):
la bocina (sin texto; mientras lee, el icono de detener) y su velocidad («1×», que abre las cinco); al centro «Iniciar»
(sin distracciones; ya así, «Regresar»); a la derecha, el paso siguiente («Regresar» y «Listo» en «De memoria»). Sin el
botón de arriba a la derecha. Sin distracciones: una rayita arriba, igual que la de abajo. La voz dice la cita solo al
final. − y + y «Memorizar también la cita» ya no llevan la ventana hasta arriba."""
import os, re
W = '..'
s = open(f'{W}/index.v74_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)
def cut(a_mark, b_mark, new, must=()):
    """cambia lo que va de a_mark (incluido) hasta b_mark (sin incluir)"""
    global s
    assert s.count(a_mark) == 1, a_mark[:60]
    a = s.index(a_mark); b = s.index(b_mark, a)   # el primero después
    old = s[a:b]
    for m in must: assert old.count(m) == 1, m
    s = s[:a] + new + s[b:]
    return old

rep("""  version: 74, fecha: '2 de diciembre de 2026',""", """  version: 75, fecha: '2 de diciembre de 2026',""")

SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
I_SPK = '<path class="f" d="M4 9.5h3.5L12 6v12l-4.5-3.5H4z"/><path d="M15.5 9.5a3.5 3.5 0 0 1 0 5"/><path d="M18 7a7 7 0 0 1 0 10"/>'
I_FSIN = '<path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/>'
I_FWD = '<path d="M5 12h14M13 6l6 6-6 6"/>'
I_BACK = '<path d="M19 12H5M11 6l-6 6 6 6"/>'
I_OK = '<path d="M5 12.5l4.5 4.5L19 7.5"/>'

# ---------- 1. el marcado: sin el botón de arriba; abajo, lo de cada paso y los controles ----------
cut('    <div class="mz-tiprow">', '    <div class="mz-opts" id="mzOpts" hidden>',
    """    <p class="mz-tip" id="mzTip"></p>
    <div class="mz-tx" id="mzTx"></div>
""", must=('id="mzFull"', 'id="mzLeer"', 'id="mzRates"', 'id="mzTx"'))

old = cut('    <div id="mzOcultar" hidden>', '  </div>\n</div>\n',
          'FOOT', must=('id="mzLetras"', 'id="mzMem"', 'id="mzOk"', 'id="mzWake"'))
lvr = re.search(r'(        <button class="btn mz-pm" type="button" id="mzLess".*?id="mzMore"[^\n]*\n)', old, re.S).group(1)
inp = re.search(r'(<input class="mz-in" id="mzIn"[^>]*>)', old).group(1)
assert lvr.count('\n') == 3, lvr
FOOT = f"""    <div class="mz-foot" id="mzFoot" hidden>
      <div class="mz-row mz-lvr" id="mzOcultar" hidden>
{lvr}      </div>
      <div class="mz-mem" id="mzMem" hidden>
        <div id="mzType">
          {inp}
          <div class="mz-row"><button class="btn" type="button" id="mzHint">Pista</button><span class="mz-prog" id="mzProg" aria-live="polite"></span></div>
        </div>
        <div class="mz-res" id="mzRes" hidden>
          <p class="mz-rt" id="mzRt" role="status"></p>
          <p class="mz-rn" id="mzRn"></p>
          <div class="mz-row"><button class="btn" type="button" id="mzAgain">Otra vez</button><button class="btn pri" type="button" id="mzAddR" hidden>Agregar a mis versículos</button></div>
        </div>
      </div>
      <div class="mz-ctl" id="mzCtl">
        <div class="mz-c mz-aud">
          <button class="mz-t" type="button" id="mzListen" aria-pressed="false" aria-label="Escuchar" title="Escuchar">{SVG}{I_SPK}</svg></button>
          <div class="mz-rbox"><button class="mz-t mz-rate" type="button" id="mzRate" aria-haspopup="menu" aria-expanded="false" aria-controls="mzRates" aria-label="Velocidad de la voz: 1×, normal" title="Velocidad de la voz: 1×"><b>1×</b></button>
            <div class="menu-pop" id="mzRates" role="menu" aria-label="Velocidad de la voz" hidden></div></div>
        </div>
        <div class="mz-c"><button class="mz-t pri" type="button" id="mzFull" aria-pressed="false" aria-label="Iniciar: pantalla completa, sin distracciones" title="Iniciar: pantalla completa, sin distracciones">{SVG}{I_FSIN}</svg><span>Iniciar</span></button></div>
        <div class="mz-c">
          <button class="mz-t" type="button" id="mzOn" aria-label="Siguiente paso: Ocultar palabras" title="Siguiente paso: Ocultar palabras">{SVG}{I_FWD}</svg><span>Ocultar</span></button>
          <button class="mz-t" type="button" id="mzBack" aria-label="Regresar a «Iniciales»" title="Regresar a «Iniciales»" hidden>{SVG}{I_BACK}</svg><span>Regresar</span></button>
          <button class="mz-t" type="button" id="mzOk" aria-label="Listo" title="Listo" hidden>{SVG}{I_OK}</svg><span>Listo</span></button>
        </div>
      </div>
    </div>
    <button class="mz-wake mz-wake-t" type="button" id="mzWakeT" aria-label="Mostrar los controles" title="Mostrar los controles"></button>
    <button class="mz-wake" type="button" id="mzWake" aria-label="Mostrar los controles" title="Mostrar los controles"></button>
"""
rep('FOOT', FOOT)
assert 'data-go=' not in s.split('id="mzDlg"')[1].split('</dialog>')[0]

# ---------- 2. estilos ----------
rep(""".mz-tiprow { display: flex; align-items: flex-start; gap: 10px; margin: 10px 0 0 2px; }   /* el consejo y, a su lado, «Pantalla completa» */
.src-body .mz-tiprow .mz-tip { flex: 1 1 auto; min-width: 0; margin: 0; padding-top: 3px; }
.mz-fs { flex: none; width: 36px; height: 36px; color: var(--ink); }
.mz-fs svg { display: block; width: 20px; height: 20px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.mz-fs:focus-visible { outline: 2px solid var(--focus); outline-offset: 1px; }
""", "")
rep("""/* a los pocos segundos se esconde todo menos el texto y «Salir»; la rayita de abajo lo trae otra vez */
.mzd.mz-focus :is(#mzSeg, #mzTip, #mzLeer, #mzOcultar, #mzLetras, #mzMem) { transition: opacity 0.4s ease; }
.mzd.mz-focus.mz-calm :is(#mzSeg, #mzTip, #mzLeer, #mzOcultar, #mzLetras, #mzMem) { opacity: 0; pointer-events: none; }""",
    """/* a los pocos segundos se esconde todo menos el texto; las rayitas de arriba y de abajo lo traen otra vez */
.mzd.mz-focus :is(#mzSeg, #mzTip, #mzFoot) { transition: opacity 0.4s ease; }
.mzd.mz-focus.mz-calm :is(#mzSeg, #mzTip, #mzFoot) { opacity: 0; pointer-events: none; }""")
rep(""".mz-wake::before { content: ""; width: 48px; height: 5px; border-radius: 3px; background: var(--axis); }""",
    """.mzd.mz-focus.mz-calm .mz-wake-t { top: calc(4px + env(safe-area-inset-top, 0px)); bottom: auto; }
.mz-wake::before { content: ""; width: 48px; height: 5px; border-radius: 3px; background: var(--axis); }""")
rep("""@media (prefers-reduced-motion: reduce) { .mzd.mz-focus :is(#mzSeg, #mzTip, #mzLeer, #mzOcultar, #mzLetras, #mzMem) { transition: none; } }""",
    """@media (prefers-reduced-motion: reduce) { .mzd.mz-focus :is(#mzSeg, #mzTip, #mzFoot) { transition: none; } }""")
rep(""".mz-w { border-radius: 4px; scroll-margin: 90px 0 170px; }""",
    """.mz-w { border-radius: 4px; scroll-margin: 90px 0 210px; }   /* la palabra de ahora, entre el encabezado y lo de abajo */""")
rep(""".mz-row[hidden], #mzOcultar[hidden], .mz-mem[hidden], .mz-res[hidden], #mzType[hidden] { display: none; }""",
    """.mz-row[hidden], .mz-foot[hidden], .mz-mem[hidden], .mz-res[hidden], #mzType[hidden] { display: none; }""")
rep("""/* lo de «De memoria» va fijo abajo de la ventana (con el teclado abierto, justo arriba de él) */
.mz-mem { position: sticky; bottom: 0; z-index: 1; margin: 10px -18px -20px; padding: 12px 18px 16px; background: var(--surface); border-top: 1px solid var(--grid); }
""", """/* abajo de la ventana, fijos (con el teclado abierto, justo arriba de él): lo de «Ocultar» y de «De memoria», y los controles en
   tres partes iguales: la bocina y su velocidad; «Iniciar» (sin distracciones) o «Regresar»; y el paso siguiente («Regresar» y
   «Listo» en el último). Cada botón con su icono arriba y su nombre abajo; si algún nombre no cabe, solo los iconos. */
.mz-foot { position: sticky; bottom: 0; z-index: 2; margin: 12px -18px -20px; padding: 10px 18px 14px; background: var(--surface); border-top: 1px solid var(--grid); }
.mz-foot > .mz-lvr, .mz-foot > .mz-mem { margin: 0 0 10px; }
.mzd.mz-focus .mz-foot { padding-bottom: calc(14px + env(safe-area-inset-bottom, 0px)); }
.mz-ctl { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; }
.mz-c { display: grid; grid-auto-flow: column; grid-auto-columns: minmax(0, 1fr); gap: 4px; min-width: 0; }   /* uno o dos, del mismo ancho */
.mz-c > [hidden] { display: none; }
.mz-ctl.mz-novoz .mz-aud { visibility: hidden; }   /* sin voces: el lugar queda vacío («Iniciar» sigue al centro) */
.mz-t { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 3px; width: 100%; height: 56px; padding: 0 1px; border: 1px solid var(--axis); border-radius: 10px; background: var(--surface); color: var(--ink); font: 600 13px/1.15 var(--font-body); cursor: pointer; container-type: inline-size; }
.mz-t.pri { background: var(--ink); border-color: var(--ink); color: var(--surface); }
@media (hover: hover) { .mz-t:hover { background: var(--grid); } .mz-t.pri:hover { background: var(--ink); opacity: 0.88; } }   /* en el teléfono, no se queda marcado */
.mz-t:focus-visible { outline: 2px solid var(--focus); outline-offset: 1px; }
.mz-t svg { flex: none; width: 22px; height: 22px; fill: none; stroke: currentColor; stroke-width: 1.9; stroke-linejoin: round; stroke-linecap: round; }
.mz-t svg .f { fill: currentColor; stroke: none; }
.mz-t > span { display: block; max-width: 100%; overflow: hidden; white-space: nowrap; font-size: clamp(9.5px, 16cqi, 13px); letter-spacing: -0.01em; }
.mz-ctl.mz-ic .mz-t > span { display: none; }
.mz-rbox { position: relative; }
.mz-rate b { font-weight: 600; font-size: clamp(11px, 34cqi, 15px); font-variant-numeric: tabular-nums; letter-spacing: -0.01em; white-space: nowrap; }
.mz-rate[aria-expanded="true"] { background: var(--grid); }
#mzRates { top: auto; right: auto; bottom: calc(100% + 6px); left: 0; min-width: 210px; }   /* hacia arriba */
#mzRates button { height: auto; min-height: 44px; padding-top: 6px; padding-bottom: 6px; }
#mzRates .sz-name { flex: 1 1 auto; min-width: 0; }
#mzRates .sz-name small { display: block; margin-top: 1px; font-size: 12px; color: var(--ink-2); }
@media (max-width: 640px) { .mz-foot { margin: 12px -14px -18px; padding: 10px 14px 12px; } }
""")
rep(""".mz-rates { flex: 1 0 100%; grid-template-columns: repeat(5, minmax(0, 1fr)); }   /* la velocidad, mientras se escucha */
.mz-rates[hidden] { display: none; }
.mz-rates button { height: 32px; padding: 0 2px; font-size: 13.5px; font-variant-numeric: tabular-nums; }
""", "")
rep(""".mzd.mz-editing :is(#mzSeg, .mz-tiprow, #mzTx, #mzLeer, #mzOcultar, #mzLetras, #mzMem, #mzOpts) { display: none; }""",
    """.mzd.mz-editing :is(#mzSeg, #mzTip, #mzTx, #mzFoot, #mzOpts) { display: none; }""")

# ---------- 3. los pasos: el botón de la derecha ----------
rep("""function mzStep(p) {
  mz.p = p;
  for (const b of $('mzSeg').querySelectorAll('button')) b.setAttribute('aria-pressed', String(b.dataset.p === p));
  const ok = mz.ws.length > 0;
  $('mzTip').textContent = ok ? MZ_TIPS[p] : '';
  for (const [id, q] of [['mzLeer', 'leer'], ['mzOcultar', 'ocultar'], ['mzLetras', 'letras'], ['mzMem', 'memoria']]) $(id).hidden = !ok || p !== q;
  $('mzOpts').hidden = p !== 'leer';                   /* cuántos versículos, la cita y el texto: al leerlo */
  $('mzTx').className = 'mz-tx p-' + p;
  for (const w of mz.ws) w.e.className = 'mz-w' + (w.wj ? ' wj' : '');
  if (p !== 'leer') mzHush();
  if (p === 'ocultar') mzLevel(mz.lv);
  if (p === 'memoria' && ok) mzRound(); else $('mzIn').blur();
  if (mzFocusOn()) mzWake();
}""", """const MZ_STEPS = ['leer', 'ocultar', 'letras', 'memoria'];
const MZ_NEXT = { leer: ['Ocultar', 'Ocultar palabras'], ocultar: ['Iniciales', 'Solo las iniciales'], letras: ['De memoria', 'Decirlo de memoria'] };
function mzStep(p) {
  if (p !== mz.p) mzHush();                             /* otro paso: la voz se calla */
  mz.p = p;
  for (const b of $('mzSeg').querySelectorAll('button')) b.setAttribute('aria-pressed', String(b.dataset.p === p));
  const ok = mz.ws.length > 0;
  $('mzTip').textContent = ok ? MZ_TIPS[p] : '';
  $('mzFoot').hidden = !ok;
  $('mzOcultar').hidden = p !== 'ocultar'; $('mzMem').hidden = p !== 'memoria';
  $('mzOpts').hidden = p !== 'leer';                   /* cuántos versículos, la cita y el texto: al leerlo */
  $('mzTx').className = 'mz-tx p-' + p;
  for (const w of mz.ws) w.e.className = 'mz-w' + (w.wj ? ' wj' : '');
  if (p === 'ocultar') mzLevel(mz.lv);
  if (p === 'memoria' && ok) mzRound(); else $('mzIn').blur();
  mzFwdSync();
  if (mzFocusOn()) mzWake();
}
/* a la derecha, el paso siguiente; en «De memoria» (el último), «Regresar» (a «Iniciales») y «Listo» */
function mzFwdSync() {
  const last = mz.p === 'memoria', on = $('mzOn'), nx = MZ_NEXT[mz.p];
  on.hidden = last; $('mzBack').hidden = $('mzOk').hidden = !last;
  if (nx) { on.querySelector('span').textContent = nx[0]; const t = 'Siguiente paso: ' + nx[1]; on.setAttribute('aria-label', t); on.title = t; }
  mzOkSync(); mzCtlFit();
}
function mzOkSync() {                                   /* «Listo» cierra; en «Repasar los de hoy», «Siguiente» abre el que sigue */
  const nx = mz.queue && mz.queue[0], b = $('mzOk'), t = nx ? 'Siguiente: ' + mzLabel(nx) : 'Listo';
  b.querySelector('svg').innerHTML = nx ? MZ_I.next : MZ_I.ok; b.querySelector('span').textContent = nx ? 'Siguiente' : 'Listo';
  b.setAttribute('aria-label', t); b.title = t;
}
function mzCtlFit() {                                   /* si algún nombre no cabe en su botón, solo los iconos */
  const r = $('mzCtl'); if (!$('mzDlg').open || !r.getClientRects().length) return;
  r.classList.remove('mz-ic');
  r.classList.toggle('mz-ic', [...r.querySelectorAll('.mz-t > span')].some((e) => e.getClientRects().length && e.scrollWidth > e.clientWidth + 0.5));
}""")
rep("""  const nx = mz.queue[0];
  $('mzOk').textContent = nx ? 'Siguiente: ' + mzLabel(nx) : 'Listo';
  $('mzIn').blur(); $('mzType').hidden = true; $('mzRes').hidden = false;""",
    """  mzOkSync();
  $('mzIn').blur(); $('mzType').hidden = true; $('mzRes').hidden = false;""")

# ---------- 4. − y + y la cita: la ventana se queda donde estaba ----------
rep("""function mzExtent(d) {                                  /* un versículo más (d = 1) o uno menos (d = -1), al final */""",
    """function mzExtent(d, from) {                            /* un versículo más (d = 1) o uno menos (d = -1), al final */""")
rep("""  mzReshape(it.v, x);
}
function mzReshape(v, x) {
  const it = mz.it, k = it.k, o = { step: 'leer', queue: mz.queue }, had = mzFind(v, x, k);""",
    """  mzReshape(it.v, x, from);
}
function mzReshape(v, x, from) {                        /* from: el botón tocado, que se queda en su lugar */
  const it = mz.it, k = it.k, o = { step: 'leer', queue: mz.queue, keep: mzKeepFrom(from) }, had = mzFind(v, x, k);""")
rep("""function mzRebuild() { mzHush(); mzBuild(); mzOptsSync(); mzStep('leer'); mzFit(); }""",
    """function mzRebuild() { mzHush(); mzBuild(); mzOptsSync(); mzStep('leer'); mzFit(); }
/* lo que se tocó (− y +, la cita) se queda en su lugar en la pantalla: el texto cambia, pero la ventana no salta hasta arriba */
function mzKeepFrom(e) { return e ? { e, y: e.getBoundingClientRect().top, s: $('mzDlg').scrollTop } : null; }
function mzKeepTo(k) {
  if (!k || !k.e.isConnected || !k.e.getClientRects().length) return;
  const d = $('mzDlg'); d.scrollTop = k.s;
  d.scrollTop += k.e.getBoundingClientRect().top - k.y;
}""")

# ---------- 5. la letra: lo de abajo es otro (y al medir no se desplaza) ----------
rep("""   Se busca el tamaño más grande con el que el pasaje, con lo de arriba (la cita y los pasos; en pantalla completa, solo
   los pasos y el consejo) y los botones de abajo, cabe en la pantalla sin desplazarse. Se aparta lo más alto de los
   botones de los cuatro pasos, para que la letra no cambie de un paso a otro (las opciones de «Leer» quedan debajo, si no
   caben). Nunca baja de la letra que se lee en la página (la de «Aa»): si un pasaje largo no cabe ni así, se queda en
   esa y el texto sigue abajo.""", """   Se busca el tamaño más grande con el que el pasaje, con lo de arriba (la cita, los pasos y el consejo; en pantalla
   completa, solo los pasos y el consejo) y lo de abajo (los controles y lo de cada paso), cabe en la pantalla sin
   desplazarse. Se aparta lo más alto de abajo en los cuatro pasos, y el lugar del consejo más largo, para que la letra y
   el texto no cambien de un paso a otro (las opciones de «Leer» van arriba de los controles: si no caben, se ven al
   bajar). Nunca baja de la letra que se lee en la página (la de «Aa»): si un pasaje largo no cabe ni así, se queda en
   esa y el texto sigue abajo.""")
rep("""  const ids = ['mzLeer', 'mzOcultar', 'mzLetras', 'mzMem'], keep = [...ids, 'mzOpts', 'mzType', 'mzRes'].map((id) => [$(id), $(id).hidden]);
  try {
    d.classList.add('mz-meas');                        /* sin estirarse (en pantalla completa, los botones van abajo) */
    tx.style.overflowWrap = 'normal';                  /* para notar una palabra que no quepa a lo ancho */
    $('mzOpts').hidden = true; $('mzType').hidden = false; $('mzRes').hidden = true;""",
    """  const ids = ['mzOcultar', 'mzMem'], keep = [...ids, 'mzFoot', 'mzOpts', 'mzType', 'mzRes'].map((id) => [$(id), $(id).hidden]), top = sc.scrollTop;
  try {
    d.classList.add('mz-meas');                        /* sin estirarse (en pantalla completa, los botones van abajo) */
    tx.style.overflowWrap = 'normal';                  /* para notar una palabra que no quepa a lo ancho */
    $('mzFoot').hidden = false; $('mzOpts').hidden = true; $('mzType').hidden = false; $('mzRes').hidden = true;
    const tip = $('mzTip'), t0 = tip.textContent;      /* el consejo: el lugar del más largo de los cuatro (el texto no se mueve) */
    tip.style.minHeight = '';
    let th = 0;
    for (const k of MZ_STEPS) { tip.textContent = MZ_TIPS[k]; th = Math.max(th, tip.offsetHeight); }
    tip.textContent = t0; tip.style.minHeight = th + 'px';""")
rep("""    for (const [e, h] of keep) e.hidden = h;
    tx.style.overflowWrap = ''; d.classList.remove('mz-meas');
  }""", """    for (const [e, h] of keep) e.hidden = h;
    tx.style.overflowWrap = ''; d.classList.remove('mz-meas');
    sc.scrollTop = top;                                 /* al medir se oculta lo de «Leer»: que la ventana no suba */
  }""")

# ---------- 6. sin distracciones: «Iniciar» / «Regresar», y la rayita de arriba ----------
rep("""/* ---- pantalla completa, sin distracciones ----
   El botón junto al consejo deja solo los pasos, el consejo, el texto y sus botones, en toda la ventana, con la letra aún
   más grande. No usa la pantalla completa del navegador (que siempre muestra su aviso para salir). A los 3 segundos sin
   tocarlos se desvanecen los pasos, el consejo y los botones (el texto y «Salir» se quedan); la rayita de abajo (o mover el
   ratón, o Tab) los trae otra vez. Con el resultado de «De memoria» a la vista no se esconden. Se sale con el mismo botón,
   con «atrás» o Esc; al cerrar la ventana, también. Al pasar al siguiente de «Repasar los de hoy», sigue así. */""",
    """/* ---- pantalla completa, sin distracciones ----
   «Iniciar» (al centro, abajo) deja solo los pasos, el consejo, el texto y sus botones, en toda la ventana, con la letra aún
   más grande. No usa la pantalla completa del navegador (que siempre muestra su aviso para salir). A los 3 segundos sin
   tocarlos se desvanecen los pasos, el consejo y los botones (el texto se queda); las rayitas de arriba y de abajo (o mover
   el ratón, o Tab) los traen otra vez. Con el resultado de «De memoria» a la vista, o el menú de la velocidad abierto, no se
   esconden. Se sale con el mismo botón («Regresar»), con «atrás» o Esc; al cerrar la ventana, también. Al pasar al
   siguiente de «Repasar los de hoy», sigue así. */""")
rep("""  mz.calmT = setTimeout(() => { if (mzFocusOn() && !(mz.p === 'memoria' && !$('mzRes').hidden)) mzCalm(true); }, MZ_CALM_MS);""",
    """  mz.calmT = setTimeout(() => { if (mzFocusOn() && !(mz.p === 'memoria' && !$('mzRes').hidden) && $('mzRates').hidden) mzCalm(true); }, MZ_CALM_MS);""")
old_fs = cut("const MZ_FS_IN = '", "const mzFocusOn = () =>", """const MZ_I = {                                          /* los iconos de los botones de abajo */
  spk: '""" + I_SPK + """',
  stop: '<rect class="f" x="6.5" y="6.5" width="11" height="11" rx="2"/>',
  fsIn: '""" + I_FSIN + """',
  fsOut: '<path d="M9 4v5H4M20 9h-5V4M15 20v-5h5M4 15h5v5"/>',
  ok: '""" + I_OK + """',
  next: '<path class="f" d="M6 6.5v11l8.5-5.5z"/><path d="M17.5 6.5v11"/>'
};
""", must=('MZ_FS_OUT',))
rep("""function mzFocus(on) {
  const d = $('mzDlg'), b = $('mzFull');
  if (on === mzFocusOn()) return;
  d.classList.toggle('mz-focus', on);
  const t = on ? 'Salir de la pantalla completa' : 'Pantalla completa, sin distracciones';
  b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', t); b.title = t; b.innerHTML = on ? MZ_FS_OUT : MZ_FS_IN;
  if (on) mzWake(); else { clearTimeout(mz.calmT); mzCalm(false); }
  requestAnimationFrame(() => mzFit());
}""", """function mzFocus(on) {
  const d = $('mzDlg'), b = $('mzFull');
  if (on === mzFocusOn()) return;
  d.classList.toggle('mz-focus', on);
  const t = on ? 'Regresar: salir de la pantalla completa' : 'Iniciar: pantalla completa, sin distracciones';
  b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', t); b.title = t;
  b.querySelector('svg').innerHTML = on ? MZ_I.fsOut : MZ_I.fsIn; b.querySelector('span').textContent = on ? 'Regresar' : 'Iniciar';
  mzCtlFit();
  if (on) mzWake(); else { clearTimeout(mz.calmT); mzCalm(false); }
  requestAnimationFrame(() => mzFit());
}""")

# ---------- 7. la bocina (sin texto; detener) y su velocidad (un menú); la cita, solo al final ----------
rep("""/* escuchar el pasaje con la voz y la velocidad de «Escuchar» */
function mzListenUi() { const b = $('mzListen'); b.setAttribute('aria-pressed', String(mz.talk)); b.querySelector('span').textContent = mz.talk ? 'Detener' : 'Escuchar'; mzRatesUi(); }
function mzRatesUi() {                                  /* las velocidades de la bocina, solo mientras se escucha */
  const box = $('mzRates');
  box.hidden = !mz.talk;
  if (!box.firstChild) for (const [r, name] of TTS_SPEEDS) {
    const b = el('button', null, r + '×'); b.type = 'button'; b.dataset.rate = String(r);
    b.setAttribute('aria-label', 'Velocidad ' + r + '×, ' + name); b.title = 'Velocidad ' + r + '× (' + name + ')';
    box.append(b);
  }
  for (const b of box.children) b.setAttribute('aria-pressed', String(+b.dataset.rate === TTS.rate));
}""", """/* escuchar el pasaje con la voz y la velocidad de «Escuchar» (la bocina de la página) */
function mzListenUi() {                                 /* la bocina; mientras lee, el icono de detener */
  const b = $('mzListen'), t = mz.talk ? 'Detener' : 'Escuchar';
  b.setAttribute('aria-pressed', String(mz.talk)); b.setAttribute('aria-label', t); b.title = t;
  b.querySelector('svg').innerHTML = mz.talk ? MZ_I.stop : MZ_I.spk;
  mzRateUi();
}
function mzRateUi() {                                   /* a su lado, la velocidad de ahora */
  const b = $('mzRate'), r = TTS.rate + '×';
  b.firstChild.textContent = r; b.setAttribute('aria-label', 'Velocidad de la voz: ' + r + ', ' + ttsSpeedName(TTS.rate)); b.title = 'Velocidad de la voz: ' + r;
}
function mzRateMenu(open) {                             /* al tocarla: las cinco, en un menú hacia arriba */
  const m = $('mzRates'), b = $('mzRate');
  if (m.hidden === !open) return;
  m.hidden = !open; b.setAttribute('aria-expanded', String(open));
  if (!open) { if (mzFocusOn()) mzWake(); return; }
  clearTimeout(mz.calmT);                               /* sin distracciones: con el menú abierto no se esconde */
  m.textContent = '';
  for (const [r, name] of TTS_SPEEDS) {
    const it = el('button'); it.type = 'button'; it.dataset.rate = String(r);
    it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', String(r === TTS.rate));
    const chk = el('span', 'mn-chk', '✓'), nm = el('span', 'sz-name', r + '×');
    chk.setAttribute('aria-hidden', 'true'); nm.append(el('small', null, name));
    it.append(chk, nm); m.append(it);
  }
  const f = m.querySelector('[aria-checked="true"]');
  if (f && document.activeElement !== $('mzIn')) f.focus({ preventScroll: true });   /* escribiendo de memoria, el teclado sigue */
}""")
rep("""  const ref = ttsRef(mz.it.v, mz.it.x) + '.';
  mzSay([ref, ...ttsChunks(mz.plain), ref], 0);        /* la cita, al principio y al final */""",
    """  mzSay([...ttsChunks(mz.plain), ttsRef(mz.it.v, mz.it.x) + '.'], 0);   /* el texto y, al final, la cita */""")

# ---------- 8. al abrir ----------
rep("""function mzOpen(it, o = {}) {
  mzHush();""", """function mzOpen(it, o = {}) {                            /* o.keep: lo tocado (− o +), que se queda en su lugar */
  const kp = o.keep || null;
  mzHush(); mzRateMenu(false);""")
rep("""  for (const id of ['mzLeer', 'mzOcultar', 'mzLetras', 'mzMem']) $(id).hidden = true;
  $('mzTip').textContent = '';
  $('mzListen').hidden = !TTS_OK;
""", """  $('mzFoot').hidden = true;
  $('mzTip').textContent = '';
""")
rep("""  stDlgShow(d); d.scrollTop = 0; $('mzBox').scrollTop = 0;
  const go = () => {
    if (!d.open || mz.it !== it) return;
    mzBuild(); mzNavSync(); mzOptsSync(); mzStep(o.step || (it.n ? 'memoria' : 'leer')); mzFit();
    if (document.fonts && document.fonts.status !== 'loaded') document.fonts.ready.then(() => { if (mz.it === it) mzFit(); });
  };""", """  stDlgShow(d); if (!kp) { d.scrollTop = 0; $('mzBox').scrollTop = 0; }
  const go = () => {
    if (!d.open || mz.it !== it) return;
    mzBuild(); mzNavSync(); mzOptsSync(); mzStep(o.step || (it.n ? 'memoria' : 'leer')); mzFit(); mzKeepTo(kp);
    if (document.fonts && document.fonts.status !== 'loaded') document.fonts.ready.then(() => { if (mz.it === it) { mzFit(); mzCtlFit(); } });
  };""")

# ---------- 9. los botones ----------
rep("""  d.addEventListener('close', () => { mzFocus(false); mzHush(); $('mzIn').blur(); mz.queue = []; if (li.open) mzListRender(); mzHomeSync(); });""",
    """  d.addEventListener('close', () => { mzRateMenu(false); mzFocus(false); mzHush(); $('mzIn').blur(); mz.queue = []; if (li.open) mzListRender(); mzHomeSync(); });""")
rep("""  $('mzWake').addEventListener('click', () => mzWake());
  d.addEventListener('pointerdown', (e) => {            /* tocar un control: siguen a la vista otros 3 segundos */
    if (mzFocusOn() && !d.classList.contains('mz-calm') && e.target.closest && e.target.closest('#mzSeg, .mz-tiprow, #mzLeer, #mzOcultar, #mzLetras, #mzMem')) mzWake();
  });""", """  for (const id of ['mzWake', 'mzWakeT']) $(id).addEventListener('click', () => mzWake());   /* las rayitas de abajo y de arriba */
  d.addEventListener('pointerdown', (e) => {            /* tocar un control: siguen a la vista otros 3 segundos */
    if (mzFocusOn() && !d.classList.contains('mz-calm') && e.target.closest && e.target.closest('#mzSeg, #mzTip, #mzFoot')) mzWake();
  });""")
rep("""  $('mzRates').addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('[data-rate]'); if (!b) return;
    TTS.rate = +b.dataset.rate;
    try { localStorage.setItem(TTS_RATE_KEY, String(TTS.rate)); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ }
    ttsUi(); mzRatesUi();
    if (mz.talk && mz.parts) mzSay(mz.parts, Math.max(0, mz.at || 0));   /* la frase de ahora, ya con la nueva velocidad */
  });""", """  const rm = $('mzRates'), rb = $('mzRate');
  rb.addEventListener('click', () => mzRateMenu(rm.hidden));
  rm.addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('[data-rate]'); if (!b) return;
    TTS.rate = +b.dataset.rate;
    try { localStorage.setItem(TTS_RATE_KEY, String(TTS.rate)); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ }
    mzRateMenu(false); if (document.activeElement !== inp) rb.focus({ preventScroll: true });
    ttsUi(); mzRateUi();
    if (mz.talk && mz.parts) mzSay(mz.parts, Math.max(0, mz.at || 0));   /* la frase de ahora, ya con la nueva velocidad */
  });
  ttsMenuKeys(rm, () => mzRateMenu(false), rb);
  MENUS.push(['mzRates', () => mzRateMenu(false)]);   /* tocar fuera lo cierra (y ese toque no hace nada más) */
  document.addEventListener('click', (e) => { if (!rm.hidden && !(e.target.closest && e.target.closest('.mz-rbox'))) mzRateMenu(false); });
  $('mzCtl').addEventListener('mousedown', (e) => {     /* escribiendo de memoria: la bocina, la velocidad o «Iniciar» no cierran el teclado */
    if (document.activeElement === inp && e.target.closest && e.target.closest('#mzListen, #mzRate, #mzRates, #mzFull')) e.preventDefault();
  });
  $('mzCtl').classList.toggle('mz-novoz', !TTS_OK);""")
rep("""    if (mzVW !== w || mzVH !== h) requestAnimationFrame(mzFit);
  });""", """    if (mzVW !== w || mzVH !== h) requestAnimationFrame(mzFit);
    requestAnimationFrame(mzCtlFit);                     /* otro ancho: ¿caben los nombres de los botones? */
  });""")
rep("""  for (const b of d.querySelectorAll('[data-go]')) b.addEventListener('click', () => { if (mz.ws.length) mzStep(b.dataset.go); });""",
    """  $('mzOn').addEventListener('click', () => { const i = MZ_STEPS.indexOf(mz.p); if (mz.ws.length && i >= 0 && i < MZ_STEPS.length - 1) mzStep(MZ_STEPS[i + 1]); });
  $('mzBack').addEventListener('click', () => { if (mz.ws.length) mzStep('letras'); });""")
rep("""  $('mzFewer').addEventListener('click', () => mzExtent(-1));
  $('mzMoreV').addEventListener('click', () => mzExtent(1));""",
    """  $('mzFewer').addEventListener('click', () => mzExtent(-1, $('mzFewer')));
  $('mzMoreV').addEventListener('click', () => mzExtent(1, $('mzMoreV')));""")
rep("""    if (mz.it) mzRebuild();
  });""", """    if (mz.it) { const k = mzKeepFrom($('mzCite').closest('label')); mzRebuild(); mzKeepTo(k); }
  });""")

rep("""  d.addEventListener('cancel', (e) => {                /* Esc: primero cierra el texto o sale de la pantalla completa */
    if (!$('mzEd').hidden) { e.preventDefault(); mzEdClose(); }""", """  d.addEventListener('cancel', (e) => {                /* Esc o «atrás»: primero cierra el menú o el texto, o sale de la pantalla completa */
    if (!$('mzRates').hidden) { e.preventDefault(); mzRateMenu(false); }
    else if (!$('mzEd').hidden) { e.preventDefault(); mzEdClose(); }""")

# ---------- novedades ----------
rep("""    ['Pantalla completa, sin distracciones:', ' en Memorizar, a los pocos segundos se esconden los pasos, el consejo y los botones; la rayita de abajo los trae otra vez. Ya no sale el aviso del navegador.'],
    ['Memorizar:', ' al escuchar, la velocidad está ahí mismo; y «Editar el texto del pasaje» (antes «Cambiar el texto») para aprenderlo de otra versión.'],
    ['Palabras en rojo:', ' en la BES, Apocalipsis 1:11 y diez versículos de los profetas ya no pintan de rojo «que decía:» o «Así dice el Señor:».']""",
    """    ['Memorizar:', ' los botones van abajo, en tres partes: la bocina y su velocidad (toca «1×» para cambiarla), «Iniciar» para practicar sin distracciones y el paso siguiente.',
      ' los botones van abajo: «Iniciar», para practicar sin distracciones, y el paso siguiente.'],
    ['Sin distracciones:', ' cuando se esconden los botones, una rayita arriba y otra abajo los traen otra vez. Al escuchar, la cita se dice solo al final.',
      ' cuando se esconden los botones, una rayita arriba y otra abajo los traen otra vez.'],
    ['− y +:', ' al agregar o quitar un versículo, o al marcar «Memorizar también la cita», la ventana se queda donde estaba.']""")

for bad in ('mzLeer', 'mzLetras', 'mzRatesUi', 'MZ_FS_IN', 'MZ_FS_OUT', 'mz-tiprow', 'data-go="'):
    assert bad not in s, bad
open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
