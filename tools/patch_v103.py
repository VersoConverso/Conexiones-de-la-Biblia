"""v103: ✓ en vez de lupa; ⋮ (Subir, Bajar, Quitar) en vez de flechas y cesto; la cita se cambia en su lugar; ampliar viendo el texto."""
import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:80]))
    s = s.replace(a, b)

# ---------- CSS ----------
rep(""".std-cit { flex: 1 1 auto; min-width: 0; display: flex; align-items: center; gap: 6px; padding: 6px 6px; border: 0; border-radius: 6px; background: none; color: inherit; font: inherit; text-align: left; cursor: pointer; }
.std-cit:hover { background: var(--grid); }
@media (max-width: 360px) { .std-eh { gap: 4px; } .std-ib { width: 34px; height: 34px; } .std-cit { gap: 4px; padding: 6px 4px; } }   /* en teléfonos angostos, cabe la cita abreviada */""",
""".std-cit { flex: 1 1 auto; min-width: 0; display: flex; align-items: center; gap: 2px; }
.std-cl { flex: 0 1 auto; min-width: 0; padding: 6px 6px; border: 0; border-radius: 6px; background: none; color: inherit; font: inherit; text-align: left; cursor: pointer; }   /* la cita: al tocarla se cambia en su lugar */
.std-cx { flex: none; display: grid; place-items: center; width: 34px; height: 34px; padding: 0; border: 0; border-radius: 6px; background: none; color: var(--ink-2); cursor: pointer; }   /* el ⌄: el texto */
.std-cl:hover, .std-cx:hover { background: var(--grid); }
@media (max-width: 360px) { .std-eh { gap: 2px; } .std-cl { padding: 6px 4px; } .std-cx { width: 30px; } }   /* en teléfonos angostos, cabe la cita abreviada */""")
rep(""".std-cit.tight .std-chv { display: none; }
.std-cit:focus-visible { outline: 2px solid var(--focus); outline-offset: 1px; }""",
""".std-cl:focus-visible, .std-cx:focus-visible { outline: 2px solid var(--focus); outline-offset: 1px; }""")
rep(""".std-cit[aria-expanded="true"] .std-chv { transform: rotate(180deg); }""",
""".std-cx[aria-expanded="true"] .std-chv { transform: rotate(180deg); }
.std-eh .std-addc { flex: 1 1 auto; min-width: 0; margin: 0; }   /* el cuadro para cambiar la cita, en el lugar de la cita */
.std-cmsg:empty { display: none; }
/* el texto de la cita, ampliable: la cita y, en gris, versículos antes y después */
.src-body .std-ptx.std-ext { margin: 6px 0 0; padding: 6px 4px; }
.std-exh { margin: 0 6px 6px; color: var(--ink-2); font: 400 12.5px/1.35 var(--font-body); }
.std-vr { display: flex; align-items: flex-start; gap: 6px; width: 100%; margin: 0; padding: 5px 6px; border: 0; border-left: 3px solid transparent; border-radius: 0 6px 6px 0; background: none; color: var(--ink); font: inherit; text-align: left; }
button.std-vr { cursor: pointer; }
button.std-vr:hover { background: var(--surface); }
button.std-vr:focus-visible, .std-vm:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }
.std-vt { flex: 1 1 auto; min-width: 0; }
.std-vi { border-left-color: var(--ink); }
.std-vg { color: var(--ink-2); }
.std-vic { flex: none; display: grid; place-items: center; width: 22px; height: 22px; margin-top: 1px; color: var(--ink-2); }
.std-vic svg { width: 17px; height: 17px; fill: none; stroke: currentColor; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; }
.std-vm { display: flex; align-items: center; justify-content: center; gap: 6px; width: 100%; height: 34px; margin: 4px 0; padding: 0 10px; border: 1px dashed var(--axis); border-radius: 8px; background: none; color: var(--ink); font: 600 13.5px/1 var(--font-body); cursor: pointer; }
.std-vm:hover { background: var(--surface); }
.std-vm svg { flex: none; width: 16px; height: 16px; fill: none; stroke: currentColor; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; }""")
rep(""".bkgo svg { width: 21px; height: 21px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; }""",
""".bkgo svg { width: 21px; height: 21px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; }
.bkgo svg.xi { width: 18px; height: 18px; stroke-width: 2.2; stroke-linejoin: round; }   /* la ✓, del mismo trazo que la × */""")

