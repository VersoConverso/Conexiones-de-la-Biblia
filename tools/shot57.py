"""v57: «Reportar un error» con el mensaje del autor: WhatsApp con su formato y el correo con el mismo mensaje en texto simple."""
import sys, urllib.parse
sys.path.insert(0, '.')
from fontpeek import ctx
from fontpeek import cfg_open, cfg_close, set_ver, set_size, set_wj, cur_ver, cur_size   # v84: la configuración (el engrane de abajo)
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots57/'
import os; os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:500] if info else ''))
    if not cond: fails.append(name)
SITE = 'https://versoconverso.github.io/Conexiones-de-la-Biblia/'
ANDROID = 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Mobile Safari/537.36'
EXP = '''*CONEXIONES DE LA BIBLIA*
_Reporte de error_

*¿Qué problema encontraste?*
Describe brevemente lo sucedido:


*¿Qué esperabas que sucediera?*
_Opcional:_


_Si es posible, adjunta una captura de pantalla._

━━━━━━━━━━━━━━
*INFORMACIÓN DEL REPORTE*
_Datos generados automáticamente_

• *Pasaje o búsqueda:* Hechos 24:25
• *Modo:* Estudio
• *Versión bíblica:* BES
• *Tamaño de letra:* Muy grande
• *Versión de la aplicación:* 84
• *Dispositivo:* Android
• *Navegador:* Chrome 158
• *Enlace:* https://versoconverso.github.io/Conexiones-de-la-Biblia/#hechos-24:25
━━━━━━━━━━━━━━

_¡Gracias por ayudarnos a mejorar Conexiones de la Biblia!_'''
LINKS = "() => [document.getElementById('repDlg').open, document.getElementById('repMail').getAttribute('href'), document.getElementById('repWa').getAttribute('href')]"
def texts(p, fr=None):
    o, mail, wa = (fr or p).evaluate(LINKS)
    q = mail.split('?', 1)[1]
    subj = urllib.parse.unquote(q.split('&body=')[0].replace('subject=', ''))
    body = urllib.parse.unquote(q.split('&body=')[1])
    if wa.startswith('intent://'):                      # v65: en Android, el WhatsApp de siempre
        wat = urllib.parse.unquote(wa.split('#Intent;')[0].split('&text=')[1])
    else:
        wat = urllib.parse.unquote(wa.split('?text=')[1])
    return o, mail, wa, subj, body, wat
def wa_kind(wa):
    if wa.startswith('https://wa.me/526421043307?text='): return 'wa.me'
    if wa.startswith('intent://send?phone=526421043307&text=') and wa.endswith(';end') and '#Intent;scheme=whatsapp;package=com.whatsapp;S.browser_fallback_url=' in wa:
        fb = urllib.parse.unquote(wa.split('S.browser_fallback_url=')[1][:-4])
        return 'intent' if fb.startswith('https://wa.me/526421043307?text=') and urllib.parse.unquote(fb.split('?text=')[1]) == urllib.parse.unquote(wa.split('#Intent;')[0].split('&text=')[1]) else 'intent-mal'
    return 'otro'
