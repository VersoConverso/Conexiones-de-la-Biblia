'use strict';
/* ---------- la barra de arriba (en Lectura y en Estudio), la voz arriba y el espacio del final ----------
   La barra aparece al bajar, cuando ya no se ve el título: dice el versículo que está arriba (en Estudio, el que se estudia),
   y su bocina lee desde ahí. Lo que va leyendo la voz queda arriba, justo debajo de la barra; si no es el primer versículo
   de su pasaje y el pasaje cabe completo desde su principio, queda arriba el principio del pasaje. Al final hay espacio para
   que el último versículo también pueda subir hasta arriba. */
const RUNH = 50;                                         /* alto de la barra de arriba */
/* los nombres de los libros, más cortos: «1 Tesalonicenses» → «1 Tes» → «1 Ts» */
const BOOK_MED = ['Gén', 'Éxodo', 'Lev', 'Núm', 'Deut', 'Josué', 'Jueces', 'Rut', '1 Sam', '2 Sam', '1 Reyes', '2 Reyes', '1 Crón', '2 Crón',
  'Esdras', 'Neh', 'Ester', 'Job', 'Salmos', 'Prov', 'Ecl', 'Cant', 'Isaías', 'Jer', 'Lam', 'Ezeq', 'Daniel', 'Oseas', 'Joel', 'Amós', 'Abdías',
  'Jonás', 'Miq', 'Nahúm', 'Hab', 'Sof', 'Hageo', 'Zac', 'Mal', 'Mateo', 'Marcos', 'Lucas', 'Juan', 'Hechos', 'Rom', '1 Cor', '2 Cor', 'Gál',
  'Efesios', 'Filip', 'Col', '1 Tes', '2 Tes', '1 Tim', '2 Tim', 'Tito', 'Filem', 'Heb', 'Sant', '1 Pedro', '2 Pedro', '1 Juan', '2 Juan',
  '3 Juan', 'Judas', 'Apoc'];
function nameVariants(b, full) {                         /* de lo más largo a lo más corto, sin repetir */
  const nm = BOOKS[b][0];
  if (!full.startsWith(nm)) return [full];
  const rest = full.slice(nm.length), out = [full, BOOK_MED[b] + rest, BOOKS[b][1] + rest];
  return out.filter((t, i) => out.indexOf(t) === i);
}
const refVariants = (v, x) => nameVariants(chapBook[verseChap[v]], refText(v, x));
const chapVariants = (c) => nameVariants(chapBook[c], chapterName(c));
function fitLabel(box, span, vs) {                       /* el texto más largo que cabe en un renglón */
  for (const t of vs) { span.textContent = t; if (box.scrollWidth <= box.clientWidth + 0.5) return t; }
  return vs[vs.length - 1];
}
function rdFitNav() {
  for (const b of $('listBody').querySelectorAll('.rd-nav-b .btn')) if (b._v) fitLabel(b, b.querySelector('.rd-nl'), b._v);
}
/* lo que está arriba, debajo de la barra: el versículo (Lectura), o el versículo que se estudia o la fila (Estudio) */
/* en Estudio, dónde termina lo que se ve de un versículo: su texto (o lo que tiene abierto debajo: sus palabras originales,
   su nota, sus estudios o sus conexiones), sin el margen de abajo. Así la barra cambia en cuanto el texto queda debajo de ella */
