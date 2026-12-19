'use strict';
/* Con un menú abierto (⋮, la velocidad o la voz de la lectura en voz alta), tocar fuera de él solo
   lo cierra: ese toque no hace nada más (no abre un versículo, no sigue un enlace, no copia ni pone el cursor).
   Se atiende antes que todo lo demás (en la ventana, al capturar) y se ignora el resto de ese mismo toque.
   Si el dedo se desliza, la página se desplaza como siempre. */
const MENUS = [['lsMenu', () => setMenu(false)], ['ttsRates', () => setRateMenu(false)], ['ttsVoices', () => setVoiceMenu(false)]];
let menuEat = 0;                                        /* desde cuándo se ignora el toque que cerró un menú */
window.addEventListener('pointerdown', (e) => {
  menuEat = 0;
  const open = MENUS.filter(([id]) => { const m = document.getElementById(id); return m && !m.hidden; });
  if (!open.length || open.some(([id]) => document.getElementById(id).contains(e.target))) return;
  for (const [, close] of open) close();
  menuEat = performance.now();
  e.stopImmediatePropagation();
  if (e.pointerType === 'mouse') e.preventDefault();     /* con ratón: tampoco mueve el foco ni empieza a seleccionar */
}, true);
for (const t of ['touchstart', 'touchend', 'pointerup', 'mousedown', 'mouseup', 'click', 'auxclick', 'dblclick', 'contextmenu']) {
  window.addEventListener(t, (e) => {
    if (!menuEat) return;
    if (performance.now() - menuEat > 1500) { menuEat = 0; return; }
    e.stopImmediatePropagation();
    if (t !== 'touchstart' && t !== 'pointerup' && e.cancelable) e.preventDefault();   /* sin clic, sin enlace, sin teclado */
    if (t === 'click' || t === 'contextmenu') menuEat = 0;
  }, { capture: true, passive: t === 'touchstart' });
}
window.addEventListener('pointercancel', () => { menuEat = 0; }, true);   /* se deslizó: era desplazamiento */
let vtext = null, vstate = 'idle', vprom = null;
function loadVerseText() {
  if (!vprom) {
    vstate = 'loading';
    const k = mainVer();
    if (verPref === 'ambas') loadText('bes').then(() => { if (vstate === 'ready') fillOwnAll(); }, () => {});   /* la segunda versión no detiene a la primera */
    vprom = Promise.all([loadText(k, rdBooks()), wjLoad().catch(() => null)]).then(([a]) => { vtext = a; vstate = 'ready'; textReady(); }).catch(() => { vstate = 'error'; });   /* el rojo llega junto con el texto (si falla, el texto va sin él) */
  }
  return vprom;
}
/* llegó toda la Biblia: lo que solo esperaba por eso (Copiar el texto en Lectura; en Memorizar, «+» al final de un libro) */
function textReady() {
  if (!ready) return;
  if (rd.on) { syncCopy(); syncMenuItems(); }
  if ($('mzDlg').open && mz.it) mzOptsSync();
}
/* los libros del pasaje que se ve (para bajarlos primero) */
function rdBooks() {
  const a = [];
  for (const b of pas.blocks) for (const k of booksOf(b.v0, b.v1)) if (!a.includes(k)) a.push(k);
  return a;
}
/* cambiar de versión: se baja si hace falta y se redibuja la lista en el mismo lugar */
function applyVer(k, save) {
  if (save) { try { localStorage.setItem(VER_KEY, k); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ } }
  document.querySelectorAll('#lsMenu [data-ver]').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.ver === k)));
  document.querySelectorAll('#cfgVer input').forEach((i) => { i.checked = i.value === k; });
  if (k === verPref) return;
  verPref = k;
  const m = mainVer();
  hideVtip();
  const done = () => {
    if (verPref !== k || mainVer() !== m) return;
    const same = vtext === VT[m];
    vtext = VT[m]; vstate = 'ready'; vprom = Promise.resolve();
    if (!same) { vnorm = null; vflat = null; }          /* la búsqueda se hace en la versión que se ve */
    if (!ready || !(pas.text || ls.cur)) return;
    const y = window.scrollY;
    renderLista();
    window.scrollTo(0, y);
    sr.textContent = 'Texto: ' + (k === 'ambas' ? 'Reina-Valera 1909 y Biblia en Español Sencillo' : verName()) + '.';
  };
  if (k === 'ambas') loadText('bes').then(() => { if (verPref === 'ambas' && vstate === 'ready') fillOwnAll(); }, () => toast('No se pudo cargar la Biblia en Español Sencillo. Revisa la conexión.'));
  if (VT[m]) done();
  else {
    toast('Cargando la ' + VERS[m].name + '…');
    loadText(m).then(done, () => toast('No se pudo cargar la ' + VERS[m].name + '. Revisa la conexión.'));
  }
}
/* texto de la BES de un pasaje (para «Las dos» al compartir) */
function besText(v, x) {
  const e = Math.min(TOTAL - 1, v + x), parts = [];
  let used = 0;
  for (let i = v; i <= e; i++) {
    const t = VT.bes && VT.bes[i];
    if (!t) continue;
    if (parts.length && (parts.length >= 8 || used + t.length > 700)) { parts.push('[…]'); break; }
    parts.push((e > v ? '[' + rowLabel(i, i, verseChap[v]) + '] ' : '') + t);
    used += t.length;
  }
  return parts.join(' ');
}
/* etiqueta de un grupo de versículos KJV que la RV1909 trae en una sola fila (a..b, índices globales) */
function rowLabel(a, b, prevCh) {
  const ca = verseChap[a], cb = verseChap[b];
  let s = (ca !== prevCh ? chapNum[ca] + ':' : '') + verseNo(a);
  if (b > a) s += '–' + (cb !== ca ? chapNum[cb] + ':' : '') + verseNo(b);
  return s;
}
function buildVerses(v, x, maxRows = 8, maxChars = 700) {
  const e = Math.min(TOTAL - 1, v + x);
  let s = v;
  while (s > 0 && !vtext[s] && v - s < 14) s--;          /* si la RV1909 lo junta con el anterior, se parte de esa fila */
  const frag = document.createDocumentFragment();
  let prevCh = verseChap[v], used = 0, shown = 0, i = s, cut = -1;
  while (i <= e) {
    let j = i + 1;
    while (j < TOTAL && !vtext[j]) j++;
    const txt = vtext[i];
    if (!txt) { i = j; continue; }
    if (shown > 0 && (shown >= maxRows || used + txt.length > maxChars)) { cut = i; break; }
    const p = el('p', 'vs');
    p.append(el('sup', null, rowLabel(i, j - 1, prevCh)), wjNodes(mainVer(), i, [txt]));
    frag.append(p);
    prevCh = verseChap[j - 1]; used += txt.length; shown++; i = j;
  }
  if (!shown) frag.append(el('p', 'vmsg', 'La ' + verShort() + ' no tiene texto propio para este versículo.'));
  if (cut >= 0) frag.append(el('p', 'vmsg', '… y ' + plural(e - cut + 1, 'versículo más', 'versículos más') + '.'));
  return frag;
}
const vtip = el('div', 'vtip'); vtip.id = 'vtip'; vtip.setAttribute('role', 'tooltip'); vtip.hidden = true;
document.body.append(vtip);
let vFor = null, vTimer = 0, vShow = 0, vShownAt = 0;   /* vTimer: cerrar con retraso; vShow: abrir con retraso (al pasar el cursor) */
/* La ventana muestra juntos los dos extremos de la conexión para compararlos: arriba el versículo del capítulo
   (el que se analiza) y abajo el pasaje conectado. Si el lado del capítulo es un rango largo, se muestra solo su inicio. */
