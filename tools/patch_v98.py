"""v98: en la pantalla completa de Memorizar, los controles se esconden solos la primera vez; si se vuelven a mostrar
tocando la pantalla (o la rayita de abajo, o Tab), ya no se esconden solos: un toque los oculta y otro los muestra. Se
reinicia al abrir la pantalla otra vez (no al pasar al siguiente de «Repasar los de hoy»)."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)
rep("""function mzWake() {                                     /* los controles a la vista, y contar otra vez (también en «De memoria») */
  clearTimeout(mz.calmT); mzCalm(false);
  if (!mzFocusOn() || mzStay()) return;""",
"""function mzWake() {                                     /* los controles a la vista, y contar otra vez (también en «De memoria») */
  clearTimeout(mz.calmT); mzCalm(false);
  if (!mzFocusOn() || mzStay() || mz.manual) return;    /* ya los mostró a mano: se quedan hasta otro toque */""")
rep("function mzCalm(on) { $('mzDlg').classList.toggle('mz-calm', !!on); }",
    "function mzCalm(on) { $('mzDlg').classList.toggle('mz-calm', !!on); }\n"
    "function mzShowByHand() { mz.manual = true; mzWake(); }   /* mostrados a mano: desde ahora, solo a mano (hasta cerrar la pantalla) */")
rep("  if (fresh) { mzFocus(true); if (o.msg) mzToast(o.msg); }",
    "  if (fresh) { mz.manual = false; mzFocus(true); if (o.msg) mzToast(o.msg); }")
rep("  $('mzWake').addEventListener('click', () => mzWake());   /* la rayita de abajo */",
    "  $('mzWake').addEventListener('click', mzShowByHand);   /* la rayita de abajo */")
rep("    if (d.classList.contains('mz-calm')) mzWake(); else { clearTimeout(mz.calmT); mzCalm(true); }",
    "    if (d.classList.contains('mz-calm')) mzShowByHand(); else { clearTimeout(mz.calmT); mzCalm(true); }")
rep("  d.addEventListener('keydown', (e) => { if (e.key === 'Tab' && mzFocusOn()) mzWake(); });",
    "  d.addEventListener('keydown', (e) => { if (e.key === 'Tab' && mzFocusOn()) { if (d.classList.contains('mz-calm')) mzShowByHand(); else mzWake(); } });")
rep("d.addEventListener('close', () => { mzRateMenu(false);", "d.addEventListener('close', () => { mz.manual = false; clearTimeout(mz.calmT); mzRateMenu(false);")
rep("  version: 97, fecha: '8 de diciembre de 2026',", "  version: 98, fecha: '8 de diciembre de 2026',")
rep("    ['Versión del pasaje:', ' ahora se elige en una lista, preparada para más versiones; el pasaje conserva lo que llevas.'],",
    "    ['Controles a mano:', ' al practicar en Memorizar, los controles se esconden solos la primera vez; si tocas la pantalla para verlos, ya se quedan, y otro toque los oculta.'],")
open(out, 'w', encoding='utf-8').write(s); print('ok')
