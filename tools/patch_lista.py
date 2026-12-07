import sys

PATH = '../build/index.html'
s = open(PATH, encoding='utf-8').read()
orig = s


def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        print('FALLO: esperaba %d coincidencia(s) y hay %d para:\n%s' % (n, c, old[:160]))
        sys.exit(1)
    s = s.replace(old, new)


# ---------------------------------------------------------------- HTML
rep('Pasa el cursor por el diagrama para ver las conexiones de un capítulo y haz clic para fijarlo.</p>',
    'Pasa el cursor por el diagrama para ver las conexiones de un capítulo y haz clic para fijarlo. Con «Lista» ves, versículo por versículo, todos los pasajes conectados de un capítulo.</p>')

rep('<input type="radio" name="vw" id="vw-tabla" value="tabla"><label for="vw-tabla">Tabla</label>',
    '<input type="radio" name="vw" id="vw-tabla" value="tabla"><label for="vw-tabla">Tabla</label>\n'
    '        <input type="radio" name="vw" id="vw-lista" value="lista"><label for="vw-lista">Lista</label>')

rep(r'''      <div id="tableArea" hidden>
        <div class="tablewrap"><table id="tbl"></table></div>
      </div>
''', r'''      <div id="tableArea" hidden>
        <div class="tablewrap"><table id="tbl"></table></div>
      </div>
      <div id="listArea" hidden>
        <div class="ls-head">
          <h3 id="lsTitle"></h3>
          <p id="lsSub"></p>
          <p class="ls-hint" id="lsHint"></p>
        </div>
        <div class="ls-ctl" role="group" aria-label="Opciones de la lista">
          <fieldset class="field">
            <legend>Orden dentro de cada versículo</legend>
            <div class="segbtns">
              <input type="radio" name="lsort" id="lsort-votos" value="votos" checked><label for="lsort-votos">Por votos</label>
              <input type="radio" name="lsort" id="lsort-orden" value="orden"><label for="lsort-orden">Orden bíblico</label>
            </div>
          </fieldset>
          <div class="field"><label for="lsBook">Libro</label><select id="lsBook"></select></div>
          <div class="ls-actions">
            <button class="btn" type="button" id="lsOpen">Expandir todo</button>
            <button class="btn" type="button" id="lsClose">Contraer todo</button>
            <button class="btn" type="button" id="lsCopy" disabled>Copiar lista</button>
          </div>
        </div>
        <p class="ls-msg" id="lsMsg" role="status"></p>
        <textarea class="ls-fb" id="lsFallback" readonly hidden aria-label="Texto de la lista, para copiar"></textarea>
        <div class="ls-body" id="listBody"></div>
      </div>
''')

