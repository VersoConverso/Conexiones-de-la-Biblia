from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 800})
    ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); } catch (e) {}")
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: print('LOG', m.text[:120]) if 'DBG' in m.text else None)
    pg.goto('http://127.0.0.1:8790/index.html', wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    pg.evaluate("window.__ev=[]; ['pointerdown','pointerup','click'].forEach(t=>document.addEventListener(t,e=>__ev.push(t+':'+(e.target.className||e.target.tagName)),true))")
    st = lambda: pg.evaluate("[...document.querySelectorAll('#modeSeg button')].map(b=>b.dataset.mode+'='+b.getAttribute('aria-pressed')).join(' ')")
    print('before', st())
    box = pg.locator('#tabbar .tab[data-tab="biblia"]').first.bounding_box()
    x, y = box['x']+box['width']/2, box['y']+box['height']/2
    print('elem at point', pg.evaluate(f"document.elementFromPoint({x},{y}).closest('.tab')?.dataset.tab"))
    pg.mouse.move(x, y); pg.mouse.down(); pg.wait_for_timeout(750); pg.mouse.up(); pg.wait_for_timeout(300)
    print('after', st()); print(pg.evaluate('__ev'))
    b.close()
