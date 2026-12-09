"""v105: en Nuevo estudio y Editar el estudio, el ⌄ muestra solo el texto de la cita con un botón «Contexto»;
al tocarlo salen versículos de antes y después (más claros), cada uno con su casilla, y «Listo» guarda los marcados."""
import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:80]))
    s = s.replace(a, b)

# ---------- CSS ----------
i = s.index('.std-exh { margin: 0 6px 6px;')
j = s.index('.std-vm { display: flex;')
s = s[:i] + """.src-body .std-ptx.std-ext { display: flow-root; }
.std-ctxb { float: right; display: inline-flex; align-items: center; gap: 5px; height: 30px; margin: 0 0 4px 8px; padding: 0 10px 0 7px; border: 1px solid var(--axis); border-radius: 8px; background: var(--surface); color: var(--ink); font: 600 12.5px/1 var(--font-body); cursor: pointer; }   /* «Contexto»: arriba a la derecha del texto */
.std-ctxb:hover { border-color: var(--ink-2); }
.std-ctxb:focus-visible, .std-ctxok:focus-visible { outline: 2px solid var(--focus); outline-offset: 1px; }
.std-ctxi { flex: none; width: 20px; height: 20px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
.std-ctxi .std-ctxl { stroke-opacity: 0.38; }
.std-ctxi path:not(:first-child):not(:nth-child(2)) { stroke-width: 1.5; }
.std-xh { display: flex; align-items: center; gap: 8px; margin: 0 0 6px; padding: 0 2px 0 6px; }
.std-xh.std-xf { justify-content: flex-end; margin: 6px 0 0; }
.std-xh > span { flex: 1 1 auto; min-width: 0; color: var(--ink-2); font: 400 12.5px/1.35 var(--font-body); }
.std-ctxok { flex: none; display: inline-flex; align-items: center; gap: 6px; height: 32px; padding: 0 12px 0 9px; border: 1px solid var(--ink); border-radius: 8px; background: var(--ink); color: var(--surface); font: 600 13.5px/1 var(--font-body); cursor: pointer; }
.std-ctxok:hover { opacity: 0.88; }
.std-ctxok .xi { width: 16px; height: 16px; }
.std-vr { display: flex; align-items: flex-start; gap: 8px; width: 100%; margin: 0; padding: 5px 6px; border: 0; border-left: 3px solid transparent; border-radius: 0 6px 6px 0; background: none; color: var(--ink); font: inherit; text-align: left; cursor: pointer; }
.std-vr:hover { background: var(--surface); }
.std-vr:focus-within { background: var(--surface); }
.std-vt { flex: 1 1 auto; min-width: 0; }
.std-vi { border-left-color: var(--ink); }
.std-vg { color: var(--ink-2); opacity: 0.82; }
.std-vr .std-vck { flex: none; width: 22px; min-width: 22px; height: 22px; margin: 1px 0 0; padding: 0; accent-color: var(--ink); cursor: pointer; }
.std-vck:focus-visible { outline: 2px solid var(--focus); outline-offset: 1px; }
""" + s[j:]

# ---------- JS: estado y la vista ----------
rep("const stExt = new WeakMap();   /* stEditCit: la cita que se cambia en su lugar; stMoveAct(a, k): subir, bajar o quitar; stExt: por cita, cuántos versículos grises se ven (b antes, a después) y si se ve todo el medio (m) */",
    "const stExt = new WeakMap();   /* stEditCit: la cita que se cambia en su lugar; stMoveAct(a, k): subir, bajar o quitar; stExt: por cita, el contexto: cuántos versículos de más se ven (b antes, a después), si se ve todo el medio (m), si está abierto (o) y qué filas están marcadas (sel; rowE: dónde termina cada fila) */")

