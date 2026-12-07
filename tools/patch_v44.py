"""v44: la barra de arriba en los dos modos (con el versículo donde vas, su bocina lee desde ahí, y el menú ⋮ con tamaño
de letra y versión), la voz deja arriba lo que lee, espacio al final para que el último versículo suba hasta arriba, y los
botones de capítulo siempre en un renglón con el nombre del libro lo más largo que quepa."""
W = '..'
s = open(f'{W}/index.v43_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

DOTS = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="5" r="1.9"/><circle cx="12" cy="12" r="1.9"/>'
        '<circle cx="12" cy="19" r="1.9"/></svg>')

# ---------- HTML: ⋮ en la barra de arriba ----------
rep('''<path d="M18 7a7 7 0 0 1 0 10"/></svg></button>
          </span>
        </div>
        <div class="ls-body" id="listBody"></div>''', '''<path d="M18 7a7 7 0 0 1 0 10"/></svg></button>
            <span class="menu" id="rdMenuBox"><button class="btn" type="button" id="rdMenuBtn" aria-haspopup="menu" aria-expanded="false" aria-controls="lsMenu" aria-label="Más opciones" title="Más opciones">''' + DOTS + '''</button></span>
          </span>
        </div>
        <div class="ls-body" id="listBody"></div>''')

# ---------- estilos ----------
rep('''.wrap { max-width: 1560px; margin: 0 auto; padding: 22px 16px 44px; display: grid; gap: 16px; }''',
    '''.wrap { max-width: 1560px; margin: 0 auto; padding: 22px 16px calc(44px + var(--tail, 0px)); display: grid; gap: 16px; }   /* --tail: para que el último versículo pueda subir hasta arriba */''')
rep('''body.tts-on .wrap { padding-bottom: 110px; }''', '''body.tts-on .wrap { padding-bottom: calc(110px + var(--tail, 0px)); }''')
rep('''.lv-head { position: sticky; top: 0; z-index: 4;''', '''.lv-head { position: sticky; top: 50px; z-index: 4;''')   # debajo de la barra de arriba
rep('''.rd-nav-b { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 9.5em), 1fr)); gap: 8px; max-width: 520px; margin: 0 auto; }
.rd-nav-b.long { grid-template-columns: repeat(auto-fit, minmax(min(100%, 12.5em), 1fr)); }   /* «1 Tesalonicenses 1 →»: en el teléfono, uno debajo del otro */
.rd-nav-b .btn { height: auto; min-height: 46px; padding: 8px 12px; font: inherit; white-space: normal; text-wrap: balance; overflow-wrap: break-word; }''',
'''/* siempre en un renglón: el anterior a la izquierda, el siguiente a la derecha, con el nombre del libro lo más largo que quepa */
.rd-nav-b { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; max-width: 520px; margin: 0 auto; }
.rd-nav-b.one { grid-template-columns: minmax(0, 1fr); }
.rd-nav-b .btn { height: 46px; padding: 0 10px; font: inherit; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.rd-nav-b .rd-next { grid-column: 2; }''')
rep('''#lsMenuBtn svg { width: 18px; height: 18px; fill: currentColor; }
#lsMenuBtn[aria-expanded="true"] { background: var(--grid); }''', '''#lsMenuBtn svg, #rdMenuBtn svg { width: 18px; height: 18px; fill: currentColor; }
#lsMenuBtn[aria-expanded="true"], #rdMenuBtn[aria-expanded="true"] { background: var(--grid); }
#rdMenuBox[hidden] { display: none; }
#rdMenuBox .menu-pop { max-height: calc(100vh - 70px); max-height: calc(100dvh - 70px); overflow-y: auto; overscroll-behavior: contain; }
/* en el menú ⋮: tamaño de letra y versión */
.mn-sep { height: 1px; margin: 6px 4px 2px; background: var(--grid); }
.mn-lab { padding: 8px 10px 4px; font: 600 11px/1.2 var(--font-body); letter-spacing: 0.04em; text-transform: uppercase; color: var(--ink-2); }
.mn-sizes { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 4px; padding: 0 2px 4px; }
.menu-pop .mn-sizes button { justify-content: center; padding: 0; font-family: var(--font-display); font-weight: 600; color: var(--ink-2); }
.menu-pop .mn-sizes button[aria-checked="true"] { background: var(--grid); color: var(--ink); box-shadow: inset 0 0 0 1.5px var(--ink); }
.menu-pop .mn-chk { flex: none; width: 18px; text-align: center; visibility: hidden; }
.menu-pop [aria-checked="true"] .mn-chk { visibility: visible; }''')

