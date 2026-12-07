"""v46: la versión tiene su propio botón junto a «Aa» y muestra la versión elegida; «Aa» queda solo para el tamaño.
v84: la versión, en la configuración (el engrane de abajo) y en el menú ⋮."""
import sys
sys.path.insert(0, '.')
from fontpeek import ctx
from fontpeek import cfg_open, cfg_close, set_ver, set_size, set_wj, cur_ver, cur_size   # v84: la configuración (el engrane de abajo)
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots46/'
import os; os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:400] if info else ''))
    if not cond: fails.append(name)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def newpage(w=412, h=915, mode='estudio'):
        c = ctx(b, viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=w < 700, has_touch=w < 700)
        c.add_init_script("try { localStorage.setItem('conexiones-biblia-modo', '%s'); } catch (e) {}" % mode)
        p = c.new_page(); p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)   # (v84: la configuración carga el botón de Google; aquí no hay internet)
        return p
    p = newpage(); p.goto(base + '#juan-3:16'); p.wait_for_selector('#listBody .ls-grp .ls-vt', timeout=60000); p.wait_for_timeout(600)
    # v84: la versión ya no tiene botón arriba: está en la configuración (el engrane de abajo) y en el menú ⋮
    check('arriba ya no hay botón de la versión ni «Aa» (v84)', not p.evaluate("!!document.querySelector('#verBtn, #sizeBtn, #verMenu, #sizeMenu')"))
    cfg_open(p)
    st = p.evaluate("[...document.querySelectorAll('#cfgVer input')].map(x => [x.value, String(x.checked)])")
    check('la configuración: las 3 versiones, con la actual marcada', st == [['rv', 'true'], ['bes', 'false'], ['ambas', 'false']], st)
    p.screenshot(path=OUT + 'menu.png', clip={'x': 0, 'y': 0, 'width': 412, 'height': 915})
    p.click('#cfgVer label:has(input[value="bes"])'); p.wait_for_timeout(1500)
    cfg_close(p)
    st = p.evaluate("""[document.querySelector('.lv-vt').textContent.includes('que dio a su Hijo único'),
        localStorage.getItem('conexiones-biblia-traduccion'), document.querySelector('#lsMenu [data-ver=bes]').getAttribute('aria-checked')]""")
    check('«Español Sencillo»: el texto cambia y se guarda (también marcado en ⋮)', st == [True, 'bes', 'true'] and cur_ver(p) == 'bes', st)
    p.click('#lsMenuBtn'); p.click('#lsMenu [data-ver="ambas"]'); p.wait_for_timeout(1200)
    check('desde el menú ⋮ «Las dos»: la configuración también dice «Las dos»', cur_ver(p) == 'ambas', cur_ver(p))
    p.reload(); p.wait_for_selector('#listBody .ls-grp .ls-vt', timeout=60000); p.wait_for_timeout(600)
    check('al volver a abrir la página, sigue en «Las dos»', cur_ver(p) == 'ambas' and p.evaluate("document.querySelector('#lsMenu [data-ver=ambas]').getAttribute('aria-checked')") == 'true')
    # con teclado: las flechas cambian de versión
    cfg_open(p); p.focus('#cfgVer input:checked'); p.keyboard.press('ArrowUp'); p.wait_for_timeout(1200)
    check('teclado: con las flechas, la versión anterior («Español Sencillo»)', cur_ver(p) == 'bes' and p.evaluate("document.activeElement.value") == 'bes', cur_ver(p))
    p.keyboard.press('ArrowUp'); p.wait_for_timeout(1000)
    check('…y otra vez, la RV1909', cur_ver(p) == 'rv')
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    check('Esc cierra la configuración', not p.evaluate("document.getElementById('acctDlg').open"))
    # la nota de la búsqueda ya no manda a «Aa»
    p.goto(base + '#buscar=xyzzyq'); p.wait_for_function("document.getElementById('lsSub').textContent.length > 0 && !/Cargando/.test(document.getElementById('lsSub').textContent)", timeout=60000); p.wait_for_timeout(300)
    note = p.inner_text('#listBody')
    check('la nota de una búsqueda sin resultados manda a la configuración (v84)', 'en la configuración (el engrane, abajo a la derecha)' in note and '«Aa»' not in note and 'botón de la versión' not in note, note[:200])
    p.context.close()
    # pantallas angostas: cabe todo y la configuración queda dentro de la pantalla
    for w in (320, 360):
        q = newpage(w, 700)
        q.goto(base + '#juan-3:16'); q.wait_for_selector('#listBody .ls-grp', timeout=60000); q.wait_for_timeout(500)
        cfg_open(q)
        st = q.evaluate("""[document.documentElement.scrollWidth, [...document.querySelectorAll('#modeSeg button')].every(x => x.scrollWidth <= x.clientWidth + 1),
            (r => [Math.round(r.left), Math.round(r.right)])(document.getElementById('cfgVer').getBoundingClientRect()), [...document.querySelectorAll('#cfgVer label')].every(x => x.scrollWidth <= x.clientWidth + 1)]""")
        check(f'{w} px: sin desbordes y la versión, en la configuración, dentro de la pantalla', st[0] == w and st[1] and st[2][0] >= 0 and st[2][1] <= w and st[3], st)
        q.screenshot(path=OUT + f'menu_{w}.png')
        q.context.close()
    # Lectura: lo mismo
    r = newpage(mode='lectura'); r.goto(base + '#salmos-23'); r.wait_for_selector('#listBody .rd-v', timeout=60000); r.wait_for_timeout(500)
    set_ver(r, 'ambas'); r.wait_for_function("document.querySelectorAll('.rd-col').length === 2", timeout=30000)
    check('en Lectura, «Las dos» desde la configuración: las dos columnas', cur_ver(r) == 'ambas')
    set_ver(r, 'rv'); r.wait_for_timeout(600)
    check('sin errores en la consola', not errs, errs[:3])
    b.close()
print('FALLAS:', len(fails), fails)
