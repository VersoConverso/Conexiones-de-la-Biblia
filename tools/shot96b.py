"""v96 (b): con el teclado abierto, la flecha para ir arriba queda abajo, sobre la barra o el teclado."""
import sys
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8791/index.html'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
M = """(() => { const t = document.getElementById('toTop').getBoundingClientRect(), bar = document.getElementById('tabbar').getBoundingClientRect();
  const barVis = !document.body.classList.contains('bars-hid') && bar.top < innerHeight - 2;
  return { kb: document.body.classList.contains('kb-open'), over: document.body.classList.contains('kb-over'), desdeAbajo: Math.round(innerHeight - t.bottom),
           huecoBarra: barVis ? Math.round(bar.top - t.bottom) : null, barVis, ih: innerHeight }; })()"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, kh, theme in [(390, 844, 340, 'light'), (360, 640, 300, 'dark'), (320, 568, 280, 'light')]:
        ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme)
        ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); } catch (e) {}")
        ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
        pg.goto(URL, wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        pg.fill('#jump', 'Juan 6'); pg.press('#jump', 'Enter'); pg.wait_for_timeout(1500)
        pg.evaluate("document.activeElement.blur(); scrollTo(0, 3000)"); pg.wait_for_timeout(500)
        # sin teclado: a un tercio
        pg.evaluate("document.getElementById('toTop').classList.add('on')"); pg.wait_for_timeout(300); r = pg.evaluate(M)
        check(f'{w}x{h} sin teclado: kb-open apagado y a un tercio', not r['kb'] and abs(r['desdeAbajo'] + 24 - round(h / 3)) <= 2, r)
        # Android: el teclado achica la página (resizes-content)
        pg.focus('#jump'); pg.wait_for_timeout(200)
        pg.set_viewport_size({'width': w, 'height': h - kh}); pg.wait_for_timeout(500)
        pg.evaluate("scrollTo(0, 3000)"); pg.wait_for_timeout(300); pg.evaluate("document.getElementById('toTop').classList.add('on')"); pg.wait_for_timeout(300); r = pg.evaluate(M)
        ok = r['kb'] and not r['over'] and ((r['barVis'] and 10 <= r['huecoBarra'] <= 14) or (not r['barVis'] and 10 <= r['desdeAbajo'] <= 14))
        check(f'{w}x{h} con teclado (Android): abajo, 12 px sobre la barra (o el borde)', ok, r)
        pg.screenshot(path=f'{OUT}/v96_teclado_{w}x{h}_{theme}.png')
        # se cierra el teclado
        pg.evaluate("document.activeElement.blur()"); pg.set_viewport_size({'width': w, 'height': h}); pg.wait_for_timeout(500)
        pg.evaluate("document.getElementById('toTop').classList.add('on')"); pg.wait_for_timeout(300); r = pg.evaluate(M)
        check(f'{w}x{h} teclado cerrado: vuelve a un tercio', not r['kb'] and abs(r['desdeAbajo'] + 24 - round(h / 3)) <= 2, r)
        # pantalla más baja sin foco en un cuadro: no es teclado
        pg.set_viewport_size({'width': w, 'height': h - kh}); pg.wait_for_timeout(400)
        check(f'{w}x{h} más baja sin cuadro con foco: no cuenta como teclado', not pg.evaluate("document.body.classList.contains('kb-open')"))
        pg.set_viewport_size({'width': w, 'height': h}); pg.wait_for_timeout(400)
        # iPhone: el teclado tapa la página sin achicarla (visualViewport más bajo)
        pg.focus('#jump'); pg.wait_for_timeout(200)
        pg.evaluate(f"""(() => {{ const vv = window.visualViewport; Object.defineProperty(vv, 'height', {{ get: () => innerHeight - {kh}, configurable: true }}); Object.defineProperty(vv, 'offsetTop', {{ get: () => 0, configurable: true }}); window.dispatchEvent(new Event('resize')); }})()""")
        pg.evaluate("scrollTo(0, 3000)"); pg.wait_for_timeout(300); pg.evaluate("document.getElementById('toTop').classList.add('on')"); pg.wait_for_timeout(300); r = pg.evaluate(M)
        check(f'{w}x{h} con teclado (iPhone): 12 px sobre el teclado', r['kb'] and r['over'] and abs(r['desdeAbajo'] - kh - 12) <= 1, r)
        ctx.close()
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
