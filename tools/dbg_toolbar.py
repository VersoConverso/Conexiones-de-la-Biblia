import sys
from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8765/index.html'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w in (360, 390, 412, 430):
        ctx = b.new_context(viewport={'width': w, 'height': 800}, device_scale_factor=2, has_touch=True, is_mobile=True)
        page = ctx.new_page()
        page.goto(BASE)
        page.wait_for_selector('#pTop li a.cite', timeout=60000)
        r = page.evaluate("""() => { const sb = document.querySelector('#vw-lista').closest('.segbtns').getBoundingClientRect();
            return [...document.querySelectorAll('.toolbar .segbtns label')].map(l => { const q = l.getBoundingClientRect();
              const vis = Math.max(0, Math.min(q.right, l.closest('.segbtns').getBoundingClientRect().right) - q.left);
              return l.textContent + ': ' + Math.round(vis) + '/' + Math.round(q.width) + 'px visibles'; }); }""")
        print(w, r)
        page.locator('.toolbar').screenshot(path=f'../shots10/toolbar_{w}.png')
        ctx.close()
    b.close()
