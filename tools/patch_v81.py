r"""v81: el título del pasaje elige otro (sin «Libro ▾» ni «Cap. ▾»); Lectura sin «versión · N versículos»;
«Cerrar sesión» con su color; Memorizar: una ventana de configuración (el versículo, cuántos, la cita, el texto e
«Iniciar») y la práctica a pantalla completa (con ⋮, el consejo abajo y «Salir» con una x; todo se esconde).
Uso: python3 patch_v81.py BASE.html SALIDA.html [FECHA]   (BASE: la v80 publicada)"""
import datetime, sys
base, out = sys.argv[1], sys.argv[2]
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
if len(sys.argv) > 3: FECHA = sys.argv[3]
else:
    t = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-7)))   # la hora de Navojoa
    FECHA = '%d de %s de %d' % (t.day, MESES[t.month - 1], t.year)
s = open(base, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:200])
    s = s.replace(old, new)

XI = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>'
SHARE = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="18" cy="5.5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="M8.2 10.8l7.6-4.1M8.2 13.2l7.6 4.1"/></svg>'

# ======================= la versión y sus consejos =======================
rep("""  version: 80, fecha: '4 de diciembre de 2026',""", """  version: 81, fecha: '%s',""" % FECHA)
rep("""    ['Tu cuenta:', ' arriba, junto a «Aa», inicia sesión con Google y tendrás tus notas, estudios, versículos de memoria y ajustes en todos tus dispositivos.'],
    ['Enlaces cortos:', ' con la sesión iniciada, un versículo de memoria o un estudio se comparte con un enlace corto.'],
    ['Abre más rápido:', ' baja primero solo el libro que vas a leer; el resto de la Biblia y las conexiones llegan después.']""",
"""    ['Otro pasaje:', ' toca su título (por ejemplo, «Juan 3») para elegir otro libro, capítulo o versículo.'],
    ['Memorizar:', ' «Iniciar» abre la práctica a pantalla completa; en ⋮ están la configuración y compartir.'],
    ['Tu cuenta:', ' arriba, junto a «Aa», inicia sesión con Google y tendrás tus notas, estudios, versículos de memoria y ajustes en todos tus dispositivos.']""")

# ======================= colores: «Iniciar» (verde) y salir o cerrar sesión (rojo) =======================
rep("""  --wj: #b3261e; /* palabras de Dios y de Jesús */
""", """  --wj: #b3261e; /* palabras de Dios y de Jesús */
  --go: #1a7f37; --go-ink: #ffffff; /* «Iniciar» */
  --danger: #b3261e; --danger-bg: rgba(179, 38, 30, 0.07); /* salir: «Cerrar sesión» y la x de la práctica */
""")
rep("""    --wj: #ff9a92;
""", """    --wj: #ff9a92;
    --go: #238636; --go-ink: #ffffff;
    --danger: #ff8a80; --danger-bg: rgba(255, 138, 128, 0.12);
""")
rep("""  --wj: #ff9a92;
  --mk-amarillo""", """  --wj: #ff9a92;
  --go: #238636; --go-ink: #ffffff;
  --danger: #ff8a80; --danger-bg: rgba(255, 138, 128, 0.12);
  --mk-amarillo""")

# ======================= la cuenta: «Cerrar sesión» con su color (no se confunde con cerrar la ventana) =======================
SYNC_IC = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M19.5 12a7.5 7.5 0 0 1-12.8 5.3"/><path d="M4.5 12a7.5 7.5 0 0 1 12.8-5.3"/><path d="M17.5 3.2v3.6h-3.6"/><path d="M6.5 20.8v-3.6h3.6"/></svg>'
BYE_IC = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M13.5 4.5h-7a2 2 0 0 0-2 2v11a2 2 0 0 0 2 2h7"/><path d="M10 12h10.5M17 8.5l3.5 3.5-3.5 3.5"/></svg>'
rep("""<div class="rep-go"><button class="btn" type="button" id="acSync">Sincronizar ahora</button><button class="btn" type="button" id="acBye">Cerrar sesión</button></div>""",
    """<div class="rep-go"><button class="btn ac-b" type="button" id="acSync">""" + SYNC_IC + """<span>Sincronizar ahora</span></button><button class="btn ac-b ac-bye" type="button" id="acBye">""" + BYE_IC + """<span>Cerrar sesión</span></button></div>""")
# (los colores de la v80 usaban variables que la página no tiene)
rep("""background: var(--accent, #2a6); box-shadow: 0 0 0 2px var(--bg); }""", """background: var(--go); box-shadow: 0 0 0 2px var(--surface); }""")
rep("""background: #c62; box-shadow: 0 0 0 2px var(--bg); }""", """background: #c62; box-shadow: 0 0 0 2px var(--surface); }""")
rep(""".ac .ac-note { font-size: 14px; color: var(--muted); }""", """.ac .ac-note { font-size: 14px; color: var(--ink-2); }""")
rep(""".ac .ac-msg.err, .ac .ac-st.err { color: var(--err, #b3261e); }""", """.ac .ac-msg.err, .ac .ac-st.err { color: var(--danger); }""")
rep(""".ac .ac-nm span { font-size: 14px; color: var(--muted); overflow-wrap: anywhere; }""", """.ac .ac-nm span { font-size: 14px; color: var(--ink-2); overflow-wrap: anywhere; }
.ac .ac-b { display: inline-flex; align-items: center; gap: 8px; font-weight: 600; }
.ac .ac-b svg { flex: none; width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 1.9; stroke-linecap: round; stroke-linejoin: round; }
.ac .rep-go .ac-b { flex: 1 1 auto; white-space: nowrap; }   /* si no caben juntos, uno debajo del otro (sin partir su nombre) */
.ac .rep-go .ac-bye { border-color: var(--danger); background: var(--danger-bg); color: var(--danger); }   /* rojo: salir de la cuenta (la x de arriba solo cierra la ventana) */
@media (hover: hover) { .ac .rep-go .ac-bye:hover { background: var(--danger); color: var(--surface); } }""")

