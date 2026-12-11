"""v113: cambiar entre Lectura y Estudio (parte 11)."""
import sys
from playwright.sync_api import sync_playwright
P = sys.argv[2] if len(sys.argv) > 2 else '8813'
BASE = f'http://127.0.0.1:{P}/'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
SEED = """() => { const P = (t) => __t.parsePassages(t).blocks[0];
  const L = [['Juan 3:16', 'Tema del amor', 'Nota uno'], ['Salmos 23:1', '', 'Nota dos'], ['Romanos 8:28', 'Otro título', '']];
  const it = L.map(([t, q, n]) => { const b = P(t); return [b.v0, b.v1 - b.v0, n, q]; });
  localStorage.setItem('conexiones-biblia-estudios', JSON.stringify([{ id: 'abcd1234', t: 1765000000000, ti: 'El amor de Dios', de: '', it }]));
  for (const r of ['Juan 14:27', 'Salmos 143:8', 'Isaías 41:10']) { const b = P(r); __t.mzAdd(b.v0, b.v1 - b.v0, 'rv'); }
  __t.mzStore(); }"""
NOHINT = "localStorage.setItem('conexiones-biblia-pistas', JSON.stringify({ vtap: -1, dtap: -1, swipe: -1, bibtab: -1, vhold: -1, stedit: -1, stcit: -1, st: -1, mz: -1, mzswipe: -1 }));"
INIT = "try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); localStorage.setItem('conexiones-biblia-pantalla-completa', '0'); if (!localStorage.getItem('conexiones-biblia-pistas')) " + NOHINT + " } catch (e) {}"
def setup(b, w, h, theme):
    mob = w <= 640
    ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme, has_touch=mob, is_mobile=mob, device_scale_factor=2)
    ctx.add_init_script(INIT)
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
    pg.goto(BASE + 't.html', wait_until='domcontentloaded'); pg.wait_for_timeout(300)
    pg.evaluate(SEED); pg.reload(wait_until='domcontentloaded')
    pg.wait_for_timeout(2500)
    return ctx, pg, (ctx.new_cdp_session(pg) if mob else None)
def ev(pg, js): return pg.evaluate(js)
def rect(pg, sel): return ev(pg, "(() => { const e = document.querySelector('" + sel + "'); if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; })()")
def touch(cdp, pg, pts):
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': pts[0][0], 'y': pts[0][1]}]})
    for x, y in pts[1:]:
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y}]}); pg.wait_for_timeout(16)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
def swipe(cdp, pg, x0, y0, x1, y1, steps=10):
    touch(cdp, pg, [(x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps) for i in range(steps + 1)])
def hold(cdp, pg, x, y, ms=800):
    if cdp:
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]}); pg.wait_for_timeout(ms)
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    else:
        pg.mouse.move(x, y); pg.mouse.down(); pg.wait_for_timeout(ms); pg.mouse.up()
    pg.wait_for_timeout(400)
def ctr(pg, sel):
    bb = pg.locator(sel).first.bounding_box(); return bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2
def scroll(pg, dy, n=6):
    for _ in range(n): pg.mouse.wheel(0, dy / n); pg.wait_for_timeout(60)
    pg.wait_for_timeout(600)
CHAP = "document.getElementById('rdcL').textContent"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for theme in ['light', 'dark']:
        ctx, pg, cdp = setup(b, 390, 844, theme)
        for q, f in [('Génesis 1', 'genesis1'), ('Salmos 23', 'salmo23'), ('Lucas 15', 'lucas15')]:
            ev(pg, "scrollTo(0, 0)"); pg.locator('#jump').click(); pg.locator('#jump').fill(q); pg.keyboard.press('Enter'); pg.wait_for_timeout(1800)
            pg.screenshot(path=f'{OUT}/v113_subtitulos_{f}_{theme}.png')
        ctx.close()
    b.close()
