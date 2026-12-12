import sys
sys.path.insert(0, '/mnt/project-files/v119/prueba')
from playwright.sync_api import sync_playwright
from lib import INIT
O, P = sys.argv[1], sys.argv[2]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    c = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True)
    c.add_init_script(INIT); c.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:%s/t.html' % P); pg.wait_for_timeout(1800)
    if pg.is_visible('#newsOk'): pg.click('#newsOk')
    pg.evaluate("localStorage.setItem('conexiones-biblia-recientes', JSON.stringify(['G26','amor','Juan 3:16']))")
    pg.click('.tab[data-tab="mz"]'); pg.wait_for_timeout(700)
    pg.click('#mzNew' if pg.is_visible('#mzNew') else '#mzPlus'); pg.wait_for_timeout(300)
    pg.click('#mzPM [data-k="p"]'); pg.wait_for_timeout(500)
    pg.click('#mzPDF .bkin'); pg.wait_for_timeout(400); pg.click('#pkRc'); pg.wait_for_timeout(300)
    print('recientes AP:', pg.inner_text('#pkBody').replace('\n', ' / '), errs)
