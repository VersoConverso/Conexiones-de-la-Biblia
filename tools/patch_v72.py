r"""v72: en la hoja del versículo, «Escribir una nota», «Agregar a un estudio» y «Memorizar» en una fila pareja (icono arriba
y texto abajo, como los de arriba; los colores también a todo el ancho). Memorizar: varios versículos seguidos (− y +), la
cita al final para memorizarla también, la voz dice la cita al principio y al final, y «Cambiar el texto» para aprenderlo
de otra versión. Al ver u ocultar todas las conexiones o los textos (con la flecha presionada o desde el menú ⋮), lo que se
estaba viendo se queda en su lugar."""
import os
W = '..'
s = open(f'{W}/index.v71_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

rep("""  version: 71, fecha: '2 de diciembre de 2026',""", """  version: 72, fecha: '2 de diciembre de 2026',""")

# ---------- 1. la hoja: la nota, el estudio y memorizar, parejos a lo ancho ----------
rep("""<div class="mk-acts"><button class="btn mk-nb" type="button" id="rdsNoteBtn">""",
    """<div class="mk-acts" role="group" aria-label="Nota, estudio y memorizar"><button class="rds-i" type="button" id="rdsNoteBtn">""")
rep("""<button class="btn mk-nb" type="button" id="rdsStAdd">""", """<button class="rds-i" type="button" id="rdsStAdd">""")
rep("""<button class="btn mk-nb" type="button" id="rdsMz">""", """<button class="rds-i" type="button" id="rdsMz">""")
rep(""".mk-acts { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }
.mk-acts .mk-nb { margin-top: 0; }""",
    """.mk-acts { display: grid; grid-auto-flow: column; grid-auto-columns: minmax(0, 1fr); gap: 6px; margin-top: 12px; }   /* la nota, el estudio y memorizar: parejos a lo ancho, como los de arriba */""")
rep(""".rds-i { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px; min-width: 0; min-height: 60px; padding: 6px 2px;""",
    """.rds-i { display: flex; flex-direction: column; align-items: center; justify-content: flex-start; gap: 4px; min-width: 0; min-height: 60px; padding: 9px 2px 6px;""")
rep(""".rds-i span { max-width: 100%; text-align: center; overflow-wrap: break-word; }""",
    """.rds-i span { max-width: 100%; margin-block: auto; text-align: center; overflow-wrap: break-word; }   /* los iconos, todos a la misma altura; el nombre, centrado debajo */""")
rep(""".mk-row { display: flex; flex-wrap: wrap; gap: 8px; }""", """.mk-row { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px; }   /* los colores, también a todo el ancho */""")
# la nota: su botón siempre está (así la fila no cambia); dice «Editar la nota» si ya hay una
rep("""  ta.value = n; ta.hidden = !n.trim(); $('rdsNoteBtn').hidden = !!n.trim(); $('rdsNoteSt').textContent = '';
  $('rdsNoteBtn').querySelector('span').textContent = 'Escribir una nota';""",
    """  ta.value = n; ta.hidden = !n.trim(); $('rdsNoteSt').textContent = '';
  mkNoteLabel(n);""")
rep("""function mkNoteEdit() {
  const ta = $('rdsNote'); $('rdsNoteBtn').hidden = true; ta.hidden = false;""",
    """function mkNoteLabel(n) { const b = $('rdsNoteBtn'); b.hidden = false; b.querySelector('span').textContent = n.trim() ? 'Editar la nota' : 'Escribir una nota'; }
function mkNoteEdit() {                                 /* el cuadro de la nota, listo para escribir (el botón se queda: la fila no cambia) */
  const ta = $('rdsNote'); ta.hidden = false;""")
rep("""  mkSet(mkCur, { n });
  $('rdsNoteSt').textContent = n.trim() ? 'Nota guardada ✓' : 'Nota borrada';""",
    """  mkSet(mkCur, { n });
  $('rdsNoteSt').textContent = n.trim() ? 'Nota guardada ✓' : 'Nota borrada';
  mkNoteLabel(n);""")

# ---------- 2. Memorizar ----------
PEN = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 20l4.2-1 10-10-3.2-3.2-10 10z"/><path d="M13.6 6.2l3.2 3.2"/></svg>'
rep("""    <div id="mzOcultar" hidden>""", """    <div class="mz-opts" id="mzOpts" hidden>
      <div class="mz-row mz-lvr" role="group" aria-label="Cuántos versículos">
        <button class="btn mz-pm" type="button" id="mzFewer" aria-label="Un versículo menos" title="Un versículo menos">−</button>
        <span class="mz-lv" id="mzVn" aria-live="polite"></span>
        <button class="btn mz-pm" type="button" id="mzMoreV" aria-label="Agregar el versículo siguiente" title="Agregar el versículo siguiente">+</button>
      </div>
      <label class="mz-chk"><input type="checkbox" id="mzCite"><span>Memorizar también la cita, al final</span></label>
      <div class="mz-row"><button class="btn" type="button" id="mzEdit">""" + PEN + """<span>Cambiar el texto</span></button><button class="linkbtn" type="button" id="mzOrig" hidden></button></div>
    </div>
    <div class="mz-ed" id="mzEd" hidden>
      <label for="mzEdTx">Escribe o pega el texto que quieres memorizar; por ejemplo, el de otra versión.</label>
      <textarea id="mzEdTx" rows="7" spellcheck="false"></textarea>
      <label for="mzEdV">Versión (si quieres)</label>
      <input id="mzEdV" type="text" maxlength="24" autocomplete="off" placeholder="Por ejemplo, RV1960">
      <div class="mz-row"><button class="btn" type="button" id="mzEdNo">Cancelar</button><button class="btn pri" type="button" id="mzEdOk">Guardar</button></div>
    </div>
    <div id="mzOcultar" hidden>""")
rep(""".mz-prog { flex: 1 1 auto; text-align: right; color: var(--ink-2); font-size: 13.5px; font-variant-numeric: tabular-nums; }""",
    """.mz-prog { flex: 1 1 auto; text-align: right; color: var(--ink-2); font-size: 13.5px; font-variant-numeric: tabular-nums; }
/* lo que se memoriza: cuántos versículos, la cita y el texto (otra versión) */
.mz-opts { margin-top: 16px; padding-top: 2px; border-top: 1px solid var(--grid); }
.mz-opts[hidden], .mz-ed[hidden] { display: none; }
.mz-chk { display: flex; align-items: center; gap: 10px; min-height: 44px; margin-top: 6px; font-size: 15px; cursor: pointer; }
.mz-chk input { flex: none; width: 20px; height: 20px; margin: 0; accent-color: var(--ink); }
.mz-opts .mz-row { margin-top: 6px; }
#mzOrig { font-size: 14px; }
#mzOrig[hidden] { display: none; }
.mz-tx .mz-ct { display: block; margin-top: 2px; text-align: right; font: 600 0.8em/1.75 var(--font-body); }   /* la cita, al final */
.mzd.mz-editing :is(#mzSeg, #mzTip, #mzTx, #mzLeer, #mzOcultar, #mzLetras, #mzMem, #mzOpts) { display: none; }
.mz-ed label { display: block; margin: 12px 0 6px; color: var(--ink-2); font-size: 14px; }
.mz-ed textarea { display: block; width: 100%; min-height: 10em; padding: 10px 12px; border: 1px solid var(--axis); border-radius: 10px; background: var(--surface); color: var(--ink); font: 400 calc(18px * var(--fs))/1.6 var(--font-display); resize: vertical; }
.mz-ed input { display: block; width: 100%; height: 44px; padding: 0 12px; border: 1px solid var(--axis); border-radius: 10px; background: var(--surface); color: var(--ink); font: 400 16px/1 var(--font-body); }
.mz-ed :is(textarea, input):focus { outline: 2px solid var(--focus); outline-offset: 1px; }""")
rep("""<input id="mzAddIn" placeholder="Agregar: Salmos 23:1" aria-label="Versículo o pasaje para memorizar (por ejemplo, Salmos 23:1)\"""",
    """<input id="mzAddIn" placeholder="Agregar: Salmos 23:1-3" aria-label="Versículo o pasaje para memorizar (por ejemplo, Salmos 23:1-3)\"""")
# el texto propio se guarda con el versículo (y en la copia)
rep("""const mzDue = (it, t = mzToday()) => it.d <= t;""", """const mzDue = (it, t = mzToday()) => it.d <= t;
const MZ_MAXC = 3000, MZ_CITE = 'conexiones-biblia-memorizar-cita';
const mzVer = (it) => it.c ? (it.cv || 'Texto propio') : VERS[it.k].short;   /* la versión que se memoriza (o la que él escribió) */
function mzCiteGet() { try { return localStorage.getItem(MZ_CITE) === '1'; } catch (_) { return false; } }""")
rep("""  return { v, x, k, t: Math.max(0, Math.floor(+o.t) || 0), b: int(o.b, 0, MZ_IV.length - 1, 0), d: int(o.d, 0, t0 + 400, t0),
    r: int(o.r, -1, t0 + 1, -1), f: int(o.f, -1, t0 + 1, -1), n: int(o.n, 0, 1e6, 0) };""",
    """  const c = typeof o.c === 'string' ? o.c.replace(/\\r\\n?/g, '\\n').trim().slice(0, MZ_MAXC) : '', cv = c && typeof o.cv === 'string' ? o.cv.replace(/\\s+/g, ' ').trim().slice(0, 24) : '';
  return { v, x, k, t: Math.max(0, Math.floor(+o.t) || 0), b: int(o.b, 0, MZ_IV.length - 1, 0), d: int(o.d, 0, t0 + 400, t0),
    r: int(o.r, -1, t0 + 1, -1), f: int(o.f, -1, t0 + 1, -1), n: int(o.n, 0, 1e6, 0), ...(c ? { c, cv } : {}) };   /* c: su propio texto; cv: de qué versión */""")
rep("""    memorizar: mzs.map((it) => ({ ref: mzLabel(it), v: it.v, x: it.x, k: it.k, t: it.t, b: it.b, d: it.d, r: it.r, f: it.f, n: it.n })) };""",
    """    memorizar: mzs.map((it) => ({ ref: mzLabel(it), v: it.v, x: it.x, k: it.k, t: it.t, b: it.b, d: it.d, r: it.r, f: it.f, n: it.n, ...(it.c ? { c: it.c, cv: it.cv || '' } : {}) })) };""")
rep("""    else if (it.r > cur.r || (it.r === cur.r && it.n > cur.n)) { Object.assign(cur, it); nz++; }""",
    """    else if (it.r > cur.r || (it.r === cur.r && it.n > cur.n)) { Object.assign(cur, it); nz++; }
    else if (it.c && !cur.c) { cur.c = it.c; cur.cv = it.cv; nz++; }   /* su propio texto, si aquí no lo tenía */""")
rep("""function mzPreview(it) {                                /* para la lista: el principio del texto */
  if (!VT[it.k]) return '';""", """function mzPreview(it) {                                /* para la lista: el principio del texto */
  if (it.c) return it.c.replace(/\\s+/g, ' ').slice(0, 300);
  if (!VT[it.k]) return '';""")
rep("""  if (mzLoad().includes(it)) { m.textContent = VERS[it.k].short + ' · ' + mzStatus(it); return; }""",
    """  if (mzLoad().includes(it)) { m.textContent = mzVer(it) + ' · ' + mzStatus(it); return; }""")
rep("""  m.textContent = VERS[it.k].short + ' · No está en tus versículos de memoria. '; m.append(b);""",
    """  m.textContent = mzVer(it) + ' · No está en tus versículos de memoria. '; m.append(b);""")
rep("""    const m = el('span', 'stl-m' + (mzDue(it, t) ? ' mzl-hoy' : ''), VERS[it.k].short + ' · ' + mzStatus(it, t));""",
    """    const m = el('span', 'stl-m' + (mzDue(it, t) ? ' mzl-hoy' : ''), mzVer(it) + ' · ' + mzStatus(it, t));""")
# el texto: el de la versión o el suyo; y la cita al final, si se eligió
OLD_BUILD_START = """function mzBuild() {
  const it = mz.it, k = it.k, tx = $('mzTx'), ws = [], plain = [], re = /[\\p{L}\\p{M}\\p{N}]+/gu;"""
i0 = s.index(OLD_BUILD_START); i1 = s.index("""  return ws.length > 0;
}""", i0) + len("""  return ws.length > 0;
}""")
assert s.count(OLD_BUILD_START) == 1
s = s[:i0] + """function mzBuild() {
  const it = mz.it, k = it.k, tx = $('mzTx'), ws = [], plain = [], re = /[\\p{L}\\p{M}\\p{N}]+/gu;
  if (!rd.poem) rdInit();
  tx.textContent = '';
  const put = (host, t, off, sp) => {                   /* las palabras de t (desde off), cada una en su <span> */
    let last = off, m; re.lastIndex = off;
    while ((m = re.exec(t))) {
      const a = m.index, w = m[0], e = el('span', 'mz-w'), wj = sp === 1 || (!!sp && sp.some(([p0, p1]) => a >= p0 && a < p1));
      if (a > last) host.append(t.slice(last, a));
      e.dataset.i = String(ws.length);
      e.append(el('span', 'mz-a', w.slice(0, 1)), el('span', 'mz-b', w.slice(1)));
      host.append(e); ws.push({ e, c: mzFold(w.slice(0, 1)), wj });
      last = a + w.length;
    }
    if (last < t.length) host.append(t.slice(last));
  };
  if (it.c) {                                           /* su propio texto (de otra versión), con sus renglones */
    it.c.split('\\n').forEach((ln, i) => { if (i) tx.append(el('br')); put(tx, ln, 0, null); });
    plain.push(it.c.replace(/\\s+/g, ' '));
  } else {
    const rows = mzRows(k, it.v, it.x), multi = rows.length > 1;
    for (const r of rows) {
      const [t, off] = mzRowText(k, r), sp = WJ[k] && WJ[k].get(r.s);
      if (off >= t.length) continue;
      if (tx.childNodes.length) tx.append(' ');
      if (multi) tx.append(el('sup', 'mz-vn', verseNo(r.s) + (r.e > r.s ? '-' + verseNo(r.e) : '')));
      plain.push(t.slice(off));
      put(tx, t, off, sp);
    }
  }
  const nt = ws.length;
  if (mz.cite && nt) { const ct = el('span', 'mz-ct', '— '); tx.append(ct); put(ct, mzLabel(it), 0, null); }   /* la cita, al final: también se memoriza */
  mz.ws = ws; mz.plain = plain.join(' ');
  mz.perm = mzPerm(ws.length, it.v * 31 + it.x * 7 + (k === 'bes' ? 3 : 0));
  if (!nt) tx.append(el('p', 'mz-msg', 'La ' + VERS[k].short + ' no tiene texto propio para ' + (it.x ? 'este pasaje' : 'este versículo') + '. Puedes escribirlo con «Cambiar el texto».'));
  return nt > 0;
}""" + s[i1:]
rep("""  for (const [id, q] of [['mzLeer', 'leer'], ['mzOcultar', 'ocultar'], ['mzLetras', 'letras'], ['mzMem', 'memoria']]) $(id).hidden = !ok || p !== q;""",
    """  for (const [id, q] of [['mzLeer', 'leer'], ['mzOcultar', 'ocultar'], ['mzLetras', 'letras'], ['mzMem', 'memoria']]) $(id).hidden = !ok || p !== q;
  $('mzOpts').hidden = p !== 'leer';                   /* cuántos versículos, la cita y el texto: al leerlo */""")
# la voz: la cita al principio y al final
rep("""  const parts = [ttsRef(mz.it.v, mz.it.x) + '.', ...ttsChunks(mz.plain)], g = ++mz.gen;""",
    """  const ref = ttsRef(mz.it.v, mz.it.x) + '.', parts = [ref, ...ttsChunks(mz.plain), ref], g = ++mz.gen;   /* la cita, al principio y al final */""")
rep("""  $('mzPrev').disabled = $('mzNext').disabled = true;
  stDlgShow(d); d.scrollTop = 0;
  const go = () => { if (!d.open || mz.it !== it) return; mzBuild(); mzNavSync(); mzStep(o.step || (it.n ? 'memoria' : 'leer')); };""",
    """  $('mzPrev').disabled = $('mzNext').disabled = true;
  mzEdClose(); $('mzOpts').hidden = true; mz.cite = mzCiteGet();
  stDlgShow(d); d.scrollTop = 0;
  const go = () => { if (!d.open || mz.it !== it) return; mzBuild(); mzNavSync(); mzOptsSync(); mzStep(o.step || (it.n ? 'memoria' : 'leer')); };""")
rep("""/* escuchar el pasaje con la voz y la velocidad de «Escuchar» */""", r"""/* ---- lo que se memoriza ----
   Cuántos versículos: − y + quitan o agregan uno al final (en el mismo libro, hasta MZ_MAXV). Si el pasaje está en la lista
   y nunca se ha practicado ni tiene texto propio, cambia ahí mismo; si no, se abre el otro pasaje (con «Agregar»), sin
   tocar el que ya llevaba su avance. «Memorizar también la cita» la pone al final del texto (vale para todos).
   «Cambiar el texto»: el suyo (por ejemplo, de otra versión), que se guarda con el versículo; «Volver al texto de…» lo quita. */
function mzOptsSync() {
  const it = mz.it; if (!it) return;
  const rows = VT[it.k] ? mzRows(it.k, it.v, it.x) : [], nx = mzSide(1);
  $('mzVn').textContent = plural(it.x + 1, 'versículo', 'versículos');
  $('mzFewer').disabled = rows.length < 2;
  $('mzMoreV').disabled = !nx || nx.e - it.v >= MZ_MAXV || chapBook[verseChap[nx.e]] !== chapBook[verseChap[it.v]];
  $('mzCite').checked = mz.cite;
  const o = $('mzOrig'); o.hidden = !it.c; o.textContent = 'Volver al texto de la ' + VERS[it.k].short;
}
function mzExtent(d) {                                  /* un versículo más (d = 1) o uno menos (d = -1), al final */
  const it = mz.it; if (!it || !VT[it.k]) return;
  let x;
  if (d > 0) {
    const nx = mzSide(1);
    if (!nx || nx.e - it.v >= MZ_MAXV || chapBook[verseChap[nx.e]] !== chapBook[verseChap[it.v]]) return;
    x = nx.e - it.v;
  } else {
    const rows = mzRows(it.k, it.v, it.x); if (rows.length < 2) return;
    x = Math.max(0, rows[rows.length - 2].e - it.v);
  }
  mzReshape(it.v, x);
}
function mzReshape(v, x) {
  const it = mz.it, k = it.k, o = { step: 'leer', queue: mz.queue }, had = mzFind(v, x, k);
  if (had) { mzOpen(had, o); return; }                  /* ese pasaje ya está en la lista */
  if (mzLoad().includes(it) && !it.n && !it.c) { it.x = x; mzStore(); mzOpen(it, o); return; }   /* nuevo: cambia ahí mismo */
  mzOpen({ v, x, k, t: 0, b: 0, d: mzToday(), r: -1, f: -1, n: 0 }, o);
}
function mzRebuild() { mzHush(); mzBuild(); mzOptsSync(); mzStep('leer'); }
function mzOrigText(it) {                               /* el texto de la versión, como se memoriza (sin números ni títulos) */
  const out = [];
  if (!VT[it.k]) return '';
  for (const r of mzRows(it.k, it.v, it.x)) { const [t, off] = mzRowText(it.k, r); if (off < t.length) out.push(t.slice(off)); }
  return out.join(' ');
}
function mzEdOpen() {
  const it = mz.it; if (!it) return;
  mzHush();
  $('mzEdTx').value = it.c || mzOrigText(it); $('mzEdV').value = it.c ? it.cv || '' : '';
  $('mzDlg').classList.add('mz-editing'); $('mzEd').hidden = false;
  const ta = $('mzEdTx'); ta.scrollTop = 0;
  try { ta.focus({ preventScroll: true }); ta.setSelectionRange(0, 0); } catch (_) { /* sin foco */ }
}
function mzEdClose() { $('mzDlg').classList.remove('mz-editing'); $('mzEd').hidden = true; }
function mzKeep(it) {                                   /* que esté en la lista (para guardarle su texto); null si ya no caben */
  if (mzLoad().includes(it)) return it;
  const [got] = mzAdd(it.v, it.x, it.k); if (!got) return null;
  mz.it = got; return got;
}
function mzEdSave() {
  const it0 = mz.it; if (!it0) return;
  const t = $('mzEdTx').value.replace(/\r\n?/g, '\n').replace(/[ \t ]+/g, ' ').replace(/ ?\n ?/g, '\n').replace(/\n{3,}/g, '\n\n').trim().slice(0, MZ_MAXC);
  const vn = $('mzEdV').value.replace(/\s+/g, ' ').trim().slice(0, 24);
  const own = !!t && t.replace(/\s+/g, ' ') !== mzOrigText(it0).replace(/\s+/g, ' ');
  if (!own && !it0.c) { mzEdClose(); return; }          /* sin cambios */
  const was = mzLoad().includes(it0), it = mzKeep(it0);
  if (!it) { mzMeta('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.'); return; }
  if (own) { it.c = t; it.cv = vn; } else { delete it.c; delete it.cv; }
  mzStore(); mzEdClose(); mzRebuild();
  mzMeta(!own ? 'Se usa otra vez el texto de la ' + VERS[it.k].short + '.' : was ? 'Se guardó tu texto.' : 'Se guardó tu texto y se agregó a «Mis versículos de memoria».');
}
function mzOrigBack() {
  const it = mz.it; if (!it || !it.c) return;
  delete it.c; delete it.cv; mzStore(); mzRebuild();
  mzMeta('Se usa otra vez el texto de la ' + VERS[it.k].short + '.');
}
/* escuchar el pasaje con la voz y la velocidad de «Escuchar» */""")
rep("""  $('mzPrev').addEventListener('click', () => mzGoSide(-1));
  $('mzNext').addEventListener('click', () => mzGoSide(1));""", """  $('mzPrev').addEventListener('click', () => mzGoSide(-1));
  $('mzNext').addEventListener('click', () => mzGoSide(1));
  $('mzFewer').addEventListener('click', () => mzExtent(-1));
  $('mzMoreV').addEventListener('click', () => mzExtent(1));
  $('mzCite').addEventListener('change', () => {
    mz.cite = $('mzCite').checked;
    try { localStorage.setItem(MZ_CITE, mz.cite ? '1' : '0'); } catch (_) { /* sin memoria */ }
    if (mz.it) mzRebuild();
  });
  $('mzEdit').addEventListener('click', mzEdOpen);
  $('mzOrig').addEventListener('click', mzOrigBack);
  $('mzEdNo').addEventListener('click', () => { mzEdClose(); try { $('mzEdit').focus({ preventScroll: true }); } catch (_) { /* sin foco */ } });
  $('mzEdOk').addEventListener('click', mzEdSave);
  d.addEventListener('cancel', (e) => { if (!$('mzEd').hidden) { e.preventDefault(); mzEdClose(); } });   /* Esc: primero cierra el texto */""")

# ---------- 3. mantener el lugar al cambiar todo de una vez ----------
rep("""/* ---------- mantener presionada una flecha: lo mismo para todos ----------""", r"""/* ---------- mantener el lugar al cambiar todo de una vez ----------
   «Ver todas las conexiones», «Ver solo los versículos», «Ver textos completos» y «Ver textos en 3 líneas» cambian el alto
   de la página arriba y abajo de lo que se está viendo. Antes del cambio se toma un punto (el versículo o la conexión de
   la flecha que se presionó; desde el menú ⋮, lo primero que se ve debajo de la barra) y, ya acomodada la página, se deja
   donde estaba. Si ese versículo se cierra o esa conexión se acorta, su principio queda a la vista. */
function placeRef(from) {                               /* { g: el versículo, li: la conexión (si hay) } */
  if (from) return { g: from.closest('.ls-grp'), li: from.classList.contains('lv-exp') ? from.closest('.lv-row') : null };
  const g = [...$('listBody').querySelectorAll('.ls-grp')].find((x) => x.getBoundingClientRect().bottom > RUNH + 2);
  if (!g) return null;
  const cov = RUNH + lvCover(g);
  const li = g.classList.contains('closed') ? null : [...g.querySelectorAll('.lv-row')].find((r) => r.getBoundingClientRect().bottom > cov + 4) || null;
  return { g, li: li && li.getBoundingClientRect().top < innerHeight ? li : null };
}
function keepPlace(ref, fn) {
  const g = ref && ref.g;
  if (!g || !g.isConnected) { fn(); return; }
  const li = ref.li && ref.li.isConnected && ref.li.offsetParent ? ref.li : null;
  const open0 = !g.classList.contains('closed'), gt0 = g.getBoundingClientRect().top;
  const y0 = open0 ? Math.max(gt0, RUNH) : gt0;          /* donde se ve el versículo (su encabezado fijo, si lo estaba) */
  const lt0 = li ? li.getBoundingClientRect().top : 0, lh0 = li ? li.offsetHeight : 0;
  const de = document.documentElement; de.style.overflowAnchor = 'none';   /* que el navegador no acomode por su cuenta */
  fn();
  const fix = () => {
    if (!g.isConnected) return;
    const open = !g.classList.contains('closed');
    let now, want;
    if (li && open && li.isConnected && li.offsetParent) {   /* la conexión: donde estaba; si se acortó, su principio a la vista */
      now = li.getBoundingClientRect().top;
      want = li.offsetHeight < lh0 - 1 ? Math.max(lt0, RUNH + lvCover(g) + 6) : lt0;
    } else {                                            /* el versículo: si sigue abierto, igual; si se cerró o se abrió, su encabezado donde se veía */
      now = g.getBoundingClientRect().top;
      want = open0 && open ? gt0 : y0;
    }
    if (Math.abs(now - want) > 0.5) window.scrollBy(0, now - want);
  };
  fix();
  requestAnimationFrame(() => requestAnimationFrame(() => { fix(); de.style.overflowAnchor = ''; }));
}
const openAll = () => { setAllGroups(true); remeasure(); };   /* ya medido, para acomodar la página de una vez */
/* ---------- mantener presionada una flecha: lo mismo para todos ----------""")
rep("""    if (closed > 0) out.push(['Ver todas las conexiones', $('lsOpen').querySelector('svg').outerHTML, () => setAllGroups(true)]);
    if (closed < gs.length) out.push(['Ver solo los versículos', $('lsClose').querySelector('svg').outerHTML, () => setAllGroups(false)]);""",
    """    if (closed > 0) out.push(['Ver todas las conexiones', $('lsOpen').querySelector('svg').outerHTML, () => keepPlace(placeRef(b), openAll)]);
    if (closed < gs.length) out.push(['Ver solo los versículos', $('lsClose').querySelector('svg').outerHTML, () => keepPlace(placeRef(b), () => setAllGroups(false))]);""")
rep("""    if (open < rows.length) out.push(['Ver textos completos', ic('on'), () => setFull(true)]);
    if (open > 0) out.push(['Ver textos en 3 líneas', ic('off'), () => setFull(false)]);""",
    """    if (open < rows.length) out.push(['Ver textos completos', ic('on'), () => keepPlace(placeRef(b), () => setFull(true))]);
    if (open > 0) out.push(['Ver textos en 3 líneas', ic('off'), () => keepPlace(placeRef(b), () => setFull(false))]);""")
rep("""  $('lsOpen').addEventListener('click', () => setAllGroups(true));
  $('lsClose').addEventListener('click', () => setAllGroups(false));""",
    """  $('lsOpen').addEventListener('click', () => keepPlace(placeRef(null), openAll));   /* lo que se ve se queda en su lugar */
  $('lsClose').addEventListener('click', () => keepPlace(placeRef(null), () => setAllGroups(false)));""")
rep("""  $('lsFull').addEventListener('click', () => setFull(!ls.full));""",
    """  $('lsFull').addEventListener('click', () => keepPlace(placeRef(null), () => setFull(!ls.full)));""")

# ---------- novedades ----------
rep("""    ['Nuevo: busca desde la barra de arriba.', ' Toca la lupa junto a la cita y el buscador aparece ahí mismo, sin perder tu lugar: otro pasaje, el modo, la versión o los filtros.'],
    ['Mantén presionada una flecha.', ' La de un versículo ofrece «Ver todas las conexiones» o «Ver solo los versículos»; la de una conexión, «Ver textos completos» o «Ver textos en 3 líneas».'],
    ['Proyectar:', ' la cita va debajo del versículo, en proporción a su letra.']""",
    """    ['Memorizar, con más opciones:', ' varios versículos seguidos (con − y +), la cita al final para memorizarla también, y «Cambiar el texto» para aprenderlo de otra versión. Al escucharlo, la cita se dice al principio y al final.'],
    ['La hoja del versículo:', ' «Escribir una nota», «Agregar a un estudio» y «Memorizar», en una fila pareja.'],
    ['Ver todas o solo los versículos:', ' al mostrar u ocultar todas las conexiones o los textos, lo que estabas viendo se queda en su lugar.']""")

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
