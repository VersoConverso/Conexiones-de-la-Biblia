"""v42: modo Lectura. Los mismos pasajes, búsquedas y números Strong, pero de corrido, como en una Biblia impresa:
párrafos con los números de versículo pequeños, el número de capítulo grande, la poesía en renglones y el título de
cada salmo aparte. Tocar el número de un versículo abre sus conexiones y sus palabras originales. La voz lee de corrido.
Datos: data/lectura.json (scripts/bes/build_lectura.py), que va dentro de la página porque pesa poco más de 1 KB."""
import json
W = '..'
s = open(f'{W}/index.v41_published.html', encoding='utf-8').read()
DATA = json.load(open(f'{W}/build/data/lectura.json', encoding='utf-8'))
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:140])
    s = s.replace(old, new)

SPK = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path class="f" d="M4 9.5h3.5L12 6v12l-4.5-3.5H4z"/>'
       '<path d="M15.5 9.5a3.5 3.5 0 0 1 0 5"/><path d="M18 7a7 7 0 0 1 0 10"/></svg>')

# ---------- HTML: selector de modo junto a «Aa»; «Ordenar por» y «Filtros» quedan en su propia fila ----------
rep('''      <label for="jump">Pasajes a estudiar</label>''', '''      <label for="jump" id="jumpLab">Pasajes a estudiar</label>''')
rep('''    <div class="ord-row">
      <div class="field"><label for="lsort">Ordenar por</label>''', '''    <div class="mode-row">
      <div class="seg" id="modeSeg" role="group" aria-label="Modo: estudiar las conexiones o leer de corrido">
        <button type="button" data-mode="estudio" aria-pressed="true">Estudio</button>
        <button type="button" data-mode="lectura" aria-pressed="false">Lectura</button>
      </div>
      <div class="menu sizebox">
        <button class="btn" type="button" id="sizeBtn" aria-haspopup="menu" aria-expanded="false" aria-controls="sizeMenu" aria-label="Tamaño de letra y versión" title="Tamaño de letra y versión">Aa</button>
        <div class="menu-pop" id="sizeMenu" role="menu" aria-label="Tamaño de letra y versión" hidden></div>
      </div>
    </div>
    <div class="ord-row">
      <div class="field"><label for="lsort">Ordenar por</label>''')
rep('''      <button class="btn" type="button" id="fltBtn" aria-expanded="false" aria-controls="fltBox">Filtros</button>
      <div class="menu sizebox">
        <button class="btn" type="button" id="sizeBtn" aria-haspopup="menu" aria-expanded="false" aria-controls="sizeMenu" aria-label="Tamaño de letra y versión" title="Tamaño de letra y versión">Aa</button>
        <div class="menu-pop" id="sizeMenu" role="menu" aria-label="Tamaño de letra y versión" hidden></div>
      </div>
    </div>''', '''      <button class="btn" type="button" id="fltBtn" aria-expanded="false" aria-controls="fltBox">Filtros</button>
    </div>''')
# barra fija de la lectura (aparece al bajar, cuando ya no se ve el título)
rep('''        <div class="ls-body" id="listBody"></div>''', '''        <div class="rd-run" id="rdRun" hidden>
          <span class="rd-run-t" id="rdRunT"></span>
          <span class="rd-run-b">
            <button class="btn" type="button" id="rdPrev" aria-label="Capítulo anterior">←</button>
            <button class="btn" type="button" id="rdNext" aria-label="Capítulo siguiente">→</button>
            <button class="btn" type="button" id="rdListen" aria-pressed="false" aria-label="Escuchar en voz alta" title="Escuchar en voz alta">''' + SPK + '''</button>
          </span>
        </div>
        <div class="ls-body" id="listBody"></div>''')
# hoja de un versículo
rep('''<dialog class="wd" id="wd" aria-labelledby="wdWord">''', '''<dialog class="rds" id="rdSheet" aria-labelledby="rdsTitle">
  <div class="rds-grab" aria-hidden="true"></div>
  <div class="rds-head"><h2 id="rdsTitle"></h2><button class="btn rds-x" type="button" id="rdsClose" aria-label="Cerrar">×</button></div>
  <div class="rds-acts">
    <button class="btn" type="button" id="rdsListen">''' + SPK + '''<span>Escuchar desde aquí</span></button>
    <button class="btn rds-go" type="button" id="rdsStudy"><span>Ver en Estudio</span><span aria-hidden="true">→</span></button>
  </div>
  <section class="rds-sec" aria-labelledby="rdsRefsH">
    <div class="rds-lab"><h3 id="rdsRefsH">Conexiones más votadas</h3><button class="linkbtn" type="button" id="rdsAll" hidden></button></div>
    <ul class="rds-refs" id="rdsRefs"></ul>
  </section>
  <section class="rds-sec" aria-labelledby="rdsWordsH">
    <div class="rds-lab"><h3 id="rdsWordsH">Griego</h3><button class="linkbtn" type="button" id="rdsWordsAll" hidden></button></div>
    <div class="rds-ws" id="rdsWords"></div>
  </section>
</dialog>
<dialog class="wd" id="wd" aria-labelledby="wdWord">''')

