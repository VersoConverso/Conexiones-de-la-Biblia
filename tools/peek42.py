"""Vistazo rápido al modo Lectura (capturas y datos del DOM) mientras se ajusta."""
import sys, json
sys.path.insert(0, '.')
from fontpeek import ctx
import re as _re
MOCK = _re.search(r"MOCK = r'''(.*?)'''", open('./shot41.py', encoding='utf-8').read(), _re.S).group(1)   # sin importar shot41 (correría sus pruebas)
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots42/'
import os; os.makedirs(OUT, exist_ok=True)
LECT = "try { localStorage.setItem('conexiones-biblia-modo', 'lectura'); } catch (e) {}"
def rwait(p):
    p.wait_for_selector('#listBody .rd-v', timeout=60000)
    p.evaluate('document.fonts.ready'); p.wait_for_timeout(700)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    allerrs = []
    def newpage(w=412, h=915, lect=True, ver=None):
        c = ctx(b, viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=w < 700, has_touch=w < 700)
        c.add_init_script(MOCK)
        if lect: c.add_init_script(LECT)
        if ver: c.add_init_script("try { localStorage.setItem('conexiones-biblia-traduccion', '%s'); } catch (e) {}" % ver)
        p = c.new_page()
        p.on('pageerror', lambda e: allerrs.append(str(e)))
        p.on('console', lambda m: allerrs.append(m.text) if m.type == 'error' else None)
        return p
    for wname in sys.argv[1:]:
        if wname == 'buscar':
            p = newpage(); p.goto(base + '#buscar=amor%20de%20Dios'); rwait(p)
            print(p.evaluate("[document.getElementById('lsSub').textContent, document.querySelectorAll('.rd-blk').length, document.querySelectorAll('mark').length]"))
            p.screenshot(path=OUT + 'buscar.png')
        elif wname == 'strong':
            p = newpage(); p.goto(base + '#palabra=G26'); rwait(p); p.wait_for_timeout(1500)
            print(p.evaluate("[document.querySelectorAll('.rd-blk').length, document.querySelectorAll('mark.hl').length, document.querySelector('.wd-more').textContent, document.getElementById('lsSub').textContent]"))
            p.screenshot(path=OUT + 'strong.png')
        elif wname == 'heb':
            p = newpage(); p.goto(base + '#genesis-1'); rwait(p)
            p.click('.rd-cn'); p.wait_for_selector('.rds-w', timeout=30000); p.wait_for_timeout(800)
            print(p.evaluate("[document.getElementById('rdsTitle').textContent, document.getElementById('rdsWordsH').textContent, [...document.querySelectorAll('.rds-wo')].map(x => x.textContent).join(' ')]"))
            p.screenshot(path=OUT + 'heb.png')
        elif wname == 'dos':
            p = newpage(1280, 900, ver='ambas'); p.goto(base + '#salmos-23'); rwait(p)
            print(p.evaluate("[document.querySelectorAll('.rd-col').length, document.getElementById('lsSub').textContent, [...document.querySelectorAll('.rd-tit')].map(x => x.textContent)]"))
            p.screenshot(path=OUT + 'dos.png')
            p2 = newpage(412, 915, ver='ambas'); p2.goto(base + '#juan-3:16-18'); rwait(p2)
            p2.screenshot(path=OUT + 'dos_movil.png')
        elif wname == 'tts':
            p = newpage(); p.goto(base + '#juan-3:14-18'); rwait(p)
            p.evaluate('window.__tts.ms = 5'); p.click('#lsListen')
            p.wait_for_function("document.getElementById('tts').hidden && window.__tts.log.length > 3", timeout=30000)
            print([e['text'][:60] for e in p.evaluate('window.__tts.log')])
        elif wname == 'cap':
            p = newpage(); p.goto(base + '#salmos-3:8-4:2'); rwait(p)
            p.screenshot(path=OUT + 'cap.png')
            p.evaluate('window.__tts.ms = 5'); p.click('#lsListen')
            p.wait_for_function("document.getElementById('tts').hidden && window.__tts.log.length > 3", timeout=30000)
            print([e['text'][:50] for e in p.evaluate('window.__tts.log')])
        elif wname == 'estudio':
            p = newpage(lect=False); p.goto(base + '#juan-3:16')
            p.wait_for_selector('#listBody .ls-grp', timeout=60000); p.wait_for_timeout(800)
            p.screenshot(path=OUT + 'estudio.png')
    print('errores:', allerrs)
    b.close()
