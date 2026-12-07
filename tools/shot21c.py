from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8765/index.html'; OUT = '../shots21'
fails = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w in (320, 360, 390, 430, 1440):
        mob = w < 1000
        kw = dict(viewport={'width': w, 'height': 844})
        if mob: kw.update(device_scale_factor=2, has_touch=True, is_mobile=True)
        ctx = b.new_context(**kw); ctx.route('**/fonts.g*apis.com/**', lambda r: r.abort())
        page = ctx.new_page(); page.goto(BASE); page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=60000)
        r = page.evaluate("[...document.querySelectorAll('.ls-acts .btn')].map(b => { const r = b.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.width), b.scrollWidth <= b.clientWidth]; })")
        sw = page.evaluate('document.scrollingElement.scrollWidth')
        one_row = len({t for t, _, _ in r}) == 1; equal = max(x for _, x, _ in r) - min(x for _, x, _ in r) <= 1; whole = all(ok for *_, ok in r)
        ok = whole and sw <= w and (one_row and equal if 340 < w else True)
        print(('OK   ' if ok else 'FAIL ') + f'{w}px: {r} un renglón={one_row} iguales={equal} sin desbordar={sw <= w}')
        if not ok: fails.append(w)
        if w == 390: page.locator('.ls-head').screenshot(path=OUT + '/acciones_390.png')
        ctx.close()
    b.close()
print('FALLAS:', len(fails))
