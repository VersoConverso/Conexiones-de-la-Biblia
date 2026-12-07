"""v52: la flecha para ir arriba en textos largos."""
import sys, os
sys.path.insert(0, '.')
from fontpeek import ctx
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots52/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:300] if info else ''))
    if not cond: fails.append(name)
ST = "() => { const b = document.getElementById('toTop'), s = getComputedStyle(b); return [b.classList.contains('on'), s.visibility, +s.opacity]; }"
ON = "() => document.getElementById('toTop').classList.contains('on')"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)

    # ----- computadora, con la rueda: Salmo 119 en Lectura -----
    c = ctx(b, ver='rv', viewport={'width': 1280, 'height': 800})
    c.add_init_script("try { if (!sessionStorage.getItem('m')) { sessionStorage.setItem('m', 1); localStorage.setItem('conexiones-biblia-modo', 'lectura'); } } catch (e) {}")
    p = c.new_page(); watch(p)
    p.goto(base + '#salmos-119'); p.wait_for_selector('#listBody .rd-v', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(1200)
    check('al abrir, la flecha no se ve', p.evaluate(ST)[:2] == [False, 'hidden'], p.evaluate(ST))
    p.mouse.move(640, 420)
    for _ in range(12): p.mouse.wheel(0, 700); p.wait_for_timeout(40)
    p.wait_for_timeout(500)
    check('al bajar no aparece', not p.evaluate(ON), p.evaluate('scrollY'))
    p.mouse.wheel(0, -300); p.wait_for_timeout(500)
    check('al subir con la rueda aparece', p.evaluate(ST) == [True, 'visible', 1], p.evaluate(ST))
    p.screenshot(path=OUT + 'compu.png')
    p.wait_for_timeout(3300)
    check('a los 3 segundos se va', p.evaluate(ST)[:2] == [False, 'hidden'], p.evaluate(ST))
    p.mouse.wheel(0, -300); p.wait_for_timeout(400)
    p.mouse.move(1240, 400)                                 # el ratón encima (a media pantalla, v70): no se va
    p.wait_for_timeout(3500)
    check('con el ratón encima no se va', p.evaluate(ON))
    p.mouse.move(640, 420); p.wait_for_timeout(200)
    p.mouse.wheel(0, 300); p.wait_for_timeout(400)
    check('al bajar otra vez se va', not p.evaluate(ON))
    p.wait_for_timeout(1500)
    p.evaluate('scrollBy(0, -900)'); p.wait_for_timeout(400)
    check('si la página sube sola (sin la rueda ni el dedo), no aparece', not p.evaluate(ON), p.evaluate('scrollY'))
    p.mouse.wheel(0, -300); p.wait_for_timeout(400)
    y0 = p.evaluate('scrollY')
    p.click('#toTop'); p.wait_for_timeout(300)
    check('al tocarla se va enseguida', not p.evaluate(ON))
    p.wait_for_timeout(2500)
    check('…y llega hasta arriba (desde %d px)' % y0, p.evaluate('scrollY') == 0 and not p.evaluate(ON) and y0 > 3000, p.evaluate('scrollY'))
    p.keyboard.press('End'); p.wait_for_timeout(800)
    p.keyboard.press('PageUp'); p.wait_for_timeout(600)
    check('con el teclado (Re Pág) también aparece', p.evaluate(ON))
    # un texto corto: no aparece
    p.goto(base + '#juan-3:16'); p.wait_for_function("() => document.getElementById('lsTitle').textContent.startsWith('Juan 3:16')", timeout=30000); p.wait_for_timeout(800)
    p.evaluate('scrollTo(0, 0)'); p.wait_for_timeout(300)
    for _ in range(4): p.mouse.wheel(0, 400); p.wait_for_timeout(60)
    p.mouse.wheel(0, -300); p.wait_for_timeout(400)
    check('en un texto corto no aparece', not p.evaluate(ON), [p.evaluate('scrollY'), p.evaluate('document.documentElement.scrollHeight')])
    p.close()

    # ----- teléfono, con el dedo: Juan 3:16 en Estudio (sus 57 referencias) -----
    for scheme in ('light', 'dark'):
        c2 = ctx(b, ver='bes', viewport={'width': 412, 'height': 820}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme=scheme)
        p = c2.new_page(); watch(p)
        p.goto(base + '#juan-3:16'); p.wait_for_selector('#listBody .ls-grp .ls-vt', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(1200)
        cdp = c2.new_cdp_session(p)
        def drag(y0, y1, steps=12):                         # el dedo sobre la pantalla (eventos táctiles de verdad)
            cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': 200, 'y': y0}]})
            for i in range(1, steps + 1):
                cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': 200, 'y': y0 + (y1 - y0) * i / steps}]})
                p.wait_for_timeout(16)
            cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        for _ in range(3): drag(700, 150); p.wait_for_timeout(700)
        y1 = p.evaluate('scrollY')
        check('teléfono (%s): al bajar con el dedo no aparece' % scheme, not p.evaluate(ON) and y1 > 1500, y1)
        drag(250, 480, 10)
        p.wait_for_timeout(500)
        check('teléfono (%s): al subir con el dedo aparece' % scheme, p.evaluate(ST) == [True, 'visible', 1], [p.evaluate(ST), p.evaluate('scrollY')])
        p.screenshot(path=OUT + 'telefono_%s.png' % scheme)
        if scheme == 'light':
            r = p.evaluate("() => { const r = document.getElementById('toTop').getBoundingClientRect(); return [Math.round(r.right), Math.round(r.bottom), Math.round(r.width)]; }")
            check('a la derecha, a media pantalla (v70), de 48 px', r == [412 - 16, 820 // 2 + 24, 48], r)
            p.evaluate("document.body.classList.add('tts-on')")
            r2 = p.evaluate("() => { const r = document.getElementById('toTop').getBoundingClientRect(); return [Math.round(r.right), Math.round(r.bottom), Math.round(r.width)]; }")
            p.evaluate("document.body.classList.remove('tts-on')")
            check('con la voz, sigue a media pantalla (lejos de sus controles)', r2 == r, r2)
            p.tap('#toTop'); p.wait_for_timeout(2600)
            check('teléfono: al tocarla llega hasta arriba', p.evaluate('scrollY') == 0 and not p.evaluate(ON), p.evaluate('scrollY'))
        c2.close()
    check('sin errores en la consola', not errs, errs[:3])
    b.close()
print('FALLAS:', len(fails), fails)
