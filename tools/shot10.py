"""Toques en las citas (Lista y «Pasajes más respaldados").
Uso: python3 shot10.py [pagina]   (index.html = versión nueva, con aserciones; otra = solo informe)"""
import os, sys
from playwright.sync_api import sync_playwright

PAGE = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
STRICT = PAGE == 'index.html'
BASE = 'http://127.0.0.1:8765/' + PAGE
OUT = '../shots10'
os.makedirs(OUT, exist_ok=True)
fails, errs = [], []


def check(cond, msg):
    if STRICT:
        print(('OK   ' if cond else 'FAIL ') + msg)
        if not cond:
            fails.append(msg)
    else:
        print('     ' + msg + ('' if cond else '   <-- PROBLEMA'))


# espía: cuenta los clics que llegan a un enlace externo (lo que una app o el navegador usaría para abrir el sitio)
SPY = """
window.__clicks = 0; window.__cm = [];
window.addEventListener('click', (e) => { const a = e.target.closest && e.target.closest('a'); if (a && a.target === '_blank') window.__clicks++; }, true);
window.addEventListener('contextmenu', (e) => { window.__cm.push(e.defaultPrevented); });
"""
# celular que dice tener «mouse» (hover: hover), como algunos con lápiz
FAKE_HOVER = """
(() => { const orig = window.matchMedia.bind(window);
  const fake = (q, m) => ({ matches: m, media: q, onchange: null, addListener() {}, removeListener() {}, addEventListener() {}, removeEventListener() {}, dispatchEvent() { return false; } });
  window.matchMedia = (q) => (/^\\(\\s*hover\\s*:\\s*none\\s*\\)$/.test(q) ? fake(q, false) : /^\\(\\s*hover\\s*:\\s*hover\\s*\\)$/.test(q) ? fake(q, true) : orig(q)); })();
"""
KINDS = {
    'movil': dict(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True),
    'movil_mouse': dict(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True),
    'laptop_tactil': dict(viewport={'width': 1366, 'height': 800}, has_touch=True),
    'escritorio': dict(viewport={'width': 1440, 'height': 900}),
}


def mk(b, kind, h='#isaias-53/lista'):
    ctx = b.new_context(**KINDS[kind])
    ctx.add_init_script(SPY + (FAKE_HOVER if kind == 'movil_mouse' else ''))
    ctx.route('**/www.biblegateway.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html><body>BG</body></html>'))
    page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    popups = []
    ctx.on('page', lambda p: popups.append(p))
    page.goto(BASE + h)
    page.wait_for_function("document.getElementById('plotTitle').textContent === 'Qué conexiones mostrar' && !!document.querySelector('#listBody .ls-grp, #listBody .ls-empty, #listBody p')", timeout=60000)
    if '/lista' in h:
        page.wait_for_selector('#listBody details.ls-grp', timeout=15000)
        page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=20000)   # texto RV1909 cargado
    else:
        page.wait_for_selector('#pTop li a.cite', timeout=15000)
    return ctx, page, popups


def st(page):
    return page.evaluate("""() => { const t = document.getElementById('vtip');
      return {shown: !t.hidden, title: t.hidden ? '' : (t.querySelector('.vblk.me .vt') || t.querySelector('.vt') || {}).textContent, clicks: window.__clicks,
              cm: window.__cm.slice(), url: location.href, hint: document.getElementById('lsHint').textContent}; }""")


def prep(page, loc):
    loc.scroll_into_view_if_needed()
    page.wait_for_timeout(450)


def report(kind, page, popups, label):
    s = st(page)
    print(f'   [{kind}] {label}: ventana={"sí" if s["shown"] else "no"} ({s["title"]}) · clics al enlace={s["clicks"]} · pestañas abiertas={len(popups)}')
    return s


