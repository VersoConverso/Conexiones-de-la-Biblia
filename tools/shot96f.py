"""v96 (f): el ⋮ de cada fila en Mis estudios y Memorizar: Editar, Compartir y Borrar (con pregunta y «Deshacer»)."""
import sys
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8791/index.html'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
def tab(pg, k): pg.locator(f'#tabbar .tab[data-tab="{k}"]').first.click(); pg.wait_for_timeout(500)
MENU = """() => { const m = document.getElementById('rowMenu'); if (!m || m.hidden) return null; const r = m.getBoundingClientRect(), b = document.querySelector('.row-mb[aria-expanded="true"]').getBoundingClientRect();
  const bar = document.getElementById('tabbar').getBoundingClientRect();
  return { items: [...m.querySelectorAll('button')].map((x) => x.textContent), dentro: r.left >= 0 && r.right <= innerWidth && r.top >= 0 && r.bottom <= innerHeight, sinTaparBarra: r.bottom <= bar.top || bar.top >= innerHeight, junto: Math.abs(r.top - b.bottom) < 8 || Math.abs(r.bottom - b.top) < 8 }; }"""
SEED = """(() => {
  const now = Date.now();
  localStorage.setItem('conexiones-biblia-estudios', JSON.stringify([1,2,3,4,5,6,7].map((k) => ({ id: 'e' + k, title: 'Estudio ' + k, t: now - k * 1000, it: [{ v: 26045 + k, x: 0, n: '', q: '' }] }))));
})()"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'light'), (390, 844, 'dark')]:
        ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme)
        ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); } catch (e) {}")
        ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
        pg.goto(URL, wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        n = f'{w}x{h} {theme}'
        # ---- estudios: crear varios desde la app
        tab(pg, 'st')
        for k in range(1, 6 if w != 1280 else 3):
            pg.click('#stLNew:visible, #stLPlus:visible'); pg.wait_for_timeout(400)
            pg.fill('#stAddIn', f'Juan {k}:{k}'); pg.press('#stAddIn', 'Enter'); pg.wait_for_timeout(300)
            pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
            if not pg.evaluate("document.getElementById('stList').open"): tab(pg, 'st')
        rows = pg.locator('#stUl > li')
        check(f'{n} estudios: sin compartir ni lápiz en las filas', pg.locator('#stUl .stl-sh').count() == 0)
        check(f'{n} estudios: un ⋮ por fila', pg.locator('#stUl .row-mb').count() == rows.count(), rows.count())
        rows.first.locator('.row-mb').click(); pg.wait_for_timeout(200)
        r = pg.evaluate(MENU); check(f'{n} estudios: menú Editar, Compartir, Borrar junto al botón', r and r['items'] == ['Editar', 'Compartir', 'Borrar'] and r['dentro'] and r['junto'], r)
        pg.screenshot(path=f'{OUT}/v96_menu_estudios_{w}_{theme}.png')
        # tocar fuera cierra
        pg.mouse.click(30, 30); pg.wait_for_timeout(200)
        check(f'{n} estudios: tocar fuera cierra el menú', pg.evaluate("document.getElementById('rowMenu').hidden") and pg.evaluate("document.getElementById('stList').open"))
        # el último: el menú no se corta
        rows.last.scroll_into_view_if_needed(); pg.wait_for_timeout(400); rows.last.locator('.row-mb').click(); pg.wait_for_timeout(200)
        r = pg.evaluate(MENU); check(f'{n} estudios: en la última fila, el menú cabe', r and r['dentro'] and r['sinTaparBarra'], r)
        pg.screenshot(path=f'{OUT}/v96_menu_estudios_ultimo_{w}_{theme}.png')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
        check(f'{n} Esc cierra solo el menú', pg.evaluate("document.getElementById('rowMenu').hidden") and pg.evaluate("document.getElementById('stList').open"))
        # Editar
        first_title = rows.first.locator('.stl-t').inner_text()
        rows.first.locator('.row-mb').click(); pg.locator('#rowMenu button', has_text='Editar').click(); pg.wait_for_timeout(500)
        check(f'{n} estudios: Editar abre el editor', pg.is_visible('#stAddIn'))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
        if not pg.evaluate("document.getElementById('stList').open"): tab(pg, 'st')
        # Borrar: pregunta, cancelar, borrar, deshacer
        cnt = rows.count()
        rows.first.locator('.row-mb').click(); pg.locator('#rowMenu button', has_text='Borrar').click(); pg.wait_for_timeout(200)
        check(f'{n} estudios: Borrar pregunta antes', pg.locator('#stUl .row-q').count() == 1 and rows.count() == cnt, pg.locator('#stUl .row-q .mzl-qt').first.inner_text() if pg.locator('#stUl .row-q').count() else '')
        pg.screenshot(path=f'{OUT}/v96_menu_estudios_pregunta_{w}_{theme}.png')
        pg.locator('#stUl .row-q button', has_text='Cancelar').click(); pg.wait_for_timeout(150)
        check(f'{n} estudios: Cancelar no borra', pg.locator('#stUl .row-q').count() == 0 and rows.count() == cnt)
        rows.first.locator('.row-mb').click(); pg.locator('#rowMenu button', has_text='Borrar').click(); pg.wait_for_timeout(150)
        pg.locator('#stUl .row-q button', has_text='Borrar').click(); pg.wait_for_timeout(300)
        check(f'{n} estudios: Borrar borra', rows.count() == cnt - 1 and 'Se borró' in pg.inner_text('#stLSt'), pg.inner_text('#stLSt'))
        pg.locator('#stLSt .linkbtn').click(); pg.wait_for_timeout(300)
        check(f'{n} estudios: Deshacer lo vuelve a poner', rows.count() == cnt and first_title in pg.inner_text('#stUl'))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        # ---- Memorizar: versículos sueltos y un grupo
        tab(pg, 'mz')
        pg.click('#mzNew'); pg.click('#mzPM button[data-k="p"]'); pg.wait_for_timeout(300)
        pg.fill('#mzPDIn', 'Juan 3:16; Salmos 23:1; Romanos 8:28'); pg.press('#mzPDIn', 'Enter'); pg.wait_for_timeout(500); pg.click('#mzPDX'); pg.wait_for_timeout(300)
        pg.click('#mzPlus'); pg.click('#mzPM button[data-k="g"]'); pg.wait_for_timeout(300)
        pg.fill('#mzGDName', 'Jóvenes'); pg.fill('#mzGDRows .mzgd-c', 'Mateo 5:3'); pg.locator('#mzGDlg button[type="submit"]').click(); pg.wait_for_timeout(500)
        check(f'{n} memorizar: sin compartir ni lápiz', pg.locator('#mzUl .mzl-x').count() == 0)
        nb = pg.locator('#mzUl .row-mb').count(); check(f'{n} memorizar: ⋮ en versículos y grupos', nb == 5, nb)
        g = pg.locator('#mzUl li.mzg').first
        g.locator('.row-mb').click(); pg.wait_for_timeout(200)
        r = pg.evaluate(MENU); check(f'{n} grupo: menú junto al botón', r and r['items'] == ['Editar', 'Compartir', 'Borrar'] and r['dentro'] and r['junto'], r)
        pg.screenshot(path=f'{OUT}/v96_menu_memorizar_grupo_{w}_{theme}.png')
        pg.locator('#rowMenu button', has_text='Borrar').click(); pg.wait_for_timeout(200)
        check(f'{n} grupo: pregunta antes de borrar', pg.locator('#mzUl .row-q').count() == 1, pg.locator('#mzUl .row-q .mzl-qt').first.inner_text())
        pg.screenshot(path=f'{OUT}/v96_menu_memorizar_pregunta_{w}_{theme}.png')
        pg.locator('#mzUl .row-q button', has_text='Borrar').click(); pg.wait_for_timeout(300)
        check(f'{n} grupo: se borra', pg.locator('#mzUl li.mzg').count() == 0, pg.inner_text('#mzMsg'))
        pg.locator('#mzMsg .linkbtn').click(); pg.wait_for_timeout(300)
        check(f'{n} grupo: Deshacer', pg.locator('#mzUl li.mzg').count() == 1)
        last = pg.locator('#mzUl > li:not(.mzg):not(.stl-empty):not(.mzg-free)').last
        last.scroll_into_view_if_needed(); pg.wait_for_timeout(400); last.locator('.row-mb').click(); pg.wait_for_timeout(200)
        r = pg.evaluate(MENU); check(f'{n} versículo (último): el menú cabe', r and r['dentro'] and r['sinTaparBarra'], r)
        lab = last.locator('.stl-t').inner_text()
        pg.locator('#rowMenu button', has_text='Borrar').click(); pg.wait_for_timeout(150)
        pg.locator('#mzUl .row-q button', has_text='Borrar').click(); pg.wait_for_timeout(300)
        check(f'{n} versículo: se quita, con Deshacer', 'Se quitó' in pg.inner_text('#mzMsg') and lab not in pg.inner_text('#mzUl'), pg.inner_text('#mzMsg'))
        pg.locator('#mzMsg .linkbtn').click(); pg.wait_for_timeout(300)
        check(f'{n} versículo: vuelve', lab in pg.inner_text('#mzUl'))
        first = pg.locator('#mzUl > li:not(.mzg):not(.stl-empty):not(.mzg-free)').first
        first.locator('.row-mb').click(); pg.locator('#rowMenu button', has_text='Editar').click(); pg.wait_for_timeout(600)
        check(f'{n} versículo: Editar abre su configuración', pg.evaluate("document.getElementById('mzDlg').open"))
        ctx.close()
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
