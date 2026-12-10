"""v110: deslizar hacia arriba desde abajo en la ventana de Memorizar trae los controles (toques reales por CDP)."""
import sys
from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8805/'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
CALM = "document.getElementById('mzDlg').classList.contains('mz-calm')"
def swipe(cdp, pg, x0, y0, x1, y1, steps=8):
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x0, 'y': y0}]})
    for i in range(1, steps + 1):
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x0 + (x1 - x0) * i / steps, 'y': y0 + (y1 - y0) * i / steps}]})
        pg.wait_for_timeout(16)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
def calm(pg):
    pg.evaluate("__t.mzCalm(true)"); pg.wait_for_timeout(500)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark')]:
        n = f'{w} {theme}'
        ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme, has_touch=True, is_mobile=True, device_scale_factor=2)
        ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); localStorage.setItem('conexiones-biblia-pantalla-completa', '0'); } catch (e) {}")
        ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
        pg.goto(BASE + 't.html', wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        cdp = ctx.new_cdp_session(pg)
        pg.evaluate("(() => { const b = __t.parsePassages('Amós 3:7').blocks[0]; const [it] = __t.mzAdd(b.v0, 0, 'rv'); __t.mzStore(); __t.mzOpen(it); })()"); pg.wait_for_timeout(800)
        check(f'{n} al abrir: controles a la vista', not pg.evaluate(CALM))
        calm(pg)
        tr = pg.evaluate("[getComputedStyle(document.getElementById('mzTop')).transform, getComputedStyle(document.getElementById('mzFoot')).transform]")
        def ty(m): return float(m.split(',')[5].rstrip(')')) if m.startswith('matrix') else 0
        check(f'{n} escondidos: la fila de arriba sale hacia arriba y la barra hacia abajo', ty(tr[0]) < 0 and ty(tr[1]) > 0, tr)
        pg.screenshot(path=f'{OUT}/v110_escondidos_{w}_{theme}.png')
        # deslizar desde la orilla de abajo (se anota la posición de la × y de la barra en cada cuadro)
        pg.evaluate("""(() => { const L = window.__mv = []; const t0 = performance.now();
          const f = () => { const a = document.getElementById('mzExit').getBoundingClientRect(), b = document.getElementById('mzFoot').getBoundingClientRect();
            L.push([Math.round(a.top), Math.round(b.top)]); if (performance.now() - t0 < 1500) requestAnimationFrame(f); }; requestAnimationFrame(f); })()""")
        swipe(cdp, pg, w / 2, h - 4, w / 2, h - 160)
        pg.wait_for_timeout(1500)
        mv = pg.evaluate("window.__mv")
        xs = [m[0] for m in mv]; fs = [m[1] for m in mv]
        check(f'{n} la × baja desde arriba (pasos intermedios)', xs[0] < 0 and xs[-1] > 0 and len(set(xs)) >= 4 and xs == sorted(xs), (xs[0], xs[-1], len(set(xs))))
        check(f'{n} la barra sube desde abajo (pasos intermedios)', fs[0] >= h - 2 and fs[-1] < h - 40 and len(set(fs)) >= 4 and fs == sorted(fs, reverse=True), (fs[0], fs[-1], len(set(fs))))
        calm(pg); swipe(cdp, pg, w / 2, h - 4, w / 2, h - 160); pg.wait_for_timeout(150)
        pg.screenshot(path=f'{OUT}/v110_apareciendo_{w}_{theme}.png', animations='allow')
        pg.wait_for_timeout(500)
        tr = pg.evaluate("[getComputedStyle(document.getElementById('mzTop')).transform, getComputedStyle(document.getElementById('mzFoot')).transform]")
        check(f'{n} deslizar desde la orilla: aparecen', not pg.evaluate(CALM) and pg.evaluate("__t.mz.manual") and tr == ['none', 'none'], tr)
        xr = pg.evaluate("(() => { const r = document.getElementById('mzExit').getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight; })()")
        check(f'{n} la × de arriba está a la vista', xr)
        pg.screenshot(path=f'{OUT}/v110_aparecidos_{w}_{theme}.png')
        # ya a la vista: deslizar no los esconde
        swipe(cdp, pg, w / 2, h - 4, w / 2, h - 160); pg.wait_for_timeout(300)
        check(f'{n} ya a la vista, deslizar no los esconde', not pg.evaluate(CALM))
        # desde la franja de abajo (no la orilla)
        calm(pg); swipe(cdp, pg, w / 2, h - h * 0.15, w / 2, h - h * 0.15 - 120); pg.wait_for_timeout(300)
        check(f'{n} deslizar desde la franja de abajo: aparecen', not pg.evaluate(CALM))
        # desde la mitad: nada
        calm(pg); swipe(cdp, pg, w / 2, h / 2, w / 2, h / 2 - 150); pg.wait_for_timeout(300)
        check(f'{n} deslizar desde la mitad: siguen escondidos', pg.evaluate(CALM))
        # de lado, abajo: nada
        swipe(cdp, pg, w / 2 - 70, h - 6, w / 2 + 70, h - 20); pg.wait_for_timeout(300)
        check(f'{n} deslizar de lado abajo: siguen escondidos', pg.evaluate(CALM))
        # hacia abajo: nada
        swipe(cdp, pg, w / 2, h - 100, w / 2, h - 2); pg.wait_for_timeout(300)
        check(f'{n} deslizar hacia abajo: siguen escondidos', pg.evaluate(CALM))
        # poquito (menos de 24 px): nada
        # tocar sigue funcionando
        calm(pg)
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': w / 2, 'y': h / 2}]})
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); pg.wait_for_timeout(400)
        check(f'{n} tocar la pantalla sigue mostrándolos', not pg.evaluate(CALM))
        ctx.close()
    # tiempos: tras deslizar (a mano) se esconden a los 30 s, no a los 12
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True)
    ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); localStorage.setItem('conexiones-biblia-pantalla-completa', '0'); } catch (e) {}")
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
    pg.goto(BASE + 't.html', wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    cdp = ctx.new_cdp_session(pg)
    pg.evaluate("(() => { const b = __t.parsePassages('Amós 3:7').blocks[0]; const [it] = __t.mzAdd(b.v0, 0, 'rv'); __t.mzOpen(it); })()")
    pg.wait_for_timeout(12500)
    check('primera vez: a los 12 s se esconden', pg.evaluate(CALM))
    swipe(cdp, pg, 195, 840, 195, 700); pg.wait_for_timeout(13000)
    check('deslizado: a los 13 s siguen', not pg.evaluate(CALM))
    pg.wait_for_timeout(17500)
    check('deslizado: a los 30 s se esconden', pg.evaluate(CALM))
    ctx.close(); b.close()
print('ERRORES:', errs if errs else 'ninguno')
