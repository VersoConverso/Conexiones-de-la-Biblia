r"""v82: el menú ⋮ sin «Lo tuyo», sin el tamaño de letra ni las palabras en rojo (están abajo y en «Aa»); «Mis notas y
marcadores» y «Mis estudios» sin la copia de seguridad; Memorizar: la práctica sin los pasos (se avanza con «Siguiente
nivel», a lo ancho, arriba de los botones), con la x de salir arriba (en lugar de ⋮), compartir y la configuración abajo
a la derecha, y sin la rayita de arriba al esconderse; el título del pasaje: después del capítulo, el versículo; y al
abrir la app sin la sesión iniciada, se pide.
Uso: python3 patch_v82.py BASE.html SALIDA.html [FECHA]   (BASE: la v81 publicada)"""
import datetime, math, re, sys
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
def resub(pat, new, n=1, flags=re.S):
    global s
    s, c = re.subn(pat, new, s, flags=flags)
    assert c == n, (c, pat[:200])

XI = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>'
SHARE = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="18" cy="5.5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="M8.2 10.8l7.6-4.1M8.2 13.2l7.6 4.1"/></svg>'
def gear(cx=12, cy=12, n=8, ro=9.6, ri=7.1, ta=0.16, ba=0.25):   # un engrane de 8 dientes (la configuración)
    d, P = '', (lambda r, a: (cx + r * math.cos(a), cy + r * math.sin(a)))
    for k in range(n):
        a = 2 * math.pi * k / n - math.pi / 2
        bl, tl, tr, br, nbl = P(ri, a - ba), P(ro, a - ta), P(ro, a + ta), P(ri, a + ba), P(ri, a + 2 * math.pi / n - ba)
        if k == 0: d += 'M%.2f %.2f' % bl
        d += 'L%.2f %.2fA%.1f %.1f 0 0 1 %.2f %.2fL%.2f %.2fA%.1f %.1f 0 0 1 %.2f %.2f' % (tl + (ro, ro) + tr + br + (ri, ri) + nbl)
    return d + 'z'
GEAR = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="%s"/><circle cx="12" cy="12" r="2.9"/></svg>' % gear()
ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
BACK = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M19 12H5M11 6l-6 6 6 6"/></svg>'
OK = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'

# ======================= la versión y sus consejos =======================
rep("""  version: 81, fecha: '4 de diciembre de 2026',""", """  version: 82, fecha: '%s',""" % FECHA)
rep("""    ['Otro pasaje:', ' toca su título (por ejemplo, «Juan 3») para elegir otro libro, capítulo o versículo.'],
    ['Memorizar:', ' «Iniciar» abre la práctica a pantalla completa; en ⋮ están la configuración y compartir.'],
    ['Tu cuenta:', ' arriba, junto a «Aa», inicia sesión con Google y tendrás tus notas, estudios, versículos de memoria y ajustes en todos tus dispositivos.']""",
"""    ['Memorizar:', ' «Siguiente nivel» te lleva al nivel que sigue; abajo están compartir y la configuración, y arriba, la x para salir.'],
    ['Otro versículo:', ' toca el título del pasaje (por ejemplo, «Juan 3») y elige el libro, el capítulo y el versículo.'],
    ['Tu cuenta:', ' inicia sesión con Google y tendrás tus notas, estudios, versículos de memoria y ajustes en todos tus dispositivos.']""")

