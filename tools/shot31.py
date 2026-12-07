"""v27: la página se puede instalar (manifest + service worker) y abre sin conexión."""
from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8765/'
SH = '../shots28/'
fails = []
def check(c, m):
    print(('OK   ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
READY = """() => !!document.querySelector('#listBody .ls-grp') && !document.querySelector('#listBody .lv-txt.wait')"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    import tempfile
    # perfil normal (no de incógnito): Chrome solo deja instalar fuera del modo incógnito
    c = p.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path='/usr/bin/google-chrome', args=['--no-sandbox'],
                                             viewport={'width': 412, 'height': 860}, device_scale_factor=2, is_mobile=True, has_touch=True)
    import sys; sys.path.insert(0, '.'); import fontpeek
    c.add_init_script("try { if (!localStorage.getItem('conexiones-biblia-modo')) localStorage.setItem('conexiones-biblia-modo', 'estudio'); } catch (e) {}")   # como antes: los enlaces en Estudio (desde la v77, la app abre en Lectura)
    c.route('**/fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=fontpeek.css_for(r.request.url)))
    c.route('**/fonts.gstatic.com/local/**', lambda r: r.fulfill(status=200, content_type='font/woff2', headers=fontpeek.CORS, path=fontpeek.font_file(r.request.url)))
    errs = []
    pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE + 'index.html#mateo-7:7'); pg.wait_for_function(READY, timeout=60000)
    # el service worker se registra 4 s después de cargar y guarda la página y los datos
    pg.wait_for_function("navigator.serviceWorker.controller !== null", timeout=30000)
    keys = pg.evaluate("""async () => { const ks = await caches.keys(); const out = {};
      for (const k of ks) out[k] = (await (await caches.open(k)).keys()).map(r => new URL(r.url).pathname.replace(/^\\//, ''));
      return out; }""")
    print('      cachés:', keys)
    allk = sum(keys.values(), [])
    need = ['index.html', 'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/icon-maskable-512.png',
            'data/refs.b64.txt', 'data/refs-cap.b64.txt', 'data/refs-clase.b64.txt', 'data/rojo.txt'] + \
           ['data/%s/%02d.txt' % (d, i) for d in ('bes', 'rv1909') for i in range(1, 67)]   # desde la v79, un archivo por libro
    check(list(keys) == ['conexiones-v4'] and all(n in allk for n in need), 'el service worker guarda la página, los íconos y los datos (las dos versiones por libros, las conexiones y el rojo) ' + str([n for n in need if n not in allk][:5]))
    # instalable según Chrome
    cdp = c.new_cdp_session(pg)
    inst = cdp.send('Page.getInstallabilityErrors')
    man = cdp.send('Page.getAppManifest')
    check(inst.get('installabilityErrors') == [], f'Chrome no encuentra impedimentos para instalarla {inst.get("installabilityErrors")}')
    check(man.get('errors') == [] and 'Conexiones de la Biblia' in man.get('data', ''), f'manifest sin errores {man.get("errors")}')
    icons = pg.evaluate("""async () => { const out = [];
      for (const u of ['icons/icon-192.png', 'icons/icon-512.png', 'icons/icon-maskable-512.png', 'icons/apple-touch-icon.png', 'icons/favicon-32.png', 'icons/icon.svg']) {
        const r = await fetch(u); const blob = await r.blob(); let wh = null;
        if (blob.type.startsWith('image/png')) { const bm = await createImageBitmap(blob); wh = bm.width + 'x' + bm.height; }
        out.push(u.split('/')[1] + ' ' + r.status + ' ' + (wh || blob.type)); }
      return out; }""")
    check(icons == ['icon-192.png 200 192x192', 'icon-512.png 200 512x512', 'icon-maskable-512.png 200 512x512', 'apple-touch-icon.png 200 180x180', 'favicon-32.png 200 32x32', 'icon.svg 200 image/svg+xml'], f'íconos {icons}')
    head = pg.evaluate("[...document.querySelectorAll('link[rel=manifest], link[rel=icon], link[rel=apple-touch-icon], meta[name=theme-color]')].length")
    check(head == 6, f'etiquetas del ícono y del manifest en la cabecera ({head})')
    # sin conexión: se vuelve a abrir y una búsqueda nueva trae referencias con su texto
    c.set_offline(True)
    pg.goto(BASE + 'index.html#juan-3:16'); pg.wait_for_function(READY, timeout=30000)
    n = pg.evaluate("document.querySelectorAll('#listBody .lv-row').length")
    txt = pg.evaluate("document.querySelector('#listBody .lv-txt').textContent.slice(0, 40)")
    check(n > 0 and len(txt) > 10, f'sin conexión abre y busca Juan 3:16: {n} filas, «{txt}…»')
    pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(500)
    print('      tipografía sin conexión:', pg.evaluate("document.fonts.check('16px Literata')"), pg.evaluate("getComputedStyle(document.querySelector('.lv-txt')).fontFamily"))
    pg.goto(BASE + '#salmos-23:1'); pg.wait_for_function(READY, timeout=30000)
    check(pg.evaluate("document.querySelectorAll('#listBody .lv-row').length") > 0, 'sin conexión también abre desde la dirección de la carpeta (./)')
    pg.screenshot(path=SH + 'v27_offline.png')
    c.set_offline(False)
    check(not errs, f'sin errores de página {errs}')
    c.close()

    # dentro de un marco aislado (como en el artefacto), registrar el service worker no da errores
    c = b.new_context(viewport={'width': 412, 'height': 860})
    c.add_init_script("try { if (!localStorage.getItem('conexiones-biblia-traduccion')) localStorage.setItem('conexiones-biblia-traduccion', 'rv'); } catch (e) {}")   # como antes: la RV1909 (la primera vez, la página abre en la BES)
    c.add_init_script("try { if (!localStorage.getItem('conexiones-biblia-modo')) localStorage.setItem('conexiones-biblia-modo', 'estudio'); } catch (e) {}")   # como antes: los enlaces en Estudio (desde la v77, la app abre en Lectura)
    c.add_init_script("window.__errs = []; addEventListener('error', (e) => __errs.push(String(e.message))); addEventListener('unhandledrejection', (e) => __errs.push(String(e.reason)));")
    pg = c.new_page()
    pg.set_content(f'<iframe id="f" sandbox="allow-scripts" src="{BASE}index.html" style="width:400px;height:700px"></iframe>')
    pg.wait_for_timeout(6500)
    fr = [f for f in pg.frames if f.url.startswith(BASE)][0]
    fe = fr.evaluate("window.__errs")
    sw_errs = [e for e in fe if 'erviceWorker' in e or 'sw.js' in e or 'SecurityError' in e]
    check(sw_errs == [], f'en un marco aislado el registro falla en silencio {sw_errs} (otros: {len(fe)})')
    c.close()
    b.close()
print('FALLAS:', len(fails))
