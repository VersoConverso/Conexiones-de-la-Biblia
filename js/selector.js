'use strict';
/* ---------- buscar por libro, capítulo y versículo ----------
   El título del pasaje (y «Buscar por libro y capítulo») abre la lista de los libros: tocar uno muestra sus capítulos;
   tocar un capítulo, sus versículos, y tocar uno lo abre en su lugar («Todo el capítulo», el capítulo). En ⋮: las
   búsquedas recientes y el orden de los libros (tradicional o alfabético), que se recuerda en el dispositivo. */
const PK_KEY = 'conexiones-biblia-libros';
const pk = { view: 'libros', open: -1, c: -1, pick: null, sel: [], multi: false, lp: false, direct: false };   /* direct: se abrió directo en los capítulos de un libro (← cierra); sel/multi: versículos elegidos con pulsación larga */
const BOOK_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 6.5C10 5 7 4.6 3.5 5.2V19c3.5-.6 6.5-.2 8.5 1.3 2-1.5 5-1.9 8.5-1.3V5.2C17 4.6 14 5 12 6.5z"/><path d="M12 6.5v13.8"/><path d="M6 9.2h3M6 12.2h3M6 15.2h3"/><path d="M15 9.2h3M15 12.2h3M15 15.2h3"/></svg>';
function pkCfg() {
  let o = null;
  try { o = JSON.parse(localStorage.getItem(PK_KEY) || 'null'); } catch (_) { o = null; }
  return { orden: o && o.orden === 'alfabetico' ? 'alfabetico' : 'tradicional', vista: o && o.vista === 'lista' ? 'lista' : 'tabla' };
}
function pkCfgSet(k, v) { const o = pkCfg(); o[k] = v; try { localStorage.setItem(PK_KEY, JSON.stringify(o)); } catch (_) { /* sin memoria */ } }
const pkHas = () => pas.blocks.length > 0 && pas.search == null && !pas.word;
function pkSync() {                                     /* el título del pasaje que se ve: tocarlo abre sus libros (en una búsqueda, no) */
  const has = pkHas(), t = $('lsTitle');
  t.disabled = !has;
  if (has) { t.setAttribute('aria-haspopup', 'dialog'); t.title = 'Elegir otro libro, capítulo o versículo'; }
  else { t.removeAttribute('aria-haspopup'); t.removeAttribute('title'); }
}
/* el versículo de donde se parte: el que se memoriza (al elegir otro para Memorizar) o el primero del pasaje que se ve */
const pkCurV = () => (pk.pick ? pk.pick.v : pkHas() ? pas.blocks[0].v0 : -1);
const pkKey = (b) => { const m = /^(\d) (.*)$/.exec(BOOKS[b][0]); return m ? m[2] + ' ' + m[1] : BOOKS[b][0]; };   /* «1 Corintios» va con la C */
function pkOpen(view, pick) {                           /* pick: { v, go(v) }: elegir un versículo (Memorizar), en vez de abrirlo;
                                                           con fill: la cita para un cuadro, go(texto) (ver bkField) */
  if (!ready) return;
  const d = $('pkDlg');
  pk.pick = pick || null;
  const v = pkCurV(), c = v >= 0 ? verseChap[v] : -1;
  qClose(); pkMenu(false);                              /* desde el buscador flotante: se cierra */
  $('pkRc').hidden = false;                               /* recientes siempre, junto al ⋮ */
  if (view === 'recientes') { pk.direct = false; pkRecent(); } else { pk.direct = view === 'cap' && c >= 0; pkBooks(view === 'cap' && c >= 0 ? chapBook[c] : -1, c >= 0 ? chapBook[c] : -1); }
  stDlgShow(d);
  requestAnimationFrame(pkFitBooks);
}
function pkClose() { pkMenu(false); stDlgHide($('pkDlg')); }
const pkMultiOK = () => !pk.pick || !!pk.pick.fill;       /* elegir varios versículos: en todos los selectores de citas (con one, solo seguidos: una cita) */
function pkHeadSet(title, back) { $('pkTitle').textContent = title; $('pkTitle').classList.remove('pk-tl'); $('pkTitle').removeAttribute('role'); const b = $('pkBack'); b.setAttribute('aria-label', back); b.title = back; }
const PK_ABR = { 'Génesis': 'Gén', 'Éxodo': 'Éxo', 'Levítico': 'Lev', 'Números': 'Núm', 'Deuteronomio': 'Deut', 'Josué': 'Jos', 'Jueces': 'Jue', 'Rut': 'Rut', '1 Samuel': '1 Sam', '2 Samuel': '2 Sam', '1 Reyes': '1 Rey', '2 Reyes': '2 Rey', '1 Crónicas': '1 Crón', '2 Crónicas': '2 Crón', 'Esdras': 'Esd', 'Nehemías': 'Neh', 'Ester': 'Est', 'Job': 'Job', 'Salmos': 'Sal', 'Proverbios': 'Prov', 'Eclesiastés': 'Ecl', 'Cantares': 'Cant', 'Isaías': 'Isa', 'Jeremías': 'Jer', 'Lamentaciones': 'Lam', 'Ezequiel': 'Eze', 'Daniel': 'Dan', 'Oseas': 'Ose', 'Joel': 'Joel', 'Amós': 'Amós', 'Abdías': 'Abd', 'Jonás': 'Jon', 'Miqueas': 'Miq', 'Nahúm': 'Nah', 'Habacuc': 'Hab', 'Sofonías': 'Sof', 'Hageo': 'Hag', 'Zacarías': 'Zac', 'Malaquías': 'Mal', 'Mateo': 'Mat', 'Marcos': 'Mar', 'Lucas': 'Luc', 'Juan': 'Juan', 'Hechos': 'Hech', 'Romanos': 'Rom', '1 Corintios': '1 Cor', '2 Corintios': '2 Cor', 'Gálatas': 'Gál', 'Efesios': 'Efe', 'Filipenses': 'Fil', 'Colosenses': 'Col', '1 Tesalonicenses': '1 Ts', '2 Tesalonicenses': '2 Ts', '1 Timoteo': '1 Tim', '2 Timoteo': '2 Tim', 'Tito': 'Tit', 'Filemón': 'Film', 'Hebreos': 'Heb', 'Santiago': 'Sant', '1 Pedro': '1 Ped', '2 Pedro': '2 Ped', '1 Juan': '1 Jn', '2 Juan': '2 Jn', '3 Juan': '3 Jn', 'Judas': 'Jud', 'Apocalipsis': 'Apoc' };
const pkAbr = (b) => PK_ABR[BOOKS[b][0]] || BOOKS[b][1];
function pkSec(b) {                                     /* el color: 0–4 (ley, historia, poesía, profetas mayores, profetas menores; evangelios, Hechos, cartas de Pablo, cartas generales, Apocalipsis) */
  if (b < 39) return b < 5 ? 0 : b < 17 ? 1 : b < 22 || b === 24 ? 2 : b < 27 ? 3 : 4;
  return b < 43 ? 0 : b === 43 ? 1 : b < 57 ? 2 : b < 65 ? 3 : 4;
}
const pkNorm = (t) => t.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/\s+/g, ' ').trim();
function pkBooks(open, show) {                          /* los libros, en tabla (o en lista); open: pasar directo a los capítulos de ese libro */
  if (open >= 0) { pkChapters(open); return; }
  pk.direct = false;
  pk.view = 'libros'; pk.open = -1; pkHeadSet('Libros', 'Cerrar');
  const body = $('pkBody'), cfg = pkCfg(), v0 = pkCurV(), cur = v0 >= 0 ? chapBook[verseChap[v0]] : -1;
  const order = [...BOOKS.keys()];
  if (cfg.orden === 'alfabetico') order.sort((a, b) => pkKey(a).localeCompare(pkKey(b), 'es'));
  body.textContent = '';
  const q = el('div', 'pk-q'), inp = el('input'), mag = el('button', 'pk-qgo');
  mag.type = 'button'; mag.id = 'pkQGo'; mag.title = 'Buscar'; mag.setAttribute('aria-label', 'Buscar');
  mag.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5"/></svg>';
  inp.type = 'text'; inp.id = 'pkQ'; inp.placeholder = 'Introduce un pasaje'; inp.setAttribute('aria-label', 'Buscar un libro o escribir un pasaje (Juan 3:16)');
  inp.autocomplete = 'off'; inp.spellcheck = false; inp.setAttribute('enterkeyhint', 'go');
  q.append(inp, mag);
  const go = el('button', 'pk-gogo'); go.type = 'button'; go.hidden = true; go.id = 'pkGoGo';
  const none = el('p', 'pk-none', 'Ningún libro se llama así.'); none.hidden = true;
  const wrap = el('div'); wrap.id = 'pkBooksW';
  let grid = null, sec = -1;
  const lista = cfg.vista === 'lista';
  for (const b of order) {
    const part = b < 39 ? 0 : 1;
    if (!grid || (cfg.orden !== 'alfabetico' && part !== sec)) {
      sec = part;
      if (cfg.orden !== 'alfabetico') wrap.append(el('div', 'pk-sec', sec ? 'Nuevo Testamento' : 'Antiguo Testamento'));
      grid = el('div', lista ? 'pk-ls' : 'pk-bg'); wrap.append(grid);
    }
    const bt = el('button', 'pk-b' + (b === cur ? ' cur' : ''), lista ? BOOKS[b][0] : pkAbr(b));
    bt.type = 'button'; bt.dataset.b = String(b); bt.dataset.s = String(pkSec(b)); bt.title = BOOKS[b][0]; bt.setAttribute('aria-label', BOOKS[b][0]);
    bt.dataset.n = pkNorm(BOOKS[b][0]) + '|' + pkNorm(pkAbr(b));
    grid.append(bt);
  }
  body.append(q, go, none, wrap);
  const filter = () => {                                /* sin números: filtra los libros; con números: ofrece ir al pasaje */
    const t = inp.value.trim(), n = pkNorm(t);
    let txt = '';
    if (/\d/.test(n) && /[a-z]/.test(n) && !/^\d?\s?[a-z]+$/.test(n.replace(/^(\d)\s*/, '$1 '))) { try { const p = parsePassages(t); if (p.blocks.length && !p.error) txt = refText(p.blocks[0].v0, p.blocks[0].v1 - p.blocks[0].v0); } catch (_) { txt = ''; } }
    go.hidden = !txt; go.dataset.t = txt; go.textContent = txt ? 'Ir a ' + txt : '';
    let any = false;
    for (const bt of wrap.querySelectorAll('.pk-b')) {
      const show = !n || txt || bt.dataset.n.split('|').some((x) => x.startsWith(n) || x.split(' ').some((w) => w.length > 1 && w.startsWith(n)));
      bt.hidden = !show; if (show) any = true;
    }
    for (const h of wrap.querySelectorAll('.pk-sec')) h.hidden = !!(n && !txt);
    none.hidden = any || !!txt;
    wrap.hidden = !!txt;
  };
  inp.addEventListener('input', filter);
  const run = () => {                                   /* Intro o la lupa: el pasaje escrito o, si queda un solo libro, sus capítulos */
    if (!inp.value.trim()) { try { inp.focus(); } catch (_) { /* sin foco */ } return; }
    if (!go.hidden) { pkGoText(go.dataset.t); return; }
    const vis = [...wrap.querySelectorAll('.pk-b:not([hidden])')];
    if (vis.length === 1) pkChapters(+vis[0].dataset.b);
  };
  inp.addEventListener('keydown', (e) => { if (e.key !== 'Enter') return; e.preventDefault(); run(); });
  mag.addEventListener('click', run);
  go.addEventListener('click', () => pkGoText(go.dataset.t));
  const t = body.querySelector('.pk-b[data-b="' + show + '"]');
  requestAnimationFrame(() => { const d = $('pkDlg'); pkFitBooks(); if (t && d.open && lista) d.scrollTop = Math.max(0, t.offsetTop - $('pkBody').offsetTop - 130); else d.scrollTop = 0; });
}
/* la tabla de libros llena el alto de la pantalla: el alto de cada botón (34 a 64 px) sale de lo que sobra; en una pantalla muy baja se desliza un poco */
function pkFitBooks() {
  const d = $('pkDlg'), w = $('pkBooksW');
  if (!d.open || !w || pk.view !== 'libros') return;
  const ae = document.activeElement; if (ae && ae.id === 'pkQ') return;   /* escribiendo (con el teclado, la pantalla es más baja): se queda como estaba */
  const grids = [...w.querySelectorAll('.pk-bg')]; if (!grids.length) return;
  let rows = 0; for (const g of grids) rows += Math.ceil(g.querySelectorAll('.pk-b:not([hidden])').length / 6);
  if (!rows) return;
  w.style.setProperty('--bh', '0px');
  const top = w.getBoundingClientRect().top - d.getBoundingClientRect().top + d.scrollTop;
  const fixed = top + w.offsetHeight + parseFloat(getComputedStyle($('pkBody')).paddingBottom || 0);
  const bh = Math.max(34, Math.min(64, Math.floor((d.clientHeight - fixed) / rows)));
  w.style.setProperty('--bh', bh + 'px');
}
function pkGoText(text) {                               /* un pasaje escrito en el buscador de los libros */
  if (pk.pick && pk.pick.fill) { pkFillUse(text); return; }
  if (pk.pick) { let v = -1; try { const p = parsePassages(text); if (p.blocks.length) v = p.blocks[0].v0; } catch (_) { v = -1; } if (v < 0) return; const go = pk.pick.go; pkClose(); addRecent(refText(v, 0)); go(v); return; }
  pkGo(text);
}
function pkChapters(b) {                                /* los capítulos del libro */
  pk.view = 'capitulos'; pk.open = b; pkHeadSet(BOOKS[b][0], pk.direct ? 'Cerrar' : 'Volver a los libros');
  { const t = $('pkTitle'); t.classList.add('pk-tl'); t.setAttribute('role', 'button'); t.title = 'Ver los libros'; }   /* tocar el libro: la lista de libros (← sigue volviendo) */
  const body = $('pkBody'), grid = el('div', 'pk-grid'), c0 = bookFirst[b], v0 = pkCurV(), curC = v0 >= 0 ? verseChap[v0] : -1;
  grid.setAttribute('role', 'group'); grid.setAttribute('aria-label', 'Capítulos de ' + BOOKS[b][0]);
  for (let i = 0; i < BOOKS[b][4]; i++) {
    const n = el('button', 'pk-n' + (c0 + i === curC ? ' cur' : ''), String(i + 1));
    n.type = 'button'; n.dataset.c = String(c0 + i); n.setAttribute('aria-label', chapterName(c0 + i));
    grid.append(n);
  }
  body.textContent = ''; body.append(el('h3', 'pk-sub', 'Capítulos'), grid);
  $('pkDlg').scrollTop = 0;
}
function pkVerses(c) {                                  /* los versículos del capítulo */
  if (pk.pick && pk.pick.fill) { pkFillVerses(c); return; }
  pk.view = 'versiculos'; pk.c = c; pk.sel = []; pk.multi = false; pk.lp = false; pkHeadSet('Seleccionar versículo', 'Volver a los libros');
  const body = $('pkBody'), grid = el('div', 'pk-grid pk-fill');
  grid.setAttribute('role', 'group'); grid.setAttribute('aria-label', 'Versículos de ' + chapterName(c));
  const v0 = pk.pick ? pk.pick.v : -1;                  /* al elegir para Memorizar, el de ahora marcado */
  for (let i = 0; i < chapVerses[c]; i++) {
    const n = el('button', 'pk-n' + (chapStart[c] + i === v0 ? ' cur' : ''), String(i + 1)); n.type = 'button'; n.dataset.v = String(chapStart[c] + i);
    n.setAttribute('aria-label', refText(chapStart[c] + i, 0)); grid.append(n);
  }
  body.textContent = '';
  const h = el('h3', 'pk-sub', chapterName(c));
  if (pk.pick) body.append(h, grid);                    /* (para Memorizar, un versículo) */
  else {
    const top = el('div', 'pk-subr'), all = el('button', 'pk-all', 'Todo el capítulo');
    all.type = 'button'; all.dataset.all = String(c);
    const hint = el('p', 'pk-hint'); hint.id = 'pkFCur'; hint.setAttribute('aria-live', 'polite');
    top.append(h, all); body.append(top, hint, grid); pkMultiPaint();
  }
  $('pkDlg').scrollTop = 0;
}
function pkFillVerses(c) {                              /* para un cuadro: un toque lo usa; para varios, pulsación larga en el primero y toque en el último */
  pk.view = 'versiculos'; pk.c = c; pk.sel = []; pk.multi = false; pk.lp = false; pkHeadSet('Seleccionar versículo', 'Volver a los libros');
  const body = $('pkBody'), grid = el('div', 'pk-grid pk-fill'), top = el('div', 'pk-subr');
  grid.setAttribute('role', 'group'); grid.setAttribute('aria-label', 'Versículos de ' + chapterName(c));
  for (let i = 0; i < chapVerses[c]; i++) {
    const n = el('button', 'pk-n', String(i + 1)); n.type = 'button'; n.dataset.v = String(chapStart[c] + i);
    n.setAttribute('aria-label', refText(chapStart[c] + i, 0)); grid.append(n);
  }
  top.append(el('h3', 'pk-sub', chapterName(c)));
  if (pk.pick.chap) { const all = el('button', 'pk-all', 'Todo el capítulo'); all.type = 'button'; all.dataset.all = String(c); top.append(all); }
  const hint = el('p', 'pk-hint'); hint.id = 'pkFCur'; hint.setAttribute('aria-live', 'polite');
  body.textContent = ''; body.append(top, hint, grid); pkMultiPaint();
  $('pkDlg').scrollTop = 0;
}
/* varios versículos: pulsación larga en uno empieza a elegir (no importa que no sean seguidos); toque = agregar o quitar;
   pulsación larga en otro = todos los de en medio. «Ver (N)» / «Usar (N)» aparece con 2 o más. */
