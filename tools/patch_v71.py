r"""v71: el buscador desde la barra de arriba (la lupa junto a la cita: aparece ahí mismo, sin perder el lugar; también con
«/»); mantener presionada la flecha de un versículo o la ⌄ de una conexión abre un menú corto para todos («Ver todas las
conexiones» / «Ver solo los versículos»; «Ver textos completos» / «Ver textos en 3 líneas»), con los mismos nombres en
el menú ⋮; en Proyectar, la cita va debajo del versículo, en proporción a su letra."""
import os
W = '..'
s = open(f'{W}/index.v70_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

rep("""  version: 70, fecha: '2 de diciembre de 2026',""", """  version: 71, fecha: '2 de diciembre de 2026',""")

# ---------- 1. el buscador desde la barra de arriba ----------
LUPA = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5"/></svg>'
rep("""          <span class="rd-run-t" id="rdRunT"></span>""",
    """          <button class="rd-run-q" type="button" id="rdRunQ" aria-label="Buscar otro pasaje" title="Buscar (o cambiar el modo, la versión o los filtros)">""" + LUPA + """<span class="rd-run-t" id="rdRunT"></span></button>""")
rep(""".rd-run-t { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font: 600 17px/1.2 var(--font-display); }""",
    """.rd-run-t { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font: 600 17px/1.2 var(--font-display); }
/* la cita de la barra, con su lupa: abre el buscador ahí mismo */
.rd-run-q { flex: 1 1 auto; min-width: 0; display: flex; align-items: center; gap: 7px; height: 40px; margin-left: -8px; padding: 0 8px; border: 0; border-radius: 8px; background: none; color: inherit; text-align: left; cursor: pointer; }
.rd-run-q:hover { background: var(--grid); }
.rd-run-q:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }
.rd-run-q svg { flex: none; width: 18px; height: 18px; fill: none; stroke: var(--ink-2); stroke-width: 2.2; stroke-linecap: round; }
/* el buscador flotante: el mismo de arriba, encima de la página (con su lugar guardado para que nada se mueva) */
.toolbar.flot { position: fixed; z-index: 80; top: calc(8px + env(safe-area-inset-top, 0px)); left: 50%; transform: translateX(-50%); width: var(--qw, auto); max-width: calc(100vw - 16px); box-shadow: 0 18px 48px rgba(0, 0, 0, 0.32); }
.toolbar.flot:has(#fltBox:not([hidden])) { max-height: calc(100% - 16px); overflow-y: auto; overscroll-behavior: contain; }
.q-veil { position: fixed; inset: 0; z-index: 79; background: rgba(0, 0, 0, 0.28); touch-action: none; }
.q-veil[hidden] { display: none; }""")
rep("""<button type="button" class="totop" id="toTop\"""", """<div class="q-veil" id="qVeil" hidden></div>
<button type="button" class="totop" id="toTop\"""")
rep("""    if (runPassages($('jump').value, { clearNav: true })) { addRecent(pas.text); $('jump').blur(); }""",
    """    if (runPassages($('jump').value, { clearNav: true })) { addRecent(pas.text); $('jump').blur(); qClose(); }""")
rep("""    if (runPassages(b.dataset.t, { clearNav: true })) { addRecent(pas.text); jump.blur(); }""",
    """    if (runPassages(b.dataset.t, { clearNav: true })) { addRecent(pas.text); jump.blur(); qClose(); }""")
rep("""    setMode(on, true); renderLista();""", """    qClose(); setMode(on, true); renderLista();""")

# ---------- 2. Proyectar: la cita debajo del versículo, en proporción a la letra ----------
rep("""    <p class="pj-ref" id="pjRef"></p>\n""", "")
rep(""".pj-ref { flex: none; margin: 1.2vh 0 0; text-align: right; font: 600 clamp(15px, 3.4vh, 44px)/1.2 var(--font-body); color: var(--pj-dim); }""",
    """.pj-tx .pj-cite { display: block; margin-top: 0.5em; text-align: right; font: 600 max(16px, 0.5em)/1.2 var(--font-body); color: var(--pj-dim); }   /* la cita, debajo del versículo y en proporción a su letra */""")
rep("""    $('pjRef').textContent = ''; say = s.t;""", """    say = s.t;""")
rep("""    $('pjRef').textContent = two ? ref : ref + ' · ' + verShort();
    say = ref + '. ' + tx.textContent;""",
    """    say = ref + '. ' + tx.textContent;
    const ct = el('span', 'pj-cite', two ? ref : ref + ' · ' + verShort()); ct.id = 'pjRef'; tx.append(ct);   /* la cita, debajo del versículo (cuenta al ajustar la letra) */""")
rep("""  $('pjTx').className = 'pj-tx'; $('pjTx').textContent = ''; $('pjRef').textContent = ''; $('pjN').textContent = '';""",
    """  $('pjTx').className = 'pj-tx'; $('pjTx').textContent = ''; $('pjN').textContent = '';""")

# ---------- 3. los nombres nuevos (menú ⋮ y el menú corto) ----------
rep("""<span>Ocultar conexiones</span></button>""", """<span>Ver solo los versículos</span></button>""")
rep("""<span>Mostrar conexiones</span></button>""", """<span>Ver todas las conexiones</span></button>""")

# ---------- 4. el código: el buscador flotante y el menú de mantener presionado ----------
rep("""/* leer el capítulo del versículo: Lectura, con el versículo a la vista y marcado un momento */""", r"""/* ---------- el buscador desde la barra de arriba ----------
   La cita de la barra (con su lupa) o la tecla «/» abren el buscador de arriba encima de la página, sin perder el lugar:
   otro pasaje o palabras, el modo, la versión, «Aa», el orden y los filtros. Se cierra al buscar, al cambiar de modo,
   con Esc o tocando fuera (ese toque no hace nada más). Mientras flota, un espacio igual guarda su lugar. */
let qSp = null;
const qOn = () => $('toolbar').classList.contains('flot');
function qOpen() {
  const tb = $('toolbar'), j = $('jump');
  if (!qOn()) {
    setMenu(false); hideVtip();
    qSp = el('div', 'tb-space'); qSp.style.height = tb.offsetHeight + 'px'; qSp.setAttribute('aria-hidden', 'true');
    tb.style.setProperty('--qw', tb.offsetWidth + 'px');
    tb.before(qSp); tb.classList.add('flot'); $('qVeil').hidden = false;
  }
  try { j.focus({ preventScroll: true }); j.select(); } catch (_) { /* sin foco */ }
}
function qClose() {
  if (!qOn()) return;
  const tb = $('toolbar');
  tb.classList.remove('flot'); tb.style.removeProperty('--qw');
  if (qSp) { qSp.remove(); qSp = null; }
  $('qVeil').hidden = true;
  setSizeMenu(false); setVerMenu(false); showRecent(false);
}
function wireQ() {
  $('rdRunQ').addEventListener('click', () => (qOn() ? qClose() : qOpen()));
  window.addEventListener('pointerdown', (e) => {         /* tocar fuera lo cierra, y ese toque no hace nada más (como los menús) */
    if (!qOn() || $('toolbar').contains(e.target) || $('rdRunQ').contains(e.target)) return;
    qClose(); menuEat = performance.now(); e.stopImmediatePropagation();
    if (e.pointerType === 'mouse') e.preventDefault();
  }, true);
  window.addEventListener('keydown', (e) => {            /* Esc: primero lo de dentro (la lista de recientes, la versión, «Aa»), luego el buscador */
    if (e.key === 'Escape' && qOn()) { if ($('recent').hidden && $('verMenu').hidden && $('sizeMenu').hidden) qClose(); return; }
  }, true);
  document.addEventListener('keydown', (e) => {
    if (e.key !== '/' || e.ctrlKey || e.metaKey || e.altKey || document.querySelector('dialog[open]')) return;
    const t = e.target; if (t && t.closest && t.closest('input, textarea, select, [contenteditable]')) return;
    e.preventDefault();
    const r = $('toolbar').getBoundingClientRect();
    if (!qOn() && r.bottom > 40 && r.top < innerHeight) { const j = $('jump'); j.focus(); j.select(); } else qOpen();   /* «/»: el buscador (si no se ve, flotando) */
  });
  window.addEventListener('resize', () => { if (qOn() && qSp) $('toolbar').style.setProperty('--qw', qSp.offsetWidth + 'px'); });
  for (const t of ['popstate', 'hashchange']) window.addEventListener(t, qClose);   /* atrás o adelante del navegador: se cierra */
}
/* ---------- mantener presionada una flecha: lo mismo para todos ----------
   La flecha de un versículo (mostrar u ocultar sus conexiones) y la ⌄ de una conexión (su texto completo o en 3 líneas):
   tocarlas cambia solo esa; mantenerlas presionadas (o con clic derecho) abre un menú corto que lo hace con todas, con
   solo las opciones que cambian algo. */
const LP_SEL = '.ls-tog, .lv-exp';
let lp = null;                                          /* { b, x, y, timer, done, until } */
function lpCancel() { if (lp && !lp.done) clearTimeout(lp.timer); if (!lp || !lp.done) lp = null; }
function lpItems(b) {
  const body = $('listBody'), out = [];
  if (b.classList.contains('ls-tog')) {
    const gs = [...body.querySelectorAll('.ls-grp')], closed = gs.filter((g) => g.classList.contains('closed')).length;
    if (gs.length < 2) return out;
    if (closed > 0) out.push(['Ver todas las conexiones', $('lsOpen').querySelector('svg').outerHTML, () => setAllGroups(true)]);
    if (closed < gs.length) out.push(['Ver solo los versículos', $('lsClose').querySelector('svg').outerHTML, () => setAllGroups(false)]);
  } else {
    const rows = [...body.querySelectorAll('.lv-row')].filter((li) => !li.querySelector('.lv-exp').hidden), open = rows.filter((li) => li.classList.contains('open')).length;
    if (rows.length < 2) return out;
    const ic = (k) => '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + FULL_ICONS[k] + '</svg>';
    if (open < rows.length) out.push(['Ver textos completos', ic('on'), () => setFull(true)]);
    if (open > 0) out.push(['Ver textos en 3 líneas', ic('off'), () => setFull(false)]);
  }
  return out;
}
function lpClose() { const m = $('lpMenu'); if (m && !m.hidden) { m.hidden = true; m.textContent = ''; } }
function lpOpen(b) {
  const items = lpItems(b); if (!items.length) return false;
  setMenu(false); hideVtip();
  let m = $('lpMenu');
  if (!m) { m = el('div', 'menu-pop lp-menu'); m.id = 'lpMenu'; m.setAttribute('role', 'menu'); m.setAttribute('aria-label', 'Para todos'); document.body.append(m); }
  m.textContent = '';
  for (const [t, svg, fn] of items) {
    const it = el('button'); it.type = 'button'; it.setAttribute('role', 'menuitem');
    it.innerHTML = svg; it.append(el('span', null, t));
    it.addEventListener('click', () => { lpClose(); lp = null; fn(); });
    m.append(it);
  }
  m.hidden = false;
  const r = b.getBoundingClientRect(), h = m.offsetHeight, w = m.offsetWidth;
  const top = r.bottom + 6 + h <= innerHeight - 8 ? r.bottom + 6 : Math.max(8, r.top - 6 - h);
  m.style.top = Math.round(top) + 'px'; m.style.left = Math.round(Math.max(8, Math.min(innerWidth - 8 - w, r.right - w))) + 'px';
  const f = m.querySelector('button'); if (f) try { f.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
  return true;
}
function wireLp() {
  const body = $('listBody');
  MENUS.push(['lpMenu', lpClose]);                      /* tocar fuera lo cierra (y ese toque no hace nada más) */
  body.addEventListener('pointerdown', (e) => {
    const b = e.target.closest && e.target.closest(LP_SEL);
    if (!b || (e.pointerType === 'mouse' && e.button !== 0)) return;
    lp = null;
    const p = { b, x: e.clientX, y: e.clientY, done: false, until: 0, timer: 0 };
    p.timer = setTimeout(() => {
      if (lp !== p) return;
      if (lpOpen(b)) { p.done = true; p.until = performance.now() + 4000; try { if (navigator.vibrate) navigator.vibrate(12); } catch (_) { /* sin vibración */ } }
      else lp = null;
    }, PRESS_MS);
    lp = p;
  });
  window.addEventListener('pointermove', (e) => { if (lp && !lp.done && Math.hypot(e.clientX - lp.x, e.clientY - lp.y) > 10) lpCancel(); }, true);
  const up = () => { if (!lp) return; if (lp.done) lp.until = performance.now() + 700; else lpCancel(); };
  window.addEventListener('pointerup', up, true);
  window.addEventListener('pointercancel', up, true);
  body.addEventListener('contextmenu', (e) => {           /* mantener presionado (o clic derecho): el menú, no el del navegador */
    const b = e.target.closest && e.target.closest(LP_SEL); if (!b) return;
    e.preventDefault();
    if (lp && lp.done && lp.b === b) return;
    if (lp) clearTimeout(lp.timer);
    if (lpOpen(b)) lp = { b, done: true, until: performance.now() + 700 }; else lp = null;
  });
  body.addEventListener('click', (e) => {                 /* el toque que abrió el menú no cambia esa flecha */
    if (!lp || !lp.done) return;
    const b = e.target.closest && e.target.closest(LP_SEL);
    if (b === lp.b && performance.now() < lp.until) { e.preventDefault(); e.stopImmediatePropagation(); }
    lp = null;
  }, true);
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') lpClose(); });
  window.addEventListener('scroll', () => { if (!lp || !lp.done || performance.now() > lp.until) lpClose(); }, { passive: true });   /* fijo junto a la flecha: si la página se mueve, se cierra */
}
/* leer el capítulo del versículo: Lectura, con el versículo a la vista y marcado un momento */""")
rep("""  wireMz();
  $('listBody').addEventListener('click', onListClick);""", """  wireMz();
  wireQ();
  wireLp();
  $('listBody').addEventListener('click', onListClick);""")
rep(""".mz-meta { margin: 0 0 10px; color: var(--ink-2); font-size: 13px; }""", """.mz-meta { margin: 0 0 10px; color: var(--ink-2); font-size: 13px; }
#lpMenu { position: fixed; right: auto; bottom: auto; z-index: 75; min-width: 236px; }   /* el menú de mantener presionada una flecha: junto a ella */
#lpMenu button { height: 46px; font-size: 15px; }
.ls-tog, .lv-exp { -webkit-touch-callout: none; -webkit-user-select: none; user-select: none; }""")

# ---------- novedades ----------
rep("""    ['Nuevo: en Estudio, el número de cada versículo.', ' La cita completa va en la barra de arriba (que ahora cambia en cuanto el texto del versículo queda debajo de ella) y al empezar cada pasaje.'],
    ['Memorizar:', ' toca un versículo y elige «Memorizar»; con ‹ y › pasas al anterior o al siguiente sin cerrar la ventana. «Mis versículos de memoria» te dice cuáles repasar cada día.'],
    ['Menú ⋮ más ordenado:', ' primero lo del pasaje, luego lo tuyo, la vista y el texto. «Mostrar conexiones» y «Ocultar conexiones» reemplazan a «Expandir todo» y «Contraer todo».']""",
    """    ['Nuevo: busca desde la barra de arriba.', ' Toca la lupa junto a la cita y el buscador aparece ahí mismo, sin perder tu lugar: otro pasaje, el modo, la versión o los filtros.'],
    ['Mantén presionada una flecha.', ' La de un versículo ofrece «Ver todas las conexiones» o «Ver solo los versículos»; la de una conexión, «Ver textos completos» o «Ver textos en 3 líneas».'],
    ['Proyectar:', ' la cita va debajo del versículo, en proporción a su letra.']""")

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
