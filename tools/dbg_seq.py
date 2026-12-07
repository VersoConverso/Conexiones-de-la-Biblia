from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8765/index.html'
def state(page, tag):
    print(tag, '| hidden:', page.evaluate("document.getElementById('vtip').hidden"),
          '| title:', page.evaluate("(document.querySelector('#vtip .vt')||{}).textContent"),
          '| #vs:', page.evaluate("document.querySelectorAll('#vtip .vs').length"),
          '| rect:', page.evaluate("(()=>{const r=document.getElementById('vtip').getBoundingClientRect();return [Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)]})()"))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    page = b.new_context(viewport={'width': 1440, 'height': 900}).new_page()
    page.on('pageerror', lambda e: print('PAGEERROR:', str(e)[:400]))
    page.goto(BASE)
    page.wait_for_function("document.getElementById('plotTitle').textContent.includes('conexiones entre')", timeout=60000)
    page.wait_for_selector('#pTop li a.cite', timeout=15000)
    cites = page.locator('#pTop li a.cite')
    for i in range(6):
        r = page.evaluate("(i)=>{const r=document.querySelectorAll('#pTop li a.cite')[i].getBoundingClientRect();return [Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)]}", i)
        print('cita', i, cites.nth(i).inner_text(), r)
    cites.nth(0).hover(); page.wait_for_timeout(300); state(page, 'tras cita0')
    cites.nth(1).hover(); page.wait_for_timeout(300); state(page, 'tras cita1')
    page.screenshot(path='../shots4/dbg_after1.png')
    cites.nth(4).hover(); page.wait_for_timeout(300); state(page, 'tras cita4')
    page.wait_for_timeout(1500); state(page, 'tras cita4 +1.5s')
    page.screenshot(path='../shots4/dbg_after4.png')
    b.close()
