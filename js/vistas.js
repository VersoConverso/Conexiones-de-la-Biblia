'use strict';
/* ---------- vista con textos o compacta ---------- */
/* con textos, salvo que se haya elegido la vista compacta; aun así, un versículo o un pasaje corto se ve con textos */
function effView() {
  if (pas.blocks.length === 1 && pas.blocks[0].v0 === pas.blocks[0].v1) return 'txt';
  if (stView === 'tab' && ls.view !== 'chips') return 'txt';   /* con pestañas, con textos, salvo que se haya pedido la compacta */
  if (ls.view) return ls.view;
  if (ls.mode !== 'chips') return 'txt';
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
function tgMenuOpen(anchor) {                          /* pulsación larga en ⌄: solo los versículos o todas las conexiones */
  let m = $('tgMenu');
  if (!m) {
    m = el('div', 'menu-pop tg-pop'); m.id = 'tgMenu'; m.setAttribute('role', 'menu'); m.setAttribute('aria-label', 'Conexiones'); m.hidden = true;
    const mk = (id, txt, svg, fn) => { const b = el('button'); b.type = 'button'; b.setAttribute('role', 'menuitemradio'); b.id = id; b.innerHTML = svg; b.append(el('span', null, txt)); const chk = chkEl('mn-chk'); chk.setAttribute('aria-hidden', 'true'); b.append(chk); b.addEventListener('click', () => { tgMenuClose(); fn(); }); return b; };
    m.append(mk('tgClose', 'Mostrar solo los versículos', '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M7 4l5 5 5-5"/><path d="M7 20l5-5 5 5"/></svg>', () => keepPlace(placeRef(null), () => setAllGroups(false))),
             mk('tgOpen', 'Mostrar todas las conexiones', '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M7 9l5-5 5 5"/><path d="M7 15l5 5 5-5"/></svg>', () => keepPlace(placeRef(null), () => setAllGroups(true))));
    document.body.append(m);
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !m.hidden) { tgMenuClose(); } });
  }
  $('tgClose').setAttribute('aria-checked', String(!ls.open)); $('tgOpen').setAttribute('aria-checked', String(ls.open));
  m.hidden = false; m.style.position = 'fixed'; m.style.visibility = 'hidden';
  const r = anchor.getBoundingClientRect(), w = m.offsetWidth, h = m.offsetHeight;
  m.style.left = Math.max(8, Math.min(window.innerWidth - w - 8, r.right - w)) + 'px';
  m.style.top = (r.bottom + 6 + h > window.innerHeight - 8 ? Math.max(8, r.top - h - 6) : r.bottom + 6) + 'px';
  m.style.right = 'auto'; m.style.visibility = '';
}
function tgMenuClose() { const m = $('tgMenu'); if (m) m.hidden = true; }
MENUS.push(['tgMenu', tgMenuClose]);
function groupToggle(n, boxId) {
  const t = el('button', 'ls-vc ls-tog'); t.type = 'button'; t.hold = () => tgMenuOpen(t);
  t.setAttribute('aria-expanded', String(ls.open)); t.setAttribute('aria-controls', boxId);
  t.title = 'Mostrar u ocultar sus referencias';
  t.append(document.createTextNode(fmt(n)), el('span', 'sr', n === 1 ? ' referencia' : ' referencias'), el('i', 'ls-chev'));
  return t;
}
/* una referencia con su texto: a la izquierda la cita, los votos y la clase; a la derecha el texto (3 líneas y ⌄) */
function rowFor(it) {
  const li = el('li', 'lv-row'), a = el('a', 'lv-go'), full = refText(it.ov, it.ox), bk = chapBook[it.oc];
  li.dataset.want = ls.full ? '1' : '';                /* con «Ver textos completos» nace expandida */
  a.href = hashFor(it.ov, it.ox); a.dataset.go = full;
  a.dataset.v = String(it.ov); a.dataset.x = String(it.ox); a.dataset.mv = String(it.mv); a.dataset.mx = String(it.mx);
  const ref = el('span', 'lv-ref'), rv = el('span', 'lv-rv');
  rv.setAttribute('aria-hidden', 'true');
  rv.append(el('b', null, BOOKS[bk][1]), el('span', null, full.slice(BOOKS[bk][0].length + 1)));
  rv.title = full;
  ref.append(el('span', 'sr', full + '. '), rv);
  const meta = el('span', 'lv-meta');
  { const vt = it.votes === 1 ? '1 voto' : fmt(it.votes) + ' votos', vb = el('span', 'lv-vb'); vb.style.width = (4 + Math.min(it.votes, 12) * 3.5) + 'px'; vb.title = vt; vb.setAttribute('aria-hidden', 'true'); meta.append(vb, el('small', null, vt)); }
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
function txtGroup(v, arr, full = true, chips = false) {   /* chips: la vista compacta (fichas en lugar de filas con texto) */           /* full: con la cita completa (si no, solo el número; la cita queda para los lectores de pantalla) */
  const sec = el('section', 'ls-grp lv' + (ls.open ? '' : ' closed')), boxId = 'lsb' + v;
  sec.dataset.v = String(v);
  const head = el('div', 'lv-head'), h1 = el('div', 'lv-h1'), hl = el('span', 'lv-hl');
  const ob = el('button', 'og-btn'); ogSym(ob, v); ob.type = 'button'; ob.dataset.v = String(v);
  ob.setAttribute('aria-expanded', String(ogOpen.has(v))); ob.title = 'Ver las palabras de ' + refText(v, 0) + ' en ' + ogLang(v).toLowerCase();
  const mk = el('button', 'lv-mk'); mk.type = 'button'; mk.dataset.v = String(v); mk.innerHTML = MK_ICON;
  mk.setAttribute('aria-label', 'Agregar color, nota o estudio a ' + refText(v, 0)); mk.title = 'Agregar color, nota o estudio';
  const sb = el('button', 'lv-tg lv-sb'); sb.type = 'button'; sb.dataset.v = String(v); sb.innerHTML = LV_ST_ICON; sb.hidden = true;
  sb.setAttribute('aria-expanded', 'false'); sb.setAttribute('aria-label', 'En qué estudios está ' + refText(v, 0)); sb.title = 'En qué estudios está';
  const nb = el('button', 'lv-tg lv-nb'); nb.type = 'button'; nb.dataset.v = String(v); nb.innerHTML = LV_NT_ICON; nb.hidden = true;
  nb.setAttribute('aria-expanded', 'false'); nb.setAttribute('aria-label', 'Tu nota en ' + refText(v, 0)); nb.title = 'Tu nota';
  const ic = el('span', 'lv-ic'); ic.append(mk, sb, nb);
  const hr = el('span', 'lv-hr' + (full ? '' : ' vn'));
  if (full) hr.textContent = refText(v, 0);
  else { const r = refText(v, 0), n = String(verseNo(v)); hr.append(el('span', 'sr', r.slice(0, r.length - n.length)), n); hr.title = r; }
  hl.append(hr, ob);
  h1.append(hl, ic, groupToggle(arr.length, boxId));
  const vt = el('p', 'ls-vt lv-vt'); vt.dataset.v = String(v); vt.dataset.n = String(verseNo(v));
  head.append(h1, vt);
  const box = el('div', 'ls-box'); box.id = boxId;
  if (!arr.length) box.append(el('p', 'ls-none', 'Sin conexiones con estos filtros.'));
  else if (chips) { const ul = el('ul', 'ls-refs'); for (const it of arr) ul.append(listRef(it)); box.append(ul); }
  else {
    const all = ls.showAll.has(v), ul = el('ul', 'lv-refs');
    for (const it of shownItems(arr, v)) ul.append(rowFor(it));
    box.append(ul);
    if (arr.length > LIMIT) {
      const mb = el('button', 'btn lv-more', all ? 'Ver menos' : 'Ver más (' + fmt(arr.length - LIMIT) + ')'); mb.type = 'button';
      mb.dataset.v = String(v); mb.setAttribute('aria-expanded', String(all));
      box.append(mb);
    }
  }
  sec.append(head);
  sec.dataset.tab = stAct === v ? lvTabG : (lvTab.get(v) || 'con');
  if (stAct === v) sec.classList.add('act');
  sec.append(lvTabsEl(v, arr.length), lvAddRow(v));
  if (ogOpen.has(v)) sec.append(ogPanel(v));
  sec.append(box);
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
  const tw = document.createTreeWalker(t, NodeFilter.SHOW_TEXT), ns = [];
  for (let n = tw.nextNode(); n; n = tw.nextNode()) if (n.parentNode.nodeName !== 'SUP') ns.push(n);
  for (const n of ns) {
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
        t.append(wjNodes(mainVer(), i, [txt]), ' ');
        prevCh = verseChap[j - 1]; used += txt.length; shown++;
      }
      i = j;
    }
    if (!shown) t.textContent = 'La ' + verShort() + ' no tiene texto propio para este versículo.';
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
/* ⌄ solo donde el texto no cabe en 3 líneas (se mide todo junto: un solo cálculo de diseño).
   Cada fila se mide tal como está, sin cambiarla: contraída, si el texto se corta; expandida, si pasa de 3 líneas.
   Las 3 primeras líneas tienen el mismo ancho en los dos casos, así que la respuesta es la misma. */
function measureRows(root) {
  const rows = [...root.querySelectorAll('.lv-row')];
  for (const li of rows) li.classList.remove('trunc');
  const over = rows.map((li) => {
    const t = li.querySelector('.lv-txt');
    if (!li.classList.contains('open')) return t.scrollHeight > t.clientHeight + 2;
    return t.offsetHeight > parseFloat(getComputedStyle(t).lineHeight) * 3 + 2;
  });
  rows.forEach((li, k) => {
    const open = over[k] && li.dataset.want === '1';
    li.classList.toggle('trunc', over[k]); li.classList.toggle('open', open);
    li.querySelector('.lv-exp').hidden = !over[k]; setExp(li, open);
  });
}
function setExp(li, open) {
  const ex = li.querySelector('.lv-exp'), full = li.querySelector('a.lv-go').dataset.go;
  ex.setAttribute('aria-expanded', String(open));
  ex.setAttribute('aria-label', (open ? 'Ver menos texto de ' : 'Ver todo el texto de ') + full);
}
/* «Ver textos completos» (menú ⋮): todas las filas expandidas, cada una con su ⌃ para contraerla.
   Al abrir la página se empieza con 3 líneas; la elección vale mientras la página esté abierta. */
function setFull(on) {
  ls.full = on;
  syncFullItem();
  const body = $('listBody');
  for (const li of body.querySelectorAll('.lv-row')) li.dataset.want = on ? '1' : '';
  measureRows(body);
  sr.textContent = on ? 'Textos completos.' : 'Textos en 3 líneas.';
}
const FULL_ICONS = {
  on: '<path d="M4 6h16M4 11h16M4 16h9"/><path d="M15 15.5l2.5 2.5 2.5-2.5"/>',
  off: '<path d="M4 6h16M4 11h16M4 16h9"/><path d="M15 18l2.5-2.5 2.5 2.5"/>'
};
function syncFullItem() {
  const b = $('lsFull'), cur = ls.cur;
  b.hidden = !(cur && cur.view === 'txt' && !cur.cmp);   /* solo en la vista con textos */
  b.querySelector('span').textContent = ls.full ? 'Ver textos en 3 líneas' : 'Ver textos completos';
  b.querySelector('svg').innerHTML = ls.full ? FULL_ICONS.off : FULL_ICONS.on;
}
/* el versículo estudiado se queda arriba al bajar, salvo que sea tan largo que tape media pantalla */
function checkSticky(root) {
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
    if (x.dataset.mk) pin.dataset.mk = x.dataset.mk; else delete pin.dataset.mk;   /* con el color del marcador */
    pin.classList.toggle('mk-has', x.classList.contains('mk-has'));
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
    const copy = (src, cls) => { const q = el('p', cls); if (src && src.dataset.n) q.dataset.n = src.dataset.n; if (src) q.append(...[...src.childNodes].filter((n) => !(n.nodeType === 3 && n.data === '\u00a0') && !(n.classList && (n.classList.contains('lv-vnt') || n.classList.contains('lv-vst')))).map((n) => n.cloneNode(true))); pin.append(q); return q; };
    const icons = vt ? [...vt.querySelectorAll(':scope > .lv-vnt, :scope > .lv-vst')].filter((x) => x.offsetWidth).map((n) => n.cloneNode(true)) : [];
    const pt = copy(vt, 'lv-pt'), pt2 = v2 ? copy(v2, 'lv-pt lv-pt2') : null;   /* con «Las dos», también la BES */
    pin.style.height = '';
    const lh = parseFloat(getComputedStyle(pt).lineHeight) || 24, lh2 = pt2 ? parseFloat(getComputedStyle(pt2).lineHeight) || lh : lh;
    const l1 = Math.round(pt.offsetHeight / lh), l2 = pt2 ? Math.round(pt2.offsetHeight / lh2) : 0;
    const rest = pin.offsetHeight - pt.offsetHeight - (pt2 ? pt2.offsetHeight : 0), n = Math.max(pt2 ? 4 : 3, Math.floor((lim - rest) / lh));   /* los renglones que caben */
    let a = n;
    if (pt2) { a = Math.min(l1, Math.max(2, Math.ceil(n / 2))); if (l2 < n - a) a = Math.min(l1, n - l2); pt2.style.webkitLineClamp = String(Math.max(2, n - a)); }
    pt.style.webkitLineClamp = String(a);
    if (icons.length) pinIcons(pt, a, lh, icons);
    const h = pin.offsetHeight; pin.style.height = h + 'px';
    x.style.marginTop = -h + 'px';                      /* el encabezado sube debajo de ella; así, al llegar el siguiente, ella sale igual que cualquier encabezado */
  });
  pinSync(); stActPos();
}
function pinIcons(pt, lines, lh, icons) {               /* texto recortado: los íconos de nota y estudio van pegados a su final, tras los puntos suspensivos */
  const add = () => { for (const i of icons) { if (i === icons[0]) pt.append('\u00a0'); pt.append(i); } };
  pt.style.webkitLineClamp = 'unset'; pt.style.display = 'block'; pt.style.overflow = 'visible';
  const w = document.createTreeWalker(pt, NodeFilter.SHOW_TEXT), tn = []; for (let n = w.nextNode(); n; n = w.nextNode()) tn.push([n, n.data]);
  const total = tn.reduce((x, [, d]) => x + d.length, 0), tail = document.createTextNode('');
  const set = (k, dots) => { let r = k; for (const [n, d] of tn) { n.data = d.slice(0, Math.max(0, r)); r -= d.length; } tail.data = dots ? '…' : ''; };
  const fits = () => pt.offsetHeight <= lines * lh + 2;
  pt.append(tail); add();
  set(total, false);
  if (fits()) return;                                   /* cabe entero: no hay recorte */
  let lo = 0, hi = total;
  while (lo < hi) { const m = (lo + hi + 1) >> 1; set(m, true); if (fits()) lo = m; else hi = m - 1; }
  set(lo, true);
  for (const [n] of tn.slice().reverse()) if (n.data) { n.data = n.data.replace(/[\s,;:.]+$/, ''); break; }
}
/* la copia se ve desde que el encabezado empieza a pasar debajo de la barra, hasta que llega el versículo siguiente */
function pinSync() {
  if (rd.on) return;
  const bar = !$('rdRun').hidden;
  for (const p of $('listBody').querySelectorAll('.lv-pin')) {
    const hd = p.nextElementSibling, ht = hd ? hd.getBoundingClientRect().top : 1e9;
    p.classList.toggle('on', bar && ht < RUNH - 1 && p.getBoundingClientRect().bottom > RUNH + 1);
    p.classList.toggle('tts-cur', !!hd && hd.classList.contains('tts-cur'));
    const ri = hd ? [...hd.querySelectorAll(':scope > .lv-vt > .lv-vnt, :scope > .lv-vt > .lv-vst')].filter((x) => x.offsetWidth) : [], pb = p.getBoundingClientRect().bottom;
    p.classList.toggle('ico', ri.length > 0 && ri[ri.length - 1].getBoundingClientRect().top < pb - 1);   /* el último ícono de verdad ya empieza a quedar bajo la copia */   /* si la voz lee este versículo, también se marca */
  }
}
const lvCover = (g) => {                                /* lo que tapa arriba dentro de un versículo: su encabezado fijo o el corto */
  const hd = g.querySelector(':scope > .lv-head'), pin = g.querySelector(':scope > .lv-pin');
  return hd && !hd.classList.contains('nostick') ? hd.offsetHeight : pin ? pin.offsetHeight : 0;
};
function remeasure() { if (ls.cur && ls.cur.view === 'txt') { const b = $('listBody'); measureRows(b); checkSticky(b); } }
function toggleRow(li) {
  const open = !li.classList.contains('open');
  li.dataset.want = open ? '1' : '';
  li.classList.toggle('open', open);
  setExp(li, open);
  if (!open) {                                          /* al contraer, la fila puede quedar arriba de la pantalla: se deja a la vista */
    const off = RUNH + lvCover(li.closest('.ls-grp')), r = li.getBoundingClientRect();
    if (r.top < off) window.scrollBy(0, r.top - off - 6);
  }
}
/* «Ver las N» / «Ver menos»: se agregan o se quitan solo las filas que cambian (las demás se quedan como estaban,
   abiertas o cerradas) y la pantalla no se mueve: al abrir, lo que estabas leyendo se queda en su lugar y las filas
   nuevas aparecen hacia abajo; al cerrar, el botón se queda bajo el dedo. */
