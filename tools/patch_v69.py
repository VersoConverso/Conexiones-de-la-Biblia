r"""v69: «Memorizar». Versículos de memoria con repasos cada vez más espaciados: en la hoja de un versículo (y en la hoja
corta del «+»), en el menú ⋮ (el pasaje que se ve, si es de hasta 12 versículos) y en «Mis versículos de memoria» (menú ⋮,
«Lo tuyo», y al abrir la página). Practicar: Leer (y escuchar), Ocultar palabras, solo las Iniciales y De memoria
(escribiendo la primera letra de cada palabra). Entra en la copia de seguridad."""
import os
W = '..'
s = open(f'{W}/index.v68_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

MZ_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M19.5 12a7.5 7.5 0 0 1-12.8 5.3"/><path d="M4.5 12a7.5 7.5 0 0 1 12.8-5.3"/><path d="M17.5 3.2v3.6h-3.6"/><path d="M6.5 20.8v-3.6h3.6"/></svg>'
X_ICON = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>'
SPK_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path class="f" d="M4 9.5h3.5L12 6v12l-4.5-3.5H4z"/><path d="M15.5 9.5a3.5 3.5 0 0 1 0 5"/><path d="M18 7a7 7 0 0 1 0 10"/></svg>'

# ---------- versión ----------
rep("""  version: 68, fecha: '2 de diciembre de 2026',""", """  version: 69, fecha: '2 de diciembre de 2026',""")

# ---------- HTML: la tarjeta de inicio, el menú ⋮, la hoja y los dos diálogos ----------
rep("""<span class="rs-l">Mis estudios</span><span class="rs-r" id="stHomeN"></span><svg class="rs-a" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 5l7 7-7 7"/></svg></button>""",
    """<span class="rs-l">Mis estudios</span><span class="rs-r" id="stHomeN"></span><svg class="rs-a" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 5l7 7-7 7"/></svg></button>
    <button type="button" class="card resume" id="mzHome" hidden><span class="rs-l">Mis versículos de memoria</span><span class="rs-r" id="mzHomeN"></span><svg class="rs-a" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 5l7 7-7 7"/></svg></button>""")
rep("""<span>Agregar a un estudio</span></button>
                  <div class="mn-lab" id="mnView" role="presentation">Vista</div>""",
    """<span>Agregar a un estudio</span></button>
                  <button type="button" role="menuitem" id="lsMz" hidden>""" + MZ_ICON + """<span>Memorizar</span></button>
                  <div class="mn-lab" id="mnView" role="presentation">Vista</div>""")
rep("""<span>Mis estudios</span></button>
                  <button type="button" role="menuitem" id="lsRep" data-rep>""",
    """<span>Mis estudios</span></button>
                  <button type="button" role="menuitem" id="lsMzList">""" + MZ_ICON + """<span>Mis versículos de memoria</span><b class="mn-cnt" id="lsMzN" aria-hidden="true" hidden></b></button>
                  <button type="button" role="menuitem" id="lsRep" data-rep>""")
rep("""<span>Agregar a un estudio</span></button></div>
    <p class="mk-in" id="rdsIn" hidden></p>""",
    """<span>Agregar a un estudio</span></button><button class="btn mk-nb" type="button" id="rdsMz">""" + MZ_ICON + """<span>Memorizar</span></button></div>
    <p class="mk-in" id="rdsIn" hidden></p>""")
rep("""<dialog class="src rep" id="repDlg" aria-labelledby="repTitle">""", """<dialog class="src mzl" id="mzList" aria-labelledby="mzLTitle">
  <div class="src-head">
    <h2 id="mzLTitle">Mis versículos de memoria</h2>
    <button class="src-x" type="button" id="mzLX" aria-label="Cerrar">""" + X_ICON + """</button>
  </div>
  <div class="src-body">
    <p>Apréndelos poco a poco: léelos, ve ocultando palabras y dilos de memoria. Cada vez que te salen bien, el repaso siguiente se aleja: al día siguiente, a los 2 días, a los 4, a la semana… hasta varios meses.</p>
    <button class="btn pri stl-new" type="button" id="mzGo" hidden>""" + MZ_ICON + """<span>Repasar los de hoy</span></button>
    <form class="std-add" id="mzAddF" autocomplete="off">
      <input id="mzAddIn" placeholder="Agregar: Salmos 23:1" aria-label="Versículo o pasaje para memorizar (por ejemplo, Salmos 23:1)" spellcheck="false" enterkeyhint="done">
      <button class="btn" type="submit">Agregar</button>
    </form>
    <p class="std-msg" id="mzMsg" role="status"></p>
    <ul class="stl-list mzl-list" id="mzUl"></ul>
    <p class="mzl-bk">Se guardan solo en este dispositivo. La copia de seguridad («Guardar copia», en «Mis notas y marcadores» o en «Mis estudios») también los guarda.</p>
  </div>
</dialog>
<dialog class="src mzd" id="mzDlg" aria-labelledby="mzTitle">
  <div class="src-head">
    <h2 id="mzTitle">Memorizar</h2>
    <button class="src-x" type="button" id="mzX" aria-label="Cerrar">""" + X_ICON + """</button>
  </div>
  <div class="src-body">
    <p class="mz-meta" id="mzMeta"></p>
    <div class="seg mz-seg" id="mzSeg" role="group" aria-label="Cómo practicar">
      <button type="button" data-p="leer" aria-pressed="true"><span>Leer</span></button>
      <button type="button" data-p="ocultar" aria-pressed="false"><span>Ocultar</span></button>
      <button type="button" data-p="letras" aria-pressed="false"><span>Iniciales</span></button>
      <button type="button" data-p="memoria" aria-pressed="false"><span>De memoria</span></button>
    </div>
    <p class="mz-tip" id="mzTip"></p>
    <div class="mz-tx" id="mzTx"></div>
    <div class="mz-row" id="mzLeer">
      <button class="btn" type="button" id="mzListen" aria-pressed="false" hidden>""" + SPK_ICON + """<span>Escuchar</span></button>
      <button class="btn pri" type="button" data-go="ocultar"><span>Ocultar palabras</span><span aria-hidden="true">→</span></button>
    </div>
    <div id="mzOcultar" hidden>
      <div class="mz-row mz-lvr">
        <button class="btn mz-pm" type="button" id="mzLess" aria-label="Ocultar menos palabras" title="Ocultar menos">−</button>
        <span class="mz-lv" id="mzLv" aria-live="polite"></span>
        <button class="btn mz-pm" type="button" id="mzMore" aria-label="Ocultar más palabras" title="Ocultar más">+</button>
      </div>
      <div class="mz-row"><button class="btn pri" type="button" data-go="letras"><span>Solo las iniciales</span><span aria-hidden="true">→</span></button></div>
    </div>
    <div class="mz-row" id="mzLetras" hidden>
      <button class="btn pri" type="button" data-go="memoria"><span>Decirlo de memoria</span><span aria-hidden="true">→</span></button>
    </div>
    <div class="mz-mem" id="mzMem" hidden>
      <div id="mzType">
        <input class="mz-in" id="mzIn" type="text" autocomplete="off" autocapitalize="none" autocorrect="off" spellcheck="false" enterkeyhint="done" placeholder="Primera letra de cada palabra" aria-label="Escribe la primera letra de cada palabra, en orden">
        <div class="mz-row"><button class="btn" type="button" id="mzHint">Pista</button><span class="mz-prog" id="mzProg" aria-live="polite"></span></div>
      </div>
      <div class="mz-res" id="mzRes" hidden>
        <p class="mz-rt" id="mzRt" role="status"></p>
        <p class="mz-rn" id="mzRn"></p>
        <div class="mz-row"><button class="btn" type="button" id="mzAgain">Otra vez</button><button class="btn pri" type="button" id="mzOk">Listo</button></div>
      </div>
    </div>
  </div>
</dialog>
<dialog class="src rep" id="repDlg" aria-labelledby="repTitle">""")
# la copia de seguridad también lleva los versículos de memoria
rep("""<p>Tus notas, marcadores y estudios se guardan solo en este dispositivo. Guarda una copia de todo para pasarlos a otro teléfono o por si se borran los datos del navegador.</p>""",
    """<p>Tus notas, marcadores, estudios y versículos de memoria se guardan solo en este dispositivo. Guarda una copia de todo para pasarlos a otro teléfono o por si se borran los datos del navegador.</p>""", 2)

# ---------- CSS ----------
rep("""/* ---------- estudios ---------- */""", r"""/* ---------- memorizar ---------- */
.mn-cnt { flex: none; margin-left: auto; min-width: 20px; height: 20px; padding: 0 6px; border-radius: 10px; background: var(--ink); color: var(--surface); font: 600 12px/20px var(--font-body); text-align: center; font-variant-numeric: tabular-nums; }
.mn-cnt[hidden] { display: none; }
.mzl .src-body, .mzd .src-body { padding-top: 12px; }
#mzGo { margin: 6px 0 2px; }
#mzGo[hidden] { display: none; }
.src-body .mzl-list > li { display: flex; align-items: flex-start; gap: 2px; }
.mzl-it { flex: 1 1 auto; min-width: 0; }
.mzl-tx { display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; margin-top: 3px; font: 400 calc(15px * var(--fsr))/1.45 var(--font-display); }
.stl-m.mzl-hoy { color: var(--ink); font-weight: 600; }
.mzl-x { flex: none; display: grid; place-items: center; width: 40px; height: 40px; margin-top: 7px; padding: 0; border: 0; border-radius: 8px; background: none; color: var(--ink-2); cursor: pointer; }
.mzl-x:hover { background: var(--grid); color: var(--ink); }
.src-body .mzl-bk { margin-top: 16px; padding-top: 10px; border-top: 1px solid var(--grid); color: var(--ink-2); font-size: 13px; }
.src-body .std-msg .linkbtn { font-size: 13px; }
.mz-meta { margin: 0 0 10px; color: var(--ink-2); font-size: 13px; }
.mz-seg { grid-template-columns: repeat(4, minmax(0, 1fr)); }
.mz-seg button { height: 34px; padding: 0 2px; container-type: inline-size; }
/* en un teléfono angosto, los nombres se achican un poco para que quepa «De memoria» (5.8 veces el tamaño de la letra) */
.mz-seg button > span { display: block; overflow: hidden; white-space: nowrap; text-overflow: ellipsis; font-size: clamp(11px, 16.8cqi, 13.5px); }
.src-body .mz-tip { margin: 10px 2px 0; color: var(--ink-2); font-size: 13.5px; line-height: 1.45; }
.mz-tx { margin: 10px 0 4px; font: 400 calc(20px * var(--fs))/1.85 var(--font-display); overflow-wrap: break-word; }
.mz-tx .mz-vn { margin-right: 3px; color: var(--ink-2); font: 600 0.58em/1 var(--font-body); }
.mz-tx .mz-msg { color: var(--ink-2); font: 400 15px/1.5 var(--font-body); }
.mz-w { border-radius: 4px; scroll-margin: 90px 0 170px; }
:root:not(.wj-off) .mz-w.wj { color: var(--wj); }
/* lo oculto ocupa lo mismo (la palabra en transparente, con su raya): el texto no se mueve al mostrarla */
.mzd .mz-tx.p-ocultar .mz-w.h:not(.v), .mzd .mz-tx.p-memoria .mz-w:not(.v), .mzd .mz-tx.p-letras .mz-w:not(.v) .mz-b { color: transparent; text-decoration: underline 2px var(--axis); text-underline-offset: 6px; text-decoration-skip-ink: none; }
.mz-tx.p-ocultar .mz-w.h, .mz-tx.p-letras .mz-w { cursor: pointer; }
.mzd .mz-tx.p-memoria .mz-w.cur { text-decoration-color: var(--focus); text-decoration-thickness: 3px; }
.mz-w.mal { background: var(--mk-rosa); }
.mz-w.pista { background: var(--mk-amarillo); }
.mz-row { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-top: 12px; }
.mz-row[hidden], #mzOcultar[hidden], .mz-mem[hidden], .mz-res[hidden], #mzType[hidden] { display: none; }
.mz-row .btn { display: inline-flex; align-items: center; justify-content: center; gap: 7px; height: 42px; border-radius: 10px; font-weight: 600; }
.mz-row .btn[hidden] { display: none; }
.mz-row svg { flex: none; width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linejoin: round; stroke-linecap: round; }
.mz-row svg .f { fill: currentColor; stroke: none; }
.mz-lvr { flex-wrap: nowrap; }
.mz-row .mz-pm { flex: none; width: 46px; padding: 0; font: 600 21px/1 var(--font-body); }
.mz-pm:disabled { opacity: 0.4; }
.mz-lv { flex: 1 1 auto; text-align: center; color: var(--ink-2); font-size: 14px; }
/* lo de «De memoria» va fijo abajo de la ventana (con el teclado abierto, justo arriba de él) */
.mz-mem { position: sticky; bottom: 0; z-index: 1; margin: 10px -18px -20px; padding: 12px 18px 16px; background: var(--surface); border-top: 1px solid var(--grid); }
.mz-in { display: block; width: 100%; height: 46px; padding: 0 12px; border: 1px solid var(--axis); border-radius: 10px; background: var(--surface); color: transparent; caret-color: var(--ink); font: 400 16px/1 var(--font-body); }   /* lo escrito no se ve: se ve arriba, en las palabras */
.mz-in::placeholder { color: var(--ink-2); }
.mz-in:focus { outline: 2px solid var(--focus); outline-offset: 1px; }
.mz-mem .mz-row { margin-top: 10px; }
.mz-prog { flex: 1 1 auto; text-align: right; color: var(--ink-2); font-size: 13.5px; font-variant-numeric: tabular-nums; }
.src-body .mz-res p { margin: 2px 0; }
.src-body .mz-rt { font: 600 18px/1.35 var(--font-display); }
.src-body .mz-rn { color: var(--ink-2); font-size: 14px; }
/* ---------- estudios ---------- */""")

# ---------- JS: la lógica ----------
rep("""/* leer el capítulo del versículo: Lectura, con el versículo a la vista y marcado un momento */""", r"""/* ---------- memorizar: versículos de memoria con repasos cada vez más espaciados ----------
   Cada versículo (o pasaje de hasta MZ_MAXV versículos) se guarda en el dispositivo con su versión y su «caja» (b): 0 es
   nuevo o por repasar; cada vez que se dice bien de memoria sube una y el repaso siguiente se aleja (MZ_IV días: mañana,
   a los 2, 4, 7, 15, 30, 60 y 120 días); si se dice mal, baja dos y queda para hoy. Solo cuenta el primer acierto del día
   (r) y solo se baja una vez al día (f). d: el día del repaso siguiente (días desde 1970 en la hora de aquí).
   Para practicar: Leer (y escuchar), Ocultar (de una cuarta parte a todas las palabras), Iniciales (solo la primera letra)
   y De memoria (escribir la primera letra de cada palabra; con hasta 1 de cada 20 palabras mal, cuenta como bien). */
const MZ_KEY = 'conexiones-biblia-memorizar', MZ_MAXV = 12, MZ_MAXN = 500, MZ_IV = [0, 1, 2, 4, 7, 15, 30, 60, 120], MZ_SABE = 6;
let MZ = null;
const mz = { it: null, queue: [], p: 'leer', ws: [], perm: [], lv: 1, pos: 0, err: 0, hint: 0, done: false, val: '', gen: 0, talk: false, plain: '', undo: null };
const mzToday = () => Math.floor((Date.now() - new Date().getTimezoneOffset() * 60000) / 864e5);
const mzFold = (t) => t.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();
const mzId = (it) => it.v + ':' + it.x + ':' + it.k;
const mzLabel = (it) => refText(it.v, it.x);
const mzDue = (it, t = mzToday()) => it.d <= t;
function mzClean(o) {                                   /* uno bien formado, o null */
  if (!o || typeof o !== 'object') return null;
  const v = Math.floor(+o.v), x = Math.floor(+o.x || 0), k = o.k === 'bes' || o.k === 'rv' ? o.k : null;
  if (!k || !(v >= 0 && x >= 0 && x < MZ_MAXV && v + x < TOTAL)) return null;
  const t0 = mzToday(), int = (y, lo, hi, dflt) => { const n = Math.floor(+y); return Number.isFinite(n) ? Math.min(hi, Math.max(lo, n)) : dflt; };
  return { v, x, k, t: Math.max(0, Math.floor(+o.t) || 0), b: int(o.b, 0, MZ_IV.length - 1, 0), d: int(o.d, 0, t0 + 400, t0),
    r: int(o.r, -1, t0 + 1, -1), f: int(o.f, -1, t0 + 1, -1), n: int(o.n, 0, 1e6, 0) };
}
function mzLoad() {
  if (MZ) return MZ;
  if (!TOTAL) return [];
  let a = [];
  try { a = JSON.parse(localStorage.getItem(MZ_KEY) || '[]'); } catch (_) { a = []; }
  const ids = new Set();
  MZ = (Array.isArray(a) ? a : []).map(mzClean).filter((it) => it && !ids.has(mzId(it)) && ids.add(mzId(it))).slice(0, MZ_MAXN);
  return MZ;
}
function mzStore() {
  try { localStorage.setItem(MZ_KEY, JSON.stringify(mzLoad())); } catch (_) { mzSay('No se pudo guardar en este dispositivo.'); }
  mzHomeSync();
}
const mzFind = (v, x, k) => mzLoad().find((it) => it.v === v && it.x === x && it.k === k) || null;
function mzAdd(v, x, k) {                               /* [el versículo, si es nuevo]; null si ya hay demasiados */
  let it = mzFind(v, x, k);
  if (it) return [it, false];
  const L = mzLoad(); if (L.length >= MZ_MAXN) return [null, false];
  it = { v, x, k, t: Date.now(), b: 0, d: mzToday(), r: -1, f: -1, n: 0 };
  L.push(it); mzStore();
  return [it, true];
}
/* el aviso: dentro de la ventana que está abierta (un aviso abajo quedaría detrás de ella) */
function mzSay(msg) { if ($('mzDlg').open) $('mzMeta').textContent = msg; else if ($('mzList').open) { const m = $('mzMsg'); m.classList.add('err'); m.textContent = msg; } else toast(msg); }
function mzWhen(d) {                                    /* «hoy», «mañana», «en 4 días (6 de diciembre)» */
  const n = d - mzToday();
  if (n <= 0) return 'hoy';
  if (n === 1) return 'mañana';
  const dt = new Date(d * 864e5 + new Date().getTimezoneOffset() * 60000 + 12 * 36e5);   /* el mediodía de ese día */
  let f = ''; try { f = dt.toLocaleDateString('es-MX', { day: 'numeric', month: 'long' }); } catch (_) { f = dt.toDateString(); }
  return 'en ' + n + ' días (' + f + ')';
}
function mzStatus(it, t = mzToday()) {
  const sabe = it.b >= MZ_SABE ? 'De memoria ✓ · ' : '';
  if (!mzDue(it, t)) return sabe + 'Próximo repaso: ' + mzWhen(it.d);
  return sabe + (it.n ? 'Para repasar hoy' : 'Nuevo · para practicar hoy');
}
/* las filas de la versión k (la RV1909 a veces junta dos versículos en una) */
function mzRows(k, v, x) {
  const T = VT[k], out = []; if (!T) return out;
  let s = v; while (s > 0 && !T[s] && v - s < 14) s--;
  for (let i = s; i <= v + x && i < TOTAL; i++) {
    if (!T[i]) continue;
    let e = i; while (e + 1 < TOTAL && !T[e + 1] && e - i < 14) e++;
    out.push({ s: i, e }); i = e;
  }
  return out;
}
function mzRowText(k, r) {                             /* el texto de la fila, sin el título del salmo (y desde dónde empieza) */
  const t = VT[k][r.s], tl = rd.titles && rd.titles.get(r.s);
  let off = tl ? tl[k === 'bes' ? 1 : 0] : 0;
  while (off < t.length && t[off] === ' ') off++;
  return [t, off];
}
function mzPreview(it) {                                /* para la lista: el principio del texto */
  if (!VT[it.k]) return '';
  if (!rd.poem) rdInit();
  const out = []; let n = 0;
  for (const r of mzRows(it.k, it.v, it.x)) { const [t, off] = mzRowText(it.k, r); out.push(t.slice(off)); n += t.length - off; if (n > 220) break; }
  return out.join(' ');
}
function mzPerm(n, seed) {                              /* un orden al azar, siempre el mismo para el mismo pasaje */
  let a = seed >>> 0;
  const rnd = () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const p = [...Array(n).keys()];
  for (let i = n - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; }
  return p;
}
/* el texto en palabras: <span class="mz-w"><span class="mz-a">P</span><span class="mz-b">orque</span></span> */
function mzBuild() {
  const it = mz.it, k = it.k, tx = $('mzTx'), ws = [], plain = [], re = /[\p{L}\p{M}\p{N}]+/gu;
  if (!rd.poem) rdInit();
  const rows = mzRows(k, it.v, it.x), multi = rows.length > 1;
  tx.textContent = '';
  for (const r of rows) {
    const [t, off] = mzRowText(k, r), sp = WJ[k] && WJ[k].get(r.s);
    if (off >= t.length) continue;
    if (tx.childNodes.length) tx.append(' ');
    if (multi) tx.append(el('sup', 'mz-vn', verseNo(r.s) + (r.e > r.s ? '-' + verseNo(r.e) : '')));
    plain.push(t.slice(off));
    let last = off, m; re.lastIndex = off;
    while ((m = re.exec(t))) {
      const a = m.index, w = m[0], e = el('span', 'mz-w'), wj = sp === 1 || (!!sp && sp.some(([p0, p1]) => a >= p0 && a < p1));
      if (a > last) tx.append(t.slice(last, a));
      e.dataset.i = String(ws.length);
      e.append(el('span', 'mz-a', w.slice(0, 1)), el('span', 'mz-b', w.slice(1)));
      tx.append(e); ws.push({ e, c: mzFold(w.slice(0, 1)), wj });
      last = a + w.length;
    }
    if (last < t.length) tx.append(t.slice(last));
  }
  mz.ws = ws; mz.plain = plain.join(' ');
  mz.perm = mzPerm(ws.length, it.v * 31 + it.x * 7 + (k === 'bes' ? 3 : 0));
  if (!ws.length) tx.append(el('p', 'mz-msg', 'La ' + VERS[k].short + ' no tiene texto propio para ' + (it.x ? 'este pasaje.' : 'este versículo.')));
  return ws.length > 0;
}
const MZ_TIPS = {
  leer: 'Léelo con calma, mejor en voz alta, y fíjate en la cita.',
  ocultar: 'Dilo completo, también lo que está oculto. Toca una raya para ver la palabra.',
  letras: 'Dilo completo viendo solo la primera letra de cada palabra. Toca una para verla.',
  memoria: 'Escribe la primera letra de cada palabra, en orden. Si no te acuerdas, toca «Pista».'
};
function mzStep(p) {
  mz.p = p;
  for (const b of $('mzSeg').querySelectorAll('button')) b.setAttribute('aria-pressed', String(b.dataset.p === p));
  const ok = mz.ws.length > 0;
  $('mzTip').textContent = ok ? MZ_TIPS[p] : '';
  for (const [id, q] of [['mzLeer', 'leer'], ['mzOcultar', 'ocultar'], ['mzLetras', 'letras'], ['mzMem', 'memoria']]) $(id).hidden = !ok || p !== q;
  $('mzTx').className = 'mz-tx p-' + p;
  for (const w of mz.ws) w.e.className = 'mz-w' + (w.wj ? ' wj' : '');
  if (p !== 'leer') mzHush();
  if (p === 'ocultar') mzLevel(mz.lv);
  if (p === 'memoria' && ok) mzRound(); else $('mzIn').blur();
}
function mzLevel(lv) {                                  /* ocultar una, dos, tres o las cuatro cuartas partes */
  mz.lv = Math.min(4, Math.max(1, lv));
  const n = mz.ws.length, h = Math.ceil(n * mz.lv / 4), hide = new Set(mz.perm.slice(0, h));
  mz.ws.forEach((w, i) => { w.e.classList.toggle('h', hide.has(i)); w.e.classList.remove('v'); });
  $('mzLv').textContent = 'Ocultas: ' + fmt(h) + ' de ' + fmt(n);
  $('mzLess').disabled = mz.lv <= 1; $('mzMore').disabled = mz.lv >= 4;
}
function mzRound() {                                    /* De memoria: otra vez desde la primera palabra */
  Object.assign(mz, { pos: 0, err: 0, hint: 0, done: false, val: '' });
  const inp = $('mzIn'); inp.value = ''; inp.disabled = false;
  $('mzType').hidden = false; $('mzRes').hidden = true;
  for (const w of mz.ws) w.e.classList.remove('v', 'ok', 'mal', 'pista', 'cur');
  if (mz.ws[0]) mz.ws[0].e.classList.add('cur');
  mzProg();
  try { inp.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
}
function mzProg() {
  const n = mz.ws.length;
  $('mzProg').textContent = 'Palabra ' + fmt(Math.min(mz.pos + 1, n)) + ' de ' + fmt(n)
    + (mz.err ? ' · ' + plural(mz.err, 'error', 'errores') : '') + (mz.hint ? ' · ' + plural(mz.hint, 'pista', 'pistas') : '');
}
function mzSee(e) {                                     /* que se vea la palabra que sigue (arriba de lo fijo de abajo) */
  const r = e.getBoundingClientRect(), d = $('mzDlg').getBoundingClientRect(), f = $('mzMem').getBoundingClientRect();
  if (r.bottom > Math.min(d.bottom, f.top) - 6 || r.top < d.top + 70) { try { e.scrollIntoView({ block: 'nearest' }); } catch (_) { /* sin desplazar */ } }
}
function mzReveal(kind) {
  const w = mz.ws[mz.pos]; if (!w) return;
  w.e.classList.remove('cur'); w.e.classList.add('v', kind);
  mz.pos++;
  const nx = mz.ws[mz.pos];
  if (nx) { nx.e.classList.add('cur'); mzSee(nx.e); mzProg(); } else mzFinish();
}
function mzKey(ch) {
  if (mz.p !== 'memoria' || mz.done) return;
  const c = mzFold(ch); if (!/^[a-z0-9]$/.test(c)) return;   /* espacios y signos no cuentan */
  const w = mz.ws[mz.pos]; if (!w) return;
  if (c === w.c) mzReveal('ok'); else { mz.err++; mzReveal('mal'); }
}
const mzBad = () => [mz.err ? plural(mz.err, 'error', 'errores') : '', mz.hint ? plural(mz.hint, 'pista', 'pistas') : ''].filter(Boolean).join(' y ');
function mzFinish() {                                   /* terminó: el resultado y el repaso siguiente */
  mz.done = true;
  const it = mzFind(mz.it.v, mz.it.x, mz.it.k) || mz.it, n = mz.ws.length, bad = mz.err + mz.hint, ok = bad <= Math.floor(n / 20), t = mzToday();
  mz.it = it;
  let note;
  if (it.r === t) note = 'Ya lo repasaste hoy. Próximo repaso: ' + mzWhen(it.d) + '.';
  else if (ok) {
    it.b = Math.min(MZ_IV.length - 1, it.b + 1); it.d = t + MZ_IV[it.b]; it.r = t; it.n++;
    note = (it.b >= MZ_SABE ? '¡Ya lo sabes de memoria! ' : '') + 'Próximo repaso: ' + mzWhen(it.d) + '.';
  } else {
    if (it.f !== t) { it.b = Math.max(0, it.b - 2); it.f = t; }
    it.d = t;
    note = 'Practícalo otra vez: sigue en tus repasos de hoy.';
  }
  if (mzLoad().includes(it)) mzStore();
  const of = ' en ' + plural(n, 'palabra', 'palabras') + '.';
  $('mzRt').textContent = !bad ? '¡Perfecto! Lo dijiste completo.' : ok ? '¡Muy bien! ' + mzBad() + of : 'Sigue practicando: ' + mzBad() + of;
  $('mzRn').textContent = note;
  const nx = mz.queue[0];
  $('mzOk').textContent = nx ? 'Siguiente: ' + mzLabel(nx) : 'Listo';
  $('mzIn').blur(); $('mzType').hidden = true; $('mzRes').hidden = false;
  mzMeta();
  requestAnimationFrame(() => { try { $('mzRes').scrollIntoView({ block: 'nearest' }); } catch (_) { /* sin desplazar */ } });
}
function mzMeta() { const it = mz.it; if (it) $('mzMeta').textContent = VERS[it.k].short + ' · ' + mzStatus(it); }
/* escuchar el pasaje con la voz y la velocidad de «Escuchar» */
function mzListenUi() { const b = $('mzListen'); b.setAttribute('aria-pressed', String(mz.talk)); b.querySelector('span').textContent = mz.talk ? 'Detener' : 'Escuchar'; }
function mzHush() { mz.gen++; if (mz.talk) { mz.talk = false; try { speechSynthesis.cancel(); } catch (_) { /* nada */ } } mzListenUi(); }
function mzSpeak() {
  if (!TTS_OK || !mz.it) return;
  if (mz.talk) { mzHush(); return; }
  if (TTS.state !== 'off') ttsStop();
  if (!TTS.voice) ttsPickVoice();
  const parts = [ttsRef(mz.it.v, mz.it.x) + '.', ...ttsChunks(mz.plain)], g = ++mz.gen;
  let i = 0;
  const say = () => {
    if (g !== mz.gen) return;
    if (i >= parts.length) { mz.talk = false; mzListenUi(); return; }
    const u = new SpeechSynthesisUtterance(parts[i++]);
    if (TTS.voice) { u.voice = TTS.voice; u.lang = TTS.voice.lang; } else u.lang = 'es-MX';
    u.rate = Math.round(TTS.rate * TTS_BASE * 100) / 100;
    u.onend = say;
    u.onerror = () => { if (g === mz.gen) { mz.talk = false; mzListenUi(); } };
    try { speechSynthesis.speak(u); } catch (_) { mz.talk = false; mzListenUi(); }
  };
  mz.talk = true; mzListenUi();
  try { speechSynthesis.cancel(); } catch (_) { /* nada */ }
  setTimeout(say, 60);                                  /* tras cortar otra frase, Chrome necesita un momento */
}
/* abrir un versículo para practicar. o.queue: los que siguen en el repaso; o.msg: un aviso arriba */
function mzOpen(it, o = {}) {
  mzHush();
  mz.it = it; mz.queue = o.queue || []; mz.lv = 1; mz.ws = [];
  const d = $('mzDlg');
  $('mzTitle').textContent = mzLabel(it);
  $('mzTx').className = 'mz-tx'; $('mzTx').textContent = 'Cargando…';
  for (const id of ['mzLeer', 'mzOcultar', 'mzLetras', 'mzMem']) $(id).hidden = true;
  $('mzTip').textContent = '';
  $('mzListen').hidden = !TTS_OK;
  mzMeta(); if (o.msg) $('mzMeta').textContent = o.msg;
  stDlgShow(d); d.scrollTop = 0;
  const go = () => { if (!d.open || mz.it !== it) return; mzBuild(); mzStep(o.step || (it.n ? 'memoria' : 'leer')); };
  const need = [];
  if (!VT[it.k]) need.push(loadText(it.k));
  if (!WJ[it.k]) need.push(wjLoad().catch(() => null));
  if (need.length) Promise.all(need).then(go, () => { if (d.open && mz.it === it) $('mzTx').textContent = 'No se pudo cargar el texto. Revisa la conexión.'; });
  else go();
}
/* desde la hoja o el menú ⋮: lo agrega (si no está) y lo abre */
function mzFrom(v, x) {
  const k = mainVer(), [it, isNew] = mzAdd(v, x, k);
  if (!it) { toast('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.'); return; }
  mzOpen(it, { msg: isNew ? 'Se agregó a «Mis versículos de memoria».' : '' });
}
/* ---- la lista ---- */
function mzHomeSync() {
  const b = $('mzHome');
  if (!ready || pas.text) { b.hidden = true; return; }
  const L = mzLoad(), due = L.filter((it) => mzDue(it)).length;
  $('mzHomeN').textContent = due ? (due === 1 ? '1 para repasar hoy' : fmt(due) + ' para repasar hoy')
    : L.length ? plural(L.length, 'versículo', 'versículos') + ' · al día' : 'Apréndelos poco a poco';
  b.hidden = false;
}
function mzListOpen() {
  const d = $('mzList'), m = $('mzMsg');
  m.textContent = ''; m.classList.remove('err'); mz.undo = null;
  mzListRender(); stDlgShow(d); d.scrollTop = 0;
  const ks = [...new Set(mzLoad().map((it) => it.k))].filter((k) => !VT[k]);
  if (ks.length) Promise.all(ks.map((k) => loadText(k).catch(() => null))).then(() => { if (d.open) mzListRender(); });   /* para el texto de cada uno */
}
function mzListRender() {
  const L = mzLoad(), t = mzToday(), ul = $('mzUl'), due = L.filter((it) => mzDue(it, t)).length, go = $('mzGo');
  go.hidden = !due; go.querySelector('span').textContent = 'Repasar los de hoy (' + fmt(due) + ')';
  ul.textContent = '';
  if (!L.length) { ul.append(el('li', 'stl-empty', 'Todavía no tienes versículos de memoria. Escribe uno aquí arriba, o toca un versículo y elige «Memorizar».')); return; }
  for (const it of [...L].sort((a, b) => a.d - b.d || a.v - b.v || a.x - b.x)) {
    const li = el('li'), b = el('button', 'stl-it mzl-it'), x = el('button', 'mzl-x'), lab = mzLabel(it);
    b.type = 'button'; x.type = 'button';
    b.append(el('span', 'stl-t', lab));
    const pv = mzPreview(it); if (pv) b.append(el('span', 'mzl-tx', pv));
    const m = el('span', 'stl-m' + (mzDue(it, t) ? ' mzl-hoy' : ''), VERS[it.k].short + ' · ' + mzStatus(it, t));
    b.append(m);
    b.addEventListener('click', () => mzOpen(it));
    x.innerHTML = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>';
    x.setAttribute('aria-label', 'Quitar ' + lab); x.title = 'Quitar de la lista';
    x.addEventListener('click', () => mzRemove(it));
    li.append(b, x); ul.append(li);
  }
}
function mzRemove(it) {                                 /* quitarlo, con «Deshacer» */
  const L = mzLoad(), i = L.indexOf(it); if (i < 0) return;
  L.splice(i, 1); mzStore(); mz.undo = { it, i };
  const m = $('mzMsg'), u = el('button', 'linkbtn', 'Deshacer');
  m.classList.remove('err'); m.textContent = 'Se quitó ' + mzLabel(it) + '. '; u.type = 'button'; m.append(u);
  u.addEventListener('click', () => {
    const z = mz.undo; if (!z) return; mz.undo = null;
    if (!mzFind(z.it.v, z.it.x, z.it.k)) { const M = mzLoad(); M.splice(Math.min(z.i, M.length), 0, z.it); mzStore(); }
    m.textContent = 'Se volvió a poner ' + mzLabel(z.it) + '.';
    mzListRender();
  });
  mzListRender();
  try { u.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
}
function wireMz() {
  const d = $('mzDlg'), li = $('mzList'), inp = $('mzIn');
  $('lsMzList').addEventListener('click', mzListOpen);
  $('mzHome').addEventListener('click', mzListOpen);
  $('lsMz').addEventListener('click', () => { const b = pas.blocks[0]; if (b && pas.blocks.length === 1 && pas.search == null && !pas.word) mzFrom(b.v0, b.v1 - b.v0); });
  $('rdsMz').addEventListener('click', () => {
    if (!rdsCur) return;
    const v = rdsCur.v, x = Math.max(0, (rdsCur.e || v) - v);
    if (x >= MZ_MAXV) { $('rdsSt').textContent = 'Para memorizar, elige hasta ' + MZ_MAXV + ' versículos.'; return; }
    rdsCloseAll(); mzFrom(v, x);
  });
  $('mzLX').addEventListener('click', () => stDlgHide(li));
  $('mzX').addEventListener('click', () => stDlgHide(d));
  for (const g of [d, li]) g.addEventListener('click', (e) => { if (e.target === g) stDlgHide(g); });   /* clic en el fondo */
  d.addEventListener('close', () => { mzHush(); $('mzIn').blur(); mz.queue = []; if (li.open) mzListRender(); mzHomeSync(); });
  $('mzSeg').addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('button[data-p]'); if (b && mz.ws.length) mzStep(b.dataset.p); });
  for (const b of d.querySelectorAll('[data-go]')) b.addEventListener('click', () => { if (mz.ws.length) mzStep(b.dataset.go); });
  $('mzListen').addEventListener('click', mzSpeak);
  $('mzLess').addEventListener('click', () => mzLevel(mz.lv - 1));
  $('mzMore').addEventListener('click', () => mzLevel(mz.lv + 1));
  $('mzTx').addEventListener('click', (e) => {
    if (mz.p === 'memoria') { if (!mz.done) inp.focus(); return; }   /* tocar el texto: el teclado */
    const w = e.target.closest && e.target.closest('.mz-w'); if (!w) return;
    if (mz.p === 'letras' || (mz.p === 'ocultar' && w.classList.contains('h'))) w.classList.toggle('v');   /* ver la palabra (y ocultarla otra vez) */
  });
  /* De memoria: cada letra escrita es la primera de la palabra que sigue. Con los teclados que van armando la palabra
     (Gboard), el cuadro crece letra por letra: se toman solo las letras nuevas al final; si el teclado cambia lo escrito
     (una sugerencia, una corrección) o se borra, no cuenta. Se vacía cuando el teclado termina la palabra */
  inp.addEventListener('input', (e) => {
    const val = inp.value, prev = mz.val;
    mz.val = val;
    if (val.length > prev.length && mzFold(val).startsWith(mzFold(prev))) for (const ch of val.slice(prev.length)) mzKey(ch);
    if (!e.isComposing) { inp.value = ''; mz.val = ''; }   /* sin teclado que arme palabras: vacío otra vez */
  });
  inp.addEventListener('compositionend', () => setTimeout(() => { inp.value = ''; mz.val = ''; }, 0));
  inp.addEventListener('keydown', (e) => { if (e.key === 'Enter') e.preventDefault(); });
  $('mzHint').addEventListener('mousedown', (e) => e.preventDefault());   /* el cuadro no pierde el foco (ni el teclado se cierra) */
  $('mzHint').addEventListener('click', () => { if (mz.p !== 'memoria' || mz.done) return; mz.hint++; mzReveal('pista'); if (!mz.done) inp.focus(); });
  $('mzAgain').addEventListener('click', () => { if (mz.ws.length) mzStep('memoria'); });
  $('mzOk').addEventListener('click', () => {
    const nx = mz.queue.shift();
    if (nx && mzLoad().includes(nx)) mzOpen(nx, { queue: mz.queue }); else stDlgHide(d);
  });
  $('mzGo').addEventListener('click', () => {
    const t = mzToday(), q = mzLoad().filter((it) => mzDue(it, t)).sort((a, b) => a.d - b.d || a.v - b.v || a.x - b.x);
    if (q.length) mzOpen(q[0], { queue: q.slice(1) });
  });
  $('mzAddF').addEventListener('submit', (e) => {
    e.preventDefault();
    const box = $('mzAddIn'), t = box.value.trim(), m = $('mzMsg'); if (!t) return;
    mz.undo = null;
    const r = parsePassages(t);
    if (!r.blocks.length) { m.textContent = r.errors.join(' ') || 'Escribe un versículo o un pasaje; por ejemplo, «Salmos 23:1».'; m.classList.add('err'); return; }
    const k = mainVer(), added = [], had = [], long = [], parts = [];
    let full = false;
    for (const b of r.blocks) {
      const x = b.v1 - b.v0;
      if (x >= MZ_MAXV) { long.push(refText(b.v0, x)); continue; }
      const [it, isNew] = mzAdd(b.v0, x, k);
      if (!it) { full = true; continue; }
      (isNew ? added : had).push(mzLabel(it));
    }
    if (added.length) parts.push('Se agregó ' + added.join('; ') + '.');
    if (had.length) parts.push((had.length === 1 ? 'Ya estaba ' : 'Ya estaban ') + had.join('; ') + '.');
    if (long.length) parts.push('Para memorizar, elige hasta ' + MZ_MAXV + ' versículos (' + long.join('; ') + (long.length === 1 ? ' tiene más).' : ' tienen más).'));
    if (full) parts.push('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.');
    parts.push(...r.errors);
    m.textContent = parts.join(' '); m.classList.toggle('err', !added.length);
    if (added.length) { box.value = ''; if (!VT[k]) loadText(k).then(() => { if (li.open) mzListRender(); }, () => {}); }
    mzListRender();
  });
  window.addEventListener('storage', (e) => { if (e.key === MZ_KEY) { MZ = null; mzHomeSync(); if (li.open) mzListRender(); } });   /* otra pestaña */
}
/* leer el capítulo del versículo: Lectura, con el versículo a la vista y marcado un momento */""")

# ---------- conexiones con lo de antes ----------
rep("""  wireProject();
  $('listBody').addEventListener('click', onListClick);""", """  wireProject();
  wireMz();
  $('listBody').addEventListener('click', onListClick);""")
rep("""  $('lsProj').hidden = words || !pas.blocks.length;""", """  $('lsProj').hidden = words || !pas.blocks.length;
  $('lsMz').hidden = words || pas.blocks.length !== 1 || pas.blocks[0].v1 - pas.blocks[0].v0 >= MZ_MAXV;   /* un versículo o un pasaje corto */
  const due = mzLoad().filter((it) => mzDue(it)).length, mn = $('lsMzN');
  mn.hidden = !due; mn.textContent = due ? fmt(due) : '';
  $('lsMzList').setAttribute('aria-label', 'Mis versículos de memoria' + (due ? ', ' + fmt(due) + ' para repasar hoy' : ''));""")
rep("""  if (pas.text) { $('resume').hidden = true; $('mkHome').hidden = true; $('stHome').hidden = true; lastQ(); }""",
    """  if (pas.text) { $('resume').hidden = true; $('mkHome').hidden = true; $('stHome').hidden = true; $('mzHome').hidden = true; lastQ(); }""")
rep("""  if (!pas.text && !wantSrc) { resumeShow(); mkHomeSync(); stHomeSync(); }   /* sin enlace: «Continuar donde te quedaste», «Mis notas y marcadores» y «Mis estudios» */""",
    """  if (!pas.text && !wantSrc) { resumeShow(); mkHomeSync(); stHomeSync(); mzHomeSync(); }   /* sin enlace: «Continuar donde te quedaste», «Mis notas y marcadores», «Mis estudios» y «Mis versículos de memoria» */""")

# ---------- copia de seguridad: también los versículos de memoria ----------
rep("""  const m = mkLoad(), vs = Object.keys(m).map(Number).sort((a, b) => a - b), sts = stLoad();
  if (!vs.length && !sts.length) return;
  const data = { app: 'Conexiones de la Biblia', tipo: 'notas, marcadores y estudios', version: 2, fecha: new Date().toISOString(),""",
    """  const m = mkLoad(), vs = Object.keys(m).map(Number).sort((a, b) => a - b), sts = stLoad(), mzs = mzLoad();
  if (!vs.length && !sts.length && !mzs.length) return;
  const data = { app: 'Conexiones de la Biblia', tipo: 'notas, marcadores, estudios y versículos de memoria', version: 3, fecha: new Date().toISOString(),""")
rep("""    estudios: sts.map((x) => ({ titulo: x.ti, id: x.id, t: x.t, ti: x.ti, de: x.de, it: x.it.map((p) => [p.v, p.x, p.n]), ...(x.rec ? { rec: 1 } : {}) })) };""",
    """    estudios: sts.map((x) => ({ titulo: x.ti, id: x.id, t: x.t, ti: x.ti, de: x.de, it: x.it.map((p) => [p.v, p.x, p.n]), ...(x.rec ? { rec: 1 } : {}) })),
    memorizar: mzs.map((it) => ({ ref: mzLabel(it), v: it.v, x: it.x, k: it.k, t: it.t, b: it.b, d: it.d, r: it.r, f: it.f, n: it.n })) };""")
rep("""await navigator.share({ files: [f], title: 'Copia de mis notas y estudios' });""", """await navigator.share({ files: [f], title: 'Copia de mis notas, estudios y versículos de memoria' });""")
rep("""  const list = d && Array.isArray(d.notas) ? d.notas : null, sts = d && Array.isArray(d.estudios) ? d.estudios : null;
  if (!list && !sts) { mkSay('Ese archivo no es una copia de tus notas.'); return; }""",
    """  const list = d && Array.isArray(d.notas) ? d.notas : null, sts = d && Array.isArray(d.estudios) ? d.estudios : null, mzs = d && Array.isArray(d.memorizar) ? d.memorizar : null;
  if (!list && !sts && !mzs) { mkSay('Ese archivo no es una copia de tus notas.'); return; }""")
rep("""  const ns = sts ? stMerge(sts) : 0;                    /* los estudios: el más reciente de cada uno */""",
    """  const ns = sts ? stMerge(sts) : 0;                    /* los estudios: el más reciente de cada uno */
  let nz = 0;                                           /* los versículos de memoria: el que va más adelantado */
  for (const o of mzs || []) {
    const it = mzClean(o); if (!it) continue;
    const cur = mzFind(it.v, it.x, it.k);
    if (!cur) { if (mzLoad().length >= MZ_MAXN) break; mzLoad().push(it); nz++; }
    else if (it.r > cur.r || (it.r === cur.r && it.n > cur.n)) { Object.assign(cur, it); nz++; }
  }
  if (nz) { mzStore(); if ($('mzList').open) mzListRender(); }""")
rep("""  if (ns) parts.push(ns === 1 ? '1 estudio' : ns + ' estudios');""", """  if (ns) parts.push(ns === 1 ? '1 estudio' : ns + ' estudios');
  if (nz) parts.push(nz === 1 ? '1 versículo de memoria' : nz + ' versículos de memoria');""")
rep("""  $('mkSave').disabled = !all.length && !stLoad().length;""", """  $('mkSave').disabled = !all.length && !stLoad().length && !mzLoad().length;""")
rep("""  $('stLSave').disabled = !list.length && !Object.keys(mkLoad()).length;""", """  $('stLSave').disabled = !list.length && !Object.keys(mkLoad()).length && !mzLoad().length;""")

# ---------- novedades ----------
rep("""    ['Nuevo: proyectar.', ' En la hoja de un versículo, en el menú ⋮ o en un estudio, «Proyectar» lo muestra en pantalla completa, un versículo a la vez y con la letra tan grande como quepa. Avanza con las flechas, la barra espaciadora o un control de presentaciones; en el teléfono, tocando los lados.'],
    ['Palabras de Dios en rojo.', ' Lo que dicen Dios, el Ángel de Jehová y Jesús va en rojo, en las dos versiones. Si lo prefieres sin color, apágalo en «Aa».'],
    ['Tu nota y tus estudios, ahí mismo:', ' en Estudio, junto a la cita, el lápiz muestra tu nota y el ícono de estudio, en cuáles está el versículo; en Lectura, el ✎ muestra tu nota. El «+» agrega color, nota o estudio.']""",
    """    ['Nuevo: memorizar.', ' Toca un versículo y elige «Memorizar»: léelo, oculta palabras, mira solo las iniciales y dilo de memoria escribiendo la primera letra de cada palabra. «Mis versículos de memoria» te dice cuáles repasar cada día.'],
    ['Proyectar.', ' En la hoja de un versículo, en el menú ⋮ o en un estudio: un versículo a la vez, en pantalla completa y con la letra tan grande como quepa.'],
    ['Palabras de Dios en rojo.', ' Lo que dicen Dios, el Ángel de Jehová y Jesús va en rojo, en las dos versiones. Si lo prefieres sin color, apágalo en «Aa».']""")

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
