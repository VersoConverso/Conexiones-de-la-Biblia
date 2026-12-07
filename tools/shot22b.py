from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8765/index.html'; OUT = '../shots22'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
    ctx.route('**/fonts.g*apis.com/**', lambda r: r.abort())
    page = ctx.new_page(); page.goto(BASE); page.wait_for_timeout(3000)
    page.screenshot(path=OUT + '/movil_abrir.png')
    page.fill('#jump', 'Juan 3:16'); page.press('#jump', 'Enter')
    page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=60000); page.evaluate('window.scrollTo(0,0)'); page.wait_for_timeout(300)
    page.screenshot(path=OUT + '/movil_resultado.png')
    r = page.evaluate("(() => { const s = document.getElementById('lsort').getBoundingClientRect(), f = document.getElementById('fltBtn').getBoundingClientRect(); return [Math.round(s.left), Math.round(s.right), Math.round(s.top), Math.round(f.left), Math.round(f.right), Math.round(f.top), document.scrollingElement.scrollWidth]; })()")
    print('orden y filtros:', r)
    ctx.close(); b.close()
