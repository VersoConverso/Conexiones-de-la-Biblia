"""v109: pantalla completa desde el inicio (al primer toque) y Proyectar sin pedirla otra vez."""
import sys
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8803/t109.html'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
FSE = "document.fullscreenElement ? (document.fullscreenElement.id || document.fullscreenElement.tagName) : null"
def setup(b, w, h, theme, off=False):
    ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme)
    ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999');"
                        + (" localStorage.setItem('conexiones-biblia-pantalla-completa', '0');" if off else "") + " } catch (e) {}")
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
    pg.goto(URL, wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    return ctx, pg
def tap(pg): pg.mouse.click(5, 300); pg.wait_for_timeout(600)
def proj(pg):
    pg.evaluate("__t.pjOpen(() => __t.pjChapter(__t.parsePassages('Juan 3:16').blocks[0].v0), null)"); pg.wait_for_timeout(1200)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'dark')]:
        n = f'{w}x{h} {theme}'
        ctx, pg = setup(b, w, h, theme)
        check(f'{n} al abrir: pendiente, sin pedirla aún', pg.evaluate(FSE) is None and pg.evaluate("__t.FS.want.has('app') && __t.FS.pend"))
        tap(pg)
        check(f'{n} primer toque: pantalla completa', pg.evaluate(FSE) == 'HTML', pg.evaluate(FSE))
        pg.screenshot(path=f'{OUT}/v109_inicio_{w}_{theme}.png')
        proj(pg)
        check(f'{n} Proyectar: no la pide otra vez', pg.evaluate(FSE) == 'HTML' and pg.evaluate("document.getElementById('pj').open"), pg.evaluate(FSE))
        pg.screenshot(path=f'{OUT}/v109_proyectar_{w}_{theme}.png')
        if w == 1280:
            pg.keyboard.press('f'); pg.wait_for_timeout(500)
            check(f'{n} F con la de antes: la quita', pg.evaluate(FSE) is None)
            pg.keyboard.press('f'); pg.wait_for_timeout(500)
            check(f'{n} F otra vez: la de la proyección', pg.evaluate(FSE) == 'pjIn', pg.evaluate(FSE))
            pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
            if pg.evaluate("document.getElementById('pj').open"): pg.click('#pjX'); pg.wait_for_timeout(500)
            check(f'{n} al cerrar: sale la de la proyección', pg.evaluate(FSE) is None and not pg.evaluate("document.getElementById('pj').open"))
        else:
            pg.evaluate("document.getElementById('pjX').click()"); pg.wait_for_timeout(600)
            check(f'{n} al cerrar Proyectar: sigue en pantalla completa', pg.evaluate(FSE) == 'HTML' and not pg.evaluate("document.getElementById('pj').open"), pg.evaluate(FSE))
            pg.evaluate("document.exitFullscreen()"); pg.wait_for_timeout(500)
            tap(pg)
            check(f'{n} si sales tú: no la pide otra vez', pg.evaluate(FSE) is None and not pg.evaluate("__t.FS.want.size"))
        ctx.close()
        # interruptor en Mis ajustes
        ctx, pg = setup(b, w, h, theme, off=True)
        tap(pg)
        check(f'{n} apagada: el toque no la pide', pg.evaluate(FSE) is None)
        pg.locator('#tabbar .tab[data-tab="cfg"]').first.click(); pg.wait_for_timeout(800)
        pg.locator('#cfgFsRow').scroll_into_view_if_needed()
        check(f'{n} el interruptor se ve, apagado', pg.is_visible('#cfgFsRow') and not pg.is_checked('#cfgFs'))
        pg.click('#cfgFsRow'); pg.wait_for_timeout(600)
        check(f'{n} al encenderlo: pantalla completa y guardado', pg.evaluate(FSE) == 'HTML' and pg.evaluate("localStorage.getItem('conexiones-biblia-pantalla-completa')") is None)
        pg.screenshot(path=f'{OUT}/v109_ajustes_{w}_{theme}.png')
        pg.click('#cfgFsRow'); pg.wait_for_timeout(600)
        check(f'{n} al apagarlo: sale', pg.evaluate(FSE) is None and pg.evaluate("localStorage.getItem('conexiones-biblia-pantalla-completa')") == '0')
        ctx.close()
    b.close()
print('FALLAS:', errs if errs else 'ninguna')
sys.exit(1 if errs else 0)
