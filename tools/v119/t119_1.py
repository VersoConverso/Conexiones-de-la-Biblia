import sys
from playwright.sync_api import sync_playwright
from lib import INIT
O, P = sys.argv[1], sys.argv[2]
ok = [0]; bad = []
def chk(name, c):
    if c: ok[0] += 1
    else: bad.append(name); print('FAIL', name)
def vis(pg, sel):
    return pg.evaluate("s=>{const e=document.querySelector(s); if(!e) return false; const r=e.getBoundingClientRect(); return r.width>0&&r.height>0&&getComputedStyle(e).visibility!=='hidden'}", sel)
def run(b, w, h, th):
    tag = '%d_%s' % (w, th)
    c = b.new_context(viewport={'width': w, 'height': h}, color_scheme=th, has_touch=True, is_mobile=w < 900, device_scale_factor=2)
    c.add_init_script(INIT); c.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:%s/t.html' % P); pg.wait_for_timeout(1800)
    if pg.is_visible('#newsOk'): pg.click('#newsOk')
    pg.evaluate("localStorage.removeItem('conexiones-biblia-recientes')")
    # --- Memorizar → Agregar pasajes
    pg.click('.tab[data-tab="mz"]'); pg.wait_for_timeout(700)
    pg.click('#mzNew' if pg.is_visible('#mzNew') else '#mzPlus'); pg.wait_for_timeout(300)
    pg.click('#mzPM [data-k="p"]'); pg.wait_for_timeout(500)
    chk(tag + ' lupa visible con cuadro vacío', vis(pg, '#mzPDF .bkgo.bkmag'))
    pg.screenshot(path='%s/v119_pd_vacio_%s.png' % (O, tag))
    pg.click('#mzPDF .bkin'); pg.wait_for_timeout(500)
    chk(tag + ' reloj en Memorizar', vis(pg, '#pkRc'))
    chk(tag + ' sin cuadro vacío', not vis(pg, '#pkGoGo'))
    chk(tag + ' lupa en libros', vis(pg, '#pkQGo'))
    pg.screenshot(path='%s/v119_libros_mz_%s.png' % (O, tag))
    pg.click('.pk-b[data-b="42"]'); pg.wait_for_timeout(300)
    pg.click('.pk-n[aria-label="Juan 3"]'); pg.wait_for_timeout(300)
    pg.click('.pk-n[aria-label="Juan 3:16"]'); pg.wait_for_timeout(700)
    chk(tag + ' selector cerrado', not pg.evaluate("document.getElementById('pkDlg').open"))
    ad = pg.inner_text('#mzPDAd') if vis(pg, '#mzPDAd') else ''
    chk(tag + ' Juan 3:16 en Agregados (%r)' % ad[:60], 'Juan 3:16' in ad)
    chk(tag + ' cuadro vacío tras agregar', pg.input_value('#mzPDIn') == '')
    pg.screenshot(path='%s/v119_pd_agregado_%s.png' % (O, tag))
    # rango con pulsación larga: Salmos 23:1-3
    pg.click('#mzPDF .bkin'); pg.wait_for_timeout(400)
    pg.click('#pkBack') if pg.is_visible('.pk-n') else None; pg.wait_for_timeout(200)
    if not vis(pg, '.pk-b[data-b="18"]'): pg.click('#pkBack'); pg.wait_for_timeout(200)
    pg.click('.pk-b[data-b="18"]'); pg.wait_for_timeout(300)
    pg.click('.pk-n[aria-label="Salmos 23"]'); pg.wait_for_timeout(300)
    pg.click('.pk-n[aria-label="Salmos 23:1"]', modifiers=['Shift']); pg.wait_for_timeout(200)
    pg.click('.pk-n[aria-label="Salmos 23:3"]'); pg.wait_for_timeout(700)
    ad = pg.inner_text('#mzPDAd')
    chk(tag + ' rango Salmos 23:1-3 agregado (%r)' % ad[:80], 'Salmos 23:1-3' in ad)
    # recientes en Memorizar
    pg.click('#mzPDF .bkin'); pg.wait_for_timeout(400); pg.click('#pkRc'); pg.wait_for_timeout(300)
    rc = pg.inner_text('#pkBody')
    chk(tag + ' recientes con Juan 3:16 (%r)' % rc[:80], 'Juan 3:16' in rc)
    pg.screenshot(path='%s/v119_recientes_mz_%s.png' % (O, tag))
    pg.click('#pkBack'); pg.wait_for_timeout(200)
    # escribir en el buscador de los libros y usar la lupa
    pg.fill('#pkQ', 'Romanos 8:28'); pg.wait_for_timeout(200)
    chk(tag + ' Ir a visible con pasaje', vis(pg, '#pkGoGo'))
    pg.click('#pkQGo'); pg.wait_for_timeout(700)
    chk(tag + ' Romanos 8:28 agregado por la lupa', 'Romanos 8:28' in pg.inner_text('#mzPDAd'))
    pg.click('#mzPDX'); pg.wait_for_timeout(500)
    if pg.is_visible('#mzLX'): pg.click('#mzLX'); pg.wait_for_timeout(400)
    # --- Biblia
    pg.click('.tab[data-tab="biblia"]'); pg.wait_for_timeout(600)
    if not pg.is_visible('#jumpBook') and pg.is_visible('#rdRunQ'): pg.click('#rdRunQ'); pg.wait_for_timeout(400)
    pg.click('#jumpBook'); pg.wait_for_timeout(500)
    chk(tag + ' reloj en Biblia', vis(pg, '#pkRc'))
    chk(tag + ' Biblia sin cuadro vacío', not vis(pg, '#pkGoGo'))
    pg.screenshot(path='%s/v119_libros_biblia_%s.png' % (O, tag))
    pg.click('.pk-b[data-b="0"]'); pg.wait_for_timeout(300)
    pg.click('.pk-n[aria-label="Génesis 1"]'); pg.wait_for_timeout(300)
    pg.click('.pk-n[aria-label="Génesis 1:8"]'); pg.wait_for_timeout(1500)
    chk(tag + ' Biblia abre Génesis 1', 'Génesis 1' in pg.inner_text('#lsTitle'))
    # --- Estudio: agregar con el selector
    pg.evaluate("window.__t.stNew([])"); pg.wait_for_timeout(600)
    pg.click('#stAddF .bkin'); pg.wait_for_timeout(400)
    chk(tag + ' reloj en Estudio', vis(pg, '#pkRc'))
    pg.click('#pkRc'); pg.wait_for_timeout(300)
    pg.screenshot(path='%s/v119_recientes_estudio_%s.png' % (O, tag))
    rc = pg.inner_text('#pkBody')
    pg.click('.pk-rc[data-t="Juan 3:16"]'); pg.wait_for_timeout(700)
    chk(tag + ' estudio: Juan 3:16 agregado desde recientes', 'Juan 3:16' in pg.inner_text('#stEdOl'))
    pg.click('#stAddF .bkin'); pg.wait_for_timeout(400)
    if not vis(pg, '.pk-b[data-b="44"]'): pg.click('#pkBack'); pg.wait_for_timeout(200)
    pg.click('.pk-b[data-b="44"]'); pg.wait_for_timeout(300)
    pg.click('.pk-all') if False else None
    pg.click('.pk-n[aria-label="Romanos 12"]'); pg.wait_for_timeout(300)
    pg.click('.pk-n[aria-label="Romanos 12:1"]'); pg.wait_for_timeout(700)
    t = pg.inner_text('#stEdOl')
    chk(tag + ' estudio: Romanos 12:1 agregado al elegir el versículo', 'Romanos 12:1' in t)
    chk(tag + ' estudio: cuadro vacío', pg.input_value('#stAddIn') == '')
    pg.screenshot(path='%s/v119_estudio_%s.png' % (O, tag))
    chk(tag + ' sin errores JS %r' % errs[:2], not errs)
    c.close()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for w, h, th in [(390, 844, 'light'), (320, 640, 'dark'), (1280, 900, 'dark')]:
        run(b, w, h, th)
    b.close()
print('PASS', ok[0], 'FAIL', len(bad))