const rowKey = (a) => a.dataset.v + ':' + a.dataset.x + ':' + a.dataset.mv + ':' + a.dataset.mx;
function toggleShowAll(v) {
  const cur = ls.cur; if (!cur) return;
  const g = $('listBody').querySelector('.ls-grp.lv[data-v="' + v + '"]');
  const ul = g && g.querySelector('ul.lv-refs'), mb = g && g.querySelector('.lv-more');
  if (!ul || !mb) return;
  const on = !ls.showAll.has(v), arr = cur.groups.get(v) || [];
  if (on) ls.showAll.add(v); else ls.showAll.delete(v);
  const rows = [...ul.children];
  let anchor = mb;
  if (on) {                                             /* la primera fila que se ve debajo del versículo fijo */
    const hb = Math.max(0, g.querySelector('.lv-head').getBoundingClientRect().bottom);
    anchor = rows.find((li) => li.getBoundingClientRect().bottom > hb + 8) || mb;
  }
  const y0 = anchor.getBoundingClientRect().top;
  const have = new Map(rows.map((li) => [rowKey(li.querySelector('a.lv-go')), li]));
  const frag = document.createDocumentFragment();
  for (const it of shownItems(arr, v)) frag.append(have.get(it.ov + ':' + it.ox + ':' + it.mv + ':' + it.mx) || rowFor(it));
  ul.textContent = ''; ul.append(frag);
  mb.textContent = on ? 'Ver menos' : 'Ver las ' + fmt(arr.length);
  mb.setAttribute('aria-expanded', String(on));
  if (vstate === 'ready') fillRows(g);
  measureRows(ul);                                      /* ya, para acomodar la pantalla con las alturas finales */
  const dy = anchor.getBoundingClientRect().top - y0;
  if (Math.abs(dy) > 0.5) window.scrollBy(0, dy);
  mb.focus({ preventScroll: true });
}
function onListClick(e) {
  const t = e.target; if (!t || !t.closest || t.closest('.lv-pin')) return;   /* la copia fija del encabezado tiene su propio manejo */
  const tb = t.closest('.lv-tab');
  if (tb) {
    const g = tb.closest('.ls-grp'); let tt = tb.dataset.t;
    if (stMulti()) { if (g.dataset.tab === tt) tt = 'off'; lvTabG = tt; lvTabGSave(); }   /* en un capítulo, tocar la pestaña abierta la cierra */
    const y0 = grpTop(g) - RUNH, past = window.scrollY - y0, from = g.dataset.tab, ty = g._tabY || (g._tabY = {});
    const hd0 = g.querySelector(':scope > .lv-head'), hid = !!hd0 && hd0.getBoundingClientRect().top < RUNH - 1;   /* el versículo, ¿ya se empezó a tapar? */
    if (from && from !== 'off' && from !== tt) ty[from] = Math.max(0, past);   /* cada pestaña recuerda hasta dónde se bajó en ella */
    const go = tt !== 'off' && from !== tt && past > 0;   /* (sin haber bajado al contenido, nada se mueve) */
    if (go) g.style.minHeight = g.offsetHeight + 'px';  /* que la página no se encoja mientras cambia */
    lvTabSet(g, tt); stActPos();
    if (tt === 'off' && past > 0) {
      g.style.minHeight = '';
      const max = document.documentElement.scrollHeight - (rd.tail || 0) - window.innerHeight;
      if (max < y0) g.style.minHeight = (g.offsetHeight + y0 - max + 1) + 'px';   /* al final del pasaje: un poco de espacio abajo para que el versículo llegue arriba */
      window.scrollTo(0, Math.max(0, y0)); return;
    }   /* al cerrar, la página se encoge: el versículo activo se queda arriba, con sus pestañas */
    if (!go) { g.style.minHeight = ''; return; }
    const want = y0 + (ty[tt] || 0);                     /* la otra: donde se quedó, o desde su principio (justo debajo de las pestañas) */
    const tabsH = (g.querySelector(':scope > .lv-tabs') || {}).offsetHeight || 0;
    const calc = () => {                                /* a dónde ir; también deja espacio abajo si la pestaña es corta */
      const gt = g.getBoundingClientRect().top; let nat = 0;   /* lo que mide de verdad (sin soltar el alto de antes: la página no salta) */
      for (const c of g.children) { const r = c.getBoundingClientRect(); if (r.height) nat = Math.max(nat, r.bottom - gt); }
      nat += parseFloat(getComputedStyle(g).paddingBottom) || 0;
      const hh = parseFloat(g.style.getPropertyValue('--hh')) || 0;
      const wait = !!g.querySelector(':scope > .og > .og-wait');   /* el griego aún no llega: no se sabe su alto */
      const T = wait ? want : Math.min(want, Math.max(y0, gt + window.scrollY + nat - 80 - (RUNH + hh + tabsH)));   /* donde se quedó; solo si ahí ya no había contenido, sube lo justo para ver unos 80 px */
      const doc = () => document.documentElement.scrollHeight - (rd.tail || 0);   /* (sin el relleno del final, que se ajusta solo) */
      const need = Math.max(nat, T + window.innerHeight - (doc() - g.offsetHeight));
      g.style.minHeight = need > nat + 1 ? need + 'px' : '';   /* una pestaña corta: espacio abajo para que su principio quede arriba */
      const max = doc() - window.innerHeight;
      if (max < T) g.style.minHeight = (g.offsetHeight + T - max + 1) + 'px';
      return T;
    };
    const T = calc(), calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
    let moved = false; const stop = () => { moved = true; };
    for (const ev of ['wheel', 'touchstart', 'keydown']) window.addEventListener(ev, stop, { once: true, passive: true });
    window.scrollTo({ top: T, behavior: calm || !hid || T > y0 + 8 || Math.abs(T - window.scrollY) < 8 ? 'auto' : 'smooth' });   /* solo se desliza el versículo que estaba tapado; el contenido aparece donde queda */
    let at = T;                                         /* dónde se dejó la página (si cambió, la persona la movió) */
    const fix = (last) => {                             /* (el griego que se carga por primera vez llega después: se ajusta, si la persona no movió la página) */
      if (last) for (const ev of ['wheel', 'touchstart', 'keydown']) window.removeEventListener(ev, stop);
      if (moved || !g.isConnected || g.dataset.tab !== tt || Math.abs(window.scrollY - at) > 3) return;
      const T2 = calc(); if (Math.abs(window.scrollY - T2) > 3) { window.scrollTo(0, T2); at = window.scrollY; }
    };
    setTimeout(() => fix(false), 700); setTimeout(() => fix(true), 1500);
    return;
  }
  const ar = t.closest('.lv-addrow'); if (ar) { mkSheetOpen(+ar.dataset.v, false, true); return; }
  const mk = t.closest('.lv-mk, .lv-note'); if (mk) { mkSheetOpen(+mk.dataset.v, mk.classList.contains('lv-note'), true); return; }   /* el «+» y la nota: solo lo tuyo */
  const lt = t.closest('.lv-sb, .lv-nb');
  if (lt) { lvToggle(lt); const g = lt.closest('.ls-grp'); if (g && lt.getAttribute('aria-expanded') === 'true') lvSee(g, g.querySelector(':scope > ' + (lt.classList.contains('lv-sb') ? '.lv-stp' : '.lv-ntp'))); return; }
  const px = t.closest('.lv-px');
  if (px) {                                             /* la × de la nota o de «En tu estudio»: la oculta (como su botón de arriba) */
    const v = +px.dataset.v, st = !!px.closest('.lv-stp');
    if (px.closest('.rd-stp')) { rdStOpen.delete(v); mkPaintV(v); const a = $('listBody').querySelector('.rd-v[data-v="' + v + '"] .rd-st'); if (a) a.focus({ preventScroll: true }); return; }
    (st ? lvStOpen : lvNtOpen).delete(v); mkPaintV(v);
    const hb = $('listBody').querySelector('.ls-grp[data-v="' + v + '"] > .lv-head ' + (st ? '.lv-sb' : '.lv-nb')); if (hb) hb.focus({ preventScroll: true });
    return;
  }
  const si = t.closest('.lv-sti, .lv-stn');
  if (si) { const x = stGet(si.dataset.id); if (x) { stOpen(x, false); if (si.classList.contains('lv-stn')) stEditFocus(+si.dataset.k); } return; }
  const ob = t.closest('.og-btn');
  if (ob) { ogToggle(ob); const g = ob.closest('.ls-grp'); if (g && ob.getAttribute('aria-expanded') === 'true') lvSee(g, g.querySelector(':scope > .og')); return; }
  const ow = t.closest('.og-w'); if (ow) { hintDone('og'); ogShow(+ow.dataset.v, +ow.dataset.i); return; }
  const vn = t.closest('.lv-vnt, .lv-vst');             /* el ícono de la nota o del estudio, al final del versículo: muestra u oculta lo suyo */
  if (vn) {
    e.preventDefault(); const g = vn.closest('.ls-grp[data-v]'), v = g ? +g.dataset.v : -1; if (!g) return;
    if (stAll() || !stMulti() && !document.body.classList.contains('st-one')) { lvToggle({ dataset: { v: String(v) }, classList: { contains: (c) => c === 'lv-sb' && vn.classList.contains('lv-vst') } }); return; }
    const was = stAct === v; if (stMulti() && !was) stActSet(v, 'keep');
    const tb = g.querySelector(':scope > .lv-tabs .lv-tab[data-t="no"]');
    if (tb && !(stMulti() && !was && g.dataset.tab === 'no')) tb.click();   /* (si al activarlo ya quedó en Mis notas, no se cierra) */
    return;
  }
  const hv = t.closest('.lv-head .lv-vt, .lv-head .lv-vt2, .lv-head .lv-hr');   /* el versículo que se estudia: su texto o su cita */
  if (hv && !e.defaultPrevented) { const g = hv.closest('.ls-grp[data-v]'); if (g) { if (stAll()) { toggleGroup(g); return; } if (stMulti()) stActSet(+g.dataset.v === stAct ? -1 : +g.dataset.v); return; } }   /* con pestañas, la hoja es la pulsación larga */
  const kk = t.closest('.lv-meta .ls-k'); if (kk) { e.preventDefault(); toast(kk.title); return; }   /* el punto de «paralelo» o «eco»: dice qué es */
  const go = t.closest('a.lv-go, a.ls-go');
  if (go) {                                             /* una cita: su hoja («Ver sus conexiones» lleva a ella) */
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;   /* con Ctrl o Cmd se abre en otra pestaña */
    e.preventDefault();
    const v = +go.dataset.v, x = +go.dataset.x || 0, g = go.closest('.ls-grp[data-v]'), vt = go.querySelector('.lv-meta small');
    const conn = go.classList.contains('lv-go') && g && !go.closest('.sr-row');
    rdSheetOpen(v, v + x, null, false, { ctx: 'row', tts: go.classList.contains('ls-go') ? go.querySelector('.ls-vt[data-v]') : go,
      meta: conn ? 'Conexión de ' + refText(+g.dataset.v, 0) + (vt ? ' · ' + vt.textContent : '') : '' });
    return;
  }
  const ex = t.closest('.lv-exp'); if (ex) { toggleRow(ex.closest('.lv-row')); return; }
  const mb = t.closest('.lv-more'); if (mb) { toggleShowAll(+mb.dataset.v); return; }
  const tg = t.closest('.ls-tog'); if (tg) toggleGroup(tg.closest('.ls-grp'));
}