# ---------- estilos ----------
rep('''.ord-row { display: flex; align-items: flex-end; gap: 8px; }''', '''.ord-row { display: flex; align-items: flex-end; gap: 8px; }
/* Estudio o Lectura, junto a «Aa». En Lectura no hacen falta «Ordenar por» ni «Filtros» (son para las conexiones) */
.mode-row { display: flex; align-items: center; gap: 8px; flex: 1 1 250px; max-width: 420px; }
.seg { flex: 1 1 auto; min-width: 0; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 2px; padding: 3px; border-radius: 10px; background: var(--grid); }
.seg button { height: 30px; padding: 0 10px; border: 0; border-radius: 8px; background: transparent; color: var(--ink-2); font-weight: 600; }
.seg button:hover { color: var(--ink); }
.seg button[aria-pressed="true"] { background: var(--surface); color: var(--ink); box-shadow: 0 1px 2px rgba(0, 0, 0, 0.16); }
.seg button:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }
:root[data-theme="dark"] .seg button[aria-pressed="true"] { background: var(--axis); }   /* en oscuro, el elegido más claro que el fondo */
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) .seg button[aria-pressed="true"] { background: var(--axis); } }
@media (min-width: 641px) { .mode-row { margin-top: 22px; } }
body.rd-on .ord-row, body.rd-on #fltBox { display: none !important; }
/* lectura de corrido */
.rd { max-width: 38em; margin: 0 auto; padding: 4px 2px 8px; font: 400 calc(18px * var(--fs)) / 1.65 var(--font-display); color: var(--ink); }
@media (max-width: 480px) { .rd { font-size: calc(17px * var(--fs)); } }
.rd.two { max-width: 90em; }
.rd-blk + .rd-blk { margin-top: 1.3em; padding-top: 1em; border-top: 1px solid var(--grid); }
.rd-h { margin: 0 0 0.45em; font: 600 1.08em/1.25 var(--font-display); }
.rd-cols.two { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 32px; }
@media (max-width: 760px) { .rd-cols.two { grid-template-columns: minmax(0, 1fr); gap: 1.1em; } }
.rd-lab { margin: 0 0 0.3em; font: 600 12px/1.3 var(--font-body); color: var(--ink-2); }
.rd-p { margin: 0 0 0.7em; text-wrap: pretty; }
.rd-poem { margin: 0 0 0.7em; }
.rd-q { margin: 0 0 0.28em; padding-left: 1.5em; text-indent: -1.5em; }
.rd-tit { margin: 0.2em 0 0.45em; font-style: italic; font-size: 0.9em; color: var(--ink-2); }
.rd-book { margin: 1.1em 0 0.35em; font: 600 1.12em/1.25 var(--font-display); }
.rd-ch { margin: 1em 0 0.3em; font: 600 0.8em/1.3 var(--font-body); color: var(--ink-2); }
.rd-n { padding: 8px 3px 8px 1px; border-radius: 4px; color: var(--ink-2); font: 600 0.58em/1 var(--font-body); vertical-align: 0.55em; font-variant-numeric: tabular-nums; text-decoration: none; cursor: pointer; -webkit-tap-highlight-color: rgba(0, 0, 0, 0.08); }
.rd-n:hover, .rd-cn:hover { color: var(--ink); text-decoration: underline; text-underline-offset: 2px; }
.rd-cn { float: left; display: block; margin: 0.1em 0.14em 0 0; color: var(--ink); font: 600 2.9em/0.8 var(--font-display); text-decoration: none; cursor: pointer; }
.rd-v.tts-cur, .rd-v.flash { background: var(--grid); border-radius: 4px; box-shadow: 0 0 0 3px var(--grid); -webkit-box-decoration-break: clone; box-decoration-break: clone; }
.rd-nav { margin: 1.6em 0 0.4em; padding-top: 1em; border-top: 1px solid var(--grid); font-family: var(--font-body); }
.rd-end { margin: 0 0 10px; font-size: 13px; color: var(--ink-2); text-align: center; }
.rd-nav-b { display: grid; grid-template-columns: repeat(auto-fit, minmax(0, 1fr)); gap: 8px; max-width: 520px; margin: 0 auto; }
.rd-nav-b .btn { height: 44px; padding: 0 10px; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.rd-nav-b .rd-next { background: var(--ink); border-color: var(--ink); color: var(--surface); }
.rd-nav-b .rd-next:hover { background: var(--ink); opacity: 0.88; }
/* encima del texto (el margen negativo evita que el texto salte al aparecer) */
.rd-run { position: sticky; top: 0; z-index: 6; height: 50px; margin-bottom: -50px; box-sizing: border-box; display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 0 12px 0 16px; background: var(--surface); border-bottom: 1px solid var(--grid); box-shadow: 0 6px 14px rgba(0, 0, 0, 0.06); }
.rd-run[hidden] { display: none; }
.rd-run-t { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font: 600 17px/1.2 var(--font-display); }
.rd-run-b { display: flex; gap: 6px; flex: none; }
.rd-run-b .btn { width: 36px; padding: 0; display: grid; place-items: center; }
.rd-run-b .btn[hidden] { display: none; }
#rdListen svg, .rds svg { width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
#rdListen svg .f, .rds svg .f { fill: currentColor; }
#rdListen[aria-pressed="true"] { background: var(--ink); border-color: var(--ink); color: var(--surface); }
/* hoja de un versículo: abajo en el teléfono, al centro en la computadora */
.rds { width: min(560px, 100vw); max-width: 100vw; max-height: 88vh; margin: auto auto 0; padding: 6px 16px 18px; border: 0; border-radius: 16px 16px 0 0; background: var(--surface); color: var(--ink); box-shadow: 0 -10px 30px rgba(0, 0, 0, 0.25); overscroll-behavior: contain; box-sizing: border-box; }
.rds::backdrop { background: rgba(0, 0, 0, 0.4); }
@media (min-width: 700px) { .rds { margin: auto; border-radius: 14px; padding-top: 14px; } .rds-grab { display: none; } }
.rds-grab { width: 38px; height: 4px; margin: 4px auto 8px; border-radius: 2px; background: var(--axis); }
.rds-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
.rds-head h2 { margin: 0; font: 600 23px/1.15 var(--font-display); }
.rds-x { width: 36px; padding: 0; font-size: 22px; line-height: 1; }
.rds-acts { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; margin: 12px 0 4px; }
.rds-acts .btn { height: 44px; display: flex; align-items: center; justify-content: center; gap: 7px; padding: 0 8px; border-radius: 10px; font-weight: 600; }
.rds-acts .btn[hidden] { display: none; }
.rds-acts .rds-go { background: var(--ink); border-color: var(--ink); color: var(--surface); }
@media (max-width: 380px) { .rds-acts .btn { padding: 0 6px; } #rdsListen svg { display: none; } }   /* «Escuchar desde aquí» en un renglón */
.rds-acts .rds-go:hover { background: var(--ink); opacity: 0.88; }
.rds-sec { margin-top: 12px; }
.rds-lab { display: flex; align-items: baseline; justify-content: space-between; gap: 10px; margin-bottom: 4px; }
.rds-lab h3 { margin: 0; font: 600 12px/1.3 var(--font-body); color: var(--ink-2); }
.rds-lab .linkbtn { font-size: 13px; }
.rds-refs { margin: 0; padding: 0; list-style: none; }
.rds-refs li { border-top: 1px solid var(--grid); }
.rds-refs a { display: block; padding: 9px 2px; color: inherit; text-decoration: none; border-radius: 6px; }
.rds-refs a:hover { background: var(--grid); }
.rds-rh { display: flex; justify-content: space-between; gap: 10px; font-size: 13.5px; }
.rds-rh span { color: var(--ink-2); white-space: nowrap; }
.rds-rt { display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; margin-top: 3px; font: 400 15px/1.42 var(--font-display); }
.rds-none, .rds-wait { margin: 6px 0; font-size: 13px; color: var(--ink-2); list-style: none; }
.rds-ws { display: flex; flex-wrap: wrap; gap: 6px; }
.rds-w { display: inline-flex; align-items: baseline; gap: 6px; min-height: 38px; padding: 0 11px; border: 1px solid var(--axis); border-radius: 19px; background: var(--surface); color: var(--ink); cursor: pointer; }
.rds-w:hover { background: var(--grid); }
.rds-wo { font: 400 18px/1.2 var(--font-grc); }
.rds-wo:lang(he), .rds-wo:lang(arc) { font: 400 21px/1.25 var(--font-heb); }
.rds-wg { font-size: 13px; color: var(--ink-2); }''')

