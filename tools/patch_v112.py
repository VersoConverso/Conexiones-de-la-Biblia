"""v112: interfaz más limpia.
Barra de abajo solo con íconos (más grandes; Memorizar con una medalla) y Biblia que, ya en la Biblia, cambia entre
Lectura y Estudio. Arriba, solo el buscador (relleno gris, con libro, capítulo y versículo); al bajar se recoge a la
derecha en una lupa, junto con la barra de abajo. Lectura: el ⋮ arriba a la derecha, el capítulo en una franja encima de
la barra de abajo (baja hasta la orilla cuando la barra se esconde), deslizar a un lado cambia de capítulo, doble toque
marca el versículo y la voz pasa al ⋮. Editar el estudio sin etiquetas ni bordes; tocar una cita muestra su texto y
mantenerla presionada la cambia. Memorizar: punto de color por etapa, deslizar a la izquierda para quitar y «Repasar»
flotante. Botones sin contorno."""
import sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    if s.count(a) != n: sys.exit('NO ENCONTRADO (o repetido %d): %s' % (s.count(a), a[:90]))
    s = s.replace(a, b)
def cut(a, z, b):                       # de a (único) hasta z (el primero después), incluidos, por b
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO (o repetido %d): %s' % (s.count(a), a[:90]))
    i = s.index(a); j = s.find(z, i)
    if j < 0: sys.exit('SIN FIN: ' + z[:60])
    s = s[:i] + b + s[j + len(z):]

MEDAL = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M5 4a1.4 1.4 0 0 1 1.4-1.4h11.2A1.4 1.4 0 0 1 19 4v2.9l-5.9 4.6a1.8 1.8 0 0 1-2.2 0L5 6.9z"/><path d="M9.5 2.6v7M14.5 2.6v7"/><path d="M12 11.7l1.53 3.29 3.6.43-2.66 2.47.7 3.56L12 19.69l-3.17 1.76.7-3.56-2.66-2.47 3.6-.43z"/></svg>'
DOTS = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="5" r="1.9"/><circle cx="12" cy="12" r="1.9"/><circle cx="12" cy="19" r="1.9"/></svg>'
SPK = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path class="f" d="M4 9.5h3.5L12 6v12l-4.5-3.5H4z"/><path d="M15.5 9.5a3.5 3.5 0 0 1 0 5"/><path d="M18 7a7 7 0 0 1 0 10"/></svg>'
CHV = lambda d: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="%s"/></svg>' % d

# ================= HTML =================
# --- arriba: sin el ícono ni el nombre; solo el buscador (y, en Lectura, el ⋮ a su derecha) ---
cut('      <div class="tb-head">\n', '</h1></div>\n      </div>\n', '')
rep("""            <div class="recent" id="recent" role="group" aria-label="Búsquedas recientes" hidden></div>
          </div>
""", """            <div class="recent" id="recent" role="group" aria-label="Búsquedas recientes" hidden></div>
          </div>
          <span class="menu tb-menu" id="tbMenuBox" hidden><button class="btn" type="button" id="tbMenuBtn" aria-haspopup="menu" aria-expanded="false" aria-controls="lsMenu" aria-label="Más opciones" title="Más opciones">""" + DOTS + """</button></span>
""")
# --- el ⋮: «Escuchar» (la bocina de Lectura pasa aquí) ---
rep('                  <button type="button" role="menuitem" id="lsProj">',
    '                  <button type="button" role="menuitem" id="lsListenMi" hidden>' + SPK + '<span>Escuchar</span></button>\n                  <button type="button" role="menuitem" id="lsProj">')
# --- abajo: solo íconos; Memorizar con la medalla ---
rep('<button type="button" class="tab" data-tab="biblia" aria-current="page">', '<button type="button" class="tab" data-tab="biblia" aria-current="page" aria-label="Biblia" title="Biblia">')
rep('<span>Biblia</span></button><button type="button" class="tab" data-tab="mio">', '</button><button type="button" class="tab" data-tab="mio" aria-label="Lo mío" title="Lo mío">')
rep('<span>Lo mío</span></button><button type="button" class="tab" data-tab="mz">', '</button><button type="button" class="tab" data-tab="mz" aria-label="Memorizar" title="Memorizar">')
cut('<button type="button" class="tab" data-tab="mz" aria-label="Memorizar" title="Memorizar"><svg', '<span>Memorizar</span><b class="tab-n" hidden></b></button>',
    '<button type="button" class="tab" data-tab="mz" aria-label="Memorizar" title="Memorizar">' + MEDAL + '<b class="tab-n" hidden></b></button>')
rep('<button type="button" class="tab tab-cfg" data-tab="cfg" aria-label="Perfil">', '<button type="button" class="tab tab-cfg" data-tab="cfg" aria-label="Perfil" title="Perfil">')
rep('<span class="ac-ini"></span></span></span><span>Perfil</span></button></nav>\n',
    '<span class="ac-ini"></span></span></span></button></nav>\n'
    '<div class="rd-chap" id="rdChap" hidden><button class="rdc-nav" type="button" id="rdcPrev" aria-label="Capítulo anterior">' + CHV('M14.5 6l-6 6 6 6') + '</button>'
    '<button class="rdc-t" type="button" id="rdcT" aria-haspopup="dialog" title="Elegir otro libro, capítulo o versículo"><span id="rdcL"></span>' + CHV('M7 10l5 5 5-5') + '</button>'
    '<button class="rdc-nav" type="button" id="rdcNext" aria-label="Capítulo siguiente">' + CHV('M9.5 6l6 6-6 6') + '</button></div>\n')
# --- Editar el estudio: el cesto solo ---
rep('<button class="btn std-del" type="button" id="stDel">Eliminar estudio</button>',
    '<button class="btn std-del" type="button" id="stDel" aria-label="Eliminar estudio" title="Eliminar estudio"><svg class="tri" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4.5 7h15"/><path d="M9.5 7V4.5h5V7"/><path d="M6.5 7l1 12.5h9l1-12.5"/><path d="M10.5 11v5M13.5 11v5"/></svg></button>')