function fillVtip(a) {
  vtip.textContent = '';
  /* barra: ‹ anterior · posición · siguiente › (entre las citas de la misma lista) y cerrar */
  const seq = navSeq(a), k = seq ? seq.indexOf(a) : -1, bar = el('div', 'vnav');
  if (seq && seq.length > 1 && k >= 0) {
    const pb = el('button', 'vnb', '‹'), nb = el('button', 'vnb', '›');
    pb.type = nb.type = 'button'; pb.dataset.d = '-1'; nb.dataset.d = '1';
    pb.setAttribute('aria-label', 'Cita anterior'); nb.setAttribute('aria-label', 'Cita siguiente');
    pb.disabled = k === 0; nb.disabled = k === seq.length - 1;
    bar.append(pb, el('span', 'vpos', fmt(k + 1) + ' de ' + fmt(seq.length)), nb);
  }
  const xb = el('button', 'vx'); xb.innerHTML = XI_SVG; xb.type = 'button'; xb.setAttribute('aria-label', 'Cerrar');
  bar.append(xb); vtip.append(bar);
  const coin = vstate === 'ready' && tipState === 'ready' && a.dataset.k !== undefined ? el('p', 'vcoin') : null;   /* clase de la conexión, siempre a la vista */
  if (coin) vtip.append(coin);
  const me = { v: +a.dataset.v, x: +a.dataset.x, t: a.dataset.t || a.textContent, cls: 'vblk me', own: !!a.dataset.mine };
  const parts = [me];
  if (a.dataset.pv !== undefined) {
    const pv = +a.dataset.pv, px = +a.dataset.px;
    const pair = { v: pv, x: px, t: refText(pv, px), cls: 'vblk pair', own: !a.dataset.mine };
    if (a.dataset.gv !== undefined) {           /* en «Pasajes»: se compara con el versículo consultado, aunque la conexión abarque más */
      const gv = +a.dataset.gv;
      Object.assign(pair, { v: gv, x: 0, t: refText(gv, 0), note: 'La conexión abarca ' + refText(pv, px) + '.' });
    }
    if (pair.own) parts.unshift(pair); else parts.push(pair);
  }
  const ready = vstate === 'ready', blks = [];
  parts.forEach((q, i) => {
    if (i) { const sep = el('div', 'vsep', '↔'); sep.setAttribute('aria-hidden', 'true'); vtip.append(sep); }
    const d = el('div', q.cls);
    d.append(el('div', 'vt', q.t));
    if (q.note) d.append(el('p', 'vmsg vnote', q.note));
    if (ready) d.append(q.own && q.x > 0 ? buildVerses(q.v, q.x, 3, 360) : buildVerses(q.v, q.x));
    vtip.append(d); blks.push(d);
  });
  if (coin) {
    const k = KBY[+a.dataset.k] || KBY[0], nh = ready && blks.length === 2 ? markShared(blks[0], blks[1]) : 0;
    coin.append(el('b', null, k.name), document.createTextNode(' · ' + k.txt + (nh ? ' Palabras en común resaltadas.' : '')));
  }
  if (!ready) vtip.append(el('p', 'vmsg', vstate === 'error' ? 'No se pudo cargar el texto. Usa el enlace para leer el pasaje en la RVR1960.' : 'Cargando el texto…'));
  const go = el('button', 'vgo', 'Ir a ' + me.t); go.type = 'button'; go.dataset.go = me.t;   /* abre ese pasaje con sus propias referencias */
  vtip.append(go);
  const src = el('div', 'vsrc');
  const link = el('a', null, 'Leer en la RVR1960 ↗'); link.href = a.href; link.target = '_blank'; link.rel = 'noopener noreferrer';
  src.append(el('span', null, verName() + ' · dominio público'), link);
  vtip.append(src);
}
/* Con el panel a la derecha, la ventana va a su izquierda (sobre la lista) para no tapar las demás citas.
   En una sola columna va arriba de la cita, porque la lista se recorre hacia abajo; si arriba no cabe, abajo. */
