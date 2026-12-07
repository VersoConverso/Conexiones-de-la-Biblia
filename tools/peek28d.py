from playwright.sync_api import sync_playwright
def wait_list(page):
    page.wait_for_selector('#listBody .ls-grp', timeout=60000)
    page.wait_for_function("!document.getElementById('lsCopy').disabled && !document.querySelector('#listBody .lv-txt.wait')", timeout=60000)
    page.wait_for_timeout(200)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for w in (320, 360):
        ctx=b.new_context(viewport={'width':w,'height':700},device_scale_factor=2,is_mobile=True,has_touch=True); ctx.route('**/fonts.g*apis.com/**', lambda r: r.abort())
        pg=ctx.new_page()
        for h in ('#1-tesalonicenses-4:16', '#juan-3'):
            pg.goto('http://127.0.0.1:8765/index.html'+h); wait_list(pg)
            sw=pg.evaluate('document.scrollingElement.scrollWidth')
            over=pg.evaluate("[...document.querySelectorAll('#listBody .lv-ref, #listBody .ls-ref')].filter(e => e.scrollWidth > e.clientWidth + 1).length")
            print(w, h, 'scrollWidth', sw, 'desbordes', over)
            pg.screenshot(path=f'../shots28/w{w}_{h[1:6]}.png')
        ctx.close()
    b.close()
    try:
        wk = p.webkit.launch(); print('webkit disponible'); wk.close()
    except Exception as e:
        print('webkit no disponible:', str(e)[:120])
