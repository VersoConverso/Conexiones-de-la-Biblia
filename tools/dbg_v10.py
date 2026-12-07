from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8765/index.html'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); ctx.route('**/fonts.g*apis.com/**', lambda r: r.abort())
    page = ctx.new_page()
    page.goto(BASE + '#pasajes/genesis-1:1'); page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=60000)
    idx = page.evaluate("[...document.querySelectorAll('#listBody a.cite')].findIndex(a => a.textContent.startsWith('Juan 1:1'))")
    loc = page.locator('#listBody a.cite').nth(idx); loc.scroll_into_view_if_needed(); loc.hover(); page.wait_for_timeout(800)
    print(page.evaluate("(() => { const t = document.getElementById('vtip'); return {coin: t.querySelector('.vcoin').textContent, blk: [...t.querySelectorAll('.vblk')].map(d => [...d.querySelectorAll('p.vs')].map(p => p.textContent).join(' | ')), marks: [...t.querySelectorAll('mark.hl')].map(m => m.textContent)}; })()"))
    # votos de paralelos conocidos
    for q, pre in (('Salmos 14:1', 'Salmos 53:1'), ('Mateo 3:3', 'Marcos 1:3'), ('2 Reyes 18:13', 'Isaías 36:1')):
        page.fill('#psIn', q); page.press('#psIn', 'Enter'); page.wait_for_timeout(600)
        print(q, page.evaluate("(pre) => [...document.querySelectorAll('#listBody a.cite')].filter(a => a.textContent.startsWith(pre)).map(a => a.textContent + ' | ' + (a.querySelector('.ls-k') ? a.querySelector('.ls-k').textContent : '-'))", pre))
    ctx.close()
    ctx = b.new_context(viewport={'width': 1000, 'height': 800}); ctx.route('**/fonts.g*apis.com/**', lambda r: r.abort()); ctx.route('**/refs-clase.b64.txt', lambda r: r.abort())
    page = ctx.new_page(); page.goto(BASE + '#isaias-53'); page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=60000)
    print(page.evaluate("[document.querySelectorAll('#listBody .ls-k').length, document.getElementById('kinds').hidden, document.getElementById('lsTagNote').hidden, getComputedStyle(document.getElementById('kinds')).display, getComputedStyle(document.getElementById('lsTagNote')).display]"))
    b.close()