# ---------------------------------------------------------------- CSS
rep('@media (max-width: 640px) {\n  .toolbar {', r'''/* Lista de conexiones del capítulo, agrupada por versículo */
.btn:disabled { opacity: 0.5; cursor: default; }
.btn:disabled:hover { background: var(--surface); }
.ls-head { padding: 16px 16px 4px; }
.ls-head h3 { margin: 0; font: 600 30px/1.05 var(--font-display); letter-spacing: -0.01em; }
.ls-head p { margin: 4px 0 0; color: var(--ink-2); font-size: 13px; max-width: 80ch; }
.ls-head .ls-hint { font-size: 12px; }
.ls-ctl { display: flex; flex-wrap: wrap; gap: 10px 18px; align-items: flex-end; padding: 10px 16px 6px; }
.ls-ctl .btn { height: 32px; padding: 0 12px; font-size: 13px; }
.ls-actions { display: flex; flex-wrap: wrap; gap: 6px; margin-left: auto; }
.ls-msg { margin: 4px 0 0; padding: 0 16px; color: var(--ink-2); font-size: 12.5px; }
.ls-msg:empty { display: none; }
.ls-fb { display: block; width: calc(100% - 32px); min-height: 120px; margin: 8px 16px 0; padding: 8px 10px; border: 1px solid var(--axis); border-radius: 8px; background: var(--surface); color: var(--ink); font: 12.5px/1.45 var(--font-body); }
.ls-fb[hidden] { display: none; }
.ls-body { padding: 6px 16px 16px; }
.ls-grp { padding: 11px 0 13px; border-top: 1px solid var(--grid); }
.ls-grp:first-child { border-top: 0; }
.ls-grp > summary { display: flex; align-items: baseline; gap: 10px; cursor: pointer; list-style: none; }
.ls-grp > summary::-webkit-details-marker { display: none; }
.ls-vn { flex: 0 0 30px; text-align: right; font: 600 14px/1.45 var(--font-body); color: var(--ink-2); font-variant-numeric: tabular-nums; }
.ls-vt { flex: 1 1 auto; min-width: 0; font: 400 17px/1.45 var(--font-display); color: var(--ink); }
.ls-vt em { margin-right: 6px; font: 600 11px/1 var(--font-body); font-style: normal; color: var(--ink-2); font-variant-numeric: tabular-nums; }
.ls-vc { flex: none; display: inline-flex; align-items: center; gap: 7px; color: var(--ink-2); font-size: 12px; font-variant-numeric: tabular-nums; white-space: nowrap; }
.ls-grp > summary:hover .ls-vc { color: var(--ink); }
.ls-chev { width: 7px; height: 7px; margin: 0 2px 2px 0; border-right: 1.5px solid currentColor; border-bottom: 1.5px solid currentColor; transform: rotate(-45deg); transition: transform 0.12s; }
.ls-grp[open] .ls-chev { transform: rotate(45deg); }
.ls-refs { list-style: none; margin: 9px 0 0 40px; padding: 0; display: flex; flex-wrap: wrap; gap: 6px; }
.ls-refs li { display: inline-flex; align-items: center; gap: 6px; }
.ls-own { color: var(--ink-2); font-size: 11.5px; font-variant-numeric: tabular-nums; }
.ls-ref { display: inline-flex; align-items: baseline; gap: 7px; padding: 3px 9px 3px 8px; border: 1px solid var(--grid); border-left: 3px solid var(--c, var(--axis)); border-radius: 6px; background: var(--surface); color: var(--ink); font-size: 13px; line-height: 1.35; text-decoration: none; }
.ls-ref:hover { background: var(--grid); }
.ls-ref small { color: var(--ink-2); font-size: 11px; font-variant-numeric: tabular-nums; }
@media (max-width: 640px) {
  .ls-head h3 { font-size: 26px; }
  .ls-grp > summary { gap: 8px; }
  .ls-vn { flex-basis: 24px; }
  .ls-vt { font-size: 16px; }
  .ls-refs { margin-left: 32px; }
  .ls-actions { margin-left: 0; }
  .ls-ctl .field { flex: 1 1 100%; }
}

@media (max-width: 640px) {
  .toolbar {''')

# ---------------------------------------------------------------- JS: tooltips reutilizables
rep("  a.dataset.v = String(v); a.dataset.x = String(x || 0);\n  return a;",
    "  a.dataset.v = String(v); a.dataset.x = String(x || 0); a.dataset.t = a.textContent;\n  return a;")
rep("vtip.append(el('div', 'vt', a.textContent));", "vtip.append(el('div', 'vt', a.dataset.t || a.textContent));")
rep("function wireCites() {\n  const list = $('pTop');\n  list.addEventListener('mouseover', (e) => {",
    "function wireCiteList(list) {\n  list.addEventListener('mouseover', (e) => {")
rep("  vtip.addEventListener('mouseenter', () => clearTimeout(vTimer));",
    "}\nfunction wireCites() {\n  wireCiteList($('pTop')); wireCiteList($('listBody'));\n  vtip.addEventListener('mouseenter', () => clearTimeout(vTimer));")
rep("  $('pHint').textContent = coarse.matches ? 'Toca una cita para leerla (Reina-Valera 1909).' : 'Pasa el cursor por una cita para leerla (Reina-Valera 1909).';",
    "  const hint = coarse.matches ? 'Toca una cita para leerla (Reina-Valera 1909).' : 'Pasa el cursor por una cita para leerla (Reina-Valera 1909).';\n  $('pHint').textContent = hint; $('lsHint').textContent = hint;")

