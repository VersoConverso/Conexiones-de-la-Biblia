from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8765/index.html'
ST = """() => { const t = document.getElementById('vtip'), r = t.getBoundingClientRect();
  return {shown: !t.hidden, me: (t.querySelector('.vblk.me .vt') || {}).textContent, rect: [r.left, r.top, r.right, r.bottom].map(Math.round)}; }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1366, 'height': 800}, has_touch=True)
    page = ctx.new_page(); page.on('pageerror', lambda e: print('PAGEERROR', e))
    page.on('console', lambda m: print('console', m.text) if 'dbg' in m.text else None)
    page.goto(BASE + '#isaias-53/lista')
    page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=60000)
    page.evaluate("""() => { for (const ev of ['pointerover', 'pointerout', 'mouseover']) document.addEventListener(ev, (e) => { const a = e.target.closest && e.target.closest('a.cite'); if (a) console.log('dbg', ev, e.pointerType, a.dataset.t); }, true); }""")
    chip = page.locator('#listBody a.ls-ref').nth(4); chip.scroll_into_view_if_needed(); page.wait_for_timeout(450)
    chip.tap(); page.wait_for_timeout(400)
    print('tras toque:', page.evaluate(ST))
    page.mouse.move(5, 5); page.wait_for_timeout(200)
    c2 = page.locator('#listBody a.ls-ref').nth(7); lab2 = c2.get_attribute('data-t')
    bb = c2.bounding_box(); print('c2', lab2, [round(bb['x']), round(bb['y']), round(bb['x'] + bb['width']), round(bb['y'] + bb['height'])])
    c2.hover(); page.wait_for_timeout(400)
    print('tras hover:', page.evaluate(ST))
    print('elemento bajo el centro de c2:', page.evaluate("([x, y]) => { const e = document.elementFromPoint(x, y); return e.className + ' / ' + (e.closest('a') ? e.closest('a').dataset.t : ''); }", [bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2]))
    b.close()
