"""v111: pistas de un renglón que se van solas (en lugar de los recuadros de ayuda) y barra de abajo con 4 pestañas:
Biblia, Lo mío (Estudios y Notas), Memorizar y Perfil (la foto de la cuenta; dentro, los ajustes)."""
import sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO (o repetido %d): %s' % (s.count(a), a[:90]))
    s = s.replace(a, b)
def cut(a, z, b):                       # de a (único) hasta z (el primero después), incluidos, por b
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO (o repetido %d): %s' % (s.count(a), a[:90]))
    i = s.index(a); j = s.find(z, i)
    if j < 0: sys.exit('SIN FIN: ' + z[:60])
    s = s[:i] + b + s[j + len(z):]

# ================= 1. pistas =================
# --- CSS: fuera los recuadros; la burbuja ---
cut("/* ---------- los textos de ayuda: un recuadro redondeado", "body.tips-keep .tip { padding-right: 15px; }\n",
"""/* ---------- las pistas: una burbuja de un renglón junto al gesto; se va sola (no se toca: los toques pasan) ---------- */
.hint-b { position: fixed; z-index: 95; max-width: min(340px, calc(100vw - 16px)); padding: 8px 13px; border-radius: 12px; background: var(--ink); color: var(--surface); font: 500 13.5px/1.3 var(--font-body); text-align: center; box-shadow: 0 6px 20px rgba(0, 0, 0, 0.22); pointer-events: none; animation: hintIn 0.25s ease; }
.hint-b::after { content: ""; position: absolute; left: var(--ax, 50%); width: 10px; height: 10px; border-radius: 2px; background: inherit; transform: translateX(-50%) rotate(45deg); }
.hint-b.up::after { bottom: -4px; }
.hint-b.dn::after { top: -4px; }
@keyframes hintIn { from { opacity: 0; transform: translateY(4px); } }
@media (prefers-reduced-motion: reduce) { .hint-b { animation: none; } }
/* Perfil: «Volver a ver las pistas» (un renglón como los interruptores) */
.cfg-rb { width: 100%; padding: 0; border: 0; background: none; color: var(--ink); font: inherit; text-align: left; }
.cfg-rb svg { flex: none; width: 22px; height: 22px; margin-right: 12px; fill: none; stroke: var(--ink-2); stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
.cfg-rb:focus-visible { outline: 2px solid var(--focus); outline-offset: 2px; border-radius: 8px; }
""")
# --- HTML: los tres recuadros fuera; el interruptor pasa a ser un botón ---
cut('    <div class="tip" data-tip="st">', '</button></div>\n', '')
cut('    <div class="tip" data-tip="mz">', '</button></div>\n', '')
cut('      <div class="tip" data-tip="tema">', '</button></div>\n', '')
rep("""      <label class="cfg-sw"><span><b>Mantener los mensajes de ayuda</b><small>Siempre se ven, sin la × para cerrarlos</small></span><input type="checkbox" role="switch" id="cfgTipsKeep"></label>
""", "")
rep("""<small>Al memorizar y al proyectar</small></span><input type="checkbox" role="switch" id="cfgFs"></label>
""", """<small>Al memorizar y al proyectar</small></span><input type="checkbox" role="switch" id="cfgFs"></label>
      <button type="button" class="cfg-sw cfg-rb" id="cfgHints"><span><b>Volver a ver las pistas</b></span><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M19.5 12a7.5 7.5 0 0 1-12.8 5.3"/><path d="M4.5 12a7.5 7.5 0 0 1 12.8-5.3"/><path d="M17.5 3.2v3.6h-3.6"/><path d="M6.5 20.8v-3.6h3.6"/></svg></button>
""")
# --- JS: el sistema de pistas en lugar del de los recuadros ---
cut("/* ---------- los textos de ayuda ----------", "  tipsApply();\n}\n",
"""/* ---------- las pistas ----------
   Una burbuja de un renglón junto al lugar del gesto, que se va sola (a los 6 s, o al tocar o desplazar). Sale hasta 3
   veces (una por visita) y ya no vuelve en cuanto se usa ese gesto (hintDone). Por dispositivo. En Perfil, «Volver a ver
   las pistas» las trae todas otra vez. Si encima hay otra ventana, espera a la siguiente ocasión. */
const HINT_KEY = 'conexiones-biblia-pistas', HINT_MAX = 3;
const hint = { el: null, k: '', t: 0, at: 0, seen: new Set() };
function hintsGet() { try { const o = JSON.parse(localStorage.getItem(HINT_KEY) || '{}'); return o && typeof o === 'object' && !Array.isArray(o) ? o : {}; } catch (_) { return {}; } }
function hintsPut(o) { try { if (Object.keys(o).length) localStorage.setItem(HINT_KEY, JSON.stringify(o)); else localStorage.removeItem(HINT_KEY); } catch (_) { /* sin almacenamiento: solo por ahora */ } }
function hintHide() { clearTimeout(hint.t); if (hint.el) hint.el.remove(); hint.el = null; hint.k = ''; }
function hintDone(k) {                                  /* se usó el gesto: esa pista ya no sale */
  if (hint.k === k) hintHide();
  const o = hintsGet(); if (o[k] === -1) return;
  o[k] = -1; hintsPut(o);
}
function hintShow(k, a, text, r0) {                     /* a: junto a qué; r0: el lugar exacto (si no, el de a; con dn, debajo) */
  if (hint.el || hint.seen.has(k) || !a || !a.isConnected) return false;
  const o = hintsGet(), n = +o[k] || 0; if (n < 0 || n >= HINT_MAX) return false;
  const dl = [...document.querySelectorAll('dialog[open]')], top = dl[dl.length - 1];
  if (top && !top.contains(a)) return false;            /* encima hay otra ventana */
  const r = r0 || a.getBoundingClientRect();
  if (!r0 && (!r.width || r.bottom < 0 || r.top > innerHeight)) return false;
  hint.seen.add(k); o[k] = n + 1; hintsPut(o);
  const b = el('div', 'hint-b', text); b.setAttribute('role', 'status');
  (a.closest('dialog') || document.body).append(b);     /* dentro de la ventana, para quedar encima de ella */
  const w = b.offsetWidth, h = b.offsetHeight, cx = (r.left + r.right) / 2;
  const up = !r.dn && r.top - 10 - h >= 8, y = up ? r.top - 10 - h : Math.min(innerHeight - 8 - h, r.bottom + 10);
  const x = Math.max(8, Math.min(innerWidth - 8 - w, cx - w / 2));
  b.classList.add(up ? 'up' : 'dn');
  b.style.left = Math.round(x) + 'px'; b.style.top = Math.round(y) + 'px';
  b.style.setProperty('--ax', Math.round(Math.max(14, Math.min(w - 14, cx - x))) + 'px');   /* el piquito, hacia el lugar */
  hint.el = b; hint.k = k; hint.at = performance.now(); hint.t = setTimeout(hintHide, 6000);
  return true;
}
function hintsReset() { hintHide(); hint.seen.clear(); try { localStorage.removeItem(HINT_KEY); } catch (_) { /* sin almacenamiento */ } }
let hintBibT = 0;
function hintBibSoon() {                                /* en la Biblia, un rato después de mostrar un pasaje: mantener presionado un versículo */
  clearTimeout(hintBibT);
  hintBibT = setTimeout(() => {                         /* en Lectura, tocarlo abre sus opciones; en Estudio, mantenerlo presionado lo copia */
    const [k, sel, tx] = rd.on ? ['vtap', '#listBody .rd-v[data-v]', 'Toca un versículo para ver sus opciones']
      : ['vhold', '#listBody a.lv-go, #listBody a.ls-go, #listBody .lv-vt', 'Mantén presionado un versículo para copiarlo'];
    const lim = innerHeight - ($('tabbar').offsetHeight || 0) - 8;   /* (encima de la barra de abajo) */
    for (const a of document.querySelectorAll(sel)) {
      const r = a.getClientRects()[0];
      if (r && r.width && r.top > 120 && r.top + 28 < lim) { hintShow(k, a, tx, { left: r.left, right: Math.min(r.right, r.left + 200), top: r.top, bottom: r.top + 28 }); return; }
    }
  }, 2500);
}
function wireTips() {
  try { localStorage.removeItem('conexiones-biblia-ayudas-cerradas'); localStorage.removeItem('conexiones-biblia-ayudas-fijas'); } catch (_) { /* los recuadros de antes */ }
  document.addEventListener('pointerdown', () => { if (hint.el) hintHide(); }, true);
  document.addEventListener('scroll', () => { if (hint.el && performance.now() - hint.at > 600) hintHide(); }, true);
  document.addEventListener('close', (e) => { if (hint.el && e.target.contains && e.target.contains(hint.el)) hintHide(); }, true);
  window.addEventListener('resize', () => { if (hint.el && performance.now() - hint.at > 600) hintHide(); });
  const b = document.getElementById('cfgHints');
  if (b) b.addEventListener('click', () => { hintsReset(); toast('Las pistas volverán a salir.'); });
}
""")
# --- dónde sale cada pista y cuándo se da por aprendida ---
rep("""function renderLista() {
  if (!ready) return;
""", """function renderLista() {
  if (!ready) return;
  hintBibSoon();
""")
rep("""function rdSheetOpen(v, e, span, note, o) {
""", """function rdSheetOpen(v, e, span, note, o) {
  hintDone('vtap');
""")
rep("""function copyPassage(a) {
""", """function copyPassage(a) {
  hintDone('vhold');
""")
rep("""    qClose(); setMode(on, true); renderLista();
""", """    qClose(); setMode(on, true); renderLista();
    setTimeout(() => {                                  /* el atajo: mantener presionado «Biblia» */
      const t = document.querySelector('#tabbar .tab[data-tab="biblia"]');
      if (t && !document.body.classList.contains('bars-hid')) hintShow('bibtab', t, 'Mantén presionado Biblia para cambiar de modo');
    }, 900);
""")
rep("""    if (tab) return { fn: () => { const to""", """    if (tab) return { fn: () => { hintDone('bibtab'); const to""")
rep("""    if (se && stCur && !stEditing) return { fn: () => stEditFocus(""", """    if (se && stCur && !stEditing) return { fn: () => { hintDone('stedit'); stEditFocus(""")
rep("""se.classList.contains('std-th')) };
    const b = t.closest && t.closest('button');""", """se.classList.contains('std-th')); } };
    const b = t.closest && t.closest('button');""")
