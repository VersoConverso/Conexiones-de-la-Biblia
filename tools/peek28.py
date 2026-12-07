import sys
from playwright.sync_api import sync_playwright
OUT='../shots28'
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':412,'height':915},device_scale_factor=2,is_mobile=True,has_touch=True)
    ctx.route('**/fonts.g*apis.com/**', lambda r: r.abort())
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
    pg.goto('http://127.0.0.1:8765/index.html#mateo-7:7')
    pg.wait_for_function("document.querySelector('#listBody .lv-txt') && !document.querySelector('#listBody .lv-txt.wait')", timeout=60000)
    pg.wait_for_timeout(600)
    pg.screenshot(path=f'{OUT}/m_top.png')
    pg.evaluate('window.scrollTo(0, 900)'); pg.wait_for_timeout(300)
    pg.screenshot(path=f'{OUT}/m_scroll.png')
    print(pg.evaluate("[document.querySelectorAll('.lv-row').length, document.querySelectorAll('.lv-row.trunc').length, document.querySelector('.lv-more') && document.querySelector('.lv-more').textContent, document.getElementById('lsSub').textContent]"))
    print('errores', errs)
    b.close()
