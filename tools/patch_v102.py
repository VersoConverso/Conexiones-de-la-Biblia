import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)

# ---------- 2. selector de versículos: sin «Usar» ----------
rep("""/* al elegir una cita para un cuadro: abajo, la cita elegida y «Usar» */
.pk-foot { position: sticky; bottom: 0; display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-top: 6px; padding: 12px 16px calc(12px + env(safe-area-inset-bottom, 0px)); border-top: 1px solid var(--border); background: var(--surface); }
.pk-fcur { min-width: 0; margin: 0; font: 700 17px/1.3 var(--font-body); }
.pk-fcur.hint { color: var(--ink-2); font: 400 14px/1.35 var(--font-body); }
.pk-use { flex: none; height: 42px; padding: 0 22px; border-radius: 10px; font-weight: 600; }
.pk-use:disabled { opacity: 0.45; cursor: default; }
""", """/* al elegir una cita para un cuadro: un toque la usa; para varios, pulsación larga en el primero y toque en el último */
.pk-hint { margin: 0 20px 12px; color: var(--ink-2); font: 400 14px/1.35 var(--font-body); }
.pk-hint.on { color: var(--ink); font-weight: 600; }
.pk-fill .pk-n { -webkit-touch-callout: none; -webkit-user-select: none; user-select: none; touch-action: manipulation; }
""")
rep("""function pkFillVerses(c) {                              /* para un cuadro: uno, o el primero y el último de varios; luego «Usar» */
  pk.view = 'versiculos'; pk.c = c; pk.a = pk.z = -1; pkHeadSet('Seleccionar versículo', 'Volver a los libros');
  const body = $('pkBody'), grid = el('div', 'pk-grid'), top = el('div', 'pk-subr');""",
"""function pkFillVerses(c) {                              /* para un cuadro: un toque lo usa; para varios, pulsación larga en el primero y toque en el último */
  pk.view = 'versiculos'; pk.c = c; pk.a = pk.z = -1; pk.lp = false; pkHeadSet('Seleccionar versículo', 'Volver a los libros');
  const body = $('pkBody'), grid = el('div', 'pk-grid pk-fill'), top = el('div', 'pk-subr');""")
rep("""    const n = el('button', 'pk-n', String(i + 1)); n.type = 'button'; n.dataset.v = String(chapStart[c] + i);
    n.setAttribute('aria-label', refText(chapStart[c] + i, 0)); n.setAttribute('aria-pressed', 'false'); grid.append(n);""",
"""    const n = el('button', 'pk-n', String(i + 1)); n.type = 'button'; n.dataset.v = String(chapStart[c] + i);
    n.setAttribute('aria-label', refText(chapStart[c] + i, 0)); grid.append(n);""")
rep("""  const foot = el('div', 'pk-foot'), cur = el('p', 'pk-fcur'), use = el('button', 'btn pri pk-use', 'Usar');
  cur.id = 'pkFCur'; cur.setAttribute('aria-live', 'polite'); use.type = 'button'; use.id = 'pkUse';
  foot.append(cur, use);
  body.textContent = ''; body.append(top, grid, foot); pkFillPaint();""",
"""  const hint = el('p', 'pk-hint'); hint.id = 'pkFCur'; hint.setAttribute('aria-live', 'polite');
  body.textContent = ''; body.append(top, hint, grid); pkFillPaint();""")
a0 = s.index("function pkFillTap(v) {")
a1 = s.index("function pkFillUse(t)")
s = s[:a0] + """function pkFillTap(v, long) {                           /* un toque: ese versículo (o, si ya se empezó un rango, hasta ese); pulsación larga: empieza un rango */
  const max = pk.pick.max || 0;
  if (long) { pk.a = pk.z = v; pkFillPaint(); return; }
  if (pk.a < 0) { pkFillUse(refText(v, 0)); return; }
  const lo = Math.min(pk.a, v), hi = Math.max(pk.a, v);
  if (max && hi - lo >= max) { pkFillPaint('Pueden ser hasta ' + max + ' versículos seguidos.'); return; }
  pkFillUse(refText(lo, hi - lo));
}
function pkFillPaint(warn) {
  for (const n of $('pkBody').querySelectorAll('.pk-n[data-v]')) n.classList.toggle('cur', pk.a >= 0 && +n.dataset.v === pk.a);
  const cur = $('pkFCur'), max = pk.pick.max || 0; if (!cur) return;
  cur.classList.toggle('on', pk.a >= 0);
  cur.textContent = warn || (pk.a >= 0
    ? 'Desde ' + refText(pk.a, 0) + ': toca el último versículo' + (max ? ' (hasta ' + max + ')' : '') + '. Si es solo este, tócalo otra vez.'
    : 'Toca un versículo. Para varios, mantén presionado el primero y toca el último' + (max ? ' (hasta ' + max + ')' : '') + '.');
}
""" + s[a1:]
rep("""function pkVerseGo(v) {                                 /* en Lectura, el capítulo con ese versículo; en Estudio, el versículo */
  if (pk.pick && pk.pick.fill) { pkFillTap(v); return; }  /* (para un cuadro: se marca) */""",
"""function pkVerseGo(v, shift) {                          /* en Lectura, el capítulo con ese versículo; en Estudio, el versículo */
  if (pk.pick && pk.pick.fill) { if (pk.lp) { pk.lp = false; return; } pkFillTap(v, shift); return; }  /* (para un cuadro: se usa; Mayús o pulsación larga empieza un rango) */""")
