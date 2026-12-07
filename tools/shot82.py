"""v82: el menú ⋮ sin «Lo tuyo», el tamaño de letra ni las palabras en rojo; «Mis notas y marcadores» y «Mis estudios» sin
la copia de seguridad; Memorizar: la práctica sin los pasos, con «Siguiente nivel» a lo ancho arriba de los botones, la x
de salir arriba (en lugar de ⋮), compartir y la configuración abajo a la derecha, y sin la rayita de arriba; el título del
pasaje: después del capítulo, el versículo («Todo el capítulo», el capítulo); y al abrir sin sesión, se pide iniciarla."""
import sys, os, json, base64, re, urllib.parse
sys.path.insert(0, '.'); sys.path.insert(0, './rojo')
from fontpeek import ctx
from fontpeek import cfg_open, cfg_close, set_ver, set_size, set_wj, cur_ver, cur_size   # v84: la configuración (el engrane de abajo)
import vref
from playwright.sync_api import sync_playwright
base = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765/index.html'
baseT = sys.argv[2] if len(sys.argv) > 2 else 'http://127.0.0.1:8766/index.html'     # con la configuración de prueba (Firebase de mentiras)
baseX = sys.argv[3] if len(sys.argv) > 3 else 'http://127.0.0.2:8783/index.html'     # otra dirección: ahí no se puede iniciar sesión
OUT = '../shots82/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:500] if info != '' else ''))
    if not cond: fails.append(name)
R = vref.parse_usfm_ref
J316, H412, H185, S231 = R('JHN 3:16'), R('HEB 4:12'), R('ACT 18:5'), R('PSA 23:1')
STEP = "() => { const b = [...document.querySelectorAll('#mzSeg [data-p]')].find((x) => x.getAttribute('aria-pressed') === 'true'); return b && b.dataset.p; }"
BOX = "(s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return r.width || r.height ? [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)] : null; }"
VIS = "(s) => { const e = document.querySelector(s); return !!e && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden'; }"
CALM = "() => document.getElementById('mzDlg').classList.contains('mz-calm')"
# ---------- Google y Firebase, de mentiras (lo mínimo: iniciar sesión y sincronizar) ----------
CORS = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'Authorization, Content-Type', 'Access-Control-Allow-Methods': 'GET, POST, PATCH, OPTIONS'}
GIS = r"""window.google = { accounts: { id: {
  _c: null, initialize(c) { this._c = c; },
  renderButton(box, o) { const b = document.createElement('button'); b.type = 'button'; b.className = 'fake-g'; b.textContent = 'Continuar con Google';
    b.onclick = () => this._c.callback({ credential: 'gtok-ana', select_by: 'btn' }); box.append(b); },
  disableAutoSelect() {}, prompt() {}, cancel() {} } } };"""
LOG = []
DB = {}
def reply(route, status, body): route.fulfill(status=status, headers={**CORS, 'Content-Type': 'application/json'}, body=json.dumps(body))
def gis(route): LOG.append('gis'); route.fulfill(status=200, headers={'Content-Type': 'application/javascript'}, body=GIS)
def idp(route):
    if route.request.method == 'OPTIONS': return route.fulfill(status=204, headers=CORS)
    LOG.append('idp')
    reply(route, 200, {'localId': 'uid-ana', 'email': 'ana@ejemplo.com', 'displayName': 'Ana Pérez', 'photoUrl': '', 'idToken': 'tok-ana-1', 'refreshToken': 'rt-ana', 'expiresIn': '3600'})
def stok(route):
    if route.request.method == 'OPTIONS': return route.fulfill(status=204, headers=CORS)
    reply(route, 200, {'id_token': 'tok-ana-2', 'refresh_token': 'rt-ana', 'expires_in': '3600', 'user_id': 'uid-ana'})
