"""v35: contadores de «Relación» con el libro elegido; «Quitar filtros»; ver el capítulo completo; búsquedas recientes;
consejos al abrir una versión nueva; compartir por WhatsApp; avanzar en el historial."""
SRC, OUT = '../index.v34_published.html', '../build/index.html'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90]); s = s.replace(old, new)

# ================= marcado =================
rep('''          <button class="jclear" type="button" id="jumpClear" aria-label="Borrar el texto del buscador" title="Borrar" hidden>×</button>''',
    '''          <button class="jclear" type="button" id="jumpClear" aria-label="Borrar el texto del buscador" title="Borrar" hidden>×</button>
          <div class="recent" id="recent" role="group" aria-label="Búsquedas recientes" hidden></div>''')
rep('''      <div class="field flt-book"><label for="lsBook">Libros</label><select id="lsBook"></select></div>''',
    '''      <div class="field flt-book"><label for="lsBook">Libros</label><select id="lsBook"></select></div>
      <div class="flt-foot" id="fltFoot" hidden><button class="btn" type="button" id="fltReset">Quitar filtros</button></div>''')
rep('''          <button class="ls-back" type="button" id="lsBack" hidden></button>''',
    '''          <div class="ls-hist"><button class="ls-back" type="button" id="lsBack" hidden></button><button class="ls-back ls-fwd" type="button" id="lsFwd" hidden></button></div>''')
rep('''                  <button type="button" role="menuitem" id="lsClose">''',
    '''                  <button type="button" role="menuitem" id="lsChap" hidden><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 5.5C6.5 4.5 9.5 4.6 12 6.2c2.5-1.6 5.5-1.7 8-.7V19c-2.5-1-5.5-.9-8 .7-2.5-1.6-5.5-1.7-8-.7z"/><path d="M12 6.2v13.5"/></svg><span>Ver el capítulo completo</span></button>
                  <button type="button" role="menuitem" id="lsShare"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M20.5 11.6a8.4 8.4 0 0 1-12.3 7.4l-4.7 1.5 1.5-4.6a8.4 8.4 0 1 1 15.5-4.3z"/></svg><span>Compartir por WhatsApp</span></button>
                  <button type="button" role="menuitem" id="lsClose">''')
rep('''    <section class="card" id="resCard" aria-labelledby="lsTitle" hidden>''',
    '''    <section class="card news" id="news" aria-labelledby="newsTitle" hidden>
      <div class="news-head">
        <h2 id="newsTitle">Versión nueva</h2>
        <button class="news-x" type="button" id="newsX" aria-label="Cerrar">×</button>
      </div>
      <p class="news-date" id="newsDate"></p>
      <ol class="news-tips" id="newsTips"></ol>
      <button class="btn" type="button" id="newsOk">Entendido</button>
    </section>
    <section class="card" id="resCard" aria-labelledby="lsTitle" hidden>''')

