"""v101: pantalla completa total en Memorizar (ventana abierta) y en Biblia (barras escondidas)."""
import sys
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8794/t101.html'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
KEY = 'conexiones-biblia-memorizar'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
fs = lambda pg: pg.evaluate("document.fullscreenElement === document.documentElement")
hid = lambda pg: pg.evaluate("document.body.classList.contains('bars-hid')")
NOFS = "Object.defineProperty(Document.prototype, 'fullscreenEnabled', { get: () => false });"
def setup(b, w, h, theme, extra=None):
    ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme)
    ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); } catch (e) {}")
    if extra: ctx.add_init_script(extra)
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
    pg.goto(URL, wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    return ctx, pg
def scroll(pg, dy, times=6):
    for _ in range(times): pg.mouse.wheel(0, dy); pg.wait_for_timeout(120)
    pg.wait_for_timeout(500)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'dark')]:
        ctx, pg = setup(b, w, h, theme); n = f'{w}x{h} {theme}'
        check(f'{n} al cargar: sin pantalla completa', not fs(pg))
        # ---------- Biblia: al esconder las barras ----------
        pg.mouse.move(w / 2, h / 2)
        scroll(pg, 150)
        check(f'{n} Biblia: al bajar, las barras se esconden', hid(pg))
        got = fs(pg); pend = pg.evaluate("FS.pend") if False else None
        if not got:                                      # sin un toque, el navegador no la da: el toque siguiente
            pg.mouse.click(8, h / 2); pg.wait_for_timeout(500)
        check(f'{n} Biblia: barras escondidas, pantalla completa', fs(pg) and hid(pg), 'al primer toque' if not got else 'al bajar')
        pg.screenshot(path=f'{OUT}/v101_biblia_{w}_{theme}.png')
        scroll(pg, -300, 4)
        check(f'{n} Biblia: al subir vuelven las barras y sale', not hid(pg) and not fs(pg))
        # la persona sale con el gesto: no se vuelve a pedir en el toque
        scroll(pg, -3000, 3); scroll(pg, 150)
        if not fs(pg): pg.mouse.click(8, h / 2); pg.wait_for_timeout(500)
        check(f'{n} Biblia: otra vez abajo, otra vez pantalla completa', fs(pg) and hid(pg), (fs(pg), hid(pg), pg.evaluate("[...__t.FS.want].join() + ' ' + __t.FS.pend")))
        pg.evaluate("document.fullscreenElement && document.exitFullscreen()"); pg.wait_for_timeout(400)
        pg.mouse.click(8, h / 2); pg.wait_for_timeout(400)
        check(f'{n} Biblia: si la persona sale, no se vuelve a pedir', not fs(pg))
        scroll(pg, -3000, 3); pg.wait_for_timeout(300)
        # ---------- Memorizar: con la ventana abierta ----------
        T = pg.evaluate("__t.mzToday()"); V = pg.evaluate("__t.parsePassages('Juan 3:16').blocks[0].v0")
        pg.evaluate(f"(a) => localStorage.setItem('{KEY}', JSON.stringify(a))", [{'v': V, 'x': 0, 'k': 'rv', 't': 1, 'b': 0, 'd': T, 'r': -1, 'f': -1, 'n': 0}])
        pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        pg.locator('#tabbar .tab[data-tab="mz"]').first.click(); pg.wait_for_timeout(500)
        check(f'{n} la lista de Memorizar: sin pantalla completa', not fs(pg))
        pg.locator('#mzUl .mzl-it').first.click(); pg.wait_for_timeout(1500)
        check(f'{n} Memorizar: al abrir la práctica, pantalla completa', fs(pg) and pg.evaluate("document.getElementById('mzDlg').open"))
        check(f'{n} Memorizar: la ventana se ve encima', pg.evaluate("(() => { const r = document.getElementById('mzTx').getBoundingClientRect(); const e = document.elementFromPoint(r.left + 5, r.top + 5); return !!e && !!e.closest('#mzDlg'); })()"))
        pg.wait_for_timeout(3500)
        pg.screenshot(path=f'{OUT}/v101_memorizar_{w}_{theme}.png')
        for _ in range(3): pg.evaluate("document.getElementById('mzOn').click()"); pg.wait_for_timeout(250)
        check(f'{n} Memorizar: sigue en pantalla completa en los niveles', fs(pg) and pg.evaluate("__t.mz.p") == 'memoria')
        pg.evaluate("document.getElementById('mzCfg').click()"); pg.wait_for_timeout(300)
        check(f'{n} Memorizar: en la configuración, también', fs(pg))
        pg.evaluate("document.getElementById('mzFull').click()"); pg.wait_for_timeout(300)
        pg.evaluate("document.getElementById('mzExit').click()"); pg.wait_for_timeout(500)
        check(f'{n} Memorizar: al cerrar, sale de la pantalla completa', not fs(pg) and not pg.evaluate("document.getElementById('mzDlg').open"))
        pg.locator('#mzUl .mzl-it').first.click(); pg.wait_for_timeout(1200)
        pg.evaluate("document.fullscreenElement && document.exitFullscreen()"); pg.wait_for_timeout(400)
        check(f'{n} Memorizar: si la persona sale, la ventana sigue igual', pg.evaluate("document.getElementById('mzDlg').open") and not fs(pg))
        pg.mouse.click(w / 2, h / 2); pg.wait_for_timeout(400)
        check(f'{n} Memorizar: y no se vuelve a pedir', not fs(pg))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
        check(f'{n} Memorizar: Esc cierra como siempre', not pg.evaluate("document.getElementById('mzDlg').open"))
        ctx.close()
    # donde el navegador no la permite (iPhone, o dentro de otra página)
    ctx, pg = setup(b, 390, 844, 'light', NOFS)
    pg.mouse.move(195, 400); scroll(pg, 150); pg.mouse.click(8, 400); pg.wait_for_timeout(300)
    check('sin pantalla completa: las barras se esconden igual, sin errores', hid(pg) and not fs(pg))
    pg.locator('#tabbar .tab[data-tab="mz"]').first.click() if not hid(pg) else None
    ctx.close(); b.close()
print('ERRORES:', errs if errs else 'ninguno')
