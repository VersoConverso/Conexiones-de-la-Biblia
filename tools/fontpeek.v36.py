"""Capturas con las tipografías reales servidas desde archivos locales (Google Fonts no está disponible aquí)."""
import sys, re
from playwright.sync_api import sync_playwright
F = '../fonts/node_modules/'
LIT = F + '@fontsource-variable/literata/files/literata-latin-opsz-normal.woff2'
EBG = {w: F + f'@fontsource/eb-garamond/files/eb-garamond-latin-{w}-normal.woff2' for w in (400, 500, 600)}
def css_for(url):
    if 'Literata' in url:
        return "@font-face{font-family:'Literata';font-style:normal;font-weight:200 900;font-display:swap;src:url(https://fonts.gstatic.com/local/lit.woff2) format('woff2-variations');}"
    return ''.join(f"@font-face{{font-family:'EB Garamond';font-style:normal;font-weight:{w};font-display:swap;src:url(https://fonts.gstatic.com/local/ebg{w}.woff2) format('woff2');}}" for w in (500, 600))
def font_file(url):
    if url.endswith('lit.woff2'): return LIT
    m = re.search(r'ebg(\d+)\.woff2', url); return EBG[int(m.group(1))]
CORS = {'Access-Control-Allow-Origin': '*'}
def ctx(b, seen=True, **kw):
    kw.setdefault('service_workers', 'block')      # las pruebas de siempre, sin el service worker de la app
    c = b.new_context(**kw)
    if seen:   # como quien ya vio los consejos de la versión nueva (para que la tarjeta no mueva lo demás)
        c.add_init_script("try { localStorage.setItem('conexiones-biblia-version', '9999-12-31'); } catch (e) {}")
    c.route('**/fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', headers=CORS, body=css_for(r.request.url)))
    c.route('**/fonts.gstatic.com/local/**', lambda r: r.fulfill(status=200, content_type='font/woff2', headers=CORS, path=font_file(r.request.url)))
    return c
def wait(p):
    p.wait_for_selector('#listBody .ls-grp', timeout=60000)
    p.wait_for_function("!document.querySelector('#listBody .lv-txt.wait') && !document.getElementById('lsCopy').disabled", timeout=60000)
    p.evaluate('document.fonts.ready'); p.wait_for_timeout(800)
if __name__ == '__main__':
    tag, base = sys.argv[1], sys.argv[2]
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        c = ctx(b, viewport={'width': 412, 'height': 915}, device_scale_factor=2, is_mobile=True, has_touch=True)
        p = c.new_page()
        p.goto(base + '#mateo-7:7'); wait(p)
        print(tag, p.evaluate("[document.fonts.check('16px Literata'), document.fonts.check('16px \"EB Garamond\"'), getComputedStyle(document.querySelector('.lv-txt')).fontFamily, [...document.querySelectorAll('.lv-row')].filter(r => r.classList.contains('trunc')).length, document.querySelector('h1').getBoundingClientRect().height]"))
        p.screenshot(path=f'../shots28/font_{tag}_m.png')
        p.goto(base + '#juan-3'); wait(p)
        p.screenshot(path=f'../shots28/font_{tag}_cap.png')
        c.close(); b.close()