# ================= estilos =================
rep('''.ls-back[hidden] { display: none; }''', '''.ls-back[hidden] { display: none; }
/* historial: «← lo anterior» a la izquierda y, después de volver, «lo siguiente →» a la derecha */
.ls-hist { display: flex; align-items: center; gap: 8px; }
.ls-hist > .ls-back { flex: 0 1 auto; min-width: 0; }
.ls-hist.two > .ls-back { max-width: calc(50% - 4px); }
.ls-fwd { margin: -4px -6px 6px auto; padding: 0 6px 0 8px; text-align: right; }
/* «Quitar filtros», en el panel y junto a la descripción de la lista */
.flt-foot { padding: 10px 0 2px; }
.ls-head p .linkbtn { white-space: nowrap; }
/* búsquedas recientes, bajo el cuadro vacío */
.recent { position: absolute; top: calc(100% + 6px); left: 0; right: 0; z-index: 40; padding: 4px 6px 6px; border: 1px solid var(--border); border-radius: 10px; background: var(--surface); box-shadow: 0 10px 28px rgba(0, 0, 0, 0.18); }
.recent[hidden] { display: none; }
.rc-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 4px 6px 4px 8px; font-size: 12px; color: var(--ink-2); }
.rc-head .linkbtn { font-size: 12px; }
.rc-item { display: flex; align-items: center; }
.rc-go { flex: 1 1 auto; min-width: 0; height: 40px; padding: 0 8px; border: 0; border-radius: 6px; background: none; color: var(--ink); font: inherit; font-size: 14.5px; text-align: left; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; cursor: pointer; }
.rc-x { flex: none; display: grid; place-items: center; width: 36px; height: 36px; padding: 0; border: 0; border-radius: 50%; background: none; color: var(--ink-2); font-size: 18px; line-height: 1; cursor: pointer; }
.rc-go:hover, .rc-go:focus-visible, .rc-x:hover, .rc-x:focus-visible { background: var(--grid); color: var(--ink); outline: none; }
/* tres consejos la primera vez que se abre una versión nueva */
.news { padding: 14px 16px 16px; }
.news[hidden] { display: none; }
.news-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; }
.news h2 { margin: 0; font: 600 20px/1.2 var(--font-display); }
.news-x { flex: none; display: grid; place-items: center; width: 32px; height: 32px; margin: -4px -6px 0 0; padding: 0; border: 0; border-radius: 50%; background: none; color: var(--ink-2); font-size: 20px; line-height: 1; cursor: pointer; }
.news-x:hover, .news-x:focus-visible { background: var(--grid); color: var(--ink); }
.news-date { margin: 2px 0 10px; color: var(--ink-2); font-size: 12.5px; }
.news-tips { margin: 0 0 14px; padding-left: 20px; font-size: 14px; line-height: 1.45; max-width: 70ch; }
.news-tips li + li { margin-top: 6px; }
/* el menú ⋮ no se sale de la pantalla con nombres de libro largos */
.menu-pop { max-width: calc(100vw - 32px); }
.menu-pop button span { min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
/* al abrir el capítulo, el versículo de donde se vino se marca un momento */
@keyframes ls-flash { from { background: rgba(250, 190, 40, 0.32); } to { background: var(--surface); } }
.ls-grp.flash > .lv-head, .ls-grp.flash > .ls-sum { animation: ls-flash 1.8s ease-out; }''')

# ================= historial: atrás y adelante =================
rep("const nav = { stack: [] };                             /* pasajes de los que se vino con «ir», para «Volver» */",
    "const nav = { stack: [], fwd: [] };                    /* stack: de dónde se vino, para «←»; fwd: lo que se dejó al volver, para «→» */")
rep('''function syncBack() {
  const b = $('lsBack'), top = nav.stack[nav.stack.length - 1];
  b.hidden = !top || (!pas.blocks.length && pas.search == null);
  if (top) { b.textContent = '← ' + top.text; b.title = 'Volver a ' + top.text; b.setAttribute('aria-label', 'Volver a ' + top.text); }
}''', '''function syncBack() {
  const b = $('lsBack'), f = $('lsFwd'), top = nav.stack[nav.stack.length - 1], nx = nav.fwd[nav.fwd.length - 1];
  const on = pas.blocks.length > 0 || pas.search != null;
  b.hidden = !top || !on; f.hidden = !nx || !on;
  if (top) { b.textContent = '← ' + top.text; b.title = 'Volver a ' + top.text; b.setAttribute('aria-label', 'Volver a ' + top.text); }
  if (nx) { f.textContent = nx.text + ' →'; f.title = 'Avanzar a ' + nx.text; f.setAttribute('aria-label', 'Avanzar a ' + nx.text); }
  b.parentNode.classList.toggle('two', !b.hidden && !f.hidden);
}''')
rep('''  if (!runPassages(canon, { noHash: true })) { if (had) nav.stack.pop(); syncBack(); return; }
  setHash('#' + pasHash(pas.blocks), true);''', '''  if (!runPassages(canon, { noHash: true })) { if (had) nav.stack.pop(); syncBack(); return; }
  nav.fwd = [];                                         /* un camino nuevo: lo que había adelante ya no sigue */
  setHash('#' + pasHash(pas.blocks), true);''')
