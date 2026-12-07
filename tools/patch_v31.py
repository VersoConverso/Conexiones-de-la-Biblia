"""v31: búsqueda de palabras en el mismo cuadro: si lo escrito no es una cita, se buscan esas palabras en la RV1909."""
SRC, OUT = '../index.v30_published.html', '../build/index.html'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:80]); s = s.replace(old, new)

# ---------- cuadro de búsqueda ----------
rep('placeholder="Ej.: Juan 3 · Is 53:4-6; Hch 5:14"', 'placeholder="Ej.: Juan 3 · Is 53:4 · o palabras"')

# ---------- CSS de los resultados ----------
rep(".ls-grp.lv > .ls-box { padding-left: 20px; }   /* las referencias, un poco a la derecha del versículo estudiado */\n",
    ".ls-grp.lv > .ls-box { padding-left: 20px; }   /* las referencias, un poco a la derecha del versículo estudiado */\n"
    "/* búsqueda de palabras: cada versículo completo, con su cita a la izquierda */\n"
    ".sr-list { max-width: 920px; margin: 0; padding: 0; list-style: none; }\n"
    ".sr-row { border-top: 1px solid var(--grid); }\n"
    ".sr-row:first-child { border-top: 0; }\n"
    ".sr-row .lv-txt { display: block; -webkit-line-clamp: unset; line-clamp: none; overflow: visible; }\n"
    ".sr-note { margin: 12px 0 4px; font-size: 13px; color: var(--ink-2); max-width: 70ch; }\n"
    ".sr-tier { margin: 6px 0 0; padding-top: 12px; border-top: 1px solid var(--grid); font-size: 13px; font-weight: 600; color: var(--ink-2); }\n"
    "#lsMenuBtn[hidden] { display: none; }   /* en la búsqueda de palabras no hay menú ⋮ */\n")

# ---------- estado ----------
rep("const pas = { blocks: [], text: '' };                  /* consulta actual de «Pasajes» */",
    "const pas = { blocks: [], text: '', search: null };    /* consulta actual de «Pasajes»; search: palabras buscadas (o null) */")

# ---------- detectar una búsqueda de palabras ----------
rep("function runPassages(text, opts) {\n  const o = opts || {}, r = parsePassages(text), msg = $('jumpMsg');\n  if (!r.blocks.length) {\n    msg.textContent = r.errors.length ? r.errors.join(' ') : 'Escribe al menos un pasaje; por ejemplo, «Juan 3» o «Juan 3:16».';",
"""/* ¿palabras del texto en vez de una cita? Entre comillas, siempre; sin números, si no es el nombre de un libro
   («Romanos», «Judas», «San Juan» siguen siendo citas). Devuelve las palabras o null. */
const QUOTED = /^\\s*["“«']\\s*(.*?)\\s*["”»']\\s*$/;
function textQuery(raw) {
  const t = String(raw || '').trim(), m = QUOTED.exec(t);
  if (m) return m[1].trim() || null;
  if (!t || /\\d/.test(t)) return null;
  const q = normQuery(t);
  if (!q || (q.indexOf(' ') < 0 && resolveBook(q) >= 0)) return null;
  if (parsePassages(t).blocks.length) return null;
  return t.replace(/\\s+/g, ' ');
}
function runPassages(text, opts) {
  const sq = textQuery(text);
  if (sq) return runSearch(sq, opts || {});
  const o = opts || {}, r = parsePassages(text), msg = $('jumpMsg');
  if (!r.blocks.length) {
    msg.textContent = r.errors.length ? r.errors.join(' ') : 'Escribe al menos un pasaje; por ejemplo, «Juan 3» o «Juan 3:16».';
    if (r.errors.length && !/\\d/.test(text)) msg.textContent += ' Si buscabas esa palabra en el texto, escríbela entre comillas: "' + String(text).trim() + '".';""")