# ---------------------------------------------------------------- JS: bloque de la lista
LISTA_JS = r"""/* ---------- lista de conexiones del capítulo, agrupada por versículo ---------- */
const ls = { sort: 'votos', book: -1, cur: null };
let lsQueued = false;
function scheduleLista() { if (lsQueued) return; lsQueued = true; requestAnimationFrame(() => { lsQueued = false; renderLista(); }); }
const refreshView = () => { if (state.view === 'tabla') renderTable(); else if (state.view === 'lista') scheduleLista(); };

/* referencias del capítulo c con los filtros actuales: mv = versículo propio (mx = su rango), ov = el otro extremo (ox = su rango) */
function listItems(c) {
  const minV = minVotes(), out = [];
  for (let i = 0; i < nrefs; i++) {
    if (rv[i] < minV) continue;
    const a = cf[i], b = ct[i];
    if (a !== c && b !== c) continue;
    const ty = typeOf(a, b);
    if (!state.types[ty]) continue;
    const mine = a === c, ov = mine ? rt[i] : rf[i];
    out.push({ mv: mine ? rf[i] : rt[i], mx: mine ? 0 : rr[i], ov, ox: mine ? rr[i] : 0, oc: verseChap[ov], votes: rv[i], type: ty });
  }
  return out;
}
/* fila de la RV1909 que contiene al versículo v (a veces junta varios versículos de la King James) */
function rowAt(v) {
  let s = v; while (s > 0 && !vtext[s] && v - s < 14) s--;
  let j = s + 1; while (j < TOTAL && !vtext[j]) j++;
  return { s, e: j - 1, text: vtext[s] || '' };
}
function ownTag(mv, mx) {
  const e = Math.min(TOTAL - 1, mv + mx), c1 = verseChap[mv], c2 = verseChap[e];
  return verseNo(mv) + '–' + (c2 === c1 ? '' : chapNum[c2] + ':') + verseNo(e);
}
function fillOwn(span) {
  const v = +span.dataset.v, r = rowAt(v);
  span.textContent = '';
  if (!r.text) return;
  if (r.s !== v || r.e !== v) span.append(el('em', null, rowLabel(r.s, r.e, verseChap[v])));
  span.append(document.createTextNode(r.text));
}
const fillOwnAll = () => document.querySelectorAll('#listBody .ls-vt').forEach(fillOwn);
function listRef(it) {
  const li = el('li');
  if (it.mx > 0) li.append(el('span', 'ls-own', ownTag(it.mv, it.mx) + ' ↔'));
  const a = citeLink(it.oc, it.ov, it.ox);
  a.classList.add('ls-ref');
  a.style.setProperty('--c', cssColorFor(it.type, it.votes));
  a.append(el('small', null, fmt(it.votes)), el('span', 'sr', it.votes === 1 ? ' voto' : ' votos'));
  li.append(a);
  return li;
}
function syncCopy() {
  const b = $('lsCopy'), ok = !!(ls.cur && ls.cur.items.length) && vstate === 'ready';
  b.disabled = !ok;
  b.title = ok ? 'Copia lo que ves (según los filtros y el libro elegidos), con el texto de cada pasaje.'
    : (vstate === 'error' ? 'No se pudo cargar el texto de los versículos.' : 'Se activa cuando termina de cargar el texto.');
}
function renderLista() {
  if (!ready || state.view !== 'lista') return;
  hideVtip();
  const c = state.sel, minV = minVotes();
  const all = listItems(c);
  const counts = new Map();
  for (const it of all) { const b = chapBook[it.oc]; counts.set(b, (counts.get(b) || 0) + 1); }
  if (ls.book >= 0 && !counts.has(ls.book)) ls.book = -1;
  const sb = $('lsBook'); sb.textContent = '';
  sb.append(new Option('Todos los libros (' + fmt(all.length) + ')', '-1'));
  for (const b of [...counts.keys()].sort((x, y) => x - y)) sb.append(new Option(BOOKS[b][0] + ' (' + fmt(counts.get(b)) + ')', String(b)));
  sb.value = String(ls.book);
  const items = ls.book < 0 ? all : all.filter((it) => chapBook[it.oc] === ls.book);
  const groups = new Map();
  for (const it of items) { const g = groups.get(it.mv); if (g) g.push(it); else groups.set(it.mv, [it]); }
  const keys = [...groups.keys()].sort((x, y) => x - y);
  const cmp = ls.sort === 'orden' ? (x, y) => x.ov - y.ov || y.votes - x.votes : (x, y) => y.votes - x.votes || x.ov - y.ov;
  for (const g of groups.values()) g.sort(cmp);
  ls.cur = { c, keys, groups, items };
  $('lsTitle').textContent = chapLabel(c);
  $('lsSub').textContent = plural(items.length, 'referencia', 'referencias') + ' con ' + (minV === 1 ? '1 voto' : minV + ' votos') + ' o más' + (ls.book >= 0 ? ' en ' + BOOKS[ls.book][0] : '')
    + ' · ' + fmt(keys.length) + ' de ' + plural(chapVerses[c], 'versículo', 'versículos') + ' con conexiones';
  $('lsFallback').hidden = true; $('lsMsg').textContent = '';
  const body = $('listBody'); body.textContent = '';
  if (!items.length) {
    body.append(el('p', 'empty', 'Sin conexiones con estos filtros. Baja los votos mínimos o muestra más tipos.'));
  } else {
    const frag = document.createDocumentFragment();
    for (const mv of keys) {
      const arr = groups.get(mv);
      const d = el('details', 'ls-grp'); d.open = true;
      const sm = el('summary');
      const vt = el('span', 'ls-vt'); vt.dataset.v = String(mv);
      const vc = el('span', 'ls-vc', fmt(arr.length));
      vc.append(el('span', 'sr', arr.length === 1 ? ' referencia' : ' referencias'), el('i', 'ls-chev'));
      sm.append(el('span', 'ls-vn', String(verseNo(mv))), vt, vc);
      const ul = el('ul', 'ls-refs');
      for (const it of arr) ul.append(listRef(it));
      d.append(sm, ul); frag.append(d);
    }
    body.append(frag);
  }
  if (vstate === 'error') vprom = null;                 /* reintenta la descarga del texto al volver a dibujar */
  const p = loadVerseText();
  const done = () => {
    if (state.view !== 'lista' || !ls.cur || ls.cur.c !== c) return;
    fillOwnAll(); syncCopy();
    $('lsMsg').textContent = vstate === 'error' ? 'No se pudo cargar el texto de los versículos; los enlaces siguen funcionando.' : '';
  };
  if (vstate === 'ready') done(); else p.then(done);
  syncCopy();
}
const setAllGroups = (open) => document.querySelectorAll('#listBody details.ls-grp').forEach((d) => { d.open = open; });

/* texto plano de un pasaje para copiar (hasta 8 filas o 700 caracteres, como en la ventana) */
function passageText(v, x) {
  const e = Math.min(TOTAL - 1, v + x);
  const parts = []; let used = 0, i = rowAt(v).s;
  while (i <= e) {
    let j = i + 1; while (j < TOTAL && !vtext[j]) j++;
    const t = vtext[i];
    if (t) {
      if (parts.length && (parts.length >= 8 || used + t.length > 700)) { parts.push('[…]'); break; }
      parts.push((x > 0 || i !== v || j - 1 !== v ? '[' + rowLabel(i, j - 1, verseChap[v]) + '] ' : '') + t);
      used += t.length;
    }
    i = j;
  }
  return parts.join(' ');
}
function listAsText() {
  const { c, keys, groups } = ls.cur, minV = minVotes();
  const out = [chapLabel(c) + ' · referencias cruzadas con ' + (minV === 1 ? '1 voto' : minV + ' votos') + ' o más' + (ls.book >= 0 ? ' · solo ' + BOOKS[ls.book][0] : ''), ''];
  for (const mv of keys) {
    const r = rowAt(mv);
    out.push(refText(mv, 0) + (r.text ? ' — ' + r.text : ''));
    for (const it of groups.get(mv)) {
      out.push('  • ' + (it.mx > 0 ? '(' + ownTag(it.mv, it.mx) + ') ' : '') + refText(it.ov, it.ox) + ' (' + it.votes + (it.votes === 1 ? ' voto' : ' votos') + '): ' + passageText(it.ov, it.ox));
    }
    out.push('');
  }
  out.push('Texto: Reina-Valera 1909 (dominio público). Conexiones: OpenBible.info (CC BY).');
  return out.join('\n');
}
async function copyText(t) {
  try { if (navigator.clipboard && navigator.clipboard.writeText) { await navigator.clipboard.writeText(t); return true; } } catch (_) { /* se prueba el otro método */ }
  try {
    const ta = document.createElement('textarea');
    ta.value = t; ta.setAttribute('readonly', ''); ta.style.cssText = 'position:fixed;left:-9999px;top:0;opacity:0';
    document.body.append(ta); ta.select();
    const ok = document.execCommand('copy'); ta.remove(); return ok;
  } catch (_) { return false; }
}
async function onCopy() {
  if (!ls.cur || !ls.cur.items.length || vstate !== 'ready') return;
  const t = listAsText(), btn = $('lsCopy'), fb = $('lsFallback');
  fb.hidden = true;
  if (await copyText(t)) {
    btn.textContent = 'Copiado ✓'; sr.textContent = 'Lista copiada.';
    setTimeout(() => { btn.textContent = 'Copiar lista'; }, 2200);
  } else {
    fb.value = t; fb.hidden = false; fb.focus(); fb.select();
    $('lsMsg').textContent = 'No se pudo copiar automáticamente: el texto quedó seleccionado aquí abajo; cópialo con Ctrl+C (o Cmd+C).';
  }
}
function wireLista() {
  document.querySelectorAll('input[name="lsort"]').forEach((r) => r.addEventListener('change', () => { if (r.checked) { ls.sort = r.value; renderLista(); } }));
  $('lsBook').addEventListener('change', () => { ls.book = +$('lsBook').value; renderLista(); });
  $('lsOpen').addEventListener('click', () => setAllGroups(true));
  $('lsClose').addEventListener('click', () => setAllGroups(false));
  $('lsCopy').addEventListener('click', onCopy);
  $('listBody').addEventListener('toggle', hideVtip, true);
}

/* ---------- selección ---------- */"""
rep("if (state.view === 'tabla') renderTable();", 'refreshView();', 3)   # antes de insertar el bloque, que contiene la misma línea
rep('/* ---------- selección ---------- */', LISTA_JS)