rep('''function goBack() {
  const top = nav.stack[nav.stack.length - 1];
  if (!top) return;
  let st = null; try { st = history.state; } catch (_) { /* sin historial */ }
  if (st && st.cdb) {                                   /* la entrada actual la agregó «ir»: atrás vuelve al pasaje anterior */
    history.back();
    setTimeout(() => { if (nav.stack[nav.stack.length - 1] === top) { nav.stack.pop(); restoreFrom(top); } }, 700);
  } else { nav.stack.pop(); restoreFrom(top); }
}''', '''/* volver: lo que se deja queda para «→» */
function backTo(top) {
  nav.fwd.push(navSnap()); if (nav.fwd.length > 60) nav.fwd.shift();
  nav.stack.pop(); restoreFrom(top);
}
function goBack() {
  const top = nav.stack[nav.stack.length - 1];
  if (!top) return;
  let st = null; try { st = history.state; } catch (_) { /* sin historial */ }
  if (st && st.cdb) {                                   /* la entrada actual la agregó «ir»: atrás vuelve al pasaje anterior */
    history.back();
    setTimeout(() => { if (nav.stack[nav.stack.length - 1] === top) backTo(top); }, 700);
  } else backTo(top);
}
/* avanzar a lo que se dejó al volver, en el mismo lugar de la lista */
function goForward() {
  const nx = nav.fwd.pop();
  if (!nx) return;
  nav.stack.push(navSnap()); if (nav.stack.length > 60) nav.stack.shift();
  runPassages(nx.text, { restore: nx, noHash: true });
  setHash(curHash(), true);
  window.scrollTo(0, nx.y);
  requestAnimationFrame(() => window.scrollTo(0, nx.y));
  syncBack();
}''')
rep('''  const top = nav.stack[nav.stack.length - 1];
  if (top && top.text === canon) { nav.stack.pop(); restoreFrom(top); return; }      /* atrás */
  if (pas.text) { nav.stack.push(navSnap()); if (nav.stack.length > 60) nav.stack.shift(); }   /* adelante o enlace cambiado a mano */''',
'''  const top = nav.stack[nav.stack.length - 1], nx = nav.fwd[nav.fwd.length - 1];
  if (top && top.text === canon) { backTo(top); return; }                                /* atrás */
  if (nx && nx.text === canon) {                                                           /* adelante, con el botón del navegador */
    nav.fwd.pop(); nav.stack.push(navSnap()); if (nav.stack.length > 60) nav.stack.shift();
    restoreFrom(nx); return;
  }
  nav.fwd = [];
  if (pas.text) { nav.stack.push(navSnap()); if (nav.stack.length > 60) nav.stack.shift(); }   /* enlace nuevo o cambiado a mano */''')
rep("  if (o.clearNav) nav.stack = [];", "  if (o.clearNav) { nav.stack = []; nav.fwd = []; }", 2)
rep('''function syncHash() {
  const h = pas.search != null ? '#buscar=' + encodeURIComponent(pas.search) : pas.blocks.length ? '#' + pasHash(pas.blocks) : '';''',
'''const curHash = () => (pas.search != null ? '#buscar=' + encodeURIComponent(pas.search) : pas.blocks.length ? '#' + pasHash(pas.blocks) : '');
function syncHash() {
  const h = curHash();''')

