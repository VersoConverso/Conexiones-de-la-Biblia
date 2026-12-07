import sys
from playwright.sync_api import sync_playwright
ok_all = True
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 800})
    ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); } catch (e) {}")
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = ctx.new_page()
    pg.goto('http://127.0.0.1:8791/index.html#juan-3:16', wait_until='domcontentloaded'); pg.wait_for_timeout(3000)
    pg.evaluate("window.__clip=null; try{ navigator.clipboard.writeText = async (t)=>{ window.__clip=t; return true; }; }catch(e){}")
    pg.click('#lsMenuBtn'); pg.wait_for_timeout(300)
    print('lsShare visible', pg.is_visible('#lsShare'))
    box = pg.locator('#lsShare').bounding_box()
    x, y = box['x']+box['width']/2, box['y']+box['height']/2
    pg.mouse.move(x, y); pg.mouse.down(); pg.wait_for_timeout(750); pg.mouse.up(); pg.wait_for_timeout(500)
    clip = pg.evaluate('window.__clip')
    print('clip:', repr(clip))
    good = bool(clip) and clip.startswith('https://versoconverso.github.io/Conexiones-de-la-Biblia/') and '\n' not in clip and ' ' not in clip
    print('PASS solo enlace' if good else 'FAIL solo enlace'); ok_all &= good
    b.close()
sys.exit(0 if ok_all else 1)
