from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w in (360, 320):
        ctx = b.new_context(viewport={'width': w, 'height': 740}, device_scale_factor=2)
        ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); } catch (e) {}")
        ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
        pg = ctx.new_page(); pg.goto('http://127.0.0.1:8765/index.html', wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        pg.locator('#tabbar').screenshot(path=f'../shots85_bar_{w}.png')
        print(pg.evaluate("[...document.querySelectorAll('#tabbar .tab')].map(t=>{const r=t.querySelector('svg, .cfg-ic').getBoundingClientRect();return t.dataset.tab+':'+Math.round(r.top)+'-'+Math.round(r.bottom)+' h'+Math.round(t.getBoundingClientRect().height)})"))
        ctx.close()
    b.close()