rep('<input id="stTi" maxlength="120" placeholder="Ej.: La segunda venida de Cristo" autocomplete="off">',
    '<input id="stTi" maxlength="120" placeholder="Título del estudio" aria-label="Título del estudio" autocomplete="off">')
rep('<textarea id="stDeIn" rows="2" maxlength="2000" placeholder="De qué trata, para quién es…"></textarea>',
    '<textarea id="stDeIn" rows="1" maxlength="2000" placeholder="De qué trata, para quién es…" aria-label="Descripción (opcional)"></textarea>')
# --- Memorizar ---
rep('<h2 id="mzLTitle">Mis versículos de memoria</h2>', '<h2 id="mzLTitle">Memorizar</h2>')
s = s.replace('«Mis versículos de memoria»', '«Memorizar»')

# ================= CSS =================
CSS = r"""
/* ================= v112: más limpio ================= */
/* ---- abajo: solo íconos, un poco más grandes; la pestaña actual, más oscura y con el trazo más grueso ---- */
.tab { min-height: 52px; gap: 0; }
.tab svg { width: 28px; height: 28px; stroke-width: 1.7; }
.tab[aria-current="page"] { --tab-bg: var(--surface); background: none; color: var(--ink); }
.tab[aria-current="page"] > svg, .tab[aria-current="page"] .cfg-ic > svg { stroke-width: 2.2; }
@media (hover: hover) { .tab:hover { background: var(--grid); } }
.tab-cfg .cfg-ic, .tab.tab-cfg .cfg-ic > svg { width: 28px; height: 28px; }
.tab-cfg .tab-ac { top: 1px; left: 1px; width: 26px; height: 26px; }
.tab-n { top: 3px; left: calc(50% + 8px); }
/* ---- arriba: solo el buscador, relleno gris y sin borde ---- */
.tb-top { padding-top: calc(10px + env(safe-area-inset-top, 0px)); padding-bottom: 8px; }
.tb-top::after { display: none; }
.toolbar .jumpbox #jump { border: 0; border-radius: 999px; background: var(--grid); }
.toolbar .jumpbox #jump:focus { outline: 2px solid var(--focus); outline-offset: 0; }
.toolbar .jbook, .toolbar .jgo, .toolbar .jclear { border-radius: 50%; }
.toolbar .jbook:hover, .toolbar .jgo:hover { background: var(--axis); }
.jumprow { align-items: center; }
.tb-menu { flex: none; }
.tb-menu[hidden], body:not(.rd-on) .tb-menu, .toolbar.flot .tb-menu { display: none; }
.tb-menu > .btn { display: grid; place-items: center; width: 36px; height: 44px; padding: 0; border: 0; border-radius: 10px; background: none; }
.tb-menu > .btn svg { width: 20px; height: 20px; fill: currentColor; }
.tb-menu > .btn[aria-expanded="true"] { background: var(--grid); }
#tbMenuBox { position: relative; z-index: 60; }        /* el menú, encima de la franja del capítulo y de la barra de abajo */
#tbMenuBox .menu-pop, body.rd-on #rdMenuBox .menu-pop { max-height: calc(100vh - 124px - var(--tabh)); max-height: calc(100dvh - 124px - var(--tabh)); overflow-y: auto; overscroll-behavior: contain; }
/* Lectura | Estudio: dos palabras subrayadas, sin recuadro */
.tb-nav { padding-top: 4px; }
.tb-nav .seg { display: flex; gap: 24px; max-width: none; padding: 0; border-radius: 0; background: none; border-bottom: 1px solid var(--grid); }
.tb-nav .seg button { flex: none; height: 40px; margin-bottom: -1px; padding: 0 2px; border-radius: 0; border-bottom: 2px solid transparent; background: none; box-shadow: none; font-size: 15px; }
.tb-nav #modeSeg button[aria-pressed="true"] { background: none; box-shadow: none; border-bottom-color: var(--ink); }
.tb-nav .seg button:focus-visible { outline-offset: 2px; }
/* ---- botones de íconos sin contorno ---- */
.ls-tools .btn, .rd-run-b .btn, .st-bar .btn, .src-x { border-color: transparent; background: none; }
.ls-tools .btn:hover, .rd-run-b .btn:hover, .st-bar .btn:hover, .src-x:hover { background: var(--grid); }
#lsMenuBtn[aria-expanded="true"], #rdMenuBtn[aria-expanded="true"] { background: var(--grid); }
/* ---- la barra al bajar: el buscador en una píldora gris (la lupa a la derecha) y el ⋮; al esconderse la barra de abajo,
   la píldora se recoge hacia la derecha y queda solo la lupa, en un círculo ---- */
.rd-run { gap: 6px; padding: 0 12px; border-bottom: 0; box-shadow: 0 1px 0 var(--grid); transition: transform 0.22s ease, background-color 0.22s ease, box-shadow 0.22s ease; }
.rd-run-q { justify-content: space-between; gap: 8px; height: 40px; margin: 0; padding: 0 10px 0 16px; border-radius: 999px; background: var(--grid); clip-path: inset(0 0 0 0 round 999px); transition: clip-path 0.25s ease, transform 0.25s ease, background-color 0.25s ease; }
.rd-run-q:hover { background: var(--grid); }
.rd-run-q svg { order: 2; width: 20px; height: 20px; stroke: var(--ink); }
.rd-run-t { transition: opacity 0.15s ease; }
.rd-run-b { transition: opacity 0.18s ease, visibility 0.18s; }
body.rd-on .rd-run-b > .btn { display: none; }        /* en Lectura: ni flechas (se desliza) ni bocina (está en el ⋮) */
body.bars-hid .rd-run { background: transparent; box-shadow: none; pointer-events: none; filter: drop-shadow(0 2px 6px rgba(0, 0, 0, 0.22)); }
body.bars-hid .rd-run-b { opacity: 0; visibility: hidden; }
body.bars-hid .rd-run-t { opacity: 0; }
body.bars-hid .rd-run-q { pointer-events: auto; background: var(--surface); clip-path: inset(0 0 0 calc(100% - 40px) round 999px); transform: translateX(var(--rbw, 0px)); }
@media (prefers-reduced-motion: reduce) { .rd-run-q, .rd-chap { transition: none; } }
/* ---- Lectura: el título del capítulo y sus botones, fuera; el capítulo, en una franja encima de la barra de abajo ---- */
body.rd-on #resCard .ls-top { display: none; }
body.rd-on #resCard .ls-head { padding-top: 4px; }
.rd-chap { position: fixed; left: 0; right: 0; bottom: 0; z-index: 57; display: flex; align-items: center; justify-content: center; gap: 8px; height: calc(42px + env(safe-area-inset-bottom, 0px)); padding: 0 8px env(safe-area-inset-bottom, 0px); background: var(--surface); border-top: 1px solid var(--grid); transform: translateY(calc(env(safe-area-inset-bottom, 0px) - var(--tabh))); transition: transform 0.22s ease; }
.rd-chap[hidden], body.tts-on .rd-chap, body.kb-open .rd-chap { display: none; }
body.bars-hid .rd-chap { transform: none; }          /* la barra de abajo se esconde: la franja baja hasta la orilla */
@media (min-width: 900px) { .rd-chap { width: 560px; margin: 0 auto; border: 1px solid var(--border); border-bottom: 0; } }
.rdc-t { display: inline-flex; align-items: center; gap: 4px; min-width: 0; height: 36px; padding: 0 12px; border: 0; border-radius: 999px; background: none; color: var(--ink); font: 600 17px/1 var(--font-display); cursor: pointer; }
.rdc-t span { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.rdc-t svg { flex: none; width: 16px; height: 16px; fill: none; stroke: var(--ink-2); stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.rdc-nav { flex: none; display: grid; place-items: center; width: 36px; height: 36px; padding: 0; border: 0; border-radius: 50%; background: none; color: var(--ink-2); cursor: pointer; }
.rdc-nav svg { width: 20px; height: 20px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.rdc-nav:disabled { opacity: 0.3; cursor: default; }
.rdc-nav[hidden] { display: grid; visibility: hidden; }
@media (pointer: coarse) { .rdc-nav { visibility: hidden; } }   /* en el teléfono se desliza */
@media (hover: hover) { .rdc-t:hover, .rdc-nav:hover:not(:disabled) { background: var(--grid); } }
.rdc-t:focus-visible, .rdc-nav:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }
body.rd-on:not(.tts-on) .wrap { padding-bottom: calc(86px + var(--tabh) + var(--tail, 0px)); }
body.rdc-on:not(.tts-on) .toast { bottom: calc(60px + max(var(--tabv), env(safe-area-inset-bottom, 0px))); }
body.rd-on:not(.zoomed) #listBody { touch-action: pan-y pinch-zoom; }   /* deslizar a un lado es del capítulo (no del navegador), sin acercar con doble toque (es el marcador); con la página acercada, el dedo la mueve */
/* doble toque: el marcador */
.mk-pop { position: fixed; z-index: 90; display: grid; place-items: center; width: 64px; height: 64px; margin: -32px 0 0 -32px; border-radius: 50%; background: var(--mkc-amarillo); color: #ffffff; pointer-events: none; animation: mkPop 0.75s ease forwards; }
.mk-pop svg { width: 28px; height: 28px; fill: currentColor; }
@keyframes mkPop { 0% { opacity: 0; transform: scale(0.4); } 25% { opacity: 1; transform: scale(1.08); } 60% { opacity: 1; transform: scale(1); } 100% { opacity: 0; transform: scale(1); } }
/* ---- Editar el estudio: sin etiquetas ni cuadros con borde; un solo botón relleno ---- */
#stEditBox .std-lb, #stEditBox > h3 { display: none; }
#stEditBox #stTi { width: 100%; height: auto; padding: 2px 0; border: 0; border-radius: 0; background: none; font: 700 24px/1.25 var(--font-display); }
#stEditBox #stDeIn { width: 100%; min-height: 0; margin-top: 2px; padding: 2px 0 12px; border: 0; border-bottom: 1px solid var(--grid); border-radius: 0; background: none; color: var(--ink); font-size: 15px; resize: none; }
#stEditBox .std-qin { height: 36px; padding: 0 4px; border: 0; border-radius: 6px; background: none; font-size: 16px; }
#stEditBox .std-nin { border: 0; border-radius: 10px; background: var(--grid); background: color-mix(in srgb, var(--grid) 60%, var(--surface)); resize: none; }
#stEditBox #stTi:focus, #stEditBox #stDeIn:focus, #stEditBox .std-qin:focus, #stEditBox .std-nin:focus { outline: 2px solid var(--focus); outline-offset: 1px; }
#stEditBox #stAddIn { border: 0; border-radius: 999px; background: var(--grid); background: color-mix(in srgb, var(--grid) 60%, var(--surface)); }
#stEditBox .std-more { height: 32px; padding: 0 6px; border: 0; color: var(--ink-2); font-weight: 500; }
#stEditBox .std-foot { border-top: 0; }
.btn.std-del, .btn.std-del:hover { display: inline-grid; place-items: center; width: 42px; padding: 0; border-color: transparent; background: none; }
.btn.std-del:hover { background: var(--danger-bg); }
.btn.std-del svg { width: 22px; height: 22px; fill: none; stroke: currentColor; stroke-width: 1.9; stroke-linecap: round; stroke-linejoin: round; }
.btn.std-del.sure, .btn.std-del.sure:hover { width: auto; padding: 0 14px; }
#stDone { padding: 0 24px; border-radius: 999px; }
/* ---- Memorizar: la etapa, un punto de color; deslizar a la izquierda para quitar; «Repasar», flotante ---- */
.mz-dot { display: inline-block; flex: none; width: 9px; height: 9px; margin: 0 8px 1px 0; border-radius: 50%; vertical-align: middle; background: var(--axis); }
.mz-dot-nuevo { background: none; box-shadow: inset 0 0 0 1.5px var(--ink-2); }
.mz-dot-apr { background: var(--mkc-amarillo); }
.mz-dot-rep { background: var(--mkc-morado); }
.mz-dot-mem { background: var(--mkc-verde); }
.mz-dot-pausa { background: var(--axis); }
.src-body .mzl-bk { display: none; }
.src-body .mzl-list > li.mzl-sw { position: relative; overflow: hidden; touch-action: pan-y; }
.mzl-sw > .mzl-it, .mzl-sw > .row-mb { transform: translateX(var(--sx, 0px)); }
.mzl-sw.sw-anim > .mzl-it, .mzl-sw.sw-anim > .row-mb, .mzl-sw.sw-anim > .mzl-del { transition: transform 0.2s ease, width 0.2s ease; }
.mzl-del { position: absolute; top: 0; right: 0; bottom: 0; z-index: 1; display: grid; place-items: center; width: max(0px, calc(-1 * var(--sx, 0px))); padding: 0; overflow: hidden; border: 0; background: var(--danger); color: #ffffff; cursor: pointer; }
.mzl-del svg { flex: none; width: 24px; height: 24px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.mzl-sw:not(.sw-on) > .mzl-del { visibility: hidden; }
#mzGo { position: sticky; bottom: 16px; z-index: 3; width: max-content; height: 52px; margin: 18px 0 0 auto; padding: 0 22px; border-radius: 999px; box-shadow: 0 6px 18px rgba(0, 0, 0, 0.25); font-size: 16px; }
@media (max-width: 640px) { #mzGo { position: fixed; right: calc(16px + env(safe-area-inset-right, 0px)); bottom: calc(16px + var(--tabh)); margin: 0; } .mzl .src-body { padding-bottom: 84px; } }
"""
rep('\n</style>\n', '\n' + CSS + '</style>\n')

