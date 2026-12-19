'use strict';
/* ---------- el teclado ----------
   Al abrirse, el cuadro donde se escribe (en la hoja de un versículo o en un diálogo) se lleva a la vista dentro de
   su ventana, que ya cabe arriba del teclado. */
function wireKeyboard() {
  const vv = window.visualViewport; if (!vv) return;
  let t = 0;
  vv.addEventListener('resize', () => {
    clearTimeout(t);
    t = setTimeout(() => {
      const a = document.activeElement;
      if (a && (a.tagName === 'TEXTAREA' || a.tagName === 'INPUT') && a.closest('dialog[open]')) { try { a.scrollIntoView({ block: 'nearest' }); } catch (_) { /* sin desplazar */ } }
    }, 90);
  });
}

/* ---------- la flecha para ir arriba ----------
   En textos largos (más de tres pantallas), al subir con el dedo, la rueda o el teclado aparece unos segundos una flecha
   a la derecha, a un tercio de la pantalla desde abajo (con el teclado abierto, hasta abajo), que lleva hasta arriba de la
   página. No sale cuando la página se mueve sola (la voz, «Continuar», un enlace) ni en la primera pantalla; se va al bajar
   o a los 3 segundos. */
const TT = { y: 0, up: 0, down: 0, t: 0, inp: -1e9, q: false, busy: 0 };
function toTopSet(on) {
  const b = $('toTop'); clearTimeout(TT.t);
  if (on) { b.classList.add('on'); TT.t = setTimeout(() => toTopSet(false), 3000); }
  else b.classList.remove('on');
}
function toTopCheck() {
  TT.q = false;
  const y = scrollY, d = y - TT.y, h = innerHeight, on = $('toTop').classList.contains('on');
  TT.y = y;
  if (TT.busy) { if (y <= 2 || performance.now() > TT.busy) TT.busy = 0; else return; }   /* subiendo con la flecha */
  if (y < h || document.documentElement.scrollHeight < h * 3) { TT.up = TT.down = 0; if (on) toTopSet(false); return; }
  if (d < 0) {
    TT.down = 0; TT.up -= d;
    if (TT.up >= 30 && performance.now() - TT.inp < 1200) toTopSet(true);   /* solo si es la persona la que sube */
  } else if (d > 0) {
    TT.up = 0; TT.down += d;
    if (TT.down >= 30 && on) toTopSet(false);
  }
}
/* ¿el teclado está abierto? Hay un cuadro de texto con el foco y lo que se ve es al menos 120 px más bajo que lo más
   alto visto con ese ancho. --kbb: lo que el teclado tapa de la página cuando no la achica (iPhone). */
