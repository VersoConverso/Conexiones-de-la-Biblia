'use strict';
/* ---------- tokens de color (desde el CSS) ---------- */
let tokens = null;
function readTokens() {
  const cs = getComputedStyle(document.documentElement);
  const g = (n) => cs.getPropertyValue(n).trim();
  tokens = { dark: g('--dark') === '1' };
  tokens.ramp = tokens.dark ? RAMP.slice().reverse() : RAMP.slice();
}
const cssColorFor = (type, maxVotes) => state.mode === 'tipo' ? 'var(--series-' + (type + 1) + ')' : tokens.ramp[binOf(maxVotes)];

/* ---------- textos y leyenda ---------- */
let viewCounts = [0, 0, 0];                              /* referencias de la consulta actual por tipo (con los votos mínimos; los tipos ocultos también cuentan) */
function renderPlotHead() {        /* número de votos mínimos junto al control */
  const v = minVotes();
  $('votesOut').textContent = v;
  $('votes').setAttribute('aria-valuetext', v === 1 ? '1 voto o más' : v + ' votos o más');
}
function updateLegendCounts() {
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
  box.append(el('span', 'lg-t', 'Relación'));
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
  const q = el('button', 'linkbtn', '¿Qué significa?'); q.type = 'button'; q.addEventListener('click', openSources);
  box.append(q);
  if (hadFocus != null) { const nb = box.querySelector('.chip[data-k="' + hadFocus + '"]'); if (nb) nb.focus(); }
}
function renderLegend() { renderKinds(); }   /* «Testamentos» se cambió por el filtro «Libros» */

/* ---------- texto de las citas: Reina-Valera 1909 o Biblia en Español Sencillo (las dos de dominio público) ----------
   Las dos tienen una línea por versículo con la numeración de la King James. vtext es el texto que se ve: el de la versión
   elegida en la configuración (la BES, si no se ha elegido); con «Las dos», la RV1909, y bajo el versículo que se estudia también la BES. Cada versión se baja una vez. */
const VERS = { rv: { dir: 'data/rv1909/', name: 'Reina-Valera 1909', short: 'RV1909' }, bes: { dir: 'data/bes/', name: 'Biblia en Español Sencillo', short: 'BES' } };
const VER_KEY = 'conexiones-biblia-traduccion';
function savedVer() {                                 /* si todavía no se ha elegido una versión, la BES */
  try { const v = localStorage.getItem(VER_KEY); return v === 'rv' || v === 'ambas' ? v : 'bes'; } catch (_) { return 'bes'; }
}
let verPref = savedVer();
const mainVer = () => (verPref === 'bes' ? 'bes' : 'rv');
const verShort = () => VERS[mainVer()].short, verName = () => VERS[mainVer()].name;
/* Cada versión se baja por libros (data/bes/01.txt … 66.txt): primero lo que se va a leer y después, en segundo plano y
   de cuatro en cuatro, los demás. VB: lo que ya llegó (cada versículo en su lugar); VT, cuando ya llegaron todos. Leer un
   pasaje, memorizarlo o ver la hoja de un versículo solo esperan a sus libros; buscar y lo demás, al texto completo. */
const VT = { rv: null, bes: null }, VP = { rv: null, bes: null }, VB = { rv: null, bes: null }, BK = { rv: null, bes: null }, BP = { rv: [], bes: [] };
const bookOfV = (v) => chapBook[verseChap[Math.max(0, Math.min(TOTAL - 1, v))]];
/* los libros de los versículos v0…v1 y, si el pasaje termina un libro, también el siguiente (para saber dónde termina el
   último renglón: la RV1909 a veces junta dos versículos en uno; ningún libro empieza con uno vacío) */
function booksOf(v0, v1) { const a = []; for (let b = bookOfV(v0); b <= bookOfV(v1 + 1); b++) a.push(b); return a; }
const hasBooks = (k, bs) => !!VT[k] || (!!BK[k] && bs.every((b) => BK[k][b] === 1));
const txOf = (k) => VT[k] || VB[k];
function loadBook(k, b, hi) {
  if (!BP[k][b]) {
    if (!VB[k]) { VB[k] = new Array(TOTAL); BK[k] = new Uint8Array(NB); }
    BP[k][b] = fetch(VERS[k].dir + String(b + 1).padStart(2, '0') + '.txt', hi ? RF_HI : RF_LO)
      .then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.text(); })
      .then((t) => {
        const a = t.split('\n'), v0 = chapStart[bookFirst[b]], n = chapStart[bookFirst[b + 1]] - v0;
        if (a.length !== n) throw new Error('texto incompleto');
        const T = VB[k]; for (let i = 0; i < n; i++) T[v0 + i] = a[i];
        BK[k][b] = 1;
      }, (e) => { BP[k][b] = null; throw e; });
  }
  return BP[k][b];
}
const loadBooks = (k, bs, hi) => Promise.all(bs.map((b) => loadBook(k, b, hi)));
function loadText(k, first) {                           /* toda la versión; first: los libros que van primero */
  if (!VP[k]) {
    VP[k] = new Promise((ok, ko) => {
      const order = [...new Set([...(first || []), ...BOOKS.map((_, b) => b)])];
      let i = 0, busy = 0, bad = false;
      const next = () => {
        if (bad) return;
        if (i >= order.length) { if (!busy) { VT[k] = VB[k]; ok(VT[k]); } return; }
        const b = order[i++]; busy++;
        loadBook(k, b, false).then(() => { busy--; next(); }, (e) => { busy--; if (!bad) { bad = true; VP[k] = null; ko(e); } });
      };
      for (let j = 0; j < 4; j++) next();
    });
  }
  return VP[k];
}
/* Palabras de Dios, del Ángel de Jehová y de Jesús en rojo. data/rojo.txt: un renglón por versión («rv:…», «bes:…»);
   cada entrada, separada por «;», es el salto desde el versículo anterior (base 36) y, si no es el versículo entero,
   «:inicio-fin,…» (posiciones de letras en base 36, fin exclusivo). Lo armó un programa con Glyssen (SIL y Faith Comes
   By Hearing, MIT) y MACULA Quotation and Speaker Data (Clear Bible, CC BY 4.0): en los diálogos es aproximado.
   El rojo se pinta siempre (si llegaron los datos) y se apaga con una clase en <html>: así el cambio es inmediato. */