# ================= JS =================
# --- abajo: Biblia, ya en la Biblia, cambia entre Lectura y Estudio (ya no sube al principio) ---
rep("""  if (k === 'biblia' && !was && !document.querySelector('dialog[open]'))      /* ya en la Biblia: al principio */
    window.scrollTo({ top: 0, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
""", """  if (k === 'biblia' && !was && !document.querySelector('dialog[open]')) bibToggle();   /* ya en la Biblia: Lectura ⇄ Estudio */
""")
rep("""function tabCur() {""", """function bibToggle() {                                /* cambia entre Lectura y Estudio, en el mismo pasaje */
  hintDone('bibtab');
  const b = document.querySelector('#modeSeg button[data-mode="' + (rd.on ? 'estudio' : 'lectura') + '"]'); if (!b) return;
  b.click(); toast('Ahora en ' + (rd.on ? 'Lectura' : 'Estudio') + '.');
}
function tabCur() {""")
rep("""    const tab = t.closest && t.closest('.tab[data-tab="biblia"]');
    if (tab) return { fn: () => { hintDone('bibtab'); const to = rd.on ? 'Estudio' : 'Lectura'; const b = document.querySelector('#modeSeg button[data-mode="' + (rd.on ? 'estudio' : 'lectura') + '"]'); if (b) b.click(); toast('Ahora en ' + to + '.'); } };
""", "")
rep("hintShow('bibtab', t, 'Mantén presionado Biblia para cambiar de modo')", "hintShow('bibtab', t, 'Toca Biblia para cambiar entre Lectura y Estudio')")
rep("""    setTimeout(() => {                                  /* el atajo: mantener presionado «Biblia» */""",
    """    setTimeout(() => {                                  /* el atajo: tocar «Biblia» (ya en la Biblia) */""")

