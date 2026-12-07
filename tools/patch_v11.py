#!/usr/bin/env python3
# v11: una sola vista. El buscador de arriba («Pasajes a estudiar») acepta un capítulo, un pasaje o varios;
# Libro/Capítulo y las flechas abren capítulos completos. Sin panel lateral y con menos texto.
# Aplicar UNA sola vez: index.v10_published.html -> build/index.html (cada reemplazo exige exactamente una coincidencia).
SRC = '../index.v10_published.html'
DST = '../build/index.html'
s = open(SRC, encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, (n, count, old[:110])
    s = s.replace(old, new)

def cut(a, b, new=''):
    global s
    assert s.count(a) == 1, ('inicio', s.count(a), a[:90])
    i = s.index(a); j = s.index(b, i)
    s = s[:i] + new + s[j:]

# ---------------------------------------------------------------- CSS
rep("""   Lista de conexiones a todo el ancho con panel de detalle al lado (debajo en pantallas angostas). */""",
    """   Una sola vista: el buscador arriba y la lista de conexiones a todo el ancho. */""")
rep("""@media (min-width: 1180px) { .main { grid-template-columns: minmax(0, 1fr) 400px; } }
""", "")
rep(""".jumprow input { width: 190px; }""", """.jumprow input { width: 190px; }
#jump { width: 360px; }
.hint.err { color: var(--ink); }
.hint.err::before { content: '⚠ '; }
.ls-top { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; }
.ls-top .pnav { flex: none; margin-top: 2px; }
.ls-top .pnav[hidden] { display: none; }
.legend .linkbtn { font-size: 12.5px; }""")
rep("""  .jumprow input { width: 100%; flex: 1; }""", """  .jumprow input { width: 100%; flex: 1; }
  #jump { font-size: 16px; }                         /* 16 px: el iPhone no acerca la página al escribir */""")

rep(".toolbar.is-pas .chap { display: none; }\n", "")
rep("a.closest('#pTop, #listBody')", "a.closest('#listBody')", 2)

# ---------------------------------------------------------------- HTML
cut('    <p class="lede">', '  </header>',
    """    <p class="lede">Referencias cruzadas de toda la Biblia, con el texto de la Reina-Valera 1909. <button type="button" class="linkbtn" data-src>Fuentes y método</button></p>
""")
cut('    <div class="field grow chap">', '    <div class="field slider">', """    <div class="field grow">
      <label for="jump">Pasajes a estudiar</label>
      <div class="jumprow">
        <input id="jump" type="text" placeholder="Ej.: Juan 3 · Is 53:4-6 · Jn 1:1-5; Hch 5:14" spellcheck="false" autocapitalize="off" enterkeyhint="search" aria-describedby="jumpMsg">
        <button class="btn" type="submit" id="jumpGo">Ver</button>
      </div>
      <div class="hint" id="jumpMsg" role="status"></div>
    </div>
    <div class="field"><label for="selBook">Libro</label><select id="selBook"></select></div>
    <div class="field"><label for="selCh">Capítulo</label><select id="selCh"></select></div>
""")
rep("""      <div class="hint">Más votos, más respaldo de la comunidad de OpenBible.info.</div>
""", "")
cut("""    <fieldset class="field">
      <legend>Vista</legend>""", """    <button class="btn reset" type="button" id="reset">Restablecer</button>""")
cut("""    <section class="card" aria-labelledby="plotTitle">""", """  </div>

  <p class="srcnote">""", """    <section class="card" aria-labelledby="lsTitle">
      <div id="listArea">
        <div class="ls-head">
          <div class="ls-top">
            <h3 id="lsTitle">Cargando conexiones…</h3>
            <div class="pnav" id="chNav" hidden>
              <button class="btn" type="button" id="prev" aria-label="Capítulo anterior">←</button>
              <button class="btn" type="button" id="next" aria-label="Capítulo siguiente">→</button>
            </div>
          </div>
          <p id="lsSub"></p>
        </div>
        <div class="legend" id="legend" role="group" aria-label="Testamentos (toca uno para mostrarlo u ocultarlo)"></div>
        <div class="legend" id="kinds" role="group" aria-label="Relación entre los textos (toca una para mostrarla u ocultarla)" hidden></div>
        <div class="ls-ctl" role="group" aria-label="Opciones de la lista">
          <fieldset class="field">
            <legend>Orden</legend>
            <div class="segbtns">
              <input type="radio" name="lsort" id="lsort-votos" value="votos" checked><label for="lsort-votos">Por votos</label>
              <input type="radio" name="lsort" id="lsort-orden" value="orden"><label for="lsort-orden">Orden bíblico</label>
            </div>
          </fieldset>
          <div class="field"><label for="lsBook">Filtrar por libro</label><select id="lsBook"></select></div>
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
    </section>
""")
rep("""      <li>Una conexión puede apuntar a un rango de versículos; en la lista se marca con «1–12 ↔». En el panel, el número pequeño de cada capítulo es la cantidad de referencias que lo unen con el seleccionado.</li>""",
    """      <li>Una conexión puede abarcar varios versículos. En la lista, una marca como «1–12 ↔» antes de una cita indica que la conexión abarca esos versículos del pasaje estudiado, no solo aquel bajo el que aparece.</li>""")

# ---------------------------------------------------------------- JS: lo que solo servía al panel, al mapa o a dos vistas
cut("/* ---------- agregado por pares de capítulos ---------- */", "/* ---------- estado ---------- */",
    "const typeOf = (a, b) => { const ta = a < NT_CH ? 0 : 1, tb = b < NT_CH ? 0 : 1; return ta !== tb ? 0 : (ta === 0 ? 1 : 2); };\n\n")
rep("  pa = new Uint16Array(nrefs); pb = new Uint16Array(nrefs); pc = new Uint16Array(nrefs); pm = new Uint16Array(nrefs); pt = new Uint8Array(nrefs);\n", "")
cut("function parseJump(text) {", "const slug = ")
cut("const HASH_RE = ", "\n/* ---------- consulta de pasajes")
cut("/* enlace: #pasajes/juan-1:1-5,hechos-5:14 */", "function pasHash(blocks) {",
    "/* enlace: #juan-1:1-5,hechos-5:14 o #isaias-53 (también se entienden #pasajes/… y #isaias-53/lista de enlaces anteriores) */\n")
cut("function pasHashText() {", "\n/* ---------- tokens de color", """function pasHashText() {
  let t = (location.hash || '').replace(/^#/, '');
  if (!t || t === 'fuentes') return null;
  try { t = decodeURIComponent(t); } catch (_) { /* se usa tal cual */ }
  t = t.replace(/^pasajes\\/?/, '').replace(/\\/[a-z]+$/, '');
  if (!t) return null;
  return t.split(',').map((p) => { const k = /^([a-z0-9-]+?)(?:-(\\d[\\d:-]*))?$/.exec(p.trim()); return k ? k[1].replace(/-/g, ' ') + (k[2] ? ' ' + k[2] : '') : p.trim(); }).filter(Boolean).join('; ');
}
""")
rep("""function renderPlotHead() {
  const v = minVotes();
  $('plotTitle').textContent = 'Qué conexiones mostrar';
  $('plotSub').textContent = 'Con ' + (v === 1 ? '1 voto' : v + ' votos') + ' o más. Toca una opción para mostrarla u ocultarla; el número es de referencias en esta consulta.';
""", """function renderPlotHead() {        /* número de votos mínimos junto al control */
  const v = minVotes();
""")
rep("""  box.append(el('span', 'lg-t', 'Relación entre los textos'));""", """  box.append(el('span', 'lg-t', 'Relación'));""")
rep("""    box.append(b);
  }
  if (hadFocus != null) { const nb = box.querySelector('.chip[data-k="' + hadFocus + '"]'); if (nb) nb.focus(); }
}""", """    box.append(b);
  }
  const q = el('button', 'linkbtn', '¿Qué significa?'); q.type = 'button'; q.addEventListener('click', openSources);
  box.append(q);
  if (hadFocus != null) { const nb = box.querySelector('.chip[data-k="' + hadFocus + '"]'); if (nb) nb.focus(); }
}""")
rep("""      nbCache.clear(); renderLegend(); renderPanel(); refreshView();""", """      renderLegend(); refreshView();""")
rep("""    lastTouch = performance.now(); seq++; touchHints();""", """    lastTouch = performance.now(); seq++;""")
cut("const HINT_TOUCH = ", "function wireCites() {")
rep("""  wireCiteList($('pTop')); wireCiteList($('listBody')); wireTouch();""", """  wireCiteList($('listBody')); wireTouch();""")
rep("""  hintTouch = matchMedia('(hover: none)').matches;
  setHints(hintTouch ? HINT_TOUCH : matchMedia('(any-pointer: coarse)').matches
    ? 'Pasa el cursor o toca una cita para leerla (Reina-Valera 1909).' : 'Pasa el cursor por una cita para leerla (Reina-Valera 1909).');
""", "")
cut("/* ---------- panel de detalle ---------- */", "/* ---------- lista de conexiones del capítulo, agrupada por versículo ---------- */")

# ---------------------------------------------------------------- JS: consulta única
rep("""const isListy = (v) => v === 'lista' || v === 'pasajes';
const refreshView = () => { if (isListy(state.view)) scheduleLista(); };""", """const refreshView = () => scheduleLista();""")
cut("function runPassages(text, opts) {", "function wirePasajes() {", r"""function runPassages(text, opts) {
  const o = opts || {}, r = parsePassages(text), msg = $('jumpMsg');
  if (!r.blocks.length) {
    msg.textContent = r.errors.length ? r.errors.join(' ') : 'Escribe al menos un pasaje; por ejemplo, «Juan 3» o «Juan 3:16».';
    msg.classList.add('err');
    return false;
  }
  pas.blocks = r.blocks; pas.text = pasLabel(r.blocks);
  msg.textContent = r.errors.concat(r.notes).join(' '); msg.classList.toggle('err', r.errors.length > 0);
  if (!r.errors.length) $('jump').value = pas.text;     /* muestra cómo se entendió la consulta */
  if (!o.noSave) { try { localStorage.setItem(PAS_KEY, pas.text); } catch (_) { /* sin almacenamiento */ } }
  ls.book = -1;
  state.sel = verseChap[r.blocks[0].v0]; syncSelects();
  renderLista();
  if (!o.noHash) syncHash();
  return true;
}
/* un capítulo completo (en libros de un solo capítulo, solo el nombre: «Judas 1» sería el versículo 1) */
function goChapter(c) {
  c = Math.max(0, Math.min(NCH - 1, c | 0));
  const b = chapBook[c];
  runPassages(BOOKS[b][4] === 1 ? BOOKS[b][0] : chapLabel(c));
}
""")
cut("function wirePasajes() {", "/* fila de la RV1909 que contiene al versículo v")

# ---------------------------------------------------------------- JS: dibujo de la lista
rep("""  if (!ready || !isListy(state.view)) return;
  hideVtip();
  const pasMode = state.view === 'pasajes', c = state.sel,""", """  if (!ready) return;
  hideVtip();
  const pasMode = true, c = state.sel,""")
rep("""    ls.cur = null; title.textContent = 'Pasajes'; title.classList.remove('long');
    $('lsSub').textContent = 'Escribe arriba uno o varios versículos para ver con qué pasajes se conectan.';
    $('lsNote').hidden = true; $('lsTagNote').hidden = true; sb.append(new Option('Todos los libros', '-1'));""",
    """    ls.cur = null; title.textContent = 'Pasajes a estudiar'; title.classList.remove('long'); $('chNav').hidden = true;
    $('lsSub').textContent = 'Escribe arriba uno o varios pasajes; por ejemplo, «Juan 3».';
    sb.append(new Option('Todos los libros', '-1'));""")
rep("""  const raw = pasMode ? pasItems(pas.blocks) : listItems(c), tipOn = tipState === 'ready';""",
    """  const raw = pasItems(pas.blocks), tipOn = tipState === 'ready';""")
rep("""  $('lsTagNote').hidden = !tipOn;
""", "")
rep("""  const nSame = items.reduce((k, it) => k + (it.same ? 1 : 0), 0), sameTxt = nSame ? ' (' + fmt(nSame) + ' dentro del mismo capítulo)' : '';
""", "")
rep("""    let nv = 0, none = 0;
    for (const b of pas.blocks) for (let v = b.v0; v <= b.v1; v++) { nv++; if (!groups.has(v)) none++; }
    $('lsSub').textContent = plural(items.length, 'referencia', 'referencias') + ' con ' + vtxt + ' o más' + inBook + sameTxt + coTxt + ' · '
      + plural(nv, 'versículo', 'versículos') + (none ? ' (' + fmt(none) + ' sin conexiones)' : '');""",
    """    let nv = 0; for (const b of pas.blocks) nv += b.v1 - b.v0 + 1;
    $('lsSub').textContent = plural(items.length, 'referencia', 'referencias') + ' con ' + vtxt + ' o más' + inBook + coTxt + ' · ' + plural(nv, 'versículo', 'versículos');
    /* flechas de capítulo: solo si todo lo consultado está en un mismo capítulo */
    const one = pas.blocks.every((b) => verseChap[b.v0] === c && verseChap[b.v1] === c);
    $('chNav').hidden = !one; $('prev').disabled = c <= 0; $('next').disabled = c >= NCH - 1;
    sr.textContent = label + ': ' + plural(items.length, 'referencia', 'referencias') + '.';""")
rep("""    $('lsSub').textContent = plural(items.length, 'referencia', 'referencias') + ' con ' + vtxt + ' o más' + inBook + sameTxt + coTxt""",
    """    $('lsSub').textContent = plural(items.length, 'referencia', 'referencias') + ' con ' + vtxt + ' o más' + inBook + coTxt""")
cut("""  const note = $('lsNote'), hasOwn = items.some((it) => it.mx > 0);""", """  const group = (v, arr, vn, wide) => {""")
rep("""      const h = el('h4', 'ps-h', b.label); h.append(el('small', null, plural(n, 'referencia', 'referencias')));
      sec.append(h);""", """      if (pas.blocks.length > 1) { const h = el('h4', 'ps-h', b.label); h.append(el('small', null, plural(n, 'referencia', 'referencias'))); sec.append(h); }""")

# ---------------------------------------------------------------- JS: controles, enlace y arranque
cut("function select(c, opts) {", "/* ---------- controles ---------- */")
cut("function buildStaticUi() {", "function setView(v, silent, noHash) {", r"""function buildStaticUi() {
  wireLista(); wireSources();
  const sb = $('selBook');
  const gAT = document.createElement('optgroup'); gAT.label = 'Antiguo Testamento';
  const gNT = document.createElement('optgroup'); gNT.label = 'Nuevo Testamento';
  BOOKS.forEach((b, i) => (i < NT_FIRST ? gAT : gNT).append(new Option(b[0], String(i))));
  sb.append(gAT, gNT);
  sb.addEventListener('change', () => { if (ready) goChapter(bookFirst[+sb.value]); });
  $('selCh').addEventListener('change', () => { if (ready) goChapter(bookFirst[+sb.value] + (+$('selCh').value) - 1); });
  $('toolbar').addEventListener('submit', (e) => { e.preventDefault(); if (ready && runPassages($('jump').value)) $('jump').blur(); });
  $('jump').addEventListener('input', () => { $('jumpMsg').textContent = ''; $('jumpMsg').classList.remove('err'); });
  $('votes').addEventListener('input', () => { state.minIdx = +$('votes').value; renderPlotHead(); refreshView(); });
  document.querySelectorAll('input[name="cm"]').forEach((r) => r.addEventListener('change', () => {
    if (!r.checked) return; state.mode = r.value;
    renderLegend(); refreshView();
  }));
  $('prev').addEventListener('click', () => goChapter(state.sel - 1));
  $('next').addEventListener('click', () => goChapter(state.sel + 1));
  $('reset').addEventListener('click', () => {
    state.types = [true, true, true]; state.kinds = [true, true, true, true]; state.mode = DEFAULTS.mode; state.minIdx = DEFAULTS.minIdx;
    $('votes').value = String(state.minIdx); $('cm-tipo').checked = true;
    ls.sort = 'votos'; ls.book = -1; $('lsort-votos').checked = true;
    renderPlotHead(); renderLegend(); renderLista();
  });
}
""")
cut("function setView(v, silent, noHash) {", "function syncHash() {")
cut("function syncHash() {", "const defaultChapter = ", """function syncHash() {
  try {
    const h = pas.blocks.length ? '#' + pasHash(pas.blocks) : '';
    if (h && location.hash !== h) location.replace(h);
  } catch (e) { /* sin hash */ }
}
""")
cut("async function init() {", "/* El texto (unos 4 MB) se baja en segundo plano", r"""async function init() {
  buildStaticUi();
  $('lsSub').textContent = 'Cargando 288,507 referencias…';
  const capText = fetch('data/refs-cap.b64.txt').then((r) => (r.ok ? r.text() : null)).catch(() => null);     /* en paralelo */
  const tipText = fetch('data/refs-clase.b64.txt').then((r) => (r.ok ? r.text() : null)).catch(() => null);
  try { await loadData(); } catch (err) {
    $('lsTitle').textContent = 'No se pudieron cargar los datos';
    $('lsSub').textContent = 'Recarga la página. Si sigue igual, los datos no se pudieron cargar (' + err.message + ').';
    return;
  }
  parseSameChapter(await capText);
  parseClase(await tipText);
  readTokens();
  wireCites();
  /* el enlace manda (#juan-3, #juan-1:1-5,hechos-5:14 o los de antes); sin enlace, la última consulta o una de ejemplo */
  const wantSrc = location.hash === '#fuentes';
  const fromHash = pasHashText();
  let saved = '';
  try { saved = localStorage.getItem(PAS_KEY) || ''; } catch (_) { /* sin almacenamiento */ }
  let pr = parsePassages(fromHash || saved || PAS_DEFAULT);
  if (fromHash && pr.errors.length) { $('jumpMsg').textContent = pr.errors.join(' '); $('jumpMsg').classList.add('err'); }
  if (!pr.blocks.length) pr = parsePassages(PAS_DEFAULT);
  pas.blocks = pr.blocks; pas.text = pasLabel(pr.blocks); $('jump').value = pas.text;
  state.sel = verseChap[pas.blocks[0].v0];
  ready = true;
  renderPlotHead(); renderLegend(); syncSelects(); renderLista();
  if (location.hash && !wantSrc) syncHash();          /* deja el enlace en su forma corta */
  if (wantSrc) openSources();
  const retheme = () => { readTokens(); renderLegend(); renderLista(); };
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', retheme);
  new MutationObserver(retheme).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  window.addEventListener('hashchange', () => {
    if (location.hash === '#fuentes') { openSources(); return; }
    const pt = pasHashText(); if (!pt) return;
    const r = parsePassages(pt), canon = r.blocks.length ? pasLabel(r.blocks) : '';
    if (canon && canon !== pas.text) runPassages(canon);
  });
  prefetchVerseText();
}
""")
rep("""  io.observe($('pTop'));""", """  io.observe($('listBody'));""")

for bad in ['pTop', 'pHint', 'renderPanel', 'connectionsOf', 'aggregate(', 'nbCache', 'plotTitle', 'plotSub', 'psIn', 'psMsg', 'psForm', 'lsNote', 'lsTagNote', 'lsHint',
            'setView', 'isListy', ' select(c', 'parseHash', 'parseJump', 'HASH_RE', 'PAS_RE', 'state.view', 'touchHints', 'setHints', 'name="vw"', 'listItems(', 'wirePasajes', 'sameTxt', 'is-pas']:
    assert bad not in s, bad
open(DST, 'w', encoding='utf-8').write(s)
print('ok', len(s))