# ======================= lo guardado: también en la cuenta (desde la v80) =======================
rep("""      <p>Tus notas, marcadores, estudios y versículos de memoria se guardan solo en este dispositivo. Guarda una copia de todo para pasarlos a otro teléfono o por si se borran los datos del navegador.</p>""",
    """      <p>Tus notas, marcadores, estudios y versículos de memoria se guardan en este dispositivo (y en tu cuenta, si iniciaste sesión). Guarda una copia de todo para pasarlos a otro teléfono sin iniciar sesión o por si se borran los datos del navegador.</p>""", 2)
rep("""    <p class="mzl-bk">Se guardan solo en este dispositivo. La copia de seguridad""", """    <p class="mzl-bk">Se guardan en este dispositivo (y en tu cuenta, si iniciaste sesión). La copia de seguridad""")

# ======================= Lectura: sin «Biblia en Español Sencillo · 40 versículos» =======================
rep("""function rdSub() {                                     /* «Reina-Valera 1909 · 36 versículos» (otra vez al llegar la BES, en «Las dos») */
  let nv = 0; for (const b of pas.blocks) nv += b.v1 - b.v0 + 1;
  $('lsSub').textContent = rdVerName() + ' · ' + plural(nv, 'versículo', 'versículos');
}""", """function rdSub() { $('lsSub').textContent = ''; }     /* en Lectura, nada debajo del título (la versión está arriba) */""")
rep(""".ls-head p { margin: 4px 0 0; color: var(--ink-2); font-size: 13px; max-width: 80ch; }""",
    """.ls-head p { margin: 4px 0 0; color: var(--ink-2); font-size: 13px; max-width: 80ch; }
#lsSub:empty { display: none; }""")

# ======================= sin «Libro ▾» ni «Cap. ▾»: el título del pasaje los abre =======================
rep("""      <button class="btn pk-btn" type="button" id="pkBook" aria-haspopup="dialog" title="Elegir el libro"><span id="pkBookT">Libro</span><svg class="pk-chev" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6 9l6 6 6-6"/></svg></button>
      <button class="btn pk-btn" type="button" id="pkChap" aria-haspopup="dialog" title="Elegir el capítulo"><span id="pkChapT">Capítulo</span><svg class="pk-chev" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6 9l6 6 6-6"/></svg></button>
""", "")
rep(""".tb-nav .pk-btn { flex: 0 1 auto; min-width: 0; display: inline-flex; align-items: center; gap: 2px; height: 40px; padding: 0 6px 0 10px; border-radius: 10px; font-weight: 600; }
.tb-nav #pkChap { flex: none; }                         /* si no cabe, se acorta el nombre del libro */
.pk-btn span { min-width: 0; overflow: hidden; white-space: nowrap; text-overflow: ellipsis; }
.pk-chev { flex: none; width: 15px; height: 15px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.tb-nav .seg { flex: none; margin-left: auto; }""", """.tb-nav .seg { flex: 1 1 auto; max-width: 420px; }     /* «Lectura | Estudio», a lo ancho (el libro y el capítulo: en el título) */""")
rep("""            <h3 id="lsTitle">Cargando conexiones…</h3>""", """            <h3 class="ls-h"><button class="ls-tb" type="button" id="lsTitle" disabled>Cargando conexiones…</button></h3>""")
CHEV = """url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M5 9l7 7 7-7'/%3E%3C/svg%3E")"""
rep(""".ls-head h3.long { font-size: 22px; line-height: 1.2; }""", """.ls-head .ls-tb.long { font-size: 22px; line-height: 1.2; }
/* el título del pasaje (y el de Memorizar): un botón que se ve como título, con ⌄ al final; abre la lista de los libros */
.ls-tb { display: block; width: fit-content; max-width: 100%; margin: 0; padding: 0; border: 0; border-radius: 6px; background: none; color: inherit; font: inherit; letter-spacing: inherit; text-align: left; overflow-wrap: inherit; hyphens: inherit; cursor: pointer; -webkit-tap-highlight-color: transparent; }
.ls-tb:disabled { cursor: default; color: inherit; opacity: 1; }
.ls-tb:not(:disabled)::after { content: ''; display: inline-block; width: 0.42em; height: 0.42em; margin: 0 -0.3em 0 0.08em; vertical-align: 0.1em; background: currentColor; opacity: 0.5; -webkit-mask: """ + CHEV + """ center / contain no-repeat; mask: """ + CHEV + """ center / contain no-repeat; }
@media (hover: hover) { .ls-tb:not(:disabled):hover::after { opacity: 0.9; } }
.ls-tb:focus-visible { outline: 2px solid var(--focus); outline-offset: 3px; }""")

