"""v22 (fase 1): lista con el texto de cada referencia (3 líneas y ⌄), versículo fijo arriba, tocar = ir (con «Volver»),
mantener pulsado = copiar, las 20 más relevantes y «Ver las N», grupos de libros en Filtros (en lugar de Testamentos y Libro),
fichas para pasajes largos (al tocar un versículo se abre con textos), flechas por versículo y título compacto tras buscar."""
import re

SRC = '../index.v21_published.html'
DST = '../build/index.html'
h = open(SRC, encoding='utf-8').read()


def rep(old, new, count=1):
    global h
    n = h.count(old)
    assert n == count, f'{n} coincidencias (esperadas {count}) para: {old[:90]!r}'
    h = h.replace(old, new)


def swap(start, end, new):
    """reemplaza desde start (incluido) hasta end (excluido)"""
    global h
    assert h.count(start) == 1, f'inicio no único: {start[:80]!r}'
    i = h.index(start)
    j = h.index(end, i)
    assert h.count(end) >= 1
    h = h[:i] + new + h[j:]


# ---------------------------------------------------------------- CSS
rep('border: 1px solid var(--grid); border-left: 3px solid var(--c, var(--axis)); border-radius: 6px; background: var(--surface); color: var(--ink); font-size: 13px;',
    'border: 1px solid var(--axis); border-radius: 6px; background: var(--surface); color: var(--ink); font-size: 13px;')

CSS = r'''/* ---------- lista con textos, versículo fijo, ir y copiar ---------- */
.has-res header h1 { font-size: clamp(26px, 3.4vw, 38px); margin-bottom: 0; }
.has-res .lede { display: none; }
.ls-top h3 { min-width: 0; overflow-wrap: break-word; hyphens: auto; }   /* «1 Tesalonicenses 4:16» en pantallas de 320 px: no empuja los botones fuera de la tarjeta */
.ls-back { display: block; max-width: 100%; height: 30px; margin: -4px 0 6px -6px; padding: 0 8px 0 6px; border: 0; border-radius: 6px; background: none; color: var(--ink-2); font-size: 13.5px; text-align: left; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; cursor: pointer; }
.ls-back:hover { background: var(--grid); color: var(--ink); }
.ls-back[hidden] { display: none; }
.ls-sum { display: flex; align-items: baseline; gap: 10px; }
.ls-go { display: flex; flex: 1 1 auto; align-items: baseline; gap: 10px; min-width: 0; color: inherit; text-decoration: none; border-radius: 6px; -webkit-tap-highlight-color: transparent; -webkit-touch-callout: none; }
@media (hover: hover) { .ls-go:hover .ls-vt { text-decoration: underline; text-decoration-color: var(--axis); text-underline-offset: 4px; } }
.ls-tog { height: 30px; margin: -4px 0; padding: 0 2px 0 8px; border: 0; border-radius: 6px; background: none; cursor: pointer; }
.ls-tog:hover { color: var(--ink); }
.ls-grp:not(.closed) .ls-chev { transform: rotate(45deg); }
.ls-grp.closed > .ls-box { display: none; }
.ls-grp.lv { padding: 0 0 8px; border-top: 0; }
.ls-grp.lv + .ls-grp.lv { margin-top: 14px; }
.lv-head { position: sticky; top: 0; z-index: 4; margin: 0 -16px; padding: 10px 16px; background: var(--surface); border-bottom: 1px solid var(--grid); }
.lv-head.nostick { position: static; }
.lv-h1 { display: flex; align-items: center; justify-content: space-between; gap: 10px; min-height: 28px; }
.lv-hr { font: 600 13px/1.3 var(--font-body); color: var(--ink-2); }
.lv-vt { display: block; max-width: 860px; margin: 2px 0 0; font: 400 18px/1.45 var(--font-display); color: var(--ink); border-radius: 6px; -webkit-touch-callout: none; }
.lv-refs { max-width: 920px; margin: 0; padding: 0; list-style: none; }
.lv-row { position: relative; border-top: 1px solid var(--grid); }
.lv-row:first-child { border-top: 0; }
.lv-go { display: grid; grid-template-columns: 76px minmax(0, 1fr); column-gap: 12px; padding: 10px 2px 11px 0; color: var(--ink); text-decoration: none; border-radius: 8px; -webkit-tap-highlight-color: transparent; -webkit-touch-callout: none; }
@media (hover: hover) { .lv-go:hover { background: var(--page); } }
.lv-row.trunc .lv-go, .lv-row.open .lv-go { padding-right: 34px; }
.lv-ref { display: flex; flex-direction: column; align-items: flex-start; gap: 2px; padding-top: 1px; font-size: 13px; line-height: 1.25; font-variant-numeric: tabular-nums; }
.lv-rv { display: flex; flex-direction: column; }
.lv-rv b { font-size: 14px; font-weight: 600; }
.lv-meta { display: flex; flex-wrap: wrap; align-items: center; gap: 3px 5px; margin-top: 3px; }
.lv-meta small, .lv-own { color: var(--ink-2); font-size: 11.5px; }
.lv-txt { display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 3; line-clamp: 3; overflow: hidden; align-self: start; min-width: 0; font: 400 16.5px/1.45 var(--font-display); overflow-wrap: break-word; }
.lv-row.open .lv-txt { display: block; -webkit-line-clamp: unset; line-clamp: none; overflow: visible; }
.lv-txt.wait { color: var(--ink-2); font: 13px/1.45 var(--font-body); }
.lv-txt sup { margin: 0 3px 0 1px; font: 600 10px/1 var(--font-body); color: var(--ink-2); vertical-align: 0.45em; }
.lv-txt mark.hl { padding: 0 1px; border-radius: 3px; background: rgba(250, 190, 40, 0.30); color: inherit; }
.lv-exp { position: absolute; right: -4px; bottom: 5px; display: grid; place-items: center; width: 36px; height: 36px; padding: 0; border: 0; border-radius: 50%; background: transparent; color: var(--ink-2); cursor: pointer; }
.lv-exp:hover { background: var(--grid); color: var(--ink); }
.lv-exp[hidden] { display: none; }
.lv-exp svg { width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; transition: transform 0.12s; }
.lv-row.open .lv-exp svg { transform: rotate(180deg); }
.lv-more { display: block; margin: 6px 0 2px 88px; height: 32px; padding: 0 12px; font-size: 13px; }
.ls-grp.lv .ls-none { margin: 10px 0 2px; }
.lv-go.pressed, .ls-go.pressed, .lv-vt.pressed, a.cite.pressed { background: var(--grid); }
@media (pointer: coarse) { .lv-go, .ls-go, .lv-vt { -webkit-user-select: none; user-select: none; } }
.vtip .vgo { display: block; width: 100%; height: 36px; margin: 4px 0 2px; border: 1px solid var(--axis); border-radius: 8px; background: var(--surface); color: var(--ink); font: 600 13.5px var(--font-body); cursor: pointer; }
.vtip .vgo:hover { background: var(--grid); }
.toast { position: fixed; left: 50%; bottom: calc(18px + env(safe-area-inset-bottom, 0px)); z-index: 70; max-width: calc(100vw - 32px); transform: translateX(-50%); padding: 9px 16px; border-radius: 999px; background: var(--ink); color: var(--surface); font-size: 13.5px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; box-shadow: 0 6px 20px rgba(0, 0, 0, 0.25); pointer-events: none; }
.toast[hidden] { display: none; }
@media (max-width: 640px) {
  .ls-body { padding: 4px 12px 14px; }
  .lv-head { margin: 0 -12px; padding: 9px 12px; }
  .lv-vt { font-size: 17px; }
  .lv-go { grid-template-columns: 70px minmax(0, 1fr); column-gap: 10px; }
  .lv-txt { font-size: 16px; }
  .lv-more { margin-left: 80px; }
}
@media (prefers-reduced-motion: reduce)'''
rep('@media (prefers-reduced-motion: reduce)', CSS)

