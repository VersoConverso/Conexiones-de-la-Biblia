import os
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8765/index.html'
OUT = '../shots2'
os.makedirs(OUT, exist_ok=True)
logs = []


def new_page(b, name, w, h, scheme='light', dsf=1):
    ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=scheme, device_scale_factor=dsf)
    page = ctx.new_page()
    page.on('console', lambda m: logs.append((name, m.type, m.text[:300])))
    page.on('pageerror', lambda e: logs.append((name, 'pageerror', str(e)[:300])))
    return ctx, page


def load(page):
    page.goto(URL)
    page.wait_for_function("document.getElementById('plotTitle').textContent.includes('conexiones entre')", timeout=60000)
    page.wait_for_timeout(1500)


def set_votes(page, idx):
    page.evaluate("(i) => { const s = document.getElementById('votes'); s.value = String(i); s.dispatchEvent(new Event('input', {bubbles: true})); }", idx)
    page.wait_for_timeout(700)


def clip_plot(page, path):
    page.locator('.main > section').screenshot(path=path)


with sync_playwright() as b0:
    b = b0.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for scheme in ('light', 'dark'):
        ctx, page = new_page(b, scheme, 1440, 900, scheme=scheme)
        load(page)
        clip_plot(page, f'{OUT}/{scheme}_v3.png')
        set_votes(page, 4)   # >= 5 votos
        clip_plot(page, f'{OUT}/{scheme}_v5.png')
        set_votes(page, 7)   # >= 10 votos
        clip_plot(page, f'{OUT}/{scheme}_v10.png')
        set_votes(page, 2)
        if scheme == 'light':
            page.click('label[for="cm-fuerza"]')
            page.wait_for_timeout(600)
            clip_plot(page, f'{OUT}/{scheme}_fuerza.png')
            page.click('label[for="cm-tipo"]')
            page.wait_for_timeout(300)
            box = page.locator('#plot').bounding_box()
            page.mouse.move(box['x'] + box['width'] * 0.88, box['y'] + box['height'] * 0.4)
            page.wait_for_timeout(500)
            clip_plot(page, f'{OUT}/{scheme}_hover_nt.png')
        ctx.close()
    b.close()

for l in sorted(set(logs)):
    print(l)
print('done')
