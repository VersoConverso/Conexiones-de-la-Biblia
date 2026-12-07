"""v67: en Lectura, el ✎ muestra u oculta la nota ahí mismo (tocarla la cambia, × la oculta) y la hoja del versículo
ya no la repite; con un menú abierto, tocar fuera de él solo lo cierra (no abre nada, no sigue enlaces, no pone el cursor)."""
import sys, os, json
sys.path.insert(0, '.'); sys.path.insert(0, './rojo')
from fontpeek import ctx
from fontpeek import cfg_open, cfg_close, set_ver, set_size, set_wj, cur_ver, cur_size   # v84: la configuración (el engrane de abajo)
import vref
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots67/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:400] if info != '' else ''))
    if not cond: fails.append(name)
A23, A25 = vref.parse_usfm_ref('ACT 24:23'), vref.parse_usfm_ref('ACT 24:25')
NOTE = 'Félix tuvo miedo, pero no se arrepintió.\nSegundo renglón de la nota.'
NT = """(v) => { const sp = document.querySelector('.rd-col .rd-v[data-v="' + v + '"]'), a = sp && sp.querySelector('.rd-nt'), b = document.querySelector('.rd-ntp[data-v="' + v + '"]'), d = document.getElementById('rdSheet');
  return { pen: !!a, exp: a && a.getAttribute('aria-expanded'), box: !!b, txt: b && b.querySelector('.lv-nt').textContent, after: !!b && sp.nextElementSibling === b,
    inV: !!(sp && sp.querySelector('.rd-ntp')), sheet: d.open, mk: d.classList.contains('mk-only'), ta: !document.getElementById('rdsNote').hidden,
    nbtn: !document.getElementById('rdsNoteBtn').hidden && document.querySelector('#rdsNoteBtn span').textContent, foc: document.activeElement && (document.activeElement.id || document.activeElement.className) }; }"""
