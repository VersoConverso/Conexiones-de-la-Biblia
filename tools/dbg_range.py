from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8765/index.html'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    page = b.new_context(viewport={'width': 1440, 'height': 900}).new_page()
    page.on('pageerror', lambda e: print('PAGEERROR:', str(e)[:400]))
    page.on('console', lambda m: print('CONSOLE', m.type, m.text[:200]) if m.type == 'error' and 'googleapis' not in m.text and 'ERR_TUNNEL' not in m.text else None)
    page.goto(BASE)
    page.wait_for_function("document.getElementById('plotTitle').textContent.includes('conexiones entre')", timeout=60000)
    page.wait_for_selector('#pTop li a.cite', timeout=15000)
    page.wait_for_timeout(2500)   # deja que cargue rv1909.txt en segundo plano
    cites = page.locator('#pTop li a.cite')
    print('texto cargado:', page.evaluate("typeof vstate !== 'undefined' ? vstate : 'n/a'"))
    for i in (4, 5):
        c = cites.nth(i)
        print('--- cita', i, c.inner_text(), 'data-v', c.get_attribute('data-v'), 'data-x', c.get_attribute('data-x'))
        c.hover(); page.wait_for_timeout(500)
        print('hidden:', page.evaluate("document.getElementById('vtip').hidden"))
        print('HTML:', page.evaluate("document.getElementById('vtip').innerHTML")[:600])
        page.mouse.move(5, 5); page.wait_for_timeout(400)
    b.close()
