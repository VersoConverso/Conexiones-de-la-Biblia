"""v98: en la pantalla completa de Memorizar, después de mostrar los controles a mano ya no se esconden solos."""
import sys
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8793/t98.html'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
KEY = 'conexiones-biblia-memorizar'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
MOCK = """window.__say = null; window.SpeechRecognition = window.webkitSpeechRecognition = class { constructor() { window.__rec = this; }
  start() { setTimeout(() => { if (window.__say != null && this.onresult) this.onresult({ results: [Object.assign([{ transcript: window.__say }], { isFinal: true })] }); }, 60); }
  stop() { setTimeout(() => this.onend && this.onend(), 30); } abort() {} };"""
calm = lambda pg: pg.evaluate("document.getElementById('mzDlg').classList.contains('mz-calm')")
def tap(pg):                                             # un toque en el texto (en «Leer», muestra u oculta)
    bx = pg.locator('#mzTx').bounding_box(); pg.mouse.click(bx['x'] + bx['width'] / 2, bx['y'] + min(30, bx['height'] / 2)); pg.wait_for_timeout(250)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'dark')]:
        ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme)
        ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); } catch (e) {}")
        ctx.add_init_script(MOCK)
        ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
        pg.goto(URL, wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        n = f'{w}x{h} {theme}'
        T = pg.evaluate("__t.mzToday()"); V = pg.evaluate("['Juan 3:16', 'Salmos 23:1'].map((q) => __t.parsePassages(q).blocks[0].v0)")
        pg.evaluate(f"(a) => localStorage.setItem('{KEY}', JSON.stringify(a))", [{'v': V[0], 'x': 0, 'k': 'rv', 't': 1, 'b': 0, 'd': T, 'r': -1, 'f': -1, 'n': 0}, {'v': V[1], 'x': 0, 'k': 'rv', 't': 2, 'b': 0, 'd': T, 'r': -1, 'f': -1, 'n': 0}])
        pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        pg.locator('#tabbar .tab[data-tab="mz"]').first.click(); pg.wait_for_timeout(500)
        pg.locator('#mzUl .mzl-it').first.click(); pg.wait_for_timeout(1200)
        check(f'{n} al abrir: los controles a la vista', not calm(pg))
        pg.wait_for_timeout(3500)
        check(f'{n} la primera vez se esconden solos', calm(pg))
        tap(pg)
        check(f'{n} un toque los muestra', not calm(pg))
        pg.screenshot(path=f'{OUT}/v98_controles_{w}_{theme}.png')
        pg.wait_for_timeout(4000)
        check(f'{n} mostrados a mano: ya no se esconden solos', not calm(pg))
        tap(pg); check(f'{n} otro toque los oculta', calm(pg))
        pg.wait_for_timeout(1000); tap(pg); pg.wait_for_timeout(4000)
        check(f'{n} y otro los muestra, y se quedan', not calm(pg))
        # los niveles
        for _ in range(3): pg.evaluate("document.getElementById('mzOn').click()"); pg.wait_for_timeout(300)
        pg.keyboard.type('pdtm'); pg.wait_for_timeout(4000)
        check(f'{n} De memoria y escribiendo: siguen a la vista', not calm(pg) and pg.evaluate("__t.mz.p") == 'memoria')
        pg.evaluate("window.__say = 'porque de tal manera'"); pg.evaluate("document.getElementById('mzMic').click()"); pg.wait_for_timeout(300)
        pg.evaluate("document.getElementById('mzMic').click()"); pg.wait_for_timeout(400)
        pg.evaluate("document.getElementById('mzVozAg').click()"); pg.wait_for_timeout(4000)
        check(f'{n} después de la voz: siguen a la vista', not calm(pg))
        # configuración y regreso
        pg.evaluate("document.getElementById('mzCfg').click()"); pg.wait_for_timeout(400)
        pg.evaluate("document.getElementById('mzFull').click()"); pg.wait_for_timeout(4000)
        check(f'{n} al volver de la configuración: siguen a mano', not calm(pg))
        # cerrar y abrir otra vez: como siempre
        pg.evaluate("document.getElementById('mzExit').click()"); pg.wait_for_timeout(500)
        pg.locator('#mzUl .mzl-it').first.click(); pg.wait_for_timeout(1000); pg.wait_for_timeout(3500)
        check(f'{n} al abrir otra vez la pantalla: se esconden solos', calm(pg))
        pg.evaluate("document.getElementById('mzExit').click()"); pg.wait_for_timeout(500)
        # «Repasar los de hoy»: el siguiente sigue a mano
        pg.click('#mzGo'); pg.wait_for_timeout(1200); pg.wait_for_timeout(3500)
        check(f'{n} repasar los de hoy: se esconden solos al empezar', calm(pg))
        tap(pg); pg.evaluate("document.getElementById('mzOk').hidden = false; document.getElementById('mzOk').click()"); pg.wait_for_timeout(1300)
        t2 = pg.inner_text('#mzTitle'); pg.wait_for_timeout(4000)
        check(f'{n} el siguiente de hoy: sigue a mano', not calm(pg) and bool(t2), t2)
        ctx.close()
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