# --- el ⋮ de arriba (Lectura) y «Escuchar» en el menú ---
rep("""    menuSrc = src === 'bar' ? 'bar' : 'head';
    const box = menuSrc === 'bar' ? $('rdMenuBox') : b.parentElement;""",
"""    menuSrc = src === 'bar' ? 'bar' : src === 'tb' ? 'tb' : 'head';
    const box = menuSrc === 'bar' ? $('rdMenuBox') : menuSrc === 'tb' ? $('tbMenuBox') : b.parentElement;""")
rep("""  b.setAttribute('aria-expanded', String(open && menuSrc === 'head')); rb.setAttribute('aria-expanded', String(open && menuSrc === 'bar'));""",
"""  b.setAttribute('aria-expanded', String(open && menuSrc === 'head')); rb.setAttribute('aria-expanded', String(open && menuSrc === 'bar'));
  $('tbMenuBtn').setAttribute('aria-expanded', String(open && menuSrc === 'tb'));""")
rep("""  rb.addEventListener('click', (e) => setMenu(m.hidden || menuSrc !== 'bar', e.detail === 0, 'bar'));""",
"""  rb.addEventListener('click', (e) => setMenu(m.hidden || menuSrc !== 'bar', e.detail === 0, 'bar'));
  const tb = $('tbMenuBtn');
  tb.addEventListener('click', (e) => setMenu(m.hidden || menuSrc !== 'tb', e.detail === 0, 'tb'));
  tb.addEventListener('keydown', (e) => { if (e.key === 'ArrowDown' && !m.hidden) { e.preventDefault(); const f = m.querySelector('button:not(:disabled):not([hidden])'); if (f) f.focus(); } });
  $('lsListenMi').addEventListener('click', () => { if (TTS.state !== 'off') ttsStop(); else rdRunListen(); });""")
rep("""    else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); setMenu(false); (menuSrc === 'bar' ? rb : b).focus(); }""",
"""    else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); setMenu(false); (menuSrc === 'bar' ? rb : menuSrc === 'tb' ? $('tbMenuBtn') : b).focus(); }""")
rep("""  $('lsStAdd').hidden = words || !pas.blocks.length;""",
"""  $('lsStAdd').hidden = words || !pas.blocks.length;
  { const mi = $('lsListenMi'); mi.hidden = !rd.on || $('lsListen').hidden; mi.querySelector('span').textContent = TTS.state !== 'off' ? 'Detener la voz' : 'Escuchar'; }""")

# --- la barra al bajar: cuánto se corre la lupa al recogerse; la franja del capítulo ---
rep("""function rdRunSync() {
  const run = $('rdRun'),""", """function rdRunSync() {
  rdChapSync();
  const run = $('rdRun'),""")
