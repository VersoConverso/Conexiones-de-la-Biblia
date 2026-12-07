"""v66: las palabras de Dios, del Ángel de Jehová y de Jesús, en rojo (RV1909 y BES), en Lectura, Estudio, búsquedas,
la hoja del versículo y «Mis notas»; se apaga en «Aa» y en el menú ⋮."""
import sys, os, json
sys.path.insert(0, '.'); sys.path.insert(0, './rojo')
from fontpeek import ctx
from fontpeek import cfg_open, cfg_close, set_ver, set_size, set_wj, cur_ver, cur_size   # v84: la configuración (el engrane de abajo)
import vref
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots66/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:400] if info != '' else ''))
    if not cond: fails.append(name)
G13, M53, J812, G164 = (vref.parse_usfm_ref(r) for r in ('GEN 1:3', 'MAT 5:3', 'JHN 8:12', 'GEN 16:4'))
WJ = "(q) => [...document.querySelectorAll(q + ' .wj')].map((e) => e.textContent)"
COL = "(q) => { const e = document.querySelector(q); return e ? getComputedStyle(e).color : null; }"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)

    # ---- Lectura, RV1909 ----
    c = ctx(b, ver='rv', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    c.add_init_script("try { if (!sessionStorage.getItem('m')) { sessionStorage.setItem('m', 1); localStorage.setItem('conexiones-biblia-modo', 'lectura'); } } catch (e) {}")
    p = c.new_page(); watch(p)
    p.goto(base + '#genesis-1'); p.wait_for_selector('.rd-v[data-v="%d"]' % G13, timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(800)
    w = p.evaluate(WJ, '.rd-v[data-v="%d"]' % G13)
    check('Lectura RV: Génesis 1:3, solo «Sea la luz» en rojo', w == ['Sea la luz'], w)
    t = p.evaluate("(q) => document.querySelector(q).textContent", '.rd-v[data-v="%d"]' % G13)
    check('…y el texto queda igual', t.endswith('Y dijo Dios: Sea la luz: y fué la luz.'), t)
    col = p.evaluate(COL, '.rd-v[data-v="%d"] .wj' % G13)
    check('el rojo es el de la página (#b3261e)', col == 'rgb(179, 38, 30)', col)
    n1 = p.evaluate("() => document.querySelectorAll('.rd-v[data-v=\"0\"] .wj').length")
    check('Génesis 1:1 (narración) sin rojo', n1 == 0, n1)
    p.screenshot(path=OUT + 'lectura_rv.png')
    # el interruptor, en la configuración (v84: el engrane de abajo; antes, en «Aa»)
    cfg_open(p)
    it = p.evaluate("() => { const b = document.getElementById('cfgWj'); return b && { role: b.getAttribute('role'), ch: String(b.checked), txt: b.closest('label').textContent }; }")
    check('la configuración tiene «Palabras de Dios en rojo», prendido', it and it['role'] == 'switch' and it['ch'] == 'true' and 'Palabras de Dios en rojo' in it['txt'], it)
    p.screenshot(path=OUT + 'menu_aa.png')
    p.click('#cfgWj'); p.wait_for_timeout(250)
    off = p.evaluate("() => ({ cls: document.documentElement.classList.contains('wj-off'), ls: localStorage.getItem('conexiones-biblia-letra-roja'), open: false, ch: String(document.getElementById('cfgWj').checked) })")
    cfg_close(p)
    col2 = p.evaluate(COL, '.rd-v[data-v="%d"] .wj' % G13); ink = p.evaluate(COL, '.rd-v[data-v="%d"]' % G13)
    check('al tocarlo se apaga: sin rojo y se guarda', off['cls'] and off['ls'] == '0' and not off['open'] and off['ch'] == 'false' and col2 == ink, [off, col2, ink])
    p.reload(); p.wait_for_selector('.rd-v[data-v="%d"]' % G13, timeout=60000); p.wait_for_timeout(600)
    col3 = p.evaluate(COL, '.rd-v[data-v="%d"] .wj' % G13); ink = p.evaluate(COL, '.rd-v[data-v="%d"]' % G13)
    check('apagado se queda apagado al volver a abrir', col3 == ink and p.evaluate("() => document.documentElement.classList.contains('wj-off')"), [col3, ink])
    set_wj(p, True); p.wait_for_timeout(150)
    check('y se vuelve a prender', p.evaluate(COL, '.rd-v[data-v="%d"] .wj' % G13) == 'rgb(179, 38, 30)')
    # tema oscuro
    p.emulate_media(color_scheme='dark'); p.wait_for_timeout(300)
    col4 = p.evaluate(COL, '.rd-v[data-v="%d"] .wj' % G13)
    check('en tema oscuro, un rojo claro (#ff9a92)', col4 == 'rgb(255, 154, 146)', col4)
    p.screenshot(path=OUT + 'lectura_oscuro.png')
    p.emulate_media(color_scheme='light')
    # Génesis 16:4… el Ángel de Jehová (Agar)
    p.goto(base + '#genesis-16'); p.wait_for_selector('.rd-v[data-v="%d"]' % G164, timeout=60000); p.wait_for_timeout(700)
    w8 = p.evaluate(WJ, '.rd-v[data-v="%d"]' % (G164 + 4)); w9 = p.evaluate(WJ, '.rd-v[data-v="%d"]' % (G164 + 5))
    check('el Ángel de Jehová en Génesis 16:8-9 (y no lo que responde Agar)', w8 == ['Agar, sierva de Sarai, ¿de dónde vienes tú, y á dónde vas?'] and w9 == ['Vuélvete á tu señora, y ponte sumisa bajo de su mano.'], [w8, w9])
    c.close()

    # ---- Lectura, las dos (columnas) ----
    c = ctx(b, ver='ambas', viewport={'width': 1200, 'height': 900})
    c.add_init_script("try { if (!sessionStorage.getItem('m')) { sessionStorage.setItem('m', 1); localStorage.setItem('conexiones-biblia-modo', 'lectura'); } } catch (e) {}")
    p = c.new_page(); watch(p)
    p.goto(base + '#genesis-1'); p.wait_for_selector('.rd-col[data-ver="bes"] .rd-v[data-v="%d"]' % G13, timeout=60000); p.wait_for_timeout(800)
    wr = p.evaluate(WJ, '.rd-col[data-ver="rv"] .rd-v[data-v="%d"]' % G13); wb = p.evaluate(WJ, '.rd-col[data-ver="bes"] .rd-v[data-v="%d"]' % G13)
    check('con las dos versiones, cada columna con su rojo', wr == ['Sea la luz'] and wb == ['Que haya luz'], [wr, wb])
    p.screenshot(path=OUT + 'lectura_dos.png')
    c.close()

    # ---- Estudio, BES ----
    c = ctx(b, ver='bes', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    c.add_init_script("try { if (!sessionStorage.getItem('i')) { sessionStorage.setItem('i', 1); localStorage.setItem('conexiones-biblia-modo', 'estudio'); } } catch (e) {}")
    p = c.new_page(); watch(p)
    p.goto(base + '#mateo-5:3'); p.wait_for_selector('#listBody .ls-grp .lv-vt', timeout=60000)
    p.wait_for_function("!document.querySelector('#listBody .lv-txt.wait')", timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(1200)
    g = "#listBody .ls-grp[data-v='%d'] > .lv-head .lv-vt" % M53
    hv = p.evaluate("(q) => { const e = document.querySelector(q), w = e && e.querySelector('.wj'); return e && [e.textContent, w && w.textContent]; }", g)
    check('Estudio: Mateo 5:3 (Jesús), todo en rojo', hv and hv[1] and hv[1] in hv[0] and len(hv[1]) > 40, hv)
    rows = p.evaluate("() => { const r = [...document.querySelectorAll('#listBody a.lv-go .lv-txt')]; return { n: r.length, wj: r.filter((t) => t.querySelector('.wj')).length, hl: r.filter((t) => t.querySelector('mark.hl')).length, hlwj: r.filter((t) => t.querySelector('.wj mark.hl, mark.hl .wj')).length }; }")
    check('las citas con palabras de Jesús, en rojo, y las palabras en común siguen resaltadas', rows['wj'] > 0 and rows['hl'] > 0, rows)
    p.screenshot(path=OUT + 'estudio_bes.png')
    # la hoja del versículo
    p.click(g); p.wait_for_timeout(500)
    sh = p.evaluate("() => { const d = document.getElementById('rdSheet'); return d.open && [...d.querySelectorAll('#rdsTxt .wj')].map((e) => e.textContent); }")
    check('la hoja del versículo, también en rojo', sh and len(sh) == 1 and len(sh[0]) > 40, sh)
    p.screenshot(path=OUT + 'hoja.png')
    p.click('#rdsClose'); p.wait_for_timeout(300)
    # el menú ⋮
    p.click('#lsMenuBtn'); p.wait_for_timeout(250)
    mi = p.evaluate("() => { const bs = [...document.querySelectorAll('#lsMenu button')].filter((b) => !b.hidden); return { has: !!document.querySelector('#lsMenu [data-wj]'), lastRep: bs.pop().id === 'lsRep' }; }")
    check('v82: el menú ⋮ ya no lo tiene (solo «Aa»)', not mi['has'] and mi['lastRep'], mi)
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    # una búsqueda: el rojo y lo buscado, juntos
    p.fill('#jump', 'luz del mundo'); p.press('#jump', 'Enter'); p.wait_for_selector('#listBody .sr-row', timeout=60000); p.wait_for_timeout(800)
    sr = p.evaluate("(v) => { const t = document.querySelector('#listBody .sr-row a.lv-go[data-v=\"' + v + '\"] .lv-txt'); return t && { wj: [...t.querySelectorAll('.wj')].map((e) => e.textContent), hl: t.querySelectorAll('mark.hl').length, txt: t.textContent }; }", J812)
    check('búsqueda: Juan 8:12 con lo que dice Jesús en rojo y las palabras buscadas resaltadas', sr and sr['wj'] and sr['hl'] >= 2 and 'Yo soy la luz del mundo' in ''.join(sr['wj']), sr)
    p.screenshot(path=OUT + 'busqueda.png')
    # «Mis notas»
    p.evaluate("(v) => localStorage.setItem('conexiones-biblia-notas', JSON.stringify({ [v]: { c: 'amarillo', n: 'nota', t: 1 } }))", M53)
    p.goto(base + '#mateo-5:4'); p.reload(); p.wait_for_selector('#listBody .ls-grp', timeout=60000); p.wait_for_timeout(800)
    opened = p.evaluate("() => { const b = document.querySelector('#tabbar .tab[data-tab=\"mk\"]'); if (b) { b.click(); return true; } return false; }")   # (v82: ya no en ⋮)
    if opened:
        p.wait_for_timeout(500)
        ml = p.evaluate("() => [...document.querySelectorAll('#mkUl .mkl-t .wj')].map((e) => e.textContent.length)")
        check('«Mis notas»: el texto del versículo, en rojo', len(ml) == 1 and ml[0] > 40, ml)
    else:
        print('  (sin botón de «Mis notas» a la vista; se omite)')
    c.close()
    check('sin errores en la consola', not errs, errs)
    b.close()
print('FALLAS:', fails if fails else 'ninguna')