rep("""function pkSync() {                                     /* «Juan ▾» y «Cap. 3 ▾»: los del pasaje que se ve */
  const has = pkHas(), c = has ? verseChap[pas.blocks[0].v0] : -1;
  $('pkBook').setAttribute('aria-label', has ? 'Libro: ' + BOOKS[chapBook[c]][0] + ' (elegir otro)' : 'Elegir el libro');
  $('pkChap').setAttribute('aria-label', has ? 'Capítulo ' + chapNum[c] + ' (elegir otro)' : 'Elegir el capítulo');
  pkFit();
}
function pkFit() {               /* «Juan ▾ Cap. 3 ▾»; si no cabe (pantallas angostas): «Juan ▾ 3 ▾»; si aún no: «Jn ▾ 3 ▾» */
  const t = $('pkBookT'), ct = $('pkChapT');
  if (!pkHas()) { t.textContent = 'Libro'; ct.textContent = 'Capítulo'; return; }
  const c = verseChap[pas.blocks[0].v0], b = BOOKS[chapBook[c]], n = String(chapNum[c]);
  for (const [bn, cn] of [[b[0], 'Cap. ' + n], [b[0], n], [b[1], n]]) {
    t.textContent = bn; ct.textContent = cn;
    if (t.scrollWidth <= t.clientWidth + 0.5) return;
  }
}""", """function pkSync() {                                     /* el título del pasaje que se ve: tocarlo abre sus libros (en una búsqueda, no) */
  const has = pkHas(), t = $('lsTitle');
  t.disabled = !has;
  if (has) { t.setAttribute('aria-haspopup', 'dialog'); t.title = 'Elegir otro libro, capítulo o versículo'; }
  else { t.removeAttribute('aria-haspopup'); t.removeAttribute('title'); }
}
/* el versículo de donde se parte: el que se memoriza (al elegir otro para Memorizar) o el primero del pasaje que se ve */
const pkCurV = () => (pk.pick ? pk.pick.v : pkHas() ? pas.blocks[0].v0 : -1);""")
rep("""function pkOpen(view) {
  if (!ready) return;
  const d = $('pkDlg'), has = pkHas(), c = has ? verseChap[pas.blocks[0].v0] : -1;
  qClose(); pkMenu(false);                              /* desde el buscador flotante: se cierra */
  if (view === 'recientes') pkRecent(); else pkBooks(view === 'cap' && has ? chapBook[c] : -1, has ? chapBook[c] : -1);
  stDlgShow(d);
}""", """function pkOpen(view, pick) {                           /* pick: { v, go(v) }: elegir un versículo (Memorizar), en vez de abrirlo */
  if (!ready) return;
  const d = $('pkDlg');
  pk.pick = pick || null;
  const v = pkCurV(), c = v >= 0 ? verseChap[v] : -1;
  qClose(); pkMenu(false);                              /* desde el buscador flotante: se cierra */
  if (view === 'recientes') pkRecent(); else pkBooks(view === 'cap' && c >= 0 ? chapBook[c] : -1, c >= 0 ? chapBook[c] : -1);
  stDlgShow(d);
}""")
rep("""  const body = $('pkBody'), ul = el('ul', 'pk-list'), cfg = pkCfg(), cur = pkHas() ? chapBook[verseChap[pas.blocks[0].v0]] : -1;""",
    """  const body = $('pkBody'), ul = el('ul', 'pk-list'), cfg = pkCfg(), v0 = pkCurV(), cur = v0 >= 0 ? chapBook[verseChap[v0]] : -1;""")
rep("""  const grid = el('div', 'pk-grid'), c0 = bookFirst[b], curC = pkHas() ? verseChap[pas.blocks[0].v0] : -1;""",
    """  const grid = el('div', 'pk-grid'), c0 = bookFirst[b], v0 = pkCurV(), curC = v0 >= 0 ? verseChap[v0] : -1;""")
rep("""  for (let i = 0; i < chapVerses[c]; i++) {
    const n = el('button', 'pk-n', String(i + 1)); n.type = 'button'; n.dataset.v = String(chapStart[c] + i);""",
    """  const v0 = pk.pick ? pk.pick.v : -1;                  /* al elegir para Memorizar, el de ahora marcado */
  for (let i = 0; i < chapVerses[c]; i++) {
    const n = el('button', 'pk-n' + (chapStart[c] + i === v0 ? ' cur' : ''), String(i + 1)); n.type = 'button'; n.dataset.v = String(chapStart[c] + i);""")
rep("""function pkChapGo(c) {
  if (pkCfg().versiculo) { pkVerses(c); return; }""", """function pkChapGo(c) {
  if (pk.pick || pkCfg().versiculo) { pkVerses(c); return; }   /* para Memorizar, siempre un versículo */""")
rep("""function pkVerseGo(v) {                                 /* en Lectura, el capítulo con ese versículo; en Estudio, el versículo */
  const c = verseChap[v], b = chapBook[c];""", """function pkVerseGo(v) {                                 /* en Lectura, el capítulo con ese versículo; en Estudio, el versículo */
  if (pk.pick) { const go = pk.pick.go; pkClose(); go(v); return; }   /* (o el que se va a memorizar) */
  const c = verseChap[v], b = chapBook[c];""")
