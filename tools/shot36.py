"""v34: al unir conexiones inversas ya no se pierden versículos de los rangos (Daniel 7:25 ↔ Apocalipsis 11:3)."""
from playwright.sync_api import sync_playwright
import sys; sys.path.insert(0, '.'); from fontpeek import ctx, wait, estudio
BASE = 'http://127.0.0.1:8765/index.html'
fails, errs = [], []
def check(c, m):
    print(('OK   ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
ROWS = """() => [...document.querySelectorAll('#listBody a.lv-go')].map(a => { const li = a.closest('li'); return [a.dataset.go, +((li.innerText.match(/(\\d+) votos?/) || [0, 0])[1])]; })"""
def study(pg, q):
    pg.fill('#jump', q); pg.press('#jump', 'Enter'); wait(pg); pg.wait_for_timeout(500)
    pg.evaluate("() => { const m = document.querySelector('.lv-more[aria-expanded=false]'); if (m) m.click(); }"); pg.wait_for_timeout(300)
    return dict((r, v) for r, v in pg.evaluate(ROWS))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    c = ctx(b, viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE); estudio(pg)
    r = study(pg, 'Daniel 7:25')
    check(r.get('Apocalipsis 11:3') == 3 and r.get('Apocalipsis 11:2') == 6 and r.get('Apocalipsis 12:14') == 8,
          f"Daniel 7:25 muestra Apocalipsis 11:3 (3 votos), además de 11:2 (6) y 12:14 (8): {[(k, v) for k, v in r.items() if k.startswith('Apocalipsis')][:8]}")
    r = study(pg, 'Apocalipsis 11:3')
    check(r.get('Daniel 7:25') == 3, f"Apocalipsis 11:3 muestra Daniel 7:25 (3 votos): {[(k, v) for k, v in r.items() if k.startswith('Daniel')]}")
    pg.click('#fltBtn'); pg.wait_for_timeout(200)
    opt = [o for o in pg.evaluate("[...document.getElementById('lsBook').options].map(o => [o.value, o.text])") if 'mayores' in o[1].lower()][0]
    pg.select_option('#lsBook', opt[0]); pg.wait_for_timeout(400)
    r = dict((k, v) for k, v in pg.evaluate(ROWS))
    check('Daniel 7:25' in r, f"con «Profetas mayores», Apocalipsis 11:3 muestra Daniel 7:25: {list(r)}")
    tags = pg.evaluate("[...document.querySelectorAll('#kinds .chip .n')].map(n => n.textContent)")
    check(len(tags) == 4 and pg.evaluate("!!document.querySelector('#kinds:not([hidden])')"), f'la clase de cada conexión se cargó con los datos nuevos (relación: {tags})')
    # otro rango que se perdía: Génesis 1:5 con Salmos 74:16 (de «Sal 74:16 → Gn 1:3-5» frente a «Gn 1:3 → Sal 74:16»)
    c.close(); b.close()
print('errores de página:', errs or 'ninguno'); print('FALLAS:', len(fails))