rep("""  const L = $('lsListen'); $('rdListen').hidden = L.hidden; $('rdListen').setAttribute('aria-pressed', L.getAttribute('aria-pressed') || 'false');
  rdRunLabel();
}""", """  const L = $('lsListen'); $('rdListen').hidden = L.hidden; $('rdListen').setAttribute('aria-pressed', L.getAttribute('aria-pressed') || 'false');
  const rb = run.querySelector('.rd-run-b'); run.style.setProperty('--rbw', (rb.offsetWidth ? rb.offsetWidth + 6 : 0) + 'px');   /* al recogerse, la lupa va hasta la orilla */
  rdRunLabel();
}
/* Lectura: el capítulo que se lee, en la franja de abajo (tocarlo: los libros; ‹ ›, con ratón) */
function rdChapSync() {
  const s = $('rdChap'); if (!s) return;
  $('tbMenuBox').hidden = $('lsMenuBtn').hidden || $('resCard').hidden;
  const on = rd.on && !$('resCard').hidden && pkHas() && !!$('listBody').querySelector('.rd-v');
  if (s.hidden === on) s.hidden = !on;
  document.body.classList.toggle('rdc-on', on);
  if (!on) return;
  const cur = rdRunCur(), v = cur ? +cur.dataset.v : pas.blocks[0].v0, t = chapterName(verseChap[v]);
  if ($('rdcL').textContent !== t) { $('rdcL').textContent = t; $('rdcT').setAttribute('aria-label', t + ': elegir otro libro, capítulo o versículo'); }
  const nh = $('chNav').hidden;
  for (const [a, b] of [['rdcPrev', 'prev'], ['rdcNext', 'next']]) {
    const x = $(a), y = $(b);
    x.hidden = nh; x.disabled = y.disabled; x.setAttribute('aria-label', y.getAttribute('aria-label') || ''); x.title = y.getAttribute('aria-label') || '';
  }
}""")
rep("""if (was !== rd.headSeen) rdRunSync(); else if (!$('rdRun').hidden) rdRunLabel(); pinSync(); lastQ(); });""",
    """if (was !== rd.headSeen) rdRunSync(); else { if (!$('rdRun').hidden) rdRunLabel(); rdChapSync(); } pinSync(); lastQ(); });""")
rep("""  $('rdListen').addEventListener('click', rdRunListen);
""", """  $('rdListen').addEventListener('click', rdRunListen);
  $('rdcT').addEventListener('click', () => { if (pkHas()) pkOpen('cap'); });
  $('rdcPrev').addEventListener('click', () => rdSwipeGo(-1));
  $('rdcNext').addEventListener('click', () => rdSwipeGo(1));
  wireSwipe();
""")
rep("""  rd.on = !!on; document.body.classList.toggle('rd-on', rd.on);""",
    """  rd.on = !!on; document.body.classList.toggle('rd-on', rd.on); if (ready) requestAnimationFrame(rdChapSync);""")

# --- Lectura: deslizar a un lado cambia de capítulo (un solo deslizamiento, claramente de lado y largo) ---
rep("""/* la bocina de la barra: lee desde lo que dice la barra;""", """/* ---------- Lectura: deslizar a un lado, otro capítulo ----------
   Un solo deslizamiento: cuenta solo si es claramente de lado (al menos el doble de lo que baja o sube) y largo (al menos
   80 px o un 22 % del ancho). Desde las orillas no (es el gesto de «atrás» del teléfono). El texto sigue un poco al dedo. */
const SW = { s: null };
function rdSwipeGo(d) {                                 /* d: 1, el siguiente; -1, el anterior */
  const b = $(d > 0 ? 'next' : 'prev'); if ($('chNav').hidden || b.disabled) return false;
  $(d > 0 ? 'rdNext' : 'rdPrev').click();
  const body = $('listBody');
  if (body.animate && !matchMedia('(prefers-reduced-motion: reduce)').matches)
    requestAnimationFrame(() => body.animate([{ transform: 'translateX(' + (d > 0 ? 36 : -36) + 'px)', opacity: 0.2 }, { transform: 'none', opacity: 1 }], { duration: 220, easing: 'ease-out' }));
  return true;
}
function wireSwipe() {
  const body = $('listBody');
  if (window.visualViewport) visualViewport.addEventListener('resize', () => document.body.classList.toggle('zoomed', visualViewport.scale > 1.01));
  const reset = () => { body.style.transition = 'transform 0.18s ease, opacity 0.18s ease'; body.style.transform = ''; body.style.opacity = ''; setTimeout(() => { body.style.transition = ''; }, 200); };
  body.addEventListener('touchstart', (e) => {
    SW.s = null;
    if (!rd.on || e.touches.length !== 1 || $('chNav').hidden) return;
    if (window.visualViewport && visualViewport.scale > 1.01) return;   /* con la página acercada, el dedo la mueve */
    const t = e.touches[0]; if (t.clientX < 24 || t.clientX > innerWidth - 24) return;
    SW.s = { x: t.clientX, y: t.clientY, h: false, dx: 0, dy: 0 };
  }, { passive: true });
  body.addEventListener('touchmove', (e) => {
    const S = SW.s; if (!S) return;
    if (e.touches.length !== 1) { SW.s = null; if (S.h) reset(); return; }
    const t = e.touches[0], dx = t.clientX - S.x, dy = t.clientY - S.y;
    if (!S.h) {
      if (Math.abs(dy) > 14 && Math.abs(dy) >= Math.abs(dx)) { SW.s = null; return; }   /* hacia arriba o abajo: se lee */
      if (Math.abs(dx) > 16 && Math.abs(dx) > 2 * Math.abs(dy)) S.h = true; else return;
    }
    S.dx = dx; S.dy = dy;
    body.style.transform = 'translateX(' + Math.round(dx * 0.3) + 'px)'; body.style.opacity = String(Math.max(0.6, 1 - Math.abs(dx) / 700));
  }, { passive: true });
  const end = (ok) => {
    const S = SW.s; SW.s = null; if (!S || !S.h) return;
    reset();
    if (!ok || Math.abs(S.dx) < Math.max(80, innerWidth * 0.22) || Math.abs(S.dy) * 2 > Math.abs(S.dx)) return;
    if (rdSwipeGo(S.dx < 0 ? 1 : -1)) hintDone('swipe');
  };
  body.addEventListener('touchend', () => end(true), { passive: true });
  body.addEventListener('touchcancel', () => end(false), { passive: true });
}
/* la bocina de la barra: lee desde lo que dice la barra;""")