# ---------- código: la barra en los dos modos, la voz arriba, el espacio del final y los nombres de los libros ----------
JS = r'''
/* ---------- la barra de arriba (en Lectura y en Estudio), la voz arriba y el espacio del final ----------
   La barra aparece al bajar, cuando ya no se ve el título: dice el versículo que está arriba (en Estudio, el que se estudia),
   y su bocina lee desde ahí. Lo que va leyendo la voz queda arriba, justo debajo de la barra; si no es el primer versículo
   de su pasaje y el pasaje cabe completo desde su principio, queda arriba el principio del pasaje. Al final hay espacio para
   que el último versículo también pueda subir hasta arriba. */
const RUNH = 50;                                         /* alto de la barra de arriba */
/* los nombres de los libros, más cortos: «1 Tesalonicenses» → «1 Tes» → «1 Ts» */
const BOOK_MED = ['Gén', 'Éxodo', 'Lev', 'Núm', 'Deut', 'Josué', 'Jueces', 'Rut', '1 Sam', '2 Sam', '1 Reyes', '2 Reyes', '1 Crón', '2 Crón',
  'Esdras', 'Neh', 'Ester', 'Job', 'Salmos', 'Prov', 'Ecl', 'Cant', 'Isaías', 'Jer', 'Lam', 'Ezeq', 'Daniel', 'Oseas', 'Joel', 'Amós', 'Abdías',
  'Jonás', 'Miq', 'Nahúm', 'Hab', 'Sof', 'Hageo', 'Zac', 'Mal', 'Mateo', 'Marcos', 'Lucas', 'Juan', 'Hechos', 'Rom', '1 Cor', '2 Cor', 'Gál',
  'Efesios', 'Filip', 'Col', '1 Tes', '2 Tes', '1 Tim', '2 Tim', 'Tito', 'Filem', 'Heb', 'Sant', '1 Pedro', '2 Pedro', '1 Juan', '2 Juan',
  '3 Juan', 'Judas', 'Apoc'];
function nameVariants(b, full) {                         /* de lo más largo a lo más corto, sin repetir */
  const nm = BOOKS[b][0];
  if (!full.startsWith(nm)) return [full];
  const rest = full.slice(nm.length), out = [full, BOOK_MED[b] + rest, BOOKS[b][1] + rest];
  return out.filter((t, i) => out.indexOf(t) === i);
}
const refVariants = (v, x) => nameVariants(chapBook[verseChap[v]], refText(v, x));
const chapVariants = (c) => nameVariants(chapBook[c], chapterName(c));
function fitLabel(box, span, vs) {                       /* el texto más largo que cabe en un renglón */
  for (const t of vs) { span.textContent = t; if (box.scrollWidth <= box.clientWidth + 0.5) return t; }
  return vs[vs.length - 1];
}
function rdFitNav() {
  for (const b of $('listBody').querySelectorAll('.rd-nav-b .btn')) if (b._v) fitLabel(b, b.querySelector('.rd-nl'), b._v);
}
/* lo que está arriba, debajo de la barra: el versículo (Lectura), o el versículo que se estudia o la fila (Estudio) */
function rdRunCur() {
  const body = $('listBody'), y = RUNH;
  const list = rd.on ? [...body.querySelectorAll('.rd-v[data-ver="' + (rdTwo() ? 'rv' : mainVer()) + '"]')] : [...body.querySelectorAll('.ls-grp[data-v], .sr-row')];
  if (!list.length) return null;
  let lo = 0, hi = list.length - 1, ans = list.length - 1;
  while (lo <= hi) {                                     /* el primero que todavía se ve debajo de la barra */
    const mid = (lo + hi) >> 1, e = list[mid], rs = rd.on ? e.getClientRects() : null, lr = rs && rs[rs.length - 1];
    const bottom = rd.on ? (lr ? lr.top + lr.height / 2 : -1e9) : e.getBoundingClientRect().bottom - 2;   /* en Lectura, la mitad de su último renglón */
    if (bottom > y) { ans = mid; hi = mid - 1; } else lo = mid + 1;
  }
  let cur = list[ans];
  if (rd.on) {                                           /* si del versículo de arriba solo queda el final del renglón, el que sigue */
    const rs = cur.getClientRects(), last = rs[rs.length - 1], prev = rs[rs.length - 2], nx = list[ans + 1];
    if (nx && prev && prev.top + prev.height / 2 < y) {   /* solo se ve su último renglón, y el que sigue empieza en ese renglón */
      const nr = nx.getClientRects()[0];
      if (nr && Math.abs(nr.top - last.top) < 4) cur = nx;
    }
  }
  return cur;
}
function rdHeadSeen() {
  const h = document.querySelector('#resCard .ls-head');
  rd.headSeen = !h || !h.offsetParent || h.getBoundingClientRect().bottom > RUNH;
}
function elTop(e) {                                      /* arriba del renglón donde empieza (con su interlineado), o del número grande */
  const rs = e.getClientRects();
  if (!rs.length) return e.getBoundingClientRect().top + window.scrollY;
  const lh = parseFloat(getComputedStyle(e).lineHeight) || rs[0].height;
  let t = rs[0].top - Math.max(0, (lh - rs[0].height) / 2);
  const cn = e.querySelector && e.querySelector(':scope > .rd-cn'); if (cn) t = Math.min(t, cn.getBoundingClientRect().top);
  return t + window.scrollY;
}
function elBottom(e) { const rs = e.getClientRects(); return (rs.length ? rs[rs.length - 1].bottom : e.getBoundingClientRect().bottom) + window.scrollY; }
const grpTop = (g) => g.getBoundingClientRect().top + window.scrollY + (parseFloat(getComputedStyle(g).paddingTop) || 0);
/* a dónde va la pantalla para que lo que se lee quede arriba */
function ttsTarget(hl, tail) {
  const room = window.innerHeight - ($('tts').offsetHeight || 0) - RUNH - 12;
  if (rd.on) {
    const top = elTop(hl), col = hl.closest('.rd-col');
    if (col && !tail) { const st = col.getBoundingClientRect().top + window.scrollY; if (st < top - 2 && elBottom(hl) - st <= room) return st - RUNH - 2; }
    return top - RUNH;                                   /* su renglón, justo debajo de la barra: sin pedazos del renglón de antes */
  }
  const g = hl.closest('.ls-grp');
  if (!g) return hl.getBoundingClientRect().top + window.scrollY - RUNH - 6;
  const hd = g.querySelector(':scope > .lv-head'), gt = grpTop(g);
  if (hd && (hl === hd || hd.contains(hl))) return gt - RUNH;          /* el versículo que se estudia: su encabezado, debajo de la barra */
  const top = hl.getBoundingClientRect().top + window.scrollY, bottom = top + hl.offsetHeight;
  if (!tail && gt < top - 2 && bottom - gt <= room) return gt - RUNH;   /* cabe desde el versículo que se estudia */
  return top - RUNH - (hd && !hd.classList.contains('nostick') ? hd.offsetHeight : 0) - 4;
}
/* el espacio del final: lo justo para que lo último pueda quedar arriba */
function tailSync() {
  const w = document.querySelector('.wrap'), cur = rd.tail || 0;
  if (window.innerWidth !== rd.vw) { rd.vw = window.innerWidth; rd.vh = 0; }
  rd.vh = Math.max(rd.vh || 0, window.innerHeight);     /* el alto mayor: la barra del navegador aparece y desaparece */
  let need = 0;
  if (!$('resCard').hidden) {
    const items = ttsItems(), last = items[items.length - 1];
    if (last) need = Math.max(0, Math.ceil(ttsTarget(ttsMark(last), true) + rd.vh - (document.documentElement.scrollHeight - cur)));
  }
  if (Math.abs(need - cur) > 1) { rd.tail = need; w.style.setProperty('--tail', need + 'px'); }
}
function rdLayoutQ() {                                   /* tras cualquier cambio de tamaño, una vez por cuadro */
  if (rd.layQ) return;
  rd.layQ = true;
  requestAnimationFrame(() => { rd.layQ = false; tailSync(); rdHeadSeen(); rdRunSync(); rdFitNav(); });
}
/* la bocina de la barra: lee desde lo que dice la barra; si ya está leyendo algo que se ve, lo detiene */
function rdRunListen() {
  if (!TTS_OK) return;
  if (TTS.state !== 'off' && TTS.cur && TTS.cur.hl.isConnected) {
    const r = TTS.cur.hl.getBoundingClientRect(), bottom = window.innerHeight - ($('tts').offsetHeight || 0);
    if (r.bottom > RUNH && r.top < bottom) { ttsStop(); return; }
  }
  const cur = rdRunCur();
  let e = null;
  if (cur) e = rd.on ? cur : cur.classList.contains('sr-row') ? cur.querySelector('a.lv-go[data-v]') : cur.querySelector('.ls-vt[data-v]') || cur.querySelector('a.lv-go[data-v]');
  if (e) ttsStartAt(e); else if (TTS.state === 'off') ttsStart();
}
'''
rep('''/* ---------- hebreo, arameo y griego: las palabras originales de cada versículo ----------''',
    JS.lstrip('\n') + '''
/* ---------- hebreo, arameo y griego: las palabras originales de cada versículo ----------''')