rep("""  m.textContent = '';
  const rc = el('button'); rc.type = 'button'; rc.setAttribute('role', 'menuitem'); rc.dataset.pk = 'rc';
  rc.innerHTML = ic('<path d="M4.5 12a7.5 7.5 0 1 0 2.2-5.3"/><path d="M4.5 4.5v3.2h3.2"/><path d="M12 8v4.2l2.8 1.8"/>'); rc.append(el('span', null, 'Recientes'));
  m.append(rc, el('div', 'pk-sep'));""", """  m.textContent = '';
  let rc = null;                                        /* (al elegir para Memorizar: solo el orden de los libros) */
  if (!pk.pick) {
    rc = el('button'); rc.type = 'button'; rc.setAttribute('role', 'menuitem'); rc.dataset.pk = 'rc';
    rc.innerHTML = ic('<path d="M4.5 12a7.5 7.5 0 1 0 2.2-5.3"/><path d="M4.5 4.5v3.2h3.2"/><path d="M12 8v4.2l2.8 1.8"/>'); rc.append(el('span', null, 'Recientes'));
    m.append(rc, el('div', 'pk-sep'));
  }""")
rep("""  m.append(el('div', 'pk-sep'));
  group('Selección de versículo', '<path d="M9 7h11M9 12h11M9 17h11"/><path d="M4.5 5.5v3"/>', cfg.versiculo, [[true, 'Activado'], [false, 'Apagado']], 'versiculo');
  const f = m.querySelector('[aria-checked="true"]') || rc; try { f.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }""",
    """  if (!pk.pick) {
    m.append(el('div', 'pk-sep'));
    group('Selección de versículo', '<path d="M9 7h11M9 12h11M9 17h11"/><path d="M4.5 5.5v3"/>', cfg.versiculo, [[true, 'Activado'], [false, 'Apagado']], 'versiculo');
  }
  const f = m.querySelector('[aria-checked="true"]') || rc; try { if (f) f.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }""")
rep("""  $('pkBook').addEventListener('click', () => pkOpen());
  let fit = 0;
  addEventListener('resize', () => { if (!fit) fit = requestAnimationFrame(() => { fit = 0; pkFit(); }); });
  $('pkChap').addEventListener('click', () => pkOpen('cap'));
""", """  $('lsTitle').addEventListener('click', () => { if (pkHas()) pkOpen('cap'); });   /* el título del pasaje: los libros, con el suyo abierto */
""")
rep("""  d.addEventListener('close', () => pkMenu(false));
  d.addEventListener('click', (e) => { if (e.target === d) pkClose(); });       /* clic en el fondo */""",
    """  d.addEventListener('close', () => { pkMenu(false); pk.pick = null; });
  d.addEventListener('click', (e) => { if (e.target === d) pkClose(); });       /* clic en el fondo */""")
rep("""    pkFit();                                            /* más angosto: el libro, quizá abreviado */
""", "")
rep("""  if (qSp) { qSp.remove(); qSp = null; }
  pkFit();
""", """  if (qSp) { qSp.remove(); qSp = null; }
""")
rep("""const pk = { view: 'libros', open: -1, c: -1 };""", """const pk = { view: 'libros', open: -1, c: -1, pick: null };""")
rep("""   «Libro ▾» y «Capítulo ▾» (arriba) abren la lista de los libros: tocar uno muestra sus capítulos; tocar un capítulo lo abre""",
    """   El título del pasaje (y «Buscar por libro y capítulo») abre la lista de los libros: tocar uno muestra sus capítulos; tocar un capítulo lo abre""")


# ======================= Memorizar: la configuración (ventana) y la práctica (pantalla completa) =======================
PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path class="f" d="M8.5 5.7c0-.8.9-1.3 1.6-.9l9.1 5.8c.6.4.6 1.4 0 1.8l-9.1 5.8c-.7.4-1.6-.1-1.6-.9z"/></svg>'
XSVG = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>'
DOTS = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="5.5" r="1.8"/><circle cx="12" cy="12" r="1.8"/><circle cx="12" cy="18.5" r="1.8"/></svg>'
CFG = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 7h9.5M18.5 7H20M4 17h3.5M12.5 17H20"/><circle cx="16" cy="7" r="2.5"/><circle cx="10" cy="17" r="2.5"/></svg>'
rep("""    <h2 id="mzTitle">Memorizar</h2>
    <div class="mz-nav" role="group" aria-label="Otro versículo"><button class="src-x" type="button" id="mzPrev" aria-label="Versículo anterior" title="Versículo anterior"><svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M14.5 6l-6 6 6 6"/></svg></button><button class="src-x" type="button" id="mzNext" aria-label="Versículo siguiente" title="Versículo siguiente"><svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9.5 6l6 6-6 6"/></svg></button></div>
""", """    <h2 class="mz-h"><button class="ls-tb mz-tb" type="button" id="mzTitle" aria-haspopup="dialog" title="Elegir otro versículo">Memorizar</button></h2>
""")
rep("""    <div class="seg mz-seg" id="mzSeg" role="group" aria-label="Cómo practicar">
      <button type="button" data-p="leer" aria-pressed="true"><span>Leer</span></button>
      <button type="button" data-p="ocultar" aria-pressed="false"><span>Ocultar</span></button>
      <button type="button" data-p="letras" aria-pressed="false"><span>Iniciales</span></button>
      <button type="button" data-p="memoria" aria-pressed="false"><span>De memoria</span></button>
    </div>
    <p class="mz-tip" id="mzTip"></p>
    <div class="mz-tx" id="mzTx"></div>""", """    <div class="mz-top" id="mzTop">
      <div class="seg mz-seg" id="mzSeg" role="group" aria-label="Cómo practicar">
        <button type="button" data-p="leer" aria-pressed="true"><span>Leer</span></button>
        <button type="button" data-p="ocultar" aria-pressed="false"><span>Ocultar</span></button>
        <button type="button" data-p="letras" aria-pressed="false"><span>Iniciales</span></button>
        <button type="button" data-p="memoria" aria-pressed="false" aria-label="De memoria"><span class="mz-l">De memoria</span><span class="mz-s" aria-hidden="true">Memoria</span></button>
      </div>
      <div class="menu mz-mbox"><button class="mz-dots" type="button" id="mzMenuBtn" aria-haspopup="menu" aria-expanded="false" aria-controls="mzMenu" aria-label="Más opciones" title="Más opciones">""" + DOTS + """</button>
        <div class="menu-pop" id="mzMenu" role="menu" aria-label="Más opciones" hidden>
          <button type="button" role="menuitem" id="mzCfg">""" + CFG + """<span>Configuración</span></button>
          <button type="button" role="menuitem" id="mzShare">""" + SHARE + """<span>Compartir</span></button>
        </div>
      </div>
    </div>
    <div class="mz-tx" id="mzTx"></div>""")
