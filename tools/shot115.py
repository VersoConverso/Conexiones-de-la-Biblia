"""v115: subtítulos (tamaño, cursiva, serif) y cuadro «Versión nueva» (máx. 5 puntos)."""
import sys
from playwright.sync_api import sync_playwright
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
P = sys.argv[2] if len(sys.argv) > 2 else '8813'
BASE = f'http://127.0.0.1:{P}/'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
INIT = ("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-pantalla-completa', '0');"
        " localStorage.setItem('conexiones-biblia-pistas', JSON.stringify({ vtap: -1, dtap: -1, swipe: -1, bibtab: -1, vhold: -1, stedit: -1, stcit: -1, st: -1, mz: -1, mzswipe: -1 })); } catch (_) {}")
INIT_NEWS = "try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); } catch (_) {}"
def ctx_for(b, w, h, theme, init):
    mob = w <= 640
    ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme, has_touch=mob, is_mobile=mob, device_scale_factor=2)
    ctx.add_init_script(init)
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    return ctx
def open_page(b, w, h, theme, init):
    ctx = ctx_for(b, w, h, theme, init)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
    pg.goto(BASE + 'index.html', wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    return ctx, pg
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (390, 844, 'dark'), (320, 568, 'light'), (320, 568, 'dark'), (1280, 800, 'light'), (1280, 800, 'dark')]:
        S = f'{w}_{theme}'
        # --- subtítulos en Lectura (Génesis 1)
        ctx, pg = open_page(b, w, h, theme, INIT)
        pg.evaluate("scrollTo(0, 0)"); pg.locator('#jump').click(); pg.locator('#jump').fill('Génesis 1'); pg.keyboard.press('Enter'); pg.wait_for_timeout(1800)
        st = pg.evaluate("""() => { const e = document.querySelector('.rd-sub'); if (!e) return null; const c = getComputedStyle(e);
            const body = getComputedStyle(e.parentElement);
            return { n: document.querySelectorAll('.rd-sub').length, style: c.fontStyle, weight: c.fontWeight, family: c.fontFamily.slice(0, 40),
                     size: parseFloat(c.fontSize), bodySize: parseFloat(body.fontSize), text: e.textContent }; }""")
        check(f'subtítulos presentes {S}', bool(st and st['n'] > 0), st and st['n'])
        if st:
            check(f'subtítulo cursiva {S}', st['style'] == 'italic', st['style'])
            check(f'subtítulo serif {S}', 'Literata' in st['family'], st['family'])
            check(f'subtítulo más grande que el texto {S}', st['size'] >= st['bodySize'] * 0.98, f"{st['size']} vs {st['bodySize']}")
            print('   texto:', st['text'], '| peso', st['weight'], '| tamaño', st['size'])
            ev_el = pg.locator('.rd-sub').first; ev_el.scroll_into_view_if_needed(); pg.wait_for_timeout(400)
            pg.screenshot(path=f'{OUT}/v115_subtitulo_{S}.png')
        ctx.close()
        # --- cuadro «Versión nueva» (contexto sin versión vista)
        ctx, pg = open_page(b, w, h, theme, INIT_NEWS)
        pg.wait_for_timeout(600)
        info = pg.evaluate("""() => { const n = document.getElementById('news'); const lis = [...document.querySelectorAll('#newsTips li')];
            return { shown: n && !n.hidden, count: lis.length, date: document.getElementById('newsDate').textContent, items: lis.map(l => l.textContent.slice(0, 60)) }; }""")
        check(f'cuadro visible {S}', bool(info['shown']))
        check(f'máximo 5 puntos {S}', 1 <= info['count'] <= 5, info['count'])
        check(f'encabezado versión 115 {S}', 'Versión 115' in info['date'], info['date'])
        if w == 390 and theme == 'light': print('   ', info['items'])
        if info['shown']:
            pg.locator('#news').screenshot(path=f'{OUT}/v115_novedades_{S}.png')
        ctx.close()
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
