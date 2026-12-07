r"""v85: (1) en los botones de compartir, una pulsación larga copia solo el enlace, sin texto; (2) el engrane dice «Tus ajustes»;
(3) un grupo nuevo de Memorizar se crea en su propia hoja, con un cuadro para la cita y otro para la nota de cada pasaje;
(4) al leer, se esconde solo la barra de abajo: la de arriba se queda; (5) una pulsación larga en Biblia (abajo) cambia
entre Estudio y Lectura.
Uso: python3 patch_v85.py BASE.html SALIDA.html   (BASE: la v84 publicada)"""
import re, sys, datetime
base, out = sys.argv[1], sys.argv[2]
s = open(base, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:200])
    s = s.replace(old, new)
def cut(start, end, new):
    """cambia lo que va desde start (incluido) hasta end (sin incluir)"""
    global s
    assert s.count(start) == 1, start[:80]
    i = s.index(start); j = s.index(end, i)
    s = s[:i] + new + s[j:]

# ---- (4) al leer: solo se esconde la barra de abajo ----
rep("body.bars-hid .rd-run { transform: translateY(calc(-100% - 24px)); }\n", "")

# ---- (2) el engrane dice «Tus ajustes» (la columna, un poco más ancha) ----
rep('<span class="tab-sp" aria-hidden="true">&nbsp;</span></button></nav>', '<span>Tus ajustes</span></button></nav>')
rep("grid-template-columns: repeat(4, minmax(0, 1fr)) 50px; gap: 4px;", "grid-template-columns: repeat(4, minmax(0, 1fr)) 72px; gap: 4px;")
rep("@media (max-width: 374px) { .tabbar { grid-template-columns: repeat(4, minmax(0, 1fr)) 42px;",
    "@media (max-width: 374px) { .tabbar { grid-template-columns: repeat(4, minmax(0, 1fr)) 64px;")
rep(".cfgd .src-body { padding-top: 2px; }", """.cfgd .src-body { padding-top: 2px; }
/* ---------- el grupo nuevo de Memorizar: su propia hoja, con un cuadro para la cita y otro para la nota de cada pasaje ---------- */
.mzgd-rows { display: grid; gap: 8px; margin: 10px 0; }
.mzgd-row { display: grid; grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr) 36px; gap: 6px; align-items: center; }
.mzgd-row input { min-width: 0; }
.mzgd-del { width: 36px; height: 36px; border: 0; border-radius: var(--radius); background: none; color: var(--ink-2); font: 500 20px/1 var(--font-body); cursor: pointer; }""")

