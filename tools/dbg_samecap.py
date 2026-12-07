from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8765/index.html'
errs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    # 1) el archivo de conexiones internas no llega: la lista sigue con las demás y lo avisa
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.route('**/data/refs-cap.b64.txt', lambda r: r.fulfill(status=500, body='x'))
    page.goto(BASE + '#isaias-53/lista')
    page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=60000)
    n = page.evaluate("document.querySelectorAll('#listBody a.ls-ref').length")
    print('sin archivo interno: chips =', n, '| sub:', page.inner_text('#lsSub'), '| aviso:', page.inner_text('#lsMsg'))
    ok1 = n == 253 and 'No se pudieron cargar las conexiones dentro de un mismo capítulo' in page.inner_text('#lsMsg')
    ctx.close()
    # 2) una conexión interna aparece bajo sus dos versículos y la ventana compara dos versículos del mismo capítulo
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto(BASE + '#isaias-53/lista')
    page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=60000)
    pairs = page.evaluate("""() => [...document.querySelectorAll('#listBody details.ls-grp')].flatMap(d => {
        const g = +d.querySelector('.ls-vt').dataset.v;
        return [...d.querySelectorAll('a.ls-ref')].filter(a => a.dataset.t.startsWith('Isaías 53:')).map(a => [g, +a.dataset.v, a.dataset.t]); })""")
    have = {(g, v) for g, v, _ in pairs}
    recip = all((v, g) in have for g, v, _ in pairs if True)
    print('chips internos en Isaías 53:', len(pairs), '| todos con su recíproco:', recip, '| ejemplo:', pairs[:3])
    a = page.locator('#listBody a.ls-ref[data-t^="Isaías 53:"]').first
    a.scroll_into_view_if_needed(); a.hover(); page.wait_for_selector('#vtip:not([hidden]) .vs'); page.wait_for_timeout(150)
    card = page.evaluate("[...document.querySelectorAll('#vtip .vblk .vt')].map(e => e.textContent)")
    print('ventana:', card)
    page.screenshot(path='../shots13/w_interna.png')
    ok2 = len(pairs) > 0 and recip and len(card) == 2 and all(t.startswith('Isaías 53:') for t in card)
    ctx.close(); b.close()
print('RESULTADO:', 'OK' if ok1 and ok2 else 'FALLA', '| errores:', errs or 'ninguno')
