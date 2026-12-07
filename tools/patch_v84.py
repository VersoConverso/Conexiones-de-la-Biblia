r"""v84: la configuración, abajo: el engrane a la derecha de la barra de secciones (con la foto, la inicial o una silueta
encima) abre «Configuración»: tu cuenta, el tamaño de letra, la versión, las palabras de Dios en rojo y el tema (sistema,
claro u oscuro). Arriba ya no van la versión, «Aa» ni el botón de la cuenta. Al leer, las barras de arriba y de abajo se
esconden al bajar y vuelven al subir. Memorizar: grupos (listas) y una nota en cada versículo; un grupo se comparte con un
enlace. Enlaces escritos a mano que agregan (un estudio o versículos de memoria), siempre con confirmación, y enlaces que
dicen si abren en Lectura o en Estudio (…#juan-3/lectura).
Uso: python3 patch_v84.py BASE.html SALIDA.html   (BASE: la v83 publicada)"""
import re, sys, datetime
base, out = sys.argv[1], sys.argv[2]
s = open(base, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:200])
    s = s.replace(old, new)
def line_sub(prefix, new):
    """cambia (o quita, con new=None) el único renglón que empieza con prefix"""
    global s
    L = s.split('\n')
    idx = [i for i, l in enumerate(L) if l.startswith(prefix)]
    assert len(idx) == 1, (prefix[:120], len(idx))
    if new is None: del L[idx[0]]
    else: L[idx[0]] = new
    s = '\n'.join(L)
def cut(start, end, new):
    """cambia lo que va desde start (incluido) hasta end (sin incluir)"""
    global s
    i = s.index(start); j = s.index(end, i)
    assert s.count(start) == 1, start[:80]
    s = s[:i] + new + s[j:]

GEAR = 'M10.24 5.12L10.47 2.52A9.6 9.6 0 0 1 13.53 2.52L13.76 5.12A7.1 7.1 0 0 1 15.62 5.89L17.62 4.22A9.6 9.6 0 0 1 19.78 6.38L18.11 8.38A7.1 7.1 0 0 1 18.88 10.24L21.48 10.47A9.6 9.6 0 0 1 21.48 13.53L18.88 13.76A7.1 7.1 0 0 1 18.11 15.62L19.78 17.62A9.6 9.6 0 0 1 17.62 19.78L15.62 18.11A7.1 7.1 0 0 1 13.76 18.88L13.53 21.48A9.6 9.6 0 0 1 10.47 21.48L10.24 18.88A7.1 7.1 0 0 1 8.38 18.11L6.38 19.78A9.6 9.6 0 0 1 4.22 17.62L5.89 15.62A7.1 7.1 0 0 1 5.12 13.76L2.52 13.53A9.6 9.6 0 0 1 2.52 10.47L5.12 10.24A7.1 7.1 0 0 1 5.89 8.38L4.22 6.38A9.6 9.6 0 0 1 6.38 4.22L8.38 5.89A7.1 7.1 0 0 1 10.24 5.12z'
assert GEAR in s
XI = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>'

# =====================================================================================================================
# 1. <head>: el tema elegido, antes de pintar
rep('''<meta name="theme-color" content="#0b0b0b" media="(prefers-color-scheme: dark)">
''', '''<meta name="theme-color" content="#0b0b0b" media="(prefers-color-scheme: dark)">
<script>/* el tema elegido en «Configuración» (claro u oscuro), antes de pintar la página; sin elegir, el del sistema */
try { var tm = localStorage.getItem('conexiones-biblia-tema'); if (tm === 'claro' || tm === 'oscuro') { document.documentElement.setAttribute('data-theme', tm === 'oscuro' ? 'dark' : 'light'); document.querySelectorAll('meta[name="theme-color"]').forEach(function (m) { m.setAttribute('content', tm === 'oscuro' ? '#0b0b0b' : '#f9f9f9'); }); } } catch (e) { /* sin memoria: el del sistema */ }</script>
''')

# =====================================================================================================================
# 2. CSS: fuera la versión, «Aa» y el botón de la cuenta de arriba
line_sub('.tb-head .verbox #verBtn, .tb-head .sizebox #sizeBtn {', None)
line_sub('.tb-head .sizebox #sizeBtn { width: 40px; }', None)
line_sub('.tb-head .verbox #verMenu { right: -48px; }', None)
rep('''/* ---------- arriba: el ícono con el nombre, la versión y «Aa»; el buscador (la lupa es «Ver»); y el libro, el capítulo y
   Lectura o Estudio. Abajo, fija, la barra de las secciones ---------- */''',
    '''/* ---------- arriba: el ícono con el nombre; el buscador (la lupa es «Ver»); y Lectura o Estudio. Abajo, fija, la barra de
   las secciones, con el engrane de la configuración a la derecha ---------- */''')
for p in ['.tb-head .acct-b {', '.acct-b .ac-ic {', '.acct-b .ac-ini {', '.acct-b.in {', '.acct-b.in .ac-ic {', '.acct-b.in .ac-ini {', '.acct-b.sync::after {', '.acct-b.err::after {',
          '.tb-head.ac-on .verbox #verMenu {', '.tb-head.ac-on .sizebox #sizeMenu {', '.sizebox #sizeBtn {', '#sizeBtn[aria-expanded="true"], #verBtn[aria-expanded="true"] {',
          '/* la versión, a la vista: «RV1909 ▾»', '.verbox #verBtn {', '#verBtn svg {', '.vb-s { display: none; }', '@media (max-width: 350px) { .vb-l { display: none; }',
          '#verMenu {', '@media (max-width: 360px) { .mode-row { position: relative; } .mode-row .verbox', '#verMenu button {', '#verMenu .sz-chk {', '#verMenu [aria-checked="true"] .sz-chk {',
          '#verMenu .sz-name {', '#verMenu .sz-name small {', '#sizeMenu {', '#sizeMenu button {', '#sizeMenu .sz-chk {', '#sizeMenu [aria-checked="true"] .sz-chk {', '#sizeMenu .sz-name {',
          '#sizeMenu .sz-lab {', '#sizeMenu .sz-sep {', '#sizeMenu button[data-ver] {', '#sizeMenu .sz-name small {', '#sizeMenu .sz-demo {', '#sizeMenu button[data-wj] {']:
    line_sub(p, None)
line_sub('.acct-b img, .ac-av img {', '.ac-av img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; border-radius: 50%; }')
line_sub('@media (max-width: 374px) { .brand { gap: 8px; }', '@media (max-width: 374px) { .brand { gap: 8px; } .brand-ic { width: 34px; height: 34px; border-radius: 9px; } .brand h1 { font-size: 18px; } }   /* el nombre, en un renglón */')
line_sub('@media (max-width: 340px) { .brand-ic { display: none; } }', None)
line_sub('@media (max-width: 400px) { .ord-row #fltBtn { padding: 0 10px; } .sizebox #sizeBtn { width: 38px; }', '@media (max-width: 400px) { .ord-row #fltBtn { padding: 0 10px; } .ord-row select { padding-left: 8px; } }')
line_sub('@media (max-width: 340px) { .ord-row { position: relative; flex-wrap: wrap; } .ord-row .field { flex: 1 1 100%; } .ord-row .sizebox { position: static; } }',
         '@media (max-width: 340px) { .ord-row { position: relative; flex-wrap: wrap; } .ord-row .field { flex: 1 1 100%; } }   /* en pantallas muy angostas los botones bajan a otra línea */')
rep('/* lo que dicen Dios, el Ángel de Jehová y Jesús: en rojo (se apaga en «Aa») */', '/* lo que dicen Dios, el Ángel de Jehová y Jesús: en rojo (se apaga en «Configuración») */')

# ---- la barra de abajo: cinco columnas (la quinta, angosta: el engrane) ----
rep('.tabbar { position: fixed; left: 0; right: 0; bottom: 0; z-index: 58; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 4px;',
    '.tabbar { position: fixed; left: 0; right: 0; bottom: 0; z-index: 58; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)) 50px; gap: 4px;')
# ---- en el teléfono, la configuración ocupa la pantalla (como las otras secciones); al pedir la sesión al abrir, no ----
rep('''/* en el teléfono, «Notas y marcadores», «Mis estudios» y «Memorizar» ocupan la pantalla, con su barra abajo */''',
    '''/* en el teléfono, «Notas y marcadores», «Mis estudios», «Memorizar» y la configuración ocupan la pantalla, con su barra abajo */''')
rep('''  .src.stl, .src.mkl, .src.mzl { width: 100%; max-width: none; height: 100%; max-height: none; margin: 0; border: 0; border-radius: 0; }
  .src.stl[open], .src.mkl[open], .src.mzl[open] { display: flex; flex-direction: column; }
  :is(.src.stl, .src.mkl, .src.mzl) > .src-body { flex: 1 0 auto; }
  :is(.src.stl, .src.mkl, .src.mzl) > .src-head { padding-top: calc(14px + env(safe-area-inset-top, 0px)); }''',
    '''  .src.stl, .src.mkl, .src.mzl, .src.cfgd:not(.ask) { width: 100%; max-width: none; height: 100%; max-height: none; margin: 0; border: 0; border-radius: 0; }
  .src.stl[open], .src.mkl[open], .src.mzl[open], .src.cfgd:not(.ask)[open] { display: flex; flex-direction: column; }
  :is(.src.stl, .src.mkl, .src.mzl, .src.cfgd:not(.ask)) > .src-body { flex: 1 0 auto; }
  :is(.src.stl, .src.mkl, .src.mzl, .src.cfgd:not(.ask)) > .src-head { padding-top: calc(14px + env(safe-area-inset-top, 0px)); }''')
# ---- lo de abajo (la voz y los avisos) baja cuando la barra se esconde ----
rep('body.tts-on .toast { bottom: calc(84px + var(--tabh)); }', 'body.tts-on .toast { bottom: calc(84px + max(var(--tabv), env(safe-area-inset-bottom, 0px))); }')
rep('.tts { bottom: var(--tabh); padding-bottom: 8px; }      /* la voz, encima de la barra de abajo */',
    '.tts { bottom: var(--tabv); padding-bottom: 8px; transition: bottom 0.22s ease, padding-bottom 0.22s ease; }      /* la voz, encima de la barra de abajo (si se esconde, hasta abajo) */\nbody.bars-hid .tts { padding-bottom: calc(8px + env(safe-area-inset-bottom, 0px)); }')
rep('.toast { position: fixed; left: 50%; bottom: calc(18px + var(--tabh));', '.toast { position: fixed; left: 50%; bottom: calc(18px + max(var(--tabv), env(safe-area-inset-bottom, 0px)));')

