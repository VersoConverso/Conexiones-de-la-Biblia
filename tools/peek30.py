"""Vista rápida: 1 Juan 4:1 en 360 px, «Muy grande» y «Normal», con Ap 2:2 expandido."""
from playwright.sync_api import sync_playwright
import sys; sys.path.insert(0, '.')
from fontpeek import ctx, wait
BASE = 'http://127.0.0.1:8765/index.html'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for tam in ('xl', 'm'):
        c = ctx(b, viewport={'width': 360, 'height': 780}, device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(BASE); pg.wait_for_timeout(1200)
        pg.evaluate(f"localStorage.setItem('conexiones-biblia-tamano', '{tam}')")
        pg.goto(BASE + '#1-juan-4:1'); pg.reload(); wait(pg)
        info = pg.evaluate("""(() => {
          const li = [...document.querySelectorAll('#listBody .lv-row')].find(r => r.querySelector('a.lv-go').dataset.go === 'Apocalipsis 2:2');
          li.querySelector('.lv-exp').click();
          const t = li.querySelector('.lv-txt'), ref = li.querySelector('.lv-ref'), rg = document.createRange(); rg.selectNodeContents(t);
          const lefts = [...new Set([...rg.getClientRects()].map(r => Math.round(r.left)))];
          li.scrollIntoView({block: 'center'});
          return {open: li.classList.contains('open'), refLeft: Math.round(ref.getBoundingClientRect().left), refRight: Math.round(ref.getBoundingClientRect().right), lefts, h: Math.round(t.offsetHeight)};
        })()""")
        pg.wait_for_timeout(300)
        print(tam, info, errs)
        pg.screenshot(path=f'../shots28/v26_{tam}_ap22.png')
        c.close()
    b.close()
