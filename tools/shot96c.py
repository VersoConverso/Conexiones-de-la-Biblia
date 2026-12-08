"""v96 (c): los textos de ayuda en un recuadro con título y ×; se recuerda al cerrar y vuelven desde Mis ajustes."""
import sys
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8791/index.html'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
def tab(pg, k): pg.locator(f'#tabbar .tab[data-tab="{k}"]').first.click(); pg.wait_for_timeout(500)
VIS = "(k) => [...document.querySelectorAll('.tip[data-tip=\"' + k + '\"]')].some((d) => d.offsetParent !== null)"
GEO = """(k) => { const d = [...document.querySelectorAll('.tip[data-tip="' + k + '"]')].find((x) => x.offsetParent !== null); if (!d) return null;
  const r = d.getBoundingClientRect(), x = d.querySelector('.tip-x').getBoundingClientRect(), t = d.querySelector('.tip-t').getBoundingClientRect(), p = d.querySelector('.tip-d').getBoundingClientRect();
  return { xDentro: x.right <= r.right && x.top >= r.top, xSinTapar: x.left >= t.right - 1 || x.bottom <= t.top, textoDentro: p.right <= r.right && p.bottom <= r.bottom, radio: getComputedStyle(d).borderTopLeftRadius, ancho: Math.round(r.width) }; }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (360, 640, 'dark'), (320, 568, 'light'), (1280, 800, 'dark')]:
        ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme)
        ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); } catch (e) {}")
        ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
        pg.goto(URL, wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        n = f'{w}x{h} {theme}'
        # Mis estudios
        tab(pg, 'st'); check(f'{n}: Mis estudios con recuadro', pg.evaluate(VIS, 'st')); g = pg.evaluate(GEO, 'st'); check(f'{n}: estudios, × y texto en su lugar', g and g['xDentro'] and g['xSinTapar'] and g['textoDentro'], g)
        pg.screenshot(path=f'{OUT}/v96_ayuda_estudios_{w}_{theme}.png')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        # Memorizar
        tab(pg, 'mz'); check(f'{n}: Memorizar con recuadro', pg.evaluate(VIS, 'mz')); g = pg.evaluate(GEO, 'mz'); check(f'{n}: memorizar, × y texto en su lugar', g and g['xDentro'] and g['xSinTapar'] and g['textoDentro'], g)
        pg.screenshot(path=f'{OUT}/v96_ayuda_memorizar_{w}_{theme}.png')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        # Mis ajustes
        tab(pg, 'cfg'); pg.locator('#cfgTips').scroll_into_view_if_needed() if False else None
        pg.evaluate("document.querySelector('.tip[data-tip=\"tema\"]').scrollIntoView({block: 'center'})"); pg.wait_for_timeout(200)
        check(f'{n}: Apariencia con recuadro', pg.evaluate(VIS, 'tema')); g = pg.evaluate(GEO, 'tema'); check(f'{n}: apariencia, × y texto en su lugar', g and g['xDentro'] and g['xSinTapar'] and g['textoDentro'], g)
        check(f'{n}: sin «Volver a mostrar» mientras no se cierre ninguna', not pg.is_visible('#cfgTips'))
        pg.screenshot(path=f'{OUT}/v96_ayuda_ajustes_{w}_{theme}.png')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        # el interlineal
        pg.click('#modeSeg button[data-mode="estudio"]'); pg.wait_for_timeout(400)
        pg.fill('#jump', '1 Tesalonicenses 4:16'); pg.press('#jump', 'Enter'); pg.wait_for_timeout(1500)
        pg.locator('.og-btn').first.click(); pg.wait_for_timeout(1500)
        check(f'{n}: interlineal con recuadro', pg.evaluate(VIS, 'og')); g = pg.evaluate(GEO, 'og'); check(f'{n}: interlineal, × y texto en su lugar', g and g['xDentro'] and g['xSinTapar'] and g['textoDentro'], g)
        pg.evaluate("document.querySelector('.tip[data-tip=\"og\"]').scrollIntoView({block: 'center'})"); pg.wait_for_timeout(300)
        pg.screenshot(path=f'{OUT}/v96_ayuda_interlineal_{w}_{theme}.png')
        if w != 390: ctx.close(); continue
        # cerrar: se va y no vuelve al recargar
        pg.click('.tip[data-tip="og"] .tip-x'); pg.wait_for_timeout(200)
        check('× cierra el interlineal', not pg.evaluate(VIS, 'og'))
        tab(pg, 'st'); pg.click('.tip[data-tip="st"] .tip-x'); pg.wait_for_timeout(200)
        check('× cierra el de estudios', not pg.evaluate(VIS, 'st'))
        check('el botón «Nuevo estudio» sigue a la vista', pg.is_visible('#stLNew'))
        pg.screenshot(path=f'{OUT}/v96_ayuda_estudios_cerrada.png'); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        pg.reload(); pg.wait_for_timeout(2500)
        tab(pg, 'st'); check('al recargar, el de estudios sigue cerrado', not pg.evaluate(VIS, 'st')); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        tab(pg, 'mz'); check('el de memorizar sigue abierto', pg.evaluate(VIS, 'mz')); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        tab(pg, 'cfg'); pg.evaluate("document.getElementById('cfgTips').scrollIntoView({block: 'center'})"); pg.wait_for_timeout(200)
        check('en Mis ajustes aparece «Volver a mostrar las ayudas»', pg.is_visible('#cfgTips'))
        pg.screenshot(path=f'{OUT}/v96_ayuda_volver_a_mostrar.png')
        pg.click('#cfgTips'); pg.wait_for_timeout(200)
        check('el botón se va al tocarlo', not pg.is_visible('#cfgTips'))
        check('se borra la lista guardada', pg.evaluate("localStorage.getItem('conexiones-biblia-ayudas-cerradas')") is None)
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        tab(pg, 'st'); check('el de estudios vuelve', pg.evaluate(VIS, 'st'))
        ctx.close()
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
