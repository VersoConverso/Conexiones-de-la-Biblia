"""v97: (1) en Mis ajustes, «Mantener los mensajes de ayuda»: encendido, los recuadros de ayuda se ven siempre (también los
que se habían cerrado) y no tienen ×; apagado, la × los cierra en ese dispositivo, como antes. Reemplaza a «Volver a
mostrar las ayudas» (al encenderlo vuelven todos). Se recuerda en el dispositivo, como el tamaño de letra.
(2) Mis estudios y Memorizar: con la ayuda cerrada, la lista sube (el aviso vacío no ocupa lugar) y sin la línea de arriba
del primer elemento."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)

# ---------- 1. la casilla en Mis ajustes ----------
rep('      <button type="button" class="cfg-tips" id="cfgTips" hidden>Volver a mostrar las ayudas</button>',
    '      <label class="cfg-sw"><span><b>Mantener los mensajes de ayuda</b><small>Siempre se ven, sin la × para cerrarlos</small></span><input type="checkbox" role="switch" id="cfgTipsKeep"></label>')
rep('.cfg-tips[hidden] { display: none; }',
    '.cfg-tips[hidden] { display: none; }\n'
    'body.tips-keep .tip-x { display: none; }             /* «Mantener los mensajes de ayuda»: sin × */\n'
    'body.tips-keep .tip { padding-right: 15px; }')
rep("""/* ---------- los textos de ayuda ----------
   Cada recuadro tiene su clave (data-tip). Al tocar su ×, se cierra y ya no sale en ese dispositivo (como el tamaño de letra);
   «Volver a mostrar las ayudas», en Mis ajustes, los trae todos otra vez. */
const TIP_KEY = 'conexiones-biblia-ayudas-cerradas';""",
"""/* ---------- los textos de ayuda ----------
   Cada recuadro tiene su clave (data-tip). Al tocar su ×, se cierra y ya no sale en ese dispositivo (como el tamaño de letra).
   En Mis ajustes, «Mantener los mensajes de ayuda» (también por dispositivo): encendido, se ven todos y sin ×; al encenderlo
   se olvidan los que se habían cerrado, así que al apagarlo siguen a la vista hasta que se cierren otra vez. */
const TIP_KEY = 'conexiones-biblia-ayudas-cerradas', TIP_KEEP = 'conexiones-biblia-ayudas-fijas';
function tipsKeep() { try { return localStorage.getItem(TIP_KEEP) === '1'; } catch (_) { return false; } }""")
rep("""function tipsApply() {
  const c = tipsClosed();
  for (const d of document.querySelectorAll('.tip[data-tip]')) d.hidden = c.includes(d.dataset.tip);
  const b = document.getElementById('cfgTips'); if (b) b.hidden = !c.length;
}""", """function tipsApply() {
  const c = tipsKeep() ? [] : tipsClosed();
  document.body.classList.toggle('tips-keep', tipsKeep());
  for (const d of document.querySelectorAll('.tip[data-tip]')) d.hidden = c.includes(d.dataset.tip);
  const k = document.getElementById('cfgTipsKeep'); if (k) k.checked = tipsKeep();
}""")
rep("  d.dataset.tip = k; d.hidden = tipsClosed().includes(k);", "  d.dataset.tip = k; d.hidden = !tipsKeep() && tipsClosed().includes(k);")
rep("""  const b = document.getElementById('cfgTips');
  if (b) b.addEventListener('click', () => { tipsSave([]); tipsApply(); });
  tipsApply();""", """  const k = document.getElementById('cfgTipsKeep');
  if (k) k.addEventListener('change', () => {
    try { if (k.checked) localStorage.setItem(TIP_KEEP, '1'); else localStorage.removeItem(TIP_KEEP); } catch (_) { /* sin almacenamiento: solo por ahora */ }
    if (k.checked) tipsSave([]);                        /* vuelven todos */
    tipsApply();
  });
  tipsApply();""")

# ---------- 2. sin hueco ni línea arriba de la lista ----------
rep('.src-body .stl-list > .stl-empty { margin: 12px 0; color: var(--ink-2); font-size: 14px; border: 0; }',
    '.src-body .stl-list > .stl-empty { margin: 12px 0; color: var(--ink-2); font-size: 14px; border: 0; }\n'
    '/* Mis estudios y Memorizar: el primer elemento, sin línea arriba; el aviso vacío no ocupa lugar (con la ayuda cerrada, la lista sube) */\n'
    '#stUl > li:first-child, #mzUl > li:first-child { border-top: 0; }\n'
    '.src-body #stLSt:empty, .src-body #mzMsg:empty { min-height: 0; margin: 0; }\n'
    '#stUl, #mzUl { margin-top: 4px; }')

rep("  version: 96, fecha: '8 de diciembre de 2026',", "  version: 97, fecha: '8 de diciembre de 2026',")
rep("    ['Ir arriba:', ' la flecha que aparece al subir en un texto largo ahora está más abajo, a un tercio de la pantalla, más a la mano del pulgar; con el teclado abierto, hasta abajo.'],",
    "    ['Mensajes de ayuda:', ' en Mis ajustes, «Mantener los mensajes de ayuda» los deja siempre a la vista (y trae de vuelta los que cerraste).'],")
open(out, 'w', encoding='utf-8').write(s)
print('ok')
