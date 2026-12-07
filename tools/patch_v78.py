r"""v78: Proyectar ya no pide la pantalla completa del navegador (que siempre muestra su aviso): ocupa la ventana; en la
computadora queda el botón para quien la quiera. Memorizar siempre empieza en «Leer», y en «De memoria» los controles no se
esconden solos mientras se escribe. Griego, Hebreo y Arameo (y los estudios y la nota del versículo): al abrirlos, la página
va a ellos. En un estudio, Compartir, Proyectar, Copiar el texto y Editar pasan a ⋮. Los mismos íconos para lo mismo en
toda la app (Memorizar: una cabeza con un resplandor; Mis estudios: una carpeta; la nota: una hoja con renglones)."""
import os, re, sys
W = '..'
s = open(f'{W}/index.v77_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:180])
    s = s.replace(old, new)

rep("""  version: 77, fecha: '4 de diciembre de 2026',""", """  version: 78, fecha: '4 de diciembre de 2026',""")

# ======================= los íconos: uno para cada cosa, en toda la app =======================
ICONS = {
 'leer': '<path d="M4 5.5C6.5 4.5 9.5 4.6 12 6.2c2.5-1.6 5.5-1.7 8-.7V19c-2.5-1-5.5-.9-8 .7-2.5-1.6-5.5-1.7-8-.7z"/><path d="M12 6.2v13.5"/>',
 'memorizar': '<path d="M9.5 20.5v-2.8c-2.6-.7-4.5-3-4.5-5.8 0-3.5 2.9-6.4 6.5-6.4 3.4 0 6.2 2.6 6.4 5.9l1.6 2.6h-1.6v2.3c0 1.2-1 2.1-2.1 2.1h-1.3v2.1"/><circle class="f" fill="currentColor" stroke="none" cx="11.4" cy="11.3" r="1.25"/><path stroke-width="1.3" d="M13.8 11.3h1.2M13.1 13l.63.63M11.4 13.7v1.2M9.7 13l-.63.63M9 11.3H7.8M9.7 9.6l-.63-.63M11.4 8.9V7.7M13.1 9.6l.63-.63"/>',
 'estudios': '<path d="M3 7.5V18a1.5 1.5 0 0 0 1.5 1.5h15A1.5 1.5 0 0 0 21 18v-8a1.5 1.5 0 0 0-1.5-1.5h-7.2L10.4 6h-5.9A1.5 1.5 0 0 0 3 7.5z"/><path d="M3 11h18"/>',
 'estudio_mas': '<path d="M12.5 19.5h-8A1.5 1.5 0 0 1 3 18V7.5A1.5 1.5 0 0 1 4.5 6h5.9l1.9 2.5h7.2A1.5 1.5 0 0 1 21 10v2.5"/><path d="M18 14.5v6M15 17.5h6"/>',
 'nota': '<path d="M5 4.5h14v9.5l-5.5 5.5H5z"/><path d="M13.5 19.5V14H19"/><path d="M8.5 8.5h7M8.5 11.5h4"/>',
 'recientes': '<path d="M4.5 12a7.5 7.5 0 1 0 2.2-5.3"/><path d="M4.5 4.5v3.2h3.2"/><path d="M12 8v4.2l2.8 1.8"/>',
 'mas': '<circle class="f" fill="currentColor" stroke="none" cx="12" cy="5.5" r="1.8"/><circle class="f" fill="currentColor" stroke="none" cx="12" cy="12" r="1.8"/><circle class="f" fill="currentColor" stroke="none" cx="12" cy="18.5" r="1.8"/>',
}
def icon_btn(bid, name):                                 # el ícono de un botón (por su id), con el de su función
    global s
    m = re.search(r'id="%s"[^>]*>\s*<svg([^>]*)>(.*?)</svg>' % re.escape(bid), s, re.S)
    assert m, bid
    s = s[:m.start(2)] + ICONS[name] + s[m.end(2):]
for bid, name in [('lsMz', 'memorizar'), ('lsMzList', 'memorizar'), ('rdsMz', 'memorizar'), ('lsStList', 'estudios'), ('stBarT', 'estudios'),
                  ('lsStAdd', 'estudio_mas'), ('rdsStAdd', 'estudio_mas'), ('rdsNoteBtn', 'nota')]:
    icon_btn(bid, name)
def icon_tab(tab, name):                                 # la barra de abajo (en las ventanas va una copia de ella)
    global s
    m = re.search(r'data-tab="%s"[^>]*><svg([^>]*)>(.*?)</svg>' % tab, s, re.S)
    assert m, tab
    s = s[:m.start(2)] + ICONS[name] + s[m.end(2):]
icon_tab('biblia', 'leer'); icon_tab('mz', 'memorizar'); icon_tab('st', 'estudios')
OLD_QM_MZ = """  memorizar: '<path d="M9.5 19.5v-2.6c-2.4-.6-4.2-2.8-4.2-5.4 0-3.3 2.7-6 6.1-6 3.2 0 5.8 2.4 6 5.5l1.4 2.4h-1.4v2.2c0 1.1-.9 1.9-1.9 1.9h-1.3v2"/><path d="M10 10.2c.4-1.1 2.3-1.4 3 .1.6 1.3-1.4 1.8-1.4 3"/>',"""
rep(OLD_QM_MZ, "  memorizar: '" + ICONS['memorizar'] + "',")
rep("""  estudios: '<rect x="5" y="3.5" width="14" height="17" rx="2"/><path d="M9 8.5h6M9 12h6M9 15.5h3.5"/>',""",
    "  estudios: '" + ICONS['estudio_mas'] + "',")
rep("""  reloj: '<circle cx="12" cy="12" r="8"/><path d="M12 7.5V12l3 2"/>'""", "  reloj: '" + ICONS['recientes'] + "'")
rep("""const LV_ST_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="5" y="3.5" width="14" height="17" rx="2"/><path d="M9 8.5h6M9 12h6M9 15.5h3.5"/></svg>', LV_NT_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 20l4.2-1 10-10-3.2-3.2-10 10z"/><path d="M13.6 6.2l3.2 3.2"/></svg>';""",
    """const LV_ST_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">""" + ICONS['estudios'] + """</svg>', LV_NT_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">""" + ICONS['nota'] + """</svg>';
const NOTE_SVG = LV_NT_ICON;                             /* la nota: el mismo ícono en Lectura y en Estudio (antes, «✎») */
const lvNi = () => { const s = el('span', 'lv-ni'); s.innerHTML = NOTE_SVG; return s; };""")
rep("""        w = el('span', 'rd-ntw'); const a = el('a', 'rd-nt', '✎');""", """        w = el('span', 'rd-ntw'); const a = el('a', 'rd-nt'); a.innerHTML = NOTE_SVG;""")
rep("""  b.append(el('span', 'lv-ni', '✎'), el('span', 'lv-nt'));""", """  b.append(lvNi(), el('span', 'lv-nt'));""", 2)
rep(""".lv-ni { flex: none; color: var(--ink-2); }""", """.lv-ni { flex: none; color: var(--ink-2); }
.lv-ni svg { display: block; width: 1.05em; height: 1.05em; margin-top: 0.2em; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.rd-nt svg { width: 1.2em; height: 1.2em; vertical-align: -0.22em; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }""")
assert 'M9.5 19.5v-2.6c-2.4-.6-4.2-2.8' not in s and "'✎'" not in s

# ======================= A. Proyectar: sin la pantalla completa del navegador =======================
rep("""  $('pjFs').hidden = !document.fullscreenEnabled;
  pjThSync(); pjFs(true); pjWake(true); pjCtl(true);""", """  $('pjFs').hidden = !document.fullscreenEnabled || !matchMedia('(hover: hover) and (pointer: fine)').matches;   /* solo en la computadora, si se pide */
  pjThSync(); pjWake(true); pjCtl(true);                /* ocupa la ventana: la del navegador siempre muestra un aviso para salir */""")
rep("""function pjFs(on) {                                     /* en pantalla completa va el contenido de la proyección (si fuera la página, quedaría encima) */""",
    """function pjFs(on) {                                     /* la del navegador, solo si se pide (botón o F, en la computadora); va el contenido de la proyección */""")

# ======================= B. Memorizar: siempre desde «Leer»; en «De memoria», los controles no se esconden solos =======================
rep("""    mzBuild(); mzNavSync(); mzOptsSync(); mzStep(o.step || (it.n ? 'memoria' : 'leer')); mzFit(); mzKeepTo(kp);""",
    """    mzBuild(); mzNavSync(); mzOptsSync(); mzStep(o.step || 'leer'); mzFit(); mzKeepTo(kp);   /* al abrir un pasaje, siempre el primer paso */""")
rep("""function mzWake() {                                     /* los controles a la vista, y contar otra vez */
  clearTimeout(mz.calmT); mzCalm(false);
  if (!mzFocusOn() || (mz.p === 'memoria' && !$('mzRes').hidden)) return;
  mz.calmT = setTimeout(() => { if (mzFocusOn() && !(mz.p === 'memoria' && !$('mzRes').hidden) && $('mzRates').hidden) mzCalm(true); }, MZ_CALM_MS);
}""", """function mzWake() {                                     /* los controles a la vista, y contar otra vez */
  clearTimeout(mz.calmT); mzCalm(false);
  if (!mzFocusOn() || mz.p === 'memoria') return;       /* en «De memoria» no se esconden solos: ahí se escribe (con el teclado abierto) */
  mz.calmT = setTimeout(() => { if (mzFocusOn() && mz.p !== 'memoria' && $('mzRates').hidden) mzCalm(true); }, MZ_CALM_MS);
}""")

# ======================= C. Griego/Hebreo, los estudios y la nota del versículo: al abrirlos, que se vean =======================
rep("""  const lt = t.closest('.lv-sb, .lv-nb'); if (lt) { lvToggle(lt); return; }""",
    """  const lt = t.closest('.lv-sb, .lv-nb');
  if (lt) { lvToggle(lt); const g = lt.closest('.ls-grp'); if (g && lt.getAttribute('aria-expanded') === 'true') lvSee(g, g.querySelector(':scope > ' + (lt.classList.contains('lv-sb') ? '.lv-stp' : '.lv-ntp'))); return; }""")
rep("""  const ob = t.closest('.og-btn'); if (ob) { ogToggle(ob); return; }""",
    """  const ob = t.closest('.og-btn');
  if (ob) { ogToggle(ob); const g = ob.closest('.ls-grp'); if (g && ob.getAttribute('aria-expanded') === 'true') lvSee(g, g.querySelector(':scope > .og')); return; }""")
rep("""function lvToggle(b) {                                  /* estudios o nota: mostrar u ocultar ahí mismo */""",
    """/* lo que se acaba de abrir de un versículo (sus palabras en el original, sus estudios o su nota) va justo debajo de su encabezado;
   si se leía más abajo, el encabezado está fijo arriba y eso queda oculto: la página va a verlo */
function lvSee(g, q) {
  if (!g || !q) return;
  const lim = RUNH + lvCover(g), top = q.getBoundingClientRect().top;
  if (top >= lim - 1 && top < innerHeight - 120) return;
  window.scrollTo({ top: Math.max(0, top + window.scrollY - lim), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
}
function lvToggle(b) {                                  /* estudios o nota: mostrar u ocultar ahí mismo */""")

# ======================= D. un estudio: Compartir, Proyectar, Copiar el texto y Editar, en ⋮ =======================
m = re.search(r'      <div class="std-acts">\n(.*?)\n      </div>\n', s, re.S)
assert m
btns = {k: re.search(r'(<button class="btn[^"]*" type="button" id="%s">.*?</button>)' % k, m.group(1), re.S).group(1) for k in ('stShare', 'stRead', 'stProj', 'stCopy', 'stEdit')}
def item(b):                                             # el botón, como opción del menú (mismo id: sus funciones siguen igual)
    return re.sub(r'<button class="btn[^"]*" type="button" id="(\w+)">', r'<button type="button" role="menuitem" id="\1">', b)
s = s[:m.start()] + '      <div class="std-acts">\n        ' + btns['stRead'].replace('class="btn"', 'class="btn pri"', 1) + '\n      </div>\n' + s[m.end():]   # a la vista, solo «Ver los pasajes»
rep("""  <div class="src-head">
    <h2 id="stTitle">Estudio</h2>
    <button class="src-x" type="button" id="stX\"""", """  <div class="src-head">
    <h2 id="stTitle">Estudio</h2>
    <div class="menu std-mbox">
      <button class="src-x std-mb" type="button" id="stMenuBtn" aria-haspopup="menu" aria-expanded="false" aria-controls="stMenu" aria-label="Más opciones del estudio" title="Más opciones"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">""" + ICONS['mas'] + """</svg></button>
      <div class="menu-pop" id="stMenu" role="menu" aria-label="Opciones del estudio" hidden>
        """ + '\n        '.join(item(btns[k]) for k in ('stShare', 'stProj', 'stCopy', 'stEdit')) + """
      </div>
    </div>
    <button class="src-x" type="button" id="stX\"""")
rep(""".std-acts { display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0 2px; }""",
    """.std-acts { display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0 2px; }
.std .src-head h2 { flex: 1 1 auto; min-width: 0; }
.std .src-head { gap: 8px; }
.std-mbox { flex: none; }
.std-mb svg { width: 20px; height: 20px; }
.std-mb[hidden] { display: none; }
#stMenu { min-width: 220px; }""")
rep("""  $('stView').hidden = stEditing; $('stEditBox').hidden = !stEditing;""",
    """  $('stView').hidden = stEditing; $('stEditBox').hidden = !stEditing;
  $('stMenuBtn').hidden = stEditing; if (stEditing) stMenu(false);   /* editando: «Eliminar» y «Listo», abajo */""")
rep("""  $('stShare').addEventListener('click', stShare);""", """  $('stShare').addEventListener('click', stShare);
  const smb = $('stMenuBtn'), sm = $('stMenu');          /* ⋮: Compartir, Proyectar, Copiar el texto y Editar */
  smb.addEventListener('click', (e) => stMenu(sm.hidden, e.detail === 0));   /* con el teclado entra a la primera opción */
  sm.addEventListener('click', (e) => { const b = e.target.closest('button'); if (b && !b.disabled) stMenu(false); });
  ttsMenuKeys(sm, () => stMenu(false), smb);
  MENUS.push(['stMenu', () => stMenu(false)]);
  dl.addEventListener('cancel', (e) => { if (!sm.hidden) { e.preventDefault(); stMenu(false); smb.focus({ preventScroll: true }); } });
  dl.addEventListener('close', () => stMenu(false));""")
rep("""async function stShare(x0, msg) {""", """function stMenu(open, first) {
  const m = $('stMenu'), b = $('stMenuBtn');
  m.hidden = !open; b.setAttribute('aria-expanded', String(!!open));
  if (open && first) { const f = m.querySelector('button:not(:disabled):not([hidden])'); if (f) f.focus(); }
}
async function stShare(x0, msg) {""")

# ======================= la lupa: Intro (o el teclado) siempre busca, aunque el menú de mantenerla presionada se acabe de cerrar =======================
rep("""    if (lp && lp.done && lp.b === g && performance.now() < lp.until) { e.preventDefault(); e.stopImmediatePropagation(); }""",
    """    if (e.detail !== 0 && lp && lp.done && lp.b === g && performance.now() < lp.until) { e.preventDefault(); e.stopImmediatePropagation(); }   /* (Intro: detail 0) */""")

# ======================= novedades =======================
rep("""    ['Todo a la mano:', ' arriba, toca el libro o el capítulo para cambiarlos (en ⋮, también por versículo); abajo, Biblia, Notas y marcadores, Mis estudios y Memorizar.'],
    ['Al abrir,', ' la app vuelve en Lectura al último pasaje que leíste, donde ibas.'],
    ['Mantén presionada la lupa', ' para ver lo que puedes hacer con lo que escribiste: leerlo, escucharlo, memorizarlo, proyectarlo, compartirlo…'],
    ['Memorizar', ' empieza sin distracciones y con la cita. Tus versículos de memoria y tus estudios se comparten con un enlace desde su lista (también con el texto de otra versión).']""",
    """    ['Proyectar', ' ocupa toda la ventana, sin el aviso del navegador para salir de la pantalla completa.'],
    ['Memorizar', ' siempre empieza en «Leer», y en «De memoria» los botones no se esconden mientras escribes.'],
    ['Griego y Hebreo:', ' al tocarlos, la página va a las palabras (también con los estudios y la nota del versículo).'],
    ['Íconos:', ' el mismo para lo mismo en toda la app; y en un estudio, Compartir, Proyectar, Copiar y Editar están en ⋮.']""")

for bad in ('pjFs(true); pjWake', "'memoria' : 'leer'"):
    assert bad not in s, bad
open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
