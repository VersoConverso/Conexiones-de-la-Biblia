from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':412,'height':915})
    pg.route(lambda u: 'fonts.g' in u, lambda r: r.abort())
    for h in ['juan-3','isaias-53:4-6']:
        pg.goto('http://127.0.0.1:8765/index.html#'+h); pg.wait_for_timeout(2200)
        print(h, '|', pg.evaluate("document.querySelector('#lsSub').innerText"))
    b.close()