rep("""  const d = $('stDlg'); stDlgShow(d); d.scrollTop = 0;
  if (edit && !x.ti.trim())""", """  const d = $('stDlg'); stDlgShow(d); d.scrollTop = 0;
  if (!edit) setTimeout(() => {                         /* la pista: mantener presionado para editar */
    if (!d.open || stCur !== x || stEditing) return;
    const de = $('stDe'), vis = (e) => { const r = e.getBoundingClientRect(); return r.width && r.top > 60 && r.bottom < innerHeight - 40; };
    const a = [...d.querySelectorAll('#stOl .std-th, #stOl .std-nt')].find(vis) || (de && de.textContent.trim() && vis(de) ? de : null);
    if (a) hintShow('stedit', a, 'Mantén presionado para editar');
  }, 800);
  if (edit && !x.ti.trim())""")
rep("""function stListOpen() { $('stLSt').textContent = ''; stListRender(); stDlgShow($('stList')); }""",
    """function stListOpen() {
  $('stLSt').textContent = ''; stListRender(); stDlgShow($('stList'));
  setTimeout(() => {                                    /* la pista: para qué es un estudio */
    const n = $('stLNew'), p = $('stLPlus'), sg = $('stList').querySelector('.lm-seg');
    if (!$('stList').open) return;
    if (n.getClientRects().length) hintShow('st', n, 'Reúne pasajes con tus notas y compártelo');
    else if (p.getClientRects().length && sg) {        /* el + de arriba: la burbuja, debajo de Estudios y Notas (sin taparlas) */
      const r = p.getBoundingClientRect(), y = sg.getBoundingClientRect().bottom;
      hintShow('st', p, 'Reúne pasajes con tus notas y compártelo', { left: r.left, right: r.right, top: y, bottom: y, dn: true });
    }
  }, 500);
}""")
rep("""function stNew(items) {
""", """function stNew(items) {
  hintDone('st');
""")
rep("""  mzListRender(); stDlgShow(d); d.scrollTop = 0;
""", """  mzListRender(); stDlgShow(d); d.scrollTop = 0;
  setTimeout(() => { const a = d.querySelector('.mzl-it'); if (a && d.open) hintShow('mz', a, 'Toca uno para practicarlo'); }, 500);
""")
rep("""function mzOpen(it, o = {}) {                            /* o.keep: lo tocado (− o +), que se queda en su lugar */
""", """function mzOpen(it, o = {}) {                            /* o.keep: lo tocado (− o +), que se queda en su lugar */
  hintDone('mz');
""")
rep("""function mzCalm(on) { $('mzDlg').classList.toggle('mz-calm', !!on); }""",
    """function mzCalm(on) { $('mzDlg').classList.toggle('mz-calm', !!on); if (on) mzSwipeHint(); }
function mzSwipeHint() {                                /* en el teléfono: deslizar desde abajo trae los controles */
  if (!matchMedia('(pointer: coarse)').matches || !mzFocusOn()) return;
  setTimeout(() => {
    const d = $('mzDlg'), y = innerHeight - 30;
    if (d.open && d.classList.contains('mz-calm')) hintShow('mzswipe', d, 'Desliza hacia arriba para ver los controles', { left: innerWidth / 2, right: innerWidth / 2, top: y, bottom: y });
  }, 500);
}""")
rep("""    if (dy >= 24 && dy > dx) { sw.on = false; sw.t = Date.now(); if""", """    if (dy >= 24 && dy > dx) { sw.on = false; sw.t = Date.now(); hintDone('mzswipe'); if""")
cut("""  box.append(ws, tipBox('og', 'Cómo leer el interlineal',""", """'og-tip'));\n""",
    """  box.append(ws);
  setTimeout(() => { const a = ws.querySelector('.og-w'); if (a) hintShow('og', a, 'Toca una palabra para ver su significado'); }, 600);
""")
rep("""  const ow = t.closest('.og-w'); if (ow) { ogShow(""", """  const ow = t.closest('.og-w'); if (ow) { hintDone('og'); ogShow(""")
rep("""const holdLink = (fn) => async () => { const u""", """const holdLink = (fn) => async () => { hintDone('share'); const u""")
rep("""  document.addEventListener('click', (e) => { if (holdDone) { holdDone = false;""",
    """  document.addEventListener('click', (e) => {            /* un toque en Compartir: la pista de la pulsación larga */
    if (holdDone) return;
    const b = e.target.closest && e.target.closest('button'); if (!b || !b.hold) return;
    setTimeout(() => hintShow('share', b, 'Mantén presionado para copiar solo el enlace'), 1200);
  }, true);
  document.addEventListener('click', (e) => { if (holdDone) { holdDone = false;""")