function lsEnd(g) {
  if (!g.classList.contains('ls-grp')) return g.getBoundingClientRect().bottom;
  let end = -1e9;
  for (const c of g.children) {
    if (c.classList.contains('lv-pin') || !c.offsetHeight) continue;
    let e = c;
    if (c.classList.contains('lv-head')) e = c.querySelector(':scope > .lv-vt2') || c.querySelector(':scope > .lv-vt') || c;
    else if (c.classList.contains('ls-box')) e = c.lastElementChild || c;
    end = Math.max(end, e.getBoundingClientRect().bottom);
  }
  return end > -1e9 ? end : g.getBoundingClientRect().bottom;
}
function rdRunCur() {
  const body = $('listBody'), y = RUNH;
  const list = rd.on ? [...body.querySelectorAll('.rd-v[data-ver="' + (rdTwo() ? 'rv' : mainVer()) + '"]')] : [...body.querySelectorAll('.ls-grp[data-v], .sr-row')];
  if (!list.length) return null;
  let lo = 0, hi = list.length - 1, ans = list.length - 1;
  while (lo <= hi) {                                     /* el primero que todavía se ve debajo de la barra */
    const mid = (lo + hi) >> 1, e = list[mid], rs = rd.on ? e.getClientRects() : null, lr = rs && rs[rs.length - 1];
    const bottom = rd.on ? (lr ? lr.top + lr.height / 2 : -1e9) : lsEnd(e) - 4;   /* en Lectura, la mitad de su último renglón; en Estudio, el final de su texto */
    if (bottom > y) { ans = mid; hi = mid - 1; } else lo = mid + 1;
  }
  let cur = list[ans];
  if (rd.on) {                                           /* si del versículo de arriba solo queda el final del renglón, el que sigue */
    const rs = cur.getClientRects(), last = rs[rs.length - 1], prev = rs[rs.length - 2], nx = list[ans + 1];
    if (nx && prev && prev.top + prev.height / 2 < y) {   /* solo se ve su último renglón, y el que sigue empieza en ese renglón */
      const nr = nx.getClientRects()[0];
      if (nr && Math.abs(nr.top - last.top) < 4) cur = nx;
    }
  }
  return cur;
}
function rdHeadSeen() {
  const h = document.querySelector('#resCard .ls-head');
  if (!h || !h.offsetParent) { rd.headSeen = true; return; }
  /* se ven el título y sus botones. La barra aparece en cuanto esos botones empiezan a salir por arriba (con un título de
     dos renglones salen bastante antes que el título): así siempre hay controles a la vista */
  const t = h.querySelector('.ls-tools');
  rd.headSeen = h.getBoundingClientRect().bottom > RUNH && !(t && t.offsetParent && t.getBoundingClientRect().top < -1);
}
function elTop(e) {                                      /* arriba del renglón donde empieza (con su interlineado), o del número grande */
  const rs = e.getClientRects();
  if (!rs.length) return e.getBoundingClientRect().top + window.scrollY;
  const lh = parseFloat(getComputedStyle(e).lineHeight) || rs[0].height;
  let t = rs[0].top - Math.max(0, (lh - rs[0].height) / 2);
  const cn = e.querySelector && e.querySelector(':scope > .rd-cn'); if (cn) t = Math.min(t, cn.getBoundingClientRect().top);
  return t + window.scrollY;
}
function elBottom(e) { const rs = e.getClientRects(); return (rs.length ? rs[rs.length - 1].bottom : e.getBoundingClientRect().bottom) + window.scrollY; }
const grpTop = (g) => g.getBoundingClientRect().top + window.scrollY + (parseFloat(getComputedStyle(g).paddingTop) || 0);
/* a dónde va la pantalla para que lo que se lee quede arriba */
function ttsTarget(hl, tail) {
  const room = window.innerHeight - ($('tts').offsetHeight || 0) - RUNH - 12;
  if (rd.on) {
    const top = elTop(hl), col = hl.closest('.rd-col');
    if (col && !tail) { const st = col.getBoundingClientRect().top + window.scrollY; if (st < top - 2 && elBottom(hl) - st <= room) return st - RUNH - 2; }
    return top - RUNH;                                   /* su renglón, justo debajo de la barra: sin pedazos del renglón de antes */
  }
  const g = hl.closest('.ls-grp');
  if (!g) return hl.getBoundingClientRect().top + window.scrollY - RUNH - 6;
  const hd = g.querySelector(':scope > .lv-head'), gt = grpTop(g);
  if (hd && (hl === hd || hd.contains(hl))) return gt - RUNH;          /* el versículo que se estudia: su encabezado, debajo de la barra */
  const top = hl.getBoundingClientRect().top + window.scrollY, bottom = top + hl.offsetHeight;
  if (!tail && gt < top - 2 && bottom - gt <= room) return gt - RUNH;   /* cabe desde el versículo que se estudia */
  return top - RUNH - lvCover(g) - 4;
}
/* el espacio del final: lo justo para que lo último pueda quedar arriba */
function tailSync() {
  const w = document.querySelector('.wrap'), cur = rd.tail || 0;
  if (window.innerWidth !== rd.vw) { rd.vw = window.innerWidth; rd.vh = 0; }
  rd.vh = Math.max(rd.vh || 0, window.innerHeight);     /* el alto mayor: la barra del navegador aparece y desaparece */
  let need = 0;
  if (!$('resCard').hidden) {
    const items = ttsItems(), last = items[items.length - 1];
    if (last) need = Math.max(0, Math.ceil(ttsTarget(ttsMark(last), true) + rd.vh - (document.documentElement.scrollHeight - cur)));
  }
  if (Math.abs(need - cur) > 1) { rd.tail = need; w.style.setProperty('--tail', need + 'px'); }
}
function rdLayoutQ() {                                   /* tras cualquier cambio de tamaño, una vez por cuadro */
  if (rd.layQ) return;
  rd.layQ = true;
  requestAnimationFrame(() => {
    rd.layQ = false;
    mkPaintAll();
    if (!rd.on && ls.cur && ls.cur.view === 'txt') checkSticky($('listBody'));   /* cambió el alto: otra versión, otro tamaño, girar el teléfono */
    tailSync(); rdHeadSeen(); rdRunSync(); rdFitNav(); pinSync();
  });
}
/* ---------- Lectura: deslizar a un lado, otro capítulo ----------
   Un solo deslizamiento: cuenta solo si es claramente de lado (al menos el doble de lo que baja o sube) y largo (al menos
   80 px o un 22 % del ancho). Desde las orillas no (es el gesto de «atrás» del teléfono). El texto sigue un poco al dedo. */