# --- Lectura: doble toque en un versículo = marcador (amarillo; otra vez, lo quita). Un toque: su hoja, un momento después ---
rep("""    if (b && !nt && (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey)) return;   /* con Ctrl o Cmd, el versículo en otra pestaña */""",
"""    if (DT.t && +sp.dataset.v === DT.v && performance.now() - DT.at < 350) {   /* el segundo toque: el marcador */
      e.preventDefault(); clearTimeout(DT.t); DT.t = 0;
      try { const se = window.getSelection(); if (se) se.removeAllRanges(); } catch (_) { /* sin selección */ }
      rdMkQuick(sp, e); return;
    }
    if (b && !nt && (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey)) return;   /* con Ctrl o Cmd, el versículo en otra pestaña */""")
rep("""    e.preventDefault();
    rdSheetOpen(+sp.dataset.v, +sp.dataset.e, sp, nt, { ctx: 'rd', mk: nt });   /* su ✎: solo colores, nota y estudio */
  });""", """    e.preventDefault();
    clearTimeout(DT.t); DT.v = +sp.dataset.v; DT.at = performance.now();
    if (e.detail === 0) { DT.t = 0; rdSheetOpen(+sp.dataset.v, +sp.dataset.e, sp, false, { ctx: 'rd', mk: false }); return; }   /* con el teclado: ya */
    DT.t = setTimeout(() => { DT.t = 0; if (sp.isConnected) rdSheetOpen(+sp.dataset.v, +sp.dataset.e, sp, false, { ctx: 'rd', mk: false }); }, 300);   /* por si es un doble toque */
  });""")
rep("""/* ---------- la hoja de un versículo ---------- */""", """/* el doble toque en un versículo de Lectura: lo marca en amarillo, o le quita el color (la nota se queda) */
const DT = { v: -1, at: 0, t: 0 };
const MK_POP = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 3.5h11v17l-5.5-4-5.5 4z"/></svg>';
function rdMkQuick(sp, e) {
  const v = +sp.dataset.v, x = mkLoad()[v], on = !(x && x.c);
  mkSet(v, { c: on ? 'amarillo' : '' }); hintDone('dtap');
  if (on && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const p = el('div', 'mk-pop'); p.innerHTML = MK_POP; p.setAttribute('aria-hidden', 'true');
    p.style.left = Math.round(e.clientX || innerWidth / 2) + 'px'; p.style.top = Math.round(e.clientY || innerHeight / 2) + 'px';
    document.body.append(p); setTimeout(() => p.remove(), 800);
  }
  toast(on ? 'Marcado: ' + refText(v, 0) + '.' : 'Se quitó el color de ' + refText(v, 0) + '.');
}
/* ---------- la hoja de un versículo ---------- */""")

# --- las pistas de Lectura: tocar, tocar dos veces y deslizar (una a la vez) ---
cut("""    const [k, sel, tx] = rd.on ? ['vtap', '#listBody .rd-v[data-v]', 'Toca un versículo para ver sus opciones']""",
    """    }
  }, 2500);""",
"""    const V = '#listBody .rd-v[data-v]', C = rd.on ? [['vtap', V, 'Toca un versículo para ver sus opciones'], ['dtap', V, 'Toca dos veces un versículo para marcarlo']]
      : [['vhold', '#listBody a.lv-go, #listBody a.ls-go, #listBody .lv-vt', 'Mantén presionado un versículo para copiarlo']];
    const lim = innerHeight - ($('tabbar').offsetHeight || 0) - 8;   /* (encima de la barra de abajo) */
    for (const [k, sel, tx] of C) {
      for (const a of document.querySelectorAll(sel)) {
        const r = a.getClientRects()[0];
        if (r && r.width && r.top > 120 && r.top + 28 < lim) { if (hintShow(k, a, tx, { left: r.left, right: Math.min(r.right, r.left + 200), top: r.top, bottom: r.top + 28 })) return; break; }
      }
    }
    const ch = $('rdcT');                               /* en el teléfono: deslizar para cambiar de capítulo */
    if (rd.on && !$('rdChap').hidden && !$('chNav').hidden && matchMedia('(pointer: coarse)').matches) hintShow('swipe', ch, 'Desliza a un lado para cambiar de capítulo');
  }, 2500);""")

# --- Editar el estudio: tocar la cita muestra su texto; mantenerla presionada la cambia (también en su ⋮) ---
rep("""        cl.title = 'Cambiar la cita'; cl.setAttribute('aria-label', 'Cambiar la cita ' + lab); cl.append(el('span', 'std-cn', lab));""",
"""        cl.title = 'Ver el texto (mantenla presionada para cambiar la cita)'; cl.setAttribute('aria-label', 'Ver el texto de ' + lab); cl.append(el('span', 'std-cn', lab));
        cl.setAttribute('aria-expanded', String(stOpenTx.has(p.v + ':' + p.x))); cl.hold = () => { hintDone('stcit'); stCitEdit(k); stCinRefocus(); };""")
rep("""          o.push(['Quitar', TRASH_SVG, () => stMoveAct('rm', k), true]);""",
"""          o.unshift(['Cambiar la cita', ROW_IC.edit, () => stCitEdit(k)]);
          o.push(['Quitar', TRASH_SVG, () => stMoveAct('rm', k), true]);""")
rep("""    mb.append(el('span', null, 'Otra cita en este título')); mb.setAttribute('aria-expanded', String(stMore === hp));""",
    """    mb.append(el('span', null, 'Otra cita')); mb.setAttribute('aria-label', 'Otra cita en este título'); mb.setAttribute('aria-expanded', String(stMore === hp));""")
rep("""      ta.placeholder = 'Nota (opcional)'; ta.setAttribute('aria-label', 'Nota de ' + lab);""",
    """      ta.placeholder = 'Nota'; ta.setAttribute('aria-label', 'Nota de ' + lab);""")
