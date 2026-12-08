"""v96 (b): con el teclado abierto, la flecha para ir arriba baja hasta abajo: 12 px arriba de la barra de las secciones
(o del teclado, si la barra está escondida o el teclado la tapa)."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)

rep('.totop svg { width: 22px; height: 22px;',
    '/* con el teclado abierto, hasta abajo: sobre la barra de las secciones (o el teclado, si la barra no se ve o el teclado la tapa) */\n'
    'body.kb-open .totop { top: calc(100% - var(--tabv) - 36px); }\n'
    'body.kb-open.kb-over .totop { top: calc(100% - var(--kbb, 0px) - 36px); }   /* donde el teclado tapa la página en lugar de achicarla (iPhone) */\n'
    '.totop svg { width: 22px; height: 22px;')
rep("""   En textos largos (más de tres pantallas), al subir con el dedo, la rueda o el teclado aparece unos segundos una flecha
   abajo a la derecha que lleva hasta arriba de la página. No sale cuando la página se mueve sola (la voz, «Continuar»,
   un enlace) ni en la primera pantalla; se va al bajar o a los 3 segundos. */""",
"""   En textos largos (más de tres pantallas), al subir con el dedo, la rueda o el teclado aparece unos segundos una flecha
   a la derecha, a un tercio de la pantalla desde abajo (con el teclado abierto, hasta abajo), que lleva hasta arriba de la
   página. No sale cuando la página se mueve sola (la voz, «Continuar», un enlace) ni en la primera pantalla; se va al bajar
   o a los 3 segundos. */""")
rep("""function wireToTop() {
  const b = $('toTop'), inp = () => { TT.inp = performance.now(); };""",
"""/* ¿el teclado está abierto? Hay un cuadro de texto con el foco y lo que se ve es al menos 120 px más bajo que lo más
   alto visto con ese ancho. --kbb: lo que el teclado tapa de la página cuando no la achica (iPhone). */
const KB = { w: 0, h: 0, t: 0 };
function kbCheck() {
  const vv = window.visualViewport, a = document.activeElement, w = innerWidth;
  const vh = vv ? Math.min(innerHeight, vv.height) : innerHeight;
  if (w !== KB.w) { KB.w = w; KB.h = 0; }                /* otro ancho (girar el teléfono): se mide otra vez */
  KB.h = Math.max(KB.h, innerHeight, vv ? vv.height : 0);
  let ed = false;
  try { ed = !!(a && (a.isContentEditable || a.tagName === 'TEXTAREA' || (a.tagName === 'INPUT' && !/^(button|submit|reset|checkbox|radio|range|color|file|image|hidden)$/i.test(a.type)))); } catch (_) { /* sin foco */ }
  const open = ed && vh < KB.h - 120, kbb = vv ? Math.max(0, Math.round(innerHeight - vv.offsetTop - vv.height)) : 0;
  document.body.classList.toggle('kb-open', open);
  document.body.classList.toggle('kb-over', open && kbb > 40);
  document.documentElement.style.setProperty('--kbb', kbb + 'px');
}
function wireKbArrow() {
  const later = () => { clearTimeout(KB.t); KB.t = setTimeout(kbCheck, 60); };
  const vv = window.visualViewport;
  if (vv) { vv.addEventListener('resize', later); vv.addEventListener('scroll', later); }
  window.addEventListener('resize', later);
  document.addEventListener('focusin', later); document.addEventListener('focusout', later);
  kbCheck();
}
function wireToTop() {
  wireKbArrow();
  const b = $('toTop'), inp = () => { TT.inp = performance.now(); };""")
rep("['Ir arriba:', ' la flecha que aparece al subir en un texto largo ahora está más abajo, a un tercio de la pantalla, más a la mano del pulgar.'],",
    "['Ir arriba:', ' la flecha que aparece al subir en un texto largo ahora está más abajo, a un tercio de la pantalla, más a la mano del pulgar; con el teclado abierto, hasta abajo.'],")
open(out, 'w', encoding='utf-8').write(s)
print('ok')
