'use strict';
let rdSubM = null;
function rdSubs(v, e) {                               /* los subtítulos que empiezan en v…e: [[nivel 2?, texto], …] */
  if (!rdSubM) {
    rdSubM = new Map(); let i = 0;
    for (const x of RD_SUBT.split('|')) {
      const k = x.search(/[ +]/); i += parseInt(x.slice(0, k), 36);
      let a = rdSubM.get(i); if (!a) rdSubM.set(i, (a = []));
      a.push([x[k] === '+', x.slice(k + 1)]);
    }
  }
  let out = null;
  for (let k = v; k <= e; k++) { const a = rdSubM.get(k); if (a) out = (out || []).concat(a); }
  return out;
}
const rd = { on: false, gen: 0, id: '', poem: null, titles: null, headSeen: true, runQ: false, runKey: '', tail: 0, vw: 0, vh: 0, layQ: false };
function rdInit() {
  rd.poem = new Uint8Array(TOTAL); rd.titles = new Map();
  for (const x of RD_DATA.poesia.split(',')) { const [a, n] = x.split('.').map((y) => parseInt(y, 36)); rd.poem.fill(1, a, a + n); }
  for (const x of RD_DATA.titulos.split(',')) { const [v, a, b] = x.split('.').map((y) => parseInt(y, 36)); rd.titles.set(v, [a, b]); }
}
function setMode(on, save) {
  rd.on = !!on; document.body.classList.toggle('rd-on', rd.on); if (ready) requestAnimationFrame(rdChapSync);
  for (const b of $('modeSeg').querySelectorAll('button')) b.setAttribute('aria-pressed', String((b.dataset.mode === 'lectura') === rd.on));
  $('jumpLab').textContent = rd.on ? 'Pasajes a leer' : 'Pasajes a estudiar';
  if (save) { try { localStorage.setItem(RD_KEY, rd.on ? 'lectura' : 'estudio'); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ } }
}
const rdTwo = () => verPref === 'ambas' && !!VT.bes;
const rdVerName = () => (rdTwo() ? 'Reina-Valera 1909 y Español Sencillo' : verName());
/* lo que dice la voz al empezar un pasaje: «Juan, capítulo 3», «Salmo 23», «Romanos 8, versículos 28 al 39» */
function rdSay(v0, v1) {
  const c0 = verseChap[v0], c1 = verseChap[v1], b = chapBook[c0], ps = BOOKS[b][0] === 'Salmos', one = BOOKS[b][4] === 1;
  const whole = v0 === chapStart[c0] && v1 === chapStart[c1] + chapVerses[c1] - 1;
  if (!whole) return ttsRef(v0, v1 - v0);
  if (c0 === c1) return ps ? 'Salmo ' + chapNum[c0] : one ? ttsBook(b) : ttsBook(b) + ', capítulo ' + chapNum[c0];
  return ps ? 'Salmos ' + chapNum[c0] + ' al ' + chapNum[c1] : ttsBook(b) + ', capítulos ' + chapNum[c0] + ' al ' + chapNum[c1];
}
function rdChapSay(v) {                                 /* al empezar otro capítulo (u otro libro) dentro de un mismo pasaje */
  const c = verseChap[v], b = chapBook[c];
  if (chapNum[c] === 1) return ttsBook(b) + (BOOKS[b][4] === 1 ? '' : ', capítulo 1');
  return BOOKS[b][0] === 'Salmos' ? 'Salmo ' + chapNum[c] : 'Capítulo ' + chapNum[c];
}
/* el número del versículo (o el del capítulo, grande) abre su hoja. Es un enlace y no un botón para que no se separe
   del texto al final de un renglón (un botón deja cortar la línea justo después de él) */
