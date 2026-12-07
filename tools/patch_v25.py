"""v25: botón «Aa» junto a «Filtros» con cuatro tamaños de letra para los textos bíblicos; cada dispositivo recuerda el suyo."""
SRC = '../index.v24_published.html'
DST = '../build/index.html'
h = open(SRC, encoding='utf-8').read()


def rep(old, new):
    global h
    n = h.count(old)
    assert n == 1, f'{n} coincidencias para {old[:90]!r}'
    h = h.replace(old, new)


# --- CSS: los tamaños de los textos bíblicos y de las citas dependen de --fs y --fsr
S = [
    ('.vtip .vt { font: 600 19px/1.15 var(--font-display);', '.vtip .vt { font: 600 calc(19px * var(--fsr)) /1.15 var(--font-display);'),
    ('.vtip .vs { margin: 0 0 7px; font: 400 16px/1.5 var(--font-display); }', '.vtip .vs { margin: 0 0 7px; font: 400 calc(16px * var(--fs)) /1.5 var(--font-display); }'),
    ('.ls-vn { flex: 0 0 30px; text-align: right; font: 600 14px/1.45 var(--font-body);', '.ls-vn { flex: 0 0 30px; text-align: right; font: 600 calc(14px * var(--fsr)) /1.45 var(--font-body);'),
    ('.ls-vt { flex: 1 1 auto; min-width: 0; font: 400 16px/1.45 var(--font-display); color: var(--ink); }', '.ls-vt { flex: 1 1 auto; min-width: 0; font: 400 calc(16px * var(--fs)) /1.45 var(--font-display); color: var(--ink); }'),
    ('.ls-own { color: var(--ink-2); font-size: 11.5px;', '.ls-own { color: var(--ink-2); font-size: calc(11.5px * var(--fsr));'),
    ('background: var(--surface); color: var(--ink); font-size: 13px; line-height: 1.35; text-decoration: none; }', 'background: var(--surface); color: var(--ink); font-size: calc(13px * var(--fsr)); line-height: 1.35; text-decoration: none; }'),
    ('.ls-ref small { color: var(--ink-2); font-size: 11px;', '.ls-ref small { color: var(--ink-2); font-size: calc(11px * var(--fsr));'),
    ('  .ls-vt { font-size: 15px; }', '  .ls-vt { font-size: calc(15px * var(--fs)); }'),
    ('.lv-hr { font: 600 13px/1.3 var(--font-body);', '.lv-hr { font: 600 calc(13px * var(--fsr)) /1.3 var(--font-body);'),
    ('margin: 2px 0 0; font: 400 17px/1.45 var(--font-display); color: var(--ink); border-radius: 6px;', 'margin: 2px 0 0; font: 400 calc(17px * var(--fs)) /1.45 var(--font-display); color: var(--ink); border-radius: 6px;'),
    ('.lv-go { display: grid; grid-template-columns: 76px minmax(0, 1fr);', '.lv-go { display: grid; grid-template-columns: calc(76px * var(--fsr)) minmax(0, 1fr);'),
    ('gap: 2px; padding-top: 1px; font-size: 13px; line-height: 1.25;', 'gap: 2px; padding-top: 1px; font-size: calc(13px * var(--fsr)); line-height: 1.25;'),
    ('.lv-rv b { font-size: 14px; font-weight: 600; }', '.lv-rv b { font-size: calc(14px * var(--fsr)); font-weight: 600; }'),
    ('.lv-meta small, .lv-own { color: var(--ink-2); font-size: 11.5px; }', '.lv-meta small, .lv-own { color: var(--ink-2); font-size: calc(11.5px * var(--fsr)); }'),
    ('min-width: 0; font: 400 16px/1.45 var(--font-display); overflow-wrap: break-word; }', 'min-width: 0; font: 400 calc(16px * var(--fs)) /1.45 var(--font-display); overflow-wrap: break-word; }'),
    ('.lv-txt sup { margin: 0 3px 0 1px; font: 600 10px/1 var(--font-body);', '.lv-txt sup { margin: 0 3px 0 1px; font: 600 calc(10px * var(--fsr)) /1 var(--font-body);'),
    ('.lv-more { display: block; margin: 6px 0 2px 88px;', '.lv-more { display: block; margin: 6px 0 2px calc(76px * var(--fsr) + 12px);'),
    ('  .lv-vt { font-size: 16.5px; }', '  .lv-vt { font-size: calc(16.5px * var(--fs)); }'),
    ('  .lv-go { grid-template-columns: 70px minmax(0, 1fr); column-gap: 10px; }', '  .lv-go { grid-template-columns: calc(70px * var(--fsr)) minmax(0, 1fr); column-gap: 10px; }'),
    ('  .lv-txt { font-size: 15px; }', '  .lv-txt { font-size: calc(15px * var(--fs)); }'),
    ('  .lv-more { margin-left: 80px; }', '  .lv-more { margin-left: calc(70px * var(--fsr) + 10px); }'),
]
for a, b in S:
    rep(a, b)