# ======================= el menú ⋮: sin «Lo tuyo» (están abajo), sin el tamaño de letra ni las palabras en rojo (en «Aa») =======================
resub(r'\n                  <div class="mn-lab" id="mnMine" role="presentation">Lo tuyo</div>.*?(?=\n                  <div class="mn-lab" id="mnView")', '')
rep("""  $('lsMkList').addEventListener('click', mkListOpen);\n""", '')
rep("""  $('lsStList').addEventListener('click', stListOpen);\n""", '')
rep("""  $('lsMzList').addEventListener('click', mzListOpen);\n""", '')
rep("""  const due = mzLoad().filter((it) => mzDue(it)).length, mn = $('lsMzN');
  mn.hidden = !due; mn.textContent = due ? fmt(due) : '';
  $('lsMzList').setAttribute('aria-label', 'Mis versículos de memoria' + (due ? ', ' + fmt(due) + ' para repasar hoy' : ''));
""", '')
resub(r"\.mn-cnt \{[^\n]*\n\.mn-cnt\[hidden\] \{ display: none; \}\n", '')
rep("""/* en el menú ⋮: tamaño de letra y versión */""", """/* en el menú ⋮: sus secciones y la versión */""")
resub(r"\.mn-sizes \{[^\n]*\n\.menu-pop \.mn-sizes button \{[^\n]*\n\.menu-pop \.mn-sizes button\[aria-checked=\"true\"\] \{[^\n]*\n", '')
rep("""  /* lo mismo en el menú ⋮ (el del título y el de la barra de arriba) */
  const lm = $('lsMenu'), lab2 = (t) => { const d = el('div', 'mn-lab', t); d.setAttribute('role', 'presentation'); return d; };
  const sp2 = el('div', 'mn-sep'), row = el('div', 'mn-sizes');
  sp2.setAttribute('role', 'separator'); row.setAttribute('role', 'group'); row.setAttribute('aria-label', 'Tamaño de letra');
  for (const [k, name, f] of SIZES) {
    const it = el('button'), a = el('span', null, 'A');
    it.type = 'button'; it.dataset.tam = k; it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', 'false');
    it.setAttribute('aria-label', 'Letra ' + name.toLowerCase()); it.title = name;
    a.style.fontSize = Math.round(15 * f) + 'px'; a.setAttribute('aria-hidden', 'true');
    it.append(a); row.append(it);
  }
  lm.append(sp2, lab2('Tamaño de letra'), row, lab2('Versión'));   /* el texto, después de «Este pasaje», «Lo tuyo» y «Vista» */""",
"""  /* la versión, también en el menú ⋮ (el del título y el de la barra de arriba); el tamaño de letra y las palabras en rojo, solo en «Aa» */
  const lm = $('lsMenu'), lab2 = (t) => { const d = el('div', 'mn-lab', t); d.setAttribute('role', 'presentation'); return d; };
  const sp2 = el('div', 'mn-sep');
  sp2.setAttribute('role', 'separator');
  lm.append(sp2, lab2('Versión'));                      /* después de «Este pasaje» y «Vista» */""")
rep("""  const wj2 = el('button'), wj2c = el('span', 'mn-chk', '✓');
  wj2.type = 'button'; wj2.dataset.wj = '1'; wj2.setAttribute('role', 'menuitemcheckbox'); wj2.setAttribute('aria-checked', String(wjOn));
  wj2c.setAttribute('aria-hidden', 'true'); wj2.append(wj2c, el('span', null, 'Palabras de Dios en rojo'));
  const sp4 = el('div', 'mn-sep'); sp4.setAttribute('role', 'separator');
  lm.append(sp4, wj2);
""", '')
rep("""    const it = e.target.closest && e.target.closest('[data-tam], [data-ver], [data-wj]'); if (!it) return;
    if (it.dataset.wj) applyWj(!wjOn, true); else if (it.dataset.ver) applyVer(it.dataset.ver, true); else applySize(it.dataset.tam, true);""",
"""    const it = e.target.closest && e.target.closest('[data-ver]'); if (!it) return;
    applyVer(it.dataset.ver, true);""")
rep("""  document.querySelectorAll('#sizeMenu [data-tam], #lsMenu [data-tam]').forEach(""", """  document.querySelectorAll('#sizeMenu [data-tam]').forEach(""")
rep("""/* lo que dicen Dios, el Ángel de Jehová y Jesús: en rojo (se apaga en «Aa» y en el menú ⋮) */""", """/* lo que dicen Dios, el Ángel de Jehová y Jesús: en rojo (se apaga en «Aa») */""")
rep("""va en rojo, en las dos versiones (se apaga en «Aa» o en el menú ⋮).""", """va en rojo, en las dos versiones (se apaga en «Aa»).""")

# ======================= sin la copia de seguridad en «Mis notas y marcadores» y en «Mis estudios» =======================
resub(r'\n    <section class="mkl-bk" aria-labelledby="stBkH">.*?</section>', '')
resub(r'\n    <section class="mkl-bk" aria-labelledby="mkBkH">.*?</section>', '')
rep("""<p class="mzl-bk">Se guardan en este dispositivo (y en tu cuenta, si iniciaste sesión). La copia de seguridad («Guardar copia», en «Mis notas y marcadores» o en «Mis estudios») también los guarda.</p>""",
    """<p class="mzl-bk">Se guardan en este dispositivo (y en tu cuenta, si iniciaste sesión).</p>""")
