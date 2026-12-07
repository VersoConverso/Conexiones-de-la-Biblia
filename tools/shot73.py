"""v73: en Memorizar, la letra del pasaje lo más grande que quepa (sin bajar de la letra de la página) y la pantalla completa
sin distracciones (con la letra aún más grande); el teclado no cambia la letra; girar sí; «Repasar los de hoy» sigue en
pantalla completa; al cerrar, se sale."""
import sys, os, json, re, time
sys.path.insert(0, '.'); sys.path.insert(0, './rojo')
from fontpeek import ctx
import vref
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots73/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:500] if info != '' else ''))
    if not cond: fails.append(name)
R = vref.parse_usfm_ref
J316, J1135, HEB412 = R('JHN 3:16'), R('JHN 11:35'), R('HEB 4:12')
FIT = """() => { const d = document.getElementById('mzDlg'), tx = document.getElementById('mzTx'), box = document.getElementById('mzBox'), full = document.fullscreenElement === box, sc = full ? box : d;
  const f = parseFloat(getComputedStyle(tx).fontSize), fsv = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--fs')) || 1, vis = (e) => !!e && !e.hidden && getComputedStyle(e).display !== 'none';
  const floor = (innerWidth <= 480 ? 17 : 18) * fsv;
  return { f: Math.round(f * 100) / 100, floor: Math.round(floor * 100) / 100, r: Math.round(f / floor * 100) / 100, lh: Math.round(parseFloat(getComputedStyle(tx).lineHeight) / f * 100) / 100,
    scrolls: sc.scrollHeight > sc.clientHeight + 1, sh: sc.scrollHeight, ch: sc.clientHeight, dh: Math.round(d.getBoundingClientRect().height), vh: innerHeight, vw: innerWidth,
    focus: d.classList.contains('mz-focus'), full, open: d.open, head: vis(d.querySelector('.src-head')), meta: vis(document.getElementById('mzMeta')), opts: vis(document.getElementById('mzOpts')),
    seg: vis(document.getElementById('mzSeg')), tip: vis(document.getElementById('mzTip')), btn: [document.getElementById('mzFull').getAttribute('aria-pressed'), document.getElementById('mzFull').getAttribute('aria-label')], exit: [document.getElementById('mzExit').textContent.trim(), document.getElementById('mzExit').getAttribute('aria-label')],
    wide: tx.scrollWidth <= tx.clientWidth + 1, step: (document.querySelector('#mzSeg [aria-pressed="true"]') || {}).dataset?.p, title: document.getElementById('mzTitle').textContent,
    txBottom: Math.round(tx.getBoundingClientRect().bottom), boxW: Math.round(box.getBoundingClientRect().width) }; }"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    def seed(c, mode='lectura', items=None, tam=None):
        js = ["localStorage.setItem('conexiones-biblia-modo', '%s');" % mode]
        if items is not None: js.append("localStorage.setItem('conexiones-biblia-memorizar', %s);" % json.dumps(json.dumps(items)))
        if tam: js.append("localStorage.setItem('conexiones-biblia-tamano', '%s');" % tam)
        c.add_init_script("try { if (!sessionStorage.getItem('seed')) { sessionStorage.setItem('seed', 1); %s } } catch (e) {}" % ' '.join(js))
    def phone(ver='rv', w=390, h=844):
        return ctx(b, ver=ver, viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True)
    def open_mz(p, h, v, ver_ready='.rd-v[data-v="%d"] .rd-n'):
        p.goto(base + h); p.wait_for_selector(ver_ready % v, timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(600)
        p.evaluate("(v) => document.querySelector('.rd-v[data-v=\"' + v + '\"]').scrollIntoView({ block: 'center' })", v); p.wait_for_timeout(300)
        p.tap('.rd-v[data-v="%d"] .rd-n' % v); p.wait_for_timeout(500); p.tap('#rdsMz'); p.wait_for_timeout(900)
    def step(p, s):
        if p.evaluate("() => document.getElementById('mzSeg').getClientRects().length > 0"): p.tap('#mzSeg [data-p="%s"]' % s)
        else: p.evaluate("(s) => document.querySelector('#mzSeg [data-p=\"' + s + '\"]').click()", s)   # (v82: en la práctica no se ven los pasos)
        p.wait_for_timeout(300)
    def mz_close(p):
        p.evaluate("() => document.getElementById('mzDlg').close()"); p.wait_for_timeout(300)

    # ---------- 1. en la ventana ----------
    print('== En la ventana: la letra lo más grande que quepa')
    c = phone(); seed(c)
    p = c.new_page(); watch(p)
    open_mz(p, '#juan-3', J316)
    s = p.evaluate(FIT)
    check('Juan 3:16: más grande que la letra de la página (y no más del tope de la configuración: 1.6, v81)', s['r'] > 1.05 and s['r'] <= 1.61 and s['wide'] and abs(s['lh'] - 1.6) < 0.02, s)
    fs = {}
    for st in ['leer', 'ocultar', 'letras', 'memoria']:
        step(p, st); x = p.evaluate(FIT); fs[st] = x['f']
        if st != 'leer':
            check(f'«{st}»: cabe sin desplazar', x['sh'] <= x['ch'] + 3, x)   # (2 px de más con la barra fija de «De memoria», ya en la v72: no se ve)
        if st == 'memoria':
            check('en el paso más alto, la ventana llena la pantalla (falta menos de un renglón) o la letra llegó al tope', x['dh'] >= x['vh'] - 22 - x['f'] * x['lh'] - 4 or x['r'] >= 2.59, x)
        p.screenshot(path=OUT + f'ventana_{st}.png')
    check('la misma letra en los cuatro pasos (las palabras no se mueven)', len(set(fs.values())) == 1, fs)
    step(p, 'leer'); p.evaluate("() => document.getElementById('mzBox').scrollIntoView()"); p.wait_for_timeout(200)
    # el teclado (más bajo) no cambia la letra; girar sí
    step(p, 'memoria'); f0 = p.evaluate(FIT)['f']
    p.set_viewport_size({'width': 390, 'height': 470}); p.wait_for_timeout(600)
    f1 = p.evaluate(FIT)['f']
    p.set_viewport_size({'width': 390, 'height': 844}); p.wait_for_timeout(600)
    f2 = p.evaluate(FIT)['f']
    check('al abrirse el teclado (pantalla más baja), la letra no cambia', f0 == f1 == f2, [f0, f1, f2])
    p.set_viewport_size({'width': 844, 'height': 390}); p.wait_for_timeout(800)
    s = p.evaluate(FIT)
    check('al girar el teléfono, se ajusta otra vez (sin bajar de la letra de la página)', s['f'] != f0 and s['f'] >= s['floor'] - 0.01 and s['wide'], s)
    p.screenshot(path=OUT + 'ventana_girado.png')
    p.set_viewport_size({'width': 390, 'height': 844}); p.wait_for_timeout(800)
    check('…y al volver, como antes', p.evaluate(FIT)['f'] == f0, p.evaluate(FIT)['f'])
    mz_close(p)
    # un pasaje largo: la letra de la página y sigue abajo
    open_mz(p, '#juan-3', J316)
    for _ in range(11): p.tap('#mzMoreV'); p.wait_for_timeout(120)
    p.wait_for_timeout(400)
    s = p.evaluate(FIT)
    check('pasaje largo (Juan 3:16-27): la letra de la página, no más chica, y sigue abajo', s['title'] == 'Juan 3:16-27' and abs(s['f'] - s['floor']) < 0.3 and s['scrolls'], s)
    p.screenshot(path=OUT + 'ventana_largo.png')
    for _ in range(11): p.tap('#mzFewer'); p.wait_for_timeout(100)
    mz_close(p)
    # uno corto: hasta el tope
    open_mz(p, '#juan-11', J1135)
    s = p.evaluate(FIT)
    check('Juan 11:35 (corto): tan grande como el tope (en la configuración, 1.6 veces la de la página: v81)', abs(s['r'] - 1.6) < 0.02 and s['wide'], s)
    p.screenshot(path=OUT + 'ventana_corto.png')
    mz_close(p)

    # ---------- 2. pantalla completa ----------
    print('== Pantalla completa, sin distracciones')
    open_mz(p, '#juan-3', J316)
    fn = p.evaluate(FIT)['f']
    p.tap('#mzFull'); p.wait_for_timeout(900)
    s = p.evaluate(FIT)
    check('el botón la abre: toda la ventana (sin la pantalla completa del navegador, v74)', s['focus'] and not s['full'] and s['boxW'] == s['vw'] and s['dh'] == s['vh'], s)
    check('solo el consejo, el texto y sus botones (sin el encabezado, ni la versión, ni las opciones; v82: ni los pasos)', not s['head'] and not s['meta'] and not s['opts'] and not s['seg'] and s['tip'], s)
    check('la letra, aún más grande', s['f'] > fn and s['f'] >= s['floor'], [fn, s['f']])
    lr = p.evaluate("() => { const r = document.getElementById('mzFoot').getBoundingClientRect(); return [Math.round(r.bottom), innerHeight]; }")
    check('…y sus botones, abajo', lr[1] - lr[0] <= 24, lr)
    sg = p.evaluate("() => Math.round(document.getElementById('mzSeg').getBoundingClientRect().height)")
    check('…y los pasos, de su alto (no se estiran)', sg <= 44, sg)
    check('«Salir» (v81: con una x; cierra la práctica; v82: arriba, sin nombre)', s['exit'] == ['', 'Salir de la práctica'], s['exit'])
    p.screenshot(path=OUT + 'completa_leer.png')
    for st in ['ocultar', 'letras', 'memoria']:
        step(p, st); x = p.evaluate(FIT)
        check(f'pantalla completa, «{st}»: cabe sin desplazar, la misma letra', x['sh'] <= x['ch'] + 3 and x['f'] == s['f'] and x['focus'], x)
    p.screenshot(path=OUT + 'completa_memoria.png')
    ini = p.evaluate("() => [...document.querySelectorAll('#mzTx .mz-w .mz-a')].map((a) => a.textContent).join('')")
    p.keyboard.type(ini, delay=6); p.wait_for_timeout(500)
    check('de memoria en pantalla completa: termina bien', p.evaluate("() => document.getElementById('mzRt').textContent").startswith('¡Perfecto!') and p.evaluate(FIT)['focus'])
    p.screenshot(path=OUT + 'completa_fin.png')
    step(p, 'leer')
    p.tap('#mzFull'); p.wait_for_timeout(900)
    s = p.evaluate(FIT)
    check('la configuración otra vez (v81: ⋮ › Configuración): todo vuelve (con su letra de la ventana)', not s['focus'] and not s['full'] and s['head'] and s['meta'] and s['opts'] and abs(s['f'] - fn) < 0.3 and s['btn'][1] == 'Iniciar: practicar a pantalla completa', s)
    # «atrás» del teléfono (sale de la pantalla completa): también sale de la vista
    p.tap('#mzFull'); p.wait_for_timeout(800)
    p.keyboard.press('Escape'); p.wait_for_timeout(600)
    s = p.evaluate(FIT)
    check('«atrás» en la práctica: la cierra (v81, como «Salir»)', not s['focus'] and not s['full'] and not s['open'], s)
    if s['open']: mz_close(p)
    c.close()
    # con la letra más grande (XL)
    c = phone(); seed(c, tam='xl')
    p = c.new_page(); watch(p)
    open_mz(p, '#hebreos-4', HEB412)
    s = p.evaluate(FIT)
    check('letra XL, Hebreos 4:12: no baja de la letra XL de la página', s['f'] >= s['floor'] - 0.01 and abs(s['floor'] - 22.44) < 0.05 and s['wide'], s)
    p.screenshot(path=OUT + 'xl_ventana.png')
    p.tap('#mzFull'); p.wait_for_timeout(900)
    s2 = p.evaluate(FIT)
    check('…en pantalla completa, más grande (o igual) y todo a la vista o siguiendo abajo', s2['f'] >= s['f'] and s2['focus'], [s['f'], s2['f'], s2['scrolls']])
    p.screenshot(path=OUT + 'xl_completa.png')
    mz_close(p)
    check('cerrar la ventana sale de la pantalla completa', p.evaluate("() => document.fullscreenElement === null && !document.getElementById('mzDlg').classList.contains('mz-focus')"))
    c.close()
    # «Repasar los de hoy» en pantalla completa: sigue así, y «Listo» cierra y sale
    items = [{'v': J316, 'x': 0, 'k': 'rv', 't': 1, 'b': 1, 'd': 0, 'r': 1, 'f': 1, 'n': 1}, {'v': J1135, 'x': 0, 'k': 'rv', 't': 2, 'b': 1, 'd': 0, 'r': 1, 'f': 1, 'n': 1}]
    c = phone(); seed(c, items=items)
    p = c.new_page(); watch(p)
    p.goto(base); p.wait_for_selector('#listBody .rd-v', timeout=60000); p.wait_for_timeout(500)
    p.tap('#tabbar .tab[data-tab="mz"]'); p.wait_for_timeout(400); p.tap('#mzGo'); p.wait_for_timeout(1000)
    p.evaluate("() => document.querySelector('#mzSeg [data-p=\"memoria\"]').click()"); p.wait_for_timeout(400)   # (v78: cada uno empieza en «Leer»)
    p.tap('#mzFull'); p.wait_for_timeout(800)
    s1 = p.evaluate(FIT)
    check('de memoria, al pasar a pantalla completa, el cursor sigue listo para escribir', p.evaluate("() => document.activeElement && document.activeElement.id") == 'mzIn')
    ini = p.evaluate("() => [...document.querySelectorAll('#mzTx .mz-w .mz-a')].map((a) => a.textContent).join('')")
    p.keyboard.type(ini, delay=6); p.wait_for_timeout(500)
    nxt = p.evaluate("() => document.getElementById('mzOk').title")
    p.tap('#mzOk'); p.wait_for_timeout(1000)
    s2 = p.evaluate(FIT)
    check('«Repasar los de hoy»: al pasar al siguiente, sigue en pantalla completa (con su letra)', s1['step'] == 'memoria' and s1['focus'] and nxt == 'Listo; sigue Juan 11:35' and s2['focus'] and s2['title'] == 'Juan 11:35' and s2['f'] > s1['f'], [s1['f'], s2['f'], nxt, s2['title']])
    p.screenshot(path=OUT + 'repaso_siguiente.png')
    bar = p.evaluate("() => { const m = document.getElementById('mzFoot').getBoundingClientRect(); return [Math.round(m.bottom), innerHeight]; }")
    check('pantalla completa: lo de escribir va abajo de la pantalla (también con un versículo corto)', abs(bar[0] - bar[1]) <= 2, bar)
    p.evaluate("() => document.querySelector('#mzSeg [data-p=\"memoria\"]').click()"); p.wait_for_timeout(400)   # (v78: cada uno empieza en «Leer»)
    ini = p.evaluate("() => [...document.querySelectorAll('#mzTx .mz-w .mz-a')].map((a) => a.textContent).join('')")
    p.keyboard.type(ini, delay=6); p.wait_for_timeout(500)
    p.tap('#mzOk'); p.wait_for_timeout(900)
    check('«Listo» al final: cierra la ventana y sale de la pantalla completa', p.evaluate("() => !document.getElementById('mzDlg').open && document.fullscreenElement === null"))
    c.close()
    # computadora: Esc sale de la pantalla completa (y la ventana sigue abierta)
    c = ctx(b, ver='rv', viewport={'width': 1280, 'height': 860}); seed(c)
    p = c.new_page(); watch(p)
    p.goto(base + '#juan-3'); p.wait_for_selector('.rd-v[data-v="%d"] .rd-n' % J316, timeout=60000); p.wait_for_timeout(600)
    p.click('.rd-v[data-v="%d"] .rd-n' % J316); p.wait_for_timeout(500); p.click('#rdsMz'); p.wait_for_timeout(900)
    sw = p.evaluate(FIT)
    check('computadora: la ventana, con la letra más grande que quepa', sw['r'] > 1.05 and not sw['full'], sw)
    p.screenshot(path=OUT + 'compu_ventana.png')
    p.click('#mzFull'); p.wait_for_timeout(900)
    s = p.evaluate(FIT)
    check('computadora: pantalla completa, columna al centro y letra más grande', s['focus'] and s['f'] > sw['f'], s)
    p.screenshot(path=OUT + 'compu_completa.png')
    p.keyboard.press('Escape'); p.wait_for_timeout(900)
    s = p.evaluate(FIT)
    check('Esc: cierra la práctica (v81, como «Salir»)', not s['full'] and not s['focus'] and not s['open'], s)
    c.close()

    check('sin errores en la consola', not errs, errs[:5])
    b.close()
print('FALLAS:', len(fails)); [print('  -', f) for f in fails]
