"""v118 parte 2 (Estudio de un versículo): pestañas Conexiones · Griego · Mis notas, griego sin recuadros, nota que se borra deslizando."""
import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    if s.count(a) != n: sys.exit('NO ENCONTRADO (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)

# 1. las pestañas se dibujan con cada versículo (solo se ven cuando se estudia uno solo)
rep("  sec.append(head);\n  if (ogOpen.has(v)) sec.append(ogPanel(v));\n  sec.append(box);\n  return sec;",
    "  sec.append(head);\n  sec.dataset.tab = lvTab.get(v) || 'con';\n  sec.append(lvTabsEl(v, arr.length), lvAddRow(v));\n  if (ogOpen.has(v)) sec.append(ogPanel(v));\n  sec.append(box);\n  return sec;")
# 2. lo que se abre va debajo de las pestañas
rep("  let at = g.querySelector(':scope > .lv-head');\n  if (p.classList.contains('lv-stp'))",
    "  let at = g.querySelector(':scope > .lv-tabs') || g.querySelector(':scope > .lv-head');\n  if (p.classList.contains('lv-stp'))")
rep("(sec.querySelector(':scope > .lv-stp') || sec.querySelector(':scope > .lv-ntp') || sec.querySelector(':scope > .lv-head')).after(ogPanel(v));",
    "(sec.querySelector(':scope > .lv-stp') || sec.querySelector(':scope > .lv-ntp') || sec.querySelector(':scope > .lv-tabs') || sec.querySelector(':scope > .lv-head')).after(ogPanel(v));")
# 3. cuentas de las pestañas al pintar
rep("    const stOn = inSt && lvStOpen.has(v), ntOn = !!n && lvNtOpen.has(v);",
    "    lvTabsSync(g, v, !!n, inSt);\n    const stOn = inSt && lvStOpen.has(v), ntOn = !!n && lvNtOpen.has(v);")
# 4. funciones nuevas, junto a lvPlace
rep("/* debajo del versículo que se estudia: su nota, sus estudios y después las palabras originales (que son largas) */\nfunction lvPlace(g, p) {",
r"""/* v118: un solo versículo en Estudio = pestañas de texto bajo el versículo: Conexiones · Griego · Mis notas (solo se ve la elegida) */
const lvTab = new Map();                               /* la pestaña que cada versículo tenía (se conserva al redibujar) */
function lvTabsEl(v, n) {
  const d = el('div', 'lv-tabs'); d.setAttribute('role', 'tablist');
  const cur = lvTab.get(v) || 'con';
  for (const [t, name] of [['con', 'Conexiones'], ['gr', 'Griego'], ['no', 'Mis notas']]) {
    const b = el('button', 'lv-tab'); b.type = 'button'; b.dataset.t = t; b.dataset.v = String(v);
    b.setAttribute('role', 'tab'); b.setAttribute('aria-selected', String(t === cur));
    b.append(name); if (t !== 'gr') { const c = el('small', null, t === 'con' ? String(n) : ''); c.dataset.c = t; b.append(' ', c); }
    d.append(b);
  }
  return d;
}
function lvAddRow(v) {                                  /* «Agregar nota o estudio» (en la pestaña Mis notas) */
  const b = el('button', 'lv-addrow'); b.type = 'button'; b.dataset.v = String(v);
  b.append(el('i', null, '+'), 'Agregar nota o estudio');
  return b;
}
function lvTabsSync(g, v, hasNote, inSt) {
  const t = g && g.querySelector(':scope > .lv-tabs .lv-tab[data-t="no"] small'); if (!t) return;
  const ns = inSt ? stLoad().filter((x) => x.it.some((q) => v >= q.v && v <= q.v + q.x)).length : 0, c = (hasNote ? 1 : 0) + ns;
  t.textContent = c ? String(c) : '';
}
function lvTabSet(g, t) {
  if (!g) return;
  const v = +g.dataset.v; lvTab.set(v, t); g.dataset.tab = t;
  for (const b of g.querySelectorAll(':scope > .lv-tabs .lv-tab')) b.setAttribute('aria-selected', String(b.dataset.t === t));
  const gone = g.querySelector(':scope > .lv-gone'); if (gone) gone.remove();
  if (t === 'gr') { const ob = g.querySelector(':scope > .lv-head .og-btn'); if (ob && !g.querySelector(':scope > .og')) ogToggle(ob); }
  else if (t === 'no') { lvNtOpen.add(v); lvStOpen.add(v); mkPaintV(v); }
}
/* deslizar la nota a la izquierda la borra, con «Deshacer» */
let lvGoneT = 0;
function lvNoteGone(v, g) {
  const x = mkGet(v); if (!x || !x.n || !x.n.trim()) return;
  const old = x.n; mkSet(v, { n: '' });
  const d = el('div', 'lv-gone'), u = el('button', 'linkbtn', 'Deshacer'); u.type = 'button';
  d.append('Se borró la nota. ', u);
  const at = g.querySelector(':scope > .lv-tabs'); at.after(d);
  const done = () => { clearTimeout(lvGoneT); d.remove(); };
  u.addEventListener('click', () => { done(); lvNtOpen.add(v); mkSet(v, { n: old }); });
  clearTimeout(lvGoneT); lvGoneT = setTimeout(done, 8000);
}
function wireNoteSwipe() {
  const lb = $('listBody'); let box = null, sx = 0, sy = 0, dx = 0, mode = 0;
  lb.addEventListener('touchstart', (e) => {
    box = document.body.classList.contains('st-one') && e.touches.length === 1 && e.target.closest ? e.target.closest('.lv-ntp .lv-nbox') : null;
    if (!box) return;
    sx = e.touches[0].clientX; sy = e.touches[0].clientY; dx = 0; mode = 0;
  }, { passive: true });
  lb.addEventListener('touchmove', (e) => {
    if (!box) return;
    const x = e.touches[0].clientX - sx, y = e.touches[0].clientY - sy;
    if (!mode) { if (Math.abs(x) < 8 && Math.abs(y) < 8) return; mode = Math.abs(x) > Math.abs(y) * 1.4 && x < 0 ? 1 : 2; }
    if (mode !== 1) return;
    dx = Math.max(x, -110); box.style.transition = 'none'; box.style.transform = 'translateX(' + dx + 'px)';
  }, { passive: true });
  const end = () => {
    if (!box) return;
    const b = box, g = b.closest('.ls-grp'); box = null;
    b.style.transition = ''; b.style.transform = '';
    if (mode === 1 && dx < -72 && g) lvNoteGone(+g.dataset.v, g);
  };
  lb.addEventListener('touchend', end); lb.addEventListener('touchcancel', end);
}
/* mantener pulsada una palabra del original: los versículos donde aparece */
function ogGo(v, i) {
  const t = ogTest(v), L = OG.lex[t], w = ogWords(v)[i]; if (!L || !w) return false;
  const id = w.ids[w.mi], en = L.e[id], base = en && en[4] >= 0 ? L.base[en[4]] : null;
  if (!base) return false;
  goWord(base[0], id); return true;
}
function wireOgHold() {
  let tm = 0, fired = false;
  const lb = $('listBody');
  lb.addEventListener('pointerdown', (e) => {
    const w = e.target.closest && e.target.closest('.og-w'); fired = false; clearTimeout(tm);
    if (!w || !document.body.classList.contains('st-one') || (e.pointerType === 'mouse' && e.button !== 0)) return;
    tm = setTimeout(() => { fired = ogGo(+w.dataset.v, +w.dataset.i); }, 550);
  });
  for (const t of ['pointerup', 'pointercancel', 'pointerleave', 'scroll']) lb.addEventListener(t, () => clearTimeout(tm), true);
  lb.addEventListener('click', (e) => { if (fired && e.target.closest && e.target.closest('.og-w')) { fired = false; e.stopImmediatePropagation(); e.preventDefault(); } }, true);
  lb.addEventListener('contextmenu', (e) => { if (e.target.closest && e.target.closest('.og-w')) e.preventDefault(); });
}
/* debajo del versículo que se estudia: su nota, sus estudios y después las palabras originales (que son largas) */
function lvPlace(g, p) {""")
# 5. clics
rep("  const mk = t.closest('.lv-mk, .lv-note'); if (mk) {",
    "  const tb = t.closest('.lv-tab'); if (tb) { lvTabSet(tb.closest('.ls-grp'), tb.dataset.t); return; }\n  const ar = t.closest('.lv-addrow'); if (ar) { mkSheetOpen(+ar.dataset.v, false, true); return; }\n  const mk = t.closest('.lv-mk, .lv-note'); if (mk) {")
# 6. con un solo versículo no se copian sus botones a la barra
rep("  const h1 = g ? g.querySelector(':scope > .lv-head .lv-h1') : null;\n  const on = !!h1 && !$('rdRun').hidden;",
    "  const h1 = g && !one ? g.querySelector(':scope > .lv-head .lv-h1') : null;      /* v118: un solo versículo usa pestañas, no botones en la barra */\n  const on = !!h1 && !$('rdRun').hidden;")
# 7. CSS
rep("body.st-multi .lv-h1 { display: none; }",
r"""body.st-multi .lv-h1 { display: none; }
.lv-tabs, .lv-addrow, .lv-gone { display: none; }
body.st-one .lv-h1 { display: none; }                  /* v118: un solo versículo: pestañas en lugar de los botones */
body.st-one .lv-head { padding-top: 10px; }
body.st-one .lv-tabs { display: flex; gap: 22px; padding: 0 2px; border-bottom: 1px solid var(--grid); background: var(--surface); }
body.st-one .lv-tab { position: relative; flex: none; margin: 0 0 -1px; padding: 12px 0 10px; border: 0; border-bottom: 2.5px solid transparent; background: none; color: var(--ink-2); font: 500 15px/1.2 var(--font-body); cursor: pointer; }
body.st-one .lv-tab[aria-selected="true"] { color: var(--ink); font-weight: 700; border-bottom-color: var(--ink); }
body.st-one .lv-tab small { font: 500 13px/1 var(--font-body); opacity: 0.7; }
body.st-one .lv-tab:focus-visible { outline: 2px solid var(--focus); outline-offset: 2px; border-radius: 4px; }
@media (max-width: 340px) { body.st-one .lv-tabs { gap: 14px; } body.st-one .lv-tab { font-size: 14px; } }
body.st-one .ls-grp[data-tab="con"] > .og, body.st-one .ls-grp[data-tab="con"] > .lv-ntp, body.st-one .ls-grp[data-tab="con"] > .lv-stp { display: none; }
body.st-one .ls-grp[data-tab="gr"] > :not(.lv-head):not(.lv-tabs):not(.og):not(.lv-pin) { display: none; }
body.st-one .ls-grp[data-tab="no"] > .og, body.st-one .ls-grp[data-tab="no"] > .ls-box, body.st-one .ls-grp[data-tab="no"] > .lv-clab { display: none; }
body.st-one .lv-clab { display: none; }
body.st-one .ls-grp[data-tab="no"] > .lv-addrow { display: flex; align-items: center; gap: 10px; width: 100%; min-height: 48px; margin-top: 4px; padding: 0 2px; border: 0; background: none; color: var(--ink); font: 600 15px/1 var(--font-body); text-align: left; cursor: pointer; }
.lv-addrow i { display: inline-grid; place-items: center; width: 26px; height: 26px; border-radius: 50%; background: var(--grid); font-style: normal; font-size: 18px; font-weight: 500; }
body.st-one .ls-grp[data-tab="no"] > .lv-gone { display: block; margin: 10px 2px 0; color: var(--ink-2); font-size: 14px; }
body.st-one .lv-px, body.st-one .lv-phd, body.st-one .lv-stn { display: none; }   /* sin × ni rótulo: la pestaña ya lo dice */
body.st-one .lv-ntp, body.st-one .lv-stp { border-bottom: 0; padding: 12px 0 4px; }
body.st-one .lv-ntp { position: relative; overflow: hidden; }
body.st-one .lv-ntp::after { content: 'Borrar'; position: absolute; top: 12px; bottom: 4px; right: 0; width: 96px; display: grid; place-items: center; background: #c0392b; color: #fff; font: 600 14px var(--font-body); border-radius: 0 6px 6px 0; }
body.st-one .lv-nbox { position: relative; z-index: 1; transition: transform 0.18s ease; touch-action: pan-y; }
body.st-one .lv-sti { display: flex; flex-wrap: wrap; align-items: baseline; gap: 0 8px; width: 100%; padding: 12px 2px; border: 0; border-bottom: 1px solid var(--grid); border-radius: 0; background: none; color: var(--ink); text-align: left; cursor: pointer; }
body.st-one .lv-sti b { text-decoration: underline; }
body.st-one .lv-sti span { color: var(--ink-2); font-size: 14px; }
body.st-one .og-ws { gap: 14px 16px; }
body.st-one .og-w { min-width: 0; padding: 2px 0; border: 0; background: none; align-items: flex-start; -webkit-touch-callout: none; user-select: none; }
body.st-one .og-tr { display: none; }
body.st-one .og-o { font-size: calc(24px * var(--fs)); }
body.st-one .og-ws[lang="grc"] .og-o { font-size: calc(24px * var(--fs)); }
body.st-one .og-g { font-size: calc(14px * var(--fsr)); color: var(--ink-2); }
body.st-one .og { padding: 14px 0 12px; border-bottom: 0; }""")
rep('    const t = e.touches[0]; if (t.clientX < 24 || t.clientX > innerWidth - 24) return;\n    SW.s = { x: t.clientX, y: t.clientY, h: false, dx: 0, dy: 0 };', "    const t = e.touches[0]; if (t.clientX < 24 || t.clientX > innerWidth - 24) return;\n    if (document.body.classList.contains('st-one') && e.target.closest && e.target.closest('.lv-ntp')) return;   /* v118: la nota se desliza sola (para borrarla) */\n    SW.s = { x: t.clientX, y: t.clientY, h: false, dx: 0, dy: 0 };")
rep("  wireWord();\n", "  wireWord();\n  wireNoteSwipe(); wireOgHold();\n")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