rep("""  $('mkSave').disabled = !all.length && !stLoad().length && !mzLoad().length;\n""", '')
resub(r"/\* ---- copia de seguridad: un archivo \.json.*?\n(?=function wireMk\(\) \{)", '')
rep("""  $('mkSave').addEventListener('click', mkExport);
  $('mkLoadBtn').addEventListener('click', () => $('mkFile').click());
  $('mkFile').addEventListener('change', (e) => { const fl = e.target.files && e.target.files[0]; if (fl) mkImport(fl); e.target.value = ''; });
""", '')
rep("""  $('stLSave').disabled = !list.length && !Object.keys(mkLoad()).length && !mzLoad().length;\n""", '')
resub(r"/\* juntar estudios de una copia de seguridad: los que faltan y los que vienen más nuevos \*/\nfunction stMerge\(arr\) \{.*?\n\}\n", '')
rep("""  $('stLSave').addEventListener('click', mkExport);
  $('stLLoad').addEventListener('click', () => $('mkFile').click());
""", '')
rep(""".mk-nb svg, .mkl-bk svg {""", """.mk-nb svg {""")
resub(r"\.mkl-bk \{[^\n]*\n\.mkl-bk \.btn \{[^\n]*\n", '')
rep("""«Mis notas y marcadores» los reúne, con copia de seguridad en un archivo. */""", """«Mis notas y marcadores» los reúne. */""")

# ======================= Memorizar: la práctica =======================
# arriba: la x de salir (en lugar de ⋮), que flota a la derecha (el texto la rodea); los pasos ya no se ven
rep("""    <div class="mz-top" id="mzTop">
      <div class="seg mz-seg\"""", """    <div class="mz-txw">
    <div class="mz-top" id="mzTop">
      <div class="seg mz-seg\"""")
resub(r'\n      <div class="menu mz-mbox"><button class="mz-dots".*?\n        </div>\n      </div>\n    </div>\n    <div class="mz-tx" id="mzTx"></div>',
      '\n      <button class="mz-xb" type="button" id="mzExit" aria-label="Salir de la práctica" title="Salir">' + XI + '</button>\n    </div>\n    <div class="mz-tx" id="mzTx"></div>\n    </div>')
# abajo: «Siguiente nivel» a lo ancho, arriba de los botones; a la derecha de ellos, compartir y la configuración
m = re.search(r'\n        <div class="mz-c mz-fwd">\n(          <button class="mz-t" type="button" id="mzBack".*?</button>)\n(          <button class="mz-t" type="button" id="mzOn".*?</button>)\n(          <button class="mz-t" type="button" id="mzOk".*?</button>)\n        </div>', s, re.S)
assert m
bk = m.group(1).replace('<span>Regresar</span>', '')
assert bk != m.group(1)
on = m.group(2).replace('aria-label="Siguiente paso: Ocultar palabras" title="Siguiente paso: Ocultar palabras">' + ARROW + '<span>Siguiente</span>',
                        'aria-label="Siguiente nivel: Ocultar palabras" title="Siguiente nivel: Ocultar palabras"><span>Siguiente nivel</span>' + ARROW)
assert on != m.group(2)
okb = m.group(3)
s = s[:m.start()] + '\n        <div class="mz-c mz-fwd">\n' + \
    '          <button class="mz-t" type="button" id="mzShare" aria-label="Compartir" title="Compartir">' + SHARE + '</button>\n' + \
    '          <button class="mz-t" type="button" id="mzCfg" aria-label="Configuración" title="Configuración">' + GEAR + '</button>\n' + \
    '        </div>' + s[m.end():]
rep("""<span>Iniciar</span></button><button class="mz-t stop" type="button" id="mzExit" aria-label="Salir de la práctica" title="Salir"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg><span>Salir</span></button></div>""",
    """<span>Iniciar</span></button></div>""")
rep("""      <div class="mz-ctl" id="mzCtl">""", """      <div class="mz-next" id="mzNext">
""" + bk.replace('          ', '        ', 1) + '\n' + on.replace('          ', '        ', 1) + '\n' + okb.replace('          ', '        ', 1) + """
      </div>
      <div class="mz-ctl" id="mzCtl">""")
rep("""    <button class="mz-wake mz-wake-t" type="button" id="mzWakeT" aria-label="Mostrar los controles" title="Mostrar los controles"></button>\n""", '')