# ---------- ✓ en vez de lupa ----------
rep("""/* dentro del cuadro, a la derecha: la × (borra el texto, solo si hay) y, a su derecha, la lupa (busca o agrega; envía el formulario) */
function bkSearch(inp) {
  const box = inp.parentNode, x = el('button', 'bkx'), go = el('button', 'bkgo');""",
"""/* dentro del cuadro, a la derecha: la × (borra el texto, solo si hay) y, a su derecha, la ✓ (agrega o cambia; envía el formulario) */
function bkSearch(inp, label) {
  const box = inp.parentNode, x = el('button', 'bkx'), go = el('button', 'bkgo');""")
rep("""  go.type = 'submit'; go.title = 'Agregar'; go.setAttribute('aria-label', 'Agregar');
  go.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5"/></svg>';
  box.append(x, go); inp.classList.add('has-go2');""",
"""  go.type = 'submit'; go.title = label || 'Agregar'; go.setAttribute('aria-label', label || 'Agregar');
  go.innerHTML = OK_SVG;
  box.append(x, go); inp.classList.add('has-go2');""")

# ---------- estado ----------
rep("""let ST = null, stCur = null, stCtx = '', stEditing = false, stSaveT = 0, stDelT = 0, stPickItems = null, stUndo = null, stCover = null, stMore = null;""",
"""let stEditCit = null, stMoveAct = null; const stExt = new WeakMap();   /* stEditCit: la cita que se cambia en su lugar; stMoveAct(a, k): subir, bajar o quitar; stExt: por cita, cuántos versículos grises se ven (b antes, a después) y si se ve todo el medio (m) */
let ST = null, stCur = null, stCtx = '', stEditing = false, stSaveT = 0, stDelT = 0, stPickItems = null, stUndo = null, stCover = null, stMore = null;""")
rep("""  stCur = x; stEditing = !!edit; stUndo = null; stMore = null; stOpenTx.clear();""",
"""  stCur = x; stEditing = !!edit; stUndo = null; stMore = null; stEditCit = null; stOpenTx.clear();""")
rep("""  if (stMore && (stMore.g || !x.it.includes(stMore))) stMore = null;""",
"""  if (stMore && (stMore.g || !x.it.includes(stMore))) stMore = null;
  if (stEditCit && !x.it.includes(stEditCit)) stEditCit = null;""")
rep("""$('stDone').addEventListener('click', () => { stFlush(); stEditing = false; stUndo = null;""",
"""$('stDone').addEventListener('click', () => { stFlush(); stEditing = false; stUndo = null; stEditCit = null;""")
rep("""  $('stEdit').addEventListener('click', () => { stEditing = true; stUndo = null;""",
"""  $('stEdit').addEventListener('click', () => { stEditing = true; stUndo = null; stEditCit = null;""")

# ---------- filas del texto: con el final de cada fila ----------
rep("""      each(x > 0 ? rowLabel(i, j - 1, pc) : '', t, i); n++; pc = verseChap[j - 1];""",
"""      each(x > 0 ? rowLabel(i, j - 1, pc) : '', t, i, j - 1); n++; pc = verseChap[j - 1];""")