rep('@media (prefers-reduced-motion: reduce)', r'''/* ---------- tamaño de letra: --fs para los textos bíblicos, --fsr (más moderado) para las citas ---------- */
:root { --fs: 1; --fsr: 1; }
:root[data-tam="s"] { --fs: 0.88; --fsr: 0.94; }
:root[data-tam="l"] { --fs: 1.15; --fsr: 1.08; }
:root[data-tam="xl"] { --fs: 1.32; --fsr: 1.16; }
.sizebox #sizeBtn { width: 42px; padding: 0; font: 600 16px/1 var(--font-display); }
#sizeBtn[aria-expanded="true"] { background: var(--grid); }
#sizeMenu { min-width: 210px; }
#sizeMenu button { height: 44px; }
#sizeMenu .sz-chk { flex: none; width: 18px; text-align: center; visibility: hidden; }
#sizeMenu [aria-checked="true"] .sz-chk { visibility: visible; }
#sizeMenu .sz-name { flex: 1 1 auto; }
#sizeMenu .sz-demo { flex: none; font-family: var(--font-display); font-weight: 600; line-height: 1; color: var(--ink-2); }
@media (max-width: 400px) { .ord-row #fltBtn { padding: 0 10px; } .sizebox #sizeBtn { width: 38px; } .ord-row select { padding-left: 8px; } }
@media (max-width: 340px) { .ord-row { position: relative; flex-wrap: wrap; } .ord-row .field { flex: 1 1 100%; } .ord-row .sizebox { position: static; } }   /* en pantallas muy angostas los botones bajan a otra línea */   /* que «Más votados primero» quepa junto a los dos botones */
@media (prefers-reduced-motion: reduce)''')

# --- HTML: el botón junto a «Filtros»
rep('''      <button class="btn" type="button" id="fltBtn" aria-expanded="false" aria-controls="fltBox">Filtros</button>
''', '''      <button class="btn" type="button" id="fltBtn" aria-expanded="false" aria-controls="fltBox">Filtros</button>
      <div class="menu sizebox">
        <button class="btn" type="button" id="sizeBtn" aria-haspopup="menu" aria-expanded="false" aria-controls="sizeMenu" aria-label="Tamaño de letra" title="Tamaño de letra">Aa</button>
        <div class="menu-pop" id="sizeMenu" role="menu" aria-label="Tamaño de letra" hidden></div>
      </div>
''')

# --- JS: el menú ⋮ cierra el de tamaño (y viceversa)
rep("  if (open) { hideVtip(); if (focusFirst) { const f = m.querySelector('button:not(:disabled)'); if (f) f.focus(); } }",
    "  if (open) { hideVtip(); setSizeMenu(false); if (focusFirst) { const f = m.querySelector('button:not(:disabled)'); if (f) f.focus(); } }")

rep('/* ---------- selección ---------- */', r'''/* ---------- tamaño de letra: cada dispositivo recuerda el suyo ---------- */
const SIZES = [['s', 'Pequeña', 0.88], ['m', 'Normal', 1], ['l', 'Grande', 1.15], ['xl', 'Muy grande', 1.32]];
const SIZE_KEY = 'conexiones-biblia-tamano';
function savedSize() {
  try { const v = localStorage.getItem(SIZE_KEY); return SIZES.some((s) => s[0] === v) ? v : 'm'; } catch (_) { return 'm'; }
}
function applySize(v, save) {
  if (v === 'm') delete document.documentElement.dataset.tam; else document.documentElement.dataset.tam = v;
  if (save) { try { localStorage.setItem(SIZE_KEY, v); } catch (_) { /* sin memoria: vale solo mientras la página esté abierta */ } }
  document.querySelectorAll('#sizeMenu [role="menuitemradio"]').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.tam === v)));
  requestAnimationFrame(remeasure);                     /* cambian las filas que no caben en 3 líneas */
}
function setSizeMenu(open, focusSel) {
  const m = $('sizeMenu'), b = $('sizeBtn');
  if (!m || m.hidden === !open) return;
  m.hidden = !open; b.setAttribute('aria-expanded', String(open));
  if (open) {
    setMenu(false); hideVtip();
    if (focusSel) { const f = m.querySelector('[aria-checked="true"]') || m.querySelector('button'); if (f) f.focus(); }
  }
}
function wireSize() {
  const m = $('sizeMenu'), b = $('sizeBtn');
  for (const [k, name, f] of SIZES) {
    const it = el('button'); it.type = 'button'; it.dataset.tam = k;
    it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', 'false');
    const chk = el('span', 'sz-chk', '✓'), demo = el('span', 'sz-demo', 'Aa');
    chk.setAttribute('aria-hidden', 'true'); demo.setAttribute('aria-hidden', 'true');
    demo.style.fontSize = Math.round(17 * f) + 'px';
    it.append(chk, el('span', 'sz-name', name), demo);
    m.append(it);
  }
  applySize(savedSize(), false);
  b.addEventListener('click', (e) => setSizeMenu(m.hidden, e.detail === 0));   /* con teclado (detail 0) entra al tamaño actual */
  m.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[role="menuitemradio"]'); if (!it) return;
    applySize(it.dataset.tam, true); setSizeMenu(false);
    if (e.detail === 0) b.focus();
  });
  document.addEventListener('click', (e) => { if (!m.hidden && !(e.target.closest && e.target.closest('.sizebox'))) setSizeMenu(false); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !m.hidden) { setSizeMenu(false); b.focus(); } });
  m.addEventListener('keydown', (e) => {
    const items = [...m.querySelectorAll('button')], i = items.indexOf(document.activeElement);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); const n = items.length, d = e.key === 'ArrowDown' ? 1 : -1;
      items[i < 0 ? (d > 0 ? 0 : n - 1) : (i + d + n) % n].focus();
    } else if (e.key === 'Tab') setSizeMenu(false);
  });
}

/* ---------- selección ---------- */''')
rep('  wireLista(); wireSources();', '  wireLista(); wireSources(); wireSize();')

open(DST, 'w', encoding='utf-8').write(h)
print('ok', len(h.encode('utf-8')))
