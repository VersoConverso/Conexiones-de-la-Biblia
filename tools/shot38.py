"""v37: hebreo, arameo y griego; ficha de la palabra; concordancia por número Strong."""
import sys, json
sys.path.insert(0, '.')
from fontpeek import ctx, wait
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots38/'
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info) if info else ''))
    if not cond: fails.append(name)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    c = ctx(b, viewport={'width': 412, 'height': 915}, device_scale_factor=2, is_mobile=True, has_touch=True)
    p = c.new_page()
    errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)

    # --- Génesis 1:1, hebreo ---
    p.goto(base + '#genesis-1:1'); wait(p)
    btn = p.locator('.og-btn').first
    check('botón Hebreo', btn.inner_text() == 'Hebreo', btn.inner_text())
    btn.click()
    p.wait_for_selector('.og-w', timeout=20000)
    p.evaluate('document.fonts.ready'); p.wait_for_timeout(600)
    n = p.locator('.og-w').count()
    check('7 palabras en Gn 1:1', n == 7, n)
    first = p.evaluate("(() => { const w = document.querySelector('.og-w'); return [w.querySelector('.og-o').textContent, w.querySelector('.og-tr').textContent, w.querySelector('.og-g').textContent, getComputedStyle(w.parentNode).direction]; })()")
    check('primera palabra', first == ['בְּרֵאשִׁית', 'bereshít', 'en-principio', 'rtl'], first)
    check('prefijo en gris', p.locator('.og-w .og-af').count() >= 3)
    check('Noto Serif Hebrew cargada', p.evaluate("document.fonts.check('22px \"Noto Serif Hebrew\"', 'א')"))
    check('botón activo', btn.get_attribute('aria-expanded') == 'true')
    p.screenshot(path=OUT + 'gn1_1.png')
    # ficha de la palabra
    p.locator('.og-w').first.click()
    p.wait_for_selector('#wd[open]')
    p.wait_for_timeout(300)
    t = p.locator('#wdBody').inner_text()
    check('ficha: partes', p.locator('.wd-parts li').count() == 2)
    check('ficha: diccionario', 'רֵאשִׁית' in t and 'Strong H7225' in t and 'Aparece' in t, t[:300])
    check('ficha: sentido', 'en el sentido de «principio»' in t, t[:400])
    p.screenshot(path=OUT + 'gn1_1_ficha.png')
    # concordancia
    p.locator('.wd-go').click()
    p.wait_for_selector('#listBody .sr-row', timeout=20000)
    p.wait_for_timeout(300)
    title = p.locator('#lsTitle').inner_text(); sub = p.locator('#lsSub').inner_text()
    check('concordancia: título', 'רֵאשִׁית' in title, title)
    check('concordancia: subtítulo', 'Strong H7225' in sub and 'veces' in sub, sub)
    check('concordancia: enlace', p.evaluate('location.hash') == '#palabra=H7225', p.evaluate('location.hash'))
    rows = p.locator('#listBody .sr-row').count()
    check('concordancia: filas', 40 <= rows <= 50, rows)
    check('ficha cerrada', p.evaluate("!document.getElementById('wd').open"))
    back = p.locator('#lsBack')
    check('volver a Génesis', back.is_visible() and 'Génesis 1:1' in back.inner_text(), back.inner_text())
    p.screenshot(path=OUT + 'conc_h7225.png')
    p.locator('#listBody .sr-row a').first.click(); p.wait_for_timeout(300); p.click('#rdsStudy')   # v56
    wait(p)
    check('fila → pasaje', p.locator('#lsTitle').inner_text() == 'Génesis 1:1', p.locator('#lsTitle').inner_text())
    lb = p.locator('#lsBack').inner_text()
    check('volver con nombre de la palabra', 'רֵאשִׁית · H7225' in lb, lb)
    p.locator('#lsBack').click(); p.wait_for_selector('#listBody .sr-row', timeout=20000)
    check('atrás a la concordancia', p.evaluate('location.hash') == '#palabra=H7225', p.evaluate('location.hash'))
    p.locator('#lsBack').click(); wait(p)
    check('atrás a Gn 1:1 con hebreo abierto', p.locator('.og-w').count() == 7)

    # --- Daniel 7:25 en arameo; Juan 3:16 en griego ---
    p.goto(base + '#daniel-7:25'); wait(p)
    check('botón Arameo', p.locator('.og-btn').first.inner_text() == 'Arameo')
    p.goto(base + '#juan-3:16'); wait(p)
    gb = p.locator('.og-btn').first
    check('botón Griego', gb.inner_text() == 'Griego')
    gb.click(); p.wait_for_selector('.og-w', timeout=20000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(500)
    w3 = p.evaluate("[...document.querySelectorAll('.og-w')].slice(0,3).map(w => [w.querySelector('.og-o').textContent, w.querySelector('.og-tr').textContent, w.querySelector('.og-g').textContent])")
    check('Jn 3:16 griego', w3[2] == ['ἠγάπησεν', 'egápesen', 'amó'], w3)
    check('Jn 3:16 ltr', p.evaluate("getComputedStyle(document.querySelector('.og-ws')).direction") == 'ltr')
    p.screenshot(path=OUT + 'jn3_16.png')
    p.locator('.og-w').nth(2).click(); p.wait_for_selector('#wd[open]'); p.wait_for_timeout(300)
    t = p.locator('#wdBody').inner_text()
    check('ficha griega', 'aoristo indicativo activo' in t and 'ἀγαπάω' in t and 'amar' in t and 'G25' in t, t[:300])
    p.screenshot(path=OUT + 'jn3_16_ficha.png')
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    check('Esc cierra la ficha', p.evaluate("!document.getElementById('wd').open"))

    # --- número Strong escrito en el cuadro ---
    p.fill('#jump', 'g26'); p.press('#jump', 'Enter')
    p.wait_for_selector('#listBody .sr-row', timeout=20000); p.wait_for_timeout(300)
    check('G26 por el cuadro', 'ἀγάπη' in p.locator('#lsTitle').inner_text() and p.evaluate('location.hash') == '#palabra=G26', p.locator('#lsTitle').inner_text())
    sub = p.locator('#lsSub').inner_text()
    check('G26: 116 veces', '116 veces' in sub, sub)
    p.screenshot(path=OUT + 'conc_g26.png')
    # menú ⋮: solo compartir
    p.click('#lsMenuBtn'); p.wait_for_timeout(200)
    vis = p.evaluate("[...document.querySelectorAll('#lsMenu button')].filter(b => !b.hidden).map(b => b.id || b.dataset.tam || b.dataset.ver)")
    check('menú en concordancia: compartir, y el tamaño de letra y la versión (v44)', vis == ['lsShare', 'rv', 'bes', 'ambas', 'lsRep'], vis)   # v82: sin «Lo tuyo», el tamaño de letra ni el rojo (están abajo y en «Aa»); v56: «Reportar un error» al final; v66: antes, «Palabras de Dios en rojo» (sin id)
    p.keyboard.press('Escape')
    msg = p.evaluate("(() => { return null; })()")

    # --- enlace directo y «Ver más» ---
    p.goto(base + '#palabra=H2617'); p.wait_for_selector('#listBody .sr-row', timeout=20000); p.wait_for_timeout(300)
    t = p.locator('#lsTitle').inner_text()
    check('enlace #palabra=H2617', 'חֶסֶד' in t, t)
    n0 = p.locator('#listBody .sr-row').count()
    p.locator('.wd-more').click(); p.wait_for_timeout(200)
    n1 = p.locator('#listBody .sr-row').count()
    check('Ver más', n1 > n0, (n0, n1))
    p.goto(base + '#palabra=H99999'); p.wait_for_timeout(800)
    p.goto(base + '#palabra=G9999'); p.wait_for_timeout(1500)
    check('número inexistente', 'Ninguna palabra' in p.locator('#lsSub').inner_text(), p.locator('#lsSub').inner_text())

    # --- capítulo: varios versículos abiertos; versículos que la RV1909 junta ---
    p.goto(base + '#juan-3'); wait(p)
    k0 = p.locator('.og').count()                                     # Jn 3:16 sigue abierto desde antes (misma sesión)
    check('se recuerda Jn 3:16 abierto', k0 == 1 and p.locator('.ls-grp.lv[data-v] .og').first.evaluate("e => e.closest('.ls-grp').querySelector('.lv-hr').textContent") == 'Juan 3:16')
    p.locator('.og-btn').nth(0).click(); p.wait_for_function(f"document.querySelectorAll('.og .og-ws').length === {k0 + 1}", timeout=20000)
    p.locator('.og-btn').nth(1).click()
    p.wait_for_function(f"document.querySelectorAll('.og .og-ws').length === {k0 + 2}", timeout=20000)
    check('dos versículos más abiertos', p.locator('.og').count() == k0 + 2)
    p.locator('.og-btn').nth(0).click()
    check('cerrar uno', p.locator('.og').count() == k0 + 1)
    joined = p.evaluate("""(() => {
      for (const h of ['#job-40', '#3-juan-1', '#2-corintios-13', '#numeros-30']) {}
      return null; })()""")
    p.goto(base + '#2-corintios-13'); wait(p)
    jv = p.evaluate("""(() => { const g = [...document.querySelectorAll('.ls-grp.lv')].find(x => x.querySelector('.lv-vt em')); return g ? g.dataset.v : null; })()""")
    if jv:
        p.locator(f'.ls-grp.lv[data-v="{jv}"] .og-btn').click()
        p.wait_for_selector(f'.ls-grp.lv[data-v="{jv}"] .og-w', timeout=20000)
        check('versículos juntos: números', p.locator(f'.ls-grp.lv[data-v="{jv}"] .og-vn').count() >= 2, p.locator(f'.ls-grp.lv[data-v="{jv}"] .og-vn').count())
        p.locator(f'.ls-grp.lv[data-v="{jv}"]').screenshot(path=OUT + 'juntos.png')
    else: check('hay versículos juntos en 2 Co 13', False)

    # --- modo oscuro y letra grande ---
    p.emulate_media(color_scheme='dark')
    p.goto(base + '#salmos-23:1'); wait(p)
    p.locator('.og-btn').first.click(); p.wait_for_selector('.og-w', timeout=20000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(500)
    p.screenshot(path=OUT + 'sal23_oscuro.png')
    p.emulate_media(color_scheme='light')
    print('errores:', errs)
    check('sin errores', not errs, errs)
    # --- computadora ---
    c2 = ctx(b, viewport={'width': 1280, 'height': 900})
    q = c2.new_page()
    q.goto(base + '#isaias-53:5'); wait(q)
    q.locator('.og-btn').first.click(); q.wait_for_selector('.og-w', timeout=20000); q.evaluate('document.fonts.ready'); q.wait_for_timeout(500)
    q.locator('.og-w').nth(2).click(); q.wait_for_selector('#wd[open]'); q.wait_for_timeout(300)
    q.screenshot(path=OUT + 'is53_5_pc.png')
    c2.close()
    c.close(); b.close()
print('FALLAS:', fails if fails else 'ninguna')