CSS_NEW = r'''/* ---------- v84: el engrane de la configuración, a la derecha de la barra de abajo; encima, en su orilla de arriba a la
   derecha (parte sobre el engrane y parte fuera), la foto o la inicial de la cuenta, o una silueta sin sesión ---------- */
.tab { --tab-bg: var(--surface); }
.tab[aria-current="page"] { --tab-bg: var(--grid); }
.cfg-ic { position: relative; display: block; width: 26px; height: 26px; margin-top: -2px; }
.tab .tab-sp { visibility: hidden; }                     /* (un renglón vacío: el engrane, a la altura de los otros iconos) */
.tab .cfg-ic > svg { width: 26px; height: 26px; }
.tab-ac { position: absolute; top: -6px; right: -8px; display: grid; place-items: center; width: 17px; height: 17px; border-radius: 50%; overflow: hidden; background: currentColor; box-shadow: 0 0 0 2px var(--tab-bg); }
.tab-ac[hidden] { display: none; }
.tab .tab-ac .ac-sil { position: absolute; inset: 0; width: 100%; height: 100%; fill: var(--tab-bg); stroke: none; }
.tab-ac .ac-ini { display: none; color: #fff; font: 700 10px/1 var(--font-body); }
.tab-ac.in { background: var(--series-1); }
.tab-ac.in .ac-sil { display: none; }
.tab-ac.in .ac-ini { display: block; }
.tab-ac img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; border-radius: 50%; }
.tab-ac.sync { box-shadow: 0 0 0 1.5px var(--tab-bg), 0 0 0 3.5px var(--go); }   /* sincronizando: un anillo verde */
.tab-ac.err { box-shadow: 0 0 0 1.5px var(--tab-bg), 0 0 0 3.5px #c62; }          /* no se pudo: naranja */
@media (max-width: 374px) { .tabbar { grid-template-columns: repeat(4, minmax(0, 1fr)) 42px; gap: 2px; padding-left: 4px; padding-right: 4px; } }
@media (max-width: 350px) { .tab { font-size: 10.5px; } }   /* en 320 px, «marcadores» cabe en su renglón */
/* el buscador flotante, sin el nombre de la app (solo el buscador, el modo y los filtros) */
.toolbar.flot .tb-head { display: none; }
/* ---------- al leer, la barra de arriba y la de abajo se esconden al bajar y vuelven al subir ---------- */
:root { --tabv: var(--tabh); }                           /* lo que ocupa abajo la barra mientras se ve */
body.bars-hid { --tabv: 0px; }
.rd-run, #tabbar { transition: transform 0.22s ease; }
body.bars-hid .rd-run { transform: translateY(calc(-100% - 24px)); }
body.bars-hid #tabbar { transform: translateY(calc(100% + 2px)); }
@media (min-width: 900px) { body.bars-hid #tabbar { transform: translate(-50%, calc(100% + 2px)); } }
/* ---------- la configuración: tu cuenta, el texto (tamaño de letra, versión y palabras en rojo) y la apariencia ---------- */
.cfgd .src-body { padding-top: 2px; }
.cfgd .cfg-sec { padding: 0 0 18px; }
.cfgd .cfg-sec + .cfg-sec { border-top: 1px solid var(--grid); }
.cfgd .src-body h3.cfg-h { margin: 18px 0 10px; }
.cfgd .src-body .cfg-l { margin: 16px 0 8px; font-size: 15px; font-weight: 600; }
.cfgd .src-body .cfg-h + .cfg-l { margin-top: 0; }
.cfgd .src-body .cfg-note { margin: 8px 2px 0; color: var(--ink-2); font-size: 12.5px; }
.cfg-sec[hidden] { display: none; }
.cfg-seg { display: grid; grid-auto-flow: column; grid-auto-columns: minmax(0, 1fr); gap: 3px; padding: 3px; border-radius: 12px; background: var(--grid); }
.cfg-seg label { position: relative; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px; min-width: 0; min-height: 56px; padding: 6px 3px; border-radius: 9px; color: var(--ink-2); font-size: 13px; font-weight: 600; line-height: 1.15; text-align: center; cursor: pointer; -webkit-tap-highlight-color: transparent; }
.cfg-seg input { position: absolute; width: 1px; height: 1px; margin: 0; opacity: 0; pointer-events: none; }
.cfg-seg label:has(input:checked) { background: var(--surface); color: var(--ink); box-shadow: 0 1px 2px rgba(0, 0, 0, 0.16); }
:root[data-theme="dark"] .cfg-seg label:has(input:checked) { background: var(--axis); }   /* en oscuro, el elegido más claro que el fondo */
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) .cfg-seg label:has(input:checked) { background: var(--axis); } }
.cfg-seg label:has(input:focus-visible) { outline: 2px solid var(--focus); outline-offset: -2px; }
@media (hover: hover) { .cfg-seg label:hover { color: var(--ink); } }
.cfg-aa { font-family: var(--font-display); font-weight: 600; line-height: 1; }
.cfg-sn { max-width: 100%; overflow-wrap: anywhere; }
.cfg-seg svg { width: 22px; height: 22px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
.cfg-seg svg .f { fill: currentColor; stroke: none; }
.cfg-list { display: grid; gap: 6px; }
.cfg-opt { display: flex; align-items: center; gap: 12px; min-height: 52px; padding: 7px 12px; border: 1px solid var(--axis); border-radius: 12px; cursor: pointer; }
.cfg-opt input { flex: none; width: 20px; height: 20px; margin: 0; accent-color: var(--ink); cursor: pointer; }
.cfg-opt:has(input:checked) { border-color: var(--ink); box-shadow: inset 0 0 0 1px var(--ink); }
.cfg-ot b { display: block; font-size: 15px; font-weight: 600; }
.cfg-ot small, .cfg-sw small { display: block; margin-top: 1px; color: var(--ink-2); font-size: 12.5px; }
.cfg-sw { display: flex; align-items: center; justify-content: space-between; gap: 14px; min-height: 52px; margin-top: 14px; cursor: pointer; }
.cfg-sw b { display: block; font-size: 15px; font-weight: 600; }
.cfg-sw input { appearance: none; -webkit-appearance: none; flex: none; position: relative; width: 46px; height: 28px; margin: 0; border-radius: 14px; background: var(--axis); cursor: pointer; transition: background 0.15s; }
.cfg-sw input::before { content: ""; position: absolute; top: 3px; left: 3px; width: 22px; height: 22px; border-radius: 50%; background: #fff; box-shadow: 0 1px 3px rgba(0, 0, 0, 0.3); transition: transform 0.15s; }
.cfg-sw input:checked { background: var(--go); }
.cfg-sw input:checked::before { transform: translateX(18px); }
.cfg-sw input:focus-visible { outline: 2px solid var(--focus); outline-offset: 2px; }
/* al abrir la app sin la sesión iniciada: solo «Inicia sesión» y «Ahora no» */
.cfgd.ask .cfg-more, .cfgd.ask #cfgAcctH, .cfgd.ask .tabbar.in-dlg { display: none; }
/* ---------- Memorizar: grupos (listas) y la nota de cada versículo ---------- */
.mzl-nt { display: inline-block; max-width: 100%; padding: 1px 8px; border-radius: 999px; background: var(--grid); color: var(--ink); font: 600 12px/1.6 var(--font-body); vertical-align: 2px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.src-body .mzl-list > li.mzg { display: block; }
.src-body .mzl-list > li.mzl-ing { margin-left: 22px; }   /* los de un grupo, un poco a la derecha */
.mzg-h { display: flex; align-items: center; gap: 2px; }
.mzg-t { flex: 1 1 auto; min-width: 0; display: flex; align-items: center; gap: 8px; min-height: 52px; padding: 8px 6px; border: 0; border-radius: 6px; background: none; color: var(--ink); font: inherit; text-align: left; cursor: pointer; }
.mzg-t:hover { background: var(--grid); }
.mzg-t:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }
.mzg-ch { flex: none; width: 18px; height: 18px; fill: none; stroke: var(--ink-2); stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; transition: transform 0.15s; }
.mzg-t[aria-expanded="true"] .mzg-ch { transform: rotate(90deg); }
.mzg-tt { min-width: 0; display: flex; flex-direction: column; }
.mzg-n { font: 700 16px/1.25 var(--font-body); overflow-wrap: anywhere; }
.mzg-c { margin-top: 1px; color: var(--ink-2); font-size: 12.5px; }
.mzg-c.hoy { color: var(--ink); font-weight: 600; }
.mzg-h .mzl-x { margin-top: 0; }
.mzl-x svg .f { fill: currentColor; stroke: none; }
.mzl-x[aria-expanded="true"] { background: var(--grid); color: var(--ink); }
.mzg-p { margin: 0 0 10px; padding: 10px; border: 1px solid var(--grid); border-radius: 10px; background: var(--page); }
.mzg-p .std-add { margin-top: 0; }
.mzg-p input { font-size: 16px; }
.src-body .mzg-hint { margin: 6px 2px 0; color: var(--ink-2); font-size: 12.5px; line-height: 1.4; }
.mzg-acts { display: flex; flex-wrap: wrap; gap: 8px; }
.mzg-acts .btn { height: 38px; font-weight: 600; }
.mzg-acts .btn.mzg-del { border-color: var(--danger); background: var(--danger-bg); color: var(--danger); }
.mzg-ren { display: flex; flex-wrap: wrap; gap: 8px; }
.mzg-ren input { flex: 1 1 12em; min-width: 0; height: 40px; }
.mzg-ren .btn { height: 40px; font-weight: 600; }
.mzg-rb { display: flex; gap: 8px; margin-left: auto; }
.mzg-p .mzl-q { margin: 0; }
.src-body .mzl-list > li.mzg-free { display: block; padding: 16px 6px 6px; color: var(--ink-2); font: 600 12px/1.3 var(--font-body); letter-spacing: 0.03em; text-transform: uppercase; }
.mzg-newb { display: inline-flex; align-items: center; gap: 7px; height: 40px; margin-top: 10px; border-radius: 10px; font-weight: 600; }
.mzg-newb svg { flex: none; width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
.mzg-newb[aria-expanded="true"] { background: var(--grid); }
.mzg-new { display: grid; gap: 6px; margin-top: 10px; padding: 12px; border: 1px solid var(--grid); border-radius: 12px; background: var(--page); }
.mzg-new[hidden] { display: none; }
.mzg-new label { font-size: 13.5px; font-weight: 600; }
.mzg-new input, .mzg-new textarea { width: 100%; min-width: 0; font-size: 16px; }
.mzg-new input { height: 42px; }
.mzg-new textarea { min-height: 76px; padding: 8px 10px; border: 1px solid var(--axis); border-radius: 8px; background: var(--surface); color: var(--ink); font-family: inherit; line-height: 1.4; resize: vertical; }
.src-body .mzg-new .mzg-hint { margin: 0 2px; }
.mzg-btns { display: flex; justify-content: flex-end; gap: 8px; margin-top: 4px; }
.mzg-btns .btn { height: 40px; font-weight: 600; }
.mz-gn { display: grid; grid-template-columns: auto minmax(0, 1fr); align-items: center; gap: 8px 12px; margin-top: 14px; }
.mz-gn[hidden] { display: none; }
.mz-gn label { font-weight: 600; }
.mz-gn input { width: 100%; height: 42px; font-size: 16px; }
/* ---------- lo que trae un enlace que agrega: se muestra y se pregunta ---------- */
.addd .src-body .add-lead { font-size: 15px; }
.addd .src-body .add-list { max-height: min(46vh, 380px); overflow-y: auto; margin: 10px 0; padding: 0; list-style: none; border: 1px solid var(--grid); border-radius: 10px; }
.addd .src-body .add-list li { margin: 0; padding: 9px 12px; border-top: 1px solid var(--grid); font: 600 16px/1.35 var(--font-display); }
.addd .src-body .add-list li:first-child { border-top: 0; }
.addd .src-body .add-list .mzl-nt { margin-left: 4px; }
.addd .src-body .add-warn { color: var(--ink); font-size: 13.5px; }
.addd .src-body .add-warn[hidden] { display: none; }
.addd .src-body .add-safe { color: var(--ink-2); font-size: 13px; }
.addd .rep-go .btn { font-weight: 600; white-space: nowrap; }   /* («Agregar el estudio» en un renglón; si no caben juntos, uno debajo del otro) */
.addd .rep-go .btn.pri { color: var(--surface); }        /* (.rep-go .btn le ponía el color del texto: no se leía) */
'''
rep('@media (prefers-reduced-motion: reduce) { * { transition: none !important; animation: none !important; } }\n</style>',
    CSS_NEW + '@media (prefers-reduced-motion: reduce) { * { transition: none !important; animation: none !important; } }\n</style>')

# =====================================================================================================================
# 3. El HTML
# ---- arriba: solo el ícono con el nombre ----
m = re.search(r'\n        <div class="menu verbox">\n.*?\n        <button class="btn acct-b" type="button" id="acctBtn"[^\n]*</button>', s, re.S)
assert m
s = s[:m.start()] + s[m.end():]
rep('title="Buscar (o cambiar el modo, la versión o los filtros)"', 'title="Buscar (o cambiar el modo o los filtros)"')
# ---- abajo: el engrane ----
TAB_CFG = ('<button type="button" class="tab tab-cfg" data-tab="cfg" aria-label="Configuración" title="Configuración"><span class="cfg-ic">'
           '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="' + GEAR + '"/><circle cx="12" cy="12" r="2.9"/></svg>'
           '<span class="tab-ac" aria-hidden="true" hidden><svg class="ac-sil" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="9.3" r="4.4"/><path d="M3.6 23c.5-5.1 3.9-8.3 8.4-8.3s7.9 3.2 8.4 8.3z"/></svg><span class="ac-ini"></span></span></span><span class="tab-sp" aria-hidden="true">&nbsp;</span></button>')