# ---------- código ----------
JS = r'''
/* ---------- modo Lectura: los mismos pasajes, búsquedas y números Strong, de corrido ----------
   Como en una Biblia impresa: los versículos seguidos forman párrafos con el número pequeño; al empezar un capítulo,
   su número grande; la poesía (Salmos, Job, Proverbios, Cantares y Eclesiastés 3) en renglones, como la marca la BES,
   y el título de cada salmo aparte. Las búsquedas y los números Strong se ven en el orden de la Biblia, con los
   versículos seguidos juntos. Tocar el número de un versículo abre sus conexiones más votadas y sus palabras
   originales. El modo elegido se recuerda en el dispositivo. */
const RD_KEY = 'conexiones-biblia-modo';
const RD_DATA = __RD_DATA__;                             /* data/lectura.json: tramos de poesía y largo de cada título de salmo */
const rd = { on: false, gen: 0, id: '', poem: null, titles: null, headSeen: true, runQ: false };
function rdInit() {
  rd.poem = new Uint8Array(TOTAL); rd.titles = new Map();
  for (const x of RD_DATA.poesia.split(',')) { const [a, n] = x.split('.').map((y) => parseInt(y, 36)); rd.poem.fill(1, a, a + n); }
  for (const x of RD_DATA.titulos.split(',')) { const [v, a, b] = x.split('.').map((y) => parseInt(y, 36)); rd.titles.set(v, [a, b]); }
}
function setMode(on, save) {
  rd.on = !!on; document.body.classList.toggle('rd-on', rd.on);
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
  const T = VT[k] || vtext, col = el('div', 'rd-col'), main = k === mainVer();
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
    let text = t;
    const tl = start && !o.plain ? rd.titles.get(v) : null, tn = tl ? tl[k === 'bes' ? 1 : 0] : 0;
    if (tn) { para = null; poem = null; col.append(el('p', 'rd-tit', t.slice(0, tn).trim())); text = t.slice(tn); }
    const span = el('span', 'rd-v');
    span.dataset.v = String(v); span.dataset.e = String(e); span.dataset.ver = k;
    if (first) { if (say) span.dataset.say = say; } else if (start) span.dataset.say = rdChapSay(v);
    span.append(rdNum(v, e, start && !isPoem && !o.plain));
    if (o.hl && main) span.append(...o.hl(v, e)); else span.append(text);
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
function rdChapNav(c) {
  const nav = el('nav', 'rd-nav'), row = el('div', 'rd-nav-b');
  nav.setAttribute('aria-label', 'Capítulos');
  nav.append(el('p', 'rd-end', 'Fin de ' + chapterName(c)));
  if (c > 0) { const b = el('button', 'btn', '← ' + chapterName(c - 1)); b.type = 'button'; b.addEventListener('click', () => { goChapter(c - 1); scrollToResults(); }); row.append(b); }
  if (c < NCH - 1) { const b = el('button', 'btn rd-next', chapterName(c + 1) + ' →'); b.type = 'button'; b.addEventListener('click', () => { goChapter(c + 1); scrollToResults(); }); row.append(b); }
  nav.append(row);
  return nav;
}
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
function rdSub() {                                     /* «Reina-Valera 1909 · 36 versículos» (otra vez al llegar la BES, en «Las dos») */
  let nv = 0; for (const b of pas.blocks) nv += b.v1 - b.v0 + 1;
  $('lsSub').textContent = rdVerName() + ' · ' + plural(nv, 'versículo', 'versículos');
}
function rdPassages() {
  rdSub();
  const body = $('listBody'), bl = pas.blocks, multi = bl.length > 1, box = el('div', 'rd' + (rdTwo() ? ' two' : ''));
  for (const b of bl) box.append(rdBlock(b.v0, b.v1, { head: multi ? b.label : null, label: b.label }));
  const c = state.sel;
  if (bl.length === 1 && bl[0].v0 === chapStart[c] && bl[0].v1 === chapStart[c] + chapVerses[c] - 1) box.append(rdChapNav(c));
  else {
    const wc = wholeChapterOf();
    if (wc >= 0) {
      const nav = el('div', 'rd-nav'), row = el('div', 'rd-nav-b'), b = el('button', 'btn', 'Leer ' + chapterName(wc) + ' completo');
      b.type = 'button'; b.addEventListener('click', openWholeChapter); row.append(b); nav.append(row); box.append(nav);
    }
  }
  body.append(box);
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
      sp.append(...mark(+sp.dataset.v));
    }
  }).catch(() => {});
}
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
  if (vstate === 'ready' && (verPref !== 'ambas' || VT.bes) && (!t || (OG.lex[t] && OG.conc[t]))) { syncFlt(); syncViewItem(); fill(); return; }   /* ya está todo: sin esperas */
  if (!same) body.textContent = '';
  syncFlt(); syncCopy(); syncViewItem(); syncMenuItems(); rdRunSync();
  if (vstate === 'error') vprom = null;
  const need = [loadVerseText()];
  if (verPref === 'ambas' && !VT.bes) need.push(loadText('bes').catch(() => null));
  if (t) { need.push(ogLex(t), ogConc(t)); if (t === 'H') ogHebFont(); }
  Promise.all(need).then(() => {
    if (gen !== rd.gen || !rd.on) return;
    if (vstate !== 'ready') throw new Error('texto');
    fill();
  }).catch(() => {
    if (gen !== rd.gen) return;
    sub.textContent = 'No se pudo cargar el texto. Revisa la conexión y vuelve a intentarlo.'; vprom = null;
  });
}
/* la barra de arriba: aparece al bajar, cuando ya no se ve el título; dice qué pasaje se está leyendo */
function rdRunSync() {
  const run = $('rdRun'), on = rd.on && !$('resCard').hidden && !rd.headSeen && !!$('listBody').querySelector('.rd-blk');
  run.hidden = !on;
  if (!on) return;
  const nh = $('chNav').hidden;
  for (const [a, b] of [['rdPrev', 'prev'], ['rdNext', 'next']]) {
    const x = $(a), y = $(b);
    x.hidden = nh; x.disabled = y.disabled; x.setAttribute('aria-label', y.getAttribute('aria-label') || ''); x.title = y.title;
  }
  const L = $('lsListen'); $('rdListen').hidden = L.hidden; $('rdListen').setAttribute('aria-pressed', L.getAttribute('aria-pressed') || 'false');
  rdRunLabel();
}
function rdRunLabel() {
  const secs = $('listBody').querySelectorAll('.rd-blk');
  let lab = $('lsTitle').textContent;
  if (secs.length > 1) {
    const y = $('rdRun').getBoundingClientRect().bottom + 4;
    for (const sc of secs) { if (sc.getBoundingClientRect().top <= y) lab = sc.dataset.label; else break; }
  }
  $('rdRunT').textContent = lab;
}
/* ---------- la hoja de un versículo ---------- */
let rdsCur = null;
const RDS_POS = /^(sustantivo|verbo|adjetivo|nombre|título|gentilicio)/;
function rdSheetClose() { const d = $('rdSheet'); if (d.open) { if (d.close) d.close(); else d.removeAttribute('open'); } rdsCur = null; }
function rdSheetOpen(v, e, span) {
  const d = $('rdSheet'); rdsCur = { v, e, span };
  $('rdsTitle').textContent = refText(v, e - v);
  $('rdsListen').hidden = !TTS_OK;
  const raw = pasItems([{ v0: v, v1: e }]), tipOn = tipState === 'ready';
  const items = (tipOn ? raw.filter((it) => state.kinds[it.k || 0]) : raw).sort((a, b) => b.votes - a.votes);
  const seen = new Set(), top = [];
  for (const it of items) { const k = it.ov + ':' + it.ox; if (seen.has(k)) continue; seen.add(k); if (top.length < 3) top.push(it); }
  const ul = $('rdsRefs'); ul.textContent = '';
  for (const it of top) {
    const full = refText(it.ov, it.ox), li = el('li'), a = el('a'), h = el('span', 'rds-rh'), kt = KBY[it.k || 0] ? KBY[it.k || 0].tag : '';
    a.href = hashFor(it.ov, it.ox);
    h.append(el('b', null, full), el('span', null, plural(it.votes, 'voto', 'votos') + (kt ? ' · ' + kt : '')));
    a.append(h, el('span', 'rds-rt', vstate === 'ready' ? passageText(it.ov, it.ox) : ''));
    a.addEventListener('click', (ev) => {
      if (ev.button !== 0 || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
      ev.preventDefault(); rdSheetClose(); goTo(full);
    });
    li.append(a); ul.append(li);
  }
  if (!top.length) ul.append(el('li', 'rds-none', 'No tiene conexiones con ' + plural(minVotes(), 'voto', 'votos') + ' o más.'));
  const all = $('rdsAll'); all.hidden = items.length <= top.length; all.textContent = 'Ver las ' + fmt(items.length);   /* las mismas que en Estudio */
  const t = ogTest(v), wb = $('rdsWords'), wa = $('rdsWordsAll'), la = ogLangAttr(v);
  $('rdsWordsH').textContent = ogLang(v);
  wb.textContent = ''; wb.dir = t === 'H' ? 'rtl' : 'ltr'; wa.hidden = true;
  wb.append(el('p', 'rds-wait', 'Cargando…'));
  if (t === 'H') ogHebFont();
  Promise.all([ogLex(t), ogBook(chapBook[verseChap[v]])]).then(() => {
    if (!rdsCur || rdsCur.v !== v) return;
    const L = OG.lex[t], picks = [];
    let total = 0;
    for (let k = v; k <= e; k++) for (const w of ogWords(k)) {
      total++;
      const en = L.e[w.ids[w.mi]], pos = en ? L.pos[en[3]] || '' : '';
      if (picks.length < 8 && RDS_POS.test(pos)) picks.push([k, w]);
    }
    wb.textContent = '';
    for (const [k, w] of picks) {
      const wo = w.o.split('/').join('').replace(/[\s,.;:·\u0387\u037e\u05be\u05c3]+$/u, '');   /* sin la puntuación del final */
      const b = el('button', 'rds-w'), o = el('span', 'rds-wo', wo), g = el('span', 'rds-wg', w.g);
      b.type = 'button'; o.lang = la; o.dir = t === 'H' ? 'rtl' : 'ltr'; g.dir = 'ltr';
      b.append(o, g); b.setAttribute('aria-label', wo + ', ' + w.tr + ': ' + w.g);
      b.addEventListener('click', () => { rdSheetClose(); ogShow(k, w.i); });
      wb.append(b);
    }
    if (!picks.length) wb.append(el('p', 'rds-wait', 'Sin palabras originales para este versículo.'));
    wa.hidden = total <= picks.length; wa.textContent = 'Las ' + total + ' palabras';
  }, () => { if (rdsCur && rdsCur.v === v) { wb.textContent = ''; wb.append(el('p', 'rds-wait', 'No se pudieron cargar las palabras originales. Revisa la conexión.')); } });
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
  d.scrollTop = 0;
}
/* pasar a estudiar el versículo (con sus palabras originales abiertas, si se pidió) */
function rdStudy(withOg) {
  const c = rdsCur; if (!c) return;
  rdSheetClose();
  if (withOg) ogOpen.add(c.v);
  setMode(false, true);
  const before = pas.text;
  goTo(refText(c.v, c.e - c.v));
  if (pas.text === before) { renderLista(); scrollToResults(); }
}
function rdListenHere() {
  const c = rdsCur; if (!c) return;
  rdSheetClose();
  ttsStartAt(c.span && c.span.isConnected ? c.span : $('listBody').querySelector('.rd-v[data-v="' + c.v + '"]'));
}
/* el texto de la lectura, para copiar: la cita arriba y cada versículo con su número */
function rdAsText() {
  const out = [$('lsTitle').textContent + ' (' + (rdTwo() ? 'RV1909 y BES' : verShort()) + ')'];
  const line = (p) => [...p.querySelectorAll('.rd-v')].map((sp) => {
    const nb = sp.querySelector(':scope > .rd-n, :scope > .rd-cn'), v = +sp.dataset.v, e = +sp.dataset.e;
    return (e > v ? verseNo(v) + '-' + verseNo(e) : verseNo(v)) + ' ' + [...sp.childNodes].filter((x) => x !== nb).map((x) => x.textContent).join('').trim();
  }).join(' ');
  for (const sec of $('listBody').querySelectorAll('.rd-blk')) {
    if (sec.querySelector('.rd-h')) out.push('', sec.dataset.label);
    for (const col of sec.querySelectorAll('.rd-col')) {
      for (const n of col.children) {
        if (n.classList.contains('rd-p')) out.push('', line(n));
        else if (n.classList.contains('rd-poem')) { out.push(''); for (const q of n.children) out.push(line(q)); }
        else out.push('', n.textContent);
      }
    }
  }
  return out.join('\n').replace(/\n{3,}/g, '\n\n').trim();
}
function wireMode() {
  let saved = '';
  try { saved = localStorage.getItem(RD_KEY) || ''; } catch (_) { /* sin memoria */ }
  setMode(saved === 'lectura', false);
  $('modeSeg').addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('button[data-mode]'); if (!b) return;
    const on = b.dataset.mode === 'lectura'; if (on === rd.on) return;
    setMode(on, true); renderLista();
    sr.textContent = on ? 'Modo Lectura: el texto de corrido.' : 'Modo Estudio: cada versículo con sus conexiones.';
  });
  $('listBody').addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('.rd-n, .rd-cn'); if (!b) return;
    if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;   /* con Ctrl o Cmd, el versículo en otra pestaña */
    e.preventDefault();
    rdSheetOpen(+b.dataset.v, +b.dataset.e, b.closest('.rd-v'));
  });
  $('listBody').addEventListener('keydown', (e) => {   /* como botón: también con la barra espaciadora */
    if (e.key !== ' ' || !e.target.matches || !e.target.matches('.rd-n, .rd-cn')) return;
    e.preventDefault(); e.target.click();
  });
  $('rdsClose').addEventListener('click', rdSheetClose);
  $('rdsStudy').addEventListener('click', () => rdStudy(false));
  $('rdsAll').addEventListener('click', () => rdStudy(false));
  $('rdsWordsAll').addEventListener('click', () => rdStudy(true));
  $('rdsListen').addEventListener('click', rdListenHere);
  const d = $('rdSheet');
  d.addEventListener('click', (e) => { if (e.target === d) rdSheetClose(); });   /* toque afuera de la hoja */
  d.addEventListener('close', () => { rdsCur = null; });
  $('rdPrev').addEventListener('click', () => { $('prev').click(); scrollToResults(); });   /* el capítulo nuevo, desde su principio */
  $('rdNext').addEventListener('click', () => { $('next').click(); scrollToResults(); });
  $('rdListen').addEventListener('click', () => $('lsListen').click());
  if ('IntersectionObserver' in window) {
    new IntersectionObserver((en) => { rd.headSeen = en[0].isIntersecting; rdRunSync(); }).observe(document.querySelector('#resCard .ls-head'));
  }
  window.addEventListener('scroll', () => {
    if (rd.runQ || $('rdRun').hidden) return;
    rd.runQ = true; requestAnimationFrame(() => { rd.runQ = false; rdRunLabel(); });
  }, { passive: true });
}
'''
rep('''/* ---------- hebreo, arameo y griego: las palabras originales de cada versículo ----------''',
    JS.lstrip('\n').replace('__RD_DATA__', json.dumps(DATA, separators=(',', ':'))) + '''
/* ---------- hebreo, arameo y griego: las palabras originales de cada versículo ----------''')

