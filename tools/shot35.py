"""v32: «Filtros» con filtros activos cabe en una línea, también con la letra del teléfono más grande."""
from playwright.sync_api import sync_playwright
import sys; sys.path.insert(0, '.'); from fontpeek import ctx, wait, estudio
BASE = 'http://127.0.0.1:8765/index.html'
SH = '../shots28/'
fails, errs = [], []
def check(c, m):
    print(('OK   ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
# como la opción de Android «Tamaño de letra»: la letra crece, los anchos fijos no
SCALE = """(f) => { const els = [...document.querySelectorAll('body, body *')], px = els.map(e => parseFloat(getComputedStyle(e).fontSize));
  els.forEach((e, i) => { e.style.fontSize = (px[i] * f) + 'px'; }); }"""
GEO = """() => { const b = document.getElementById('fltBtn'), n = b.querySelector('.flt-n'), r = b.getBoundingClientRect(), sz = document.getElementById('sizeBtn') ? document.getElementById('sizeBtn').getBoundingClientRect() : { top: -1e4, bottom: -1e4 + 1, left: 0, right: 0 },   /* (v84: «Aa» ya no está arriba) */
  sel = document.getElementById('lsort').getBoundingClientRect(), tb = document.getElementById('toolbar').getBoundingClientRect(), nr = n ? n.getBoundingClientRect() : null;
  return { txt: b.textContent, h: Math.round(r.height), clip: b.scrollWidth - b.clientWidth, lines: Math.round((b.querySelector('.flt-n') ? nr.height : 0)),
    badgeIn: !nr || (nr.left >= r.left && nr.right <= r.right && nr.top >= r.top && nr.bottom <= r.bottom), badgeTxt: n ? n.textContent : '',
    rowOk: (Math.abs(sel.top - r.top) < 40 ? sel.right <= r.left + 1 : true) && [r, sel].every(q => sz.bottom <= q.top + 1 || sz.top >= q.bottom - 1 || sz.right <= q.left + 1 || sz.left >= q.right - 1), inCard: sz.right <= tb.right + 1 && r.right <= tb.right + 1,
    selW: Math.round(sel.width), btnW: Math.round(r.width), sw: document.scrollingElement.scrollWidth, vw: innerWidth }; }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, f in [(390, 1.0), (390, 1.3), (360, 1.3), (412, 1.15), (320, 1.3)]:
        c = ctx(b, viewport={'width': w, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
        pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(BASE + '#genesis-1-3'); wait(pg); pg.wait_for_timeout(1500)
        pg.click('#fltBtn'); pg.wait_for_timeout(200)
        pg.locator('#kinds .chip').first.click(); pg.wait_for_timeout(200)
        pg.select_option('#lsBook', index=2); pg.wait_for_timeout(300)
        pg.evaluate(SCALE, f); pg.wait_for_timeout(200)
        g = pg.evaluate(GEO)
        tag = f'{w}px, letra ×{f}'
        check(g['badgeTxt'] == '(2)' and 'Filtros' in g['txt'] and 'activos' in g['txt'], f"{tag}: «Filtros (2)» con el número en gris y el texto para lector de pantalla ({g['txt']!r})")
        check(g['clip'] <= 0 and g['badgeIn'], f"{tag}: el texto y la burbuja quedan dentro del botón (sobra {-g['clip']} px; botón {g['btnW']} px)")
        check(g['rowOk'] and g['inCard'] and g['sw'] <= g['vw'], f"{tag}: orden, filtros y Aa en su lugar, sin salirse (orden {g['selW']} px)")
        pg.evaluate("document.getElementById('toolbar').scrollIntoView()")
        pg.screenshot(path=SH + f'v32_flt_{w}_{int(f*100)}.png', clip={'x': 0, 'y': 0, 'width': w, 'height': 420})
        # sin filtros activos: solo «Filtros»
        if w == 390 and f == 1.0:
            pg.reload(); wait(pg); pg.wait_for_timeout(1200)
            g = pg.evaluate(GEO)
            check(g['txt'] == 'Filtros' and not g['badgeTxt'], f"sin filtros activos dice solo «Filtros» ({g['txt']!r})")
            pg.goto(BASE); pg.reload(); estudio(pg)
            sub = pg.inner_text('#lsSub')
            check('versículos' in sub, f'al abrir sin enlace (v77) ya se ve un pasaje, no la indicación: «{sub}»')
        c.close()
    b.close()
print('errores de página:', errs or 'ninguno'); print('FALLAS:', len(fails))
