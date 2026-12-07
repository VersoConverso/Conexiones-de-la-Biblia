r"""v77: Memorizar: «Memorizar también la cita» marcada desde el principio; al empezar, sin distracciones; confirmar antes
de quitar uno de la lista; compartirlo con su texto (aunque sea de otra versión) y un enlace que lo agrega en el otro
teléfono. Mantener presionada la lupa («Ver»): lo que se puede hacer con lo escrito. El nuevo orden de arriba (el ícono con
el nombre, la versión y «Aa»; el buscador; el libro, el capítulo y Lectura o Estudio) y la barra de abajo (Biblia, Notas y
marcadores, Mis estudios, Memorizar). Buscar por libro, capítulo y versículo. Al abrir: Lectura, en el último pasaje."""
import os, re, sys
W = '..'
s = open(f'{W}/index.v76_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:180])
    s = s.replace(old, new)

rep("""  version: 76, fecha: '2 de diciembre de 2026',""", """  version: 77, fecha: '4 de diciembre de 2026',""")
SHARE = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="18" cy="5.5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="M8.2 10.8l7.6-4.1M8.2 13.2l7.6 4.1"/></svg>'

# ======================= A. Memorizar: la cita marcada; sin distracciones al empezar; confirmar al quitar =======================
rep("""function mzCiteGet() { try { return localStorage.getItem(MZ_CITE) === '1'; } catch (_) { return false; } }""",
    """function mzCiteGet() { try { return localStorage.getItem(MZ_CITE) !== '0'; } catch (_) { return true; } }   /* marcada, si no la quitó */""")
rep("""<span>Memorizar también la cita, al final</span>""", """<span>Memorizar también la cita</span>""")
rep("""  const d = $('mzDlg');
  $('mzTitle').textContent = mzLabel(it);""", """  const d = $('mzDlg'), fresh = !d.open;
  $('mzTitle').textContent = mzLabel(it);""")
rep("""  stDlgShow(d); if (!kp) { d.scrollTop = 0; $('mzBox').scrollTop = 0; }
  const go = () => {""", """  stDlgShow(d); if (!kp) { d.scrollTop = 0; $('mzBox').scrollTop = 0; }
  if (fresh) { mzFocus(true); if (o.msg) mzToast(o.msg); }   /* al empezar a memorizar: sin distracciones (el aviso, arriba) */
  const go = () => {""")
rep("""function mzMeta(msg) {
  const it = mz.it, m = $('mzMeta'); if (!it) return;
  if (msg) { m.textContent = msg; return; }""", """function mzToast(msg) {                                 /* sin distracciones no se ve lo de arriba: el aviso, unos segundos */
  let t = $('mzToast');
  if (!t) { t = el('div', 'mz-toast'); t.id = 'mzToast'; t.setAttribute('role', 'status'); $('mzDlg').append(t); }
  t.textContent = msg; t.hidden = false; clearTimeout(mz.toastT);
  mz.toastT = setTimeout(() => { t.hidden = true; }, 4200);
}
function mzMeta(msg) {
  const it = mz.it, m = $('mzMeta'); if (!it) return;
  if (msg) { m.textContent = msg; if (mzFocusOn()) mzToast(msg); return; }""")
rep(""".mzl-x:hover { background: var(--grid); color: var(--ink); }""",
    """.mzl-x:hover { background: var(--grid); color: var(--ink); }
.mzl-x svg:not(.xi) { width: 19px; height: 19px; fill: none; stroke: currentColor; stroke-width: 1.9; stroke-linecap: round; stroke-linejoin: round; }
/* antes de quitar uno: «¿Quitar …?», con «Cancelar» y «Quitar» */
.src-body .mzl-list > li.mzl-ask { flex-wrap: wrap; }
.mzl-ask .mzl-it { flex-basis: 0; }                      /* el pasaje y sus botones siguen en su renglón; la pregunta, abajo */
.mzl-q { flex: 1 0 100%; display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin: 0 0 8px; padding: 9px 10px; border-radius: 8px; background: var(--grid); }
.mzl-qt { flex: 1 1 12em; min-width: 0; font-weight: 600; }
.mzl-qb { display: flex; gap: 8px; margin-left: auto; }
.mzl-q .btn { height: 34px; }
.mzl-q .btn.mzl-yes { background: var(--ink); border-color: var(--ink); color: var(--surface); }
/* sin distracciones, el aviso arriba (lo de arriba está oculto) */
.mz-toast { position: fixed; z-index: 4; left: 50%; top: calc(12px + env(safe-area-inset-top, 0px)); transform: translateX(-50%); width: max-content; max-width: calc(100vw - 32px); padding: 9px 16px; border-radius: 12px; background: var(--ink); color: var(--surface); font-size: 14px; line-height: 1.35; text-align: center; box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25); }
.mz-toast[hidden] { display: none; }""")
rep("""    x.innerHTML = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>';
    x.setAttribute('aria-label', 'Quitar ' + lab); x.title = 'Quitar de la lista';
    x.addEventListener('click', () => mzRemove(it));
    li.append(b, x); ul.append(li);""", """    x.innerHTML = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>';
    x.setAttribute('aria-label', 'Quitar ' + lab); x.title = 'Quitar de la lista';
    x.addEventListener('click', () => mzAsk(li, it));
    const sh = el('button', 'mzl-x mzl-sh'); sh.type = 'button'; sh.innerHTML = '""" + SHARE + """';
    sh.setAttribute('aria-label', 'Compartir ' + lab); sh.title = 'Compartir';
    sh.addEventListener('click', () => mzShare(it));
    li.append(b, sh, x); ul.append(li);""")
rep("""function mzRemove(it) {                                 /* quitarlo, con «Deshacer» */""",
    """function mzAsk(li, it) {                                /* antes de quitarlo, que lo confirme */
  for (const o of $('mzUl').querySelectorAll('li.mzl-ask')) if (o !== li) mzAskOff(o);
  if (li.classList.contains('mzl-ask')) return;
  li.classList.add('mzl-ask');
  const q = el('div', 'mzl-q'), no = el('button', 'btn', 'Cancelar'), yes = el('button', 'btn mzl-yes', 'Quitar');
  no.type = 'button'; yes.type = 'button';
  const bx = el('span', 'mzl-qb'); bx.append(no, yes);                 /* los dos juntos (si no caben, abajo a la derecha) */
  q.append(el('span', 'mzl-qt', '¿Quitar ' + mzLabel(it) + ' de tu lista?'), bx);
  li.append(q);
  no.addEventListener('click', () => { mzAskOff(li); const x = li.querySelector('.mzl-x:not(.mzl-sh)'); if (x) x.focus(); });
  yes.addEventListener('click', () => mzRemove(it));
  try { yes.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
}
function mzAskOff(li) { li.classList.remove('mzl-ask'); const q = li.querySelector('.mzl-q'); if (q) q.remove(); }
function mzRemove(it) {                                 /* quitarlo, con «Deshacer» */""")

rep("""function mzFocus(on) {
  const d = $('mzDlg'), b = $('mzFull');
  if (on === mzFocusOn()) return;
  d.classList.toggle('mz-focus', on);""", """function mzFocus(on) {
  const d = $('mzDlg'), b = $('mzFull');
  if (on === mzFocusOn()) return;
  d.classList.toggle('mz-focus', on);
  if (!on && $('mzToast')) $('mzToast').hidden = true;  /* el aviso ya se ve arriba, en su lugar */""")

# ======================= B. compartir un versículo de memoria: su texto y un enlace =======================
rep("""      <div class="mz-row"><button class="btn" type="button" id="mzEdit">""",
    """      <div class="mz-row"><button class="btn" type="button" id="mzShare">""" + SHARE + """<span>Compartir</span></button></div>
      <div class="mz-row"><button class="btn" type="button" id="mzEdit">""")
rep("""  if (!t || t === 'fuentes' || /^estudio=/.test(t)) return null;   /* #estudio=… lo abre su propio código */""",
    """  if (!t || t === 'fuentes' || /^(estudio|memorizar)=/.test(t)) return null;   /* #estudio=… y #memorizar=… los abre su propio código */""")
rep("""  if (/^#estudio=/.test(location.hash)) { stFromHash(); return; }""",
    """  if (/^#estudio=/.test(location.hash)) { stFromHash(); return; }
  if (/^#memorizar=/.test(location.hash)) { mzFromHash(); return; }""")
rep("""  if (/^#estudio=/.test(location.hash)) stFromHash();  /* un estudio compartido */""",
    """  if (/^#estudio=/.test(location.hash)) stFromHash();  /* un estudio compartido */
  if (/^#memorizar=/.test(location.hash)) mzFromHash();   /* un versículo de memoria compartido */""")
rep("""/* desde la hoja o el menú ⋮: lo agrega (si no está) y lo abre */
function mzFrom(v, x) {""", """/* ---- compartir: el texto (el suyo, si lo cambió por el de otra versión) y un enlace #memorizar=… que, al abrirlo, lo
   agrega a «Mis versículos de memoria» del otro teléfono y lo abre para practicarlo ---- */
const mzHash = (it) => '#memorizar=' + stB64(JSON.stringify({ v: 1, p: [it.v, it.x, it.k], ...(it.c ? { c: it.c, cv: it.cv || '' } : {}) }));
function mzFullText(it) {                               /* todo lo que se memoriza (sin la cita) */
  if (it.c) return it.c;
  if (!VT[it.k]) return '';
  if (!rd.poem) rdInit();
  return mzRows(it.k, it.v, it.x).map((r) => { const [t, off] = mzRowText(it.k, r); return t.slice(off); }).join(' ').replace(/\\s+/g, ' ').trim();
}
function mzNote(msg) {                                  /* el aviso, en la ventana que está abierta */
  if ($('mzDlg').open) mzMeta(msg);
  else if ($('mzList').open) { const m = $('mzMsg'); m.classList.remove('err'); m.textContent = msg; }
  else toast(msg);
}
async function mzShare(it) {
  if (!it) return;
  const ref = mzLabel(it), tx = mzFullText(it), out = [ref + ' (' + mzVer(it) + ')'];
  if (tx) out.push(tx);
  out.push('', 'Apréndelo de memoria en Conexiones de la Biblia:', SITE + mzHash(it));
  const text = out.join('\\n'), data = { title: ref + ' · Conexiones de la Biblia', text };
  let can = false;
  try { can = !!navigator.share && (!navigator.canShare || navigator.canShare(data)); } catch (_) { can = false; }
  if (can) {
    try { await navigator.share(data); return; }        /* en el mismo toque, sin esperar antes */
    catch (e) { if (e && e.name === 'AbortError') return; }
  }
  const ok = await copyText(text);
  mzNote(ok ? 'Se copió el mensaje con el enlace: pégalo donde quieras compartirlo.' : 'No se pudo compartir.');
}
function mzUnhash() { if (/^#memorizar=/.test(location.hash)) setHash(curHash() || location.pathname + location.search, false); }
function mzFromHash() {
  let o = null;
  try { o = JSON.parse(stUnB64(decodeURIComponent(location.hash.slice(11)))); } catch (_) { o = null; }
  const p = o && Array.isArray(o.p) ? o.p : null, n = p ? mzClean({ v: p[0], x: p[1], k: p[2], c: o.c, cv: o.cv }) : null;
  mzUnhash();
  if (!n) { toast('No se pudo abrir el pasaje: el enlace está incompleto.'); return; }
  let it = mzFind(n.v, n.x, n.k), msg = 'Ya estaba en «Mis versículos de memoria».';
  if (!it) {
    const L = mzLoad();
    if (L.length >= MZ_MAXN) { toast('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.'); return; }
    it = { v: n.v, x: n.x, k: n.k, t: Date.now(), b: 0, d: mzToday(), r: -1, f: -1, n: 0, ...(n.c ? { c: n.c, cv: n.cv } : {}) };
    L.push(it); mzStore(); mzHomeSync();
    msg = 'Te compartieron este pasaje y se agregó a «Mis versículos de memoria».';
  }
  mzOpen(it, { msg });
}
/* desde la hoja o el menú ⋮: lo agrega (si no está) y lo abre */
function mzFrom(v, x) {""")
rep("""  $('mzX').addEventListener('click', () => { mzFocus(false); stDlgHide(d); });""",
    """  $('mzX').addEventListener('click', () => { mzFocus(false); stDlgHide(d); });
  $('mzShare').addEventListener('click', () => mzShare(mz.it));""")

# ======================= B2. «Mis estudios»: compartir cada uno desde la lista =======================
rep("""    const li = el('li'), b = el('button', 'stl-it'); b.type = 'button'; b.dataset.id = x.id;
    b.append(el('span', 'stl-t', stTitle(x)), el('span', 'stl-m', (x.rec ? 'Recibido · ' : '') + plural(x.it.length, 'pasaje', 'pasajes') + ' · ' + stDate(x.t)));
    li.append(b); ul.append(li);""", """    const li = el('li'), b = el('button', 'stl-it'); b.type = 'button'; b.dataset.id = x.id;
    b.append(el('span', 'stl-t', stTitle(x)), el('span', 'stl-m', (x.rec ? 'Recibido · ' : '') + plural(x.it.length, 'pasaje', 'pasajes') + ' · ' + stDate(x.t)));
    li.append(b);
    if (x.it.length) {                                  /* compartirlo (el mensaje con su enlace) sin abrirlo */
      const sh = el('button', 'stl-sh'); sh.type = 'button'; sh.innerHTML = '""" + SHARE + """';
      sh.setAttribute('aria-label', 'Compartir «' + stTitle(x) + '»'); sh.title = 'Compartir';
      sh.addEventListener('click', () => stShare(x, $('stLSt')));
      li.append(sh);
    }
    ul.append(li);""")
rep("""async function stShare() {
  const x = stCur; if (!x || !x.it.length) return;
  stFlush();""", """async function stShare(x0, msg) {                     /* el que se ve; o, desde la lista, ese (y el aviso, en la lista) */
  const x = x0 && x0.it ? x0 : stCur; if (!x || !x.it.length) return;
  if (x === stCur && $('stDlg').open) stFlush();""")
rep("""  const ok = await copyText(text);
  $('stSt').textContent = ok ? 'Se copió el mensaje con el enlace: pégalo donde quieras compartirlo.' : 'No se pudo compartir.';""",
    """  const ok = await copyText(text);
  (msg && msg.nodeType ? msg : $('stSt')).textContent = ok ? 'Se copió el mensaje con el enlace: pégalo donde quieras compartirlo.' : 'No se pudo compartir.';""")
rep(""".src-body .stl-list > li { margin: 0; border-top: 1px solid var(--grid); }""",
    """.src-body .stl-list > li { display: flex; align-items: center; gap: 2px; margin: 0; border-top: 1px solid var(--grid); }
.src-body .stl-list > li > .stl-it { flex: 1 1 0; min-width: 0; width: auto; }
.stl-sh { flex: none; display: grid; place-items: center; width: 40px; height: 40px; padding: 0; border: 0; border-radius: 8px; background: none; color: var(--ink-2); cursor: pointer; }
.stl-sh:hover { background: var(--grid); color: var(--ink); }
.stl-sh svg { width: 19px; height: 19px; fill: none; stroke: currentColor; stroke-width: 1.9; stroke-linecap: round; stroke-linejoin: round; }
.stl-sh:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }""")

# ======================= C. mantener presionada la lupa («Ver»): lo que se puede hacer con lo escrito =======================
rep("""function lpItems(b) {
  const body = $('listBody'), out = [];""", """function lpItems(b) {
  if (b.id === 'jumpGo') return qmItems();
  const body = $('listBody'), out = [];""")
rep("""function lpClose() { const m = $('lpMenu'); if (m && !m.hidden) { m.hidden = true; m.textContent = ''; } }""",
    """function lpClose() { const m = $('lpMenu'); if (m && !m.hidden) { m.hidden = true; m.textContent = ''; } }
/* ---- mantener presionada la lupa del buscador («Ver»): lo que se puede hacer con lo escrito ----
   Un pasaje: leerlo, estudiar sus conexiones, escucharlo, memorizarlo (si es corto), proyectarlo, agregarlo a un estudio,
   copiar su texto o compartirlo. Palabras: buscarlas (también en la otra versión) o compartir la búsqueda. Un número
   Strong: dónde aparece o compartirlo. Sin nada escrito: buscar por libro y capítulo, o las recientes. */
const QM_IC = {
  leer: '<path d="M4 5.5C6.5 4.5 9.5 4.6 12 6.2c2.5-1.6 5.5-1.7 8-.7V19c-2.5-1-5.5-.9-8 .7-2.5-1.6-5.5-1.7-8-.7z"/><path d="M12 6.2v13.5"/>',
  estudio: '<circle cx="6" cy="6" r="2.2"/><circle cx="18" cy="9" r="2.2"/><circle cx="8" cy="18" r="2.2"/><path d="M8 7l8 1.6M7.4 8.1l.4 7.7M16.3 10.6l-6.6 6"/>',
  bocina: '<path class="f" d="M4 9.5h3.5L12 6v12l-4.5-3.5H4z"/><path d="M15.5 9.5a3.5 3.5 0 0 1 0 5"/><path d="M18 7a7 7 0 0 1 0 10"/>',
  memorizar: '<path d="M9.5 19.5v-2.6c-2.4-.6-4.2-2.8-4.2-5.4 0-3.3 2.7-6 6.1-6 3.2 0 5.8 2.4 6 5.5l1.4 2.4h-1.4v2.2c0 1.1-.9 1.9-1.9 1.9h-1.3v2"/><path d="M10 10.2c.4-1.1 2.3-1.4 3 .1.6 1.3-1.4 1.8-1.4 3"/>',
  proyectar: '<path d="M3 4.5h18"/><path d="M4.5 4.5v10h15v-10"/><path d="M12 14.5V18"/><path d="M8.5 21l3.5-3 3.5 3"/>',
  estudios: '<rect x="5" y="3.5" width="14" height="17" rx="2"/><path d="M9 8.5h6M9 12h6M9 15.5h3.5"/>',
  copiar: '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1"/>',
  compartir: '<circle cx="18" cy="5.5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="M8.2 10.8l7.6-4.1M8.2 13.2l7.6 4.1"/>',
  lupa: '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5"/>',
  version: '<path d="M4 6h10M4 10h7M4 14h10M4 18h7"/><path d="M17 8l3 3-3 3"/>',
  libros: '<path d="M5 4.5h3.5v15H5zM10.5 4.5H14v15h-3.5z"/><path d="M15.8 5.4l3.2-.9 3 14.4-3.2.9z"/>',
  reloj: '<circle cx="12" cy="12" r="8"/><path d="M12 7.5V12l3 2"/>'
};
const qmIc = (k) => '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + QM_IC[k] + '</svg>';
function qmItems() {
  const t = $('jump').value.trim(), out = [];
  if (!ready) return out;
  if (!t) {
    out.push(['Buscar por libro y capítulo', qmIc('libros'), () => { qClose(); pkOpen(); }]);
    if (recentList().length) out.push(['Búsquedas recientes', qmIc('reloj'), () => { qClose(); pkOpen('recientes'); }]);
    return out;
  }
  const wq = wordQuery(t);
  if (wq) {
    out.push(['Ver dónde aparece ' + wq, qmIc('lupa'), () => qmRun(t)]);
    out.push(['Compartir el enlace', qmIc('compartir'), () => qmLink(wq + ' · Conexiones de la Biblia', SITE + '#palabra=' + wq)]);
    return out;
  }
  const sq = textQuery(t);
  if (sq) {
    out.push(['Buscar «' + sq + '»', qmIc('lupa'), () => qmRun(t)]);
    for (const k of ['rv', 'bes']) if (k !== mainVer()) out.push(['Buscarlo en la ' + VERS[k].name, qmIc('version'), () => { applyVer(k, true); qmRun(t); }]);
    out.push(['Compartir la búsqueda', qmIc('compartir'), () => qmLink('«' + sq + '» · Conexiones de la Biblia', SITE + '#buscar=' + encodeURIComponent(sq))]);
    return out;
  }
  const bl = parsePassages(t).blocks;
  if (!bl.length) return out;
  const one = bl.length === 1, x = bl[0].v1 - bl[0].v0;
  out.push(['Leer', qmIc('leer'), () => qmRun(t, true)]);
  out.push(['Estudiar sus conexiones', qmIc('estudio'), () => qmRun(t, false)]);
  if (TTS_OK) out.push(['Escuchar', qmIc('bocina'), () => qmListen(t)]);
  if (one && x < MZ_MAXV) out.push(['Memorizar', qmIc('memorizar'), () => { qClose(); mzFrom(bl[0].v0, x); }]);
  out.push(['Proyectar', qmIc('proyectar'), () => { qClose(); pjOpen(() => { let rows = []; for (const b of bl) rows = rows.concat(pjRows(b.v0, b.v1)); return rows.length === 1 ? pjChapter(rows[0].s) : rows; }, bl[0].v0); }]);
  out.push(['Agregar a un estudio', qmIc('estudios'), () => { qClose(); stPick(bl.map((b) => ({ v: b.v0, x: b.v1 - b.v0 })), pasLabel(bl)); }]);
  out.push(['Copiar el texto', qmIc('copiar'), () => qmCopy(bl)]);
  out.push(['Compartir', qmIc('compartir'), () => qmShare(bl)]);
  return out;
}
function qmRun(t, lectura) {                            /* buscarlo (en Lectura o en Estudio, si se pidió) */
  const was = rd.on;
  if (lectura != null && lectura !== rd.on) setMode(lectura, true);
  $('jump').value = t; syncClear();
  if (runPassages(t, { clearNav: true })) { addRecent(pas.text); $('jump').blur(); qClose(); return true; }
  if (rd.on !== was) renderLista();
  return false;
}
function qmListen(t) {                                  /* leerlo en voz alta, desde el principio */
  if (!qmRun(t, true)) return;
  let n = 0;
  const go = () => { if (vstate === 'ready' && $('listBody').querySelector('.rd-v')) { ttsStart(); return; } if (++n < 240) requestAnimationFrame(go); };
  loadVerseText().then(() => requestAnimationFrame(go), () => {});
}
function qmText(bl) {                                   /* «Juan 3:16 (RV1909)» y su texto, de cada pasaje */
  const out = [];
  for (const b of bl) {
    const x = b.v1 - b.v0, ref = refText(b.v0, x);
    if (out.length) out.push('');
    out.push(ref + ' (' + verShort() + ')', passageText(b.v0, x));
    if (rdTwo()) out.push('', ref + ' (BES)', besText(b.v0, x));
  }
  return out;
}
async function qmCopy(bl) {
  qClose();
  if (vstate !== 'ready') { try { await loadVerseText(); } catch (_) { toast('No se pudo cargar el texto.'); return; } }
  const ok = await copyText(qmText(bl).join('\\n'));
  toast(ok ? 'Se copió ' + pasLabel(bl) + ' con su texto.' : 'No se pudo copiar.');
}
async function qmShare(bl) {
  qClose();
  const out = vstate === 'ready' ? qmText(bl) : [pasLabel(bl)];
  out.push('', SITE + '#' + pasHash(bl));
  await qmSend(pasLabel(bl) + ' · Conexiones de la Biblia', out.join('\\n'));
}
function qmLink(title, url) { qClose(); qmSend(title, title.replace(/ · Conexiones de la Biblia$/, '') + '\\n' + url); }
async function qmSend(title, text) {
  const data = { title, text };
  let can = false;
  try { can = !!navigator.share && (!navigator.canShare || navigator.canShare(data)); } catch (_) { can = false; }
  if (can) {
    try { await navigator.share(data); return; }        /* en el mismo toque, sin esperar antes */
    catch (e) { if (e && e.name === 'AbortError') return; }
  }
  const ok = await copyText(text);
  toast(ok ? 'Se copió el mensaje con el enlace: pégalo donde quieras compartirlo.' : 'No se pudo compartir.');
}
function wireQm() {                                     /* la lupa: un toque busca; mantenerla presionada (o clic derecho), el menú */
  const g = $('jumpGo');
  g.addEventListener('pointerdown', (e) => {
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    lp = null;
    const p = { b: g, x: e.clientX, y: e.clientY, done: false, until: 0, timer: 0 };
    p.timer = setTimeout(() => {
      if (lp !== p) return;
      if (lpOpen(g)) { p.done = true; p.until = performance.now() + 4000; try { if (navigator.vibrate) navigator.vibrate(12); } catch (_) { /* sin vibración */ } }
      else lp = null;
    }, PRESS_MS);
    lp = p;
  });
  g.addEventListener('contextmenu', (e) => {
    e.preventDefault();
    const m = $('lpMenu');
    if (m && !m.hidden && lp && lp.b === g) return;     /* ya lo abrió el mantener presionado */
    if (lp) clearTimeout(lp.timer);
    if (lpOpen(g)) lp = { b: g, done: true, until: performance.now() + 700 }; else lp = null;
  });
  g.addEventListener('click', (e) => {                    /* el toque que abrió el menú no busca */
    if (lp && lp.done && lp.b === g && performance.now() < lp.until) { e.preventDefault(); e.stopImmediatePropagation(); }
    if (lp && lp.b === g) lp = null;
  }, true);
}""")
rep("""    if (!qOn() || $('toolbar').contains(e.target) || $('rdRunQ').contains(e.target)) return;""",
    """    if (!qOn() || $('toolbar').contains(e.target) || $('rdRunQ').contains(e.target) || (e.target.closest && e.target.closest('#lpMenu'))) return;""")
rep("""#lpMenu { position: fixed; right: auto; bottom: auto; z-index: 75; min-width: 236px; }""",
    """#lpMenu { position: fixed; right: auto; bottom: auto; z-index: 85; min-width: 236px; }   /* también encima del buscador flotante */""")

rep("""  wireQ();
  wireLp();""", """  wireQ();
  wireLp();
  wireQm();""")


# ======================= D. el nuevo orden de arriba y la barra de abajo =======================
BRAND = open(f'{W}/build/icons/icon.svg', encoding='utf-8').read().strip().replace('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">', '<svg class="brand-ic" viewBox="0 0 512 512" aria-hidden="true" focusable="false">')
assert BRAND.startswith('<svg class="brand-ic"')
CHEV = '<svg class="pk-chev" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6 9l6 6 6-6"/></svg>'
a = s.index('  <header>\n    <h1>Conexiones de la Biblia</h1>'); b = s.index('    <div class="ord-row">', a)
old = s[a:b]
vbtn = re.search(r'(        <button class="btn" type="button" id="verBtn".*?</button>)\n', old, re.S).group(1)
assert '\n' not in vbtn
s = s[:a] + f"""  <form class="toolbar" id="toolbar" autocomplete="off" aria-label="Controles">
    <div class="tb-top">
      <div class="tb-head">
        <div class="brand">{BRAND}<h1>Conexiones de la <b>Biblia</b></h1></div>
        <div class="menu verbox">
  {vbtn}
          <div class="menu-pop" id="verMenu" role="menu" aria-label="Versión de la Biblia" hidden></div>
        </div>
        <div class="menu sizebox">
          <button class="btn" type="button" id="sizeBtn" aria-haspopup="menu" aria-expanded="false" aria-controls="sizeMenu" aria-label="Tamaño de letra" title="Tamaño de letra">Aa</button>
          <div class="menu-pop" id="sizeMenu" role="menu" aria-label="Tamaño de letra" hidden></div>
        </div>
      </div>
      <div class="field grow">
        <label for="jump" id="jumpLab" class="sr">Pasajes a leer</label>
        <div class="jumprow">
          <div class="jumpbox">
            <input id="jump" type="text" placeholder="Busca un pasaje, una palabra o Strong" spellcheck="false" autocapitalize="off" enterkeyhint="search" aria-describedby="jumpMsg">
            <button class="jclear" type="button" id="jumpClear" aria-label="Borrar el texto del buscador" title="Borrar" hidden>×</button>
            <button class="jgo" type="submit" id="jumpGo" aria-label="Ver" title="Ver (mantenla presionada: más opciones)"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5"/></svg></button>
            <div class="recent" id="recent" role="group" aria-label="Búsquedas recientes" hidden></div>
          </div>
        </div>
        <div class="hint" id="jumpMsg" role="status"></div>
      </div>
    </div>
    <div class="tb-nav">
      <button class="btn pk-btn" type="button" id="pkBook" aria-haspopup="dialog" title="Elegir el libro"><span id="pkBookT">Libro</span>{CHEV}</button>
      <button class="btn pk-btn" type="button" id="pkChap" aria-haspopup="dialog" title="Elegir el capítulo"><span id="pkChapT">Capítulo</span>{CHEV}</button>
      <div class="seg" id="modeSeg" role="group" aria-label="Modo: leer de corrido o estudiar las conexiones">
        <button type="button" data-mode="lectura" aria-pressed="true">Lectura</button>
        <button type="button" data-mode="estudio" aria-pressed="false">Estudio</button>
      </div>
    </div>
""" + s[b:]
rep("""  <form class="card toolbar" id="toolbar\"""", "", 0)
a = s.index('    <button type="button" class="card resume" id="resume" hidden>'); b = s.index('    <section class="card news" id="news"', a)
assert s[a:b].count('<button type="button" class="card resume"') == 4
s = s[:a] + s[b:]
TAB_IC = {
  'biblia': '<path d="M3.5 5.5c2.8-1.2 5.8-1.1 8.5.7 2.7-1.8 5.7-1.9 8.5-.7v13c-2.8-1.2-5.8-1.1-8.5.7-2.7-1.8-5.7-1.9-8.5-.7z"/><path d="M12 6.2v13.5"/>',
  'mk': '<path d="M6.5 3.5h11v17l-5.5-4-5.5 4z"/>',
  'st': '<path d="M3 7.5V18a1.5 1.5 0 0 0 1.5 1.5h15A1.5 1.5 0 0 0 21 18v-8a1.5 1.5 0 0 0-1.5-1.5h-7.2L10.4 6h-5.9A1.5 1.5 0 0 0 3 7.5z"/><path d="M3 11h18"/>',
  'mz': '<path d="M9.5 20.5v-2.8c-2.6-.7-4.5-3-4.5-5.8 0-3.5 2.9-6.4 6.5-6.4 3.4 0 6.2 2.6 6.4 5.9l1.6 2.6h-1.6v2.3c0 1.2-1 2.1-2.1 2.1h-1.3v2.1"/><circle cx="11.6" cy="11.4" r="1.9"/><path d="M11.6 7.9v1.6M11.6 13.3v1.6M8.1 11.4h1.6M13.5 11.4h1.6"/>',
}
TABS = [('biblia', 'Biblia'), ('mk', 'Notas y marcadores'), ('st', 'Mis estudios'), ('mz', 'Memorizar')]
tabbar = '<nav class="tabbar" id="tabbar" aria-label="Secciones">' + ''.join(
  f'<button type="button" class="tab" data-tab="{k}"{" aria-current=\"page\"" if k == "biblia" else ""}><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">{TAB_IC[k]}</svg><span>{lab}</span>{"<b class=\"tab-n\" hidden></b>" if k == "mz" else ""}</button>'
  for k, lab in TABS) + '</nav>'
rep("""<footer class="credit">Hecho por <a id="authorMail" href="mailto:isperval@gmail.com" title="Escribirle un correo">Ismael Pérez Valdez</a></footer>
</div>
""", """<footer class="credit">Hecho por <a id="authorMail" href="mailto:isperval@gmail.com" title="Escribirle un correo">Ismael Pérez Valdez</a></footer>
</div>
""" + tabbar + "\n")
# los estilos de arriba
rep("""h1 { font: 600 clamp(32px, 4.8vw, 48px)/1.02 var(--font-display); letter-spacing: -0.01em; margin: 0; text-wrap: balance; }""",
    """h1 { font: 600 clamp(32px, 4.8vw, 48px)/1.02 var(--font-display); letter-spacing: -0.01em; margin: 0; text-wrap: balance; }
/* ---------- arriba: el ícono con el nombre, la versión y «Aa»; el buscador (la lupa es «Ver»); y el libro, el capítulo y
   Lectura o Estudio. Abajo, fija, la barra de las secciones ---------- */
.wrap > .toolbar, .wrap > .tb-space { min-width: 0; margin: -22px -16px 0; }   /* el espacio que guarda su lugar mientras flota: igual */
.toolbar.toolbar { display: block; padding: 0; border: 0; border-radius: 0; background: none; }
.tb-top { position: relative; padding: calc(12px + env(safe-area-inset-top, 0px)) 16px 12px; border-image: conic-gradient(var(--surface) 0 0) fill 0 / / 0 100vmax; }   /* el fondo llega a las orillas sin agregar desplazamiento */
.tb-top::after { content: ''; position: absolute; left: 0; right: 0; bottom: 0; height: 1px; border-image: conic-gradient(var(--border) 0 0) fill 0 / / 0 100vmax; }
.tb-head { display: flex; align-items: center; gap: 8px; margin-bottom: 12px; }
.brand { flex: 1 1 auto; min-width: 0; display: flex; align-items: center; gap: 10px; }
.brand-ic { flex: none; width: 40px; height: 40px; border-radius: 10px; }
.brand h1 { min-width: 0; font: 400 21px/1.08 var(--font-display); letter-spacing: -0.01em; }
:root[data-theme="dark"] .brand-ic { box-shadow: 0 0 0 1px var(--axis); }   /* en oscuro, el ícono con su orilla */
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) .brand-ic { box-shadow: 0 0 0 1px var(--axis); } }
.brand h1 b { font-weight: 700; }
.tb-head .verbox #verBtn, .tb-head .sizebox #sizeBtn { height: 40px; border-radius: 10px; }
.tb-head .sizebox #sizeBtn { width: 40px; }
.tb-head .verbox #verMenu { right: -48px; }             /* alineado con «Aa» (la orilla): en 320 px cabe completo */
.toolbar .field.grow { max-width: 760px; }
.toolbar .jumpbox #jump { height: 44px; padding: 0 82px 0 13px; border-radius: 12px; font-size: 16px; }
.toolbar .jumpbox #jump:placeholder-shown { padding-right: 46px; }
.toolbar .jumpbox #jump { text-overflow: ellipsis; }
.toolbar .jumpbox #jump::placeholder { font-size: 14.5px; }
.toolbar .jumpbox .jclear { right: 44px; }
.jgo { position: absolute; top: 50%; right: 4px; transform: translateY(-50%); display: grid; place-items: center; width: 38px; height: 38px; padding: 0; border: 0; border-radius: 10px; background: transparent; color: var(--ink); cursor: pointer; -webkit-touch-callout: none; -webkit-user-select: none; user-select: none; }
.jgo svg { width: 22px; height: 22px; fill: none; stroke: currentColor; stroke-width: 2.1; stroke-linecap: round; }
.jgo:hover { background: var(--grid); }
.jgo:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }
.tb-nav { display: flex; align-items: center; gap: 8px; max-width: 792px; padding: 14px 16px 0; }
.tb-nav .pk-btn { flex: 0 1 auto; min-width: 0; display: inline-flex; align-items: center; gap: 2px; height: 40px; padding: 0 6px 0 10px; border-radius: 10px; font-weight: 600; }
.tb-nav #pkChap { flex: none; }                         /* si no cabe, se acorta el nombre del libro */
.pk-btn span { min-width: 0; overflow: hidden; white-space: nowrap; text-overflow: ellipsis; }
.pk-chev { flex: none; width: 15px; height: 15px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.tb-nav .seg { flex: none; margin-left: auto; }
.tb-nav .seg button { height: 34px; padding: 0 12px; }
@media (max-width: 400px) { .tb-nav { gap: 6px; } .tb-nav .seg button { padding: 0 8px; } }
.toolbar .ord-row { max-width: 792px; padding: 12px 16px 0; }
.toolbar .flt { padding: 4px 16px 0; }
/* flotando (la lupa de la barra de arriba): como tarjeta */
.toolbar.toolbar.flot { margin: 0; padding: 0 0 14px; border: 1px solid var(--border); border-radius: 12px; background: var(--surface); overflow: hidden; }
.toolbar.flot .tb-top { padding-top: 12px; }
.tabbar { position: fixed; left: 0; right: 0; bottom: 0; z-index: 58; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 4px; padding: 6px 8px calc(6px + env(safe-area-inset-bottom, 0px)); background: var(--surface); border-top: 1px solid var(--border); }
.tab { position: relative; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px; min-width: 0; min-height: 58px; padding: 3px 2px; border: 0; border-radius: 12px; background: none; color: var(--ink-2); font: 600 11.5px/1.15 var(--font-body); text-align: center; cursor: pointer; -webkit-tap-highlight-color: transparent; }
.tab svg { flex: none; width: 24px; height: 24px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
.tab span { max-width: 100%; text-wrap: balance; }
.tab[aria-current="page"] { background: var(--grid); color: var(--ink); }
.tab:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }
@media (hover: hover) { .tab:hover { color: var(--ink); } }
.tab-n { position: absolute; top: 3px; left: calc(50% + 6px); min-width: 18px; height: 18px; padding: 0 5px; border-radius: 9px; background: var(--ink); color: var(--surface); font: 700 11px/18px var(--font-body); }
.tab-n[hidden] { display: none; }
:root { --tabh: calc(71px + env(safe-area-inset-bottom, 0px)); }   /* su alto (al abrir se mide) */
.wrap { padding-bottom: calc(44px + var(--tabh) + var(--tail, 0px)); }
@media (min-width: 900px) { .tabbar { left: 50%; right: auto; width: 560px; transform: translateX(-50%); border: 1px solid var(--border); border-bottom: 0; border-radius: 16px 16px 0 0; } }
/* en el teléfono, «Notas y marcadores», «Mis estudios» y «Memorizar» ocupan la pantalla, con su barra abajo */
.tabbar.in-dlg { position: sticky; z-index: 2; margin-top: auto; }
@media (min-width: 641px) { .tabbar.in-dlg { display: none; } }
@media (max-width: 640px) {
  .src.stl, .src.mkl, .src.mzl { width: 100%; max-width: none; height: 100%; max-height: none; margin: 0; border: 0; border-radius: 0; }
  .src.stl[open], .src.mkl[open], .src.mzl[open] { display: flex; flex-direction: column; }
  :is(.src.stl, .src.mkl, .src.mzl) > .src-body { flex: 1 0 auto; }
  :is(.src.stl, .src.mkl, .src.mzl) > .src-head { padding-top: calc(14px + env(safe-area-inset-top, 0px)); }
}""")
rep("""body.tts-on .wrap { padding-bottom: calc(110px + var(--tail, 0px)); }
body.tts-on .toast { bottom: calc(84px + env(safe-area-inset-bottom, 0px)); }""",
    """body.tts-on .wrap { padding-bottom: calc(110px + var(--tabh) + var(--tail, 0px)); }
body.tts-on .toast { bottom: calc(84px + var(--tabh)); }
.tts { bottom: var(--tabh); padding-bottom: 8px; }      /* la voz, encima de la barra de abajo */""")
rep(""".toast { position: fixed; left: 50%; bottom: calc(18px + env(safe-area-inset-bottom, 0px));""",
    """.toast { position: fixed; left: 50%; bottom: calc(18px + var(--tabh));""")
rep("""@media (min-width: 641px) { .mode-row { margin-top: 22px; } }
""", "")
rep("""  .toolbar { display: grid; grid-template-columns: 1fr 1fr; gap: 10px 12px; padding: 12px; }
  .field.grow, .slider { grid-column: 1 / -1; }
  .toolbar > * { grid-column: 1 / -1; }
""", """  .field.grow, .slider { grid-column: 1 / -1; }
""")
for r in [""".resume { display: grid;""", """.resume[hidden] {""", """.resume:hover {""", """.rs-l {""", """.rs-r {""", """.rs-a {"""]:
    i = s.index(r); j = s.index('\n', i) + 1; s = s[:i] + s[j:]
# sin las tarjetas de la página de inicio: la barra de abajo
for blk in ['function mkHomeSync() {', 'function stHomeSync() {', 'function resumeShow() {']:
    i = s.index(blk); j = s.index('\n}\n', i) + 3; s = s[:i] + s[j:]
i = s.index('function mzHomeSync() {'); j = s.index('\n}\n', i) + 3
s = s[:i] + """/* ---------- abajo: las secciones (Biblia, Notas y marcadores, Mis estudios y Memorizar) ----------
   Notas y marcadores, Mis estudios y Memorizar abren su ventana (en el teléfono, a toda la pantalla, con la misma barra
   abajo); Biblia la cierra. En Memorizar, cuántos hay para repasar hoy. */
const TABS = { mk: ['mkList', 'mkX', () => mkListOpen()], st: ['stList', 'stLX', () => stListOpen()], mz: ['mzList', 'mzLX', () => mzListOpen()] };
function tabSync() {
  if (!ready) return;
  const due = mzLoad().filter((it) => mzDue(it)).length;
  for (const n of document.querySelectorAll('.tab-n')) { n.textContent = due > 99 ? '99+' : String(due); n.hidden = !due; }
  for (const b of document.querySelectorAll('.tab[data-tab="mz"]')) b.setAttribute('aria-label', 'Memorizar' + (due ? ': ' + plural(due, 'para repasar hoy', 'para repasar hoy') : ''));
}
function tabGo(k) {
  const was = Object.values(TABS).some(([id]) => $(id).open);
  for (const [kk, [id, x]] of Object.entries(TABS)) if (kk !== k && $(id).open) $(x).click();   /* cierra la otra (como su ×) */
  if (TABS[k] && !$(TABS[k][0]).open) TABS[k][2]();
  if (k === 'biblia' && !was && !document.querySelector('dialog[open]'))      /* ya en la Biblia: al principio */
    window.scrollTo({ top: 0, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
}
function tabCur() {                                   /* la de abajo marca la ventana abierta (o «Biblia») */
  const k = Object.keys(TABS).find((kk) => $(TABS[kk][0]).open) || 'biblia';
  for (const b of $('tabbar').querySelectorAll('.tab')) { if (b.dataset.tab === k) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current'); }
}
function wireTabs() {
  const bar = $('tabbar'), root = document.documentElement;
  const tabH = () => root.style.setProperty('--tabh', bar.getBoundingClientRect().height + 'px');   /* con «Notas y marcadores» en dos líneas */
  if (window.ResizeObserver) new ResizeObserver(tabH).observe(bar);
  tabH();
  const mo = new MutationObserver(tabCur);
  for (const [id] of Object.values(TABS)) mo.observe($(id), { attributes: true, attributeFilter: ['open'] });
  for (const [k, [id]] of Object.entries(TABS)) {            /* la misma barra, dentro de cada ventana */
    const c = bar.cloneNode(true); c.removeAttribute('id'); c.classList.add('in-dlg');
    for (const b of c.querySelectorAll('.tab')) { if (b.dataset.tab === k) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current'); }
    $(id).append(c);
  }
  document.addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('.tab[data-tab]'); if (b) tabGo(b.dataset.tab); });
}
""" + s[j:]
rep("""  if (pas.text) { $('resume').hidden = true; $('mkHome').hidden = true; $('stHome').hidden = true; $('mzHome').hidden = true; lastQ(); }""",
    """  if (pas.text) lastQ();
  pkSync();""")
rep("""function resumeGo(x) {
  $('resume').hidden = true;
  resuming = true;""", """function resumeGo(x) {
  resuming = true;""")
rep("""  $('mkHome').addEventListener('click', mkListOpen);
""", "")
rep("""  $('stHome').addEventListener('click', stListOpen);
""", "")
rep("""  $('mzHome').addEventListener('click', mzListOpen);
""", "")
rep("""  mkSave(); mkPaintV(v); mkHomeSync();""", """  mkSave(); mkPaintV(v);""")
rep("""  if (n) { mkSave(); mkPaintAll(); mkHomeSync(); }""", """  if (n) { mkSave(); mkPaintAll(); }""")
rep("""MK = null; mkPaintAll(); mkHomeSync(); if (d.open) mkListRender();""", """MK = null; mkPaintAll(); if (d.open) mkListRender();""")
rep("""  stStore(); stHomeSync();
""", """  stStore();
""")
rep("""  stHomeSync(); stBarSync();""", """  stBarSync();""")
rep("""  if (n) { stStore(); stHomeSync(); if ($('stList').open) stListRender(); }""", """  if (n) { stStore(); if ($('stList').open) stListRender(); }""")
rep("""  stLoad().unshift(x); stStore(); stHomeSync();""", """  stLoad().unshift(x); stStore();""")
rep("""  if (!cur) { x.rec = 1; list.unshift(x); stStore(); stHomeSync(); show = x;""", """  if (!cur) { x.rec = 1; list.unshift(x); stStore(); show = x;""")
rep("""ST = null; stCover = null; mkPaintAll(); stHomeSync(); if (li.open) stListRender();""", """ST = null; stCover = null; mkPaintAll(); if (li.open) stListRender();""")
i = s.index("  if (!pas.text && !wantSrc) { resumeShow();"); j = s.index('\n', i) + 1
s = s[:i] + """  tabSync();
  if (!pas.text && !wantSrc && !/^#(estudio|memorizar)=/.test(location.hash)) startLast();   /* sin enlace: Lectura, en el último pasaje */
""" + s[j:]
assert 'mkHomeSync' not in s and 'stHomeSync' not in s, (s.count('mkHomeSync'), s.count('stHomeSync'))
n = s.count('mzHomeSync()'); s = s.replace('mzHomeSync()', 'tabSync()'); print('mzHomeSync →', n)

# ======================= E. buscar por libro, capítulo y versículo =======================
BACK = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M19 12H5M11 6l-6 6 6 6"/></svg>'
DOTS = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle class="f" cx="12" cy="5.5" r="1.7"/><circle class="f" cx="12" cy="12" r="1.7"/><circle class="f" cx="12" cy="18.5" r="1.7"/></svg>'
rep("""<dialog class="src stl" id="stList" aria-labelledby="stLTitle">""", """<dialog class="src pkd" id="pkDlg" aria-labelledby="pkTitle">
  <div class="pk-head">
    <button class="pk-ic" type="button" id="pkBack" aria-label="Cerrar" title="Cerrar">""" + BACK + """</button>
    <h2 id="pkTitle">Libros</h2>
    <div class="menu pk-mbox">
      <button class="pk-ic" type="button" id="pkMenuBtn" aria-haspopup="menu" aria-expanded="false" aria-controls="pkMenu" aria-label="Opciones" title="Opciones">""" + DOTS + """</button>
      <div class="menu-pop" id="pkMenu" role="menu" aria-label="Opciones de los libros" hidden></div>
    </div>
  </div>
  <div class="pk-body" id="pkBody"></div>
</dialog>
<dialog class="src stl" id="stList" aria-labelledby="stLTitle">""")
rep(""".src::backdrop { background: rgba(0, 0, 0, 0.45); }""", """.src::backdrop { background: rgba(0, 0, 0, 0.45); }
/* ---------- buscar por libro, capítulo y versículo (como en otras apps de la Biblia) ---------- */
.src.pkd { width: min(560px, calc(100vw - 20px)); height: min(860px, calc(100% - 20px)); }
.pkd[open] { display: flex; flex-direction: column; }
.pk-head { position: sticky; top: 0; z-index: 2; display: flex; align-items: center; gap: 6px; padding: 10px 8px 10px 6px; background: var(--surface); border-bottom: 1px solid var(--grid); }
.pk-head h2 { flex: 1 1 auto; min-width: 0; margin: 0 0 0 4px; font: 600 22px/1.2 var(--font-body); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.pk-ic { flex: none; display: grid; place-items: center; width: 44px; height: 44px; padding: 0; border: 0; border-radius: 50%; background: none; color: var(--ink); cursor: pointer; }
.pk-ic svg { width: 24px; height: 24px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.pk-ic svg .f { fill: currentColor; stroke: none; }
.pk-ic:hover { background: var(--grid); }
.pk-ic:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }
.pk-mbox { position: relative; }
#pkMenu { top: calc(100% + 2px); right: 4px; min-width: 260px; }
#pkMenu .pk-mh { display: flex; align-items: center; gap: 12px; padding: 10px 14px 4px; color: var(--ink); font-weight: 600; }
#pkMenu .pk-mh small { display: block; font-weight: 400; color: var(--ink-2); }
#pkMenu .pk-mh svg, #pkMenu button > svg { flex: none; width: 22px; height: 22px; fill: none; stroke: currentColor; stroke-width: 1.9; stroke-linecap: round; stroke-linejoin: round; }
#pkMenu .pk-sep { height: 1px; margin: 6px 12px; background: var(--grid); }
#pkMenu button.pk-opt { padding-left: 48px; }
.pk-body { flex: 1 1 auto; padding: 6px 0 24px; }
.pk-list { margin: 0; padding: 0; list-style: none; }
.pk-sec { padding: 14px 20px 4px; color: var(--ink-2); font: 600 12px/1.3 var(--font-body); letter-spacing: 0.03em; text-transform: uppercase; }
.pk-b { display: block; width: 100%; padding: 13px 20px; border: 0; background: none; color: var(--ink); font: 400 19px/1.3 var(--font-body); text-align: left; cursor: pointer; }
.pk-b:hover { background: var(--grid); }
.pk-b.cur { background: var(--grid); font-weight: 600; }
.pk-b[aria-expanded="true"] { font-weight: 600; }
.pk-b:focus-visible, .pk-n:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }
.pk-grid { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 6px; padding: 4px 16px 14px; }
.pk-n { height: 52px; padding: 0; border: 0; border-radius: 10px; background: var(--grid); color: var(--ink); font: 700 17px/1 var(--font-body); font-variant-numeric: tabular-nums; cursor: pointer; }
.pk-n:hover { background: var(--axis); }
.pk-n.cur { background: var(--ink); color: var(--surface); }
.pk-sub { margin: 14px 20px 12px; font: 700 24px/1.2 var(--font-body); }
.pk-rc { display: block; width: 100%; padding: 13px 20px; border: 0; background: none; color: var(--ink); font: 400 17px/1.3 var(--font-body); text-align: left; cursor: pointer; }
.pk-rc:hover { background: var(--grid); }
.pk-empty { margin: 16px 20px; color: var(--ink-2); }
@media (max-width: 640px) { .src.pkd { width: 100%; max-width: none; height: 100%; max-height: none; margin: 0; border: 0; border-radius: 0; } .pk-head { padding-top: calc(10px + env(safe-area-inset-top, 0px)); } }""")
rep("""/* ---------- continuar donde te quedaste ----------""", """/* ---------- buscar por libro, capítulo y versículo ----------
   «Libro ▾» y «Capítulo ▾» (arriba) abren la lista de los libros: tocar uno muestra sus capítulos; tocar un capítulo lo abre
   (o, con «Selección de versículo» activada, sus versículos, y tocar uno lo abre en su lugar). En ⋮: las búsquedas
   recientes, el orden de los libros (tradicional o alfabético) y la selección de versículo. Se recuerdan en el dispositivo. */
const PK_KEY = 'conexiones-biblia-libros';
const pk = { view: 'libros', open: -1, c: -1 };
function pkCfg() {
  let o = null;
  try { o = JSON.parse(localStorage.getItem(PK_KEY) || 'null'); } catch (_) { o = null; }
  return { orden: o && o.orden === 'alfabetico' ? 'alfabetico' : 'tradicional', versiculo: !!(o && o.versiculo) };
}
function pkCfgSet(k, v) { const o = pkCfg(); o[k] = v; try { localStorage.setItem(PK_KEY, JSON.stringify(o)); } catch (_) { /* sin memoria */ } }
const pkHas = () => pas.blocks.length > 0 && pas.search == null && !pas.word;
function pkSync() {                                     /* «Juan ▾» y «Cap. 3 ▾»: los del pasaje que se ve */
  const has = pkHas(), c = has ? verseChap[pas.blocks[0].v0] : -1;
  $('pkBook').setAttribute('aria-label', has ? 'Libro: ' + BOOKS[chapBook[c]][0] + ' (elegir otro)' : 'Elegir el libro');
  $('pkChap').setAttribute('aria-label', has ? 'Capítulo ' + chapNum[c] + ' (elegir otro)' : 'Elegir el capítulo');
  pkFit();
}
function pkFit() {               /* «Juan ▾ Cap. 3 ▾»; si no cabe (pantallas angostas): «Juan ▾ 3 ▾»; si aún no: «Jn ▾ 3 ▾» */
  const t = $('pkBookT'), ct = $('pkChapT');
  if (!pkHas()) { t.textContent = 'Libro'; ct.textContent = 'Capítulo'; return; }
  const c = verseChap[pas.blocks[0].v0], b = BOOKS[chapBook[c]], n = String(chapNum[c]);
  for (const [bn, cn] of [[b[0], 'Cap. ' + n], [b[0], n], [b[1], n]]) {
    t.textContent = bn; ct.textContent = cn;
    if (t.scrollWidth <= t.clientWidth + 0.5) return;
  }
}
const pkKey = (b) => { const m = /^(\\d) (.*)$/.exec(BOOKS[b][0]); return m ? m[2] + ' ' + m[1] : BOOKS[b][0]; };   /* «1 Corintios» va con la C */
function pkOpen(view) {
  if (!ready) return;
  const d = $('pkDlg'), has = pkHas(), c = has ? verseChap[pas.blocks[0].v0] : -1;
  qClose(); pkMenu(false);                              /* desde el buscador flotante: se cierra */
  if (view === 'recientes') pkRecent(); else pkBooks(view === 'cap' && has ? chapBook[c] : -1, has ? chapBook[c] : -1);
  stDlgShow(d);
}
function pkClose() { pkMenu(false); stDlgHide($('pkDlg')); }
function pkHeadSet(title, back) { $('pkTitle').textContent = title; const b = $('pkBack'); b.setAttribute('aria-label', back); b.title = back; }
function pkBooks(open, show) {                          /* la lista; open: el libro con sus capítulos; show: el que se ve */
  pk.view = 'libros'; pk.open = -1; pkHeadSet('Libros', 'Cerrar');
  const body = $('pkBody'), ul = el('ul', 'pk-list'), cfg = pkCfg(), cur = pkHas() ? chapBook[verseChap[pas.blocks[0].v0]] : -1;
  const order = [...BOOKS.keys()];
  if (cfg.orden === 'alfabetico') order.sort((a, b) => pkKey(a).localeCompare(pkKey(b), 'es'));
  let sec = -1;
  for (const b of order) {
    if (cfg.orden !== 'alfabetico' && (b < 39 ? 0 : 1) !== sec) { sec = b < 39 ? 0 : 1; ul.append(el('li', 'pk-sec', sec ? 'Nuevo Testamento' : 'Antiguo Testamento')); }
    const li = el('li'), bt = el('button', 'pk-b' + (b === cur ? ' cur' : ''), BOOKS[b][0]);
    bt.type = 'button'; bt.dataset.b = String(b); bt.setAttribute('aria-expanded', 'false');
    li.append(bt); ul.append(li);
  }
  body.textContent = ''; body.append(ul);
  if (open >= 0) pkExpand(open);
  const t = body.querySelector('.pk-b[data-b="' + (open >= 0 ? open : show) + '"]');
  requestAnimationFrame(() => { const d = $('pkDlg'); if (t && d.open) d.scrollTop = Math.max(0, t.offsetTop - $('pkBody').offsetTop - 8); else d.scrollTop = 0; });
}
function pkExpand(b) {                                  /* sus capítulos, debajo (se cierra el que estaba abierto) */
  const body = $('pkBody'), was = pk.open;
  for (const g of body.querySelectorAll('.pk-grid')) { g.previousElementSibling.setAttribute('aria-expanded', 'false'); g.remove(); }
  pk.open = -1;
  if (was === b) return;
  const bt = body.querySelector('.pk-b[data-b="' + b + '"]'); if (!bt) return;
  const grid = el('div', 'pk-grid'), c0 = bookFirst[b], curC = pkHas() ? verseChap[pas.blocks[0].v0] : -1;
  grid.setAttribute('role', 'group'); grid.setAttribute('aria-label', 'Capítulos de ' + BOOKS[b][0]);
  for (let i = 0; i < BOOKS[b][4]; i++) {
    const n = el('button', 'pk-n' + (c0 + i === curC ? ' cur' : ''), String(i + 1));
    n.type = 'button'; n.dataset.c = String(c0 + i); n.setAttribute('aria-label', chapterName(c0 + i));
    grid.append(n);
  }
  bt.after(grid); bt.setAttribute('aria-expanded', 'true'); pk.open = b;
  const d = $('pkDlg'), r = grid.getBoundingClientRect();
  if (r.bottom > innerHeight - 8) d.scrollTop += Math.min(r.bottom - innerHeight + 16, bt.getBoundingClientRect().top - 70);   /* que se vean */
}
function pkVerses(c) {                                  /* los versículos del capítulo */
  pk.view = 'versiculos'; pk.c = c; pkHeadSet('Seleccionar versículo', 'Volver a los libros');
  const body = $('pkBody'), grid = el('div', 'pk-grid');
  grid.setAttribute('role', 'group'); grid.setAttribute('aria-label', 'Versículos de ' + chapterName(c));
  for (let i = 0; i < chapVerses[c]; i++) {
    const n = el('button', 'pk-n', String(i + 1)); n.type = 'button'; n.dataset.v = String(chapStart[c] + i);
    n.setAttribute('aria-label', refText(chapStart[c] + i, 0)); grid.append(n);
  }
  body.textContent = ''; body.append(el('h3', 'pk-sub', chapterName(c)), grid);
  $('pkDlg').scrollTop = 0;
}
function pkRecent() {
  pk.view = 'recientes'; pkHeadSet('Recientes', 'Volver a los libros');
  const body = $('pkBody'), list = recentList();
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
function pkChapGo(c) {
  if (pkCfg().versiculo) { pkVerses(c); return; }
  const b = chapBook[c]; pkGo(BOOKS[b][4] === 1 ? BOOKS[b][0] : chapterName(c));
}
function pkVerseGo(v) {                                 /* en Lectura, el capítulo con ese versículo; en Estudio, el versículo */
  const c = verseChap[v], b = chapBook[c];
  if (rd.on) pkGo(BOOKS[b][4] === 1 ? BOOKS[b][0] : chapterName(c), v); else pkGo(refText(v, 0));
}
function pkMenu(open) {
  const m = $('pkMenu'), btn = $('pkMenuBtn');
  if (m.hidden === !open) return;
  m.hidden = !open; btn.setAttribute('aria-expanded', String(open));
  if (!open) return;
  const cfg = pkCfg(), ic = (k) => '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + k + '</svg>';
  m.textContent = '';
  const rc = el('button'); rc.type = 'button'; rc.setAttribute('role', 'menuitem'); rc.dataset.pk = 'rc';
  rc.innerHTML = ic('<path d="M4.5 12a7.5 7.5 0 1 0 2.2-5.3"/><path d="M4.5 4.5v3.2h3.2"/><path d="M12 8v4.2l2.8 1.8"/>'); rc.append(el('span', null, 'Recientes'));
  m.append(rc, el('div', 'pk-sep'));
  const group = (title, svg, val, opts, key) => {
    const h = el('div', 'pk-mh'); h.setAttribute('role', 'presentation'); h.innerHTML = ic(svg);
    const tx = el('span', null, title); tx.append(el('small', null, opts.find(([v]) => v === val)[1])); h.append(tx); m.append(h);
    for (const [v, lab] of opts) {
      const b = el('button', 'pk-opt'); b.type = 'button'; b.setAttribute('role', 'menuitemradio'); b.setAttribute('aria-checked', String(v === val));
      b.dataset.pk = key; b.dataset.val = String(v);
      const chk = el('span', 'mn-chk', '✓'); chk.setAttribute('aria-hidden', 'true'); b.append(chk, el('span', null, lab)); m.append(b);
    }
  };
  group('Orden del libro', '<rect x="3.5" y="5" width="17" height="14" rx="2.5"/><path d="M9 9.5v5.5M7 13l2 2 2-2M15 15V9.5M13 11.5l2-2 2 2"/>', cfg.orden, [['tradicional', 'Tradicional'], ['alfabetico', 'Alfabético']], 'orden');
  m.append(el('div', 'pk-sep'));
  group('Selección de versículo', '<path d="M9 7h11M9 12h11M9 17h11"/><path d="M4.5 5.5v3"/>', cfg.versiculo, [[true, 'Activado'], [false, 'Apagado']], 'versiculo');
  const f = m.querySelector('[aria-checked="true"]') || rc; try { f.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
}
function wirePk() {
  const d = $('pkDlg');
  $('pkBook').addEventListener('click', () => pkOpen());
  let fit = 0;
  addEventListener('resize', () => { if (!fit) fit = requestAnimationFrame(() => { fit = 0; pkFit(); }); });
  $('pkChap').addEventListener('click', () => pkOpen('cap'));
  $('pkBack').addEventListener('click', () => { if (pk.view === 'libros') pkClose(); else pkBooks(pk.view === 'versiculos' ? chapBook[pk.c] : -1, -1); });
  d.addEventListener('cancel', (e) => {                 /* Esc o «atrás»: primero el menú, luego volver a los libros */
    if (!$('pkMenu').hidden) { e.preventDefault(); pkMenu(false); return; }
    if (pk.view !== 'libros') { e.preventDefault(); pkBooks(pk.view === 'versiculos' ? chapBook[pk.c] : -1, -1); }
  });
  d.addEventListener('close', () => pkMenu(false));
  d.addEventListener('click', (e) => { if (e.target === d) pkClose(); });       /* clic en el fondo */
  $('pkBody').addEventListener('click', (e) => {
    const t = e.target.closest && e.target.closest('button'); if (!t) return;
    if (t.classList.contains('pk-b')) pkExpand(+t.dataset.b);
    else if (t.dataset.c != null) pkChapGo(+t.dataset.c);
    else if (t.dataset.v != null) pkVerseGo(+t.dataset.v);
    else if (t.dataset.t != null) pkGo(t.dataset.t);
  });
  $('pkMenuBtn').addEventListener('click', () => pkMenu($('pkMenu').hidden));
  $('pkMenu').addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('button[data-pk]'); if (!b) return;
    const k = b.dataset.pk;
    pkMenu(false);
    if (k === 'rc') { pkRecent(); return; }
    pkCfgSet(k, k === 'versiculo' ? b.dataset.val === 'true' : b.dataset.val);
    if (pk.view === 'libros') pkBooks(pk.open, -1);
  });
  ttsMenuKeys($('pkMenu'), () => pkMenu(false), $('pkMenuBtn'));
  MENUS.push(['pkMenu', () => pkMenu(false)]);         /* tocar fuera lo cierra (y ese toque no hace nada más) */
}

/* ---------- continuar donde te quedaste ----------""")
rep("""  wireQ();
  wireLp();
  wireQm();""", """  wireQ();
  wireLp();
  wireQm();
  wirePk();
  wireTabs();""")

rep("""    tb.before(qSp); tb.classList.add('flot'); $('qVeil').hidden = false;
  }""", """    tb.before(qSp); tb.classList.add('flot'); $('qVeil').hidden = false;
    pkFit();                                            /* más angosto: el libro, quizá abreviado */
  }""")
rep("""  tb.classList.remove('flot'); tb.style.removeProperty('--qw');
  if (qSp) { qSp.remove(); qSp = null; }""", """  tb.classList.remove('flot'); tb.style.removeProperty('--qw');
  if (qSp) { qSp.remove(); qSp = null; }
  pkFit();""")

# ======================= F. al abrir: Lectura, en el último pasaje =======================
rep("""/* ---------- continuar donde te quedaste ----------
   Se guardan en el dispositivo el pasaje (o la búsqueda) que se ve y el versículo donde vas (el de la barra de arriba);
   al abrir la página sin un pasaje, un botón los reabre en ese lugar. */""", """/* ---------- continuar donde te quedaste ----------
   Se guardan en el dispositivo el último pasaje que se vio (no las búsquedas de palabras) y el versículo donde vas (el de la
   barra de arriba); al abrir la app sin un enlace, se reabre ahí, en Lectura. */""")
rep("""  const cur = $('rdRun').hidden ? null : rdRunCur(), only = pas.search == null && !pas.word;
  let v = -1;""", """  const cur = $('rdRun').hidden ? null : rdRunCur(), only = pas.search == null && !pas.word;
  if (!only) return;                                    /* una búsqueda de palabras no es un pasaje */
  let v = -1;""")
rep("""  setMode(saved === 'lectura', false);""", """  setMode(saved !== 'estudio', false);                  /* Lectura, si no se eligió Estudio */""")
rep("""  if (!runPassages(x.t, { clearNav: true })) { resuming = false; return; }
  addRecent(pas.text);
  const go = () => {""", """  if (!runPassages(x.t, { clearNav: true })) { resuming = false; return; }
  const go = () => {                                    /* (al abrir sola, no cuenta como búsqueda reciente) */""")
rep("""function resumeGo(x) {""", """/* al abrir la app sin un enlace: en Lectura, el último pasaje que se usó, en su lugar (la primera vez, Juan 1) */
function startLast() {
  let x = null;
  try { x = JSON.parse(localStorage.getItem(LAST_KEY) || 'null'); } catch (_) { x = null; }
  if (!rd.on) setMode(true, true);
  if (x && typeof x.t === 'string' && x.t) resumeGo(x);
  else runPassages('Juan 1', { clearNav: true });
}
function resumeGo(x) {""")

# ======================= novedades =======================
rep("""    ['Memorizar:', ' a la derecha, «Siguiente»; desde el segundo paso, con «Regresar» a su lado (al paso anterior), y en el último, «Regresar» y «Listo».'],
    ['Sin distracciones:', ' toca cualquier parte de la pantalla para mostrar u ocultar los botones (menos las palabras que se tocan para verlas). Para salir, «Salir».'],
    ['Iniciales:', ' las palabras que empiezan con «fi» o «fl» (como «filos») ya no muestran dos letras.']""",
    """    ['Todo a la mano:', ' arriba, toca el libro o el capítulo para cambiarlos (en ⋮, también por versículo); abajo, Biblia, Notas y marcadores, Mis estudios y Memorizar.'],
    ['Al abrir,', ' la app vuelve en Lectura al último pasaje que leíste, donde ibas.'],
    ['Mantén presionada la lupa', ' para ver lo que puedes hacer con lo que escribiste: leerlo, escucharlo, memorizarlo, proyectarlo, compartirlo…'],
    ['Memorizar', ' empieza sin distracciones y con la cita. Tus versículos de memoria y tus estudios se comparten con un enlace desde su lista (también con el texto de otra versión).']""")

for bad in ('mkHome', 'stHome', 'mzHome', "'resume'", 'resumeShow', 'Ej.: Juan 3'):
    assert bad not in s, bad
open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
