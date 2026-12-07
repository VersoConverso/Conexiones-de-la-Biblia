from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8765/index.html'; OUT = '../shots19'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
    ctx.route('**/fonts.g*apis.com/**', lambda r: r.abort())
    page = ctx.new_page(); page.goto(BASE)
    page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=60000)
    page.screenshot(path=OUT + '/movil_inicio.png')
    page.tap('#fltBtn'); page.wait_for_timeout(300)
    page.evaluate("document.getElementById('lsTitle').scrollIntoView()"); page.wait_for_timeout(200)
    page.screenshot(path=OUT + '/movil_filtros_abiertos.png')
    ctx.close(); b.close()
