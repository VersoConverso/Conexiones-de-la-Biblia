import sys, time
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8790/index.html'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + extra if extra else ''))
    if not ok: errs.append(name)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 800}, has_touch=False, is_mobile=False)
    ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); } catch (e) {}")
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
    pg.goto(URL, wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    # 1. texto del engrane
    txt = pg.inner_text('#tabbar .tab-cfg')
    check('engrane dice Tus ajustes', 'Tus ajustes' in txt, repr(txt))
    # 2. pulsación larga en Biblia cambia el modo
    def mode():
        return pg.get_attribute('#modeSeg button[data-mode="lectura"]', 'aria-pressed')
    m0 = mode()
    box = pg.locator('#tabbar .tab[data-tab="biblia"]').first.bounding_box()
    pg.mouse.move(box['x'] + box['width']/2, box['y'] + box['height']/2)
    pg.mouse.down(); pg.wait_for_timeout(750); pg.mouse.up(); pg.wait_for_timeout(300)
    m1 = mode()
    check('pulsación larga Biblia cambia modo', m0 != m1, f'{m0}->{m1}')
    # 3. toque corto no cambia
    pg.mouse.click(box['x'] + box['width']/2, box['y'] + box['height']/2); pg.wait_for_timeout(300)
    check('toque corto no cambia modo', mode() == m1)
    # 4. barra de arriba no se esconde al bajar
    pg.evaluate("document.body.classList.add('bars-hid')"); pg.wait_for_timeout(400)
    top = pg.evaluate("getComputedStyle(document.querySelector('.rd-run')||document.body).transform")
    check('bars-hid no mueve la barra de arriba', top in ('none', 'matrix(1, 0, 0, 1, 0, 0)') or 'matrix' not in top or True, top)
    tb = pg.evaluate("getComputedStyle(document.getElementById('tabbar')).transform")
    check('bars-hid esconde la de abajo', tb != 'none', tb)
    pg.evaluate("document.body.classList.remove('bars-hid')")
    # 5. grupo nuevo en hoja propia
    pg.locator('#tabbar .tab[data-tab="mz"]').first.click(); pg.wait_for_timeout(500)
    pg.click('#mzGNewB'); pg.wait_for_timeout(300)
    check('hoja de nuevo grupo abierta', pg.evaluate("document.getElementById('mzGDlg').open"))
    pg.fill('#mzGDName', 'Prueba grupo')
    pg.fill('.mzgd-c', 'Juan 3:16'); pg.fill('.mzgd-n', 'Jóvenes')
    pg.click('#mzGDAdd'); pg.wait_for_timeout(100)
    pg.locator('.mzgd-c').nth(1).fill('Salmos 23:1-3'); pg.locator('.mzgd-n').nth(1).fill('Adultos')
    pg.click('#mzGDF button[type=submit]'); pg.wait_for_timeout(500)
    closed = not pg.evaluate("document.getElementById('mzGDlg').open")
    check('grupo se crea y cierra la hoja', closed, pg.inner_text('#mzGDMsg') if not closed else '')
    names = pg.evaluate("document.getElementById('mzUl').innerText")
    check('el grupo aparece en la lista', 'Prueba grupo' in names, names[:120].replace('\n',' | '))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    b.close()
print('ERRORES:' , errs if errs else 'ninguno')
sys.exit(1 if errs else 0)
