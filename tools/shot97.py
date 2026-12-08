"""v97: «Mantener los mensajes de ayuda» en Mis ajustes; Mis estudios y Memorizar sin hueco ni línea arriba de la lista."""
import sys
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8792/index.html'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
def tab(pg, k): pg.locator(f'#tabbar .tab[data-tab="{k}"]').first.click(); pg.wait_for_timeout(500)
VIS = "(k) => [...document.querySelectorAll('.tip[data-tip=\"' + k + '\"]')].some((d) => d.offsetParent !== null)"
GAP = """(id) => { const d = document.getElementById(id), h = d.querySelector('.src-head').getBoundingClientRect(), li = d.querySelector('.stl-list > li');
  return { hueco: Math.round(li.getBoundingClientRect().top - h.bottom), linea: getComputedStyle(li).borderTopWidth }; }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'light')]:
        ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme)
        ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); } catch (e) {}")
        ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
        pg.goto(URL, wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        n = f'{w}x{h} {theme}'
        # dos estudios y dos versículos
        tab(pg, 'st')
        for k in (1, 2):
            pg.click('#stLNew:visible, #stLPlus:visible'); pg.wait_for_timeout(400)
            pg.fill('#stAddIn', f'Juan {k}:{k}'); pg.press('#stAddIn', 'Enter'); pg.wait_for_timeout(300)
            pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
            if not pg.evaluate("document.getElementById('stList').open"): tab(pg, 'st')
        g0 = pg.evaluate(GAP, 'stList')
        pg.screenshot(path=f'{OUT}/v97_estudios_con_ayuda_{w}_{theme}.png')
        pg.click('.tip[data-tip="st"] .tip-x'); pg.wait_for_timeout(200)
        g = pg.evaluate(GAP, 'stList')
        check(f'{n} estudios sin ayuda: sin línea arriba del primero', g['linea'] == '0px', g)
        check(f'{n} estudios sin ayuda: el primero cerca del encabezado', g['hueco'] <= 20, g)
        pg.screenshot(path=f'{OUT}/v97_estudios_sin_ayuda_{w}_{theme}.png')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        tab(pg, 'mz')
        pg.click('#mzNew'); pg.click('#mzPM button[data-k="p"]'); pg.wait_for_timeout(300)
        pg.fill('#mzPDIn', 'Juan 3:16; Salmos 23:1'); pg.press('#mzPDIn', 'Enter'); pg.wait_for_timeout(500); pg.click('#mzPDX'); pg.wait_for_timeout(300)
        pg.click('.tip[data-tip="mz"] .tip-x'); pg.wait_for_timeout(200)
        g = pg.evaluate(GAP, 'mzList'); check(f'{n} memorizar sin ayuda: sin línea arriba del primero', g['linea'] == '0px', g)
        pg.screenshot(path=f'{OUT}/v97_memorizar_sin_ayuda_{w}_{theme}.png')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        # Mis ajustes: la casilla
        tab(pg, 'cfg'); pg.evaluate("document.getElementById('cfgTipsKeep').scrollIntoView({block: 'center'})"); pg.wait_for_timeout(200)
        check(f'{n} ajustes: la casilla, apagada al principio', pg.is_visible('#cfgTipsKeep') and not pg.is_checked('#cfgTipsKeep'))
        check(f'{n} ajustes: ya no está «Volver a mostrar las ayudas»', pg.locator('#cfgTips').count() == 0)
        pg.locator('label:has(#cfgTipsKeep)').click(); pg.wait_for_timeout(200)
        check(f'{n} ajustes: encendida', pg.is_checked('#cfgTipsKeep'))
        check(f'{n} ajustes: la ayuda de Apariencia, sin ×', pg.evaluate(VIS, 'tema') and not pg.is_visible('.tip[data-tip="tema"] .tip-x'))
        pg.screenshot(path=f'{OUT}/v97_ajustes_mantener_{w}_{theme}.png')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        tab(pg, 'st'); check(f'{n} encendida: vuelve la ayuda que se cerró, sin ×', pg.evaluate(VIS, 'st') and not pg.is_visible('.tip[data-tip="st"] .tip-x'))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        pg.reload(); pg.wait_for_timeout(2500)
        tab(pg, 'mz'); check(f'{n} al recargar sigue encendida', pg.evaluate(VIS, 'mz') and not pg.is_visible('.tip[data-tip="mz"] .tip-x'))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        tab(pg, 'cfg'); pg.locator('label:has(#cfgTipsKeep)').click(); pg.wait_for_timeout(200); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        tab(pg, 'st'); check(f'{n} apagada: la ayuda sigue a la vista, con ×', pg.evaluate(VIS, 'st') and pg.is_visible('.tip[data-tip="st"] .tip-x'))
        pg.click('.tip[data-tip="st"] .tip-x'); pg.wait_for_timeout(200)
        check(f'{n} apagada: la × la cierra', not pg.evaluate(VIS, 'st'))
        ctx.close()
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