rep("""    else if (t.dataset.v != null) pkVerseGo(+t.dataset.v);
    else if (t.dataset.t != null) pkGo(t.dataset.t);
    else if (t.id === 'pkUse' && pk.a >= 0) pkFillUse(refText(pk.a, pk.z - pk.a));
  });""",
"""    else if (t.dataset.v != null) pkVerseGo(+t.dataset.v, e.shiftKey);
    else if (t.dataset.t != null) pkGo(t.dataset.t);
  });
  {                                                       /* pulsación larga en un versículo (para un cuadro): empieza un rango */
    let lt = 0;
    const lpStop = () => { clearTimeout(lt); lt = 0; };
    $('pkBody').addEventListener('pointerdown', (e) => {
      const n = e.target.closest && e.target.closest('.pk-n[data-v]'); pk.lp = false; lpStop();
      if (!n || !pk.pick || !pk.pick.fill || e.button > 0) return;
      lt = setTimeout(() => { lt = 0; pk.lp = true; pkFillTap(+n.dataset.v, true); try { navigator.vibrate && navigator.vibrate(12); } catch (_) { /* sin vibración */ } }, 450);
    });
    for (const ev of ['pointerup', 'pointercancel', 'pointerleave']) $('pkBody').addEventListener(ev, lpStop);
    $('pkBody').addEventListener('contextmenu', (e) => { if (pk.pick && pk.pick.fill && e.target.closest && e.target.closest('.pk-n')) e.preventDefault(); });
  }""")

# ---------- 3 y 4. la × y la lupa dentro del cuadro; sin botón «Agregar» ----------
rep(""".bkbox > input.has-go { padding-right: 46px; }""",
""".bkbox > input.has-go { padding-right: 46px; }
.bkbox > input.has-go2 { padding-right: 82px; }
.bkx { position: absolute; top: 50%; right: 41px; transform: translateY(-50%); display: grid; place-items: center; width: 32px; height: 32px; padding: 0; border: 0; border-radius: 8px; background: transparent; color: var(--ink); cursor: pointer; }
.bkx[hidden] { display: none; }
.bkx:hover { background: var(--grid); }
.bkx:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }""")
rep("""        <input id="stAddIn" placeholder="Agregar: Juan 14:1-3" aria-label="Pasaje para agregar (por ejemplo, Juan 14:1-3)" spellcheck="false" enterkeyhint="done">
        <button class="btn" type="submit">Agregar</button>
""", """        <input id="stAddIn" placeholder="Agregar: Juan 14:1-3" aria-label="Pasaje para agregar (por ejemplo, Juan 14:1-3)" spellcheck="false" enterkeyhint="done">
""")
rep("""  const f = el('form', 'std-add std-addg'), inp = el('input', 'std-gin'), b = el('button', 'btn', 'Agregar'), m = el('p', 'std-msg std-gmsg');""",
    """  const f = el('form', 'std-add std-addg'), inp = el('input', 'std-gin'), m = el('p', 'std-msg std-gmsg');""")
rep("""b.type = 'submit'; m.setAttribute('role', 'status');
  f.append(inp, b); bkField(inp, { chap: true });""",
"""m.setAttribute('role', 'status');
  f.append(inp); bkField(inp, { chap: true }); bkSearch(inp);""")
