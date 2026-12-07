"""v69: «Memorizar» — versículos de memoria con repasos espaciados (hoja, menú ⋮, lista, tarjeta de inicio, copia)."""
import sys, os, json, re, math
sys.path.insert(0, '.'); sys.path.insert(0, './rojo')
from fontpeek import ctx, estudio
import vref
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots69/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:400] if info != '' else ''))
    if not cond: fails.append(name)
MOCK = re.search(r"MOCK = r'''(.*?)'''", open('./shot41.py', encoding='utf-8').read(), re.S).group(1)
R = vref.parse_usfm_ref
J316, J317, S231, S236, A25 = R('JHN 3:16'), R('JHN 3:17'), R('PSA 23:1'), R('PSA 23:6'), R('ACT 24:25')
RV = open('../build/data/rv1909.txt', encoding='utf-8').read().split('\n')
BES = open('../build/data/bes.txt', encoding='utf-8').read().split('\n')
words = lambda t: re.findall(r'[^\W_]+', t)
TODAY = "Math.floor((Date.now() - new Date().getTimezoneOffset() * 60000) / 864e5)"
ST = "() => JSON.parse(localStorage.getItem('conexiones-biblia-memorizar') || '[]')"
DLG = """() => { const d = document.getElementById('mzDlg'), tx = document.getElementById('mzTx'), ws = [...tx.querySelectorAll('.mz-w')];
  const vis = (e) => getComputedStyle(e).color !== 'rgba(0, 0, 0, 0)';
  return { open: d.open, title: document.getElementById('mzTitle').textContent, meta: document.getElementById('mzMeta').textContent,
    step: (document.querySelector('#mzSeg [aria-pressed="true"]') || {}).dataset?.p, tip: document.getElementById('mzTip').textContent,
    words: ws.map((w) => w.textContent), n: ws.length, shown: ws.filter((w) => vis(w.querySelector('.mz-b')) || !w.querySelector('.mz-b').textContent && vis(w.querySelector('.mz-a'))).length,
    full: ws.filter((w) => vis(w.querySelector('.mz-a')) && (vis(w.querySelector('.mz-b')) || !w.querySelector('.mz-b').textContent)).length,
    firsts: ws.filter((w) => vis(w.querySelector('.mz-a'))).length, hid: ws.filter((w) => w.classList.contains('h')).length,
    wj: ws.filter((w) => w.classList.contains('wj')).length, wjc: ws[0] ? getComputedStyle(ws[0]).color : null,
    sups: [...tx.querySelectorAll('.mz-vn')].map((x) => x.textContent), txt: tx.textContent, h: Math.round(tx.getBoundingClientRect().height),
    lv: document.getElementById('mzLv').textContent, prog: document.getElementById('mzProg').textContent,
    res: !document.getElementById('mzRes').hidden, rt: document.getElementById('mzRt').textContent, rn: document.getElementById('mzRn').textContent,
    ok: document.getElementById('mzOk').title, cur: ws.findIndex((w) => w.classList.contains('cur')),
    mal: ws.filter((w) => w.classList.contains('mal')).length, pista: ws.filter((w) => w.classList.contains('pista')).length,
    foc: document.activeElement && document.activeElement.id, listen: !document.getElementById('mzListen').hidden && document.getElementById('mzListen').getAttribute('aria-label'),
    rows: ['mzOcultar', 'mzMem'].filter((id) => !document.getElementById(id).hidden), on: document.getElementById('mzOn').hidden ? null : document.querySelector('#mzOn span').textContent, list: document.getElementById('mzList').open }; }"""