# los botones de capítulo: el nombre del libro, lo más largo que quepa, en un renglón
rep('''/* «Fin de Eclesiastés 12» y abajo «← Capítulo 11» y «Cantares 1 →»: en el mismo libro basta el número;
   al cambiar de libro va su nombre */
function rdChapNav(c) {
  const nav = el('nav', 'rd-nav'), row = el('div', 'rd-nav-b');
  nav.setAttribute('aria-label', 'Capítulos');
  nav.append(el('p', 'rd-end', 'Fin de ' + chapterName(c)));
  const go = (n, prev) => {
    const bk = BOOKS[chapBook[n]][0], same = chapBook[n] === chapBook[c];
    const name = !same ? chapterName(n) : (bk === 'Salmos' ? 'Salmo ' : 'Capítulo ') + chapNum[n];
    const b = el('button', prev ? 'btn' : 'btn rd-next'), ar = el('span', null, prev ? '←' : '→');
    b.type = 'button'; ar.setAttribute('aria-hidden', 'true');
    if (prev) b.append(ar, '\\u00a0' + name); else b.append(name + '\\u00a0', ar);
    if (same && bk !== 'Salmos') b.setAttribute('aria-label', name + ' de ' + bk);
    b.title = chapterName(n);
    b.addEventListener('click', () => { goChapter(n); scrollToResults(); });
    if (name.length > 12) row.classList.add('long');
    row.append(b);
  };''', '''/* «Fin de Eclesiastés 12» y abajo «← Eclesiastés 11» y «Cantares 1 →», siempre en un renglón: si el nombre no cabe,
   se acorta («Eclesiastés» → «Ecl» → «Ec»); se ajusta al dibujar, al cambiar el tamaño de letra y al girar el teléfono */
function rdChapNav(c) {
  const nav = el('nav', 'rd-nav'), row = el('div', 'rd-nav-b');
  nav.setAttribute('aria-label', 'Capítulos');
  nav.append(el('p', 'rd-end', 'Fin de ' + chapterName(c)));
  const go = (n, prev) => {
    const b = el('button', prev ? 'btn' : 'btn rd-next'), ar = el('span', null, prev ? '←' : '→'), nl = el('span', 'rd-nl', chapterName(n));
    b.type = 'button'; ar.setAttribute('aria-hidden', 'true');
    if (prev) b.append(ar, '\\u00a0', nl); else b.append(nl, '\\u00a0', ar);
    b._v = chapVariants(n); b.title = chapterName(n);
    b.addEventListener('click', () => { goChapter(n); scrollToResults(); });
    row.append(b);
  };''')
