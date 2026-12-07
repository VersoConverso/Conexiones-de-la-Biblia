import os, sys
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8765/index.html'
OUT = '../shots8'
os.makedirs(OUT, exist_ok=True)
fails, errs = [], []


def check(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    if not cond:
        fails.append(msg)


JS_CONTRAST = """() => {
  const toRGB = (c) => { const cv = document.createElement('canvas'); cv.width = cv.height = 1;
    const x = cv.getContext('2d', {willReadFrequently: true}); x.fillStyle = '#000'; x.fillStyle = c; x.fillRect(0, 0, 1, 1);
    const d = x.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2]]; };
  const lum = ([r, g, b]) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
  const el = document.querySelector('footer.credit');
  const fg = toRGB(getComputedStyle(el).color), bg = toRGB(getComputedStyle(document.body).backgroundColor);
  const a = lum(fg), b = lum(bg); const ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
  const r = el.getBoundingClientRect();
  const all = [...document.querySelectorAll('.wrap > *')].filter((n) => n.offsetParent !== null);
  return {ratio: Math.round(ratio * 100) / 100, fg, bg, text: el.textContent, size: getComputedStyle(el).fontSize,
          lastVisible: all[all.length - 1] === el, right: Math.round(r.right), left: Math.round(r.left), bottom: Math.round(r.bottom + scrollY),
          docH: document.documentElement.scrollHeight, overflowX: document.documentElement.scrollWidth > document.documentElement.clientWidth,
          author: (document.querySelector('meta[name=author]') || {}).content};
}"""


def run(b, tag, **kw):
    ctx = b.new_context(**kw)
    page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append(str(e)[:200]))
    page.goto(BASE + '#isaias-53')
    page.wait_for_function("document.getElementById('plotTitle').textContent.includes('conexiones entre')", timeout=60000)
    page.wait_for_selector('#pTop li a.cite', timeout=15000)
    page.wait_for_timeout(800)
    page.evaluate('window.scrollTo(0, document.documentElement.scrollHeight)')
    page.wait_for_timeout(400)
    r = page.evaluate(JS_CONTRAST)
    print(f"   [{tag}] {r}")
    check(r['text'] == 'Hecho por Ismael Pérez Valdez', f'{tag}: texto del crédito')
    check(r['lastVisible'], f'{tag}: es el último elemento de la página')
    check(r['ratio'] >= 4.5, f"{tag}: contraste {r['ratio']}:1 (mínimo 4.5)")
    check(not r['overflowX'], f'{tag}: sin desbordamiento horizontal')
    check(r['author'] == 'Ismael Pérez Valdez', f'{tag}: meta author')
    page.screenshot(path=f'{OUT}/{tag}.png')
    ctx.close()


with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    run(b, 'claro_1440', viewport={'width': 1440, 'height': 900})
    run(b, 'oscuro_1440', viewport={'width': 1440, 'height': 900}, color_scheme='dark')
    run(b, 'movil_390', viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
    b.close()

print('errores de pagina:', sorted(set(errs)) or 'ninguno')
print('FALLOS:', fails or 'ninguno')
sys.exit(1 if fails else 0)
