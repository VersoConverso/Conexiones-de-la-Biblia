import sys
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8791/index.html'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 800})
    ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); } catch (e) {}")
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
    pg.goto(URL, wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    check('engrane dice Mis ajustes', 'Mis ajustes' in pg.inner_text('#tabbar .tab-cfg'))
    pg.click('#tabbar .tab-cfg'); pg.wait_for_timeout(400)
    check('título de la sección Mis ajustes', pg.inner_text('#acTitle').strip() == 'Mis ajustes', pg.inner_text('#acTitle'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.locator('#tabbar .tab[data-tab="mz"]').first.click(); pg.wait_for_timeout(500)
    check('sin botón Nuevo grupo ni cuadro Agregar', pg.locator('#mzGNewB').count() == 0 and pg.locator('#mzAddF').count() == 0)
    check('botón + visible', pg.is_visible('#mzPlus'))
    pg.click('#mzPlus'); pg.wait_for_timeout(200)
    opts = pg.locator('#mzPM button').all_inner_texts()
    check('menú con 2 opciones', opts == ['Pasaje(s)', 'Grupo de pasajes'], opts)
    # pasajes por texto
    pg.click('#mzPM button[data-k="p"]'); pg.wait_for_timeout(400)
    check('pantalla de pasajes abierta', pg.evaluate("document.getElementById('mzPDlg').open"))
    ph = pg.get_attribute('#mzPDIn', 'placeholder'); check('placeholder con Ej.', 'Ej.' in ph, ph)
    pg.fill('#mzPDIn', 'Juan 3:16'); pg.press('#mzPDIn', 'Enter'); pg.wait_for_timeout(500)
    check('agrega por texto', 'Se agregó' in pg.inner_text('#mzPDMsg'), pg.inner_text('#mzPDMsg'))
    # palabras
    pg.fill('#mzPDIn', 'amó Dios mundo'); pg.press('#mzPDIn', 'Enter'); pg.wait_for_timeout(2500)
    n = pg.locator('#mzPDRes .mzpd-row').count(); check('búsqueda por palabras da resultados', n > 0, n)
    if n: pg.locator('#mzPDRes .mzpd-row .btn').first.click(); pg.wait_for_timeout(400)
    # Strong rechazado
    pg.fill('#mzPDIn', 'G26'); pg.press('#mzPDIn', 'Enter'); pg.wait_for_timeout(300)
    print('  strong ->', pg.inner_text('#mzPDMsg')[:100])
    # selector
    pg.click('#mzPDPk'); pg.wait_for_timeout(300)
    pg.select_option('#mzPkB', label='Salmos'); pg.select_option('#mzPkC', '23'); pg.select_option('#mzPkV1', '1'); pg.select_option('#mzPkV2', '3')
    cur = pg.inner_text('#mzPkCur'); check('selector arma la cita', cur == 'Salmos 23:1-3', cur)
    pg.click('#mzPkOk'); pg.wait_for_timeout(500)
    check('selector agrega el pasaje', 'Salmos 23:1-3' in pg.inner_text('#mzPDMsg') or 'Se agregó' in pg.inner_text('#mzPDMsg'), pg.inner_text('#mzPDMsg'))
    pg.click('#mzPDX'); pg.wait_for_timeout(300)
    lst = pg.inner_text('#mzUl'); check('la lista tiene Salmos 23', 'Salmos 23' in lst)
    # grupo con selector
    pg.click('#mzPlus'); pg.click('#mzPM button[data-k="g"]'); pg.wait_for_timeout(400)
    check('hoja de grupo abierta', pg.evaluate("document.getElementById('mzGDlg').open"))
    pg.fill('#mzGDName', 'Grupo prueba')
    pg.click('.mzgd-pk'); pg.wait_for_timeout(300)
    pg.select_option('#mzPkB', label='Romanos'); pg.select_option('#mzPkC', '5'); pg.select_option('#mzPkV1', '8'); pg.click('#mzPkOk'); pg.wait_for_timeout(300)
    v = pg.input_value('.mzgd-c'); check('el selector llena la cita del grupo', v == 'Romanos 5:8', v)
    pg.fill('.mzgd-n', 'Jóvenes'); pg.click('#mzGDF button[type=submit]'); pg.wait_for_timeout(500)
    check('grupo creado', 'Grupo prueba' in pg.inner_text('#mzUl') and 'Romanos 5:8' in pg.inner_text('#mzUl'))
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
sys.exit(1 if errs else 0)