rep("""    qi.placeholder = 'Título o pregunta (opcional)'; qi.autocomplete = 'off'; qi.enterKeyHint = 'next';""",
    """    qi.placeholder = 'Título o pregunta'; qi.autocomplete = 'off'; qi.enterKeyHint = 'next';""")
rep("""    if (cl) {                                                                      /* el nombre de la cita: se vuelve un cuadro, en su lugar */
      const k = +cl.dataset.k; if (!stCur.it[k]) return;
      stEditCit = stCur.it[k]; const st0 = dl.scrollTop; stRenderEdit(); dl.scrollTop = st0;
      const f = $('stEdOl').querySelector('.std-cin'); if (f) { try { f.focus({ preventScroll: true }); f.select(); } catch (_) { /* sin foco */ } }
      return;
    }""", """    if (cl) {                                                                      /* la cita: su texto, debajo (mantenerla presionada: cambiarla) */
      const cx = cl.parentElement.querySelector('.std-cx'); if (!cx) return;
      stTxToggle(cx); cl.setAttribute('aria-expanded', cx.getAttribute('aria-expanded') || 'false');
      setTimeout(() => { if (cl.isConnected) hintShow('stcit', cl, 'Mantén presionada la cita para cambiarla'); }, 900);
      return;
    }""")
rep("""function stTxToggle(btn) {""", """function stCitEdit(k) {                                 /* la cita se vuelve un cuadro, en su lugar (con libro, capítulo y versículo) */
  if (!stCur || !stCur.it[k]) return;
  const dl = $('stDlg'); stEditCit = stCur.it[k]; const st0 = dl.scrollTop; stRenderEdit(); dl.scrollTop = st0;
  const f = $('stEdOl').querySelector('.std-cin'); if (f) { try { f.focus({ preventScroll: true }); f.select(); } catch (_) { /* sin foco */ } }
}
function stCinRefocus() {                               /* tras la pulsación larga: al soltar, el cursor sigue en el cuadro (no en lo que quedó bajo el dedo) */
  const t0 = performance.now();
  const f = () => setTimeout(() => {
    const i = $('stEdOl').querySelector('.std-cin');
    if (i && performance.now() - t0 < 2500 && document.activeElement !== i) try { i.focus({ preventScroll: true }); i.select(); } catch (_) { /* sin foco */ }
  }, 60);
  document.addEventListener('touchend', f, { once: true, capture: true }); document.addEventListener('mouseup', f, { once: true, capture: true });
}
function stTxToggle(btn) {""")
rep("""    old.remove(); stOpenTx.delete(key); stExt.delete(p); btn.setAttribute('aria-expanded', 'false'); return;""",
    """    old.remove(); stOpenTx.delete(key); stExt.delete(p); btn.setAttribute('aria-expanded', 'false'); stClSync(btn); return;""")
rep("""    li.querySelector('.std-cmsg').after(stExtNode(p)); stOpenTx.add(key); btn.setAttribute('aria-expanded', 'true');""",
    """    li.querySelector('.std-cmsg').after(stExtNode(p)); stOpenTx.add(key); btn.setAttribute('aria-expanded', 'true'); stClSync(btn);""")
rep("""function stGrow(ta) {""", """function stClSync(cx) { const cl = cx.parentElement && cx.parentElement.querySelector('.std-cl'); if (cl) cl.setAttribute('aria-expanded', cx.getAttribute('aria-expanded') || 'false'); }
function stGrow(ta) {""")
rep("""function stDelReset() { clearTimeout(stDelT); const b = $('stDel'); b.classList.remove('sure'); b.textContent = 'Eliminar estudio'; }""",
    """function stDelReset() { clearTimeout(stDelT); const b = $('stDel'); if (!b.classList.contains('sure') && b.querySelector('svg')) return; b.classList.remove('sure'); b.innerHTML = TRASH_SVG; b.setAttribute('aria-label', 'Eliminar estudio'); }""")
rep("""      b.classList.add('sure'); b.textContent = '¿Eliminarlo? Toca otra vez';""",
    """      b.classList.add('sure'); b.textContent = '¿Eliminarlo? Toca otra vez'; b.setAttribute('aria-label', '¿Eliminar el estudio? Toca otra vez');""")

# --- Memorizar: el punto de color, deslizar para quitar, «Repasar N» ---
rep("""  const ti = el('span', 'stl-t', lab);
  if (it.nt) ti.append(' ', el('span', 'mzl-nt', it.nt));
  b.append(ti);
  const pv = mzPreview(it); if (pv) b.append(el('span', 'mzl-tx', pv));
  const sg = mzStage(it), dt = mzDueTxt(it, t), m = el('span', 'stl-m' + (mzDue(it, t) ? ' mzl-hoy' : ''), mzVer(it) + ' · ');
  m.append(el('span', 'mz-st mz-st-' + sg, MZ_ST[sg])); if (dt) m.append(' · ' + dt);
  b.append(m);
  b.addEventListener('click', () => mzOpen(it));""", """  const ti = el('span', 'stl-t'), sg = mzStage(it), dot = el('span', 'mz-dot mz-dot-' + sg);
  dot.title = MZ_ST[sg]; ti.append(dot, el('span', 'sr', MZ_ST[sg] + ': '), lab);   /* la etapa: un punto de color */
  if (it.nt) ti.append(' ', el('span', 'mzl-nt', it.nt));
  b.append(ti);
  const pv = mzPreview(it); if (pv) b.append(el('span', 'mzl-tx', pv));
  const dt = mzDueTxt(it, t), mt = [];
  if (it.k !== mainVer()) mt.push(mzVer(it));          /* la versión, solo si no es la de siempre */
  if (dt) mt.push(dt);
  if (mt.length) b.append(el('span', 'stl-m' + (mzDue(it, t) ? ' mzl-hoy' : ''), mt.join(' · ')));
  b.addEventListener('click', () => { if (li.classList.contains('sw-open')) { mzSwSet(li, 0); return; } mzOpen(it); });
  li.classList.add('mzl-sw');
  const del = el('button', 'mzl-del'); del.type = 'button'; del.innerHTML = TRASH_SVG; del.tabIndex = -1;
  del.setAttribute('aria-label', 'Quitar ' + lab); del.addEventListener('click', () => mzRemove(it));
  li.append(del); mzSwWire(li);""")
