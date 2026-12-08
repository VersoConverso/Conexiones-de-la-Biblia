"""v96: la flecha para ir arriba a un tercio de la pantalla desde abajo, sin chocar con la barra de abajo."""
import sys
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8791/index.html'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
SIZES = [(390, 844, 'light'), (360, 640, 'light'), (320, 568, 'dark'), (412, 915, 'dark'), (640, 360, 'light'), (390, 420, 'light'), (1280, 800, 'light')]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in SIZES:
        ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme)
        ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); } catch (e) {}")
        ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
        pg.goto(URL, wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        pg.fill('#jump', 'Juan 6'); pg.press('#jump', 'Enter'); pg.wait_for_timeout(1500)
        pg.mouse.move(w / 2, h / 2)
        for _ in range(25): pg.mouse.wheel(0, 400); pg.wait_for_timeout(40)
        pg.wait_for_timeout(500)
        for _ in range(4): pg.mouse.wheel(0, -60); pg.wait_for_timeout(60)
        pg.wait_for_timeout(400)
        on = pg.evaluate("document.getElementById('toTop').classList.contains('on')")
        check(f'{w}x{h}: aparece la flecha', on)
        r = pg.evaluate("""(() => { const t = document.getElementById('toTop').getBoundingClientRect(), bar = document.getElementById('tabbar').getBoundingClientRect();
            return { cy: Math.round((t.top + t.bottom) / 2), desdeAbajo: Math.round(innerHeight - (t.top + t.bottom) / 2), tercio: Math.round(innerHeight / 3), hueco: Math.round(bar.top - t.bottom), barTop: Math.round(bar.top), barVisible: bar.top < innerHeight - 2 }; })()""")
        check(f'{w}x{h}: a un tercio desde abajo, o 12 px arriba de la barra', abs(r['desdeAbajo'] - r['tercio']) <= 2 or r['hueco'] >= 11, r)
        check(f'{w}x{h}: no toca la barra de abajo', r['hueco'] >= 11, r)
        pg.screenshot(path=f'{OUT}/v96_flecha_{w}x{h}_{theme}.png')
        pg.click('#toTop'); pg.wait_for_timeout(1500)
        check(f'{w}x{h}: lleva arriba', pg.evaluate('scrollY') < 5, pg.evaluate('scrollY'))
        ctx.close()
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
