"""v79: más ligera para teléfonos lentos. Lectura, Memorizar y la hoja de un versículo solo esperan a sus libros; las
conexiones se bajan al estudiar (o en segundo plano, sin ahorro de datos); el texto, por libros; fallas y reintentos."""
import sys, os, json, re, time
sys.path.insert(0, '.'); sys.path.insert(0, './rojo')
from fontpeek import ctx
from fontpeek import cfg_open, cfg_close, set_ver, set_size, set_wj, cur_ver, cur_size   # v84: la configuración (el engrane de abajo)
import vref
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OLD = 'http://127.0.0.1:8771/index.html'          # la v78 publicada (todo el texto de una vez)
OUT = '../shots79/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:500] if info != '' else ''))
    if not cond: fails.append(name)
R = vref.parse_usfm_ref
H412 = R('HEB 4:12')
MZH = open('../mzhash.txt').read().strip()
# fetch con su hora y prioridad; y la hora en que aparece el texto de Lectura
SPY = r"""(() => {
  window.__f = []; const of = window.fetch;
  window.fetch = function (u, o) { window.__f.push([String(u).replace(/^(.*\/)?data\//, ''), performance.now(), (o && o.priority) || '']); return of.apply(this, arguments); };
  new MutationObserver(() => { if (!window.__t) { const v = document.querySelector('#listBody .rd-v'); if (v && v.textContent.length > 20) window.__t = performance.now(); } })
    .observe(document, { subtree: true, childList: true });
})();"""
AHORRO = "Object.defineProperty(navigator, 'connection', { configurable: true, value: { saveData: true, effectiveType: '4g', addEventListener() {}, removeEventListener() {} } });"
def data_before(p, t='__t'):
    return sorted(f[0] for f in p.evaluate('window.__f') if f[1] <= p.evaluate('window.' + t))
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text and 'Failed to load resource' not in m.text else None)
        return p
    def phone(ver=None, ahorro=False, modo=None, **kw):
        c = ctx(b, ver=ver, modo=modo, viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, **kw)
        c.add_init_script(SPY)
        if ahorro: c.add_init_script(AHORRO)
        return c
    def files(p): return [f[0] for f in p.evaluate('window.__f')]

    # ---------- 1. al abrir: Lectura solo espera a su libro; lo demás llega después ----------
    print('1. al abrir')
    c = phone(); p = watch(c.new_page())
    p.goto(base); p.wait_for_selector('#listBody .rd-v', timeout=60000)
    p.wait_for_function('window.__t > 0')
    first = data_before(p)
    check('al abrir (Juan 1), antes del texto solo se pidió Juan y el rojo', first == ['bes/43.txt', 'rojo.txt'], first)
    pri = {f[0]: f[2] for f in p.evaluate('window.__f')}
    check('el libro que se lee va con prioridad alta', pri.get('bes/43.txt') == 'high', pri.get('bes/43.txt'))
    check('título y texto de Juan 1', p.inner_text('#lsTitle') == 'Juan 1' and 'En el principio' in p.inner_text('#listBody'), p.inner_text('#lsTitle'))
    p.wait_for_function("window.__f.some(f => f[0] === 'refs.b64.txt')", timeout=60000)
    fs = files(p)
    books = [f for f in fs if f.startswith('bes/')]
    check('después, en segundo plano, los 66 libros (una vez cada uno) y luego las conexiones', len(books) == 66 and len(set(books)) == 66 and fs.index('refs.b64.txt') > max(fs.index(x) for x in books), (len(books), fs[-5:]))
    check('lo de segundo plano va con prioridad baja', all(f[2] == 'low' for f in p.evaluate('window.__f') if f[0] not in ('bes/43.txt', 'rojo.txt')), [f for f in p.evaluate('window.__f') if f[2] != 'low'][:4])
    check('no se pide nada de la RV1909 ni los archivos enteros de antes', not [f for f in fs if f.startswith('rv1909') or f in ('bes.txt', 'rv1909.txt')], [f for f in fs if 'rv' in f])
    p.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=60000)
    check('al llegar toda la Biblia, «Copiar el texto» se activa solo', True)
    p.click('#modeSeg [data-mode="estudio"]'); p.wait_for_selector('#listBody .ls-grp', timeout=60000)
    check('Estudio, con las conexiones ya bajadas: la lista sin esperar', p.locator('#listBody .ls-grp').count() > 5 and 'referencias con' in p.inner_text('#lsSub'), p.inner_text('#lsSub'))
    check('las conexiones se pidieron una sola vez', files(p).count('refs.b64.txt') == 1, files(p).count('refs.b64.txt'))
    p.screenshot(path=OUT + 'v79_estudio.png')
    c.close()

    # ---------- 2. con ahorro de datos: nada en segundo plano; Estudio las baja al entrar ----------
    print('2. ahorro de datos')
    c = phone(ahorro=True); p = watch(c.new_page())
    held = []
    c.route('**/data/refs.b64.txt', lambda r: held.append(r))
    p.goto(base); p.wait_for_selector('#listBody .rd-v', timeout=60000); p.wait_for_timeout(2500)
    check('con ahorro de datos solo baja lo que se lee', sorted(files(p)) == ['bes/43.txt', 'rojo.txt'], files(p))
    # la hoja de un versículo antes de las conexiones
    p.locator('#listBody .rd-n').nth(15).click(); p.wait_for_timeout(400)
    sheet = p.evaluate("[document.getElementById('rdSheet').open, document.getElementById('rdsRefs').innerText, document.getElementById('rdsTxt').innerText.slice(0, 60)]")
    check('la hoja del versículo: su texto enseguida y «Cargando las conexiones…»', sheet[0] and sheet[1].strip() == 'Cargando las conexiones…' and len(sheet[2]) > 20, sheet)
    check('la hoja pidió las conexiones con prioridad alta', [f for f in p.evaluate('window.__f') if f[0] == 'refs.b64.txt'][0][2] == 'high')
    p.wait_for_timeout(300)
    for r in held: r.continue_()
    held.clear()
    p.wait_for_function("document.querySelectorAll('#rdsRefs li a').length > 0", timeout=60000)
    n1 = p.evaluate("document.querySelectorAll('#rdsRefs li a').length")
    check('al llegar, sus conexiones más votadas', n1 == 3, n1)
    p.wait_for_function("[...document.querySelectorAll('#rdsRefs .rds-rt')].every(t => t.textContent.length > 10)", timeout=60000)
    check('y el texto de cada una (al llegar toda la Biblia)', True)
    p.screenshot(path=OUT + 'v79_hoja.png')
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    c.close()

    # Estudio sin las conexiones: «Cargando…», falla, «Reintentar»
    c = phone(ahorro=True); p = watch(c.new_page())
    mode = {'v': 'abort'}
    def refs_route(r):
        if mode['v'] == 'abort': r.abort()
        elif mode['v'] == 'hold': held.append(r)
        else: r.continue_()
    c.route('**/data/refs.b64.txt', refs_route)
    p.goto(base); p.wait_for_selector('#listBody .rd-v', timeout=60000); p.wait_for_timeout(500)
    p.click('#modeSeg [data-mode="estudio"]')
    p.wait_for_function("document.getElementById('lsSub').textContent.includes('No se pudieron cargar las conexiones')", timeout=30000)
    st = p.evaluate("[document.getElementById('lsTitle').textContent, document.getElementById('lsSub').innerText, !!document.querySelector('#lsSub button'), document.querySelectorAll('#listBody > *').length]")
    check('Estudio sin conexión a los datos: el pasaje, el aviso y «Reintentar»', st[0] == 'Juan 1' and 'Reintentar' in st[1] and st[2] and st[3] == 0, st)
    p.screenshot(path=OUT + 'v79_falla.png')
    mode['v'] = 'hold'
    p.click('#lsSub button'); p.wait_for_timeout(300)
    check('al reintentar: «Cargando las conexiones…»', p.inner_text('#lsSub') == 'Cargando las conexiones…', p.inner_text('#lsSub'))
    mode['v'] = 'ok'
    for r in held: r.continue_()
    held.clear()
    p.wait_for_selector('#listBody .ls-grp', timeout=60000)
    check('y al llegar, la lista', p.locator('#listBody .ls-grp').count() > 5 and 'referencias con' in p.inner_text('#lsSub'), p.inner_text('#lsSub'))
    p.wait_for_function("!document.querySelector('#listBody .lv-txt.wait')", timeout=60000)
    check('el texto de las conexiones llega después (toda la Biblia)', p.evaluate("document.querySelectorAll('#listBody .lv-txt').length") > 5)
    # el filtro por clase (cita, paralelo, eco) aparece con las conexiones
    check('el filtro por clase se puede usar', p.evaluate("!document.getElementById('kinds').hidden || !document.querySelector('#kinds')"), p.evaluate("document.getElementById('kinds') && document.getElementById('kinds').hidden"))
    c.close()

    # ---------- 3. un enlace a Estudio: espera solo a las conexiones (y luego el texto) ----------
    print('3. enlace a Estudio')
    c = phone(modo='estudio'); p = watch(c.new_page())
    p.goto(base + '#juan-3:16'); p.wait_for_selector('#listBody .ls-grp', timeout=60000)
    fs = files(p)
    check('el enlace a Estudio pide las conexiones con prioridad alta', [f[2] for f in p.evaluate('window.__f') if f[0] == 'refs.b64.txt'] == ['high'], fs[:6])
    p.wait_for_function("!document.querySelector('#listBody .lv-txt.wait') && document.querySelectorAll('#listBody .lv-txt').length > 5", timeout=60000)
    check('Juan 3:16 en Estudio, con el texto de sus conexiones', 'que ha dado' in p.inner_text('#listBody') or 'Hijo' in p.inner_text('#listBody'))
    c.close()

    # ---------- 4. un enlace de Memorizar: solo su libro ----------
    print('4. Memorizar compartido')
    c = phone(); p = watch(c.new_page())
    p.goto(base + MZH)
    p.wait_for_function("document.getElementById('mzDlg').open && document.getElementById('mzTx').textContent.length > 30", timeout=60000)
    p.evaluate("window.__m = performance.now()")
    first = data_before(p, '__m')
    check('Hebreos 4:12 compartido: abre con solo Hebreos (y el rojo)', first == ['bes/58.txt', 'rojo.txt'], first)
    check('con su texto', 'palabra de Dios' in p.inner_text('#mzTx'), p.inner_text('#mzTx')[:80])
    p.screenshot(path=OUT + 'v79_memorizar.png')
    c.close()

    # ---------- 5. el mismo texto que antes (todo de una vez), solo con sus libros ----------
    print('5. igual que la v78')
    pas = ['juan-21', 'jonas-2', 'jonas-4', 'numeros-13:30-33', 'job-40', 'malaquias-4', 'abdias-1', 'apocalipsis-22', 'salmos-119:1-16',
           'genesis-1', 'hechos-1:1-3', 'juan-3:16,romanos-8:28', 'judas-1:20-25', '1-cronicas-21:28-30']
    def lectura_text(url, ver, ahorro):
        c = ctx(b, ver=ver, modo='lectura', viewport={'width': 390, 'height': 844})
        if ahorro: c.add_init_script(AHORRO)
        c.add_init_script(SPY)
        p = watch(c.new_page()); out = []
        for h in pas:
            p.goto('about:blank'); p.goto(url + '#' + h); p.wait_for_selector('#listBody .rd-v', timeout=60000); p.wait_for_timeout(150)
            out.append(p.evaluate("document.querySelector('#listBody .rd').innerText"))
        fs = files(p); c.close(); return out, fs
    for ver in ('rv', 'bes'):
        new, fs = lectura_text(base, ver, True)
        old, _ = lectura_text(OLD, ver, False)
        diff = [h for h, x, y in zip(pas, new, old) if x != y]
        check(f'{ver}: los {len(pas)} pasajes (finales de libro, versículos juntos de la RV, poesía) se ven igual que en la v78', not diff, diff)
        check(f'{ver}: solo con sus libros (sin la Biblia entera)', len(set(fs)) < 30 and not any(f.endswith('refs.b64.txt') for f in fs), len(set(fs)))
    # números de versículo al final de un libro (RV1909): Juan 21:25 y Jonás 4:11
    c = ctx(b, ver='rv', modo='lectura', viewport={'width': 390, 'height': 844}); c.add_init_script(AHORRO)
    p = watch(c.new_page())
    p.goto(base + '#juan-21'); p.wait_for_selector('#listBody .rd-v')
    lastn = p.evaluate("[...document.querySelectorAll('#listBody .rd-n')].slice(-2).map(a => a.textContent)")
    check('Juan 21 (RV1909): los últimos números, 24 y 25', lastn == ['24', '25'], lastn)
    p.goto('about:blank'); p.goto(base + '#jonas-2'); p.wait_for_selector('#listBody .rd-v')
    lastn = p.evaluate("[...document.querySelectorAll('#listBody .rd-n')].slice(-1).map(a => a.textContent)")
    check('Jonás 2 (RV1909 junta los dos últimos): «9-10»', lastn == ['9-10'], lastn)
    c.close()

    # ---------- 6. buscar palabras: espera a toda la Biblia ----------
    print('6. buscar')
    c = phone(ahorro=True); p = watch(c.new_page())
    p.goto(base); p.wait_for_selector('#listBody .rd-v', timeout=60000)
    p.fill('#jump', '"amor de Dios"'); p.press('#jump', 'Enter')
    p.wait_for_function("document.querySelectorAll('#listBody .rd-v').length > 3 && !document.getElementById('lsSub').textContent.includes('Cargando')", timeout=60000)
    sub = p.inner_text('#lsSub')
    check('buscar «amor de Dios»: baja toda la Biblia y encuentra', 'versículo' in sub and len([f for f in files(p) if f.startswith('bes/')]) == 66, sub)
    c.close()

    # ---------- 7. si no llega un libro ----------
    print('7. falla un libro')
    c = phone(ahorro=True); p = watch(c.new_page())
    c.route('**/data/bes/43.txt', lambda r: r.abort())
    p.goto(base); p.wait_for_function("document.getElementById('lsSub').textContent.includes('No se pudo cargar el texto')", timeout=30000)
    check('si Juan no llega: «No se pudo cargar el texto…»', 'Revisa la conexión' in p.inner_text('#lsSub'), p.inner_text('#lsSub'))
    c.unroute('**/data/bes/43.txt')
    p.click('#next'); p.wait_for_selector('#listBody .rd-v', timeout=30000)
    check('al pasar a Juan 2, se vuelve a pedir y se ve', p.inner_text('#lsTitle') == 'Juan 2' and files(p).count('bes/43.txt') == 2, (p.inner_text('#lsTitle'), files(p)))
    c.close()

    # ---------- 8. cambiar de versión: la RV1909 completa, en el mismo lugar ----------
    print('8. cambiar de versión')
    c = phone(); p = watch(c.new_page())
    p.goto(base + '#juan-3'); p.wait_for_selector('#listBody .rd-v', timeout=60000)
    set_ver(p, 'rv')   # v84: en la configuración
    p.wait_for_function("document.getElementById('listBody').textContent.includes('ha dado á su Hijo unigénito')", timeout=60000)   # (v81: Lectura ya no dice la versión debajo del título; la frase de la RV1909)
    check('RV1909: el texto de Juan 3 cambia', 'de tal manera amó Dios' in p.inner_text('#listBody'), p.inner_text('#listBody')[:120])
    check('la RV1909 se bajó entera (por libros)', len({f for f in files(p) if f.startswith('rv1909/')}) == 66)
    c.close()

    # ---------- 9. escuchar en Lectura antes de que llegue toda la Biblia ----------
    print('9. escuchar')
    c = phone(ahorro=True); p = watch(c.new_page())
    p.goto(base); p.wait_for_selector('#listBody .rd-v', timeout=60000); p.wait_for_timeout(300)
    tts = p.evaluate("typeof speechSynthesis !== 'undefined'")
    if tts:
        p.evaluate("document.getElementById('lsListen') && document.getElementById('lsListen').click()"); p.wait_for_timeout(400)
        toast = p.evaluate("(document.getElementById('toast') || {}).textContent || ''")
        check('Escuchar no dice «Todavía se está cargando el texto»', 'cargando' not in toast.lower(), toast)
    c.close()

    print('errores de la página:', errs[:5])
    check('sin errores en la página', not errs, errs[:5])
    b.close()
print('FALLAS:', len(fails)); [print('  -', f) for f in fails]