function placeVtip(a) {
  const r = a.getBoundingClientRect();
  const panel = a.closest('.panel'), pr = panel ? panel.getBoundingClientRect() : null;
  const vw = document.documentElement.clientWidth, vh = window.innerHeight, GAP = 12;
  vtip.hidden = false; vtip.style.left = '0px'; vtip.style.top = '0px'; vtip.style.maxWidth = ''; vtip.style.maxHeight = '';
  const room = pr ? pr.left - GAP - 8 : 0;
  if (room >= 260) {
    vtip.style.maxWidth = Math.min(420, room) + 'px';
    const w = vtip.offsetWidth, h = vtip.offsetHeight;
    vtip.style.left = Math.max(8, pr.left - GAP - w) + 'px';
    vtip.style.top = Math.min(Math.max(8, r.top - 12), Math.max(8, vh - h - 8)) + 'px';
    return;
  }
  const w = vtip.offsetWidth; let h = vtip.offsetHeight;
  const left = Math.min(Math.max(8, r.left), Math.max(8, vw - w - 8));
  const above = r.top - 16, below = vh - r.bottom - 16;          /* espacio libre arriba y abajo de la cita */
  const up = h <= above || (h > below && above >= below);        /* arriba si cabe; si no cabe en ningún lado, donde haya más espacio */
  const space = up ? above : below;
  if (h > space) { vtip.style.maxHeight = Math.max(120, space) + 'px'; h = vtip.offsetHeight; }   /* nunca tapa su propia cita: se acorta y se desplaza por dentro */
  vtip.style.left = left + 'px'; vtip.style.top = Math.max(8, up ? r.top - 8 - h : r.bottom + 8) + 'px';
}
/* keep: al pasar a la cita anterior o siguiente, la ventana se queda donde está (los botones no se mueven bajo el dedo) */
function showVtip(a, keep) {
  clearTimeout(vTimer); clearTimeout(vShow);
  if (!a.isConnected) return;                           /* la cita ya no existe (p. ej., la lista se volvió a dibujar) */
  if (vFor && vFor !== a) vFor.removeAttribute('aria-describedby');
  vFor = a; vShownAt = performance.now(); a.setAttribute('aria-describedby', 'vtip');
  if (vstate === 'error') vprom = null;                 /* si falló la descarga, se reintenta con la siguiente interacción */
  const p = loadVerseText();
  const put = () => { fillVtip(a); if (keep) keepVtip(keep); else placeVtip(a); };
  put();
  if (vstate !== 'ready') p.then(() => { if (vFor === a && !vtip.hidden) put(); });
}
function keepVtip(keep) {
  const vw = document.documentElement.clientWidth, vh = window.innerHeight;
  vtip.hidden = false; vtip.style.maxHeight = ''; vtip.style.left = keep.left; vtip.style.top = keep.top;
  const w = vtip.offsetWidth, h = vtip.offsetHeight;
  let left = parseFloat(keep.left) || 8, top = parseFloat(keep.top) || 8;
  if (left + w > vw - 8) left = Math.max(8, vw - 8 - w);
  if (top + h > vh - 8) {                               /* más alta que el espacio de abajo: se acorta; si quedaría muy chica, sube */
    if (vh - 8 - top >= 220) vtip.style.maxHeight = (vh - 8 - top) + 'px';
    else { top = Math.max(8, vh - 8 - h); vtip.style.maxHeight = (vh - 16) + 'px'; }
  }
  vtip.style.left = left + 'px'; vtip.style.top = top + 'px';
}
/* citas visibles de la misma lista, en orden; en el panel, solo las del mismo lado (capítulo o conectadas) */
function navSeq(a) {
  const host = a && a.closest ? a.closest('#listBody') : null;
  if (!host) return null;
  const mine = !!a.dataset.mine;
  return [...host.querySelectorAll('a.cite')].filter((x) => !!x.dataset.mine === mine && !x.closest('.ls-grp.closed'));   /* sin las de versículos contraídos */
}
function navVtip(d) {
  if (!vFor || vtip.hidden) return;
  const seq = navSeq(vFor); if (!seq) return;
  const k = seq.indexOf(vFor), n = k + d;
  if (k < 0 || n < 0 || n >= seq.length) return;
  const a = seq[n], kb = document.activeElement === vFor;
  const keep = { left: vtip.style.left, top: vtip.style.top };
  a.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  showVtip(a, keep);
  if (kb) a.focus({ preventScroll: true });            /* con teclado, el foco acompaña a la ventana */
}
function hideVtip() {
  clearTimeout(vTimer);
  if (vFor) { vFor.removeAttribute('aria-describedby'); vFor = null; }
  vtip.hidden = true;
}
const scheduleHide = () => { clearTimeout(vShow); clearTimeout(vTimer); vTimer = setTimeout(hideVtip, 160); };
/* une las dos citas de una conexión; own = la del capítulo seleccionado (el versículo que se analiza) */
function pairCites(own, other) {
  own.dataset.mine = '1';
  own.dataset.pv = other.dataset.v; own.dataset.px = other.dataset.x;
  other.dataset.pv = own.dataset.v; other.dataset.px = own.dataset.x;
}
function citeLink(c, v, x) {
  const a = el('a', 'cite', refText(v, x));
  a.href = bgUrl(c, v, x); a.target = '_blank'; a.rel = 'noopener noreferrer';
  a.dataset.v = String(v); a.dataset.x = String(x || 0); a.dataset.t = a.textContent;
  return a;
}
/* Ratón: pasar el cursor abre la ventana y el clic abre el enlace. Pantalla táctil: tocar una cita solo abre o cierra
   la ventana, y el enlace al sitio externo va dentro de ella. Se decide en cada gesto según lo que lo produjo, no por el
   tipo de aparato: hay celulares que dicen tener «mouse» (p. ej. los que traen lápiz) y computadoras con pantalla táctil. */