# ================= 2. la barra de abajo: 4 pestañas =================
a = s.index('<nav class="tabbar" id="tabbar"'); z = s.index('</nav>', a) + len('</nav>')
if s.count('<nav class="tabbar" id="tabbar"') != 1: sys.exit('nav')
old = s[a:z]
bib = old[:old.index('<button type="button" class="tab" data-tab="mk">')]
mzs = old.index('<button type="button" class="tab" data-tab="mz">'); mze = old.index('</button>', mzs) + len('</button>')
mzb = old[mzs:mze]
acs = old.index('<span class="tab-ac"'); ace = old.index('</span></span></span>', acs) + len('</span></span>')
acb = old[acs:ace]
nav = (bib
  + '<button type="button" class="tab" data-tab="mio"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 3.5h11v17l-5.5-4-5.5 4z"/></svg><span>Lo mío</span></button>'
  + mzb
  + '<button type="button" class="tab tab-cfg" data-tab="cfg" aria-label="Perfil"><span class="cfg-ic"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9.3"/><circle cx="12" cy="10" r="3.3"/><path d="M6.1 18.7c1.3-2.3 3.5-3.6 5.9-3.6s4.6 1.3 5.9 3.6"/></svg>'
  + acb + '</span><span>Perfil</span></button></nav>')