# ---------- stRenderEdit: título ----------
rep("""    if (many) for (const [a, sym, name, off] of [['gup', ST_UP, 'Subir el título con sus citas', gi === 0], ['gdn', ST_DN, 'Bajar el título con sus citas', gi === G.length - 1]]) {
      const b = el('button', 'std-ib'); b.innerHTML = sym; b.type = 'button'; b.dataset.a = a; b.dataset.k = String(k0); b.disabled = off;
      b.title = name; b.setAttribute('aria-label', name); qh.append(b);
    }""",
"""    if (many && G.length > 1) {                          /* el ⋮ del título: lo sube o lo baja con todas sus citas */
      const gb = rowMenuBtnMake('este título', () => {
        const o = [];
        if (gi > 0) o.push(['Subir el título con sus citas', ST_UP, () => stMoveAct('gup', k0)]);
        if (gi < G.length - 1) o.push(['Bajar el título con sus citas', ST_DN, () => stMoveAct('gdn', k0)]);
        return o;
      });
      gb.classList.add('std-gmb'); gb.dataset.k = String(k0); qh.append(gb);
    }""")

# ---------- stRenderEdit: cada cita ----------
rep("""      const cit = el('button', 'std-cit'); cit.type = 'button'; cit.dataset.k = String(k);
      cit.title = 'Ver el texto del pasaje'; cit.setAttribute('aria-label', 'Ver el texto de ' + lab);
      cit.setAttribute('aria-expanded', String(stOpenTx.has(p.v + ':' + p.x)));
      cit.append(el('span', 'std-cn', lab)); cit.insertAdjacentHTML('beforeend', '<svg class="std-chv" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6 9l6 6 6-6"/></svg>');
      h.append(cit);
      /* sola, la cita sube o baja con su título; con otras, se mueve entre ellas y, desde la orilla, sale y queda aparte */
      for (const [a, sym, name, off] of [['up', ST_UP, 'Subir', !many && gi === 0], ['dn', ST_DN, 'Bajar', !many && gi === G.length - 1], ['rm', TRASH_SVG, 'Quitar', false]]) {
        const b = el('button', 'std-ib'); b.innerHTML = sym; b.type = 'button'; b.dataset.a = a; b.dataset.k = String(k); b.disabled = off;
        const nm = many && ((a === 'up' && k === k0) || (a === 'dn' && k === k1 - 1)) ? name + ' (sale de este título)' : name;
        b.title = nm; b.setAttribute('aria-label', nm + ' ' + lab); h.append(b);
      }
""",
"""      if (stEditCit === p) {                             /* la cita se cambia en su lugar: un cuadro como los demás (libro, ×, ✓) */
        const f = el('form', 'std-add std-addc'), inp = el('input', 'std-cin');
        f.autocomplete = 'off'; f.dataset.k = String(k); inp.value = lab; inp.spellcheck = false; inp.enterKeyHint = 'done';
        inp.placeholder = 'Cita: Juan 14:1-3'; inp.setAttribute('aria-label', 'Cambiar la cita (por ejemplo, Juan 14:1-3)');
        f.append(inp); bkField(inp, { chap: true }); bkSearch(inp, 'Cambiar la cita');
        h.append(f);
      } else {
        const cit = el('div', 'std-cit'); cit.dataset.k = String(k);
        const cl = el('button', 'std-cl'); cl.type = 'button'; cl.dataset.k = String(k);
        cl.title = 'Cambiar la cita'; cl.setAttribute('aria-label', 'Cambiar la cita ' + lab); cl.append(el('span', 'std-cn', lab));
        const cx = el('button', 'std-cx'); cx.type = 'button'; cx.dataset.k = String(k);
        cx.title = 'Ver el texto del pasaje'; cx.setAttribute('aria-label', 'Ver el texto de ' + lab);
        cx.setAttribute('aria-expanded', String(stOpenTx.has(p.v + ':' + p.x)));
        cx.innerHTML = '<svg class="std-chv" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6 9l6 6 6-6"/></svg>';
        cit.append(cl, cx); h.append(cit);
        /* el ⋮: sola, la cita sube o baja con su título; con otras, se mueve entre ellas y, desde la orilla, sale y queda aparte */
        const mb = rowMenuBtnMake(lab, () => {
          const o = [], edge = (a) => many && ((a === 'up' && k === k0) || (a === 'dn' && k === k1 - 1)) ? ' (sale de este título)' : '';
          if (many || gi > 0) o.push(['Subir' + edge('up'), ST_UP, () => stMoveAct('up', k)]);
          if (many || gi < G.length - 1) o.push(['Bajar' + edge('dn'), ST_DN, () => stMoveAct('dn', k)]);
          o.push(['Quitar', TRASH_SVG, () => stMoveAct('rm', k), true]);
          return o;
        });
        mb.classList.add('std-mb'); mb.dataset.k = String(k); h.append(mb);
      }
""")
rep("""      c.append(h);
      if (stOpenTx.has(p.v + ':' + p.x) && vstate === 'ready') c.append(stTxNode(p));   /* sigue abierto al volver a dibujar la lista */""",
"""      const cm = el('p', 'std-msg std-cmsg'); cm.setAttribute('role', 'status');
      c.append(h, cm);
      if (stOpenTx.has(p.v + ':' + p.x) && vstate === 'ready') c.append(stExtNode(p));   /* sigue abierto al volver a dibujar la lista */""")

