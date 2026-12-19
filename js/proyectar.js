'use strict';
/* ---------- proyectar: un versículo a la vez, en pantalla completa y con letra grande (para la iglesia o una clase) ----------
   Desde la hoja de un versículo (su capítulo, desde ese versículo), el menú ⋮ (el pasaje; en Lectura, desde el versículo que
   está arriba) o un estudio (su título y sus pasajes). Se avanza con →, ↓, Av Pág, la barra espaciadora o Intro (lo que envían
   los controles de presentaciones) y se regresa con ←, ↑ o Re Pág; en el teléfono, tocando los lados o deslizando. «B» o «.»
   deja la pantalla en negro, «F» pone o quita la pantalla completa, «C» cambia el fondo, + y − la letra, y Esc sale.
   La letra se ajusta sola para llenar la pantalla; A− y A+ (y el fondo) se recuerdan. La pantalla no se apaga mientras tanto. */
const PJ_KEY = 'conexiones-biblia-proyectar';
const pj = { slides: [], i: 0, z: 1, claro: false, lock: null, fs: false, hideT: 0, x0: null, fitQ: false };
try { const o = JSON.parse(localStorage.getItem(PJ_KEY) || '{}'); if (+o.z > 0) pj.z = Math.min(1.6, Math.max(0.5, +o.z)); pj.claro = !!o.claro; } catch (_) { /* sin memoria: lo de siempre */ }
function pjSave() { try { localStorage.setItem(PJ_KEY, JSON.stringify({ z: pj.z, claro: pj.claro })); } catch (_) { /* sin memoria */ } }
function pjRows(a, b) {                                 /* un renglón por versículo (la RV1909 a veces junta dos) */
  const out = [];
  for (let v = a; v <= b && v < TOTAL; v++) {
    const r = rowAt(v);
    if (r.text && !(out.length && out[out.length - 1].s === r.s)) out.push({ s: r.s, e: r.e });
    if (r.e > v) v = r.e;
  }
  return out;
}
function pjChapter(v) { const c = verseChap[v]; return pjRows(chapStart[c], chapStart[c] + chapVerses[c] - 1); }
function pjText(k, s, e) {                              /* sin el título de los salmos; con sus números si son varios versículos */
  const T = VT[k] || vtext, f = document.createDocumentFragment(), tl = rd.titles && rd.titles.get(s), ns = [];
  for (let i = s; i <= e; i++) if (T[i]) ns.push(i);
  for (const i of ns) {
    const t = T[i]; let off = i === s && tl ? tl[k === 'bes' ? 1 : 0] : 0;
    while (off < t.length && t[off] === ' ') off++;
    if (f.childNodes.length) f.append(' ');
    if (ns.length > 1) f.append(el('sup', null, String(i - chapStart[verseChap[i]] + 1)));
    f.append(wjNodes(k, i, [t.slice(off)], off));
  }
  return f;
}
function pjShow() {
  const s = pj.slides[pj.i], tx = $('pjTx');
  if (!s) return;
  $('pj').classList.remove('negro');
  tx.className = 'pj-tx'; tx.textContent = ''; tx.style.fontSize = '';
  let say;
  if (s.t) {                                            /* la portada de un estudio */
    tx.classList.add('pj-ti'); tx.append(s.t); if (s.sub) tx.append(el('span', 'pj-sub', s.sub));
    say = s.t;
  } else {
    const two = verPref === 'ambas' && !!VT.bes, ref = refText(s.s, s.e - s.s);
    if (two) tx.append(el('span', 'pj-lb', 'Reina-Valera 1909'));
    tx.append(pjText(mainVer(), s.s, s.e));
    if (two) { const b = el('span', 'pj-2'); b.append(el('span', 'pj-lb', 'Español Sencillo'), pjText('bes', s.s, s.e)); tx.append(b); }
    say = ref + '. ' + tx.textContent;
    const ct = el('span', 'pj-cite', ref); ct.id = 'pjRef'; tx.append(ct);   /* la cita, debajo del versículo (cuenta al ajustar la letra) */
  }
  $('pjN').textContent = (pj.i + 1) + ' / ' + pj.slides.length;
  $('pjPrev').disabled = pj.i <= 0; $('pjNext').disabled = pj.i >= pj.slides.length - 1;
  $('pjSay').textContent = say;
  pjFit();
}
function pjFit() {                                      /* la letra más grande con la que cabe todo (y no más de lo razonable) */
  const box = $('pjBox'), tx = $('pjTx'), H = box.clientHeight, W = box.clientWidth;
  if (!H || !W || !tx.firstChild) return;
  const fits = (px) => { tx.style.fontSize = px + 'px'; return tx.offsetHeight <= H && tx.scrollWidth <= W; };
  const fit = (max) => {
    if (fits(max)) return max;
    let lo = 12, hi = max;
    for (let n = 0; n < 10; n++) { const m = (lo + hi) / 2; if (fits(m)) lo = m; else hi = m; }
    return lo;
  };
  const cap = Math.max(28, Math.min(H * 0.22, W * 0.12));
  tx.style.fontSize = Math.max(12, Math.floor(pj.z <= 1 ? fit(cap) * pj.z : fit(cap * pj.z))) + 'px';
}
function pjGo(n) { if (n < 0 || n >= pj.slides.length) return; pj.i = n; pjShow(); }
function pjZoom(f) { pj.z = Math.min(1.6, Math.max(0.5, Math.round(pj.z * f * 100) / 100)); pjSave(); pjFit(); pjCtl(true); }
function pjThSync() { const b = $('pjTh'), t = pj.claro ? 'Fondo oscuro' : 'Fondo claro'; b.setAttribute('aria-label', t); b.title = t + ' (C)'; }
function pjCtl(on) {                                    /* la barra: aparece al mover el ratón o al tocar en medio, y se va sola */
  const d = $('pj'), bar = $('pjBar');
  clearTimeout(pj.hideT);
  d.classList.toggle('ctl', !!on);
  if (on) pj.hideT = setTimeout(() => { if (bar.matches(':hover') || bar.contains(document.activeElement)) pjCtl(true); else d.classList.remove('ctl'); }, 3000);
}
async function pjWake(on) {                             /* que la pantalla no se apague mientras se proyecta */
  try {
    if (on) { if (!pj.lock && navigator.wakeLock) { pj.lock = await navigator.wakeLock.request('screen'); pj.lock.addEventListener('release', () => { pj.lock = null; }); } }
    else if (pj.lock) { const l = pj.lock; pj.lock = null; await l.release(); }
  } catch (_) { pj.lock = null; }                       /* sin permiso: se apaga como siempre */
}
function pjFs(on) {                                     /* la del navegador, solo si se pide (botón o F, en la computadora); va el contenido de la proyección */
  const w = $('pjIn');
  if (!document.fullscreenEnabled || !w.requestFullscreen) return;
  if (on && !document.fullscreenElement) w.requestFullscreen({ navigationUI: 'hide' }).then(() => { pj.fs = true; }, () => { /* no se pudo: ocupa la ventana */ });
  else if (!on && document.fullscreenElement) document.exitFullscreen().catch(() => { /* ya había salido */ });
}   /* si ya estaba en pantalla completa (desde antes), no se pide otra vez: la proyección ya la ocupa toda */
const pjFsOn = () => document.fullscreenElement === $('pjIn');
const pjFsAny = () => !!document.fullscreenElement;   /* la suya o la de antes: el botón y F la quitan */
/* make: arma las diapositivas cuando ya está el texto; start: el versículo con el que empieza (o null: la primera) */
function pjOpen(make, start) {
  const d = $('pj');
  d.classList.toggle('claro', pj.claro); d.classList.remove('negro', 'ctl');
  pj.slides = []; pj.i = 0;
  $('pjTx').className = 'pj-tx'; $('pjTx').textContent = ''; $('pjN').textContent = '';
  if (!d.open) d.showModal();
  $('pjStage').focus({ preventScroll: true });
  $('pjFs').hidden = !document.fullscreenEnabled || !matchMedia('(hover: hover) and (pointer: fine)').matches;   /* solo en la computadora, si se pide */
  pjThSync(); pjWake(true); pjCtl(true);                /* ocupa la ventana */
  if (!document.fullscreenElement) fsWant('pj', true);  /* y pide la pantalla completa (si ya estaba, la usa tal cual) */
  const go = () => {
    if (!d.open) return;
    if (!rd.poem) rdInit();
    pj.slides = (vstate === 'ready' && make()) || [];
    if (!pj.slides.length) { $('pjTx').textContent = 'No se pudo cargar el texto.'; return; }
    pj.i = start == null ? 0 : Math.max(0, pj.slides.findIndex((x) => !x.t && x.s <= start && start <= x.e));
    pjShow();
  };
  const need = [];
  if (vstate !== 'ready') need.push(loadVerseText());
  if (verPref === 'ambas' && !VT.bes) need.push(loadText('bes').catch(() => null));
  if (need.length) { $('pjTx').textContent = 'Cargando…'; Promise.all(need).then(go, go); } else go();
}
function wireProject() {
  const d = $('pj'), stage = $('pjStage');
  $('pjX').addEventListener('click', () => { if (pjFsOn()) document.exitFullscreen().catch(() => { /* ya había salido */ }); d.close(); });
  $('pjPrev').addEventListener('click', () => pjGo(pj.i - 1));
  $('pjNext').addEventListener('click', () => pjGo(pj.i + 1));
  $('pjSm').addEventListener('click', () => pjZoom(1 / 1.15));
  $('pjLg').addEventListener('click', () => pjZoom(1.15));
  $('pjTh').addEventListener('click', () => { pj.claro = !pj.claro; d.classList.toggle('claro', pj.claro); pjThSync(); pjSave(); });
  $('pjFs').addEventListener('click', () => pjFs(!pjFsAny()));
  $('pjBar').addEventListener('click', (e) => { if (e.detail) stage.focus({ preventScroll: true }); pjCtl(true); });   /* con el dedo o el ratón: las teclas siguen funcionando */
  d.addEventListener('keydown', (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    const k = e.key;
    if ((k === ' ' || k === 'Enter') && e.target.closest && e.target.closest('.pj-bar button')) return;   /* un botón de la barra, con el teclado */
    let ok = true;
    if (['ArrowRight', 'ArrowDown', 'PageDown', ' ', 'Enter', 'n', 'N'].includes(k)) pjGo(pj.i + 1);
    else if (['ArrowLeft', 'ArrowUp', 'PageUp', 'Backspace', 'p', 'P'].includes(k)) pjGo(pj.i - 1);
    else if (k === 'Home') pjGo(0);
    else if (k === 'End') pjGo(pj.slides.length - 1);
    else if (k === 'b' || k === 'B' || k === '.') d.classList.toggle('negro');
    else if (k === 'f' || k === 'F') pjFs(!pjFsAny());
    else if (k === 'F5') pjFs(true);                     /* el botón de «iniciar presentación» de algunos controles: pantalla completa, sin recargar la página */
    else if (k === 'c' || k === 'C') $('pjTh').click();
    else if (k === '+' || k === '=') pjZoom(1.15);
    else if (k === '-' || k === '_') pjZoom(1 / 1.15);
    else if (k === 'Tab') { pjCtl(true); ok = false; }
    else ok = false;
    if (ok) e.preventDefault();
  });
  d.addEventListener('pointerdown', (e) => { pj.x0 = e.target.closest('.pj-bar') ? null : { x: e.clientX, y: e.clientY }; });
  d.addEventListener('pointerup', (e) => {                /* tocar los lados: anterior y siguiente; en medio, la barra; deslizar también cambia */
    const s = pj.x0; pj.x0 = null;
    if (!s || e.target.closest('.pj-bar')) return;
    const dx = e.clientX - s.x, dy = e.clientY - s.y;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5) { pjGo(pj.i + (dx < 0 ? 1 : -1)); return; }
    if (Math.abs(dx) > 12 || Math.abs(dy) > 12) return;
    if (d.classList.contains('negro')) { d.classList.remove('negro'); return; }
    const w = window.innerWidth;
    if (e.clientX < w * 0.3) pjGo(pj.i - 1); else if (e.clientX > w * 0.7) pjGo(pj.i + 1); else pjCtl(!d.classList.contains('ctl'));
  });
  d.addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse' && e.buttons === 0) pjCtl(true); });
  d.addEventListener('close', () => { fsWant('pj', false); clearTimeout(pj.hideT); pjWake(false); if (pj.fs) { pj.fs = false; if (pjFsOn()) document.exitFullscreen().catch(() => { /* ya había salido */ }); } d.classList.remove('ctl', 'negro'); });
  document.addEventListener('fullscreenchange', () => { if (!pjFsOn()) pj.fs = false; });
  window.addEventListener('resize', () => { if (d.open && !pj.fitQ) { pj.fitQ = true; requestAnimationFrame(() => { pj.fitQ = false; pjFit(); }); } });
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible' && d.open) pjWake(true); });
  /* los botones que lo abren */
  $('rdsProj').addEventListener('click', () => { const c = rdsCur; if (!c) return; const v = c.v; rdsCloseAll(); pjOpen(() => pjChapter(v), v); });
  $('lsProj').addEventListener('click', () => {
    const bl = pas.blocks.slice(); if (!bl.length) return;
    let start = bl[0].v0;
    const cur = rdRunCur(), cv = cur && cur.dataset && cur.dataset.v ? +cur.dataset.v : -1;   /* desde el versículo que va arriba (el de la barra) */
    if (bl.some((b) => b.v0 <= cv && cv <= b.v1)) start = cv;
    pjOpen(() => { let rows = []; for (const b of bl) rows = rows.concat(pjRows(b.v0, b.v1)); return rows.length === 1 ? pjChapter(rows[0].s) : rows; }, start);
  });
  $('stProj').addEventListener('click', () => {
    const x = stCur; if (!x || !x.it.length) return;
    const its = x.it.map((p) => [p.v, p.x]), ti = stTitle(x);
    pjOpen(() => { let rows = [{ t: ti, sub: plural(its.length, 'pasaje', 'pasajes') }]; for (const [v, n] of its) rows = rows.concat(pjRows(v, v + n)); return rows; }, null);
  });
}
