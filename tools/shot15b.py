from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8765/index.html'; OUT = '../shots15'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
    ctx.route('**/fonts.g*apis.com/**', lambda r: r.abort())
    page = ctx.new_page()
    page.goto(BASE + '#pasajes/isaias-53:7'); page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=60000)
    page.evaluate("document.getElementById('plotTitle').scrollIntoView()"); page.wait_for_timeout(300)
    page.screenshot(path=OUT + '/movil_filtros.png')
    page.click('.lede [data-src]'); page.wait_for_timeout(400)
    page.evaluate("(() => { const h = [...document.querySelectorAll('#fuentes h3')].find(e => e.textContent.startsWith('Cita, paralelo')); h.scrollIntoView(); })()"); page.wait_for_timeout(300)
    page.screenshot(path=OUT + '/movil_metodo.png')
    ctx.close(); b.close()