rep('''      const nav = el('div', 'rd-nav'), row = el('div', 'rd-nav-b'), b = el('button', 'btn', 'Leer todo ' + rdWholeWord(wc));''',
    '''      const nav = el('div', 'rd-nav'), row = el('div', 'rd-nav-b one'), b = el('button', 'btn', 'Leer todo ' + rdWholeWord(wc));''')
rep('''      b.type = 'button'; b.addEventListener('click', openWholeChapter); row.append(b); nav.append(row); box.append(nav);
    }
  }
  body.append(box);
}''', '''      b.type = 'button'; b.addEventListener('click', openWholeChapter); row.append(b); nav.append(row); box.append(nav);
    }
  }
  body.append(box);
  rdFitNav();
}''')

# la barra en los dos modos: qué dice y cuándo aparece
rep('''function rdRunSync() {
  const run = $('rdRun'), on = rd.on && !$('resCard').hidden && !rd.headSeen && !!$('listBody').querySelector('.rd-blk');
  run.hidden = !on;
  if (!on) return;''', '''function rdRunSync() {
  const run = $('rdRun'), on = !$('resCard').hidden && !rd.headSeen && !!$('listBody').querySelector(rd.on ? '.rd-v' : '.ls-grp[data-v], .sr-row');
  run.hidden = !on;
  if (!on) { rd.runKey = ''; if (menuSrc === 'bar' && !$('lsMenu').hidden) setMenu(false); return; }
  $('rdMenuBox').hidden = $('lsMenuBtn').hidden;''')