rep("""/* el libro abierto dentro de un cuadro donde se escribe una cita: o: { max (versículos), chap (se puede «Todo el capítulo») } */""",
"""/* dentro del cuadro, a la derecha: la × (borra el texto, solo si hay) y, a su derecha, la lupa (busca o agrega; envía el formulario) */
function bkSearch(inp) {
  const box = inp.parentNode, x = el('button', 'bkx'), go = el('button', 'bkgo');
  x.type = 'button'; x.title = 'Borrar el texto'; x.setAttribute('aria-label', 'Borrar el texto'); x.innerHTML = XI_SVG; x.hidden = !inp.value;
  go.type = 'submit'; go.title = 'Agregar'; go.setAttribute('aria-label', 'Agregar');
  go.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5"/></svg>';
  box.append(x, go); inp.classList.add('has-go2');
  inp.addEventListener('input', () => { x.hidden = !inp.value; });
  x.addEventListener('click', () => { inp.value = ''; x.hidden = true; inp.dispatchEvent(new Event('input', { bubbles: true })); try { inp.focus(); } catch (_) { /* sin foco */ } });
}
/* el libro abierto dentro de un cuadro donde se escribe una cita: o: { max (versículos), chap (se puede «Todo el capítulo») } */""")
rep("""  bkField($('stAddIn'), { chap: true });
  $('stAddF')""", """  bkField($('stAddIn'), { chap: true }); bkSearch($('stAddIn'));
  $('stAddF')""")
rep("""    if (n) { inp.value = ''; stRenderEdit(); }""", """    if (n) { inp.value = ''; inp.dispatchEvent(new Event('input', { bubbles: true })); stRenderEdit(); }""")
rep("""    del.setAttribute('aria-label', 'Quitar este pasaje'); del.title = 'Quitar este pasaje';
    const box = bkField(ci""", """    del.setAttribute('aria-label', 'Quitar este pasaje'); del.title = 'Quitar este pasaje'; del.innerHTML = XI_SVG;   /* dentro del cuadro: la × (nunca el cesto) */
    const box = bkField(ci""")
rep("""/* un pasaje nuevo: el cesto dentro del cuadro de la cita, a la derecha */""", """/* un pasaje nuevo: la × dentro del cuadro de la cita, a la derecha */""")

# ---------- 1. «Se quitó X. Deshacer» en el lugar de la cita ----------
rep(""".std-undo { margin-left: 6px;""", """.std-gone { display: flex; align-items: center; flex-wrap: wrap; gap: 2px 0; margin: 6px 0; padding: 8px 10px; border: 1px dashed var(--axis); border-radius: 8px; background: var(--grid); color: var(--ink); font-size: 14px; line-height: 1.35; }
.std-gone-li { list-style: none; }
.std-undo { margin-left: 6px;""")
rep("""function stRenderEdit() {
  const x = stCur, ol = $('stEdOl');""", """/* el aviso «Se quitó … Deshacer»: en el mismo lugar de la cita; se va con la siguiente acción (ver stGoneClear) */
function stGoneNode(asLi) {
  const d = el('div', 'std-gone'), b = el('button', 'std-undo', 'Deshacer');
  d.id = 'stGone'; d.setAttribute('role', 'status'); b.type = 'button'; b.id = 'stUndo';
  d.append(el('span', null, stUndo.msg), b);
  if (!asLi) return d;
  const li = el('li', 'std-ei std-gone-li'); li.append(d); return li;
}
function stGoneClear(t) {                               /* lo quita sin mover lo que la persona toca: se compensa el desplazamiento */
  const g = $('stGone'); stUndo = null; if (!g) return;
  const w = g.parentNode && g.parentNode.classList.contains('std-gone-li') ? g.parentNode : g, dl = $('stDlg');
  const a = t && t.closest ? (t.closest('button, textarea, input, select, a, label') || t) : null;
  const y0 = a && a.isConnected && !w.contains(a) ? a.getBoundingClientRect().top : null;
  w.remove();
  if (y0 !== null) { const d = a.getBoundingClientRect().top - y0; if (d) dl.scrollTop += d; }
}
function stRenderEdit() {
  const x = stCur, ol = $('stEdOl'), U = stUndo && stUndo.at ? stUndo.at : null;""")
rep("""  G.forEach(([k0, k1], gi) => {
    const li = el('li', 'std-ei' + (k1 - k0 > 1 ? ' std-grp' : '')), many""", """  G.forEach(([k0, k1], gi) => {
    if (U && U.whole && U.gi === gi) ol.append(stGoneNode(true));
    const li = el('li', 'std-ei' + (k1 - k0 > 1 ? ' std-grp' : '')), many""")
rep("""      c.dataset.k = String(k);
      const cit = el('button', 'std-cit');""", """      c.dataset.k = String(k);
      if (U && !U.whole && (U.it ? U.it === p : U.gi === gi && U.j === k - k0)) li.append(stGoneNode());
      const cit = el('button', 'std-cit');""")
rep("""    const mb = el('button', 'std-more'); mb.type = 'button'; mb.dataset.k = String(k0);""", """    if (U && !U.whole && !U.it && U.gi === gi && U.j >= k1 - k0) li.append(stGoneNode());
    const mb = el('button', 'std-more'); mb.type = 'button'; mb.dataset.k = String(k0);""")