# ---- (3) el grupo nuevo: su hoja (en lugar del formulario que se abría dentro de la lista) ----
cut('    <form class="mzg-new" id="mzGNew"', '    <p class="std-msg" id="mzMsg"', '')
rep('aria-controls="mzGNew"', 'aria-controls="mzGDlg"')
rep('<dialog class="src mzd" id="mzDlg" aria-labelledby="mzTitle">', """<dialog class="src mzl mzgd" id="mzGDlg" aria-labelledby="mzGDTitle">
  <div class="src-head">
    <h2 id="mzGDTitle">Nuevo grupo</h2>
    <button class="src-x" type="button" id="mzGDX" aria-label="Cerrar"><svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg></button>
  </div>
  <form class="src-body" id="mzGDF" autocomplete="off">
    <label for="mzGDName">Nombre del grupo</label>
    <input id="mzGDName" type="text" maxlength="60" placeholder="Por ejemplo, Escuela Sabática, 13 de diciembre" enterkeyhint="next">
    <div class="mzgd-rows" id="mzGDRows"></div>
    <button class="btn" type="button" id="mzGDAdd">Agregar otro pasaje</button>
    <p class="mzg-hint">La cita es el pasaje (por ejemplo, Juan 3:16) y la nota dice de quién o de qué es (por ejemplo, Jóvenes). Puedes poner varios pasajes.</p>
    <p class="std-msg" id="mzGDMsg" role="status"></p>
    <div class="mzg-btns"><button class="btn" type="button" id="mzGDNo">Cancelar</button><button class="btn pri" type="submit">Crear el grupo</button></div>
  </form>
</dialog>
<dialog class="src mzd" id="mzDlg" aria-labelledby="mzTitle">""")
rep("  $('mzGNew').hidden = true; $('mzGNewB').setAttribute('aria-expanded', 'false');\n", "")
cut("  const gf = $('mzGNew'), gb = $('mzGNewB');", "  const gIn = $('mzG'), nIn = $('mzNt');", """  const gd = $('mzGDlg'), gb = $('mzGNewB'), gdRows = $('mzGDRows');
  const gdRow = (c, n) => {
    const r = document.createElement('div'); r.className = 'mzgd-row';
    const ci = document.createElement('input'); ci.type = 'text'; ci.className = 'mzgd-c'; ci.placeholder = 'Cita, por ejemplo Juan 3:16';
    ci.setAttribute('aria-label', 'Cita del pasaje'); ci.spellcheck = false; ci.value = c;
    const ni = document.createElement('input'); ni.type = 'text'; ni.className = 'mzgd-n'; ni.maxLength = 80; ni.placeholder = 'Nota, por ejemplo Jóvenes';
    ni.setAttribute('aria-label', 'Nota del pasaje'); ni.value = n;
    const del = document.createElement('button'); del.type = 'button'; del.className = 'mzgd-del'; del.textContent = '×';
    del.setAttribute('aria-label', 'Quitar este pasaje'); del.title = 'Quitar este pasaje';
    r.append(ci, ni, del); return r;
  };
  const gdOpen = () => {
    $('mzGDName').value = ''; gdRows.replaceChildren(gdRow('', ''));
    $('mzGDMsg').textContent = ''; $('mzGDMsg').classList.remove('err');
    gb.setAttribute('aria-expanded', 'true'); stDlgShow(gd);
    try { $('mzGDName').focus(); } catch (_) { /* sin foco */ }
  };
  const gdClose = () => { stDlgHide(gd); gb.setAttribute('aria-expanded', 'false'); gb.focus(); };
  gb.addEventListener('click', gdOpen);
  $('mzGDX').addEventListener('click', gdClose);
  $('mzGDNo').addEventListener('click', gdClose);
  gd.addEventListener('cancel', (e) => { e.preventDefault(); gdClose(); });   /* Escape: como la ×, sin perder lo escrito en la lista */
  $('mzGDAdd').addEventListener('click', () => { const r = gdRow('', ''); gdRows.append(r); r.querySelector('.mzgd-c').focus(); });
  $('mzGDName').addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); gdRows.querySelector('.mzgd-c').focus(); } });   /* Intro: a la primera cita */
  gdRows.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && e.target.classList.contains('mzgd-c')) { e.preventDefault(); e.target.closest('.mzgd-row').querySelector('.mzgd-n').focus(); }
    else if (e.key === 'Enter' && e.target.classList.contains('mzgd-n')) { e.preventDefault(); const nx = e.target.closest('.mzgd-row').nextElementSibling; if (nx) nx.querySelector('.mzgd-c').focus(); else $('mzGDAdd').click(); }
  });
  gdRows.addEventListener('click', (e) => {
    const x = e.target.closest && e.target.closest('.mzgd-del'); if (!x) return;
    const row = x.closest('.mzgd-row');
    if (gdRows.querySelectorAll('.mzgd-row').length > 1) row.remove();
    else { row.querySelector('.mzgd-c').value = ''; row.querySelector('.mzgd-n').value = ''; row.querySelector('.mzgd-c').focus(); }
  });
  $('mzGDF').addEventListener('submit', (e) => {
    e.preventDefault();
    const msg = $('mzGDMsg'), fail = (t, f) => { msg.textContent = t; msg.classList.add('err'); if (f) f.focus(); };
    const name = mzTxt($('mzGDName').value, MZ_GMAX);
    const parts = [...gdRows.querySelectorAll('.mzgd-row')].map((r) => [r.querySelector('.mzgd-c').value.trim(), r.querySelector('.mzgd-n').value.trim()]).filter((p) => p[0]);
    if (!name) return fail('Escribe el nombre del grupo.', $('mzGDName'));
    if (!parts.length) return fail('Escribe al menos un pasaje para el grupo.', gdRows.querySelector('.mzgd-c'));
    mz.undo = null;
    const r = mzAddText(parts.map(([c, n]) => (n ? c + ' = ' + n : c)).join('; '), name);
    if (!r.n) return fail(r.msg, gdRows.querySelector('.mzgd-c'));
    msg.classList.remove('err'); stDlgHide(gd); gb.setAttribute('aria-expanded', 'false');
    mzShutSet(name, false); mz.gUi = null;
    mzListRender(); mzListMsg(r.msg); mzLoadMiss();
    mzGFocus(name, '.mzg-t');
  });
""")

# ---- (1) y (5): pulsación larga ----
rep("      sh.addEventListener('click', () => stShare(x, $('stLSt')));",
    "      sh.addEventListener('click', () => stShare(x, $('stLSt')));\n      sh.hold = holdLink(() => stLinkOf(x));")
rep("  sh.addEventListener('click', () => mzShare(it));",
    "  sh.addEventListener('click', () => mzShare(it));\n  sh.hold = holdLink(() => mzLinkOf(it));")