rep('''function rdRunLabel() {
  const secs = $('listBody').querySelectorAll('.rd-blk');
  let lab = $('lsTitle').textContent;
  if (secs.length > 1) {
    const y = $('rdRun').getBoundingClientRect().bottom + 4;
    for (const sc of secs) { if (sc.getBoundingClientRect().top <= y) lab = sc.dataset.label; else break; }
  }
  $('rdRunT').textContent = lab;
}''', '''function rdRunLabel() {                                 /* «Ester 9:2»; si no cabe, «Est 9:2» */
  const cur = rdRunCur();
  let vs;
  if (!cur) vs = [$('lsTitle').textContent];
  else if (rd.on) vs = refVariants(+cur.dataset.v, +cur.dataset.e - +cur.dataset.v);
  else if (cur.classList.contains('sr-row')) { const a = cur.querySelector('a.lv-go[data-v]'); vs = a ? refVariants(+a.dataset.v, +a.dataset.x || 0) : [$('lsTitle').textContent]; }
  else { const v = +cur.dataset.v, r = rowAt(v); vs = refVariants(v, r.text && r.e > v ? r.e - v : 0); }
  if (vs[0] === rd.runKey) return;
  rd.runKey = vs[0];
  const t = $('rdRunT'); fitLabel(t, t, vs); t.title = vs[0];
}''')
rep('''const rd = { on: false, gen: 0, id: '', poem: null, titles: null, headSeen: true, runQ: false };''',
    '''const rd = { on: false, gen: 0, id: '', poem: null, titles: null, headSeen: true, runQ: false, runKey: '', tail: 0, vw: 0, vh: 0, layQ: false };''')