# estilos
rep("""/* la práctica: arriba, los pasos y ⋮ (la configuración y compartir); abajo, el consejo y los controles */
.mz-top { display: flex; align-items: center; gap: 8px; }
.mz-top > .mz-seg { flex: 1 1 auto; min-width: 0; }
.mz-mbox { position: relative; flex: none; }
.mz-dots { display: grid; place-items: center; width: 40px; height: 40px; padding: 0; border: 1px solid var(--axis); border-radius: 10px; background: var(--surface); color: var(--ink); cursor: pointer; }
.mz-dots svg { width: 20px; height: 20px; fill: currentColor; stroke: none; }
.mz-dots[aria-expanded="true"] { background: var(--grid); }
.mz-dots:focus-visible { outline: 2px solid var(--focus); outline-offset: 1px; }
#mzMenu { min-width: 210px; }
""", """/* la práctica: arriba, a la derecha, la x de salir (el texto la rodea: no lo tapa); abajo, el consejo, «Siguiente nivel» y los
   controles. Los pasos ya no se ven: se avanza con «Siguiente nivel» */
.mz-txw { display: flow-root; }
.mz-top { display: flex; align-items: center; gap: 8px; }
.mzd.mz-focus .mz-top { float: right; margin: 2px 0 6px 14px; }
.mzd .mz-seg { display: none; }
.mz-xb { display: grid; place-items: center; width: 40px; height: 40px; padding: 0; border: 1px solid var(--danger); border-radius: 10px; background: var(--danger-bg); color: var(--danger); cursor: pointer; }   /* salir: rojo, con una x */
.mz-xb svg { width: 20px; height: 20px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; }
.mz-xb:focus-visible { outline: 2px solid var(--focus); outline-offset: 1px; }
@media (hover: hover) { .mz-xb:hover { background: var(--danger); color: var(--surface); } }
""")
rep("""#mzMenu button { height: 46px; font-size: 15px; }\n""", '')
rep(""".mzd.mz-focus #mzTx { margin-bottom: auto; }   /* el texto arriba; sus botones (y lo de escribir), abajo */""",
    """.mzd.mz-focus .mz-txw { margin-bottom: auto; }   /* el texto arriba; sus botones (y lo de escribir), abajo */""")
rep(""".mzd.mz-meas #mzTx { margin-bottom: 4px !important; }""", """.mzd.mz-meas .mz-txw { margin-bottom: 0 !important; }""")
rep("""/* a los pocos segundos se esconde todo menos el texto; las rayitas de arriba y de abajo lo traen otra vez */""",
    """/* a los pocos segundos se esconde todo menos el texto; la rayita de abajo lo trae otra vez */""")
rep(""".mzd.mz-focus.mz-calm .mz-wake-t { top: calc(4px + env(safe-area-inset-top, 0px)); bottom: auto; }\n""", '')
rep("""/* abajo de la ventana, fijos (con el teclado abierto, justo arriba de él): lo de «Ocultar» y de «De memoria», y los controles en
   tres partes iguales: la bocina y su velocidad; «Iniciar» (sin distracciones) o «Salir»; y «Siguiente» (desde el segundo
   paso, con «Regresar» al lado; en el último, «Listo»). Cada botón con su icono arriba y su nombre abajo; si algún nombre no
   cabe, solo los iconos. */""",
"""/* abajo de la ventana, fijos (con el teclado abierto, justo arriba de él): lo de «Ocultar» y de «De memoria»; «Siguiente nivel», a
   lo ancho (desde el segundo nivel, con «Regresar» a su izquierda; en el último, «Listo»); y los controles en tres partes
   iguales: la bocina y su velocidad; al centro, nada («Iniciar», en la configuración); y compartir y la configuración. */""")
rep(""".mz-foot > .mz-lvr, .mz-foot > .mz-mem { margin: 0 0 10px; }""", """.mz-foot > .mz-lvr, .mz-foot > .mz-mem { margin: 0 0 10px; }
.mz-next { display: flex; gap: 6px; margin: 0 0 8px; }
.mz-next > [hidden] { display: none; }
.mz-next .mz-t { flex: 1 1 auto; flex-direction: row; gap: 8px; height: 50px; }
.mz-next .mz-t > span { font-size: 16px; letter-spacing: 0; }
.mz-next #mzBack { flex: 0 0 58px; }
.mzd.mz-focus .mz-ctl .mz-t { height: 48px; }""")
rep(""".mz-t.stop { background: var(--danger-bg); border-color: var(--danger); color: var(--danger); }   /* «Salir» de la práctica: rojo, con una x */\n""", '')
rep(""".mzd:not(.mz-focus) :is(#mzTop, #mzTip, .mz-aud, .mz-fwd, #mzExit) { display: none; }""",
    """.mzd:not(.mz-focus) :is(#mzTop, #mzTip, #mzNext, .mz-aud, .mz-fwd) { display: none; }""")