# ================= lista: contadores de «Relación», «Quitar filtros» y menú =================
rep('''  const raw = pasItems(pas.blocks), tipOn = tipState === 'ready';
  kindCounts = [0, 0, 0, 0];
  for (const it of raw) kindCounts[it.k || 0]++;
  updateLegendCounts();
  const all = tipOn ? raw.filter((it) => state.kinds[it.k || 0]) : raw;
  const perBook = new Uint32Array(NB);
  for (const it of all) perBook[chapBook[it.oc]]++;
  fillBookSelect(sb, perBook, all.length);
  const bf = ls.book === 'all' ? null : bookFilter(ls.book);
  const items = bf ? all.filter((it) => bf(chapBook[it.oc])) : all;''',
'''  const raw = pasItems(pas.blocks), tipOn = tipState === 'ready';
  const all = tipOn ? raw.filter((it) => state.kinds[it.k || 0]) : raw;
  const perBook = new Uint32Array(NB);
  for (const it of all) perBook[chapBook[it.oc]]++;
  fillBookSelect(sb, perBook, all.length);
  const bf = ls.book === 'all' ? null : bookFilter(ls.book);
  kindCounts = [0, 0, 0, 0];                            /* con el libro elegido, para que coincidan con la lista */
  for (const it of raw) if (!bf || bf(chapBook[it.oc])) kindCounts[it.k || 0]++;
  updateLegendCounts();
  const items = bf ? all.filter((it) => bf(chapBook[it.oc])) : all;''')
rep('''  $('lsSub').textContent = plural(items.length, 'referencia', 'referencias') + ' con ' + vtxt + ' o más' + inBook + coTxt + ' · ' + plural(nv, 'versículo', 'versículos');''',
'''  $('lsSub').textContent = plural(items.length, 'referencia', 'referencias') + ' con ' + vtxt + ' o más' + inBook + coTxt + ' · ' + plural(nv, 'versículo', 'versículos');
  if (activeFilters()) { const q = el('button', 'linkbtn', 'Quitar filtros'); q.type = 'button'; q.addEventListener('click', resetFilters); $('lsSub').append(' · ', q); }''')
rep('''  syncFlt(); syncViewItem();
  if (vstate === 'error') vprom = null;                 /* reintenta la descarga del texto al volver a dibujar */''',
'''  syncFlt(); syncViewItem(); syncMenuItems();
  if (vstate === 'error') vprom = null;                 /* reintenta la descarga del texto al volver a dibujar */''')
rep('''function syncFlt() {
  const n = (state.kinds.every(Boolean) || tipState !== 'ready' ? 0 : 1) + (ls.book !== 'all' ? 1 : 0) + (state.minIdx !== DEFAULTS.minIdx ? 1 : 0);''',
'''const activeFilters = () => (state.kinds.every(Boolean) || tipState !== 'ready' ? 0 : 1) + (ls.book !== 'all' ? 1 : 0) + (state.minIdx !== DEFAULTS.minIdx ? 1 : 0);
/* «Quitar filtros»: votos mínimos, relación y libros como al abrir la página */
function resetFilters() {
  const fromPanel = document.activeElement === $('fltReset');
  state.minIdx = DEFAULTS.minIdx; $('votes').value = String(DEFAULTS.minIdx); renderPlotHead();
  state.kinds.fill(true); ls.book = 'all';
  renderKinds(); renderLista();
  if (fromPanel) $('fltBtn').focus();
  sr.textContent = 'Filtros quitados.';
}
function syncFlt() {
  const n = activeFilters();
  $('fltFoot').hidden = !n;''')

# ================= búsqueda de palabras: menú con «Compartir» y lo que se comparte =================
rep("  ls.cur = null; $('chNav').hidden = true; $('lsMenuBtn').hidden = true;",
    "  ls.cur = null; $('chNav').hidden = true; $('lsMenuBtn').hidden = false; srLast = null;")
rep("  syncBack(); syncFlt(); syncCopy(); syncViewItem();\n  const gen = ++srGen;",
    "  syncBack(); syncFlt(); syncCopy(); syncViewItem(); syncMenuItems();\n  const gen = ++srGen;")
rep("    const r = searchVerses(q), n = r.full.length, m = r.part.length, many = r.len > 1;",
    "    const r = searchVerses(q), n = r.full.length, m = r.part.length, many = r.len > 1;\n"
    "    srLast = { q, total: n || m, some: !n, refs: (n ? r.full : r.part).slice(0, 10).map((it) => refText(it.i, rowAt(it.i).e - it.i)) };")