function rdNum(v, e, cap) {
  const a = el('a', cap ? 'rd-cn' : 'rd-n', cap ? String(chapNum[verseChap[v]]) : (e > v ? verseNo(v) + '-' + verseNo(e) : String(verseNo(v))));
  a.href = hashFor(v, e - v); a.setAttribute('role', 'button'); a.dataset.v = String(v); a.dataset.e = String(e);
  a.setAttribute('aria-label', refText(v, e - v) + ': conexiones y palabras originales');
  return a;
}
/* un pasaje en una versión. o.plain: sin número grande ni título aparte (búsquedas); o.hl(v, e): el texto resaltado */
function rdCol(v0, v1, k, o, say) {
  if (!rd.poem) rdInit();                               /* cuando ya se sabe cuántos versículos hay */
  const T = txOf(k) || vtext, col = el('div', 'rd-col'), main = k === mainVer();
  col.dataset.ver = k;
  if (rdTwo()) col.append(el('p', 'rd-lab', k === 'rv' ? 'Reina-Valera 1909' : 'Español Sencillo'));
  let para = null, poem = null, first = true, v = v0;
  const multi = verseChap[v0] !== verseChap[v1];
  if (!T[v]) { let a = v; while (a > 0 && !T[a] && v - a < 14) a--; if (T[a]) v = a; }   /* la RV1909 junta este versículo con el anterior */
  for (; v <= v1; v++) {
    const t = T[v]; if (!t) continue;
    let e = v; while (e + 1 < TOTAL && !T[e + 1] && e + 1 - v < 14) e++;
    const c = verseChap[v], start = v === chapStart[c], isPoem = !!rd.poem[v];
    if (start && (!first || multi)) {                   /* otro capítulo: en prosa lo marca su número grande; en poesía, un subtítulo */
      para = null; poem = null;
      if (!first && chapNum[c] === 1) col.append(el('h5', 'rd-book', BOOKS[chapBook[c]][0]));
      if (isPoem) col.append(el('h5', 'rd-ch', BOOKS[chapBook[c]][0] === 'Salmos' ? 'Salmo ' + chapNum[c] : 'Capítulo ' + chapNum[c]));
    }
    const hs = o.plain ? null : rdSubs(v, e);
    if (hs) { para = null; poem = null; for (const [s2, tx] of hs) col.append(el('h5', 'rd-sub' + (s2 ? ' s2' : ''), tx)); }
    let text = t;
    const tl = start && !o.plain ? rd.titles.get(v) : null, tn = tl ? tl[k === 'bes' ? 1 : 0] : 0;
    if (tn) { para = null; poem = null; col.append(el('p', 'rd-tit', t.slice(0, tn).trim())); text = t.slice(tn); }
    const span = el('span', 'rd-v');
    span.dataset.v = String(v); span.dataset.e = String(e); span.dataset.ver = k;
    if (first) { if (say) span.dataset.say = say; } else if (start) span.dataset.say = rdChapSay(v);
    span.append(rdNum(v, e, start && !isPoem && !o.plain));
    if (o.hl && main) span.append(wjNodes(k, v, o.hl(v, e))); else span.append(wjNodes(k, v, [text], t.length - text.length));
    if (isPoem) {
      if (!poem) { poem = el('div', 'rd-poem'); col.append(poem); para = null; }
      const line = el('p', 'rd-q'); line.append(span); poem.append(line);
    } else {
      if (!para) { para = el('p', 'rd-p'); col.append(para); poem = null; } else para.append(' ');
      para.append(span);
    }
    first = false; v = e;
  }
  return col;
}
function rdBlock(v0, v1, o) {
  const sec = el('section', 'rd-blk');
  sec.dataset.v = String(v0); sec.dataset.label = o.label || refText(v0, v1 - v0);
  if (o.head) sec.append(el('h4', 'rd-h', o.head));
  const cols = el('div', 'rd-cols' + (rdTwo() ? ' two' : '')), say = rdSay(v0, v1);
  if (rdTwo()) cols.append(rdCol(v0, v1, 'rv', o, say + '. Reina-Valera'), rdCol(v0, v1, 'bes', o, 'Español Sencillo'));
  else cols.append(rdCol(v0, v1, mainVer(), o, say));
  sec.append(cols);
  return sec;
}
/* versículos sueltos (búsquedas, números Strong) → pasajes: los seguidos van juntos, en el orden de la Biblia */
function rdSegs(list) {
  const starts = [...new Set(list.map((v) => { const r = rowAt(v); return r.text ? r.s : v; }))].sort((a, b) => a - b), out = [];
  for (const a of starts) {
    const r = rowAt(a), e = r.text ? Math.max(a, r.e) : a, last = out[out.length - 1];
    if (last && a <= last.v1 + 1 && verseChap[a] === verseChap[last.v0]) last.v1 = Math.max(last.v1, e); else out.push({ v0: a, v1: e });
  }
  return out;
}
/* «Fin de Eclesiastés 12» y abajo «← Eclesiastés 11» y «Cantares 1 →», siempre en un renglón: si el nombre no cabe,
   se acorta («Eclesiastés» → «Ecl» → «Ec»); se ajusta al dibujar, al cambiar el tamaño de letra y al girar el teléfono */