rep('<span>Memorizar</span><b class="tab-n" hidden></b></button></nav>', '<span>Memorizar</span><b class="tab-n" hidden></b></button>' + TAB_CFG + '</nav>')
# ---- la ventana «Tu cuenta» es ahora «Configuración» ----
rep('''<dialog class="src rep ac" id="acctDlg" aria-labelledby="acTitle">
  <div class="src-head">
    <h2 id="acTitle" tabindex="-1">Tu cuenta</h2>''', '''<dialog class="src rep ac cfgd" id="acctDlg" aria-labelledby="acTitle">
  <div class="src-head">
    <h2 id="acTitle" tabindex="-1">Configuración</h2>''')
rep('''  <div class="src-body">
    <div id="acOut">''', '''  <div class="src-body">
    <section class="cfg-sec" id="cfgAcct" aria-labelledby="cfgAcctH">
    <h3 class="cfg-h" id="cfgAcctH">Tu cuenta</h3>
    <div id="acOut">''')
CFG_MORE = '''    <p class="ac-msg" id="acMsg" role="status"></p>
    </section>
    <section class="cfg-sec cfg-more" aria-labelledby="cfgTextH">
      <h3 class="cfg-h" id="cfgTextH">Texto</h3>
      <p class="cfg-l" id="cfgSizeL">Tamaño de letra</p>
      <div class="cfg-seg cfg-size" id="cfgSize" role="radiogroup" aria-labelledby="cfgSizeL"></div>
      <p class="cfg-l" id="cfgVerL">Versión de la Biblia</p>
      <div class="cfg-list" id="cfgVer" role="radiogroup" aria-labelledby="cfgVerL"></div>
      <label class="cfg-sw"><span><b>Palabras de Dios en rojo</b><small>Dios, el Ángel de Jehová y Jesús</small></span><input type="checkbox" role="switch" id="cfgWj"></label>
    </section>
    <section class="cfg-sec cfg-more" aria-labelledby="cfgLookH">
      <h3 class="cfg-h" id="cfgLookH">Apariencia</h3>
      <div class="cfg-seg cfg-theme" id="cfgTheme" role="radiogroup" aria-labelledby="cfgLookH">
        <label><input type="radio" name="cfgTheme" value="sistema"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="8.2"/><path class="f" d="M12 3.8a8.2 8.2 0 0 1 0 16.4z"/></svg><span>Sistema</span></label>
        <label><input type="radio" name="cfgTheme" value="claro"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.6v2.3M12 19.1v2.3M2.6 12h2.3M19.1 12h2.3M5.35 5.35L7 7M17 17l1.65 1.65M5.35 18.65L7 17M17 7l1.65-1.65"/></svg><span>Claro</span></label>
        <label><input type="radio" name="cfgTheme" value="oscuro"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M20.2 14.6A8.4 8.4 0 0 1 9.4 3.8a8.4 8.4 0 1 0 10.8 10.8z"/></svg><span>Oscuro</span></label>
      </div>
      <p class="cfg-note">Sistema: claro u oscuro, según tu teléfono o tu computadora. Cada dispositivo recuerda el suyo, como el tamaño de letra.</p>
    </section>
  </div>
</dialog>
<dialog class="src rep addd" id="addDlg" aria-labelledby="addTitle">
  <div class="src-head">
    <h2 id="addTitle">Agregar</h2>
    <button class="src-x" type="button" id="addX" aria-label="Cancelar">''' + XI + '''</button>
  </div>
  <div class="src-body">
    <p class="add-lead" id="addLead"></p>
    <ul class="add-list" id="addUl"></ul>
    <p class="add-warn" id="addWarn" hidden></p>
    <p class="add-safe">Solo se agrega a lo que ya tienes: no se borra nada.</p>
    <div class="rep-go"><button class="btn" type="button" id="addNo">Cancelar</button><button class="btn pri" type="button" id="addOk">Agregar</button></div>
  </div>
</dialog>'''
rep('''    <p class="ac-msg" id="acMsg" role="status"></p>
  </div>
</dialog>''', CFG_MORE)
# ---- Memorizar: «Nuevo grupo» (y su forma) en la lista; Grupo y Nota en la configuración del versículo ----
rep('''      <button class="btn" type="submit">Agregar</button>
    </form>
    <p class="std-msg" id="mzMsg" role="status"></p>''', '''      <button class="btn" type="submit">Agregar</button>
    </form>
    <button class="btn mzg-newb" type="button" id="mzGNewB" aria-expanded="false" aria-controls="mzGNew"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M3 7.5V18a1.5 1.5 0 0 0 1.5 1.5h15A1.5 1.5 0 0 0 21 18v-8a1.5 1.5 0 0 0-1.5-1.5h-7.2L10.4 6h-5.9A1.5 1.5 0 0 0 3 7.5z"/><path d="M12 11v6M9 14h6"/></svg><span>Nuevo grupo</span></button>
    <form class="mzg-new" id="mzGNew" autocomplete="off" hidden>
      <label for="mzGName">Nombre del grupo</label>
      <input id="mzGName" type="text" maxlength="60" placeholder="Por ejemplo, Escuela Sabática, 13 de diciembre" enterkeyhint="next">
      <label for="mzGPas">Pasajes</label>
      <textarea id="mzGPas" rows="3" spellcheck="false" placeholder="Juan 3:16 = Jóvenes; Salmos 23:1-3 = Adultos"></textarea>
      <p class="mzg-hint">Uno o varios, separados con punto y coma (o uno por renglón). Después de «=», una nota para saber de quién o de qué es (por ejemplo, Jóvenes).</p>
      <div class="mzg-btns"><button class="btn" type="button" id="mzGNo">Cancelar</button><button class="btn pri" type="submit">Crear el grupo</button></div>
    </form>
    <p class="std-msg" id="mzMsg" role="status"></p>''')
rep('''<span>Editar el texto del pasaje</span></button><button class="linkbtn" type="button" id="mzOrig" hidden></button></div>''',
    '''<span>Editar el texto del pasaje</span></button><button class="linkbtn" type="button" id="mzOrig" hidden></button></div>
      <div class="mz-gn" id="mzGN">
        <label for="mzG">Grupo</label>
        <input id="mzG" type="text" list="mzGl" maxlength="60" autocomplete="off" placeholder="Sin grupo" enterkeyhint="done">
        <datalist id="mzGl"></datalist>
        <label for="mzNt">Nota</label>
        <input id="mzNt" type="text" maxlength="80" autocomplete="off" placeholder="Por ejemplo, Jóvenes" enterkeyhint="done">
      </div>''')

# =====================================================================================================================
# 4. JS
# ---- las palabras de Dios en rojo: el interruptor de la configuración ----
rep("""  document.querySelectorAll('[data-wj]').forEach((b) => b.setAttribute('aria-checked', String(on)));
}
applyWj(wjOn, false);""", """  const c = document.getElementById('cfgWj'); if (c) c.checked = on;
}
applyWj(wjOn, false);""")
rep("""/* Con un menú abierto (⋮, «Aa», la versión, la velocidad o la voz de la lectura en voz alta), tocar fuera de él solo""",
    """/* Con un menú abierto (⋮, la velocidad o la voz de la lectura en voz alta), tocar fuera de él solo""")
rep("""const MENUS = [['lsMenu', () => setMenu(false)], ['sizeMenu', () => setSizeMenu(false)], ['verMenu', () => setVerMenu(false)],
  ['ttsRates', () => setRateMenu(false)], ['ttsVoices', () => setVoiceMenu(false)]];""",
    """const MENUS = [['lsMenu', () => setMenu(false)], ['ttsRates', () => setRateMenu(false)], ['ttsVoices', () => setVoiceMenu(false)]];""")
rep("""  document.querySelectorAll('#verMenu [data-ver], #lsMenu [data-ver]').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.ver === k)));
  if (k === verPref) return;
  verPref = k;
  syncVerBtn();""", """  document.querySelectorAll('#lsMenu [data-ver]').forEach((b) => b.setAttribute('aria-checked', String(b.dataset.ver === k)));
  document.querySelectorAll('#cfgVer input').forEach((i) => { i.checked = i.value === k; });
  if (k === verPref) return;
  verPref = k;""")
rep("""  if (open) { hideVtip(); setSizeMenu(false); setVerMenu(false); if (focusFirst) {""", """  if (open) { hideVtip(); if (focusFirst) {""")
rep("""  setSizeMenu(false); setVerMenu(false); showRecent(false);
}""", """  showRecent(false);
}""")
rep("""  window.addEventListener('keydown', (e) => {            /* Esc: primero lo de dentro (la lista de recientes, la versión, «Aa»), luego el buscador */
    if (e.key === 'Escape' && qOn()) { if ($('recent').hidden && $('verMenu').hidden && $('sizeMenu').hidden) qClose(); return; }""",
    """  window.addEventListener('keydown', (e) => {            /* Esc: primero lo de dentro (la lista de recientes), luego el buscador */
    if (e.key === 'Escape' && qOn()) { if ($('recent').hidden) qClose(); return; }""")
rep("""   otro pasaje o palabras, el modo, la versión, «Aa», el orden y los filtros.""", """   otro pasaje o palabras, el modo, el orden y los filtros.""")

# ---- la configuración: el tamaño, la versión, las palabras en rojo y el tema (en vez de los menús de arriba) ----
CFG_JS = r'''/* ---------- la configuración (el engrane de abajo): el tamaño de letra (cada dispositivo recuerda el suyo), la versión de
   la Biblia, las palabras de Dios en rojo y el tema (el del sistema, claro u oscuro; también de cada dispositivo) ---------- */
const SIZES = [['s', 'Pequeña', 0.88], ['m', 'Normal', 1], ['l', 'Grande', 1.15], ['xl', 'Muy grande', 1.32]];
const SIZE_KEY = 'conexiones-biblia-tamano';
function savedSize() {
  try { const v = localStorage.getItem(SIZE_KEY); return SIZES.some((s) => s[0] === v) ? v : 'm'; } catch (_) { return 'm'; }
}
function applySize(v, save) {
  if (v === 'm') delete document.documentElement.dataset.tam; else document.documentElement.dataset.tam = v;
  if (save) { try { localStorage.setItem(SIZE_KEY, v); } catch (_) { /* sin memoria: vale solo mientras la página esté abierta */ } }
  document.querySelectorAll('#cfgSize input').forEach((i) => { i.checked = i.value === v; });
  requestAnimationFrame(remeasure);                     /* cambian las filas que no caben en 3 líneas */
}
const VER_BTN = { rv: ['RV1909', 'RV'], bes: ['BES', 'BES'], ambas: ['Las dos', 'Ambas'] };   /* (el nombre corto: en el reporte de un error) */
const VER_OPTS = [['rv', 'Reina-Valera 1909', ''], ['bes', 'Español Sencillo', 'BES, en español actual'], ['ambas', 'Las dos', 'el versículo que estudias, en ambas']];
const THEME_KEY = 'conexiones-biblia-tema';            /* 'claro' u 'oscuro'; sin guardar, el del sistema (en <head> se pone antes de pintar) */
function savedTheme() { try { const t = localStorage.getItem(THEME_KEY); return t === 'claro' || t === 'oscuro' ? t : 'sistema'; } catch (_) { return 'sistema'; } }
function applyTheme(t, save) {
  const r = document.documentElement;
  if (t === 'claro') r.dataset.theme = 'light'; else if (t === 'oscuro') r.dataset.theme = 'dark'; else delete r.dataset.theme;
  for (const m of document.querySelectorAll('meta[name="theme-color"]'))   /* la barra del teléfono, del mismo color */
    m.setAttribute('content', t === 'oscuro' || (t === 'sistema' && /dark/.test(m.getAttribute('media') || '')) ? '#0b0b0b' : '#f9f9f9');
  if (save) { try { if (t === 'sistema') localStorage.removeItem(THEME_KEY); else localStorage.setItem(THEME_KEY, t); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ } }
  document.querySelectorAll('#cfgTheme input').forEach((i) => { i.checked = i.value === t; });
}
function wireCfg() {
  /* la versión, también en el menú ⋮ (el del título y el de la barra de arriba) */
  const lm = $('lsMenu'), lab2 = (t) => { const d = el('div', 'mn-lab', t); d.setAttribute('role', 'presentation'); return d; };
  const sp2 = el('div', 'mn-sep');
  sp2.setAttribute('role', 'separator');
  lm.append(sp2, lab2('Versión'));                      /* después de «Este pasaje» y «Vista» */
  for (const [k, name] of VER_OPTS) {
    const it = el('button'), chk = el('span', 'mn-chk', '✓');
    it.type = 'button'; it.dataset.ver = k; it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', String(k === verPref));
    chk.setAttribute('aria-hidden', 'true'); it.append(chk, el('span', null, name)); lm.append(it);
  }
  const sp3 = el('div', 'mn-sep'); sp3.setAttribute('role', 'separator');
  lm.append(sp3, $('lsRep'));                           /* «Reportar un error», al final */
  lm.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[data-ver]'); if (!it) return;
    applyVer(it.dataset.ver, true);
  });
  /* la ventana de la configuración */
  const cs = $('cfgSize');
  for (const [k, name, f] of SIZES) {
    const lb = el('label'), r = el('input'), aa = el('span', 'cfg-aa', 'Aa');
    r.type = 'radio'; r.name = 'cfgSize'; r.value = k;
    aa.style.fontSize = Math.round(17 * f) + 'px'; aa.setAttribute('aria-hidden', 'true');
    lb.append(r, aa, el('span', 'cfg-sn', name)); cs.append(lb);
  }
  cs.addEventListener('change', (e) => { if (e.target.name === 'cfgSize') applySize(e.target.value, true); });
  const cv = $('cfgVer');
  for (const [k, name, hint] of VER_OPTS) {
    const lb = el('label', 'cfg-opt'), r = el('input'), tx = el('span', 'cfg-ot');
    r.type = 'radio'; r.name = 'cfgVer'; r.value = k; r.checked = k === verPref;
    tx.append(el('b', null, name)); if (hint) tx.append(el('small', null, hint));
    lb.append(r, tx); cv.append(lb);
  }
  cv.addEventListener('change', (e) => { if (e.target.name === 'cfgVer') applyVer(e.target.value, true); });
  const wj = $('cfgWj'); wj.checked = wjOn;
  wj.addEventListener('change', () => applyWj(wj.checked, true));
  $('cfgTheme').addEventListener('change', (e) => { if (e.target.name === 'cfgTheme') applyTheme(e.target.value, true); });
  applyTheme(savedTheme(), false);
  applySize(savedSize(), false);
}
'''
cut('/* ---------- tamaño de letra: cada dispositivo recuerda el suyo ---------- */', '\n/* ---------- selección ---------- */', CFG_JS)
rep("""  wireMode(); wireLista(); wireSources(); wireReport(); wireMk(); wireSt(); wireToTop(); wireKeyboard(); wireSize(); wireRecent(); wireTts(); showNews();""",
    """  wireMode(); wireLista(); wireSources(); wireReport(); wireMk(); wireSt(); wireToTop(); wireBars(); wireKeyboard(); wireCfg(); wireRecent(); wireTts(); wireAdd(); showNews();""")