function pkMultiTap(v, long) {
  const k = pk.sel.indexOf(v);
  if (long && pk.multi && pk.sel.length) {
    const a = pk.sel[pk.sel.length - 1], lo = Math.min(a, v), hi = Math.max(a, v);
    for (let x = lo; x <= hi; x++) if (pk.sel.indexOf(x) < 0) pk.sel.push(x);
  } else if (k >= 0) pk.sel.splice(k, 1);
  else pk.sel.push(v);
  pk.multi = pk.sel.length > 0;
  pkMultiPaint();
}
function pkMultiGroups() {
  const l = [...new Set(pk.sel)].sort((a, b) => a - b), out = [];
  for (const v of l) { const g = out[out.length - 1]; if (g && v === g.hi + 1) g.hi = v; else out.push({ lo: v, hi: v }); }
  return out;
}
function pkMultiPaint(warn) {
  for (const n of $('pkBody').querySelectorAll('.pk-n[data-v]')) n.classList.toggle('sel', pk.sel.indexOf(+n.dataset.v) >= 0);
  const cur = $('pkFCur'), max = pk.pick && pk.pick.max || 0, can = pkMultiOK(), nsel = pk.sel.length;
  if (cur) {
    cur.classList.toggle('on', pk.multi);
    cur.hidden = !can && !warn;
    cur.textContent = warn || (pk.multi ? plural(nsel, 'versículo elegido', 'versículos elegidos') + ': toca para agregar o quitar.'
      : 'Toca un versículo.' + (max ? ' Pueden ser hasta ' + max + ' seguidos.' : '') + (pk.pick && pk.pick.one ? ' Para varios seguidos, mantén presionado el primero y luego el último.' : ' Para varios, mantén presionado uno.'));
  }
  let b = $('pkMulti');
  if (nsel < 2) { if (b) b.remove(); return; }
  if (!b) { b = el('button', 'btn pk-multi'); b.type = 'button'; b.id = 'pkMulti'; $('pkBody').append(b); }
  b.textContent = (pk.pick && pk.pick.fill ? 'Usar' : 'Ver') + ' (' + nsel + ')';
}
function pkMultiUse() {
  const g = pkMultiGroups(), max = pk.pick && pk.pick.max || 0;
  if (pk.pick && pk.pick.one && g.length > 1) { pkMultiPaint('Aquí va una sola cita: elige versículos seguidos.'); return; }
  if (max && g.some((x) => x.hi - x.lo >= max)) { pkMultiPaint('Cada grupo de seguidos puede tener hasta ' + max + ' versículos.'); return; }
  const t = g.map((x) => refText(x.lo, x.hi - x.lo)).join('; ');
  if (pk.pick && pk.pick.fill) pkFillUse(t); else pkGo(t, null);
}
function pkFillUse(t) { const go = pk.pick.go; pkClose(); if (pkIsPas(t)) addRecent(t); go(t); }
/* dentro del cuadro, a la derecha: la × (borra el texto, solo si hay) y, a su derecha, la ✓ (agrega o cambia; envía el formulario) */
function bkSearch(inp, label) {
  const box = inp.parentNode, x = el('button', 'bkx'), go = el('button', 'bkgo');
  x.type = 'button'; x.title = 'Borrar el texto'; x.setAttribute('aria-label', 'Borrar el texto'); x.innerHTML = XI_SVG; x.hidden = !inp.value;
  go.type = 'submit'; go.title = label || 'Agregar'; go.setAttribute('aria-label', label || 'Agregar');
  go.innerHTML = OK_SVG;
  box.append(x, go); inp.classList.add('has-go2');
  inp.addEventListener('input', () => { x.hidden = !inp.value; });
  x.addEventListener('click', () => { inp.value = ''; x.hidden = true; inp.dispatchEvent(new Event('input', { bubbles: true })); try { inp.focus(); } catch (_) { /* sin foco */ } });
}
/* el libro abierto dentro de un cuadro donde se escribe una cita: o: { max (versículos), chap (se puede «Todo el capítulo»),
   words (el cuadro también busca palabras), keep (solo escribir la cita, sin enviar: las filas de un grupo) }.
   Lo elegido se escribe y se envía el formulario del cuadro, como al tocar su ✓ o su lupa. */
