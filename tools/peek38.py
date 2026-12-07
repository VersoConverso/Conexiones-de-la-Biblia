import sys
sys.path.insert(0, '.')
from fontpeek import ctx, wait
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    c = ctx(b, viewport={'width': 412, 'height': 915}, device_scale_factor=1, is_mobile=True, has_touch=True)
    p = c.new_page()
    p.goto(base + '#juan-3:16'); wait(p)
    p.screenshot(path='../shots38/a_verse.png')
    p.click('#lsMenuBtn'); p.wait_for_timeout(300)
    p.screenshot(path='../shots38/b_menu.png')
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    p.goto(base + '#juan-3'); wait(p)
    p.screenshot(path='../shots38/c_chap.png')
    c.close(); b.close()