def field(t, k):
    for ln in t.split('\n'):
        if ln.startswith('• ' + k + ': '): return ln[len(k) + 4:]
    return None
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    def mk(ua=None, ver='bes', init=None, **kw):
        if ua: kw['user_agent'] = ua
        c = ctx(b, ver=ver, viewport={'width': 412, 'height': 860}, device_scale_factor=2, **kw)
        if init: c.add_init_script(init)
        return c
    def load(p, h):
        p.goto(base + h); p.wait_for_function("() => document.getElementById('lsTitle') && document.getElementById('lsTitle').textContent.length > 0 || !location.hash", timeout=60000)
        p.wait_for_timeout(1500)

    # 1) el mensaje del autor, tal cual (Android, Chrome 158, Hechos 24:25 en Estudio, BES, letra muy grande)
    c = mk(ANDROID, is_mobile=True, has_touch=True); p = c.new_page(); watch(p)
    load(p, '#hechos-24:25'); p.wait_for_selector('#listBody .ls-grp', timeout=60000)
    set_size(p, 'xl'); p.wait_for_timeout(300)   # v84: en la configuración
    p.click('#lsMenuBtn'); p.wait_for_timeout(200); p.click('#lsRep'); p.wait_for_timeout(300)
    o, mail, wa, subj, body, wat = texts(p)
    check('el menú ⋮ abre «Reportar un error»', o)
    check('WhatsApp: el mensaje del autor tal cual, con los datos de esta página', wat == EXP, '\n' + wat if wat != EXP else '')
    check('WhatsApp (Android): abre el WhatsApp de siempre (no el Business), al número del autor, con wa.me de respaldo', wa_kind(wa) == 'intent', wa[:120] + ' … ' + wa[-160:])
    check('correo: a isperval@gmail.com, con asunto', mail.startswith('mailto:isperval@gmail.com?subject=') and subj == 'Reporte de error · Conexiones de la Biblia', subj)
    check('correo: el mismo mensaje en texto simple (sin * ni _)', body == EXP.replace('*', '').replace('_', '') and '*' not in body and '_' not in body, '\n' + body[:300])
    p.screenshot(path=OUT + 'reportar.png')
    p.click('#repX'); p.wait_for_timeout(200)
    # Lectura y una búsqueda de palabras
    p.click('#modeSeg [data-mode=lectura]'); p.wait_for_timeout(800)
    p.fill('#jump', 'amor de Dios'); p.press('#jump', 'Enter'); p.wait_for_timeout(1500)
    p.locator('.srcnote [data-rep]').scroll_into_view_if_needed(); p.click('.srcnote [data-rep]'); p.wait_for_timeout(300)
    o, mail, wa, subj, body, wat = texts(p)
    check('abajo de la página también; en Lectura y en una búsqueda de palabras', o and field(body, 'Modo') == 'Lectura' and field(body, 'Pasaje o búsqueda') == '«amor de Dios»'
          and field(body, 'Enlace') == SITE + '#buscar=amor%20de%20Dios', [field(body, 'Modo'), field(body, 'Pasaje o búsqueda'), field(body, 'Enlace')])
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    c.close()

    # 2) dispositivos y navegadores
    CASES = [
        ('iPhone, Safari', 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Mobile/15E148 Safari/604.1', None, 'iPhone', 'Safari 17'),
        ('iPad (se presenta como Mac), Safari', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15',
         "Object.defineProperty(Navigator.prototype, 'maxTouchPoints', { get: () => 5 });", 'iPad', 'Safari 17'),
        ('Mac, Safari', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15', None, 'Mac', 'Safari 17'),
        ('Android, Samsung Internet', 'Mozilla/5.0 (Linux; Android 14; SAMSUNG SM-A546E) AppleWebKit/537.36 (KHTML, like Gecko) SamsungBrowser/25.0 Chrome/121.0.0.0 Mobile Safari/537.36', None, 'Android', 'Samsung Internet 25'),
        ('Windows, Edge', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0', None, 'Windows', 'Edge 131'),
        ('Android, Firefox', 'Mozilla/5.0 (Android 14; Mobile; rv:133.0) Gecko/133.0 Firefox/133.0', None, 'Android', 'Firefox 133'),
        ('iPhone, Chrome', 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/131.0.6778.73 Mobile/15E148 Safari/604.1', None, 'iPhone', 'Chrome 131'),
        ('Android, dentro de otra app', 'Mozilla/5.0 (Linux; Android 13; SM-A135F Build/TP1A.220624.014; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/131.0.6778.39 Mobile Safari/537.36', None, 'Android', 'Chrome 131 · dentro de otra app'),
        ('Android, app instalada', ANDROID, """(() => { const mm = window.matchMedia.bind(window);
            window.matchMedia = (q) => /display-mode:\\s*standalone/.test(q) ? { matches: true, media: q, onchange: null, addListener() {}, removeListener() {}, addEventListener() {}, removeEventListener() {}, dispatchEvent() { return false; } } : mm(q); })();""",
         'Android', 'Chrome 158 · app instalada'),
    ]
    for name, ua, init, dev, nav in CASES:
        c = mk(ua, init=init); p = c.new_page(); watch(p)
        p.goto(base); p.wait_for_timeout(2500)
        p.locator('.srcnote [data-rep]').scroll_into_view_if_needed(); p.click('.srcnote [data-rep]'); p.wait_for_timeout(300)
        o, mail, wa, subj, body, wat = texts(p)
        check(f'{name}: «{dev}», «{nav}»', o and field(body, 'Dispositivo') == dev and field(body, 'Navegador') == nav, [field(body, 'Dispositivo'), field(body, 'Navegador')])
        want = 'intent' if dev == 'Android' and 'dentro de otra app' not in nav else 'wa.me'
        check(f'{name}: WhatsApp por {want}', wa_kind(wa) == want and wat.replace('*', '').replace('_', '') == body, wa_kind(wa))
        if name == 'iPhone, Safari':
            check('al abrir sin enlace (v77): Juan 1, en Lectura, con su enlace', field(body, 'Pasaje o búsqueda') == 'Juan 1' and field(body, 'Enlace') == SITE + '#juan-1' and field(body, 'Modo') == 'Lectura', [field(body, 'Pasaje o búsqueda'), field(body, 'Enlace'), field(body, 'Modo')])
        c.close()

    # 3) dentro de otra página (un iframe)
    c = mk(ANDROID); p = c.new_page(); watch(p)
    p.set_content('<iframe src="%s#juan-3:16" style="width:400px;height:800px;border:0"></iframe>' % base)
    p.wait_for_timeout(4000)
    fr = p.frames[1]
    fr.locator('.srcnote [data-rep]').scroll_into_view_if_needed(); fr.click('.srcnote [data-rep]'); p.wait_for_timeout(300)
    o, mail, wa, subj, body, wat = texts(p, fr)
    check('dentro de otra página: lo dice, y el enlace es el de la página pública', field(body, 'Navegador') == 'Chrome 158 · dentro de otra página' and field(body, 'Enlace') == SITE + '#juan-3:16', [field(body, 'Navegador'), field(body, 'Enlace')])
    c.close()
    check('sin errores en la consola', not errs, errs[:3])
    b.close()
print('FALLAS:', len(fails), fails)