# ---- las secciones de abajo: también la configuración ----
rep("""/* ---------- abajo: las secciones (Biblia, Notas y marcadores, Mis estudios y Memorizar) ----------
   Notas y marcadores, Mis estudios y Memorizar abren su ventana (en el teléfono, a toda la pantalla, con la misma barra
   abajo); Biblia la cierra. En Memorizar, cuántos hay para repasar hoy. */
const TABS = { mk: ['mkList', 'mkX', () => mkListOpen()], st: ['stList', 'stLX', () => stListOpen()], mz: ['mzList', 'mzLX', () => mzListOpen()] };""",
    """/* ---------- abajo: las secciones (Biblia, Notas y marcadores, Mis estudios y Memorizar) y, a la derecha, el engrane ----------
   Notas y marcadores, Mis estudios, Memorizar y la configuración abren su ventana (en el teléfono, a toda la pantalla, con
   la misma barra abajo); Biblia la cierra. En Memorizar, cuántos hay para repasar hoy; en el engrane, la cuenta. */
const TABS = { mk: ['mkList', 'mkX', () => mkListOpen()], st: ['stList', 'stLX', () => stListOpen()], mz: ['mzList', 'mzLX', () => mzListOpen()],
  cfg: ['acctDlg', 'acX', () => acctOpen()] };""")
rep("""  const k = Object.keys(TABS).find((kk) => $(TABS[kk][0]).open) || 'biblia';""",
    """  const k = Object.keys(TABS).find((kk) => $(TABS[kk][0]).open && !$(TABS[kk][0]).classList.contains('ask')) || 'biblia';   /* (el pedido de la sesión al abrir, no) */""")

# ---- las barras que se esconden al leer ----
BARS_JS = r'''/* ---------- al leer (en la sección Biblia), la barra de arriba y la de las secciones se esconden al bajar y vuelven al subir ----------
   Solo cuando es la persona la que mueve la página (con el dedo, la rueda o las teclas): ir a otro versículo o capítulo no
   las esconde. Se ven arriba del todo, al final de la página, con un menú o el buscador abiertos y con el foco del teclado
   en ellas. */
const BH = { y: 0, d: 0, q: false, inp: -1e9 };
function barsShow(on) { document.body.classList.toggle('bars-hid', !on); }
function barsKeep() {
  if (document.querySelector('dialog[open]') || qOn()) return true;
  if (MENUS.some(([id]) => { const m = document.getElementById(id); return m && !m.hidden; })) return true;
  const a = document.activeElement;
  try { return !!(a && a.closest && a.closest('#rdRun, #tabbar') && a.matches(':focus-visible')); } catch (_) { return false; }
}
function barsCheck() {
  BH.q = false;
  const y = scrollY, d = y - BH.y, max = document.documentElement.scrollHeight - innerHeight;
  BH.y = y;
  if (y < 80 || y >= max - 4 || barsKeep()) { BH.d = 0; barsShow(true); return; }
  if (!d || performance.now() - Math.max(BH.inp, TT.inp) > 1200) return;   /* la movió la página, no la persona */
  if ((d > 0) !== (BH.d > 0)) BH.d = 0;
  BH.d += d;
  if (BH.d > 24) barsShow(false); else if (BH.d < -24) barsShow(true);
}
function wireBars() {
  window.addEventListener('keydown', (e) => {          /* las teclas que mueven la página (no dentro de un cuadro de texto) */
    const t = e.target; if (t && t.closest && t.closest('input, textarea, select, [contenteditable]')) return;
    if (/^(ArrowDown|ArrowUp|PageDown|PageUp|Home|End| )$/.test(e.key)) BH.inp = performance.now();
  });
  BH.y = scrollY;
  window.addEventListener('scroll', () => { if (!BH.q) { BH.q = true; requestAnimationFrame(barsCheck); } }, { passive: true });
  document.addEventListener('focusin', (e) => { if (e.target && e.target.closest && e.target.closest('#rdRun, #tabbar')) requestAnimationFrame(() => { if (barsKeep()) barsShow(true); }); });
}
'''
rep("""
/* ---------- buscar por libro, capítulo y versículo ----------""", "\n" + BARS_JS + """
/* ---------- buscar por libro, capítulo y versículo ----------""")

# ---- la cuenta: en el engrane de abajo y en la ventana de la configuración ----
ACCT_UI = r'''/* ---- la ventana de la configuración (con «Tu cuenta») y el engrane de abajo ---- */
function acctMsg(t, err) { const m = $('acMsg'); m.textContent = t || ''; m.classList.toggle('err', !!err); }
function acctFace(box, big) {                          /* la foto (si la hay) o la inicial */
  box.textContent = '';
  const n = (acct.name || acct.email || '?').trim();
  box.append(document.createTextNode(n ? n[0].toUpperCase() : '?'));
  if (acct.photo && /^https:\/\//.test(acct.photo)) {
    const im = new Image(); im.alt = ''; im.referrerPolicy = 'no-referrer'; im.decoding = 'async';
    im.onerror = () => im.remove(); im.src = acct.photo; box.append(im);
  }
}
function acctBadge(t) {                                 /* el engrane: encima, la foto o la inicial (sin sesión, una silueta) */
  const b = t.querySelector('.tab-ac'); if (!b) return;
  const on = FB_ON && !!acct, key = on ? (acct.photo || '') + '|' + (acct.name || acct.email || '') : '';
  b.hidden = !FB_ON;
  b.classList.toggle('in', on);
  b.classList.toggle('sync', on && !!syBusy);
  b.classList.toggle('err', on && !syBusy && !!syState.err);
  if (b.dataset.k !== key) {                            /* (la foto se vuelve a poner solo si cambió) */
    b.dataset.k = key;
    for (const im of b.querySelectorAll('img')) im.remove();
    const ini = b.querySelector('.ac-ini');
    if (on) { acctFace(ini, false); const im = ini.querySelector('img'); if (im) b.append(im); } else ini.textContent = '';
  }
  t.setAttribute('aria-label', 'Configuración' + (!FB_ON ? '' : !on ? ' (sin iniciar sesión)'
    : ' (' + (acct.email || acct.name) + (syBusy ? ', sincronizando' : syState.err ? ', no se pudo sincronizar' : '') + ')'));
}
function acctUi() {
  for (const t of document.querySelectorAll('.tab[data-tab="cfg"]')) acctBadge(t);
  const d = $('acctDlg');
  $('cfgAcct').hidden = !FB_ON;                         /* (sin cuentas, la configuración es solo el texto y la apariencia) */
  if (!FB_ON || !d.open) return;
  const ask = d.classList.contains('ask') && !acct;     /* al abrir la app: «Inicia sesión», con «Ahora no» */
  $('acTitle').textContent = ask ? 'Inicia sesión' : 'Configuración'; $('acLater').hidden = !ask;
  $('acOut').hidden = !!acct; $('acIn').hidden = !acct;
  if (!acct) return;
  acctFace($('acAv'), true);
  $('acName').textContent = acct.name || acct.email; $('acMail').textContent = acct.name ? acct.email : '';
  const st = $('acSt');
  st.classList.toggle('err', !syBusy && !!syState.err);
  st.textContent = syBusy ? 'Sincronizando…' : syState.err ? 'No se pudo sincronizar: ' + syState.err
    : syState.ok ? 'Todo está sincronizado (' + new Date(syState.ok).toLocaleTimeString('es-MX', { hour: 'numeric', minute: '2-digit' }) + ').' : 'Se sincroniza solo al abrir la app y al guardar algo.';
  $('acSync').disabled = !!syBusy;
}
function acctOpen(ask) {                               /* ask: al abrir la app (solo la cuenta, con «Ahora no») */
  const d = $('acctDlg');
  acctMsg('');
  d.classList.toggle('ask', ask === true && !acct);
  if (FB_ON && !FB_HERE) {                              /* (en una copia de la página en otra dirección) */
    const box = $('acGBox'); box.textContent = '';
    const p = el('p', 'ac-note', 'Para iniciar sesión, abre la app en su dirección: '), a = el('a', null, 'versoconverso.github.io');
    a.href = SITE; a.target = '_blank'; a.rel = 'noopener'; p.append(a, '.'); box.append(p);
  } else if (FB_ON && !acct) acctButton();
  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
  try { $('acTitle').focus({ preventScroll: true }); } catch (_) { /* sin foco */ }   /* (sin el anillo del foco en la x) */
  d.scrollTop = 0;
  acctUi();
}
function acctClose() { const d = $('acctDlg'); if (d.close) d.close(); else d.removeAttribute('open'); }
function acctInit() {
  const d = $('acctDlg');
  $('acX').addEventListener('click', acctClose);
  $('acLater').addEventListener('click', acctClose);
  d.addEventListener('click', (e) => { if (e.target === d) acctClose(); });     /* clic en el fondo */
  d.addEventListener('close', () => { d.classList.remove('ask'); $('acTitle').textContent = 'Configuración'; $('acLater').hidden = true; });
  acctUi();
  if (!FB_ON) return;
  $('acSync').addEventListener('click', () => syncRun());
  $('acBye').addEventListener('click', () => acctBye(false));
'''
cut('/* ---- la ventana «Tu cuenta» y el botón de arriba ---- */', "  if (!FB_HERE) return;\n  const set = Storage.prototype.setItem", ACCT_UI)