LIST = """() => ({ open: document.getElementById('mzList').open, go: !document.getElementById('mzGo').hidden && document.querySelector('#mzGo span').textContent,
  items: [...document.querySelectorAll('#mzUl .mzl-it')].map((b) => [b.querySelector('.stl-t').textContent, (b.querySelector('.mzl-tx') || {}).textContent || '', b.querySelector('.stl-m').textContent]),
  msg: document.getElementById('mzMsg').textContent, empty: (document.querySelector('#mzUl .stl-empty') || {}).textContent || '' })"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    def seed(c, mode=None, items=None):
        js = []
        if mode: js.append("localStorage.setItem('conexiones-biblia-modo', '%s');" % mode)
        if items is not None: js.append("localStorage.setItem('conexiones-biblia-memorizar', %s);" % json.dumps(json.dumps(items)))
        c.add_init_script("try { if (!sessionStorage.getItem('seed')) { sessionStorage.setItem('seed', 1); %s } } catch (e) {}" % ' '.join(js))
    def typed(p, s):
        p.keyboard.type(s, delay=8); p.wait_for_timeout(250)

    # ---------- 1. desde la hoja del versículo (Lectura, teléfono) ----------
    print('== Desde la hoja (Lectura)')
    c = ctx(b, ver='rv', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    c.add_init_script(MOCK); seed(c, mode='lectura')
    p = c.new_page(); watch(p)
    p.goto(base + '#juan-3'); p.wait_for_selector('.rd-v[data-v="%d"] .rd-n' % J316, timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(800)
    today = p.evaluate(TODAY)
    p.evaluate("(v) => document.querySelector('.rd-v[data-v=\"' + v + '\"]').scrollIntoView({ block: 'center' })", J316); p.wait_for_timeout(300)
    p.tap('.rd-v[data-v="%d"] .rd-n' % J316); p.wait_for_timeout(500)
    check('la hoja tiene «Memorizar»', p.is_visible('#rdsMz') and p.inner_text('#rdsMz') == 'Memorizar')
    p.screenshot(path=OUT + 'hoja.png')
    p.tap('#rdsMz'); p.wait_for_timeout(700)
    s = p.evaluate(DLG)
    exp = words(RV[J316])
    check('abre «Juan 3:16» para practicar, en «Leer», y lo agrega a la lista', s['open'] and s['title'] == 'Juan 3:16' and s['step'] == 'leer' and s['meta'] == 'Se agregó a «Mis versículos de memoria».' and not p.evaluate("document.getElementById('rdSheet').open"), s)
    check('…con todas sus palabras, tal cual', s['words'] == exp and s['full'] == s['n'] == len(exp), [len(exp), s['n'], s['words'][:6]])
    check('…en rojo (son palabras de Jesús)', s['wj'] == s['n'] and s['wjc'] == 'rgb(179, 38, 30)', [s['wj'], s['wjc']])
    st = p.evaluate(ST)
    check('se guarda: versión, caja 0, para hoy', len(st) == 1 and st[0]['v'] == J316 and st[0]['x'] == 0 and st[0]['k'] == 'rv' and st[0]['b'] == 0 and st[0]['d'] == today and st[0]['n'] == 0, st)
    check('Leer: «Escuchar» y «Siguiente nivel» (v75: los botones de abajo; v76: «Siguiente»; v82: «Siguiente nivel»)', s['rows'] == [] and s['on'] == 'Siguiente nivel' and s['listen'] == 'Escuchar' and s['tip'].startswith('Léelo con calma'), s)
    p.screenshot(path=OUT + 'leer.png')
    p.tap('#mzListen'); p.wait_for_timeout(400)
    log = p.evaluate('window.__tts.log.map((x) => x.text)')
    check('«Escuchar» dice el versículo (v75: la cita, solo al final)', len(log) >= 1 and log[0].startswith('Porque de tal manera') and p.evaluate(DLG)['listen'] in ('Detener', 'Escuchar'), log)
    p.wait_for_timeout(600)
    log = p.evaluate('window.__tts.log.map((x) => x.text)')
    check('…hasta el final (y la cita)', ' '.join(log).startswith('Porque de tal manera') and log[-1] == 'Juan 3, versículo 16.' and p.evaluate(DLG)['listen'] == 'Escuchar', log)
    h0 = s['h']
    # Ocultar
    p.tap('#mzOn'); p.wait_for_timeout(300)
    s = p.evaluate(DLG); n = s['n']
    check('Ocultar: una cuarta parte de las palabras, con su raya (el texto no se mueve)', s['step'] == 'ocultar' and s['hid'] == math.ceil(n / 4) and s['full'] == n - s['hid'] and s['lv'] == 'Ocultas: %d de %d' % (math.ceil(n / 4), n) and abs(s['h'] - h0) <= 2, [s['hid'], s['full'], s['lv'], s['h'], h0])
    p.screenshot(path=OUT + 'ocultar.png')
    hid1 = p.evaluate("() => [...document.querySelectorAll('#mzTx .mz-w.h')].map((w) => +w.dataset.i)")
    for _ in range(3): p.tap('#mzMore'); p.wait_for_timeout(120)
    s = p.evaluate(DLG)
    hid4 = p.evaluate("() => [...document.querySelectorAll('#mzTx .mz-w.h')].map((w) => +w.dataset.i)")
    check('«+» oculta más, hasta todas (y las de antes siguen ocultas)', s['hid'] == n and set(hid1) <= set(hid4) and p.is_disabled('#mzMore') and not p.is_disabled('#mzLess'), [s['hid'], n])
    p.tap('#mzLess'); p.tap('#mzLess'); p.wait_for_timeout(150)
    s = p.evaluate(DLG)
    check('«−» oculta menos', s['hid'] == math.ceil(n * 2 / 4), [s['hid']])
    i0 = p.evaluate("() => +document.querySelector('#mzTx .mz-w.h').dataset.i")
    p.tap('#mzTx .mz-w[data-i="%d"]' % i0); p.wait_for_timeout(150)
    s1 = p.evaluate(DLG)
    check('tocar una raya muestra su palabra', s1['full'] == s['full'] + 1)
    p.tap('#mzTx .mz-w[data-i="%d"]' % i0); p.wait_for_timeout(150)
    check('…y tocarla otra vez la oculta', p.evaluate(DLG)['full'] == s['full'])
    # Iniciales
    p.tap('#mzOn'); p.wait_for_timeout(250)
    s = p.evaluate(DLG)
    single = sum(1 for w in exp if len(w) == 1)
    check('Iniciales: se ve solo la primera letra de cada palabra', s['step'] == 'letras' and s['firsts'] == n and s['full'] == single, [s['firsts'], s['full'], single])
    p.screenshot(path=OUT + 'iniciales.png')
    # De memoria, perfecto
    p.tap('#mzOn'); p.wait_for_timeout(300)
    s = p.evaluate(DLG)
    check('De memoria: todo oculto, el cuadro listo para escribir y la primera palabra marcada', s['step'] == 'memoria' and s['full'] == 0 and s['firsts'] == 0 and s['foc'] == 'mzIn' and s['cur'] == 0 and s['prog'] == 'Palabra 1 de %d' % n, s)
    ini = ''.join(w[0] for w in s['words'])
    typed(p, ini[:10])
    s = p.evaluate(DLG)
    check('cada letra correcta muestra su palabra', s['full'] == 10 and s['cur'] == 10 and s['prog'] == 'Palabra 11 de %d' % n, [s['full'], s['cur'], s['prog']])
    p.screenshot(path=OUT + 'memoria_a_medias.png')
    typed(p, ini[10:].upper())
    s = p.evaluate(DLG)
    check('al terminar sin errores: «¡Perfecto!» y el repaso de mañana', s['res'] and s['rt'] == '¡Perfecto! Lo dijiste completo.' and s['rn'] == 'Próximo repaso: mañana.' and s['ok'] == 'Listo' and s['meta'] == 'RV1909 · Próximo repaso: mañana', s)
    st = p.evaluate(ST)[0]
    check('se guarda: caja 1, para mañana, un acierto hoy', st['b'] == 1 and st['d'] == today + 1 and st['r'] == today and st['n'] == 1, st)
    p.screenshot(path=OUT + 'memoria_perfecto.png')
    # otra vez, con errores: no cambia el repaso (ya lo repasó hoy)
    p.tap('#mzAgain'); p.wait_for_timeout(300)
    s = p.evaluate(DLG)
    check('«Otra vez» empieza de nuevo', not s['res'] and s['full'] == 0 and s['cur'] == 0 and s['foc'] == 'mzIn', s)
    bad = ''.join(('x' if i in (2, 5, 9) else c) for i, c in enumerate(ini))
    typed(p, bad)
    s = p.evaluate(DLG)
    check('con 3 errores: los marca y dice cuántos', s['mal'] == 3 and s['rt'] == 'Sigue practicando: 3 errores en %d palabras.' % n and s['rn'] == 'Ya lo repasaste hoy. Próximo repaso: mañana.', [s['mal'], s['rt'], s['rn']])
    check('…y el repaso no cambia', p.evaluate(ST)[0]['b'] == 1)
    p.screenshot(path=OUT + 'memoria_errores.png')
    p.tap('#mzAgain'); p.wait_for_timeout(200)
    p.tap('#mzHint'); p.tap('#mzHint'); p.wait_for_timeout(150)
    s = p.evaluate(DLG)
    check('«Pista» muestra la palabra que sigue (y el cuadro sigue listo)', s['pista'] == 2 and s['cur'] == 2 and s['prog'] == 'Palabra 3 de %d · 2 pistas' % n and s['foc'] == 'mzIn', s)
    typed(p, ini[2:])
    s = p.evaluate(DLG)
    check('…y al final cuenta las pistas', s['rt'] == 'Sigue practicando: 2 pistas en %d palabras.' % n, s['rt'])
    p.tap('#mzOk'); p.wait_for_timeout(300)
    check('«Listo» cierra', not p.evaluate(DLG)['open'])
    # el menú ⋮: Lectura de Juan 3 (36 versículos): sin «Memorizar»; «Mis versículos de memoria», sin número (nada para hoy)
    p.tap('#lsMenuBtn' if p.is_visible('#lsMenuBtn') else '#rdMenuBtn'); p.wait_for_timeout(300)
    check('menú ⋮ con un capítulo largo: sin «Memorizar» (v82: «Mis versículos de memoria», solo abajo)', not p.is_visible('#lsMz') and not p.query_selector('#lsMzList'))
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    # Salmos 23 (6 versículos), en Lectura: «Memorizar» con todo el salmo, sin su título
    p.goto(base + '#salmos-23'); p.wait_for_selector('.rd-v[data-v="%d"]' % S231, timeout=60000); p.wait_for_timeout(700)
    p.tap('#lsMenuBtn' if p.is_visible('#lsMenuBtn') else '#rdMenuBtn'); p.wait_for_timeout(300)
    check('menú ⋮ con un pasaje corto (Salmos 23): «Memorizar»', p.is_visible('#lsMz'))
    p.screenshot(path=OUT + 'menu.png')
    p.tap('#lsMz'); p.wait_for_timeout(700)
    s = p.evaluate(DLG)
    exp23 = [w for i in range(S231, S236 + 1) for w in words(RV[i])]
    check('Salmos 23:1-6: con sus números, sin «Salmo de David»', s['title'] == 'Salmos 23:1-6' and s['sups'] == ['1', '2', '3', '4', '5', '6'] and 'Salmo de David' not in s['txt'] and s['words'][:4] == ['Jehová', 'es', 'mi', 'pastor'] and s['n'] == len(exp23) - 3, [s['title'], s['sups'], s['words'][:5], s['n'], len(exp23)])
    p.screenshot(path=OUT + 'salmo23.png')
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    c.close()

    # ---------- 2. la lista, el repaso de hoy y la tarjeta de inicio ----------
    print('== La lista')
    c = ctx(b, ver='rv', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    c.add_init_script(MOCK)
    p = c.new_page(); watch(p)
    p.goto(base); p.wait_for_selector('#listBody .rd-v', timeout=60000); p.wait_for_timeout(400)
    today = p.evaluate(TODAY)
    check('al abrir, sin versículos, «Memorizar» (abajo) sin número', p.evaluate("() => { const n = document.querySelector('#tabbar .tab-n'); return n.hidden ? '' : n.textContent; }") == '', p.evaluate("() => { const n = document.querySelector('#tabbar .tab-n'); return n.hidden ? '' : n.textContent; }"))
    p.screenshot(path=OUT + 'inicio_vacio.png')
    p.tap('#tabbar .tab[data-tab="mz"]'); p.wait_for_timeout(400)
    s = p.evaluate(LIST)
    check('la lista vacía explica cómo agregar', s['open'] and s['empty'].startswith('Todavía no tienes versículos de memoria') and not s['go'], s)
    p.fill('#mzAddIn', 'Juan 3:16; Salmos 23:1-3'); p.press('#mzAddIn', 'Enter'); p.wait_for_timeout(400)
    s = p.evaluate(LIST)
    check('agregar dos a la vez (con el mismo día de repaso, en el orden de la Biblia)', s['msg'] == 'Se agregó Juan 3:16; Salmos 23:1-3.' and [x[0] for x in s['items']] == ['Salmos 23:1-3', 'Juan 3:16'] and s['go'] == 'Repasar los de hoy (2)' and all(x[2] == 'RV1909 · Nuevo · para practicar hoy' for x in s['items']), s)
    check('…cada uno con el principio de su texto', s['items'][0][1].startswith('Jehová es mi pastor') and s['items'][1][1].startswith('Porque de tal manera'), s['items'])
    p.fill('#mzAddIn', 'Juan 3:16'); p.press('#mzAddIn', 'Enter'); p.wait_for_timeout(300)
    check('uno que ya está no se repite', p.evaluate(LIST)['msg'] == 'Ya estaba Juan 3:16.' and len(p.evaluate(LIST)['items']) == 2, p.evaluate(LIST)['msg'])
    p.fill('#mzAddIn', 'Juan 3'); p.press('#mzAddIn', 'Enter'); p.wait_for_timeout(300)
    check('un capítulo largo no: hasta 12 versículos', p.evaluate(LIST)['msg'] == 'Para memorizar, elige hasta 12 versículos (Juan 3:1-36 tiene más).', p.evaluate(LIST)['msg'])
    p.fill('#mzAddIn', 'Jaun 3:16'); p.press('#mzAddIn', 'Enter'); p.wait_for_timeout(300)
    check('una cita mal escrita lo dice', p.evaluate(LIST)['msg'] != '' and p.evaluate("document.getElementById('mzMsg').classList.contains('err')"), p.evaluate(LIST)['msg'])
    p.screenshot(path=OUT + 'lista.png')
    # quitar y deshacer
    p.tap('#mzUl li:nth-child(1) .mzl-x:not(.mzl-sh)'); p.wait_for_timeout(300); p.tap('#mzUl .mzl-yes'); p.wait_for_timeout(300)   # (v77: pide confirmarlo)
    s = p.evaluate(LIST)
    check('× lo quita, con «Deshacer»', [x[0] for x in s['items']] == ['Juan 3:16'] and s['msg'] == 'Se quitó Salmos 23:1-3. Deshacer' and len(p.evaluate(ST)) == 1 and p.evaluate("() => document.activeElement && document.activeElement.textContent") == 'Deshacer', s)
    p.tap('#mzMsg .linkbtn'); p.wait_for_timeout(300)
    s = p.evaluate(LIST)
    check('«Deshacer» lo vuelve a poner', [x[0] for x in s['items']] == ['Salmos 23:1-3', 'Juan 3:16'] and s['msg'] == 'Se volvió a poner Salmos 23:1-3.' and len(p.evaluate(ST)) == 2, s)
    # repasar los de hoy: uno tras otro
    p.tap('#mzGo'); p.wait_for_timeout(600)
    s = p.evaluate(DLG)
    check('«Repasar los de hoy» abre el primero (nuevo: en «Leer»)', s['open'] and s['title'] == 'Salmos 23:1-3' and s['step'] == 'leer' and s['sups'] == ['1', '2', '3'] and s['list'], s)
    p.tap('#mzSeg [data-p="memoria"]'); p.wait_for_timeout(250)
    ini = ''.join(w[0] for w in p.evaluate(DLG)['words'])
    typed(p, ini)
    s = p.evaluate(DLG)
    check('…al terminar, «Listo» (sigue Juan 3:16)', s['res'] and s['ok'] == 'Listo; sigue Juan 3:16', s['ok'])
    p.tap('#mzOk'); p.wait_for_timeout(600)
    s = p.evaluate(DLG)
    check('…que abre el siguiente', s['open'] and s['title'] == 'Juan 3:16' and s['step'] == 'leer', s)
    # mal: queda para hoy; luego bien: mañana
    p.tap('#mzSeg [data-p="memoria"]'); p.wait_for_timeout(250)
    ini = ''.join(w[0] for w in p.evaluate(DLG)['words'])
    typed(p, 'q' * len(ini))
    s = p.evaluate(DLG); st = [x for x in p.evaluate(ST) if x['v'] == J316][0]
    check('dicho mal: «Sigue practicando» y sigue para hoy', s['rt'] == 'Sigue practicando: %d errores en %d palabras.' % (sum(1 for ch in ini if ch.lower() != 'q'), len(ini)) and s['rn'] == 'Practícalo otra vez: sigue en tus repasos de hoy.' and st['b'] == 0 and st['d'] == today and st['f'] == today, [s['rt'], s['rn'], st])
    check('…y como era el último del repaso, el botón dice «Listo»', s['ok'] == 'Listo', s['ok'])
    p.tap('#mzAgain'); p.wait_for_timeout(200)
    typed(p, ini)
    st = [x for x in p.evaluate(ST) if x['v'] == J316][0]
    check('dicho bien después: para mañana', st['b'] == 1 and st['d'] == today + 1 and st['r'] == today and p.evaluate(DLG)['rn'] == 'Próximo repaso: mañana.', st)
    p.tap('#mzOk'); p.wait_for_timeout(400)
    s = p.evaluate(LIST)
    check('la lista se pone al día: nada para hoy', s['open'] and not s['go'] and all(x[2] == 'RV1909 · Próximo repaso: mañana' for x in s['items']), s)
    p.tap('#mzLX'); p.wait_for_timeout(300)
    check('«Memorizar» (abajo): sin número si ninguno toca hoy', p.evaluate("() => { const n = document.querySelector('#tabbar .tab-n'); return n.hidden ? '' : n.textContent; }") == '', p.evaluate("() => { const n = document.querySelector('#tabbar .tab-n'); return n.hidden ? '' : n.textContent; }"))
    c.close()

    # ---------- 3. el paso del tiempo: lo que toca hoy, el menú con su número, «De memoria ✓» ----------
    print('== Los repasos')
    c = ctx(b, ver='rv', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    p0 = c.new_page(); p0.goto(base); p0.wait_for_selector('#listBody .rd-v', timeout=60000)
    today = p0.evaluate(TODAY); p0.close()
    items = [{'v': J316, 'x': 0, 'k': 'rv', 't': 1, 'b': 3, 'd': today - 1, 'r': today - 5, 'f': -1, 'n': 3},
             {'v': S231, 'x': 2, 'k': 'rv', 't': 2, 'b': 6, 'd': today + 25, 'r': today - 5, 'f': -1, 'n': 6},
             {'v': A25, 'x': 0, 'k': 'bes', 't': 3, 'b': 1, 'd': today, 'r': today - 1, 'f': -1, 'n': 1}]
    seed(c, mode='estudio', items=items)
    p = c.new_page(); watch(p)
    p.goto(base); p.wait_for_selector('#listBody .rd-v', timeout=60000); p.wait_for_timeout(400)
    check('«Memorizar» (abajo): 2 para repasar hoy', p.evaluate("() => { const n = document.querySelector('#tabbar .tab-n'); return n.hidden ? '' : n.textContent; }") == '2', p.evaluate("() => { const n = document.querySelector('#tabbar .tab-n'); return n.hidden ? '' : n.textContent; }"))
    p.screenshot(path=OUT + 'inicio.png')
    estudio(p)                                          # (v77: la app abre en Lectura; esta parte es en Estudio)
    p.goto(base + '#juan-3:16'); p.wait_for_selector('#listBody .lv-head .lv-hr', timeout=60000); p.wait_for_timeout(600)
    p.tap('#lsMenuBtn'); p.wait_for_timeout(300)
    check('menú ⋮: «Memorizar» (un versículo); abajo, «Memorizar» con 2', p.is_visible('#lsMz') and p.evaluate("() => document.querySelector('#tabbar .tab[data-tab=\"mz\"] .tab-n').textContent") == '2')
    p.screenshot(path=OUT + 'menu_numero.png')
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    p.tap('#tabbar .tab[data-tab="mz"]'); p.wait_for_timeout(600)   # (v82: ya no en ⋮)
    s = p.evaluate(LIST)
    check('la lista: primero lo de hoy (también lo atrasado), luego lo demás', [x[0] for x in s['items']] == ['Juan 3:16', 'Hechos 24:25', 'Salmos 23:1-3'] and s['items'][0][2] == 'RV1909 · Para repasar hoy' and s['items'][1][2] == 'BES · Para repasar hoy' and s['items'][2][2].startswith('RV1909 · De memoria ✓ · Próximo repaso: en 25 días (') and s['go'] == 'Repasar los de hoy (2)', s)
    check('…cada uno en su versión (Hechos 24:25 en la BES)', s['items'][1][1].startswith(BES[A25][:20]), [s['items'][1][1][:40], BES[A25][:40]])
    p.screenshot(path=OUT + 'lista_repasos.png')
    p.tap('#mzUl li:nth-child(1) .mzl-it'); p.wait_for_timeout(600)
    s = p.evaluate(DLG)
    check('uno que ya se practicó abre en «Leer», como todos (v78; antes, en «De memoria»)', s['step'] == 'leer' and s['meta'] == 'RV1909 · Para repasar hoy', s)
    p.tap('#mzSeg [data-p="memoria"]'); p.wait_for_timeout(400); s = p.evaluate(DLG)
    check('…y en «De memoria», el teclado listo', s['step'] == 'memoria' and s['foc'] == 'mzIn', s)
    ini = ''.join(w[0] for w in s['words'])
    typed(p, ini[:-1] + ('z' if ini[-1] != 'z' else 'y'))
    st = [x for x in p.evaluate(ST) if x['v'] == J316][0]
    check('con 1 error en 26 palabras cuenta como bien: caja 4, en 7 días', p.evaluate(DLG)['rt'] == '¡Muy bien! 1 error en %d palabras.' % len(ini) and st['b'] == 4 and st['d'] == today + 7 and st['n'] == 4, [p.evaluate(DLG)['rt'], st])
    p.tap('#mzX'); p.wait_for_timeout(300)
    p.tap('#mzUl li:nth-child(1) .mzl-it'); p.wait_for_timeout(600)   # ahora el primero es Hechos 24:25 (BES)
    s = p.evaluate(DLG)
    check('Hechos 24:25 en la BES', s['title'] == 'Hechos 24:25' and s['words'] == words(BES[A25]), [s['title'], s['words'][:5]])
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    check('Esc cierra la práctica y deja la lista', not p.evaluate(DLG)['open'] and p.evaluate(LIST)['open'])
    # (v82: sin copia de seguridad: los versículos de memoria van en tu cuenta)
    c.close()

    # ---------- 4. pantallas: 360 px, oscuro y computadora ----------
    print('== Pantallas')
    for (tag, kw, extra) in [('360', dict(viewport={'width': 360, 'height': 740}, device_scale_factor=2, is_mobile=True, has_touch=True), {}),
                             ('oscuro', dict(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme='dark'), {}),
                             ('compu', dict(viewport={'width': 1280, 'height': 820}), {})]:
        c = ctx(b, ver='rv', **kw); seed(c, mode='estudio')
        p = c.new_page(); watch(p)
        p.goto(base + '#juan-3:16'); p.wait_for_selector('#listBody .lv-head .lv-hr', timeout=60000); p.wait_for_timeout(600)
        p.click('#lsMenuBtn'); p.wait_for_timeout(250); p.click('#lsMz'); p.wait_for_timeout(700)
        seg = p.evaluate("() => [...document.querySelectorAll('#mzSeg button > span')].map((x) => [x.textContent, x.scrollWidth <= x.clientWidth + 1, parseFloat(getComputedStyle(x).fontSize)])")
        check(f'{tag}: los cuatro pasos caben con su nombre completo', all(x[1] for x in seg), seg)
        p.screenshot(path=OUT + f'{tag}_leer.png')
        p.click('#mzSeg [data-p="ocultar"]'); p.click('#mzMore'); p.wait_for_timeout(200)
        p.screenshot(path=OUT + f'{tag}_ocultar.png')
        p.click('#mzSeg [data-p="memoria"]'); p.wait_for_timeout(250)
        ini = ''.join(w[0] for w in p.evaluate(DLG)['words'])
        typed(p, ini[:12] + 'x' + ini[13:16])
        p.screenshot(path=OUT + f'{tag}_memoria.png')
        foot = p.evaluate("() => { const f = document.getElementById('mzFoot').getBoundingClientRect(), m = document.getElementById('mzMem').getBoundingClientRect(), d = document.getElementById('mzDlg').getBoundingClientRect(); return [Math.round(f.bottom), Math.round(d.bottom), m.top >= f.top && m.bottom <= f.bottom]; }")
        check(f'{tag}: lo de escribir queda abajo de la ventana, a la vista (v75: junto con los botones de abajo)', abs(foot[0] - foot[1]) <= 2 and foot[2], foot)
        c.close()

    # ---------- 5. teclados que arman la palabra (Gboard): solo cuentan las letras nuevas; una sugerencia no ----------
    print('== Teclado que arma palabras')
    c = ctx(b, ver='rv', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True); seed(c, mode='estudio')
    p = c.new_page(); watch(p)
    p.goto(base + '#juan-3:16'); p.wait_for_selector('#listBody .lv-head .lv-hr', timeout=60000); p.wait_for_timeout(600)
    p.tap('#lsMenuBtn'); p.wait_for_timeout(250); p.tap('#lsMz'); p.wait_for_timeout(700)
    p.tap('#mzSeg [data-p="memoria"]'); p.wait_for_timeout(300)
    SIM = """(steps) => { const inp = document.getElementById('mzIn'); for (const [v, comp, kind] of steps) {
        if (kind === 'start') inp.dispatchEvent(new CompositionEvent('compositionstart', { data: '' }));
        inp.value = v; inp.dispatchEvent(new InputEvent('input', { isComposing: comp, inputType: comp ? 'insertCompositionText' : 'insertText', data: v.slice(-1) }));
        if (kind === 'end') inp.dispatchEvent(new CompositionEvent('compositionend', { data: v })); }
      const ws = [...document.querySelectorAll('#mzTx .mz-w')]; return [ws.findIndex((w) => w.classList.contains('cur')), ws.filter((w) => w.classList.contains('mal')).length]; }"""
    r1 = p.evaluate(SIM, [['P', True, 'start'], ['Pd', True, ''], ['Pdt', True, '']])
    r2 = p.evaluate(SIM, [['Podemos', True, ''], ['Podemos ', False, 'end']]); p.wait_for_timeout(50)
    r3 = p.evaluate(SIM, [['m', True, 'start'], ['ma', True, ''], ['ma', False, 'end']])
    check('letra por letra mientras el teclado arma la palabra; la sugerencia que la cambia no cuenta', r1 == [3, 0] and r2 == [3, 0] and r3 == [5, 0] and p.evaluate("() => document.getElementById('mzIn').value") == '', [r1, r2, r3])
    c.close()

    check('sin errores en la consola', not errs, errs[:5])
    b.close()
print('FALLAS:', len(fails)); [print('  -', f) for f in fails]