# ---------------------------------------------------------------- JS: integración con lo existente

rep("  syncSelects(); renderPanel(); scheduleTop();\n  if (!(opts && opts.noHash)) { try { const h = '#' + slug(c); if (location.hash !== h) location.replace(h); } catch (e) { /* sin hash */ } }",
    "  syncSelects(); renderPanel(); scheduleTop();\n  if (state.view === 'lista') renderLista();\n  if (!(opts && opts.noHash)) syncHash();")

rep("""function setView(v, silent) {
  state.view = v;
  $('plotArea').hidden = v === 'tabla'; $('tableArea').hidden = v !== 'tabla';
  if (v === 'tabla') renderTable(); else { relayout(); }
  if (!silent) scheduleTop();
}""", """function setView(v, silent) {
  state.view = v;
  $('plotArea').hidden = v !== 'diagrama'; $('tableArea').hidden = v !== 'tabla'; $('listArea').hidden = v !== 'lista';
  hideVtip();
  if (v === 'tabla') renderTable(); else if (v === 'lista') renderLista(); else relayout();
  renderPlotHead(); syncHash();
  if (!silent) scheduleTop();
}
function syncHash() {
  try { const h = '#' + slug(state.sel) + (state.view === 'lista' ? '/lista' : ''); if (location.hash !== h) location.replace(h); } catch (e) { /* sin hash */ }
}""")

