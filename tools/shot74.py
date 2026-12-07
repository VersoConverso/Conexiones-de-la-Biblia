"""v74: letras rojas (BES: Apocalipsis 1:11 y diez de los profetas); Memorizar: «Editar el texto del pasaje», la velocidad al
escuchar; pantalla completa sin la del navegador y con los controles que se esconden (rayita para traerlos)."""
import sys, os, json, re, time
sys.path.insert(0, '.'); sys.path.insert(0, './rojo')
from fontpeek import ctx
import vref
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots74/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:500] if info != '' else ''))
    if not cond: fails.append(name)
MOCK = re.search(r"MOCK = r'''(.*?)'''", open('./shot41.py', encoding='utf-8').read(), re.S).group(1)
R = vref.parse_usfm_ref
AP111, ZAC83, J316 = R('REV 1:11'), R('ZEC 8:3'), R('JHN 3:16')
WJ = "(v) => { const e = document.querySelector('.rd-v[data-v=\"' + v + '\"]'); const w = [...e.querySelectorAll('.wj')].map((x) => x.textContent).join('|'); const all = e.textContent; return [w, all]; }"
ST = """() => { const d = document.getElementById('mzDlg'), r = d.getBoundingClientRect(), op = (id) => parseFloat(getComputedStyle(document.getElementById(id)).opacity), wk = document.getElementById('mzWake'), wr = wk.getBoundingClientRect(), tx = document.getElementById('mzTx').getBoundingClientRect();
  return { focus: d.classList.contains('mz-focus'), calm: d.classList.contains('mz-calm'), full: document.fullscreenElement !== null, open: d.open,
    rect: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)], vw: innerWidth, vh: innerHeight,
    seg: op('mzTop'), tip: op('mzFoot'), leer: op('mzFoot'), mem: op('mzFoot'), exit: op('mzFoot'), exitVis: document.getElementById('mzFull').getBoundingClientRect().width > 0,
    wake: getComputedStyle(wk).display !== 'none', wakeC: [Math.round(wr.left + wr.width / 2), Math.round(wr.bottom)], txTop: Math.round(tx.top), txLeft: Math.round(tx.left),
    step: (document.querySelector('#mzSeg [aria-pressed="true"]') || {}).dataset?.p, foc: document.activeElement && document.activeElement.id }; }"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    def seed(c, mode='lectura', items=None):
        js = ["localStorage.setItem('conexiones-biblia-modo', '%s');" % mode]
        if items is not None: js.append("localStorage.setItem('conexiones-biblia-memorizar', %s);" % json.dumps(json.dumps(items)))
        c.add_init_script("try { if (!sessionStorage.getItem('seed')) { sessionStorage.setItem('seed', 1); %s } } catch (e) {}" % ' '.join(js))
    def phone(ver='rv', w=390, h=844):
        return ctx(b, ver=ver, viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True)
    def open_mz(p, h, v):
        p.goto(base + h); p.wait_for_selector('.rd-v[data-v="%d"] .rd-n' % v, timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(600)
        p.evaluate("(v) => document.querySelector('.rd-v[data-v=\"' + v + '\"]').scrollIntoView({ block: 'center' })", v); p.wait_for_timeout(300)
        p.tap('.rd-v[data-v="%d"] .rd-n' % v); p.wait_for_timeout(500); p.tap('#rdsMz'); p.wait_for_timeout(900)

    # ---------- 1. letras rojas ----------
    print('== Palabras en rojo')
    for ver, h, v, want_red, not_red in [('bes', '#apocalipsis-1', AP111, 'Escribe en un libro', 'que decía:'),
                                         ('rv', '#apocalipsis-1', AP111, 'Yo soy el Alpha', 'Que decía:'),
                                         ('bes', '#zacarias-8', ZAC83, 'He vuelto a Sión', 'Así dice el Señor:')]:
        c = phone(ver=ver); seed(c)
        p = c.new_page(); watch(p)
        p.goto(base + h); p.wait_for_selector('.rd-v[data-v="%d"]' % v, timeout=60000); p.wait_for_timeout(800)
        w, all_ = p.evaluate(WJ, v)
        check(f'{ver.upper()} {vref.ref(v)}: en rojo desde «{want_red}…», sin «{not_red}»', w.startswith(want_red) and not_red not in w and not_red.lower() in all_.lower(), [w[:60], all_[:60]])
        if v == AP111 and ver == 'bes':
            p.evaluate("(v) => document.querySelector('.rd-v[data-v=\"' + v + '\"]').scrollIntoView({ block: 'center' })", v); p.wait_for_timeout(300)
            p.screenshot(path=OUT + 'ap1_11_bes.png')
        c.close()

    # ---------- 2. Memorizar: el nombre y la velocidad ----------
    print('== Memorizar: «Editar el texto del pasaje» y la velocidad')
    c = phone(); c.add_init_script(MOCK); seed(c)
    p = c.new_page(); watch(p)
    open_mz(p, '#juan-3', J316)
    check('el botón dice «Editar el texto del pasaje»', p.inner_text('#mzEdit') == 'Editar el texto del pasaje', p.inner_text('#mzEdit'))
    # (la velocidad, desde la v75: un botón junto a la bocina que abre las cinco; ver shot75)

    # ---------- 3. pantalla completa ----------
    print('== Pantalla completa: sin el aviso del navegador y con los controles que se esconden')
    p.tap('#mzFull'); p.wait_for_timeout(500)
    s0 = p.evaluate(ST)
    check('ocupa toda la ventana, sin la pantalla completa del navegador (sin su aviso)', s0['focus'] and not s0['full'] and s0['rect'] == [0, 0, s0['vw'], s0['vh']], s0)
    check('al principio, los controles a la vista', not s0['calm'] and s0['seg'] == 1 and s0['leer'] == 1 and not s0['wake'], s0)
    p.screenshot(path=OUT + 'completa_inicio.png')
    p.wait_for_timeout(3600)
    s1 = p.evaluate(ST)
    check('a los 3 segundos se esconden: pasos, consejo y botones (el texto no se mueve)', s1['calm'] and s1['seg'] == 0 and s1['tip'] == 0 and s1['leer'] == 0 and s1['txTop'] == s0['txTop'] and s1['txLeft'] == s0['txLeft'], s1)
    check('…queda la rayita abajo, al centro (v75: también arriba; «Regresar» se esconde con los botones)', s1['exit'] == 0 and s1['wake'] and abs(s1['wakeC'][0] - s1['vw'] / 2) <= 1 and s1['vh'] - s1['wakeC'][1] <= 12, s1)
    p.screenshot(path=OUT + 'completa_calma.png')
    p.tap('#mzWake'); p.wait_for_timeout(500)
    s2 = p.evaluate(ST)
    check('la rayita los trae otra vez', not s2['calm'] and s2['seg'] == 1 and s2['leer'] == 1 and not s2['wake'], s2)
    p.wait_for_timeout(1800)
    p.tap('#mzOn'); p.wait_for_timeout(1800)   # (v82: sin los pasos a la vista: «Siguiente nivel»)
    s3 = p.evaluate(ST)
    check('usar un control (otro paso) los deja a la vista otros 3 segundos', s3['step'] == 'ocultar' and not s3['calm'], s3)
    p.wait_for_timeout(1800)
    check('…y luego se esconden', p.evaluate(ST)['calm'])
    # de memoria (v78): los controles no se esconden solos; ahí se escribe, con el teclado abierto
    p.tap('#mzWake'); p.wait_for_timeout(300); p.tap('#mzOn'); p.wait_for_timeout(250); p.tap('#mzOn'); p.wait_for_timeout(3600)   # (v82: dos niveles más)
    s4 = p.evaluate(ST)
    ini = p.evaluate("() => [...document.querySelectorAll('#mzTx .mz-w .mz-a')].map((a) => a.textContent).join('')")
    p.keyboard.type(ini[:5], delay=20); p.wait_for_timeout(300)
    vis = p.evaluate("() => document.querySelectorAll('#mzTx .mz-w.v').length")
    check('de memoria (v81): también se esconden, y se sigue escribiendo con el cursor en su lugar (escribir no los trae)', s4['calm'] and s4['mem'] == 0 and s4['foc'] == 'mzIn' and vis == 5 and p.evaluate(ST)['calm'], [s4['calm'], s4['mem'], s4['foc'], vis])
    p.keyboard.type(ini[5:], delay=8); p.wait_for_timeout(600)
    s5 = p.evaluate(ST)
    p.wait_for_timeout(3600)
    s6 = p.evaluate(ST)
    check('al terminar, el resultado se ve y no se esconde', not s5['calm'] and s5['mem'] == 1 and not s6['calm'] and p.evaluate("() => !document.getElementById('mzRes').hidden"), [s5['calm'], s6['calm']])
    p.screenshot(path=OUT + 'completa_resultado.png')
    p.tap('#mzAgain'); p.wait_for_timeout(3700)
    check('«Otra vez»: a los 3 segundos se esconden otra vez (v81; se sigue escribiendo)', p.evaluate(ST)['calm'] and p.evaluate(ST)['foc'] == 'mzIn')
    p.keyboard.press('Escape'); p.wait_for_timeout(400)
    s7 = p.evaluate(ST)
    check('«atrás» o Esc: cierra la práctica (v81, como «Salir»)', not s7['focus'] and not s7['calm'] and not s7['open'] and not s7['wake'], s7)
    c.close()
    # computadora: un clic los trae (v76: ya no mover el ratón)
    c = ctx(b, ver='rv', viewport={'width': 1280, 'height': 860}); seed(c)
    p = c.new_page(); watch(p)
    p.goto(base + '#juan-3'); p.wait_for_selector('.rd-v[data-v="%d"] .rd-n' % J316, timeout=60000); p.wait_for_timeout(600)
    p.click('.rd-v[data-v="%d"] .rd-n' % J316); p.wait_for_timeout(500); p.click('#rdsMz'); p.wait_for_timeout(900)
    p.click('#mzFull'); p.wait_for_timeout(3800)
    c1 = p.evaluate(ST)
    p.click('#mzTx .mz-w >> nth=2'); p.wait_for_timeout(400)
    c2 = p.evaluate(ST)
    check('computadora: se esconden y, con un clic, vuelven', c1['calm'] and not c2['calm'] and not c1['full'], [c1['calm'], c2['calm']])
    p.screenshot(path=OUT + 'compu_completa.png')
    c.close()

    check('sin errores en la consola', not errs, errs[:5])
    b.close()
print('FALLAS:', len(fails)); [print('  -', f) for f in fails]
