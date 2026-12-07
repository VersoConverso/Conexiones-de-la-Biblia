from playwright.sync_api import sync_playwright
OUT='../shots28'
errs=[]
def wait_txt(pg):
    pg.wait_for_function("document.querySelector('#listBody .lv-txt') && !document.querySelector('#listBody .lv-txt.wait')", timeout=60000); pg.wait_for_timeout(400)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':1366,'height':860})
    ctx.route('**/fonts.g*apis.com/**', lambda r: r.abort())
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:8765/index.html#isaias-53:4-6'); wait_txt(pg)
    pg.screenshot(path=f'{OUT}/d_top.png')
    pg.click('#lsMenuBtn'); pg.wait_for_timeout(200); pg.screenshot(path=f'{OUT}/d_menu.png', clip={'x':900,'y':200,'width':466,'height':330})
    print('menu', pg.evaluate("[...document.querySelectorAll('#lsMenu [role=menuitem]')].map(b=>b.textContent.trim())"))
    pg.keyboard.press('Escape')
    pg.click('#fltBtn'); pg.wait_for_timeout(200)
    print('libros', pg.evaluate("[...document.getElementById('lsBook').querySelectorAll('option, optgroup')].map(o=>o.tagName==='OPTGROUP'?'['+o.label+']':o.textContent)"))
    pg.screenshot(path=f'{OUT}/d_filtros.png', clip={'x':0,'y':0,'width':1366,'height':520})
    pg.select_option('#lsBook','g:evan'); pg.wait_for_timeout(500)
    print('evangelios', pg.evaluate("[document.getElementById('lsSub').textContent, document.getElementById('fltBtn').textContent, [...document.querySelectorAll('.lv-rv b')].map(x=>x.textContent).join(' ')]"))
    pg.select_option('#lsBook','all'); pg.wait_for_timeout(300)
    pg.click('#fltBtn')
    pg.evaluate('window.scrollTo(0, 700)'); pg.wait_for_timeout(300)
    pg.screenshot(path=f'{OUT}/d_scroll.png')
    print('errores', errs)
    b.close()