s = s[:a] + nav + s[z:]
# CSS: 4 columnas iguales; en Perfil, la foto ocupa el ícono
rep("""@media (min-width: 900px) { body.bars-hid #tabbar { transform: translate(-50%, calc(100% + 2px)); } }
""", """@media (min-width: 900px) { body.bars-hid #tabbar { transform: translate(-50%, calc(100% + 2px)); } }
/* ---------- v111: 4 pestañas de una palabra (Biblia, Lo mío, Memorizar y Perfil); en Perfil, la foto o la inicial de la
   cuenta ocupa el ícono (sin sesión, la silueta) ---------- */
.tabbar { grid-template-columns: repeat(4, minmax(0, 1fr)); }
@media (max-width: 374px) { .tabbar { grid-template-columns: repeat(4, minmax(0, 1fr)); } }
.tab-cfg .cfg-ic { width: 24px; height: 24px; margin-top: 0; }   /* del tamaño de los otros íconos: los nombres, a la misma altura */
.tab.tab-cfg .cfg-ic > svg { width: 24px; height: 24px; }
.tab-cfg .tab-ac { top: 1px; right: auto; left: 1px; width: 22px; height: 22px; }
.tab-cfg .tab-ac:not(.in) { display: none; }
.tab-cfg .tab-ac:not(.sync):not(.err) { box-shadow: none; }
.tab-cfg[aria-current="page"] .tab-ac.in:not(.sync):not(.err) { box-shadow: 0 0 0 1px var(--tab-bg), 0 0 0 2.5px var(--ink); }
.tab-cfg .tab-ac .ac-ini { font-size: 11.5px; }
/* Lo mío: Estudios y Notas, dos pestañas debajo del título (la de la ventana abierta, subrayada) */
.src-head:has(.lm-seg) { flex-wrap: wrap; row-gap: 4px; padding-bottom: 0; }
.lm-seg { order: 9; flex: 1 0 100%; display: flex; }
.lm-seg button { flex: 1 1 0; padding: 9px 0 10px; border: 0; border-bottom: 2px solid transparent; background: none; color: var(--ink-2); font: 600 15px/1.2 var(--font-body); cursor: pointer; -webkit-tap-highlight-color: transparent; }
.lm-seg button[aria-selected="true"] { border-bottom-color: var(--ink); color: var(--ink); }
.lm-seg button:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }
""")
SEG = lambda k: ('\n    <div class="lm-seg" role="tablist" aria-label="Lo mío"><button type="button" role="tab" data-lm="st" aria-selected="%s">Estudios</button><button type="button" role="tab" data-lm="mk" aria-selected="%s">Notas</button></div>'
                 % (str(k == 'st').lower(), str(k == 'mk').lower()))