with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    print(f'===== {PAGE} =====')

    # ---------- 1) toque en una cita de la Lista, en los tres tipos de pantalla táctil ----------
    for kind in ('movil', 'movil_mouse', 'laptop_tactil'):
        ctx, page, popups = mk(b, kind)
        s0 = st(page)
        print(f'   [{kind}] pista inicial: {s0["hint"]}')
        chip = page.locator('#listBody a.ls-ref').nth(4)
        lab = chip.get_attribute('data-t')
        prep(page, chip)
        chip.tap(); page.wait_for_timeout(500)
        s = report(kind, page, popups, f'toque en «{lab}»')
        check(s['shown'] and s['title'] == lab, f'{kind}: el toque muestra la ventana de {lab}')
        check(len(popups) == 0, f'{kind}: el toque NO abre el sitio externo')
        check(s['clicks'] == 0, f'{kind}: el toque no genera clic en el enlace (nada que la app pueda interceptar)')
        page.screenshot(path=f'{OUT}/{PAGE.split(".")[0]}_{kind}_tap.png')
        if STRICT:
            check(s['hint'].startswith('Toca una cita'), f'{kind}: después de tocar, la pista dice «Toca una cita…» -> {s["hint"]}')
            # segundo toque en la misma cita: cierra
            chip.tap(); page.wait_for_timeout(350)
            s = st(page)
            check(not s['shown'] and len(popups) == 0 and s['clicks'] == 0, f'{kind}: segundo toque cierra, sin abrir nada')
            # toque en otra cita: cambia la ventana
            chip.tap(); page.wait_for_timeout(300)
            other = page.locator('#listBody a.ls-ref').nth(6); lab2 = other.get_attribute('data-t')
            other.tap(); page.wait_for_timeout(350)
            s = st(page)
            check(s['shown'] and s['title'] == lab2 and len(popups) == 0, f'{kind}: tocar otra cita cambia la ventana a {lab2}')
            hl = page.evaluate("[...document.querySelectorAll('#listBody a.ls-ref[aria-describedby]')].map(a => a.dataset.t)")
            check(hl == [lab2], f'{kind}: solo la cita abierta queda resaltada {hl}')
            # tocar fuera: cierra
            pt = page.evaluate("(() => { const r = document.getElementById('vtip').getBoundingClientRect(); const y = r.bottom + 12 < innerHeight ? r.bottom + 12 : Math.max(2, r.top - 12); return [3, Math.round(y)]; })()")
            page.touchscreen.tap(pt[0], pt[1]); page.wait_for_timeout(350)   # fuera de la ventana (ahora es más alta: lleva la clase de la conexión)
            check(not st(page)['shown'], f'{kind}: tocar fuera cierra la ventana')
            # el enlace de DENTRO de la ventana sí abre el sitio externo
            other.tap(); page.wait_for_timeout(350)
            inner = page.locator('#vtip .vsrc a')
            inner.tap(); page.wait_for_timeout(900)
            check(len(popups) == 1 and 'biblegateway.com' in popups[0].url, f'{kind}: «Leer en la RVR1960 ↗» dentro de la ventana abre el sitio ({popups[0].url[:60] if popups else "nada"})')
            for pp in popups[1:]: pass
        ctx.close()

    # ---------- 2) citas del panel «Pasajes más respaldados» ----------
    ctx, page, popups = mk(b, 'movil_mouse', '#isaias-53')
    cite = page.locator('#pTop li a.cite').nth(1)
    lab = cite.get_attribute('data-t'); prep(page, cite)
    cite.tap(); page.wait_for_timeout(500)
    s = report('movil_mouse', page, popups, f'panel: toque en «{lab}»')
    check(s['shown'] and s['title'] == lab and len(popups) == 0 and s['clicks'] == 0, 'panel: el toque solo muestra la ventana')
    page.screenshot(path=f'{OUT}/{PAGE.split(".")[0]}_panel_tap.png')
    ctx.close()

    if STRICT:
        # ---------- 3) arrastrar el dedo desde una cita = desplazar la página, no abrir nada ----------
        ctx, page, popups = mk(b, 'movil')
        chip = page.locator('#listBody a.ls-ref').nth(8); prep(page, chip)
        bx = chip.bounding_box(); x, y = bx['x'] + bx['width'] / 2, bx['y'] + bx['height'] / 2
        cdp = ctx.new_cdp_session(page)
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
        for k in range(1, 9):
            cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y - 9 * k}]})
            page.wait_for_timeout(16)
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        page.wait_for_timeout(450)
        s = st(page)
        check(not s['shown'] and len(popups) == 0 and s['clicks'] == 0, 'arrastrar desde una cita: no abre ventana ni enlace')
        # ---------- 4) mantener presionado: ventana en vez del menú del enlace ----------
        chip = page.locator('#listBody a.ls-ref').nth(2); lab = chip.get_attribute('data-t'); prep(page, chip)
        bx = chip.bounding_box(); x, y = bx['x'] + bx['width'] / 2, bx['y'] + bx['height'] / 2
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
        page.wait_for_timeout(900)
        native_cm = len(st(page)['cm'])
        if not native_cm:   # si el modo sin pantalla no genera el menú contextual, se simula como lo hace Android
            page.evaluate("(l) => document.querySelector(`#listBody a.ls-ref[data-t=\"${l}\"]`).dispatchEvent(new PointerEvent('contextmenu', {bubbles: true, cancelable: true, pointerType: 'touch'}))", lab)
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        page.wait_for_timeout(450)
        s = st(page)
        print(f'   toque largo: menú contextual {"nativo" if native_cm else "simulado"}; cancelado={s["cm"]}')
        check(s['cm'] and all(s['cm']) and s['shown'] and s['title'] == lab and len(popups) == 0 and s['clicks'] == 0,
              f'mantener presionada «{lab}»: muestra la ventana, sin menú del enlace ni clic')
        ctx.close()

        # ---------- 5) computadora con ratón: igual que antes ----------
        ctx, page, popups = mk(b, 'escritorio')
        check(st(page)['hint'].startswith('Pasa el cursor por una cita'), 'escritorio: pista «Pasa el cursor…»')
        chip = page.locator('#listBody a.ls-ref').nth(4); lab = chip.get_attribute('data-t'); prep(page, chip)
        chip.hover(); page.wait_for_timeout(450)
        s = st(page)
        check(s['shown'] and s['title'] == lab and len(popups) == 0, 'escritorio: pasar el cursor muestra la ventana')
        chip.click(); page.wait_for_timeout(900)
        check(len(popups) == 1, 'escritorio: el clic con ratón abre el sitio externo (como antes)')
        page.mouse.move(5, 5); page.wait_for_timeout(400)
        check(not st(page)['shown'], 'escritorio: al quitar el cursor se cierra')
        chip.click(button='right'); page.wait_for_timeout(300)
        check(st(page)['cm'] == [False], 'escritorio: el clic derecho deja el menú normal del enlace')
        page.keyboard.press('Escape')
        c2 = page.locator('#listBody a.ls-ref').nth(5); c2.focus(); page.keyboard.press('Enter'); page.wait_for_timeout(900)
        check(len(popups) == 2, 'escritorio: Enter con teclado abre el enlace (como antes)')
        ctx.close()

        # ---------- 6) laptop con pantalla táctil: el ratón sigue funcionando como ratón ----------
        ctx, page, popups = mk(b, 'laptop_tactil')
        chip = page.locator('#listBody a.ls-ref').nth(4); prep(page, chip)
        chip.tap(); page.wait_for_timeout(400)
        check(st(page)['shown'] and len(popups) == 0, 'laptop táctil: el toque solo muestra la ventana')
        page.mouse.move(5, 5); page.wait_for_timeout(200)
        c2 = page.locator('#listBody a.ls-ref').nth(7); lab2 = c2.get_attribute('data-t')
        c2.hover(); page.wait_for_timeout(400)
        check(st(page)['title'] == lab2, 'laptop táctil: con el ratón, pasar el cursor cambia la ventana')
        c2.click(); page.wait_for_timeout(900)
        check(len(popups) == 1, 'laptop táctil: el clic con ratón abre el enlace')
        ctx.close()

    b.close()

print('\nerrores de página:', sorted(set(errs)) or 'ninguno')
if STRICT:
    print('FALLOS:', fails or 'ninguno')
    sys.exit(1 if fails else 0)
