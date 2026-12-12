import sys
sys.path.insert(0, '/mnt/project-files/v119/prueba')
from playwright.sync_api import sync_playwright
from lib import INIT
O, P = sys.argv[1], sys.argv[2]
exec(open('/mnt/project-files/v119/prueba/t119_2.py').read().split('def run')[0].split("O, P = sys.argv[1], sys.argv[2]")[1])
def run(b, w, h, th):
    tag = '%d_%s' % (w, th)
    c = b.new_context(viewport={'width': w, 'height': h}, color_scheme=th, has_touch=True, is_mobile=w < 900, device_scale_factor=2)
    c.add_init_script(INIT); c.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:%s/t.html' % P); pg.wait_for_timeout(1800)
    if pg.is_visible('#newsOk'): pg.click('#newsOk')
    pg.click('.tab[data-tab="mz"]'); pg.wait_for_timeout(700)
    pg.click('#mzNew' if pg.is_visible('#mzNew') else '#mzPlus'); pg.wait_for_timeout(300)
    pg.click('#mzPM [data-k="p"]'); pg.wait_for_timeout(500)
    for t in ['Juan 3:16', 'Romanos 8:28']:
        pg.fill('#mzPDIn', t); pg.keyboard.press('Enter'); pg.wait_for_timeout(500)
    pg.evaluate(SWIPE, ['#mzPDAd .mzpd-ad:nth-child(1)', -110]); pg.wait_for_timeout(400)
    print(tag, 'focus after swipe:', pg.evaluate("(()=>{const a=document.activeElement; const cs=getComputedStyle(a); return a.className+' | '+cs.outlineStyle+' '+cs.outlineColor+' '+cs.outlineWidth+' fv='+a.matches(':focus-visible')})()"))
    pg.click('#mzPDX'); pg.wait_for_timeout(500)
    # Grupo de pasajes: elegir solo llena
    pg.click('#mzPlus'); pg.wait_for_timeout(300); pg.click('#mzPM [data-k="g"]'); pg.wait_for_timeout(500)
    pg.click('#mzGDRows .bkin'); pg.wait_for_timeout(400)
    if not pg.is_visible('.pk-b[data-b="42"]'): pg.click('#pkBack'); pg.wait_for_timeout(200)
    pg.click('.pk-b[data-b="42"]'); pg.wait_for_timeout(300)
    pg.click('.pk-n[aria-label="Juan 14"]'); pg.wait_for_timeout(300)
    pg.click('.pk-n[aria-label="Juan 14:1"]'); pg.wait_for_timeout(500)
    print(tag, 'grupo fila:', pg.input_value('#mzGDRows .mzgd-c'), 'dlg open', pg.evaluate("document.getElementById('mzGDlg').open"))
    pg.goto('http://127.0.0.1:%s/t.html' % P); pg.wait_for_timeout(1800)
    if pg.is_visible('#newsOk'): pg.click('#newsOk')
    # Estudio: cambiar la cita y otra cita con el selector
    pg.evaluate("window.__t.stNew([{v:0,x:0},{v:30,x:0}])"); pg.wait_for_timeout(700)
    pg.click('.std-mb[data-k="0"]'); pg.wait_for_timeout(300)
    pg.get_by_text('Cambiar la cita', exact=True).last.click(); pg.wait_for_timeout(400)
    pg.click('.std-addc .bkin'); pg.wait_for_timeout(400)
    if not pg.is_visible('.pk-b[data-b="44"]'): pg.click('#pkBack'); pg.wait_for_timeout(200)
    pg.click('.pk-b[data-b="44"]'); pg.wait_for_timeout(300)
    pg.click('.pk-n[aria-label="Romanos 12"]'); pg.wait_for_timeout(300)
    pg.click('.pk-n[aria-label="Romanos 12:2"]'); pg.wait_for_timeout(700)
    print(tag, 'cambiar cita ->', pg.inner_text('#stEdOl')[:120].replace('\n',' / '), '| cuadro abierto:', pg.is_visible('.std-addc'))
    pg.click('.std-more'); pg.wait_for_timeout(400)
    pg.click('.std-addg .bkin'); pg.wait_for_timeout(400)
    pg.click('#pkRc'); pg.wait_for_timeout(300)
    print(tag, 'recientes:', pg.inner_text('#pkBody').replace('\n', ' / '))
    pg.click('.pk-rc[data-t="Romanos 12:2"]') if pg.is_visible('.pk-rc[data-t="Romanos 12:2"]') else None
    pg.wait_for_timeout(700)
    print(tag, 'otra cita ->', pg.inner_text('#stEdOl')[:200].replace('\n',' / '))
    print(tag, 'msg:', pg.inner_text('#stAddMsg'))
    print(tag, 'errs', errs[:3])
    pg.screenshot(path='%s/r_estudio_%s.png' % (O, tag))
    c.close()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for w, h, th in [(390, 844, 'light')]:
        run(b, w, h, th)
