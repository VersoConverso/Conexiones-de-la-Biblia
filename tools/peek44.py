"""Vistazo a v44: la barra en los dos modos, el menú ⋮ desde la barra, la voz arriba y el espacio del final."""
import sys, re
sys.path.insert(0, '.')
from fontpeek import ctx
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots44/'
import os; os.makedirs(OUT, exist_ok=True)
MOCK = re.search(r"MOCK = r'''(.*?)'''", open('./shot41.py', encoding='utf-8').read(), re.S).group(1)
def newpage(b, mode='lectura', w=412, h=915, tam=None, ver=None):
    c = ctx(b, viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=w < 700, has_touch=w < 700)
    c.add_init_script(MOCK)
    js = "try { localStorage.setItem('conexiones-biblia-modo', '%s');" % mode
    if tam: js += " localStorage.setItem('conexiones-biblia-tamano', '%s');" % tam
    if ver: js += " localStorage.setItem('conexiones-biblia-traduccion', '%s');" % ver
    c.add_init_script(js + " } catch (e) {}")
    p = c.new_page(); p._errs = []
    p.on('pageerror', lambda e: p._errs.append(str(e)))
    return p
def ready(p, sel='#listBody .rd-v'):
    p.wait_for_selector(sel, timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(700)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    what = sys.argv[1:]
    if 'barra' in what:
        p = newpage(b); p.goto(base + '#ester-9'); ready(p)
        p.evaluate('window.scrollTo(0, 1200)'); p.wait_for_timeout(500)
        print('barra:', p.evaluate("[document.getElementById('rdRun').hidden, document.getElementById('rdRunT').textContent]"))
        p.screenshot(path=OUT + 'barra_lectura.png')
        p.click('#rdMenuBtn'); p.wait_for_timeout(300)
        p.screenshot(path=OUT + 'barra_menu.png')
        print('errores', p._errs)
    if 'estudio' in what:
        p = newpage(b, 'estudio'); p.goto(base + '#juan-3'); ready(p, '#listBody .ls-grp')
        p.evaluate('window.scrollTo(0, 1500)'); p.wait_for_timeout(500)
        print('estudio:', p.evaluate("[document.getElementById('rdRun').hidden, document.getElementById('rdRunT').textContent, Math.round([...document.querySelectorAll('.lv-head')].map(h => h.getBoundingClientRect().top).find(t => t >= 0))]"))
        p.screenshot(path=OUT + 'barra_estudio.png')
        print('errores', p._errs)
    if 'nav' in what:
        p = newpage(b, tam='xl'); p.goto(base + '#proverbios-1'); ready(p)
        p.locator('#resCard .rd-nav').screenshot(path=OUT + 'nav_prov1.png')
        print('nav:', p.evaluate("[...document.querySelectorAll('.rd-nav .btn')].map(b => [b.textContent, b.scrollWidth <= b.clientWidth])"))
        p.goto(base + '#colosenses-4'); ready(p)
        print('nav:', p.evaluate("[...document.querySelectorAll('.rd-nav .btn')].map(b => [b.textContent, b.scrollWidth <= b.clientWidth])"))
        p.locator('#resCard .rd-nav').screenshot(path=OUT + 'nav_col4.png')
    if 'final' in what:
        p = newpage(b); p.goto(base + '#genesis-50:20,salmos-30:5,salmos-126:5-6,salmos-27:13-14,isaias-54:13'); ready(p)
        p.evaluate('window.scrollTo(0, document.documentElement.scrollHeight)'); p.wait_for_timeout(500)
        print('final:', p.evaluate("(() => { const s = [...document.querySelectorAll('#listBody .rd-v')].pop(), r = s.getClientRects()[0]; return [Math.round(r.top), document.getElementById('rdRunT').textContent]; })()"))
        p.screenshot(path=OUT + 'final.png')
    if 'voz' in what:
        p = newpage(b); p.goto(base + '#genesis-50:20,salmos-30:5,salmos-126:5-6,salmos-27:13-14,isaias-54:13'); ready(p)
        p.evaluate('window.__tts.hold = true'); p.click('#lsListen'); p.wait_for_timeout(400)
        for i in range(4):
            p.click('#ttsNext'); p.wait_for_timeout(900)
            print('voz', i, p.evaluate("(() => { const h = document.querySelector('.rd-v.tts-cur'), r = h.getClientRects()[0], c = h.closest('.rd-col').getBoundingClientRect(); return [document.getElementById('ttsRef').textContent, Math.round(r.top), Math.round(c.top), document.getElementById('rdRunT').textContent]; })()"))
            p.screenshot(path=OUT + f'voz_{i}.png')
        p2 = newpage(b); p2.goto(base + '#juan-3'); ready(p2)
        p2.evaluate('window.__tts.hold = true'); p2.click('#lsListen'); p2.wait_for_timeout(400)
        for i in range(12): p2.click('#ttsNext'); p2.wait_for_timeout(120)
        p2.wait_for_timeout(900)
        print('voz juan', p2.evaluate("(() => { const h = document.querySelector('.rd-v.tts-cur'), r = h.getClientRects()[0]; return [document.getElementById('ttsRef').textContent, Math.round(r.top), document.getElementById('rdRunT').textContent]; })()"))
        p2.screenshot(path=OUT + 'voz_juan.png')
        print('errores', p._errs + p2._errs)
    b.close()
