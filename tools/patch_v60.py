r"""v60: la hoja de un versículo se cierra deslizando hacia abajo su barrita (o su encabezado, que queda fijo arriba al
desplazarla); el «+» (y tocar una nota para cambiarla) abre solo los colores, «Escribir una nota» y «Agregar a un estudio»."""
import os
W = '..'
s = open(f'{W}/index.v59_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

# ================= el encabezado de la hoja: fijo arriba y se desliza hacia abajo para cerrar =================
rep('''  <div class="rds-grab" aria-hidden="true"></div>
  <div class="rds-head"><button class="btn rds-back"''', '''  <div class="rds-top" title="Desliza hacia abajo para cerrar">
  <div class="rds-grab" aria-hidden="true"></div>
  <div class="rds-head"><button class="btn rds-back"''')
rep('''<path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg></button></div>
  <p class="rds-meta" id="rdsMeta" hidden></p>''', '''<path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg></button></div>
  </div>
  <p class="rds-meta" id="rdsMeta" hidden></p>''')
rep('''.rds::backdrop { background: rgba(0, 0, 0, 0.4); }''',
    '''.rds::backdrop { background: rgba(0, 0, 0, 0.4); opacity: calc(1 - var(--rds-drag, 0)); }   /* se aclara al deslizar la hoja hacia abajo */
.rds { scroll-padding-top: 66px; }                     /* lo que se enfoca no queda debajo del encabezado fijo */
.rds-top { position: sticky; top: -6px; z-index: 2; margin: -6px -16px 0; padding: 6px 16px 6px; background: var(--surface); touch-action: none; -webkit-user-select: none; user-select: none; cursor: grab; }
.rds-top:active { cursor: grabbing; }
.rds.scrolled .rds-top { box-shadow: 0 1px 0 var(--grid); }
.rds.mk-only :is(#rdsMeta, #rdsTxt, #rdsStudy, .rds-acts, .rds-sec) { display: none; }   /* el «+»: solo colores, nota y estudio */''')

# ================= el «+»: solo lo tuyo =================
rep('''function mkSheetOpen(v, note) {                        /* el versículo que se estudia (su «+», su nota, su texto o su cita) */
  const g = $('listBody').querySelector('.ls-grp[data-v="' + v + '"]');
  rdSheetOpen(v, v, null, note, { ctx: 'head', tts: g ? g.querySelector('.ls-vt[data-v]') : null });''',
    '''function mkSheetOpen(v, note, mk) {                    /* el versículo que se estudia (su «+», su nota, su texto o su cita); mk: solo colores, nota y estudio */
  const g = $('listBody').querySelector('.ls-grp[data-v="' + v + '"]');
  rdSheetOpen(v, v, null, note, { ctx: 'head', tts: g ? g.querySelector('.ls-vt[data-v]') : null, mk: !!mk });''')
rep('''  const mk = t.closest('.lv-mk, .lv-note'); if (mk) { mkSheetOpen(+mk.dataset.v, mk.classList.contains('lv-note')); return; }''',
    '''  const mk = t.closest('.lv-mk, .lv-note'); if (mk) { mkSheetOpen(+mk.dataset.v, mk.classList.contains('lv-note'), true); return; }   /* el «+» y la nota: solo lo tuyo */''')
rep('''  rdsCur = { v, e, span, ctx, tts: o.tts || span || null, meta: o.meta || '' };''',
    '''  rdsCur = { v, e, span, ctx, tts: o.tts || span || null, meta: o.meta || '' };
  d.classList.toggle('mk-only', !!o.mk);''')
rep('''    rdSheetOpen(+sp.dataset.v, +sp.dataset.e, sp, nt, { ctx: 'rd' });''',
    '''    rdSheetOpen(+sp.dataset.v, +sp.dataset.e, sp, nt, { ctx: 'rd', mk: nt });   /* su ✎: solo colores, nota y estudio */''')
rep('''      if (ev.target.closest && ev.target.closest('.mkl-nt')) { rdSheetOpen(v, v, null, true, { ctx: 'in' }); return; }   /* tocar la nota la edita */''',
    '''      if (ev.target.closest && ev.target.closest('.mkl-nt')) { rdSheetOpen(v, v, null, true, { ctx: 'in', mk: true }); return; }   /* tocar la nota la edita */''')

# ================= deslizar para cerrar =================
rep('''function rdsCloseAll() {''', '''/* la barrita (o el encabezado) de la hoja: deslizarla hacia abajo la cierra; si no se baja lo suficiente, regresa */
function wireSheetDrag() {
  const d = $('rdSheet'), top = d.querySelector('.rds-top');
  let id = null, y0 = 0, dy = 0, pts = [];
  const reset = () => { d.style.transition = ''; d.style.transform = ''; d.style.removeProperty('--rds-drag'); };
  top.addEventListener('pointerdown', (e) => {
    if (id !== null || (e.pointerType === 'mouse' && e.button !== 0) || e.target.closest('button, a, input, textarea')) return;   /* «×» y «‹» siguen siendo botones */
    id = e.pointerId; y0 = e.clientY; dy = 0; pts = [[e.timeStamp, e.clientY]];
    try { top.setPointerCapture(id); } catch (_) { /* sin captura */ }
    d.style.transition = 'none';
  });
  top.addEventListener('pointermove', (e) => {
    if (e.pointerId !== id) return;
    dy = Math.max(0, e.clientY - y0);
    d.style.transform = dy ? 'translateY(' + dy + 'px)' : '';
    d.style.setProperty('--rds-drag', String(Math.min(1, dy / Math.max(1, d.offsetHeight))));
    pts.push([e.timeStamp, e.clientY]); if (pts.length > 5) pts.shift();
  });
  const end = (e) => {
    if (e.pointerId !== id) return;
    id = null;
    const a = pts[0], b = pts[pts.length - 1], vel = b[0] > a[0] ? (b[1] - a[1]) / (b[0] - a[0]) : 0, h = d.offsetHeight;   /* px/ms */
    if (e.type === 'pointerup' && (dy > Math.min(140, h * 0.3) || (vel > 0.5 && dy > 24))) {   /* lo bastante abajo, o un tirón rápido: se cierra */
      d.style.transition = 'transform .18s ease-in'; d.style.transform = 'translateY(' + (h + 24) + 'px)'; d.style.setProperty('--rds-drag', '1');
      setTimeout(() => { rdSheetClose(); reset(); }, 180);
    } else if (dy) {
      d.style.transition = 'transform .2s ease-out'; d.style.transform = ''; d.style.removeProperty('--rds-drag');
      setTimeout(reset, 220);
    } else reset();
  };
  top.addEventListener('pointerup', end);
  top.addEventListener('pointercancel', end);
  d.addEventListener('scroll', () => d.classList.toggle('scrolled', d.scrollTop > 2), { passive: true });   /* una línea bajo el encabezado fijo */
}
function rdsCloseAll() {''')
rep('''  $('rdsClose').addEventListener('click', rdSheetClose);''',
    '''  $('rdsClose').addEventListener('click', rdSheetClose);
  wireSheetDrag();''')

rep('''  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
  d.scrollTop = 0;''', '''  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
  d.scrollTop = 0; d.classList.remove('scrolled');''')

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