rep("""      <div class="mz-row"><button class="btn" type="button" id="mzShare">""" + SHARE + """<span>Compartir</span></button></div>
""", "")
rep("""    <div class="mz-foot" id="mzFoot" hidden>
      <div class="mz-row mz-lvr" id="mzOcultar" hidden>""", """    <div class="mz-foot" id="mzFoot" hidden>
      <p class="mz-tip" id="mzTip"></p>
      <div class="mz-row mz-lvr" id="mzOcultar" hidden>""")
rep("""        <div class="mz-c"><button class="mz-t pri" type="button" id="mzFull" aria-pressed="false" aria-label="Iniciar: pantalla completa, sin distracciones" title="Iniciar: pantalla completa, sin distracciones"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/></svg><span>Iniciar</span></button></div>
        <div class="mz-c">""", """        <div class="mz-c mz-mid"><button class="mz-t go" type="button" id="mzFull" aria-label="Iniciar: practicar a pantalla completa" title="Iniciar: practicar a pantalla completa">""" + PLAY + """<span>Iniciar</span></button><button class="mz-t stop" type="button" id="mzExit" aria-label="Salir de la práctica" title="Salir">""" + XSVG + """<span>Salir</span></button></div>
        <div class="mz-c mz-fwd">""")

# --- estilos ---
rep(""".mz-nav { flex: none; display: flex; gap: 6px; }
.mz-nav .src-x:disabled { opacity: 0.35; cursor: default; }
""", """.mzd .mz-h { flex: 1 1 auto; min-width: 0; }
.mzd.mz-editing .mz-tb { pointer-events: none; }
.mzd.mz-editing .mz-tb::after { display: none; }
/* la práctica: arriba, los pasos y ⋮ (la configuración y compartir); abajo, el consejo y los controles */
.mz-top { display: flex; align-items: center; gap: 8px; }
.mz-top > .mz-seg { flex: 1 1 auto; min-width: 0; }
.mz-mbox { position: relative; flex: none; }
.mz-dots { display: grid; place-items: center; width: 40px; height: 40px; padding: 0; border: 1px solid var(--axis); border-radius: 10px; background: var(--surface); color: var(--ink); cursor: pointer; }
.mz-dots svg { width: 20px; height: 20px; fill: currentColor; stroke: none; }
.mz-dots[aria-expanded="true"] { background: var(--grid); }
.mz-dots:focus-visible { outline: 2px solid var(--focus); outline-offset: 1px; }
#mzMenu { min-width: 210px; }
.mz-seg .mz-s { display: none; }                         /* en un teléfono angosto, junto a ⋮: «Memoria» */
@container (max-width: 61px) { .mz-seg .mz-l { display: none; } .mz-seg .mz-s { display: block; } }
#mzMenu button { height: 46px; font-size: 15px; }
""")
rep(""".mzd.mz-focus .src-body { flex: 1 0 auto; display: flex; flex-direction: column; width: 100%; max-width: 980px; margin: 0 auto; padding-top: 14px; }""",
    """.mzd.mz-focus .src-body { flex: 1 0 auto; display: flex; flex-direction: column; width: 100%; max-width: 980px; margin: 0 auto; padding-top: calc(10px + env(safe-area-inset-top, 0px)); }""")
rep(""".mzd.mz-focus :is(#mzSeg, #mzTip, #mzFoot) { transition: opacity 0.4s ease; }
.mzd.mz-focus.mz-calm :is(#mzSeg, #mzTip, #mzFoot) { opacity: 0; pointer-events: none; }""", """.mzd.mz-focus :is(#mzTop, #mzFoot) { transition: opacity 0.4s ease; }
.mzd.mz-focus.mz-calm :is(#mzTop, #mzFoot) { opacity: 0; pointer-events: none; }""")
rep("""@media (prefers-reduced-motion: reduce) { .mzd.mz-focus :is(#mzSeg, #mzTip, #mzFoot) { transition: none; } }""",
    """@media (prefers-reduced-motion: reduce) { .mzd.mz-focus :is(#mzTop, #mzFoot) { transition: none; } }""")