rep("""/* la lista: los grupos (cada uno se abre o se cierra) y los pasajes sin grupo,""", """/* deslizar una fila a la izquierda: sale el cesto rojo (tocarlo la quita, con «Deshacer»); hasta el fondo, la quita ya */
const MZ_SWW = 84;
function mzSwSet(li, x, anim = true) {
  li.classList.toggle('sw-anim', anim); li.style.setProperty('--sx', x + 'px');
  li.classList.toggle('sw-open', x <= -MZ_SWW); li.classList.toggle('sw-on', x < 0);
  if (anim) setTimeout(() => { li.classList.remove('sw-anim'); if (!li.classList.contains('sw-open') && !li.classList.contains('sw-mv')) li.classList.remove('sw-on'); }, 220);
}
function mzSwWire(li) {
  let S = null;
  li.addEventListener('touchstart', (e) => {
    S = null; if (e.touches.length !== 1 || e.target.closest('.mzl-del, .row-mb')) return;
    for (const o of li.parentNode ? li.parentNode.querySelectorAll('li.sw-open') : []) if (o !== li) mzSwSet(o, 0);
    const t = e.touches[0]; S = { x: t.clientX, y: t.clientY, b: li.classList.contains('sw-open') ? -MZ_SWW : 0, h: false, dx: 0 };
  }, { passive: true });
  li.addEventListener('touchmove', (e) => {
    if (!S) return;
    const t = e.touches[0], dx = t.clientX - S.x, dy = t.clientY - S.y;
    if (!S.h) {
      if (Math.abs(dy) > 12 && Math.abs(dy) >= Math.abs(dx)) { S = null; return; }
      if (Math.abs(dx) > 12 && Math.abs(dx) > 1.5 * Math.abs(dy)) { S.h = true; li.classList.add('sw-mv', 'sw-on'); } else return;
    }
    S.dx = dx; mzSwSet(li, Math.min(0, Math.max(-li.offsetWidth, S.b + dx)), false);
  }, { passive: true });
  const end = () => {
    const s = S; S = null; if (!s || !s.h) return;
    li.classList.remove('sw-mv');
    const x = s.b + s.dx;
    if (x < -li.offsetWidth * 0.6) { mzSwSet(li, -li.offsetWidth); setTimeout(() => li.querySelector('.mzl-del').click(), 180); return; }   /* hasta el fondo */
    mzSwSet(li, x < -MZ_SWW / 2 ? -MZ_SWW : 0);
    if (x < -MZ_SWW / 2) try { li.querySelector('.mzl-del').focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
  };
  li.addEventListener('touchend', end, { passive: true });
  li.addEventListener('touchcancel', () => { if (S && S.h) { S = null; li.classList.remove('sw-mv'); mzSwSet(li, 0); } }, { passive: true });
}
/* la lista: los grupos (cada uno se abre o se cierra) y los pasajes sin grupo,""")
rep("""  go.hidden = !due; go.querySelector('span').textContent = 'Repasar los de hoy (' + fmt(due) + ')';""",
    """  go.hidden = !due; go.querySelector('span').textContent = 'Repasar ' + fmt(due); go.setAttribute('aria-label', 'Repasar los de hoy: ' + fmt(due));""")

# --- la pista «Mantén presionado para copiar solo el enlace»: solo en los botones de compartir (no en la cita) ---
rep("""const holdLink = (fn) => async () => { hintDone('share'); const u = await fn(); const ok = await copyText(u); toast(ok ? 'Enlace copiado: pégalo donde quieras.' : 'No se pudo copiar el enlace.'); };""",
    """const holdLink = (fn) => Object.assign(async () => { hintDone('share'); const u = await fn(); const ok = await copyText(u); toast(ok ? 'Enlace copiado: pégalo donde quieras.' : 'No se pudo copiar el enlace.'); }, { link: true });""")
rep("""const b = e.target.closest && e.target.closest('button'); if (!b || !b.hold) return;""",
    """const b = e.target.closest && e.target.closest('button'); if (!b || !b.hold || !b.hold.link) return;""")

# --- tras una pulsación larga que cambia lo que hay bajo el dedo, el «clic» siguiente puede no llegar: una tecla ya no se come ---
rep("""  document.addEventListener('pointerup', stop, true);
""", """  document.addEventListener('pointerup', stop, true);
  document.addEventListener('keydown', () => { holdDone = false; }, true);   /* (Enter en el cuadro de la cita: su envío no es el toque largo) */
""")

# --- la versión y las novedades ---
rep("""  version: 111, fecha: '10 de diciembre de 2026',""", """  version: 112, fecha: '10 de diciembre de 2026',""")
rep("""  consejos: [
    ['Abajo, 4 pestañas:',""", """  consejos: [
    ['Abajo, solo íconos:', ' más grandes y sin texto; Memorizar ahora es una medalla. Si ya estás en la Biblia, toca Biblia para cambiar entre Lectura y Estudio; desde otra sección, te regresa adonde estabas.'],
    ['Arriba, solo el buscador:', ' con el libro para elegir libro, capítulo y versículo, como siempre. Al bajar se recoge a la derecha y queda solo la lupa; al subir, vuelve.'],
    ['Lectura:', ' el capítulo va abajo, encima de la barra (tócalo para ir a otro), y el ⋮ arriba a la derecha, con «Escuchar». Desliza a un lado para pasar al capítulo siguiente o al anterior.'],
    ['Doble toque:', ' toca dos veces un versículo en Lectura para marcarlo en amarillo; otra vez, para quitarle el color.'],
    ['Editar el estudio:', ' toca una cita para ver su texto y mantenla presionada para cambiarla. Sin etiquetas ni cuadros con borde; el cesto rojo elimina el estudio.'],
    ['Memorizar:', ' un punto de color dice la etapa de cada pasaje; desliza uno a la izquierda para quitarlo, y «Repasar» flota abajo a la derecha.'],
    ['Abajo, 4 pestañas:',""")

open(F, 'w', encoding='utf-8').write(s)
print('ok')