# ---------------------------------------------------------------- HTML
rep('''        <div class="ls-head">
          <div class="ls-top">''', '''        <div class="ls-head">
          <button class="ls-back" type="button" id="lsBack" hidden></button>
          <div class="ls-top">''')
rep('''<span>Copiar lista</span></button>
''', '''<span>Copiar lista</span></button>
                  <button type="button" role="menuitem" id="lsView" disabled><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"></svg><span>Ver compacto</span></button>
''')
rep('''      <div class="legend" id="legend" role="group" aria-label="Testamentos (toca uno para mostrarlo u ocultarlo)"></div>
''', '')
rep('<label for="lsBook">Libro</label>', '<label for="lsBook">Libros</label>')
rep('<div class="sr" id="sr" aria-live="polite"></div>', '<div class="sr" id="sr" aria-live="polite"></div>\n<div class="toast" id="toast" role="status" aria-live="polite" hidden></div>')

# Fuentes y método
rep('Una conexión puede abarcar varios versículos. En la lista, una marca como «1–12 ↔» antes de una cita indica que la conexión abarca esos versículos del pasaje estudiado, no solo aquel bajo el que aparece.',
    'Una conexión puede abarcar varios versículos. Una marca con «↔» y números (por ejemplo, «↔ 1–12») junto a una referencia indica que la conexión abarca esos versículos del pasaje estudiado, no solo aquel bajo el que aparece.')
rep('Para que puedas juzgar por ti mismo, la ventana de cada cita resalta las palabras poco comunes que comparten los dos textos.',
    'Para que puedas juzgar por ti mismo, la lista con textos y la ventana de cada cita resaltan las palabras poco comunes que comparten los dos textos.')

# ---------------------------------------------------------------- JS: constantes y estado
rep("const DEFAULTS = { minIdx: 2, mode: 'tipo', view: 'pasajes' };", r"""const DEFAULTS = { minIdx: 2, mode: 'tipo', view: 'pasajes' };
const LIMIT = 20, TXT_MAX = 6, PRESS_MS = 500;   /* 20 referencias por versículo antes de «Ver las N»; textos si se consultan hasta 6 versículos; medio segundo = mantener pulsado */
/* Filtro «Libros»: el libro del otro extremo de la conexión, por testamento, sección o libro */
const BGROUPS = [
  { id: 'at', name: 'Antiguo Testamento', en: 'el Antiguo Testamento', a: 0, z: 38 },
  { id: 'nt', name: 'Nuevo Testamento', en: 'el Nuevo Testamento', a: 39, z: 65 },
  { id: 'pent', name: 'Pentateuco', en: 'el Pentateuco', a: 0, z: 4 },
  { id: 'hist', name: 'Históricos', en: 'los libros históricos', a: 5, z: 16 },
  { id: 'poet', name: 'Poéticos', en: 'los libros poéticos', a: 17, z: 21 },
  { id: 'pmay', name: 'Profetas mayores', en: 'los profetas mayores', a: 22, z: 26 },
  { id: 'pmen', name: 'Profetas menores', en: 'los profetas menores', a: 27, z: 38 },
  { id: 'evan', name: 'Evangelios', en: 'los Evangelios', a: 39, z: 42 },
  { id: 'pablo', name: 'Cartas de Pablo', en: 'las cartas de Pablo', a: 44, z: 56 },
  { id: 'gen', name: 'Cartas generales', en: 'las cartas generales', a: 57, z: 64 },
  { id: 'apoc', name: 'Apocalipsis', en: 'Apocalipsis', a: 65, z: 65 }
];""")

swap('function updateLegendCounts() {', '/* Relación entre los dos textos: se calcula fuera de la página', r"""function updateLegendCounts() {
  document.querySelectorAll('#kinds .chip').forEach((b) => { const n = b.querySelector('.n'); if (n) n.textContent = fmt(kindCounts[+b.dataset.k]); });
}
""")
swap('function renderLegend() {', '/* ---------- texto de las citas', r"""function renderLegend() { renderKinds(); }   /* «Testamentos» se cambió por el filtro «Libros» */

""")

# ventana de una cita (vista compacta): botón para ir al pasaje
rep("""  const src = el('div', 'vsrc');""", """  const go = el('button', 'vgo', 'Ir a ' + me.t); go.type = 'button'; go.dataset.go = me.t;   /* abre ese pasaje con sus propias referencias */
  vtip.append(go);
  const src = el('div', 'vsrc');""")
rep("!x.closest('details:not([open])')", "!x.closest('.ls-grp.closed')")
rep("if (b.classList.contains('vx')) hideVtip(); else if (b.dataset.d) navVtip(+b.dataset.d);",
    "if (b.classList.contains('vx')) hideVtip(); else if (b.classList.contains('vgo')) { const t = b.dataset.go; hideVtip(); goTo(t); } else if (b.dataset.d) navVtip(+b.dataset.d);")