rep("""    <h2 id="stLTitle">Mis estudios</h2>""", """    <h2 id="stLTitle">Lo mío</h2>""" + SEG('st'))
rep("""    <h2 id="mkTitle">Mis notas y marcadores</h2>""", """    <h2 id="mkTitle">Lo mío</h2>""" + SEG('mk'))
# JS: «Lo mío» abre la última que se usó; las dos pestañas de arriba cambian entre ellas
rep("""function tabGo(k) {
""", """const LM_KEY = 'conexiones-biblia-lo-mio';            /* 'st' (Estudios, si no) o 'mk' (Notas): la última que se vio */
const tabOf = (k) => (k === 'mk' || k === 'st' ? 'mio' : k);
function lmLast() { try { return localStorage.getItem(LM_KEY) === 'mk' ? 'mk' : 'st'; } catch (_) { return 'st'; } }
function lmGo(k) {
  try { localStorage.setItem(LM_KEY, k); } catch (_) { /* sin almacenamiento */ }
  const o = k === 'mk' ? 'st' : 'mk';
  if (!$(TABS[k][0]).open) TABS[k][2]();
  if ($(TABS[o][0]).open) $(TABS[o][1]).click();       /* la otra se cierra (como su ×), ya debajo de la nueva */
  const f = $(TABS[k][0]).querySelector('.lm-seg [aria-selected="true"]'); if (f) try { f.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
}
function tabGo(k) {
  if (k === 'mio') { if ($('stList').open || $('mkList').open) return; k = lmLast(); }   /* ya en Lo mío: nada */
""")
rep("""  const k = Object.keys(TABS).find((kk) => $(TABS[kk][0]).open && !$(TABS[kk][0]).classList.contains('ask')) || 'biblia';""",
    """  const k = tabOf(Object.keys(TABS).find((kk) => $(TABS[kk][0]).open && !$(TABS[kk][0]).classList.contains('ask')) || 'biblia');""")
