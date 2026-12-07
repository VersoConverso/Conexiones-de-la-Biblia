from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8765/index.html'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    page = b.new_context(viewport={'width': 1440, 'height': 900}).new_page()
    page.on('pageerror', lambda e: print('PAGEERROR', e))
    page.goto(BASE + '#isaias-53/lista')
    page.wait_for_selector('#listBody details.ls-grp', timeout=15000)
    page.wait_for_timeout(2500)
    print('vista lista activa:', page.is_visible('#listArea'), '| hash', page.evaluate('location.hash'))
    for lab in ['Juan 19:38-42', 'Juan 12:38', 'Marcos 14:21']:
        a = page.locator(f'#listBody a.ls-ref[data-t="{lab}"]').first
        a.scroll_into_view_if_needed(); page.mouse.move(5, 5); page.wait_for_timeout(300)
        a.hover(); page.wait_for_selector('#vtip:not([hidden]) .vs', timeout=8000); page.wait_for_timeout(200)
        d = page.evaluate("""(sel) => { const a = document.querySelector(sel), q = a.getBoundingClientRect(), t = document.getElementById('vtip').getBoundingClientRect();
          return {chip: [q.left, q.top, q.right, q.bottom].map(Math.round), tip: [t.left, t.top, t.right, t.bottom].map(Math.round), vh: innerHeight, scrollY: Math.round(scrollY), tipH: Math.round(t.height)}; }""", f'#listBody a.ls-ref[data-t="{lab}"]')
        print(lab, d)
    b.close()
