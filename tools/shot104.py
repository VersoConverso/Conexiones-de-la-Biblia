"""v104: la proyección sin la versión; «Ver los pasajes» en el ⋮ del estudio."""
import sys
from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8797/'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
SEED = """() => { const P = (t) => __t.parsePassages(t).blocks[0];
  const L = [['Juan 14:6', 'Tema', 'Nota uno'], ['Juan 3:16', '', 'Nota dos']];
  const it = L.map(([t, q, n]) => { const b = P(t); return [b.v0, b.v1 - b.v0, n, q]; });
  localStorage.setItem('conexiones-biblia-estudios', JSON.stringify([{ id: 'abcd1234', t: 1765000000000, ti: 'Estudio', de: '', it }])); }"""
def setup(b, w, h, theme):
    ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme)
    ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); } catch (e) {}")
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
    pg.goto(BASE + 't.html', wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    return ctx, pg
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'dark')]:
        n = f'{w} {theme}'
        ctx, pg = setup(b, w, h, theme)
        pg.evaluate(SEED); pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        pg.evaluate("__t.stOpen(__t.stGet('abcd1234'), false)"); pg.wait_for_timeout(500)
        check(f'{n} ya no hay botón arriba', pg.evaluate("!document.querySelector('#stView .std-acts') && !document.querySelector('#stView #stRead')"))
        pg.click('#stMenuBtn'); pg.wait_for_timeout(250)
        items = pg.evaluate("[...document.querySelectorAll('#stMenu button')].map((x) => x.textContent.trim())")
        check(f'{n} ⋮: Ver los pasajes primero', items[:2] == ['Ver los pasajes', 'Compartir'], items)
        pg.screenshot(path=f'{OUT}/v104_menu_{w}_{theme}.png')
        pg.click('#stRead'); pg.wait_for_timeout(900)
        check(f'{n} Ver los pasajes abre la lectura', pg.evaluate("!document.getElementById('stDlg').open || !!document.querySelector('dialog[open]')"))
        pg.screenshot(path=f'{OUT}/v104_ver_pasajes_{w}_{theme}.png')
        ctx.close()
        ctx, pg = setup(b, w, h, theme)
        pg.evaluate(SEED); pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        pg.evaluate("__t.stOpen(__t.stGet('abcd1234'), false)"); pg.wait_for_timeout(500)
        pg.click('#stMenuBtn'); pg.wait_for_timeout(200); pg.click('#stProj'); pg.wait_for_timeout(800)
        for _ in range(2):
            pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(500)
        ref = pg.evaluate("document.getElementById('pjRef') && document.getElementById('pjRef').textContent")
        check(f'{n} la cita de la proyección sin versión', ref and '·' not in ref and 'BES' not in ref and 'RV' not in ref, ref)
        pg.screenshot(path=f'{OUT}/v104_proyectar_{w}_{theme}.png')
        ctx.close()
    b.close()
print('FALLAS:', errs if errs else 'ninguna')
sys.exit(1 if errs else 0)
