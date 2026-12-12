from playwright.sync_api import sync_playwright
from lib import INIT
PAGE="index.html"
def page(b,w,h,th,verse):
    c=b.new_context(viewport={'width':w,'height':h},color_scheme=th,has_touch=True,is_mobile=True,device_scale_factor=2)
    c.add_init_script(INIT); c.route('**/*',lambda r:r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg=c.new_page(); pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto("http://127.0.0.1:8816/"+PAGE); pg.wait_for_timeout(1800)
    pg.click('#newsOk')
    if not pg.is_visible('#jump') and pg.is_visible('#rdRunQ'): pg.click('#rdRunQ'); pg.wait_for_timeout(400)
    pg.fill('#jump',verse); pg.keyboard.press('Enter'); pg.wait_for_timeout(2000)
    pg.click('#rdcMode'); pg.wait_for_timeout(2200)
    return pg
