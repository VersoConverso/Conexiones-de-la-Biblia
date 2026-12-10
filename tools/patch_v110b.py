"""v110 (b): pantalla completa solo al memorizar y al proyectar; en la vista del estudio, título, nota y descripción se
editan con pulsación larga (un toque ya no)."""
import sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO (o repetido %d): %s' % (s.count(a), a[:90]))
    s = s.replace(a, b)
# ---- pantalla completa: solo Memorizar y Proyectar ----
rep("""function barsShow(on) { document.body.classList.toggle('bars-hid', !on); fsWant('bib', !on); }   /* barras escondidas: pantalla completa */""",
    """function barsShow(on) { document.body.classList.toggle('bars-hid', !on); }""")
rep("""   Mientras alguien la pide: la ventana de Memorizar (abierta) o Biblia (con las barras escondidas). Donde el navegador no la""",
    """   Solo mientras alguien la pide: la ventana de Memorizar o Proyectar (abiertas). Donde el navegador no la""")
rep("""   Desde el inicio (Mis ajustes, «Pantalla completa», encendido si no se apaga; por dispositivo): la pide 'app' toda la
   visita, con el primer toque o tecla (el navegador no la da sin eso). Instalada como app ya abre así (el manifiesto). Si
   la persona sale, vale hasta que vuelva a abrir la página. */""",
    """   Mis ajustes, «Pantalla completa» (encendido si no se apaga; por dispositivo): apagado, ni Memorizar ni Proyectar la
   piden. */""")
rep("""function fsWant(who, on) {
  const had""", """function fsWant(who, on) {
  if (on && !fsAppOn()) return;                         /* apagada en Mis ajustes */
  const had""")
rep("""  if (fsCan() && fsAppOn() && !fsInApp() && !document.fullscreenElement) { FS.want.add('app'); FS.pend = true; }   /* al primer toque */
""", "")
rep("""    fsWant('app', sw.checked);                          /* el toque del interruptor la pone o la quita ya */""",
    """    if (!sw.checked && FS.want.size) { FS.want.clear(); fsApply(); }   /* apagada: si estaba puesta, se quita ya */""")
rep("""<small>Desde que abres la página, con el primer toque</small>""", """<small>Al memorizar y al proyectar</small>""")
rep("""  pjThSync(); pjWake(true); pjCtl(true);                /* ocupa la ventana: la del navegador siempre muestra un aviso para salir */""",
    """  pjThSync(); pjWake(true); pjCtl(true);                /* ocupa la ventana */
  if (!document.fullscreenElement) fsWant('pj', true);  /* y pide la pantalla completa (si ya estaba, la usa tal cual) */""")
rep("""  d.addEventListener('close', () => { clearTimeout(pj.hideT); pjWake(false);""",
    """  d.addEventListener('close', () => { fsWant('pj', false); clearTimeout(pj.hideT); pjWake(false);""")
# ---- estudio: pulsación larga para editar ----
rep("""    const b = t.closest && t.closest('button');
    return b && b.hold ? { fn: b.hold } : null;""",
    """    const se = t.closest && t.closest('#stOl .std-nt, #stOl .std-th, #stDe');   /* en el estudio: título, nota o descripción */
    if (se && stCur && !stEditing) return { fn: () => stEditFocus(se.id === 'stDe' ? -1 : +se.dataset.k, se.classList.contains('std-th')) };
    const b = t.closest && t.closest('button');
    return b && b.hold ? { fn: b.hold } : null;""")
rep("""    const nt = e.target.closest && e.target.closest('.std-nt');
    if (nt && stCur) { stEditFocus(+nt.dataset.k); return; }   /* tocar una nota la edita */
    const th = e.target.closest && e.target.closest('.std-th');
    if (th && stCur) { stEditFocus(+th.dataset.k, true); return; }   /* tocar un título: editar, en ese título */
""", """    if (e.target.closest && e.target.closest('.std-nt, .std-th')) return;   /* título y nota: con pulsación larga (holdInit) */
""")
rep("""  $('stDe').addEventListener('click', () => { if (stCur) stEditFocus(-1); });   /* la descripción, también */
""", "")
rep("""th.title = 'Toca para editarlo';""", """th.title = 'Mantén presionado para editarlo';""")
rep("""nt.title = 'Toca para editarla';""", """nt.title = 'Mantén presionado para editarla';""")
rep(""".mkl-nt, .std .std-nt, .std #stDe { cursor: pointer; }""",
    """.mkl-nt { cursor: pointer; }
/* en la vista del estudio, el título, la nota y la descripción se editan con pulsación larga: sin seleccionar el texto */
.std .std-nt, .std #stDe, .src-body .std-th { -webkit-user-select: none; user-select: none; -webkit-touch-callout: none; }""")
rep(""".std-c:has(.std-vc:not([hidden])) > .std-tx, .src-body .std-th { cursor: pointer; }   /* el texto se abre o se cierra al tocarlo; el título se edita */""",
    """.std-c:has(.std-vc:not([hidden])) > .std-tx { cursor: pointer; }   /* el texto se abre o se cierra al tocarlo */""")
# ---- novedades ----
rep("""    ['Pantalla completa:', ' la página pasa a pantalla completa con tu primer toque (donde el navegador lo permite). Si no la quieres, apágala en Mis ajustes, en «Pantalla completa».'],""",
    """    ['Pantalla completa:', ' ahora solo al memorizar y al proyectar; al leer, la página se queda como siempre. Si tampoco la quieres ahí, apágala en Mis ajustes.'],
    ['Estudio:', ' mantén presionado un título o una nota para editarlo; un toque ya no lo abre por error.'],""")
open(F, 'w', encoding='utf-8').write(s)
print('ok')
s = open(F, encoding='utf-8').read()
rep("""y otra vez para ver menos; toca un título para editarlo. «Contexto»""", """y otra vez para ver menos. «Contexto»""")
open(F, 'w', encoding='utf-8').write(s)
print('ok2')
s = open(F, encoding='utf-8').read()
rep("""  document.addEventListener('click', (e) => { if (holdDone) { holdDone = false; e.preventDefault(); e.stopPropagation(); } }, true);
""", """  document.addEventListener('click', (e) => { if (holdDone) { holdDone = false; e.preventDefault(); e.stopPropagation(); } }, true);
  document.addEventListener('touchend', (e) => { if (holdDone && e.cancelable) e.preventDefault(); }, { capture: true, passive: false });   /* al soltar, nada debajo del dedo se toca (ni toma el foco) */
""")
open(F, 'w', encoding='utf-8').write(s)
print('ok3')
