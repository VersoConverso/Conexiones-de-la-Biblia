"""v96 (d): Mis estudios y Memorizar: vacíos, el botón grande; con elementos, el + de arriba. Cambia al momento."""
import sys
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8791/index.html'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
def tab(pg, k): pg.locator(f'#tabbar .tab[data-tab="{k}"]').first.click(); pg.wait_for_timeout(500)
GEO = """() => { const h = document.querySelector('#X .src-head'), p = document.querySelector('#X .src-head .mz-plus:not([hidden]) .mz-plusb'), x = document.querySelector('#X .src-head .src-x:not(.mz-plusb)');
  if (!p) return null; const a = p.getBoundingClientRect(), b = x.getBoundingClientRect(), t = h.querySelector('h2').getBoundingClientRect();
  return { izqDeX: a.right <= b.left, mismaAltura: Math.abs((a.top + a.bottom) / 2 - (b.top + b.bottom) / 2) < 2, sinTaparTitulo: a.left >= t.right - 1, tam: [a.width, a.height] }; }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'light')]:
        ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme)
        ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); } catch (e) {}")
        ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
        pg.goto(URL, wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        n = f'{w}x{h}'
        # ---- Mis estudios, vacío
        tab(pg, 'st')
        check(f'{n} estudios vacío: botón grande, sin + arriba', pg.is_visible('#stLNew') and not pg.is_visible('#stLPlus'))
        pg.screenshot(path=f'{OUT}/v96_mas_estudios_vacio_{w}_{theme}.png')
        pg.click('#stLNew'); pg.wait_for_timeout(500)
        pg.fill('#stAddIn', 'Juan 3:16'); pg.press('#stAddIn', 'Enter'); pg.wait_for_timeout(400)
        pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
        if not pg.evaluate("document.getElementById('stList').open"): tab(pg, 'st')
        check(f'{n} estudios con uno (sin recargar): + arriba, sin botón grande', pg.is_visible('#stLPlus') and not pg.is_visible('#stLNew'))
        g = pg.evaluate(GEO.replace('#X', '#stList')); check(f'{n} estudios: + a la izquierda de la ×, igual que en Memorizar', g and g['izqDeX'] and g['mismaAltura'] and g['sinTaparTitulo'] and g['tam'] == [38, 38], g)
        pg.screenshot(path=f'{OUT}/v96_mas_estudios_con_{w}_{theme}.png')
        pg.click('#stLPlus'); pg.wait_for_timeout(500)
        check(f'{n} el + abre un estudio nuevo', pg.is_visible('#stAddIn'))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
        if not pg.evaluate("document.getElementById('stList').open"): tab(pg, 'st')
        pg.locator('#stUl .row-mb').first.click(); pg.locator('#rowMenu button', has_text='Editar').click(); pg.wait_for_timeout(500)   # (v96f: el lápiz pasó al ⋮)
        pg.click('#stDel'); pg.wait_for_timeout(200); pg.click('#stDel'); pg.wait_for_timeout(600)
        if not pg.evaluate("document.getElementById('stList').open"): tab(pg, 'st')
        check(f'{n} al borrar el último: vuelve el botón grande', pg.is_visible('#stLNew') and not pg.is_visible('#stLPlus'), pg.evaluate("document.querySelectorAll('#stUl .stl-it').length"))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
        # ---- Memorizar, vacío
        tab(pg, 'mz')
        check(f'{n} memorizar vacío: botón grande, sin + arriba', pg.is_visible('#mzNew') and not pg.is_visible('#mzPlus'))
        pg.click('#mzNew'); pg.wait_for_timeout(300)
        check(f'{n} el botón grande abre el menú (Pasaje(s) y Grupo)', pg.is_visible('#mzPM button[data-k="p"]') and pg.is_visible('#mzPM button[data-k="g"]'))
        r = pg.evaluate("(() => { const m = document.getElementById('mzPM').getBoundingClientRect(), b = document.getElementById('mzNew').getBoundingClientRect(); return { debajo: m.top >= b.bottom - 1, dentro: m.left >= 0 && m.right <= innerWidth }; })()")
        check(f'{n} el menú sale debajo del botón, dentro de la pantalla', all(r.values()), r)
        pg.screenshot(path=f'{OUT}/v96_mas_memorizar_vacio_{w}_{theme}.png')
        pg.click('#mzPM button[data-k="p"]'); pg.wait_for_timeout(400)
        pg.fill('#mzPDIn', 'Juan 3:16'); pg.press('#mzPDIn', 'Enter'); pg.wait_for_timeout(800)
        pg.click('#mzPDX'); pg.wait_for_timeout(400)
        check(f'{n} memorizar con uno (sin recargar): + arriba, sin botón grande', pg.is_visible('#mzPlus') and not pg.is_visible('#mzNew'), pg.evaluate("document.querySelectorAll('#mzUl li').length"))
        g = pg.evaluate(GEO.replace('#X', '#mzList')); check(f'{n} memorizar: + a la izquierda de la ×', g and g['izqDeX'] and g['mismaAltura'], g)
        pg.click('#mzPlus'); pg.wait_for_timeout(300)
        r = pg.evaluate("(() => { const m = document.getElementById('mzPM').getBoundingClientRect(), b = document.getElementById('mzPlus').getBoundingClientRect(); return { visible: m.height > 0, debajo: m.top >= b.bottom - 1, dentro: m.left >= 0 && m.right <= innerWidth }; })()")
        check(f'{n} el + de arriba abre el menú debajo de él', all(r.values()), r)
        pg.click('#mzPlus'); pg.wait_for_timeout(200)
        check(f'{n} tocar el + otra vez cierra el menú y la lista sigue abierta', not pg.is_visible('#mzPM') and pg.evaluate("document.getElementById('mzList').open"))
        pg.screenshot(path=f'{OUT}/v96_mas_memorizar_con_{w}_{theme}.png')
        ctx.close()
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