a = s.index('/* el texto de la cita, al editar: la cita y, en gris, unos versículos antes y después del mismo libro.')
b = s.index('/* «Otra cita en este título»: el cuadro')
s = s[:a] + r"""const STX_CTX = '<svg class="std-ctxi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M7 3h7.5L20 8.5V19a2 2 0 0 1-2 2H7a3 3 0 0 1-3-3V6a3 3 0 0 1 3-3z"/><path d="M14.5 3v5.5H20"/><path class="std-ctxl" d="M7.5 9.2h4.8M7.5 18.8h4.8"/><path d="M7.5 12.4h4.8M7.5 15.6h4.8"/><path d="M16.3 11v8M14.7 12.6l1.6-1.6 1.6 1.6M14.7 17.4l1.6 1.6 1.6-1.6"/></svg>';
/* el texto de la cita, al editar: solo la cita, con «Contexto» arriba a la derecha. Con «Contexto» salen versículos de antes y
   después del mismo libro, más claros, cada uno con su casilla (los de la cita, marcados); «Listo» guarda los marcados */
function stExtNode(p) {
  const T = vtext || txOf(mainVer()) || [], S = stExt.get(p) || { b: 3, a: 3, m: false, o: false, sel: null, rowE: null }; stExt.set(p, S);
  const bk = chapBook[verseChap[p.v]], c1 = bookFirst[bk + 1] - 1, lo = chapStart[bookFirst[bk]], hi = chapStart[c1] + chapVerses[c1] - 1;
  const next = (i) => { let j = i + 1; while (j <= hi && !T[j]) j++; return j; };      /* dónde empieza la fila siguiente */
  const startOf = (v) => { let q = v; while (q > lo && !T[q]) q--; return q; };         /* dónde empieza la fila de v */
  const e = Math.min(hi, p.v + p.x), inn = [];
  for (let i = startOf(p.v); i <= e && T[i];) { const j = next(i); inn.push({ s: i, e: j - 1, k: 'in' }); i = j; }
  const box = el('div', 'std-ptx std-ext');
  if (!inn.length) { box.textContent = 'No se pudo cargar el texto.'; return box; }
  if (!S.o) {                                                                      /* solo el texto de la cita */
    const cb = el('button', 'std-ctxb'); cb.type = 'button'; cb.title = 'Ver los versículos de antes y de después'; cb.setAttribute('aria-label', 'Contexto: versículos de antes y de después');
    cb.innerHTML = STX_CTX; cb.append(el('span', null, 'Contexto'));
    box.append(cb, stTextNodes(p.v, p.x, 40)); return box;
  }
  const pre = []; let q = inn[0].s - 1;
  for (let n = 0; n < S.b && q >= lo; n++) { const s0 = startOf(q); if (!T[s0]) { q = lo - 1; break; } pre.unshift({ s: s0, e: q, k: 'pre' }); q = s0 - 1; }
  const moreB = q >= lo && !!T[startOf(q)];
  const post = []; let r = inn[inn.length - 1].e + 1;
  for (let n = 0; n < S.a && r <= hi && T[r]; n++) { const j = next(r); post.push({ s: r, e: j - 1, k: 'post' }); r = j; }
  const moreA = r <= hi && !!T[r];
  if (!S.sel) S.sel = new Set(inn.map((x) => x.s));
  S.rowE = new Map([...pre, ...inn, ...post].map((x) => [x.s, x.e]));
  const nin = inn.length, hide = nin > STX_MID && !S.m;
  const ok = () => { const b = el('button', 'std-ctxok'); b.type = 'button'; b.innerHTML = OK_SVG; b.append(el('span', null, 'Listo')); b.setAttribute('aria-label', 'Listo: guardar los versículos marcados'); return b; };
  const hd = el('div', 'std-xh'); hd.append(el('span', null, 'Marca los versículos que quieras en la cita.'), ok()); box.append(hd);
  const more = (d, up) => {
    const b = el('button', 'std-vm std-vmore'); b.type = 'button'; b.dataset.d = d;
    b.setAttribute('aria-label', 'Ver más versículos ' + (up ? 'antes' : 'después'));
    b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="' + (up ? 'M6 15l6-6 6 6' : 'M6 9l6 6 6-6') + '"/></svg>';
    b.append(el('span', null, 'Ver más')); return b;
  };
  let pc = verseChap[p.v];
  const row = (rw) => {
    const on = S.sel.has(rw.s), d = el('label', 'std-vr ' + (on ? 'std-vi' : 'std-vg')), t = el('span', 'std-vt'), c = el('input', 'std-vck');
    t.append(el('span', 'std-vn', rowLabel(rw.s, rw.e, pc)), wjNodes(mainVer(), rw.s, [T[rw.s]])); pc = verseChap[rw.e];
    c.type = 'checkbox'; c.checked = on; c.dataset.s = String(rw.s); c.setAttribute('aria-label', refText(rw.s, rw.e - rw.s));
    d.append(t, c); return d;
  };
  if (moreB) box.append(more('b', true));
  for (const rw of pre) box.append(row(rw));
  inn.forEach((rw, i) => {
    if (hide && i >= 3 && i < nin - 3) {
      if (i === 3) { const m = el('button', 'std-vm std-vmid', 'Mostrar los ' + (nin - 6) + ' del medio'); m.type = 'button'; box.append(m); }
      return;
    }
    box.append(row(rw));
  });
  for (const rw of post) box.append(row(rw));
  if (moreA) box.append(more('a', false));
  const ft = el('div', 'std-xh std-xf'); ft.append(ok()); box.append(ft);
  return box;
}
/* «Listo»: las filas marcadas pasan a ser la cita. Si quedan huecos entre ellas, cada tramo seguido es una cita del mismo título */
function stCtxApply(p, closeTx) {
  const S = stExt.get(p), k = stCur ? stCur.it.indexOf(p) : -1, dl = $('stDlg'); if (!S || !S.sel || k < 0) return false;
  const ec = $('stEdOl').querySelector('.std-ec[data-k="' + k + '"]'), msg = (t) => { const m = ec && ec.querySelector('.std-cmsg'); if (m) m.textContent = t; };
  const rs = [...S.sel].filter((a) => S.rowE.has(a)).sort((a, b) => a - b), out = [];
  for (const a of rs) { const z = S.rowE.get(a), l = out[out.length - 1]; if (l && l.z + 1 === a) l.z = z; else out.push({ v: a, z }); }
  if (!out.length) return false;
  const it = stCur.it; let k0 = k, k1 = k + 1; while (k0 > 0 && it[k0].g) k0--; while (k1 < it.length && it[k1].g) k1++;
  const rest = out.slice(1).filter((r) => !it.slice(k0, k1).some((q) => q !== p && q.v === r.v && q.x === r.z - r.v));
  if (it.length + rest.length > ST_MAXP) { msg('Son demasiados pasajes en el estudio.'); return false; }
  const top0 = ec ? ec.getBoundingClientRect().top : 0;
  const was = stOpenTx.has(p.v + ':' + p.x), err = stSetCit(p, out[0].v, out[0].z - out[0].v);
  if (err) { msg(err); return false; }
  rest.forEach((r, i) => { it.splice(k + 1 + i, 0, { v: r.v, x: r.z - r.v, n: '', q: '', g: 1 }); if (was && !closeTx) stOpenTx.add(r.v + ':' + (r.z - r.v)); });
  stTouch(stCur); stExt.delete(p);
  if (closeTx) stOpenTx.delete(p.v + ':' + p.x);
  stUndo = null; stEditCit = null; stRenderEdit();
  const ec2 = $('stEdOl').querySelector('.std-ec[data-k="' + k + '"]');
  if (ec2) { dl.scrollTop += ec2.getBoundingClientRect().top - top0; if (rest.length) { const m = ec2.querySelector('.std-cmsg'); if (m) m.textContent = 'Quedaron ' + (rest.length + 1) + ' citas en este título, porque faltan versículos entre las marcadas.'; } }
  savedFlash(dl); return true;
}
""" + s[b:]