rep("""    ol.append(li);
  });
  requestAnimationFrame(() => { for (const ta of ol.querySelectorAll('textarea'))""", """    ol.append(li);
  });
  if (U && U.whole && U.gi >= G.length) ol.append(stGoneNode(true));
  requestAnimationFrame(() => { for (const ta of ol.querySelectorAll('textarea'))""")
rep("""    msg.classList.remove('err'); msg.textContent = ''; stUndo = null;
    if (a === 'rm' || sep) {
      stUndo = { its: before, rm: a === 'rm' };
      msg.textContent = a === 'rm' ? 'Se quitó ' + lab + '.' : lab + ' quedó aparte, sin título.';
      const u = el('button', 'std-undo', 'Deshacer'); u.type = 'button'; u.id = 'stUndo'; msg.append(u);
    }
    stTouch(stCur); stRenderEdit();
    const fk = focus ? stCur.it.indexOf(focus) : -1;
    const nb = fk < 0 ? null : $('stEdOl').querySelector('.std-ib[data-a="' + a + '"][data-k="' + fk + '"]:not(:disabled)') || $('stEdOl').querySelector('.std-ib[data-k="' + fk + '"]:not(:disabled)');
    if (nb) nb.focus(); else $('stAddIn').focus();
  });
  $('stAddMsg').addEventListener('click', (e) => {
    if (!e.target.closest || !e.target.closest('#stUndo') || !stUndo || !stCur) return;
    const rm = stUndo.rm;
    stCur.it = stUndo.its.map(([o, old]) => { const n = o.n; Object.assign(o, old); o.n = n; if (!old.g) delete o.g; return o; }); stUndo = null;
    stTouch(stCur); stRenderEdit(); $('stAddMsg').textContent = rm ? 'Se volvió a poner.' : 'Volvió a su título.';
  });""", """    msg.classList.remove('err'); msg.textContent = ''; stUndo = null;
    if (a === 'rm' || sep) {                             /* el aviso va en el lugar de la cita (no abajo): ver stGoneNode */
      stUndo = { its: before, rm: a === 'rm', msg: a === 'rm' ? 'Se quitó ' + lab + '.' : lab + ' quedó aparte, sin título.',
        at: a === 'rm' ? { gi, j, whole: !g.ps.length } : { it: p } };
    }
    const st0 = dl.scrollTop;
    stTouch(stCur); stRenderEdit(); dl.scrollTop = st0;
    const fk = focus ? stCur.it.indexOf(focus) : -1;
    const nb = fk < 0 ? null : $('stEdOl').querySelector('.std-ib[data-a="' + a + '"][data-k="' + fk + '"]:not(:disabled)') || $('stEdOl').querySelector('.std-ib[data-k="' + fk + '"]:not(:disabled)');
    const fo = nb || $('stUndo') || $('stAddIn');
    try { fo.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
  });
  $('stEdOl').addEventListener('click', (e) => {         /* «Deshacer», en el lugar de la cita */
    if (!e.target.closest || !e.target.closest('#stUndo') || !stCur) return;
    if (!stUndo) { stGoneClear(null); return; }
    stCur.it = stUndo.its.map(([o, old]) => { const n = o.n; Object.assign(o, old); o.n = n; if (!old.g) delete o.g; return o; }); stUndo = null;
    const st0 = dl.scrollTop; stTouch(stCur); stRenderEdit(); dl.scrollTop = st0;
  });
  document.addEventListener('click', (e) => { if ($('stGone') && !(e.target.closest && e.target.closest('#stUndo'))) stGoneClear(e.target); }, true);   /* la siguiente acción lo quita */
  document.addEventListener('keydown', (e) => {
    if (!$('stGone') || /^(Tab|Shift|Control|Alt|Meta|CapsLock)$/.test(e.key)) return;
    const a = document.activeElement; if (a && a.closest && a.closest('#stUndo')) return;
    stGoneClear(a);
  }, true);""")

# ---------- novedades ----------
rep("""  version: 101, fecha: '9 de diciembre de 2026',""", """  version: 102, fecha: '9 de diciembre de 2026',""")
a0 = s.index("  consejos: [\n    ['Varias citas con un título:'")
a1 = s.index("  ]\n};\nconst SEEN_KEY")
s = s[:a0] + """  consejos: [
    ['Elegir un versículo:', ' toca uno y ya queda en el cuadro. Para varios, mantén presionado el primero y toca el último.'],
    ['Quitar una cita:', ' en «Editar el estudio», el aviso con «Deshacer» sale en el mismo lugar de la cita y se va con tu siguiente toque, sin mover la pantalla.'],
    ['Agregar una cita:', ' en el cuadro, la × borra lo escrito y la lupa agrega el pasaje; ya no hay botón «Agregar».']
""" + s[a1:]
open(p, 'w', encoding='utf-8').write(s)
print('OK')