rep(""".mzd:not(.mz-focus) #mzTx { margin-bottom: auto; }      /* (lo de abajo""", """.mzd:not(.mz-focus) .mz-txw { margin-bottom: auto; }   /* (lo de abajo""")
rep(""" .mz-t.go:hover { background: var(--go); opacity: 0.9; } .mz-t.stop:hover { background: var(--danger); color: var(--surface); } }""",
    """ .mz-t.go:hover { background: var(--go); opacity: 0.9; } }""")
rep(""".mzd.mz-editing :is(#mzTop, #mzSeg, #mzTx, #mzFoot, #mzOpts) { display: none; }""", """.mzd.mz-editing :is(#mzTop, #mzTx, #mzFoot, #mzOpts) { display: none; }""")

# lo que hace
rep("""/* a la derecha, «Siguiente»; desde el segundo paso, con «Regresar» (al anterior) a su lado; en el último, «Regresar» y «Listo» */
function mzFwdSync() {
  const i = MZ_STEPS.indexOf(mz.p), last = i === MZ_STEPS.length - 1, on = $('mzOn'), bk = $('mzBack');
  on.hidden = last; $('mzOk').hidden = !last; bk.hidden = i < 1;
  if (!last) { const t = 'Siguiente paso: ' + MZ_NAME[MZ_STEPS[i + 1]][1]; on.setAttribute('aria-label', t); on.title = t; }""",
"""/* «Siguiente nivel», a lo ancho; desde el segundo, con «Regresar» (al anterior) a su izquierda; en el último, «Regresar» y «Listo» */
function mzFwdSync() {
  const i = MZ_STEPS.indexOf(mz.p), last = i === MZ_STEPS.length - 1, on = $('mzOn'), bk = $('mzBack');
  on.hidden = last; $('mzOk').hidden = !last; bk.hidden = i < 1;
  if (!last) { const t = 'Siguiente nivel: ' + MZ_NAME[MZ_STEPS[i + 1]][1]; on.setAttribute('aria-label', t); on.title = t; }""")
rep("""/* ---- la práctica, a pantalla completa ----
   Al abrir un versículo para memorizar (y con «Iniciar», desde la configuración) quedan solo los pasos y ⋮ (arriba), el
   texto, y el consejo y los botones (abajo), en toda la ventana, con la letra aún más grande. No usa la pantalla completa
   del navegador (que siempre muestra su aviso para salir). A los 3 segundos sin tocarlos se desvanecen los pasos, ⋮, el
   consejo y los botones (el texto se queda), también en «De memoria» (se sigue escribiendo); tocar cualquier parte de la
   pantalla (y las rayitas de arriba y de abajo, o Tab) los trae otra vez, y tocarla con los controles a la vista los
   esconde. Menos lo que se toca para responder: una palabra que se puede ver (en «Ocultar», las ocultas; en «Iniciales»,
   todas) y, en «De memoria», el texto, que trae el teclado (ya escribiendo, también muestra u oculta). Con el resultado de
   «De memoria» a la vista, o un menú abierto, no se esconden solos. ⋮ tiene la configuración (la ventana con el versículo,
   cuántos versículos, la cita y el texto propio) y compartir. «Salir» (la x, en rojo), «atrás» o Esc cierran la práctica.
   Al pasar al siguiente de «Repasar los de hoy», sigue así. */""",
"""/* ---- la práctica, a pantalla completa ----
   Al abrir un versículo para memorizar (y con «Iniciar», desde la configuración) quedan solo la x de salir (arriba, a la
   derecha), el texto, y el consejo, «Siguiente nivel» y los botones (abajo), en toda la ventana, con la letra aún más grande.
   No usa la pantalla completa del navegador (que siempre muestra su aviso para salir). A los 3 segundos sin tocarlos se
   desvanecen la x, el consejo y los botones (el texto se queda), también en «De memoria» (se sigue escribiendo); tocar
   cualquier parte de la pantalla (y la rayita de abajo, o Tab) los trae otra vez, y tocarla con los controles a la vista los
   esconde. Menos lo que se toca para responder: una palabra que se puede ver (en «Ocultar», las ocultas; en «Iniciales»,
   todas) y, en «De memoria», el texto, que trae el teclado (ya escribiendo, también muestra u oculta). Con el resultado de
   «De memoria» a la vista, o el menú de la velocidad abierto, no se esconden solos. Abajo a la derecha, compartir y la
   configuración (la ventana con el versículo, cuántos versículos, la cita y el texto propio). La x (en rojo), «atrás» o Esc
   cierran la práctica. Al pasar al siguiente de «Repasar los de hoy», sigue así. */""")