# en Lectura, renderLista dibuja la lectura (pasajes, búsquedas y números Strong)
rep('''  hideVtip(); setMenu(false); pressCancel(); ttsKick();
  if (pas.word) { renderWord(); return; }''', '''  hideVtip(); setMenu(false); pressCancel(); ttsKick(); rdSheetClose();
  if (rd.on) { renderLectura(); return; }
  if (pas.word) { renderWord(); return; }''')
rep('''  wireLista(); wireSources(); wireSize(); wireRecent(); wireTts(); showNews();''',
    '''  wireMode(); wireLista(); wireSources(); wireSize(); wireRecent(); wireTts(); showNews();''')

# copiar: en Lectura, el texto de corrido
rep('''function syncCopy() {
  const b = $('lsCopy'), ok = !!(ls.cur && ls.cur.items.length) && vstate === 'ready';''', '''function syncCopy() {
  if (rd.on) {
    const b = $('lsCopy'), ok = vstate === 'ready' && !!$('listBody').querySelector('.rd-v');
    b.disabled = !ok; b.title = ok ? 'Copiar el texto de la lectura, con la cita y los números de versículo' : 'Se activa cuando termina de cargar el texto.';
    return;
  }
  const b = $('lsCopy'), ok = !!(ls.cur && ls.cur.items.length) && vstate === 'ready';''')
