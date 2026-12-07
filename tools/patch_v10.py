#!/usr/bin/env python3
# v10: sobre el borrador v9 (sin Mapa ni Ranking), cambia las etiquetas «frase/paralelo» por la clasificación
# cita · paralelo · eco verbal · temática (data/refs-clase.b64.txt), con filtro, palabras resaltadas y método nuevo.
# Aplicar UNA sola vez: index.v9_draft.html -> build/index.html (cada reemplazo exige exactamente una coincidencia).
import json, re
SRC = '../index.v9_draft.html'
DST = '../build/index.html'
st = json.load(open('./kinds/clase_stats.json'))
s = open(SRC, encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, (n, count, old[:100])
    s = s.replace(old, new)

def cut(a, b, new=''):
    global s
    assert s.count(a) == 1, ('inicio', s.count(a), a[:80])
    i = s.index(a); j = s.index(b, i)
    s = s[:i] + new + s[j:]

f = lambda x: f'{x:,}'
C, Q, K = st['cross'], st['same'], st['known']
COMMON = ' '.join(st['common'])
assert len(st['common']) == 54 and "'" not in COMMON

# ---------------------------------------------------------------- CSS
rep(""".ls-k.k2 { background: var(--ink); border-color: var(--ink); color: var(--surface); }
""", """.ls-k.k2, .ls-k.k3 { background: var(--ink); border-color: var(--ink); color: var(--surface); }
.ls-k.k1 { border-style: dashed; }
.legend .lg-t { margin-right: 2px; color: var(--ink-2); font-size: 12.5px; }
.legend + .legend { padding-top: 0; }
.legend[hidden] { display: none; }
.chip .km { width: 16px; height: 9px; border: 1px solid var(--ink); border-radius: 999px; }
.chip .km.k3, .chip .km.k2 { background: var(--ink); }
.chip .km.k1 { border-style: dashed; }
.vtip mark.hl { padding: 0 1px; border-radius: 3px; background: rgba(250, 190, 40, 0.38); color: inherit; }
""")
rep("""  .legend { gap: 6px 8px; }""", """  .legend { gap: 6px 8px; }
  .legend .lg-t { flex-basis: 100%; }""")

# ---------------------------------------------------------------- HTML
rep("Cada conexión indica si los dos textos comparten palabras.",
    "Cada conexión se clasifica como cita, paralelo, eco verbal o temática según las palabras que comparten los dos textos.")
rep("""      <div class="legend" id="legend" role="group" aria-label="Tipos de conexión (toca uno para mostrarlo u ocultarlo)"></div>
""", """      <div class="legend" id="legend" role="group" aria-label="Testamentos (toca uno para mostrarlo u ocultarlo)"></div>
      <div class="legend" id="kinds" role="group" aria-label="Relación entre los textos (toca una para mostrarla u ocultarla)" hidden></div>
""")
cut('          <p class="ls-hint ls-tags" id="lsTagNote" hidden>', '        </div>\n        <div class="ls-ctl"',
    """          <p class="ls-hint ls-tags" id="lsTagNote" hidden><span class="ls-k k3">cita</span> el Nuevo Testamento reproduce palabras del Antiguo · <span class="ls-k k2">paralelo</span> casi las mismas palabras · <span class="ls-k k1">eco</span> comparten palabras poco comunes · sin etiqueta: relación temática. Es un cálculo automático sobre la Reina-Valera 1909. <button type="button" class="linkbtn" data-src>Cómo se calcula</button></p>
""")
cut('          <fieldset class="field" id="ovBox" hidden>', '          <div class="field"><label for="lsBook">Libro</label>')

# ---------------------------------------------------------------- cuadro «Fuentes y método»
pct = lambda a, b: round(100 * a / b)
METHOD = f"""    <h3>Cita, paralelo, eco verbal o temática</h3>
    <p>Cada conexión se clasifica de forma automática comparando las palabras de los dos textos en la Reina-Valera 1909. No se distinguen mayúsculas ni acentos, y se toman como iguales las formas que empiezan con las mismas cinco letras («llamará» y «llamarás»). Cada palabra pesa más cuanto más rara es en la Biblia; las 54 más frecuentes («y», «de», «Jehová», «tierra»…) casi no cuentan. Si una conexión abarca muchos versículos, se compara por tramos de hasta tres y se toma el mejor.</p>
    <ul>
      <li><b>Cita</b> (solo entre el AT y el NT). Hay dos casos. En el primero, el versículo del NT trae una fórmula como «escrito está», «para que se cumpliese» o «dice el Señor» seguida de dos puntos, y lo que sigue se parece a este texto del AT más que a los demás textos unidos a ese versículo (o al menos llega al 80&nbsp;% del mejor). En el segundo, los dos textos coinciden casi palabra por palabra. {f(C[3])} conexiones.</li>
      <li><b>Paralelo</b> (dentro de un mismo testamento): casi las mismas palabras y en el mismo orden, en al menos el 45&nbsp;% del texto más corto (cada palabra cuenta según su peso). Son relatos paralelos (los Evangelios; Samuel y Reyes con Crónicas), textos repetidos o fórmulas. {f(C[2])} conexiones entre capítulos y {f(Q[2])} dentro de un mismo capítulo.</li>
      <li><b>Eco verbal</b>: comparten una expresión poco común (tres palabras seguidas que aparecen en muy pocos versículos) o varias palabras poco comunes. Puede ser una alusión intencional o solo vocabulario parecido; el cálculo no lo distingue. {f(C[1])} y {f(Q[1])}.</li>
      <li><b>Temática</b>: el resto ({f(C[0])} y {f(Q[0])}). La relación es de tema, de contexto o de una sola palabra clave, según quienes compilaron las referencias.</li>
    </ul>
    <p><b>Cómo se comprobó.</b> Con una lista de control de {K['citas']['n']} citas del AT en el NT ampliamente reconocidas: {K['citas']['porClase'][3]} quedaron como «Cita», {K['citas']['porClase'][1]} como «Eco verbal» y {K['citas']['porClase'][0]} como «Temática». Con {K['paralelos']['n']} pasajes paralelos conocidos: {K['paralelos']['porClase'][2]} como «Paralelo» y {K['paralelos']['porClase'][1]} como «Eco verbal». También se revisaron a mano muestras al azar de cada clase. La mayoría de las etiquetas «Cita» y «Paralelo» eran correctas; los errores típicos son un texto vecino del que en realidad se cita y fórmulas que se repiten.</p>
    <p><b>Lo que la clasificación no dice.</b> No mide la importancia teológica de una conexión ni la intención del autor. Una cita real puede quedar como «Eco verbal» o «Temática» cuando la RV1909 tradujo con palabras distintas el pasaje del AT y su cita en el NT (el NT suele citar la Septuaginta); por ejemplo, Mateo 4:7 y Deuteronomio 6:16. Para que puedas juzgar por ti mismo, la ventana de cada cita resalta las palabras poco comunes que comparten los dos textos.</p>

"""
cut('    <h3>Etiquetas de coincidencia textual</h3>', '    <h3>Texto de las citas</h3>', METHOD)

# ---------------------------------------------------------------- JS: datos
rep("let tk = new Uint16Array(0), qk = new Uint16Array(0), tipState = 'idle';   /* coincidencia textual de cada conexión: clase | palabras << 2 | inicio << 8 (0 = ninguna) */",
    "let tk = new Uint8Array(0), qk = new Uint8Array(0), tipState = 'idle';   /* clase de cada conexión: 0 temática, 1 eco verbal, 2 paralelo, 3 cita */")
rep("tk = new Uint16Array(nrefs);", "tk = new Uint8Array(nrefs);")
rep("qk = new Uint16Array(n); capState = 'ready';", "qk = new Uint8Array(n); capState = 'ready';")
cut("/* Etiquetas de coincidencia textual (archivo aparte y pequeño).", "/* ---------- agregado por pares de capítulos ---------- */", r"""/* Clase de cada conexión (archivo aparte y pequeño: 2 bits por conexión, primero las de capítulos distintos y luego las del
   mismo capítulo, en el orden de refs y refs-cap). Si no llega, la lista funciona sin etiquetas y lo avisa. */
function parseClase(text) {
  try {
    if (text == null) throw new Error('sin datos');
    const bin = atob(text.trim()), n = bin.length, bytes = new Uint8Array(n);
    for (let i = 0; i < n; i++) bytes[i] = bin.charCodeAt(i);
    const dv = new DataView(bytes.buffer);
    if (n < 16 || dv.getUint32(0, true) !== 0x534c4358 || dv.getUint16(4, true) !== 1) throw new Error('formato');   /* "XCLS" v1 */
    const n1 = dv.getUint32(8, true), n2 = dv.getUint32(12, true);
    if (n1 !== nrefs || n !== 16 + Math.ceil((n1 + n2) / 4) || (capState === 'ready' && n2 !== qN)) throw new Error('tamaño');
    const get = (j) => (bytes[16 + (j >> 2)] >> (2 * (j & 3))) & 3;
    for (let i = 0; i < n1; i++) tk[i] = get(i);
    if (capState === 'ready') for (let i = 0; i < n2; i++) qk[i] = get(n1 + i);
    tipState = 'ready';
  } catch (_) { tk.fill(0); qk.fill(0); tipState = 'error'; }
}

""")

# ---------------------------------------------------------------- JS: estado y cabecera con dos filas de filtros
rep("types: [true, true, true], mode: DEFAULTS.mode, view: DEFAULTS.view };",
    "types: [true, true, true], kinds: [true, true, true, true], mode: DEFAULTS.mode, view: DEFAULTS.view };")
rep("""  $('plotTitle').textContent = 'Tipo de conexión';
  $('plotSub').textContent = 'Con ' + (v === 1 ? '1 voto' : v + ' votos') + ' o más. Toca un tipo para mostrarlo u ocultarlo.';""",
    """  $('plotTitle').textContent = 'Qué conexiones mostrar';
  $('plotSub').textContent = 'Con ' + (v === 1 ? '1 voto' : v + ' votos') + ' o más. Toca una opción para mostrarla u ocultarla; el número es de referencias en esta consulta.';""")
rep("""function updateLegendCounts() {
  document.querySelectorAll('#legend .chip').forEach((b) => { const n = b.querySelector('.n'); if (n) n.textContent = fmt(viewCounts[+b.dataset.t]); });
}""", """function updateLegendCounts() {
  document.querySelectorAll('#legend .chip').forEach((b) => { const n = b.querySelector('.n'); if (n) n.textContent = fmt(viewCounts[+b.dataset.t]); });
  document.querySelectorAll('#kinds .chip').forEach((b) => { const n = b.querySelector('.n'); if (n) n.textContent = fmt(kindCounts[+b.dataset.k]); });
}
/* Relación entre los dos textos: se calcula fuera de la página (ver «Fuentes y método») y aquí solo se muestra y se filtra */
const KINDS = [
  { id: 3, name: 'Cita', tag: 'cita', plural: 'citas', txt: 'el Nuevo Testamento reproduce palabras de este texto del Antiguo.' },
  { id: 2, name: 'Paralelo', tag: 'paralelo', plural: 'paralelos', txt: 'los dos textos dicen casi lo mismo: relato paralelo, texto repetido o fórmula.' },
  { id: 1, name: 'Eco verbal', tag: 'eco', plural: 'ecos verbales', txt: 'comparten palabras o una expresión poco común. Puede ser una alusión o solo vocabulario parecido.' },
  { id: 0, name: 'Temática', tag: '', plural: 'temáticas', txt: 'no comparten palabras suficientes; la relación es de tema o de contexto.' }
];
const KBY = []; for (const k of KINDS) KBY[k.id] = k;
let kindCounts = [0, 0, 0, 0];
const joinY = (a) => (a.length > 1 ? a.slice(0, -1).join(', ') + ' y ' + a[a.length - 1] : a.join(''));
const kindsFilterText = () => (tipState === 'ready' && !state.kinds.every(Boolean) ? 'solo ' + joinY(KINDS.filter((k) => state.kinds[k.id]).map((k) => k.plural)) : '');
function renderKinds() {
  const box = $('kinds'), hadFocus = box.contains(document.activeElement) ? document.activeElement.dataset.k : null;
  box.textContent = '';
  box.hidden = tipState !== 'ready';
  if (box.hidden) return;
  box.append(el('span', 'lg-t', 'Relación entre los textos'));
  for (const k of KINDS) {
    const b = el('button', 'chip'); b.type = 'button'; b.dataset.k = String(k.id);
    b.setAttribute('aria-pressed', String(state.kinds[k.id]));
    b.title = k.name + ': ' + k.txt + (state.kinds[k.id] ? ' Clic para ocultar.' : ' Clic para mostrar.');
    if (k.tag) b.append(el('span', 'km k' + k.id));
    b.append(el('span', null, k.name), el('span', 'n', fmt(kindCounts[k.id])));
    b.addEventListener('click', () => {
      state.kinds[k.id] = !state.kinds[k.id];
      if (!state.kinds.some(Boolean)) state.kinds[k.id] = true;
      renderKinds(); refreshView();
      const nb = box.querySelector('.chip[data-k="' + k.id + '"]'); if (nb) nb.focus();
    });
    box.append(b);
  }
  if (hadFocus != null) { const nb = box.querySelector('.chip[data-k="' + hadFocus + '"]'); if (nb) nb.focus(); }
}""")
rep("""  const box = $('legend'), hadFocus = box.contains(document.activeElement) ? document.activeElement.dataset.t : null;
  box.textContent = '';
  for (const t of TYPES) {""", """  const box = $('legend'), hadFocus = box.contains(document.activeElement) ? document.activeElement.dataset.t : null;
  box.textContent = '';
  box.append(el('span', 'lg-t', 'Testamentos'));
  for (const t of TYPES) {""")
rep("""  if (hadFocus != null) { const nb = box.querySelector('.chip[data-t="' + hadFocus + '"]'); if (nb) nb.focus(); }
}""", """  if (hadFocus != null) { const nb = box.querySelector('.chip[data-t="' + hadFocus + '"]'); if (nb) nb.focus(); }
  renderKinds();
}""")

# ---------------------------------------------------------------- JS: ventana (clase + palabras en común resaltadas)
rep("""  if (vstate === 'ready' && tipState === 'ready' && a.dataset.of !== undefined) vtip.append(coinBlock(+a.dataset.ok, +a.dataset.of));   /* coincidencia textual, siempre a la vista */
""", """  const coin = vstate === 'ready' && tipState === 'ready' && a.dataset.k !== undefined ? el('p', 'vcoin') : null;   /* clase de la conexión, siempre a la vista */
  if (coin) vtip.append(coin);
""")
rep("""  const ready = vstate === 'ready';
  parts.forEach((q, i) => {""", """  const ready = vstate === 'ready', blks = [];
  parts.forEach((q, i) => {""")
rep("""    if (ready) d.append(q.own && q.x > 0 ? buildVerses(q.v, q.x, 3, 360) : buildVerses(q.v, q.x));
    vtip.append(d);
  });""", """    if (ready) d.append(q.own && q.x > 0 ? buildVerses(q.v, q.x, 3, 360) : buildVerses(q.v, q.x));
    vtip.append(d); blks.push(d);
  });
  if (coin) {
    const k = KBY[+a.dataset.k] || KBY[0], nh = ready && blks.length === 2 ? markShared(blks[0], blks[1]) : 0;
    coin.append(el('b', null, k.name), document.createTextNode(' · ' + k.txt + (nh ? ' Palabras en común resaltadas.' : '')));
  }""")
cut("/* Etiqueta de coincidencia textual: k = clase", "const HINT_TOUCH = ", r"""/* Palabras en común entre los dos textos de la ventana: misma normalización que el cálculo de las clases
   (minúsculas, sin acentos, sin la «s» final en palabras de más de 4 letras y solo las primeras 5 letras); no se resaltan las 54 raíces más frecuentes. */
const OVW = /[\p{L}\p{N}]+/gu;
const COMMON = new Set('__COMMON__'.split(' '));
const normW = (w) => w.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
const stemW = (w) => { if (w.length > 4 && w.charCodeAt(w.length - 1) === 115) w = w.slice(0, -1); return w.length > 5 ? w.slice(0, 5) : w; };
const vsTexts = (d) => Array.from(d.querySelectorAll('p.vs'), (p) => p.lastChild).filter((t) => t && t.nodeType === 3);
function stemsIn(d) { const out = new Set(); for (const t of vsTexts(d)) for (const m of t.nodeValue.matchAll(OVW)) { const k = stemW(normW(m[0])); if (!COMMON.has(k)) out.add(k); } return out; }
function markIn(d, shared) {
  let n = 0;
  for (const t of vsTexts(d)) {
    const s = t.nodeValue, frag = document.createDocumentFragment(); let last = 0;
    for (const m of s.matchAll(OVW)) if (shared.has(stemW(normW(m[0])))) { frag.append(s.slice(last, m.index), el('mark', 'hl', m[0])); last = m.index + m[0].length; n++; }
    if (last) { frag.append(s.slice(last)); t.replaceWith(frag); }
  }
  return n;
}
function markShared(d1, d2) {
  const a = stemsIn(d1), b = stemsIn(d2), sh = new Set();
  for (const k of a) if (b.has(k)) sh.add(k);
  return sh.size ? markIn(d1, sh) + markIn(d2, sh) : 0;
}
function tagFor(k) {
  const c = KBY[k], t = el('span', 'ls-k k' + k, c.tag);
  t.title = c.name + ': ' + c.txt;
  return t;
}
""".replace('__COMMON__', COMMON))

# ---------------------------------------------------------------- JS: panel y listas
rep("""    for (const q of [a1, a2]) { q.dataset.ok = String(tk[i]); q.dataset.of = String(rf[i]); }""",
    """    for (const q of [a1, a2]) q.dataset.k = String(tk[i]);""")
rep("""    if (tipState === 'ready' && (tk[i] & 3)) vt.append(tagFor(tk[i]));""",
    """    if (tipState === 'ready' && tk[i]) vt.append(tagFor(tk[i]));""")
s, k = re.subn(r", kf: [a-z\[\]]+ \}\);", " });", s)
assert k == 7, k
rep("""  a.dataset.ok = String(it.k || 0); a.dataset.of = String(it.kf);     /* coincidencia textual y versículo del que se toma la frase */""",
    """  a.dataset.k = String(it.k || 0);     /* clase de la conexión (cita, paralelo, eco verbal o temática) */""")
rep("""  if (tipState === 'ready' && ((it.k || 0) & 3)) a.append(tagFor(it.k));""",
    """  if (tipState === 'ready' && it.k) a.append(tagFor(it.k));""")
rep("const ls = { sort: 'votos', book: -1, ov: 0, cur: null };   /* ov: 0 todas, 1 con coincidencia textual, 2 solo textos paralelos */",
    "const ls = { sort: 'votos', book: -1, cur: null };")
rep("""    viewCounts = [0, 0, 0]; updateLegendCounts();""", """    viewCounts = [0, 0, 0]; kindCounts = [0, 0, 0, 0]; updateLegendCounts();""")
rep("""  viewCounts = [0, 0, 0]; for (const it of raw) viewCounts[it.type]++;
  updateLegendCounts();
  $('ovBox').hidden = !tipOn; $('lsTagNote').hidden = !tipOn;
  if (!tipOn && ls.ov) { ls.ov = 0; $('lov-0').checked = true; }
  const all = raw.filter((it) => state.types[it.type] && (ls.ov === 0 || ((it.k || 0) & 3) >= ls.ov));""",
    """  viewCounts = [0, 0, 0]; kindCounts = [0, 0, 0, 0];
  for (const it of raw) { viewCounts[it.type]++; kindCounts[it.k || 0]++; }
  updateLegendCounts();
  $('lsTagNote').hidden = !tipOn;
  const all = raw.filter((it) => state.types[it.type] && (!tipOn || state.kinds[it.k || 0]));""")
rep("""  const nCo = tipOn ? items.reduce((k, it) => k + (((it.k || 0) & 3) ? 1 : 0), 0) : 0;
  const coTxt = !tipOn ? '' : ls.ov === 1 ? ' · solo con coincidencia textual' : ls.ov === 2 ? ' · solo textos paralelos' : nCo ? ' · ' + fmt(nCo) + ' con coincidencia textual' : '';""",
    """  const coTxt = kindsFilterText() ? ' · ' + kindsFilterText() : '';""")
rep("""tipState === 'error' ? 'No se pudieron cargar las etiquetas de coincidencia textual; la lista funciona sin ellas.' : ''""",
    """tipState === 'error' ? 'No se pudieron cargar las etiquetas de cita, paralelo y eco; la lista funciona sin ellas.' : ''""")

# ---------------------------------------------------------------- JS: copiar la lista
rep("""+ (ls.ov === 1 ? ' · solo con coincidencia textual' : ls.ov === 2 ? ' · solo textos paralelos' : ''), ''];""",
    """+ (kindsFilterText() ? ' · ' + kindsFilterText() : ''), ''];""")
rep("""      const c = tipState === 'ready' ? (it.k || 0) & 3 : 0;""", """      const c = tipState === 'ready' ? KBY[it.k || 0].name.toLowerCase() : '';""")
rep("""        + (c ? '; ' + (c === 2 ? 'texto paralelo' : 'frase compartida') + ': «' + ovPhrase(it.k, it.kf) + '»' : '') + '): ' + passageText(it.ov, it.ox));""",
    """        + (c ? '; ' + c : '') + '): ' + passageText(it.ov, it.ox));""")
rep("""Coincidencia textual: cálculo propio sobre la RV1909 (ver «Fuentes y método»).');""",
    """Clasificación (cita, paralelo, eco verbal o temática): cálculo automático sobre la RV1909; ver «Fuentes y método».');""")
rep("""document.querySelectorAll('input[name="lov"]').forEach((r) => r.addEventListener('change', () => { if (r.checked) { ls.ov = +r.value; renderLista(); } }));
  """, "")
rep("""    state.types = [true, true, true]; state.mode""", """    state.types = [true, true, true]; state.kinds = [true, true, true, true]; state.mode""")
rep("""    ls.sort = 'votos'; ls.book = -1; ls.ov = 0; $('lsort-votos').checked = true; $('lov-0').checked = true;""",
    """    ls.sort = 'votos'; ls.book = -1; $('lsort-votos').checked = true;""")

# ---------------------------------------------------------------- JS: cita sugerida y arranque
rep("Texto y coincidencia textual: Reina-Valera 1909.", "Texto y clasificación automática: Reina-Valera 1909.")
rep("const tipText = fetch('data/refs-tipo.b64.txt')", "const tipText = fetch('data/refs-clase.b64.txt')")
rep("  parseTipo(await tipText);", "  parseClase(await tipText);")

rep('Última actualización: 26 de noviembre de 2026.', 'Última actualización: 27 de noviembre de 2026.')

for bad in ['ovPhrase', 'coinBlock', 'parseTipo', 'refs-tipo', 'ls.ov', 'lov-', 'dataset.ok', 'dataset.of', 'kf:', 'frase compartida', 'Coincidencia textual']:
    assert bad not in s, bad
open(DST, 'w', encoding='utf-8').write(s)
print('ok', len(s))