const PE = 'PointerEvent' in window;
let lastTouch = -1e9;                                    /* hora del último contacto con la pantalla */
const byMouse = (e) => (e.pointerType ? e.pointerType === 'mouse' : performance.now() - lastTouch > 1000);
const byTouch = (e) => (e.pointerType ? e.pointerType !== 'mouse' : performance.now() - lastTouch < 1000);
const citeAt = (t) => { const a = t && t.closest ? t.closest('a.cite') : null; return a && a.closest('#listBody') ? a : null; };
const toggleVtip = (a) => { if (vFor === a && !vtip.hidden) hideVtip(); else showVtip(a); };
function wireCiteList(list) {
  list.addEventListener(PE ? 'pointerover' : 'mouseover', (e) => {
    if (!byMouse(e)) return;
    const a = e.target.closest && e.target.closest('a.cite'); if (!a) return;
    clearTimeout(vTimer); clearTimeout(vShow); vShow = setTimeout(() => showVtip(a), vFor ? 0 : 140);
  });
  list.addEventListener(PE ? 'pointerout' : 'mouseout', (e) => {
    if (!byMouse(e)) return;
    const a = e.target.closest && e.target.closest('a.cite'); if (!a) return;
    if (e.relatedTarget && (vtip.contains(e.relatedTarget) || a.contains(e.relatedTarget))) return;
    scheduleHide();
  });
  /* solo el foco de teclado abre la ventana: al hacer clic el navegador también da foco al enlace y duplicaría el gesto */
  const kbFocus = (a) => { try { return a.matches(':focus-visible'); } catch (_) { return true; } };
  list.addEventListener('focusin', (e) => { const a = e.target.closest && e.target.closest('a.cite'); if (a && kbFocus(a)) { if (vFor === a && !vtip.hidden) clearTimeout(vTimer); else showVtip(a); } });
  list.addEventListener('focusout', (e) => { if (e.target.closest && e.target.closest('a.cite')) scheduleHide(); });
}
/* Toques y pulsación larga.
   - Tocar una ficha (vista compacta) abre o cierra su ventana. Tocar una referencia con texto, o un versículo, lleva a ese
     pasaje: son enlaces y eso lo hace el clic normal.
   - Mantener pulsado medio segundo copia el pasaje con su texto. Se copia al soltar, porque los navegadores solo dejan
     escribir en el portapapeles durante un gesto (soltar el dedo cuenta como gesto; el temporizador no). */
