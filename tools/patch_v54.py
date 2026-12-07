r"""v54: arreglos de lo que se vio en el teléfono.
- En Estudio, junto a «Griego», el botón es un «+» (color, nota o estudio); si el versículo tiene color o nota, o está
  en un estudio, aparece además el listón (del color, si tiene).
- Las × para cerrar son un dibujo centrado (no una letra, que en Android quedaba corrida).
- Con el teclado abierto, las ventanas (la hoja del versículo y los diálogos) caben arriba de él y se desplazan
  completas: en Android el teclado achica la pantalla (interactive-widget=resizes-content) y las ventanas miden en %
  de ella; además, el cuadro donde se escribe se lleva a la vista.
- La barra del estudio sin ‹ › cuando el estudio tiene un solo pasaje."""
import os, re
W = '..'
s = open(f'{W}/index.v53_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

XI = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>'
CHL = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M14.5 6l-6 6 6 6"/></svg>'
CHR = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9.5 6l6 6-6 6"/></svg>'

# ---------- el teclado: Android achica la pantalla, y las ventanas miden en % de ella ----------
rep('''<meta name="viewport" content="width=device-width, initial-scale=1">''',
    '''<meta name="viewport" content="width=device-width, initial-scale=1, interactive-widget=resizes-content">''')
rep('''max-height: 88vh; margin: auto auto 0;''', '''max-height: 88vh; max-height: 88%; margin: auto auto 0;''')
rep('''.src { width: min(760px, calc(100vw - 20px)); max-height: calc(100vh - 20px);''', '''.src { width: min(760px, calc(100vw - 20px)); max-height: calc(100vh - 20px); max-height: calc(100% - 20px);''')
rep('''  .src { width: calc(100vw - 12px); max-height: calc(100vh - 12px); }''', '''  .src { width: calc(100vw - 12px); max-height: calc(100vh - 12px); max-height: calc(100% - 12px); }''')
rep('''.wd { width: min(460px, calc(100vw - 20px)); max-height: calc(100vh - 20px);''', '''.wd { width: min(460px, calc(100vw - 20px)); max-height: calc(100vh - 20px); max-height: calc(100% - 20px);''')
rep('''border-bottom: 0; max-height: 86vh; }''', '''border-bottom: 0; max-height: 86vh; max-height: 86%; }''')

# ---------- las × y las flechas: dibujos centrados ----------
s, n = re.subn(r'(<button class="src-x" type="button" id="\w+" aria-label="Cerrar">)×(</button>)', lambda m: m.group(1) + XI + m.group(2), s)
assert n == 7, n
rep('''<button class="btn rds-x" type="button" id="rdsClose" aria-label="Cerrar">×</button>''', '''<button class="btn rds-x" type="button" id="rdsClose" aria-label="Cerrar">''' + XI + '''</button>''')
rep('''<button class="news-x" type="button" id="newsX" aria-label="Cerrar">×</button>''', '''<button class="news-x" type="button" id="newsX" aria-label="Cerrar">''' + XI + '''</button>''')
rep('''title="Dejar el estudio">×</button>''', '''title="Dejar el estudio">''' + XI + '''</button>''')
rep('''title="Pasaje anterior del estudio">‹</button>''', '''title="Pasaje anterior del estudio">''' + CHL + '''</button>''')
rep('''title="Pasaje siguiente del estudio">›</button>''', '''title="Pasaje siguiente del estudio">''' + CHR + '''</button>''')
rep('''  const xb = el('button', 'vx', '×'); xb.type = 'button'; xb.setAttribute('aria-label', 'Cerrar');''',
    '''  const xb = el('button', 'vx'); xb.innerHTML = XI_SVG; xb.type = 'button'; xb.setAttribute('aria-label', 'Cerrar');''')
rep('''    for (const [a, sym, name, off] of [['up', '↑', 'Subir', k === 0], ['dn', '↓', 'Bajar', k === x.it.length - 1], ['rm', '×', 'Quitar', false]]) {
      const b = el('button', 'std-ib', sym); b.type = 'button';''', '''    for (const [a, sym, name, off] of [['up', ST_UP, 'Subir', k === 0], ['dn', ST_DN, 'Bajar', k === x.it.length - 1], ['rm', XI_SVG, 'Quitar', false]]) {
      const b = el('button', 'std-ib'); b.innerHTML = sym; b.type = 'button';''')
rep('''.rds-x { width: 36px; padding: 0; font-size: 22px; line-height: 1; }''', '''.btn.rds-x { display: grid; place-items: center; width: 36px; padding: 0; font-size: 22px; line-height: 1; }   /* .btn (más abajo) le ponía 14 px a los lados: la × quedaba corrida */
.xi { display: block; width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; }
.news-x .xi, .vtip .vx .xi { width: 16px; height: 16px; }''')

# ---------- Estudio: «+», y el listón si hay color, nota o estudio ----------
rep('''.lv-mk { flex: none; display: grid; place-items: center; width: 30px; height: 26px; padding: 0; border: 0; border-radius: 6px; background: none; color: var(--ink-2); cursor: pointer; }''',
    '''.lv-mk { flex: none; display: inline-flex; align-items: center; justify-content: center; gap: 1px; min-width: 30px; height: 26px; padding: 0 5px; border: 0; border-radius: 6px; background: none; color: var(--ink-2); cursor: pointer; }''')
rep('''.lv-mk svg { width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linejoin: round; }
.lv-head[data-mk] .lv-mk svg, .lv-pin[data-mk] .lv-mk svg { fill: var(--mkc); stroke: var(--mkc); }''',
    '''.lv-mk svg { flex: none; width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linejoin: round; stroke-linecap: round; }
.lv-mk .mk-pl { stroke-width: 2; }
.lv-mk .mk-rb { display: none; width: 16px; height: 16px; fill: var(--ink-2); stroke: var(--ink-2); }
.lv-head.mk-has .lv-mk .mk-rb, .lv-pin.mk-has .lv-mk .mk-rb { display: block; }
.lv-head[data-mk] .lv-mk .mk-rb, .lv-pin[data-mk] .lv-mk .mk-rb { fill: var(--mkc); stroke: var(--mkc); }''')
rep('''const MK_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 3.5h11v17l-5.5-4-5.5 4z"/></svg>';''',
    '''const MK_ICON = '<svg class="mk-pl" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 5.5v13M5.5 12h13"/></svg><svg class="mk-rb" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 3.5h11v17l-5.5-4-5.5 4z"/></svg>';
const XI_SVG = \'''' + XI + '''\';
const ST_UP = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 19V5.5M6.5 11L12 5.5l5.5 5.5"/></svg>';
const ST_DN = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 5v13.5M6.5 13l5.5 5.5 5.5-5.5"/></svg>';''')
rep('''  mk.setAttribute('aria-label', 'Marcar o escribir una nota en ' + refText(v, 0)); mk.title = 'Marcador y nota';''',
    '''  mk.setAttribute('aria-label', 'Color, nota o estudio para ' + refText(v, 0)); mk.title = 'Color, nota o estudio';''')
rep('''  if (e.classList.contains('lv-head')) {
    const p = e.previousElementSibling;
    if (p && p.classList.contains('lv-pin')) { if (tag) p.dataset.mk = tag; else delete p.dataset.mk; }
    const mb = e.querySelector('.lv-mk');
    if (mb) mb.setAttribute('aria-label', (tag ? 'Cambiar el marcador o la nota de ' : 'Marcar o escribir una nota en ') + refText(v, 0) + (x && x.c ? ' (marcado en ' + mkName(x.c).toLowerCase() + ')' : ''));''',
    '''  if (e.classList.contains('lv-head')) {
    const inSt = stCovers(v), has = !!tag || inSt;     /* el listón: con color, con nota o en un estudio */
    e.classList.toggle('mk-has', has);
    const p = e.previousElementSibling;
    if (p && p.classList.contains('lv-pin')) { if (tag) p.dataset.mk = tag; else delete p.dataset.mk; p.classList.toggle('mk-has', has); }
    const mb = e.querySelector('.lv-mk');
    if (mb) {
      const what = [];
      if (x && x.c) what.push('marcado en ' + mkName(x.c).toLowerCase());
      if (n) what.push('con nota');
      if (inSt) what.push('en un estudio');
      mb.setAttribute('aria-label', 'Color, nota o estudio para ' + refText(v, 0) + (what.length ? ' (' + what.join(', ') + ')' : ''));
    }''')
rep('''function mkPaintAll() {
  const b = $('listBody'); if (!b || !ready) return;
  const m = mkLoad();
  if (!Object.keys(m).length && !b.querySelector('.mk-on')) return;
  for (const h of b.querySelectorAll('.ls-grp[data-v] > .lv-head')) { const v = +h.parentElement.dataset.v; if (m[v] || h.classList.contains('mk-on')) mkPaintEl(h, m[v] || null, v); }''',
    '''function mkPaintAll() {
  const b = $('listBody'); if (!b || !ready) return;
  const m = mkLoad(), anySt = stLoad().length > 0;
  if (!Object.keys(m).length && !anySt && !b.querySelector('.mk-on, .mk-has')) return;
  for (const h of b.querySelectorAll('.ls-grp[data-v] > .lv-head')) {
    const v = +h.parentElement.dataset.v;
    if (m[v] || h.classList.contains('mk-on') || h.classList.contains('mk-has') || (anySt && stCovers(v))) mkPaintEl(h, m[v] || null, v);
  }''')
rep('''    if (x.dataset.mk) pin.dataset.mk = x.dataset.mk; else delete pin.dataset.mk;   /* con el color del marcador */''',
    '''    if (x.dataset.mk) pin.dataset.mk = x.dataset.mk; else delete pin.dataset.mk;   /* con el color del marcador */
    pin.classList.toggle('mk-has', x.classList.contains('mk-has'));''')
# qué versículos están en algún estudio (para el listón)
rep('''let ST = null, stCur = null, stCtx = '', stEditing = false, stSaveT = 0, stDelT = 0, stPickItems = null, stUndo = null;''',
    '''let ST = null, stCur = null, stCtx = '', stEditing = false, stSaveT = 0, stDelT = 0, stPickItems = null, stUndo = null, stCover = null;
function stCovers(v) {                                  /* ¿el versículo está en algún estudio? */
  if (!stCover) { stCover = new Set(); for (const x of stLoad()) for (const p of x.it) for (let i = p.v; i <= p.v + p.x; i++) stCover.add(i); }
  return stCover.has(v);
}''')
rep('''function stStore() {
  try { localStorage.setItem(ST_KEY, JSON.stringify(stLoad())); return true; } catch (_) { toast('No se pudo guardar en este dispositivo.'); return false; }
}''', '''function stStore() {
  stCover = null; Promise.resolve().then(mkPaintAll);   /* el listón de los versículos que entran o salen */
  try { localStorage.setItem(ST_KEY, JSON.stringify(stLoad())); return true; } catch (_) { toast('No se pudo guardar en este dispositivo.'); return false; }
}''')
rep('''if (e.key === ST_KEY) { ST = null; stHomeSync();''', '''if (e.key === ST_KEY) { ST = null; stCover = null; mkPaintAll(); stHomeSync();''')

# ---------- la barra del estudio: sin ‹ › con un solo pasaje ----------
rep('''  $('stBarPrev').hidden = $('stBarNext').hidden = k < 0;''', '''  $('stBarPrev').hidden = $('stBarNext').hidden = k < 0 || n < 2;''')

# ---------- con el teclado abierto, el cuadro donde se escribe queda a la vista ----------
rep('''/* ---------- la flecha para ir arriba ----------''', '''/* ---------- el teclado ----------
   Al abrirse, el cuadro donde se escribe (en la hoja de un versículo o en un diálogo) se lleva a la vista dentro de
   su ventana, que ya cabe arriba del teclado. */
function wireKeyboard() {
  const vv = window.visualViewport; if (!vv) return;
  let t = 0;
  vv.addEventListener('resize', () => {
    clearTimeout(t);
    t = setTimeout(() => {
      const a = document.activeElement;
      if (a && (a.tagName === 'TEXTAREA' || a.tagName === 'INPUT') && a.closest('dialog[open]')) { try { a.scrollIntoView({ block: 'nearest' }); } catch (_) { /* sin desplazar */ } }
    }, 90);
  });
}

/* ---------- la flecha para ir arriba ----------''')
rep('''wireSources(); wireReport(); wireMk(); wireSt(); wireToTop(); wireSize();''', '''wireSources(); wireReport(); wireMk(); wireSt(); wireToTop(); wireKeyboard(); wireSize();''')

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