# ---------- ver el texto: ahora con versículos grises ----------
rep("""  if (old) { old.remove(); stOpenTx.delete(key); btn.setAttribute('aria-expanded', 'false'); return; }""",
"""  if (old) { old.remove(); stOpenTx.delete(key); stExt.delete(p); btn.setAttribute('aria-expanded', 'false'); return; }""")
rep("""    const t = stTextPlain(p.v, p.x, 12);
    if (!t) { const m = el('p', 'std-ptx', 'No se pudo cargar el texto.'); li.querySelector('.std-eh').after(m); setTimeout(() => m.remove(), 3000); return; }
    if (t.length <= ST_TXSHORT) { li.querySelector('.std-eh').after(stTxNode(p)); stOpenTx.add(key); btn.setAttribute('aria-expanded', 'true'); return; }
    const d = $('stTx'), body = $('stTxBody'); $('stTxTitle').textContent = stLabel(p.v, p.x);
    body.textContent = ''; body.append(stTextNodes(p.v, p.x, 12));
    stDlgShow(d); d.scrollTop = 0;
  };""",
"""    const t = stTextPlain(p.v, p.x, 12);
    if (!t) { const m = el('p', 'std-ptx', 'No se pudo cargar el texto.'); li.querySelector('.std-cmsg').after(m); setTimeout(() => m.remove(), 3000); return; }
    li.querySelector('.std-cmsg').after(stExtNode(p)); stOpenTx.add(key); btn.setAttribute('aria-expanded', 'true');   /* siempre debajo de la cita, con sus versículos de antes y después */
  };""")
rep("""  const w = el('p', 'std-ptx', 'Cargando el texto…'); li.querySelector('.std-eh').after(w);""",
"""  const w = el('p', 'std-ptx', 'Cargando el texto…'); li.querySelector('.std-cmsg').after(w);""")