let press = null, suppressUntil = 0, suppressEl = null;
const pressAt = (t) => { const a = t && t.closest ? t.closest('a.lv-go, a.ls-go, a.cite') : null; return a && a.closest('#listBody') ? a : null; };
const isChip = (a) => a.classList.contains('cite');
function pressCancel() { if (press) { clearTimeout(press.timer); press.a.classList.remove('pressed'); press = null; } }
function pressTake() { const p = press; if (p) { clearTimeout(p.timer); p.a.classList.remove('pressed'); press = null; } return p; }
function pressStart(a, x, y, id, touch) {
  pressCancel();
  const p = { a, x, y, id, touch, long: false, timer: 0 };
  p.timer = setTimeout(() => {
    if (press !== p) return;
    p.long = true; a.classList.add('pressed');
    try { if (navigator.vibrate) navigator.vibrate(12); } catch (_) { /* sin vibración */ }
  }, PRESS_MS);
  press = p;
}
function wireTouch() {
  let seq = 0, doneSeq = -1;
  const passive = { capture: true, passive: true };
  document.addEventListener('touchstart', (e) => {
    lastTouch = performance.now(); seq++;
    const a = e.touches.length === 1 ? pressAt(e.target) : null;
    if (!a) { pressCancel(); return; }
    const p = e.touches[0]; pressStart(a, p.clientX, p.clientY, p.identifier, true);
  }, passive);
  document.addEventListener('touchmove', (e) => {          /* si el dedo se mueve, es desplazamiento y no un toque */
    if (!press || !press.touch) return;
    for (const p of e.changedTouches) if (p.identifier === press.id && Math.hypot(p.clientX - press.x, p.clientY - press.y) > 10) { pressCancel(); return; }
  }, passive);
  document.addEventListener('touchcancel', () => { if (press && press.touch) pressCancel(); }, passive);
  document.addEventListener('touchend', (e) => {
    lastTouch = performance.now();
    if (!press || !press.touch) return;
    if (e.touches.length) { pressCancel(); return; }
    const t = pressTake();
    if (t.long) {
      if (e.cancelable) e.preventDefault();                 /* sin clic: no navega ni abre la ventana */
      doneSeq = seq; suppressUntil = performance.now() + 800; suppressEl = t.a;
      copyPassage(t.a);
      return;
    }
    if (isChip(t.a) && e.cancelable) { e.preventDefault(); doneSeq = seq; citeSheet(t.a); }   /* sin clic: no se abre el enlace externo */
  }, { capture: true, passive: false });
  /* mantener pulsado: en lugar del menú del enlace o de seleccionar texto, se copia al soltar */
  document.addEventListener('contextmenu', (e) => {
    const a = pressAt(e.target);
    if (!a || !byTouch(e)) return;                        /* clic derecho con ratón: menú normal */
    e.preventDefault();
    if (press && press.a === a && !press.long) { press.long = true; a.classList.add('pressed'); }
  }, true);
  /* ratón: mantener presionado el botón sobre una referencia con texto o un versículo también copia */
  document.addEventListener('pointerdown', (e) => {
    if (e.pointerType !== 'mouse' || e.button !== 0) return;
    const a = pressAt(e.target);
    if (!a || isChip(a)) return;
    pressStart(a, e.clientX, e.clientY, e.pointerId, false);
  }, true);
  document.addEventListener('pointermove', (e) => { if (press && !press.touch && Math.hypot(e.clientX - press.x, e.clientY - press.y) > 6) pressCancel(); }, true);
  document.addEventListener('pointerup', (e) => {
    if (!press || press.touch || e.pointerType !== 'mouse') return;
    const t = pressTake();
    if (t.long) { suppressUntil = performance.now() + 800; suppressEl = t.a; copyPassage(t.a); }
  }, true);
  document.addEventListener('pointercancel', () => { if (press && !press.touch) pressCancel(); }, true);
  document.addEventListener('dragstart', () => { if (press && !press.touch) pressCancel(); }, true);
  /* respaldo: el clic que llega después de una pulsación larga no navega; un clic producido por un toque en una ficha tampoco abre el enlace */
  window.addEventListener('click', (e) => {
    if (performance.now() < suppressUntil && pressAt(e.target) === suppressEl) { suppressUntil = 0; e.preventDefault(); e.stopImmediatePropagation(); return; }
    const a = citeAt(e.target);
    if (!a || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;   /* con Ctrl o Cmd: el sitio externo, en otra pestaña */
    e.preventDefault(); e.stopImmediatePropagation();
    if (doneSeq === seq) { doneSeq = -1; if (performance.now() - lastTouch < 1000) return; }   /* ese toque ya se atendió al levantar el dedo */
    citeSheet(a);
  }, true);
}
/* Palabras en común entre los dos textos de la ventana: misma normalización que el cálculo de las clases
   (minúsculas, sin acentos, sin la «s» final en palabras de más de 4 letras y solo las primeras 5 letras); no se resaltan las 54 raíces más frecuentes. */
const OVW = /[\p{L}\p{N}]+/gu;
const COMMON = new Set('a al asi casa como con de del delan dijo dios el ello en enton es esta ha habia he hijo hombr israe jehov la las le lo los mano mas me mi no para por porqu puebl que rey se sera si sobre su sus te tierr toda todo tu un y yo'.split(' '));
const NOHL = new Set([...COMMON, ...'fue tambi vosot cual pues esto aqui ni cuand entre os hasta aquel tus contr vuest ella este ti estab una les son e nuest mis ahora era eran quien fuero uno otro nosot oh despu desde o alli cada cuale aun estan tanto has algun sino ante donde han sea nos mucho tiene hay otra seran sin luego mismo segun soy cuant ningu ser tenia siemp junto hubie sido habei asimi hoy fuera senor dicie dice dicho dijer esa ese esos esas pero usted eso'.split(' ')]);   /* no se resaltan (solo afecta lo que se ve) */
const normW = (w) => w.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
const stemW = (w) => { if (w.length > 4 && w.charCodeAt(w.length - 1) === 115) w = w.slice(0, -1); return w.length > 5 ? w.slice(0, 5) : w; };
const vsTexts = (d) => Array.from(d.querySelectorAll('p.vs'), (p) => p.lastChild).filter((t) => t && t.nodeType === 3);
function stemsIn(d) { const out = new Set(); for (const t of vsTexts(d)) for (const m of t.nodeValue.matchAll(OVW)) { const k = stemW(normW(m[0])); if (!NOHL.has(k)) out.add(k); } return out; }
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
function wireCites() {
  wireCiteList($('listBody')); wireTouch();
  vtip.addEventListener(PE ? 'pointerenter' : 'mouseenter', (e) => { if (byMouse(e)) clearTimeout(vTimer); });
  vtip.addEventListener(PE ? 'pointerleave' : 'mouseleave', (e) => { if (byMouse(e)) scheduleHide(); });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') { clearTimeout(vShow); if (vFor) hideVtip(); return; }
    if ((e.key === 'ArrowRight' || e.key === 'ArrowLeft') && vFor && !vtip.hidden && !e.defaultPrevented && !e.altKey && !e.ctrlKey && !e.metaKey && !e.shiftKey) {
      if (e.target && e.target.closest && e.target.closest('input, select, textarea, [contenteditable]')) return;
      e.preventDefault(); navVtip(e.key === 'ArrowRight' ? 1 : -1);
    }
  });
  /* botones de la ventana; stopPropagation: el contenido se rehace y el clic ya no estaría «dentro» */
  vtip.addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('button'); if (!b) return;
    e.stopPropagation();
    if (b.classList.contains('vx')) hideVtip(); else if (b.classList.contains('vgo')) { const t = b.dataset.go; hideVtip(); goTo(t); } else if (b.dataset.d) navVtip(+b.dataset.d);
  });
  document.addEventListener('click', (e) => { if (vFor && !(e.target.closest && e.target.closest('a.cite')) && !vtip.contains(e.target)) hideVtip(); });
  window.addEventListener('scroll', (e) => { if (vFor && performance.now() - vShownAt > 300 && !(e.target instanceof Node && vtip.contains(e.target))) hideVtip(); }, true);
  window.addEventListener('resize', hideVtip);
  window.addEventListener('resize', () => requestAnimationFrame(rdFltFit));
}

