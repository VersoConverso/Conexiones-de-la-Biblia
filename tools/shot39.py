"""v38: Biblia en Español Sencillo. Elegir versión en «Aa» (RV1909, BES, las dos); se recuerda; búsqueda, ventana,
copiar y compartir con la versión que se ve; «Las dos» muestra el versículo estudiado en ambas."""
import sys
sys.path.insert(0, '.')
from fontpeek import ctx, wait, set_ver, cfg_open, cfg_close, cur_ver, cur_size
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots38/'
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:300] if info else ''))
    if not cond: fails.append(name)
STUB = """() => { window.__sh = [];
  Object.defineProperty(navigator, 'share', { configurable: true, value: async (d) => { window.__sh.push(d); } });
  Object.defineProperty(navigator, 'canShare', { configurable: true, value: () => true }); }"""
def pick(p, ver):
    set_ver(p, ver)                                     # v84: la versión está en la configuración (el engrane de abajo)
    p.wait_for_timeout(1400)
def vt(p): return p.evaluate("document.querySelector('.lv-vt').textContent")
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    c = ctx(b, viewport={'width': 412, 'height': 915}, device_scale_factor=2, is_mobile=True, has_touch=True)
    c.grant_permissions(['clipboard-read', 'clipboard-write'], origin='http://127.0.0.1:8765')
    p = c.new_page()
    errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    bes_req = []
    p.on('request', lambda r: bes_req.append(r.url) if r.url.endswith('/data/bes.txt') or '/data/bes/' in r.url else None)   # (desde la v79, por libros)
    p.goto(base + '#juan-3:16'); wait(p)
    check('por omisión, RV1909', 'que ha dado á su Hijo unigénito' in vt(p), vt(p))
    check('la BES no se baja si no se pide', not bes_req, bes_req)
    cfg_open(p)
    items = p.evaluate("[...document.querySelectorAll('#cfgVer input')].map(i => [i.value, String(i.checked), i.closest('label').innerText.replace(/\\n/g, ' / ')])")
    check('la configuración, con las versiones', [i[0] for i in items] == ['rv', 'bes', 'ambas'] and items[0][1] == 'true', items)
    check('el tamaño sigue marcado', cur_size(p) == 'm', cur_size(p))
    p.screenshot(path=OUT + 'aa_menu.png', clip={'x': 0, 'y': 0, 'width': 412, 'height': 760})
    cfg_close(p)

    # --- Español Sencillo ---
    y0 = p.evaluate('scrollY')
    pick(p, 'bes')
    check('BES en el versículo', 'que dio a su Hijo único' in vt(p), vt(p))
    rows = p.evaluate("[...document.querySelectorAll('#listBody .lv-txt')].slice(0, 3).map(t => t.textContent)")
    check('BES en las referencias', any('muestra su amor' in r for r in rows) and not any('encarece' in r or ' á ' in r for r in rows), rows)
    check('se guarda', p.evaluate("localStorage.getItem('conexiones-biblia-traduccion')") == 'bes')
    check('BES marcada', cur_ver(p) == 'bes' and p.evaluate("document.querySelector('#lsMenu [data-ver=bes]').getAttribute('aria-checked')") == 'true')
    p.screenshot(path=OUT + 'bes_jn3_16.png')
    p.reload(); wait(p)
    check('al volver a abrir sigue en BES', 'que dio a su Hijo único' in vt(p), vt(p))
    # ventana de una cita
    p.locator('#listBody .lv-row a.lv-go').first.click(); p.wait_for_timeout(300); p.click('#rdsStudy'); wait(p)   # v56
    p.goto(base + '#juan-3:16'); wait(p)
    # búsqueda en la BES
    p.fill('#jump', 'Hijo único para que todo el que cree'); p.press('#jump', 'Enter')
    p.wait_for_selector('#listBody .sr-row', timeout=20000); p.wait_for_timeout(300)
    first = p.evaluate("document.querySelector('#listBody .sr-row a').dataset.go")
    check('búsqueda en la BES', first == 'Juan 3:16', first)
    p.fill('#jump', 'unigénito'); p.press('#jump', 'Enter'); p.wait_for_timeout(1200)
    note = p.evaluate("[...document.querySelectorAll('#listBody .sr-note')].map(n => n.textContent).join(' | ')") + ' ' + p.inner_text('#lsSub')
    check('aviso con el nombre de la versión', 'Biblia en Español Sencillo' in note, note)
    # compartir y copiar en BES
    p.goto(base + '#salmos-23:1'); wait(p)
    p.evaluate(STUB)
    p.click('#lsMenuBtn'); p.wait_for_timeout(150); p.click('#lsShare'); p.wait_for_timeout(300)
    msg = p.evaluate('(window.__sh[0] || {}).text || ""')
    check('compartir en BES', msg.startswith('Salmos 23:1 (BES)\nSalmo de David. El Señor es mi pastor'), msg)
    # ventana (vtip)
    p.locator('#listBody .lv-row a.lv-go').first.dispatch_event('mouseenter')
    src = p.evaluate("(() => { const a = document.querySelector('#listBody a.cite') ; return a ? a.dataset.v : null; })()")

    # --- las dos ---
    p.goto(base + '#juan-3:16'); wait(p)
    pick(p, 'ambas')
    p.wait_for_selector('.lv-vt2', timeout=20000)
    t1, t2 = vt(p), p.evaluate("document.querySelector('.lv-vt2').textContent")
    check('las dos: RV1909 arriba', t1.startswith('RV1909') and 'unigénito' in t1, t1)
    check('las dos: BES debajo', t2.startswith('BES') and 'Hijo único' in t2, t2)
    rows = p.evaluate("[...document.querySelectorAll('#listBody .lv-txt')].slice(0, 3).map(t => t.textContent)")
    check('las dos: referencias en RV1909', any(' á ' in r or 'vosotros' in r or 'Jehová' in r or 'unigénito' in r for r in rows), rows)
    p.screenshot(path=OUT + 'ambas_jn3_16.png')
    p.evaluate(STUB)
    p.click('#lsMenuBtn'); p.wait_for_timeout(150); p.click('#lsShare'); p.wait_for_timeout(300)
    msg = p.evaluate('(window.__sh[0] || {}).text || ""')
    check('compartir con las dos', msg.startswith('Juan 3:16 (RV1909)\n') and '\nJuan 3:16 (BES)\nPorque de tal manera amó Dios al mundo, que dio' in msg, msg)
    p.reload(); wait(p); p.wait_for_selector('.lv-vt2', timeout=20000)
    check('«Las dos» se recuerda', p.locator('.lv-vt2').count() == 1)
    # versículos que la RV1909 junta: la BES muestra cada uno con su número
    p.goto(base + '#2-corintios-13:13'); wait(p); p.wait_for_selector('.lv-vt2', timeout=20000)
    t2 = p.evaluate("document.querySelector('.lv-vt2').innerText")
    sups = p.evaluate("[...document.querySelector('.lv-vt2').querySelectorAll('sup')].map(s => s.textContent)")
    check('juntos en RV1909: BES con sus números', len(sups) >= 2, (sups, t2[:200]))
    p.screenshot(path=OUT + 'ambas_2co13.png')
    # capítulo completo: cada versículo con las dos
    p.goto(base + '#salmos-23'); wait(p); p.wait_for_selector('.lv-vt2', timeout=20000)
    check('capítulo: las dos en cada versículo', p.locator('.lv-vt2').count() == p.locator('.lv-vt').count() == 6, (p.locator('.lv-vt2').count(), p.locator('.lv-vt').count()))
    # hebreo sigue funcionando
    p.locator('.og-btn').first.click(); p.wait_for_selector('.og-w', timeout=20000)
    check('hebreo con «Las dos»', p.locator('.og-w').count() > 3)
    # --- de vuelta a RV1909 ---
    pick(p, 'rv')
    check('vuelve a RV1909', p.locator('.lv-vt2').count() == 0 and 'Jehová es mi pastor' in vt(p), vt(p))
    check('se guarda rv', p.evaluate("localStorage.getItem('conexiones-biblia-traduccion')") == 'rv')
    print('errores:', errs)
    check('sin errores', not errs, errs)
    # modo oscuro con las dos
    p.emulate_media(color_scheme='dark')
    pick(p, 'ambas'); p.goto(base + '#romanos-5:8'); wait(p); p.wait_for_selector('.lv-vt2', timeout=20000)
    p.screenshot(path=OUT + 'ambas_oscuro.png', clip={'x': 0, 'y': 0, 'width': 412, 'height': 900})
    pick(p, 'rv')
    c.close(); b.close()
print('FALLAS:', fails if fails else 'ninguna')