# ---- Memorizar: grupos y notas ----
rep("""const MZ_MAXC = 3000, MZ_CITE = 'conexiones-biblia-memorizar-cita';""", r"""const MZ_MAXC = 3000, MZ_CITE = 'conexiones-biblia-memorizar-cita';
/* grupos (listas; por ejemplo, los versículos de la semana de Escuela Sabática) y una nota en cada versículo (Jóvenes,
   Adultos…): g, el nombre del grupo; gt, cuándo entró al grupo (el orden dentro de él); nt, la nota. Los grupos salen de
   los versículos: un grupo sin versículos no existe. Cada dispositivo recuerda qué grupos dejó cerrados. */
const MZ_GMAX = 60, MZ_NMAX = 80, MZ_SHUT = 'conexiones-biblia-memorizar-cerrados';
const mzTxt = (s, n) => String(s == null ? '' : s).replace(/[\u0000-\u001f\u007f-\u009f\u200b-\u200f\u2028-\u202e\u2060-\u206f\ufeff]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, n);   /* texto simple, en un renglón */""" + "\n")
rep("""    r: int(o.r, -1, t0 + 1, -1), f: int(o.f, -1, t0 + 1, -1), n: int(o.n, 0, 1e6, 0), ...(c ? { c, cv } : {}) };   /* c: su propio texto; cv: de qué versión */""",
    """    r: int(o.r, -1, t0 + 1, -1), f: int(o.f, -1, t0 + 1, -1), n: int(o.n, 0, 1e6, 0), ...(c ? { c, cv } : {}),   /* c: su propio texto; cv: de qué versión */
    ...(g ? { g, gt: Math.max(0, Math.floor(+o.gt) || 0) } : {}), ...(nt ? { nt } : {}) };   /* el grupo (y desde cuándo está en él) y la nota */""")
rep("""  const c = typeof o.c === 'string' ? o.c.replace(/\\r\\n?/g, '\\n').trim().slice(0, MZ_MAXC) : '', cv = c && typeof o.cv === 'string' ? o.cv.replace(/\\s+/g, ' ').trim().slice(0, 24) : '';""",
    """  const c = typeof o.c === 'string' ? o.c.replace(/\\r\\n?/g, '\\n').trim().slice(0, MZ_MAXC) : '', cv = c && typeof o.cv === 'string' ? o.cv.replace(/\\s+/g, ' ').trim().slice(0, 24) : '';
  const g = mzTxt(o.g, MZ_GMAX), nt = mzTxt(o.nt, MZ_NMAX);""")
rep("""function mzAdd(v, x, k) {                               /* [el versículo, si es nuevo]; null si ya hay demasiados */
  let it = mzFind(v, x, k);
  if (it) return [it, false];
  const L = mzLoad(); if (L.length >= MZ_MAXN) return [null, false];
  it = { v, x, k, t: Date.now(), b: 0, d: mzToday(), r: -1, f: -1, n: 0 };""",
    """function mzAdd(v, x, k, g) {                            /* [el versículo, si es nuevo]; null si ya hay demasiados. g: su grupo */
  let it = mzFind(v, x, k);
  if (it) return [it, false];
  const L = mzLoad(); if (L.length >= MZ_MAXN) return [null, false];
  it = { v, x, k, t: Date.now(), b: 0, d: mzToday(), r: -1, f: -1, n: 0, ...(g ? { g, gt: Date.now() } : {}) };""")
rep("""  if (mzLoad().includes(it)) { m.textContent = mzVer(it) + ' · ' + mzStatus(it); return; }""",
    """  if (mzLoad().includes(it)) { m.textContent = mzVer(it) + (it.nt ? ' · ' + it.nt : '') + ' · ' + mzStatus(it); return; }""")
rep("""  const [got] = mzAdd(it.v, it.x, it.k);
  if (!got) { mzMeta('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.'); return; }
  mz.it = got;""", """  const [got] = mzAdd(it.v, it.x, it.k, it.g);
  if (!got) { mzMeta('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.'); return; }
  mz.it = got;""")
rep("""  const [got] = mzAdd(v, x, k);
  if (!got) { mzMeta('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.'); return; }
  mzOpen(got, { ...o, msg:""", """  const [got] = mzAdd(v, x, k, it.g);
  if (!got) { mzMeta('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.'); return; }
  mzOpen(got, { ...o, msg:""")
rep("""  if (mzLoad().includes(it) && !it.n && !it.c) { it.x = x; mzStore(); mzOpen(it, o); return; }   /* nuevo: cambia ahí mismo */
  mzOpen({ v, x, k, t: 0, b: 0, d: mzToday(), r: -1, f: -1, n: 0 }, o);""",
    """  if (mzLoad().includes(it) && !it.n && !it.c) { it.x = x; mzStore(); mzOpen(it, o); return; }   /* nuevo: cambia ahí mismo */
  mzOpen({ v, x, k, t: 0, b: 0, d: mzToday(), r: -1, f: -1, n: 0, ...(it.g ? { g: it.g } : {}) }, o);""")
rep("""  if (fresh) { mzFocus(true); if (o.msg) mzToast(o.msg); }   /* al empezar a memorizar: sin distracciones (el aviso, arriba) */""",
    """  if (fresh) { mzFocus(true); if (o.msg) mzToast(o.msg); }   /* al empezar a memorizar: sin distracciones (el aviso, arriba) */
  if (!o.msg && it.nt && mzFocusOn()) mzToast(it.nt);   /* su nota («Jóvenes»), unos segundos arriba */""")
rep("""  const o = $('mzOrig'); o.hidden = !it.c; o.textContent = 'Volver al texto de la ' + VERS[it.k].short;
}""", """  const o = $('mzOrig'); o.hidden = !it.c; o.textContent = 'Volver al texto de la ' + VERS[it.k].short;
  const gi = $('mzG'), ni = $('mzNt'), dl = $('mzGl');    /* su grupo y su nota (si no está en la lista, al ponerlos se agrega) */
  if (document.activeElement !== gi) gi.value = it.g || '';
  if (document.activeElement !== ni) ni.value = it.nt || '';
  dl.textContent = ''; for (const G of mzGroups()) { const op = el('option'); op.value = G.g; dl.append(op); }
}""")

MZ_LIST_JS = r'''function mzItemLi(it, t) {                              /* un versículo de la lista, con su nota (si tiene) */
  const li = el('li'), b = el('button', 'stl-it mzl-it'), x = el('button', 'mzl-x'), lab = mzLabel(it);
  b.type = 'button'; x.type = 'button';
  const ti = el('span', 'stl-t', lab);
  if (it.nt) ti.append(' ', el('span', 'mzl-nt', it.nt));
  b.append(ti);
  const pv = mzPreview(it); if (pv) b.append(el('span', 'mzl-tx', pv));
  const m = el('span', 'stl-m' + (mzDue(it, t) ? ' mzl-hoy' : ''), mzVer(it) + ' · ' + mzStatus(it, t));
  b.append(m);
  b.addEventListener('click', () => mzOpen(it));
  x.innerHTML = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>';
  x.setAttribute('aria-label', 'Quitar ' + lab); x.title = 'Quitar de la lista';
  x.addEventListener('click', () => mzAsk(li, it));
  const sh = el('button', 'mzl-x mzl-sh'); sh.type = 'button'; sh.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="18" cy="5.5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="M8.2 10.8l7.6-4.1M8.2 13.2l7.6 4.1"/></svg>';
  sh.setAttribute('aria-label', 'Compartir ' + lab); sh.title = 'Compartir';
  sh.addEventListener('click', () => mzShare(it));
  li.append(b, sh, x);
  return li;
}
/* la lista: primero los grupos (el más nuevo arriba; cada uno se abre o se cierra) y luego los que no tienen grupo */
function mzListRender() {
  const L = mzLoad(), t = mzToday(), ul = $('mzUl'), due = L.filter((it) => mzDue(it, t)).length, go = $('mzGo');
  go.hidden = !due; go.querySelector('span').textContent = 'Repasar los de hoy (' + fmt(due) + ')';
  const fa = document.activeElement, fl = fa && ul.contains(fa) && fa.tagName === 'INPUT' ? fa.closest('li.mzg') : null;   /* lo que se escribe en un grupo no se pierde */
  const keep = fl ? { g: fl.dataset.g, c: fa.className, v: fa.value, a: fa.selectionStart, b: fa.selectionEnd } : null;
  ul.textContent = '';
  if (!L.length) { ul.append(el('li', 'stl-empty', 'Todavía no tienes versículos de memoria. Escribe uno aquí arriba, o toca un versículo y elige «Memorizar».')); return; }
  const gs = mzGroups(L), shut = mzShutGet(), free = L.filter((it) => !it.g).sort((a, b) => a.d - b.d || a.v - b.v || a.x - b.x);
  if (mz.gUi && !gs.some((G) => G.g === mz.gUi.g)) mz.gUi = null;
  for (const G of gs) {
    const sh = shut.has(G.g);
    ul.append(mzGHead(G, sh, t));
    if (!sh) for (const it of G.items) { const li = mzItemLi(it, t); li.classList.add('mzl-ing'); ul.append(li); }
  }
  if (gs.length && free.length) ul.append(el('li', 'mzg-free', 'Sin grupo'));
  for (const it of free) ul.append(mzItemLi(it, t));
  if (keep) {
    const li = [...ul.querySelectorAll('li.mzg')].find((x) => x.dataset.g === keep.g), i = li && li.querySelector('input.' + keep.c.split(' ')[0]);
    if (i) { i.value = keep.v; try { i.focus({ preventScroll: true }); i.setSelectionRange(keep.a, keep.b); } catch (_) { /* sin foco */ } }
  }
}
'''
cut('function mzListRender() {', 'function mzAsk(li, it) {', MZ_LIST_JS)

