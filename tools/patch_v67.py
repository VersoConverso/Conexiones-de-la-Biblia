r"""v67 (sin publicar todavía): en Lectura, el ✎ muestra u oculta la nota ahí mismo, debajo del versículo (tocarla la
cambia), en lugar de abrir la hoja para editarla. Con un menú abierto, tocar fuera de él solo lo cierra."""
import os
W = '..'
s = open(f'{W}/index.v66_build.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

# ---------- estilos: la nota en Lectura ----------
rep('''.rd-nt:hover { color: var(--ink); background: var(--grid); }''', '''.rd-nt:hover, .rd-nt[aria-expanded="true"] { color: var(--ink); background: var(--grid); }
/* Lectura: la nota, ahí mismo debajo del versículo (el ✎ la muestra u oculta; tocarla la cambia) */
.rd-ntp { display: block; margin: 6px 0 10px; text-indent: 0; }
.rd-nbx { display: flex; align-items: flex-start; max-width: 860px; border-left: 3px solid var(--mkc, var(--axis)); border-radius: 0 6px 6px 0; background: var(--grid); }
.rd-note { flex: 1 1 auto; min-width: 0; display: flex; gap: 6px; margin: 0; padding: 6px 10px; border: 0; border-radius: 0; background: none; color: var(--ink); font: 400 calc(14px * var(--fsr)) / 1.45 var(--font-body); text-align: left; cursor: pointer; }
.rd-note .lv-nt { display: block; overflow: visible; }
.rd-npx { flex: none; display: inline-flex; align-items: center; justify-content: center; width: 30px; height: 30px; margin: 2px 2px 0 0; padding: 0; border: 0; border-radius: 6px; background: none; color: var(--ink-2); cursor: pointer; }
.rd-npx .xi { width: 16px; height: 16px; }
@media (hover: hover) { .rd-npx:hover { color: var(--ink); background: rgba(127, 127, 127, 0.14); } }''')

# ---------- con un menú abierto, tocar fuera solo lo cierra ----------
rep('''applyWj(wjOn, false);
''', '''applyWj(wjOn, false);
/* Con un menú abierto (⋮, «Aa», la versión, la velocidad o la voz de la lectura en voz alta), tocar fuera de él solo
   lo cierra: ese toque no hace nada más (no abre un versículo, no sigue un enlace, no copia ni pone el cursor).
   Se atiende antes que todo lo demás (en la ventana, al capturar) y se ignora el resto de ese mismo toque.
   Si el dedo se desliza, la página se desplaza como siempre. */
const MENUS = [['lsMenu', () => setMenu(false)], ['sizeMenu', () => setSizeMenu(false)], ['verMenu', () => setVerMenu(false)],
  ['ttsRates', () => setRateMenu(false)], ['ttsVoices', () => setVoiceMenu(false)]];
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
''')

# ---------- la nota en Lectura ----------
rep('''const lvStOpen = new Set(), lvNtOpen = new Set();       /* versículos con sus estudios o su nota a la vista (se conservan al redibujar) */''',
    '''const lvStOpen = new Set(), lvNtOpen = new Set();       /* versículos con sus estudios o su nota a la vista (se conservan al redibujar) */
const rdNtOpen = new Set();                             /* en Lectura: versículos con su nota a la vista */''')
rep('''  } else if (e.classList.contains('rd-v')) {
    let w = e.querySelector(':scope > .rd-ntw');
    if (n && e.dataset.ver === (rdTwo() ? 'rv' : mainVer())) {   /* el ✎, solo en la primera columna */
      if (!w) {
        w = el('span', 'rd-ntw'); const a = el('a', 'rd-nt', '✎');
        a.href = '#'; a.setAttribute('role', 'button'); a.dataset.v = e.dataset.v; a.dataset.e = e.dataset.e;
        a.setAttribute('aria-label', 'Tu nota en ' + refText(+e.dataset.v, +e.dataset.e - +e.dataset.v));
        w.append('\\u00a0', a); e.append(w);
      }
    } else if (w) w.remove();
  }''', '''  } else if (e.classList.contains('rd-v')) {
    let w = e.querySelector(':scope > .rd-ntw');
    const first = e.dataset.ver === (rdTwo() ? 'rv' : mainVer()), ref = refText(+e.dataset.v, +e.dataset.e - +e.dataset.v);
    if (!n) rdNtOpen.delete(v);
    if (n && first) {                                   /* el ✎, solo en la primera columna */
      if (!w) {
        w = el('span', 'rd-ntw'); const a = el('a', 'rd-nt', '✎');
        a.href = '#'; a.setAttribute('role', 'button'); a.dataset.v = e.dataset.v; a.dataset.e = e.dataset.e;
        a.setAttribute('aria-label', 'Tu nota en ' + ref);
        w.append('\\u00a0', a); e.append(w);
      }
      w.querySelector('.rd-nt').setAttribute('aria-expanded', String(rdNtOpen.has(v)));
    } else if (w) w.remove();
    let np = e.nextElementSibling;                      /* su nota, debajo del versículo, si se pidió verla */
    if (np && !np.classList.contains('rd-ntp')) np = null;
    if (n && first && rdNtOpen.has(v)) {
      if (!np) { np = rdNotePanel(v, +e.dataset.e); e.after(np); }
      if (tag) np.dataset.mk = tag; else delete np.dataset.mk;
      const nt = np.querySelector('.lv-nt'); if (nt.textContent !== n) nt.textContent = n;
      np.querySelector('.rd-note').setAttribute('aria-label', 'Tu nota en ' + ref + ': ' + n + ' (toca para cambiarla)');
    } else if (np) np.remove();
  }''')
rep('''function lvNotePanel(v) {''', '''function rdNotePanel(v, e) {                            /* Lectura: la nota debajo del versículo, como en Estudio (tocarla la cambia; × la oculta) */
  const p = el('span', 'rd-ntp'), bx = el('span', 'rd-nbx'), b = el('button', 'rd-note'), x = el('button', 'rd-npx');
  p.dataset.v = String(v);
  b.type = 'button'; b.dataset.v = String(v); b.dataset.e = String(e); b.title = 'Toca para cambiar la nota';
  b.append(el('span', 'lv-ni', '✎'), el('span', 'lv-nt'));
  x.type = 'button'; x.dataset.v = String(v); x.innerHTML = XI_SVG; x.setAttribute('aria-label', 'Ocultar la nota'); x.title = 'Ocultar la nota';
  bx.append(b, x); p.append(bx);
  return p;
}
function lvNotePanel(v) {''')
rep('''  $('listBody').addEventListener('click', (e) => {     /* Lectura: tocar un versículo (su número, su texto o su ✎) abre su hoja */
    const t = e.target; if (!t || !t.closest) return;
    const b = t.closest('.rd-n, .rd-cn, .rd-nt'), sp = b ? b.closest('.rd-v[data-v]') : t.closest('.rd-v[data-v]');
    if (!sp || e.defaultPrevented) return;
    const nt = !!b && b.classList.contains('rd-nt');''', '''  $('listBody').addEventListener('click', (e) => {     /* Lectura: tocar un versículo (su número o su texto) abre su hoja; su ✎ muestra u oculta su nota */
    const t = e.target; if (!t || !t.closest) return;
    const q = t.closest('.rd-ntp .rd-note, .rd-ntp .rd-npx');
    if (q) {                                            /* la nota de abajo: tocarla la cambia; su × la oculta */
      e.preventDefault();
      const v = +q.dataset.v;
      if (q.classList.contains('rd-npx')) {
        rdNtOpen.delete(v); mkPaintV(v);
        const a = $('listBody').querySelector('.rd-v[data-v="' + v + '"] .rd-nt'); if (a) a.focus({ preventScroll: true });
      } else rdSheetOpen(v, +q.dataset.e, $('listBody').querySelector('.rd-v[data-v="' + v + '"]'), true, { ctx: 'rd', mk: true });
      return;
    }
    const b = t.closest('.rd-n, .rd-cn, .rd-nt'), sp = b ? b.closest('.rd-v[data-v]') : t.closest('.rd-v[data-v]');
    if (!sp || e.defaultPrevented) return;
    const nt = !!b && b.classList.contains('rd-nt');
    if (nt) {                                           /* el ✎: la nota, ahí mismo (para cambiarla, se toca la nota) */
      e.preventDefault();
      const v = +sp.dataset.v;
      if (rdNtOpen.has(v)) rdNtOpen.delete(v); else rdNtOpen.add(v);
      mkPaintV(v);
      return;
    }''')
# la hoja del versículo no repite la nota que ya se ve debajo (como en Estudio)
rep('''    if (hg.querySelector(':scope > .lv-stp')) $('rdsIn').hidden = true;   /* ni en qué estudios está */
  }''', '''    if (hg.querySelector(':scope > .lv-stp')) $('rdsIn').hidden = true;   /* ni en qué estudios está */
  }
  if (ctx === 'rd' && rd.on && !o.mk && !note && $('listBody').querySelector('.rd-ntp[data-v="' + v + '"]')) {   /* en Lectura, su nota ya se ve debajo */
    $('rdsNote').hidden = true; const nb = $('rdsNoteBtn'); nb.hidden = false; nb.querySelector('span').textContent = 'Editar la nota';
  }''')

# ---------- novedades ----------
rep('''  id: '2026-12-01.3', fecha: '1 de diciembre de 2026',''', '''  id: '2026-12-02.1', fecha: '2 de diciembre de 2026',''')
rep(''' en Estudio, junto a «Griego», el lápiz muestra tu nota y el ícono de estudio, en cuáles está el versículo. El «+» agrega color, nota o estudio.']''',
    ''' en Estudio, junto a «Griego», el lápiz muestra tu nota y el ícono de estudio, en cuáles está el versículo; en Lectura, el ✎ muestra tu nota. El «+» agrega color, nota o estudio.']''')

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