# ---------- funciones nuevas ----------
rep("""/* «Otra cita con este título»: el cuadro (con el libro a la izquierda) y su aviso */""",
"""/* cambiar la cita de un pasaje (v, x) sin perder su nota ni su título; '' si se pudo, o el motivo */
function stSetCit(p, v, x) {
  const it = stCur.it, k = it.indexOf(p); let k0 = k, k1 = k + 1;
  while (k0 > 0 && it[k0].g) k0--;
  while (k1 < it.length && it[k1].g) k1++;
  if (it.slice(k0, k1).some((q) => q !== p && q.v === v && q.x === x)) return 'Ya está con este título.';
  const was = stOpenTx.delete(p.v + ':' + p.x);
  p.v = v; p.x = x; if (was) stOpenTx.add(v + ':' + x);
  stTouch(stCur);
  return '';
}
function stCitChange(p, v, x) {                         /* la cambia y redibuja la lista en el mismo lugar */
  const err = stSetCit(p, v, x), k = stCur.it.indexOf(p), dl = $('stDlg');
  if (err) { const m = $('stEdOl').querySelector('.std-ec[data-k="' + k + '"] .std-cmsg'); if (m) m.textContent = err; return false; }
  stUndo = null; stEditCit = null;
  const st0 = dl.scrollTop; stRenderEdit(); dl.scrollTop = st0; savedFlash(dl);
  return true;
}
const STX_MORE = 4, STX_MID = 8;                       /* versículos grises que suma «Ver más»; desde cuántos de la cita se esconde el medio */
const STX_PLUS = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 5v14M5 12h14"/></svg>';
const STX_MINUS = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M5 12h14"/></svg>';
/* el texto de la cita, al editar: la cita y, en gris, unos versículos antes y después del mismo libro.
   Tocar uno gris la amplía hasta él; tocar el primero o el último de la cita lo quita. «Ver más» suma más grises. */
function stExtNode(p) {
  const T = vtext || txOf(mainVer()) || [], S = stExt.get(p) || { b: 3, a: 3, m: false }; stExt.set(p, S);
  const bk = chapBook[verseChap[p.v]], c1 = bookFirst[bk + 1] - 1, lo = chapStart[bookFirst[bk]], hi = chapStart[c1] + chapVerses[c1] - 1;
  const next = (i) => { let j = i + 1; while (j <= hi && !T[j]) j++; return j; };      /* dónde empieza la fila siguiente */
  const startOf = (v) => { let q = v; while (q > lo && !T[q]) q--; return q; };         /* dónde empieza la fila de v */
  const e = Math.min(hi, p.v + p.x), inn = [];
  for (let i = startOf(p.v); i <= e && T[i];) { const j = next(i); inn.push({ s: i, e: j - 1, k: 'in' }); i = j; }
  const box = el('div', 'std-ptx std-ext');
  if (!inn.length) { box.textContent = 'No se pudo cargar el texto.'; return box; }
  const pre = []; let q = inn[0].s - 1;
  for (let n = 0; n < S.b && q >= lo; n++) { const s = startOf(q); if (!T[s]) { q = lo - 1; break; } pre.unshift({ s, e: q, k: 'pre' }); q = s - 1; }
  const moreB = q >= lo && !!T[startOf(q)];
  const post = []; let r = inn[inn.length - 1].e + 1;
  for (let n = 0; n < S.a && r <= hi && T[r]; n++) { const j = next(r); post.push({ s: r, e: j - 1, k: 'post' }); r = j; }
  const moreA = r <= hi && !!T[r];
  const nin = inn.length, hide = nin > STX_MID && !S.m;
  const hint = [pre.length || post.length || moreB || moreA ? 'Toca un versículo gris para llegar hasta él.' : '', nin > 1 ? 'Toca el primero o el último de la cita para quitarlo.' : ''].filter(Boolean).join(' ');
  if (hint) box.append(el('p', 'std-exh', hint));
  const more = (d, up) => {
    const b = el('button', 'std-vm std-vmore'); b.type = 'button'; b.dataset.d = d;
    b.setAttribute('aria-label', 'Ver más versículos ' + (up ? 'antes' : 'después'));
    b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="' + (up ? 'M6 15l6-6 6 6' : 'M6 9l6 6 6-6') + '"/></svg>';
    b.append(el('span', null, 'Ver más')); return b;
  };
  let pc = verseChap[p.v];
  const row = (rw, act) => {
    const d = el(act ? 'button' : 'div', 'std-vr ' + (rw.k === 'in' ? 'std-vi' : 'std-vg')), t = el('span', 'std-vt');
    t.append(el('span', 'std-vn', rowLabel(rw.s, rw.e, pc)), wjNodes(mainVer(), rw.s, [T[rw.s]])); pc = verseChap[rw.e];
    d.append(t);
    if (act) {
      d.type = 'button'; d.dataset.act = act; d.dataset.s = String(rw.s); d.dataset.e = String(rw.e);
      d.setAttribute('aria-label', (rw.k === 'in' ? 'Quitar ' : 'Llegar hasta ') + refText(rw.s, rw.e - rw.s));
      const ic = el('span', 'std-vic'); ic.innerHTML = rw.k === 'in' ? STX_MINUS : STX_PLUS; d.append(ic);
    }
    return d;
  };
  if (moreB) box.append(more('b', true));
  for (const rw of pre) box.append(row(rw, 'pre'));
  inn.forEach((rw, i) => {
    if (hide && i >= 3 && i < nin - 3) {
      if (i === 3) { const m = el('button', 'std-vm std-vmid', 'Mostrar los ' + (nin - 6) + ' del medio'); m.type = 'button'; box.append(m); }
      return;
    }
    box.append(row(rw, nin > 1 && i === 0 ? 'first' : nin > 1 && i === nin - 1 ? 'last' : ''));
  });
  for (const rw of post) box.append(row(rw, 'post'));
  if (moreA) box.append(more('a', false));
  return box;
}
/* «Otra cita con este título»: el cuadro (con el libro a la izquierda) y su aviso */""")

