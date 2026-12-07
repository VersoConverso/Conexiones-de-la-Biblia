"""v15: los tres botones de «Orden» del mismo ancho y llenando la barra (celular 320-430 px y computadora)."""
from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8765/index.html'; OUT = '../shots21'
import os; os.makedirs(OUT, exist_ok=True)
fails = []
def check(c, m):
    print(('OK   ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
M = """(() => { const box = document.querySelector('#toolbar .segbtns').getBoundingClientRect();
  const ls = [...document.querySelectorAll('#toolbar .segbtns label')].map(l => { const r = l.getBoundingClientRect(); return [r.left, r.right, r.height, l.scrollWidth <= l.clientWidth]; });
  return {box: [box.left, box.right], ls}; })()"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, mob in ((320, True), (360, True), (390, True), (412, True), (430, True), (1440, False)):
        kw = dict(viewport={'width': w, 'height': 844 if mob else 900})
        if mob: kw.update(device_scale_factor=2, has_touch=True, is_mobile=True)
        ctx = b.new_context(**kw); ctx.route('**/fonts.g*apis.com/**', lambda r: r.abort())
        page = ctx.new_page(); errs = []; page.on('pageerror', lambda e: errs.append(str(e)))
        page.goto(BASE); page.wait_for_selector('#listBody details.ls-grp', timeout=60000)
        page.click('label[for="lsort-rel"]'); page.wait_for_timeout(300)
        m = page.evaluate(M); box, ls = m['box'], m['ls']
        widths = [round(r - l, 1) for l, r, h, ok in ls]
        equal = max(widths) - min(widths) <= 1.5
        inner = box[1] - box[0] - 2                      # sin el borde de 1 px a cada lado
        filled = abs(sum(widths) + 2 - (box[1] - box[0])) <= 2.5
        whole = all(ok for *_, ok in ls) and len({round(h) for *_, h, _ in ls}) == 1
        if mob:
            card = page.evaluate("(() => { const r = document.getElementById('toolbar').getBoundingClientRect(); return [r.left, r.right]; })()")
            full = abs((box[1] - box[0]) - (card[1] - card[0])) <= 34   # la barra ocupa el ancho de la tarjeta (menos su margen interior)
            if w >= 360: check(equal and filled and whole and full, f'{w}px: anchos {widths}, barra {inner:.0f}px, llena y sin cortes')
            else: check(filled and whole, f'{w}px (muy angosto): anchos {widths}, llena y sin cortes')
        else:
            check(equal and filled and whole, f'{w}px computadora: anchos {widths}, iguales y sin cortes')
        if w in (390, 1440): page.locator('#toolbar').screenshot(path=f'{OUT}/orden_{w}.png')
        check(not errs, f'{w}px: sin errores de página')
        ctx.close()
    b.close()
print('FALLAS:', len(fails))