rep('''async function onCopy() {
  if (!ls.cur || !ls.cur.items.length || vstate !== 'ready') return;
  const t = listAsText(), fb = $('lsFallback');''', '''async function onCopy() {
  if (rd.on) {
    if (vstate !== 'ready' || !$('listBody').querySelector('.rd-v')) return;
    const t = rdAsText(), fb = $('lsFallback');
    fb.hidden = true;
    if (await copyText(t)) { toast('Texto copiado'); sr.textContent = 'Texto copiado.'; }
    else { fb.value = t; fb.hidden = false; fb.focus(); fb.select(); fb.scrollTop = 0; $('lsMsg').textContent = 'No se pudo copiar automáticamente: el texto quedó seleccionado aquí abajo; cópialo con Ctrl+C (o Cmd+C).'; }
    return;
  }
  if (!ls.cur || !ls.cur.items.length || vstate !== 'ready') return;
  const t = listAsText(), fb = $('lsFallback');''')
# menú ⋮ en Lectura: sin contraer/expandir ni vistas; «Copiar el texto»
rep('''  const ch = $('lsChap');
  ch.hidden = c < 0;
  if (c >= 0) ch.querySelector('span').textContent = 'Ver ' + chapterName(c) + ' completo';
}''', '''  const ch = $('lsChap');
  ch.hidden = c < 0;
  if (c >= 0) ch.querySelector('span').textContent = (rd.on ? 'Leer ' : 'Ver ') + chapterName(c) + ' completo';
  $('lsCopy').querySelector('span').textContent = rd.on ? 'Copiar el texto' : 'Copiar lista';
  if (rd.on) { for (const id of ['lsClose', 'lsOpen', 'lsView', 'lsFull']) $(id).hidden = true; $('lsCopy').hidden = false; }
}''')
# «Ver el capítulo completo» en Lectura: se queda en el versículo de donde se vino
rep('''  requestAnimationFrame(() => {                         /* se queda en el versículo de donde se vino, marcado un momento */
    const g = $('listBody').querySelector('.ls-grp[data-v="' + v + '"]');''', '''  requestAnimationFrame(() => {                         /* se queda en el versículo de donde se vino, marcado un momento */
    if (rd.on) {
      const sp = $('listBody').querySelector('.rd-v[data-v="' + v + '"]');
      if (!sp) return;
      window.scrollTo(0, Math.max(0, sp.getBoundingClientRect().top + window.scrollY - 72));
      sp.classList.add('flash'); setTimeout(() => sp.classList.remove('flash'), 1900);
      return;
    }
    const g = $('listBody').querySelector('.ls-grp[data-v="' + v + '"]');''')