# ---------- eventos ----------
rep("""  $('stEdOl').addEventListener('click', (e) => { const c = e.target.closest && e.target.closest('.std-cit'); if (c) stTxToggle(c); });""",
"""  $('stEdOl').addEventListener('click', (e) => {
    const t = e.target; if (!stCur || !t.closest) return;
    const cx = t.closest('.std-cx'); if (cx) { stTxToggle(cx); return; }          /* el ⌄: el texto de la cita */
    const cl = t.closest('.std-cl');
    if (cl) {                                                                      /* el nombre de la cita: se vuelve un cuadro, en su lugar */
      const k = +cl.dataset.k; if (!stCur.it[k]) return;
      stEditCit = stCur.it[k]; const st0 = dl.scrollTop; stRenderEdit(); dl.scrollTop = st0;
      const f = $('stEdOl').querySelector('.std-cin'); if (f) { try { f.focus({ preventScroll: true }); f.select(); } catch (_) { /* sin foco */ } }
      return;
    }
    const ec = t.closest('.std-ec'), p = ec && stCur.it[+ec.dataset.k]; if (!p) return;
    const mo = t.closest('.std-vmore'), mi = t.closest('.std-vmid'), vr = t.closest('button.std-vr[data-act]'), ex = ec.querySelector('.std-ext');
    if ((mo || mi) && ex) {                                                        /* «Ver más» y «Mostrar los del medio» */
      const S = stExt.get(p); if (!S) return;
      if (mo) S[mo.dataset.d] += STX_MORE; else S.m = true;
      const nn = stExtNode(p); ex.replaceWith(nn);
      const f = mo ? nn.querySelector('.std-vmore[data-d="' + mo.dataset.d + '"]') : nn.querySelector('.std-vr'); if (f) { try { f.focus({ preventScroll: true }); } catch (_) { /* sin foco */ } }
      return;
    }
    if (vr) {                                                                      /* un versículo: amplía la cita hasta él, o quita el de la orilla */
      const s0 = +vr.dataset.s, e0 = +vr.dataset.e, a = vr.dataset.act, end = p.v + p.x;
      let v = p.v, z = end;
      if (a === 'pre') v = s0; else if (a === 'post') z = e0; else if (a === 'first') v = e0 + 1; else z = s0 - 1;
      if (z < v) return;
      const k = stCur.it.indexOf(p);
      if (stCitChange(p, v, z - v)) { const f = $('stEdOl').querySelector('.std-cx[data-k="' + k + '"]'); if (f) { try { f.focus({ preventScroll: true }); } catch (_) { /* sin foco */ } } }
    }
  });
  $('stEdOl').addEventListener('keydown', (e) => {       /* Esc en el cuadro de la cita: solo lo cierra */
    if (e.key !== 'Escape' || !e.target.classList || !e.target.classList.contains('std-cin')) return;
    e.preventDefault(); e.stopPropagation();
    const k = stCur ? stCur.it.indexOf(stEditCit) : -1; stEditCit = null; stRenderEdit();
    const nb = $('stEdOl').querySelector('.std-cl[data-k="' + k + '"]'); if (nb) nb.focus();
  });
  $('stEdOl').addEventListener('submit', (e) => {        /* ✓ o Intro en el cuadro de la cita */
    const f = e.target.closest && e.target.closest('.std-addc'); if (!f || !stCur) return;
    e.preventDefault();
    const k = +f.dataset.k, p = stCur.it[k], inp = f.querySelector('.std-cin'), m = f.closest('.std-ec').querySelector('.std-cmsg'), t = inp.value.trim();
    if (!p) return;
    const close = () => { stEditCit = null; const st0 = dl.scrollTop; stRenderEdit(); dl.scrollTop = st0; const nb = $('stEdOl').querySelector('.std-cl[data-k="' + k + '"]'); if (nb) { try { nb.focus({ preventScroll: true }); } catch (_) { /* sin foco */ } } };
    m.textContent = '';
    if (!t) { close(); return; }                                                   /* vacío: queda como estaba */
    const r = parsePassages(t);
    if (r.errors.length || !r.blocks.length) { m.textContent = r.errors.join(' ') || 'Escribe una cita; por ejemplo, «Juan 14:1-3».'; return; }
    if (r.blocks.length > 1) { m.textContent = 'Escribe una sola cita. Para agregar otra, usa «Otra cita con este título».'; return; }
    const b = r.blocks[0], v = b.v0, x = b.v1 - b.v0;
    if (v === p.v && x === p.x) { close(); return; }
    if (stCitChange(p, v, x)) { const nb = $('stEdOl').querySelector('.std-cl[data-k="' + k + '"]'); if (nb) { try { nb.focus({ preventScroll: true }); } catch (_) { /* sin foco */ } } }
  });""")
