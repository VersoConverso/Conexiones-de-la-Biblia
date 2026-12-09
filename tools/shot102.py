"""v102: aviso «Deshacer» en el lugar, selector sin «Usar», × y lupa dentro del cuadro, sin cesto en cuadros de texto."""
import sys
from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8797/'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
SEED = """() => { const P = (t) => __t.parsePassages(t).blocks[0];
  const L = [['Juan 4:8', 'Lo que importa', 'Nota 1'], ['1 Corintios 2:9', '', 'Para los que lo aman.'], ['Romanos 6:23', '', 'Nota 3'], ['Santiago 4:17', '', 'Nota 4'], ['Juan 3:16', 'Otro', 'Nota 5'], ['Mateo 5:3', '', 'Nota 6'], ['Salmos 23:1', '', 'Nota 7'], ['Isaías 53:5', '', 'Nota 8'], ['Hebreos 11:1', '', 'Nota 9'], ['Génesis 1:1', '', 'Nota 10']];
  const it = L.map(([t, q, n], i) => { const b = P(t); const a = [b.v0, b.v1 - b.v0, n, q]; if (i === 1) a[4] = 1; return a; });
  localStorage.setItem('conexiones-biblia-estudios', JSON.stringify([{ id: 'abcd1234', t: 1765000000000, ti: 'Estudio largo', de: '', it }])); }"""
