"""v104: línea y número de título nuevo sobre «Agregar:» en Editar el estudio."""
import sys
from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8797/'; OUT = sys.argv[1]
SEED = """() => { const P = (t) => __t.parsePassages(t).blocks[0];
  const it = [['Juan 14:6','A'],['Éxodo 5:20','B'],['2 Tesalonicenses 3:8','C']].map(([t,q]) => { const b = P(t); return [b.v0, b.v1-b.v0, '', q]; });
  localStorage.setItem('conexiones-biblia-estudios', JSON.stringify([{ id: 'abcd1234', t: 1765000000000, ti: 'Estudio', de: '', it }])); }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, th in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'dark')]:
        ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=th)
        ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion','1'); localStorage.setItem('conexiones-biblia-version','999'); } catch (e) {}")
        ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
        pg = ctx.new_page(); pg.goto(BASE + 't.html', wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        pg.evaluate(SEED); pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        pg.evaluate("__t.stOpen(__t.stGet('abcd1234'), false)"); pg.wait_for_timeout(400)
        pg.evaluate("document.getElementById('stEdit').click()"); pg.wait_for_timeout(500)
        print(w, th, 'número:', pg.evaluate("document.getElementById('stAddN').textContent"))
        vis = "(() => { const g = document.querySelector('#stAddF .bkgo'); return getComputedStyle(g).display !== 'none'; })()"
        print(w, th, '✓ visible con el cuadro vacío:', pg.evaluate(vis))
        pg.fill('#stAddIn', 'Juan 3:16'); pg.wait_for_timeout(150)
        print(w, th, '✓ visible con texto:', pg.evaluate(vis))
        pg.fill('#stAddIn', ''); pg.wait_for_timeout(150)
        print(w, th, '✓ visible vacío otra vez:', pg.evaluate(vis))
        pg.evaluate("document.getElementById('stDlg').scrollTop = 99999"); pg.wait_for_timeout(300)
        pg.screenshot(path=f'{OUT}/v104_nuevo_titulo_{w}_{th}.png'); ctx.close()
    b.close()
