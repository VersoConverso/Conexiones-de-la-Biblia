"""v99: «Agregar pasaje(s)» con la lista «Agregados (N)» (nota y cesto en cada uno) y «Listo» abajo; la ✓ de arriba
(guarda y cierra) cuando hay cambios por guardar, con «¿Descartar los cambios?» en la ×; «Guardado» donde todo se
guarda solo; las palomitas de texto (✓) de los menús, ahora un ícono de trazo como la ×."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)

# ---------- HTML: Agregar pasaje(s) ----------
rep("""    <p class="mzg-hint">Escribe un pasaje (varios, separados con punto y coma; después de «=», una nota) y toca la lupa para agregarlo, o palabras que recuerdes del versículo: te muestro los que las tienen para que marques los que quieras.</p>
    <p class="std-msg" id="mzPDMsg" role="status"></p>
    <h3 class="std-h mzpd-rh">Resultados</h3>
    <ul class="stl-list mzpd-res" id="mzPDRes"></ul>
    <div class="mzpd-foot" id="mzPDFoot" hidden><button class="btn pri" type="button" id="mzPDGo" disabled>Agregar</button></div>""",
"""    <p class="mzg-hint">Escribe un pasaje y toca la lupa para agregarlo (varios, separados con punto y coma), o palabras que recuerdes del versículo: te muestro los que las tienen para que marques los que quieras.</p>
    <p class="std-msg" id="mzPDMsg" role="status"></p>
    <div class="mzpd-adw" id="mzPDAdW" hidden>
      <h3 class="std-h" id="mzPDAdH">Agregados</h3>
      <div class="mzgd-rows" id="mzPDAd"></div>
      <p class="mzg-hint">Se guardan al momento. La nota dice de quién o de qué es (por ejemplo, Jóvenes); el cesto lo quita.</p>
    </div>
    <h3 class="std-h mzpd-rh">Resultados</h3>
    <ul class="stl-list mzpd-res" id="mzPDRes"></ul>
    <div class="mzpd-foot" id="mzPDFoot"><button class="btn pri" type="button" id="mzPDGo" disabled hidden>Agregar</button><button class="btn" type="button" id="mzPDOk">Listo</button></div>""")

# ---------- CSS ----------
rep(".mzpd-foot .btn.pri:disabled, .mzpd-foot .btn.pri:disabled:hover {",
""".mzpd-foot { display: flex; gap: 8px; }
.mzpd-foot .btn[hidden] { display: none; }
.mzpd-foot .btn { flex: 1 1 0; }
.mzpd-adw[hidden] { display: none; }
.std .mzpd-adw .mzgd-rows { margin-top: 4px; }
.std .mzpd-adw .mzg-hint { margin-top: 8px; }
.std .mzpd-adw .mzgd-row:first-child { border-top: 0; padding-top: 6px; }
@media (max-width: 640px) {
  .src.mzpd[open] > .src-body { display: flex; flex-direction: column; }
  .src.mzpd > .src-body > .mzpd-foot { margin-top: auto; }
  .src.mzpd > .src-body > .mzpd-rh + .mzpd-res:empty { display: none; }
}
/* la ✓ de arriba (con cambios por guardar: guarda y cierra), y «Guardado» (donde todo se guarda solo) */
.src-x.src-ok { border-color: var(--focus); background: var(--focus); color: #ffffff; }
.src-x.src-ok:hover { background: var(--focus); opacity: 0.88; }
.src-x.src-ok[hidden] { display: none; }
.src-x .xi, .rds-x .xi { pointer-events: none; }
.src-head.dq-on { flex-wrap: wrap; }
.mzl-q.dq { order: 9; margin: 8px 0 0; }
.mzl-q.dq[hidden] { display: none; }
.sv-ok { flex: none; display: inline-flex; align-items: center; gap: 5px; margin-left: auto; color: var(--ink-2); font: 600 13px/1 var(--font-body); white-space: nowrap; animation: sv-in 0.18s ease-out; }
.sv-ok[hidden] { display: none; }
.sv-ok .xi { width: 15px; height: 15px; color: var(--go); }
.std .src-head > .sv-ok, .mzd .src-head > .sv-ok { margin-left: 0; }
@keyframes sv-in { from { opacity: 0; } to { opacity: 1; } }
@media (prefers-reduced-motion: reduce) { .sv-ok { animation: none; } }
.mn-chk .xi, .sz-chk .xi { width: 16px; height: 16px; margin: 0 auto; }
.mzpd-foot .btn.pri:disabled, .mzpd-foot .btn.pri:disabled:hover {""")

# editando el texto del pasaje, el título también se puede tocar (con cambios, antes pregunta)
rep(""".mzd.mz-editing .mz-tb { pointer-events: none; }
.mzd.mz-editing .mz-tb::after { display: none; }
""", "")

# ---------- la palomita: un ícono de trazo, como la × ----------
rep("const XI_SVG = '<svg class=\"xi\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" focusable=\"false\"><path d=\"M6.5 6.5l11 11M17.5 6.5l-11 11\"/></svg>';",
"""const XI_SVG = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>';
const OK_SVG = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>';   /* la palomita: el mismo trazo que la × */
const chkEl = (c) => { const e = el('span', c); e.innerHTML = OK_SVG; return e; };
/* «Guardado», un momento, a la izquierda de la × (donde todo se guarda solo) */
function savedFlash(d) {
  const h = d && d.querySelector('.src-head, .rds-head'); if (!h) return;
  let t = h.querySelector(':scope > .sv-ok');
  if (!t) {
    t = el('span', 'sv-ok'); t.setAttribute('role', 'status'); t.innerHTML = OK_SVG + '<span>Guardado</span>';
    const xs = h.querySelectorAll(':scope > .src-x:not(.src-ok), :scope > .rds-x'), x = xs[xs.length - 1];
    const ok = h.querySelector(':scope > .src-ok');
    h.insertBefore(t, ok || x || null);
  }
  t.hidden = false; t.style.animation = 'none'; void t.offsetWidth; t.style.animation = '';
  clearTimeout(t._tm); t._tm = setTimeout(() => { t.hidden = true; }, 1800);
}
/* con cambios por guardar: la ✓ a la izquierda de la × (guarda y cierra); la ×, Esc o «atrás» preguntan antes de descartarlos.
   snap: lo que hay escrito (se compara con lo que había al abrir); save: guardar; watch: al abrirse o mostrarse, se toma de nuevo */
function dirtyWire(d, xId, snap, save, watch, also) {   /* also: { sel, go }, otro botón que también pregunta (go: descartar y seguir) */
  const x = $(xId), h = x.parentNode;
  const ok = el('button', 'src-x src-ok'); ok.type = 'button'; ok.hidden = true; ok.innerHTML = OK_SVG;
  ok.setAttribute('aria-label', 'Guardar y cerrar'); ok.title = 'Guardar y cerrar';
  h.insertBefore(ok, x);
  const q = el('div', 'mzl-q dq'); q.hidden = true; q.setAttribute('role', 'alertdialog');
  const qt = el('span', 'mzl-qt', '¿Descartar los cambios?'), qb = el('span', 'mzl-qb');
  const no = el('button', 'btn', 'Seguir editando'), yes = el('button', 'btn mzl-yes', 'Descartar'); no.type = yes.type = 'button';
  qb.append(no, yes); q.append(qt, qb); h.append(q);
  let base = null, pass = false, then = null;
  const qShow = (on) => { q.hidden = !on; h.classList.toggle('dq-on', on); };   /* (la cabecera pasa la pregunta abajo) */
  const dirty = () => base != null && snap() !== base;
  const sync = () => { const on = dirty(); ok.hidden = !on; if (!on) qShow(false); else { const sv = h.querySelector(':scope > .sv-ok'); if (sv) sv.hidden = true; } };   /* (con la ✓, «Guardado» confundiría) */
  const rebase = () => { base = d.open ? snap() : null; qShow(false); sync(); };
  const ask = () => { qShow(true); try { yes.focus({ preventScroll: true }); } catch (_) { /* sin foco */ } };
  const mo = new MutationObserver(rebase);
  for (const w of watch || [d]) mo.observe(w, { attributes: true, attributeFilter: ['open', 'hidden'] });
  for (const ev of ['input', 'change']) d.addEventListener(ev, sync);
  d.addEventListener('click', (e) => {
    const hit = !pass && e.target.closest && (e.target.closest('#' + xId) ? 'x' : also && e.target.closest(also.sel) ? 'also' : '');
    if (hit && dirty()) { e.preventDefault(); e.stopImmediatePropagation(); then = hit === 'also' ? also.go : null; ask(); return; }
    setTimeout(sync, 0);                                 /* (agregar o quitar una fila) */
  }, true);
  d.addEventListener('cancel', (e) => {                  /* Esc o «atrás» */
    if (pass || !dirty()) return;
    e.preventDefault(); e.stopImmediatePropagation();
    if (q.hidden) { then = null; ask(); } else no.click();
  }, true);
  no.addEventListener('click', () => { qShow(false); try { x.focus({ preventScroll: true }); } catch (_) { /* sin foco */ } });
  yes.addEventListener('click', () => { qShow(false); const f = then; then = null; pass = true; try { if (f) f(); else x.click(); } finally { pass = false; } rebase(); });
  ok.addEventListener('click', () => { save(); setTimeout(sync, 0); });
  return { sync, rebase, dirty };
}""")

for old, new in [
    ("const chk = el('span', 'mn-chk', '✓'); chk.setAttribute('aria-hidden', 'true');", "const chk = chkEl('mn-chk'); chk.setAttribute('aria-hidden', 'true');"),
    ("const chk = el('span', 'mn-chk', '✓'), nm = el('span', 'sz-name', r + '×');", "const chk = chkEl('mn-chk'), nm = el('span', 'sz-name', r + '×');"),
    ("const chk = el('span', 'sz-chk', '✓'), nm = el('span', 'sz-name', v.name);", "const chk = chkEl('sz-chk'), nm = el('span', 'sz-name', v.name);"),
    ("const chk = el('span', 'sz-chk', '✓'), nm = el('span', 'sz-name', r + '×');", "const chk = chkEl('sz-chk'), nm = el('span', 'sz-name', r + '×');"),
    ("const it = el('button'), chk = el('span', 'mn-chk', '✓');", "const it = el('button'), chk = chkEl('mn-chk');"),
    ("'Nota guardada ✓'", "'Nota guardada'"),
    ("if (await copyText(t)) { b.textContent = 'Copiada ✓';", "if (await copyText(t)) { b.textContent = 'Copiada';"),
]:
    rep(old, new)
rep("'Lista copiada ✓'", "'Lista copiada'", 2)

# ---------- mzAddText: también los que se agregaron (para la lista «Agregados») ----------
rep("""  const k = mainVer(), added = [], had = [], moved = [], noted = [], long = [], errs = [], t0 = Date.now();""",
"""  const k = mainVer(), added = [], items = [], had = [], moved = [], noted = [], long = [], errs = [], t0 = Date.now();""")
rep("""        added.push(mzLabel(it)); n++; continue;""", """        added.push(mzLabel(it)); items.push(it); n++; continue;""")
rep("""  return { n, added, had, msg: parts.join(' ') };""", """  return { n, added, items, had, msg: parts.join(' ') };""")

# ---------- JS: Agregar pasaje(s) ----------
rep("""  const pd = $('mzPDlg'), pdIn = $('mzPDIn'), pdRes = $('mzPDRes');
  const pdMsg = (t, err) => { const m = $('mzPDMsg'); m.textContent = t || ''; m.classList.toggle('err', !!err); };
  const pdAdd = (text) => {
    mz.undo = null;
    const r = mzAddText(text, '');
    pdMsg(r.msg, !r.added.length && !r.n);
    if (r.added.length) mzLoadMiss();
    mzListRender();
    return r;
  };
  const pdOpen = () => { pdIn.value = ''; pdRes.replaceChildren(); pdCount(); pdMsg(''); stDlgShow(pd); try { pdIn.focus(); } catch (_) { /* sin foco */ } };""",
"""  const pd = $('mzPDlg'), pdIn = $('mzPDIn'), pdRes = $('mzPDRes'), pdAd = $('mzPDAd');
  let pdIts = [];                                          /* los que se agregaron en esta pantalla: arriba, con su nota y el cesto */
  const pdMsg = (t, err) => { const m = $('mzPDMsg'); m.textContent = t || ''; m.classList.toggle('err', !!err); };
  const pdAdRow = (it) => {
    const r = el('div', 'mzgd-row mzge-old mzpd-ad'); r._it = it;
    const c = el('span', 'mzge-c', mzLabel(it) + ' (' + mzVer(it) + ')');
    const ni = document.createElement('input'); ni.type = 'text'; ni.className = 'mzgd-n'; ni.maxLength = MZ_NMAX; ni.placeholder = 'Nota (si quieres), ej. Jóvenes';
    ni.setAttribute('aria-label', 'Nota de ' + mzLabel(it)); ni.value = it.nt || ''; ni.enterKeyHint = 'done'; ni.autocomplete = 'off';
    const del = el('button', 'mzgd-del'); del.type = 'button'; del.innerHTML = TRASH_SVG;
    del.setAttribute('aria-label', 'Quitar ' + mzLabel(it)); del.title = 'Quitar';
    r.append(c, del, ni); return r;
  };
  const pdList = () => {                                   /* «Agregados (N)» (las filas que ya estaban se quedan: no se pierde el foco) */
    pdIts = pdIts.filter((it) => mzLoad().includes(it));
    const keep = new Map([...pdAd.children].map((r) => [r._it, r]));
    pdAd.replaceChildren(...pdIts.map((it) => keep.get(it) || pdAdRow(it)));
    $('mzPDAdH').textContent = 'Agregados (' + fmt(pdIts.length) + ')';
    $('mzPDAdW').hidden = !pdIts.length;
  };
  const pdSync = () => {                                   /* los resultados: «Ya está» según la lista de ahora */
    for (const li of pdRes.querySelectorAll('.mzpd-row')) {
      const c = li.querySelector('.mzpd-ck'), p = parsePassages(c.dataset.ref).blocks[0];
      if (p && mzFind(p.v0, p.v1 - p.v0, mainVer())) pdHad(li);
      else if (li.classList.contains('had')) { li.classList.remove('had'); c.checked = false; c.disabled = false; const h = li.querySelector('.mzpd-had'); if (h) h.remove(); }
    }
    pdCount();
  };
  const pdNote = (ni) => {                                 /* la nota se guarda sola */
    const r = ni.closest('.mzpd-ad'), it = r && r._it; if (!it || !mzLoad().includes(it)) return;
    const nt = mzTxt(ni.value, MZ_NMAX);
    if (nt === (it.nt || '')) return;
    if (nt) it.nt = nt; else delete it.nt;
    mzStore(); mzListRender(); savedFlash(pd);
  };
  let pdNoteT = 0;
  pdAd.addEventListener('input', (e) => { if (!e.target.classList.contains('mzgd-n')) return; clearTimeout(pdNoteT); const ni = e.target; pdNoteT = setTimeout(() => pdNote(ni), 600); });
  pdAd.addEventListener('change', (e) => { if (!e.target.classList.contains('mzgd-n')) return; clearTimeout(pdNoteT); e.target.value = mzTxt(e.target.value, MZ_NMAX); pdNote(e.target); });
  pdAd.addEventListener('keydown', (e) => { if (e.key === 'Enter' && e.target.classList.contains('mzgd-n')) { e.preventDefault(); e.target.blur(); } });
  pdAd.addEventListener('click', (e) => {                  /* el cesto: lo quita de Memorizar (con «Deshacer») */
    const x = e.target.closest && e.target.closest('.mzgd-del'); if (!x) return;
    const r = x.closest('.mzpd-ad'), it = r._it, L = mzLoad(), i = L.indexOf(it), k = pdIts.indexOf(it);
    clearTimeout(pdNoteT); pdNote(r.querySelector('.mzgd-n'));
    if (i >= 0) { L.splice(i, 1); mzStore(); }
    pdList(); pdSync(); mzListRender();
    const m = $('mzPDMsg'), u = el('button', 'linkbtn', 'Deshacer'); u.type = 'button';
    m.classList.remove('err'); m.textContent = 'Se quitó ' + mzLabel(it) + '. '; m.append(u);
    u.addEventListener('click', () => {
      if (!mzFind(it.v, it.x, it.k)) { const M = mzLoad(); if (M.length < MZ_MAXN) { M.splice(Math.min(i < 0 ? M.length : i, M.length), 0, it); mzStore(); } }
      if (mzLoad().includes(it) && !pdIts.includes(it)) pdIts.splice(Math.min(k < 0 ? pdIts.length : k, pdIts.length), 0, it);
      pdList(); pdSync(); mzListRender(); pdMsg('Se volvió a poner ' + mzLabel(it) + '.');
    });
    const nx = pdAd.querySelectorAll('.mzgd-del')[Math.min(k, pdIts.length - 1)];
    try { (nx || u).focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
  });
  const pdAdd = (text) => {
    mz.undo = null;
    const r = mzAddText(text, '');
    pdMsg(r.msg, !r.added.length && !r.n);
    if (r.items.length) { for (const it of r.items) if (!pdIts.includes(it)) pdIts.push(it); }
    if (r.added.length) mzLoadMiss();
    pdList(); mzListRender();
    return r;
  };
  const pdOpen = () => { pdIn.value = ''; pdIts = []; pdList(); pdRes.replaceChildren(); pdCount(); pdMsg(''); stDlgShow(pd); pd.scrollTop = 0; try { pdIn.focus(); } catch (_) { /* sin foco */ } };""")

rep("""  const pdCount = () => {                                 /* abajo: «Agregar (N)», con los marcados */
    const n = pdSel().length, b = $('mzPDGo');
    $('mzPDFoot').hidden = !pdRes.querySelector('.mzpd-ck');
    b.disabled = !n; b.textContent = n ? 'Agregar (' + fmt(n) + ')' : 'Agregar';
  };""",
"""  const pdCount = () => {                                 /* abajo: «Agregar (N)», con los marcados (si hay resultados), y «Listo» */
    const n = pdSel().length, b = $('mzPDGo'), res = !!pdRes.querySelector('.mzpd-ck');
    b.hidden = !res; $('mzPDOk').classList.toggle('pri', !res);
    b.disabled = !n; b.textContent = n ? 'Agregar (' + fmt(n) + ')' : 'Agregar';
  };""")
rep("""    for (const c of cs) { const li = c.closest('.mzpd-row'); const p = parsePassages(c.dataset.ref).blocks[0]; if (p && mzFind(p.v0, p.v1 - p.v0, mainVer())) pdHad(li); }
    pdCount();""", """    pdSync();""")
rep("""  const pdClose = () => { stDlgHide(pd); mzTrig().focus(); };
  $('mzPDX').addEventListener('click', pdClose);""",
"""  const pdClose = () => { clearTimeout(pdNoteT); for (const ni of pdAd.querySelectorAll('.mzgd-n')) pdNote(ni); stDlgHide(pd); mzTrig().focus(); };
  $('mzPDX').addEventListener('click', pdClose);
  $('mzPDOk').addEventListener('click', pdClose);""")

# ---------- la ✓ en Grupo de pasajes, Editar el grupo y Editar el texto del pasaje ----------
rep("""  $('mzTitle').addEventListener('click', () => { if (mz.it && !d.classList.contains('mz-editing')) pkOpen('cap', { v: mz.it.v, go: mzPick }); });   /* otro versículo */""",
"""  $('mzTitle').addEventListener('click', () => {         /* otro versículo (editando el texto sin cambios, se deja de editar; con cambios, antes pregunta) */
    if (!mz.it) return;
    if (d.classList.contains('mz-editing')) mzEdClose();
    pkOpen('cap', { v: mz.it.v, go: mzPick });
  });""")
rep("""  $('mzVerSel').addEventListener('change', () => mzVerSet($('mzVerSel').value, $('mzVerSel')));""",
"""  $('mzVerSel').addEventListener('change', () => mzVerSet($('mzVerSel').value, $('mzVerSel')));
  {                                                      /* la ✓ (con cambios por guardar) y «Guardado» (lo que se guarda solo) */
    const vals = (box) => [...box.querySelectorAll('input')].map((i) => i.value.trim());
    dirtyWire(gd, 'mzGDX', () => JSON.stringify([$('mzGDName').value.trim(), ...vals(gdRows).filter(Boolean)]), () => $('mzGDF').requestSubmit());
    dirtyWire(ge, 'mzGEX', () => JSON.stringify([$('mzGEName').value.trim(), ...[...geRows.querySelectorAll('.mzgd-row')].map((r) => r.classList.contains('mzge-old')
      ? r.dataset.id + (r.classList.contains('gone') ? '-' : '+') + r.querySelector('.mzgd-n').value.trim() : vals(r).join('')).filter(Boolean)]), () => $('mzGEF').requestSubmit());
    dirtyWire(d, 'mzX', () => ($('mzEd').hidden ? '' : $('mzEdTx').value + '\\n' + $('mzEdV').value), mzEdSave, [d, $('mzEd')],
      { sel: '#mzTitle', go: () => { mzEdClose(); $('mzTitle').click(); } });   /* el título (otro versículo), también */
    const op = $('mzOpts');
    op.addEventListener('change', (e) => { if (mz.it && mzLoad().includes(mz.it) && !e.target.closest('#mzDelR')) savedFlash(d); });
    op.addEventListener('click', (e) => { if (e.target.closest && e.target.closest('#mzSts button[data-s], #mzFewer, #mzMoreV') && mz.it && mzLoad().includes(mz.it)) savedFlash(d); });
  }""")

# Mis ajustes
rep("""  $('cfgTheme').addEventListener('change', (e) => { if (e.target.name === 'cfgTheme') applyTheme(e.target.value, true); });""",
"""  $('cfgTheme').addEventListener('change', (e) => { if (e.target.name === 'cfgTheme') applyTheme(e.target.value, true); });
  $('acctDlg').addEventListener('change', (e) => { if (e.target.closest && e.target.closest('.cfg-more')) savedFlash($('acctDlg')); });   /* se guarda solo */""")
# Editar el estudio (se guarda mientras se escribe)
rep("""  $('stDeIn').addEventListener('input', () => { if (!stCur) return; stCur.de = $('stDeIn').value.slice(0, ST_MAXN); stTouch(stCur); stGrow($('stDeIn')); });""",
"""  $('stDeIn').addEventListener('input', () => { if (!stCur) return; stCur.de = $('stDeIn').value.slice(0, ST_MAXN); stTouch(stCur); stGrow($('stDeIn')); });
  {                                                      /* se guarda solo: «Guardado» al dejar de escribir */
    let t = 0;
    $('stEditBox').addEventListener('input', (e) => { if (e.target.id === 'stAddIn' || !stCur) return; clearTimeout(t); t = setTimeout(() => { if (dl.open && stEditing) savedFlash(dl); }, 700); });
  }""")
# la hoja del versículo: el color del marcador
rep("""    for (let i = mkCur; i <= last; i++) mkSet(i, { c: nc });
    mkSwatchSync(mkCur);""",
"""    for (let i = mkCur; i <= last; i++) mkSet(i, { c: nc });
    mkSwatchSync(mkCur); savedFlash($('rdSheet'));""")

# ---------- versión y novedades ----------
rep("  version: 98, fecha: '8 de diciembre de 2026',", "  version: 99, fecha: '8 de diciembre de 2026',")
rep("""    ['Mensajes de ayuda:', ' en Mis ajustes, «Mantener los mensajes de ayuda» los deja siempre a la vista (y trae de vuelta los que cerraste).'],""",
"""    ['Agregar pasaje(s):', ' en Memorizar, los que agregas se ven en «Agregados», cada uno con su nota y un cesto para quitarlo; «Listo», abajo, para salir.'],
    ['Guardar o cerrar:', ' si hay cambios por guardar, junto a la × aparece una palomita que guarda y cierra; la × pregunta antes de descartarlos. Donde todo se guarda solo, verás «Guardado».'],""")
rep("""    ['Etapa de cada pasaje:', ' en la configuración de un pasaje de Memorizar, una línea de tiempo (Nuevo, Aprendiendo, En repaso, Memorizado) con su ícono; toca una etapa para cambiarla, y «En pausa» lo saca de los repasos de hoy sin perder nada.'],
""", "")
rep(""",
    ['Decirlo en voz alta:', ' en «De memoria», el micrófono escucha el pasaje y te dice la precisión y las palabras que fallaron.']""", "")

open(out, 'w', encoding='utf-8').write(s)
print('ok')