rep("""function mzStay() { return (mz.p === 'memoria' && mz.done) || !$('mzRates').hidden || !$('mzMenu').hidden; }   /* el resultado, o un menú abierto: no se esconden */
function mzMenu(open) {                                 /* ⋮ de la práctica: la configuración y compartir */
  const m = $('mzMenu'), b = $('mzMenuBtn');
  if (m.hidden === !open) return;
  m.hidden = !open; b.setAttribute('aria-expanded', String(open));
  if (open) { clearTimeout(mz.calmT); try { m.querySelector('button').focus({ preventScroll: true }); } catch (_) { /* sin foco */ } }
  else if (mzFocusOn()) mzWake();
}""", """function mzStay() { return (mz.p === 'memoria' && mz.done) || !$('mzRates').hidden; }   /* el resultado, o el menú de la velocidad: no se esconden */""")
rep("""  if (!on) { mzMenu(false); mzRateMenu(false); mzHush(); }   /* (la configuración no tiene bocina: la voz se calla) */""",
    """  if (!on) { mzRateMenu(false); mzHush(); }            /* (la configuración no tiene bocina: la voz se calla) */""")
rep("""  for (const id of ['mzWake', 'mzWakeT']) $(id).addEventListener('click', () => mzWake());   /* las rayitas de abajo y de arriba */
  $('mzExit').addEventListener('click', () => stDlgHide(d));   /* la x: cierra la práctica */""",
    """  $('mzWake').addEventListener('click', () => mzWake());   /* la rayita de abajo */
  $('mzExit').addEventListener('click', () => stDlgHide(d));   /* la x de arriba: cierra la práctica */""")
rep("""  const mm = $('mzMenu'), mb = $('mzMenuBtn');
  mb.addEventListener('click', () => mzMenu(mm.hidden));
  mm.addEventListener('click', (e) => { if (e.target.closest && e.target.closest('button')) mzMenu(false); });
  $('mzCfg').addEventListener('click', () => mzFocus(false));   /* la configuración: la misma ventana, sin pantalla completa */
  ttsMenuKeys(mm, () => mzMenu(false), mb);
  MENUS.push(['mzMenu', () => mzMenu(false)]);         /* tocar fuera lo cierra (y ese toque no hace nada más) */
""", """  $('mzCfg').addEventListener('click', () => mzFocus(false));   /* la configuración: la misma ventana, sin pantalla completa */
""")
rep("""    if (!$('mzRates').hidden) { e.preventDefault(); mzRateMenu(false); }
    else if (!$('mzMenu').hidden) { e.preventDefault(); mzMenu(false); }
    else if (!$('mzEd').hidden) { e.preventDefault(); mzEdClose(); }""",
    """    if (!$('mzRates').hidden) { e.preventDefault(); mzRateMenu(false); }
    else if (!$('mzEd').hidden) { e.preventDefault(); mzEdClose(); }""")
rep("""/* ---- la letra del pasaje: lo más grande que quepa ----
   Se busca el tamaño más grande con el que el pasaje, con lo de arriba (la cita, los pasos y el consejo; en pantalla
   completa, solo los pasos y el consejo) y lo de abajo""", """/* ---- la letra del pasaje: lo más grande que quepa ----
   Se busca el tamaño más grande con el que el pasaje, con lo de arriba (en la configuración, la cita; en pantalla
   completa, nada: la x va a un lado del primer renglón) y lo de abajo""")

# el aviso de arriba (unos segundos), a la izquierda de la x: no la tapa, y los toques pasan
rep(""".mz-toast { position: fixed; z-index: 4; left: 50%; top: calc(12px + env(safe-area-inset-top, 0px)); transform: translateX(-50%); width: max-content; max-width: calc(100vw - 32px); padding: 9px 16px;""",
    """.mz-toast { position: fixed; z-index: 4; left: 14px; right: 66px; top: calc(12px + env(safe-area-inset-top, 0px)); width: fit-content; margin: 0 auto; padding: 9px 14px; pointer-events: none;""")

# ======================= el título del pasaje: después del capítulo, el versículo =======================
rep("""/* ---------- buscar por libro, capítulo y versículo ----------
   El título del pasaje (y «Buscar por libro y capítulo») abre la lista de los libros: tocar uno muestra sus capítulos; tocar un capítulo lo abre
   (o, con «Selección de versículo» activada, sus versículos, y tocar uno lo abre en su lugar). En ⋮: las búsquedas
   recientes, el orden de los libros (tradicional o alfabético) y la selección de versículo. Se recuerdan en el dispositivo. */""",
"""/* ---------- buscar por libro, capítulo y versículo ----------
   El título del pasaje (y «Buscar por libro y capítulo») abre la lista de los libros: tocar uno muestra sus capítulos;
   tocar un capítulo, sus versículos, y tocar uno lo abre en su lugar («Todo el capítulo», el capítulo). En ⋮: las
   búsquedas recientes y el orden de los libros (tradicional o alfabético), que se recuerda en el dispositivo. */""")