function bkField(inp, o) {
  const box = el('span', 'bkbox'), b = el('button', 'bkin');
  b.type = 'button'; b.title = 'Elegir libro, capítulo y versículo'; b.setAttribute('aria-label', b.title); b.innerHTML = BOOK_SVG;
  if (inp.parentNode) inp.parentNode.insertBefore(box, inp);
  box.append(b, inp);
  b.addEventListener('click', () => {
    let v = -1;                                         /* si ya tiene una cita, se abre en su libro */
    try { const p = parsePassages(inp.value); if (p.blocks.length) v = p.blocks[0].v0; } catch (_) { v = -1; }
    pkOpen(v >= 0 ? 'cap' : null, { fill: true, v, one: !!(o && o.one), max: (o && o.max) || 0, chap: !!(o && o.chap), words: !!(o && o.words), go: (t) => {
      inp.value = t; inp.dispatchEvent(new Event('input', { bubbles: true }));
      const f = inp.form, sb = box.querySelector('.bkgo');
      if (f && !(o && o.keep)) { try { if (sb) f.requestSubmit(sb); else f.requestSubmit(); } catch (_) { f.dispatchEvent(new Event('submit', { cancelable: true, bubbles: true })); } return; }
      if (matchMedia('(pointer: fine)').matches) { try { inp.focus(); inp.setSelectionRange(t.length, t.length); } catch (_) { /* sin foco */ } }
    } });
  });
  return box;
}
const pkIsPas = (t) => { try { const p = parsePassages(t); return p.blocks.length > 0 && !p.error; } catch (_) { return false; } };
function pkRecent() {
  pk.view = 'recientes'; pkHeadSet('Recientes', 'Volver a los libros');
  const body = $('pkBody'), list = recentList().filter((t) => !pk.pick || pkIsPas(t) || (pk.pick.fill && pk.pick.words && !wordQuery(t)));   /* para un cuadro, solo citas (salvo donde también se buscan palabras) */
  body.textContent = '';
  if (!list.length) { body.append(el('p', 'pk-empty', 'Todavía no hay búsquedas recientes.')); return; }
  const ul = el('ul', 'pk-list');
  for (const t of list) { const li = el('li'), b = el('button', 'pk-rc', t); b.type = 'button'; b.dataset.t = t; li.append(b); ul.append(li); }
  body.append(ul); $('pkDlg').scrollTop = 0;
}
function pkGo(text, v) {                                /* abrir lo elegido (y, con un versículo en Lectura, ir a él) */
  pkClose();
  $('jump').value = text; syncClear();
  if (!runPassages(text, { clearNav: true })) return;
  addRecent(pas.text); $('jump').blur(); qClose();
  if (v == null || !rd.on) { scrollToResults(); return; }
  let n = 0;
  const seek = () => {
    const sp = [...$('listBody').querySelectorAll('.rd-v[data-v]')].find((t) => +t.dataset.v <= v && v <= +t.dataset.e);
    if (!sp) { if (++n < 240) requestAnimationFrame(seek); return; }
    window.scrollTo(0, Math.max(0, sp.getBoundingClientRect().top + window.scrollY - RUNH - 8));
    sp.classList.add('flash'); setTimeout(() => sp.classList.remove('flash'), 1900);
  };
  requestAnimationFrame(seek);
}
function pkChapGo(c) { pkVerses(c); }                   /* después del capítulo, el versículo */
function pkChapAll(c) { const b = chapBook[c], t = BOOKS[b][4] === 1 ? BOOKS[b][0] : chapterName(c); if (pk.pick && pk.pick.fill) pkFillUse(t); else pkGo(t); }   /* «Todo el capítulo» */
function pkVerseGo(v) {                          /* en Lectura, el capítulo con ese versículo; en Estudio, el versículo */
  if (pk.lp) { pk.lp = false; return; }                 /* (el toque que sigue a una pulsación larga ya se atendió) */
  if (pk.multi) { pkMultiTap(v, false); return; }
  if (pk.pick && pk.pick.fill) { pkFillUse(refText(v, 0)); return; }  /* (para un cuadro: se usa) */
  if (pk.pick) { const go = pk.pick.go; pkClose(); addRecent(refText(v, 0)); go(v); return; }   /* (o el que se va a memorizar) */
  const c = verseChap[v], b = chapBook[c];
  pkGo(refText(v, 0));                                 /* (en Lectura, el capítulo entero con ese versículo marcado) */
}
function pkMenu(open) {
  const m = $('pkMenu'), btn = $('pkMenuBtn');
  if (m.hidden === !open) return;
  m.hidden = !open; btn.setAttribute('aria-expanded', String(open));
  if (!open) return;
  const cfg = pkCfg(), ic = (k) => '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + k + '</svg>';
  m.textContent = '';
  const group = (title, svg, val, opts, key) => {
    const h = el('div', 'pk-mh'); h.setAttribute('role', 'presentation'); h.innerHTML = ic(svg);
    const tx = el('span', null, title); tx.append(el('small', null, opts.find(([v]) => v === val)[1])); h.append(tx); m.append(h);
    for (const [v, lab] of opts) {
      const b = el('button', 'pk-opt'); b.type = 'button'; b.setAttribute('role', 'menuitemradio'); b.setAttribute('aria-checked', String(v === val));
      b.dataset.pk = key; b.dataset.val = String(v);
      const chk = chkEl('mn-chk'); chk.setAttribute('aria-hidden', 'true'); b.append(chk, el('span', null, lab)); m.append(b);
    }
  };
  group('Orden del libro', '<rect x="3.5" y="5" width="17" height="14" rx="2.5"/><path d="M9 9.5v5.5M7 13l2 2 2-2M15 15V9.5M13 11.5l2-2 2 2"/>', cfg.orden, [['tradicional', 'Tradicional'], ['alfabetico', 'Alfabético']], 'orden');
  group('Libros', '<rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><path d="M3.5 9.5h17M3.5 14.5h17M9.5 4.5v15M15 4.5v15"/>', cfg.vista, [['tabla', 'Ver como tabla'], ['lista', 'Ver como lista']], 'vista');
  const f = m.querySelector('[aria-checked="true"]'); try { if (f) f.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
}
function pkUp() {                                        /* atrás: versículos → capítulos → libros → cerrar */
  if (pk.view === 'libros') pkClose();
  else if (pk.view === 'versiculos') pkChapters(chapBook[pk.c]);
  else if (pk.view === 'capitulos' && pk.direct) pkClose();   /* abierto desde el número del capítulo: ← vuelve a Lectura */
  else pkBooks(-1, pk.view === 'capitulos' ? pk.open : -1);
}
function wirePk() {
  const d = $('pkDlg');
  $('lsTitle').addEventListener('click', () => { if (pkHas()) pkOpen('cap'); });   /* el título del pasaje: los libros, con el suyo abierto */
  $('pkBack').addEventListener('click', pkUp);
  $('pkTitle').addEventListener('click', () => { if (pk.view === 'capitulos') { pk.direct = false; pkBooks(-1, pk.open); } });
  window.addEventListener('resize', () => { if (d.open && pk.view === 'libros') requestAnimationFrame(pkFitBooks); });
  d.addEventListener('cancel', (e) => {                 /* Esc o «atrás»: primero el menú, luego volver a los libros */
    if (!$('pkMenu').hidden) { e.preventDefault(); pkMenu(false); return; }
    if (pk.view !== 'libros') { e.preventDefault(); pkUp(); }
  });
  d.addEventListener('close', () => { pkMenu(false); pk.pick = null; });
  d.addEventListener('click', (e) => { if (e.target === d) pkClose(); });       /* clic en el fondo */
  $('pkBody').addEventListener('click', (e) => {
    const t = e.target.closest && e.target.closest('button'); if (!t) return;
    if (t.classList.contains('pk-b')) { pk.direct = false; pkChapters(+t.dataset.b); }
    else if (t.id === 'pkGoGo') return;
    else if (t.id === 'pkMulti') pkMultiUse();
    else if (t.dataset.all != null) pkChapAll(+t.dataset.all);
    else if (t.dataset.c != null) pkChapGo(+t.dataset.c);
    else if (t.dataset.v != null) pkVerseGo(+t.dataset.v);
    else if (t.dataset.t != null) { if (pk.pick) pkGoText(t.dataset.t); else pkGo(t.dataset.t); }
  });
  {                                                       /* pulsación larga en un versículo (para un cuadro): empieza un rango */
    let lt = 0;
    const lpStop = () => { clearTimeout(lt); lt = 0; };
    $('pkBody').addEventListener('pointerdown', (e) => {
      const n = e.target.closest && e.target.closest('.pk-n[data-v]'); pk.lp = false; lpStop();
      if (!n || !pkMultiOK() || e.button > 0) return;
      lt = setTimeout(() => { lt = 0; pk.lp = true; pkMultiTap(+n.dataset.v, true); try { navigator.vibrate && navigator.vibrate(12); } catch (_) { /* sin vibración */ } }, 450);
    });
    for (const ev of ['pointerup', 'pointercancel', 'pointerleave']) $('pkBody').addEventListener(ev, lpStop);
    $('pkBody').addEventListener('contextmenu', (e) => { if (pkMultiOK() && e.target.closest && e.target.closest('.pk-n')) e.preventDefault(); });
  }
  $('pkMenuBtn').addEventListener('click', () => pkMenu($('pkMenu').hidden));
  $('pkRc').addEventListener('click', () => { pkMenu(false); pkRecent(); });
  $('pkMenu').addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('button[data-pk]'); if (!b) return;
    const k = b.dataset.pk;
    pkMenu(false);
    pkCfgSet(k, b.dataset.val);
    if (pk.view === 'libros') pkBooks(-1, -1);
  });
  ttsMenuKeys($('pkMenu'), () => pkMenu(false), $('pkMenuBtn'));
  MENUS.push(['pkMenu', () => pkMenu(false)]);         /* tocar fuera lo cierra (y ese toque no hace nada más) */
}

