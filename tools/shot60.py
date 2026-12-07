"""v60: la hoja se cierra deslizando su barrita hacia abajo (encabezado fijo); el «+» abre solo colores, nota y estudio."""
import sys, os, json
sys.path.insert(0, '.')
from fontpeek import ctx
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots60/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:400] if info != '' else ''))
    if not cond: fails.append(name)
V = 27779          # Hechos 24:15 (se comprueba abajo)
SHEET = """() => { const d = document.getElementById('rdSheet'), vis = (q) => { const e = d.querySelector(q); return !!e && !e.hidden && getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().height > 0; };
  return { open: d.open, mk: d.classList.contains('mk-only'), title: document.getElementById('rdsTitle').textContent, txt: vis('#rdsTxt'), go: vis('#rdsStudy'), acts: vis('.rds-acts'),
    colors: vis('#rdsMk'), note: vis('#rdsNoteBtn') || vis('#rdsNote'), st: vis('#rdsStAdd'), refs: vis('#rdsRefsSec'), words: vis('#rdsWordsH'), tf: d.style.transform }; }"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    c = ctx(b, ver='bes', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    c.add_init_script("try { if (!sessionStorage.getItem('i')) { sessionStorage.setItem('i', 1); localStorage.setItem('conexiones-biblia-modo', 'estudio'); } } catch (e) {}")
    p = c.new_page(); watch(p)
    cdp = c.new_cdp_session(p)
    def touch_drag(x, y, dy, steps=8, pause=25):
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
        for i in range(1, steps + 1):
            if pause: p.wait_for_timeout(pause)
            cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y + dy * i / steps}]})
        if pause: p.wait_for_timeout(pause)
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    def grab_pt():
        r = p.evaluate("() => { const g = document.querySelector('#rdSheet .rds-grab').getBoundingClientRect(); return [g.left + g.width / 2, g.top + g.height / 2]; }")
        return r
    p.goto(base + '#hechos-24:15'); p.wait_for_selector('#listBody .lv-head .lv-vt', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(1500)
    v = p.evaluate("() => +document.querySelector('#listBody .ls-grp[data-v]').dataset.v")
    # 1) el «+»: solo colores, nota y estudio
    p.click('#listBody .lv-head .lv-mk'); p.wait_for_timeout(400)
    st = p.evaluate(SHEET)
    check('el «+» abre solo el texto (v61), los colores, «Escribir una nota» y «Agregar a un estudio»', st['open'] and st['mk'] and st['title'] == 'Hechos 24:15' and st['colors'] and st['note'] and st['st']
          and st['txt'] and not st['go'] and not st['acts'] and not st['refs'] and not st['words'], st)
    h = p.evaluate("() => Math.round(document.getElementById('rdSheet').getBoundingClientRect().height)")
    check('…y la hoja es corta', h < 420, h)
    p.screenshot(path=OUT + 'mas.png')
    # 2) deslizar la barrita hacia abajo la cierra (con el dedo)
    x, y = grab_pt(); touch_drag(x, y, 260); p.wait_for_timeout(400)
    st = p.evaluate(SHEET)
    check('deslizar la barrita hacia abajo cierra la hoja', not st['open'] and st['tf'] == '', st)
    # 3) tocar el versículo: la hoja completa (como antes)
    p.click('#listBody .lv-head .lv-vt'); p.wait_for_timeout(500)
    st = p.evaluate(SHEET)
    check('tocar el versículo abre la hoja completa', st['open'] and not st['mk'] and st['txt'] and st['acts'] and st['colors'] and st['words'], st)
    # 4) un deslizamiento corto y lento: regresa
    x, y = grab_pt(); touch_drag(x, y, 50, steps=10, pause=40); p.wait_for_timeout(400)
    st = p.evaluate(SHEET)
    check('un deslizamiento corto y lento no la cierra: regresa a su lugar', st['open'] and st['tf'] == '', st)
    # 5) un tirón rápido (corto) sí la cierra
    x, y = grab_pt(); touch_drag(x, y, 60, steps=3, pause=8); p.wait_for_timeout(400)
    st = p.evaluate(SHEET)
    check('un tirón rápido hacia abajo la cierra', not st['open'], st)
    # 6) el encabezado queda fijo al desplazar la hoja, y desde ahí también se desliza
    p.set_viewport_size({'width': 390, 'height': 560}); p.wait_for_timeout(400)      # una pantalla más baja: la hoja se desplaza
    p.click('#listBody .lv-head .lv-vt'); p.wait_for_timeout(500)
    p.evaluate("() => { const d = document.getElementById('rdSheet'); d.scrollTop = d.scrollHeight; }"); p.wait_for_timeout(300)
    r = p.evaluate("() => { const d = document.getElementById('rdSheet'), t = d.querySelector('.rds-top').getBoundingClientRect(), dr = d.getBoundingClientRect(); return [d.scrollTop > 100, Math.round(t.top - dr.top), d.classList.contains('scrolled'), !!document.elementFromPoint(dr.left + dr.width / 2, t.top + t.height / 2).closest('.rds-top')]; }")
    check('al desplazar la hoja, la barrita, el título y «×» quedan fijos arriba (con una línea debajo)', r[0] and abs(r[1]) <= 1 and r[2] and r[3], r)
    p.screenshot(path=OUT + 'fijo.png')
    t = p.evaluate("() => { const r = document.getElementById('rdsTitle').getBoundingClientRect(); return [r.left + 30, r.top + r.height / 2]; }")
    p.mouse.move(t[0], t[1]); p.mouse.down();
    for i in range(1, 11): p.mouse.move(t[0], t[1] + 22 * i); p.wait_for_timeout(16)
    p.mouse.up(); p.wait_for_timeout(400)
    check('con el ratón, arrastrar el título hacia abajo también la cierra', not p.evaluate("document.getElementById('rdSheet').open"))
    p.set_viewport_size({'width': 390, 'height': 844}); p.wait_for_timeout(400)
    # 7) «×» sigue siendo botón: arrastrar desde él no mueve la hoja; tocarlo la cierra
    p.click('#listBody .lv-head .lv-vt'); p.wait_for_timeout(500)
    bx = p.locator('#rdsClose').bounding_box()
    touch_drag(bx['x'] + bx['width'] / 2, bx['y'] + bx['height'] / 2, 200); p.wait_for_timeout(400)
    st = p.evaluate(SHEET)
    check('arrastrar desde «×» no mueve la hoja', st['open'] and st['tf'] == '', st)
    p.tap('#rdsClose'); p.wait_for_timeout(300)
    check('…y tocar «×» la cierra, como siempre', not p.evaluate("document.getElementById('rdSheet').open"))
    # 8) la nota: también solo lo tuyo, y con el teclado abierto el campo no queda debajo del encabezado
    p.click('#listBody .lv-head .lv-mk'); p.wait_for_timeout(300)
    p.click('#rdsNoteBtn'); p.wait_for_timeout(200); p.keyboard.type('Nota para probar'); p.wait_for_timeout(700)
    p.click('#rdsClose'); p.wait_for_timeout(400)
    p.click('#listBody .lv-ntp .lv-note'); p.wait_for_timeout(400)
    st = p.evaluate(SHEET)
    check('tocar la nota (debajo del versículo) abre solo lo tuyo, con la nota lista para cambiarla', st['open'] and st['mk'] and p.evaluate("document.activeElement && document.activeElement.id") == 'rdsNote', st)
    p.set_viewport_size({'width': 390, 'height': 430}); p.wait_for_timeout(600)       # el teclado abierto
    r = p.evaluate("() => { const n = document.getElementById('rdsNote').getBoundingClientRect(), t = document.querySelector('#rdSheet .rds-top').getBoundingClientRect(); return [Math.round(n.top), Math.round(t.bottom), Math.round(n.bottom), innerHeight]; }")
    check('con el teclado abierto, el campo de la nota se ve (no queda debajo del encabezado)', r[0] >= r[1] - 1 and r[0] < r[3], r)
    p.screenshot(path=OUT + 'teclado.png')
    p.set_viewport_size({'width': 390, 'height': 844}); p.wait_for_timeout(400)
    p.click('#rdsClose'); p.wait_for_timeout(300)
    # 9) Lectura: el ✎ abre solo lo tuyo; el versículo, la hoja completa
    p.click('#modeSeg [data-mode="lectura"]'); p.wait_for_timeout(1200)
    p.click('#listBody .rd-nt'); p.wait_for_timeout(300); p.click('#listBody .rd-ntp .rd-note'); p.wait_for_timeout(400)   # v67: el ✎ muestra la nota; tocarla la cambia
    st = p.evaluate(SHEET)
    check('Lectura: tocar su nota (la muestra el ✎) abre solo lo tuyo, con la nota', st['open'] and st['mk'] and p.evaluate("document.activeElement && document.activeElement.id") == 'rdsNote', st)
    p.click('#rdsClose'); p.wait_for_timeout(300)
    p.click('#listBody .rd-v[data-v="%d"] .rd-n' % v); p.wait_for_timeout(400)
    st = p.evaluate(SHEET)
    check('Lectura: tocar el versículo abre la hoja completa', st['open'] and not st['mk'] and st['txt'] and st['acts'], st)
    x, y = grab_pt(); touch_drag(x, y, 300); p.wait_for_timeout(400)
    check('Lectura: deslizar la barrita la cierra', not p.evaluate("document.getElementById('rdSheet').open"))
    # 10) «Mis notas y marcadores»: tocar una nota abre solo lo tuyo
    p.click('#tabbar .tab[data-tab="mk"]'); p.wait_for_timeout(500)   # (v82: ya no en ⋮)
    p.click('#mkUl .mkl-nt'); p.wait_for_timeout(400)
    st = p.evaluate(SHEET)
    check('en «Mis notas y marcadores», tocar una nota abre solo lo tuyo', st['open'] and st['mk'], st)
    c.close()
    check('sin errores en la consola', not errs, errs[:3])
    b.close()
print('FALLAS:', len(fails), fails)