const WJ_KEY = 'conexiones-biblia-letra-roja';
const WJ = { rv: null, bes: null };
let wjP = null, wjSettled = false, wjOn = (() => { try { return localStorage.getItem(WJ_KEY) !== '0'; } catch (_) { return true; } })();
function wjLoad() {
  if (!wjP) {
    wjP = fetch('data/rojo.txt')
      .then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.text(); })
      .then((t) => {
        for (const line of t.split('\n')) {
          const c = line.indexOf(':'), k = line.slice(0, c);
          if (c < 0 || !(k in WJ)) continue;
          const m = new Map(); let v = 0;
          for (const e of line.slice(c + 1).split(';')) {
            if (!e) continue;
            const j = e.indexOf(':');
            v += parseInt(j < 0 ? e : e.slice(0, j), 36);
            m.set(v, j < 0 ? 1 : e.slice(j + 1).split(',').map((x) => x.split('-').map((y) => parseInt(y, 36))));
          }
          WJ[k] = m;
        }
      }, (e) => { wjP = null; throw e; });
    wjP.then(() => { wjSettled = true; }, () => { wjSettled = true; });   /* llegó (o no): lo que espera al texto ya no lo espera */
  }
  return wjP;
}
/* el texto del versículo v (versión k) en nodos, con lo que dice Dios en <span class="wj">. nodes: el texto tal cual o
   ya con sus marcas (<mark>), desde la letra off del versículo */
function wjNodes(k, v, nodes, off = 0) {
  const f = document.createDocumentFragment();
  f.append(...nodes);
  const m = WJ[k], sp = m && m.get(v);
  if (!sp) return f;
  const tw = document.createTreeWalker(f, NodeFilter.SHOW_TEXT), ns = [];
  for (let n = tw.nextNode(); n; n = tw.nextNode()) ns.push(n);
  let pos = off;
  for (const n of ns) {
    const s = n.nodeValue, a0 = pos, b0 = pos + s.length;
    pos = b0;
    const cuts = sp === 1 ? [[a0, b0]] : sp.map(([a, b]) => [Math.max(a, a0), Math.min(b, b0)]).filter(([a, b]) => b > a);
    if (!cuts.length) continue;
    const g = document.createDocumentFragment(); let last = a0;
    for (const [a, b] of cuts) {
      if (a > last) g.append(s.slice(last - a0, a - a0));
      g.append(el('span', 'wj', s.slice(a - a0, b - a0)));
      last = b;
    }
    if (last < b0) g.append(s.slice(last - a0));
    n.replaceWith(g);
  }
  return f;
}
function applyWj(on, save) {
  wjOn = on;
  document.documentElement.classList.toggle('wj-off', !on);
  if (save) { try { localStorage.setItem(WJ_KEY, on ? '1' : '0'); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ } }
  const c = document.getElementById('cfgWj'); if (c) c.checked = on;
}
applyWj(wjOn, false);
const ICO_KEYS = { nt: 'conexiones-biblia-ico-nota', st: 'conexiones-biblia-ico-estudio' };
function icoOn(k) { try { return localStorage.getItem(ICO_KEYS[k]) !== '0'; } catch (_) { return true; } }
function applyIco(k, on, save) {                        /* mostrar u ocultar el ícono de la nota (nt) o del estudio (st), en Lectura y Estudio */
  document.documentElement.classList.toggle('ico-' + k + '-off', !on);
  if (save) { try { localStorage.setItem(ICO_KEYS[k], on ? '1' : '0'); } catch (_) { /* sin memoria */ } }
  const c = document.getElementById(k === 'nt' ? 'cfgIcoNt' : 'cfgIcoSt'); if (c) c.checked = on;
  if (save && typeof rd !== 'undefined' && !rd.on && $('listBody')) { for (const p of $('listBody').querySelectorAll('.lv-pin')) delete p.dataset.k; checkSticky($('listBody')); }   /* la copia fija recortada se vuelve a medir */
}
applyIco('nt', icoOn('nt'), false); applyIco('st', icoOn('st'), false);
const NL_KEY = 'conexiones-biblia-versiculo-renglon';
function nlOn() { try { return localStorage.getItem(NL_KEY) === '1'; } catch (_) { return false; } }
function applyNl(on, save) {                            /* Lectura: cada versículo en su renglón (sí/no); por omisión, como estaba */
  document.documentElement.classList.toggle('rd-nl', on);
  if (save) { try { localStorage.setItem(NL_KEY, on ? '1' : '0'); } catch (_) { /* sin memoria */ } }
  const c = document.getElementById('cfgRdNl'); if (c) c.checked = on;
}
applyNl(nlOn(), false);
