import os
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8765/index.html'
OUT = '../shots3'
os.makedirs(OUT, exist_ok=True)
logs = []

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1.5, has_touch=True, is_mobile=True)
    page = ctx.new_page()
    page.on('pageerror', lambda e: logs.append(('pageerror', str(e)[:300])))
    page.on('console', lambda m: logs.append((m.type, m.text[:200])) if m.type in ('error', 'warning') else None)
    page.goto(URL)
    page.wait_for_function("document.getElementById('plotTitle').textContent.includes('conexiones entre')", timeout=60000)
    page.wait_for_timeout(1500)
    page.screenshot(path=f'{OUT}/m_top.png')
    page.locator('.main > section').screenshot(path=f'{OUT}/m_plot.png')
    # tocar el diagrama (toca el capitulo bajo el dedo)
    box = page.locator('#plot').bounding_box()
    page.touchscreen.tap(box['x'] + box['width'] * 0.85, box['y'] + box['height'] * 0.5)
    page.wait_for_timeout(500)
    print('TAP ->', page.inner_text('#pTitle'))
    page.locator('.main > section').screenshot(path=f'{OUT}/m_plot_tap.png')
    print('scrollW/clientW', page.evaluate('[document.documentElement.scrollWidth, document.documentElement.clientWidth]'))
    ctx.close()
    b.close()
for l in sorted(set(logs)):
    print(l)
