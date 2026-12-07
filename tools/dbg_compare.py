from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8765/index.html'
OUT = '../shots12'
CARD = """() => { const t = document.getElementById('vtip'), r = t.getBoundingClientRect();
  return {blocks: [...t.querySelectorAll('.vblk')].map(b => b.className + ' | ' + b.querySelector('.vt').textContent + ' | ' + ((b.querySelector('.vs') || b.querySelector('.vmsg') || {}).textContent || '').slice(0, 60)),
          h: Math.round(r.height), top: Math.round(r.top), bottom: Math.round(r.bottom), scroll: t.scrollHeight > t.clientHeight + 1}; }"""
errs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900})
    page = ctx.new_page(); page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto(BASE + '#isaias-53/lista')
    page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=60000)
    for lab in ('Lucas 18:31', 'Juan 12:38', 'Hechos 8:32'):
        a = page.locator(f'#listBody a.ls-ref[data-t="{lab}"]').first
        a.scroll_into_view_if_needed(); page.mouse.move(5, 5); page.wait_for_timeout(300)
        a.hover(); page.wait_for_selector('#vtip:not([hidden]) .vs'); page.wait_for_timeout(150)
        print('lista', lab, page.evaluate(CARD))
    page.screenshot(path=f'{OUT}/w_lista.png')
    page.mouse.move(5, 5); page.wait_for_timeout(300)
    for i in (1, 0):   # panel: lado conectado y lado del capítulo
        a = page.locator('#pTop li').nth(0).locator('a.cite').nth(i)
        a.scroll_into_view_if_needed(); page.mouse.move(5, 5); page.wait_for_timeout(300)
        a.hover(); page.wait_for_selector('#vtip:not([hidden]) .vs'); page.wait_for_timeout(150)
        print('panel', a.get_attribute('data-t'), page.evaluate(CARD))
    page.screenshot(path=f'{OUT}/w_panel.png')
    ctx.close()
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
    page = ctx.new_page(); page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto(BASE + '#isaias-53/lista')
    page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=60000)
    for lab, shot in (('Isaías 51:9', 'm_lista1.png'), ('Lucas 24:26', 'm_lista2.png')):
        a = page.locator(f'#listBody a.ls-ref[data-t="{lab}"]').first
        a.scroll_into_view_if_needed(); page.wait_for_timeout(400)
        a.tap(); page.wait_for_selector('#vtip:not([hidden]) .vs'); page.wait_for_timeout(200)
        print('móvil', lab, page.evaluate(CARD))
        page.screenshot(path=f'{OUT}/{shot}')
        a.tap(); page.wait_for_timeout(300)
    ctx.close(); b.close()
print('errores:', errs or 'ninguno')