# palabras que no se resaltan: las 54 más frecuentes y además palabras gramaticales frecuentes («os», «vosotros», «cuando»…) y «Señor»
rep("""const normW = (w) =>""", """const NOHL = new Set([...COMMON, ...'fue tambi vosot cual pues esto aqui ni cuand entre os hasta aquel tus contr vuest ella este ti estab una les son e nuest mis ahora era eran quien fuero uno otro nosot oh despu desde o alli cada cuale aun estan tanto has algun sino ante donde han sea nos mucho tiene hay otra seran sin luego mismo segun soy cuant ningu ser tenia siemp junto hubie sido habei asimi hoy fuera senor dicie dice dicho dijer esa ese esos esas'.split(' ')]);   /* no se resaltan (solo afecta lo que se ve) */
const normW = (w) =>""")
rep("function stemsIn(d) { const out = new Set(); for (const t of vsTexts(d)) for (const m of t.nodeValue.matchAll(OVW)) { const k = stemW(normW(m[0])); if (!COMMON.has(k)) out.add(k); } return out; }",
    "function stemsIn(d) { const out = new Set(); for (const t of vsTexts(d)) for (const m of t.nodeValue.matchAll(OVW)) { const k = stemW(normW(m[0])); if (!NOHL.has(k)) out.add(k); } return out; }")

# ---------------------------------------------------------------- JS: toques y pulsación larga
swap('/* Toques: se atienden al levantar el dedo', '/* Palabras en común entre los dos textos', r"""/* Toques y pulsación larga.
   - Tocar una ficha (vista compacta) abre o cierra su ventana. Tocar una referencia con texto, o un versículo, lleva a ese
     pasaje: son enlaces y eso lo hace el clic normal.
   - Mantener pulsado medio segundo copia el pasaje con su texto. Se copia al soltar, porque los navegadores solo dejan
     escribir en el portapapeles durante un gesto (soltar el dedo cuenta como gesto; el temporizador no). */
let press = null, suppressUntil = 0, suppressEl = null;
const pressAt = (t) => { const a = t && t.closest ? t.closest('a.lv-go, a.ls-go, .lv-vt, a.cite') : null; return a && a.closest('#listBody') ? a : null; };
const isChip = (a) => a.classList.contains('cite');
function pressCancel() { if (press) { clearTimeout(press.timer); press.a.classList.remove('pressed'); press = null; } }
function pressTake() { const p = press; if (p) { clearTimeout(p.timer); p.a.classList.remove('pressed'); press = null; } return p; }
function pressStart(a, x, y, id, touch) {
  pressCancel();
  const p = { a, x, y, id, touch, long: false, timer: 0 };
  p.timer = setTimeout(() => {
    if (press !== p) return;
    p.long = true; a.classList.add('pressed');
    try { if (navigator.vibrate) navigator.vibrate(12); } catch (_) { /* sin vibración */ }
  }, PRESS_MS);
  press = p;
}
function wireTouch() {
  let seq = 0, doneSeq = -1;
  const passive = { capture: true, passive: true };
  document.addEventListener('touchstart', (e) => {
    lastTouch = performance.now(); seq++;
    const a = e.touches.length === 1 ? pressAt(e.target) : null;
    if (!a) { pressCancel(); return; }
    const p = e.touches[0]; pressStart(a, p.clientX, p.clientY, p.identifier, true);
  }, passive);
  document.addEventListener('touchmove', (e) => {          /* si el dedo se mueve, es desplazamiento y no un toque */
    if (!press || !press.touch) return;
    for (const p of e.changedTouches) if (p.identifier === press.id && Math.hypot(p.clientX - press.x, p.clientY - press.y) > 10) { pressCancel(); return; }
  }, passive);
  document.addEventListener('touchcancel', () => { if (press && press.touch) pressCancel(); }, passive);
  document.addEventListener('touchend', (e) => {
    lastTouch = performance.now();
    if (!press || !press.touch) return;
    if (e.touches.length) { pressCancel(); return; }
    const t = pressTake();
    if (t.long) {
      if (e.cancelable) e.preventDefault();                 /* sin clic: no navega ni abre la ventana */
      doneSeq = seq; suppressUntil = performance.now() + 800; suppressEl = t.a;
      copyPassage(t.a);
      return;
    }
    if (isChip(t.a) && e.cancelable) { e.preventDefault(); doneSeq = seq; toggleVtip(t.a); }   /* sin clic: no se abre el enlace externo */
  }, { capture: true, passive: false });
  /* mantener pulsado: en lugar del menú del enlace o de seleccionar texto, se copia al soltar */
  document.addEventListener('contextmenu', (e) => {
    const a = pressAt(e.target);
    if (!a || !byTouch(e)) return;                        /* clic derecho con ratón: menú normal */
    e.preventDefault();
    if (press && press.a === a && !press.long) { press.long = true; a.classList.add('pressed'); }
  }, true);
  /* ratón: mantener presionado el botón sobre una referencia con texto o un versículo también copia */
  document.addEventListener('pointerdown', (e) => {
    if (e.pointerType !== 'mouse' || e.button !== 0) return;
    const a = pressAt(e.target);
    if (!a || isChip(a)) return;
    pressStart(a, e.clientX, e.clientY, e.pointerId, false);
  }, true);
  document.addEventListener('pointermove', (e) => { if (press && !press.touch && Math.hypot(e.clientX - press.x, e.clientY - press.y) > 6) pressCancel(); }, true);
  document.addEventListener('pointerup', (e) => {
    if (!press || press.touch || e.pointerType !== 'mouse') return;
    const t = pressTake();
    if (t.long) { suppressUntil = performance.now() + 800; suppressEl = t.a; copyPassage(t.a); }
  }, true);
  document.addEventListener('pointercancel', () => { if (press && !press.touch) pressCancel(); }, true);
  document.addEventListener('dragstart', () => { if (press && !press.touch) pressCancel(); }, true);
  /* respaldo: el clic que llega después de una pulsación larga no navega; un clic producido por un toque en una ficha tampoco abre el enlace */
  window.addEventListener('click', (e) => {
    if (performance.now() < suppressUntil && pressAt(e.target) === suppressEl) { suppressUntil = 0; e.preventDefault(); e.stopImmediatePropagation(); return; }
    const a = citeAt(e.target);
    if (!a || e.detail === 0 || !byTouch(e)) return;      /* ratón o teclado (Enter): el enlace funciona como siempre */
    e.preventDefault(); e.stopImmediatePropagation();
    if (doneSeq === seq) { doneSeq = -1; return; }        /* ese toque ya se atendió al levantar el dedo */
    toggleVtip(a);
  }, true);
}
""")

# ---------------------------------------------------------------- JS: estado de la lista y navegación
rep("const ls = { sort: 'votos', book: -1, cur: null, open: true };   /* open: «Expandir/Contraer todo» se conserva al reordenar o filtrar */",
    r"""const ls = { sort: 'votos', book: 'all', cur: null, open: true, view: 'auto', showAll: new Set() };
/* open: «Expandir/Contraer todo» se conserva al reordenar o filtrar; book: 'all', 'g:<sección>' o 'b:<libro>';
   view: 'auto', 'txt' (con textos) o 'chips' (compacta); showAll: versículos con «Ver las N» abierto */
const nav = { stack: [] };                             /* pasajes de los que se vino con «ir», para «Volver» */""")