rep("  pas.blocks = r.blocks; pas.text = pasLabel(r.blocks);\n  msg.textContent = r.errors.concat(r.notes).join(' ');",
    "  pas.blocks = r.blocks; pas.text = pasLabel(r.blocks); pas.search = null;\n  msg.textContent = r.errors.concat(r.notes).join(' ');")

# ---------- enlace (#buscar=…) ----------
rep("""  try { t = decodeURIComponent(t); } catch (_) { /* se usa tal cual */ }
  t = t.replace(/^pasajes\\/?/, '')""", """  try { t = decodeURIComponent(t); } catch (_) { /* se usa tal cual */ }
  if (/^buscar=/.test(t)) { const q = t.slice(7).trim(); return q ? '«' + q + '»' : null; }   /* búsqueda de palabras */
  t = t.replace(/^pasajes\\/?/, '')""")
rep("""  const pt = pasHashText(); if (!pt) return;
  const r = parsePassages(pt), canon = r.blocks.length ? pasLabel(r.blocks) : '';""",
    """  const pt = pasHashText(); if (!pt) return;
  const sq = textQuery(pt), r = sq ? null : parsePassages(pt);
  const canon = sq ? '«' + sq + '»' : r.blocks.length ? pasLabel(r.blocks) : '';""")
rep("""function syncHash() {
  const h = pas.blocks.length ? '#' + pasHash(pas.blocks) : '';""",
    """function syncHash() {
  const h = pas.search != null ? '#buscar=' + encodeURIComponent(pas.search) : pas.blocks.length ? '#' + pasHash(pas.blocks) : '';""")
rep("""  const fromHash = pasHashText();
  const pr = fromHash ? parsePassages(fromHash) : { blocks: [], errors: [] };
  if (fromHash && pr.errors.length) { $('jumpMsg').textContent = pr.errors.join(' '); $('jumpMsg').classList.add('err'); }
  pas.blocks = pr.blocks; pas.text = pasLabel(pr.blocks);""",
    """  const fromHash = pasHashText(), sq0 = fromHash ? textQuery(fromHash) : null;
  const pr = fromHash && !sq0 ? parsePassages(fromHash) : { blocks: [], errors: [] };
  if (fromHash && pr.errors.length) { $('jumpMsg').textContent = pr.errors.join(' '); $('jumpMsg').classList.add('err'); }
  pas.blocks = pr.blocks; pas.text = pasLabel(pr.blocks);
  if (sq0) { pas.search = sq0; pas.text = '«' + sq0 + '»'; $('jump').value = sq0; syncClear(); }   /* enlace a una búsqueda de palabras */""")
rep("  b.hidden = !top || !pas.blocks.length;", "  b.hidden = !top || (!pas.blocks.length && pas.search == null);")

# ---------- la lista: modo búsqueda ----------
rep("""  hideVtip(); setMenu(false); pressCancel();
  const has = pas.blocks.length > 0;""", """  hideVtip(); setMenu(false); pressCancel();
  if (pas.search != null) { renderSearch(); return; }
  $('lsMenuBtn').hidden = false;
  const has = pas.blocks.length > 0;""")