rep('''  $('rdListen').addEventListener('click', () => $('lsListen').click());
  if ('IntersectionObserver' in window) {
    new IntersectionObserver((en) => { rd.headSeen = en[0].isIntersecting; rdRunSync(); }).observe(document.querySelector('#resCard .ls-head'));
  }
  window.addEventListener('scroll', () => {
    if (rd.runQ || $('rdRun').hidden) return;
    rd.runQ = true; requestAnimationFrame(() => { rd.runQ = false; rdRunLabel(); });
  }, { passive: true });''', '''  $('rdListen').addEventListener('click', rdRunListen);
  window.addEventListener('scroll', () => {              /* la barra aparece cuando el título ya quedó debajo de ella */
    if (rd.runQ) return;
    rd.runQ = true;
    requestAnimationFrame(() => { rd.runQ = false; const was = rd.headSeen; rdHeadSeen(); if (was !== rd.headSeen) rdRunSync(); else if (!$('rdRun').hidden) rdRunLabel(); });
  }, { passive: true });
  if ('ResizeObserver' in window) new ResizeObserver(rdLayoutQ).observe(document.querySelector('.wrap'), { box: 'border-box' });   /* también su relleno de abajo */
  window.addEventListener('resize', () => { rd.runKey = ''; rdLayoutQ(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(rdLayoutQ);''')

# la voz: lo que lee, arriba
rep('''function ttsReveal(hl) {
  if (!hl || !hl.isConnected) return;
  const r = hl.getBoundingClientRect(), bottom = window.innerHeight - ($('tts').offsetHeight || 0);
  const g = hl.closest('.ls-grp.lv'), hd = g && !hl.classList.contains('lv-head') ? g.querySelector('.lv-head') : null;
  const top = rd.on ? $('rdRun').offsetHeight || 50 : hd && !hd.classList.contains('nostick') ? hd.offsetHeight : 0;   /* en Lectura, la barra de arriba */
  if (r.top >= top + 2 && r.bottom <= bottom - 2) return;
  const room = bottom - top, y = r.height < room ? r.top - top - Math.min(24, (room - r.height) / 2) : r.top - top - 8;
  window.scrollBy({ top: y, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
}''', '''function ttsReveal(hl) {                                /* lo que se lee, arriba, debajo de la barra (ver ttsTarget) */
  if (!hl || !hl.isConnected) return;
  tailSync();
  const y = Math.max(0, Math.round(ttsTarget(hl)));
  if (Math.abs(y - window.scrollY) < 3) return;
  window.scrollTo({ top: y, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
}''')
rep('''  $('ttsWhere').addEventListener('click', () => { if (TTS.cur) { const hl = TTS.cur.hl; hl.scrollIntoView({ block: 'center', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); } });''',
    '''  $('ttsWhere').addEventListener('click', () => { if (TTS.cur) ttsReveal(TTS.cur.hl); });''')
rep('''  $('rdListen').setAttribute('aria-pressed', String(on)); $('rdListen').setAttribute('aria-label', t); $('rdListen').title = t;''',
    '''  const t2 = on ? t : 'Escuchar desde aquí';
  $('rdListen').setAttribute('aria-pressed', String(on)); $('rdListen').setAttribute('aria-label', t2); $('rdListen').title = t2;''')
# empezar en un versículo de Lectura (con su cita) o en uno de Estudio (que ya la dice)
rep('''function ttsStartAt(span) {
  if (!TTS_OK || !span) return;
  if (TTS.state !== 'off') ttsStop();
  const it = ttsItems().find((x) => x.e === span); if (!it) return;
  it.say = ttsRef(+span.dataset.v, +span.dataset.e - +span.dataset.v);''', '''function ttsStartAt(span) {
  if (!TTS_OK || !span) return;
  if (TTS.state !== 'off') ttsStop();
  const it = ttsItems().find((x) => x.e === span); if (!it) return;
  if (it.rd) it.say = ttsRef(+span.dataset.v, +span.dataset.e - +span.dataset.v);''')

