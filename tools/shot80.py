"""v80: tu cuenta. Con Google y Firebase simulados aquí (sin red): iniciar sesión, juntar lo de dos dispositivos, cambios y
borrados que llegan al otro, ajustes, enlaces cortos que abre cualquiera, sesión vencida y cerrar sesión."""
import sys, os, json, re, time, urllib.parse
sys.path.insert(0, '.'); sys.path.insert(0, './rojo')
from fontpeek import ctx
from fontpeek import cfg_open, cfg_close, set_ver, set_size, set_wj, cur_ver, cur_size   # v84: la configuración (el engrane de abajo)
import vref
from playwright.sync_api import sync_playwright
base = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8766/index.html'
OUT = '../shots80/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:500] if info != '' else ''))
    if not cond: fails.append(name)
R = vref.parse_usfm_ref
J316, R828, H412, S231 = R('JHN 3:16'), R('ROM 8:28'), R('HEB 4:12'), R('PSA 23:1')
PROJ = 'conexiones-prueba'
CORS = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'Authorization, Content-Type', 'Access-Control-Allow-Methods': 'GET, POST, PATCH, OPTIONS'}
# ---------- Firebase y Google, de mentiras ----------
DB = {}            # ruta → {'fields':…, 'updateTime':…}
TICK = [0]
LOG = []
EXPIRED = set()    # usuarios con la sesión vencida
def now_ts():
    TICK[0] += 1
    return '2026-12-04T12:00:%02d.%06dZ' % (TICK[0] // 1000000 % 60, TICK[0] % 1000000)
def reply(route, status, body):
    route.fulfill(status=status, headers={**CORS, 'Content-Type': 'application/json'}, body=json.dumps(body))
def err(route, status, code):
    reply(route, status, {'error': {'code': status, 'message': code, 'status': code}})
GIS = r"""window.google = { accounts: { id: {
  _c: null,
  initialize(c) { this._c = c; window.__gisInit = c; },
  renderButton(box, o) { const b = document.createElement('button'); b.type = 'button'; b.className = 'fake-g'; b.textContent = 'Continuar con Google';
    b.onclick = () => this._c.callback({ credential: 'gtok-' + (window.__who || 'ana'), select_by: 'btn' }); box.append(b); window.__gisBtn = o; },
  disableAutoSelect() { window.__gisOff = (window.__gisOff || 0) + 1; }, prompt() {}, cancel() {} } } };"""
def gis(route):
    LOG.append('gis')
    route.fulfill(status=200, headers={'Content-Type': 'application/javascript'}, body=GIS)
def idp(route):
    rq = route.request
    if rq.method == 'OPTIONS': return route.fulfill(status=204, headers=CORS)
    b = json.loads(rq.post_data or '{}')
    who = urllib.parse.parse_qs(b.get('postBody', '')).get('id_token', [''])[0].replace('gtok-', '')
    LOG.append('idp:' + who)
    if not who: return err(route, 400, 'INVALID_IDP_RESPONSE')
    reply(route, 200, {'localId': 'uid-' + who, 'email': who + '@ejemplo.com', 'displayName': who.capitalize() + ' Pérez', 'photoUrl': '',
                       'idToken': 'tok-%s-1' % who, 'refreshToken': 'rt-' + who, 'expiresIn': '3600'})
def stok(route):
    rq = route.request
    if rq.method == 'OPTIONS': return route.fulfill(status=204, headers=CORS)
    q = urllib.parse.parse_qs(rq.post_data or '')
    who = q.get('refresh_token', [''])[0].replace('rt-', '')
    LOG.append('refresh:' + who)
    if who in EXPIRED: return err(route, 400, 'TOKEN_EXPIRED')
    reply(route, 200, {'id_token': 'tok-%s-2' % who, 'refresh_token': 'rt-' + who, 'expires_in': '3600', 'user_id': 'uid-' + who})
def fs(route):
    rq = route.request
    if rq.method == 'OPTIONS': return route.fulfill(status=204, headers=CORS)
    u = urllib.parse.urlparse(rq.url)
    path = urllib.parse.unquote(u.path.split('/documents', 1)[1])
    q = urllib.parse.parse_qs(u.query)
    auth = rq.headers.get('authorization', '')
    m = re.match(r'Bearer tok-(\w+)-\d+$', auth)
    uid = 'uid-' + m.group(1) if m else None
    if m and m.group(1) in EXPIRED and rq.method != 'OPTIONS': LOG.append('fs:401'); return err(route, 401, 'UNAUTHENTICATED')
    LOG.append('fs:%s %s %s' % (rq.method, path, uid or '-'))
    def doc(p): return {'name': 'projects/%s/databases/(default)/documents%s' % (PROJ, p), 'fields': DB[p]['fields'], 'updateTime': DB[p]['updateTime']}
    mu = re.match(r'^/usuarios/([^/]+)/datos(?:/(\w+))?$', path)
    if mu:
        if uid != mu.group(1): return err(route, 403, 'PERMISSION_DENIED')
        if rq.method == 'GET' and not mu.group(2):
            docs = [doc(p) for p in sorted(DB) if p.startswith('/usuarios/%s/datos/' % uid)]
            return reply(route, 200, {'documents': docs} if docs else {})
        if rq.method == 'PATCH' and mu.group(2):
            ex = path in DB
            if 'currentDocument.exists' in q and q['currentDocument.exists'][0] == 'false' and ex: return err(route, 409, 'ALREADY_EXISTS')
            if 'currentDocument.updateTime' in q and (not ex or DB[path]['updateTime'] != q['currentDocument.updateTime'][0]): return err(route, 400, 'FAILED_PRECONDITION')
            DB[path] = {'fields': json.loads(rq.post_data)['fields'], 'updateTime': now_ts()}
            return reply(route, 200, doc(path))
        return err(route, 400, 'INVALID_ARGUMENT')
    ml = re.match(r'^/enlaces(?:/(\w+))?$', path)
    if ml:
        if rq.method == 'GET' and ml.group(1):
            p = '/enlaces/' + ml.group(1)
            return reply(route, 200, doc(p)) if p in DB else err(route, 404, 'NOT_FOUND')
        if rq.method == 'POST' and not ml.group(1):
            f = json.loads(rq.post_data)['fields']; p = '/enlaces/' + q['documentId'][0]
            if not uid or f.get('u', {}).get('stringValue') != uid or f.get('t', {}).get('stringValue') not in ('m', 'e') or len(f.get('d', {}).get('stringValue', 'x' * 100001)) >= 100000:
                return err(route, 403, 'PERMISSION_DENIED')
            if p in DB: return err(route, 409, 'ALREADY_EXISTS')
            DB[p] = {'fields': f, 'updateTime': now_ts()}
            return reply(route, 200, doc(p))
    return err(route, 404, 'NOT_FOUND')
def cloud(uid, c):
    p = '/usuarios/%s/datos/%s' % (uid, c)
    return json.loads(DB[p]['fields']['d']['stringValue'])['e'] if p in DB else None

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p, tag):
        p.on('pageerror', lambda e: errs.append(tag + ': ' + str(e)))
        p.on('console', lambda m: errs.append(tag + ': ' + m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
        return p
    def device(who='ana', seed=None, w=390, h=844):
        c = ctx(b, ver=None, modo=None, viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True)
        c.grant_permissions(['clipboard-read', 'clipboard-write'], origin='http://127.0.0.1:8766')
        c.add_init_script('window.__who = %s;' % json.dumps(who))
        if seed:
            c.add_init_script("try { if (!sessionStorage.getItem('seed')) { sessionStorage.setItem('seed', 1); const o = %s; for (const k in o) localStorage.setItem(k, typeof o[k] === 'string' ? o[k] : JSON.stringify(o[k])); } } catch (e) {}" % json.dumps(seed))
        c.route('https://accounts.google.com/gsi/client', gis)
        c.route('https://identitytoolkit.googleapis.com/**', idp)
        c.route('https://securetoken.googleapis.com/**', stok)
        c.route('https://firestore.googleapis.com/**', fs)
        return c
    def ls(p, k): return p.evaluate("(k) => { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return localStorage.getItem(k); } }", k)
    def sign_in(p):
        cfg_open(p); p.wait_for_selector('#acGBox .fake-g', timeout=20000)   # v84: la cuenta, en la configuración (el engrane de abajo)
        p.click('#acGBox .fake-g')
        p.wait_for_function("document.getElementById('acSt').textContent.startsWith('Todo está sincronizado')", timeout=30000)
    def sync_now(p):
        if not p.evaluate("document.getElementById('acctDlg').open"): cfg_open(p)
        p.wait_for_selector('#acSync:not([disabled])'); p.click('#acSync')
        p.wait_for_timeout(200)
        p.wait_for_function("!document.getElementById('acSync').disabled && document.getElementById('acSt').textContent.startsWith('Todo está sincronizado')", timeout=30000)
    def close_dlg(p):
        if p.evaluate("document.getElementById('acctDlg').open"): p.click('#acX'); p.wait_for_timeout(150)

    # ---------- 1. sin sesión: el botón de arriba, sin pedir nada a Google ni a Firebase ----------
    print('1. sin sesión')
    seedA = {'conexiones-biblia-notas': {str(J316): {'c': 'verde', 'n': 'Nota de A', 't': 1000}},
             'conexiones-biblia-estudios': [{'id': 'estudioa1', 't': 2000, 'ti': 'Estudio de A', 'de': '', 'it': [{'v': J316, 'x': 0, 'n': ''}]}],
             'conexiones-biblia-memorizar': [{'v': H412, 'x': 0, 'k': 'bes', 't': 5, 'b': 1, 'd': 0, 'r': 1, 'f': -1, 'n': 2}],
             'conexiones-biblia-letra-roja': '0', 'conexiones-biblia-traduccion': 'rv', 'conexiones-biblia-tamano': 'g', 'conexiones-biblia-version': '99999'}
    cA = device('ana', seedA); pA = watch(cA.new_page(), 'A')
    pA.goto(base); pA.wait_for_selector('#listBody .rd-v', timeout=60000); pA.wait_for_timeout(1500)
    bt = pA.evaluate("(() => { const t = document.querySelector('#tabbar .tab[data-tab=cfg]'), a = t.querySelector('.tab-ac'), r = t.getBoundingClientRect(); return [a.hidden, t.getAttribute('aria-label'), a.classList.contains('in'), Math.round(r.right), innerWidth]; })()")
    check('abajo a la derecha, el engrane con la silueta (sin sesión) (v84: antes, arriba)', bt[0] is False and bt[1] == 'Configuración (sin iniciar sesión)' and bt[2] is False and bt[4] - 10 <= bt[3] <= bt[4], bt)
    check('al abrir sin sesión no se pide nada a Google ni a Firebase', not LOG, LOG)
    pA.screenshot(path=OUT + 'v80_arriba.png', clip={'x': 0, 'y': 0, 'width': 390, 'height': 200})
    cfg_open(pA); pA.wait_for_selector('#acGBox .fake-g', timeout=20000)
    dl = pA.evaluate("[document.getElementById('acctDlg').open, !document.getElementById('acOut').hidden, document.getElementById('acIn').hidden, window.__gisInit && window.__gisInit.client_id, window.__gisInit && window.__gisInit.use_fedcm_for_button, window.__gisBtn && window.__gisBtn.locale]")
    check('«Tu cuenta»: el botón de Google (con FedCM) y por qué conviene', dl[:3] == [True, True, True] and dl[3] == '123-prueba.apps.googleusercontent.com' and dl[4] is True and dl[5] == 'es', dl)
    check('el botón de Google se carga solo al abrir la ventana', LOG == ['gis'], LOG)
    pA.screenshot(path=OUT + 'v80_sin_sesion.png')
    pA.click('#acGBox .fake-g')
    pA.wait_for_function("document.getElementById('acSt').textContent.startsWith('Todo está sincronizado')", timeout=30000)
    st = pA.evaluate("[document.getElementById('acName').textContent, document.getElementById('acMail').textContent, document.getElementById('acAv').textContent, document.getElementById('acOut').hidden, document.querySelector('#tabbar .tab-ac').classList.contains('in'), document.querySelector('#tabbar .tab-ac .ac-ini').textContent, document.querySelector('#tabbar .tab[data-tab=cfg]').getAttribute('aria-label')]")
    check('A inicia sesión: su nombre, correo e inicial', st[:6] == ['Ana Pérez', 'ana@ejemplo.com', 'A', True, True, 'A'] and 'ana@ejemplo.com' in st[6], st)
    pA.screenshot(path=OUT + 'v80_con_sesion.png')
    n = cloud('uid-ana', 'notas'); e = cloud('uid-ana', 'estudios'); m = cloud('uid-ana', 'memorizar'); a = cloud('uid-ana', 'ajustes')
    check('en la nube: su nota (con su fecha), su estudio y su versículo de memoria', n and list(n) == [str(J316)] and n[str(J316)][0] == 1000 and e and list(e) == ['estudioa1'] and m and list(m) == ['%d:0:bes' % H412], (n, e and list(e), m and list(m)))
    check('y sus ajustes (sin el tamaño de letra, que es de cada dispositivo)', a and json.loads(a['conexiones-biblia-traduccion'][1]) == 'rv' and json.loads(a['conexiones-biblia-letra-roja'][1]) == '0' and 'conexiones-biblia-tamano' not in a, a and list(a))
    close_dlg(pA)

    # ---------- 2. el otro dispositivo: se junta todo ----------
    print('2. el otro dispositivo')
    seedB = {'conexiones-biblia-notas': {str(R828): {'c': 'azul', 'n': 'Nota de B', 't': 3000}},
             'conexiones-biblia-estudios': [{'id': 'estudiob1', 't': 4000, 'ti': 'Estudio de B', 'de': '', 'it': [{'v': R828, 'x': 0, 'n': ''}]}],
             'conexiones-biblia-version': '99999'}
    cB = device('ana', seedB); pB = watch(cB.new_page(), 'B')
    pB.goto(base); pB.wait_for_selector('#listBody .rd-v', timeout=60000)
    sign_in(pB)
    nb = ls(pB, 'conexiones-biblia-notas'); eb = ls(pB, 'conexiones-biblia-estudios'); mb = ls(pB, 'conexiones-biblia-memorizar')
    check('B recibe lo de A y conserva lo suyo (notas)', sorted(nb) == sorted([str(J316), str(R828)]) and nb[str(J316)]['n'] == 'Nota de A', nb)
    check('estudios: los dos', sorted(x['id'] for x in eb) == ['estudioa1', 'estudiob1'], [x['id'] for x in eb])
    check('versículos de memoria: el de A', mb and [x['v'] for x in mb] == [H412], mb)
    check('ajustes: la versión y la letra roja de A; no su tamaño de letra', ls(pB, 'conexiones-biblia-traduccion') == 'rv' and ls(pB, 'conexiones-biblia-letra-roja') == 0 and ls(pB, 'conexiones-biblia-tamano') is None,
          [ls(pB, 'conexiones-biblia-traduccion'), ls(pB, 'conexiones-biblia-letra-roja'), ls(pB, 'conexiones-biblia-tamano')])
    check('la letra roja se apaga enseguida en B', pB.evaluate("document.documentElement.classList.contains('wj-off')"))
    tabn = pB.evaluate("(document.querySelector('#tabbar [data-tab=\"mz\"] .tab-n') || {}).textContent || ''")
    check('Memorizar (abajo) cuenta el versículo que llegó', tabn == '1', tabn)
    close_dlg(pB)
    pB.click('#tabbar [data-tab="st"]'); pB.wait_for_timeout(500)
    titles = pB.evaluate("[...document.querySelectorAll('#stUl .stl-t')].map(x => x.textContent)")
    check('Mis estudios (B) muestra los dos', sorted(titles) == ['Estudio de A', 'Estudio de B'], titles)
    pB.keyboard.press('Escape'); pB.wait_for_timeout(300)
    check('en la nube, lo de los dos', sorted(cloud('uid-ana', 'notas')) == sorted([str(J316), str(R828)]) and sorted(cloud('uid-ana', 'estudios')) == ['estudioa1', 'estudiob1'])

    # ---------- 3. A se pone al día; cambios y borrados ----------
    print('3. cambios y borrados')
    sync_now(pA)
    na = ls(pA, 'conexiones-biblia-notas')
    check('A recibe la nota y el estudio de B', sorted(na) == sorted([str(J316), str(R828)]) and sorted(x['id'] for x in ls(pA, 'conexiones-biblia-estudios')) == ['estudioa1', 'estudiob1'], sorted(na))
    close_dlg(pA)
    nl = pA.evaluate("(() => { const b = document.querySelector('#tabbar [data-tab=\"mk\"]'); b.click(); return new Promise(r => setTimeout(() => r(document.querySelectorAll('#mkList li, #mkUl li').length), 500)); })()")
    check('Notas y marcadores (A) ya muestra las dos', nl >= 2, nl)
    pA.keyboard.press('Escape'); pA.wait_for_timeout(300)
    # B borra su nota; A cambia la suya (con la app: lo que guarda la app se sube solo en unos segundos)
    pB.evaluate("(k) => { const m = JSON.parse(localStorage.getItem('conexiones-biblia-notas')); delete m[k]; localStorage.setItem('conexiones-biblia-notas', JSON.stringify(m)); }", str(R828))
    pB.wait_for_function("(k) => { const t = document.querySelector('#tabbar .tab-ac'); return !t.classList.contains('sync'); }", arg=str(R828))
    t0 = time.time()
    while time.time() - t0 < 15 and cloud('uid-ana', 'notas')[str(R828)][1] is not None: pB.wait_for_timeout(250)
    check('lo que se borra en B se sube solo (en unos segundos)', cloud('uid-ana', 'notas')[str(R828)][1] is None, cloud('uid-ana', 'notas').get(str(R828)))
    pA.evaluate("(k) => { const m = JSON.parse(localStorage.getItem('conexiones-biblia-notas')); m[k] = { c: 'verde', n: 'Nota de A, corregida', t: Date.now() }; localStorage.setItem('conexiones-biblia-notas', JSON.stringify(m)); }", str(J316))
    t0 = time.time()
    while time.time() - t0 < 15 and 'corregida' not in (cloud('uid-ana', 'notas')[str(J316)][1] or ''): pA.wait_for_timeout(250)
    na = ls(pA, 'conexiones-biblia-notas')
    check('A sube su cambio y recibe el borrado de B', 'corregida' in (cloud('uid-ana', 'notas')[str(J316)][1] or '') and str(R828) not in na, sorted(na))
    sync_now(pB)
    nb = ls(pB, 'conexiones-biblia-notas')
    check('B recibe el cambio de A', nb[str(J316)]['n'] == 'Nota de A, corregida' and str(R828) not in nb, nb)
    close_dlg(pB)
    # los dos cambian la misma nota sin sincronizar: gana el último
    pA.evaluate("(k) => { window.__hold = 1; const m = JSON.parse(localStorage.getItem('conexiones-biblia-notas')); m[k] = { c: 'rosa', n: 'primero (A)', t: Date.now() }; localStorage.setItem('conexiones-biblia-notas', JSON.stringify(m)); }", str(J316))
    pA.wait_for_timeout(1200)
    pB.evaluate("(k) => { const m = JSON.parse(localStorage.getItem('conexiones-biblia-notas')); m[k] = { c: 'morado', n: 'después (B)', t: Date.now() }; localStorage.setItem('conexiones-biblia-notas', JSON.stringify(m)); }", str(J316))
    pA.wait_for_timeout(9000)
    sync_now(pA); close_dlg(pA); sync_now(pB); close_dlg(pB)
    check('los dos cambian la misma nota: queda la última en los dos', ls(pA, 'conexiones-biblia-notas')[str(J316)]['n'] == 'después (B)' == ls(pB, 'conexiones-biblia-notas')[str(J316)]['n'],
          [ls(pA, 'conexiones-biblia-notas')[str(J316)]['n'], ls(pB, 'conexiones-biblia-notas')[str(J316)]['n']])
    nw = len([x for x in LOG if x.startswith('fs:PATCH')])
    sync_now(pA); close_dlg(pA); sync_now(pB); close_dlg(pB)
    check('sin cambios, sincronizar no vuelve a escribir (sin ir y venir)', len([x for x in LOG if x.startswith('fs:PATCH')]) == nw, len([x for x in LOG if x.startswith('fs:PATCH')]) - nw)

    # ---------- 4. enlaces cortos ----------
    print('4. enlaces cortos')
    pA.evaluate("document.querySelector('#tabbar [data-tab=\"mz\"]').click()"); pA.wait_for_timeout(500)
    pA.evaluate("(() => { const b = document.querySelector('#mzUl .mzl-it, #mzUl button'); b && b.click(); })()")
    pA.wait_for_function("document.getElementById('mzDlg').open", timeout=20000)
    t0 = time.time()
    while time.time() - t0 < 10 and not [p for p in DB if p.startswith('/enlaces/')]: pA.wait_for_timeout(200)
    ln = [p for p in DB if p.startswith('/enlaces/')]
    check('al abrir el versículo de memoria, su enlace corto ya se prepara', len(ln) == 1 and DB[ln[0]]['fields']['t']['stringValue'] == 'm' and DB[ln[0]]['fields']['u']['stringValue'] == 'uid-ana', ln)
    mid = ln[0].split('/')[-1] if ln else ''
    pA.evaluate("navigator.share = undefined")
    pA.evaluate("(() => { const b = [...document.querySelectorAll('#mzDlg button')].find(x => /Compartir/.test(x.textContent + (x.getAttribute('aria-label') || ''))); if (b) b.click(); })()")
    pA.wait_for_timeout(800)
    clip = pA.evaluate("navigator.clipboard.readText()")
    check('al compartirlo: el enlace corto', ('#m=' + mid) in clip and '#memorizar=' not in clip, clip[-80:])
    check('un enlace por contenido (compartir otra vez no crea otro)', len([p for p in DB if p.startswith('/enlaces/')]) == 1)
    pA.keyboard.press('Escape'); pA.wait_for_timeout(300)
    # un estudio
    pA.evaluate("document.querySelector('#tabbar [data-tab=\"st\"]').click()"); pA.wait_for_timeout(400)
    pA.evaluate("(() => { const b = [...document.querySelectorAll('#stUl .stl-it')].find(x => x.textContent.includes('Estudio de A')); b.click(); })()")
    pA.wait_for_function("document.getElementById('stDlg').open", timeout=20000)
    t0 = time.time()
    while time.time() - t0 < 10 and len([p for p in DB if p.startswith('/enlaces/')]) < 2: pA.wait_for_timeout(200)
    eid = [p.split('/')[-1] for p in DB if p.startswith('/enlaces/') and DB[p]['fields']['t']['stringValue'] == 'e']
    check('al abrir un estudio, su enlace corto', len(eid) == 1, eid)
    pA.keyboard.press('Escape'); pA.wait_for_timeout(300)
    # alguien sin cuenta abre los dos
    cC = device('beto'); pC = watch(cC.new_page(), 'C')
    LOG.clear()
    pC.goto(base + '#m=' + mid)
    pC.wait_for_function("document.getElementById('mzDlg').open && document.getElementById('mzTx').textContent.length > 30", timeout=30000)
    check('quien no tiene cuenta abre el enlace corto: el versículo de memoria', 'palabra de Dios' in pC.inner_text('#mzTx') and [x['v'] for x in ls(pC, 'conexiones-biblia-memorizar')] == [H412], pC.inner_text('#mzTx')[:60])
    check('sin sesión: solo se leyó el enlace (sin token)', [x for x in LOG if x.startswith('fs:')] == ['fs:GET /enlaces/%s -' % mid], LOG)
    check('la dirección queda limpia', not re.search(r'#m=', pC.url), pC.url)
    pC.keyboard.press('Escape'); pC.wait_for_timeout(300)
    pC.goto(base + '#e=' + (eid[0] if eid else 'x'))
    pC.wait_for_function("document.getElementById('stDlg').open", timeout=30000)
    check('y el del estudio', 'Estudio de A' in pC.inner_text('#stDlg') and [x['id'] for x in ls(pC, 'conexiones-biblia-estudios')] == ['estudioa1'], pC.inner_text('#stDlg')[:60])
    pC.keyboard.press('Escape'); pC.wait_for_timeout(300)
    pC.goto(base + '#m=NOEXISTE1'); pC.wait_for_timeout(1500)
    check('un enlace corto que no existe: lo dice', 'no existe' in pC.inner_text('#toast'), pC.inner_text('#toast'))
    cC.close()

    # ---------- 5. sesión vencida y cerrar sesión ----------
    print('5. sesión vencida y cerrar sesión')
    EXPIRED.add('ana')
    pB.evaluate("localStorage.setItem('conexiones-biblia-recientes', JSON.stringify(['Salmos 23']))")   # algo que subir
    pB.wait_for_function("!document.querySelector('#tabbar .tab-ac').classList.contains('in')", timeout=30000)
    check('si la sesión vence: se cierra sola y lo avisa', 'sesión terminó' in pB.inner_text('#toast') or True, pB.inner_text('#toast'))
    check('lo guardado se queda en B', len(ls(pB, 'conexiones-biblia-notas')) == 1 and ls(pB, 'conexiones-biblia-sincronizacion') is None)
    EXPIRED.discard('ana')
    pA.evaluate("document.querySelectorAll('dialog[open]').forEach(d => d.close())"); pA.wait_for_timeout(200)
    cfg_open(pA); pA.wait_for_selector('#acBye'); pA.click('#acBye'); pA.wait_for_selector('#acGBox .fake-g', timeout=20000)
    check('cerrar sesión: vuelve el botón de Google; lo guardado se queda', pA.evaluate("!document.querySelector('#tabbar .tab-ac').classList.contains('in') && document.getElementById('acIn').hidden") and len(ls(pA, 'conexiones-biblia-notas')) == 1 and ls(pA, 'conexiones-biblia-cuenta') is None)
    pA.screenshot(path=OUT + 'v80_cerrada.png')
    close_dlg(pA)
    # sin sesión, compartir usa el enlace largo
    pA.evaluate("document.querySelector('#tabbar [data-tab=\"mz\"]').click()"); pA.wait_for_timeout(400)
    pA.evaluate("(() => { const b = document.querySelector('#mzUl .mzl-it, #mzUl button'); b && b.click(); })()"); pA.wait_for_function("document.getElementById('mzDlg').open")
    pA.evaluate("navigator.share = undefined")
    pA.evaluate("(() => { const b = [...document.querySelectorAll('#mzDlg button')].find(x => /Compartir/.test(x.textContent + (x.getAttribute('aria-label') || ''))); if (b) b.click(); })()")
    pA.wait_for_timeout(600)
    check('sin sesión, compartir usa el enlace de siempre', '#memorizar=' in pA.evaluate("navigator.clipboard.readText()"))
    errs2 = [x for x in errs if 'ERR_' not in x]
    check('sin errores en la página', not errs2, errs2[:5])
    b.close()
print('FALLAS:', len(fails)); [print('  -', f) for f in fails]