# ---------- la búsqueda ----------
rep("""/* texto plano de un pasaje para copiar""", r"""/* ---------- búsqueda de palabras en la RV1909 ----------
   Sin importar acentos ni mayúsculas. Las palabras de 4 letras o más valen también como principio de otra
   («congoj» halla «congojéis»); las de 1 a 3 letras («no», «mi», «luz») solo completas.
   Primero, los versículos que tienen todas las palabras: con la frase tal cual, luego en el mismo orden y luego en
   cualquier orden. Si son pocos o ninguno, siguen los que tienen buena parte de ellas: pesan más las palabras raras
   que «el» o «que», suma tenerlas seguidas, y ahí un plural también halla el singular («pastores» → «pastor»).
   Al tocar un resultado se estudia ese versículo; si se mantiene pulsado, se copia. */
const SR_MAX = 50, SR_MORE = 20, SR_WORDS = 16;
const SR_STOP = new Set('a al ante asi aun como con cual de del e el ella ellos en entre era es esa ese eso esta este esto fue ha han has hay la las le les lo los mas me mi mis muy ni no nos o os para pero por porque pues que se sea ser si sin sobre son soy su sus te ti tu tus u un una uno unos y ya yo'.split(' '));
let vnorm = null, vflat = null, srGen = 0;
function buildSearchIndex() {                           /* una sola vez: el texto sin acentos (misma longitud, para marcar) */
  if (vnorm) return;
  vnorm = vtext.join('\n').normalize('NFC').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().split('\n');
  vflat = vnorm.map((r) => (r ? ' ' + r.replace(/[^a-z0-9]+/g, ' ').trim() + ' ' : ''));
}
const escRe = (w) => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
function srWords(query) {                               /* las palabras buscadas (sin repetir) y el orden en que se escribieron */
  const words = [], at = new Map(), seq = [];
  for (const raw of String(query).match(/[\p{L}\p{N}]+/gu) || []) {
    const q = normW(raw).replace(/[^a-z0-9]/g, '');
    if (!q) continue;
    if (!at.has(q)) {
      if (words.length >= SR_WORDS) break;
      const alts = [];                                  /* plural → singular («pastores» → «pastore», «pastor») */
      if (q.length >= 5 && q.endsWith('s')) { alts.push(q.slice(0, -1)); if (q.endsWith('es')) alts.push(q.slice(0, -2)); }
      at.set(q, words.length); words.push({ q, raw, short: q.length < 4, alts, wt: 0, df: 0 });
    }
    seq.push(at.get(q));
  }
  return { words, seq };
}
const srHas = (w, hay) => (w.short ? hay.includes(' ' + w.q + ' ') : hay.includes(' ' + w.q));
const srAlt = (w, hay) => w.alts.some((x) => hay.includes(' ' + x + ' '));
const srTok = (w, t, relax) => (w.short ? t === w.q : t.startsWith(w.q) || (relax && w.alts.includes(t)));
function srShape(i, sp, relax) {                        /* frase tal cual, mismo orden y la racha más larga de palabras seguidas */
  const W = sp.words, S = sp.seq, toks = vflat[i].trim().split(' '), n = toks.length, hit = new Int32Array(n);
  let exact = 0, run = 0, runW = 0, k = 0;
  for (let p = 0; p < n; p++) for (let j = 0; j < W.length; j++) if (srTok(W[j], toks[p], relax)) { hit[p] |= 1 << j; if (toks[p] === W[j].q) exact |= 1 << j; }
  for (let p = 0; p < n; p++) {
    if (!hit[p]) continue;
    for (let s0 = 0; s0 < S.length; s0++) {
      let j = 0, w = 0;
      while (s0 + j < S.length && p + j < n && (hit[p + j] >> S[s0 + j]) & 1) { w += W[S[s0 + j]].wt; j++; }
      if (j > run || (j === run && w > runW)) { run = j; runW = w; }
    }
  }
  for (let p = 0; p < n && k < S.length; p++) if ((hit[p] >> S[k]) & 1) k++;
  return { phrase: run === S.length, inOrder: k === S.length, run, runW, exact: bits(exact) };
}
function bits(m) { let c = 0; while (m) { m &= m - 1; c++; } return c; }
function searchVerses(query) {
  buildSearchIndex();
  const sp = srWords(query), W = sp.words, U = W.length, ALL = (1 << U) - 1;
  const r = { words: W, full: [], part: [], missing: [], len: sp.seq.length };
  if (!U) return r;
  const cand = [];                                      /* de tres en tres: versículo, palabras exactas, palabras con plurales */
  for (let i = 0; i < TOTAL; i++) {
    const hay = vflat[i]; if (!hay) continue;
    let sm = 0, rm = 0;
    for (let k = 0; k < U; k++) { if (srHas(W[k], hay)) sm |= 1 << k; else if (W[k].alts.length && srAlt(W[k], hay)) rm |= 1 << k; }
    rm |= sm;
    if (!rm) continue;
    for (let k = 0; k < U; k++) if ((rm >> k) & 1) W[k].df++;
    cand.push(i, sm, rm);
  }
  let totalW = 0, found = 0;
  for (const w of W) if (w.df) { w.wt = Math.log((TOTAL + 1) / (w.df + 1)); totalW += w.wt; found++; } else r.missing.push(w.raw);
  const one = U === 1 && sp.seq.length === 1;
  for (let c = 0; c < cand.length; c += 3) {
    if (cand[c + 1] !== ALL) continue;
    const i = cand[c];
    if (one) { r.full.push({ i, tier: 3, exact: vflat[i].includes(' ' + W[0].q + ' ') ? 1 : 0 }); continue; }
    const f = srShape(i, sp, false);
    r.full.push({ i, tier: f.phrase ? 3 : f.inOrder ? 2 : 1, exact: f.exact });
  }
  r.full.sort((a, b) => b.tier - a.tier || b.exact - a.exact || a.i - b.i);
  if (r.full.length && (r.full.length >= 10 || U < 3)) return r;
  const minHits = found >= 3 ? 2 : 1;
  for (let c = 0; c < cand.length; c += 3) {
    if (cand[c + 1] === ALL) continue;
    const i = cand[c], rm = cand[c + 2], hits = bits(rm);
    let base = 0;
    for (let k = 0; k < U; k++) if ((rm >> k) & 1) base += W[k].wt;
    if (hits < minHits || base < totalW / 2) continue;
    const f = srShape(i, sp, true);
    r.part.push({ i, hits, score: base + (f.run >= 2 ? f.runW / 2 : 0) });
  }
  r.part.sort((a, b) => b.score - a.score || b.hits - a.hits || a.i - b.i);
  return r;
}
function markWords(orig, norm, words, relax) {          /* resalta las palabras buscadas (no «de», «la», «que»…, salvo que no haya otras) */
  let ws = words.filter((w) => w.df && !SR_STOP.has(w.q));
  if (!ws.length) ws = words.filter((w) => w.df);
  if (!ws.length || orig.length !== norm.length) return [orig];
  const pats = [];
  for (const w of ws) {
    pats.push(escRe(w.q) + (w.short ? '(?![a-z0-9])' : '[a-z0-9]*'));
    if (relax) for (const x of w.alts) pats.push(escRe(x) + '(?![a-z0-9])');
  }
  const re = new RegExp('(^|[^a-z0-9])(?:' + pats.join('|') + ')', 'g'), out = [];
  let last = 0, m;
  while ((m = re.exec(norm))) { const a = m.index + m[1].length, z = m.index + m[0].length; out.push(orig.slice(last, a), el('mark', 'hl', orig.slice(a, z))); last = z; }
  out.push(orig.slice(last));
  return out;
}
function searchRow(i, words, relax) {
  const e = rowAt(i).e, x = e - i, full = refText(i, x), bk = chapBook[verseChap[i]];
  const li = el('li', 'sr-row'), a = el('a', 'lv-go');
  a.href = hashFor(i, x); a.dataset.go = full; a.dataset.v = String(i); a.dataset.x = String(x); a.title = 'Estudiar ' + full;
  const ref = el('span', 'lv-ref'), rv = el('span', 'lv-rv');
  rv.setAttribute('aria-hidden', 'true');
  rv.append(el('b', null, BOOKS[bk][1]), el('span', null, full.slice(BOOKS[bk][0].length + 1)));
  ref.append(el('span', 'sr', full + '. '), rv);
  const t = el('span', 'lv-txt');
  t.append(...markWords(vtext[i].normalize('NFC'), vnorm[i], words, relax)); t.dataset.done = '1';
  a.append(ref, t); li.append(a);
  return li;
}
function runSearch(query, o) {
  const msg = $('jumpMsg');
  msg.textContent = ''; msg.classList.remove('err');
  pas.blocks = []; pas.search = query; pas.text = '«' + query + '»';
  if (o.clearNav) nav.stack = [];
  if ($('jump').value.trim() !== query) $('jump').value = query;
  syncClear();
  renderLista();
  if (!o.noHash) syncHash();
  return true;
}
function renderSearch() {
  const q = pas.search, body = $('listBody'), title = $('lsTitle'), sub = $('lsSub');
  $('resCard').hidden = false; document.body.classList.add('has-res');
  $('lsFallback').hidden = true; $('lsMsg').textContent = '';
  body.textContent = '';
  ls.cur = null; $('chNav').hidden = true; $('lsMenuBtn').hidden = true;
  title.textContent = '«' + q + '»'; title.classList.toggle('long', q.length > 30);
  syncBack(); syncFlt(); syncCopy(); syncViewItem();
  const gen = ++srGen;
  const show = () => {
    if (gen !== srGen || pas.search !== q) return;
    if (vstate !== 'ready') { sub.textContent = 'No se pudo cargar el texto para buscar. Revisa la conexión y vuelve a intentarlo.'; vprom = null; return; }
    const r = searchVerses(q), n = r.full.length, m = r.part.length, many = r.len > 1;
    const top = many ? ' · se ven los ' + SR_MAX + ' más parecidos' : ' · se ven los primeros ' + SR_MAX;
    if (n) sub.textContent = plural(n, 'versículo', 'versículos') + ' con esas palabras' + (m ? ' · abajo, otros con algunas' : n > SR_MAX ? top : '');
    else if (m) sub.textContent = (many ? 'Ninguno las tiene todas · ' + plural(m, 'versículo tiene', 'versículos tienen') + ' algunas'
      : plural(m, 'versículo', 'versículos') + ' con palabras parecidas') + (m > SR_MAX ? top : '');
    else sub.textContent = 'Ningún versículo tiene esas palabras.';
    if (r.missing.length && (n || m)) body.append(el('p', 'sr-note', (r.missing.length > 1 ? 'No aparecen' : 'No aparece') + ' en la Reina-Valera 1909: ' + r.missing.map((w) => '«' + w + '»').join(', ') + '.'));
    if (n) { const ul = el('ul', 'sr-list'); for (const it of r.full.slice(0, SR_MAX)) ul.append(searchRow(it.i, r.words, false)); body.append(ul); }
    if (m) {
      if (n) body.append(el('p', 'sr-tier', 'Otros con algunas de las palabras'));
      const ul = el('ul', 'sr-list'); for (const it of r.part.slice(0, n ? SR_MORE : SR_MAX)) ul.append(searchRow(it.i, r.words, true)); body.append(ul);
    }
    const note = !n ? 'Se busca en la Reina-Valera 1909, que a veces dice las cosas con otras palabras: prueba con menos palabras o con otras.'
      : !m && n > SR_MAX ? 'Hay ' + fmt(n - SR_MAX) + ' más; agrega otra palabra para precisar.' : '';
    if (note) body.append(el('p', 'sr-note', note));
    sr.textContent = '«' + q + '»: ' + (n ? plural(n, 'versículo', 'versículos') + ' con esas palabras' : m ? plural(m, 'versículo', 'versículos') + ' con algunas' : 'ningún versículo') + '.';
  };
  if (vstate === 'error') vprom = null;
  if (vstate === 'ready') show();
  else { sub.textContent = 'Cargando el texto para buscar…'; loadVerseText().then(show); }
}

/* texto plano de un pasaje para copiar""")
open(OUT, 'w', encoding='utf-8').write(s)
print('ok', len(s.encode('utf-8')))