# ---------- la voz en Lectura: de corrido, con la cita solo al empezar y al cambiar de capítulo ----------
rep('''function ttsItems() {
  const out = [];''', '''function ttsItems() {
  const out = [];
  if (rd.on) {                                          /* Lectura: cada versículo (o fila de la RV1909), en el orden en que se ve */
    for (const e of $('listBody').querySelectorAll('.rd-v[data-v]')) out.push({ e, own: false, rd: true, key: 'v:' + e.dataset.ver + ':' + e.dataset.v });
    return out;
  }''')
rep('''function ttsParts(it) {
  const v = +it.e.dataset.v;''', '''function ttsParts(it) {
  if (it.rd) {                                          /* Lectura: la cita solo donde la marca la página (al empezar un pasaje o un capítulo) */
    const v = +it.e.dataset.v, x = +it.e.dataset.e - v, T = VT[it.e.dataset.ver] || vtext, tx = T[v] || '';
    const say = it.say != null ? it.say : it.e.dataset.say, parts = say ? [say + '.'] : [];
    if (/[\\p{L}\\p{N}]/u.test(tx)) parts.push(...ttsChunks(tx)); else return null;
    const bk = chapBook[verseChap[v]], full = refText(v, x);
    return { parts, short: BOOKS[bk][1] + ' ' + full.slice(BOOKS[bk][0].length + 1) };
  }
  const v = +it.e.dataset.v;''')
