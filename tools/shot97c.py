"""v97 (c): el cesto en los botones de borrar o quitar; la × sigue en cerrar y en borrar texto."""
import sys
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8792/index.html'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
def tab(pg, k): pg.locator(f'#tabbar .tab[data-tab="{k}"]').first.click(); pg.wait_for_timeout(500)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'dark')]:
        ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme)
        ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); } catch (e) {}")
        ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
        pg.goto(URL, wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        n = f'{w}x{h} {theme}'
        # búsquedas recientes
        for q in ('Juan 3:16', 'Romanos 8:28'):
            pg.fill('#jump', q); pg.press('#jump', 'Enter'); pg.wait_for_timeout(900)
        pg.evaluate("scrollTo(0, 0)"); pg.fill('#jump', ''); pg.click('#jump'); pg.wait_for_timeout(400)
        nx = pg.locator('.rc-x:visible').count()
        check(f'{n} recientes: cesto en cada una', nx >= 2 and pg.locator('.rc-x:visible .tri').count() == nx, nx)
        pg.screenshot(path=f'{OUT}/v97_cesto_recientes_{w}_{theme}.png', clip={'x': 0, 'y': 0, 'width': w, 'height': min(h, 330)})
        pg.locator('.rc-x:visible').first.click(); pg.wait_for_timeout(300)
        check(f'{n} recientes: el cesto quita una', pg.locator('.rc-x:visible').count() == nx - 1, pg.locator('.rc-x:visible').count())
        pg.fill('#jump', 'abc'); pg.wait_for_timeout(100)
        check(f'{n} el buscador conserva la × para borrar el texto', pg.is_visible('#jumpClear') and pg.inner_text('#jumpClear') == '×')
        pg.fill('#jump', ''); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
        # editar un estudio
        tab(pg, 'st'); pg.click('#stLNew'); pg.wait_for_timeout(400)
        for q in ('Juan 14:1-3', 'Hechos 1:9-11'):
            pg.fill('#stAddIn', q); pg.press('#stAddIn', 'Enter'); pg.wait_for_timeout(300)
        rm = pg.locator('#stEdOl .std-ib[data-a="rm"]')
        check(f'{n} estudio: cesto para quitar cada pasaje', rm.count() == 2 and pg.locator('#stEdOl .std-ib[data-a="rm"] .tri').count() == 2 and pg.locator('#stEdOl .std-ib[data-a="rm"] .xi').count() == 0)
        check(f'{n} estudio: la × de cerrar sigue', pg.locator('#stDlg .src-head .xi').count() >= 1)
        pg.screenshot(path=f'{OUT}/v97_cesto_estudio_{w}_{theme}.png')
        rm.first.click(); pg.wait_for_timeout(300)
        check(f'{n} estudio: el cesto quita el pasaje', pg.locator('#stEdOl .std-ib[data-a="rm"]').count() == 1)
        pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
        if pg.evaluate("document.getElementById('stList').open"): pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        # grupo y editar el grupo
        tab(pg, 'mz'); pg.click('#mzNew'); pg.click('#mzPM button[data-k="g"]'); pg.wait_for_timeout(300)
        pg.fill('#mzGDName', 'Jóvenes'); pg.fill('#mzGDRows .mzgd-c', 'Mateo 5:3'); pg.click('#mzGDAdd'); pg.wait_for_timeout(150)
        check(f'{n} grupo: cesto en cada pasaje', pg.locator('#mzGDRows .mzgd-del .tri').count() == 2 and 'cesto' not in '' )
        pg.screenshot(path=f'{OUT}/v97_cesto_grupo_{w}_{theme}.png')
        pg.locator('#mzGDRows .mzgd-del').nth(1).click(); pg.wait_for_timeout(150)
        check(f'{n} grupo: el cesto quita la fila', pg.locator('#mzGDRows .mzgd-row').count() == 1)
        pg.locator('#mzGDlg button[type="submit"]').click(); pg.wait_for_timeout(500)
        pg.locator('#mzUl li.mzg .row-mb').click(); pg.locator('#rowMenu button', has_text='Editar').click(); pg.wait_for_timeout(500)
        pg.click('#mzGEAdd'); pg.wait_for_timeout(150)
        check(f'{n} editar el grupo: cesto en el que ya estaba y en el nuevo', pg.locator('#mzGERows .mzgd-del .tri').count() == 2)
        check(f'{n} editar el grupo: el texto de ayuda habla del cesto', 'toca el cesto' in pg.inner_text('#mzGEDlg'))
        pg.locator('#mzGERows .mzge-old .mzgd-del').click(); pg.wait_for_timeout(150)
        check(f'{n} editar el grupo: el cesto marca el que ya estaba para quitarlo', pg.locator('#mzGERows .mzge-old.gone').count() == 1)
        pg.screenshot(path=f'{OUT}/v97_cesto_editar_{w}_{theme}.png')
        pg.click('#mzGENo'); pg.wait_for_timeout(300)
        # el ⋮: Borrar con cesto
        pg.locator('#mzUl li.mzg .row-mb').click(); pg.wait_for_timeout(200)
        check(f'{n} ⋮: Borrar con cesto', pg.locator('#rowMenu .rm-del svg path').count() == 4)
        pg.keyboard.press('Escape')
        ctx.close()
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
