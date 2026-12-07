"""v46: la versión de la Biblia tiene su propio botón, junto a «Aa», con la versión a la vista («RV1909 ▾», «BES ▾» o
«Las dos ▾»); «Aa» queda solo para el tamaño de letra. En pantallas muy angostas el botón dice «RV», «BES» o «Ambas»."""
W = '..'
s = open(f'{W}/index.v45_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

CHEV = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6 9l6 6 6-6"/></svg>'
# ---------- HTML ----------
rep('''      <div class="menu sizebox">
        <button class="btn" type="button" id="sizeBtn" aria-haspopup="menu" aria-expanded="false" aria-controls="sizeMenu" aria-label="Tamaño de letra y versión" title="Tamaño de letra y versión">Aa</button>
        <div class="menu-pop" id="sizeMenu" role="menu" aria-label="Tamaño de letra y versión" hidden></div>
      </div>''', '''      <div class="menu verbox">
        <button class="btn" type="button" id="verBtn" aria-haspopup="menu" aria-expanded="false" aria-controls="verMenu" aria-label="Versión: Reina-Valera 1909" title="Versión de la Biblia: Reina-Valera 1909"><span class="vb-l">RV1909</span><span class="vb-s">RV</span>''' + CHEV + '''</button>
        <div class="menu-pop" id="verMenu" role="menu" aria-label="Versión de la Biblia" hidden></div>
      </div>
      <div class="menu sizebox">
        <button class="btn" type="button" id="sizeBtn" aria-haspopup="menu" aria-expanded="false" aria-controls="sizeMenu" aria-label="Tamaño de letra" title="Tamaño de letra">Aa</button>
        <div class="menu-pop" id="sizeMenu" role="menu" aria-label="Tamaño de letra" hidden></div>
      </div>''')

# ---------- estilos ----------
rep('''/* Estudio o Lectura, junto a «Aa».''', '''/* Estudio o Lectura, junto a la versión y a «Aa».''')
rep('''#sizeBtn[aria-expanded="true"] { background: var(--grid); }''', '''#sizeBtn[aria-expanded="true"], #verBtn[aria-expanded="true"] { background: var(--grid); }
/* la versión, a la vista: «RV1909 ▾»; en pantallas muy angostas, «RV ▾» */
.verbox #verBtn { display: inline-flex; align-items: center; gap: 3px; padding: 0 8px 0 11px; font-weight: 600; white-space: nowrap; }
#verBtn svg { flex: none; width: 15px; height: 15px; fill: none; stroke: var(--ink-2); stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; }
.vb-s { display: none; }
@media (max-width: 350px) { .vb-l { display: none; } .vb-s { display: inline; } .verbox #verBtn { padding: 0 6px 0 9px; } }
#verMenu { min-width: 236px; }
@media (max-width: 360px) { .mode-row { position: relative; } .mode-row .verbox, .mode-row .sizebox { position: static; } }   /* el menú de la versión, dentro de la pantalla: alineado con la fila */
#verMenu button { height: auto; min-height: 44px; padding-top: 5px; padding-bottom: 5px; }
#verMenu .sz-chk { flex: none; width: 18px; text-align: center; visibility: hidden; }
#verMenu [aria-checked="true"] .sz-chk { visibility: visible; }
#verMenu .sz-name { flex: 1 1 auto; }
#verMenu .sz-name small { display: block; margin-top: 1px; font-size: 12px; color: var(--ink-2); }''')

# ---------- código ----------
# «Aa»: solo los tamaños; la versión, en su propio menú
rep('''  const sep = el('div', 'sz-sep'); sep.setAttribute('role', 'separator');
  m.append(sep, lab('Versión del texto'));
  for (const [k, name, hint] of VER_OPTS) {
    const it = el('button'); it.type = 'button'; it.dataset.ver = k;
    it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', String(k === verPref));
    const chk = el('span', 'sz-chk', '✓'), nm = el('span', 'sz-name', name);
    chk.setAttribute('aria-hidden', 'true');
    if (hint) nm.append(el('small', null, hint));
    it.append(chk, nm);
    m.append(it);
  }''', '''  const vm = $('verMenu'), vb = $('verBtn');            /* la versión: su propio botón, junto a «Aa» */
  for (const [k, name, hint] of VER_OPTS) {
    const it = el('button'); it.type = 'button'; it.dataset.ver = k;
    it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', String(k === verPref));
    const chk = el('span', 'sz-chk', '✓'), nm = el('span', 'sz-name', name);
    chk.setAttribute('aria-hidden', 'true');
    if (hint) nm.append(el('small', null, hint));
    it.append(chk, nm);
    vm.append(it);
  }
  syncVerBtn();
  vb.addEventListener('click', (e) => setVerMenu(vm.hidden, e.detail === 0));   /* con teclado (detail 0) entra a la versión actual */
  vm.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[role="menuitemradio"]'); if (!it) return;
    applyVer(it.dataset.ver, true);
    setVerMenu(false);
    if (e.detail === 0) vb.focus();
  });
  document.addEventListener('click', (e) => { if (!vm.hidden && !(e.target.closest && e.target.closest('.verbox'))) setVerMenu(false); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !vm.hidden) { setVerMenu(false); vb.focus(); } });
  vm.addEventListener('keydown', (e) => {
    const items = [...vm.querySelectorAll('button')], i = items.indexOf(document.activeElement);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); const n = items.length, d = e.key === 'ArrowDown' ? 1 : -1;
      items[i < 0 ? (d > 0 ? 0 : n - 1) : (i + d + n) % n].focus();
    } else if (e.key === 'Tab') setVerMenu(false);
  });''')
rep('''  m.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[role="menuitemradio"]'); if (!it) return;
    if (it.dataset.ver) applyVer(it.dataset.ver, true); else applySize(it.dataset.tam, true);
    setSizeMenu(false);''', '''  m.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[role="menuitemradio"]'); if (!it) return;
    applySize(it.dataset.tam, true);
    setSizeMenu(false);''')
rep('''function setSizeMenu(open, focusSel) {
  const m = $('sizeMenu'), b = $('sizeBtn');
  if (!m || m.hidden === !open) return;
  m.hidden = !open; b.setAttribute('aria-expanded', String(open));
  if (open) {
    setMenu(false); hideVtip();''', '''function setSizeMenu(open, focusSel) {
  const m = $('sizeMenu'), b = $('sizeBtn');
  if (!m || m.hidden === !open) return;
  m.hidden = !open; b.setAttribute('aria-expanded', String(open));
  if (open) {
    setMenu(false); setVerMenu(false); hideVtip();''')
rep('''  if (open) { hideVtip(); setSizeMenu(false); if (focusFirst) { const f = m.querySelector('button:not(:disabled):not([hidden])'); if (f) f.focus(); } }''',
    '''  if (open) { hideVtip(); setSizeMenu(false); setVerMenu(false); if (focusFirst) { const f = m.querySelector('button:not(:disabled):not([hidden])'); if (f) f.focus(); } }''')
rep('''function setSizeMenu(open, focusSel) {''', '''function setVerMenu(open, focusSel) {
  const m = $('verMenu'), b = $('verBtn');
  if (!m || m.hidden === !open) return;
  m.hidden = !open; b.setAttribute('aria-expanded', String(open));
  if (open) {
    setMenu(false); setSizeMenu(false); hideVtip();
    if (focusSel) { const f = m.querySelector('[aria-checked="true"]') || m.querySelector('button'); if (f) f.focus(); }
  }
}
const VER_BTN = { rv: ['RV1909', 'RV'], bes: ['BES', 'BES'], ambas: ['Las dos', 'Ambas'] };
function syncVerBtn() {                                 /* el botón dice la versión que se está usando */
  const b = $('verBtn'), [l, sh] = VER_BTN[verPref] || VER_BTN.rv, o = VER_OPTS.find((x) => x[0] === verPref) || VER_OPTS[0];
  b.querySelector('.vb-l').textContent = l; b.querySelector('.vb-s').textContent = sh;
  b.setAttribute('aria-label', 'Versión: ' + o[1]); b.title = 'Versión de la Biblia: ' + o[1];
}
function setSizeMenu(open, focusSel) {''')
rep('''  document.querySelectorAll('#sizeMenu [data-ver], #lsMenu [data-ver]').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.ver === k)));
  if (k === verPref) return;
  verPref = k;''', '''  document.querySelectorAll('#verMenu [data-ver], #lsMenu [data-ver]').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.ver === k)));
  if (k === verPref) return;
  verPref = k;
  syncVerBtn();''')

# ---------- textos que mandaban a «Aa» por la versión ----------
rep('''    <p>En «Aa» se elige la versión del texto:''', '''    <p>En el botón de la versión, junto a «Aa», se elige la versión del texto:''')
rep('''   elegida en «Aa»; con «Las dos»''', '''   elegida en el botón de la versión; con «Las dos»''')
rep('''También puedes elegir la Biblia en Español Sencillo en «Aa».\'''', '''También puedes elegir la Biblia en Español Sencillo con el botón de la versión, arriba.\'''')
rep('''También puedes buscar en la Reina-Valera 1909 (en «Aa»).\'''', '''También puedes buscar en la Reina-Valera 1909 (con el botón de la versión, arriba).\'''')
rep('''    ['Nuevo: modo Lectura.', ' Junto a «Aa», elige «Lectura» y el pasaje''', '''    ['Nuevo: modo Lectura.', ' Arriba, elige «Lectura» y el pasaje''')

open(f'{W}/build/index.html', 'w', encoding='utf-8').write(s)
print('ok')
