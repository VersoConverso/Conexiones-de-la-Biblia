from playwright.sync_api import sync_playwright
INIT="try{sessionStorage.setItem('conexiones-biblia-pedir-sesion','1');localStorage.setItem('conexiones-biblia-pantalla-completa','0');localStorage.setItem('conexiones-biblia-pistas',JSON.stringify({vtap:-1,dtap:-1,swipe:-1,bibtab:-1,vhold:-1,stedit:-1,stcit:-1,st:-1,mz:-1,mzswipe:-1}));}catch(_){}"
def page(b,w,h,th):
    c=b.new_context(viewport={'width':w,'height':h},color_scheme=th,has_touch=True,is_mobile=True,device_scale_factor=2)
    c.add_init_script(INIT); c.route('**/*',lambda r:r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg=c.new_page(); pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto('http://127.0.0.1:8816/index.html'); pg.wait_for_timeout(1800)
    pg.click('#newsOk')
    if not pg.is_visible('#jump') and pg.is_visible('#rdRunQ'): pg.click('#rdRunQ'); pg.wait_for_timeout(400)
    pg.fill('#jump','Mateo 16:1'); pg.keyboard.press('Enter'); pg.wait_for_timeout(2000)
    pg.locator('.rd-next, #tbConn, .btn.rd-next').first
    pg.mouse.click(w*0.67,h-91); pg.wait_for_timeout(2200)
    return pg
