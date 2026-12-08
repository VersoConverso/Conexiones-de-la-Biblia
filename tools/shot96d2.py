"""v96 (d): en Memorizar, al quitar el último versículo vuelve el botón grande; con «Deshacer», el + de arriba."""
import sys
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8792/index.html'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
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
    pg.click('#mzNew'); pg.click('#mzPM button[data-k="p"]'); pg.wait_for_timeout(300)
    pg.fill('#mzPDIn', 'Juan 3:16'); pg.press('#mzPDIn', 'Enter'); pg.wait_for_timeout(800); pg.click('#mzPDX'); pg.wait_for_timeout(400)
    pg.locator('#mzUl .mzl-it').first.click(); pg.wait_for_timeout(800)
    pg.click('#mzCfg'); pg.wait_for_timeout(400)
    pg.click('#mzDel'); pg.click('#mzDelOk'); pg.wait_for_timeout(600)   # v97: pregunta antes
    check('al quitar el último: botón grande y sin +', pg.is_visible('#mzNew') and not pg.is_visible('#mzPlus'), pg.inner_text('#mzMsg'))
    pg.screenshot(path=f'{OUT}/v96_mas_memorizar_quitado.png')
    pg.locator('#mzMsg .linkbtn').click(); pg.wait_for_timeout(400)
    check('con «Deshacer»: vuelve el + de arriba', pg.is_visible('#mzPlus') and not pg.is_visible('#mzNew'))
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
