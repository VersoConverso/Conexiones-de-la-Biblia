from playwright.sync_api import sync_playwright
OUT='../shots28'
errs=[]
def wait_txt(pg):
    pg.wait_for_function("document.querySelector('#listBody .lv-txt') && !document.querySelector('#listBody .lv-txt.wait')", timeout=60000); pg.wait_for_timeout(400)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':412,'height':915},device_scale_factor=2,is_mobile=True,has_touch=True)
    ctx.route('**/fonts.g*apis.com/**', lambda r: r.abort())
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:8765/index.html#mateo-7:7'); wait_txt(pg)
    pg.screenshot(path=f'{OUT}/m2_top.png')
    # capítulo: vista compacta
    pg.fill('#jump','Juan 3'); pg.press('#jump','Enter'); pg.wait_for_timeout(800)
    pg.screenshot(path=f'{OUT}/m2_juan3.png')
    print('vista', pg.evaluate("[!!document.querySelector('.ls-grp.lv'), document.querySelectorAll('#listBody a.ls-ref').length, document.querySelectorAll('#listBody a.ls-go').length]"))
    # tocar el versículo 16
    loc = pg.locator('#listBody a.ls-go').nth(15); loc.scroll_into_view_if_needed(); loc.tap(); pg.wait_for_timeout(900)
    print('tras tocar v16:', pg.evaluate("[document.getElementById('lsTitle').textContent, location.hash, !document.getElementById('lsBack').hidden, document.getElementById('lsBack').textContent, scrollY, history.state]"))
    wait_txt(pg); pg.screenshot(path=f'{OUT}/m2_j316.png')
    # tocar una referencia (ir)
    r = pg.locator('#listBody a.lv-go').nth(1); r.tap(); pg.wait_for_timeout(900); wait_txt(pg)
    print('tras ir:', pg.evaluate("[document.getElementById('lsTitle').textContent, location.hash, document.getElementById('lsBack').textContent, history.length]"))
    pg.screenshot(path=f'{OUT}/m2_ir.png')
    pg.tap('#lsBack'); pg.wait_for_timeout(1000)
    print('tras volver:', pg.evaluate("[document.getElementById('lsTitle').textContent, location.hash, document.getElementById('lsBack').hidden ? '' : document.getElementById('lsBack').textContent, scrollY]"))
    pg.tap('#lsBack'); pg.wait_for_timeout(1000)
    print('tras volver 2:', pg.evaluate("[document.getElementById('lsTitle').textContent, location.hash, document.getElementById('lsBack').hidden, scrollY]"))
    pg.screenshot(path=f'{OUT}/m2_volver.png')
    print('errores', errs)
    b.close()
