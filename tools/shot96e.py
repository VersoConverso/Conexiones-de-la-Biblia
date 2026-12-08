"""v96 (e): Memorizar → Agregar pasaje(s): cita abreviada si no cabe, lupa dentro del cuadro, casillas y «Agregar (N)»."""
import sys
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8791/index.html'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
OVER = """() => [...document.querySelectorAll('#mzPDRes .lv-ref')].filter((s) => s.scrollWidth > s.clientWidth + 0.5).map((s) => s.textContent)"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'light'), (390, 844, 'dark')]:
        ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme)
        ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); } catch (e) {}")
        ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
        pg.goto(URL, wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        n = f'{w}x{h} {theme}'
        pg.locator('#tabbar .tab[data-tab="mz"]').first.click(); pg.wait_for_timeout(500)
        pg.click('#mzNew'); pg.click('#mzPM button[data-k="p"]'); pg.wait_for_timeout(400)
        check(f'{n}: sin el botón «Agregar» junto al cuadro', pg.locator('#mzPDF > .btn, #mzPDF button.btn').count() == 0)
        r = pg.evaluate("""(() => { const i = document.getElementById('mzPDIn').getBoundingClientRect(), g = document.querySelector('#mzPDF .bkgo').getBoundingClientRect(), k = document.querySelector('#mzPDF .bkin').getBoundingClientRect();
            return { lupaDentro: g.left >= i.left && g.right <= i.right && g.top >= i.top && g.bottom <= i.bottom, lupaDerecha: i.right - g.right < 8, libroIzq: k.left - i.left < 8, anchoCompleto: Math.round(i.width) }; })()""")
        check(f'{n}: lupa dentro, a la derecha; libro a la izquierda', r['lupaDentro'] and r['lupaDerecha'] and r['libroIzq'], r)
        check(f'{n}: sin resultados no hay barra de abajo', not pg.is_visible('#mzPDFoot'))
        # palabras
        pg.fill('#mzPDIn', 'ojos del Señor'); pg.click('#mzPDF .bkgo'); pg.wait_for_timeout(2500)
        nres = pg.locator('#mzPDRes .mzpd-row').count()
        check(f'{n}: la lupa busca por palabras', nres > 0, nres)
        check(f'{n}: casillas, no botones', pg.locator('#mzPDRes .mzpd-ck').count() == nres and pg.locator('#mzPDRes button').count() == 0)
        over = pg.evaluate(OVER); check(f'{n}: ninguna cita se sale de su columna', not over, over)
        check(f'{n}: «Agregar» abajo, desactivado con 0', pg.is_visible('#mzPDGo') and pg.is_disabled('#mzPDGo'))
        refs = pg.evaluate("[...document.querySelectorAll('#mzPDRes .lv-ref')].map((s) => s.textContent).slice(0, 12)")
        print('   citas:', refs)
        pg.screenshot(path=f'{OUT}/v96_pd_resultados_{w}_{theme}.png')
        # marcar 2 (una tocando la fila, otra la casilla)
        rows = pg.locator('#mzPDRes .mzpd-row')
        rows.nth(0).locator('.lv-txt').click(); rows.nth(1).locator('.mzpd-ck').click(); pg.wait_for_timeout(150)
        check(f'{n}: «Agregar (2)»', pg.inner_text('#mzPDGo') == 'Agregar (2)' and not pg.is_disabled('#mzPDGo'), pg.inner_text('#mzPDGo'))
        rows.nth(0).locator('.lv-txt').click(); pg.wait_for_timeout(100)
        check(f'{n}: tocar otra vez desmarca: «Agregar (1)»', pg.inner_text('#mzPDGo') == 'Agregar (1)')
        rows.nth(0).locator('.lv-txt').click(); pg.wait_for_timeout(100)
        r0 = pg.evaluate("document.querySelectorAll('#mzPDRes .mzpd-ck')[0].dataset.ref"); r1 = pg.evaluate("document.querySelectorAll('#mzPDRes .mzpd-ck')[1].dataset.ref")
        if w == 390 and theme == 'light':
            gb = pg.evaluate("(() => { const f = document.getElementById('mzPDFoot').getBoundingClientRect(); return f.bottom <= innerHeight + 1 && f.top < innerHeight; })()")
            check(f'{n}: la barra de abajo se ve sin bajar', gb)
            pg.screenshot(path=f'{OUT}/v96_pd_marcados.png')
        pg.click('#mzPDGo'); pg.wait_for_timeout(500)
        check(f'{n}: se agregan los dos', r0.split(':')[0][:3] in pg.inner_text('#mzPDMsg') and 'Se agregó' in pg.inner_text('#mzPDMsg'), pg.inner_text('#mzPDMsg'))
        check(f'{n}: quedan como «Ya está», sin poder desmarcarse', pg.locator('#mzPDRes .mzpd-row.had').count() == 2 and pg.locator('#mzPDRes .mzpd-ck:disabled:checked').count() == 2)
        check(f'{n}: «Agregar» vuelve a desactivarse', pg.is_disabled('#mzPDGo') and pg.inner_text('#mzPDGo') == 'Agregar')
        if w == 390 and theme == 'light':
            pg.evaluate("document.getElementById('mzPDlg').scrollTop = 0"); pg.wait_for_timeout(100)
            pg.screenshot(path=f'{OUT}/v96_pd_agregados.png')
        # pasaje escrito, con nota: Intro lo agrega como antes
        pg.fill('#mzPDIn', 'Juan 3:16 = Jóvenes; Salmos 23:1'); pg.press('#mzPDIn', 'Enter'); pg.wait_for_timeout(600)
        check(f'{n}: un pasaje escrito (con «;» y «=») se agrega con Intro', 'Juan 3:16' in pg.inner_text('#mzPDMsg') and 'Salmos 23:1' in pg.inner_text('#mzPDMsg') and pg.input_value('#mzPDIn') == '', pg.inner_text('#mzPDMsg'))
        check(f'{n}: y se va la lista de resultados con su barra', pg.locator('#mzPDRes li').count() == 0 and not pg.is_visible('#mzPDFoot'))
        pg.fill('#mzPDIn', 'Romanos 8:28'); pg.click('#mzPDF .bkgo'); pg.wait_for_timeout(500)
        check(f'{n}: con la lupa también', 'Romanos 8:28' in pg.inner_text('#mzPDMsg'), pg.inner_text('#mzPDMsg'))
        pg.click('#mzPDX'); pg.wait_for_timeout(400)
        cnt = pg.evaluate("document.querySelectorAll('#mzUl .mzl-it').length"); check(f'{n}: en la lista hay 5', cnt == 5, cnt)
        nt = pg.evaluate("[...document.querySelectorAll('#mzUl .mzl-nt')].map((x) => x.textContent)"); check(f'{n}: con su nota', 'Jóvenes' in nt, nt)
        # en una búsqueda nueva, los que ya están salen como «Ya está»
        pg.click('#mzPlus'); pg.click('#mzPM button[data-k="p"]'); pg.wait_for_timeout(300)
        pg.fill('#mzPDIn', 'de tal manera amó Dios al mundo'); pg.press('#mzPDIn', 'Enter'); pg.wait_for_timeout(1500)
        had = pg.evaluate("[...document.querySelectorAll('#mzPDRes .mzpd-row.had .lv-ref')].map((x) => x.textContent)")
        check(f'{n}: lo que ya está en tu lista sale marcado como «Ya está»', any('3:16' in x for x in had), had)
        ctx.close()
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