rep("""    for (const b of c.querySelectorAll('.tab')) { if (b.dataset.tab === k)""", """    for (const b of c.querySelectorAll('.tab')) { if (b.dataset.tab === tabOf(k))""")
rep("""  document.addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('.tab[data-tab]'); if (b) tabGo(b.dataset.tab); });""",
    """  document.addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('.tab[data-tab]'); if (b) tabGo(b.dataset.tab); });
  document.addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('.lm-seg [data-lm]'); if (b && b.getAttribute('aria-selected') !== 'true') lmGo(b.dataset.lm); });""")
rep("""const TABS = { mk:""", """const TABS = { mk:""")   # (las ventanas siguen siendo las mismas)
rep("""/* ---------- abajo: las secciones (Biblia, Notas y marcadores, Mis estudios y Memorizar) y, a la derecha, el engrane ----------
   Notas y marcadores, Mis estudios, Memorizar y la configuración abren su ventana (en el teléfono, a toda la pantalla, con
   la misma barra abajo); Biblia la cierra. En Memorizar, cuántos hay para repasar hoy; en el engrane, la cuenta. */""",
    """/* ---------- abajo: Biblia, Lo mío, Memorizar y Perfil ----------
   Lo mío (Estudios y Notas: dos ventanas con dos pestañas arriba para pasar de una a otra), Memorizar y Perfil (los
   ajustes) abren su ventana (en el teléfono, a toda la pantalla, con la misma barra abajo); Biblia la cierra. En
   Memorizar, cuántos hay para repasar hoy; en Perfil, la foto de la cuenta. */""")
# Perfil: el nombre
rep("""    <h2 id="acTitle" tabindex="-1">Mis ajustes</h2>""", """    <h2 id="acTitle" tabindex="-1">Perfil</h2>""")
rep("""  t.setAttribute('aria-label', 'Mis ajustes' + (!FB_ON""", """  t.setAttribute('aria-label', 'Perfil' + (!FB_ON""")
rep("""  $('acTitle').textContent = ask ? 'Inicia sesión' : 'Mis ajustes';""", """  $('acTitle').textContent = ask ? 'Inicia sesión' : 'Perfil';""")
rep("""$('acTitle').textContent = 'Mis ajustes'; $('acLater').hidden = true; });""", """$('acTitle').textContent = 'Perfil'; $('acLater').hidden = true; });""")
rep("""Si tampoco la quieres ahí, apágala en Mis ajustes.'],""", """Si tampoco la quieres ahí, apágala en Perfil.'],""")

# ================= versión y novedades =================
rep("""  version: 110, fecha: '10 de diciembre de 2026',""", """  version: 111, fecha: '10 de diciembre de 2026',""")
rep("""  consejos: [
""", """  consejos: [
    ['Abajo, 4 pestañas:', ' Biblia, Lo mío (tus estudios y tus notas, con dos pestañas arriba para pasar de uno a otro), Memorizar y Perfil, con tu foto; dentro de Perfil están los ajustes.'],
    ['Pistas:', ' en lugar de los recuadros de ayuda, una burbuja pequeña junto a cada gesto; se va sola y ya no sale cuando lo usas. Para verlas otra vez, en Perfil toca «Volver a ver las pistas».'],
""")

# ---- textos que mencionaban el engrane ----
s2 = s.replace('(en la configuración: el engrane, abajo a la derecha)', '(en Perfil, abajo a la derecha)')
if s2.count('(el engrane, abajo a la derecha)') != 2: sys.exit('engrane')
s = s2.replace('(el engrane, abajo a la derecha)', '(Perfil, abajo a la derecha)')
open(F, 'w', encoding='utf-8').write(s)
print('ok')