const KB = { w: 0, h: 0, t: 0 };
function kbCheck() {
  const vv = window.visualViewport, a = document.activeElement, w = innerWidth;
  const vh = vv ? Math.min(innerHeight, vv.height) : innerHeight;
  if (w !== KB.w) { KB.w = w; KB.h = 0; }                /* otro ancho (girar el teléfono): se mide otra vez */
  KB.h = Math.max(KB.h, innerHeight, vv ? vv.height : 0);
  let ed = false;
  try { ed = !!(a && (a.isContentEditable || a.tagName === 'TEXTAREA' || (a.tagName === 'INPUT' && !/^(button|submit|reset|checkbox|radio|range|color|file|image|hidden)$/i.test(a.type)))); } catch (_) { /* sin foco */ }
  const open = ed && vh < KB.h - 120, kbb = vv ? Math.max(0, Math.round(innerHeight - vv.offsetTop - vv.height)) : 0;
  document.body.classList.toggle('kb-open', open);
  document.body.classList.toggle('kb-over', open && kbb > 40);
  document.documentElement.style.setProperty('--kbb', kbb + 'px');
  if (vv) { document.documentElement.style.setProperty('--vvh', Math.round(vv.height) + 'px'); document.documentElement.style.setProperty('--vvt', Math.round(vv.offsetTop) + 'px'); }
  if (open && $('mzDlg').open && mz.p === 'memoria' && mz.ws && mz.ws[mz.pos]) requestAnimationFrame(() => { const w = mz.ws[mz.pos]; if (w) mzSee(w.e); });   /* la palabra que sigue, a la vista */
}
function wireKbArrow() {
  const later = () => { clearTimeout(KB.t); KB.t = setTimeout(kbCheck, 60); };
  const vv = window.visualViewport;
  if (vv) { vv.addEventListener('resize', later); vv.addEventListener('scroll', later); }
  window.addEventListener('resize', later);
  document.addEventListener('focusin', later); document.addEventListener('focusout', later);
  kbCheck();
}
function wireToTop() {
  wireKbArrow();
  const b = $('toTop'), inp = () => { TT.inp = performance.now(); };
  window.addEventListener('wheel', inp, { passive: true });
  window.addEventListener('touchmove', inp, { passive: true });
  window.addEventListener('keydown', (e) => {          /* las teclas que suben la página (no dentro de un cuadro o un botón) */
    const t = e.target, ctl = t && t.closest && t.closest('input, textarea, select, button, a, [role="button"], [contenteditable]');
    if (!ctl && (e.key === 'ArrowUp' || e.key === 'PageUp' || e.key === ' ')) inp();
  });
  TT.y = scrollY;
  window.addEventListener('scroll', () => { if (!TT.q) { TT.q = true; requestAnimationFrame(toTopCheck); } }, { passive: true });
  b.addEventListener('click', () => {
    toTopSet(false); b.blur(); TT.busy = performance.now() + 2500; TT.up = 0;
    window.scrollTo({ top: 0, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  });
  b.addEventListener('pointerenter', () => clearTimeout(TT.t));          /* con el ratón encima no se va */
  b.addEventListener('pointerleave', () => { if (b.classList.contains('on')) toTopSet(true); });
}

/* ---------- al leer (en la sección Biblia), la barra de arriba y la de las secciones se esconden al bajar y vuelven al subir ----------
   Solo cuando es la persona la que mueve la página (con el dedo, la rueda o las teclas): ir a otro versículo o capítulo no
   las esconde. Se ven arriba del todo, al final de la página, con un menú o el buscador abiertos y con el foco del teclado
   en ellas. */
const BH = { y: 0, d: 0, q: false, inp: -1e9 };
function barsShow(on) { document.body.classList.toggle('bars-hid', !on); }
/* ---------- pantalla completa total: sin la barra de arriba del teléfono (la hora, la batería) ----------
   Solo mientras alguien la pide: la ventana de Memorizar o Proyectar (abiertas). Donde el navegador no la
   permite (iPhone, o la página dentro de otra), no pasa nada. El navegador solo la da después de un toque o una tecla: si se
   pidió sin eso (al desplazar la página), se pide otra vez en el toque siguiente. Si la persona sale (con el gesto o Esc),
   no se vuelve a pedir hasta la próxima vez.
   Mis ajustes, «Pantalla completa» (encendido si no se apaga; por dispositivo): apagado, ni Memorizar ni Proyectar la
   piden. */
const FS = { want: new Set(), mine: false, pend: false }, FS_KEY = 'conexiones-biblia-pantalla-completa';
function fsAppOn() { try { return localStorage.getItem(FS_KEY) !== '0'; } catch (_) { return true; } }
function fsInApp() { try { return matchMedia('(display-mode: fullscreen)').matches; } catch (_) { return false; } }
const fsCan = () => !!(document.fullscreenEnabled && document.documentElement.requestFullscreen);
function fsWant(who, on) {
  if (on && !fsAppOn()) return;                         /* apagada en Mis ajustes */
  const had = FS.want.has(who); if (had === !!on) return;
  if (on) FS.want.add(who); else FS.want.delete(who);
  fsApply();
}
function fsApply() {
  if (!fsCan()) return;
  const root = document.documentElement, cur = document.fullscreenElement;
  if (FS.want.size) {
    if (cur) { FS.pend = false; return; }
    FS.pend = false;
    let p; try { p = root.requestFullscreen({ navigationUI: 'hide' }); } catch (_) { FS.pend = true; return; }
    if (p && p.then) p.then(() => { FS.mine = true; if (!FS.want.size) fsApply(); }, () => { if (FS.want.size) FS.pend = true; });
  } else {
    FS.pend = false;
    if (cur === root && FS.mine) document.exitFullscreen().catch(() => { /* ya había salido */ });
  }
}
function wireFs() {
  document.addEventListener('fullscreenchange', () => {
    if (document.fullscreenElement) return;
    if (FS.mine && FS.want.size) FS.want.clear();         /* salió la persona: se respeta (hasta que se pida otra vez) */
    FS.mine = false; FS.pend = false;
  });
  document.addEventListener('click', () => { if (FS.pend && FS.want.size) fsApply(); }, true);   /* el toque siguiente */
  document.addEventListener('keydown', (e) => { if (FS.pend && FS.want.size && e.key !== 'Escape') fsApply(); }, true);
  const sw = document.getElementById('cfgFs'), row = document.getElementById('cfgFsRow');
  if (!sw || !row || !fsCan()) return;                  /* iPhone, o dentro de otra página: no se puede */
  row.hidden = false; sw.checked = fsAppOn();
  sw.addEventListener('change', () => {
    try { if (sw.checked) localStorage.removeItem(FS_KEY); else localStorage.setItem(FS_KEY, '0'); } catch (_) { /* solo por ahora */ }
    if (!sw.checked && FS.want.size) { FS.want.clear(); fsApply(); }   /* apagada: si estaba puesta, se quita ya */
  });
}
function barsKeep() {
  if (document.querySelector('dialog[open]') || qOn()) return true;
  if (MENUS.some(([id]) => { const m = document.getElementById(id); return m && !m.hidden; })) return true;
  const a = document.activeElement;
  try { return !!(a && a.closest && a.closest('#rdRun, #tabbar') && a.matches(':focus-visible')); } catch (_) { return false; }
}
function barsCheck() {
  BH.q = false;
  const y = scrollY, d = y - BH.y, max = document.documentElement.scrollHeight - innerHeight;
  BH.y = y;
  if (y < 80 || y >= max - 4 || barsKeep()) { BH.d = 0; barsShow(true); return; }
  if (!d || performance.now() - Math.max(BH.inp, TT.inp) > 1200) return;   /* la movió la página, no la persona */
  if ((d > 0) !== (BH.d > 0)) BH.d = 0;
  BH.d += d;
  if (BH.d > 24) barsShow(false); else if (BH.d < -24) barsShow(true);
}
function wireBars() {
  window.addEventListener('keydown', (e) => {          /* las teclas que mueven la página (no dentro de un cuadro de texto) */
    const t = e.target; if (t && t.closest && t.closest('input, textarea, select, [contenteditable]')) return;
    if (/^(ArrowDown|ArrowUp|PageDown|PageUp|Home|End| )$/.test(e.key)) BH.inp = performance.now();
  });
  BH.y = scrollY;
  window.addEventListener('scroll', () => { if (!BH.q) { BH.q = true; requestAnimationFrame(barsCheck); } }, { passive: true });
  document.addEventListener('focusin', (e) => { if (e.target && e.target.closest && e.target.closest('#rdRun, #tabbar')) requestAnimationFrame(() => { if (barsKeep()) barsShow(true); }); });
}

