from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8765/index.html'; OUT = '../shots23'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
    ctx.route('**/fonts.g*apis.com/**', lambda r: r.abort())
    page = ctx.new_page(); page.goto(BASE + '#juan-3:16')
    page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=60000); page.evaluate('window.scrollTo(0,0)'); page.wait_for_timeout(300)
    page.screenshot(path=OUT + '/movil.png', clip={'x': 0, 'y': 0, 'width': 390, 'height': 560})
    sw = page.evaluate('document.scrollingElement.scrollWidth'); print('ancho', sw)
    ctx.close(); b.close()