# el menú ⋮ se abre desde el título o desde la barra de arriba
rep('''function setMenu(open, focusFirst) {
  const m = $('lsMenu'), b = $('lsMenuBtn');
  m.hidden = !open; b.setAttribute('aria-expanded', String(open));
  if (open) { hideVtip(); setSizeMenu(false); if (focusFirst) { const f = m.querySelector('button:not(:disabled):not([hidden])'); if (f) f.focus(); } }
}
function wireMenu() {
  const m = $('lsMenu'), b = $('lsMenuBtn');
  b.addEventListener('click', (e) => setMenu(m.hidden, e.detail === 0));          /* con teclado (detail 0) entra a la primera opción */''',
'''let menuSrc = 'head';                                   /* de dónde se abrió el menú ⋮: del título o de la barra de arriba */
function setMenu(open, focusFirst, src) {
  const m = $('lsMenu'), b = $('lsMenuBtn'), rb = $('rdMenuBtn');
  if (open) {                                           /* el mismo menú, debajo del botón que lo abrió */
    menuSrc = src === 'bar' ? 'bar' : 'head';
    const box = menuSrc === 'bar' ? $('rdMenuBox') : b.parentElement;
    if (m.parentElement !== box) box.append(m);
  }
  m.hidden = !open;
  b.setAttribute('aria-expanded', String(open && menuSrc === 'head')); rb.setAttribute('aria-expanded', String(open && menuSrc === 'bar'));
  if (open) { hideVtip(); setSizeMenu(false); if (focusFirst) { const f = m.querySelector('button:not(:disabled):not([hidden])'); if (f) f.focus(); } }
}
function wireMenu() {
  const m = $('lsMenu'), b = $('lsMenuBtn'), rb = $('rdMenuBtn');
  b.addEventListener('click', (e) => setMenu(m.hidden || menuSrc !== 'head', e.detail === 0, 'head'));   /* con teclado (detail 0) entra a la primera opción */
  rb.addEventListener('click', (e) => setMenu(m.hidden || menuSrc !== 'bar', e.detail === 0, 'bar'));
  rb.addEventListener('keydown', (e) => { if (e.key === 'ArrowDown' && !m.hidden) { e.preventDefault(); const f = m.querySelector('button:not(:disabled):not([hidden])'); if (f) f.focus(); } });''')
rep('''    else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); setMenu(false); b.focus(); }''',
    '''    else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); setMenu(false); (menuSrc === 'bar' ? rb : b).focus(); }''')
# tamaño de letra y versión, también en el menú ⋮
rep('''  applySize(savedSize(), false);
  b.addEventListener('click', (e) => setSizeMenu(m.hidden, e.detail === 0));''', '''  /* lo mismo en el menú ⋮ (el del título y el de la barra de arriba) */
  const lm = $('lsMenu'), lab2 = (t) => { const d = el('div', 'mn-lab', t); d.setAttribute('role', 'presentation'); return d; };
  const sp2 = el('div', 'mn-sep'), row = el('div', 'mn-sizes');
  sp2.setAttribute('role', 'separator'); row.setAttribute('role', 'group'); row.setAttribute('aria-label', 'Tamaño de letra');
  for (const [k, name, f] of SIZES) {
    const it = el('button'), a = el('span', null, 'A');
    it.type = 'button'; it.dataset.tam = k; it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', 'false');
    it.setAttribute('aria-label', 'Letra ' + name.toLowerCase()); it.title = name;
    a.style.fontSize = Math.round(15 * f) + 'px'; a.setAttribute('aria-hidden', 'true');
    it.append(a); row.append(it);
  }
  lm.append(sp2, lab2('Tamaño de letra'), row, lab2('Versión'));
  for (const [k, name] of VER_OPTS) {
    const it = el('button'), chk = el('span', 'mn-chk', '✓');
    it.type = 'button'; it.dataset.ver = k; it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', String(k === verPref));
    chk.setAttribute('aria-hidden', 'true'); it.append(chk, el('span', null, name)); lm.append(it);
  }
  lm.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[data-tam], [data-ver]'); if (!it) return;
    if (it.dataset.ver) applyVer(it.dataset.ver, true); else applySize(it.dataset.tam, true);
  });
  applySize(savedSize(), false);
  b.addEventListener('click', (e) => setSizeMenu(m.hidden, e.detail === 0));''')
