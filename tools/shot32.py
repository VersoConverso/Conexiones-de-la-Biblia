"""v29: al abrir la página la vista es «con textos»; después se respeta la que se elija en el menú ⋮.
   Las referencias quedan un poco a la derecha del versículo estudiado."""
from playwright.sync_api import sync_playwright
import sys; sys.path.insert(0, '.'); from fontpeek import ctx, wait, estudio
BASE = 'http://127.0.0.1:8765/index.html'
SH = '../shots28/'
fails, errs = [], []
def check(c, m):
    print(('OK   ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
VIEW = "document.querySelector('#listBody .ls-grp.lv') ? 'txt' : 'chips'"
def ask(pg, q): pg.fill('#jump', q); pg.press('#jump', 'Enter'); wait(pg)
def menu(pg, item): pg.click('#lsMenuBtn'); pg.wait_for_timeout(150); pg.click('#' + item); wait(pg)
def label(pg): return pg.evaluate("document.querySelector('#lsView span').textContent")
INDENT = """(() => { const vt = document.querySelector('#listBody .lv-vt').getBoundingClientRect(), row = document.querySelector('#listBody .lv-row').getBoundingClientRect();
  return Math.round(row.left - vt.left); })()"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    c = ctx(b, viewport={'width': 412, 'height': 860}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE); estudio(pg)
    ask(pg, 'Juan 3')
    check(pg.evaluate(VIEW) == 'txt' and label(pg) == 'Ver compacto', 'al abrir la página, la primera búsqueda (Juan 3) es con textos')
    menu(pg, 'lsView')
    check(pg.evaluate(VIEW) == 'chips', '«Ver compacto» cambia a fichas')
    ask(pg, 'Romanos 8')
    check(pg.evaluate(VIEW) == 'chips', 'una búsqueda nueva (Romanos 8) respeta la vista compacta elegida')
    pg.click('#next'); wait(pg)
    check(pg.evaluate(VIEW) == 'chips' and pg.inner_text('#lsTitle') == 'Romanos 9', 'la flecha → sigue en vista compacta (Romanos 9)')
    pg.locator('#listBody a.ls-go').nth(2).click(); pg.wait_for_timeout(300); pg.click('#rdsStudy'); wait(pg)   # v56: su hoja → «Ver sus conexiones»
    check(pg.evaluate(VIEW) == 'txt' and pg.inner_text('#lsTitle').startswith('Romanos 9:'), 'tocar un versículo de la vista compacta lo abre con textos')
    pg.click('#lsBack'); pg.wait_for_timeout(500)
    check(pg.evaluate(VIEW) == 'chips' and pg.inner_text('#lsTitle') == 'Romanos 9', '«Volver» regresa a Romanos 9 en vista compacta')
    ask(pg, 'Juan 3:16')
    check(pg.evaluate(VIEW) == 'txt', 'en vista compacta, un solo versículo se sigue viendo con textos')
    ask(pg, 'Isaías 53')
    check(pg.evaluate(VIEW) == 'chips', 'y el siguiente capítulo vuelve a la vista compacta')
    menu(pg, 'lsView')
    check(pg.evaluate(VIEW) == 'txt' and label(pg) == 'Ver compacto', '«Ver con textos» regresa a textos')
    ask(pg, 'Lucas 1')
    check(pg.evaluate(VIEW) == 'txt', 'y las búsquedas siguientes (Lucas 1) también salen con textos')
    menu(pg, 'lsView')                      # deja elegida la compacta y vuelve a abrir la página
    pg.goto(BASE); pg.reload(); estudio(pg)
    ask(pg, 'Hechos 2')
    check(pg.evaluate(VIEW) == 'txt', 'al volver a abrir la página, la primera búsqueda vuelve a ser con textos')
    # sangría de las referencias respecto al versículo estudiado
    ind = pg.evaluate(INDENT)
    check(ind == 14, f'teléfono: las referencias quedan {ind} px a la derecha del versículo')
    pg.evaluate("document.getElementById('lsTitle').scrollIntoView()"); pg.wait_for_timeout(200)
    pg.screenshot(path=SH + 'v29_sangria_m.png')
    pg.evaluate("document.querySelector('#listBody .lv-row.trunc .lv-exp') && document.querySelector('#listBody .lv-row.trunc .lv-exp').click()"); pg.wait_for_timeout(200)
    sw = pg.evaluate('document.scrollingElement.scrollWidth')
    check(sw <= 412, f'sin desbordes ({sw})')
    cdp = c.new_cdp_session(pg); cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
    ms = pg.evaluate("""async () => { const t0 = performance.now(); document.getElementById('jump').value = 'Juan 3'; document.getElementById('jumpGo').click();
      await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); return Math.round(performance.now() - t0); }""")
    check(ms < 1500, f'Juan 3 con textos tarda {ms} ms con el procesador 4× más lento')
    c.close()
    c = ctx(b, viewport={'width': 1280, 'height': 860})
    pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE + '#1-juan-4:1'); wait(pg)
    ind = pg.evaluate(INDENT)
    check(ind == 20, f'computadora: las referencias quedan {ind} px a la derecha del versículo')
    pg.screenshot(path=SH + 'v29_sangria_d.png', clip={'x': 0, 'y': 0, 'width': 1280, 'height': 860})
    c.close()
    b.close()
print('errores de página:', errs or 'ninguno'); print('FALLAS:', len(fails))
