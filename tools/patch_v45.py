"""v45: en Estudio, el versículo que se estudia se queda fijo debajo de la barra aunque sea muy largo. Antes, si su
encabezado ocupaba más del 45 % de la pantalla (versículos largos, sobre todo con letra grande), no se quedaba fijo.
Ahora en ese caso se queda fijo en corto: su cita y sus primeros 3 renglones; al tocarlo, sube a verlo completo."""
W = '..'
s = open(f'{W}/index.v44_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

rep('''.lv-head.nostick { position: static; }''', '''.lv-head.nostick { position: static; }
/* un versículo muy largo: arriba se queda en corto, con su cita y sus primeros renglones; al tocarlo, se ve completo.
   Su alto se descuenta con un margen negativo: no mueve nada de la lista */
.lv-pin { position: sticky; top: 50px; z-index: 4; margin: 0 -16px; visibility: hidden; pointer-events: none; }
.lv-pin.on { visibility: visible; pointer-events: auto; cursor: pointer; }
.lv-mini { padding: 8px 16px 10px; background: var(--surface); border-bottom: 1px solid var(--grid); box-shadow: 0 6px 14px rgba(0, 0, 0, 0.06); }
.lv-mr { display: block; font: 600 calc(13px * var(--fsr)) / 1.3 var(--font-body); color: var(--ink-2); }
.lv-mt { display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; margin-top: 2px; font: 400 calc(17px * var(--fs)) / 1.45 var(--font-display); color: var(--ink); }''')

rep('''function checkSticky(root) {
  const hs = [...root.querySelectorAll('.lv-head')];
  hs.forEach((x) => x.classList.remove('nostick'));
  const hh = hs.map((x) => x.offsetHeight), lim = (window.innerHeight - RUNH) * 0.45;
  hs.forEach((x, k) => x.classList.toggle('nostick', hh[k] > lim));
}''', '''function checkSticky(root) {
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
}
const lvCover = (g) => {                                /* lo que tapa arriba dentro de un versículo: su encabezado fijo o el corto */
  const hd = g.querySelector(':scope > .lv-head'), pin = g.querySelector(':scope > .lv-pin');
  return hd && !hd.classList.contains('nostick') ? hd.offsetHeight : pin ? pin.offsetHeight : 0;
};''')
rep('''    const hd = li.closest('.ls-grp').querySelector('.lv-head'), off = RUNH + (hd && !hd.classList.contains('nostick') ? hd.offsetHeight : 0), r = li.getBoundingClientRect();''',
    '''    const off = RUNH + lvCover(li.closest('.ls-grp')), r = li.getBoundingClientRect();''')
rep('''  return top - RUNH - (hd && !hd.classList.contains('nostick') ? hd.offsetHeight : 0) - 4;''',
    '''  return top - RUNH - lvCover(g) - 4;''')
# al bajar y tras cualquier cambio de tamaño
rep('''    requestAnimationFrame(() => { rd.runQ = false; const was = rd.headSeen; rdHeadSeen(); if (was !== rd.headSeen) rdRunSync(); else if (!$('rdRun').hidden) rdRunLabel(); });''',
    '''    requestAnimationFrame(() => { rd.runQ = false; const was = rd.headSeen; rdHeadSeen(); if (was !== rd.headSeen) rdRunSync(); else if (!$('rdRun').hidden) rdRunLabel(); pinSync(); });''')
rep('''  requestAnimationFrame(() => { rd.layQ = false; tailSync(); rdHeadSeen(); rdRunSync(); rdFitNav(); });''',
    '''  requestAnimationFrame(() => {
    rd.layQ = false;
    if (!rd.on && ls.cur && ls.cur.view === 'txt') checkSticky($('listBody'));   /* cambió el alto: otra versión, otro tamaño, girar el teléfono */
    tailSync(); rdHeadSeen(); rdRunSync(); rdFitNav(); pinSync();
  });''')
# tocar el corto: sube al versículo completo
rep('''  $('listBody').addEventListener('keydown', (e) => {   /* como botón: también con la barra espaciadora */''',
    '''  $('listBody').addEventListener('click', (e) => {
    const p = e.target.closest && e.target.closest('.lv-pin.on'); if (!p) return;
    window.scrollTo({ top: Math.max(0, grpTop(p.parentElement) - RUNH), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  });
  $('listBody').addEventListener('keydown', (e) => {   /* como botón: también con la barra espaciadora */''')

open(f'{W}/build/index.html', 'w', encoding='utf-8').write(s)
print('ok')