rep("let vnorm = null, vflat = null, srGen = 0;", "let vnorm = null, vflat = null, srGen = 0, srLast = null;")

# ================= funciones nuevas (antes del menú ⋮) =================
rep('''/* menú ⋮ del título */
function setMenu(open, focusFirst) {''', r'''/* ---------- ver el capítulo completo desde un versículo ----------
   Solo si lo consultado está dentro de un capítulo y no es el capítulo entero. «←» regresa al versículo. */
function wholeChapterOf() {
  const bl = pas.blocks;
  if (pas.search != null || !bl.length) return -1;
  const c = verseChap[bl[0].v0];
  if (!bl.every((b) => verseChap[b.v0] === c && verseChap[b.v1] === c)) return -1;
  if (bl.length === 1 && bl[0].v0 === chapStart[c] && bl[0].v1 === chapStart[c] + chapVerses[c] - 1) return -1;
  return c;
}
const chapterName = (c) => (BOOKS[chapBook[c]][4] === 1 ? BOOKS[chapBook[c]][0] : chapLabel(c));   /* «Judas», no «Judas 1» */
function openWholeChapter() {
  const c = wholeChapterOf();
  if (c < 0) return;
  const v = pas.blocks[0].v0;
  goTo(chapterName(c));
  requestAnimationFrame(() => {                         /* se queda en el versículo de donde se vino, marcado un momento */
    const g = $('listBody').querySelector('.ls-grp[data-v="' + v + '"]');
    if (!g) return;
    window.scrollTo(0, Math.max(0, g.getBoundingClientRect().top + window.scrollY - 8));
    g.classList.add('flash'); setTimeout(() => g.classList.remove('flash'), 1900);
  });
}
/* qué opciones del menú ⋮ aplican: en la búsqueda de palabras, solo «Compartir» */
function syncMenuItems() {
  const words = pas.search != null, c = wholeChapterOf();
  for (const id of ['lsClose', 'lsOpen', 'lsCopy', 'lsView']) $(id).hidden = words;
  if (words) $('lsFull').hidden = true;
  const ch = $('lsChap');
  ch.hidden = c < 0;
  if (c >= 0) ch.querySelector('span').textContent = 'Ver ' + chapterName(c) + ' completo';
}

/* ---------- compartir por WhatsApp: el pasaje, su texto, las conexiones más votadas y el enlace ---------- */
const SITE = 'https://versoconverso.github.io/Conexiones-de-la-Biblia/';
function shareMessage() {
  if (pas.search != null) {
    const s = srLast && srLast.q === pas.search ? srLast : null, out = ['*«' + pas.search + '»*'];
    if (s && s.total) {
      out[0] += ' — ' + plural(s.total, 'versículo', 'versículos') + (s.some ? ' con algunas de esas palabras' : '') + ' en la Reina-Valera 1909:';
      out.push(s.refs.join(' · ') + (s.total > s.refs.length ? ' y ' + fmt(s.total - s.refs.length) + ' más' : ''));
    }
    out.push('', SITE + curHash());
    return out.join('\n');
  }
  const cur = ls.cur;
  if (!cur) return '';
  const out = ['*' + pasLabel(pas.blocks) + '* (RV1909)'];
  let nv = 0; for (const b of pas.blocks) nv += b.v1 - b.v0 + 1;
  if (nv <= 3 && vstate === 'ready') for (const b of pas.blocks) out.push(passageText(b.v0, b.v1 - b.v0));
  const seen = new Set(), refs = [];
  for (const it of cur.items.slice().sort(byVotes)) { const t = refText(it.ov, it.ox); if (!seen.has(t)) { seen.add(t); refs.push(t); } }
  if (refs.length) out.push('', 'Conexiones: ' + refs.slice(0, 10).join(' · ') + (refs.length > 10 ? ' y ' + fmt(refs.length - 10) + ' más' : ''));
  out.push('', SITE + curHash());
  return out.join('\n');
}
async function shareWhatsApp() {
  const msg = shareMessage();
  if (!msg) return;
  let w = null;
  try { w = window.open('https://wa.me/?text=' + encodeURIComponent(msg), '_blank'); } catch (_) { w = null; }
  if (w) { try { w.opener = null; } catch (_) { /* otra ventana */ } return; }
  const ok = await copyText(msg);                       /* sin ventanas nuevas (dentro de un marco, por ejemplo): se copia */
  toast(ok ? 'No se pudo abrir WhatsApp: el mensaje quedó copiado para pegarlo.' : 'No se pudo abrir WhatsApp.');
}

/* ---------- búsquedas recientes: las últimas 8, guardadas en este teléfono ---------- */
const RECENT_KEY = 'conexiones-biblia-recientes', RECENT_MAX = 8;
let recentMem = null;
function recentList() {
  if (!recentMem) {
    let a = [];
    try { a = JSON.parse(localStorage.getItem(RECENT_KEY) || '[]'); } catch (_) { a = []; }
    recentMem = Array.isArray(a) ? a.filter((x) => typeof x === 'string' && x).slice(0, RECENT_MAX) : [];
  }
  return recentMem;
}
function saveRecent(list) {
  recentMem = list.slice(0, RECENT_MAX);
  try { localStorage.setItem(RECENT_KEY, JSON.stringify(recentMem)); } catch (_) { /* sin memoria: valen mientras la página esté abierta */ }
}
const addRecent = (t) => { if (t) saveRecent([t].concat(recentList().filter((x) => x !== t))); };
function renderRecent() {
  const box = $('recent'), list = recentList();
  box.textContent = '';
  const head = el('div', 'rc-head'), clr = el('button', 'linkbtn', 'Borrar todas');
  clr.type = 'button'; clr.dataset.rc = 'all';
  head.append(el('span', null, 'Búsquedas recientes'), clr);
  box.append(head);
  for (const t of list) {
    const row = el('div', 'rc-item'), go = el('button', 'rc-go', t), x = el('button', 'rc-x', '×');
    go.type = 'button'; x.type = 'button'; go.dataset.t = t; x.dataset.t = t; x.dataset.rc = 'del';
    x.title = 'Quitar'; x.setAttribute('aria-label', 'Quitar «' + t + '» de las recientes');
    row.append(go, x); box.append(row);
  }
}
function showRecent(on) {
  const box = $('recent'), want = !!on && ready && !$('jump').value && recentList().length > 0;
  if (want) renderRecent();
  box.hidden = !want;
}
function wireRecent() {
  const jump = $('jump'), box = $('recent');
  jump.addEventListener('focus', () => showRecent(true));
  jump.addEventListener('click', () => showRecent(true));
  jump.addEventListener('blur', () => setTimeout(() => { if (!box.contains(document.activeElement) && document.activeElement !== jump) showRecent(false); }, 120));
  jump.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowDown' && !box.hidden) { e.preventDefault(); const f = box.querySelector('.rc-go'); if (f) f.focus(); }
    else if (e.key === 'Escape' && !box.hidden) showRecent(false);
  });
  box.addEventListener('mousedown', (e) => { if (e.target.closest('button')) e.preventDefault(); });   /* que el cuadro no pierda el cursor */
  box.addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    if (b.dataset.rc === 'all') { saveRecent([]); showRecent(false); jump.focus(); return; }
    if (b.dataset.rc === 'del') { saveRecent(recentList().filter((x) => x !== b.dataset.t)); showRecent(true); jump.focus(); return; }
    showRecent(false);
    if (runPassages(b.dataset.t, { clearNav: true })) { addRecent(pas.text); jump.blur(); }
  });
  box.addEventListener('keydown', (e) => {
    const items = [...box.querySelectorAll('.rc-go')], i = items.indexOf(document.activeElement);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      const j = i + (e.key === 'ArrowDown' ? 1 : -1);
      if (j < 0) jump.focus(); else if (j < items.length) items[j].focus();
    } else if (e.key === 'Escape') { e.preventDefault(); showRecent(false); jump.focus(); }
  });
  box.addEventListener('focusout', () => setTimeout(() => { if (!box.contains(document.activeElement) && document.activeElement !== jump) showRecent(false); }, 120));
  document.addEventListener('click', (e) => {          /* clic fuera las oculta (un botón ya redibujado no cuenta como «fuera») */
    const t = e.target;
    if (!box.hidden && t.isConnected && !(t.closest && t.closest('.jumpbox'))) showRecent(false);
  });
}

/* ---------- versión nueva: tres consejos la primera vez que se abre ----------
   Al publicar una versión con novedades, cambia id (fecha) y, si hace falta, los consejos. */
const NOVEDADES = {
  id: '2026-11-29', fecha: '29 de noviembre de 2026',
  consejos: [
    ['Toca una referencia', ' para estudiarla; mantenla pulsada para copiarla.'],
    ['¿No recuerdas la cita?', ' Escribe palabras del versículo. Al tocar el cuadro vacío verás tus búsquedas recientes.'],
    ['En el menú ⋮', ' puedes compartir por WhatsApp y ver el capítulo completo.']
  ]
};
const SEEN_KEY = 'conexiones-biblia-version';
function showNews() {
  let seen = null;
  try { seen = localStorage.getItem(SEEN_KEY); if (!seen || seen < NOVEDADES.id) localStorage.setItem(SEEN_KEY, NOVEDADES.id); } catch (_) { /* sin memoria: se muestra cada vez */ }
  if (seen && seen >= NOVEDADES.id) return;           /* ya se vio esta versión (o una más nueva) */
  $('newsDate').textContent = NOVEDADES.fecha + ' · tres consejos:';
  const ol = $('newsTips');
  ol.textContent = '';
  for (const [b, t] of NOVEDADES.consejos) { const li = el('li'); li.append(el('b', null, b), t); ol.append(li); }
  const close = () => { $('news').hidden = true; };
  $('newsOk').addEventListener('click', close);
  $('newsX').addEventListener('click', close);
  $('news').hidden = false;
}

/* menú ⋮ del título */
function setMenu(open, focusFirst) {''')

