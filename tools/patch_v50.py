"""v50:
- «Continuar donde te quedaste»: se guarda el último pasaje (o búsqueda) y el versículo donde ibas; al abrir la página sin
  un pasaje, un botón lo reabre en ese lugar.
- Temporizador de la voz: en el botón de la velocidad, «Detener en» 15, 30, 45 o 60 minutos. Al cumplirse, termina el
  versículo que lee y se detiene (si está en pausa, se detiene). Mientras corre, junto a «Leyendo» se ven los minutos que faltan.
- «Reportar un error»: abajo de la página y en el menú ⋮; abre un mensaje por correo o WhatsApp con la página, el pasaje,
  el modo, la versión, el tamaño de letra y el dispositivo ya escritos."""
W = '..'
s = open(f'{W}/index.v49_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

# ---------- estilos ----------
rep('#ttsRates { min-width: 170px; }', '''#ttsRates { min-width: 236px; }
#ttsRate { position: relative; }
#ttsRate.tm-on::after { content: ""; position: absolute; top: 5px; right: 5px; width: 6px; height: 6px; border-radius: 50%; background: var(--ink); }   /* hay temporizador */
.tts-st { max-width: 100%; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.tts .menu-pop .tm-row { display: flex; gap: 4px; padding: 2px 2px 4px; }
.tts .menu-pop .tm-row button { flex: 1 1 0; justify-content: center; min-width: 0; padding: 0; gap: 0; font-variant-numeric: tabular-nums; }
.tts .menu-pop .tm-row button[aria-checked="true"] { background: var(--ink); color: var(--surface); }''')
rep('.news { padding: 14px 16px 16px; }', '''/* «Continuar donde te quedaste», al abrir la página sin un pasaje */
.resume { display: grid; grid-template-columns: minmax(0, 1fr) auto; align-items: center; gap: 2px 12px; width: 100%; padding: 12px 14px 12px 16px; color: var(--ink); font: inherit; text-align: left; cursor: pointer; }
.resume[hidden] { display: none; }
.resume:hover { background: var(--grid); }
.rs-l { grid-column: 1; font-size: 12.5px; color: var(--ink-2); }
.rs-r { grid-column: 1; min-width: 0; font: 600 18px/1.25 var(--font-display); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.rs-a { grid-column: 2; grid-row: 1 / span 2; width: 22px; height: 22px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; color: var(--ink-2); }
/* reportar un error */
.rep { width: min(440px, calc(100vw - 20px)); }
.rep-go { display: flex; flex-wrap: wrap; gap: 10px; margin: 14px 0 4px; }
.rep-go .btn { display: inline-flex; align-items: center; justify-content: center; flex: 1 1 140px; height: 44px; color: var(--ink); font-weight: 600; text-decoration: none; }
.news { padding: 14px 16px 16px; }''')

# ---------- marcado ----------
rep('''  <div class="main">
    <section class="card news" id="news"''', '''  <div class="main">
    <button type="button" class="card resume" id="resume" hidden><span class="rs-l">Continuar donde te quedaste</span><span class="rs-r" id="resumeRef"></span><svg class="rs-a" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 5l7 7-7 7"/></svg></button>
    <section class="card news" id="news"''')
rep('''<button type="button" class="linkbtn" data-src>Fuentes y método</button></p>''',
    '''<button type="button" class="linkbtn" data-src>Fuentes y método</button> · <button type="button" class="linkbtn" data-rep>Reportar un error</button></p>''')
rep('''<span>Ver textos completos</span></button>
                </div>''', '''<span>Ver textos completos</span></button>
                  <button type="button" role="menuitem" id="lsRep" data-rep><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 3.8l9.2 16H2.8z"/><path d="M12 10v4.6"/><path d="M12 17.4v.2"/></svg><span>Reportar un error</span></button>
                </div>''')
rep('''<dialog class="src" id="fuentes" aria-labelledby="srcTitle">''', '''<dialog class="src rep" id="repDlg" aria-labelledby="repTitle">
  <div class="src-head">
    <h2 id="repTitle">Reportar un error</h2>
    <button class="src-x" type="button" id="repX" aria-label="Cerrar">×</button>
  </div>
  <div class="src-body">
    <p>Se abrirá un mensaje para el autor con la página, el pasaje y tu dispositivo ya escritos. Solo agrega qué pasó y, si puedes, una captura de pantalla.</p>
    <div class="rep-go">
      <a class="btn" id="repMail" href="#">Por correo</a>
      <a class="btn" id="repWa" href="#" target="_blank" rel="noopener">Por WhatsApp</a>
    </div>
  </div>
</dialog>
<dialog class="src" id="fuentes" aria-labelledby="srcTitle">''')
rep('''aria-label="Velocidad: 1×, normal" title="Velocidad">1×</button>''', '''aria-label="Velocidad: 1×, normal" title="Velocidad y temporizador">1×</button>''')

# ---------- temporizador de la voz ----------
rep('''const TTS = { state: 'off', cur: null, k: 0, gen: 0, page: '', rate: 1, voice: null, ok: false, dog: 0, wake: null };''',
    '''const TTS = { state: 'off', cur: null, k: 0, gen: 0, page: '', rate: 1, voice: null, ok: false, dog: 0, wake: null, timer: 0, tmin: 0, tick: 0 };
/* temporizador: la voz se detiene al cumplirse, al terminar el versículo que lee (en pausa, se detiene ahí mismo) */
const TTS_TIMERS = [0, 15, 30, 45, 60];
function ttsTimerSet(min) {
  clearInterval(TTS.tick); TTS.tick = 0;
  TTS.tmin = min; TTS.timer = min ? Date.now() + min * 60000 : 0;
  if (min) TTS.tick = setInterval(ttsTimerTick, 15000);
  ttsUi();
}
const ttsTimerLeft = () => Math.max(0, Math.ceil((TTS.timer - Date.now()) / 60000));
const ttsTimerDue = () => !!TTS.timer && Date.now() >= TTS.timer;
function ttsTimerTick() {
  if (!TTS.timer) return;
  if (ttsTimerDue() && TTS.state === 'pause') { ttsStop(); toast('Se cumplió el temporizador.'); return; }
  ttsUi();
}''')
rep('''  $('ttsState').textContent = play ? 'Leyendo' : 'En pausa';''', '''  const left = TTS.timer ? ttsTimerLeft() : 0, tm = !TTS.timer ? '' : left > 0 ? ' · ' + left + ' min' : ' · último versículo';
  $('ttsState').textContent = (play ? 'Leyendo' : 'En pausa') + tm;
  $('ttsWhere').title = 'Ver lo que se está leyendo' + (TTS.timer ? (left > 0 ? '. Se detiene en ' + left + (left === 1 ? ' minuto' : ' minutos') : '. Se detiene al terminar este versículo') : '');''')
rep('''  rb.textContent = TTS.rate + '×'; rb.setAttribute('aria-label', 'Velocidad: ' + TTS.rate + '×, ' + ttsSpeedName(TTS.rate));''',
    '''  rb.textContent = TTS.rate + '×'; rb.classList.toggle('tm-on', !!TTS.timer);
  rb.setAttribute('aria-label', 'Velocidad: ' + TTS.rate + '×, ' + ttsSpeedName(TTS.rate) + (TTS.timer ? '. Temporizador: ' + (left > 0 ? left + ' min' : 'al terminar este versículo') : ''));''')
rep('''  TTS.cur = null; pinSync(); setVoiceMenu(false); setRateMenu(false); ttsUi(); ttsWake(false);''',
    '''  TTS.cur = null; clearInterval(TTS.tick); TTS.tick = 0; TTS.timer = 0; TTS.tmin = 0;   /* el temporizador es de cada lectura */
  pinSync(); setVoiceMenu(false); setRateMenu(false); ttsUi(); ttsWake(false);''')
rep('''function ttsGo(d, auto) {
  const c = TTS.cur; if (!c) return;''', '''function ttsGo(d, auto) {
  const c = TTS.cur; if (!c) return;
  if (auto && ttsTimerDue()) { ttsStop(); toast('Se cumplió el temporizador.'); return; }   /* terminó el versículo: se detiene */''')
rep('''    nm.append(el('small', null, name));
    it.append(chk, nm); m.append(it);
  }
  const f = m.querySelector('[aria-checked="true"]'); if (f) f.focus();
}''', '''    nm.append(el('small', null, name));
    it.append(chk, nm); m.append(it);
  }
  const sep = el('div', 'mn-sep'), lab = el('div', 'mn-lab', 'Detener en (minutos)'), row = el('div', 'tm-row');
  sep.setAttribute('role', 'separator'); lab.setAttribute('role', 'presentation');
  row.setAttribute('role', 'group'); row.setAttribute('aria-label', 'Temporizador');
  for (const n of TTS_TIMERS) {
    const it = el('button', null, n ? String(n) : 'No'); it.type = 'button'; it.dataset.min = String(n);
    it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', String(n === TTS.tmin));
    it.setAttribute('aria-label', n ? 'Detener en ' + n + ' minutos' : 'Sin temporizador');
    row.append(it);
  }
  m.append(sep, lab, row);
  const f = m.querySelector('[data-rate][aria-checked="true"]'); if (f) f.focus();
}''')
rep('''    const it = e.target.closest && e.target.closest('[role="menuitemradio"]'); if (!it) return;
    TTS.rate = +it.dataset.rate;''', '''    const it = e.target.closest && e.target.closest('[role="menuitemradio"]'); if (!it) return;
    if (it.dataset.min != null) {                       /* temporizador */
      const n = +it.dataset.min; ttsTimerSet(n);
      setRateMenu(false); rb.focus({ preventScroll: true });
      toast(n ? 'La voz se detendrá en ' + n + ' minutos.' : 'Sin temporizador.');
      return;
    }
    TTS.rate = +it.dataset.rate;''')

# ---------- continuar donde te quedaste ----------
rep('''function renderLista() {
  if (!ready) return;''', '''/* ---------- continuar donde te quedaste ----------
   Se guardan en el dispositivo el pasaje (o la búsqueda) que se ve y el versículo donde vas (el de la barra de arriba);
   al abrir la página sin un pasaje, un botón los reabre en ese lugar. */
const LAST_KEY = 'conexiones-biblia-ultimo';
let lastT = 0, resuming = false;
function lastSave() {
  clearTimeout(lastT); lastT = 0;
  if (!ready || resuming || !pas.text || $('resCard').hidden) return;
  const cur = $('rdRun').hidden ? null : rdRunCur(), only = pas.search == null && !pas.word;
  let v = -1;
  if (cur) { const a = cur.classList.contains('sr-row') ? cur.querySelector('a.lv-go[data-v]') : cur; if (a && a.dataset.v != null) v = +a.dataset.v; }
  const l = v >= 0 && only && rd.runKey ? rd.runKey : pas.label || pas.text;   /* «Ester 9:12»; en una búsqueda, la búsqueda */
  try { localStorage.setItem(LAST_KEY, JSON.stringify({ t: pas.text, v, l })); } catch (_) { /* sin memoria */ }
}
function lastQ() { if (!lastT) lastT = setTimeout(lastSave, 700); }
function resumeShow() {
  let x = null;
  try { x = JSON.parse(localStorage.getItem(LAST_KEY) || 'null'); } catch (_) { x = null; }
  const b = $('resume');
  if (!x || typeof x.t !== 'string' || !x.t) { b.hidden = true; return; }
  $('resumeRef').textContent = x.l || x.t;
  b.setAttribute('aria-label', 'Continuar donde te quedaste: ' + (x.l || x.t));
  b.onclick = () => resumeGo(x);
  b.hidden = false;
}
function resumeGo(x) {
  $('resume').hidden = true;
  resuming = true;
  if (!runPassages(x.t, { clearNav: true })) { resuming = false; return; }
  addRecent(pas.text);
  const go = () => {
    resuming = false;
    const b = $('listBody'), v = +x.v;
    let e = null;
    if (v >= 0) {
      if (rd.on) e = b.querySelector('.rd-v[data-v="' + v + '"][data-ver="' + (rdTwo() ? 'rv' : mainVer()) + '"]') || b.querySelector('.rd-v[data-v="' + v + '"]');
      else { e = b.querySelector('.ls-grp[data-v="' + v + '"]'); if (!e) { const a = b.querySelector('.sr-row a.lv-go[data-v="' + v + '"]'); e = a && a.closest('.sr-row'); } }
    }
    if (!e) { scrollToResults(); lastQ(); return; }
    const y = e.classList.contains('ls-grp') ? grpTop(e) - RUNH : elTop(e) - RUNH;
    window.scrollTo(0, Math.max(0, Math.round(y)));
    lastQ();
  };
  loadVerseText().then(() => requestAnimationFrame(() => requestAnimationFrame(go)), go);
}
function renderLista() {
  if (!ready) return;
  if (pas.text) { $('resume').hidden = true; lastQ(); }''')
rep('''    requestAnimationFrame(() => { rd.runQ = false; const was = rd.headSeen; rdHeadSeen(); if (was !== rd.headSeen) rdRunSync(); else if (!$('rdRun').hidden) rdRunLabel(); pinSync(); });''',
    '''    requestAnimationFrame(() => { rd.runQ = false; const was = rd.headSeen; rdHeadSeen(); if (was !== rd.headSeen) rdRunSync(); else if (!$('rdRun').hidden) rdRunLabel(); pinSync(); lastQ(); });''')
rep('''  if (location.hash && !wantSrc) syncHash();          /* deja el enlace en su forma corta */''',
    '''  if (location.hash && !wantSrc) syncHash();          /* deja el enlace en su forma corta */
  if (!pas.text && !wantSrc) resumeShow();            /* sin enlace: «Continuar donde te quedaste» */
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden') lastSave(); });
  window.addEventListener('pagehide', lastSave);''')

# ---------- reportar un error ----------
rep('''/* ---------- arranque ---------- */''', '''/* ---------- reportar un error ----------
   Abre un mensaje para el autor, por correo o por WhatsApp, con lo que hace falta para reproducir el error. */
const REP_MAIL = 'isperval@gmail.com', REP_WA = '526421043307';
function repText() {
  const tam = SIZES.find((x) => x[0] === (document.documentElement.dataset.tam || 'm'));
  return ['Conexiones de la Biblia: reporte de un error', '',
    'Página: ' + location.href,
    pas.text ? 'Pasaje o búsqueda: ' + (pas.label || pas.text) : 'Pasaje o búsqueda: ninguno',
    'Modo: ' + (rd.on ? 'Lectura' : 'Estudio') + ' · Versión: ' + (VER_BTN[verPref] || VER_BTN.rv)[0] + ' · Letra: ' + (tam ? tam[1].toLowerCase() : 'normal'),
    'Versión de la página: ' + NOVEDADES.id,
    'Dispositivo: ' + navigator.userAgent,
    '', 'Qué pasó:', ''].join('\\n');
}
function openReport() {
  const t = repText();
  $('repMail').href = 'mailto:' + REP_MAIL + '?subject=' + encodeURIComponent('Conexiones de la Biblia: error') + '&body=' + encodeURIComponent(t);
  $('repWa').href = 'https://wa.me/' + REP_WA + '?text=' + encodeURIComponent(t);
  const d = $('repDlg');
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
}
function closeReport() { const d = $('repDlg'); if (d.close) d.close(); else d.removeAttribute('open'); }
function wireReport() {
  document.querySelectorAll('[data-rep]').forEach((b) => b.addEventListener('click', openReport));
  $('repX').addEventListener('click', closeReport);
  const d = $('repDlg');
  d.addEventListener('click', (e) => { if (e.target === d) closeReport(); });       /* clic en el fondo */
  for (const id of ['repMail', 'repWa']) $(id).addEventListener('click', () => setTimeout(closeReport, 300));
}

/* ---------- arranque ---------- */''')
rep('''wireSources(); wireSize();''', '''wireSources(); wireReport(); wireSize();''')

# ---------- consejos de la versión nueva ----------
rep("""  id: '2026-11-30.3', fecha: '30 de noviembre de 2026',
  consejos: [
    ['Nuevo: modo Lectura.', ' Arriba, elige «Lectura» y el pasaje se ve de corrido, como en una Biblia impresa. Toca el número de un versículo para ver sus conexiones y sus palabras originales.'],
    ['Al bajar, la barra de arriba', ' dice el versículo donde vas, también en Estudio. Su ⋮ trae el tamaño de letra y la versión.'],
    ['Su bocina lee desde ahí,', ' de corrido, y lo que va leyendo queda arriba, marcado.',
      ' en Chrome o Safari; lo que va leyendo queda arriba, marcado.']
  ]""", """  id: '2026-11-30.4', fecha: '30 de noviembre de 2026',
  consejos: [
    ['Nuevo: continúa donde te quedaste.', ' Al abrir la página, toca «Continuar donde te quedaste» y vuelves al pasaje y al versículo donde ibas.'],
    ['La voz tiene temporizador:', ' mientras lee, toca la velocidad (1×) y elige en cuántos minutos se detiene.',
      ' en Chrome o Safari, mientras lee, toca la velocidad (1×) y elige en cuántos minutos se detiene.'],
    ['¿Algo no funciona?', ' Toca «Reportar un error», abajo o en el menú ⋮, y manda el aviso por correo o WhatsApp; ya lleva la página y el pasaje.']
  ]""")

open(f'{W}/build/index.html', 'w', encoding='utf-8').write(s)
print('ok')
