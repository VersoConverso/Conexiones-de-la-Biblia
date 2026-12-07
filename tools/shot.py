import json
import os
from playwright.sync_api import sync_playwright

URL = 'http://127.0.0.1:8765/index.html'
OUT = '../shots'
os.makedirs(OUT, exist_ok=True)
logs = []


def new_page(b, name, w, h, scheme='light', dsf=1):
    ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=scheme, device_scale_factor=dsf)
    page = ctx.new_page()
    page.on('console', lambda m: logs.append((name, m.type, m.text[:300])))
    page.on('pageerror', lambda e: logs.append((name, 'pageerror', str(e)[:300])))
    page.on('requestfailed', lambda r: logs.append((name, 'requestfailed', r.url[:120])))
    return ctx, page


def load(page):
    page.goto(URL)
    page.wait_for_function("document.getElementById('plotTitle').textContent.includes('conexiones entre')", timeout=60000)
    page.wait_for_timeout(1500)


def dom(page):
    return page.evaluate("""() => ({
      title: document.getElementById('plotTitle').textContent,
      sub: document.getElementById('plotSub').textContent,
      pTitle: document.getElementById('pTitle').textContent,
      pKick: document.getElementById('pKick').textContent,
      stats: document.getElementById('pStats').innerText,
      topRefs: document.querySelectorAll('#pTop li').length,
      firstRef: (document.querySelector('#pTop li') || {}).innerText,
      books: document.querySelectorAll('#pBooks .bk').length,
      legend: document.getElementById('legend').innerText.replace(/\\n/g, ' | '),
      hash: location.hash,
      sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth
    })""")


with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])

    # 1) escritorio claro
    ctx, page = new_page(b, 'desk-light', 1440, 900)
    load(page)
    page.screenshot(path=f'{OUT}/01_desktop_light.png')
    print('DESKTOP LIGHT', json.dumps(dom(page), ensure_ascii=False, indent=1))
    plot = page.locator('#plot')
    box = plot.bounding_box()
    page.mouse.move(box['x'] + box['width'] * 0.70, box['y'] + box['height'] * 0.35)
    page.wait_for_timeout(400)
    page.screenshot(path=f'{OUT}/02_hover.png')
    page.mouse.click(box['x'] + box['width'] * 0.70, box['y'] + box['height'] * 0.35)
    page.wait_for_timeout(400)
    print('AFTER CLICK', json.dumps(dom(page), ensure_ascii=False, indent=1))

    # buscador
    page.fill('#jump', 'Dn 7')
    page.press('#jump', 'Enter')
    page.wait_for_timeout(300)
    print('JUMP Dn 7 ->', dom(page)['pTitle'], dom(page)['hash'])
    page.fill('#jump', '1 co 13')
    page.press('#jump', 'Enter')
    page.wait_for_timeout(300)
    print('JUMP 1 co 13 ->', dom(page)['pTitle'], dom(page)['hash'])
    page.fill('#jump', 'xyz')
    page.press('#jump', 'Enter')
    print('JUMP xyz msg ->', page.inner_text('#jumpMsg'))
    page.fill('#jump', 'apocalipsis 13')
    page.press('#jump', 'Enter')
    page.wait_for_timeout(300)
    print('JUMP apocalipsis 13 ->', dom(page)['pTitle'])
    page.screenshot(path=f'{OUT}/03_apoc13.png')

    # teclado
    plot.focus()
    page.keyboard.press('ArrowLeft')
    page.keyboard.press('Shift+ArrowLeft')
    page.wait_for_timeout(200)
    print('KEYS ->', dom(page)['pTitle'])

    # tiempo de render con el umbral mas bajo
    ms = page.evaluate("""() => new Promise(res => { const t0 = performance.now(); const s = document.getElementById('votes'); s.value = '0'; s.dispatchEvent(new Event('input', {bubbles: true})); setTimeout(() => requestAnimationFrame(() => requestAnimationFrame(() => res(performance.now() - t0))), 40); })""")
    print('RENDER >=1 voto (ms aprox):', round(ms))
    page.wait_for_timeout(300)
    print('VOTES 1', dom(page)['title'])
    page.screenshot(path=f'{OUT}/04_votes1.png')
    page.evaluate("""() => { const s = document.getElementById('votes'); s.value = '5'; s.dispatchEvent(new Event('input', {bubbles: true})); }""")
    page.wait_for_timeout(500)
    print('VOTES 10', dom(page)['title'])
    page.evaluate("""() => { const s = document.getElementById('votes'); s.value = '2'; s.dispatchEvent(new Event('input', {bubbles: true})); }""")
    page.wait_for_timeout(400)

    # modo fuerza
    page.click('label[for="cm-fuerza"]')
    page.wait_for_timeout(500)
    page.screenshot(path=f'{OUT}/05_fuerza.png')
    page.click('label[for="cm-tipo"]')
    page.wait_for_timeout(300)

    # ocultar un tipo
    page.click('#legend .chip:nth-child(1)')
    page.wait_for_timeout(400)
    print('SIN AT<->NT', dom(page)['title'], '|', dom(page)['legend'])
    page.click('#legend .chip:nth-child(1)')
    page.wait_for_timeout(300)

    # tabla
    page.click('label[for="vw-tabla"]')
    page.wait_for_timeout(500)
    page.screenshot(path=f'{OUT}/06_tabla.png')
    print('TABLE rows:', page.evaluate("document.querySelectorAll('#tbl tbody tr').length"))
    page.click('label[for="vw-diag"]')
    page.wait_for_timeout(600)
    page.screenshot(path=f'{OUT}/07_back_to_diagram.png')
    print('BACK', dom(page)['title'])
    ctx.close()

    # 2) escritorio oscuro
    ctx, page = new_page(b, 'desk-dark', 1440, 900, scheme='dark')
    load(page)
    page.screenshot(path=f'{OUT}/08_desktop_dark.png')
    box = page.locator('#plot').bounding_box()
    page.mouse.move(box['x'] + box['width'] * 0.30, box['y'] + box['height'] * 0.35)
    page.wait_for_timeout(400)
    page.screenshot(path=f'{OUT}/09_dark_hover.png')
    ctx.close()

    # 3) movil
    ctx, page = new_page(b, 'mobile', 390, 844, dsf=2)
    load(page)
    page.screenshot(path=f'{OUT}/10_mobile_top.png')
    page.screenshot(path=f'{OUT}/11_mobile_full.png', full_page=True)
    d = dom(page)
    print('MOBILE scrollWidth/clientWidth', d['sw'], d['cw'])
    ctx.close()

    # 4) panel angosto (como el visor de artefactos)
    ctx, page = new_page(b, 'narrow', 700, 900)
    load(page)
    page.screenshot(path=f'{OUT}/12_narrow.png')
    d = dom(page)
    print('NARROW scrollWidth/clientWidth', d['sw'], d['cw'])
    ctx.close()
    b.close()

print('--- LOGS ---')
seen = set()
for l in logs:
    if l not in seen:
        seen.add(l)
        print(l)
