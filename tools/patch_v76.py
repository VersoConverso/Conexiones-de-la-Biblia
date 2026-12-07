r"""v76: Memorizar: el botón del paso siguiente dice siempre «Siguiente» («Listo» en el último); desde el segundo paso, la
parte de la derecha se divide en «Regresar» (al paso anterior) y «Siguiente» o «Listo». Al centro, sin distracciones,
«Salir». Sin distracciones: tocar cualquier parte de la pantalla muestra u oculta los controles (menos lo que se toca para
responder: una palabra que se puede ver, o el texto de «De memoria» para escribir; y, a la vista, los controles mismos).
Iniciales: «fi» y «fl» ya no se juntan (mostraban dos letras)."""
import os, re
W = '..'
s = open(f'{W}/index.v75_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

rep("""  version: 75, fecha: '2 de diciembre de 2026',""", """  version: 76, fecha: '2 de diciembre de 2026',""")

# ---------- 1. a la derecha: «Regresar» (desde el segundo paso) y «Siguiente» o «Listo» ----------
m_on = re.search(r'          <button class="mz-t" type="button" id="mzOn"[^\n]*\n', s).group(0)
m_bk = re.search(r'          <button class="mz-t" type="button" id="mzBack"[^\n]*\n', s).group(0)
assert s.count(m_on + m_bk) == 1
new_on = m_on.replace('<span>Ocultar</span>', '<span>Siguiente</span>')
new_bk = m_bk.replace('aria-label="Regresar a «Iniciales»" title="Regresar a «Iniciales»"', 'aria-label="Regresar a «Leer»" title="Regresar a «Leer»"')
assert new_on != m_on and new_bk != m_bk
rep(m_on + m_bk, new_bk + new_on)
rep("""   tres partes iguales: la bocina y su velocidad; «Iniciar» (sin distracciones) o «Regresar»; y el paso siguiente («Regresar» y
   «Listo» en el último). Cada botón con su icono arriba y su nombre abajo; si algún nombre no cabe, solo los iconos. */""",
    """   tres partes iguales: la bocina y su velocidad; «Iniciar» (sin distracciones) o «Salir»; y «Siguiente» (desde el segundo
   paso, con «Regresar» al lado; en el último, «Listo»). Cada botón con su icono arriba y su nombre abajo; si algún nombre no
   cabe, solo los iconos. */""")
rep("""const MZ_NEXT = { leer: ['Ocultar', 'Ocultar palabras'], ocultar: ['Iniciales', 'Solo las iniciales'], letras: ['De memoria', 'Decirlo de memoria'] };""",
    """const MZ_NAME = { leer: ['Leer', 'Leer'], ocultar: ['Ocultar', 'Ocultar palabras'], letras: ['Iniciales', 'Solo las iniciales'], memoria: ['De memoria', 'Decirlo de memoria'] };""")
rep("""/* a la derecha, el paso siguiente; en «De memoria» (el último), «Regresar» (a «Iniciales») y «Listo» */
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
}""", """/* a la derecha, «Siguiente»; desde el segundo paso, con «Regresar» (al anterior) a su lado; en el último, «Regresar» y «Listo» */
function mzFwdSync() {
  const i = MZ_STEPS.indexOf(mz.p), last = i === MZ_STEPS.length - 1, on = $('mzOn'), bk = $('mzBack');
  on.hidden = last; $('mzOk').hidden = !last; bk.hidden = i < 1;
  if (!last) { const t = 'Siguiente paso: ' + MZ_NAME[MZ_STEPS[i + 1]][1]; on.setAttribute('aria-label', t); on.title = t; }
  if (i > 0) { const t = 'Regresar a «' + MZ_NAME[MZ_STEPS[i - 1]][0] + '»'; bk.setAttribute('aria-label', t); bk.title = t; }
  mzOkSync(); mzCtlFit();
}
function mzOkSync() {                                   /* «Listo» cierra; en «Repasar los de hoy», abre el que sigue */
  const nx = mz.queue && mz.queue[0], b = $('mzOk'), t = nx ? 'Listo; sigue ' + mzLabel(nx) : 'Listo';
  b.setAttribute('aria-label', t); b.title = t;
}""")
rep("""  next: '<path class="f" d="M6 6.5v11l8.5-5.5z"/><path d="M17.5 6.5v11"/>'
""", "")
rep("""  ok: '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
""", """  ok: '<path d="M5 12.5l4.5 4.5L19 7.5"/>'
""")
rep("""  $('mzBack').addEventListener('click', () => { if (mz.ws.length) mzStep('letras'); });""",
    """  $('mzBack').addEventListener('click', () => { const i = MZ_STEPS.indexOf(mz.p); if (mz.ws.length && i > 0) mzStep(MZ_STEPS[i - 1]); });""")

# ---------- 2. al centro, sin distracciones: «Salir» ----------
rep("""  const t = on ? 'Regresar: salir de la pantalla completa' : 'Iniciar: pantalla completa, sin distracciones';
  b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', t); b.title = t;
  b.querySelector('svg').innerHTML = on ? MZ_I.fsOut : MZ_I.fsIn; b.querySelector('span').textContent = on ? 'Regresar' : 'Iniciar';""",
    """  const t = on ? 'Salir de la pantalla completa' : 'Iniciar: pantalla completa, sin distracciones';
  b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', t); b.title = t;
  b.querySelector('svg').innerHTML = on ? MZ_I.fsOut : MZ_I.fsIn; b.querySelector('span').textContent = on ? 'Salir' : 'Iniciar';""")

# ---------- 3. sin distracciones: tocar cualquier parte muestra u oculta los controles ----------
rep("""   más grande. No usa la pantalla completa del navegador (que siempre muestra su aviso para salir). A los 3 segundos sin
   tocarlos se desvanecen los pasos, el consejo y los botones (el texto se queda); las rayitas de arriba y de abajo (o mover
   el ratón, o Tab) los traen otra vez. Con el resultado de «De memoria» a la vista, o el menú de la velocidad abierto, no se
   esconden. Se sale con el mismo botón («Regresar»), con «atrás» o Esc; al cerrar la ventana, también. Al pasar al
   siguiente de «Repasar los de hoy», sigue así. */""",
    """   más grande. No usa la pantalla completa del navegador (que siempre muestra su aviso para salir). A los 3 segundos sin
   tocarlos se desvanecen los pasos, el consejo y los botones (el texto se queda); tocar cualquier parte de la pantalla (y
   las rayitas de arriba y de abajo, o Tab) los trae otra vez, y tocarla con los controles a la vista los esconde. Menos lo
   que se toca para responder: una palabra que se puede ver (en «Ocultar», las ocultas; en «Iniciales», todas) y, en «De
   memoria», el texto, que trae el teclado (ya escribiendo, también muestra u oculta). A la vista, los controles hacen lo
   suyo. Con el resultado de «De memoria» a la vista, o el menú de la velocidad abierto, no se esconden solos. Se sale con
   el mismo botón («Salir»), con «atrás» o Esc; al cerrar la ventana, también. Al pasar al siguiente de «Repasar los de
   hoy», sigue así. */""")
rep("""function mzCalm(on) { $('mzDlg').classList.toggle('mz-calm', !!on); }""",
    """function mzCalm(on) { $('mzDlg').classList.toggle('mz-calm', !!on); }
function mzTapKind(t) {                                 /* un toque sin distracciones: 'ctl' (un control), 'act' (responder) o 'tog' */
  if (!t || !t.closest) return 'ctl';
  if (t.closest('button, input, textarea, select, label, a, .menu-pop, #mzEd, #mzSeg, #mzTip, #mzFoot')) return 'ctl';   /* (escondidos no reciben toques) */
  if (t.closest('#mzTx')) {
    if (mz.p === 'memoria') return !mz.done && document.activeElement !== $('mzIn') ? 'act' : 'tog';   /* el texto trae el teclado */
    const w = t.closest('.mz-w');
    if (w && (mz.p === 'letras' || (mz.p === 'ocultar' && w.classList.contains('h')))) return 'act';   /* ver la palabra */
  }
  return 'tog';
}""")
rep("""  d.addEventListener('pointermove', (e) => {            /* con ratón, moverlo los trae */
    if (e.pointerType !== 'mouse' || !mzFocusOn()) return;
    const t = performance.now(); if (t - (mz.wakeAt || 0) < 300) return;
    mz.wakeAt = t; mzWake();
  });
""", """  d.addEventListener('mousedown', (e) => {              /* escribiendo de memoria, tocar para mostrar u ocultar no cierra el teclado */
    if (mzFocusOn() && document.activeElement === inp && mzTapKind(e.target) === 'tog') e.preventDefault();
  });
  d.addEventListener('click', (e) => { mz.tap = mzFocusOn() ? mzTapKind(e.target) : ''; }, true);   /* antes de que responda la palabra o el texto */
  d.addEventListener('click', () => {                   /* tocar cualquier parte: muestra u oculta los controles */
    const k = mz.tap; mz.tap = '';
    if (k !== 'tog' || !mzFocusOn()) return;
    if (d.classList.contains('mz-calm')) mzWake(); else { clearTimeout(mz.calmT); mzCalm(true); }
  });
""")

# ---------- 4. Iniciales: sin ligaduras («fi», «fl»), que mostraban dos letras ----------
rep(""".mz-tx { margin: 10px 0 4px; font: 400 calc(20px * var(--fs))/1.6 var(--font-display); overflow-wrap: break-word; }   /* el tamaño lo ajusta mzFit */""",
    """.mz-tx { margin: 10px 0 4px; font: 400 calc(20px * var(--fs))/1.6 var(--font-display); overflow-wrap: break-word; font-variant-ligatures: none; }   /* el tamaño lo ajusta mzFit; sin «fi» ni «fl» juntas: en «Iniciales» se veían las dos letras */""")

# ---------- 5. un poco más de lugar para «Siguiente» y «Regresar» en las mitades (en un teléfono de 360 px) ----------
rep(""".mz-ctl { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; }""",
    """.mz-ctl { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px; }""")
rep(""".mz-t > span { display: block; max-width: 100%; overflow: hidden; white-space: nowrap; font-size: clamp(9.5px, 16cqi, 13px); letter-spacing: -0.01em; }""",
    """.mz-t > span { display: block; max-width: 100%; overflow: hidden; white-space: nowrap; font-size: clamp(9.5px, 16cqi, 13px); letter-spacing: -0.02em; }""")

# ---------- novedades ----------
rep("""    ['Memorizar:', ' los botones van abajo, en tres partes: la bocina y su velocidad (toca «1×» para cambiarla), «Iniciar» para practicar sin distracciones y el paso siguiente.',
      ' los botones van abajo: «Iniciar», para practicar sin distracciones, y el paso siguiente.'],
    ['Sin distracciones:', ' cuando se esconden los botones, una rayita arriba y otra abajo los traen otra vez. Al escuchar, la cita se dice solo al final.',
      ' cuando se esconden los botones, una rayita arriba y otra abajo los traen otra vez.'],
    ['− y +:', ' al agregar o quitar un versículo, o al marcar «Memorizar también la cita», la ventana se queda donde estaba.']""",
    """    ['Memorizar:', ' a la derecha, «Siguiente»; desde el segundo paso, con «Regresar» a su lado (al paso anterior), y en el último, «Regresar» y «Listo».'],
    ['Sin distracciones:', ' toca cualquier parte de la pantalla para mostrar u ocultar los botones (menos las palabras que se tocan para verlas). Para salir, «Salir».'],
    ['Iniciales:', ' las palabras que empiezan con «fi» o «fl» (como «filos») ya no muestran dos letras.']""")

for bad in ('MZ_NEXT', 'MZ_I.next', "'Regresar' : 'Iniciar'", 'con ratón, moverlo los trae'):
    assert bad not in s, bad
assert s.count('pointermove') == 4
open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
