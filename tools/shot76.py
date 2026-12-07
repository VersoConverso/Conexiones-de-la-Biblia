"""v76: Memorizar: «Siguiente» siempre (y «Listo» en el último); desde el segundo paso, «Regresar» (al anterior) a su lado;
al centro, sin distracciones, «Salir»; sin distracciones, tocar cualquier parte muestra u oculta los controles (menos lo
que se toca para responder y, a la vista, los controles); Iniciales sin «fi» juntas."""
import sys, os, json, re
sys.path.insert(0, '.'); sys.path.insert(0, './rojo')
from fontpeek import ctx
import vref
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots76/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:500] if info != '' else ''))
    if not cond: fails.append(name)
MOCK = re.search(r"MOCK = r'''(.*?)'''", open('./shot41.py', encoding='utf-8').read(), re.S).group(1)
R = vref.parse_usfm_ref
J316, J1135, H412 = R('JHN 3:16'), R('JHN 11:35'), R('HEB 4:12')
TILES = """() => { const d = document.getElementById('mzDlg'), row = document.getElementById('mzCtl');
  const t = (id) => { const b = document.getElementById(id); if (!b.getClientRects().length) return null; const r = b.getBoundingClientRect(), sp = b.querySelector(':scope > span');
    return { text: sp && sp.getClientRects().length ? sp.textContent : '', title: b.title, label: b.getAttribute('aria-label'), x: r.left, w: r.width }; };
  const c = row.children[2].getBoundingClientRect();
  return { step: document.querySelector('#mzSeg [aria-pressed="true"]').dataset.p, focus: d.classList.contains('mz-focus'), calm: d.classList.contains('mz-calm'), open: d.open,
    ic: row.classList.contains('mz-ic'), right: [c.left, c.width], back: t('mzBack'), on: t('mzOn'), ok: t('mzOk'), full: t('mzFull'), title: document.getElementById('mzTitle').textContent,
    foc: document.activeElement && document.activeElement.id, menu: !document.getElementById('mzRates').hidden }; }"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    def seed(c, items=None, extra=''):
        js = ["localStorage.setItem('conexiones-biblia-modo', 'lectura');", extra]
        if items is not None: js.append("localStorage.setItem('conexiones-biblia-memorizar', %s);" % json.dumps(json.dumps(items)))
        c.add_init_script("try { if (!sessionStorage.getItem('seed')) { sessionStorage.setItem('seed', 1); %s } } catch (e) {}" % ' '.join(js))
    def phone(w=390, h=844):
        c = ctx(b, ver='rv', viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True); c.add_init_script(MOCK); return c
    def open_mz(p, h, v, click=False):
        p.goto(base + h); p.wait_for_selector('.rd-v[data-v="%d"] .rd-n' % v, timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(600)
        p.evaluate("(v) => document.querySelector('.rd-v[data-v=\"' + v + '\"]').scrollIntoView({ block: 'center' })", v); p.wait_for_timeout(300)
        go = p.click if click else p.tap
        go('.rd-v[data-v="%d"] .rd-n' % v); p.wait_for_timeout(500); go('#rdsMz'); p.wait_for_timeout(900)
    def tap_at(p, x, y): p.touchscreen.tap(x, y); p.wait_for_timeout(350)
    def calm(p): return p.evaluate("() => document.getElementById('mzDlg').classList.contains('mz-calm')")

    # ---------- 1. «Siguiente» siempre; desde el segundo paso, «Regresar» al anterior ----------
    print('== «Siguiente», «Regresar» y «Listo»')
    c = phone(); seed(c)
    p = c.new_page(); watch(p)
    open_mz(p, '#juan-3', J316)
    s = p.evaluate(TILES)
    check('Leer (el primero): solo «Siguiente nivel» (v83: al centro, junto a «Iniciar» en esta ventana)', s['step'] == 'leer' and s['back'] is None and s['ok'] is None and s['on']['text'] == 'Siguiente nivel' and s['on']['title'] == 'Siguiente nivel: Ocultar palabras' and s['on']['x'] > s['full']['x'], s)
    p.screenshot(path=OUT + 'leer.png')
    want = {'ocultar': ('Leer', 'Solo las iniciales'), 'letras': ('Ocultar', 'Decirlo de memoria')}
    for st in ['ocultar', 'letras']:
        p.tap('#mzOn'); p.wait_for_timeout(350)
        s = p.evaluate(TILES)
        bk, on = s['back'], s['on']
        check(f'«{st}»: «Regresar» (a «{want[st][0]}», la flecha) y «Siguiente nivel» (v83: al centro)', s['step'] == st and bk and on and bk['text'] == '' and on['text'] == 'Siguiente nivel' and bk['title'] == f'Regresar a «{want[st][0]}»' and on['title'] == 'Siguiente nivel: ' + want[st][1] and bk['x'] < on['x'], [bk, on])
        p.screenshot(path=OUT + f'paso_{st}.png')
    p.tap('#mzOn'); p.wait_for_timeout(400)
    s = p.evaluate(TILES)
    check('De memoria (el último): «Regresar» y «Listo»', s['step'] == 'memoria' and not s['on'] and s['back']['text'] == '' and s['ok']['text'] == 'Listo' and s['back']['title'] == 'Regresar a «Iniciales»' and s['ok']['title'] == 'Listo' and s['back']['x'] < s['ok']['x'], [s['back'], s['ok']])
    steps = []
    for _ in range(3):
        p.tap('#mzBack'); p.wait_for_timeout(300); steps.append(p.evaluate(TILES)['step'])
    check('«Regresar» va al paso anterior, uno por uno (y en «Leer» ya no está)', steps == ['letras', 'ocultar', 'leer'] and p.evaluate(TILES)['back'] is None, steps)
    p.tap('#mzFull'); p.wait_for_timeout(600)
    s = p.evaluate(TILES)
    ex = p.evaluate("() => [document.getElementById('mzExit').textContent.trim(), document.getElementById('mzExit').getAttribute('aria-label')]")
    check('sin distracciones: «Salir», con una x (v81: cierra la práctica; v82: arriba, sin nombre)', s['focus'] and ex == ['', 'Salir de la práctica'], ex)
    p.screenshot(path=OUT + 'salir.png')

    # ---------- 2. sin distracciones: tocar cualquier parte muestra u oculta los controles ----------
    print('== Tocar cualquier parte')
    # Leer: también el texto
    p.tap('#mzTx .mz-w >> nth=2'); p.wait_for_timeout(350)
    check('Leer: tocar el texto esconde los controles', calm(p))
    p.screenshot(path=OUT + 'toque_oculto.png')
    p.tap('#mzTx .mz-w >> nth=5'); p.wait_for_timeout(350)
    check('…y tocarlo otra vez los muestra', not calm(p))
    gap = p.evaluate("() => { const t = document.getElementById('mzTx').getBoundingClientRect(), f = document.getElementById('mzFoot').getBoundingClientRect(); return [innerWidth / 2, (t.bottom + f.top) / 2, f.top - t.bottom]; }")
    tap_at(p, gap[0], gap[1])
    check('un lugar vacío (entre el texto y los botones) también los esconde', gap[2] > 20 and calm(p), gap)
    on = p.evaluate("() => { const r = document.getElementById('mzOn').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
    tap_at(p, on[0], on[1])
    s = p.evaluate(TILES)
    check('escondidos, tocar donde estaba un botón solo los muestra (no lo oprime)', not s['calm'] and s['step'] == 'leer', [s['calm'], s['step']])
    p.tap('#mzTip'); p.wait_for_timeout(300)
    foot = p.evaluate("() => { const r = document.getElementById('mzFoot').getBoundingClientRect(); return [r.left + 4, r.top + 5]; }")
    tap_at(p, foot[0], foot[1])
    check('a la vista, los controles son su lugar: tocar el consejo o el borde de abajo no los esconde', not calm(p))
    p.tap('#mzRate'); p.wait_for_timeout(300)
    check('…y cada control hace lo suyo (la velocidad abre su menú)', p.evaluate(TILES)['menu'] and not calm(p))
    p.tap('#mzTx .mz-w >> nth=1'); p.wait_for_timeout(350)
    s = p.evaluate(TILES)
    check('con el menú abierto, tocar el texto solo lo cierra', not s['menu'] and not s['calm'], [s['menu'], s['calm']])
    p.wait_for_timeout(3600)
    check('se siguen escondiendo solos a los 3 segundos', calm(p))
    p.tap('#mzWake'); p.wait_for_timeout(300)
    check('…y la rayita (v82: solo la de abajo) los trae, como antes', not calm(p))
    # Ocultar: una palabra oculta se toca para verla; las demás, muestran u ocultan
    p.tap('#mzOn'); p.wait_for_timeout(400)
    hid = p.evaluate("() => [...document.querySelectorAll('#mzTx .mz-w')].findIndex((w) => w.classList.contains('h'))")
    vis = p.evaluate("() => [...document.querySelectorAll('#mzTx .mz-w')].findIndex((w) => !w.classList.contains('h'))")
    p.tap(f'#mzTx .mz-w >> nth={hid}'); p.wait_for_timeout(350)
    s1 = [calm(p), p.evaluate(f"() => document.querySelectorAll('#mzTx .mz-w')[{hid}].classList.contains('v')")]
    check('Ocultar: tocar una palabra oculta la muestra (no esconde los controles)', s1 == [False, True], s1)
    p.tap(f'#mzTx .mz-w >> nth={vis}'); p.wait_for_timeout(350)
    check('…y tocar una palabra que se ve, sí', calm(p))
    tap_at(p, gap[0], gap[1] + 40)
    check('…otro toque los muestra', not calm(p))
    # Iniciales: todas las palabras se tocan para verlas
    p.tap('#mzOn'); p.wait_for_timeout(400)
    p.tap('#mzTx .mz-w >> nth=4'); p.wait_for_timeout(350)
    s1 = [calm(p), p.evaluate("() => document.querySelectorAll('#mzTx .mz-w')[4].classList.contains('v')")]
    check('Iniciales: tocar una palabra la muestra (no esconde los controles)', s1 == [False, True], s1)
    g2 = p.evaluate("() => { const t = document.getElementById('mzTx').getBoundingClientRect(), f = document.getElementById('mzFoot').getBoundingClientRect(); return [innerWidth / 2, (t.bottom + f.top) / 2]; }")
    tap_at(p, g2[0], g2[1])
    check('…y un lugar sin palabras, los esconde', calm(p))
    tap_at(p, g2[0], g2[1])
    # De memoria: el texto trae el teclado; ya escribiendo, muestra u oculta (y el teclado sigue)
    p.tap('#mzOn'); p.wait_for_timeout(400)
    s = p.evaluate(TILES)
    check('De memoria: el cuadro, listo para escribir', s['foc'] == 'mzIn', s['foc'])
    p.keyboard.type('pd', delay=20); p.wait_for_timeout(200)
    p.tap('#mzTx .mz-w >> nth=6'); p.wait_for_timeout(350)
    s = p.evaluate(TILES)
    check('…escribiendo, tocar el texto esconde los controles, y el teclado sigue', s['calm'] and s['foc'] == 'mzIn', [s['calm'], s['foc']])
    p.tap('#mzTx .mz-w >> nth=6'); p.wait_for_timeout(350)
    s = p.evaluate(TILES)
    check('…y los muestra', not s['calm'] and s['foc'] == 'mzIn', [s['calm'], s['foc']])
    p.evaluate("() => document.getElementById('mzIn').blur()"); p.wait_for_timeout(200)
    p.tap('#mzTx .mz-w >> nth=6'); p.wait_for_timeout(350)
    s = p.evaluate(TILES)
    check('…sin el teclado, tocar el texto lo trae (para responder), y los controles se quedan', s['foc'] == 'mzIn' and not s['calm'], [s['foc'], s['calm']])
    p.tap('#mzFull'); p.wait_for_timeout(500)
    s = p.evaluate(TILES)
    check('la configuración (v81: ⋮ › Configuración); en la ventana, tocar el texto ya no esconde nada', not s['focus'] and s['full']['text'] == 'Iniciar', s['full'])
    p.tap('#mzTx .mz-w >> nth=2'); p.wait_for_timeout(300)
    check('…', not calm(p) and p.evaluate(TILES)['open'])
    c.close()

    # ---------- 3. «Repasar los de hoy»: «Listo», que abre el que sigue ----------
    items = [{'v': J316, 'x': 0, 'k': 'rv', 't': 1, 'b': 1, 'd': 0, 'r': 1, 'f': 1, 'n': 1}, {'v': J1135, 'x': 0, 'k': 'rv', 't': 2, 'b': 1, 'd': 0, 'r': 1, 'f': 1, 'n': 1}]
    c = phone(); seed(c, items=items)
    p = c.new_page(); watch(p)
    p.goto(base); p.wait_for_selector('#listBody .rd-v', timeout=60000); p.wait_for_timeout(500)
    p.tap('#tabbar .tab[data-tab="mz"]'); p.wait_for_timeout(400); p.tap('#mzGo'); p.wait_for_timeout(1000)
    p.evaluate("() => document.querySelector('#mzSeg [data-p=\"memoria\"]').click()"); p.wait_for_timeout(400)   # (v78: cada uno empieza en «Leer»)
    s = p.evaluate(TILES)
    check('Repasar los de hoy: en el último paso dice «Listo» (y avisa cuál sigue)', s['step'] == 'memoria' and s['ok']['text'] == 'Listo' and s['ok']['title'] == 'Listo; sigue Juan 11:35', s['ok'])
    p.tap('#mzOk'); p.wait_for_timeout(900)
    p.evaluate("() => document.querySelector('#mzSeg [data-p=\"memoria\"]').click()"); p.wait_for_timeout(400)   # (v78: cada uno empieza en «Leer»)
    s = p.evaluate(TILES)
    check('…que abre el siguiente; en el último, solo «Listo»', s['title'] == 'Juan 11:35' and s['ok']['title'] == 'Listo', [s['title'], s['ok']])
    c.close()

    # ---------- 4. Iniciales: «filos» muestra solo la «f» ----------
    c = phone(); seed(c)
    p = c.new_page(); watch(p)
    open_mz(p, '#hebreos-4', H412)
    p.tap('#mzSeg [data-p="letras"]'); p.wait_for_timeout(400)
    lig = p.evaluate("""() => { const t = document.getElementById('mzTx'), w = [...t.querySelectorAll('.mz-w')].find((x) => x.textContent.startsWith('filos'));
      return [getComputedStyle(t).fontVariantLigatures, w && w.querySelector('.mz-a').textContent]; }""")
    check('Iniciales: sin ligaduras, así «filos» muestra solo la «f» (antes, «fi»)', lig == ['none', 'f'], lig)
    p.evaluate("() => [...document.querySelectorAll('#mzTx .mz-w')].find((x) => x.textContent.startsWith('filos')).scrollIntoView({ block: 'center' })"); p.wait_for_timeout(200)
    p.screenshot(path=OUT + 'iniciales_filos.png')
    c.close()

    # ---------- 5. con la letra del teléfono (Roboto), a 360 px caben «Regresar» y «Siguiente» ----------
    c = phone(w=360, h=780); seed(c); c.add_init_script("document.addEventListener('DOMContentLoaded', () => { const st = document.createElement('style'); st.textContent = ':root { --font-body: Roboto, sans-serif !important; }'; document.head.append(st); });")
    p = c.new_page(); watch(p)
    open_mz(p, '#juan-3', J316)
    p.tap('#mzOn'); p.wait_for_timeout(400)
    s = p.evaluate(TILES)
    check('360 px (letra Roboto, como en Android): «Regresar» (la flecha) y «Siguiente nivel»', s['back']['text'] == '' and s['on']['text'] == 'Siguiente nivel', [s['ic'], s['back'], s['on']])
    p.screenshot(path=OUT + 'ocultar_360_roboto.png')
    c.close()

    # ---------- 6. computadora: hacer clic muestra u oculta (mover el ratón ya no) ----------
    c = ctx(b, ver='rv', viewport={'width': 1280, 'height': 860}); seed(c)
    p = c.new_page(); watch(p)
    open_mz(p, '#juan-3', J316, click=True)
    p.click('#mzFull'); p.wait_for_timeout(3800)
    p.mouse.move(400, 300); p.mouse.move(700, 500, steps=5); p.wait_for_timeout(300)
    check('computadora: mover el ratón ya no los trae (se mostraban y escondían solos)', calm(p))
    p.click('#mzTx .mz-w >> nth=3'); p.wait_for_timeout(300)
    check('…un clic en el texto los muestra', not calm(p))
    p.click('#mzTx .mz-w >> nth=3'); p.wait_for_timeout(300)
    check('…y otro los esconde', calm(p))
    p.keyboard.press('Tab'); p.wait_for_timeout(300)
    check('…y Tab también los trae', not calm(p))
    c.close()

    check('sin errores en la consola', not errs, errs[:5])
    b.close()
print('FALLAS:', len(fails)); [print('  -', f) for f in fails]
