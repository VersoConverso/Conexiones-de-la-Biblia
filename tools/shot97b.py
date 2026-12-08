"""v97 (b): la × de un pasaje nuevo, dentro del cuadro de su cita (Grupo de pasajes y Editar el grupo)."""
import sys
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8792/index.html'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
GEO = """(sel) => { const rows = [...document.querySelectorAll(sel + ' .mzgd-row:not(.mzge-old)')]; return rows.map((r) => {
  const i = r.querySelector('.mzgd-c').getBoundingClientRect(), x = r.querySelector('.mzgd-del').getBoundingClientRect(), k = r.querySelector('.bkin').getBoundingClientRect(), n = r.querySelector('.mzgd-n').getBoundingClientRect();
  return { xDentro: x.left >= i.left && x.right <= i.right && x.top >= i.top - 1 && x.bottom <= i.bottom + 1, xDerecha: i.right - x.right < 8, libroIzq: k.left - i.left < 8, mismoAncho: Math.abs(i.width - n.width) < 2 }; }); }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'light')]:
        ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme)
        ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); } catch (e) {}")
        ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
        pg.goto(URL, wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        n = f'{w}x{h} {theme}'
        pg.locator('#tabbar .tab[data-tab="mz"]').first.click(); pg.wait_for_timeout(500)
        pg.click('#mzNew'); pg.click('#mzPM button[data-k="g"]'); pg.wait_for_timeout(300)
        pg.fill('#mzGDName', 'Jóvenes'); pg.fill('#mzGDRows .mzgd-c', 'Mateo 5:3'); pg.click('#mzGDAdd'); pg.wait_for_timeout(150)
        pg.locator('#mzGDRows .mzgd-c').nth(1).fill('Juan 3:16')
        g = pg.evaluate(GEO, '#mzGDRows'); check(f'{n} grupo nuevo: × dentro del cuadro a la derecha, libro a la izquierda', len(g) == 2 and all(all(x.values()) for x in g), g)
        pg.screenshot(path=f'{OUT}/v97_x_grupo_{w}_{theme}.png')
        pg.locator('#mzGDRows .mzgd-del').nth(1).click(); pg.wait_for_timeout(150)
        check(f'{n} grupo nuevo: la × quita esa fila', pg.locator('#mzGDRows .mzgd-row').count() == 1)
        pg.locator('#mzGDRows .mzgd-del').first.click(); pg.wait_for_timeout(150)
        check(f'{n} grupo nuevo: con una sola fila, la × la vacía', pg.locator('#mzGDRows .mzgd-row').count() == 1 and pg.input_value('#mzGDRows .mzgd-c') == '')
        pg.fill('#mzGDRows .mzgd-c', 'Mateo 5:3'); pg.press('#mzGDRows .mzgd-c', 'Enter'); pg.wait_for_timeout(100)
        check(f'{n} Intro en la cita pasa a la nota', pg.evaluate("document.activeElement.classList.contains('mzgd-n')"))
        pg.locator('#mzGDlg button[type="submit"]').click(); pg.wait_for_timeout(500)
        check(f'{n} el grupo se guarda', 'Jóvenes' in pg.inner_text('#mzUl'))
        pg.locator('#mzUl li.mzg .row-mb').click(); pg.locator('#rowMenu button', has_text='Editar').click(); pg.wait_for_timeout(500)
        pg.click('#mzGEAdd'); pg.wait_for_timeout(150); pg.locator('#mzGERows .mzgd-row:not(.mzge-old) .mzgd-c').fill('Salmos 23:1')
        g = pg.evaluate(GEO, '#mzGERows'); check(f'{n} editar el grupo: × dentro del cuadro del pasaje nuevo', len(g) == 1 and all(g[0].values()), g)
        check(f'{n} editar el grupo: el que ya estaba conserva su × aparte', pg.locator('#mzGERows .mzge-old > .mzgd-del').count() == 1)
        pg.screenshot(path=f'{OUT}/v97_x_editar_{w}_{theme}.png')
        pg.locator('#mzGERows .mzgd-row:not(.mzge-old) .mzgd-del').click(); pg.wait_for_timeout(150)
        check(f'{n} editar el grupo: la × quita la fila nueva', pg.locator('#mzGERows .mzgd-row:not(.mzge-old)').count() == 0)
        ctx.close()
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
