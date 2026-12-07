from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8765/index.html'
errs = []
Q = ['Juan1:1', 'Juan 1:1-5', 'Juan 1:1-5, Hechos 5:14 y Ap. 21:10', 'jn 3:16-18, 36', 'Mt 5:3-12; 6:9-13', '1 Co 13', '1Jn 1:9 e Is 53:5',
     'Judas 24-25', 'Sal 23', 'Gn 1:1-2:3', 'Juan 1:60', 'Juan 1:50-60', 'xyz 3:16', 'Cantar de los Cantares 2:1', 'II Corintios 5:17',
     'S. Juan 3:16', 'Juan 3:16, Romanos 5:8; 1 Juan 4:9', 'Génesis 1-12', 'Juan 22', 'Ap 21:10, 22', 'Abdías', 'Rut 1:16-17 y 4:13']
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    page.goto(BASE)
    page.wait_for_selector('#listBody details.ls-grp', timeout=60000)
    print('vista:', page.evaluate("document.querySelector('input[name=vw]:checked').value"), '| hash:', repr(page.evaluate('location.hash')),
          '| orden:', page.evaluate("[...document.querySelectorAll('.toolbar .segbtns label[for^=vw]')].map(l => l.textContent)"))
    print('título:', page.inner_text('#lsTitle'), '|', page.inner_text('#lsSub'), '| panel:', page.inner_text('#pTitle') if page.query_selector('#pTitle') else '')
    print('campos de capítulo visibles:', [page.is_visible(s) for s in ('#jump', '#selBook', '#selCh')])
    for q in Q:
        page.fill('#psIn', q); page.press('#psIn', 'Enter'); page.wait_for_timeout(250)
        print(f'  {q!r:42} -> {page.inner_text("#lsTitle")!r} | msg: {page.inner_text("#psMsg")!r} | {page.inner_text("#lsSub")}')
    print('hash:', page.evaluate('location.hash'))
    page.fill('#psIn', 'Juan 1:1-5, Hechos 5:14 y Ap 21:10'); page.press('#psIn', 'Enter'); page.wait_for_timeout(600)
    print('hash:', page.evaluate('location.hash'), '| entrada:', page.input_value('#psIn'))
    page.screenshot(path='../shots13/w_pasajes.png')
    ctx.close(); b.close()
print('errores:', errs or 'ninguno')
