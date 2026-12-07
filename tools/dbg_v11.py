from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1200, 'height': 800}); ctx.route('**/fonts.g*apis.com/**', lambda r: r.abort())
    page = ctx.new_page(); errs = []
    page.on('pageerror', lambda e: errs.append(str(e)[:400])); page.on('console', lambda m: errs.append(m.type + ': ' + m.text[:300]))
    page.goto('http://127.0.0.1:8765/index.html'); page.wait_for_timeout(8000)
    print(errs)
    print(page.evaluate("[document.getElementById('lsTitle').textContent, document.getElementById('lsSub').textContent, document.querySelectorAll('#listBody details').length, document.getElementById('listBody').innerHTML.slice(0, 300)]"))
    b.close()