def setup(b, w, h, theme):
    ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme, has_touch=False)
    ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); } catch (e) {}")
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
    pg.goto(BASE + 't.html', wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    return ctx, pg
def ev(pg, js): return pg.evaluate(js)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'dark')]:
        n = f'{w} {theme}'
        ctx, pg = setup(b, w, h, theme)
        pg.evaluate(SEED); pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        pg.evaluate("__t.stOpen(__t.stGet('abcd1234'), false)"); pg.wait_for_timeout(1000)
        pg.evaluate("document.getElementById('stEdit').click()"); pg.wait_for_timeout(700)
        # ---- 1. aviso en el lugar ----
        pg.evaluate("document.getElementById('stDlg').scrollTop = 500"); pg.wait_for_timeout(200)
        top0 = ev(pg, "document.getElementById('stDlg').scrollTop")
        btn = pg.locator('#stEdOl .std-mb').nth(3)
        btn.click(); pg.wait_for_timeout(200); pg.locator('#rowMenu button', has_text='Quitar').click(); pg.wait_for_timeout(300)
        g = ev(pg, "(() => { const g = document.getElementById('stGone'); if (!g) return null; const r = g.getBoundingClientRect(); return { txt: g.textContent, y: r.top, inOl: !!g.closest('#stEdOl'), sc: document.getElementById('stDlg').scrollTop, vis: r.top >= 0 && r.bottom <= innerHeight }; })()")
        check(f'{n} el aviso sale dentro de la lista, en el lugar', bool(g) and g['inOl'] and 'Se quitó Santiago 4:17.' in g['txt'], g)
        check(f'{n} el desplazamiento no cambia al quitar', g and g['sc'] == top0, (top0, g and g['sc']))
        check(f'{n} el aviso se ve sin bajar', g and g['vis'])
        check(f'{n} el aviso de abajo (stAddMsg) queda vacío', ev(pg, "document.getElementById('stAddMsg').textContent") == '')
        pg.screenshot(path=f'{OUT}/v102_aviso_{w}_{theme}.png')
        # deshacer
        pg.locator('#stUndo').click(); pg.wait_for_timeout(300)
        check(f'{n} Deshacer vuelve a poner la cita y quita el aviso', ev(pg, "!document.getElementById('stGone') && __t.stGet('abcd1234').it.length === 10"))
        check(f'{n} al deshacer, el desplazamiento sigue igual', ev(pg, "document.getElementById('stDlg').scrollTop") == top0)
        # quitar otra y luego una acción cualquiera (tocar una nota): el aviso se va sin mover lo tocado
        pg.locator('#stEdOl .std-mb').nth(3).click(); pg.wait_for_timeout(200); pg.locator('#rowMenu button', has_text='Quitar').click(); pg.wait_for_timeout(300)
        ta = pg.locator('#stEdOl .std-nin').nth(7)
        ta.scroll_into_view_if_needed(); pg.wait_for_timeout(150)
        y1 = ta.bounding_box()['y']
        ta.click(); pg.wait_for_timeout(300)
        y2 = ta.bounding_box()['y']
        check(f'{n} la siguiente acción quita el aviso', ev(pg, "!document.getElementById('stGone')"))
        check(f'{n} y lo tocado no se movió de su lugar', abs(y1 - y2) < 2, (y1, y2))
        check(f'{n} ya no se puede deshacer (estudio con 9)', ev(pg, "__t.stGet('abcd1234').it.length === 9"))
        # quitar el último de un título entero
        # ---- 3. campo de agregar ----
        pg.evaluate("document.getElementById('stDlg').scrollTop = 99999"); pg.wait_for_timeout(300)
        check(f'{n} ya no hay botón «Agregar» junto al cuadro', ev(pg, "!document.querySelector('#stAddF .btn') && !!document.querySelector('#stAddF .bkx') && !!document.querySelector('#stAddF .bkgo')"))
        check(f'{n} la × no se ve con el cuadro vacío', ev(pg, "document.querySelector('#stAddF .bkx').hidden"))
        pg.fill('#stAddIn', 'Juan 14:1-3'); pg.wait_for_timeout(150)
        check(f'{n} con texto, la × aparece a la izquierda de la lupa', ev(pg, "(() => { const x = document.querySelector('#stAddF .bkx'), g = document.querySelector('#stAddF .bkgo'); return !x.hidden && x.getBoundingClientRect().right <= g.getBoundingClientRect().left + 1 && !!x.querySelector('.xi') && !x.querySelector('.tri'); })()"))
        pg.screenshot(path=f'{OUT}/v102_cuadro_{w}_{theme}.png')
        pg.click('#stAddF .bkx'); pg.wait_for_timeout(150)
        check(f'{n} la × borra el texto y se esconde', ev(pg, "document.getElementById('stAddIn').value === '' && document.querySelector('#stAddF .bkx').hidden"))
        pg.fill('#stAddIn', 'Juan 14:1-3'); pg.click('#stAddF .bkgo'); pg.wait_for_timeout(300)
        check(f'{n} la lupa agrega el pasaje y limpia el cuadro', ev(pg, "__t.stGet('abcd1234').it.length === 10 && document.getElementById('stAddIn').value === '' && document.querySelector('#stAddF .bkx').hidden"))
        pg.fill('#stAddIn', 'Romanos 3:23'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
        check(f'{n} Intro también agrega', ev(pg, "__t.stGet('abcd1234').it.length === 11"))
        # «Otra cita con este título»
        pg.locator('#stEdOl .std-more').first.click(); pg.wait_for_timeout(300)
        check(f'{n} «Otra cita»: sin botón Agregar, con × y lupa', ev(pg, "(() => { const f = document.querySelector('#stEdOl .std-addg'); return !f.querySelector('.btn') && !!f.querySelector('.bkx') && !!f.querySelector('.bkgo'); })()"))
        pg.keyboard.type('1 Juan 4:20'); pg.wait_for_timeout(100)
        pg.screenshot(path=f'{OUT}/v102_otra_cita_{w}_{theme}.png')
        pg.locator('#stEdOl .std-addg .bkgo').click(); pg.wait_for_timeout(400)
        check(f'{n} «Otra cita»: la lupa agrega', ev(pg, "__t.stGet('abcd1234').it.length === 12"))
        # ---- 2. selector ----
        pg.evaluate("document.getElementById('stDlg').scrollTop = 99999"); pg.wait_for_timeout(200)
        pg.click('#stAddF .bkin'); pg.wait_for_timeout(500)
        pg.locator('#pkBody .pk-b').nth(42).click(); pg.wait_for_timeout(200)   # Juan
        pg.locator('#pkBody .pk-n').nth(2).click(); pg.wait_for_timeout(300)    # cap. 3
        check(f'{n} selector: sin botón «Usar»', ev(pg, "!document.getElementById('pkUse') && !document.querySelector('.pk-use') && !/Usar/.test(document.getElementById('pkDlg').textContent)"))
        pg.screenshot(path=f'{OUT}/v102_selector_{w}_{theme}.png')
        pg.locator('#pkBody .pk-n[data-v]').nth(15).click(); pg.wait_for_timeout(400)
        check(f'{n} un toque va directo al resultado', ev(pg, "!document.getElementById('pkDlg').open && document.getElementById('stAddIn').value === 'Juan 3:16'"), ev(pg, "document.getElementById('stAddIn').value"))
        check(f'{n} y la × aparece', ev(pg, "!document.querySelector('#stAddF .bkx').hidden"))
        pg.click('#stAddF .bkx'); pg.wait_for_timeout(100)
        pg.click('#stAddF .bkin'); pg.wait_for_timeout(500)
        pg.locator('#pkBody .pk-b').nth(42).click(); pg.wait_for_timeout(200)
        pg.locator('#pkBody .pk-n').nth(2).click(); pg.wait_for_timeout(300)
        v = pg.locator('#pkBody .pk-n[data-v]').nth(15); bb = v.bounding_box()
        pg.mouse.move(bb['x'] + 10, bb['y'] + 10); pg.mouse.down(); pg.wait_for_timeout(650); pg.mouse.up(); pg.wait_for_timeout(300)
        check(f'{n} pulsación larga: empieza el rango y el diálogo sigue', ev(pg, "document.getElementById('pkDlg').open && /Desde Juan 3:16/.test(document.getElementById('pkFCur').textContent) && document.querySelectorAll('.pk-n.cur').length === 1"), ev(pg, "document.getElementById('pkFCur').textContent"))
        pg.screenshot(path=f'{OUT}/v102_rango_{w}_{theme}.png')
        pg.locator('#pkBody .pk-n[data-v]').nth(17).click(); pg.wait_for_timeout(400)
        check(f'{n} el siguiente toque cierra con el rango', ev(pg, "!document.getElementById('pkDlg').open && document.getElementById('stAddIn').value === 'Juan 3:16-18'"), ev(pg, "document.getElementById('stAddIn').value"))
        # «Todo el capítulo» sigue
        pg.click('#stAddF .bkin'); pg.wait_for_timeout(500)
        pg.locator('#pkBody .pk-n').nth(2).click(); pg.wait_for_timeout(300)
        pg.locator('.pk-all').click(); pg.wait_for_timeout(300)
        check(f'{n} «Todo el capítulo» sigue igual', ev(pg, "document.getElementById('stAddIn').value === 'Juan 3'"), ev(pg, "document.getElementById('stAddIn').value"))
        ctx.close()
    # ---- 4. ningún cesto dentro de un cuadro de texto ----
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark')]:
        ctx, pg = setup(b, w, h, theme)
        pg.evaluate("document.querySelector('.tab[data-tab=\"mz\"]').click()"); pg.wait_for_timeout(800)
        pg.evaluate("document.getElementById('mzPlus').click() || 0"); pg.wait_for_timeout(300)
        shown = pg.evaluate("(() => { const b = document.getElementById('mzNew'); return b && !b.closest('[hidden]') ? 'new' : 'plus'; })()")
        pg.evaluate("document.getElementById('mzPM') && (document.getElementById('mzPM').hidden = false)")
        opened = pg.evaluate("(() => { const it = [...document.querySelectorAll('#mzPM button')].find((b) => /Grupo/.test(b.textContent)); if (!it) return false; it.click(); return true; })()"); pg.wait_for_timeout(500)
        check(f'{w} Memorizar: se abre «Grupo de pasajes»', opened and pg.evaluate("document.getElementById('mzGDlg').open"))
        r = pg.evaluate("(() => { const d = document.querySelector('#mzGDRows .bkbox > .mzgd-del'); return d ? { x: !!d.querySelector('.xi'), tri: !!d.querySelector('.tri') } : null; })()")
        check(f'{w} Grupo de pasajes: la × (no el cesto) dentro del cuadro de la cita', r and r['x'] and not r['tri'], r)
        pg.screenshot(path=f'{OUT}/v102_grupo_{w}_{theme}.png')
        pg.fill('#mzGDRows .mzgd-c', 'Juan 3:16'); pg.wait_for_timeout(100)
        pg.screenshot(path=f'{OUT}/v102_grupo_texto_{w}_{theme}.png')
        check(f'{w} ningún cesto dentro de un cuadro de texto', pg.evaluate("document.querySelectorAll('.bkbox .tri, .jumpbox .tri, input ~ button .tri').length === 0"))
        ctx.close()
    b.close()
print('\nFALLAS:', errs if errs else 'ninguna')
