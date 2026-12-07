import sys, json
sys.path.insert(0, '.')
from fontpeek import ctx
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots51/'
seed = {str(26134): {'c': 'amarillo', 'n': '', 't': 1}, str(26135): {'c': 'verde', 'n': '', 't': 2},
        str(26136): {'c': 'azul', 'n': 'El amor de Dios es para todos', 't': 3}, str(26137): {'c': 'rosa', 'n': '', 't': 4},
        str(26138): {'c': 'morado', 'n': 'Creer es la condición', 't': 5}}
INIT = "try { if (!localStorage.getItem('conexiones-biblia-notas')) localStorage.setItem('conexiones-biblia-notas', %s); localStorage.setItem('conexiones-biblia-modo', sessionStorage.getItem('modo') || 'lectura'); } catch (e) {}" % json.dumps(json.dumps(seed))
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    for scheme in ('dark', 'light'):
        c = ctx(b, ver='bes', viewport={'width': 412, 'height': 820}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme=scheme)
        c.add_init_script(INIT)
        p = c.new_page(); p.on('pageerror', lambda e: errs.append(str(e)))
        p.goto(base + '#juan-3:14-18'); p.wait_for_selector('#listBody .rd-v', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(1200)
        p.evaluate("() => { const s = document.querySelector('#listBody .rd-v[data-v=\"26134\"]'); window.scrollTo(0, s.getBoundingClientRect().top + scrollY - 140); }"); p.wait_for_timeout(500)
        p.screenshot(path=OUT + 'peek_lectura_%s.png' % scheme)
        if scheme == 'dark':
            p.evaluate("() => { sessionStorage.setItem('modo', 'estudio'); }")
            p.reload(); p.wait_for_selector('#listBody .ls-grp .ls-vt', timeout=60000); p.wait_for_timeout(1200)
            p.evaluate("() => { const s = document.querySelector('#listBody .ls-grp[data-v=\"26136\"]'); window.scrollTo(0, s.getBoundingClientRect().top + scrollY - 60); }"); p.wait_for_timeout(600)
            p.screenshot(path=OUT + 'peek_estudio_dark.png')
            p.click('#lsMenuBtn'); p.wait_for_timeout(200); p.click('#lsMkList'); p.wait_for_timeout(600)
            p.screenshot(path=OUT + 'peek_lista_dark.png')
        else:
            p.goto(base); p.wait_for_timeout(1500)
            p.screenshot(path=OUT + 'peek_inicio_light.png')
        c.close()
    print('errs', errs[:3])
    b.close()
