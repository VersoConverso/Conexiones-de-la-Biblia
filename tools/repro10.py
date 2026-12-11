import sys
sys.path.insert(0, '/mnt/project-files/v113/prueba')
from h113 import *
REC = "localStorage.setItem('conexiones-biblia-recientes', JSON.stringify(['Juan 3:16','Salmos 23','Romanos 8:28','Isaías 41:10','Génesis 1:1','Mateo 5:3-12','Filipenses 4:13','Hebreos 11:1']))"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'dark')]:
        ctx, pg, cdp = setup(b, w, h, theme)
        ev(pg, REC)
        pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2000)
        # top search focus
        pg.click('#jump'); pg.wait_for_timeout(400)
        print(w, 'top recent', rect(pg, '#recent'), 'toolbar', rect(pg, '#toolbar'), 'vh', h)
        pg.screenshot(path=f'{OUT}/r10_top_{w}.png')
        pg.keyboard.press('Escape'); pg.evaluate("document.activeElement.blur()")
        pg.fill('#jump', 'Juan 3'); pg.keyboard.press('Enter'); pg.wait_for_timeout(1200)
        scroll(pg, 900)
        print(w, 'rdRun hidden?', ev(pg, "document.getElementById('rdRun').hidden"), 'bars-hid', ev(pg, "document.body.classList.contains('bars-hid')"))
        scroll(pg, -200, 3)
        try:
            pg.click('#rdRunQ', timeout=2000); pg.wait_for_timeout(500); pg.fill('#jump',''); pg.wait_for_timeout(300)
            print(w, 'flot recent', rect(pg, '#recent'), 'toolbar', rect(pg, '#toolbar'), ev(pg, "getComputedStyle(document.getElementById('toolbar')).overflow"))
            pg.screenshot(path=f'{OUT}/r10_flot_{w}.png')
        except Exception as e: print('no rdRunQ', e)
        info = ev(pg, "(() => { const b = document.getElementById('recent'); const r = b.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), b.scrollHeight, b.clientHeight]; })()")
        pg.set_viewport_size({'width': w, 'height': 340}); pg.wait_for_timeout(500)
        info2 = ev(pg, "(() => { const b = document.getElementById('recent'); const r = b.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), b.scrollHeight, b.clientHeight, innerHeight]; })()")
        print(w, 'flot normal', info, 'kb', info2)
        ev(pg, "document.getElementById('recent').scrollTop = 999"); pg.wait_for_timeout(1000); print(w, 'scrollTop', ev(pg, "document.getElementById('recent').scrollTop"))
        pg.screenshot(path=f'{OUT}/r10_flot_kb_{w}.png'); print(w,'after shot', ev(pg, "document.getElementById('recent').scrollTop"), ev(pg, "[...document.querySelectorAll('.rc-go')].map(e=>Math.round(e.getBoundingClientRect().top)).join(',')"))
        ctx.close()