rep(""".mzd.mz-editing :is(#mzSeg, #mzTip, #mzTx, #mzFoot, #mzOpts) { display: none; }""", """.mzd.mz-editing :is(#mzTop, #mzSeg, #mzTx, #mzFoot, #mzOpts) { display: none; }""")
rep(""".mz-t.pri { background: var(--ink); border-color: var(--ink); color: var(--surface); }""", """.mz-t.pri { background: var(--ink); border-color: var(--ink); color: var(--surface); }
.mz-t.go { background: var(--go); border-color: var(--go); color: var(--go-ink); }      /* «Iniciar»: verde, con ▶ */
.mz-t.stop { background: var(--danger-bg); border-color: var(--danger); color: var(--danger); }   /* «Salir» de la práctica: rojo, con una x */
.src-body .mz-foot .mz-tip { margin: 0 2px 10px; text-align: center; }   /* el consejo, arriba de los controles */
/* la configuración (sin pantalla completa): el versículo (su título), el texto, cuántos versículos, la cita y el texto
   propio; abajo, solo «Iniciar» */
.mzd:not(.mz-focus) :is(#mzTop, #mzTip, .mz-aud, .mz-fwd, #mzExit) { display: none; }
.mzd:not(.mz-focus) { height: calc(100% - 20px); }       /* toda la pantalla (menos 20 px): el texto arriba y sus opciones abajo, junto a «Iniciar» */
.mzd:not(.mz-focus) .mz-box { display: flex; flex-direction: column; min-height: 100%; }
.mzd:not(.mz-focus) .src-body { flex: 1 0 auto; display: flex; flex-direction: column; width: 100%; }
.mzd:not(.mz-focus) .src-body > * { flex: none; }
.mzd:not(.mz-focus) #mzTx { margin-bottom: auto; }      /* (lo de abajo, junto a «Iniciar»: al crecer el pasaje o al quitar la cita, − + y la cita no se mueven) */
.mzd:not(.mz-focus) .mz-ctl { grid-template-columns: minmax(0, 1fr); }
.mzd:not(.mz-focus) #mzFull { flex-direction: row; gap: 10px; height: 50px; }
.mzd:not(.mz-focus) #mzFull > span { font-size: 16px; letter-spacing: 0; }
.mzd.mz-focus #mzFull { display: none; }""")
rep("""@media (hover: hover) { .mz-t:hover { background: var(--grid); } .mz-t.pri:hover { background: var(--ink); opacity: 0.88; } }""",
    """@media (hover: hover) { .mz-t:hover { background: var(--grid); } .mz-t.pri:hover { background: var(--ink); opacity: 0.88; } .mz-t.go:hover { background: var(--go); opacity: 0.9; } .mz-t.stop:hover { background: var(--danger); color: var(--surface); } }""")

# --- el código ---
rep("""  mzMeta(o.msg);
  $('mzPrev').disabled = $('mzNext').disabled = true;
""", """  mzMeta(o.msg);
""")
rep("""    mzBuild(); mzNavSync(); mzOptsSync(); mzStep(o.step || 'leer'); mzFit(); mzKeepTo(kp);""", """    mzBuild(); mzOptsSync(); mzStep(o.step || 'leer'); mzFit(); mzKeepTo(kp);""")
rep("""function mzNavSync() { $('mzPrev').disabled = !mzSide(-1); $('mzNext').disabled = !mzSide(1); }
function mzGoSide(d) {                                  /* abre el de al lado en el mismo paso; si no está en la lista, no se agrega solo */
  const r = mzSide(d); if (!r) return;
  const k = mz.it.k, x = r.e - r.s, it = mzFind(r.s, x, k) || { v: r.s, x, k, t: 0, b: 0, d: mzToday(), r: -1, f: -1, n: 0 };
  mzOpen(it, { step: mz.p });
}""", """/* otro versículo (tocando el título de la configuración): si el de ahora es nuevo (sin práctica ni texto propio), cambia ahí
   mismo; si ya lleva su avance, se queda en la lista y el otro se agrega (como al elegir «Memorizar» en la Biblia) */
function mzMove(v, x) {
  const it = mz.it; if (!it) return;
  const k = it.k, o = { queue: mz.queue }, had = mzFind(v, x, k), L = mzLoad();
  if (had) { mzOpen(had, o); return; }
  if (!L.includes(it)) { mzOpen({ v, x, k, t: 0, b: 0, d: mzToday(), r: -1, f: -1, n: 0 }, o); return; }   /* el de ahora no estaba en la lista: el otro, tampoco */
  if (!it.n && !it.c) { it.v = v; it.x = x; it.d = Math.min(it.d, mzToday()); mzStore(); mzOpen(it, o); return; }
  const [got] = mzAdd(v, x, k);
  if (!got) { mzMeta('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.'); return; }
  mzOpen(got, { ...o, msg: 'Se agregó a «Mis versículos de memoria»; ' + mzLabel(it) + ' sigue en la lista, con su avance.' });
}
function mzPick(v) {                                    /* el versículo elegido en la lista de los libros */
  const it = mz.it; if (!it || !$('mzDlg').open) return;
  const k = it.k, go = () => { if (mz.it !== it) return; const r = mzRows(k, v, 0)[0] || { s: v, e: v }; mzMove(r.s, r.e - r.s); };
  if (hasBooks(k, booksOf(v, v))) go(); else waitFirst(loadBooks(k, booksOf(v, v), true)).then(go, go);   /* su libro (la RV1909 a veces junta dos versículos) */
}""")
rep("""  const floor = (innerWidth <= 480 ? 17 : 18) * fsv, cap = floor * (focus ? 3.6 : 2.6);   /* la letra de la página (Lectura), y el tope */""",
    """  const floor = (innerWidth <= 480 ? 17 : 18) * fsv, cap = floor * (focus ? 3.6 : 1.6);   /* la letra de la página (Lectura), y el tope (en la configuración, poco más: que se vean sus opciones) */""")
