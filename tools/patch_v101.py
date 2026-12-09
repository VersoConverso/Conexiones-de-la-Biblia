"""v101: pantalla completa total (sin la barra del teléfono con la hora y la batería) al practicar en Memorizar y al leer
en Biblia con las barras escondidas. Donde el navegador no la permite (iPhone, o la página dentro de otra), no pasa nada."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)

rep("""const BH = { y: 0, d: 0, q: false, inp: -1e9 };
function barsShow(on) { document.body.classList.toggle('bars-hid', !on); }""",
"""const BH = { y: 0, d: 0, q: false, inp: -1e9 };
function barsShow(on) { document.body.classList.toggle('bars-hid', !on); fsWant('bib', !on); }   /* barras escondidas: pantalla completa */
/* ---------- pantalla completa total: sin la barra de arriba del teléfono (la hora, la batería) ----------
   Mientras alguien la pide: la ventana de Memorizar (abierta) o Biblia (con las barras escondidas). Donde el navegador no la
   permite (iPhone, o la página dentro de otra), no pasa nada. El navegador solo la da después de un toque o una tecla: si se
   pidió sin eso (al desplazar la página), se pide otra vez en el toque siguiente. Si la persona sale (con el gesto o Esc),
   no se vuelve a pedir hasta la próxima vez. */
const FS = { want: new Set(), mine: false, pend: false };
const fsCan = () => !!(document.fullscreenEnabled && document.documentElement.requestFullscreen);
function fsWant(who, on) {
  const had = FS.want.has(who); if (had === !!on) return;
  if (on) FS.want.add(who); else FS.want.delete(who);
  fsApply();
}
function fsApply() {
  if (!fsCan()) return;
  const root = document.documentElement, cur = document.fullscreenElement;
  if (FS.want.size) {
    if (cur) { FS.pend = false; return; }
    FS.pend = false;
    let p; try { p = root.requestFullscreen({ navigationUI: 'hide' }); } catch (_) { FS.pend = true; return; }
    if (p && p.then) p.then(() => { FS.mine = true; if (!FS.want.size) fsApply(); }, () => { if (FS.want.size) FS.pend = true; });
  } else {
    FS.pend = false;
    if (cur === root && FS.mine) document.exitFullscreen().catch(() => { /* ya había salido */ });
  }
}
function wireFs() {
  document.addEventListener('fullscreenchange', () => {
    if (document.fullscreenElement) return;
    if (FS.mine && FS.want.size) FS.want.clear();         /* salió la persona: se respeta (hasta que se pida otra vez) */
    FS.mine = false; FS.pend = false;
  });
  document.addEventListener('click', () => { if (FS.pend && FS.want.size) fsApply(); }, true);   /* el toque siguiente */
  document.addEventListener('keydown', (e) => { if (FS.pend && FS.want.size && e.key !== 'Escape') fsApply(); }, true);
}""")
rep("""  if (fresh) { mz.manual = false; mzFocus(true); if (o.msg) mzToast(o.msg); }""",
"""  if (fresh) { mz.manual = false; mzFocus(true); fsWant('mz', true); if (o.msg) mzToast(o.msg); }""")
rep("""  d.addEventListener('close', () => { mz.manual = false; clearTimeout(mz.calmT);""",
"""  d.addEventListener('close', () => { fsWant('mz', false); mz.manual = false; clearTimeout(mz.calmT);""")
rep("wireToTop(); wireBars();", "wireToTop(); wireBars(); wireFs();")

rep("  version: 100, fecha: '9 de diciembre de 2026',", "  version: 101, fecha: '9 de diciembre de 2026',")
rep("""    ['Guardar o cerrar:', ' si hay cambios por guardar, junto a la × aparece una palomita que guarda y cierra; la × pregunta antes de descartarlos. Donde todo se guarda solo, verás «Guardado».'],""",
"""    ['Pantalla completa:', ' al practicar en Memorizar y al leer en Biblia con las barras escondidas, se oculta también la barra del teléfono (la hora y la batería), donde el navegador lo permite.'],""")
open(out, 'w', encoding='utf-8').write(s); print('ok')
