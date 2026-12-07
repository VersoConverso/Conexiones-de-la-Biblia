#!/usr/bin/env python3
# v9: quita las vistas Mapa y Ranking, agrega etiquetas de coincidencia textual y el cuadro «Fuentes y método».
# Aplicar UNA sola vez sobre index.before_v9.html -> build/index.html (cada reemplazo exige exactamente una coincidencia).
import json, re, sys
SRC = '../index.before_v9.html'
DST = '../build/index.html'
st = json.load(open('./tipo_stats.json'))
s = open(SRC, encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, (n, count, old[:90])
    s = s.replace(old, new)

def cut(a, b, new=''):
    """reemplaza desde a (incluido) hasta b (excluido)"""
    global s
    assert s.count(a) == 1, ('inicio', s.count(a), a[:80])
    i = s.index(a); j = s.index(b, i)
    s = s[:i] + new + s[j:]

f = lambda x: f'{x:,}'
C, Q = st['cross'], st['same']

# ---------------------------------------------------------------- CSS
rep("   Diagrama de arcos a todo el ancho con panel de detalle al lado (debajo en pantallas angostas). */",
    "   Lista de conexiones a todo el ancho con panel de detalle al lado (debajo en pantallas angostas). */")
s, k = re.subn(r'^[ \t]*--(?:book-[ab]|arcs-dim(?:-hover)?):[^\n]*\n', '', s, flags=re.M)
assert k == 12, k                       # 4 variables x 3 bloques
rep("/* Diagrama */\n.plot-head", "/* Cabecera y tipos de conexión */\n.plot-head")
cut(".plot { position: relative; width: 100%;", "/* Panel de detalle */")
NEWCSS = r"""
/* Etiquetas de coincidencia textual, filtro y cuadro «Fuentes y método» */
.linkbtn { border: 0; background: none; padding: 0; color: inherit; font: inherit; text-decoration: underline; text-decoration-color: var(--axis); text-underline-offset: 3px; cursor: pointer; }
.linkbtn:hover { text-decoration-color: var(--ink); }
.ls-k { display: inline-block; padding: 0 7px; border: 1px solid var(--ink-2); border-radius: 999px; font: 600 10.5px/16px var(--font-body); white-space: nowrap; color: var(--ink); background: transparent; }
.ls-k.k2 { background: var(--ink); border-color: var(--ink); color: var(--surface); }
.refs .v .ls-k { margin-left: 6px; }
.ls-tags .ls-k { margin: 0 2px; }
.vtip .vcoin { margin: 8px 0 0; padding-top: 8px; border-top: 1px solid var(--grid); font-size: 12.5px; line-height: 1.45; }
.vtip .vcoin b { font-weight: 600; }
.srcnote { margin: 0; color: var(--ink-2); font-size: 12.5px; }
.src { width: min(760px, calc(100vw - 20px)); max-height: calc(100vh - 20px); padding: 0; border: 1px solid var(--axis); border-radius: 12px; background: var(--surface); color: var(--ink); box-shadow: 0 16px 48px rgba(0, 0, 0, 0.3); overscroll-behavior: contain; }
.src::backdrop { background: rgba(0, 0, 0, 0.45); }
.src-head { position: sticky; top: 0; z-index: 1; display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 14px 16px 10px 18px; background: var(--surface); border-bottom: 1px solid var(--grid); }
.src-head h2 { margin: 0; font: 600 28px/1.1 var(--font-display); letter-spacing: -0.01em; }
.src-x { display: grid; place-items: center; width: 38px; height: 38px; border: 1px solid var(--axis); border-radius: 8px; background: var(--surface); font-size: 22px; line-height: 1; }
.src-x:hover { background: var(--grid); }
.src-body { padding: 4px 18px 20px; font-size: 14px; line-height: 1.5; }
.src-body h3 { margin: 20px 0 4px; font: 600 12px/1.3 var(--font-body); letter-spacing: 0.03em; text-transform: uppercase; color: var(--ink-2); }
.src-body p { margin: 6px 0; }
.src-body ul { margin: 6px 0; padding-left: 20px; }
.src-body li { margin: 4px 0; }
.src-body a { color: var(--ink); text-underline-offset: 3px; text-decoration-color: var(--axis); }
.src-lead { font-size: 15px; }
.src-cite { margin: 8px 0; padding: 10px 12px; border: 1px solid var(--grid); border-radius: 8px; background: var(--page); font-size: 13px; user-select: all; }
.src-ver { color: var(--ink-2); font-size: 12.5px; }
@media (max-width: 640px) {
  .src { width: calc(100vw - 12px); max-height: calc(100vh - 12px); }
  .src-head h2 { font-size: 24px; }
  .src-body { padding: 2px 14px 18px; }
}
"""
rep("@media (prefers-reduced-motion: reduce)", NEWCSS.lstrip('\n') + "@media (prefers-reduced-motion: reduce)")

# ---------------------------------------------------------------- HTML
rep("""<p class="lede">Referencias cruzadas de toda la Biblia. En «Pasajes» escribe uno o varios versículos (por ejemplo, Juan 1:1-5; Hch 5:14) y ve con qué pasajes se conectan; «Capítulo» las muestra versículo por versículo para un capítulo completo, el «Mapa» une con arcos los capítulos que se citan, se parecen o se explican entre sí, y el «Ranking» ordena las conexiones más fuertes.</p>""",
    """<p class="lede">Referencias cruzadas de toda la Biblia. En «Pasajes» escribe uno o varios versículos (por ejemplo, Juan 1:1-5; Hch 5:14) y ve con qué pasajes se conectan; «Capítulo» las muestra versículo por versículo para un capítulo completo. Cada conexión indica si los dos textos comparten palabras. <button type="button" class="linkbtn" data-src>Fuentes y método</button></p>""")
rep("""        <input type="radio" name="vw" id="vw-diag" value="diagrama"><label for="vw-diag">Mapa</label>
        <input type="radio" name="vw" id="vw-tabla" value="tabla"><label for="vw-tabla">Ranking</label>
""", "")
cut('      <div id="plotArea">', '      <div id="listArea" hidden>', '')
rep('aria-label="Tipos de conexión (clic para mostrar u ocultar)"', 'aria-label="Tipos de conexión (toca uno para mostrarlo u ocultarlo)"')
rep("""          <p class="ls-hint" id="lsNote" hidden></p>
""", """          <p class="ls-hint" id="lsNote" hidden></p>
          <p class="ls-hint ls-tags" id="lsTagNote" hidden>Las etiquetas <span class="ls-k k2">paralelo</span> y <span class="ls-k k1">frase</span> indican que los dos pasajes comparten palabras en la Reina-Valera 1909; sin etiqueta, la conexión no se apoya en palabras iguales. <button type="button" class="linkbtn" data-src>Cómo se calcula</button></p>
""")
rep("""          <div class="field"><label for="lsBook">Libro</label><select id="lsBook"></select></div>
""", """          <fieldset class="field" id="ovBox" hidden>
            <legend>Coincidencia textual</legend>
            <div class="segbtns">
              <input type="radio" name="lov" id="lov-0" value="0" checked><label for="lov-0">Todas</label>
              <input type="radio" name="lov" id="lov-1" value="1"><label for="lov-1">Con coincidencia</label>
              <input type="radio" name="lov" id="lov-2" value="2"><label for="lov-2">Solo paralelos</label>
            </div>
          </fieldset>
          <div class="field"><label for="lsBook">Libro</label><select id="lsBook"></select></div>
""")

DIALOG = f"""  <p class="srcnote">Conexiones: OpenBible.info (CC BY) · Texto: Reina-Valera 1909 (dominio público) · <button type="button" class="linkbtn" data-src>Fuentes y método</button></p>

  <footer class="credit">Hecho por Ismael Pérez Valdez</footer>
</div>
<dialog class="src" id="fuentes" aria-labelledby="srcTitle">
  <div class="src-head">
    <h2 id="srcTitle">Fuentes y método</h2>
    <button class="src-x" type="button" id="srcX" aria-label="Cerrar">×</button>
  </div>
  <div class="src-body">
    <p class="src-lead">Esta página ayuda a encontrar pasajes relacionados; no es una edición crítica ni un comentario. Para un trabajo formal, úsala como punto de partida y comprueba cada conexión en las fuentes que se indican abajo.</p>

    <h3>De dónde vienen las conexiones</h3>
    <p>De <a href="https://www.openbible.info/labs/cross-references/" target="_blank" rel="noopener noreferrer">OpenBible.info, «Cross References»</a> (licencia Creative Commons Attribution; versión de febrero de 2016). Se basan sobre todo en el <i>Treasury of Scripture Knowledge</i> (hacia 1830, dominio público), con votos iniciales tomados del Topical Bible y del Twitter Bible Search de OpenBible.info y votos posteriores de la comunidad del sitio. Los votos miden el respaldo que tiene una conexión entre los usuarios de ese sitio; no son una valoración académica.</p>

    <h3>Qué se hizo con ellas</h3>
    <ul>
      <li>El archivo trae 343,609 filas, con la numeración de capítulos y versículos de la King James.</li>
      <li>Se quitó 1 fila que apuntaba a un versículo que no existe en esa numeración.</li>
      <li>Se unieron 40,023 conexiones repetidas en sentido inverso (A→B y B→A), conservando la de más votos. La página las lee en ambos sentidos y no indica cuál texto cita al otro.</li>
      <li>Quedaron {f(C['n'])} conexiones entre capítulos distintos y {f(Q['n'])} dentro de un mismo capítulo (de 15,078 filas se quitaron 2,958 repetidas en sentido inverso y 66 cuyo rango incluye al propio versículo).</li>
      <li>Una conexión puede apuntar a un rango de versículos; en la lista se marca con «1–12 ↔». En el panel, el número pequeño de cada capítulo es la cantidad de referencias que lo unen con el seleccionado.</li>
    </ul>

    <h3>Etiquetas de coincidencia textual</h3>
    <p>Cada conexión se compara palabra por palabra en la Reina-Valera 1909 (sin distinguir mayúsculas ni acentos). Se busca el tramo más largo de palabras seguidas que los dos pasajes tienen en común. Cada palabra pesa más cuanto menos aparece en la Biblia (peso = ln de {f(st['totalRows'])} ÷ versículos de la RV1909 que la contienen): «y» o «de» casi no cuentan; «desamparado» cuenta mucho. La puntuación del tramo es la suma de sus pesos. Con eso:</p>
    <ul>
      <li><b>Texto paralelo</b>: al menos 4 palabras seguidas y puntuación de 20 o más. {f(C['paralelo'])} conexiones entre capítulos y {f(Q['paralelo'])} dentro de un mismo capítulo.</li>
      <li><b>Frase compartida</b>: al menos 3 palabras seguidas y puntuación de 12 o más. {f(C['frase'])} y {f(Q['frase'])}.</li>
      <li><b>Sin etiqueta</b>: el resto ({f(C['tema'])} y {f(Q['tema'])}).</li>
    </ul>
    <p><b>Lo que la etiqueta no dice.</b> No distingue cita, alusión ni eco, y no mide la importancia teológica de una conexión. Compara solo la RV1909: el Nuevo Testamento a menudo cita la Septuaginta (la traducción griega del Antiguo Testamento) y los dos testamentos se tradujeron por separado, así que una cita real puede quedar sin etiqueta (por ejemplo, Gn 2:24 ↔ Mt 19:5 y Sal 2:7 ↔ He 1:5). Al revés, las fórmulas repetidas («Josué hijo de Nun») pueden marcar frases compartidas que no son citas. En 70 conexiones cuyo rango pasa de {st['thresholds']['maxRows']} versículos solo se compararon los primeros {st['thresholds']['maxRows']}.</p>

    <h3>Texto de las citas</h3>
    <p>La Reina-Valera 1909, de dominio público, tomada del repositorio <a href="https://github.com/seven1m/open-bibles" target="_blank" rel="noopener noreferrer">open-bibles</a>, que la lista como dominio público, y cotejada con la edición de <a href="https://github.com/scrollmapper/bible_databases" target="_blank" rel="noopener noreferrer">scrollmapper</a>. Conserva la ortografía de 1909 y se quitaron las notas finales de las epístolas. La RV1909 numera distinto de la King James en unos pocos pasajes (Números 13 y 30, 1 Samuel 24, 1 Reyes 22, 1 Crónicas 21, 2 Crónicas 33, Job 38–40, Oseas 12, Jonás 2 y 2 Corintios 13): el texto se realineó con la numeración de la página, y si la RV1909 junta varios versículos en uno, se muestra el rango que abarca. En algunos finales de capítulo (ciertos salmos y epístolas) el corte entre dos versículos podría no coincidir del todo. Los enlaces abren la RVR1960 en BibleGateway; esa versión tiene derechos de autor, por eso solo se enlaza.</p>

    <h3>Para un trabajo formal</h3>
    <ul>
      <li>Contrasta las conexiones que uses con el aparato de referencias del <i>Novum Testamentum Graece</i> (Nestle-Aland, apéndice «Loci citati vel allegati») y con obras especializadas, como el <i>Commentary on the New Testament Use of the Old Testament</i> (Beale y Carson).</li>
      <li>Verifica el texto en hebreo y griego antes de apoyar un argumento en una coincidencia de palabras.</li>
      <li>Indica siempre la fuente de los datos y el texto bíblico que usaste.</li>
    </ul>

    <h3>Cómo citar</h3>
    <p class="src-cite" id="srcCite"></p>
    <p><button class="btn" type="button" id="srcCopy">Copiar cita</button> <span class="src-ver">Agrega la dirección en la que publiques esta página. Última actualización: 26 de noviembre de 2026.</span></p>
  </div>
</dialog>
<div class="sr" id="sr" aria-live="polite"></div>
"""
cut('  <details class="about">', '<script>\n(() => {', DIALOG)
# la marca <div class="sr"> ya va dentro de DIALOG; se verifica más abajo que no quede duplicada

# ---------------------------------------------------------------- JS: constantes y datos
rep("const GROUPS_SHORT = ['Pent.','Hist.','Poét.','Prof.','Evang.','Cartas','Ap.'];\n", "")
rep("""const FONT = 'system-ui, -apple-system, "Segoe UI", sans-serif';\n""", "")
rep("let rf, rt, rv, rr, cf, ct;\n", "let rf, rt, rv, rr, cf, ct;\nlet tk = new Uint16Array(0), qk = new Uint16Array(0), tipState = 'idle';   /* coincidencia textual de cada conexión: clase | palabras << 2 | inicio << 8 (0 = ninguna) */\n")
rep("  cf = new Uint16Array(nrefs); ct = new Uint16Array(nrefs);\n", "  cf = new Uint16Array(nrefs); ct = new Uint16Array(nrefs); tk = new Uint16Array(nrefs);\n")
rep("    qf = f; qt = t; qv = v; qr = r; qN = n; capState = 'ready';\n", "    qf = f; qt = t; qv = v; qr = r; qN = n; qk = new Uint16Array(n); capState = 'ready';\n")
rep("""/* ---------- agregado por pares de capítulos ---------- */""",
"""/* Etiquetas de coincidencia textual (archivo aparte y pequeño). Si no llega, la lista funciona sin ellas y lo avisa. */
function parseTipo(text) {
  try {
    if (text == null) throw new Error('sin datos');
    const bin = atob(text.trim()), n = bin.length, bytes = new Uint8Array(n);
    for (let i = 0; i < n; i++) bytes[i] = bin.charCodeAt(i);
    const dv = new DataView(bytes.buffer);
    if (n < 16 || dv.getUint32(0, true) !== 0x50495458) throw new Error('formato');   /* "XTIP" */
    const e1 = dv.getUint32(8, true), e2 = dv.getUint32(12, true);
    if (n !== 16 + 6 * (e1 + e2)) throw new Error('tamaño');
    let o = 16;
    for (const [arr, e, lim] of [[tk, e1, nrefs], [qk, e2, qN]]) {
      const idx = o, val = o + 4 * e; o = val + 2 * e;
      for (let i = 0; i < e; i++) {
        const p = dv.getUint32(idx + 4 * i, true), k = dv.getUint16(val + 2 * i, true);
        if (p >= lim) { if (arr === qk && capState !== 'ready') continue; throw new Error('datos'); }
        if (!(k & 3)) throw new Error('datos');
        arr[p] = k;
      }
    }
    tipState = 'ready';
  } catch (_) { tk.fill(0); qk.fill(0); tipState = 'error'; }
}

/* ---------- agregado por pares de capítulos ---------- */""")

# ---------------------------------------------------------------- JS: enlaces y colores
rep("""const HASH_RE = /^#(.+)-(\\d{1,3})(\\/lista)?$/;
const hashWantsLista = () => { const m = HASH_RE.exec(location.hash || ''); return !!(m && m[3]); };
""", """const HASH_RE = /^#([^/]+)-(\\d{1,3})(?:\\/[a-z]+)?$/;      /* #isaias-53 (también se entiende #isaias-53/lista de enlaces anteriores) */
""")
rep("""  tokens = { dark: g('--dark') === '1', ink: g('--ink'), ink2: g('--ink-2'), axis: g('--axis'), surface: g('--surface'), bookA: g('--book-a'), bookB: g('--book-b'), type: [g('--series-1'), g('--series-2'), g('--series-3')] };
  tokens.ramp = tokens.dark ? RAMP.slice().reverse() : RAMP.slice();
}
const colorFor = (type, maxVotes) => state.mode === 'tipo' ? tokens.type[type] : tokens.ramp[binOf(maxVotes)];
""", """  tokens = { dark: g('--dark') === '1' };
  tokens.ramp = tokens.dark ? RAMP.slice().reverse() : RAMP.slice();
}
""")

# ---------------------------------------------------------------- JS: se va el dibujo del diagrama; texto y leyenda nuevos
cut("/* ---------- geometría y dibujo ---------- */", "/* ---------- textos y leyenda ---------- */")
cut("function visiblePairs() {", "/* ---------- texto de las citas (Reina-Valera 1909, dominio público) ---------- */", r"""let viewCounts = [0, 0, 0];                              /* referencias de la consulta actual por tipo (con los votos mínimos; los tipos ocultos también cuentan) */
function renderPlotHead() {
  const v = minVotes();
  $('plotTitle').textContent = 'Tipo de conexión';
  $('plotSub').textContent = 'Con ' + (v === 1 ? '1 voto' : v + ' votos') + ' o más. Toca un tipo para mostrarlo u ocultarlo; el número es de referencias en esta consulta.';
  $('votesOut').textContent = v;
  $('votes').setAttribute('aria-valuetext', v === 1 ? '1 voto o más' : v + ' votos o más');
}
function updateLegendCounts() {
  document.querySelectorAll('#legend .chip').forEach((b) => { const n = b.querySelector('.n'); if (n) n.textContent = fmt(viewCounts[+b.dataset.t]); });
}
function renderLegend() {
  const box = $('legend'), hadFocus = box.contains(document.activeElement) ? document.activeElement.dataset.t : null;
  box.textContent = '';
  for (const t of TYPES) {
    const b = el('button', 'chip'); b.type = 'button'; b.dataset.t = String(t.id);
    b.setAttribute('aria-pressed', String(state.types[t.id]));
    b.title = t.title + (state.types[t.id] ? '. Clic para ocultar.' : '. Clic para mostrar.');
    const key = el('span', 'key');
    key.style.setProperty('--c', state.mode === 'tipo' ? 'var(--series-' + (t.id + 1) + ')' : 'var(--ink-2)');
    b.append(key, el('span', null, t.name), el('span', 'n', fmt(viewCounts[t.id])));
    b.addEventListener('click', () => {
      state.types[t.id] = !state.types[t.id];
      if (!state.types.some(Boolean)) state.types[t.id] = true;
      nbCache.clear(); renderLegend(); renderPanel(); refreshView();
      const nb = box.querySelector('.chip[data-t="' + t.id + '"]'); if (nb) nb.focus();
    });
    box.append(b);
  }
  if (state.mode === 'fuerza') {
    const sc = el('div', 'scale');
    sc.append(el('span', 't', 'Votos de la mejor referencia'));
    tokens.ramp.forEach((col, k) => {
      const sw = el('div', 'sw'); const i = el('i'); i.style.background = col;
      sw.append(i, el('span', null, BIN_LABELS[k])); sc.append(sw);
    });
    box.append(sc);
  }
  if (hadFocus != null) { const nb = box.querySelector('.chip[data-t="' + hadFocus + '"]'); if (nb) nb.focus(); }
}

""")

# ---------------------------------------------------------------- JS: ventana de texto (coincidencia) y teclas
rep("""  if (!ready) vtip.append(el('p', 'vmsg', vstate === 'error' ? 'No se pudo cargar el texto. Usa el enlace para leer el pasaje en la RVR1960.' : 'Cargando el texto…'));
""", """  if (!ready) vtip.append(el('p', 'vmsg', vstate === 'error' ? 'No se pudo cargar el texto. Usa el enlace para leer el pasaje en la RVR1960.' : 'Cargando el texto…'));
  if (ready && tipState === 'ready' && a.dataset.of !== undefined) vtip.append(coinBlock(+a.dataset.ok, +a.dataset.of));
""")
rep("e.target.closest('input, select, textarea, [contenteditable], #plot')", "e.target.closest('input, select, textarea, [contenteditable]')")
rep("""const HINT_TOUCH = 'Toca una cita para leerla (Reina-Valera 1909).';""", r"""/* Etiqueta de coincidencia textual: k = clase | palabras << 2 | inicio << 8 (la frase es la que empieza en la palabra «inicio» del versículo fv) */
const OVW = /[\p{L}\p{N}]+/gu;
const ovPhrase = (k, fv) => ((rowAt(fv).text.match(OVW) || []).slice(k >> 8, (k >> 8) + ((k >> 2) & 63))).join(' ');
function tagFor(k) {
  const c = k & 3, t = el('span', 'ls-k k' + c, c === 2 ? 'paralelo' : 'frase');
  t.title = (c === 2 ? 'Texto paralelo: ' : 'Frase compartida: ') + plural((k >> 2) & 63, 'palabra seguida', 'palabras seguidas') + ' en común en la RV1909. Toca la cita para ver cuáles.';
  return t;
}
function coinBlock(k, fv) {
  const c = k & 3, p = el('p', 'vcoin');
  if (!c) { p.textContent = 'Sin coincidencia textual notable en la RV1909 (puede ser tema, contexto o una cita con otras palabras).'; return p; }
  p.append(el('b', null, c === 2 ? 'Texto paralelo' : 'Frase compartida'),
    document.createTextNode(' · ' + plural((k >> 2) & 63, 'palabra seguida', 'palabras seguidas') + ': «' + ovPhrase(k, fv) + '»'));
  return p;
}
const HINT_TOUCH = 'Toca una cita para leerla (Reina-Valera 1909).';""")

# ---------------------------------------------------------------- JS: panel
rep("""    pairCites(a1, a2);
    pair.append(a1, el('span', 'ar', '↔'), a2);
    const vt = el('span', 'v'); vt.append(el('b', null, fmt(rv[i])), document.createTextNode(rv[i] === 1 ? ' voto' : ' votos'));
""", """    pairCites(a1, a2);
    for (const q of [a1, a2]) { q.dataset.ok = String(tk[i]); q.dataset.of = String(rf[i]); }
    pair.append(a1, el('span', 'ar', '↔'), a2);
    const vt = el('span', 'v'); vt.append(el('b', null, fmt(rv[i])), document.createTextNode(rv[i] === 1 ? ' voto' : ' votos'));
    if (tipState === 'ready' && (tk[i] & 3)) vt.append(tagFor(tk[i]));
""")
cut("/* ---------- tabla ---------- */", "/* ---------- lista de conexiones del capítulo, agrupada por versículo ---------- */")
rep("const refreshView = () => { if (state.view === 'tabla') renderTable(); else if (isListy(state.view)) scheduleLista(); };",
    "const refreshView = () => { if (isListy(state.view)) scheduleLista(); };")
rep("const ls = { sort: 'votos', book: -1, cur: null };", "const ls = { sort: 'votos', book: -1, ov: 0, cur: null };   /* ov: 0 todas, 1 con coincidencia textual, 2 solo textos paralelos */")

# ---------------------------------------------------------------- JS: referencias de los pasajes y del capítulo
cut("function pasItems(blocks) {", "function runPassages(text, opts) {", r"""function pasItems(blocks) {
  const minV = minVotes(), mask = new Uint8Array(TOTAL);
  for (const b of blocks) mask.fill(1, b.v0, b.v1 + 1);
  const pre = new Int32Array(TOTAL + 1), nxt = new Int32Array(TOTAL + 1);
  for (let i = 0; i < TOTAL; i++) pre[i + 1] = pre[i] + mask[i];
  nxt[TOTAL] = -1; for (let i = TOTAL - 1; i >= 0; i--) nxt[i] = mask[i] ? i : nxt[i + 1];
  const out = [];
  for (let i = 0; i < nrefs; i++) {
    if (rv[i] < minV) continue;
    const a = rf[i], b0 = rt[i], e = Math.min(TOTAL - 1, b0 + rr[i]);
    const fromHit = mask[a] === 1, toHit = pre[e + 1] - pre[b0] > 0;
    if (!fromHit && !toHit) continue;
    const ty = typeOf(cf[i], ct[i]);
    if (fromHit) out.push({ g: a, mv: a, mx: 0, ov: b0, ox: rr[i], oc: ct[i], votes: rv[i], type: ty, k: tk[i], kf: a });
    if (toHit) out.push({ g: nxt[b0], mv: b0, mx: rr[i], ov: a, ox: 0, oc: cf[i], votes: rv[i], type: ty, k: tk[i], kf: a });
  }
  for (let i = 0; i < qN; i++) {                        /* dentro de un mismo capítulo */
    if (qv[i] < minV) continue;
    const a = qf[i], b0 = qt[i], e = Math.min(TOTAL - 1, b0 + qr[i]);
    const fromHit = mask[a] === 1, toHit = pre[e + 1] - pre[b0] > 0;
    if (!fromHit && !toHit) continue;
    const ch = verseChap[a], ty = typeOf(ch, ch);
    if (fromHit) out.push({ g: a, mv: a, mx: 0, ov: b0, ox: qr[i], oc: ch, votes: qv[i], type: ty, same: true, k: qk[i], kf: a });
    if (toHit) out.push({ g: nxt[b0], mv: b0, mx: qr[i], ov: a, ox: 0, oc: ch, votes: qv[i], type: ty, same: true, k: qk[i], kf: a });
  }
  return out;
}
""")
cut("function listItems(c) {", "/* fila de la RV1909 que contiene al versículo v", r"""function listItems(c) {
  const minV = minVotes(), out = [];
  for (let i = 0; i < nrefs; i++) {
    if (rv[i] < minV) continue;
    const a = cf[i], b = ct[i];
    if (a !== c && b !== c) continue;
    const mine = a === c, ov = mine ? rt[i] : rf[i];
    out.push({ mv: mine ? rf[i] : rt[i], mx: mine ? 0 : rr[i], ov, ox: mine ? rr[i] : 0, oc: verseChap[ov], votes: rv[i], type: typeOf(a, b), k: tk[i], kf: rf[i] });
  }
  /* dentro del mismo capítulo: la conexión aparece bajo sus dos versículos */
  for (let i = 0; i < qN; i++) {
    if (qv[i] < minV || verseChap[qf[i]] !== c) continue;
    const ty = typeOf(c, c);
    out.push({ mv: qf[i], mx: 0, ov: qt[i], ox: qr[i], oc: c, votes: qv[i], type: ty, same: true, k: qk[i], kf: qf[i] });
    out.push({ mv: qt[i], mx: qr[i], ov: qf[i], ox: 0, oc: c, votes: qv[i], type: ty, same: true, k: qk[i], kf: qf[i] });
  }
  return out;
}
""")
rep("""  a.classList.add('ls-ref');
  a.style.setProperty('--c', cssColorFor(it.type, it.votes));
  a.append(el('small', null, fmt(it.votes)), el('span', 'sr', it.votes === 1 ? ' voto' : ' votos'));
""", """  a.classList.add('ls-ref');
  a.dataset.ok = String(it.k || 0); a.dataset.of = String(it.kf);     /* coincidencia textual y versículo del que se toma la frase */
  a.style.setProperty('--c', cssColorFor(it.type, it.votes));
  a.append(el('small', null, fmt(it.votes)), el('span', 'sr', it.votes === 1 ? ' voto' : ' votos'));
  if (tipState === 'ready' && ((it.k || 0) & 3)) a.append(tagFor(it.k));
""")

# ---------------------------------------------------------------- JS: renderLista
rep("""    $('lsNote').hidden = true; sb.append(new Option('Todos los libros', '-1'));
    syncCopy(); return;""", """    $('lsNote').hidden = true; $('lsTagNote').hidden = true; sb.append(new Option('Todos los libros', '-1'));
    viewCounts = [0, 0, 0]; updateLegendCounts();
    syncCopy(); return;""")
rep("""  const all = pasMode ? pasItems(pas.blocks) : listItems(c);
""", """  const raw = pasMode ? pasItems(pas.blocks) : listItems(c), tipOn = tipState === 'ready';
  viewCounts = [0, 0, 0]; for (const it of raw) viewCounts[it.type]++;
  updateLegendCounts();
  $('ovBox').hidden = !tipOn; $('lsTagNote').hidden = !tipOn;
  if (!tipOn && ls.ov) { ls.ov = 0; $('lov-0').checked = true; }
  const all = raw.filter((it) => state.types[it.type] && (ls.ov === 0 || ((it.k || 0) & 3) >= ls.ov));
""")
rep("""  const nSame = items.reduce((k, it) => k + (it.same ? 1 : 0), 0), sameTxt = nSame ? ' (' + fmt(nSame) + ' dentro del mismo capítulo)' : '';
""", """  const nSame = items.reduce((k, it) => k + (it.same ? 1 : 0), 0), sameTxt = nSame ? ' (' + fmt(nSame) + ' dentro del mismo capítulo)' : '';
  const nCo = tipOn ? items.reduce((k, it) => k + (((it.k || 0) & 3) ? 1 : 0), 0) : 0;
  const coTxt = !tipOn ? '' : ls.ov === 1 ? ' · solo con coincidencia textual' : ls.ov === 2 ? ' · solo textos paralelos' : nCo ? ' · ' + fmt(nCo) + ' con coincidencia textual' : '';
""")
rep("""    $('lsSub').textContent = plural(items.length, 'referencia', 'referencias') + ' con ' + vtxt + ' o más' + inBook + sameTxt + ' · '
      + plural(nv, 'versículo', 'versículos') + (none ? ' (' + fmt(none) + ' sin conexiones)' : '');""",
    """    $('lsSub').textContent = plural(items.length, 'referencia', 'referencias') + ' con ' + vtxt + ' o más' + inBook + sameTxt + coTxt + ' · '
      + plural(nv, 'versículo', 'versículos') + (none ? ' (' + fmt(none) + ' sin conexiones)' : '');""")
rep("""    $('lsSub').textContent = plural(items.length, 'referencia', 'referencias') + ' con ' + vtxt + ' o más' + inBook + sameTxt
      + ' · ' + fmt(keys.length)""", """    $('lsSub').textContent = plural(items.length, 'referencia', 'referencias') + ' con ' + vtxt + ' o más' + inBook + sameTxt + coTxt
      + ' · ' + fmt(keys.length)""")
rep("""      capState === 'error' ? 'No se pudieron cargar las conexiones dentro de un mismo capítulo; se muestran las demás.' : ''].filter(Boolean).join(' ');""",
    """      capState === 'error' ? 'No se pudieron cargar las conexiones dentro de un mismo capítulo; se muestran las demás.' : '',
      tipState === 'error' ? 'No se pudieron cargar las etiquetas de coincidencia textual; la lista funciona sin ellas.' : ''].filter(Boolean).join(' ');""")

# ---------------------------------------------------------------- JS: copiar la lista
rep("""    else for (const it of arr) out.push('  • ' + refText(it.ov, it.ox) + ' (' + it.votes + (it.votes === 1 ? ' voto' : ' votos') + (it.mx > 0 ? '; abarca ' + refText(it.mv, it.mx) : '') + '): ' + passageText(it.ov, it.ox));""",
    """    else for (const it of arr) {
      const c = tipState === 'ready' ? (it.k || 0) & 3 : 0;
      out.push('  • ' + refText(it.ov, it.ox) + ' (' + it.votes + (it.votes === 1 ? ' voto' : ' votos') + (it.mx > 0 ? '; abarca ' + refText(it.mv, it.mx) : '')
        + (c ? '; ' + (c === 2 ? 'texto paralelo' : 'frase compartida') + ': «' + ovPhrase(it.k, it.kf) + '»' : '') + '): ' + passageText(it.ov, it.ox));
    }""")
rep("""    + (ls.book >= 0 ? ' · solo ' + BOOKS[ls.book][0] : ''), ''];""", """    + (ls.book >= 0 ? ' · solo ' + BOOKS[ls.book][0] : '') + (ls.ov === 1 ? ' · solo con coincidencia textual' : ls.ov === 2 ? ' · solo textos paralelos' : ''), ''];""")
rep("""  out.push('Texto: Reina-Valera 1909 (dominio público). Conexiones: OpenBible.info (CC BY).');""",
    """  out.push('Texto: Reina-Valera 1909 (dominio público). Conexiones: OpenBible.info (CC BY). Coincidencia textual: cálculo propio sobre la RV1909 (ver «Fuentes y método»).');""")
rep("""  $('lsBook').addEventListener('change', () => { ls.book = +$('lsBook').value; renderLista(); });""",
    """document.querySelectorAll('input[name="lov"]').forEach((r) => r.addEventListener('change', () => { if (r.checked) { ls.ov = +r.value; renderLista(); } }));
  $('lsBook').addEventListener('change', () => { ls.book = +$('lsBook').value; renderLista(); });""")

# ---------------------------------------------------------------- JS: selección, controles, vistas, arranque
rep("  syncSelects(); renderPanel(); scheduleTop();\n", "  syncSelects(); renderPanel();\n")
cut("/* ---------- interacción en el diagrama ---------- */", "/* ---------- controles ---------- */")
rep("""  wireLista(); wirePasajes();
""", """  wireLista(); wirePasajes(); wireSources();
""")
rep("""    aggregate(minVotes()); renderPlotHead(); renderLegend(); renderPanel(); scheduleArcs(); scheduleTop();
    refreshView();""", """    aggregate(minVotes()); renderPlotHead(); renderPanel();
    refreshView();""")
rep("""    renderLegend(); drawArcs(); drawTop(); renderPanel(); refreshView();
  }));""", """    renderLegend(); renderPanel(); refreshView();
  }));""")
rep("""    ls.sort = 'votos'; ls.book = -1; $('lsort-votos').checked = true;
    aggregate(minVotes()); setView(DEFAULTS.view, true);
    renderPlotHead(); renderLegend(); drawArcs();""", """    ls.sort = 'votos'; ls.book = -1; ls.ov = 0; $('lsort-votos').checked = true; $('lov-0').checked = true;
    aggregate(minVotes()); setView(DEFAULTS.view, true);
    renderPlotHead(); renderLegend();""")
cut("function setView(v, silent, noHash) {", "const defaultChapter = ", r"""function setView(v, silent, noHash) {
  if (!isListy(v)) v = DEFAULTS.view;
  state.view = v;
  const radio = document.querySelector('input[name="vw"][value="' + v + '"]'); if (radio) radio.checked = true;
  $('listArea').hidden = false;
  $('psForm').hidden = v !== 'pasajes';
  $('toolbar').classList.toggle('is-pas', v === 'pasajes');   /* en «Pasajes» sobran «Ir a un pasaje», Libro y Capítulo */
  hideVtip();
  renderLista(); renderPlotHead();
  if (!noHash) syncHash();
}
function syncHash() {
  try {
    const h = state.view === 'pasajes' ? (pas.blocks.length ? '#pasajes/' + pasHash(pas.blocks) : '#pasajes') : '#' + slug(state.sel);
    if (location.hash !== h) location.replace(h);
  } catch (e) { /* sin hash */ }
}
""")
cut("/* ---------- arranque ---------- */", "/* El texto (unos 4 MB) se baja en segundo plano", r"""/* ---------- fuentes y método ---------- */
function openSources() {
  const dlg = $('fuentes');
  hideVtip();
  const hoy = new Date().toLocaleDateString('es-MX', { day: 'numeric', month: 'long', year: 'numeric' });
  $('srcCite').textContent = 'Pérez Valdez, I. Conexiones de la Biblia [herramienta web]. Conexiones: OpenBible.info, Cross References (CC BY), versión de febrero de 2016, basadas en el Treasury of Scripture Knowledge. Texto y coincidencia textual: Reina-Valera 1909. Consultado el ' + hoy + '.';
  if (dlg.showModal) { if (!dlg.open) dlg.showModal(); } else dlg.setAttribute('open', '');
}
function closeSources() { const dlg = $('fuentes'); if (dlg.close) dlg.close(); else dlg.removeAttribute('open'); }
function wireSources() {
  const dlg = $('fuentes');
  document.querySelectorAll('[data-src]').forEach((b) => b.addEventListener('click', openSources));
  $('srcX').addEventListener('click', closeSources);
  dlg.addEventListener('click', (e) => { if (e.target === dlg) closeSources(); });     /* clic en el fondo */
  dlg.addEventListener('close', () => { if (location.hash === '#fuentes') syncHash(); });
  $('srcCopy').addEventListener('click', async () => {
    const b = $('srcCopy'), t = $('srcCite').textContent;
    if (await copyText(t)) { b.textContent = 'Copiada ✓'; setTimeout(() => { b.textContent = 'Copiar cita'; }, 2200); }
    else { const r = document.createRange(); r.selectNodeContents($('srcCite')); const sel = getSelection(); sel.removeAllRanges(); sel.addRange(r); b.textContent = 'Selecciona y copia'; }
  });
}

/* ---------- arranque ---------- */
async function init() {
  buildStaticUi();
  $('plotSub').textContent = 'Cargando 288,507 referencias…';
  const capText = fetch('data/refs-cap.b64.txt').then((r) => (r.ok ? r.text() : null)).catch(() => null);     /* en paralelo */
  const tipText = fetch('data/refs-tipo.b64.txt').then((r) => (r.ok ? r.text() : null)).catch(() => null);
  try { await loadData(); } catch (err) {
    $('plotTitle').textContent = 'No se pudieron cargar los datos';
    $('plotSub').textContent = 'Recarga la página. Si sigue igual, los datos no se pudieron cargar (' + err.message + ').';
    return;
  }
  parseSameChapter(await capText);
  parseTipo(await tipText);
  readTokens();
  aggregate(minVotes());
  wireCites();
  /* el enlace manda: #pasajes/… o #capítulo (p. ej. #isaias-53); sin enlace, «Pasajes» con la última consulta (o una de ejemplo) */
  const wantSrc = location.hash === '#fuentes';
  const pasText = pasHashText();
  const fromHash = pasText === null ? parseHash() : -1;
  const startView = pasText !== null ? 'pasajes' : fromHash >= 0 ? 'lista' : DEFAULTS.view;
  let saved = '';
  try { saved = localStorage.getItem(PAS_KEY) || ''; } catch (_) { /* sin almacenamiento */ }
  let pr = parsePassages(pasText || saved || PAS_DEFAULT);
  if (pasText && pr.errors.length) $('psMsg').textContent = pr.errors.join(' ');
  if (!pr.blocks.length) pr = parsePassages(PAS_DEFAULT);
  pas.blocks = pr.blocks; pas.text = pasLabel(pr.blocks); $('psIn').value = pas.text;
  state.sel = fromHash >= 0 ? fromHash : (startView === 'pasajes' ? verseChap[pas.blocks[0].v0] : defaultChapter());
  ready = true;
  renderPlotHead(); renderLegend();
  select(state.sel, { noHash: true });
  setView(startView, true, !location.hash || wantSrc);
  if (wantSrc) openSources();
  const retheme = () => { readTokens(); renderLegend(); renderPanel(); renderLista(); };
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', retheme);
  new MutationObserver(retheme).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  window.addEventListener('hashchange', () => {
    if (location.hash === '#fuentes') { openSources(); return; }
    const pt = pasHashText();
    if (pt !== null) {
      const r = pt ? parsePassages(pt) : null, canon = r && r.blocks.length ? pasLabel(r.blocks) : '';
      if (canon && canon !== pas.text) runPassages(canon);
      else if (state.view !== 'pasajes') setView('pasajes', true);
      return;
    }
    const c = parseHash(); if (c < 0) return;
    if (c !== state.sel) select(c, { noHash: true });
    if (state.view !== 'lista') setView('lista', true);
  });
  prefetchVerseText();
}
""")
open(DST, 'w', encoding='utf-8').write(s)
print('ok', len(s))