# ---------- ⌄ ----------
rep("if (old) { old.remove(); stOpenTx.delete(key); stExt.delete(p); btn.setAttribute('aria-expanded', 'false'); return; }",
    "if (old) {                                                                       /* cerrar: si el contexto estaba abierto, guarda lo marcado */\n    const S = stExt.get(p); if (S && S.o && S.sel && stCtxApply(p, true)) return;\n    old.remove(); stOpenTx.delete(key); stExt.delete(p); btn.setAttribute('aria-expanded', 'false'); return;\n  }")
rep("const was = stOpenTx.delete(p.v + ':' + p.x);\n  p.v = v; p.x = x; if (was) stOpenTx.add(v + ':' + x);",
    "const was = stOpenTx.delete(p.v + ':' + p.x); stExt.delete(p);\n  p.v = v; p.x = x; if (was) stOpenTx.add(v + ':' + x);")

# ---------- clics ----------
a = s.index("    const mo = t.closest('.std-vmore'), mi = t.closest('.std-vmid'), vr = t.closest('button.std-vr[data-act]'), ex = ec.querySelector('.std-ext');")
b = s.index("  $('stEdOl').addEventListener('keydown', (e) => {       /* Esc en el cuadro de la cita: solo lo cierra */")
s = s[:a] + """    const mo = t.closest('.std-vmore'), mi = t.closest('.std-vmid'), ex = ec.querySelector('.std-ext');
    if (t.closest('.std-ctxb') && ex) {                                            /* «Contexto»: salen los versículos de antes y de después */
      const S = stExt.get(p); if (!S) return;
      S.o = true; S.sel = null; ex.replaceWith(stExtNode(p));
      const f = ec.querySelector('.std-ctxok'); if (f) { try { f.focus({ preventScroll: true }); } catch (_) { /* sin foco */ } }
      return;
    }
    if (t.closest('.std-ctxok')) { stCtxApply(p); return; }                        /* «Listo»: guarda los marcados y vuelve al texto */
    if ((mo || mi) && ex) {                                                        /* «Ver más» y «Mostrar los del medio»: lo que se lee no se mueve */
      const S = stExt.get(p); if (!S) return;
      const a0 = ex.querySelector('.std-vck'), s0 = a0 && a0.dataset.s, y0 = a0 ? a0.getBoundingClientRect().top : 0;
      if (mo) S[mo.dataset.d] += STX_MORE; else S.m = true;
      const nn = stExtNode(p); ex.replaceWith(nn);
      const a1 = s0 && nn.querySelector('.std-vck[data-s="' + s0 + '"]'); if (a1) dl.scrollTop += a1.getBoundingClientRect().top - y0;
      const f = mo ? nn.querySelector('.std-vmore[data-d="' + mo.dataset.d + '"]') : nn.querySelector('.std-vck'); if (f) { try { f.focus({ preventScroll: true }); } catch (_) { /* sin foco */ } }
    }
  });
  $('stEdOl').addEventListener('change', (e) => {          /* una casilla: marca o desmarca sin tocar el resto (la pantalla no se mueve) */
    const c = e.target; if (!stCur || !c.classList || !c.classList.contains('std-vck')) return;
    const ec = c.closest('.std-ec'), p = ec && stCur.it[+ec.dataset.k], S = p && stExt.get(p), a = +c.dataset.s; if (!S || !S.sel) return;
    const m = ec.querySelector('.std-cmsg'); if (m) m.textContent = '';
    if (c.checked) S.sel.add(a);
    else if (S.sel.size <= 1) { c.checked = true; if (m) m.textContent = 'Deja al menos un versículo marcado.'; return; }
    else S.sel.delete(a);
    const r = c.closest('.std-vr'); r.classList.toggle('std-vi', c.checked); r.classList.toggle('std-vg', !c.checked);
  });
""" + s[b:]

# ---------- versión y novedades ----------
rep("version: 104, fecha: '9 de diciembre de 2026',", "version: 105, fecha: '9 de diciembre de 2026',")
i = s.index("  consejos: [\n    ['Proyectar:'"); j = s.index("  ]\n};", i)
s = s[:i] + """  consejos: [
    ['Contexto de una cita:', ' en «Nuevo estudio» y «Editar el estudio», toca la ⌄ de la cita para ver su texto y, arriba a la derecha, «Contexto»: salen versículos de antes y de después, más claros, cada uno con su casilla. Marca los que quieras y toca «Listo»: la cita los incluye y vuelve a verse solo su texto.'],
    ['Proyectar:', ' la cita ya no lleva la versión («Juan 14:6»); queda más limpia en la pantalla.'],
    ['Ver los pasajes:', ' pasó al menú ⋮ del estudio, y el botón de arriba se quitó.']
""" + s[j:]
open(p, 'w', encoding='utf-8').write(s)
print('OK')