rep('''  document.querySelectorAll('#sizeMenu [data-tam]').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.tam === v)));''',
    '''  document.querySelectorAll('#sizeMenu [data-tam], #lsMenu [data-tam]').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.tam === v)));''')
rep('''  document.querySelectorAll('#sizeMenu [data-ver]').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.ver === k)));''',
    '''  document.querySelectorAll('#sizeMenu [data-ver], #lsMenu [data-ver]').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.ver === k)));''')

# Estudio: lo que se mueve para quedar a la vista toma en cuenta la barra de arriba
rep('''  else if (g.getBoundingClientRect().top < 0) g.scrollIntoView({ block: 'start' });''',
    '''  else if (g.getBoundingClientRect().top < RUNH) window.scrollTo(0, Math.max(0, g.getBoundingClientRect().top + window.scrollY - RUNH));''')
rep('''    const hd = li.closest('.ls-grp').querySelector('.lv-head'), off = hd && !hd.classList.contains('nostick') ? hd.offsetHeight : 0, r = li.getBoundingClientRect();''',
    '''    const hd = li.closest('.ls-grp').querySelector('.lv-head'), off = RUNH + (hd && !hd.classList.contains('nostick') ? hd.offsetHeight : 0), r = li.getBoundingClientRect();''')
rep('''    window.scrollTo(0, Math.max(0, g.getBoundingClientRect().top + window.scrollY - 8));
    g.classList.add('flash');''', '''    window.scrollTo(0, Math.max(0, g.getBoundingClientRect().top + window.scrollY - RUNH));
    g.classList.add('flash');''')
rep('''  const hh = hs.map((x) => x.offsetHeight), lim = window.innerHeight * 0.45;''',
    '''  const hh = hs.map((x) => x.offsetHeight), lim = (window.innerHeight - RUNH) * 0.45;''')

# ---------- novedades ----------
rep('''const NOVEDADES = {
  id: '2026-11-30.2', fecha: '30 de noviembre de 2026',
  consejos: [
    ['Nuevo: modo Lectura.', ' Junto a «Aa», elige «Lectura» y el pasaje se ve de corrido, como en una Biblia impresa, con los salmos en renglones. «Estudio» vuelve a las conexiones.'],
    ['Toca el número de un versículo', ' para ver sus conexiones más votadas y sus palabras en hebreo o griego, o para pasar a estudiarlo.'],
    ['La bocina lee de corrido:', ' dice la cita al empezar y después solo avisa cuando cambia de capítulo.',
      ' en Chrome o Safari aparece junto a ⋮; dice la cita al empezar y después solo avisa cuando cambia de capítulo.']
  ]
};''', '''const NOVEDADES = {
  id: '2026-11-30.3', fecha: '30 de noviembre de 2026',
  consejos: [
    ['Nuevo: modo Lectura.', ' Junto a «Aa», elige «Lectura» y el pasaje se ve de corrido, como en una Biblia impresa. Toca el número de un versículo para ver sus conexiones y sus palabras originales.'],
    ['Al bajar, la barra de arriba', ' dice el versículo donde vas, también en Estudio. Su ⋮ trae el tamaño de letra y la versión.'],
    ['Su bocina lee desde ahí,', ' de corrido, y lo que va leyendo queda arriba, marcado.',
      ' en Chrome o Safari; lo que va leyendo queda arriba, marcado.']
  ]
};''')

open(f'{W}/build/index.html', 'w', encoding='utf-8').write(s)
print('ok')
