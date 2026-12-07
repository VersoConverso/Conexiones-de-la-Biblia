import os, sys
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8765/index.html'
OUT = '../shots4'
os.makedirs(OUT, exist_ok=True)
logs = []


def ready(page, hash_=''):
    page.goto(BASE + hash_)
    page.wait_for_function("document.getElementById('plotTitle').textContent.includes('conexiones entre')", timeout=60000)
    page.wait_for_selector('#pTop li a.cite', timeout=15000)


def tip_text(page):
    page.wait_for_selector('#vtip:not([hidden]) .vs', timeout=15000)
    return page.inner_text('#vtip').replace('\n', ' | ')


with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])

    # ---------- escritorio claro ----------
    ctx = b.new_context(viewport={'width': 1440, 'height': 900})
    page = ctx.new_page()
    page.on('pageerror', lambda e: logs.append(('pageerror', str(e)[:300])))
    page.on('console', lambda m: logs.append((m.type, m.text[:200])) if m.type in ('error',) else None)
    ready(page)
    cites = page.locator('#pTop li a.cite')
    print('citas en el panel:', cites.count(), '|', [cites.nth(i).inner_text() for i in range(min(6, cites.count()))])
    cites.nth(0).hover()
    print('TIP 1:', tip_text(page)[:260])
    page.screenshot(path=f'{OUT}/d_light_tip1.png')
    cites.nth(1).hover()
    page.wait_for_timeout(250)
    print('TIP 2:', tip_text(page)[:260])
    # una cita con rango
    n = cites.count()
    rng = None
    for i in range(n):
        t = cites.nth(i).inner_text()
        if '-' in t:
            rng = i; break
    if rng is not None:
        cites.nth(rng).hover(); page.wait_for_timeout(250)
        print('TIP rango (%s):' % cites.nth(rng).inner_text(), tip_text(page)[:420])
        page.screenshot(path=f'{OUT}/d_light_range.png')
    # teclado
    page.mouse.move(5, 5); page.wait_for_timeout(400)
    cites.nth(0).focus(); page.wait_for_timeout(200)
    print('foco -> visible:', page.evaluate("!document.getElementById('vtip').hidden"))
    page.keyboard.press('Escape'); page.wait_for_timeout(100)
    print('Escape -> visible:', page.evaluate("!document.getElementById('vtip').hidden"))
    # versiculos con numeracion distinta
    for h in ['#jonas-1', '#oseas-12', '#numeros-13', '#job-39', '#2-corintios-13', '#1-samuel-24']:
        page.goto(BASE + h); page.wait_for_selector('#pTop li a.cite', timeout=15000); page.wait_for_timeout(600)
        c = page.locator('#pTop li a.cite'); k = c.count()
        print('==', h, page.inner_text('#pTitle'), '| citas:', k)
        for i in range(k):
            lab = c.nth(i).inner_text()
            if lab.split(' ')[0] in ('Jonás', 'Oseas', 'Números', 'Job', '2', '1') and (page.inner_text('#pTitle').split(' ')[0] == lab.split(' ')[0] or True):
                pass
        # imprime texto de las citas del capitulo abierto (primeras 4 del lado propio)
        for i in range(0, min(k, 8)):
            lab = c.nth(i).inner_text()
            c.nth(i).hover(); page.wait_for_timeout(200)
            try:
                txt = tip_text(page)
            except Exception as e:
                txt = 'SIN TIP'
            print('   %-22s %s' % (lab, txt[:150]))
    ctx.close()

    # ---------- escritorio oscuro ----------
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, color_scheme='dark')
    page = ctx.new_page()
    page.on('pageerror', lambda e: logs.append(('pageerror', str(e)[:300])))
    ready(page)
    page.locator('#pTop li a.cite').nth(2).hover()
    print('DARK TIP:', tip_text(page)[:200])
    page.screenshot(path=f'{OUT}/d_dark_tip.png')
    ctx.close()

    # ---------- movil ----------
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
    page = ctx.new_page()
    page.on('pageerror', lambda e: logs.append(('pageerror', str(e)[:300])))
    ready(page)
    print('hint movil:', page.inner_text('#pHint'))
    c = page.locator('#pTop li a.cite').nth(0)
    c.scroll_into_view_if_needed()
    page.wait_for_timeout(500)
    c.tap()
    print('MOVIL tap 1:', tip_text(page)[:160])
    page.screenshot(path=f'{OUT}/m_tip.png')
    c.tap(); page.wait_for_timeout(200)
    print('tap 2 -> visible:', page.evaluate("!document.getElementById('vtip').hidden"))
    c.tap(); page.wait_for_timeout(300)
    page.touchscreen.tap(20, 20); page.wait_for_timeout(200)
    print('tap fuera -> visible:', page.evaluate("!document.getElementById('vtip').hidden"))
    print('scrollW/clientW', page.evaluate('[document.documentElement.scrollWidth, document.documentElement.clientWidth]'))
    ctx.close()
    b.close()

for l in sorted(set(logs)):
    print(l)
