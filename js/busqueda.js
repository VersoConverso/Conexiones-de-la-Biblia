'use strict';
/* ---------- búsqueda de palabras en la versión que se ve (RV1909 o BES) ----------
   Sin importar acentos ni mayúsculas. Las palabras de 4 letras o más valen también como principio de otra
   («congoj» halla «congojéis»); las de 1 a 3 letras («no», «mi», «luz») solo completas.
   Primero, los versículos que tienen todas las palabras: con la frase tal cual, luego en el mismo orden y luego en
   cualquier orden. Si son pocos o ninguno, siguen los que tienen buena parte de ellas: pesan más las palabras raras
   que «el» o «que», suma tenerlas seguidas, y ahí un plural también halla el singular («pastores» → «pastor»).
   Al tocar un resultado se estudia ese versículo; si se mantiene pulsado, se copia. */
const SR_MAX = 50, SR_MORE = 20, SR_WORDS = 16;
const SR_STOP = new Set('a al ante asi aun como con cual de del e el ella ellos en entre era es esa ese eso esta este esto fue ha han has hay la las le les lo los mas me mi mis muy ni no nos o os para pero por porque pues que se sea ser si sin sobre son soy su sus te ti tu tus u un una uno unos y ya yo'.split(' '));
let vnorm = null, vflat = null, srGen = 0, srLast = null;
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
  t.append(wjNodes(mainVer(), i, markWords(vtext[i].normalize('NFC'), vnorm[i], words, relax))); t.dataset.done = '1';
  a.append(ref, t); li.append(a);
  return li;
}
function runSearch(query, o) {
  const msg = $('jumpMsg');
  msg.textContent = ''; msg.classList.remove('err');
  pas.blocks = []; pas.search = query; pas.text = '«' + query + '»'; pas.word = null; pas.label = null;
  if (o.clearNav) { nav.stack = []; nav.fwd = []; }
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
  ls.cur = null; $('chNav').hidden = true; $('lsMenuBtn').hidden = false; srLast = null;
  title.textContent = '«' + q + '»'; title.classList.toggle('long', q.length > 30);
  syncBack(); syncFlt(); syncCopy(); syncViewItem(); syncMenuItems();
  const gen = ++srGen;
  const show = () => {
    if (gen !== srGen || pas.search !== q) return;
    if (vstate !== 'ready') { sub.textContent = 'No se pudo cargar el texto para buscar. Revisa la conexión y vuelve a intentarlo.'; vprom = null; return; }
    const r = searchVerses(q), n = r.full.length, m = r.part.length, many = r.len > 1;
    srLast = { q, total: n || m, some: !n, refs: (n ? r.full : r.part).slice(0, 10).map((it) => refText(it.i, rowAt(it.i).e - it.i)) };
    const top = many ? ' · se ven los ' + SR_MAX + ' más parecidos' : ' · se ven los primeros ' + SR_MAX;
    if (n) sub.textContent = plural(n, 'versículo', 'versículos') + ' con esas palabras' + (m ? ' · abajo, otros con algunas' : n > SR_MAX ? top : '');
    else if (m) sub.textContent = (many ? 'Ninguno las tiene todas · ' + plural(m, 'versículo tiene', 'versículos tienen') + ' algunas'
      : plural(m, 'versículo', 'versículos') + ' con palabras parecidas') + (m > SR_MAX ? top : '');
    else sub.textContent = 'Ningún versículo tiene esas palabras.';
    if (r.missing.length && (n || m)) body.append(el('p', 'sr-note', (r.missing.length > 1 ? 'No aparecen' : 'No aparece') + ' en la ' + verName() + ': ' + r.missing.map((w) => '«' + w + '»').join(', ') + '.'));
    if (n) { const ul = el('ul', 'sr-list'); for (const it of r.full.slice(0, SR_MAX)) ul.append(searchRow(it.i, r.words, false)); body.append(ul); }
    if (m) {
      if (n) body.append(el('p', 'sr-tier', 'Otros con algunas de las palabras'));
      const ul = el('ul', 'sr-list'); for (const it of r.part.slice(0, n ? SR_MORE : SR_MAX)) ul.append(searchRow(it.i, r.words, true)); body.append(ul);
    }
    const note = !n ? 'Se busca en la ' + verName() + (mainVer() === 'rv' ? ', que a veces dice las cosas con otras palabras: prueba con menos palabras o con otras. También puedes elegir la Biblia en Español Sencillo en la configuración (Perfil, abajo a la derecha).'
      : ', que a veces dice las cosas con otras palabras: prueba con menos palabras o con otras. También puedes buscar en la Reina-Valera 1909 (en Perfil, abajo a la derecha).')
      : !m && n > SR_MAX ? 'Hay ' + fmt(n - SR_MAX) + ' más; agrega otra palabra para precisar.' : '';
    if (note) body.append(el('p', 'sr-note', note));
    sr.textContent = '«' + q + '»: ' + (n ? plural(n, 'versículo', 'versículos') + ' con esas palabras' : m ? plural(m, 'versículo', 'versículos') + ' con algunas' : 'ningún versículo') + '.';
  };
  if (vstate === 'error') vprom = null;
  if (vstate === 'ready') show();
  else { sub.textContent = 'Cargando el texto para buscar…'; loadVerseText().then(show); }
}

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
  const cur = ls.cur, minV = minVotes();
  const out = [(cur.mode === 'pasajes' ? pasLabel(cur.blocks) : chapLabel(cur.c)) + ' · referencias cruzadas con ' + (minV === 1 ? '1 voto' : minV + ' votos') + ' o más'
    + (ls.book !== 'all' ? ' · solo ' + bookLabel(ls.book) : '') + (kindsFilterText() ? ' · ' + kindsFilterText() : ''), ''];
  const verse = (v, arr) => {
    const r = rowAt(v);
    out.push(refText(v, 0) + (r.text ? ' — ' + r.text : ''));
    if (!arr || !arr.length) out.push('  (sin conexiones con estos filtros)');
    else for (const it of arr) {
      const c = tipState === 'ready' ? KBY[it.k || 0].name.toLowerCase() : '';
      out.push('  • ' + refText(it.ov, it.ox) + ' (' + it.votes + (it.votes === 1 ? ' voto' : ' votos') + (it.mx > 0 ? '; abarca ' + refText(it.mv, it.mx) : '')
        + (c ? '; ' + c : '') + '): ' + passageText(it.ov, it.ox));
    }
    out.push('');
  };
  if (cur.mode === 'pasajes') { for (const b of cur.blocks) for (let v = b.v0; v <= b.v1; v++) verse(v, cur.groups.get(v)); }
  else for (const mv of cur.keys) verse(mv, cur.groups.get(mv));
  out.push('Texto: ' + verName() + ' (dominio público). Conexiones: OpenBible.info (CC BY). Clasificación (cita, paralelo, eco verbal o temática): cálculo automático sobre la RV1909; ver «Fuentes y método».');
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
let copyTimer = 0;
async function onCopy() {
  if (rd.on) {
    if (vstate !== 'ready' || !$('listBody').querySelector('.rd-v')) return;
    const t = rdAsText(), fb = $('lsFallback');
    fb.hidden = true;
    if (await copyText(t)) { toast('Texto copiado'); sr.textContent = 'Texto copiado.'; }
    else { fb.value = t; fb.hidden = false; fb.focus(); fb.select(); fb.scrollTop = 0; $('lsMsg').textContent = 'No se pudo copiar automáticamente: el texto quedó seleccionado aquí abajo; cópialo con Ctrl+C (o Cmd+C).'; }
    return;
  }
  if (!ls.cur || !ls.cur.items.length || vstate !== 'ready') return;
  const t = listAsText(), fb = $('lsFallback');
  fb.hidden = true;
  if (await copyText(t)) {
    const m = $('lsMsg'); m.textContent = 'Lista copiada'; sr.textContent = 'Lista copiada.';
    clearTimeout(copyTimer); copyTimer = setTimeout(() => { if (m.textContent === 'Lista copiada') m.textContent = ''; }, 2500);
  } else {
    fb.value = t; fb.hidden = false; fb.focus(); fb.select(); fb.scrollTop = 0;
    $('lsMsg').textContent = 'No se pudo copiar automáticamente: el texto quedó seleccionado aquí abajo; cópialo con Ctrl+C (o Cmd+C).';
  }
}
let toastTimer = 0;
function toast(msg) {
  const t = $('toast'); t.textContent = msg; t.hidden = false; t.classList.toggle('long', msg.length > 42);
  clearTimeout(toastTimer); toastTimer = setTimeout(() => { t.hidden = true; }, msg.length > 42 ? 4000 : 2000);
}
function copyPassage(a) {
  hintDone('vhold');
  const v = +a.dataset.v, x = a.classList.contains('lv-go') || a.classList.contains('cite') ? (+a.dataset.x || 0) : 0, ref = refText(v, x);
  if (vstate !== 'ready') { toast('Espera: el texto aún se está cargando.'); return; }
  copyText(ref + ' — ' + passageText(v, x) + ' (' + verShort() + ')').then((ok) => {
    toast(ok ? 'Copiado: ' + ref : 'No se pudo copiar ' + ref + '.');
    if (ok) sr.textContent = 'Copiado: ' + ref + '.';
  });
}
/* ---------- ver el capítulo completo desde un versículo ----------
   Solo si lo consultado está dentro de un capítulo y no es el capítulo entero. «←» regresa al versículo. */
