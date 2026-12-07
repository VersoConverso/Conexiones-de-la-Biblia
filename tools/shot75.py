"""v75: Memorizar: los botones de abajo en tres partes iguales (la bocina y su velocidad; «Iniciar»/«Regresar»; el paso
siguiente, o «Regresar» y «Listo»), sin el botón de arriba a la derecha, solo iconos si no caben los nombres, la rayita de
arriba, la cita solo al final al escuchar, y − y + y la cita sin mover la ventana."""
import sys, os, json, re
sys.path.insert(0, '.'); sys.path.insert(0, './rojo')
from fontpeek import ctx
import vref
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots75/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:500] if info != '' else ''))
    if not cond: fails.append(name)
MOCK = re.search(r"MOCK = r'''(.*?)'''", open('./shot41.py', encoding='utf-8').read(), re.S).group(1)
R = vref.parse_usfm_ref
J316, J1135 = R('JHN 3:16'), R('JHN 11:35')
RV = open('../build/data/rv1909.txt', encoding='utf-8').read().split('\n')
# los controles: dónde está cada cosa (y si el icono va arriba del nombre, centrados)
CTL = """() => { const q = (s) => document.querySelector(s), R = (e) => { const b = e.getBoundingClientRect(); return [b.left, b.top, b.width, b.height]; };
  const vis = (e) => !!e && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden';
  const tile = (id) => { const b = document.getElementById(id); if (!vis(b)) return null; const sv = b.querySelector('svg'), sp = b.querySelector(':scope > span'), r = b.getBoundingClientRect();
    const s = sv && sv.getBoundingClientRect(), t = sp && vis(sp) ? sp.getBoundingClientRect() : null;
    return { r: R(b), text: (sp && vis(sp) ? sp.textContent : ''), all: b.textContent.trim(), label: b.getAttribute('aria-label'), title: b.title, bg: getComputedStyle(b).backgroundColor,
      icon: !!s && s.width > 0, d: sv ? sv.innerHTML : '', above: !t || (s && s.bottom <= t.top + 0.5), cen: !t || (Math.abs((s.left + s.right) / 2 - (t.left + t.right) / 2) <= 1 && Math.abs((t.left + t.right) / 2 - (r.left + r.right) / 2) <= 1.5),
      fits: !t || sp.scrollWidth <= sp.clientWidth + 0.5 }; };
  const d = document.getElementById('mzDlg'), row = document.getElementById('mzCtl'), cells = [...row.children].map((c) => R(c)), foot = document.getElementById('mzFoot');
  return { open: d.open, focus: d.classList.contains('mz-focus'), calm: d.classList.contains('mz-calm'), step: (q('#mzSeg [aria-pressed="true"]') || {}).dataset?.p,
    row: R(row), cells, dlg: R(d), foot: vis(foot) ? R(foot) : null, vw: innerWidth, vh: innerHeight, ic: row.classList.contains('mz-ic'),
    listen: tile('mzListen'), rate: tile('mzRate'), full: tile('mzFull'), on: tile('mzOn'), back: tile('mzBack'), ok: tile('mzOk'),
    tiprow: !!q('.mz-tiprow'), headBtns: [...d.querySelectorAll('.src-head button')].map((b) => b.id), menu: !document.getElementById('mzRates').hidden,
    oldRates: !!q('.mz-rates'), audVis: getComputedStyle(q('.mz-aud')).visibility, foc: document.activeElement && document.activeElement.id,
    title: document.getElementById('mzTitle').textContent, lvr: vis(document.getElementById('mzOcultar')), mem: vis(document.getElementById('mzMem')) }; }"""