rep("""e.target.classList.contains('std-gin') || !stCur) return; clearTimeout(t);""",
"""e.target.classList.contains('std-gin') || e.target.classList.contains('std-cin') || !stCur) return; clearTimeout(t);""")

# ---------- subir, bajar y quitar: ahora desde el ⋮ ----------
rep("""  $('stEdOl').addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('.std-ib'); if (!b || b.disabled || !stCur) return;
    const k = +b.dataset.k, a = b.dataset.a, msg = $('stAddMsg'), p = stCur.it[k];
    if (!p) return;""",
"""  stMoveAct = (a, k) => {                                /* Subir, Bajar o Quitar (del ⋮ de la cita o del título) */
    const msg = $('stAddMsg'), p = stCur && stCur.it[k];
    if (!p) return;""")
rep("""    const nb = fk < 0 ? null : $('stEdOl').querySelector('.std-ib[data-a="' + a + '"][data-k="' + fk + '"]:not(:disabled)') || $('stEdOl').querySelector('.std-ib[data-k="' + fk + '"]:not(:disabled)');
    const fo = nb || $('stUndo') || $('stAddIn');
    try { fo.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
  });""",
"""    const nb = fk < 0 ? null : $('stEdOl').querySelector('.std-mb[data-k="' + fk + '"]');
    const fo = nb || $('stUndo') || $('stAddIn');
    try { fo.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
  };""")

# ---------- novedades ----------
rep("""  version: 102, fecha: '9 de diciembre de 2026',""", """  version: 103, fecha: '9 de diciembre de 2026',""")
rep("""    ['Elegir un versículo:', ' toca uno y ya queda en el cuadro. Para varios, mantén presionado el primero y toca el último.'],
    ['Quitar una cita:', ' en «Editar el estudio», el aviso con «Deshacer» sale en el mismo lugar de la cita y se va con tu siguiente toque, sin mover la pantalla.'],
    ['Agregar una cita:', ' en el cuadro, la × borra lo escrito y la lupa agrega el pasaje; ya no hay botón «Agregar».']""",
"""    ['Cambiar una cita:', ' en «Editar el estudio», toca su nombre y escribe o elige la nueva en su mismo lugar; la nota se queda.'],
    ['Ampliar viendo el texto:', ' abre el ⌄ de una cita: salen en gris versículos antes y después. Toca uno gris para llegar hasta él, o el primero o el último de la cita para quitarlo.'],
    ['Subir, bajar o quitar:', ' ahora están en el menú ⋮ de cada cita, y el cuadro para agregar lleva una palomita en vez de la lupa.']""")
open(p, 'w', encoding='utf-8').write(s)
print('OK')