swap('function runPassages(text, opts) {', '/* fila de la RV1909 que contiene al versículo v', r"""function runPassages(text, opts) {
  const o = opts || {}, r = parsePassages(text), msg = $('jumpMsg');
  if (!r.blocks.length) {
    msg.textContent = r.errors.length ? r.errors.join(' ') : 'Escribe al menos un pasaje; por ejemplo, «Juan 3» o «Juan 3:16».';
    msg.classList.add('err');
    return false;
  }
  pas.blocks = r.blocks; pas.text = pasLabel(r.blocks);
  msg.textContent = r.errors.concat(r.notes).join(' '); msg.classList.toggle('err', r.errors.length > 0);
  if (!r.errors.length) $('jump').value = pas.text;     /* el texto buscado, ya corregido; si hubo un error, queda el original */
  syncClear();
  if (ls.book.startsWith('b:')) ls.book = 'all';        /* un libro suelto se quita con cada pasaje nuevo; las secciones se conservan */
  if (o.restore) { ls.showAll = new Set(o.restore.showAll); ls.view = o.restore.view; ls.open = o.restore.open; }
  else { ls.showAll = new Set(); ls.open = true; if (!o.keepView) ls.view = 'auto'; }
  if (o.clearNav) nav.stack = [];
  state.sel = verseChap[r.blocks[0].v0];
  renderLista();
  if (!o.noHash) syncHash();
  return true;
}
/* un capítulo completo (en libros de un solo capítulo, solo el nombre: «Judas 1» sería el versículo 1) */
function goChapter(c) {
  c = Math.max(0, Math.min(NCH - 1, c | 0));
  const b = chapBook[c];
  runPassages(BOOKS[b][4] === 1 ? BOOKS[b][0] : chapLabel(c), { keepView: true });
}
function goVerse(v) { runPassages(refText(Math.max(0, Math.min(TOTAL - 1, v | 0)), 0), { keepView: true }); }
/* flechas: con un solo versículo van al anterior o al siguiente; si no, al capítulo anterior o al siguiente */
function step(d) { const cur = ls.cur; if (cur && cur.step === 'verse') goVerse(pas.blocks[0].v0 + d); else goChapter(state.sel + d); }

/* ---------- ir a un pasaje y volver ----------
   «Ir» agrega una entrada al historial del navegador (así también funciona su botón de atrás) y guarda dónde estabas. */
const navSnap = () => ({ text: pas.text, y: window.scrollY, showAll: [...ls.showAll], view: ls.view, open: ls.open });
function setHash(h, push) {
  try {
    if (push) history.pushState({ cdb: 1 }, '', h); else history.replaceState(history.state, '', h);
  } catch (_) {
    try { if (push) location.hash = h; else location.replace(h); } catch (e) { /* sin enlace */ }
  }
}
function scrollToResults() {
  const r = $('resCard').getBoundingClientRect();
  if (r.top < 0 || r.top > window.innerHeight * 0.6) window.scrollTo(0, Math.max(0, window.scrollY + r.top - 8));
}
function syncBack() {
  const b = $('lsBack'), top = nav.stack[nav.stack.length - 1];
  b.hidden = !top || !pas.blocks.length;
  if (top) { b.textContent = '← ' + top.text; b.title = 'Volver a ' + top.text; b.setAttribute('aria-label', 'Volver a ' + top.text); }
}
function goTo(text) {
  if (!ready || !text) return;
  const r = parsePassages(text);
  if (!r.blocks.length) return;
  const canon = pasLabel(r.blocks);
  if (canon === pas.text) { scrollToResults(); return; }
  const had = !!pas.text;
  if (had) { nav.stack.push(navSnap()); if (nav.stack.length > 60) nav.stack.shift(); }
  if (!runPassages(canon, { noHash: true })) { if (had) nav.stack.pop(); syncBack(); return; }
  setHash('#' + pasHash(pas.blocks), true);
  scrollToResults();
  syncBack();
}
function restoreFrom(top) {
  runPassages(top.text, { restore: top });
  window.scrollTo(0, top.y);
  requestAnimationFrame(() => window.scrollTo(0, top.y));
  syncBack();
}
function goBack() {
  const top = nav.stack[nav.stack.length - 1];
  if (!top) return;
  let st = null; try { st = history.state; } catch (_) { /* sin historial */ }
  if (st && st.cdb) {                                   /* la entrada actual la agregó «ir»: atrás vuelve al pasaje anterior */
    history.back();
    setTimeout(() => { if (nav.stack[nav.stack.length - 1] === top) { nav.stack.pop(); restoreFrom(top); } }, 700);
  } else { nav.stack.pop(); restoreFrom(top); }
}
function onHashChange() {
  if (location.hash === '#fuentes') { openSources(); return; }
  const pt = pasHashText(); if (!pt) return;
  const r = parsePassages(pt), canon = r.blocks.length ? pasLabel(r.blocks) : '';
  if (!canon || canon === pas.text) return;
  const top = nav.stack[nav.stack.length - 1];
  if (top && top.text === canon) { nav.stack.pop(); restoreFrom(top); return; }      /* atrás */
  if (pas.text) { nav.stack.push(navSnap()); if (nav.stack.length > 60) nav.stack.shift(); }   /* adelante o enlace cambiado a mano */
  runPassages(canon);
  scrollToResults();
  syncBack();
}
""")

rep("  a.style.setProperty('--c', cssColorFor(it.type, it.votes));\n", '')