MZ_GROUPS_JS = r'''/* ---- los grupos ---- */
function mzGroups(L = mzLoad()) {                       /* [{ g, items, t }]: el más nuevo primero; dentro, en el orden en que entraron */
  const m = new Map();
  for (const it of L) {
    if (!it.g) continue;
    let G = m.get(it.g); if (!G) m.set(it.g, G = { g: it.g, items: [], t: Infinity });
    G.items.push(it); G.t = Math.min(G.t, it.gt || it.t || 0);
  }
  const gs = [...m.values()];
  for (const G of gs) G.items.sort((a, b) => (a.gt || a.t || 0) - (b.gt || b.t || 0) || a.v - b.v || a.x - b.x);
  return gs.sort((a, b) => b.t - a.t || a.g.localeCompare(b.g, 'es'));
}
function mzShutGet() {
  let a = []; try { a = JSON.parse(localStorage.getItem(MZ_SHUT) || '[]'); } catch (_) { a = []; }
  return new Set(Array.isArray(a) ? a.filter((x) => typeof x === 'string') : []);
}
function mzShutSet(g, on) {
  const s = mzShutGet(); if (s.has(g) === !!on) return;
  if (on) s.add(g); else s.delete(g);
  try { localStorage.setItem(MZ_SHUT, JSON.stringify([...s].slice(-200))); } catch (_) { /* sin memoria */ }
}
const MZ_GI = {
  chev: '<svg class="mzg-ch" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 5.5l6.5 6.5L9 18.5"/></svg>',
  plus: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 5v14M5 12h14"/></svg>',
  dots: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle class="f" cx="12" cy="5" r="1.9"/><circle class="f" cx="12" cy="12" r="1.9"/><circle class="f" cx="12" cy="19" r="1.9"/></svg>'
};
function mzGHead(G, shut, t) {                          /* el renglón del grupo: abrirlo o cerrarlo, «+» (agregar) y ⋮ */
  const li = el('li', 'mzg'), h = el('div', 'mzg-h'), tb = el('button', 'mzg-t'), n = G.items.length, due = G.items.filter((it) => mzDue(it, t)).length;
  const ui = mz.gUi && mz.gUi.g === G.g ? mz.gUi.k : '';
  li.dataset.g = G.g;
  tb.type = 'button'; tb.setAttribute('aria-expanded', String(!shut)); tb.innerHTML = MZ_GI.chev;
  const tt = el('span', 'mzg-tt');
  tt.append(el('span', 'mzg-n', G.g), el('span', 'mzg-c' + (due ? ' hoy' : ''), plural(n, 'versículo', 'versículos') + (due ? ' · ' + fmt(due) + ' para hoy' : '')));
  tb.append(tt);
  tb.addEventListener('click', () => { mzShutSet(G.g, !shut); mzListRender(); mzGFocus(G.g, '.mzg-t'); });
  const add = el('button', 'mzl-x mzg-add'), mb = el('button', 'mzl-x mzg-mb'), more = ui === 'acts' || ui === 'ren' || ui === 'del';
  add.type = 'button'; add.innerHTML = MZ_GI.plus; add.setAttribute('aria-label', 'Agregar un pasaje a «' + G.g + '»'); add.title = 'Agregar un pasaje';
  mb.type = 'button'; mb.innerHTML = MZ_GI.dots; mb.setAttribute('aria-label', 'Más opciones de «' + G.g + '»'); mb.title = 'Más opciones';
  add.setAttribute('aria-expanded', String(ui === 'add')); mb.setAttribute('aria-expanded', String(more));
  add.addEventListener('click', () => mzGUi(G.g, ui === 'add' ? '' : 'add', ui === 'add' ? '.mzg-add' : '.mzg-in'));
  mb.addEventListener('click', () => mzGUi(G.g, more ? '' : 'acts', more ? '.mzg-mb' : '.mzg-acts .btn'));
  h.append(tb, add, mb); li.append(h);
  if (ui) li.append(mzGPanel(G, ui));
  return li;
}
function mzGUi(g, k, focus) { mz.gUi = k ? { g, k } : null; mzListRender(); if (focus) mzGFocus(g, focus); }
function mzGFocus(g, sel) {
  const li = [...$('mzUl').querySelectorAll('li.mzg')].find((x) => x.dataset.g === g); if (!li) return;
  const f = li.querySelector(sel) || li.querySelector('.mzg-t');
  try { f.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
  const d = $('mzList'), r = li.getBoundingClientRect(), dr = d.getBoundingClientRect();
  if (r.top < dr.top + 70 || r.top > dr.bottom - 160) d.scrollTop += r.top - dr.top - 80;   /* que se vea el grupo */
}
function mzGPanel(G, k) {                               /* debajo del renglón del grupo: agregar, opciones, otro nombre o borrar */
  const p = el('div', 'mzg-p'), n = G.items.length;
  if (k === 'add') {
    const f = el('form', 'std-add mzg-af'), inp = el('input', 'mzg-in'), b = el('button', 'btn', 'Agregar');
    f.setAttribute('autocomplete', 'off'); inp.type = 'text'; inp.placeholder = 'Juan 3:16 = Jóvenes'; inp.spellcheck = false;
    inp.setAttribute('enterkeyhint', 'done'); inp.setAttribute('aria-label', 'Versículo o pasaje para agregar a «' + G.g + '» (después de «=», una nota)');
    b.type = 'submit'; f.append(inp, b);
    f.addEventListener('submit', (e) => {
      e.preventDefault();
      const v = inp.value.trim(); if (!v) return;
      mz.undo = null;
      const r = mzAddText(v, G.g);
      if (r.n) { inp.value = ''; mzListRender(); mzGFocus(G.g, '.mzg-in'); mzLoadMiss(); }
      mzListMsg(r.msg, !r.added.length);
    });
    p.append(f, el('p', 'mzg-hint', 'Uno o varios, separados con punto y coma. Después de «=», una nota para saber de quién o de qué es (por ejemplo, Jóvenes o Adultos).'));
  } else if (k === 'acts') {
    const a = el('div', 'mzg-acts');
    const mk = (t, fn, cls, tip) => { const b = el('button', 'btn' + (cls ? ' ' + cls : ''), t); b.type = 'button'; if (tip) b.title = tip; b.addEventListener('click', fn); a.append(b); };
    mk('Practicar', () => { mz.gUi = null; const q = G.items.slice(); mzOpen(q[0], { queue: q.slice(1) }); }, 'pri', 'Practicar todos, uno tras otro');
    mk('Compartir', () => { mzGShare(G.g); mzGUi(G.g, '', '.mzg-mb'); }, '', 'Compartir el grupo con un enlace');
    mk('Cambiar el nombre', () => mzGUi(G.g, 'ren', '.mzg-rin'));
    mk('Desagrupar', () => mzGUngroup(G.g), '', 'Los versículos se quedan en tu lista, sin grupo');
    mk('Borrar', () => mzGUi(G.g, 'del', '.mzl-yes'), 'mzg-del', 'Borrar el grupo y sus versículos');
    p.append(a);
  } else if (k === 'ren') {
    const f = el('form', 'mzg-ren'), inp = el('input', 'mzg-rin'), bx = el('span', 'mzg-rb'), no = el('button', 'btn', 'Cancelar'), ok = el('button', 'btn pri', 'Guardar');
    f.setAttribute('autocomplete', 'off'); inp.type = 'text'; inp.maxLength = MZ_GMAX; inp.value = G.g;
    inp.setAttribute('aria-label', 'Nombre del grupo'); inp.setAttribute('enterkeyhint', 'done');
    no.type = 'button'; ok.type = 'submit';
    no.addEventListener('click', () => mzGUi(G.g, 'acts', '.mzg-acts .btn'));
    f.addEventListener('submit', (e) => { e.preventDefault(); mzGRename(G.g, inp.value); });
    bx.append(no, ok); f.append(inp, bx); p.append(f);
  } else if (k === 'del') {
    const q = el('div', 'mzl-q'), bx = el('span', 'mzl-qb'), no = el('button', 'btn', 'Cancelar'), yes = el('button', 'btn mzl-yes', 'Borrar');
    no.type = 'button'; yes.type = 'button'; bx.append(no, yes);
    q.append(el('span', 'mzl-qt', '¿Borrar «' + G.g + '» y ' + (n === 1 ? 'su versículo' : 'sus ' + n + ' versículos') + '? Se pierde lo que llevas de ' + (n === 1 ? 'él.' : 'cada uno.')), bx);
    no.addEventListener('click', () => mzGUi(G.g, 'acts', '.mzg-del'));
    yes.addEventListener('click', () => mzGDelete(G.g));
    p.append(q);
  }
  return p;
}
function mzListMsg(t, err) { const m = $('mzMsg'); m.textContent = t || ''; m.classList.toggle('err', !!err); }
function mzUndoMsg(msg, fn) {                           /* el aviso, con «Deshacer» */
  const m = $('mzMsg'), u = el('button', 'linkbtn', 'Deshacer'), tok = {};
  m.classList.remove('err'); m.textContent = msg + ' '; u.type = 'button'; m.append(u);
  mz.undo = tok;
  u.addEventListener('click', () => { if (mz.undo !== tok) return; mz.undo = null; fn(); });
  try { u.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
}
function mzGRename(g, name) {
  const nw = mzTxt(name, MZ_GMAX);
  mz.gUi = null;
  if (!nw || nw === g) { mzListRender(); mzGFocus(g, '.mzg-mb'); return; }
  const join = mzLoad().some((it) => it.g === nw);
  for (const it of mzLoad()) if (it.g === g) it.g = nw;
  if (mzShutGet().has(g)) { mzShutSet(g, false); mzShutSet(nw, true); }
  mzStore(); mzListRender();
  mzListMsg(join ? 'Se juntó con el grupo «' + nw + '».' : 'Ahora se llama «' + nw + '».');
  mzGFocus(nw, '.mzg-mb');
}
function mzGUngroup(g) {                                /* los versículos se quedan, sin grupo */
  const was = mzLoad().filter((it) => it.g === g).map((it) => [it, it.gt]); if (!was.length) return;
  for (const [it] of was) { delete it.g; delete it.gt; }
  mz.gUi = null; mzStore(); mzListRender();
  mzUndoMsg('Se desagrupó «' + g + '»: ' + (was.length === 1 ? 'su versículo sigue' : 'sus ' + was.length + ' versículos siguen') + ' en tu lista.', () => {
    for (const [it, gt] of was) if (mzLoad().includes(it) && !it.g) { it.g = g; it.gt = gt || Date.now(); }
    mzStore(); mzListRender(); mzListMsg('Se volvió a hacer el grupo «' + g + '».');
  });
}
function mzGDelete(g) {                                 /* el grupo y sus versículos, con «Deshacer» */
  const L = mzLoad(), gone = [];
  for (let i = L.length - 1; i >= 0; i--) if (L[i].g === g) gone.unshift([i, L.splice(i, 1)[0]]);
  if (!gone.length) return;
  mz.gUi = null; mzStore(); mzListRender();
  mzUndoMsg('Se borró «' + g + '» (' + plural(gone.length, 'versículo', 'versículos') + ').', () => {
    const M = mzLoad();
    for (const [i, it] of gone) if (!mzFind(it.v, it.x, it.k) && M.length < MZ_MAXN) M.splice(Math.min(i, M.length), 0, it);
    mzStore(); mzListRender(); mzListMsg('Se volvió a poner «' + g + '».');
  });
}
function mzLoadMiss() {                                 /* el texto de los que se agregaron: sus libros */
  const li = $('mzList'), miss = mzLoad().filter((it) => !mzHas(it));
  if (miss.length) Promise.all(miss.map((it) => loadBooks(it.k, booksOf(it.v, it.v + it.x), true))).then(() => { if (li.open) mzListRender(); }, () => {});
}
/* lo escrito para agregar: «Juan 3:16 = Jóvenes; Salmos 23:1-3 = Adultos» (o uno por renglón) → [{ q, nt }]. Sin «=», el
   renglón entero es una búsqueda de pasajes, como siempre («Juan 3:16; 5:24») */
function mzEntries(text) {
  const out = [];
  for (const line of String(text || '').split(/\r?\n/)) {
    for (const p of line.includes('=') ? line.split(';') : [line]) {
      const i = p.indexOf('='), q = (i < 0 ? p : p.slice(0, i)).trim();
      if (q) out.push({ q, nt: i < 0 ? '' : mzTxt(p.slice(i + 1), MZ_NMAX) });
    }
  }
  return out;
}
function mzAddText(text, g) {                           /* agrega los pasajes (g: a ese grupo; los que ya estaban, pasan a él) */
  const k = mainVer(), added = [], had = [], moved = [], noted = [], long = [], errs = [], t0 = Date.now();
  let full = false, n = 0, seq = 0;                     /* (seq: en el grupo, en el orden en que se escribieron) */
  for (const en of mzEntries(text)) {
    const r = parsePassages(en.q);
    errs.push(...r.errors);
    for (const b of r.blocks) {
      const x = b.v1 - b.v0;
      if (x >= MZ_MAXV) { long.push(refText(b.v0, x)); continue; }
      const old = mzFind(b.v0, x, k);
      if (!old) {
        const [it] = mzAdd(b.v0, x, k, g);
        if (!it) { full = true; continue; }
        if (g) it.gt = t0 + seq++;
        if (en.nt) it.nt = en.nt;
        added.push(mzLabel(it)); n++; continue;
      }
      let ch = false;
      if (g && old.g !== g) { old.g = g; old.gt = t0 + seq++; moved.push(mzLabel(old)); ch = true; }
      if (en.nt && old.nt !== en.nt) { old.nt = en.nt; if (!ch) noted.push(mzLabel(old)); ch = true; }
      if (ch) n++; else had.push(mzLabel(old));
    }
  }
  if (n) mzStore();
  const parts = [];
  if (added.length) parts.push('Se agregó ' + added.join('; ') + '.');
  if (had.length) parts.push((had.length === 1 ? 'Ya estaba ' : 'Ya estaban ') + had.join('; ') + '.');
  if (moved.length) parts.push((moved.length === 1 ? 'Ya estaba ' : 'Ya estaban ') + moved.join('; ') + (moved.length === 1 ? '; ahora está' : '; ahora están') + ' en «' + g + '».');
  if (noted.length) parts.push('Se cambió la nota de ' + noted.join('; ') + '.');
  if (long.length) parts.push('Para memorizar, elige hasta ' + MZ_MAXV + ' versículos (' + long.join('; ') + (long.length === 1 ? ' tiene más).' : ' tienen más).'));
  if (full) parts.push('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.');
  parts.push(...errs);
  if (!parts.length) parts.push('Escribe un versículo o un pasaje; por ejemplo, «Salmos 23:1».');
  return { n, added, msg: parts.join(' ') };
}
/* agregar lo que trae un enlace (un grupo compartido o un enlace que agrega): los nuevos, con su nota; los que ya estaban,
   con su avance (pasan al grupo, y les queda su nota si ya tenían una) */
function mzImport(g, its) {
  const L = mzLoad(), now = Date.now(), add = [], had = [];
  let full = false;
  its.forEach((q, i) => {
    let it = mzFind(q.v, q.x, q.k);
    if (it) {
      if (g && it.g !== g) { it.g = g; it.gt = now + i; }
      if (q.nt && !it.nt) it.nt = q.nt;
      had.push(mzLabel(it)); return;
    }
    if (L.length >= MZ_MAXN) { full = true; return; }
    it = { v: q.v, x: q.x, k: q.k, t: now + i, b: 0, d: mzToday(), r: -1, f: -1, n: 0, ...(g ? { g, gt: now + i } : {}), ...(q.nt ? { nt: q.nt } : {}), ...(q.c ? { c: q.c, cv: q.cv || '' } : {}) };
    L.push(it); add.push(mzLabel(it));
  });
  mzStore();
  if (g) mzShutSet(g, false);
  const parts = [];
  if (add.length) parts.push((g ? 'Se agregó al grupo «' + g + '»: ' : 'Se agregó ') + add.join('; ') + '.');
  if (had.length) parts.push('Ya tenías ' + had.join('; ') + (g ? (had.length === 1 ? '; ahora está en el grupo.' : '; ahora están en el grupo.') : '.'));
  if (full) parts.push('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.');
  return parts.join(' ');
}
/* compartir un grupo: un mensaje con cada cita (su nota y su texto) y un enlace que lleva el grupo (#memorizar=… con G y la
   lista; con la sesión iniciada, uno corto: #m=…). Al abrirlo, se ve qué trae y se pregunta antes de agregarlo */
const mzGHash = (g, its, own) => '#memorizar=' + stB64(JSON.stringify({ v: 1, G: g, it: its.map((it) => { const a = [it.v, it.x, it.k, it.nt || '']; if (own && it.c) a.push(it.c, it.cv || ''); return a; }) }));
async function mzGShare(g) {
  const G = mzGroups().find((x) => x.g === g); if (!G) return;
  let h = mzGHash(g, G.items, true); if (h.length > 90000) h = mzGHash(g, G.items, false);   /* (muy largo: sin los textos propios) */
  const id = await linkShort('m', h.slice(11), 1500);
  const out = ['«' + g + '»'];
  for (const it of G.items) { const tx = mzFullText(it); out.push('', mzLabel(it) + ' (' + mzVer(it) + ')' + (it.nt ? ' · ' + it.nt : '')); if (tx) out.push(tx); }
  out.push('', 'Apréndelos de memoria en Conexiones de la Biblia:', SITE + (id ? '#m=' + id : h));
  const text = out.join('\n'), data = { title: g + ' · Conexiones de la Biblia', text };
  let can = false;
  try { can = !!navigator.share && (!navigator.canShare || navigator.canShare(data)); } catch (_) { can = false; }
  if (can) {
    try { await navigator.share(data); return; }
    catch (e) { if (e && e.name === 'AbortError') return; }
  }
  const ok = await copyText(text);
  mzNote(ok ? 'Se copió el mensaje con el enlace del grupo: pégalo donde quieras compartirlo.' : 'No se pudo compartir.');
}
function mzGAsk(o) {                                    /* abrir un grupo compartido: qué trae y, si se acepta, agregarlo */
  const g = mzTxt(o.G, MZ_GMAX) || 'Grupo compartido', its = [];
  for (const a of o.it.slice(0, 100)) {
    if (!Array.isArray(a)) continue;
    const n = mzClean({ v: a[0], x: a[1], k: a[2], nt: a[3], c: a[4], cv: a[5] });
    if (n && !its.some((q) => mzId(q) === mzId(n))) its.push(n);
  }
  if (!its.length) { toast('No se pudo abrir el grupo: el enlace está incompleto.'); return; }
  addAsk({ title: 'Versículos de memoria', lead: 'Te compartieron el grupo «' + g + '», con ' + plural(its.length, 'pasaje', 'pasajes') + ':',
    rows: its.map((it) => [mzLabel(it) + ' (' + mzVer(it) + ')', it.nt]), ok: 'Agregar',
    go: () => { const msg = mzImport(g, its); mzListOpen(); mzListMsg(msg); mzGFocus(g, '.mzg-t'); } });
}
'''
rep("""function wireMz() {
  const d = $('mzDlg'), li = $('mzList'), inp = $('mzIn');""", MZ_GROUPS_JS + """function wireMz() {
  const d = $('mzDlg'), li = $('mzList'), inp = $('mzIn');""")

