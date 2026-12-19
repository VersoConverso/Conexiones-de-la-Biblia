'use strict';
/* ---------- abajo: Biblia, Apuntes, Memorizar y Perfil ----------
   Apuntes (Estudios y Notas: dos ventanas con dos pestañas arriba para pasar de una a otra), Memorizar y Perfil (los
   ajustes) abren su ventana (en el teléfono, a toda la pantalla, con la misma barra abajo); Biblia la cierra. En
   Memorizar, cuántos hay para repasar hoy; en Perfil, la foto de la cuenta. */
const TABS = { mk: ['mkList', 'mkX', () => mkListOpen()], st: ['stList', 'stLX', () => stListOpen()], mz: ['mzList', 'mzLX', () => mzListOpen()],
  cfg: ['acctDlg', 'acX', () => acctOpen()] };
function tabSync() {
  if (!ready) return;
  const due = mzLoad().filter((it) => mzDue(it)).length;
  for (const n of document.querySelectorAll('.tab-n')) { n.textContent = due > 99 ? '99+' : String(due); n.hidden = !due; }
  for (const b of document.querySelectorAll('.tab[data-tab="mz"]')) b.setAttribute('aria-label', 'Memorizar' + (due ? ': ' + plural(due, 'para repasar hoy', 'para repasar hoy') : ''));
}
const LM_KEY = 'conexiones-biblia-lo-mio';            /* 'st' (Estudios, si no) o 'mk' (Notas): la última que se vio */
const tabOf = (k) => (k === 'mk' || k === 'st' ? 'mio' : k);
function lmLast() { try { return localStorage.getItem(LM_KEY) === 'mk' ? 'mk' : 'st'; } catch (_) { return 'st'; } }
function lmGo(k) {
  try { localStorage.setItem(LM_KEY, k); } catch (_) { /* sin almacenamiento */ }
  const o = k === 'mk' ? 'st' : 'mk';
  if (!$(TABS[k][0]).open) TABS[k][2]();
  if ($(TABS[o][0]).open) $(TABS[o][1]).click();       /* la otra se cierra (como su ×), ya debajo de la nueva */
  const f = $(TABS[k][0]).querySelector('.lm-seg [aria-selected="true"]'); if (f) try { f.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
}
function tabGo(k) {
  if (k === 'mio') { if ($('stList').open || $('mkList').open) return; k = lmLast(); }   /* ya en Apuntes: nada */
  const was = Object.values(TABS).some(([id]) => $(id).open);
  for (const [kk, [id, x]] of Object.entries(TABS)) if (kk !== k && $(id).open) $(x).click();   /* cierra la otra (como su ×) */
  if (TABS[k] && !$(TABS[k][0]).open) TABS[k][2]();
  if (k === 'biblia' && !was && !document.querySelector('dialog[open]')) bibToggle();   /* ya en la Biblia: Lectura ⇄ Estudio */
}
function bibToggle() {                                /* cambia entre Lectura y Estudio, en el mismo pasaje */
  modeSwitch(!rd.on, null, false, 'tab'); toast('Ahora en ' + (rd.on ? 'Lectura' : 'Estudio') + '.');
}
/* Lectura (on) o Estudio, en el mismo pasaje y en el versículo v (si no se da, el que se ve arriba). open: desde la hoja
   del versículo; en Estudio abre sus conexiones, y en los dos lo hace parpadear */
function modeSwitch(on, v, open, src) {
  on = !!on; if (on === rd.on) return;
  if (v == null) v = modeCurV(rdRunCur());
  qClose(); setMode(on, true); renderLista();
  if (v >= 0 && !$('resCard').hidden) modeSeek(v, !!open);
  sr.textContent = on ? 'Modo Lectura: el texto de corrido.' : 'Modo Estudio: cada versículo con sus conexiones.';
  if (src === 'tab') hintDone('bibtab');
  else setTimeout(() => {                               /* el atajo: tocar «Biblia» (ya en la Biblia) */
    const t = document.querySelector('#tabbar .tab[data-tab="biblia"]');
    if (t && !document.body.classList.contains('bars-hid')) hintShow('bibtab', t, 'Toca Biblia para cambiar entre Lectura y Estudio');
  }, 900);
}
function modeCurV(cur) {                              /* el versículo de un renglón de la lista (Lectura o Estudio) */
  if (!cur) return -1;
  if (cur.classList.contains('sr-row')) { const a = cur.querySelector('a.lv-go[data-v]'); return a ? +a.dataset.v : -1; }
  return cur.dataset.v != null ? +cur.dataset.v : -1;
}
function modeSeek(v, open) {                          /* lleva la página al versículo v, cuando ya esté dibujado */
  let n = 0;
  const seek = () => {
    const body = $('listBody');
    let t = null;
    if (rd.on) t = [...body.querySelectorAll('.rd-v[data-v]')].find((x) => +x.dataset.v <= v && v <= +x.dataset.e);
    else for (const g of body.querySelectorAll('.ls-grp[data-v]')) { if (+g.dataset.v <= v) t = g; else break; }
    if (!t) { if (++n < 90) requestAnimationFrame(seek); return; }
    if (!rd.on && open && t.classList.contains('closed')) setGroup(t, true);
    if (!rd.on && open && t.classList.contains('lv') && !document.body.classList.contains('st-one')) stActSet(+t.dataset.v, 'keep');
    window.scrollTo(0, Math.max(0, t.getBoundingClientRect().top + window.scrollY - RUNH - 12));
    if (open) { t.classList.add('flash'); setTimeout(() => t.classList.remove('flash'), 1900); }
  };
  requestAnimationFrame(seek);
}
/* pellizcar el texto: separar los dedos agranda la letra y juntarlos la achica, un tamaño a la vez (los mismos cuatro de la
   configuración, y se guarda ahí). Sigue el gesto: cada tramo más da otro paso. El versículo entre los dedos se queda en su lugar.
   El navegador no acerca la página (touch-action pan-y); con la página ya acercada, los dedos son del navegador. */
const PZ = { d0: 0, x: 0, y: 0, lim: false };
function wirePinch() {
  const body = $('listBody'), dist = (t) => Math.hypot(t[0].clientX - t[1].clientX, t[0].clientY - t[1].clientY);
  body.addEventListener('touchstart', (e) => {
    PZ.d0 = 0;
    if (e.touches.length !== 2 || (window.visualViewport && visualViewport.scale > 1.01) || document.querySelector('dialog[open]')) return;
    const d = dist(e.touches); if (d < 24) return;
    PZ.d0 = d; PZ.lim = false;
    PZ.x = (e.touches[0].clientX + e.touches[1].clientX) / 2; PZ.y = (e.touches[0].clientY + e.touches[1].clientY) / 2;
  }, { passive: true });
  body.addEventListener('touchmove', (e) => {
    if (!PZ.d0 || e.touches.length !== 2) return;
    if (e.cancelable) e.preventDefault();               /* que el navegador no acerque la página */
    const d = dist(e.touches), r = d / PZ.d0;
    if (r < 1.4 && r > 0.72) return;                    /* un paso cada 40 % más (o 28 % menos) de distancia */
    PZ.d0 = d;                                          /* el siguiente paso, desde aquí */
    const i = SIZES.findIndex((x) => x[0] === savedSize()), j = i + (r > 1 ? 1 : -1);
    if (j < 0 || j >= SIZES.length) { if (!PZ.lim) { PZ.lim = true; toast(j < 0 ? 'Ya es la letra más pequeña.' : 'Ya es la letra más grande.'); } return; }
    const a = pinchEl(), y0 = a && a.getBoundingClientRect().top;
    applySize(SIZES[j][0], true);
    const keep = () => { if (a && a.isConnected) window.scrollBy(0, a.getBoundingClientRect().top - y0); };
    keep(); requestAnimationFrame(keep);                /* (otra vez después de remeasure) */
    toast('Letra: ' + SIZES[j][1] + '.');
  }, { passive: false });
  const end = (e) => { if (e.touches.length < 2) PZ.d0 = 0; };
  body.addEventListener('touchend', end, { passive: true });
  body.addEventListener('touchcancel', end, { passive: true });
}
function pinchEl() {                                 /* el versículo entre los dedos (o el más cercano a esa altura) */
  const sel = rd.on ? '.rd-v[data-v]' : '.ls-grp[data-v], .sr-row';
  for (const dy of [0, -12, 12, -24, 24]) for (const x of [PZ.x, innerWidth / 2, 40]) {
    const t = document.elementFromPoint(x, PZ.y + dy), sp = t && t.closest && t.closest(sel);
    if (sp && $('listBody').contains(sp)) return sp;
  }
  return null;
}
function tabCur() {                                   /* la de abajo marca la ventana abierta (o «Biblia») */
  const k = tabOf(Object.keys(TABS).find((kk) => $(TABS[kk][0]).open && !$(TABS[kk][0]).classList.contains('ask')) || 'biblia');   /* (el pedido de la sesión al abrir, no) */
  for (const b of $('tabbar').querySelectorAll('.tab')) { if (b.dataset.tab === k) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current'); }
}
/* ---------- pulsación larga: en un botón de compartir, copia solo el enlace (sin texto); en Biblia, cambia Estudio y Lectura ----------
   Se detecta en el documento (también sirve para los botones que se hacen después), y el toque que la produjo no abre nada. */
const HOLD_MS = 550;
let holdT = 0, holdHit = null, holdDone = false, holdAt = null;