rep("function wireTabs() {\n  const bar = $('tabbar'), root = document.documentElement;",
    """/* ---------- pulsación larga: en un botón de compartir, copia solo el enlace (sin texto); en Biblia, cambia Estudio y Lectura ----------
   Se detecta en el documento (también sirve para los botones que se hacen después), y el toque que la produjo no abre nada. */
const HOLD_MS = 550;
let holdT = 0, holdHit = null, holdDone = false, holdAt = null;
const holdLink = (fn) => async () => { const u = await fn(); const ok = await copyText(u); toast(ok ? 'Enlace copiado: pégalo donde quieras.' : 'No se pudo copiar el enlace.'); };
async function stLinkOf(x) {                          /* el enlace de un estudio (corto, si hay sesión) */
  if (!x || !x.it || !x.it.length) return SITE;
  const id = await linkShort('e', stHash(x).slice(9), 1500);
  return id ? SITE + '#e=' + id : SITE + stHash(x);
}
async function mzLinkOf(it) {                         /* el enlace de un versículo de memoria (corto, si hay sesión) */
  if (!it) return SITE;
  const h = mzHash(it), id = await linkShort('m', h.slice(11), 1500);
  return id ? SITE + '#m=' + id : SITE + h;
}
function holdInit() {
  const hit = (t) => {
    const tab = t.closest && t.closest('.tab[data-tab="biblia"]');
    if (tab) return { fn: () => { const to = rd.on ? 'Estudio' : 'Lectura'; const b = document.querySelector('#modeSeg button[data-mode="' + (rd.on ? 'estudio' : 'lectura') + '"]'); if (b) b.click(); toast('Ahora en ' + to + '.'); } };
    const b = t.closest && t.closest('button');
    return b && b.hold ? { fn: b.hold } : null;
  };
  const setHold = (id, fn) => { const e = document.getElementById(id); if (e) e.hold = holdLink(fn); };
  setHold('lsShare', () => SITE + curHash() + (pas.word || pas.search != null ? '' : modeSfx()));
  setHold('rdsShare', () => (rdsCur ? SITE + hashFor(rdsCur.v, rdsCur.e - rdsCur.v) + modeSfx() : SITE));
  setHold('stShare', () => stLinkOf(stCur));
  setHold('mzShare', () => mzLinkOf(mz.it));
  const stop = () => { clearTimeout(holdT); holdT = 0; };
  document.addEventListener('pointerdown', (e) => {
    if (e.button > 0) return;
    stop(); holdDone = false; holdHit = hit(e.target); holdAt = [e.clientX, e.clientY];
    if (!holdHit) return;
    holdT = setTimeout(() => { holdT = 0; try { navigator.vibrate && navigator.vibrate(18); } catch (_) { /* sin vibración */ } try { holdHit.fn(); } finally { holdDone = true; } }, HOLD_MS);   /* (el clic que hace la acción, antes de marcar el toque como largo) */
  }, true);
  document.addEventListener('pointermove', (e) => {       /* si se mueve (o la página se desplaza), no es una pulsación */
    if (holdT && holdAt && Math.hypot(e.clientX - holdAt[0], e.clientY - holdAt[1]) > 10) stop();
  }, true);
  document.addEventListener('pointerup', stop, true);
  document.addEventListener('pointercancel', stop, true);
  document.addEventListener('click', (e) => { if (holdDone) { holdDone = false; e.preventDefault(); e.stopPropagation(); } }, true);
  document.addEventListener('contextmenu', (e) => { if (holdHit || holdDone) e.preventDefault(); }, true);   /* (el menú del toque largo, fuera) */
}
function wireTabs() {
  holdInit();
  const bar = $('tabbar'), root = document.documentElement;""")

# ---- la versión y sus consejos ----
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
t = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-7)))   # la hora de Navojoa
FECHA = '%d de %s de %d' % (t.day, MESES[t.month - 1], t.year)
s, n = re.subn(r"  version: 84, fecha: '[^']*',", "  version: 85, fecha: '%s'," % FECHA, s)
assert n == 1
m = re.search(r"  consejos: \[\n.*?\n  \]\n\};", s, re.S)
assert m
s = s[:m.start()] + """  consejos: [
    ['Compartir:', ' una pulsación larga en un botón de compartir copia solo el enlace, sin texto.'],
    ['Biblia:', ' una pulsación larga en su botón (abajo) cambia entre Estudio y Lectura.'],
    ['Grupos:', ' al crear uno en Memorizar, escribe cada cita y su nota en cuadros separados.']
  ]
};""" + s[m.end():]

open(out, 'w', encoding='utf-8').write(s)
print('ok', len(s))
