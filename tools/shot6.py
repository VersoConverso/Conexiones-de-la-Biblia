import sys, time
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8765/index.html'
fails = []
errs = []


def check(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    if not cond:
        fails.append(msg)


def ready(page):
    page.goto(BASE + '#isaias-53')
    page.wait_for_function("document.getElementById('plotTitle').textContent.includes('conexiones entre')", timeout=60000)
    page.wait_for_selector('#pTop li a.cite', timeout=15000)


def tip(page):
    return page.evaluate("(()=>{const t=document.getElementById('vtip');return {hidden:t.hidden,text:t.innerText.replace(/\\n/g,' | ')}})()")


with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])

    # A) escritorio: precarga sin tocar nada
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append(str(e)[:200]))
    reqs = []
    page.on('request', lambda r: reqs.append(r.url) if 'rv1909' in r.url else None)
    ready(page); page.wait_for_timeout(2500)
    check(len(reqs) == 1, f'escritorio: rv1909.txt se precarga una vez ({len(reqs)})')
    ctx.close()

    # B) movil: no se baja hasta ver la lista
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True); page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append(str(e)[:200]))
    reqs = []
    page.on('request', lambda r: reqs.append(r.url) if 'rv1909' in r.url else None)
    ready(page); page.wait_for_timeout(2500)
    check(len(reqs) == 0, f'movil: sin precarga mientras la lista no se ve ({len(reqs)})')
    page.locator('#pTop').scroll_into_view_if_needed(); page.wait_for_timeout(1800)
    check(len(reqs) == 1, f'movil: al acercarse a la lista se precarga ({len(reqs)})')
    ctx.close()

    # C) estado de carga: respuesta lenta
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append(str(e)[:200]))
    def slow(route):
        time.sleep(1.6); route.continue_()
    page.route('**/data/rv1909.txt', slow)
    ready(page)
    page.locator('#pTop li a.cite').nth(0).hover()
    page.wait_for_selector('#vtip:not([hidden])', timeout=5000)
    t = tip(page)
    check('Cargando' in t['text'], 'carga lenta: muestra «Cargando el texto…» -> ' + t['text'][:60])
    page.wait_for_function("document.querySelector('#vtip .vs')", timeout=15000)
    t = tip(page)
    check(not t['hidden'] and 'Ciertamente llevó' in t['text'], 'carga lenta: se completa con el versículo -> ' + t['text'][:80])
    ctx.close()

    # D) error y reintento
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append(str(e)[:200]))
    page.route('**/data/rv1909.txt', lambda r: r.fulfill(status=500, body='boom'))
    ready(page); page.wait_for_timeout(2000)
    page.locator('#pTop li a.cite').nth(0).hover()
    page.wait_for_function("document.getElementById('vtip').innerText.includes('No se pudo')", timeout=8000)
    t = tip(page)
    check('RVR1960' in t['text'], 'error: mensaje y enlace a RVR1960 -> ' + t['text'][:120])
    page.unroute('**/data/rv1909.txt')
    page.mouse.move(300, 600); page.wait_for_timeout(400)
    page.locator('#pTop li a.cite').nth(2).hover()
    page.wait_for_function("document.querySelector('#vtip .vs')", timeout=15000)
    check('Todos nosotros' in tip(page)['text'] or 'descarriamos' in tip(page)['text'], 'reintento: la siguiente interaccion carga el texto -> ' + tip(page)['text'][:70])
    ctx.close()

    # E) texto incompleto (archivo truncado) -> error limpio, sin versiculos falsos
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append(str(e)[:200]))
    page.route('**/data/rv1909.txt', lambda r: r.fulfill(status=200, body='una\nsola\nlinea'))
    ready(page); page.wait_for_timeout(2000)
    page.locator('#pTop li a.cite').nth(0).hover()
    page.wait_for_function("document.getElementById('vtip').innerText.includes('No se pudo')", timeout=8000)
    check(True, 'archivo truncado: se trata como error, no se muestran versiculos equivocados')
    ctx.close()
    b.close()

print('\nerrores de pagina:', sorted(set(errs)) or 'ninguno')
print('FALLOS:', fails or 'ninguno')
sys.exit(1 if fails else 0)