function rdChapNav(c) {
  const nav = el('nav', 'rd-nav'), row = el('div', 'rd-nav-b');
  nav.setAttribute('aria-label', 'Capítulos');
  nav.append(el('p', 'rd-end', 'Fin de ' + chapterName(c)));
  const go = (n, prev) => {
    const b = el('button', prev ? 'btn' : 'btn rd-next'), ar = el('span', null, prev ? '←' : '→'), nl = el('span', 'rd-nl', chapterName(n));
    b.type = 'button'; ar.setAttribute('aria-hidden', 'true');
    if (prev) b.append(ar, '\u00a0', nl); else b.append(nl, '\u00a0', ar);
    b._v = chapVariants(n); b.title = chapterName(n);
    b.addEventListener('click', () => { goChapter(n); scrollToResults(); });
    row.append(b);
  };
  if (c > 0) go(c - 1, true);
  if (c < NCH - 1) go(c + 1, false);
  nav.append(row);
  return nav;
}
const rdWholeWord = (c) => (BOOKS[chapBook[c]][0] === 'Salmos' ? 'el salmo' : BOOKS[chapBook[c]][4] === 1 ? 'el libro' : 'el capítulo');
function rdHead() {
  const title = $('lsTitle'), bl = pas.blocks, c = state.sel, label = bl.map((b) => b.label).join(' · ');
  title.textContent = label; title.classList.toggle('long', label.length > 32);
  rdSub();
  const single = bl.length === 1 && bl[0].v0 === bl[0].v1, one = bl.every((b) => verseChap[b.v0] === c && verseChap[b.v1] === c);
  $('chNav').hidden = !one;
  if (single) { const v = bl[0].v0; $('prev').disabled = v <= 0; $('next').disabled = v >= TOTAL - 1; }
  else { $('prev').disabled = c <= 0; $('next').disabled = c >= NCH - 1; }
  for (const [id, w] of [['prev', 'anterior'], ['next', 'siguiente']]) { const t = (single ? 'Versículo ' : 'Capítulo ') + w; $(id).setAttribute('aria-label', t); $(id).title = t; }
  ls.cur = { mode: 'lectura', view: 'lectura', c, blocks: bl, items: [], groups: new Map(), step: single ? 'verse' : 'chap' };
  sr.textContent = label + ', de corrido.';
}
function rdSub() { $('lsSub').textContent = ''; }     /* en Lectura, nada debajo del título (la versión está arriba) */
/* un solo pasaje (un versículo o varios seguidos): se muestra el capítulo completo, con el pasaje marcado y la vista en su primer versículo
   (si abarca varios capítulos, hasta 3, se muestran enteros) */