rep("""    $('mzFoot').hidden = false; $('mzOpts').hidden = true; $('mzType').hidden = false; $('mzRes').hidden = true;""",
    """    $('mzFoot').hidden = false; $('mzOpts').hidden = focus; $('mzType').hidden = false; $('mzRes').hidden = true;   /* en la configuración, el texto y sus opciones a la vista */""")
rep("""    for (const id of ids) {                             /* lo más alto de abajo, en cualquiera de los pasos */""",
    """    for (const id of focus ? ids : [null]) {           /* lo más alto de abajo, en cualquiera de los pasos (en la configuración no hay pasos) */""")
rep("""/* ---- pantalla completa, sin distracciones ----
   «Iniciar» (al centro, abajo) deja solo los pasos, el consejo, el texto y sus botones, en toda la ventana, con la letra aún
   más grande. No usa la pantalla completa del navegador (que siempre muestra su aviso para salir). A los 3 segundos sin
   tocarlos se desvanecen los pasos, el consejo y los botones (el texto se queda); tocar cualquier parte de la pantalla (y
   las rayitas de arriba y de abajo, o Tab) los trae otra vez, y tocarla con los controles a la vista los esconde. Menos lo
   que se toca para responder: una palabra que se puede ver (en «Ocultar», las ocultas; en «Iniciales», todas) y, en «De
   memoria», el texto, que trae el teclado (ya escribiendo, también muestra u oculta). A la vista, los controles hacen lo
   suyo. Con el resultado de «De memoria» a la vista, o el menú de la velocidad abierto, no se esconden solos. Se sale con
   el mismo botón («Salir»), con «atrás» o Esc; al cerrar la ventana, también. Al pasar al siguiente de «Repasar los de
   hoy», sigue así. */""", """/* ---- la práctica, a pantalla completa ----
   Al abrir un versículo para memorizar (y con «Iniciar», desde la configuración) quedan solo los pasos y ⋮ (arriba), el
   texto, y el consejo y los botones (abajo), en toda la ventana, con la letra aún más grande. No usa la pantalla completa
   del navegador (que siempre muestra su aviso para salir). A los 3 segundos sin tocarlos se desvanecen los pasos, ⋮, el
   consejo y los botones (el texto se queda), también en «De memoria» (se sigue escribiendo); tocar cualquier parte de la
   pantalla (y las rayitas de arriba y de abajo, o Tab) los trae otra vez, y tocarla con los controles a la vista los
   esconde. Menos lo que se toca para responder: una palabra que se puede ver (en «Ocultar», las ocultas; en «Iniciales»,
   todas) y, en «De memoria», el texto, que trae el teclado (ya escribiendo, también muestra u oculta). Con el resultado de
   «De memoria» a la vista, o un menú abierto, no se esconden solos. ⋮ tiene la configuración (la ventana con el versículo,
   cuántos versículos, la cita y el texto propio) y compartir. «Salir» (la x, en rojo), «atrás» o Esc cierran la práctica.
   Al pasar al siguiente de «Repasar los de hoy», sigue así. */""")
rep("""  if (t.closest('button, input, textarea, select, label, a, .menu-pop, #mzEd, #mzSeg, #mzTip, #mzFoot')) return 'ctl';""",
    """  if (t.closest('button, input, textarea, select, label, a, .menu-pop, #mzEd, #mzTop, #mzFoot')) return 'ctl';""")
