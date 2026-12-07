from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 800})
    ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); } catch (e) {}")
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = ctx.new_page()
    pg.on('console', lambda m: print('console', m.type, m.text[:150]))
    pg.on('pageerror', lambda e: print('pageerror', str(e)[:200]))
    pg.goto('http://127.0.0.1:8790/index.html', wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    print('holdInit', pg.evaluate('typeof holdInit'), 'lsShare.hold', pg.evaluate("typeof document.getElementById('lsShare').hold"))
    box = pg.locator('#tabbar .tab[data-tab="biblia"]').first.bounding_box(); print(box)
    x, y = box['x']+box['width']/2, box['y']+box['height']/2
    print('elem', pg.evaluate(f"document.elementFromPoint({x},{y}).outerHTML.slice(0,80)"))
    pg.mouse.move(x, y); pg.mouse.down(); pg.wait_for_timeout(750); pg.mouse.up(); pg.wait_for_timeout(300)
    print(pg.evaluate("document.querySelector('#toast, .toast') ? document.querySelector('#toast, .toast').innerText : 'no toast'"))
    b.close()
