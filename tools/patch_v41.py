"""v41: velocidades de lectura en voz alta. «1×» es ahora 0.8 de la velocidad del navegador (que para leer la Biblia
se oye apresurada) y hay de 0.5× a 1.5× contando desde ahí. El botón abre una lista, como el de las voces."""
W = '..'
s = open(f'{W}/index.v40_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:140])
    s = s.replace(old, new)

# ---------- HTML ----------
rep('''      <button type="button" id="ttsRate" aria-label="Velocidad: normal" title="Velocidad">1×</button>''',
    '''      <div class="tts-rbox"><button type="button" id="ttsRate" aria-haspopup="menu" aria-expanded="false" aria-controls="ttsRates" aria-label="Velocidad: 1×, normal" title="Velocidad">1×</button>
        <div class="menu-pop" id="ttsRates" role="menu" aria-label="Velocidad" hidden></div></div>''')

# ---------- estilos: los botones de la barra, sin tocar los de las listas que abren ----------
rep('''.tts-ctl button { width: 42px; height: 44px; padding: 0; display: grid; place-items: center; border: 1px solid var(--axis); border-radius: 8px; background: var(--surface); }
.tts-ctl button:hover { background: var(--grid); }''', '''.tts-ctl > button, .tts-vbox > button, .tts-rbox > button { width: 42px; height: 44px; padding: 0; display: grid; place-items: center; border: 1px solid var(--axis); border-radius: 8px; background: var(--surface); }
.tts-ctl > button:hover, .tts-vbox > button:hover, .tts-rbox > button:hover { background: var(--grid); }''')
rep('''#ttsRate { font: 600 13px/1 var(--font-body); font-variant-numeric: tabular-nums; }
.tts-vbox { position: relative; }''', '''#ttsRate { font: 600 12.5px/1 var(--font-body); font-variant-numeric: tabular-nums; letter-spacing: -0.01em; }
.tts-vbox, .tts-rbox { position: relative; }''')
rep('''#ttsVoices { top: auto; bottom: calc(100% + 8px); min-width: 250px; max-height: min(60vh, 420px); overflow-y: auto; }
#ttsVoice[aria-expanded="true"] { background: var(--grid); }
#ttsVoices .sz-chk { flex: none; width: 18px; text-align: center; visibility: hidden; }
#ttsVoices [aria-checked="true"] .sz-chk { visibility: visible; }
#ttsVoices .sz-name { flex: 1 1 auto; min-width: 0; overflow: hidden; text-overflow: ellipsis; }
#ttsVoices .sz-name small { display: block; margin-top: 1px; font-size: 12px; color: var(--ink-2); }
#ttsVoices button { height: auto; min-height: 44px; padding-top: 6px; padding-bottom: 6px; }''', '''.tts .menu-pop { top: auto; bottom: calc(100% + 8px); max-height: min(60vh, 420px); overflow-y: auto; }
#ttsVoices { min-width: 250px; }
#ttsRates { min-width: 170px; }
#ttsVoice[aria-expanded="true"], #ttsRate[aria-expanded="true"] { background: var(--grid); }
.tts .menu-pop .sz-chk { flex: none; width: 18px; text-align: center; visibility: hidden; }
.tts .menu-pop [aria-checked="true"] .sz-chk { visibility: visible; }
.tts .menu-pop .sz-name { flex: 1 1 auto; min-width: 0; overflow: hidden; text-overflow: ellipsis; }
.tts .menu-pop .sz-name small { display: block; margin-top: 1px; font-size: 12px; color: var(--ink-2); }
.tts .menu-pop button { height: auto; min-height: 44px; padding-top: 6px; padding-bottom: 6px; }''')
rep('''@media (max-width: 400px) { .tts { padding-left: 6px; padding-right: 6px; } .tts-in { gap: 4px; } .tts-ctl { gap: 3px; } .tts-ctl button { width: 40px; } }''',
    '''@media (max-width: 400px) { .tts { padding-left: 6px; padding-right: 6px; } .tts-in { gap: 4px; } .tts-ctl { gap: 3px; } .tts-ctl > button, .tts-vbox > button, .tts-rbox > button { width: 40px; } }''')

# ---------- código ----------
rep('''const TTS_RATES = [0.8, 1, 1.2, 1.5], TTS_RATE_KEY = 'conexiones-biblia-velocidad', TTS_VOICE_KEY = 'conexiones-biblia-voz';''',
    '''/* velocidades: «1×» es 0.8 de la velocidad del navegador, que para leer la Biblia se oye apresurada (0.5× es 0.4) */
const TTS_SPEEDS = [[0.5, 'muy lenta'], [0.75, 'lenta'], [1, 'normal'], [1.25, 'rápida'], [1.5, 'muy rápida']], TTS_BASE = 0.8;
const TTS_RATE_KEY = 'conexiones-biblia-velocidad', TTS_VOICE_KEY = 'conexiones-biblia-voz';
const ttsSpeedName = (r) => (TTS_SPEEDS.find(([x]) => x === r) || [0, ''])[1];''')
rep('''  rb.textContent = TTS.rate + '×'; rb.setAttribute('aria-label', 'Velocidad: ' + (TTS.rate === 1 ? 'normal' : TTS.rate + ' veces'));''',
    '''  rb.textContent = TTS.rate + '×'; rb.setAttribute('aria-label', 'Velocidad: ' + TTS.rate + '×, ' + ttsSpeedName(TTS.rate));''')
rep('''  u.rate = TTS.rate;''', '''  u.rate = Math.round(TTS.rate * TTS_BASE * 100) / 100;''')
rep('''  TTS.cur = null; setVoiceMenu(false); ttsUi(); ttsWake(false);''', '''  TTS.cur = null; setVoiceMenu(false); setRateMenu(false); ttsUi(); ttsWake(false);''')
rep('''  m.hidden = !open; b.setAttribute('aria-expanded', String(open));
  if (!open) return;
  m.textContent = '';
  for (const v of ttsVoices()) {''', '''  m.hidden = !open; b.setAttribute('aria-expanded', String(open));
  if (!open) return;
  setRateMenu(false);
  m.textContent = '';
  for (const v of ttsVoices()) {''')
rep('''function wireTts() {
  if (!TTS_OK) return;
  try { const r = parseFloat(localStorage.getItem(TTS_RATE_KEY)); if (TTS_RATES.includes(r)) TTS.rate = r; } catch (_) { /* sin memoria */ }''', '''function setRateMenu(open) {
  const m = $('ttsRates'), b = $('ttsRate');
  if (m.hidden === !open) return;
  m.hidden = !open; b.setAttribute('aria-expanded', String(open));
  if (!open) return;
  setVoiceMenu(false);
  m.textContent = '';
  for (const [r, name] of TTS_SPEEDS) {
    const it = el('button'); it.type = 'button'; it.dataset.rate = String(r);
    it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', String(r === TTS.rate));
    const chk = el('span', 'sz-chk', '✓'), nm = el('span', 'sz-name', r + '×');
    chk.setAttribute('aria-hidden', 'true');
    nm.append(el('small', null, name));
    it.append(chk, nm); m.append(it);
  }
  const f = m.querySelector('[aria-checked="true"]'); if (f) f.focus();
}
/* flechas, Escape y Tab dentro de una lista de la barra */
function ttsMenuKeys(m, close, btn) {
  m.addEventListener('keydown', (e) => {
    const items = [...m.querySelectorAll('button')], i = items.indexOf(document.activeElement);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); const n = items.length, d = e.key === 'ArrowDown' ? 1 : -1;
      if (n) items[i < 0 ? (d > 0 ? 0 : n - 1) : (i + d + n) % n].focus();
    } else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); close(); btn.focus(); }
    else if (e.key === 'Tab') close();
  });
}
function wireTts() {
  if (!TTS_OK) return;
  try {                                                 /* la versión anterior guardaba la velocidad del navegador (0.8, 1, 1.2 o 1.5) */
    const r = parseFloat(localStorage.getItem(TTS_RATE_KEY)), k = TTS_SPEEDS.some(([x]) => x === r) ? r : { 0.8: 1, 1.2: 1.5 }[r];
    if (k) TTS.rate = k;
  } catch (_) { /* sin memoria */ }''')
rep('''  $('ttsRate').addEventListener('click', () => {
    TTS.rate = TTS_RATES[(TTS_RATES.indexOf(TTS.rate) + 1) % TTS_RATES.length];
    try { localStorage.setItem(TTS_RATE_KEY, String(TTS.rate)); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ }
    ttsUi();
    if (TTS.state === 'play') ttsSay();                 /* la frase actual, ya con la nueva velocidad */
  });''', '''  const rm = $('ttsRates'), rb = $('ttsRate');
  rb.addEventListener('click', () => setRateMenu(rm.hidden));
  rm.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[role="menuitemradio"]'); if (!it) return;
    TTS.rate = +it.dataset.rate;
    try { localStorage.setItem(TTS_RATE_KEY, String(TTS.rate)); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ }
    setRateMenu(false); rb.focus({ preventScroll: true }); ttsUi();
    if (TTS.state === 'play') ttsSay();                 /* la frase actual, ya con la nueva velocidad */
  });
  ttsMenuKeys(rm, () => setRateMenu(false), rb);
  document.addEventListener('click', (e) => { if (!rm.hidden && !(e.target.closest && e.target.closest('.tts-rbox'))) setRateMenu(false); });''')
rep('''  m.addEventListener('keydown', (e) => {
    const items = [...m.querySelectorAll('button')], i = items.indexOf(document.activeElement);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); const n = items.length, d = e.key === 'ArrowDown' ? 1 : -1;
      if (n) items[i < 0 ? (d > 0 ? 0 : n - 1) : (i + d + n) % n].focus();
    } else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); setVoiceMenu(false); vb.focus(); }
    else if (e.key === 'Tab') setVoiceMenu(false);
  });''', '''  ttsMenuKeys(m, () => setVoiceMenu(false), vb);''')

# ---------- fuentes y método ----------
rep('''Algunas voces de computadora funcionan por internet; las del teléfono suelen funcionar sin conexión.</p>''',
    '''La velocidad normal (1×) es un poco más pausada que la de la voz sin ajustar (0.8 de la del navegador), y se puede elegir de 0.5× a 1.5×. Algunas voces de computadora funcionan por internet; las del teléfono suelen funcionar sin conexión.</p>''')

open(f'{W}/build/index.html', 'w', encoding='utf-8').write(s)
print('ok')