const SW = { s: null };
function rdNavScroll() {                               /* Estudio de un versículo: al versículo, con la fila del buscador a la vista; si no, al principio */
  const hs = rd.on ? [] : $('listBody').querySelectorAll('.ls-grp[data-v] > .lv-head');
  if (hs.length === 1) modeSeek(+hs[0].parentElement.dataset.v, false); else scrollToResults();
}
/* Estudio de un solo versículo: sus botones (idioma, «+», estudios, nota, contador) suben a la fila del buscador; los de abajo quedan ocultos y se pulsan desde aquí */
function rdFltFit() {                                  /* el embudo, dentro del buscador solo si la cita se ve igual de completa */
  const run = $('rdRun'), t = $('rdRunT'); if (!run || !t) return;
  const can = !run.hidden && document.body.classList.contains('ord-on') && !rd.on;
  const was = run.classList.contains('flt-in');
  const refit = () => { rd.runKey = null; rdRunLabel(); };
  if (was) { run.classList.remove('flt-in'); refit(); }
  if (!can) { if (was) run.style.removeProperty('--fltl'); return; }
  const full = t.textContent;                         /* la cita como se ve con el embudo afuera */
  run.classList.add('flt-in'); refit();
  const q = $('rdRunQ').getBoundingClientRect(), r = run.getBoundingClientRect();
  if (t.textContent !== full || t.scrollWidth > t.clientWidth + 0.5 || q.width < 60) { run.classList.remove('flt-in'); refit(); return; }
  run.style.setProperty('--fltl', Math.round(q.right - r.left - 10 - 20 - 36 - 2) + 'px');
}
function rdMirSync() {
  const box = $('rdMir'); if (!box) return;
  const hs = rd.on ? [] : [...$('listBody').querySelectorAll('.ls-grp[data-v] > .lv-head')];
  const one = hs.length === 1, multi = hs.length > 1;
  document.body.classList.toggle('st-one', one);                        /* un solo versículo en Estudio: su cita ya está arriba, no se repite */
  document.body.classList.toggle('st-multi', multi);
  document.body.classList.toggle('st-all', multi && stView === 'all');                    /* un capítulo: sin renglón por versículo, los botones del que va arriba suben a la barra */
  const cur = one || multi ? rdRunCur() : null, g = cur && cur.matches && cur.matches('.ls-grp[data-v]') ? cur : (one ? hs[0].parentElement : null);
  if (stAct >= 0 && hs.length && !hs.some((h) => +h.parentElement.dataset.v === stAct)) { stAct = -1; rd.runKey = null; }   /* otro pasaje: ya no hay activo */
  const h1 = g && !one && (!multi || stView === 'all') ? g.querySelector(':scope > .lv-head .lv-h1') : null;   /* con pestañas (un versículo o un capítulo) no hay botones en la barra; con todo a la vista, los del versículo de arriba */
  stViewItemSync();
  const on = !!h1 && !$('rdRun').hidden;                                /* con el buscador fijo a la vista; si no, quedan sus botones en su renglón */
  document.body.classList.toggle('st-mir', on);
  if (!on) { box.textContent = ''; box.dataset.k = ''; rdFltFit(); return; }
  const parts = [['og', '.og-btn'], ['mk', '.lv-mk'], ['tog', '.ls-tog']].map(([c, q]) => [c, h1.querySelector(q)]).filter(([, r]) => r && !r.hidden);
  const k = g.dataset.v + '#' + parts.map(([c, r]) => [c, r.getAttribute('aria-expanded'), r.textContent, r.getAttribute('aria-label')].join('~')).join('|');
  if (box.dataset.k === k) { rdFltFit(); return; }
  const fc = box.contains(document.activeElement) ? document.activeElement.dataset.c : '';
  box.dataset.k = k; box.textContent = '';
  for (const [c, r] of parts) {
    const b = el('button', 'rdm rdm-' + c + (c === 'tog' ? ' ls-vc' : '')); b.type = 'button'; b.dataset.c = c; b.innerHTML = r.innerHTML; b._real = r;
    if (c === 'tog') b.hold = () => tgMenuOpen(b);
    for (const a of ['aria-label', 'title', 'aria-expanded', 'aria-controls']) if (r.hasAttribute(a)) b.setAttribute(a, r.getAttribute(a));
    box.append(b);
    if (fc === c) b.focus({ preventScroll: true });
  }
  rd.runKey = null; rdRunLabel();                      /* el cuadro quedó más angosto: «Mateo 16:1» o, si no cabe, «Mt 16:1» */
  rdFltFit();
}
function wireMir() {
  const box = $('rdMir'); let t = 0;
  box.addEventListener('click', (e) => { const b = e.target.closest('.rdm'); if (b && b._real && b._real.isConnected) b._real.click(); });
  new MutationObserver(() => { cancelAnimationFrame(t); t = requestAnimationFrame(rdMirSync); })
    .observe($('listBody'), { childList: true, subtree: true, attributes: true, attributeFilter: ['aria-expanded', 'hidden'] });
  new MutationObserver(() => rdMirSync()).observe($('rdRun'), { attributes: true, attributeFilter: ['hidden'] });
}
function rdSwipeGo(d) {                                 /* d: 1, el siguiente; -1, el anterior */
  const b = $(d > 0 ? 'next' : 'prev'); if ($('chNav').hidden || b.disabled) return false;
  $(d > 0 ? 'rdNext' : 'rdPrev').click();
  const body = $('listBody');
  if (body.animate && !matchMedia('(prefers-reduced-motion: reduce)').matches)
    requestAnimationFrame(() => body.animate([{ transform: 'translateX(' + (d > 0 ? 36 : -36) + 'px)', opacity: 0.2 }, { transform: 'none', opacity: 1 }], { duration: 220, easing: 'ease-out' }));
  return true;
}
function wireSwipe() {
  const body = $('listBody');
  if (window.visualViewport) visualViewport.addEventListener('resize', () => document.body.classList.toggle('zoomed', visualViewport.scale > 1.01));
  const reset = () => { body.style.transition = 'transform 0.18s ease, opacity 0.18s ease'; body.style.transform = ''; body.style.opacity = ''; setTimeout(() => { body.style.transition = ''; }, 200); };
  body.addEventListener('touchstart', (e) => {
    SW.s = null;
    const ag = stMulti() && e.target.closest && e.target.closest('.ls-grp.act');   /* de lado sobre el versículo activo: el siguiente o el anterior */
    if (e.touches.length !== 1 || ($('chNav').hidden && !ag)) return;
    if (window.visualViewport && visualViewport.scale > 1.01) return;   /* con la página acercada, el dedo la mueve */
    const t = e.touches[0]; if (t.clientX < 24 || t.clientX > innerWidth - 24) return;
    if ((document.body.classList.contains('st-one') || stMulti()) && e.target.closest && e.target.closest('.lv-ntp')) return;   /* la nota se desliza sola (para borrarla) */
    SW.s = { x: t.clientX, y: t.clientY, h: false, dx: 0, dy: 0, act: !!ag };
  }, { passive: true });
  body.addEventListener('touchmove', (e) => {
    const S = SW.s; if (!S) return;
    if (e.touches.length !== 1) { SW.s = null; if (S.h) reset(); return; }
    const t = e.touches[0], dx = t.clientX - S.x, dy = t.clientY - S.y;
    if (!S.h) {
      if (Math.abs(dy) > 14 && Math.abs(dy) >= Math.abs(dx)) { SW.s = null; return; }   /* hacia arriba o abajo: se lee */
      if (Math.abs(dx) > 16 && Math.abs(dx) > 2 * Math.abs(dy)) S.h = true; else return;
    }
    S.dx = dx; S.dy = dy;
    body.style.transform = 'translateX(' + Math.round(dx * 0.3) + 'px)'; body.style.opacity = String(Math.max(0.6, 1 - Math.abs(dx) / 700));
  }, { passive: true });
  const end = (ok) => {
    const S = SW.s; SW.s = null; if (!S || !S.h) return;
    reset();
    if (!ok || Math.abs(S.dx) < Math.max(80, innerWidth * 0.22) || Math.abs(S.dy) * 2 > Math.abs(S.dx)) return;
    if (S.act) { stActStep(S.dx < 0 ? 1 : -1); return; }
    if (rdSwipeGo(S.dx < 0 ? 1 : -1)) hintDone('swipe');
  };
  body.addEventListener('touchend', () => end(true), { passive: true });
  body.addEventListener('touchcancel', () => end(false), { passive: true });
}
/* la bocina de la barra: lee desde lo que dice la barra; si ya está leyendo algo que se ve, lo detiene */
function rdRunListen() {
  if (!TTS_OK) return;
  if (TTS.state !== 'off' && TTS.cur && TTS.cur.hl.isConnected) {
    const r = TTS.cur.hl.getBoundingClientRect(), bottom = window.innerHeight - ($('tts').offsetHeight || 0);
    if (r.bottom > RUNH && r.top < bottom) { ttsStop(); return; }
  }
  const cur = rdRunCur();
  let e = null;
  if (cur) e = rd.on ? cur : cur.classList.contains('sr-row') ? cur.querySelector('a.lv-go[data-v]') : cur.querySelector('.ls-vt[data-v]') || cur.querySelector('a.lv-go[data-v]');
  if (e) ttsStartAt(e); else if (TTS.state === 'off') ttsStart();
}