function wholeChapterOf() {
  const bl = pas.blocks;
  if (pas.search != null || pas.word || !bl.length) return -1;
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
    if (rd.on) {
      const sp = $('listBody').querySelector('.rd-v[data-v="' + v + '"]');
      if (!sp) return;
      window.scrollTo(0, Math.max(0, sp.getBoundingClientRect().top + window.scrollY - 72));
      sp.classList.add('flash'); setTimeout(() => sp.classList.remove('flash'), 1900);
      return;
    }
    const g = $('listBody').querySelector('.ls-grp[data-v="' + v + '"]');
    if (!g) return;
    window.scrollTo(0, Math.max(0, g.getBoundingClientRect().top + window.scrollY - RUNH));
    g.classList.add('flash'); setTimeout(() => g.classList.remove('flash'), 1900);
  });
}
/* qué opciones del menú ⋮ aplican: en la búsqueda de palabras, solo «Compartir» */
function mnCite() {                                    /* la cita a la que se refieren las acciones del ⋮ (todo el pasaje; en mayúsculas, por CSS) */
  const t = $('lsTitle').textContent.trim();
  return pas.blocks.length && t ? t : 'Este pasaje';
}
function syncMenuItems() {
  const words = pas.search != null || !!pas.word, c = wholeChapterOf();
  for (const id of ['lsClose', 'lsOpen', 'lsCopy', 'lsView']) $(id).hidden = words;
  if (words) $('lsFull').hidden = true;
  const ch = $('lsChap');
  ch.hidden = c < 0 || (rd.on && !!rdFocusSpan());       /* (en Lectura ya se ve el capítulo completo) */
  if (c >= 0) ch.querySelector('span').textContent = (rd.on ? 'Leer ' : 'Ver ') + chapterName(c) + ' completo';
  $('lsCopy').querySelector('span').textContent = rd.on ? 'Copiar el texto' : 'Copiar lista';
  if (rd.on) { for (const id of ['lsClose', 'lsOpen', 'lsView', 'lsFull']) $(id).hidden = true; $('lsCopy').hidden = false; }
  $('lsStAdd').hidden = words || !pas.blocks.length;
  { const mi = $('lsListenMi'); mi.hidden = $('lsListen').hidden; mi.querySelector('span').textContent = TTS.state !== 'off' ? 'Detener la voz' : 'Escuchar'; }
  $('lsProj').hidden = words || !pas.blocks.length;
  $('lsMz').hidden = words || pas.blocks.length !== 1 || pas.blocks[0].v1 - pas.blocks[0].v0 >= MZ_MAXV;   /* un versículo o un pasaje corto */
  $('mnPas').textContent = words ? 'Esta búsqueda' : mnCite();
  if (!words && !rd.on) {                                /* contraer o expandir: solo lo que cambia algo */
    const gs = [...$('listBody').querySelectorAll('.ls-grp')], closed = gs.filter((g) => g.classList.contains('closed')).length;
    $('lsClose').hidden = gs.length < 2 || closed === gs.length;
    $('lsOpen').hidden = gs.length < 2 || closed === 0;
  }
  if (!words && !rd.on) $('lsView').hidden = pas.blocks.length === 1 && pas.blocks[0].v0 === pas.blocks[0].v1;   /* compacto: con pestañas y todo a la vista (no con un solo versículo) */
  stViewItemSync();
  $('mnView').hidden = ['lsClose', 'lsOpen', 'lsView', 'lsFull', 'lsStView'].every((id) => $(id).hidden);
}

