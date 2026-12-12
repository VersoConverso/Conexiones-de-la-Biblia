import sys
from playwright.sync_api import sync_playwright
from lib import INIT
O, P = sys.argv[1], sys.argv[2]
ok = [0]; bad = []
def chk(name, c):
    if c: ok[0] += 1
    else: bad.append(name); print('FAIL', name)
SWIPE = """([sel, dx]) => { const r = document.querySelector(sel); const b = r.getBoundingClientRect(); const x0 = b.right - 30, y = b.top + 14;
  const T = (x) => new Touch({ identifier: 1, target: r, clientX: x, clientY: y });
  const fire = (type, x) => r.dispatchEvent(new TouchEvent(type, { bubbles: true, cancelable: true, touches: type === 'touchend' ? [] : [T(x)], changedTouches: [T(x)] }));
  fire('touchstart', x0); for (let i = 1; i <= 8; i++) fire('touchmove', x0 + dx * i / 8); fire('touchend', x0 + dx); }"""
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
    for t in ['Juan 3:16', 'Romanos 8:28', 'Salmos 23:1']:
        pg.fill('#mzPDIn', t); pg.keyboard.press('Enter'); pg.wait_for_timeout(500)
    n = lambda: pg.locator('#mzPDAd .mzpd-ad').count()
    chk(tag + ' 3 agregados', n() == 3)
    # deslizar un poco: sale el rojo
    pg.evaluate(SWIPE, ['#mzPDAd .mzpd-ad:nth-child(1)', -110]); pg.wait_for_timeout(400)
    chk(tag + ' fila abierta', pg.evaluate("document.querySelector('#mzPDAd .mzpd-ad').classList.contains('sw-open')"))
    pg.screenshot(path='%s/v119_agregados_deslizar_%s.png' % (O, tag))
    pg.click('#mzPDAd .mzpd-ad:nth-child(1) .mzl-del'); pg.wait_for_timeout(200)
    chk(tag + ' rojo pregunta ¿Quitar?', pg.inner_text('#mzPDAd .mzpd-ad:nth-child(1) .mzl-del').strip() == '¿Quitar?')
    pg.screenshot(path='%s/v119_agregados_rojo_quitar_%s.png' % (O, tag))
    chk(tag + ' aún 3 tras primer toque', n() == 3)
    pg.click('#mzPDAd .mzpd-ad:nth-child(1) .mzl-del'); pg.wait_for_timeout(300)
    chk(tag + ' quitado con segundo toque', n() == 2)
    chk(tag + ' Deshacer visible', pg.is_visible('#mzPDMsg .linkbtn'))
    pg.click('#mzPDMsg .linkbtn'); pg.wait_for_timeout(300)
    chk(tag + ' Deshacer lo vuelve a poner', n() == 3)
    # deslizar hasta el fondo: se quita ya
    pg.evaluate(SWIPE, ['#mzPDAd .mzpd-ad:nth-child(2)', -(w * 0.9)]); pg.wait_for_timeout(600)
    chk(tag + ' hasta el fondo quita ya', n() == 2)
    chk(tag + ' Deshacer tras deslizar', 'Deshacer' in pg.inner_text('#mzPDMsg'))
    pg.click('#mzPDMsg .linkbtn'); pg.wait_for_timeout(300)
    # el cesto de la fila: pregunta, y tocar fuera lo regresa
    pg.click('#mzPDAd .mzpd-ad:nth-child(3) .mzgd-del'); pg.wait_for_timeout(200)
    chk(tag + ' cesto pregunta ¿Quitar?', pg.inner_text('#mzPDAd .mzpd-ad:nth-child(3) .mzgd-del').strip() == '¿Quitar?')
    pg.screenshot(path='%s/v119_agregados_cesto_quitar_%s.png' % (O, tag))
    pg.mouse.click(10, h * 0.5); pg.wait_for_timeout(200)
    chk(tag + ' tocar fuera regresa el cesto', pg.evaluate("!!document.querySelector('#mzPDAd .mzpd-ad:nth-child(3) .mzgd-del svg')"))
    pg.click('#mzPDAd .mzpd-ad:nth-child(3) .mzgd-del'); pg.wait_for_timeout(200)
    pg.click('#mzPDAd .mzpd-ad:nth-child(3) .mzgd-del'); pg.wait_for_timeout(300)
    chk(tag + ' cesto: dos toques quitan', n() == 2)
    # el ✓ / Listo cierra
    pg.click('#mzPDX'); pg.wait_for_timeout(500)
    # lista de Memorizar: deslizar y dos toques
    rows = lambda: pg.locator('#mzUl li.mzl-sw').count()
    r0 = rows()
    pg.evaluate(SWIPE, ['#mzUl li.mzl-sw', -110]); pg.wait_for_timeout(400)
    pg.click('#mzUl li.mzl-sw.sw-open .mzl-del'); pg.wait_for_timeout(200)
    chk(tag + ' lista: ¿Quitar?', '¿Quitar?' in pg.inner_text('#mzUl li.mzl-sw.sw-open .mzl-del'))
    pg.screenshot(path='%s/v119_lista_quitar_%s.png' % (O, tag))
    pg.click('#mzUl li.mzl-sw.sw-open .mzl-del'); pg.wait_for_timeout(400)
    chk(tag + ' lista: quitado (%d→%d)' % (r0, rows()), rows() == r0 - 1)
    chk(tag + ' lista: Deshacer', 'Deshacer' in pg.inner_text('#mzMsg'))
    # panel de configuración del versículo: «Quitar de Memorizar»
    pg.evaluate("window.__t.mzOpen(window.__t.mzLoad()[0])"); pg.wait_for_timeout(900)
    pg.click('#mzCfg'); pg.wait_for_timeout(500)
    pg.click('#mzDel'); pg.wait_for_timeout(200)
    chk(tag + ' panel: ¿Quitar de Memorizar?', pg.inner_text('#mzDel').strip() == '¿Quitar de Memorizar?')
    chk(tag + ' panel: sin la pregunta aparte', not pg.is_visible('#mzDelQ'))
    pg.locator('#mzDel').scroll_into_view_if_needed()
    pg.screenshot(path='%s/v119_panel_quitar_%s.png' % (O, tag))
    L0 = pg.evaluate("window.__t.mzLoad().length")
    pg.click('#mzDel'); pg.wait_for_timeout(700)
    chk(tag + ' panel: quitado', pg.evaluate("window.__t.mzLoad().length") == L0 - 1)
    # Eliminar estudio
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.evaluate("window.__t.stNew([{v:0,x:0}])"); pg.wait_for_timeout(600)
    pg.click('#stDel'); pg.wait_for_timeout(200)
    chk(tag + ' estudio: ¿Eliminar?', pg.inner_text('#stDel').strip() == '¿Eliminar?')
    pg.screenshot(path='%s/v119_estudio_eliminar_%s.png' % (O, tag))
    pg.wait_for_timeout(4300)
    chk(tag + ' estudio: vuelve el cesto a los 4 s', pg.evaluate("!!document.querySelector('#stDel svg')"))
    pg.click('#stDel'); pg.wait_for_timeout(150); pg.click('#stDel'); pg.wait_for_timeout(500)
    chk(tag + ' estudio: eliminado', not pg.evaluate("document.getElementById('stDlg').open"))
    chk(tag + ' sin errores JS %r' % errs[:2], not errs)
    c.close()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for w, h, th in [(390, 844, 'light'), (320, 640, 'dark'), (1280, 900, 'dark')]:
        run(b, w, h, th)
    b.close()
print('PASS', ok[0], 'FAIL', len(bad))
