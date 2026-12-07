r"""v70: en Estudio, cada versículo con su número (la cita completa, al empezar cada pasaje o capítulo y en la barra de
arriba); la barra de arriba cambia al siguiente en cuanto el texto del versículo queda debajo de ella; en el menú ⋮,
«Mostrar conexiones» y «Ocultar conexiones», y un orden nuevo (Este pasaje, Lo tuyo, Vista, el texto y «Reportar un
error»); en Memorizar, ‹ y › para el versículo anterior y el siguiente (sin agregarlos a la lista hasta tocar
«Agregar»); la flecha para ir arriba, a media pantalla."""
import os
W = '..'
s = open(f'{W}/index.v69_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

rep("""  version: 69, fecha: '2 de diciembre de 2026',""", """  version: 70, fecha: '2 de diciembre de 2026',""")

# ---------- 1. Estudio: el número del versículo (la cita completa al empezar cada pasaje o capítulo) ----------
rep("""function txtGroup(v, arr) {""", """function txtGroup(v, arr, full = true) {           /* full: con la cita completa (si no, solo el número; la cita queda para los lectores de pantalla) */""")
rep("""  hl.append(el('span', 'lv-hr', refText(v, 0)), ob);""", """  const hr = el('span', 'lv-hr' + (full ? '' : ' vn'));
  if (full) hr.textContent = refText(v, 0);
  else { const r = refText(v, 0), n = String(verseNo(v)); hr.append(el('span', 'sr', r.slice(0, r.length - n.length)), n); hr.title = r; }
  hl.append(hr, ob);""")
rep("""    for (const b of pas.blocks) for (let v = b.v0; v <= b.v1; v++) frag.append(txtGroup(v, groups.get(v) || []));""",
    """    for (const b of pas.blocks) for (let v = b.v0; v <= b.v1; v++) frag.append(txtGroup(v, groups.get(v) || [], v === b.v0 || verseChap[v] !== verseChap[v - 1]));   /* la cita completa al empezar cada pasaje o capítulo */""")
rep(""".lv-hr { display: inline-flex; align-items: center; min-height: 26px; font: 600 calc(13px * var(--fsr)) /1.3 var(--font-body); color: var(--ink-2); }""",
    """.lv-hr { display: inline-flex; align-items: center; min-height: 26px; font: 600 calc(13px * var(--fsr)) /1.3 var(--font-body); color: var(--ink-2); }
.lv-hr.vn { min-width: 1.2em; font: 700 calc(18px * var(--fsr)) /1.2 var(--font-display); color: var(--ink); font-variant-numeric: lining-nums; }   /* el número del versículo, como en una Biblia */""")

# ---------- 2. la barra de arriba: el versículo cuyo texto (o sus conexiones abiertas) todavía se ve debajo de ella ----------
rep("""function rdRunCur() {""", """/* en Estudio, dónde termina lo que se ve de un versículo: su texto (o lo que tiene abierto debajo: sus palabras originales,
   su nota, sus estudios o sus conexiones), sin el margen de abajo. Así la barra cambia en cuanto el texto queda debajo de ella */
function lsEnd(g) {
  if (!g.classList.contains('ls-grp')) return g.getBoundingClientRect().bottom;
  let end = -1e9;
  for (const c of g.children) {
    if (c.classList.contains('lv-pin') || !c.offsetHeight) continue;
    let e = c;
    if (c.classList.contains('lv-head')) e = c.querySelector(':scope > .lv-vt2') || c.querySelector(':scope > .lv-vt') || c;
    else if (c.classList.contains('ls-box')) e = c.lastElementChild || c;
    end = Math.max(end, e.getBoundingClientRect().bottom);
  }
  return end > -1e9 ? end : g.getBoundingClientRect().bottom;
}
function rdRunCur() {""")
rep("""    const bottom = rd.on ? (lr ? lr.top + lr.height / 2 : -1e9) : e.getBoundingClientRect().bottom - 2;   /* en Lectura, la mitad de su último renglón */""",
    """    const bottom = rd.on ? (lr ? lr.top + lr.height / 2 : -1e9) : lsEnd(e) - 4;   /* en Lectura, la mitad de su último renglón; en Estudio, el final de su texto */""")

# ---------- 3. el menú ⋮: «Mostrar/Ocultar conexiones» y el orden nuevo ----------
rep("""<span>Contraer todo</span></button>""", """<span>Ocultar conexiones</span></button>""")
rep("""<span>Expandir todo</span></button>""", """<span>Mostrar conexiones</span></button>""")
old_mine_start = s.index('                  <div class="mn-lab" id="mnMine" role="presentation">Lo tuyo</div>')
old_mine_end = s.index('                  <button type="button" role="menuitem" id="lsRep" data-rep>')
mine = s[old_mine_start:old_mine_end]
assert mine.count('role="menuitem"') == 3 and 'lsMzList' in mine, mine[:200]
s = s[:old_mine_start] + s[old_mine_end:]
rep("""                  <div class="mn-lab" id="mnView" role="presentation">Vista</div>""", mine + """                  <div class="mn-lab" id="mnView" role="presentation">Vista</div>""")
rep("""  lm.append(sp2, lab2('Tamaño de letra'), row, lab2('Versión'));""", """  lm.append(sp2, lab2('Tamaño de letra'), row, lab2('Versión'));   /* el texto, después de «Este pasaje», «Lo tuyo» y «Vista» */""")

# ---------- 4. la flecha para ir arriba, a media pantalla ----------
rep(""".totop { position: fixed; right: calc(16px + env(safe-area-inset-right, 0px)); bottom: calc(18px + env(safe-area-inset-bottom, 0px)); z-index: 65;""",
    """.totop { position: fixed; right: calc(16px + env(safe-area-inset-right, 0px)); top: 50%; z-index: 65;""")
rep("""cursor: pointer; opacity: 0; visibility: hidden; transform: translateY(10px); transition: opacity 0.18s, transform 0.18s, visibility 0s linear 0.18s; }
.totop.on { opacity: 1; visibility: visible; transform: none; transition: opacity 0.18s, transform 0.18s; }""",
    """cursor: pointer; opacity: 0; visibility: hidden; transform: translateY(calc(-50% + 10px)); transition: opacity 0.18s, transform 0.18s, visibility 0s linear 0.18s; }
.totop.on { opacity: 1; visibility: visible; transform: translateY(-50%); transition: opacity 0.18s, transform 0.18s; }   /* a media pantalla, a la derecha */""")
rep("""body.tts-on .totop { bottom: calc(84px + env(safe-area-inset-bottom, 0px)); }\n""", "")

# ---------- 5. Memorizar: ‹ y › (el versículo anterior y el siguiente) ----------
NAV = ('<div class="mz-nav" role="group" aria-label="Otro versículo">'
       '<button class="src-x" type="button" id="mzPrev" aria-label="Versículo anterior" title="Versículo anterior"><svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M14.5 6l-6 6 6 6"/></svg></button>'
       '<button class="src-x" type="button" id="mzNext" aria-label="Versículo siguiente" title="Versículo siguiente"><svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9.5 6l6 6-6 6"/></svg></button></div>')
rep("""    <h2 id="mzTitle">Memorizar</h2>
    <button class="src-x" type="button" id="mzX" aria-label="Cerrar">""", """    <h2 id="mzTitle">Memorizar</h2>
    """ + NAV + """
    <button class="src-x" type="button" id="mzX" aria-label="Cerrar">""")
rep("""        <div class="mz-row"><button class="btn" type="button" id="mzAgain">Otra vez</button><button class="btn pri" type="button" id="mzOk">Listo</button></div>""",
    """        <div class="mz-row"><button class="btn" type="button" id="mzAgain">Otra vez</button><button class="btn pri" type="button" id="mzAddR" hidden>Agregar a mis versículos</button><button class="btn pri" type="button" id="mzOk">Listo</button></div>""")
rep(""".mz-meta { margin: 0 0 10px; color: var(--ink-2); font-size: 13px; }""",
    """.mz-meta { margin: 0 0 10px; color: var(--ink-2); font-size: 13px; }
.mz-meta .linkbtn { font-size: 13px; font-weight: 600; }
.mzd .src-head h2 { margin-right: auto; overflow-wrap: anywhere; }
.mz-nav { flex: none; display: flex; gap: 6px; }
.mz-nav .src-x:disabled { opacity: 0.35; cursor: default; }""")
rep("""function mzFinish() {                                   /* terminó: el resultado y el repaso siguiente */
  mz.done = true;
  const it = mzFind(mz.it.v, mz.it.x, mz.it.k) || mz.it, n = mz.ws.length, bad = mz.err + mz.hint, ok = bad <= Math.floor(n / 20), t = mzToday();
  mz.it = it;
  let note;
  if (it.r === t) note = 'Ya lo repasaste hoy. Próximo repaso: ' + mzWhen(it.d) + '.';
  else if (ok) {
    it.b = Math.min(MZ_IV.length - 1, it.b + 1); it.d = t + MZ_IV[it.b]; it.r = t; it.n++;
    note = (it.b >= MZ_SABE ? '¡Ya lo sabes de memoria! ' : '') + 'Próximo repaso: ' + mzWhen(it.d) + '.';
  } else {
    if (it.f !== t) { it.b = Math.max(0, it.b - 2); it.f = t; }
    it.d = t;
    note = 'Practícalo otra vez: sigue en tus repasos de hoy.';
  }
  if (mzLoad().includes(it)) mzStore();
  const of = ' en ' + plural(n, 'palabra', 'palabras') + '.';
  $('mzRt').textContent = !bad ? '¡Perfecto! Lo dijiste completo.' : ok ? '¡Muy bien! ' + mzBad() + of : 'Sigue practicando: ' + mzBad() + of;
  $('mzRn').textContent = note;
  const nx = mz.queue[0];
  $('mzOk').textContent = nx ? 'Siguiente: ' + mzLabel(nx) : 'Listo';
  $('mzIn').blur(); $('mzType').hidden = true; $('mzRes').hidden = false;
  mzMeta();
  requestAnimationFrame(() => { try { $('mzRes').scrollIntoView({ block: 'nearest' }); } catch (_) { /* sin desplazar */ } });
}
function mzMeta() { const it = mz.it; if (it) $('mzMeta').textContent = VERS[it.k].short + ' · ' + mzStatus(it); }""",
    """/* el repaso siguiente, según cómo le fue (ok); devuelve el aviso */
function mzApply(it, ok) {
  const t = mzToday();
  if (it.r === t) return 'Ya lo repasaste hoy. Próximo repaso: ' + mzWhen(it.d) + '.';
  if (ok) {
    it.b = Math.min(MZ_IV.length - 1, it.b + 1); it.d = t + MZ_IV[it.b]; it.r = t; it.n++; mzStore();
    return (it.b >= MZ_SABE ? '¡Ya lo sabes de memoria! ' : '') + 'Próximo repaso: ' + mzWhen(it.d) + '.';
  }
  if (it.f !== t) { it.b = Math.max(0, it.b - 2); it.f = t; }
  it.d = t; mzStore();
  return 'Practícalo otra vez: sigue en tus repasos de hoy.';
}
function mzFinish() {                                   /* terminó: el resultado y el repaso siguiente */
  mz.done = true;
  const it = mzFind(mz.it.v, mz.it.x, mz.it.k) || mz.it, n = mz.ws.length, bad = mz.err + mz.hint, ok = bad <= Math.floor(n / 20), mine = mzLoad().includes(it);
  mz.it = it; mz.last = ok;
  const of = ' en ' + plural(n, 'palabra', 'palabras') + '.';
  $('mzRt').textContent = !bad ? '¡Perfecto! Lo dijiste completo.' : ok ? '¡Muy bien! ' + mzBad() + of : 'Sigue practicando: ' + mzBad() + of;
  $('mzRn').textContent = mine ? mzApply(it, ok) : 'No está en tus versículos de memoria: agrégalo para repasarlo en los días que siguen.';
  $('mzAddR').hidden = mine;
  const nx = mz.queue[0];
  $('mzOk').textContent = nx ? 'Siguiente: ' + mzLabel(nx) : 'Listo';
  $('mzIn').blur(); $('mzType').hidden = true; $('mzRes').hidden = false;
  mzMeta();
  requestAnimationFrame(() => { try { $('mzRes').scrollIntoView({ block: 'nearest' }); } catch (_) { /* sin desplazar */ } });
}
/* arriba: la versión y el repaso; si no está en la lista (se llegó con ‹ ›), «Agregar» */
function mzMeta(msg) {
  const it = mz.it, m = $('mzMeta'); if (!it) return;
  if (msg) { m.textContent = msg; return; }
  if (mzLoad().includes(it)) { m.textContent = VERS[it.k].short + ' · ' + mzStatus(it); return; }
  const b = el('button', 'linkbtn', 'Agregar'); b.type = 'button'; b.addEventListener('click', mzAddCur);
  m.textContent = VERS[it.k].short + ' · No está en tus versículos de memoria. '; m.append(b);
}
function mzAddCur() {                                   /* agregar el que se está practicando (y, si ya lo dijo de memoria, contarlo) */
  const it = mz.it; if (!it || mzLoad().includes(it)) return;
  const [got] = mzAdd(it.v, it.x, it.k);
  if (!got) { mzMeta('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.'); return; }
  mz.it = got;
  if (mz.done && mz.p === 'memoria' && mz.last != null) { $('mzRn').textContent = mzApply(got, mz.last); $('mzAddR').hidden = true; }
  mzMeta('Se agregó a «Mis versículos de memoria».');
}
/* el versículo de al lado (d = 1, el siguiente; d = -1, el anterior), en la misma versión: su fila (la RV1909 a veces
   junta dos versículos en una), o null si no hay */
function mzSide(d) {
  const it = mz.it; if (!it || !VT[it.k]) return null;
  const rows = mzRows(it.k, it.v, it.x);
  const v = d > 0 ? (rows.length ? rows[rows.length - 1].e : it.v + it.x) + 1 : (rows.length ? rows[0].s : it.v) - 1;
  if (v < 0 || v >= TOTAL) return null;
  return mzRows(it.k, v, 0)[0] || { s: v, e: v };
}
function mzNavSync() { $('mzPrev').disabled = !mzSide(-1); $('mzNext').disabled = !mzSide(1); }
function mzGoSide(d) {                                  /* abre el de al lado en el mismo paso; si no está en la lista, no se agrega solo */
  const r = mzSide(d); if (!r) return;
  const k = mz.it.k, x = r.e - r.s, it = mzFind(r.s, x, k) || { v: r.s, x, k, t: 0, b: 0, d: mzToday(), r: -1, f: -1, n: 0 };
  mzOpen(it, { step: mz.p });
}""")
rep("""  mz.it = it; mz.queue = o.queue || []; mz.lv = 1; mz.ws = [];""", """  mz.it = it; mz.queue = o.queue || []; mz.lv = 1; mz.ws = []; mz.last = null; mz.done = false;""")
rep("""  mzMeta(); if (o.msg) $('mzMeta').textContent = o.msg;
  stDlgShow(d); d.scrollTop = 0;
  const go = () => { if (!d.open || mz.it !== it) return; mzBuild(); mzStep(o.step || (it.n ? 'memoria' : 'leer')); };""",
    """  mzMeta(o.msg);
  $('mzPrev').disabled = $('mzNext').disabled = true;
  stDlgShow(d); d.scrollTop = 0;
  const go = () => { if (!d.open || mz.it !== it) return; mzBuild(); mzNavSync(); mzStep(o.step || (it.n ? 'memoria' : 'leer')); };""")
rep("""  $('mzAgain').addEventListener('click', () => { if (mz.ws.length) mzStep('memoria'); });""",
    """  $('mzAgain').addEventListener('click', () => { if (mz.ws.length) mzStep('memoria'); });
  $('mzAddR').addEventListener('click', mzAddCur);
  $('mzPrev').addEventListener('click', () => mzGoSide(-1));
  $('mzNext').addEventListener('click', () => mzGoSide(1));""")
rep("""const mz = { it: null, queue: [], p: 'leer', ws: [], perm: [], lv: 1, pos: 0, err: 0, hint: 0, done: false, val: '', gen: 0, talk: false, plain: '', undo: null };""",
    """const mz = { it: null, queue: [], p: 'leer', ws: [], perm: [], lv: 1, pos: 0, err: 0, hint: 0, done: false, last: null, val: '', gen: 0, talk: false, plain: '', undo: null };""")
rep("""function mzSay(msg) { if ($('mzDlg').open) $('mzMeta').textContent = msg;""", """function mzSay(msg) { if ($('mzDlg').open) mzMeta(msg);""")

# ---------- novedades ----------
rep("""    ['Nuevo: memorizar.', ' Toca un versículo y elige «Memorizar»: léelo, oculta palabras, mira solo las iniciales y dilo de memoria escribiendo la primera letra de cada palabra. «Mis versículos de memoria» te dice cuáles repasar cada día.'],
    ['Proyectar.', ' En la hoja de un versículo, en el menú ⋮ o en un estudio: un versículo a la vez, en pantalla completa y con la letra tan grande como quepa.'],
    ['Palabras de Dios en rojo.', ' Lo que dicen Dios, el Ángel de Jehová y Jesús va en rojo, en las dos versiones. Si lo prefieres sin color, apágalo en «Aa».']""",
    """    ['Nuevo: en Estudio, el número de cada versículo.', ' La cita completa va en la barra de arriba (que ahora cambia en cuanto el texto del versículo queda debajo de ella) y al empezar cada pasaje.'],
    ['Memorizar:', ' toca un versículo y elige «Memorizar»; con ‹ y › pasas al anterior o al siguiente sin cerrar la ventana. «Mis versículos de memoria» te dice cuáles repasar cada día.'],
    ['Menú ⋮ más ordenado:', ' primero lo del pasaje, luego lo tuyo, la vista y el texto. «Mostrar conexiones» y «Ocultar conexiones» reemplazan a «Expandir todo» y «Contraer todo».']""")

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