rep("""function mzWake() {                                     /* los controles a la vista, y contar otra vez */
  clearTimeout(mz.calmT); mzCalm(false);
  if (!mzFocusOn() || mz.p === 'memoria') return;       /* en «De memoria» no se esconden solos: ahí se escribe (con el teclado abierto) */
  mz.calmT = setTimeout(() => { if (mzFocusOn() && mz.p !== 'memoria' && $('mzRates').hidden) mzCalm(true); }, MZ_CALM_MS);
}""", """function mzWake() {                                     /* los controles a la vista, y contar otra vez (también en «De memoria») */
  clearTimeout(mz.calmT); mzCalm(false);
  if (!mzFocusOn() || mzStay()) return;
  mz.calmT = setTimeout(() => { if (mzFocusOn() && !mzStay()) mzCalm(true); }, MZ_CALM_MS);
}
function mzStay() { return (mz.p === 'memoria' && mz.done) || !$('mzRates').hidden || !$('mzMenu').hidden; }   /* el resultado, o un menú abierto: no se esconden */
function mzMenu(open) {                                 /* ⋮ de la práctica: la configuración y compartir */
  const m = $('mzMenu'), b = $('mzMenuBtn');
  if (m.hidden === !open) return;
  m.hidden = !open; b.setAttribute('aria-expanded', String(open));
  if (open) { clearTimeout(mz.calmT); try { m.querySelector('button').focus({ preventScroll: true }); } catch (_) { /* sin foco */ } }
  else if (mzFocusOn()) mzWake();
}""")
rep("""function mzFocus(on) {
  const d = $('mzDlg'), b = $('mzFull');
  if (on === mzFocusOn()) return;
  d.classList.toggle('mz-focus', on);
  if (!on && $('mzToast')) $('mzToast').hidden = true;  /* el aviso ya se ve arriba, en su lugar */
  const t = on ? 'Salir de la pantalla completa' : 'Iniciar: pantalla completa, sin distracciones';
  b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', t); b.title = t;
  b.querySelector('svg').innerHTML = on ? MZ_I.fsOut : MZ_I.fsIn; b.querySelector('span').textContent = on ? 'Salir' : 'Iniciar';
  mzCtlFit();""", """function mzFocus(on) {                                  /* on: la práctica (pantalla completa); si no, la configuración */
  const d = $('mzDlg');
  if (on === mzFocusOn()) return;
  if (!on) { mzMenu(false); mzRateMenu(false); mzHush(); }   /* (la configuración no tiene bocina: la voz se calla) */
  d.classList.toggle('mz-focus', on);
  if (!on && $('mzToast')) $('mzToast').hidden = true;  /* el aviso ya se ve arriba, en su lugar */
  if (!on && mz.p !== 'leer' && mz.ws.length) mzStep('leer');   /* la configuración muestra el texto completo; «Iniciar» empieza en «Leer» */
  mzCtlFit();""")
rep("""    if (mzFocusOn() && !d.classList.contains('mz-calm') && e.target.closest && e.target.closest('#mzSeg, #mzTip, #mzFoot')) mzWake();""",
    """    if (mzFocusOn() && !d.classList.contains('mz-calm') && e.target.closest && e.target.closest('#mzTop, #mzFoot')) mzWake();""")
rep("""  for (const id of ['mzWake', 'mzWakeT']) $(id).addEventListener('click', () => mzWake());   /* las rayitas de abajo y de arriba */""",
    """  for (const id of ['mzWake', 'mzWakeT']) $(id).addEventListener('click', () => mzWake());   /* las rayitas de abajo y de arriba */
  $('mzExit').addEventListener('click', () => stDlgHide(d));   /* la x: cierra la práctica */
  $('mzTitle').addEventListener('click', () => { if (mz.it && !d.classList.contains('mz-editing')) pkOpen('cap', { v: mz.it.v, go: mzPick }); });   /* otro versículo */
  const mm = $('mzMenu'), mb = $('mzMenuBtn');
  mb.addEventListener('click', () => mzMenu(mm.hidden));
  mm.addEventListener('click', (e) => { if (e.target.closest && e.target.closest('button')) mzMenu(false); });
  $('mzCfg').addEventListener('click', () => mzFocus(false));   /* la configuración: la misma ventana, sin pantalla completa */
  ttsMenuKeys(mm, () => mzMenu(false), mb);
  MENUS.push(['mzMenu', () => mzMenu(false)]);         /* tocar fuera lo cierra (y ese toque no hace nada más) */""")
rep("""  $('mzPrev').addEventListener('click', () => mzGoSide(-1));
  $('mzNext').addEventListener('click', () => mzGoSide(1));
""", "")
rep("""  d.addEventListener('cancel', (e) => {                /* Esc o «atrás»: primero cierra el menú o el texto, o sale de la pantalla completa */
    if (!$('mzRates').hidden) { e.preventDefault(); mzRateMenu(false); }
    else if (!$('mzEd').hidden) { e.preventDefault(); mzEdClose(); }
    else if (mzFocusOn()) { e.preventDefault(); mzFocus(false); }
  });""", """  d.addEventListener('cancel', (e) => {                /* Esc o «atrás»: primero cierra un menú o el texto que se edita; si no, la ventana (como la x) */
    if (!$('mzRates').hidden) { e.preventDefault(); mzRateMenu(false); }
    else if (!$('mzMenu').hidden) { e.preventDefault(); mzMenu(false); }
    else if (!$('mzEd').hidden) { e.preventDefault(); mzEdClose(); }
  });""")

rep("""function mzSee(e) {                                     /* que se vea la palabra que sigue (arriba de lo fijo de abajo) */
  const r = e.getBoundingClientRect(), d = $('mzDlg').getBoundingClientRect(), f = $('mzMem').getBoundingClientRect();
  if (r.bottom > Math.min(d.bottom, f.top) - 6 || r.top < d.top + 70) { try { e.scrollIntoView({ block: 'nearest' }); } catch (_) { /* sin desplazar */ } }
}""", """function mzSee(e) {                                     /* que se vea la palabra que sigue, arriba de lo fijo de abajo (el consejo, lo de escribir y los
                                                           botones, aunque estén escondidos: al mostrarlos, nada se encima) */
  const dl = $('mzDlg'), r = e.getBoundingClientRect(), d = dl.getBoundingClientRect(), f = $('mzFoot').getBoundingClientRect();
  const lim = Math.min(d.bottom, f.top) - 8, top = d.top + 70;
  if (r.bottom > lim) dl.scrollTop += r.bottom - lim;
  else if (r.top < top) dl.scrollTop -= top - r.top;
}""")

open(out, 'w', encoding='utf-8').write(s)
print('ok', FECHA)
