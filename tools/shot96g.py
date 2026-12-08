"""v96 (g): al cerrar «Editar el grupo», el foco vuelve al ⋮ del grupo."""
import sys
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8791/index.html'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844})
    ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); } catch (e) {}")
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
    pg.goto(URL, wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    pg.locator('#tabbar .tab[data-tab="mz"]').first.click(); pg.wait_for_timeout(500)
    pg.click('#mzNew'); pg.click('#mzPM button[data-k="g"]'); pg.wait_for_timeout(300)
    pg.fill('#mzGDName', 'Jóvenes'); pg.fill('#mzGDRows .mzgd-c', 'Mateo 5:3'); pg.locator('#mzGDlg button[type="submit"]').click(); pg.wait_for_timeout(500)
    pg.locator('#mzUl li.mzg .row-mb').click(); pg.locator('#rowMenu button', has_text='Editar').click(); pg.wait_for_timeout(500)
    check('se abre Editar el grupo', pg.evaluate("document.getElementById('mzGEDlg').open"))
    pg.click('#mzGENo'); pg.wait_for_timeout(400)
    check('al cancelar, el foco vuelve al ⋮ del grupo', pg.evaluate("document.activeElement && document.activeElement.matches('li.mzg .row-mb')"), pg.evaluate("document.activeElement && document.activeElement.className"))
    pg.locator('#mzUl li.mzg .row-mb').click(); pg.locator('#rowMenu button', has_text='Editar').click(); pg.wait_for_timeout(500)
    pg.fill('#mzGEName', 'Jóvenes A'); pg.locator('#mzGEF button[type="submit"]').click(); pg.wait_for_timeout(500)
    check('al guardar con otro nombre, el foco va al ⋮ del grupo', pg.evaluate("document.activeElement && document.activeElement.matches('li.mzg .row-mb')") and 'Jóvenes A' in pg.inner_text('#mzUl'))
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