def fs(route):
    rq = route.request
    if rq.method == 'OPTIONS': return route.fulfill(status=204, headers=CORS)
    path = urllib.parse.unquote(urllib.parse.urlparse(rq.url).path.split('/documents', 1)[1])
    LOG.append('fs:' + rq.method)
    if rq.method == 'GET':
        docs = [{'name': 'projects/p/databases/(default)/documents' + k, 'fields': v, 'updateTime': '2026-12-05T10:00:00.000001Z'} for k, v in DB.items() if k.startswith(path + '/')]
        return reply(route, 200, {'documents': docs} if docs else {})
    if rq.method == 'PATCH':
        DB[path] = json.loads(rq.post_data)['fields']
        return reply(route, 200, {'name': 'projects/p/databases/(default)/documents' + path, 'fields': DB[path], 'updateTime': '2026-12-05T10:00:00.000002Z'})
    reply(route, 404, {'error': {'code': 404, 'message': 'NOT_FOUND', 'status': 'NOT_FOUND'}})

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text and 'Failed to load resource' not in m.text else None)
        return p
    def phone(w=390, h=844, ver='rv', seed=None, pedir=False, fake=False, **kw):
        c = ctx(b, ver=ver, modo=None, pedir=pedir, viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True, **kw)
        if seed:
            c.add_init_script("try { if (!sessionStorage.getItem('seed')) { sessionStorage.setItem('seed', 1); const o = %s; for (const k in o) localStorage.setItem(k, typeof o[k] === 'string' ? o[k] : JSON.stringify(o[k])); } } catch (e) {}" % json.dumps(seed))
        if fake:
            c.route('https://accounts.google.com/gsi/client', gis)
            c.route('https://identitytoolkit.googleapis.com/**', idp)
            c.route('https://securetoken.googleapis.com/**', stok)
            c.route('https://firestore.googleapis.com/**', fs)
        return c
    def ready(p, sel='#listBody .rd-v'):
        p.wait_for_selector(sel, timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(700)
    vis = lambda p, s: p.evaluate(VIS, s)
    box = lambda p, s: p.evaluate(BOX, s)
    def menu_items(p):
        return p.evaluate("() => [...document.querySelectorAll('#lsMenu > *')].filter((e) => e.getClientRects().length).map((e) => e.textContent.replace('✓', '').trim())")

    # ---------------- el menú ⋮ ----------------
    c = phone()
    p = watch(c.new_page())
    p.goto(base + '#hechos-17'); ready(p)
    p.tap('#lsMenuBtn'); p.wait_for_timeout(400)
    it = menu_items(p)
    check('Lectura, ⋮: sin «Lo tuyo», sin el tamaño de letra ni «Palabras de Dios en rojo»', not any(x in it for x in ('Lo tuyo', 'Tamaño de letra', 'Palabras de Dios en rojo', 'Mis notas y marcadores', 'Mis estudios', 'Mis versículos de memoria')), it)
    check('…y siguen «Este pasaje», la versión y «Reportar un error»', it[0] == 'Este pasaje' and 'Versión' in it and 'Reina-Valera 1909' in it and it[-1] == 'Reportar un error', it)
    gone = p.evaluate("() => [!!document.querySelector('#lsMenu [data-tam], #lsMenu [data-wj], #lsMenu .mn-sizes'), !!document.getElementById('mnMine'), !!document.getElementById('lsMkList'), !!document.getElementById('lsStList'), !!document.getElementById('lsMzList')]")
    check('…(ya no están en la página)', not any(gone), gone)
    p.screenshot(path=OUT + 'a1_menu_lectura.png')
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    p.evaluate("() => document.querySelector('#modeSeg [data-mode=\"estudio\"]').click()"); p.wait_for_selector('#listBody .ls-grp', timeout=60000); p.wait_for_timeout(800)
    p.tap('#lsMenuBtn'); p.wait_for_timeout(400)
    it = menu_items(p)
    check('Estudio, ⋮: tampoco; con «Vista» y la versión', 'Vista' in it and 'Versión' in it and not any(x in it for x in ('Lo tuyo', 'Tamaño de letra', 'Palabras de Dios en rojo')), it)
    p.screenshot(path=OUT + 'a2_menu_estudio.png')
    # la versión en ⋮ sigue funcionando
    p.evaluate("() => [...document.querySelectorAll('#lsMenu [data-ver]')].find((b) => b.dataset.ver === 'bes').click()"); p.wait_for_timeout(1500)
    check('…la versión, desde ⋮, sigue cambiando', cur_ver(p) == 'bes' and p.evaluate("() => localStorage.getItem('conexiones-biblia-traduccion')") == 'bes')
    p.evaluate("() => [...document.querySelectorAll('#lsMenu [data-ver]')].find((b) => b.dataset.ver === 'rv').click()"); p.wait_for_timeout(800)
    # el tamaño y las palabras en rojo (v84: en la configuración, el engrane de abajo; antes, en «Aa»)
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    cfg_open(p)
    aa = p.evaluate("() => [document.querySelectorAll('#cfgSize input').length, !!document.getElementById('cfgWj')]")
    check('la configuración tiene el tamaño de letra y «Palabras de Dios en rojo»', aa == [4, True], aa)
    p.tap('#cfgWj'); p.wait_for_timeout(300)
    check('…y apagar el rojo ahí funciona', p.evaluate("() => document.documentElement.classList.contains('wj-off')"))
    p.tap('#cfgWj'); p.wait_for_timeout(300)
    check('…y prenderlo otra vez', not p.evaluate("() => document.documentElement.classList.contains('wj-off')"))
    cfg_close(p)
    # ---------------- sin copia de seguridad ----------------
    for tab, dlg in (('mk', 'mkList'), ('st', 'stList'), ('mz', 'mzList')):
        p.evaluate("(t) => document.querySelector('.tab[data-tab=\"' + t + '\"]').click()", tab); p.wait_for_timeout(700)
        tx = p.evaluate("(d) => document.getElementById(d).textContent", dlg)
        check('«%s»: sin «Copia de seguridad», «Guardar copia» ni «Recuperar copia»' % dlg, p.evaluate("(d) => document.getElementById(d).open", dlg) and not any(w in tx for w in ('Copia de seguridad', 'Guardar copia', 'Recuperar copia', 'copia de seguridad')), tx[-300:])
        if dlg != 'mzList': p.screenshot(path=OUT + 'b_%s.png' % dlg)
    check('«Mis versículos de memoria»: solo dice dónde se guardan', p.evaluate("() => document.querySelector('#mzList .mzl-bk').textContent") == 'Se guardan en este dispositivo (y en tu cuenta, si iniciaste sesión).')
    gone = p.evaluate("() => ['mkSave', 'mkLoadBtn', 'mkFile', 'stLSave', 'stLLoad', 'mkBkH', 'stBkH'].filter((id) => document.getElementById(id))")
    check('…(los botones y el archivo ya no están)', gone == [], gone)
    c.close()

    # ---------------- Memorizar: la práctica ----------------
    c = phone()
    c.grant_permissions(['clipboard-read', 'clipboard-write'], origin=base.split('/index.html')[0])
    p = watch(c.new_page())
    p.goto(base + '#hebreos-4:12'); ready(p)
    p.evaluate("() => document.getElementById('lsMz').click()"); p.wait_for_timeout(1800)
    check('al abrir para memorizar: la práctica, a pantalla completa, en «Leer»', p.evaluate("() => document.getElementById('mzDlg').className").find('mz-focus') >= 0 and p.evaluate(STEP) == 'leer')
    check('sin la barra de los pasos (ni ⋮)', not vis(p, '#mzSeg') and not p.evaluate("() => !!document.getElementById('mzMenuBtn') || !!document.getElementById('mzMenu')"))
    x = box(p, '#mzExit')
    xs = p.evaluate("() => { const x = document.getElementById('mzExit'), s = getComputedStyle(x); return [x.getAttribute('aria-label'), s.color, s.borderTopColor, x.querySelector('svg path').getAttribute('d'), x.closest('#mzTop') ? 1 : 0]; }")
    check('arriba, a la derecha, la x de salir (v83: sin rojo, como los demás botones), donde estaba ⋮', x and x[2] >= 390 - 22 and x[1] <= 24 and xs[0] == 'Salir de la práctica' and xs[1] == 'rgb(25, 25, 25)' and xs[2] != 'rgb(179, 38, 30)' and xs[3] == 'M6.5 6.5l11 11M17.5 6.5l-11 11' and xs[4] == 1, [x, xs])
    hit = p.evaluate("""() => { const x = document.getElementById('mzExit').getBoundingClientRect();
      return [...document.querySelectorAll('#mzTx .mz-w, #mzTx .mz-ct')].filter((w) => [...w.getClientRects()].some((r) => r.right > x.left && r.left < x.right && r.bottom > x.top && r.top < x.bottom)).length; }""")
    l1 = p.evaluate("() => { const ws = [...document.querySelectorAll('#mzTx .mz-w')]; const t0 = ws[0].getBoundingClientRect().top; return ws.filter((w) => Math.abs(w.getBoundingClientRect().top - t0) < 3).map((w) => w.textContent).join(' '); }")
    check('…el texto la rodea: ninguna palabra queda debajo de ella', hit == 0 and l1, [hit, l1])
    ctl = box(p, '#mzCtl'); on = box(p, '#mzOn'); tip = box(p, '#mzTip'); mid = box(p, '#mzCtl .mz-mid')
    ont = p.evaluate("() => { const b = document.getElementById('mzOn'); return [b.textContent.trim(), b.getAttribute('aria-label'), b.querySelector('span').scrollWidth <= b.querySelector('span').clientWidth + 0.5, getComputedStyle(b).backgroundColor]; }")
    check('«Siguiente nivel» (antes «Siguiente»; v83: al centro de los botones de abajo, en verde)', ont[0] == 'Siguiente nivel' and ont[1] == 'Siguiente nivel: Ocultar palabras' and ont[2] and ont[3] == 'rgb(26, 127, 55)' and on and mid and on[0] >= mid[0] and on[2] <= mid[2] and on[1] == ctl[1] and abs((on[0] + on[2]) / 2 - (ctl[0] + ctl[2]) / 2) <= 2, [ont, on, mid, ctl])
    check('…y el consejo, arriba de los botones', tip and tip[3] <= ctl[1] and vis(p, '#mzTip'), [tip, ctl])
    sh = box(p, '#mzShare'); cf = box(p, '#mzCfg'); ls = box(p, '#mzListen'); rt = box(p, '#mzRate')
    w3 = (mid[0] - ctl[0])   # (v83: el centro, un poco más ancho; los lados, iguales)
    check('abajo a la derecha (la tercera parte): compartir y la configuración, en ese orden', sh and cf and sh[0] >= mid[2] and cf[0] > sh[2] - 1 and cf[2] >= ctl[2] - 1 and sh[1] == cf[1] == ls[1] and abs((ctl[2] - mid[2]) - w3) <= 2, [sh, cf, ctl, mid])
    lab = p.evaluate("() => [['mzShare', 'mzCfg'].map((id) => [document.getElementById(id).getAttribute('aria-label'), document.getElementById(id).textContent.trim()]), document.querySelector('#mzCfg svg path').getAttribute('d').length > 200]")
    check('…con su icono (compartir; un engrane) y su nombre para los lectores de pantalla', lab == [[['Compartir', ''], ['Configuración', '']], True], lab)
    check('…a la izquierda, la bocina y la velocidad; al centro, «Siguiente nivel» («Iniciar» no se ve)', ls and rt and ls[2] <= mid[0] and rt[2] <= mid[0] and not vis(p, '#mzFull'), [ls, rt, mid])
    tx = box(p, '#mzTx'); ft = box(p, '#mzFoot')
    check('el pasaje no queda tapado: termina antes de lo de abajo', tx and ft and tx[3] <= ft[1] + 1, [tx, ft])
    p.screenshot(path=OUT + 'c1_practica_leer.png')
    f0 = p.evaluate("() => document.getElementById('mzTx').style.fontSize"); w0 = box(p, '#mzTx .mz-w:nth-child(5)')
    p.tap('#mzOn'); p.wait_for_timeout(600)
    check('«Siguiente nivel» pasa a «Ocultar»', p.evaluate(STEP) == 'ocultar')
    bk = box(p, '#mzBack'); on = box(p, '#mzOn')
    check('…desde el segundo, «Regresar» (←) a su izquierda, al centro de los botones; «Siguiente nivel», el más ancho', bk and on and bk[2] <= on[0] and bk[1] == on[1] and bk[0] >= mid[0] and on[2] <= mid[2] and on[2] - on[0] > 2 * (bk[2] - bk[0]) and p.evaluate("() => document.getElementById('mzBack').getAttribute('aria-label')") == 'Regresar a «Leer»', [bk, on, mid])
    check('…la letra y las palabras no se mueven de un nivel a otro', p.evaluate("() => document.getElementById('mzTx').style.fontSize") == f0 and box(p, '#mzTx .mz-w:nth-child(5)') == w0, [f0, w0])
    p.screenshot(path=OUT + 'c2_practica_ocultar.png')
    p.tap('#mzOn'); p.wait_for_timeout(400); p.tap('#mzOn'); p.wait_for_timeout(600)
    last = p.evaluate("() => [document.getElementById('mzOn').hidden, document.getElementById('mzOk').hidden, document.getElementById('mzOk').textContent.trim(), document.getElementById('mzBack').hidden]")
    check('en «De memoria» (el último): «Regresar» y «Listo»', p.evaluate(STEP) == 'memoria' and last == [True, False, 'Listo', False], last)
    ok = box(p, '#mzOk')
    check('…«Listo», en verde, en el lugar de «Siguiente nivel»', ok and ok[0] >= mid[0] and ok[2] <= mid[2] and ok[2] - ok[0] > 2 * (bk[2] - bk[0]) and p.evaluate("() => getComputedStyle(document.getElementById('mzOk')).backgroundColor") == 'rgb(26, 127, 55)', [ok, mid])
    p.screenshot(path=OUT + 'c3_practica_memoria.png')
    p.tap('#mzBack'); p.wait_for_timeout(500)
    check('«Regresar» vuelve al nivel anterior', p.evaluate(STEP) == 'letras')
    # se esconden: sin la rayita de arriba
    p.wait_for_timeout(3600)
    calm = p.evaluate("""() => [document.getElementById('mzDlg').classList.contains('mz-calm'), getComputedStyle(document.getElementById('mzTop')).opacity,
      [...document.querySelectorAll('#mzDlg .mz-wake')].filter((e) => e.getClientRects().length).map((e) => e.id), !!document.getElementById('mzWakeT')]""")
    check('a los 3 segundos se esconden (también la x), y queda solo la rayita de abajo (sin la de arriba)', calm == [True, '0', ['mzWake'], False], calm)
    wk = box(p, '#mzWake')
    check('…la de abajo, abajo', wk and wk[3] >= 844 - 10, wk)
    p.screenshot(path=OUT + 'c4_escondidos.png')
    p.tap('#mzTx .mz-w:nth-child(3)'); p.wait_for_timeout(400)
    p.tap('#mzWake') if p.evaluate(CALM) else None
    p.wait_for_timeout(300)
    check('tocar los trae otra vez', not p.evaluate(CALM))
    # compartir
    p.tap('#mzShare'); p.wait_for_timeout(1200)
    tt = p.evaluate("() => { const t = document.getElementById('mzToast'); return t && !t.hidden ? t.textContent : document.getElementById('mzMeta').textContent; }")
    clip = p.evaluate("() => navigator.clipboard.readText().catch(() => '')")
    check('compartir (abajo) manda la cita, el texto y el enlace', 'Hebreos 4:12' in clip and '#memorizar=' in clip and ('Se copió' in tt or 'compart' in tt), [tt, clip[:120]])
    # la configuración
    p.tap('#mzCfg'); p.wait_for_timeout(900)
    cfs = p.evaluate("() => [document.getElementById('mzDlg').classList.contains('mz-focus')]")
    hid = {s: vis(p, s) for s in ('#mzTop', '#mzExit', '#mzNext', '#mzOn', '#mzShare', '#mzCfg', '#mzListen')}
    check('la configuración (abajo, a la derecha): la ventana, sin la x de arriba, «Siguiente nivel» ni los botones', cfs == [False] and not any(hid.values()) and vis(p, '#mzFull') and vis(p, '#mzX'), [cfs, hid])
    check('…en «Leer» (el texto completo)', p.evaluate(STEP) == 'leer')
    p.screenshot(path=OUT + 'c5_configuracion.png')
    p.tap('#mzFull'); p.wait_for_timeout(700)
    check('«Iniciar»: otra vez la práctica', p.evaluate("() => document.getElementById('mzDlg').classList.contains('mz-focus')") and vis(p, '#mzExit'))
    p.tap('#mzExit'); p.wait_for_timeout(500)
    check('la x de arriba cierra la práctica', not p.evaluate("() => document.getElementById('mzDlg').open"))
    p.evaluate("() => document.getElementById('lsMz').click()"); p.wait_for_timeout(1500)
    p.keyboard.press('Escape'); p.wait_for_timeout(400)
    check('Esc (o «atrás») también la cierra', not p.evaluate("() => document.getElementById('mzDlg').open"))
    c.close()

    # 320 px y oscuro
    c = phone(320, 640)
    p = watch(c.new_page())
    p.goto(base + '#juan-3:16'); ready(p)
    p.evaluate("() => document.getElementById('lsMz').click()"); p.wait_for_timeout(1800)
    p.tap('#mzOn'); p.wait_for_timeout(500)
    o320 = p.evaluate("""() => { const d = document.getElementById('mzDlg'), s = document.querySelector('#mzOn span');
      return [d.scrollWidth <= d.clientWidth, s.scrollWidth <= s.clientWidth + 0.5, ['mzShare', 'mzCfg', 'mzListen', 'mzRate', 'mzBack', 'mzExit'].every((id) => { const r = document.getElementById(id).getBoundingClientRect(); return r.left >= 0 && r.right <= 320; })]; }""")
    check('320 px: todo cabe («Siguiente nivel» completo, los botones dentro)', o320 == [True, True, True], o320)
    p.screenshot(path=OUT + 'c6_320.png')
    c.close()
    c = phone(color_scheme='dark')
    p = watch(c.new_page())
    p.goto(base + '#salmos-23:1-3'); ready(p)
    p.evaluate("() => document.getElementById('lsMz').click()"); p.wait_for_timeout(1800)
    dk = p.evaluate("() => getComputedStyle(document.getElementById('mzExit')).color")
    check('oscuro: la x, sin rojo (v83)', dk == 'rgb(239, 239, 239)', dk)
    p.screenshot(path=OUT + 'c7_oscuro.png')
    c.close()

    # ---------------- el título del pasaje: después del capítulo, el versículo ----------------
    c = phone()
    p = watch(c.new_page())
    p.goto(base + '#hechos-17'); ready(p)
    p.tap('#lsTitle'); p.wait_for_timeout(700)
    p.tap('#pkBody .pk-grid .pk-n[aria-label="Hechos 18"]'); p.wait_for_timeout(600)
    vv = p.evaluate("() => [document.getElementById('pkDlg').open, document.getElementById('pkTitle').textContent, (document.querySelector('#pkBody .pk-sub') || {}).textContent, document.querySelectorAll('#pkBody .pk-n[data-v]').length, (document.querySelector('#pkBody .pk-all') || {}).textContent]")
    check('Lectura: al tocar el capítulo, se elige el versículo (con «Todo el capítulo»)', vv == [True, 'Seleccionar versículo', 'Hechos 18', 28, 'Todo el capítulo'], vv)
    p.screenshot(path=OUT + 'd1_versiculos.png')
    p.tap('#pkBody .pk-n[data-v="%d"]' % H185); p.wait_for_timeout(1800)
    rd = p.evaluate("""(v) => { const s = [...document.querySelectorAll('#listBody .rd-v[data-v]')].find((t) => +t.dataset.v <= v && v <= +t.dataset.e);
      const r = s && s.getBoundingClientRect(); return [document.getElementById('lsTitle').textContent, document.getElementById('pkDlg').open, !!s, r ? Math.round(r.top) : -1]; }""", H185)
    check('…un versículo abre el capítulo en Lectura, ahí mismo', rd[0] == 'Hechos 18' and rd[1] is False and rd[2] and 0 <= rd[3] <= 300, rd)
    p.tap('#lsTitle'); p.wait_for_timeout(700)
    p.evaluate("() => { const b = [...document.querySelectorAll('#pkBody .pk-b')].find((x) => x.textContent === 'Romanos'); b.click(); }"); p.wait_for_timeout(400)
    p.tap('#pkBody .pk-grid .pk-n[aria-label="Romanos 8"]'); p.wait_for_timeout(500)
    p.tap('#pkBody .pk-all'); p.wait_for_timeout(1500)
    check('«Todo el capítulo» abre el capítulo', p.evaluate("() => document.getElementById('lsTitle').textContent") == 'Romanos 8' and not p.evaluate("() => document.getElementById('pkDlg').open"))
    p.tap('#lsTitle'); p.wait_for_timeout(700)
    p.tap('#pkMenuBtn'); p.wait_for_timeout(300)
    mi = p.evaluate("() => [...document.querySelectorAll('#pkMenu button, #pkMenu .pk-mh')].map((b) => b.textContent.replace('✓', '').trim())")
    check('su ⋮: «Recientes» y el orden de los libros (sin «Selección de versículo»)', not any('Selección de versículo' in x for x in mi) and mi[0] == 'Recientes' and any(x.startswith('Orden del libro') for x in mi), mi)
    p.keyboard.press('Escape'); p.wait_for_timeout(200); p.keyboard.press('Escape'); p.wait_for_timeout(300)
    # Estudio: el versículo
    p.evaluate("() => document.querySelector('#modeSeg [data-mode=\"estudio\"]').click()"); p.wait_for_selector('#listBody .ls-grp', timeout=60000); p.wait_for_timeout(800)
    p.tap('#lsTitle'); p.wait_for_timeout(700)
    p.evaluate("() => { const b = [...document.querySelectorAll('#pkBody .pk-b')].find((x) => x.textContent === 'Juan'); b.click(); }"); p.wait_for_timeout(400)
    p.tap('#pkBody .pk-grid .pk-n[aria-label="Juan 3"]'); p.wait_for_timeout(500)
    p.tap('#pkBody .pk-n[data-v="%d"]' % J316); p.wait_for_timeout(1800)
    check('Estudio: el versículo elegido', p.evaluate("() => document.getElementById('lsTitle').textContent") == 'Juan 3:16')
    # desde el buscador (mantener presionada la lupa, con el cuadro vacío)
    p.fill('#jump', ''); p.dispatch_event('#jumpGo', 'contextmenu'); p.wait_for_timeout(400)
    p.evaluate("() => [...document.querySelectorAll('#lpMenu button')].find((b) => b.textContent.trim() === 'Buscar por libro y capítulo').click()"); p.wait_for_timeout(700)
    p.evaluate("() => { const b = [...document.querySelectorAll('#pkBody .pk-b')].find((x) => x.textContent === 'Salmos'); b.click(); }"); p.wait_for_timeout(400)
    p.evaluate("() => [...document.querySelectorAll('#pkBody .pk-grid .pk-n')].find((x) => x.textContent === '23').click()"); p.wait_for_timeout(500)
    lv = p.evaluate("() => [document.getElementById('pkTitle').textContent, document.querySelectorAll('#pkBody .pk-n[data-v]').length]")
    check('la lupa («Buscar por libro y capítulo»): también, después del capítulo, el versículo', lv == ['Seleccionar versículo', 6], lv)
    p.keyboard.press('Escape'); p.wait_for_timeout(200); p.keyboard.press('Escape'); p.wait_for_timeout(200)
    # Memorizar: sin «Todo el capítulo»
    p.goto(base + '#hebreos-4:12'); ready(p, '#listBody .ls-grp')
    p.evaluate("() => document.getElementById('lsMz').click()"); p.wait_for_timeout(1800)
    p.tap('#mzCfg'); p.wait_for_timeout(700)
    p.tap('#mzTitle'); p.wait_for_timeout(700)
    p.tap('#pkBody .pk-grid .pk-n[aria-label="Hebreos 4"]'); p.wait_for_timeout(500)
    check('para Memorizar (su título): el versículo, sin «Todo el capítulo»', p.evaluate("() => [document.getElementById('pkTitle').textContent, !!document.querySelector('#pkBody .pk-all')]") == ['Seleccionar versículo', False])
    c.close()

    # ---------------- al abrir sin sesión: se pide ----------------
    c = phone(pedir=True, fake=True)
    p = watch(c.new_page())
    p.goto(base); p.wait_for_selector('#acctDlg[open]', timeout=30000); p.wait_for_timeout(800)
    ask = p.evaluate("() => [document.getElementById('acTitle').textContent, document.getElementById('acLater').hidden, document.getElementById('acLater').textContent, !!document.querySelector('#acGBox .fake-g'), document.activeElement && document.activeElement.id]")
    check('al abrir sin sesión, se pide: «Inicia sesión», con el botón de Google y «Ahora no»', ask == ['Inicia sesión', False, 'Ahora no', True, 'acTitle'], ask)
    p.screenshot(path=OUT + 'e1_pide.png')
    p.tap('#acLater'); p.wait_for_timeout(400)
    check('«Ahora no» la cierra', not p.evaluate("() => document.getElementById('acctDlg').open"))
    p.reload(); p.wait_for_selector('#listBody .rd-v', timeout=60000); p.wait_for_timeout(1500)
    check('…y no se vuelve a pedir en esta visita (al recargar)', not p.evaluate("() => document.getElementById('acctDlg').open"))
    p.tap('#tabbar .tab[data-tab="cfg"]'); p.wait_for_timeout(600)
    tb = p.evaluate("() => [document.getElementById('acTitle').textContent, document.getElementById('acLater').hidden]")
    check('el engrane: «Configuración», sin «Ahora no» (v84)', tb == ['Configuración', True], tb)
    c.close()
    c = phone(pedir=True, fake=True)
    p = watch(c.new_page())
    p.goto(base + '#juan-3'); p.wait_for_selector('#acctDlg[open]', timeout=30000); p.wait_for_timeout(500)
    check('al abrir otra vez (otra visita, también con un pasaje), se pide otra vez', p.evaluate("() => document.getElementById('acTitle').textContent") == 'Inicia sesión')
    p.tap('#acX'); p.wait_for_timeout(400)
    check('…la x también la cierra', not p.evaluate("() => document.getElementById('acctDlg').open") and p.evaluate("() => document.getElementById('acTitle').textContent") == 'Configuración')
    c.close()
    # con un enlace que abre una ventana: después de cerrarla
    h = base64.urlsafe_b64encode(json.dumps({'p': [S231, 0, 'rv']}, separators=(',', ':')).encode()).decode().rstrip('=')
    c = phone(pedir=True, fake=True)
    p = watch(c.new_page())
    p.goto(base + '#memorizar=' + h); p.wait_for_selector('#mzDlg[open]', timeout=30000); p.wait_for_timeout(2500)
    check('un versículo de memoria compartido: primero se ve (no se pide encima)', not p.evaluate("() => document.getElementById('acctDlg').open"))
    p.evaluate("() => document.getElementById('mzExit').click()"); p.wait_for_timeout(1200)
    check('…al cerrarlo, se pide', p.evaluate("() => document.getElementById('acctDlg').open") and p.evaluate("() => document.getElementById('acTitle').textContent") == 'Inicia sesión')
    # iniciar sesión desde ahí: se cierra y avisa
    p.wait_for_selector('#acGBox .fake-g', timeout=20000); p.tap('#acGBox .fake-g'); p.wait_for_timeout(2500)
    si = p.evaluate("() => [document.getElementById('acctDlg').open, (document.getElementById('toast') || document.querySelector('.toast') || {}).textContent || '', document.querySelector('#tabbar .tab-ac').classList.contains('in')]")
    check('…iniciarla ahí: se cierra la ventana, avisa y queda la sesión', si[0] is False and 'Sesión iniciada: Ana Pérez' in si[1] and si[2], si)
    c.close()
    # con la sesión iniciada no se pide
    c = phone(pedir=True, fake=True, seed={'conexiones-biblia-cuenta': {'uid': 'uid-ana', 'email': 'ana@ejemplo.com', 'name': 'Ana Pérez', 'photo': '', 'rt': 'rt-ana'}})
    p = watch(c.new_page())
    p.goto(base); p.wait_for_selector('#listBody .rd-v', timeout=60000); p.wait_for_timeout(2500)
    check('con la sesión iniciada no se pide', not p.evaluate("() => document.getElementById('acctDlg').open"))
    c.close()
    # donde no se puede iniciar sesión (otra dirección), no se pide
    try:
        c = phone(pedir=True, fake=True)
        p = watch(c.new_page())
        p.goto(baseX); p.wait_for_selector('#listBody .rd-v', timeout=60000); p.wait_for_timeout(2000)
        check('en otra dirección (donde no se puede iniciar sesión) no se pide', not p.evaluate("() => document.getElementById('acctDlg').open") and 'gis' not in LOG[-3:])
        c.close()
    except Exception as e:
        check('en otra dirección: no se pudo probar', False, str(e)[:200])

    # dentro de otra página (un marco), tampoco
    c = phone(pedir=True, fake=True)
    p = watch(c.new_page())
    p.route(base.replace('index.html', 'marco82.html'), lambda rt: rt.fulfill(content_type='text/html', body='<!DOCTYPE html><iframe src="index.html" style="width:390px;height:800px;border:0"></iframe>'))
    p.goto(base.replace('index.html', 'marco82.html'))
    p.frame_locator('iframe').locator('#listBody .rd-v').first.wait_for(timeout=60000); p.wait_for_timeout(1800)
    check('dentro de otra página (un marco) no se pide', not p.frames[1].evaluate("() => document.getElementById('acctDlg').open"))
    c.close()

    # ---------------- los consejos de la versión nueva ----------------
    c = ctx(b, seen=False, ver='rv', modo=None, viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    p = watch(c.new_page())
    p.goto(base + '#juan-1'); p.wait_for_timeout(2500)
    nw = p.evaluate("() => { const n = document.getElementById('news'); return n && !n.hidden ? n.textContent : ''; }")
    check('los consejos de la versión nueva (v84)', 'Versión 84' in nw and 'Memorizar:' in nw and 'grupos' in nw and 'Configuración:' in nw and 'Al leer:' in nw, nw[:300])
    c.close()

    print('errores de la página:', errs[:5])
    check('sin errores en la consola', not errs, errs[:5])
    b.close()
print('FALLAS:', len(fails), fails)
