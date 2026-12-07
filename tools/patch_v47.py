"""v47: en Estudio, el versículo que se estudia se queda fijo desde el momento en que llega a la barra, aunque sea largo.
- Si su encabezado ocupa hasta el 55 % de la pantalla (antes, 45 %), se queda fijo completo, como todos.
- Si es más alto, en su lugar se queda fija una copia recortada (su renglón de arriba y los renglones del versículo que
  caben en ese 55 %), puesta exactamente encima del encabezado: por eso no se nota el cambio. Antes esa copia solo aparecía
  cuando el encabezado completo ya había pasado debajo de la barra, y con pocas referencias casi no se veía.
- La copia funciona como el encabezado: «Hebreo»/«Griego» y la flecha de las referencias hacen lo mismo; al tocar el texto,
  sube a ver el versículo completo."""
W = '..'
s = open(f'{W}/index.v46_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

rep('''.lv-pin { position: sticky; top: 50px; z-index: 4; margin: 0 -16px; visibility: hidden; pointer-events: none; }
.lv-pin.on { visibility: visible; pointer-events: auto; cursor: pointer; }
.lv-mini { padding: 8px 16px 10px; background: var(--surface); border-bottom: 1px solid var(--grid); box-shadow: 0 6px 14px rgba(0, 0, 0, 0.06); }
.lv-mr { display: block; font: 600 calc(13px * var(--fsr)) / 1.3 var(--font-body); color: var(--ink-2); }
.lv-mt { display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; margin-top: 2px; font: 400 calc(17px * var(--fs)) / 1.45 var(--font-display); color: var(--ink); }''',
'''/* igual que el encabezado (mismo ancho, misma letra): puesta encima de él, el cambio no se nota */
.lv-pin { position: sticky; top: 50px; z-index: 5; margin: 0 -16px; padding: 10px 16px; background: var(--surface); border-bottom: 1px solid var(--grid); visibility: hidden; pointer-events: none; }
.lv-pin.on { visibility: visible; pointer-events: auto; cursor: pointer; }
.lv-pt { display: -webkit-box; -webkit-box-orient: vertical; overflow: hidden; max-width: 860px; margin: 2px 0 0; font: 400 calc(17px * var(--fs)) /1.45 var(--font-display); color: var(--ink); }''')
rep('''  .lv-head { margin: 0 -12px; padding: 9px 12px; }
  .lv-vt { font-size: calc(16.5px * var(--fs)); }''', '''  .lv-head, .lv-pin { margin: 0 -12px; padding: 9px 12px; }
  .lv-vt, .lv-pt { font-size: calc(16.5px * var(--fs)); }''')

rep('''function checkSticky(root) {
  const hs = [...root.querySelectorAll('.lv-head')];
  hs.forEach((x) => x.classList.remove('nostick'));
  const hh = hs.map((x) => x.offsetHeight), lim = (window.innerHeight - RUNH) * 0.45;
  hs.forEach((x, k) => {                                /* el encabezado que no cabe fijo: en su lugar, uno corto */
    const tall = hh[k] > lim, g = x.parentElement;
    x.classList.toggle('nostick', tall);
    let pin = g.querySelector(':scope > .lv-pin');
    if (!tall) { if (pin) pin.remove(); return; }
    if (!pin) {
      pin = el('div', 'lv-pin'); pin.setAttribute('aria-hidden', 'true'); pin.title = 'Toca para ver el versículo completo';
      pin.append(el('div', 'lv-mini')); x.after(pin);
    }
    const mini = pin.firstChild, hr = x.querySelector('.lv-hr'), vt = x.querySelector('.ls-vt'), rt = hr ? hr.textContent : '', tt = vt ? vt.textContent : '';
    if (mini.dataset.k !== rt + '|' + tt) { mini.dataset.k = rt + '|' + tt; mini.textContent = ''; mini.append(el('span', 'lv-mr', rt), el('span', 'lv-mt', tt)); }
    pin.style.height = ''; pin.style.marginBottom = '';
    const h = mini.offsetHeight; pin.style.height = h + 'px'; pin.style.marginBottom = -h + 'px';
  });
  pinSync();
}
/* el corto se ve solo cuando el encabezado completo ya quedó debajo de la barra */
function pinSync() {
  if (rd.on) return;
  const bar = !$('rdRun').hidden;
  for (const p of $('listBody').querySelectorAll('.lv-pin')) {
    const hd = p.previousElementSibling, hb = hd ? hd.getBoundingClientRect().bottom : 1e9;
    p.classList.toggle('on', bar && hb <= RUNH + 1 && p.getBoundingClientRect().bottom > RUNH + 1);
  }
}''', '''function checkSticky(root) {
  const hs = [...root.querySelectorAll('.lv-head')];
  hs.forEach((x) => x.classList.remove('nostick'));
  const hh = hs.map((x) => x.offsetHeight), lim = (window.innerHeight - RUNH) * 0.55;
  hs.forEach((x, k) => {                                /* el que no cabe fijo completo: una copia recortada, fija desde que llega a la barra */
    const tall = hh[k] > lim, g = x.parentElement;
    x.classList.toggle('nostick', tall);
    let pin = g.querySelector(':scope > .lv-pin');
    if (!tall) { if (pin) { pin.remove(); x.style.marginTop = ''; } return; }
    if (!pin) { pin = el('div', 'lv-pin'); pin.setAttribute('aria-hidden', 'true'); pin.title = 'Toca el texto para ver el versículo completo'; }
    if (pin.nextElementSibling !== x) g.insertBefore(pin, x);   /* antes del encabezado: se fija justo cuando él llega a la barra */
    const h1 = x.querySelector('.lv-h1'), vt = x.querySelector('.lv-vt'), v2 = x.querySelector('.lv-vt2');
    const key = [Math.round(lim), hh[k], h1 ? h1.innerHTML : '', vt ? vt.innerHTML : '', v2 ? v2.innerHTML : ''].join('|');
    if (pin.dataset.k === key) return;
    pin.dataset.k = key; pin.textContent = '';
    if (h1) {                                           /* el renglón de arriba, igual (sus botones pasan el toque al encabezado de verdad) */
      const c = h1.cloneNode(true);
      for (const e of c.querySelectorAll('[id], [data-v], [aria-controls]')) { e.removeAttribute('id'); e.removeAttribute('data-v'); e.removeAttribute('aria-controls'); }
      for (const b of c.querySelectorAll('button')) b.tabIndex = -1;
      pin.append(c);
    }
    const copy = (src, cls) => { const q = el('p', cls); if (src) q.append(...[...src.childNodes].map((n) => n.cloneNode(true))); pin.append(q); return q; };
    const pt = copy(vt, 'lv-pt'), pt2 = v2 ? copy(v2, 'lv-pt lv-pt2') : null;   /* con «Las dos», también la BES */
    pin.style.height = '';
    const lh = parseFloat(getComputedStyle(pt).lineHeight) || 24, lh2 = pt2 ? parseFloat(getComputedStyle(pt2).lineHeight) || lh : lh;
    const l1 = Math.round(pt.offsetHeight / lh), l2 = pt2 ? Math.round(pt2.offsetHeight / lh2) : 0;
    const rest = pin.offsetHeight - pt.offsetHeight - (pt2 ? pt2.offsetHeight : 0), n = Math.max(pt2 ? 4 : 3, Math.floor((lim - rest) / lh));   /* los renglones que caben */
    let a = n;
    if (pt2) { a = Math.min(l1, Math.max(2, Math.ceil(n / 2))); if (l2 < n - a) a = Math.min(l1, n - l2); pt2.style.webkitLineClamp = String(Math.max(2, n - a)); }
    pt.style.webkitLineClamp = String(a);
    const h = pin.offsetHeight; pin.style.height = h + 'px';
    x.style.marginTop = -h + 'px';                      /* el encabezado sube debajo de ella; así, al llegar el siguiente, ella sale igual que cualquier encabezado */
  });
  pinSync();
}
/* la copia se ve desde que el encabezado empieza a pasar debajo de la barra, hasta que llega el versículo siguiente */
function pinSync() {
  if (rd.on) return;
  const bar = !$('rdRun').hidden;
  for (const p of $('listBody').querySelectorAll('.lv-pin')) {
    const hd = p.nextElementSibling, ht = hd ? hd.getBoundingClientRect().top : 1e9;
    p.classList.toggle('on', bar && ht < RUNH - 1 && p.getBoundingClientRect().bottom > RUNH + 1);
    p.classList.toggle('tts-cur', !!hd && hd.classList.contains('tts-cur'));   /* si la voz lee este versículo, también se marca */
  }
}''')
rep("function setGroup(g, open) { g.classList.toggle('closed', !open); const t = g.querySelector('.ls-tog'); if (t) t.setAttribute('aria-expanded', String(open)); }",
    "function setGroup(g, open) { g.classList.toggle('closed', !open); for (const t of g.querySelectorAll('.ls-tog')) if (t.closest('.ls-grp') === g) t.setAttribute('aria-expanded', String(open)); }   /* también la de su copia fija */")
rep('.ls-vt em { margin-right', '.ls-vt em, .lv-pt em { margin-right')
rep('.lv-vt2 sup { margin-right', '.lv-pt.lv-pt2 { margin: 8px 0 0; padding-left: 10px; border-left: 2px solid var(--axis); font-size: calc(16px * var(--fs)); }\n.lv-vt2 sup, .lv-pt2 sup { margin-right')
rep('.lv-head.tts-cur { background: var(--grid); box-shadow: inset 3px 0 0 var(--ink-2); }',
    '.lv-head.tts-cur, .lv-pin.tts-cur { background: var(--grid); box-shadow: inset 3px 0 0 var(--ink-2); }')
rep('''  hl.classList.add('tts-cur');
  $('ttsRef').textContent = p.short;''', '''  hl.classList.add('tts-cur'); pinSync();
  $('ttsRef').textContent = p.short;''')
rep('''  if (TTS.cur) TTS.cur.hl.classList.remove('tts-cur');
  TTS.cur = null; setVoiceMenu(false);''', '''  if (TTS.cur) TTS.cur.hl.classList.remove('tts-cur');
  TTS.cur = null; pinSync(); setVoiceMenu(false);''')
# los toques en la copia: sus botones hacen lo del encabezado de verdad; el texto sube a verlo completo
rep('''  $('listBody').addEventListener('click', (e) => {
    const p = e.target.closest && e.target.closest('.lv-pin.on'); if (!p) return;
    window.scrollTo({ top: Math.max(0, grpTop(p.parentElement) - RUNH), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  });''', '''  $('listBody').addEventListener('click', (e) => {
    const p = e.target.closest && e.target.closest('.lv-pin.on'); if (!p) return;
    const hd = p.nextElementSibling, b = e.target.closest('.og-btn, .ls-tog');
    const o = b && hd ? hd.querySelector(b.classList.contains('og-btn') ? '.og-btn' : '.ls-tog') : null;
    if (o) { o.click(); if (!o.classList.contains('og-btn') || o.getAttribute('aria-expanded') !== 'true') return; }   /* «Hebreo»/«Griego»: sube a ver sus palabras */
    window.scrollTo({ top: Math.max(0, grpTop(p.parentElement) - RUNH), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  });''')
rep('''function onListClick(e) {
  const t = e.target; if (!t || !t.closest) return;''', '''function onListClick(e) {
  const t = e.target; if (!t || !t.closest || t.closest('.lv-pin')) return;   /* la copia fija del encabezado tiene su propio manejo */''')

open(f'{W}/build/index.html', 'w', encoding='utf-8').write(s)
print('ok')