rep("""  return { orden: o && o.orden === 'alfabetico' ? 'alfabetico' : 'tradicional', versiculo: !!(o && o.versiculo) };""",
    """  return { orden: o && o.orden === 'alfabetico' ? 'alfabetico' : 'tradicional' };""")
rep("""  body.textContent = ''; body.append(el('h3', 'pk-sub', chapterName(c)), grid);
  $('pkDlg').scrollTop = 0;""", """  body.textContent = '';
  const h = el('h3', 'pk-sub', chapterName(c));
  if (pk.pick) body.append(h, grid);                    /* (para Memorizar, un versículo) */
  else {
    const top = el('div', 'pk-subr'), all = el('button', 'pk-all', 'Todo el capítulo');
    all.type = 'button'; all.dataset.all = String(c);
    top.append(h, all); body.append(top, grid);
  }
  $('pkDlg').scrollTop = 0;""")
rep("""function pkChapGo(c) {
  if (pk.pick || pkCfg().versiculo) { pkVerses(c); return; }   /* para Memorizar, siempre un versículo */
  const b = chapBook[c]; pkGo(BOOKS[b][4] === 1 ? BOOKS[b][0] : chapterName(c));
}""", """function pkChapGo(c) { pkVerses(c); }                   /* después del capítulo, el versículo */
function pkChapAll(c) { const b = chapBook[c]; pkGo(BOOKS[b][4] === 1 ? BOOKS[b][0] : chapterName(c)); }   /* «Todo el capítulo» */""")
rep("""  if (!pk.pick) {
    m.append(el('div', 'pk-sep'));
    group('Selección de versículo', '<path d="M9 7h11M9 12h11M9 17h11"/><path d="M4.5 5.5v3"/>', cfg.versiculo, [[true, 'Activado'], [false, 'Apagado']], 'versiculo');
  }
""", '')
rep("""    pkCfgSet(k, k === 'versiculo' ? b.dataset.val === 'true' : b.dataset.val);""", """    pkCfgSet(k, b.dataset.val);""")
rep("""    else if (t.dataset.c != null) pkChapGo(+t.dataset.c);""", """    else if (t.dataset.all != null) pkChapAll(+t.dataset.all);
    else if (t.dataset.c != null) pkChapGo(+t.dataset.c);""")
rep(""".pk-sub { margin: 14px 20px 12px; font: 700 24px/1.2 var(--font-body); }""", """.pk-sub { margin: 14px 20px 12px; font: 700 24px/1.2 var(--font-body); }
.pk-subr { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin: 14px 16px 12px 20px; }
.pk-subr .pk-sub { min-width: 0; margin: 0; }
.pk-all { flex: none; height: 38px; padding: 0 14px; border: 1px solid var(--axis); border-radius: 19px; background: var(--surface); color: var(--ink); font: 600 14px/1 var(--font-body); cursor: pointer; }
.pk-all:hover { background: var(--grid); }
.pk-all:focus-visible { outline: 2px solid var(--focus); outline-offset: 1px; }""")

# ======================= al abrir la app sin la sesión iniciada: se pide =======================
rep("""      <p class="ac-note" id="acOutNote">Sin iniciar sesión, todo sigue guardado solo en este dispositivo. Lo que guardes en tu cuenta solo lo puedes ver tú.</p>
    </div>""", """      <p class="ac-note" id="acOutNote">Sin iniciar sesión, todo sigue guardado solo en este dispositivo. Lo que guardes en tu cuenta solo lo puedes ver tú.</p>
      <button class="btn ac-later" type="button" id="acLater" hidden>Ahora no</button>
    </div>""")
rep(""".ac .ac-st { margin: 6px 0 0; }""", """.ac .ac-st { margin: 6px 0 0; }
.ac .ac-later { display: block; width: 100%; height: 44px; margin-top: 16px; font-weight: 600; }
.ac .ac-later[hidden] { display: none; }""")
rep("""  const d = $('acctDlg');
  if (!d.open) return;
  $('acOut').hidden = !!acct; $('acIn').hidden = !acct;""", """  const d = $('acctDlg');
  if (!d.open) return;
  const ask = d.classList.contains('ask') && !acct;     /* al abrir la app: «Inicia sesión», con «Ahora no» */
  $('acTitle').textContent = ask ? 'Inicia sesión' : 'Tu cuenta'; $('acLater').hidden = !ask;
  $('acOut').hidden = !!acct; $('acIn').hidden = !acct;""")