INK = 'rgb(25, 25, 25)'
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    def seed(c, mode='lectura', items=None, extra=''):
        js = ["localStorage.setItem('conexiones-biblia-modo', '%s');" % mode, extra]
        if items is not None: js.append("localStorage.setItem('conexiones-biblia-memorizar', %s);" % json.dumps(json.dumps(items)))
        c.add_init_script("try { if (!sessionStorage.getItem('seed')) { sessionStorage.setItem('seed', 1); %s } } catch (e) {}" % ' '.join(js))
    def phone(ver='rv', w=390, h=844):
        return ctx(b, ver=ver, viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True)
    def open_mz(p, h, v):
        p.goto(base + h); p.wait_for_selector('.rd-v[data-v="%d"] .rd-n' % v, timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(600)
        p.evaluate("(v) => document.querySelector('.rd-v[data-v=\"' + v + '\"]').scrollIntoView({ block: 'center' })", v); p.wait_for_timeout(300)
        p.tap('.rd-v[data-v="%d"] .rd-n' % v); p.wait_for_timeout(500); p.tap('#rdsMz'); p.wait_for_timeout(900)
    def log(p): return p.evaluate("() => window.__tts.log.map((x) => [x.text, x.rate])")

    # ---------- 1. los botones de abajo ----------
    print('== Los botones de abajo, en tres partes iguales')
    c = phone(); c.add_init_script(MOCK); seed(c)
    p = c.new_page(); watch(p)
    open_mz(p, '#juan-3', J316)
    s = p.evaluate(CTL)
    check('A: sin el botón de arriba a la derecha (junto al consejo); arriba solo el título (que elige otro versículo) y × (v81: sin ‹ ›)', not s['tiprow'] and s['headBtns'] == ['mzTitle', 'mzX'], s['headBtns'])
    cw = [x[2] for x in s['cells']]
    check('G: tres partes iguales a lo ancho de la ventana', len(cw) == 3 and max(cw) - min(cw) <= 1 and abs(s['row'][2] - (s['dlg'][2] - 28)) <= 2, [cw, s['row'], s['dlg']])
    check('…fijas abajo de la ventana', s['foot'] and abs((s['foot'][1] + s['foot'][3]) - (s['dlg'][1] + s['dlg'][3])) <= 2, [s['foot'], s['dlg']])
    L, Rt, F, O = s['listen'], s['rate'], s['full'], s['on']
    check('E: la bocina, sin texto (solo su icono)', L and L['icon'] and L['all'] == '' and L['label'] == 'Escuchar' and 'M4 9.5h3.5' in L['d'], L)
    check('F: a su derecha, la velocidad (sin texto, solo «1×»); ya no la fila de velocidades', Rt and Rt['all'] == '1×' and Rt['label'] == 'Velocidad de la voz: 1×, normal' and Rt['r'][0] > L['r'][0] and abs(Rt['r'][1] - L['r'][1]) < 1 and not s['oldRates'], Rt)
    check('…las dos en la primera parte, del mismo ancho', abs(L['r'][2] - Rt['r'][2]) <= 1 and L['r'][0] >= s['cells'][0][0] - 0.5 and Rt['r'][0] + Rt['r'][2] <= s['cells'][0][0] + s['cells'][0][2] + 0.5, [L['r'], Rt['r'], s['cells'][0]])
    check('C: al centro, «Iniciar» en verde, con ▶ arriba y el nombre abajo, centrados (v81)', F and F['text'] == 'Iniciar' and F['bg'] == 'rgb(26, 127, 55)' and F['icon'] and F['above'] and F['cen'] and 'M8.5 5.7c0-.8' in F['d'] and abs(F['r'][0] - s['cells'][1][0]) < 1, F)
    check('B (v83): «Siguiente nivel», en verde, al centro de los botones (aquí, junto a «Iniciar»)', O and O['text'] == 'Siguiente nivel' and O['bg'] == 'rgb(26, 127, 55)' and O['title'] == 'Siguiente nivel: Ocultar palabras' and (lambda r_, row_: r_[0] >= row_[0] + row_[2] / 3 - 2 and r_[0] + r_[2] <= row_[0] + 2 * row_[2] / 3 + 2)(O['r'], s['row']), O)
    check('…«Iniciar», con su nombre completo a la vista (cabe)', F['fits'], [s['ic'], F['fits'], O['fits']])
    p.screenshot(path=OUT + 'leer.png')

    # ---------- 2. escuchar: el icono de detener, la cita solo al final, la velocidad ----------
    print('== Escuchar y su velocidad')
    p.evaluate("() => { window.__tts.log = []; window.__tts.hold = true; }")
    p.tap('#mzListen'); p.wait_for_timeout(400)
    s = p.evaluate(CTL)
    lg = log(p)
    check('E: al escuchar, la bocina cambia al icono de detener', s['listen']['label'] == 'Detener' and '<rect' in s['listen']['d'] and s['listen']['all'] == '', s['listen'])
    check('H: no empieza con la cita: empieza con el texto', lg and lg[0][0].startswith('Porque de tal manera'), lg)
    p.screenshot(path=OUT + 'escuchando.png')
    # la velocidad: un menú hacia arriba
    p.tap('#mzRate'); p.wait_for_timeout(300)
    m = p.evaluate("""() => { const m = document.getElementById('mzRates'), b = document.getElementById('mzRate'), r = m.getBoundingClientRect(), br = b.getBoundingClientRect();
      return { vis: !m.hidden && r.height > 0, up: r.bottom <= br.top + 1, items: [...m.querySelectorAll('[data-rate]')].map((x) => x.querySelector('.sz-name').firstChild.textContent),
        on: [...m.querySelectorAll('[aria-checked="true"]')].map((x) => x.dataset.rate), exp: b.getAttribute('aria-expanded'), inDlg: r.top >= 0 }; }""")
    check('F: al tocar la velocidad salen las cinco (0.5× a 1.5×), hacia arriba, con la de ahora marcada', m['vis'] and m['up'] and m['inDlg'] and m['items'] == ['0.5×', '0.75×', '1×', '1.25×', '1.5×'] and m['on'] == ['1'] and m['exp'] == 'true', m)
    p.screenshot(path=OUT + 'velocidad_menu.png')
    lg0 = log(p)
    p.tap('#mzRates [data-rate="1.5"]'); p.wait_for_timeout(400)
    lg1 = log(p)
    st = p.evaluate("() => [localStorage.getItem('conexiones-biblia-velocidad'), document.getElementById('mzRate').textContent, document.getElementById('ttsRate').textContent, document.getElementById('mzRates').hidden]")
    check('1.5×: se cierra, el botón dice «1.5×», y la frase de ahora se repite más rápida (también para la bocina de la página)', st == ['1.5', '1.5×', '1.5×', True] and len(lg1) == len(lg0) + 1 and lg1[-1][0] == lg0[-1][0] and lg1[-1][1] == 1.2, [st, lg0[-1:], lg1[-1:]])
    p.evaluate("() => { window.__tts.hold = false; }")
    p.tap('#mzListen'); p.wait_for_timeout(300)
    s = p.evaluate(CTL)
    check('«Detener» (el mismo botón): se calla y vuelve la bocina', s['listen']['label'] == 'Escuchar' and 'M4 9.5h3.5' in s['listen']['d'] and not p.evaluate("() => window.speechSynthesis.speaking"), s['listen'])
    p.evaluate("() => { window.__tts.log = []; }")
    p.tap('#mzListen'); p.wait_for_timeout(1800)
    lg = [x[0] for x in log(p)]
    s = p.evaluate(CTL)
    check('H: dice el texto y la cita solo al final', lg and lg[0].startswith('Porque de tal manera') and lg[-1] == 'Juan 3, versículo 16.' and lg.count('Juan 3, versículo 16.') == 1, lg)
    check('…y al terminar, la bocina vuelve sola', s['listen']['label'] == 'Escuchar' and 'M4 9.5h3.5' in s['listen']['d'], s['listen'])
    # cerrar el menú: tocar fuera (y ese toque no hace nada más), Esc / «atrás»
    p.tap('#mzRate'); p.wait_for_timeout(250)
    p.tap('#mzTx'); p.wait_for_timeout(300)
    s = p.evaluate(CTL)
    check('tocar fuera del menú lo cierra, y ese toque no hace nada más', not s['menu'] and s['step'] == 'leer', [s['menu'], s['step']])
    p.tap('#mzRate'); p.wait_for_timeout(250)
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    s = p.evaluate(CTL)
    check('Esc («atrás») cierra el menú, no la ventana', not s['menu'] and s['open'], [s['menu'], s['open']])
    p.tap('#mzRate'); p.wait_for_timeout(250); p.tap('#mzRates [data-rate="1"]'); p.wait_for_timeout(250)

    # ---------- 3. los pasos ----------
    print('== El paso siguiente; en «De memoria», «Regresar» y «Listo»')
    exp = {'ocultar': ('Siguiente nivel', 'Siguiente nivel: Solo las iniciales'), 'letras': ('Siguiente nivel', 'Siguiente nivel: Decirlo de memoria')}   # v76: siempre «Siguiente»; v82: «Siguiente nivel»
    for st in ['ocultar', 'letras']:
        p.tap('#mzOn'); p.wait_for_timeout(350)
        s = p.evaluate(CTL)
        check(f'«{st}»: a la derecha, «{exp[st][0]}»', s['step'] == st and s['on']['text'] == exp[st][0] and s['on']['title'] == exp[st][1], [s['step'], s['on']])
        if st == 'ocultar':
            check('…y − y + (cuántas ocultas) arriba de los botones', s['lvr'], s)
        p.screenshot(path=OUT + f'paso_{st}.png')
    p.tap('#mzOn'); p.wait_for_timeout(400)
    s = p.evaluate(CTL)
    bk, ok = s['back'], s['ok']
    check('«De memoria» (el último, v83): al centro, «Regresar» (la flecha) y «Listo» (verde)', s['step'] == 'memoria' and not s['on'] and bk and ok and bk['text'] == '' and ok['text'] == 'Listo' and bk['icon'] and ok['bg'] == 'rgb(26, 127, 55)' and bk['r'][0] < ok['r'][0] and abs(bk['r'][1] - ok['r'][1]) < 1, [bk, ok])
    check('…en el centro de los botones', (lambda r_, row_: r_[0] >= row_[0] + row_[2] / 3 - 2 and r_[0] + r_[2] <= row_[0] + 2 * row_[2] / 3 + 2)(ok['r'], s['row']) and (lambda r_, row_: r_[0] >= row_[0] + row_[2] / 3 - 2 and r_[0] + r_[2] <= row_[0] + 2 * row_[2] / 3 + 2)(bk['r'], s['row']), [bk['r'], ok['r'], s['row']])
    check('…y el cuadro listo para escribir', s['foc'] == 'mzIn' and s['mem'], s['foc'])
    p.screenshot(path=OUT + 'paso_memoria.png')
    p.evaluate("() => { window.__tts.log = []; window.__tts.hold = true; }")
    p.tap('#mzListen'); p.wait_for_timeout(300)
    check('escribiendo de memoria, la bocina no cierra el teclado', p.evaluate("() => document.activeElement && document.activeElement.id") == 'mzIn' and p.evaluate(CTL)['listen']['label'] == 'Detener')
    p.tap('#mzListen'); p.wait_for_timeout(200); p.evaluate("() => { window.__tts.hold = false; }")
    p.tap('#mzBack'); p.wait_for_timeout(300)
    s = p.evaluate(CTL)
    check('«Regresar» vuelve a «Iniciales»', s['step'] == 'letras' and s['on']['text'] == 'Siguiente nivel', s['step'])
    p.tap('#mzOn'); p.wait_for_timeout(300)
    ini = p.evaluate("() => [...document.querySelectorAll('#mzTx .mz-w .mz-a')].map((a) => a.textContent).join('')")
    p.keyboard.type(ini, delay=6); p.wait_for_timeout(500)
    res = p.evaluate("() => ({ rt: document.getElementById('mzRt').textContent, btns: [...document.querySelectorAll('#mzRes button')].filter((b) => !b.hidden).map((b) => b.textContent) })")
    s = p.evaluate(CTL)
    check('al terminar: el resultado y «Otra vez» (y «Listo» abajo, en su lugar)', res['rt'].startswith('¡Perfecto!') and res['btns'] == ['Otra vez'] and s['ok'] and s['ok']['text'] == 'Listo', [res, s['ok']])
    p.screenshot(path=OUT + 'memoria_fin.png')
    p.tap('#mzOk'); p.wait_for_timeout(400)
    check('«Listo» cierra', not p.evaluate(CTL)['open'])

    # ---------- 4. − y + y la cita: la ventana se queda donde estaba ----------
    print('== − y + y la cita, sin mover la ventana')
    open_mz(p, '#juan-3', J316)
    p.tap('#mzSeg [data-p="leer"]'); p.wait_for_timeout(300)   # (ya lo dijo de memoria: abre en «De memoria»)
    p.evaluate("() => { const d = document.getElementById('mzDlg'); d.scrollTop = d.scrollHeight; }"); p.wait_for_timeout(300)
    TOP = "(id) => [Math.round(document.getElementById(id).getBoundingClientRect().top * 10) / 10, document.getElementById('mzDlg').scrollTop, document.getElementById('mzTitle').textContent]"
    for i, (bid, want) in enumerate([('mzMoreV', 'Juan 3:16-17'), ('mzMoreV', 'Juan 3:16-18'), ('mzFewer', 'Juan 3:16-17'), ('mzFewer', 'Juan 3:16')]):
        a = p.evaluate(TOP, bid)
        p.tap('#' + bid); p.wait_for_timeout(500)
        z = p.evaluate(TOP, bid)
        check(f'«{"+" if bid == "mzMoreV" else "−"}» ({want}): el botón se queda donde estaba (la ventana no sube)', z[2] == want and abs(z[0] - a[0]) <= 2, [a, z])   # (v81: la configuración cabe sin desplazar; lo de abajo está fijo junto a «Iniciar»)
        if i == 1: p.screenshot(path=OUT + 'mas_dos.png')
    lab = "() => [Math.round(document.getElementById('mzCite').closest('label').getBoundingClientRect().top * 10) / 10, document.getElementById('mzDlg').scrollTop, document.querySelectorAll('#mzTx .mz-ct').length]"
    a = p.evaluate(lab)
    p.tap('#mzCite'); p.wait_for_timeout(500)
    z = p.evaluate(lab)
    check('«Memorizar también la cita»: se agrega la cita y la marca se queda donde estaba', z[2] == 1 and a[2] == 0 and abs(z[0] - a[0]) <= 2, [a, z])
    a = p.evaluate(lab)
    p.tap('#mzCite'); p.wait_for_timeout(500)
    z = p.evaluate(lab)
    check('…y al quitarla, también', z[2] == 0 and abs(z[0] - a[0]) <= 2, [a, z])
    p.screenshot(path=OUT + 'cita_sin_mover.png')
    p.evaluate("() => document.getElementById('mzDlg').close()"); p.wait_for_timeout(300)

    # ---------- 5. sin distracciones: «Regresar» al centro; las rayitas de arriba y de abajo ----------
    print('== Sin distracciones')
    open_mz(p, '#juan-3', J316)
    p.tap('#mzFull'); p.wait_for_timeout(600)
    s = p.evaluate(CTL)
    ex = p.evaluate("() => { const b = document.getElementById('mzExit'), cs = getComputedStyle(b); return [b.textContent.trim(), b.querySelector('svg').innerHTML, cs.color, cs.backgroundColor]; }")
    check('«Iniciar»: toda la ventana; «Salir», una x (v81: cierra la práctica; v82: arriba, sin nombre; v83: sin rojo)', s['focus'] and ex[0] == '' and 'M6.5 6.5l11 11' in ex[1] and ex[2] == 'rgb(25, 25, 25)', ex)
    check('…y los botones abajo de la pantalla', s['foot'] and abs(s['foot'][1] + s['foot'][3] - s['vh']) <= 2, s['foot'])
    p.screenshot(path=OUT + 'completa.png')
    tops = {}
    for st in ['ocultar', 'letras', 'memoria', 'leer']:
        p.evaluate("(s) => document.querySelector('#mzSeg [data-p=\"' + s + '\"]').click()", st); p.wait_for_timeout(300)   # (v82: sin los pasos a la vista)
        tops[st] = p.evaluate("() => { const t = document.getElementById('mzTx'), d = document.getElementById('mzDlg'); return [Math.round(t.getBoundingClientRect().top), parseFloat(getComputedStyle(t).fontSize), d.scrollHeight <= d.clientHeight + 1]; }")
    check('sin distracciones: en los cuatro pasos el texto queda en su lugar (el consejo aparta lo del más largo), la misma letra, sin desplazarse', len(set((v[0], v[1]) for v in tops.values())) == 1 and all(v[2] for v in tops.values()), tops)
    p.wait_for_timeout(3600)
    WK = """() => { const r = (id) => { const e = document.getElementById(id), b = e.getBoundingClientRect(); return { on: getComputedStyle(e).display !== 'none', c: Math.round(b.left + b.width / 2), top: Math.round(b.top), bottom: Math.round(b.bottom) }; };
      const op = (id) => parseFloat(getComputedStyle(document.getElementById(id)).opacity);
      return { calm: document.getElementById('mzDlg').classList.contains('mz-calm'), top: document.getElementById('mzWakeT'), bot: r('mzWake'), foot: op('mzFoot'), seg: op('mzTop'), tip: op('mzFoot'), vw: innerWidth, vh: innerHeight,
        tx: Math.round(document.getElementById('mzTx').getBoundingClientRect().top) }; }"""
    w1 = p.evaluate(WK)
    check('D (v82): a los 3 segundos se esconden (la x, el consejo y los botones) y queda solo la rayita de abajo, al centro', w1['calm'] and w1['foot'] == 0 and w1['seg'] == 0 and w1['tip'] == 0 and w1['top'] is None and w1['bot']['on'] and abs(w1['bot']['c'] - w1['vw'] / 2) <= 1, w1)
    p.screenshot(path=OUT + 'completa_calma.png')
    p.tap('#mzWake'); p.wait_for_timeout(500)
    w2 = p.evaluate(WK)
    check('D: la rayita los trae otra vez (el texto no se mueve)', not w2['calm'] and w2['foot'] == 1 and w2['seg'] == 1 and not w2['bot']['on'] and w2['tx'] == w1['tx'], w2)
    p.wait_for_timeout(3600)
    p.tap('#mzWake'); p.wait_for_timeout(500)
    check('…y la de abajo, como antes', not p.evaluate(WK)['calm'])
    p.tap('#mzRate'); p.wait_for_timeout(3800)
    check('con el menú de la velocidad abierto no se esconden', not p.evaluate(WK)['calm'] and p.evaluate(CTL)['menu'])
    p.keyboard.press('Escape'); p.wait_for_timeout(400)
    s = p.evaluate(CTL)
    check('Esc cierra el menú (sigue sin distracciones)', not s['menu'] and s['focus'], [s['menu'], s['focus']])
    p.wait_for_timeout(3600)
    check('…y luego se esconden', p.evaluate(WK)['calm'])
    p.tap('#mzWake'); p.wait_for_timeout(400)
    p.tap('#mzFull'); p.wait_for_timeout(600)
    s = p.evaluate(CTL)
    check('la configuración (v81: ⋮ › Configuración) sale de la práctica, y abajo dice «Iniciar»', not s['focus'] and s['full']['text'] == 'Iniciar' and 'M8.5 5.7c0-.8' in s['full']['d'] and s['open'], s['full'])
    c.close()

    # ---------- 6. si no caben los nombres: solo los iconos ----------
    print('== Si no caben los nombres, solo los iconos')
    c = phone(w=360, h=780); c.add_init_script(MOCK); seed(c)
    p = c.new_page(); watch(p)
    open_mz(p, '#juan-3', J316)
    p.tap('#mzSeg [data-p="memoria"]'); p.wait_for_timeout(400)
    s = p.evaluate(CTL)
    check('360 px, «De memoria» (v83): «Regresar» (la flecha) y «Listo»', s['back']['text'] == '' and s['ok']['text'] == 'Listo', [s['ic'], s['back'], s['ok']])
    p.screenshot(path=OUT + 'memoria_360.png')
    p.set_viewport_size({'width': 300, 'height': 780}); p.wait_for_timeout(600)
    s = p.evaluate(CTL)
    tiles = [s[k] for k in ('listen', 'rate', 'full')]
    check('300 px (v83): «Listo» sigue con su nombre', s['ok']['text'] == 'Listo' and s['rate']['all'].endswith('×'), [s['ic'], s['ok']])
    p.screenshot(path=OUT + 'memoria_300.png')
    p.set_viewport_size({'width': 390, 'height': 780}); p.wait_for_timeout(600)
    s = p.evaluate(CTL)
    check('…y al haber lugar otra vez, con sus nombres', not s['ic'] and s['ok']['text'] == 'Listo' and s['full']['text'] == 'Iniciar', [s['ic']])
    c.close()

    # ---------- 7. modo oscuro: el del centro, claro ----------
    c = phone(); c.add_init_script(MOCK); seed(c)
    p = c.new_page(); watch(p); p.emulate_media(color_scheme='dark')
    open_mz(p, '#juan-11', J1135)
    s = p.evaluate(CTL)
    bgF, bgO = s['full']['bg'], s['on']['bg']
    lum = lambda c_: sum(int(x) for x in re.findall(r'\d+', c_)[:3])
    check('modo oscuro: «Iniciar» y «Siguiente nivel» en verde (v83)', bgF == 'rgb(35, 134, 54)' and bgO == bgF, [bgF, bgO])
    p.screenshot(path=OUT + 'oscuro.png')
    c.close()

    # ---------- 8. sin voces: «Iniciar» sigue al centro ----------
    c = phone(); seed(c); c.add_init_script("window.SpeechSynthesisUtterance = undefined;")
    p = c.new_page(); watch(p)
    open_mz(p, '#juan-3', J316)
    s = p.evaluate(CTL)
    check('sin voces: no hay bocina ni velocidad (su lugar, vacío) y «Iniciar» sigue al centro', s['audVis'] == 'hidden' and s['listen'] is None and (lambda r_, row_: r_[0] >= row_[0] + row_[2] / 3 - 2 and r_[0] + r_[2] <= row_[0] + 2 * row_[2] / 3 + 2)(s['full']['r'], s['row']), [s['audVis'], s['full']['r'], s['row']])
    c.close()

    # ---------- 9. «Repasar los de hoy»: «Siguiente» ----------
    items = [{'v': J316, 'x': 0, 'k': 'rv', 't': 1, 'b': 1, 'd': 0, 'r': 1, 'f': 1, 'n': 1}, {'v': J1135, 'x': 0, 'k': 'rv', 't': 2, 'b': 1, 'd': 0, 'r': 1, 'f': 1, 'n': 1}]
    c = phone(); c.add_init_script(MOCK); seed(c, items=items)
    p = c.new_page(); watch(p)
    p.goto(base); p.wait_for_selector('#listBody .rd-v', timeout=60000); p.wait_for_timeout(500)
    p.tap('#tabbar .tab[data-tab="mz"]'); p.wait_for_timeout(400); p.tap('#mzGo'); p.wait_for_timeout(1000)
    p.evaluate("() => document.querySelector('#mzSeg [data-p=\"memoria\"]').click()"); p.wait_for_timeout(400)   # (v78: cada uno empieza en «Leer»)
    s = p.evaluate(CTL)
    check('«Repasar los de hoy»: «Listo» (v76), con la cita del que sigue en su nombre', s['step'] == 'memoria' and s['ok']['text'] == 'Listo' and s['ok']['title'] == 'Listo; sigue Juan 11:35' and s['ok']['fits'], s['ok'])
    p.screenshot(path=OUT + 'repaso.png')
    p.tap('#mzOk'); p.wait_for_timeout(900)
    p.evaluate("() => document.querySelector('#mzSeg [data-p=\"memoria\"]').click()"); p.wait_for_timeout(400)   # (v78: cada uno empieza en «Leer»)
    s = p.evaluate(CTL)
    check('…que abre el siguiente; en el último, «Listo»', s['title'] == 'Juan 11:35' and s['ok']['text'] == 'Listo' and s['ok']['title'] == 'Listo', [s['title'], s['ok']])
    c.close()

    # ---------- 10. computadora ----------
    c = ctx(b, ver='rv', viewport={'width': 1280, 'height': 860}); seed(c)
    p = c.new_page(); watch(p)
    p.goto(base + '#juan-3'); p.wait_for_selector('.rd-v[data-v="%d"] .rd-n' % J316, timeout=60000); p.wait_for_timeout(600)
    p.click('.rd-v[data-v="%d"] .rd-n' % J316); p.wait_for_timeout(500); p.click('#rdsMz'); p.wait_for_timeout(900)
    s = p.evaluate(CTL)
    cw = [x[2] for x in s['cells']]
    check('computadora: también en tres partes iguales, con sus nombres', max(cw) - min(cw) <= 1 and not s['ic'] and s['full']['text'] == 'Iniciar' and s['on']['text'] == 'Siguiente nivel', cw)
    p.screenshot(path=OUT + 'compu.png')
    c.close()

    check('sin errores en la consola', not errs, errs[:5])
    b.close()
print('FALLAS:', len(fails)); [print('  -', f) for f in fails]
