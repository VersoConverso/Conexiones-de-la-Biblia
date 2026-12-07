"""v61: la hoja corta (el «+») muestra el texto arriba de los colores; el texto se tiñe del color elegido."""
import sys, os
sys.path.insert(0, '.')
from fontpeek import ctx
from fontpeek import cfg_open, cfg_close, set_ver, set_size, set_wj, cur_ver, cur_size   # v84: la configuración (el engrane de abajo)
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots61/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:400] if info != '' else ''))
    if not cond: fails.append(name)
ST = """() => { const d = document.getElementById('rdSheet'), tx = document.getElementById('rdsTxt'), ps = [...tx.querySelectorAll('.rds-tx')], mk = document.getElementById('rdsMk');
  const vis = !tx.hidden && getComputedStyle(tx).display !== 'none' && tx.getBoundingClientRect().height > 0;
  return { open: d.open, mk: d.classList.contains('mk-only'), txt: vis ? tx.textContent : '', above: vis && tx.getBoundingClientRect().bottom <= mk.getBoundingClientRect().top,
    tint: tx.dataset.mk || '', bgs: ps.map((p) => getComputedStyle(p).backgroundColor), pressed: [...mk.querySelectorAll('[aria-pressed="true"]')].map((b) => b.dataset.mk) }; }"""
HEADBG = "() => getComputedStyle(document.querySelector('#listBody .lv-head .lv-vt')).backgroundColor"
NONE = 'rgba(0, 0, 0, 0)'
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    c = ctx(b, ver='bes', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    c.add_init_script("try { if (!sessionStorage.getItem('i')) { sessionStorage.setItem('i', 1); localStorage.setItem('conexiones-biblia-modo', 'estudio'); } } catch (e) {}")
    p = c.new_page(); watch(p)
    p.goto(base + '#hechos-24:26'); p.wait_for_selector('#listBody .lv-head .lv-vt', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(1500)
    p.click('#listBody .lv-head .lv-mk'); p.wait_for_timeout(400)
    st = p.evaluate(ST)
    check('el «+»: la hoja corta muestra el texto del versículo arriba de los colores, sin teñir', st['open'] and st['mk'] and st['txt'].startswith('Al mismo tiempo') and st['above'] and st['tint'] == '' and st['bgs'] == [NONE], st)
    p.screenshot(path=OUT + 'sin_color.png')
    p.click('#rdsMk [data-mk="amarillo"]'); p.wait_for_timeout(300)
    st = p.evaluate(ST); hb = p.evaluate(HEADBG)
    check('al elegir amarillo, el texto de la hoja se tiñe igual que el versículo en la página', st['tint'] == 'amarillo' and st['bgs'][0] == hb and hb != NONE and st['pressed'] == ['amarillo'], [st['bgs'], hb])
    p.screenshot(path=OUT + 'amarillo.png')
    p.click('#rdsMk [data-mk="azul"]'); p.wait_for_timeout(300)
    st = p.evaluate(ST); hb = p.evaluate(HEADBG)
    check('al cambiar a azul, cambia el tinte', st['tint'] == 'azul' and st['bgs'][0] == hb and st['pressed'] == ['azul'], [st['bgs'], hb])
    p.screenshot(path=OUT + 'azul.png')
    p.click('#rdsMk [data-mk="azul"]'); p.wait_for_timeout(300)
    st = p.evaluate(ST)
    check('tocar el mismo color lo quita, y el texto queda sin teñir', st['tint'] == '' and st['bgs'] == [NONE] and st['pressed'] == [], st)
    p.click('#rdsMk [data-mk="verde"]'); p.wait_for_timeout(300); p.click('#rdsMkNone'); p.wait_for_timeout(300)
    st = p.evaluate(ST)
    check('«⊘» también lo quita', st['tint'] == '' and st['bgs'] == [NONE], st)
    p.click('#rdsMk [data-mk="rosa"]'); p.wait_for_timeout(300)
    p.click('#rdsClose'); p.wait_for_timeout(300)
    # la hoja completa: también teñido
    p.click('#listBody .lv-head .lv-vt'); p.wait_for_timeout(400)
    st = p.evaluate(ST)
    check('la hoja completa (tocar el versículo) también muestra el texto teñido', st['open'] and not st['mk'] and st['tint'] == 'rosa' and st['bgs'][0] != NONE, st)
    p.click('#rdsClose'); p.wait_for_timeout(300)
    # con el teclado abierto: la nota sigue a la vista
    p.click('#listBody .lv-head .lv-mk'); p.wait_for_timeout(300)
    p.click('#rdsNoteBtn'); p.wait_for_timeout(200)
    p.set_viewport_size({'width': 390, 'height': 430}); p.wait_for_timeout(700)
    r = p.evaluate("() => { const n = document.getElementById('rdsNote').getBoundingClientRect(), t = document.querySelector('#rdSheet .rds-top').getBoundingClientRect(); return [Math.round(n.top), Math.round(t.bottom), Math.round(n.bottom), innerHeight, document.activeElement.id]; }")
    check('con el teclado abierto, el campo de la nota se ve (el texto sube debajo del encabezado)', r[4] == 'rdsNote' and r[0] >= r[1] - 1 and r[0] < r[3], r)
    p.screenshot(path=OUT + 'teclado.png')
    p.keyboard.type('Nota de prueba'); p.wait_for_timeout(600)
    p.set_viewport_size({'width': 390, 'height': 844}); p.wait_for_timeout(400)
    p.click('#rdsClose'); p.wait_for_timeout(300)
    # «Las dos»: los dos textos, teñidos
    set_ver(p, 'ambas'); p.wait_for_timeout(1300)   # v84: en la configuración
    p.click('#listBody .lv-head .lv-mk'); p.wait_for_timeout(400)
    st = p.evaluate(ST)
    check('con «Las dos»: los dos textos arriba de los colores, los dos teñidos', len(st['bgs']) == 2 and all(x != NONE for x in st['bgs']) and st['above'], st)
    p.screenshot(path=OUT + 'las_dos.png')
    p.click('#rdsClose'); p.wait_for_timeout(300)
    # Lectura: el ✎ (hoja corta) con el texto teñido
    p.click('#modeSeg [data-mode="lectura"]'); p.wait_for_timeout(1200)
    p.click('#listBody .rd-nt'); p.wait_for_timeout(300); p.click('#listBody .rd-ntp .rd-note'); p.wait_for_timeout(400)   # v67: el ✎ muestra la nota; tocarla la cambia
    st = p.evaluate(ST)
    check('Lectura: tocar su nota abre la hoja corta con el texto teñido', st['open'] and st['mk'] and st['tint'] == 'rosa' and st['txt'] and st['above'], st)
    p.click('#rdsClose'); p.wait_for_timeout(300)
    c.close()
    check('sin errores en la consola', not errs, errs[:3])
    b.close()
print('FALLAS:', len(fails), fails)