rep("' o más. Cuanto más alto el arco, más lejos están los dos capítulos en la Biblia.';",
    "' o más.' + (state.view === 'diagrama' ? ' Cuanto más alto el arco, más lejos están los dos capítulos en la Biblia.' : '');")

rep("$('votes').value = String(state.minIdx); $('cm-tipo').checked = true; $('vw-diag').checked = true;",
    "$('votes').value = String(state.minIdx); $('cm-tipo').checked = true; $('vw-diag').checked = true;\n    ls.sort = 'votos'; ls.book = -1; $('lsort-votos').checked = true;")

rep("const retheme = () => { readTokens(); renderLegend(); renderPanel(); if (state.view === 'diagrama') relayout(); };",
    "const retheme = () => { readTokens(); renderLegend(); renderPanel(); if (state.view === 'diagrama') relayout(); else if (state.view === 'lista') renderLista(); };")

rep("  select(state.sel, { noHash: fromHash < 0 });\n  let lastW = plotEl.clientWidth;",
    "  select(state.sel, { noHash: fromHash < 0 });\n  if (hashWantsLista()) { $('vw-lista').checked = true; setView('lista', true); }\n  let lastW = plotEl.clientWidth;")

rep("window.addEventListener('hashchange', () => { const c = parseHash(); if (c >= 0 && c !== state.sel) select(c, { noHash: true }); });",
    """window.addEventListener('hashchange', () => {
    const c = parseHash(); if (c < 0) return;
    if (c !== state.sel) select(c, { noHash: true });
    const want = hashWantsLista() ? 'lista' : (state.view === 'lista' ? 'diagrama' : state.view);
    if (want !== state.view) { $(want === 'lista' ? 'vw-lista' : 'vw-diag').checked = true; setView(want, true); }
  });""")

rep("function parseHash() {\n  const m = /^#(.+)-(\\d{1,3})$/.exec(location.hash || '');",
    "const HASH_RE = /^#(.+)-(\\d{1,3})(\\/lista)?$/;\nconst hashWantsLista = () => { const m = HASH_RE.exec(location.hash || ''); return !!(m && m[3]); };\nfunction parseHash() {\n  const m = HASH_RE.exec(location.hash || '');")

rep("function buildStaticUi() {\n  const sb = $('selBook');", "function buildStaticUi() {\n  wireLista();\n  const sb = $('selBook');")

open(PATH, 'w', encoding='utf-8').write(s)
print('OK: parche aplicado; tamaño', len(orig), '->', len(s))
