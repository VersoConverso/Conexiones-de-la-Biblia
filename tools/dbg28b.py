from playwright.sync_api import sync_playwright
def wait_list(page):
    page.wait_for_selector('#listBody .ls-grp', timeout=60000)
    page.wait_for_function("!document.getElementById('lsCopy').disabled && !document.querySelector('#listBody .lv-txt.wait')", timeout=60000)
    page.wait_for_timeout(150)
for manual in (False, True):
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':1440,'height':900}); ctx.route('**/fonts.g*apis.com/**', lambda r: r.abort())
    page=ctx.new_page()
    page.goto('http://127.0.0.1:8765/index.html#isaias-53'); wait_list(page)
    if manual: page.evaluate("history.scrollRestoration = 'manual'")
    page.evaluate("""(() => { window.__log = []; const o = window.scrollTo.bind(window); window.scrollTo = (x, y) => { window.__log.push(['scrollTo', y, performance.now()|0]); return o(x, y); }; addEventListener('scroll', () => __log.push(['scroll', scrollY, performance.now()|0])); addEventListener('hashchange', () => __log.push(['hashchange', scrollY, performance.now()|0])); addEventListener('popstate', () => __log.push(['popstate', scrollY, performance.now()|0])); })()""")
    page.locator('#listBody a.ls-go').nth(3).click(); wait_list(page)
    page.evaluate('window.scrollTo(0, 400)'); page.wait_for_timeout(100)
    page.locator('#listBody a.lv-go').first.click(); wait_list(page)
    page.evaluate("window.__log.push(['---'])")
    page.go_back(); page.wait_for_timeout(600)
    log = page.evaluate("window.__log")
    i = log.index(['---'])
    print('manual' if manual else 'auto', page.evaluate("[document.getElementById('lsTitle').textContent, scrollY]"), log[i:])
    b.close()