# ================= conexiones de los controles =================
rep("  $('lsBack').addEventListener('click', goBack);",
    "  $('lsBack').addEventListener('click', goBack);\n"
    "  $('lsFwd').addEventListener('click', goForward);\n"
    "  $('lsChap').addEventListener('click', openWholeChapter);\n"
    "  $('lsShare').addEventListener('click', shareWhatsApp);\n"
    "  $('fltReset').addEventListener('click', resetFilters);")
rep("    if (runPassages($('jump').value, { clearNav: true })) $('jump').blur();\n  });",
    "    if (runPassages($('jump').value, { clearNav: true })) { addRecent(pas.text); $('jump').blur(); }\n  });")
rep("  $('jump').addEventListener('input', () => { $('jumpMsg').textContent = ''; $('jumpMsg').classList.remove('err'); syncClear(); });",
    "  $('jump').addEventListener('input', () => { $('jumpMsg').textContent = ''; $('jumpMsg').classList.remove('err'); syncClear(); showRecent(true); });")
rep("    $('jump').value = ''; syncClear(); $('jumpMsg').textContent = ''; $('jumpMsg').classList.remove('err'); $('jump').focus();",
    "    $('jump').value = ''; syncClear(); $('jumpMsg').textContent = ''; $('jumpMsg').classList.remove('err'); $('jump').focus(); showRecent(true);")
rep("  wireLista(); wireSources(); wireSize();", "  wireLista(); wireSources(); wireSize(); wireRecent(); showNews();")
rep("  if (pending !== null) { const t = pending; pending = null; if (runPassages(t, { clearNav: true })) $('jump').blur(); }",
    "  if (pending !== null) { const t = pending; pending = null; if (runPassages(t, { clearNav: true })) { addRecent(pas.text); $('jump').blur(); } }")
open(OUT, 'w', encoding='utf-8').write(s)
print('ok', len(s.encode('utf-8')))