swap('function syncFlt() {', '/* texto plano de un pasaje para copiar', r"""function syncFlt() {
  const n = (state.kinds.every(Boolean) || tipState !== 'ready' ? 0 : 1) + (ls.book !== 'all' ? 1 : 0) + (state.minIdx !== DEFAULTS.minIdx ? 1 : 0);
  $('fltBtn').textContent = n ? 'Filtros (' + n + ')' : 'Filtros';
  $('fltBtn').title = n ? (n === 1 ? 'Hay 1 filtro activo' : 'Hay ' + n + ' filtros activos') : 'Votos mínimos, relación y libros';
}
/* la × del buscador solo aparece cuando hay texto */
function syncClear() { $('jumpClear').hidden = !$('jump').value; }
function syncCopy() {
  const b = $('lsCopy'), ok = !!(ls.cur && ls.cur.items.length) && vstate === 'ready';
  b.disabled = !ok;
  b.title = ok ? 'Copiar lista: todas las referencias según los filtros, con el texto de cada pasaje'
    : (vstate === 'error' ? 'No se pudo cargar el texto de los versículos.' : 'Se activa cuando termina de cargar el texto.');
}
const VIEW_ICONS = {
  txt: '<path d="M4 6h16M4 10h16M4 14h16M4 18h10"/>',
  chips: '<rect x="3.5" y="5" width="7" height="5" rx="1.5"/><rect x="13.5" y="5" width="7" height="5" rx="1.5"/><rect x="3.5" y="14" width="7" height="5" rx="1.5"/><rect x="13.5" y="14" width="7" height="5" rx="1.5"/>'
};
function syncViewItem() {
  const b = $('lsView'), cur = ls.cur, next = cur && cur.view === 'txt' ? 'chips' : 'txt';
  b.disabled = !cur;
  b.querySelector('span').textContent = next === 'txt' ? 'Ver con textos' : 'Ver compacto';
  b.querySelector('svg').innerHTML = VIEW_ICONS[next];
}
/* «Contraer/Expandir todo» y la flecha de cada versículo */
function setGroup(g, open) { g.classList.toggle('closed', !open); const t = g.querySelector('.ls-tog'); if (t) t.setAttribute('aria-expanded', String(open)); }
function setAllGroups(open) {
  ls.open = open; hideVtip();
  document.querySelectorAll('#listBody .ls-grp').forEach((g) => setGroup(g, open));
  if (open) requestAnimationFrame(remeasure);
}
function toggleGroup(g) {
  hideVtip();
  const open = g.classList.contains('closed');
  setGroup(g, open);
  if (open) { if (g.classList.contains('lv')) requestAnimationFrame(() => measureRows(g)); }
  else if (g.getBoundingClientRect().top < 0) g.scrollIntoView({ block: 'start' });
}

/* ---------- vista con textos o compacta ---------- */
function effView() {
  if (ls.view !== 'auto') return ls.view;
  let nv = 0; for (const b of pas.blocks) nv += b.v1 - b.v0 + 1;
  return nv <= TXT_MAX ? 'txt' : 'chips';
}
function bookFilter(key) {
  if (key.startsWith('b:')) { const b = +key.slice(2); return (k) => k === b; }
  const g = BGROUPS.find((x) => 'g:' + x.id === key);
  return g ? (k) => k >= g.a && k <= g.z : null;
}
function bookLabel(key, withArticle) {
  if (key.startsWith('b:')) return BOOKS[+key.slice(2)][0];
  const g = BGROUPS.find((x) => 'g:' + x.id === key);
  return g ? (withArticle ? g.en : g.name) : '';
}
function fillBookSelect(sb, perBook, total) {
  sb.textContent = '';
  if (ls.book.startsWith('b:') && !perBook[+ls.book.slice(2)]) ls.book = 'all';
  sb.append(new Option('Toda la Biblia (' + fmt(total) + ')', 'all'));
  const sum = (g) => { let n = 0; for (let b = g.a; b <= g.z; b++) n += perBook[b]; return n; };
  for (const [label, list] of [['Testamentos', BGROUPS.slice(0, 2)], ['Secciones', BGROUPS.slice(2)]]) {
    const og = document.createElement('optgroup'); og.label = label;
    for (const g of list) { const n = sum(g), key = 'g:' + g.id; if (n || ls.book === key) og.append(new Option(g.name + ' (' + fmt(n) + ')', key)); }
    if (og.children.length) sb.append(og);
  }
  const og = document.createElement('optgroup'); og.label = 'Libros';
  for (let b = 0; b < NB; b++) if (perBook[b]) og.append(new Option(BOOKS[b][0] + ' (' + fmt(perBook[b]) + ')', 'b:' + b));
  if (og.children.length) sb.append(og);
  sb.value = ls.book;
  if (sb.value !== ls.book) { ls.book = 'all'; sb.value = 'all'; }
}
const byVotes = (x, y) => y.votes - x.votes || x.ov - y.ov;
function sortCmp() {
  return ls.sort === 'orden' ? (x, y) => x.ov - y.ov || y.votes - x.votes
    : ls.sort === 'relacion' ? (x, y) => (y.k || 0) - (x.k || 0) || y.votes - x.votes || x.ov - y.ov
    : byVotes;
}
/* las 20 primeras según el orden elegido; en «Orden bíblico», las 20 más votadas puestas en orden bíblico */
function shownItems(arr, v) {
  if (arr.length <= LIMIT || ls.showAll.has(v)) return arr;
  if (ls.sort !== 'orden') return arr.slice(0, LIMIT);
  const top = new Set(arr.slice().sort(byVotes).slice(0, LIMIT));
  return arr.filter((it) => top.has(it));
}
const hashFor = (v, x) => '#' + pasHash([{ v0: v, v1: Math.min(TOTAL - 1, v + x), label: refText(v, x) }]);
const CHEV = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6 9l6 6 6-6"/></svg>';
function groupToggle(n, boxId) {
  const t = el('button', 'ls-vc ls-tog'); t.type = 'button';
  t.setAttribute('aria-expanded', String(ls.open)); t.setAttribute('aria-controls', boxId);
  t.title = 'Mostrar u ocultar sus referencias';
  t.append(document.createTextNode(fmt(n)), el('span', 'sr', n === 1 ? ' referencia' : ' referencias'), el('i', 'ls-chev'));
  return t;
}
/* una referencia con su texto: a la izquierda la cita, los votos y la clase; a la derecha el texto (3 líneas y ⌄) */
function rowFor(it) {
  const li = el('li', 'lv-row'), a = el('a', 'lv-go'), full = refText(it.ov, it.ox), bk = chapBook[it.oc];
  a.href = hashFor(it.ov, it.ox); a.dataset.go = full;
  a.dataset.v = String(it.ov); a.dataset.x = String(it.ox); a.dataset.mv = String(it.mv); a.dataset.mx = String(it.mx);
  const ref = el('span', 'lv-ref'), rv = el('span', 'lv-rv');
  rv.setAttribute('aria-hidden', 'true');
  rv.append(el('b', null, BOOKS[bk][1]), el('span', null, full.slice(BOOKS[bk][0].length + 1)));
  rv.title = full;
  ref.append(el('span', 'sr', full + '. '), rv);
  const meta = el('span', 'lv-meta');
  meta.append(el('small', null, it.votes === 1 ? '1 voto' : fmt(it.votes) + ' votos'));
  if (tipState === 'ready' && it.k) meta.append(tagFor(it.k));
  ref.append(meta);
  if (it.mx > 0) {
    const tg = ownTag(it.mv, it.mx), o = el('small', 'lv-own', '↔ ' + tg);
    o.title = 'Esta conexión abarca los versículos ' + tg + ' de ' + chapLabel(verseChap[it.mv]) + '.';
    ref.append(o);
  }
  const ok = vstate === 'ready', t = el('span', 'lv-txt' + (ok ? '' : ' wait'), ok ? '' : 'Cargando texto…');
  a.append(ref, el('span', 'sr', ': '), t);
  const ex = el('button', 'lv-exp'); ex.type = 'button'; ex.hidden = true;
  ex.setAttribute('aria-expanded', 'false'); ex.setAttribute('aria-label', 'Ver todo el texto de ' + full); ex.innerHTML = CHEV;
  li.append(a, ex);
  return li;
}
function txtGroup(v, arr) {
  const sec = el('section', 'ls-grp lv' + (ls.open ? '' : ' closed')), boxId = 'lsb' + v;
  sec.dataset.v = String(v);
  const head = el('div', 'lv-head'), h1 = el('div', 'lv-h1');
  h1.append(el('span', 'lv-hr', refText(v, 0)), groupToggle(arr.length, boxId));
  const vt = el('p', 'ls-vt lv-vt'); vt.dataset.v = String(v);
  head.append(h1, vt);
  const box = el('div', 'ls-box'); box.id = boxId;
  if (!arr.length) box.append(el('p', 'ls-none', 'Sin conexiones con estos filtros.'));
  else {
    const all = ls.showAll.has(v), ul = el('ul', 'lv-refs');
    for (const it of shownItems(arr, v)) ul.append(rowFor(it));
    box.append(ul);
    if (arr.length > LIMIT) {
      const mb = el('button', 'btn lv-more', all ? 'Ver menos' : 'Ver las ' + fmt(arr.length)); mb.type = 'button';
      mb.dataset.v = String(v); mb.setAttribute('aria-expanded', String(all));
      box.append(mb);
    }
  }
  sec.append(head, box);
  return sec;
}
/* vista compacta: el versículo (tocarlo lo abre con textos), la flecha para contraer y las fichas */
function chipsGroup(v, arr, vn, wide) {
  const n = arr.length, d = el('div', 'ls-grp' + (ls.open ? '' : ' closed')), boxId = 'lsb' + v;
  d.dataset.v = String(v);
  const sm = el('div', 'ls-sum'), go = el('a', 'ls-go'), vt = el('span', 'ls-vt');
  go.href = hashFor(v, 0); go.dataset.go = refText(v, 0); go.dataset.v = String(v);
  go.title = 'Ver ' + refText(v, 0) + ' con el texto de sus referencias';
  vt.dataset.v = String(v);
  go.append(el('span', 'ls-vn' + (wide ? ' wide' : ''), vn), vt);
  sm.append(go, groupToggle(n, boxId));
  const box = el('div', 'ls-box'); box.id = boxId;
  if (n) { const ul = el('ul', 'ls-refs'); for (const it of arr) ul.append(listRef(it)); box.append(ul); }
  else box.append(el('p', 'ls-none', 'Sin conexiones con estos filtros.'));
  d.append(sm, box);
  return d;
}
/* texto de las filas (hasta 8 versículos o 700 caracteres, como la ventana) y palabras en común con el versículo estudiado */
function stemsOfRange(v, x) {
  const out = new Set(), e = Math.min(TOTAL - 1, v + Math.min(x, 30));
  for (let i = rowAt(v).s; i <= e; i++) { const s = vtext[i]; if (s) for (const m of s.matchAll(OVW)) { const k = stemW(normW(m[0])); if (!NOHL.has(k)) out.add(k); } }
  return out;
}
function markNodes(t, shared) {
  if (!shared.size) return;
  for (const n of [...t.childNodes]) {
    if (n.nodeType !== 3) continue;
    const s = n.nodeValue, frag = document.createDocumentFragment(); let last = 0;
    for (const m of s.matchAll(OVW)) if (shared.has(stemW(normW(m[0])))) { frag.append(s.slice(last, m.index), el('mark', 'hl', m[0])); last = m.index + m[0].length; }
    if (last) { frag.append(s.slice(last)); n.replaceWith(frag); }
  }
}
function fillRows(root) {
  const cache = new Map();
  for (const a of root.querySelectorAll('a.lv-go')) {
    const t = a.querySelector('.lv-txt');
    if (t.dataset.done) continue;
    const v = +a.dataset.v, x = +a.dataset.x, e = Math.min(TOTAL - 1, v + x);
    t.textContent = ''; t.classList.remove('wait');
    let i = rowAt(v).s, prevCh = verseChap[v], shown = 0, used = 0;
    while (i <= e) {
      let j = i + 1; while (j < TOTAL && !vtext[j]) j++;
      const txt = vtext[i];
      if (txt) {
        if (shown && (shown >= 8 || used + txt.length > 700)) { t.append(document.createTextNode('[…]')); break; }
        if (x > 0 || i !== v || j - 1 !== v) t.append(el('sup', null, rowLabel(i, j - 1, prevCh)));
        t.append(document.createTextNode(txt + ' '));
        prevCh = verseChap[j - 1]; used += txt.length; shown++;
      }
      i = j;
    }
    if (!shown) t.textContent = 'La RV1909 no tiene texto propio para este versículo.';
    else {
      const key = a.dataset.mv + ':' + a.dataset.mx;
      let own = cache.get(key);
      if (!own) { own = stemsOfRange(+a.dataset.mv, +a.dataset.mx); cache.set(key, own); }
      markNodes(t, own);
    }
    t.dataset.done = '1';
  }
  requestAnimationFrame(() => { measureRows(root); checkSticky(root); });
}
/* ⌄ solo donde el texto no cabe en 3 líneas (se mide todo junto: un solo cálculo de diseño) */
function measureRows(root) {
  const rows = [...root.querySelectorAll('.lv-row')];
  for (const li of rows) if (!li.classList.contains('open')) li.classList.remove('trunc');
  const over = rows.map((li) => { const t = li.querySelector('.lv-txt'); return li.classList.contains('open') || t.scrollHeight > t.clientHeight + 2; });
  rows.forEach((li, k) => { if (!li.classList.contains('open')) li.classList.toggle('trunc', over[k]); li.querySelector('.lv-exp').hidden = !over[k]; });
}
/* el versículo estudiado se queda arriba al bajar, salvo que sea tan largo que tape media pantalla */
function checkSticky(root) {
  const hs = [...root.querySelectorAll('.lv-head')];
  hs.forEach((x) => x.classList.remove('nostick'));
  const hh = hs.map((x) => x.offsetHeight), lim = window.innerHeight * 0.45;
  hs.forEach((x, k) => x.classList.toggle('nostick', hh[k] > lim));
}
function remeasure() { if (ls.cur && ls.cur.view === 'txt') { const b = $('listBody'); measureRows(b); checkSticky(b); } }
function toggleRow(li) {
  const open = !li.classList.contains('open'), ex = li.querySelector('.lv-exp'), full = li.querySelector('a.lv-go').dataset.go;
  li.classList.toggle('open', open);
  ex.setAttribute('aria-expanded', String(open));
  ex.setAttribute('aria-label', (open ? 'Ver menos texto de ' : 'Ver todo el texto de ') + full);
  if (!open) {                                          /* al contraer, la fila puede quedar arriba de la pantalla: se deja a la vista */
    const hd = li.closest('.ls-grp').querySelector('.lv-head'), off = hd && !hd.classList.contains('nostick') ? hd.offsetHeight : 0, r = li.getBoundingClientRect();
    if (r.top < off) window.scrollBy(0, r.top - off - 6);
  }
}
function toggleShowAll(v) {
  const cur = ls.cur; if (!cur) return;
  const on = !ls.showAll.has(v);
  if (on) ls.showAll.add(v); else ls.showAll.delete(v);
  const old = $('listBody').querySelector('.ls-grp.lv[data-v="' + v + '"]');
  if (!old) return;
  const neu = txtGroup(v, cur.groups.get(v) || []);
  old.replaceWith(neu);
  if (vstate === 'ready') { fillOwn(neu.querySelector('.ls-vt')); fillRows(neu); }
  const mb = neu.querySelector('.lv-more');
  if (mb) {
    if (!on) { const r = mb.getBoundingClientRect(); if (r.bottom < 0 || r.top > window.innerHeight) mb.scrollIntoView({ block: 'center' }); }
    mb.focus({ preventScroll: true });
  }
}
function onListClick(e) {
  const t = e.target; if (!t || !t.closest) return;
  const go = t.closest('a.lv-go, a.ls-go');
  if (go) {
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;   /* con Ctrl o Cmd se abre en otra pestaña */
    e.preventDefault(); goTo(go.dataset.go); return;
  }
  const ex = t.closest('.lv-exp'); if (ex) { toggleRow(ex.closest('.lv-row')); return; }
  const mb = t.closest('.lv-more'); if (mb) { toggleShowAll(+mb.dataset.v); return; }
  const tg = t.closest('.ls-tog'); if (tg) toggleGroup(tg.closest('.ls-grp'));
}

function renderLista() {
  if (!ready) return;
  hideVtip(); setMenu(false); pressCancel();
  const has = pas.blocks.length > 0;
  $('resCard').hidden = !has; document.body.classList.toggle('has-res', has);
  const c = state.sel, minV = minVotes(), vtxt = minV === 1 ? '1 voto' : minV + ' votos';
  $('lsFallback').hidden = true; $('lsMsg').textContent = '';
  const body = $('listBody'), title = $('lsTitle'), sb = $('lsBook');
  body.textContent = '';
  syncBack();
  if (!has) {
    ls.cur = null; title.textContent = 'Pasajes a estudiar'; title.classList.remove('long'); $('chNav').hidden = true;
    $('lsSub').textContent = 'Escribe arriba uno o varios pasajes; por ejemplo, «Juan 3».';
    sb.textContent = ''; sb.append(new Option('Toda la Biblia', 'all')); sb.value = 'all';
    kindCounts = [0, 0, 0, 0]; updateLegendCounts();
    syncFlt(); syncCopy(); syncViewItem(); return;
  }
  const raw = pasItems(pas.blocks), tipOn = tipState === 'ready';
  kindCounts = [0, 0, 0, 0];
  for (const it of raw) kindCounts[it.k || 0]++;
  updateLegendCounts();
  const all = tipOn ? raw.filter((it) => state.kinds[it.k || 0]) : raw;
  const perBook = new Uint32Array(NB);
  for (const it of all) perBook[chapBook[it.oc]]++;
  fillBookSelect(sb, perBook, all.length);
  const bf = ls.book === 'all' ? null : bookFilter(ls.book);
  const items = bf ? all.filter((it) => bf(chapBook[it.oc])) : all;
  const groups = new Map();
  for (const it of items) { const g = groups.get(it.g); if (g) g.push(it); else groups.set(it.g, [it]); }
  const cmp = sortCmp();
  for (const g of groups.values()) g.sort(cmp);
  const view = effView(), single = pas.blocks.length === 1 && pas.blocks[0].v0 === pas.blocks[0].v1;
  const cur = { mode: 'pasajes', view, c, groups, items, blocks: pas.blocks, step: single ? 'verse' : 'chap' };
  ls.cur = cur;
  const inBook = ls.book !== 'all' ? ' en ' + bookLabel(ls.book, true) : '';
  const coTxt = kindsFilterText() ? ' · ' + kindsFilterText() : '';
  const label = pas.blocks.map((b) => b.label).join(' · ');
  title.textContent = label; title.classList.toggle('long', label.length > 32);
  let nv = 0; for (const b of pas.blocks) nv += b.v1 - b.v0 + 1;
  $('lsSub').textContent = plural(items.length, 'referencia', 'referencias') + ' con ' + vtxt + ' o más' + inBook + coTxt + ' · ' + plural(nv, 'versículo', 'versículos');
  /* flechas: solo si todo lo consultado está en un mismo capítulo; con un solo versículo, van de versículo en versículo */
  const one = pas.blocks.every((b) => verseChap[b.v0] === c && verseChap[b.v1] === c);
  $('chNav').hidden = !one;
  if (single) { const v = pas.blocks[0].v0; $('prev').disabled = v <= 0; $('next').disabled = v >= TOTAL - 1; }
  else { $('prev').disabled = c <= 0; $('next').disabled = c >= NCH - 1; }
  for (const [id, w] of [['prev', 'anterior'], ['next', 'siguiente']]) {
    const t = (single ? 'Versículo ' : 'Capítulo ') + w;
    $(id).setAttribute('aria-label', t); $(id).title = t;
  }
  sr.textContent = label + ': ' + plural(items.length, 'referencia', 'referencias') + '.';
  const frag = document.createDocumentFragment();
  if (view === 'txt') {
    for (const b of pas.blocks) for (let v = b.v0; v <= b.v1; v++) frag.append(txtGroup(v, groups.get(v) || []));
  } else {
    for (const b of pas.blocks) {
      const sec = el('section', 'ps-blk'), wide = verseChap[b.v0] !== verseChap[b.v1];
      let n = 0; for (let v = b.v0; v <= b.v1; v++) n += (groups.get(v) || []).length;
      if (pas.blocks.length > 1) { const hd = el('h4', 'ps-h', b.label); hd.append(el('small', null, plural(n, 'referencia', 'referencias'))); sec.append(hd); }
      for (let v = b.v0; v <= b.v1; v++) sec.append(chipsGroup(v, groups.get(v) || [], wide ? chapNum[verseChap[v]] + ':' + verseNo(v) : String(verseNo(v)), wide));
      frag.append(sec);
    }
  }
  body.append(frag);
  syncFlt(); syncViewItem();
  if (vstate === 'error') vprom = null;                 /* reintenta la descarga del texto al volver a dibujar */
  const p = loadVerseText();
  const done = () => {
    if (ls.cur !== cur) return;
    if (vstate === 'ready') { fillOwnAll(); if (view === 'txt') fillRows(body); }   /* sin texto (error de red) la lista funciona igual */
    else body.querySelectorAll('.lv-txt.wait').forEach((t) => { t.textContent = 'No se pudo cargar el texto.'; });
    syncCopy();
    $('lsMsg').textContent = [vstate === 'error' ? 'No se pudo cargar el texto de los versículos; los enlaces siguen funcionando.' : '',
      capState === 'error' ? 'No se pudieron cargar las conexiones dentro de un mismo capítulo; se muestran las demás.' : '',
      tipState === 'error' ? 'No se pudieron cargar las etiquetas de cita, paralelo y eco; la lista funciona sin ellas.' : ''].filter(Boolean).join(' ');
  };
  if (vstate === 'ready') done(); else p.then(done);
  syncCopy();
}

""")