rep("""function acctOpen() {
  const d = $('acctDlg');
  acctMsg('');""", """function acctOpen(ask) {                               /* ask: al abrir la app (con «Ahora no») */
  const d = $('acctDlg');
  acctMsg('');
  d.classList.toggle('ask', ask === true && !acct);""")
rep("""  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
  acctUi();
}""", """  if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', '');
  if (ask === true) try { $('acTitle').focus({ preventScroll: true }); } catch (_) { /* sin foco */ }   /* (sin el anillo del foco en la x) */
  acctUi();
}""")
rep("""    <h2 id="acTitle">Tu cuenta</h2>""", """    <h2 id="acTitle" tabindex="-1">Tu cuenta</h2>""")
rep(""".ac .ac-later[hidden] { display: none; }""", """.ac .ac-later[hidden] { display: none; }
#acTitle:focus { outline: none; }""")
rep("""    acctSave(); acctMsg('');
    acctUi();
    syncRun();
  } catch (e) { acctMsg('No se pudo iniciar sesión: ' + fbErr(e), true); }""", """    acctSave(); acctMsg('');
    const asked = $('acctDlg').classList.contains('ask');
    acctUi();
    syncRun();
    if (asked) { acctClose(); toast('Sesión iniciada: ' + (acct.name || acct.email) + '.'); }   /* (se pidió al abrir: a lo que venía) */
  } catch (e) { acctMsg('No se pudo iniciar sesión: ' + fbErr(e), true); }""")
rep("""  $('acX').addEventListener('click', acctClose);
  const d = $('acctDlg');
  d.addEventListener('click', (e) => { if (e.target === d) acctClose(); });     /* clic en el fondo */""",
    """  $('acX').addEventListener('click', acctClose);
  $('acLater').addEventListener('click', acctClose);
  const d = $('acctDlg');
  d.addEventListener('click', (e) => { if (e.target === d) acctClose(); });     /* clic en el fondo */
  d.addEventListener('close', () => { d.classList.remove('ask'); $('acTitle').textContent = 'Tu cuenta'; $('acLater').hidden = true; });""")
rep("""  window.addEventListener('online', () => { if (acct) syncRun(); });
  if (acct) setTimeout(syncRun, 1200);                  /* al abrir: después de lo primero que se ve */
}""", """  window.addEventListener('online', () => { if (acct) syncRun(); });
  if (acct) setTimeout(syncRun, 1200);                  /* al abrir: después de lo primero que se ve */
  else acctAskSoon();
}
/* al abrir la app sin la sesión iniciada, se pide (cada vez que se abre; «Ahora no» o la x la dejan para la próxima vez que
   se abra). Si el enlace abre una ventana (un estudio o un versículo de memoria compartidos, las fuentes), al cerrarla.
   No se pide sin conexión, dentro de otra página ni en otra dirección (ahí no se puede iniciar sesión). */
const ASK_KEY = 'conexiones-biblia-pedir-sesion';       /* (en sessionStorage: ya se pidió en esta visita) */
function acctAskSoon() {
  try { if (sessionStorage.getItem(ASK_KEY)) return; } catch (_) { /* sin memoria: se pide */ }
  const link = /^#(estudio|memorizar|e|m)=/.test(location.hash) || location.hash === '#fuentes', t0 = Date.now();
  let seen = false;
  const tick = () => {
    if (acct) return;
    const busy = !!document.querySelector('dialog[open]');
    if (busy) seen = true;
    if (!busy && (!link || seen || Date.now() - t0 > 15000)) { acctAsk(); return; }
    setTimeout(tick, 400);
  };
  tick();
}
function acctAsk() {
  let framed = true; try { framed = window.self !== window.top; } catch (_) { /* dentro de otra página */ }
  if (acct || !FB_HERE || framed || navigator.onLine === false) return;   /* (dentro de otra página, no) */
  try { if (sessionStorage.getItem(ASK_KEY)) return; sessionStorage.setItem(ASK_KEY, '1'); } catch (_) { /* sin memoria */ }
  acctOpen(true);
}""")

open(out, 'w', encoding='utf-8').write(s)
print('ok', out, len(s.encode('utf-8')), FECHA)