# el formulario de arriba: con notas («= Jóvenes») y «Nuevo grupo»; Grupo y Nota en la configuración del versículo
cut("""  $('mzAddF').addEventListener('submit', (e) => {""", """  window.addEventListener('storage', (e) => { if (e.key === MZ_KEY)""", r"""  $('mzAddF').addEventListener('submit', (e) => {
    e.preventDefault();
    const box = $('mzAddIn'), t = box.value.trim(); if (!t) return;
    mz.undo = null;
    const r = mzAddText(t, '');
    mzListMsg(r.msg, !r.added.length);
    if (r.added.length) { box.value = ''; mzLoadMiss(); }
    mzListRender();
  });
  const gf = $('mzGNew'), gb = $('mzGNewB');
  const gShow = (on) => { gf.hidden = !on; gb.setAttribute('aria-expanded', String(on)); if (on) try { $('mzGName').focus(); } catch (_) { /* sin foco */ } };
  gb.addEventListener('click', () => gShow(gf.hidden));
  $('mzGNo').addEventListener('click', () => { gShow(false); gb.focus(); });
  $('mzGName').addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); $('mzGPas').focus(); } });   /* Intro: a los pasajes */
  gf.addEventListener('submit', (e) => {
    e.preventDefault();
    const name = mzTxt($('mzGName').value, MZ_GMAX), pas = $('mzGPas').value.trim();
    if (!name) { mzListMsg('Escribe el nombre del grupo.', true); $('mzGName').focus(); return; }
    if (!pas) { mzListMsg('Escribe al menos un pasaje para el grupo.', true); $('mzGPas').focus(); return; }
    mz.undo = null;
    const r = mzAddText(pas, name);
    if (!r.n) { mzListMsg(r.msg, true); return; }
    $('mzGName').value = ''; $('mzGPas').value = ''; gShow(false);
    mzShutSet(name, false); mz.gUi = null;
    mzListRender(); mzListMsg(r.msg); mzLoadMiss();
    mzGFocus(name, '.mzg-t');
  });
  const gIn = $('mzG'), nIn = $('mzNt');                 /* en la configuración del versículo: su grupo y su nota */
  const keepIt = () => {                                 /* si no estaba en la lista, al ponerle grupo o nota se agrega */
    const was = !!mz.it && mzLoad().includes(mz.it), it = mz.it && mzKeep(mz.it);
    if (mz.it && !it) mzMeta('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.');
    return it ? [it, was ? '' : ' Se agregó a «Mis versículos de memoria».'] : [null, ''];
  };
  gIn.addEventListener('change', () => {
    const g = mzTxt(gIn.value, MZ_GMAX); gIn.value = g;
    if (!mz.it || g === (mz.it.g || '') && mzLoad().includes(mz.it)) return;
    if (!g && !mzLoad().includes(mz.it)) { delete mz.it.g; return; }
    const [it, add] = keepIt(); if (!it) return;
    if (g) { it.g = g; it.gt = Date.now(); mzShutSet(g, false); } else { delete it.g; delete it.gt; }
    mzStore(); mzOptsSync(); mzMeta((g ? 'Ahora está en el grupo «' + g + '».' : 'Ya no está en un grupo.') + add);
  });
  nIn.addEventListener('change', () => {
    const nt = mzTxt(nIn.value, MZ_NMAX); nIn.value = nt;
    if (!mz.it || nt === (mz.it.nt || '')) return;
    const [it, add] = keepIt(); if (!it) return;
    if (nt) it.nt = nt; else delete it.nt;
    mzStore(); mzMeta(add ? add.trim() : '');
  });
  for (const x of [gIn, nIn]) x.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); x.blur(); } });
""")
rep("""function mzListOpen() {
  const d = $('mzList'), m = $('mzMsg');
  m.textContent = ''; m.classList.remove('err'); mz.undo = null;""", """function mzListOpen() {
  const d = $('mzList'), m = $('mzMsg');
  m.textContent = ''; m.classList.remove('err'); mz.undo = null; mz.gUi = null;
  $('mzGNew').hidden = true; $('mzGNewB').setAttribute('aria-expanded', 'false');""")
# un grupo compartido: se pregunta antes de agregarlo
rep("""  try { o = JSON.parse(stUnB64(decodeURIComponent(raw != null ? raw : location.hash.slice(11)))); } catch (_) { o = null; }
  const p = o && Array.isArray(o.p) ? o.p : null""", """  try { o = JSON.parse(stUnB64(decodeURIComponent(raw != null ? raw : location.hash.slice(11)))); } catch (_) { o = null; }
  if (o && typeof o.G === 'string' && Array.isArray(o.it)) { mzUnhash(); mzGAsk(o); return; }   /* un grupo */
  const p = o && Array.isArray(o.p) ? o.p : null""")