/* ---------- continuar donde te quedaste ----------
   Se guardan en el dispositivo el último pasaje que se vio (no las búsquedas de palabras) y el versículo donde vas (el de la
   barra de arriba); al abrir la app sin un enlace, se reabre ahí, en Lectura. */
const LAST_KEY = 'conexiones-biblia-ultimo';
let lastT = 0, resuming = false;
function lastSave() {
  clearTimeout(lastT); lastT = 0;
  if (!ready || resuming || !pas.text || $('resCard').hidden) return;
  const cur = $('rdRun').hidden ? null : rdRunCur(), only = pas.search == null && !pas.word;
  if (!only) return;                                    /* una búsqueda de palabras no es un pasaje */
  let v = -1;
  if (cur) { const a = cur.classList.contains('sr-row') ? cur.querySelector('a.lv-go[data-v]') : cur; if (a && a.dataset.v != null) v = +a.dataset.v; }
  const l = v >= 0 && only && rd.runKey ? rd.runKey : pas.label || pas.text;   /* «Ester 9:12»; en una búsqueda, la búsqueda */
  try { localStorage.setItem(LAST_KEY, JSON.stringify({ t: pas.text, v, l })); } catch (_) { /* sin memoria */ }
}
function lastQ() { if (!lastT) lastT = setTimeout(lastSave, 700); }
/* al abrir la app sin un enlace: en Lectura, el último pasaje que se usó, en su lugar (la primera vez, Juan 1) */
function startLast() {
  let x = null;
  try { x = JSON.parse(localStorage.getItem(LAST_KEY) || 'null'); } catch (_) { x = null; }
  if (!rd.on) setMode(true, true);
  if (x && typeof x.t === 'string' && x.t) resumeGo(x);
  else runPassages('Juan 1', { clearNav: true });
}
function resumeGo(x) {
  resuming = true;
  if (!runPassages(x.t, { clearNav: true })) { resuming = false; return; }
  const go = () => {                                    /* (al abrir sola, no cuenta como búsqueda reciente) */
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
  hintBibSoon();
  ls.waitRefs = 0;
  if (pas.text) lastQ();
  pkSync();
  stBarSync();                                          /* la barra del estudio, si el pasaje es uno de sus pasajes */
  Promise.resolve().then(mkPaintAll);                   /* los marcadores, ya con la lista dibujada */
  hideVtip(); setMenu(false); pressCancel(); ttsKick(); rdSheetClose();
  if (rd.on) { renderLectura(); return; }
  if (pas.word) { renderWord(); return; }
  if (pas.search != null) { renderSearch(); return; }
  $('lsMenuBtn').hidden = false;
  const has = pas.blocks.length > 0;
  $('resCard').hidden = !has; document.body.classList.toggle('has-res', has);
  const c = state.sel, minV = minVotes(), vtxt = minV === 1 ? '1 voto' : minV + ' votos';
  $('lsFallback').hidden = true; $('lsMsg').textContent = '';
  const body = $('listBody'), title = $('lsTitle'), sb = $('lsBook');
  body.textContent = '';
  syncBack();
  if (!has) {
    ls.cur = null; title.textContent = 'Pasajes a estudiar'; title.classList.remove('long'); $('chNav').hidden = true;
    $('lsSub').textContent = 'Escribe arriba uno o varios pasajes, por ejemplo «Juan 3», o palabras que recuerdes de un versículo.';
    sb.textContent = ''; sb.append(new Option('Toda la Biblia', 'all')); sb.value = 'all';
    kindCounts = [0, 0, 0, 0]; updateLegendCounts();
    syncFlt(); syncCopy(); syncViewItem(); return;
  }
  if (refsState !== 'ready') { lsWaitRefs(false); return; }
  const raw = pasItems(pas.blocks), tipOn = tipState === 'ready';
  const all = tipOn ? raw.filter((it) => state.kinds[it.k || 0]) : raw;
  const perBook = new Uint32Array(NB);
  for (const it of all) perBook[chapBook[it.oc]]++;
  fillBookSelect(sb, perBook, all.length);
  const bf = ls.book === 'all' ? null : bookFilter(ls.book);
  kindCounts = [0, 0, 0, 0];                            /* con el libro elegido, para que coincidan con la lista */
  for (const it of raw) if (!bf || bf(chapBook[it.oc])) kindCounts[it.k || 0]++;
  updateLegendCounts();
  const items = bf ? all.filter((it) => bf(chapBook[it.oc])) : all;
  const groups = new Map();
  for (const it of items) { const g = groups.get(it.g); if (g) g.push(it); else groups.set(it.g, [it]); }
  const cmp = sortCmp();
  for (const g of groups.values()) g.sort(cmp);
  let view = effView(); const single = pas.blocks.length === 1 && pas.blocks[0].v0 === pas.blocks[0].v1;
  const ch0 = verseChap[pas.blocks[0].v0], cpt = view === 'chips' && (stView === 'tab' || pas.blocks.every((b) => verseChap[b.v0] === ch0 && verseChap[b.v1] === ch0));
  if (cpt) view = 'txt';                               /* compacta en un capítulo: con el formato de todo a la vista (y sus fichas) */
  const cur = { mode: 'pasajes', view, cmp: cpt, c, groups, items, blocks: pas.blocks, step: single ? 'verse' : 'chap' };
  ls.cur = cur;
  const inBook = ls.book !== 'all' ? ' en ' + bookLabel(ls.book, true) : '';
  const coTxt = kindsFilterText() ? ' · ' + kindsFilterText() : '';
  const label = pas.blocks.map((b) => b.label).join(' · ');
  title.textContent = label; title.classList.toggle('long', label.length > 32);
  let nv = 0; for (const b of pas.blocks) nv += b.v1 - b.v0 + 1;
  $('lsSub').textContent = plural(items.length, 'referencia', 'referencias') + ' con ' + vtxt + ' o más' + inBook + coTxt + ' · ' + plural(nv, 'versículo', 'versículos');
  if (activeFilters()) { const q = el('button', 'linkbtn', 'Quitar filtros'); q.type = 'button'; q.addEventListener('click', resetFilters); $('lsSub').append(' · ', q); }
  /* flechas: solo si todo lo consultado está en un mismo capítulo; con un solo versículo, van de versículo en versículo */
  const one = pas.blocks.every((b) => verseChap[b.v0] === c && verseChap[b.v1] === c);
  $('chNav').hidden = !one;
  if (single) { const v = pas.blocks[0].v0; $('prev').disabled = v <= 0; $('next').disabled = v >= TOTAL - 1; }
  else { $('prev').disabled = c <= 0; $('next').disabled = c >= NCH - 1; }
  for (const [id, w] of [['prev', 'anterior'], ['next', 'siguiente']]) {
    const t = (single ? 'Versículo ' : 'Capítulo ') + w;
    $(id).setAttribute('aria-label', t); $(id).title = t;
  }
  sr.textContent = label + ': ' + plural(items.length, 'referencia', 'referencias') + '.';
  const frag = document.createDocumentFragment();
  if (view === 'txt') {
    for (const b of pas.blocks) for (let v = b.v0; v <= b.v1; v++) frag.append(txtGroup(v, groups.get(v) || [], v === b.v0 || verseChap[v] !== verseChap[v - 1], cpt));   /* la cita completa al empezar cada pasaje o capítulo */
  } else {
    for (const b of pas.blocks) {
      const sec = el('section', 'ps-blk'), wide = verseChap[b.v0] !== verseChap[b.v1];
      let n = 0; for (let v = b.v0; v <= b.v1; v++) n += (groups.get(v) || []).length;
      if (pas.blocks.length > 1) { const hd = el('h4', 'ps-h', b.label); hd.append(el('small', null, plural(n, 'referencia', 'referencias'))); sec.append(hd); }
      for (let v = b.v0; v <= b.v1; v++) sec.append(chipsGroup(v, groups.get(v) || [], wide ? chapNum[verseChap[v]] + ':' + verseNo(v) : String(verseNo(v)), wide));
      frag.append(sec);
    }
  }
  body.append(frag);
  syncFlt(); syncViewItem(); syncMenuItems();
  if (vstate === 'error') vprom = null;                 /* reintenta la descarga del texto al volver a dibujar */
  const p = loadVerseText();
  const done = () => {
    if (ls.cur !== cur) return;
    if (vstate === 'ready') { fillOwnAll(); if (view === 'txt') fillRows(body); }   /* sin texto (error de red) la lista funciona igual */
    else body.querySelectorAll('.lv-txt.wait').forEach((t) => { t.textContent = 'No se pudo cargar el texto.'; });
    syncCopy();
    $('lsMsg').textContent = [vstate === 'error' ? 'No se pudo cargar el texto de los versículos; los enlaces siguen funcionando.' : '',
      capState === 'error' ? 'No se pudieron cargar las conexiones dentro de un mismo capítulo; se muestran las demás.' : '',
      tipState === 'error' ? 'No se pudieron cargar las etiquetas de cita, paralelo y eco; la lista funciona sin ellas.' : ''].filter(Boolean).join(' ');
  };
  if (vstate === 'ready') done(); else p.then(done);
  syncCopy();
}

/* Estudio antes de que lleguen las conexiones: el pasaje arriba y «Cargando las conexiones…»; al llegar, la lista.
   failed: no llegaron (con «Reintentar») */
let lsWaitGen = 0;
function lsWaitRefs(failed) {
  const label = pas.blocks.map((b) => b.label).join(' · '), title = $('lsTitle'), sub = $('lsSub'), c = state.sel, bl = pas.blocks;
  const gen = ++lsWaitGen;
  ls.waitRefs = gen;
  const single = bl.length === 1 && bl[0].v0 === bl[0].v1, one = bl.every((b) => verseChap[b.v0] === c && verseChap[b.v1] === c);
  ls.cur = { mode: 'pasajes', view: effView(), c, groups: new Map(), items: [], blocks: bl, step: single ? 'verse' : 'chap' };
  title.textContent = label; title.classList.toggle('long', label.length > 32);
  $('chNav').hidden = !one;
  if (single) { const v = bl[0].v0; $('prev').disabled = v <= 0; $('next').disabled = v >= TOTAL - 1; }
  else { $('prev').disabled = c <= 0; $('next').disabled = c >= NCH - 1; }
  $('listBody').textContent = '';
  if (failed) {
    sub.textContent = 'No se pudieron cargar las conexiones. Revisa la conexión. ';
    const b = el('button', 'linkbtn', 'Reintentar'); b.type = 'button';
    b.addEventListener('click', () => { if (ls.waitRefs === gen) lsWaitRefs(false); });
    sub.append(b);
  } else {
    sub.textContent = 'Cargando las conexiones…';
    waitFirst(loadRefs(true)).then(() => { if (ls.waitRefs === gen && !rd.on) renderLista(); }, () => { if (ls.waitRefs === gen && !rd.on) lsWaitRefs(true); });
  }
  sr.textContent = label + (failed ? ': no se pudieron cargar las conexiones.' : ': cargando las conexiones.');
  syncFlt(); syncCopy(); syncViewItem(); syncMenuItems();
}