rep("(ls.book >= 0 ? ' · solo ' + BOOKS[ls.book][0] : '')", "(ls.book !== 'all' ? ' · solo ' + bookLabel(ls.book) : '')")

# copiar un pasaje (pulsación larga) y aviso breve
rep('/* menú ⋮ del título */', r"""let toastTimer = 0;
function toast(msg) {
  const t = $('toast'); t.textContent = msg; t.hidden = false;
  clearTimeout(toastTimer); toastTimer = setTimeout(() => { t.hidden = true; }, 2000);
}
function copyPassage(a) {
  const v = +a.dataset.v, x = a.classList.contains('lv-go') || a.classList.contains('cite') ? (+a.dataset.x || 0) : 0, ref = refText(v, x);
  if (vstate !== 'ready') { toast('Espera: el texto aún se está cargando.'); return; }
  copyText(ref + ' — ' + passageText(v, x) + ' (RV1909)').then((ok) => {
    toast(ok ? 'Copiado: ' + ref : 'No se pudo copiar ' + ref + '.');
    if (ok) sr.textContent = 'Copiado: ' + ref + '.';
  });
}
/* menú ⋮ del título */""")

swap('function wireLista() {', '/* ---------- selección ---------- */', r"""function wireLista() {
  $('lsort').addEventListener('change', () => { ls.sort = $('lsort').value; renderLista(); });
  $('lsBook').addEventListener('change', () => { ls.book = $('lsBook').value; renderLista(); });
  $('fltBtn').addEventListener('click', () => {
    const box = $('fltBox'), open = box.hidden;
    box.hidden = !open; $('fltBtn').setAttribute('aria-expanded', String(open));
  });
  $('lsOpen').addEventListener('click', () => setAllGroups(true));
  $('lsClose').addEventListener('click', () => setAllGroups(false));
  $('lsCopy').addEventListener('click', onCopy);
  $('lsView').addEventListener('click', () => {
    if (!ls.cur) return;
    ls.view = ls.cur.view === 'txt' ? 'chips' : 'txt';
    renderLista(); scrollToResults();
  });
  $('lsBack').addEventListener('click', goBack);
  wireMenu();
  $('listBody').addEventListener('click', onListClick);
  let rt = 0;
  window.addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(remeasure, 150); });
  if (document.fonts && document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', () => requestAnimationFrame(remeasure));
}

""")

