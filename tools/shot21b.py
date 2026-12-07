from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8765/index.html'; OUT = '../shots21'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
    ctx.route('**/fonts.g*apis.com/**', lambda r: r.abort())
    page = ctx.new_page(); page.goto(BASE)
    page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=60000)
    page.fill('#jump', 'jn 3:16-17'); page.press('#jump', 'Enter'); page.wait_for_timeout(600)
    page.evaluate("window.scrollTo(0, 0)"); page.wait_for_timeout(200)
    page.screenshot(path=OUT + '/movil_busqueda.png')
    page.tap('#fltBtn'); page.wait_for_timeout(300)
    page.screenshot(path=OUT + '/movil_filtros.png', full_page=False)
    ctx.close()
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); ctx.route('**/fonts.g*apis.com/**', lambda r: r.abort())
    page = ctx.new_page(); page.goto(BASE); page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=60000)
    page.click('#fltBtn'); page.wait_for_timeout(300)
    page.screenshot(path=OUT + '/escritorio.png')
    ctx.close(); b.close()
