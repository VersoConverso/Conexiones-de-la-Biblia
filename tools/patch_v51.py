"""v51: notas y marcadores.
- Cada versículo puede llevar un color (amarillo, verde, azul, rosa o morado) y una nota. En Lectura se marcan desde la hoja
  del versículo (al tocar su número); en Estudio, con el marcador junto a la cita. El color tiñe el texto; la nota se ve
  debajo del versículo en Estudio y con ✎ en Lectura; en las referencias, un punto del color.
- «Mis notas y marcadores» (menú ⋮ y al abrir la página): búsqueda, filtro por color o «Con nota», orden bíblico o recientes;
  tocar uno lleva a él. Copia de seguridad: guardar (archivo) y recuperar.
Se guarda en el dispositivo (localStorage)."""
W = '..'
s = open(f'{W}/index.v50_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

# ---------- colores ----------
rep('''  --focus: #257de0;
''', '''  --focus: #257de0;
  --mk-amarillo: rgba(255, 205, 0, 0.32); --mk-verde: rgba(46, 180, 85, 0.22); --mk-azul: rgba(47, 128, 237, 0.18); --mk-rosa: rgba(230, 70, 125, 0.17); --mk-morado: rgba(142, 92, 217, 0.18);
  --mkc-amarillo: #e2b400; --mkc-verde: #2ea44f; --mkc-azul: #2f80ed; --mkc-rosa: #e0457b; --mkc-morado: #8e5cd9;
''')
rep('''  --focus: #338ced;
''', '''  --focus: #338ced;
  --mk-amarillo: rgba(255, 205, 0, 0.24); --mk-verde: rgba(46, 180, 85, 0.27); --mk-azul: rgba(70, 150, 255, 0.28); --mk-rosa: rgba(240, 90, 140, 0.26); --mk-morado: rgba(160, 110, 235, 0.28);
''', 2)

# ---------- estilos ----------
rep('''.rds-wg { font-size: 13px; color: var(--ink-2); }''', '''.rds-wg { font-size: 13px; color: var(--ink-2); }
/* ---------- notas y marcadores ---------- */
[data-mk="amarillo"] { --mkt: var(--mk-amarillo); --mkc: var(--mkc-amarillo); }
[data-mk="verde"] { --mkt: var(--mk-verde); --mkc: var(--mkc-verde); }
[data-mk="azul"] { --mkt: var(--mk-azul); --mkc: var(--mkc-azul); }
[data-mk="rosa"] { --mkt: var(--mk-rosa); --mkc: var(--mkc-rosa); }
[data-mk="morado"] { --mkt: var(--mk-morado); --mkc: var(--mkc-morado); }
[data-mk="nota"] { --mkt: transparent; --mkc: var(--ink-2); }
.rd-v[data-mk] { background: var(--mkt); border-radius: 3px; -webkit-box-decoration-break: clone; box-decoration-break: clone; }
.lv-head[data-mk] .lv-vt, .lv-head[data-mk] .lv-vt2, .lv-pin[data-mk] .lv-pt { background: var(--mkt); box-shadow: 0 0 0 4px var(--mkt); }
a.lv-go[data-mk] .lv-rv > span::after { content: ""; display: inline-block; width: 8px; height: 8px; margin-left: 5px; border-radius: 50%; background: var(--mkc); vertical-align: 0.08em; }
.lv-mk { flex: none; display: grid; place-items: center; width: 30px; height: 26px; padding: 0; border: 0; border-radius: 6px; background: none; color: var(--ink-2); cursor: pointer; }
.lv-mk:hover { background: var(--grid); color: var(--ink); }
.lv-mk svg { width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linejoin: round; }
.lv-head[data-mk] .lv-mk svg, .lv-pin[data-mk] .lv-mk svg { fill: var(--mkc); stroke: var(--mkc); }
.lv-note { display: flex; gap: 6px; width: 100%; max-width: 860px; margin: 10px 0 0; padding: 6px 10px; border: 0; border-left: 3px solid var(--mkc, var(--axis)); border-radius: 0 6px 6px 0; background: var(--grid); color: var(--ink); font: 400 calc(14px * var(--fsr)) / 1.45 var(--font-body); text-align: left; cursor: pointer; }
.lv-ni { flex: none; color: var(--ink-2); }
.lv-nt { display: -webkit-box; -webkit-line-clamp: 4; -webkit-box-orient: vertical; overflow: hidden; white-space: pre-wrap; overflow-wrap: anywhere; }
.rd-nt { padding: 4px 2px; border-radius: 4px; color: var(--ink-2); font: 600 0.8em/1 var(--font-body); text-decoration: none; cursor: pointer; }
.rd-nt:hover { color: var(--ink); background: var(--grid); }
.rds-mk { margin: 12px 0 2px; }
.mk-row { display: flex; flex-wrap: wrap; gap: 8px; }
.mk-b { display: grid; place-items: center; width: 42px; height: 42px; padding: 0; border: 1px solid var(--axis); border-radius: 50%; background: var(--surface); cursor: pointer; }
.mk-b:hover { background: var(--grid); }
.mk-b[aria-pressed="true"] { border: 2px solid var(--ink); }
.mk-b svg { width: 20px; height: 20px; fill: none; stroke: var(--ink-2); stroke-width: 2; stroke-linecap: round; }
.mk-b:disabled { opacity: 0.4; cursor: default; }
.mk-b:disabled:hover { background: var(--surface); }
.mk-dot { display: inline-block; flex: none; width: 10px; height: 10px; border-radius: 50%; background: var(--mkc); }
.mk-b .mk-dot { width: 28px; height: 28px; }
.mk-nb { display: inline-flex; align-items: center; gap: 7px; height: 40px; margin-top: 10px; border-radius: 10px; font-weight: 600; }
.mk-nb[hidden] { display: none; }
.mk-nb svg, .mkl-bk svg { width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linejoin: round; stroke-linecap: round; }
.mk-note { display: block; width: 100%; min-height: 90px; margin-top: 10px; padding: 10px 12px; border: 1px solid var(--axis); border-radius: 10px; background: var(--surface); color: var(--ink); font: 400 16px/1.45 var(--font-body); resize: vertical; }
.mk-note[hidden] { display: none; }
.mk-note:focus { outline: 2px solid var(--focus); outline-offset: 1px; }
.mk-st { min-height: 1.3em; margin: 4px 2px 0; color: var(--ink-2); font-size: 12.5px; }
.mk-note[hidden] + .mk-st { min-height: 0; margin: 0; }   /* sin el cuadro de la nota, no ocupa lugar */
.rds.mk-only .rds-acts, .rds.mk-only .rds-sec { display: none; }
.mkl .src-body { padding-top: 12px; }
.mkl-tools { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.mkl-tools input { flex: 1 1 180px; min-width: 0; height: 40px; padding: 0 10px; border: 1px solid var(--axis); border-radius: 8px; background: var(--surface); color: var(--ink); font: inherit; font-size: 16px; }
.mkl-tools select { flex: none; width: auto; height: 40px; padding: 0 8px; border: 1px solid var(--axis); border-radius: 8px; background: var(--surface); color: var(--ink); font: inherit; font-size: 14px; }
.mkl-f { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
.mkl-f button { display: inline-flex; align-items: center; gap: 6px; height: 34px; padding: 0 12px; border: 1px solid var(--axis); border-radius: 17px; background: var(--surface); color: var(--ink); font: inherit; font-size: 13.5px; cursor: pointer; }
.mkl-f button[aria-pressed="true"] { border-color: var(--ink); background: var(--ink); color: var(--surface); }
.src-body .mkl-n { margin: 12px 0 4px; color: var(--ink-2); font-size: 12.5px; }
.src-body .mkl-list { margin: 0; padding: 0; list-style: none; }
.src-body .mkl-list > li { margin: 0; border-top: 1px solid var(--grid); }
.mkl-it { display: block; padding: 10px 4px; color: inherit; text-decoration: none; border-radius: 6px; }
.mkl-it:hover { background: var(--grid); }
.mkl-h { display: flex; align-items: center; gap: 8px; font-size: 14.5px; }
.mkl-c { color: var(--ink-2); font-size: 12.5px; }
.mkl-t { display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; margin-top: 3px; font: 400 15px/1.42 var(--font-display); }
.mkl-nt { display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; margin-top: 5px; padding-left: 8px; border-left: 3px solid var(--mkc, var(--axis)); font-size: 14px; line-height: 1.45; white-space: pre-wrap; overflow-wrap: anywhere; }
.src-body .mkl-list > .mkl-empty { margin: 14px 0; color: var(--ink-2); font-size: 14px; list-style: none; border: 0 !important; }
.mkl-bk { margin-top: 18px; padding-top: 4px; border-top: 1px solid var(--grid); }
.mkl-bk .btn { display: inline-flex; align-items: center; gap: 7px; height: 40px; margin: 6px 8px 0 0; font-weight: 600; }''')

# ---------- marcado: la hoja del versículo ----------
MKSW = ''.join('<button type="button" class="mk-b" data-mk="%s" aria-pressed="false" aria-label="%s" title="%s"><span class="mk-dot"></span></button>' % (k, n, n)
               for k, n in [('amarillo', 'Amarillo'), ('verde', 'Verde'), ('azul', 'Azul'), ('rosa', 'Rosa'), ('morado', 'Morado')])
PENCIL = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 20l4.2-1 10-10-3.2-3.2-10 10z"/><path d="M13.6 6.2l3.2 3.2"/></svg>'
BOOKMARK = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 3.5h11v17l-5.5-4-5.5 4z"/></svg>'
rep('''  <div class="rds-head"><h2 id="rdsTitle"></h2><button class="btn rds-x" type="button" id="rdsClose" aria-label="Cerrar">×</button></div>''',
    '''  <div class="rds-head"><h2 id="rdsTitle"></h2><button class="btn rds-x" type="button" id="rdsClose" aria-label="Cerrar">×</button></div>
  <section class="rds-mk" aria-label="Marcador y nota">
    <div class="mk-row" id="rdsMk" role="group" aria-label="Color del marcador"><button type="button" class="mk-b" data-mk="" id="rdsMkNone" aria-label="Quitar el color" title="Quitar el color"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="7.5"/><path d="M6.8 17.2l10.4-10.4"/></svg></button>''' + MKSW + '''</div>
    <button class="btn mk-nb" type="button" id="rdsNoteBtn">''' + PENCIL + '''<span>Escribir una nota</span></button>
    <textarea class="mk-note" id="rdsNote" rows="3" placeholder="Tu nota sobre este versículo" aria-label="Tu nota" hidden></textarea>
    <p class="mk-st" id="rdsNoteSt" role="status"></p>
  </section>''')
rep('''                  <button type="button" role="menuitem" id="lsRep" data-rep>''', '''                  <button type="button" role="menuitem" id="lsMkList">''' + BOOKMARK + '''<span>Mis notas y marcadores</span></button>
                  <button type="button" role="menuitem" id="lsRep" data-rep>''')
rep('''<svg class="rs-a" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 5l7 7-7 7"/></svg></button>
    <section class="card news" id="news"''', '''<svg class="rs-a" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 5l7 7-7 7"/></svg></button>
    <button type="button" class="card resume" id="mkHome" hidden><span class="rs-l">Mis notas y marcadores</span><span class="rs-r" id="mkHomeN"></span><svg class="rs-a" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 5l7 7-7 7"/></svg></button>
    <section class="card news" id="news"''')
rep('''<dialog class="src rep" id="repDlg" aria-labelledby="repTitle">''', '''<dialog class="src mkl" id="mkList" aria-labelledby="mkTitle">
  <div class="src-head">
    <h2 id="mkTitle">Mis notas y marcadores</h2>
    <button class="src-x" type="button" id="mkX" aria-label="Cerrar">×</button>
  </div>
  <div class="src-body">
    <div class="mkl-tools">
      <input type="search" id="mkQ" placeholder="Buscar en tus notas" aria-label="Buscar en tus notas y marcadores" autocomplete="off" spellcheck="false">
      <select id="mkSort" aria-label="Ordenar"><option value="biblia">Orden bíblico</option><option value="fecha">Recientes</option></select>
    </div>
    <div class="mkl-f" id="mkF" role="group" aria-label="Mostrar"></div>
    <p class="mkl-n" id="mkN" role="status"></p>
    <ul class="mkl-list" id="mkUl"></ul>
    <section class="mkl-bk" aria-labelledby="mkBkH">
      <h3 id="mkBkH">Copia de seguridad</h3>
      <p>Tus notas y marcadores se guardan solo en este dispositivo. Guarda una copia para pasarlos a otro teléfono o por si se borran los datos del navegador.</p>
      <button class="btn" type="button" id="mkSave"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 4v11"/><path d="M7.5 10.5L12 15l4.5-4.5"/><path d="M5 19h14"/></svg><span>Guardar copia</span></button><button class="btn" type="button" id="mkLoadBtn"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 15V4"/><path d="M7.5 8.5L12 4l4.5 4.5"/><path d="M5 19h14"/></svg><span>Recuperar copia</span></button>
      <input type="file" id="mkFile" accept=".json,application/json" hidden>
    </section>
  </div>
</dialog>
<dialog class="src rep" id="repDlg" aria-labelledby="repTitle">''')

# ---------- Estudio: el marcador junto a la cita ----------
rep('''  hl.append(el('span', 'lv-hr', refText(v, 0)), ob);''', '''  const mk = el('button', 'lv-mk'); mk.type = 'button'; mk.dataset.v = String(v); mk.innerHTML = MK_ICON;
  mk.setAttribute('aria-label', 'Marcar o escribir una nota en ' + refText(v, 0)); mk.title = 'Marcador y nota';
  hl.append(el('span', 'lv-hr', refText(v, 0)), ob, mk);''')
rep('''  const t = e.target; if (!t || !t.closest || t.closest('.lv-pin')) return;   /* la copia fija del encabezado tiene su propio manejo */''',
    '''  const t = e.target; if (!t || !t.closest || t.closest('.lv-pin')) return;   /* la copia fija del encabezado tiene su propio manejo */
  const mk = t.closest('.lv-mk, .lv-note'); if (mk) { mkSheetOpen(+mk.dataset.v, mk.classList.contains('lv-note')); return; }''')
rep('''    const hd = p.nextElementSibling, b = e.target.closest('.og-btn, .ls-tog');
    const o = b && hd ? hd.querySelector(b.classList.contains('og-btn') ? '.og-btn' : '.ls-tog') : null;''',
    '''    const hd = p.nextElementSibling, b = e.target.closest('.og-btn, .ls-tog, .lv-mk');
    const o = b && hd ? hd.querySelector(b.classList.contains('og-btn') ? '.og-btn' : b.classList.contains('lv-mk') ? '.lv-mk' : '.ls-tog') : null;''')
rep('''    if (pin.nextElementSibling !== x) g.insertBefore(pin, x);   /* antes del encabezado: se fija justo cuando él llega a la barra */''',
    '''    if (pin.nextElementSibling !== x) g.insertBefore(pin, x);   /* antes del encabezado: se fija justo cuando él llega a la barra */
    if (x.dataset.mk) pin.dataset.mk = x.dataset.mk; else delete pin.dataset.mk;   /* con el color del marcador */''')

# ---------- Lectura: la hoja y el ✎ ----------
rep('''    const b = e.target.closest && e.target.closest('.rd-n, .rd-cn'); if (!b) return;
    if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;   /* con Ctrl o Cmd, el versículo en otra pestaña */
    e.preventDefault();
    rdSheetOpen(+b.dataset.v, +b.dataset.e, b.closest('.rd-v'));''', '''    const b = e.target.closest && e.target.closest('.rd-n, .rd-cn, .rd-nt'); if (!b) return;
    const nt = b.classList.contains('rd-nt');
    if (!nt && (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey)) return;   /* con Ctrl o Cmd, el versículo en otra pestaña */
    e.preventDefault();
    rdSheetOpen(+b.dataset.v, +b.dataset.e, b.closest('.rd-v'), nt);''')
rep('''function rdSheetOpen(v, e, span) {
  const d = $('rdSheet'); rdsCur = { v, e, span };''', '''function rdSheetOpen(v, e, span, note) {
  const d = $('rdSheet'); rdsCur = { v, e, span };
  d.classList.remove('mk-only'); mkSheetSync(v);''')
rep('''  }, () => { if (rdsCur && rdsCur.v === v) { wb.textContent = ''; wb.append(el('p', 'rds-wait', 'No se pudieron cargar las palabras originales. Revisa la conexión.')); } });
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
  d.scrollTop = 0;
}''', '''  }, () => { if (rdsCur && rdsCur.v === v) { wb.textContent = ''; wb.append(el('p', 'rds-wait', 'No se pudieron cargar las palabras originales. Revisa la conexión.')); } });
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
  d.scrollTop = 0;
  if (note) mkNoteEdit();
}''')
rep('''function rdSheetClose() { const d = $('rdSheet'); if (d.open)''', '''function rdSheetClose() { mkNoteFlush(); const d = $('rdSheet'); if (d.open)''')

# ---------- pintar, guardar, listar ----------
rep('''/* ---------- continuar donde te quedaste ----------''', '''/* ---------- notas y marcadores ----------
   Cada versículo (por su número de la King James) puede llevar un color y una nota: { c, n, t } en el dispositivo. El color
   tiñe el texto (Lectura y el versículo que se estudia) y es un punto en las referencias; la nota se ve en Estudio debajo
   del versículo y en Lectura con ✎. «Mis notas y marcadores» los reúne, con copia de seguridad en un archivo. */
const MK_KEY = 'conexiones-biblia-notas';
const MK_COLORS = [['amarillo', 'Amarillo'], ['verde', 'Verde'], ['azul', 'Azul'], ['rosa', 'Rosa'], ['morado', 'Morado']];
const MK_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 3.5h11v17l-5.5-4-5.5 4z"/></svg>';
let MK = null, mkCur = -1, mkNoteT = 0;
const mkUI = { f: 'todos', q: '', sort: 'biblia' };
function mkLoad() {
  if (MK) return MK;
  try { const x = JSON.parse(localStorage.getItem(MK_KEY) || '{}'); MK = x && typeof x === 'object' && !Array.isArray(x) ? x : {}; } catch (_) { MK = {}; }
  return MK;
}
const mkGet = (v) => mkLoad()[v] || null;
const mkCount = () => Object.keys(mkLoad()).length;
const mkTag = (x) => (!x ? '' : x.c || (x.n && x.n.trim() ? 'nota' : ''));
const mkName = (c) => { const k = MK_COLORS.find((x) => x[0] === c); return k ? k[1] : ''; };
const mkFold = (t) => String(t).normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toLowerCase();
function mkSave() {
  try { localStorage.setItem(MK_KEY, JSON.stringify(MK)); return true; } catch (_) { toast('No se pudo guardar en este dispositivo.'); return false; }
}
function mkSet(v, patch) {
  const m = mkLoad(), cur = m[v] || {}, nx = { c: cur.c || '', n: cur.n || '', t: Date.now() };
  if (patch.c != null) nx.c = patch.c;
  if (patch.n != null) nx.n = String(patch.n).slice(0, 5000);
  if (!nx.c && !nx.n.trim()) delete m[v]; else m[v] = nx;
  mkSave(); mkPaintV(v); mkHomeSync();
  if ($('mkList').open) mkListRender();
}
function mkPaintEl(e, x, v) {
  const tag = mkTag(x), n = x && x.n && x.n.trim() ? x.n : '';
  if ((e.dataset.mk || '') !== tag) { if (tag) e.dataset.mk = tag; else delete e.dataset.mk; }
  e.classList.toggle('mk-on', !!tag);
  if (e.classList.contains('lv-head')) {
    const p = e.previousElementSibling;
    if (p && p.classList.contains('lv-pin')) { if (tag) p.dataset.mk = tag; else delete p.dataset.mk; }
    const mb = e.querySelector('.lv-mk');
    if (mb) mb.setAttribute('aria-label', (tag ? 'Cambiar el marcador o la nota de ' : 'Marcar o escribir una nota en ') + refText(v, 0) + (x && x.c ? ' (marcado en ' + mkName(x.c).toLowerCase() + ')' : ''));
    let ne = e.querySelector(':scope > .lv-note');
    if (n) {
      if (!ne) { ne = el('button', 'lv-note'); ne.type = 'button'; ne.dataset.v = String(v); ne.append(el('span', 'lv-ni', '✎'), el('span', 'lv-nt')); e.append(ne); }
      if (ne.nextElementSibling) e.append(ne);            /* siempre al final (después de la BES, con «Las dos») */
      const nt = ne.querySelector('.lv-nt'); if (nt.textContent !== n) nt.textContent = n;
      ne.setAttribute('aria-label', 'Tu nota en ' + refText(v, 0) + ': ' + n);
    } else if (ne) ne.remove();
  } else if (e.classList.contains('rd-v')) {
    let w = e.querySelector(':scope > .rd-ntw');
    if (n && e.dataset.ver === (rdTwo() ? 'rv' : mainVer())) {   /* el ✎, solo en la primera columna */
      if (!w) {
        w = el('span', 'rd-ntw'); const a = el('a', 'rd-nt', '✎');
        a.href = '#'; a.setAttribute('role', 'button'); a.dataset.v = e.dataset.v; a.dataset.e = e.dataset.e;
        a.setAttribute('aria-label', 'Tu nota en ' + refText(+e.dataset.v, +e.dataset.e - +e.dataset.v));
        w.append('\\u00a0', a); e.append(w);
      }
    } else if (w) w.remove();
  }
}
function mkPaintV(v) {
  const b = $('listBody'); if (!b) return;
  const x = mkGet(v);
  for (const h of b.querySelectorAll('.ls-grp[data-v="' + v + '"] > .lv-head')) mkPaintEl(h, x, v);
  for (const e of b.querySelectorAll('.rd-v[data-v="' + v + '"], a.lv-go[data-v="' + v + '"]')) mkPaintEl(e, x, v);
}
/* todo lo que se ve: después de dibujar la lista y cuando cambia su tamaño (cuando llega el texto, por ejemplo) */
function mkPaintAll() {
  const b = $('listBody'); if (!b || !ready) return;
  const m = mkLoad();
  if (!Object.keys(m).length && !b.querySelector('.mk-on')) return;
  for (const h of b.querySelectorAll('.ls-grp[data-v] > .lv-head')) { const v = +h.parentElement.dataset.v; if (m[v] || h.classList.contains('mk-on')) mkPaintEl(h, m[v] || null, v); }
  for (const e of b.querySelectorAll('.rd-v[data-v], a.lv-go[data-v]')) { const v = +e.dataset.v; if (m[v] || e.classList.contains('mk-on')) mkPaintEl(e, m[v] || null, v); }
}
/* la hoja: en Lectura es la del versículo; en Estudio, solo el marcador y la nota */
function mkSwatchSync(v) {
  const x = mkGet(v), c = x ? x.c || '' : '';
  for (const b of $('rdsMk').querySelectorAll('[data-mk]:not([data-mk=""])')) b.setAttribute('aria-pressed', String(b.dataset.mk === c));
  $('rdsMkNone').disabled = !c;
}
function mkSheetSync(v) {
  mkNoteFlush();
  mkCur = v; mkSwatchSync(v);
  const x = mkGet(v), n = x ? x.n || '' : '', ta = $('rdsNote');
  ta.value = n; ta.hidden = !n.trim(); $('rdsNoteBtn').hidden = !!n.trim(); $('rdsNoteSt').textContent = '';
}
function mkSheetOpen(v, note) {
  const d = $('rdSheet'); rdsCur = { v, e: v, span: null };
  d.classList.add('mk-only');
  $('rdsTitle').textContent = refText(v, 0);
  mkSheetSync(v);
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
  d.scrollTop = 0;
  if (note) mkNoteEdit();
}
function mkNoteEdit() {
  const ta = $('rdsNote'); $('rdsNoteBtn').hidden = true; ta.hidden = false;
  try { ta.focus({ preventScroll: true }); ta.setSelectionRange(ta.value.length, ta.value.length); } catch (_) { ta.focus(); }
}
function mkNoteFlush() {
  clearTimeout(mkNoteT); mkNoteT = 0;
  if (mkCur < 0) return;
  const ta = $('rdsNote'); if (ta.hidden) return;
  const x = mkGet(mkCur), n = ta.value;
  if ((x ? x.n || '' : '') === n) return;
  mkSet(mkCur, { n });
  $('rdsNoteSt').textContent = n.trim() ? 'Nota guardada ✓' : 'Nota borrada';
}
/* al abrir la página sin un pasaje */
function mkHomeSync() {                                /* también sin ninguno: para encontrarlos y para recuperar una copia */
  const n = mkCount(), b = $('mkHome');
  if (pas.text) { b.hidden = true; return; }
  $('mkHomeN').textContent = !n ? 'Marca versículos y escribe notas' : n === 1 ? '1 versículo' : fmt(n) + ' versículos';
  b.hidden = false;
}
/* ---- la lista ---- */
function mkListOpen() {
  const d = $('mkList');
  mkListRender();
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
  if (vstate !== 'ready') loadVerseText().then(() => { if (d.open) mkListRender(); });
}
function mkListClose() { const d = $('mkList'); if (d.close) d.close(); else d.removeAttribute('open'); }
function mkListRender() {
  const m = mkLoad(), ul = $('mkUl'), all = Object.keys(m).map(Number).filter((v) => v >= 0 && v < TOTAL);
  let vs = all;
  if (mkUI.f === 'nota') vs = vs.filter((v) => m[v].n && m[v].n.trim());
  else if (mkUI.f !== 'todos') vs = vs.filter((v) => m[v].c === mkUI.f);
  const q = mkFold(mkUI.q.trim());
  const tx = (v) => (vtext && vtext[v]) || '';        /* el texto puede no haber llegado aún (al abrir la página) */
  if (q) vs = vs.filter((v) => mkFold(refText(v, 0) + ' ' + (m[v].n || '') + ' ' + tx(v)).includes(q));
  vs.sort(mkUI.sort === 'fecha' ? (a, b) => (m[b].t || 0) - (m[a].t || 0) || a - b : (a, b) => a - b);
  for (const b of $('mkF').querySelectorAll('button')) b.setAttribute('aria-pressed', String(b.dataset.f === mkUI.f));
  $('mkN').textContent = !all.length ? '' : vs.length === all.length ? plural(all.length, 'versículo', 'versículos') : vs.length + ' de ' + plural(all.length, 'versículo', 'versículos');
  ul.textContent = '';
  if (!all.length) ul.append(el('li', 'mkl-empty', 'Todavía no tienes notas ni marcadores. En Lectura, toca el número de un versículo; en Estudio, el marcador junto a su cita.'));
  else if (!vs.length) ul.append(el('li', 'mkl-empty', 'Ninguno coincide con lo que elegiste.'));
  for (const v of vs) {
    const x = m[v], li = el('li'), a = el('a', 'mkl-it'), h = el('span', 'mkl-h'), full = refText(v, 0);
    a.href = hashFor(v, 0);
    if (mkTag(x)) a.dataset.mk = mkTag(x);
    if (x.c) h.append(el('span', 'mk-dot'));
    h.append(el('b', null, full));
    if (x.c) h.append(el('span', 'mkl-c', mkName(x.c)));
    a.append(h);
    if (tx(v)) a.append(el('span', 'mkl-t', tx(v)));
    if (x.n && x.n.trim()) a.append(el('span', 'mkl-nt', x.n));
    a.addEventListener('click', (ev) => {
      if (ev.button !== 0 || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
      ev.preventDefault(); mkListClose(); goTo(full);
    });
    li.append(a); ul.append(li);
  }
  $('mkSave').disabled = !all.length;
}
/* ---- copia de seguridad: un archivo .json (compartir en el teléfono; si no, descargar) ---- */
async function mkExport() {
  const m = mkLoad(), vs = Object.keys(m).map(Number).sort((a, b) => a - b);
  if (!vs.length) return;
  const data = { app: 'Conexiones de la Biblia', tipo: 'notas y marcadores', version: 1, fecha: new Date().toISOString(),
    notas: vs.map((v) => ({ ref: refText(v, 0), v, color: m[v].c || '', nota: m[v].n || '', t: m[v].t || 0 })) };
  const now = new Date(), p2 = (n) => String(n).padStart(2, '0');
  const name = 'conexiones-notas-' + now.getFullYear() + '-' + p2(now.getMonth() + 1) + '-' + p2(now.getDate()) + '.json';   /* la fecha de aquí */
  const blob = new Blob([JSON.stringify(data, null, 1)], { type: 'application/json' });
  try {
    const f = new File([blob], name, { type: 'application/json' });
    if (navigator.canShare && navigator.share && navigator.canShare({ files: [f] })) { await navigator.share({ files: [f], title: 'Copia de mis notas' }); return; }
  } catch (err) { if (err && err.name === 'AbortError') return; }
  let framed = true; try { framed = window.self !== window.top; } catch (_) { /* dentro de otra página */ }
  if (framed) { toast('En esta vista no se pueden guardar archivos.'); return; }   /* ahí la descarga no llegaría: mejor decirlo */
  try {
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name;
    document.body.append(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 2000);
    toast('Se guardó la copia: ' + name);
  } catch (_) { toast('No se pudo guardar la copia aquí.'); }
}
async function mkImport(file) {
  let d = null;
  try { d = JSON.parse(await file.text()); } catch (_) { d = null; }
  const list = d && Array.isArray(d.notas) ? d.notas : null;
  if (!list) { toast('Ese archivo no es una copia de tus notas.'); return; }
  const m = mkLoad(); let n = 0;
  for (const x of list) {
    const v = Math.floor(+(x && x.v)); if (!(v >= 0 && v < TOTAL)) continue;
    const c = MK_COLORS.some((k) => k[0] === x.color) ? x.color : '', nota = typeof x.nota === 'string' ? x.nota.slice(0, 5000) : '';
    if (!c && !nota.trim()) continue;
    const t = +x.t || 0, cur = m[v];
    if (cur && (cur.t || 0) >= t) continue;              /* lo de este dispositivo es igual o más nuevo */
    m[v] = { c, n: nota, t }; n++;
  }
  if (n) { mkSave(); mkPaintAll(); mkHomeSync(); }
  mkListRender();
  toast(n ? 'Se recuperaron ' + (n === 1 ? '1 nota o marcador.' : n + ' notas y marcadores.') : 'No había nada nuevo en la copia.');
}
function wireMk() {
  $('lsMkList').addEventListener('click', mkListOpen);
  $('mkHome').addEventListener('click', mkListOpen);
  $('mkX').addEventListener('click', mkListClose);
  const d = $('mkList');
  d.addEventListener('click', (e) => { if (e.target === d) mkListClose(); });       /* clic en el fondo */
  const f = $('mkF');
  for (const [k, name] of [['todos', 'Todos']].concat(MK_COLORS, [['nota', 'Con nota']])) {
    const b = el('button'); b.type = 'button'; b.dataset.f = k; b.setAttribute('aria-pressed', String(k === 'todos'));
    if (MK_COLORS.some((x) => x[0] === k)) { b.dataset.mk = k; b.append(el('span', 'mk-dot')); }
    b.append(document.createTextNode(name)); f.append(b);
  }
  f.addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('button[data-f]'); if (!b) return; mkUI.f = b.dataset.f; mkListRender(); });
  $('mkQ').addEventListener('input', () => { mkUI.q = $('mkQ').value; mkListRender(); });
  $('mkSort').addEventListener('change', () => { mkUI.sort = $('mkSort').value; mkListRender(); });
  $('mkSave').addEventListener('click', mkExport);
  $('mkLoadBtn').addEventListener('click', () => $('mkFile').click());
  $('mkFile').addEventListener('change', (e) => { const fl = e.target.files && e.target.files[0]; if (fl) mkImport(fl); e.target.value = ''; });
  $('rdsMk').addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('[data-mk]'); if (!b || b.disabled || mkCur < 0) return;
    const x = mkGet(mkCur), c = x ? x.c || '' : '', k = b.dataset.mk;
    mkSet(mkCur, { c: k === c ? '' : k });               /* tocar el color que ya tiene lo quita */
    mkSwatchSync(mkCur);
  });
  $('rdsNoteBtn').addEventListener('click', mkNoteEdit);
  $('rdsNote').addEventListener('input', () => { clearTimeout(mkNoteT); mkNoteT = setTimeout(mkNoteFlush, 500); $('rdsNoteSt').textContent = ''; });
  $('rdSheet').addEventListener('close', () => { mkNoteFlush(); mkCur = -1; });
  window.addEventListener('pagehide', mkNoteFlush);
  window.addEventListener('storage', (e) => { if (e.key === MK_KEY) { MK = null; mkPaintAll(); mkHomeSync(); if (d.open) mkListRender(); } });   /* otra pestaña */
}

/* ---------- continuar donde te quedaste ----------''')
rep('''  if (pas.text) { $('resume').hidden = true; lastQ(); }''', '''  if (pas.text) { $('resume').hidden = true; $('mkHome').hidden = true; lastQ(); }
  Promise.resolve().then(mkPaintAll);                   /* los marcadores, ya con la lista dibujada */''')
rep('''    rd.layQ = false;
    if (!rd.on && ls.cur && ls.cur.view === 'txt') checkSticky($('listBody'));''', '''    rd.layQ = false;
    mkPaintAll();
    if (!rd.on && ls.cur && ls.cur.view === 'txt') checkSticky($('listBody'));''')
rep('''  if (!pas.text && !wantSrc) resumeShow();            /* sin enlace: «Continuar donde te quedaste» */''',
    '''  if (!pas.text && !wantSrc) { resumeShow(); mkHomeSync(); }   /* sin enlace: «Continuar donde te quedaste» y «Mis notas y marcadores» */''')
rep('''wireSources(); wireReport(); wireSize();''', '''wireSources(); wireReport(); wireMk(); wireSize();''')

# ---------- el ✎ no se copia con el texto y vuelve si se resalta la palabra del original ----------
rep('''    return (e > v ? verseNo(v) + '-' + verseNo(e) : verseNo(v)) + ' ' + [...sp.childNodes].filter((x) => x !== nb).map((x) => x.textContent).join('').trim();''',
    '''    return (e > v ? verseNo(v) + '-' + verseNo(e) : verseNo(v)) + ' ' + [...sp.childNodes].filter((x) => x !== nb && !(x.classList && x.classList.contains('rd-ntw'))).map((x) => x.textContent).join('').trim();''')
rep('''      while (sp.lastChild && sp.lastChild !== nb) sp.lastChild.remove();
      sp.append(...mark(+sp.dataset.v));''', '''      while (sp.lastChild && sp.lastChild !== nb) sp.lastChild.remove();
      sp.append(...mark(+sp.dataset.v));
      if (sp.classList.contains('mk-on')) mkPaintEl(sp, mkGet(+sp.dataset.v), +sp.dataset.v);   /* vuelve el ✎ de la nota */''')

# ---------- consejos de la versión nueva ----------
rep("""  id: '2026-11-30.4', fecha: '30 de noviembre de 2026',
  consejos: [
    ['Nuevo: continúa donde te quedaste.', ' Al abrir la página, toca «Continuar donde te quedaste» y vuelves al pasaje y al versículo donde ibas.'],
    ['La voz tiene temporizador:', ' mientras lee, toca la velocidad (1×) y elige en cuántos minutos se detiene.',
      ' en Chrome o Safari, mientras lee, toca la velocidad (1×) y elige en cuántos minutos se detiene.'],
    ['¿Algo no funciona?', ' Toca «Reportar un error», abajo o en el menú ⋮, y manda el aviso por correo o WhatsApp; ya lleva la página y el pasaje.']
  ]""", """  id: '2026-11-30.5', fecha: '30 de noviembre de 2026',
  consejos: [
    ['Nuevo: notas y marcadores.', ' En Lectura, toca el número de un versículo; en Estudio, el marcador junto a su cita. Elige un color o escribe una nota.'],
    ['«Mis notas y marcadores»,', ' en el menú ⋮ y al abrir la página, reúne todo lo que marcaste: búscalo, fíltralo por color y toca uno para ir a él.'],
    ['Guarda una copia:', ' se guardan solo en este dispositivo. En «Mis notas y marcadores», «Guardar copia» te permite pasarlas a otro teléfono.']
  ]""")

import os
open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