# ---- enlaces que agregan, con confirmación ----
ADD_JS = r'''/* ---------- enlaces que agregan (escritos a mano; por ejemplo, en la guía de estudio) ----------
     …#agregar-estudio/El-título/juan-3:16,romanos-5:8=Una-nota
     …#agregar-memorizar/El-grupo/juan-3:16=Jóvenes,salmos-23:1-3=Adultos   (sin grupo: …#agregar-memorizar/juan-3:16)
   Los pasajes se escriben como en los demás enlaces (libro-capítulo:versículos), separados con comas. En el título, el grupo
   y las notas, «-» y «+» son espacios. Seguridad: antes de agregar, siempre se muestra lo que trae y se pregunta; solo
   agrega (no borra nada ni cambia lo que ya hay), con límites (de largo, de pasajes y de versículos), como texto simple, y
   el enlace se quita de la dirección al abrirlo (al recargar, no vuelve a preguntar). */
const ADD_RE = /^#agregar-(estudio|memorizar)(?=\/|$)/, ADD_MAX = 4000, ADD_MAXP = { estudio: ST_MAXP, memorizar: 40 };
let addGo = null;
function addWords(s) { const t = String(s || '').replace(/[-+_]/g, ' '); try { return decodeURIComponent(t); } catch (_) { return t; } }
function addRef(s) {                                    /* «juan-3:16», «1-corintios-13:4-7» → «juan 3:16», «1 corintios 13:4-7» */
  let t = String(s || ''); try { t = decodeURIComponent(t); } catch (_) { /* tal cual */ }
  t = t.replace(/[+_]/g, ' ').replace(/\s+/g, ' ').trim();
  const m = /^(.*?[^\d\s-])[-\s]+(\d[\d:.\s-]*)$/u.exec(t);
  return m ? m[1].replace(/-/g, ' ') + ' ' + m[2].replace(/\s/g, '') : t.replace(/-/g, ' ');
}
function addParse(h) {                                  /* { kind, name, items: [{ v, x, nt, label }], errors } o null */
  const m = ADD_RE.exec(h); if (!m) return null;
  const kind = m[1], r = { kind, name: '', items: [], errors: [] };
  if (h.length > ADD_MAX) { r.errors.push('el enlace es demasiado largo.'); return r; }
  const segs = h.slice(m[0].length).split('/').filter((x) => x !== '');
  let list = segs[0] || '';
  if (segs.length >= 2) { r.name = addWords(segs[0]); list = segs.slice(1).join(','); }
  r.name = mzTxt(r.name, kind === 'estudio' ? 120 : MZ_GMAX);
  const max = ADD_MAXP[kind], nmax = kind === 'estudio' ? 300 : MZ_NMAX;
  let cut = false;
  for (const raw of list.split(/[,;]/)) {
    if (cut || !raw.trim()) continue;
    const i = raw.indexOf('='), q = addRef(i < 0 ? raw : raw.slice(0, i)), nt = i < 0 ? '' : mzTxt(addWords(raw.slice(i + 1)), nmax);
    const p = parsePassages(q);
    if (!p.blocks.length) { r.errors.push(...(p.errors.length ? p.errors : ['No se entendió «' + q + '».'])); continue; }
    for (const b of p.blocks) {
      const x = b.v1 - b.v0;
      if (kind === 'memorizar' && x >= MZ_MAXV) { r.errors.push('Para memorizar, elige hasta ' + MZ_MAXV + ' versículos (' + refText(b.v0, x) + ' tiene más).'); continue; }
      if (r.items.some((y) => y.v === b.v0 && y.x === x)) continue;
      if (r.items.length >= max) { cut = true; break; }
      r.items.push({ v: b.v0, x, nt, label: refText(b.v0, x) });
    }
  }
  if (cut) r.errors.push('Solo se toman los primeros ' + max + ' pasajes.');
  return r;
}
function addAsk(o) {                                    /* o: { title, lead, rows: [[texto, nota]], warn, ok, go } */
  const d = $('addDlg'), ul = $('addUl'), w = $('addWarn');
  $('addTitle').textContent = o.title; $('addLead').textContent = o.lead;
  ul.textContent = '';
  for (const [t, nt] of o.rows) { const li = el('li', null, t); if (nt) li.append(' ', el('span', 'mzl-nt', nt)); ul.append(li); }
  w.textContent = (o.warn || []).join(' '); w.hidden = !w.textContent;
  $('addOk').textContent = o.ok || 'Agregar';
  addGo = o.go;
  stDlgShow(d); d.scrollTop = 0; ul.scrollTop = 0;
}
function addOpen() {                                    /* al abrir un enlace que agrega */
  const r = addParse(location.hash);
  if (!r) return;
  setHash(curHash() || location.pathname + location.search, false);   /* el enlace se quita de la dirección */
  if (!r.items.length) { toast('No se pudo leer el enlace' + (r.errors.length ? ': ' + r.errors[0] : '.')); return; }
  const rows = r.items.map((y) => [y.label, y.nt]);
  if (r.kind === 'estudio') {
    const ti = r.name || r.items.map((y) => y.label).join('; ').slice(0, 120);
    addAsk({ title: 'Agregar un estudio', lead: 'Este enlace agrega a «Mis estudios» el estudio «' + ti + '», con ' + plural(r.items.length, 'pasaje', 'pasajes') + ':',
      rows, warn: r.errors, ok: 'Agregar', go: () => addStudy(ti, r.items) });
  } else {
    const k = mainVer(), n = r.items.length;
    addAsk({ title: 'Agregar versículos de memoria', lead: (r.name ? 'Este enlace agrega al grupo «' + r.name + '» de tus versículos de memoria ' : 'Este enlace agrega a tus versículos de memoria ')
      + (n === 1 ? 'este pasaje' : 'estos ' + n + ' pasajes') + ' (en la ' + VERS[k].short + '):', rows, warn: r.errors, ok: 'Agregar',
      go: () => { const msg = mzImport(r.name, r.items.map((y) => ({ v: y.v, x: y.x, k, nt: y.nt }))); mzListOpen(); mzListMsg(msg); if (r.name) mzGFocus(r.name, '.mzg-t'); } });
  }
}
function addStudy(ti, items) {                          /* el estudio (si ya estaba igual, ese) y se abre */
  const its = items.map((y) => ({ v: y.v, x: y.x, n: y.nt || '' }));
  const had = stLoad().find((x) => x.ti === ti && x.it.length === its.length && x.it.every((p, i) => p.v === its[i].v && p.x === its[i].x));
  if (had) { stOpen(had, false, 'Ya tenías este estudio en «Mis estudios».'); return; }
  const x = { id: stNewId(), t: Date.now(), ti, de: '', it: its, rec: 1 };
  stLoad().unshift(x);
  if (stStore()) stOpen(x, false, 'Se agregó a «Mis estudios».');
}
function wireAdd() {
  const d = $('addDlg'), no = () => stDlgHide(d);
  $('addX').addEventListener('click', no); $('addNo').addEventListener('click', no);
  d.addEventListener('click', (e) => { if (e.target === d) no(); });     /* clic en el fondo */
  d.addEventListener('close', () => { addGo = null; });
  $('addOk').addEventListener('click', () => { const f = addGo; addGo = null; stDlgHide(d); if (f) f(); });
}
/* ---------- Lectura o Estudio en el enlace: …#juan-3/lectura, …#juan-3:16,romanos-5:8/estudio (los que se comparten lo llevan) ---------- */
function hashMode() { let h = location.hash || ''; try { h = decodeURIComponent(h); } catch (_) { /* tal cual */ } const m = /\/(lectura|estudio)$/i.exec(h); return m ? m[1].toLowerCase() : ''; }
const modeSfx = () => (rd.on ? '/lectura' : '/estudio');
'''
rep("""/* ---------- arranque ---------- */
let pending = null;""", ADD_JS + """/* ---------- arranque ---------- */
let pending = null;""")

# ---- en el arranque y al cambiar el enlace ----
rep("""  if (!t || t === 'fuentes' || /^(estudio|memorizar|e|m)=/.test(t)) return null;   /* #estudio=… y #memorizar=… los abre su propio código */""",
    """  if (!t || t === 'fuentes' || /^((estudio|memorizar|e|m)=|agregar-)/.test(t)) return null;   /* #estudio=…, #memorizar=… y #agregar-… los abre su propio código */""")
rep("""  const fromHash = pasHashText(), wq0 = fromHash ? wordQuery(fromHash) : null, sq0 = fromHash && !wq0 ? textQuery(fromHash) : null;""",
    """  const fromHash = pasHashText(), wq0 = fromHash ? wordQuery(fromHash) : null, sq0 = fromHash && !wq0 ? textQuery(fromHash) : null;
  if (fromHash) { const hm = hashMode(); if (hm) setMode(hm === 'lectura', false); }   /* …/lectura o …/estudio: así se abre (sin cambiar lo que se eligió) */""")
rep("""  if (!pas.text && !wantSrc && !/^#(estudio|memorizar|e|m)=/.test(location.hash)) startLast();   /* sin enlace: Lectura, en el último pasaje */""",
    """  if (!pas.text && !wantSrc && !/^#((estudio|memorizar|e|m)=|agregar-)/.test(location.hash)) startLast();   /* sin enlace: Lectura, en el último pasaje */""")
rep("""  if (/^#memorizar=/.test(location.hash)) mzFromHash();   /* un versículo de memoria compartido */""",
    """  if (/^#memorizar=/.test(location.hash)) mzFromHash();   /* un versículo de memoria (o un grupo) compartido */
  if (ADD_RE.test(location.hash)) addOpen();            /* un enlace que agrega (un estudio o versículos de memoria) */""")
rep("""function onHashChange() {
  if (location.hash === '#fuentes') { openSources(); return; }""", """function onHashChange() {
  if (location.hash === '#fuentes') { openSources(); return; }
  if (ADD_RE.test(location.hash)) { addOpen(); return; }""")
rep("""  const pt = pasHashText(); if (!pt) return;
  const wq = wordQuery(pt), sq = wq ? null : textQuery(pt), r = sq || wq ? null : parsePassages(pt);
  const canon = wq || (sq ? '«' + sq + '»' : r.blocks.length ? pasLabel(r.blocks) : '');
  if (!canon || canon === pas.text) return;""", """  const pt = pasHashText(); if (!pt) return;
  const hm = hashMode(), mch = !!hm && (hm === 'lectura') !== rd.on;   /* …/lectura o …/estudio */
  if (mch) setMode(hm === 'lectura', false);
  const wq = wordQuery(pt), sq = wq ? null : textQuery(pt), r = sq || wq ? null : parsePassages(pt);
  const canon = wq || (sq ? '«' + sq + '»' : r.blocks.length ? pasLabel(r.blocks) : '');
  if (!canon || canon === pas.text) { if (mch && canon) renderLista(); return; }""")
rep("""  const link = /^#(estudio|memorizar|e|m)=/.test(location.hash) || location.hash === '#fuentes', t0 = Date.now();""",
    """  const link = /^#((estudio|memorizar|e|m)=|agregar-)/.test(location.hash) || location.hash === '#fuentes', t0 = Date.now();""")
# ---- los enlaces que se comparten dicen si son de Lectura o de Estudio ----
rep("""  out.push('', SITE + '#' + pasHash(bl));""", """  out.push('', SITE + '#' + pasHash(bl) + modeSfx());""")
rep("""  out.push('', SITE + hashFor(c.v, x));""", """  out.push('', SITE + hashFor(c.v, x) + modeSfx());""")
rep("""  if (refs.length) out.push('', 'Conexiones: ' + refs.slice(0, 10).join(' · ') + (refs.length > 10 ? ' y ' + fmt(refs.length - 10) + ' más' : ''));
  out.push('', SITE + curHash());""", """  if (refs.length) out.push('', 'Conexiones: ' + refs.slice(0, 10).join(' · ') + (refs.length > 10 ? ' y ' + fmt(refs.length - 10) + ' más' : ''));
  out.push('', SITE + curHash() + modeSfx());""")

rep("""  const [got] = mzAdd(it.v, it.x, it.k); if (!got) return null;
  mz.it = got; return got;""", """  const [got] = mzAdd(it.v, it.x, it.k, it.g); if (!got) return null;   /* (con su grupo, si lo traía) */
  mz.it = got; return got;""")
# ---- Memorizar: la letra nunca por debajo de la de la página (al redondear a cuartos de px bajaba un poco: 22.25 < 22.44) ----
rep("""    tx.style.fontSize = Math.floor(f * 4) / 4 + 'px';""", """    tx.style.fontSize = Math.max(Math.floor(f * 4) / 4, floor) + 'px';   /* (redondeado, sin bajar de la de la página) */""")

# ---- los textos que mandaban a los botones de arriba: ahora, a la configuración ----
rep("""/* Estudio o Lectura, junto a la versión y a «Aa». En Lectura""", """/* Estudio o Lectura (debajo del buscador). En Lectura""")
rep("""crece poco con «Aa» (--fsr).""", """crece poco con el tamaño de letra (--fsr).""")
rep("""    <p>En el botón de la versión, junto a «Aa», se elige la versión del texto:""", """    <p>En la configuración (el engrane, abajo a la derecha) se elige la versión del texto:""")
rep("""va en rojo, en las dos versiones (se apaga en «Aa»).""", """va en rojo, en las dos versiones (se apaga en la configuración).""")
rep("""   elegida en el botón de la versión (la BES, si no se ha elegido);""", """   elegida en la configuración (la BES, si no se ha elegido);""")
rep("""Nunca baja de la letra que se lee en la página (la de «Aa»)""", """Nunca baja de la letra que se lee en la página (la del tamaño elegido)""")
rep("""También puedes elegir la Biblia en Español Sencillo con el botón de la versión, arriba.'""", """También puedes elegir la Biblia en Español Sencillo en la configuración (el engrane, abajo a la derecha).'""")
rep("""También puedes buscar en la Reina-Valera 1909 (con el botón de la versión, arriba).')""", """También puedes buscar en la Reina-Valera 1909 (en la configuración: el engrane, abajo a la derecha).')""")

# ---- la versión y sus consejos ----
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
t = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-7)))   # la hora de Navojoa
FECHA = '%d de %s de %d' % (t.day, MESES[t.month - 1], t.year)
s, n = re.subn(r"  version: 83, fecha: '[^']*',", "  version: 84, fecha: '%s'," % FECHA, s)
assert n == 1
m = re.search(r"  consejos: \[\n.*?\n  \]\n\};", s, re.S)
assert m
s = s[:m.start()] + """  consejos: [
    ['Configuración:', ' el engrane, abajo a la derecha: tu cuenta, el tamaño de letra, la versión de la Biblia y el tema (claro, oscuro o el del sistema).'],
    ['Al leer:', ' las barras de arriba y de abajo se esconden al bajar, para que veas más texto; sube un poco y vuelven.'],
    ['Memorizar:', ' haz grupos (por ejemplo, los versículos de la semana de Escuela Sabática), ponle una nota a cada versículo (Jóvenes, Adultos…) y comparte un grupo con su enlace.']
  ]
};""" + s[m.end():]

# ---- nada de lo de antes ----
for gone in ['setSizeMenu', 'setVerMenu', 'syncVerBtn', 'sizeMenu', 'verMenu', 'sizeBtn', 'verBtn', 'acctBtn', 'wireSize', 'verbox', 'sizebox', 'acct-b', 'ac-on']:
    assert gone not in s, gone
open(out, 'w', encoding='utf-8').write(s)
print('ok', len(s))