SHEET = "() => document.getElementById('rdSheet').open"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    c = ctx(b, ver='bes', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    c.add_init_script("try { if (!sessionStorage.getItem('m')) { sessionStorage.setItem('m', 1); localStorage.setItem('conexiones-biblia-modo', 'lectura'); localStorage.setItem('conexiones-biblia-notas', JSON.stringify({ %d: { c: 'amarillo', n: %s, t: 1 } })); } } catch (e) {}" % (A25, json.dumps(NOTE)))
    p = c.new_page(); watch(p)
    p.goto(base + '#hechos-24'); p.wait_for_selector('.rd-v[data-v="%d"] .rd-nt' % A25, timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(800)
    p.evaluate("(v) => document.querySelector('.rd-v[data-v=\"' + v + '\"]').scrollIntoView({ block: 'center' })", A25); p.wait_for_timeout(300)
    s0 = p.evaluate(NT, A25)
    check('al principio: el ✎, sin la nota abierta', s0['pen'] and s0['exp'] == 'false' and not s0['box'], s0)
    p.tap('.rd-v[data-v="%d"] .rd-nt' % A25); p.wait_for_timeout(400)
    s1 = p.evaluate(NT, A25)
    check('tocar el ✎ muestra la nota ahí mismo, debajo del versículo (sin abrir la hoja ni el teclado)', s1['box'] and s1['after'] and not s1['inV'] and s1['txt'] == NOTE and s1['exp'] == 'true' and not s1['sheet'], s1)
    box = p.evaluate("(v) => { const r = document.querySelector('.rd-ntp[data-v=\"' + v + '\"]').getBoundingClientRect(), s = document.querySelector('.rd-v[data-v=\"' + v + '\"]').getClientRects(); return [r.top, r.height, s[s.length - 1].bottom, getComputedStyle(document.querySelector('.rd-ntp .lv-nt')).whiteSpace]; }", A25)
    check('…la nota completa, con sus renglones, justo debajo', box[0] >= box[2] - 2 and box[1] > 40 and box[3] == 'pre-wrap', box)
    p.screenshot(path=OUT + 'nota_lectura.png')
    p.tap('.rd-v[data-v="%d"] .rd-nt' % A25); p.wait_for_timeout(300)
    s2 = p.evaluate(NT, A25)
    check('tocar el ✎ otra vez la oculta', not s2['box'] and s2['exp'] == 'false' and not s2['sheet'], s2)
    p.tap('.rd-v[data-v="%d"] .rd-nt' % A25); p.wait_for_timeout(300)
    p.tap('.rd-ntp .rd-npx'); p.wait_for_timeout(300)
    s3 = p.evaluate(NT, A25)
    check('su × también la oculta', not s3['box'] and not s3['sheet'] and s3['exp'] == 'false', s3)
    p.tap('.rd-v[data-v="%d"] .rd-nt' % A25); p.wait_for_timeout(300)
    p.tap('.rd-ntp .rd-note'); p.wait_for_timeout(500)
    s4 = p.evaluate(NT, A25)
    check('tocar la nota abre la hoja corta para cambiarla', s4['sheet'] and s4['mk'] and s4['ta'], s4)
    p.keyboard.type(' Editada.'); p.wait_for_timeout(700)
    p.click('#rdsClose'); p.wait_for_timeout(400)
    s5 = p.evaluate(NT, A25)
    check('…y al cerrarla, la nota de abajo ya está cambiada', s5['box'] and s5['txt'] == NOTE + ' Editada.', s5)
    # con la nota a la vista, la hoja del versículo no la repite
    p.tap('.rd-v[data-v="%d"] .rd-n' % A25); p.wait_for_timeout(500)
    s6 = p.evaluate(NT, A25)
    check('con la nota a la vista, la hoja del versículo solo dice «Editar la nota»', s6['sheet'] and not s6['mk'] and not s6['ta'] and s6['nbtn'] == 'Editar la nota', s6)
    p.screenshot(path=OUT + 'hoja_sin_repetir.png')
    p.click('#rdsClose'); p.wait_for_timeout(300)
    # se queda abierta al redibujar (cambiar el tamaño de letra)
    set_size(p, 'l'); p.wait_for_timeout(400)   # v84: en la configuración
    s7 = p.evaluate(NT, A25)
    check('sigue a la vista al cambiar el tamaño de letra', s7['box'] and s7['exp'] == 'true', s7)
    set_size(p, 'm'); p.wait_for_timeout(300)

    # ---- menús: tocar fuera solo los cierra ----
    def menu_open(btn, menu):
        p.tap(btn); p.wait_for_timeout(250)
        return p.evaluate("(m) => !document.getElementById(m).hidden", menu)
    vis = lambda q: p.evaluate("(q) => { const e = document.querySelector(q); if (!e) return false; const r = e.getBoundingClientRect(); return r.bottom > 0 && r.top < innerHeight; }", q)
    p.evaluate("(v) => document.querySelector('.rd-v[data-v=\"' + v + '\"]').scrollIntoView({ block: 'center' })", A23); p.wait_for_timeout(300)
    ok = menu_open('#lsMenuBtn', 'lsMenu') if vis('#lsMenuBtn') else menu_open('#rdMenuBtn', 'lsMenu')
    check('se abre el menú ⋮', ok)
    p.tap('.rd-v[data-v="%d"] .rd-n' % A23); p.wait_for_timeout(500)
    st = p.evaluate("() => ({ menu: !document.getElementById('lsMenu').hidden, sheet: document.getElementById('rdSheet').open })")
    check('con el menú ⋮ abierto, tocar un versículo solo cierra el menú (no abre su hoja)', not st['menu'] and not st['sheet'], st)
    p.tap('.rd-v[data-v="%d"] .rd-n' % A23); p.wait_for_timeout(500)
    check('…y el toque siguiente ya funciona como siempre', p.evaluate(SHEET))
    p.click('#rdsClose'); p.wait_for_timeout(300)
    p.evaluate("() => scrollTo(0, 0)"); p.wait_for_timeout(300)
    # v84: «Aa» y la versión ya no tienen menú arriba (están en la configuración): lo mismo, con el menú ⋮
    check('se abre el menú ⋮', menu_open('#lsMenuBtn', 'lsMenu'))
    p.tap('#jump', position={'x': 24, 'y': 20}); p.wait_for_timeout(400)
    st = p.evaluate("() => ({ menu: !document.getElementById('lsMenu').hidden, foc: document.activeElement && document.activeElement.id })")
    check('con ⋮ abierto, tocar el buscador solo cierra el menú (sin cursor ni teclado)', not st['menu'] and st['foc'] != 'jump', st)
    check('se abre otra vez', menu_open('#lsMenuBtn', 'lsMenu'))
    p.tap('#lsTitle'); p.wait_for_timeout(500)         # (v81: el título del pasaje abre los libros)
    st = p.evaluate("() => ({ menu: !document.getElementById('lsMenu').hidden, lectura: document.body.classList.contains('rd-on'), libros: document.getElementById('pkDlg').open })")
    check('con ⋮ abierto, tocar el título solo cierra el menú (no abre los libros; sigue en Lectura)', not st['menu'] and st['lectura'] and not st['libros'], st)
    menu_open('#lsMenuBtn', 'lsMenu')
    p.tap('#lsMenuBtn'); p.wait_for_timeout(300)
    check('tocar otra vez ⋮ lo cierra (y no lo vuelve a abrir)', p.evaluate("() => document.getElementById('lsMenu').hidden"))
    menu_open('#lsMenuBtn', 'lsMenu')
    p.tap('#lsMenu [data-ver="bes"]'); p.wait_for_timeout(1200)
    st = p.evaluate("() => [localStorage.getItem('conexiones-biblia-traduccion'), document.querySelector('#lsMenu [data-ver=bes]').getAttribute('aria-checked')]")
    check('dentro del menú, las opciones funcionan igual', st == ['bes', 'true'], st)
    p.evaluate("() => { const m = document.getElementById('lsMenu'); if (m.hidden) document.getElementById('lsMenuBtn').click(); document.querySelector('#lsMenu [data-ver=\"rv\"]').click(); }"); p.wait_for_timeout(600)
    c.close()

    # ---- con ratón (computadora): un enlace de la lista no se sigue ----
    c = ctx(b, ver='rv', viewport={'width': 1200, 'height': 900})
    c.add_init_script("try { if (!sessionStorage.getItem('i')) { sessionStorage.setItem('i', 1); localStorage.setItem('conexiones-biblia-modo', 'estudio'); } } catch (e) {}")
    p = c.new_page(); watch(p)
    p.goto(base + '#juan-3:16'); p.wait_for_selector('#listBody a.lv-go', timeout=60000); p.wait_for_timeout(1000)
    p.click('#lsMenuBtn'); p.wait_for_timeout(250)
    h0 = p.evaluate("() => location.hash")
    p.click('#listBody a.lv-go'); p.wait_for_timeout(600)
    st = p.evaluate("() => ({ menu: !document.getElementById('lsMenu').hidden, sheet: document.getElementById('rdSheet').open, hash: location.hash })")
    check('con ratón: con el menú abierto, un clic en una cita solo cierra el menú', not st['menu'] and not st['sheet'] and st['hash'] == h0, st)
    p.click('#listBody a.lv-go'); p.wait_for_timeout(600)
    check('…y el clic siguiente abre su hoja, como siempre', p.evaluate(SHEET))
    c.close()
    check('sin errores en la consola', not errs, errs)
    b.close()
print('FALLAS:', fails if fails else 'ninguna')
