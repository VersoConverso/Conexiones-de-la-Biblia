import sys
from playwright.sync_api import sync_playwright
from lib import INIT
O, P = sys.argv[1], sys.argv[2]
ok = [0]; bad = []
def chk(name, c):
    if c: ok[0] += 1
    else: bad.append(name); print('FAIL', name)
def run(b, w, h, th):
    tag = '%d_%s' % (w, th)
    c = b.new_context(viewport={'width': w, 'height': h}, color_scheme=th, has_touch=True, is_mobile=w < 900, device_scale_factor=2)
    c.add_init_script(INIT); c.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:%s/t.html' % P); pg.wait_for_timeout(1800)
    if pg.is_visible('#newsOk'): pg.click('#newsOk')
    pg.click('.tab[data-tab="mz"]'); pg.wait_for_timeout(600)
    pg.click('#mzNew' if pg.is_visible('#mzNew') else '#mzPlus'); pg.wait_for_timeout(300)
    pg.click('#mzPM [data-k="p"]'); pg.wait_for_timeout(500)
    pg.fill('#mzPDIn', 'Juan 3:16'); pg.keyboard.press('Enter'); pg.wait_for_timeout(500)
    pg.click('#mzPDX'); pg.wait_for_timeout(500)
    pg.evaluate("window.__t.mzOpen(window.__t.mzLoad()[0])"); pg.wait_for_timeout(900)
    pg.click('#mzCfg'); pg.wait_for_timeout(500)
    chk(tag + ' sin texto propio: sin botón', not pg.is_visible('#mzEdBtn'))
    pg.select_option('#mzVerSel', '*propio'); pg.wait_for_timeout(500)
    pg.fill('#mzEdTx', 'Porque de tal manera amó Dios al mundo.')
    pg.click('#mzEdOk') if pg.is_visible('#mzEdOk') else pg.keyboard.press('Enter')
    pg.wait_for_timeout(300)
    if pg.evaluate("document.getElementById('mzEd').hidden") is False:
        pg.evaluate("document.querySelector('#mzEd button.pri, #mzEd .btn.pri').click()"); pg.wait_for_timeout(500)
    chk(tag + ' texto propio guardado', pg.evaluate("window.__t.mzLoad()[0].c") == 'Porque de tal manera amó Dios al mundo.')
    pg.click('#mzCfg') if not pg.is_visible('#mzEdBtn') and pg.is_visible('#mzCfg') else None
    pg.wait_for_timeout(300)
    chk(tag + ' aparece «Editar el texto»', pg.is_visible('#mzEdBtn'))
    pg.locator('#mzEdBtn').scroll_into_view_if_needed()
    pg.screenshot(path='%s/v119_editar_texto_boton_%s.png' % (O, tag))
    pg.click('#mzEdBtn'); pg.wait_for_timeout(400)
    chk(tag + ' editor abierto con su texto', pg.input_value('#mzEdTx') == 'Porque de tal manera amó Dios al mundo.')
    pg.fill('#mzEdTx', 'Porque de tal manera amó Dios al mundo, que dio a su Hijo.')
    pg.evaluate("document.querySelector('#mzEd button.pri, #mzEd .btn.pri').click()"); pg.wait_for_timeout(500)
    chk(tag + ' cambio guardado', pg.evaluate("window.__t.mzLoad()[0].c").endswith('a su Hijo.'))
    pg.select_option('#mzVerSel', 'rv') if pg.evaluate("!!document.querySelector('#mzVerSel option[value=rv]')") else None
    pg.wait_for_timeout(600)
    chk(tag + ' otra versión: sin botón', not pg.is_visible('#mzEdBtn'))
    chk(tag + ' sin errores JS %r' % errs[:2], not errs)
    c.close()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for w, h, th in [(390, 844, 'light'), (320, 640, 'dark'), (1280, 900, 'dark')]:
        run(b, w, h, th)
    b.close()
print('PASS', ok[0], 'FAIL', len(bad))