/* ---------- compartir: el pasaje, su texto, las conexiones más votadas y el enlace ----------
   Abre el menú de compartir del teléfono (WhatsApp, Mensajes, correo…). Sin ese menú, copia el mensaje.
   Texto sin formato (sin *negritas*), para que se vea bien en cualquier app. */
const SITE = 'https://versoconverso.github.io/Conexiones-de-la-Biblia/';
function shareMessage() {
  if (pas.word) {
    const w = wdLast && wdLast.s === pas.word.s ? wdLast : null, out = [pas.label || pas.word.s];
    if (w) {
      out[0] += ' — «' + w.meaning + '» (Strong ' + w.s + '): ' + plural(w.n, 'vez', 'veces') + ' en ' + plural(w.nv, 'versículo', 'versículos') + ' del texto ' + w.lang + '.';
      out.push(w.refs.join(' · ') + (w.nr > w.refs.length ? ' y ' + fmt(w.nr - w.refs.length) + ' más' : ''));
    }
    out.push('', SITE + curHash());
    return out.join('\n');
  }
  if (pas.search != null) {
    const s = srLast && srLast.q === pas.search ? srLast : null, out = ['«' + pas.search + '»'];
    if (s && s.total) {
      out[0] += ' — ' + plural(s.total, 'versículo', 'versículos') + (s.some ? ' con algunas de esas palabras' : '') + ':';
      out.push(s.refs.join(' · ') + (s.total > s.refs.length ? ' y ' + fmt(s.total - s.refs.length) + ' más' : ''));
    }
    out.push('', SITE + curHash());
    return out.join('\n');
  }
  const cur = ls.cur;
  if (!cur) return '';
  const out = [pasLabel(pas.blocks)];
  let nv = 0; for (const b of pas.blocks) nv += b.v1 - b.v0 + 1;
  if (nv <= 3 && vstate === 'ready') {
    for (const b of pas.blocks) out.push(passageText(b.v0, b.v1 - b.v0));
    if (verPref === 'ambas' && VT.bes) { out.push(''); for (const b of pas.blocks) out.push(besText(b.v0, b.v1 - b.v0)); }
  }
  const seen = new Set(), refs = [];
  for (const it of cur.items.slice().sort(byVotes)) { const t = refText(it.ov, it.ox); if (!seen.has(t)) { seen.add(t); refs.push(t); } }
  if (refs.length) out.push('', 'Conexiones: ' + refs.slice(0, 10).join(' · ') + (refs.length > 10 ? ' y ' + fmt(refs.length - 10) + ' más' : ''));
  out.push('', SITE + curHash() + modeSfx());
  return out.join('\n');
}
async function sharePassage() {
  const text = shareMessage();
  if (!text) return;
  const data = { title: (pas.word ? pas.label || pas.word.s : pas.search != null ? '«' + pas.search + '»' : pasLabel(pas.blocks)) + ' · Conexiones de la Biblia', text };
  let can = false;
  try { can = !!navigator.share && (!navigator.canShare || navigator.canShare(data)); } catch (_) { can = false; }
  if (can) {
    try { await navigator.share(data); return; }        /* se llama en el mismo toque, sin esperar antes */
    catch (e) { if (e && e.name === 'AbortError') return; }   /* cerró el menú sin elegir: nada que hacer */
  }
  const ok = await copyText(text);                      /* computadora sin menú de compartir, o dentro de un marco */
  toast(ok ? 'Mensaje copiado: pégalo donde quieras compartirlo.' : 'No se pudo compartir.');
}