rep('''  + '|' + verPref + '|' + (ls.cur ? ls.cur.view : '');''', '''  + '|' + verPref + '|' + (ls.cur ? ls.cur.view : '') + '|' + (rd.on ? 'L' : 'E');''')
rep('''  const top = hd && !hd.classList.contains('nostick') ? hd.offsetHeight : 0;
  if (r.top >= top + 2 && r.bottom <= bottom - 2) return;''', '''  const top = rd.on ? $('rdRun').offsetHeight || 50 : hd && !hd.classList.contains('nostick') ? hd.offsetHeight : 0;   /* en Lectura, la barra de arriba */
  if (r.top >= top + 2 && r.bottom <= bottom - 2) return;''')
rep('''function ttsPause() {''', '''/* «Escuchar desde aquí» (hoja de un versículo): empieza en ese versículo y dice su cita */
function ttsStartAt(span) {
  if (!TTS_OK || !span) return;
  if (TTS.state !== 'off') ttsStop();
  const it = ttsItems().find((x) => x.e === span); if (!it) return;
  it.say = ttsRef(+span.dataset.v, +span.dataset.e - +span.dataset.v);
  const p = ttsParts(it); if (!p) return;
  ttsPickVoice();
  TTS.state = 'play'; TTS.ok = false; TTS.page = ttsPageKey();
  ttsUi(); ttsSet(it, p); ttsWake(true);
  ttsSay();
}
function ttsPause() {''')
rep('''  lb.setAttribute('aria-pressed', String(on)); lb.setAttribute('aria-label', t); lb.title = t;''',
    '''  lb.setAttribute('aria-pressed', String(on)); lb.setAttribute('aria-label', t); lb.title = t;
  $('rdListen').setAttribute('aria-pressed', String(on)); $('rdListen').setAttribute('aria-label', t); $('rdListen').title = t;''')