rep("if (runPassages($('jump').value)) $('jump').blur();\n  });", "if (runPassages($('jump').value, { clearNav: true })) $('jump').blur();\n  });")
rep("""  $('prev').addEventListener('click', () => goChapter(state.sel - 1));
  $('next').addEventListener('click', () => goChapter(state.sel + 1));""", """  $('prev').addEventListener('click', () => step(-1));
  $('next').addEventListener('click', () => step(1));""")
rep("""function syncHash() {
  try {
    const h = pas.blocks.length ? '#' + pasHash(pas.blocks) : '';
    if (h && location.hash !== h) location.replace(h);
  } catch (e) { /* sin hash */ }
}""", """function syncHash() {
  const h = pas.blocks.length ? '#' + pasHash(pas.blocks) : '';
  if (h && location.hash !== h) setHash(h, false);      /* sin agregar entradas al historial; conserva la marca de «ir» */
}""")
rep("if (pending !== null) { const t = pending; pending = null; if (runPassages(t)) $('jump').blur(); }",
    "if (pending !== null) { const t = pending; pending = null; if (runPassages(t, { clearNav: true })) $('jump').blur(); }")
rep("  wireCites();\n", "  wireCites();\n  try { history.scrollRestoration = 'manual'; } catch (_) { /* el navegador decide */ }   /* al ir y volver, el lugar en la lista lo pone la página */\n")
rep("""  window.addEventListener('hashchange', () => {
    if (location.hash === '#fuentes') { openSources(); return; }
    const pt = pasHashText(); if (!pt) return;
    const r = parsePassages(pt), canon = r.blocks.length ? pasLabel(r.blocks) : '';
    if (canon && canon !== pas.text) runPassages(canon);
  });""", "  window.addEventListener('hashchange', onHashChange);")
swap('/* El texto (unos 4 MB) se baja en segundo plano', 'init();', r"""/* El texto (unos 4 MB) se baja en segundo plano al abrir la página, porque la lista lo muestra; no en ahorro de datos ni en
   redes 2G (ahí se baja con la primera búsqueda). */
function prefetchVerseText() {
  const nc = navigator.connection;
  if (nc && (nc.saveData || /(^|-)2g$/.test(nc.effectiveType || ''))) return;
  setTimeout(loadVerseText, 700);
}
""")

assert 'details.ls-grp' not in h and 'state.types' not in h and "getElementById('legend')" not in h and "$('legend')" not in h, 'restos de la versión anterior'
open(DST, 'w', encoding='utf-8').write(h)
print('ok', len(h.encode('utf-8')), 'bytes')
