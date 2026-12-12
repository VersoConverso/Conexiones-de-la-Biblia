"""v118 parte 3 (Filtros): barra fija también en Estudio, embudo con número junto al ⋮, hoja de filtros desde abajo y chips de filtros activos.
Los controles de siempre (#lsort, #votes, #kinds, #lsBook, resetFilters) siguen siendo los que filtran; la hoja solo los maneja."""
import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    if s.count(a) != n: sys.exit('NO ENCONTRADO (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)

FUN = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 5h16l-6 7.5V19l-4-2v-4.5z"/></svg>'
# 1. la barra fija también en Estudio
rep("on = has && (rd.on || !rd.headSeen);   /* v118: en Lectura, siempre */\n  run.hidden = !on;\n  document.body.classList.toggle('rd-fix', on && rd.on);",
    "on = has;   /* v118: siempre, en Lectura y en Estudio */\n  run.hidden = !on;\n  document.body.classList.toggle('rd-fix', on);")
# 2. el embudo junto al ⋮ y los chips de filtros activos debajo de la barra
rep('            <span class="menu" id="rdMenuBox">',
    '            <button class="btn rd-flt" type="button" id="rdFlt" aria-haspopup="dialog" aria-controls="fltSh" aria-label="Filtros" title="Filtros">' + FUN + '<span class="rd-fltn" id="rdFltN" aria-hidden="true" hidden></span></button>\n            <span class="menu" id="rdMenuBox">')
L = s.index('id="rdRun"'); E = s.index('\n        </div>', L)
s = s[:E] + '\n        </div>\n        <div class="flt-chips" id="fltChips" hidden></div>' + s[E + len('\n        </div>'):]
# 3. la hoja
rep('<dialog class="rds" id="rdSheet" aria-labelledby="rdsTitle">',
'''<dialog class="rds fsh" id="fltSh" aria-labelledby="fshT">
  <div class="fsh-top"><span class="fsh-grab" aria-hidden="true"></span><h2 id="fshT">Filtros</h2></div>
  <p class="fsh-l" id="fshSortL">Ordenar por</p>
  <div class="fsh-seg" id="fshSort" role="radiogroup" aria-labelledby="fshSortL"><button type="button" role="radio" data-v="votos">Votos</button><button type="button" role="radio" data-v="orden">Bíblico</button><button type="button" role="radio" data-v="relacion">Relación</button></div>
  <p class="fsh-l" id="fshVotL">Votos mínimos</p>
  <div class="fsh-seg" id="fshVot" role="radiogroup" aria-labelledby="fshVotL"><button type="button" role="radio" data-i="0">1+</button><button type="button" role="radio" data-i="2">3+</button><button type="button" role="radio" data-i="4">5+</button><button type="button" role="radio" data-i="7">10+</button></div>
  <div id="fshKindBox"><p class="fsh-l"><span id="fshKindL">Relación</span><button class="fsh-i" type="button" id="fshKindI" aria-label="Qué significa cada relación" title="Qué significa cada relación">i</button></p>
  <div class="fsh-row" id="fshKind" role="group" aria-labelledby="fshKindL"></div></div>
  <p class="fsh-l" id="fshBookL">Libros</p>
  <div class="fsh-row" id="fshBook" role="group" aria-labelledby="fshBookL"></div>
  <div class="fsh-foot"><button class="btn" type="button" id="fshClr">Limpiar</button><button class="btn fsh-go" type="button" id="fshGo">Ver resultados</button></div>
</dialog>
<dialog class="rds" id="rdSheet" aria-labelledby="rdsTitle">''')
# 4. al pintar el número de filtros: también el embudo, los chips y la hoja
rep("  $('fltBtn').title = n ? (n === 1 ? 'Hay 1 filtro activo' : 'Hay ' + n + ' filtros activos') : 'Votos mínimos, relación y libros';\n}",
    "  $('fltBtn').title = n ? (n === 1 ? 'Hay 1 filtro activo' : 'Hay ' + n + ' filtros activos') : 'Votos mínimos, relación y libros';\n  fshSyncAll(n);\n}")
# 5. funciones
rep("/* la × del buscador solo aparece cuando hay texto */\nfunction syncClear()",
r"""/* ---------- v118: filtros en una hoja desde abajo ----------
   El embudo de la barra (con el número de filtros activos) la abre; los cambios se ven al momento en la lista.
   Debajo de la barra, un chip por filtro activo; su × lo quita. */
const FSH_BOOKS = [['all', 'Toda la Biblia'], ['g:at', 'AT'], ['g:nt', 'NT'], ['g:evan', 'Evangelios']];
function fshKindsText() {                              /* «Sin temáticas» o «Solo citas y paralelos» */
  const off = KINDS.filter((k) => !state.kinds[k.id]), on = KINDS.filter((k) => state.kinds[k.id]);
  return off.length === 1 ? 'Sin ' + off[0].plural : 'Solo ' + joinY(on.map((k) => k.plural));
}
function fshSyncAll(n) {
  const fb = $('rdFlt'); if (!fb) return;
  const c = $('rdFltN'); c.textContent = n ? String(n) : ''; c.hidden = !n;
  const lab = n ? 'Filtros (' + (n === 1 ? '1 activo' : n + ' activos') + ')' : 'Filtros';
  fb.setAttribute('aria-label', lab); fb.title = lab;
  const box = $('fltChips'); box.textContent = '';
  const chip = (t, f, lab2) => { const b = el('button', 'flt-chip'); b.type = 'button'; b.append(el('span', null, t), el('i', null, '×')); b.setAttribute('aria-label', 'Quitar el filtro: ' + (lab2 || t)); b.addEventListener('click', f); box.append(b); };
  if (state.minIdx !== DEFAULTS.minIdx) chip('Votos ' + minVotes() + '+', () => fshVotes(DEFAULTS.minIdx), minVotes() + ' votos o más');
  if (tipState === 'ready' && !state.kinds.every(Boolean)) chip(fshKindsText(), () => { state.kinds.fill(true); renderKinds(); refreshView(); });
  if (ls.book !== 'all') chip(bookLabel(ls.book), () => fshBook('all'));
  box.hidden = !n;
  if ($('fltSh').open) fshSync();
}
function fshVotes(i) { state.minIdx = i; $('votes').value = String(i); renderPlotHead(); refreshView(); }
function fshBook(k) { const sb = $('lsBook'); ls.book = k; if ([...sb.options].some((o) => o.value === k)) sb.value = k; renderLista(); }
function fshSync() {
  for (const b of $('fshSort').children) b.setAttribute('aria-checked', String(b.dataset.v === ls.sort));
  for (const b of $('fshVot').children) b.setAttribute('aria-checked', String(+b.dataset.i === state.minIdx));
  const kb = $('fshKind'); kb.textContent = ''; $('fshKindBox').hidden = tipState !== 'ready';
  for (const k of KINDS) {
    const b = el('button', 'fsh-c'); b.type = 'button'; b.dataset.k = String(k.id); b.setAttribute('aria-pressed', String(state.kinds[k.id]));
    b.title = k.name + ': ' + k.txt;
    if (k.tag) b.append(el('span', 'km k' + k.id));
    b.append(el('span', null, k.name), el('small', null, fmt(kindCounts[k.id])));
    kb.append(b);
  }
  const sb = $('lsBook'), opt = (v) => [...sb.options].find((o) => o.value === v), num = (o) => { const m = o && /\((\d[\d\s.,]*)\)\s*$/.exec(o.textContent); return m ? m[1] : ''; };
  const bb = $('fshBook'); bb.textContent = '';
  for (const [v, name] of FSH_BOOKS) {
    const o = opt(v); if (!o && ls.book !== v) continue;
    const b = el('button', 'fsh-c'); b.type = 'button'; b.dataset.b = v; b.setAttribute('aria-pressed', String(ls.book === v));
    b.append(el('span', null, name)); const nn = num(o); if (nn) b.append(el('small', null, nn));
    bb.append(b);
  }
  const other = !FSH_BOOKS.some(([v]) => v === ls.book);   /* otro libro o sección: el chip «Elegir libros…» lo dice y queda marcado */
  const wrap = el('label', 'fsh-c fsh-sel'); wrap.setAttribute('aria-pressed', String(other));
  const sel = sb.cloneNode(true); sel.removeAttribute('id'); sel.value = ls.book;
  const first = new Option('Elegir libros…', ''); sel.insertBefore(first, sel.firstChild); if (!other) sel.value = '';
  wrap.append(el('span', null, other ? bookLabel(ls.book) : 'Elegir libros…'), sel);
  sel.setAttribute('aria-label', 'Elegir libros');
  sel.addEventListener('change', () => { if (sel.value) fshBook(sel.value); });
  bb.append(wrap);
  const n = ls.cur && ls.cur.items ? ls.cur.items.length : 0;
  $('fshGo').textContent = n === 1 ? 'Ver 1 resultado' : 'Ver ' + fmt(n) + ' resultados';
  $('fshClr').disabled = !activeFilters();
}
function fshOpen() {
  const d = $('fltSh'); setMenu(false); hideVtip(); fshSync();
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
}
function fshClose() { const d = $('fltSh'); d.style.transform = ''; if (d.close) d.close(); else d.removeAttribute('open'); }
function wireFsh() {
  const d = $('fltSh');
  $('rdFlt').addEventListener('click', fshOpen);
  $('fshGo').addEventListener('click', () => { fshClose(); scrollToResults(); });
  $('fshClr').addEventListener('click', () => { resetFilters(); fshSync(); });
  $('fshKindI').addEventListener('click', () => { fshClose(); openSources(); });
  $('fshSort').addEventListener('click', (e) => { const b = e.target.closest('button'); if (!b || b.dataset.v === ls.sort) return; $('lsort').value = b.dataset.v; $('lsort').dispatchEvent(new Event('change')); fshSync(); });
  $('fshVot').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) fshVotes(+b.dataset.i); });
  $('fshKind').addEventListener('click', (e) => { const b = e.target.closest('.fsh-c'); if (!b) return; const r = $('kinds').querySelector('.chip[data-k="' + b.dataset.k + '"]'); if (r) r.click(); fshSync(); });
  $('fshBook').addEventListener('click', (e) => { const b = e.target.closest('button.fsh-c'); if (b) fshBook(b.dataset.b); });
  d.addEventListener('click', (e) => { if (e.target === d) fshClose(); });      /* tocar fuera: se cierra */
  let y0 = null, dy = 0;                                 /* deslizar hacia abajo desde arriba de la hoja: se cierra */
  const top = d.querySelector('.fsh-top');
  top.addEventListener('touchstart', (e) => { y0 = e.touches[0].clientY; dy = 0; d.style.transition = 'none'; }, { passive: true });
  top.addEventListener('touchmove', (e) => { if (y0 == null) return; dy = Math.max(0, e.touches[0].clientY - y0); d.style.transform = 'translateY(' + dy + 'px)'; }, { passive: true });
  const end = () => { if (y0 == null) return; y0 = null; d.style.transition = ''; if (dy > 80) fshClose(); else d.style.transform = ''; };
  top.addEventListener('touchend', end); top.addEventListener('touchcancel', end);
}
/* la × del buscador solo aparece cuando hay texto */
function syncClear()""")
rep("  $('fltReset').addEventListener('click', resetFilters);\n", "  $('fltReset').addEventListener('click', resetFilters);\n  wireFsh();\n")
# 6. CSS
rep("body.rd-fix .rd-run { margin-bottom: 0; }",
r"""body.rd-fix .rd-run { margin-bottom: 0; }
body.rd-fix .toolbar.flot .ord-row, body.rd-fix .toolbar.flot #fltBox { display: none !important; }   /* v118: los filtros, en la hoja del embudo */
body.rd-fix:not(.rd-on) #lsMenuBtn { visibility: hidden; }   /* el ⋮ ya está en la barra */
body:not(.ord-on) #rdFlt, body.rd-on #rdFlt { display: none; }
.rd-run-b #rdFlt { position: relative; }
#rdFlt svg { width: 22px; height: 22px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linejoin: round; }
.rd-fltn { position: absolute; top: 1px; right: -1px; min-width: 17px; height: 17px; padding: 0 4px; box-sizing: border-box; border-radius: 9px; background: var(--ink); color: var(--surface); font: 700 11px/17px var(--font-body); text-align: center; }
.rd-fltn[hidden], .flt-chips[hidden] { display: none; }
body:not(.ord-on) .flt-chips, body.rd-on .flt-chips { display: none; }
.flt-chips { display: flex; flex-wrap: wrap; gap: 6px; padding: 8px 12px 6px; }
.flt-chip { display: inline-flex; align-items: center; gap: 4px; height: 30px; padding: 0 6px 0 12px; border: 0; border-radius: 15px; background: var(--grid); color: var(--ink); font: 500 13px/1 var(--font-body); cursor: pointer; }
.flt-chip i { font-style: normal; font-size: 17px; line-height: 1; opacity: 0.6; padding: 0 3px; }
.fsh { padding: 6px 16px 16px; }
.fsh-top { margin: -6px -16px 2px; padding: 8px 16px 2px; touch-action: none; }
.fsh-grab { display: block; width: 38px; height: 4px; margin: 0 auto 10px; border-radius: 2px; background: var(--ink-2); opacity: 0.4; }
.fsh h2 { margin: 0; font: 700 18px/1.2 var(--font-body); }
.fsh-l { display: flex; align-items: center; gap: 6px; margin: 14px 0 6px; color: var(--ink-2); font: 600 12px/1.2 var(--font-body); letter-spacing: 0.04em; text-transform: uppercase; }
.fsh-i { display: inline-grid; place-items: center; width: 22px; height: 22px; padding: 0; border: 1.5px solid var(--ink-2); border-radius: 50%; background: none; color: var(--ink-2); font: 700 11px/1 var(--font-body); text-transform: none; cursor: pointer; }
.fsh-seg { display: flex; gap: 2px; padding: 3px; border-radius: 12px; background: var(--grid); }
.fsh-seg button { flex: 1; min-width: 0; height: 36px; padding: 0 2px; border: 0; border-radius: 9px; background: none; color: var(--ink); font: 500 14px/1 var(--font-body); white-space: nowrap; cursor: pointer; }
.fsh-seg button[aria-checked="true"] { background: var(--surface); font-weight: 700; box-shadow: 0 1px 3px rgba(0, 0, 0, 0.25); }
.fsh-row { display: flex; flex-wrap: wrap; gap: 7px; }
.fsh-c { position: relative; display: inline-flex; align-items: center; gap: 6px; height: 36px; padding: 0 13px; border: 1.5px solid var(--grid); border-radius: 18px; background: none; color: var(--ink); font: 500 14px/1 var(--font-body); cursor: pointer; }
.fsh-c[aria-pressed="true"] { border-color: var(--ink); background: var(--ink); color: var(--surface); }
.fsh-c small { font-size: 12.5px; opacity: 0.65; }
.fsh-c .km { flex: none; width: 16px; height: 9px; border: 1.5px solid currentColor; border-radius: 999px; box-sizing: border-box; }
.fsh-c .km.k3, .fsh-c .km.k2 { background: currentColor; }
.fsh-c .km.k1 { border-style: dashed; }
.fsh-sel select { position: absolute; inset: 0; width: 100%; height: 100%; opacity: 0; cursor: pointer; font-size: 16px; }
.fsh-foot { display: flex; gap: 10px; margin-top: 18px; }
.fsh-foot .btn { height: 46px; border: 0; border-radius: 23px; font: 600 15px/1 var(--font-body); }
#fshClr { flex: 0 0 30%; background: var(--grid); color: var(--ink); }
#fshClr:disabled { opacity: 0.5; }
.fsh-go { flex: 1; background: var(--ink); color: var(--surface); }""")
rep('@media (prefers-reduced-motion: reduce) { .rd-run-q, .rd-chap { transition: none; } }', '@media (prefers-reduced-motion: reduce) { .rd-run-q, .rd-chap { transition: none; } }\n@media (max-width: 360px) { body.ord-on .rd-run-b .rdm-mk { display: none; } }   /* v118: con el embudo, en pantallas angostas el + sale de la barra (está en la hoja del versículo) */')
open(p, 'w', encoding='utf-8').write(s)
print('ok')