rep('''  $('lsListen').hidden = !has;''', '''  $('lsListen').hidden = !has;
  rdRunSync();''')

# ---------- novedades ----------
rep('''const NOVEDADES = {
  id: '2026-11-30.1', fecha: '30 de noviembre de 2026',
  consejos: [
    ['Nuevo: escuchar.', ' Toca la bocina, junto a ⋮, y la voz de tu teléfono lee el versículo y sus conexiones, en la versión que elegiste en «Aa». Lo que está leyendo se marca en la lista.',
      ' Abre la página en Chrome o Safari: junto a ⋮ aparece una bocina, y la voz del teléfono lee el versículo y sus conexiones.'],
    ['Abajo están los controles:', ' anterior, pausa, siguiente, velocidad y, si tu teléfono tiene varias, la voz.'],
    ['¿Solo el capítulo?', ' Con «Contraer todo» (en ⋮) se escuchan solo los versículos que estudias, sin sus conexiones.']
  ]
};''', '''const NOVEDADES = {
  id: '2026-11-30.2', fecha: '30 de noviembre de 2026',
  consejos: [
    ['Nuevo: modo Lectura.', ' Junto a «Aa», elige «Lectura» y el pasaje se ve de corrido, como en una Biblia impresa, con los salmos en renglones. «Estudio» vuelve a las conexiones.'],
    ['Toca el número de un versículo', ' para ver sus conexiones más votadas y sus palabras en hebreo o griego, o para pasar a estudiarlo.'],
    ['La bocina lee de corrido:', ' dice la cita al empezar y después solo avisa cuando cambia de capítulo.',
      ' en Chrome o Safari aparece junto a ⋮; dice la cita al empezar y después solo avisa cuando cambia de capítulo.']
  ]
};''')

# ---------- fuentes y método ----------
rep('''    <p><b>Escuchar.</b>''', '''    <p><b>Lectura de corrido.</b> En el modo Lectura, los versículos seguidos forman párrafos y la poesía (Salmos, Job, Proverbios, Cantares y Eclesiastés 3) va en renglones, como la marca la Biblia en Español Sencillo; la misma forma se usa para la RV1909. El título de cada salmo va aparte: en la BES viene marcado y en la RV1909 llega hasta el final de su primera oración. En las búsquedas, los versículos se ven en el orden de la Biblia, y los que van seguidos, juntos.</p>
    <p><b>Escuchar.</b>''')

open(f'{W}/build/index.html', 'w', encoding='utf-8').write(s)
print('ok')