function rdFocusSpan() {                                /* también varios versículos sueltos del mismo libro (hasta 3 capítulos): todos marcados */
  const bl = pas.blocks;
  if (!bl.length || bl.some((b) => b.whole)) return null;
  const v0 = Math.min(...bl.map((b) => b.v0)), v1 = Math.max(...bl.map((b) => b.v1)), c1 = verseChap[v0], c2 = verseChap[v1];
  if (c2 - c1 > 2 || chapBook[c1] !== chapBook[c2]) return null;
  if (bl.length === 1 && v0 === chapStart[c1] && v1 === chapStart[c2] + chapVerses[c2] - 1) return null;
  return { c1, c2, v0, v1, rs: bl.map((b) => [b.v0, b.v1]) };
}
function rdFocusGo() {
  let n = 0;
  const seek = () => {
    const sp = $('listBody').querySelector('.rd-v.rd-foc');
    if (!sp) { if (++n < 120) requestAnimationFrame(seek); return; }
    window.scrollTo(0, Math.max(0, sp.getBoundingClientRect().top + window.scrollY - RUNH - 8));
    requestAnimationFrame(() => window.scrollTo(0, Math.max(0, sp.getBoundingClientRect().top + window.scrollY - RUNH - 8)));
  };
  requestAnimationFrame(seek);
}
function rdPassages() {
  rdSub();
  const body = $('listBody'), bl = pas.blocks, multi = bl.length > 1, box = el('div', 'rd' + (rdTwo() ? ' two' : '')), fo = rdFocusSpan();
  if (fo) {
    for (let c = fo.c1; c <= fo.c2; c++) box.append(rdBlock(chapStart[c], chapStart[c] + chapVerses[c] - 1, { head: fo.c1 !== fo.c2 ? chapterName(c) : null, label: chapterName(c) }));
    for (const sp of box.querySelectorAll('.rd-v[data-v]')) if (fo.rs.some(([a, z]) => +sp.dataset.e >= a && +sp.dataset.v <= z)) sp.classList.add('rd-foc');
    { let nx = false;                                   /* un subtítulo sigue normal solo si encabeza versículos buscados; los demás, atenuados */
      const all = [...box.querySelectorAll('.rd-v[data-v], h5, .rd-tit')];
      for (let i = all.length - 1; i >= 0; i--) { const x = all[i]; if (x.classList.contains('rd-v')) nx = x.classList.contains('rd-foc'); else if (nx) x.classList.add('rd-foc'); } }
    box.classList.add('rd-ctx'); box.append(rdChapNav(fo.c2)); body.append(box); rdFitNav();
    { /* el primer movimiento de la persona (dedo, rueda o teclas) quita lo atenuado; el salto al pasaje no cuenta */
      const evs = ['touchmove', 'wheel', 'keydown'], off = () => { box.classList.remove('rd-ctx'); for (const ev of evs) window.removeEventListener(ev, off); };
      setTimeout(() => { if (box.isConnected) for (const ev of evs) window.addEventListener(ev, off, { passive: true }); }, 350);
    }
    if (pas.focus) { pas.focus = false; rdFocusGo(); }
    return;
  }
  pas.focus = false;
  for (const b of bl) box.append(rdBlock(b.v0, b.v1, { head: multi ? b.label : null, label: b.label }));
  const c = state.sel;
  if (bl.length === 1 && bl[0].v0 === chapStart[c] && bl[0].v1 === chapStart[c] + chapVerses[c] - 1) box.append(rdChapNav(c));
  else {
    const wc = wholeChapterOf();
    if (wc >= 0) {
      const nav = el('div', 'rd-nav'), row = el('div', 'rd-nav-b one'), b = el('button', 'btn', 'Leer todo ' + rdWholeWord(wc));
      b.setAttribute('aria-label', 'Leer todo ' + rdWholeWord(wc) + ': ' + chapterName(wc)); b.title = chapterName(wc) + ' completo';
      b.type = 'button'; b.addEventListener('click', openWholeChapter); row.append(b); nav.append(row); box.append(nav);
    }
  }
  body.append(box);
  rdFitNav();
}
function rdSearch() {
  const q = pas.search, body = $('listBody'), sub = $('lsSub');
  const r = searchVerses(q), n = r.full.length, m = r.part.length, many = r.len > 1;
  srLast = { q, total: n || m, some: !n, refs: (n ? r.full : r.part).slice(0, 10).map((it) => refText(it.i, rowAt(it.i).e - it.i)) };
  const top = many ? ' · se ven los ' + SR_MAX + ' más parecidos' : ' · se ven los primeros ' + SR_MAX;
  if (n) sub.textContent = plural(n, 'versículo', 'versículos') + ' con esas palabras' + (m ? ' · abajo, otros con algunas' : n > SR_MAX ? top : '');
  else if (m) sub.textContent = (many ? 'Ninguno las tiene todas · ' + plural(m, 'versículo tiene', 'versículos tienen') + ' algunas'
    : plural(m, 'versículo', 'versículos') + ' con palabras parecidas') + (m > SR_MAX ? top : '');
  else sub.textContent = 'Ningún versículo tiene esas palabras.';
  if (r.missing.length && (n || m)) body.append(el('p', 'sr-note', (r.missing.length > 1 ? 'No aparecen' : 'No aparece') + ' en la ' + verName() + ': ' + r.missing.map((w) => '«' + w + '»').join(', ') + '.'));
  const add = (list, relax) => {
    const box = el('div', 'rd' + (rdTwo() ? ' two' : ''));
    for (const g of rdSegs(list.map((it) => it.i))) {
      box.append(rdBlock(g.v0, g.v1, { head: refText(g.v0, g.v1 - g.v0), plain: true, hl: (v) => markWords(vtext[v].normalize('NFC'), vnorm[v], r.words, relax) }));
    }
    body.append(box);
  };
  if (n) add(r.full.slice(0, SR_MAX), false);
  if (m) { if (n) body.append(el('p', 'sr-tier', 'Otros con algunas de las palabras')); add(r.part.slice(0, n ? SR_MORE : SR_MAX), true); }
  const note = !n ? 'Se busca en la ' + verName() + ', que a veces dice las cosas con otras palabras: prueba con menos palabras o con otras.'
    : !m && n > SR_MAX ? 'Hay ' + fmt(n - SR_MAX) + ' más; agrega otra palabra para precisar.' : '';
  if (note) body.append(el('p', 'sr-note', note));
  sr.textContent = '«' + q + '»: ' + (n ? plural(n, 'versículo', 'versículos') + ' con esas palabras' : m ? plural(m, 'versículo', 'versículos') + ' con algunas' : 'ningún versículo') + ', de corrido.';
}
const RD_PAGE = 40;
function rdWord(gen) {
  const wq = pas.word, s = wq.s, t = s[0], body = $('listBody'), title = $('lsTitle'), sub = $('lsSub');
  const L = OG.lex[t], bi = L.base.findIndex((x) => x[0] === s);
  if (bi < 0) { sub.textContent = 'Ninguna palabra de ' + (t === 'H' ? 'Antiguo' : 'Nuevo') + ' Testamento tiene el número Strong ' + s + '.'; return; }
  const id = wq.id != null && L.e[wq.id] && L.e[wq.id][4] === bi ? wq.id : L.e.findIndex((x) => x[4] === bi), en = L.e[id], base = L.base[bi];
  title.textContent = '';
  const lm = el('span', 'ls-lemma', en[0]); lm.lang = t === 'G' ? 'grc' : 'he'; lm.dir = t === 'G' ? 'ltr' : 'rtl';
  title.append(lm, ' ', el('span', 'ls-ltr', en[1]));
  pas.label = en[0] + ' · ' + s; syncBack();
  sub.textContent = ogMeaning(en[2]) + ' · Strong ' + s + ' · ' + plural(base[1], 'vez', 'veces') + ' en ' + plural(base[2], 'versículo', 'versículos');
  const all = []; let acc = 0;
  for (const d of (OG.conc[t][bi] || '').split(',')) { if (!d) continue; acc += parseInt(d, 36); all.push(acc); }
  const segs = rdSegs(all);
  wdLast = { s, meaning: en[2].split(':')[0], n: base[1], nv: base[2], nr: segs.length, lang: t === 'H' ? 'hebreo o arameo' : 'griego', refs: segs.slice(0, 10).map((g) => refText(g.v0, g.v1 - g.v0)) };
  body.append(el('p', 'sr-note', 'Pasajes de la ' + verName() + ' donde el texto ' + (t === 'H' ? 'hebreo (o arameo)' : 'griego') + ' usa esta palabra, de corrido cuando van seguidos. Va resaltada la traducción de la ' + verShort() + ': se calculó automáticamente y en algunos versículos puede faltar o no ser exacta.'));
  const box = el('div', 'rd' + (rdTwo() ? ' two' : '')), more = el('button', 'btn wd-more');
  more.type = 'button'; body.append(box, more);
  let shown = 0, hl = null;
  const mark = (v) => { const r = rowAt(v), k = r.text ? r.s : v, js = hl && hl.get(k), tx = vtext[k] || ''; return js && js.size ? [markIdx(tx, js)] : [tx]; };
  const page = () => {
    for (const g of segs.slice(shown, shown + RD_PAGE)) box.append(rdBlock(g.v0, g.v1, { head: refText(g.v0, g.v1 - g.v0), plain: true, hl: mark }));
    shown = Math.min(segs.length, shown + RD_PAGE);
    more.hidden = shown >= segs.length;
    more.textContent = 'Ver ' + fmt(Math.min(RD_PAGE, segs.length - shown)) + ' más (de ' + fmt(segs.length - shown) + ')';
  };
  more.addEventListener('click', page);
  page();
  const mv = mainVer();
  ogAlign(t, mv).then((A) => {                           /* la palabra resaltada llega aparte; si falla, el texto queda igual */
    if (gen !== rd.gen || pas.word !== wq || mainVer() !== mv || !rd.on) return;
    const line = (A[bi] || '').split(',');
    if (line.length !== all.length) return;
    const m = new Map();
    all.forEach((v, n) => {
      if (!line[n]) return;
      const r = rowAt(v), k = r.text ? r.s : v;
      let js = m.get(k); if (!js) m.set(k, (js = new Set()));
      for (const x of line[n].split('.')) js.add(parseInt(x, 36));
    });
    hl = m;
    for (const sp of box.querySelectorAll('.rd-v[data-ver="' + mv + '"]')) {
      const nb = sp.firstChild;
      while (sp.lastChild && sp.lastChild !== nb) sp.lastChild.remove();
      sp.append(wjNodes(mv, +sp.dataset.v, mark(+sp.dataset.v)));
      if (sp.classList.contains('mk-on')) mkPaintEl(sp, mkGet(+sp.dataset.v), +sp.dataset.v);   /* vuelve el ✎ de la nota */
    }
  }).catch(() => {});
}
/* lo que se espera al abrir (el libro que se lee, las conexiones de Estudio o el versículo de memoria): el resto se baja después */
const firstWaits = [];
let bgStarted = false;
function waitFirst(p) { if (!bgStarted) firstWaits.push(p.catch(() => null)); return p; }
function renderLectura() {
  const body = $('listBody'), title = $('lsTitle'), sub = $('lsSub');
  const has = pas.blocks.length > 0 || pas.search != null || !!pas.word;
  $('resCard').hidden = !has; document.body.classList.toggle('has-res', has);
  $('lsFallback').hidden = true; $('lsMsg').textContent = ''; $('lsMenuBtn').hidden = false;
  /* lo mismo otra vez (otra versión, otro tema): el texto anterior se queda hasta que llega el nuevo, para no perder el lugar */
  const id = pas.word ? 'w' + pas.word.s : pas.search != null ? 's' + pas.search : 'p' + pas.text;
  const same = id === rd.id && !!body.querySelector('.rd-blk');
  rd.id = id;
  ls.cur = null; $('chNav').hidden = true;
  syncBack();
  const gen = ++rd.gen;
  if (!has) {
    body.textContent = '';
    title.textContent = 'Pasajes a leer'; title.classList.remove('long');
    sub.textContent = 'Escribe arriba uno o varios pasajes, por ejemplo «Juan 3», o palabras que recuerdes de un versículo.';
    syncFlt(); syncCopy(); syncViewItem(); syncMenuItems(); rdRunSync(); return;
  }
  if (pas.blocks.length) rdHead();
  else if (pas.search != null) { title.textContent = '«' + pas.search + '»'; title.classList.toggle('long', pas.search.length > 30); sub.textContent = 'Cargando el texto para buscar…'; }
  else { title.textContent = pas.word.s; title.classList.remove('long'); sub.textContent = 'Cargando la concordancia…'; }
  const fill = () => {
    body.textContent = '';
    if (pas.word) rdWord(gen); else if (pas.search != null) rdSearch(); else rdPassages();
    syncCopy(); syncMenuItems(); rdRunSync(); ttsKick();
  };
  const t = pas.word ? pas.word.s[0] : '';
  const k = mainVer(), bks = !t && pas.search == null && verPref !== 'ambas' ? rdBooks() : null;   /* un pasaje en una sola versión: basta con sus libros */
  if (bks ? hasBooks(k, bks) && wjSettled : vstate === 'ready' && (verPref !== 'ambas' || VT.bes) && (!t || (OG.lex[t] && OG.conc[t]))) { syncFlt(); syncViewItem(); fill(); return; }   /* ya está todo: sin esperas */
  if (!same) body.textContent = '';
  syncFlt(); syncCopy(); syncViewItem(); syncMenuItems(); rdRunSync();
  if (vstate === 'error') vprom = null;
  const need = bks ? [loadBooks(k, bks, true), wjLoad().catch(() => null)] : [loadVerseText()];
  if (!bks && verPref === 'ambas' && !VT.bes) need.push(loadText('bes').catch(() => null));
  if (t) { need.push(ogLex(t), ogConc(t)); if (t === 'H') ogHebFont(); }
  const wait = waitFirst(Promise.all(need));
  wait.then(() => {
    if (gen !== rd.gen || !rd.on) return;
    if (bks ? !hasBooks(k, bks) : vstate !== 'ready') throw new Error('texto');
    fill();
  }).catch(() => {
    if (gen !== rd.gen) return;
    sub.textContent = 'No se pudo cargar el texto. Revisa la conexión y vuelve a intentarlo.'; vprom = null;
  });
}
/* la barra de arriba: aparece al bajar, cuando ya no se ve el título; dice qué pasaje se está leyendo */
function rdRunSync() {
  rdChapSync();
  const run = $('rdRun'), has = !$('resCard').hidden && !!$('listBody').querySelector(rd.on ? '.rd-v' : '.ls-grp[data-v], .sr-row'), on = has;   /* siempre, en Lectura y en Estudio */
  run.hidden = !on;
  document.body.classList.toggle('rd-fix', on);          /* en Lectura la barra de la cita ocupa el lugar del buscador; este flota al tocarla */
  if (!on) { rd.runKey = ''; if (menuSrc === 'bar' && !$('lsMenu').hidden) setMenu(false); return; }
  $('rdMenuBox').hidden = $('lsMenuBtn').hidden;
  const nh = $('chNav').hidden;
  for (const [a, b] of [['rdPrev', 'prev'], ['rdNext', 'next']]) {
    const x = $(a), y = $(b);
    x.hidden = nh; x.disabled = y.disabled; x.setAttribute('aria-label', y.getAttribute('aria-label') || ''); x.title = y.title;
  }
  const L = $('lsListen'); $('rdListen').hidden = L.hidden; $('rdListen').setAttribute('aria-pressed', L.getAttribute('aria-pressed') || 'false');
  const rb = run.querySelector('.rd-run-b'); run.style.setProperty('--rbw', (rb.offsetWidth ? rb.offsetWidth + 6 : 0) + 'px');   /* al recogerse, la lupa va hasta la orilla */
  rdRunLabel();
}
/* el capítulo que se lee (Lectura) o se estudia (Estudio), en la franja de abajo (tocarlo: los libros; ‹ ›, con ratón en Lectura; el ícono: el otro modo) */
function rdChapSync() {
  const s = $('rdChap'); if (!s) return;
  rdMirSync();
  $('tbMenuBox').hidden = $('lsMenuBtn').hidden || $('resCard').hidden;
  const res = !$('resCard').hidden; let on = res && pkHas() && !!$('listBody').querySelector(rd.on ? '.rd-v' : '.ls-grp[data-v]');
  document.body.classList.toggle('ord-on', res && !rd.on && !!$('listBody').querySelector('.ls-grp, .sr-row'));
  rdFltFit();
  on = on && rd.on;                                    /* la franja solo en Lectura (a Lectura: Biblia abajo o «Ver en el capítulo») */
  if (s.hidden === on) s.hidden = !on;
  document.body.classList.toggle('rdc-on', on);
  if (!on) return;
  const m = $('rdcMode'), mk = rd.on ? 'e' : 'l';
  if (m.dataset.m !== mk) {                             /* Lectura: tres puntos unidos (a Estudio); Estudio: un libro abierto (a Lectura) */
    m.dataset.m = mk; m.innerHTML = rd.on ? RDC_NET : RDC_BOOK;
    const l = rd.on ? 'Ver las conexiones (Estudio)' : 'Leer de corrido (Lectura)'; m.setAttribute('aria-label', l); m.title = l;
  }
  const cur = rdRunCur(), v = cur ? +cur.dataset.v : pas.blocks[0].v0, t = chapterName(verseChap[v]);
  const mm = /^(.*\S)\s+(\d+)$/.exec(t), bk = mm ? mm[1] : t, nn = mm ? mm[2] : '';
  if ($('rdcL').textContent !== bk || $('rdcC').textContent !== nn) {
    $('rdcL').textContent = bk; $('rdcC').textContent = nn; $('rdcN').hidden = !nn;
    $('rdcB').setAttribute('aria-label', bk + ': elegir otro libro'); $('rdcN').setAttribute('aria-label', t + ': elegir otro capítulo o versículo');
  }
  const nh = $('chNav').hidden;
  for (const [a, b] of [['rdcPrev', 'prev'], ['rdcNext', 'next']]) {
    const x = $(a), y = $(b);
    x.hidden = nh; x.disabled = y.disabled; x.setAttribute('aria-label', y.getAttribute('aria-label') || ''); x.title = y.getAttribute('aria-label') || '';
  }
}
const RDC_NET = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="6" cy="17" r="2.4"/><circle cx="12" cy="6" r="2.4"/><circle cx="18" cy="16" r="2.4"/><path d="M7.2 14.9l3.6-6.8M13.2 8.1l3.6 5.8M8.4 17.2l7.2-.9"/></svg>';
const RDC_BOOK = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 5.5C6.5 4.5 9.5 4.6 12 6.2c2.5-1.6 5.5-1.7 8-.7V19c-2.5-1-5.5-.9-8 .7-2.5-1.6-5.5-1.7-8-.7z"/><path d="M12 6.2v13.5"/></svg>';
function rdRunLabel() {                                 /* «Ester 9:2»; si no cabe, «Est 9:2» */
  const cur = rdRunCur();
  let vs;
  const av = !rd.on && stAct >= 0 && document.body.classList.contains('st-multi') ? stAct : -1;   /* en un capítulo, la cita del versículo activo */
  if (av >= 0) vs = refVariants(av, 0);
  else if (!cur) vs = [$('lsTitle').textContent];
  else if (rd.on) vs = refVariants(+cur.dataset.v, +cur.dataset.e - +cur.dataset.v);
  else if (cur.classList.contains('sr-row')) { const a = cur.querySelector('a.lv-go[data-v]'); vs = a ? refVariants(+a.dataset.v, +a.dataset.x || 0) : [$('lsTitle').textContent]; }
  else { const v = +cur.dataset.v, r = rowAt(v); vs = refVariants(v, r.text && r.e > v ? r.e - v : 0); }
  if (vs[0] === rd.runKey) return;
  rd.runKey = vs[0];
  const t = $('rdRunT'); fitLabel(t, t, vs); t.title = vs[0];
}
/* el doble toque en un versículo de Lectura: lo marca en amarillo, o le quita el color (la nota se queda) */
const DT = { v: -1, at: 0, t: 0 };
const MK_POP = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 3.5h11v17l-5.5-4-5.5 4z"/></svg>';
function rdMkQuick(sp, e) {
  const v = +sp.dataset.v, x = mkLoad()[v], on = !(x && x.c);
  mkSet(v, { c: on ? 'amarillo' : '' }); hintDone('dtap');
  if (on && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const p = el('div', 'mk-pop'); p.innerHTML = MK_POP; p.setAttribute('aria-hidden', 'true');
    p.style.left = Math.round(e.clientX || innerWidth / 2) + 'px'; p.style.top = Math.round(e.clientY || innerHeight / 2) + 'px';
    document.body.append(p); setTimeout(() => p.remove(), 800);
  }
  toast(on ? 'Marcado: ' + refText(v, 0) + '.' : 'Se quitó el color de ' + refText(v, 0) + '.');
}
