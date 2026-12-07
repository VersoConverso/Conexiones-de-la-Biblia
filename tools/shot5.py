import os, re, sys
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8765/index.html'
OUT = '../shots5'
os.makedirs(OUT, exist_ok=True)
LINES = open('../build/data/rv1909.txt', encoding='utf-8').read().split('\n')
errs = []
fails = []


def check(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    if not cond:
        fails.append(msg)


def ready(page, h='#isaias-53'):
    page.goto(BASE + h)
    page.wait_for_function("document.getElementById('plotTitle').textContent.includes('conexiones entre')", timeout=60000)
    page.wait_for_selector('#pTop li a.cite', timeout=15000)


def vtip_state(page):
    return page.evaluate("""() => {
      const t = document.getElementById('vtip'); const r = t.getBoundingClientRect(); const m = t.querySelector('.vblk.me') || t;
      return {hidden: t.hidden, title: (m.querySelector('.vt')||{}).textContent || '',
              vs: [...m.querySelectorAll('.vs')].map(p => ({n: p.querySelector('sup').textContent, t: p.textContent.slice(p.querySelector('sup').textContent.length)})),
              rect: [r.left, r.top, r.right, r.bottom]};
    }""")


def cite_rects(page):
    return page.evaluate("[...document.querySelectorAll('#pTop a.cite')].map(a => { const r = a.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; })")


def overlaps(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def expected_first(v):
    s = v
    while s > 0 and not LINES[s] and v - s < 14:
        s -= 1
    return LINES[s]


def hover_and_read(page, loc):
    loc.hover()
    page.wait_for_selector('#vtip:not([hidden]) .vs', timeout=8000)
    page.wait_for_timeout(120)
    return vtip_state(page)


with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])

    # ============ 1) ESCRITORIO ANCHO, CLARO ============
    ctx = b.new_context(viewport={'width': 1440, 'height': 900})
    page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    ready(page)
    page.wait_for_timeout(2300)
    cites = page.locator('#pTop li a.cite')
    n = cites.count()
    check(n >= 10, f'hay citas en el panel ({n})')

    # recorrer TODAS las citas con hover directo (como quien baja por la lista)
    bad_overlap = 0; bad_text = 0; bad_title = 0
    for i in range(n):
        a = cites.nth(i)
        label = a.inner_text()
        st = hover_and_read(page, a)
        v = int(a.get_attribute('data-v'))
        exp = expected_first(v)
        if st['title'] != label: bad_title += 1; print('   titulo distinto:', label, '|', st['title'])
        if not st['vs'] or st['vs'][0]['t'] != exp:
            bad_text += 1; print('   texto distinto en', label, '|', (st['vs'][0]['t'] if st['vs'] else None), '|', exp[:80])
        rects = cite_rects(page)
        if any(overlaps(st['rect'], r) for r in rects):
            bad_overlap += 1; print('   la ventana tapa citas en', label, st['rect'])
        if i == 0:
            page.screenshot(path=f'{OUT}/w_light_first.png')
        if i == 3:
            page.screenshot(path=f'{OUT}/w_light_4.png')
    check(bad_title == 0, f'el titulo de la ventana coincide con la cita ({n} citas)')
    check(bad_text == 0, f'el texto mostrado coincide con el archivo RV1909 ({n} citas)')
    check(bad_overlap == 0, 'la ventana no tapa ninguna cita (vista ancha)')

    # cita con rango
    rng = None
    for i in range(n):
        if int(cites.nth(i).get_attribute('data-x')) > 0:
            rng = i; break
    if rng is not None:
        st = hover_and_read(page, cites.nth(rng))
        check(len(st['vs']) >= 2, f"cita con rango muestra varios versiculos ({cites.nth(rng).inner_text()} -> {[x['n'] for x in st['vs']]})")
        page.screenshot(path=f'{OUT}/w_light_range.png')

    # salir con el cursor -> se oculta
    page.mouse.move(300, 600); page.wait_for_timeout(450)
    check(vtip_state(page)['hidden'], 'al salir del panel la ventana se oculta')
    # teclado
    cites.nth(0).focus(); page.wait_for_timeout(250)
    check(not vtip_state(page)['hidden'], 'el foco con teclado muestra la ventana')
    check(page.evaluate("document.activeElement.getAttribute('aria-describedby')") == 'vtip', 'aria-describedby apunta a la ventana')
    page.keyboard.press('Escape'); page.wait_for_timeout(100)
    check(vtip_state(page)['hidden'], 'Escape la oculta')
    cites.nth(0).blur()
    ctx.close()

    # ============ 2) CAPITULOS CON NUMERACION DISTINTA ============
    ctx = b.new_context(viewport={'width': 1440, 'height': 900})
    page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    for h in ['#jonas-2', '#oseas-12', '#numeros-13', '#job-40', '#1samuel-24', '#salmos-51', '#malaquias-4']:
        try:
            ready(page, h)
            page.wait_for_timeout(1500)
            title = page.inner_text('#pTitle')
            cs = page.locator('#pTop li a.cite'); k = cs.count()
            ok = 0; bad = 0
            for i in range(k):
                a = cs.nth(i)
                st = hover_and_read(page, a)
                v = int(a.get_attribute('data-v'))
                if st['vs'] and st['vs'][0]['t'] == expected_first(v): ok += 1
                else: bad += 1
            print(f'   {h:14s} -> {title!r}: {k} citas, texto correcto {ok}, incorrecto {bad}')
            if bad: fails.append(f'texto incorrecto en {h}')
            page.mouse.move(300, 600); page.wait_for_timeout(300)
        except Exception as e:
            print('   ERROR en', h, str(e)[:160]); fails.append('error en ' + h)
    ctx.close()

    # ============ 3) OSCURO ============
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, color_scheme='dark')
    page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    ready(page); page.wait_for_timeout(2300)
    hover_and_read(page, page.locator('#pTop li a.cite').nth(2))
    page.screenshot(path=f'{OUT}/w_dark.png')
    ctx.close()

    # ============ 4) ESCRITORIO ANGOSTO (una sola columna) ============
    ctx = b.new_context(viewport={'width': 900, 'height': 800})
    page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    ready(page); page.wait_for_timeout(2300)
    c = page.locator('#pTop li a.cite').nth(6)
    c.scroll_into_view_if_needed(); page.wait_for_timeout(300)
    st = hover_and_read(page, c)
    r = cite_rects(page)[6]
    vw, vh = 900, 800
    check(st['rect'][0] >= 0 and st['rect'][2] <= vw and st['rect'][1] >= 0 and st['rect'][3] <= vh, f"ventana angosta dentro de la pantalla {[round(x) for x in st['rect']]}")
    check(st['rect'][3] <= r[1] + 1 or st['rect'][1] >= r[3] - 1, 'ventana angosta no tapa la propia cita')
    page.screenshot(path=f'{OUT}/n_900.png')
    ctx.close()

    # ============ 5) MOVIL ============
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
    page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    ready(page); page.wait_for_timeout(2300)
    check('Toca' in page.inner_text('#pHint'), 'pista tactil: ' + page.inner_text('#pHint'))
    c = page.locator('#pTop li a.cite').nth(4)
    c.scroll_into_view_if_needed(); page.wait_for_timeout(500)
    c.tap(); page.wait_for_selector('#vtip:not([hidden]) .vs', timeout=8000)
    st = vtip_state(page)
    check(st['rect'][0] >= 0 and st['rect'][2] <= 390, f"movil: ventana dentro del ancho {[round(x) for x in st['rect']]}")
    page.screenshot(path=f'{OUT}/m_tip.png')
    # segundo toque en la misma cita: cierra y NO navega
    n_pages = len(ctx.pages)
    c.tap(); page.wait_for_timeout(300)
    check(vtip_state(page)['hidden'], 'movil: segundo toque cierra')
    check(len(ctx.pages) == n_pages, 'movil: no se abrio otra pestana al tocar la cita')
    # tocar fuera cierra
    c.tap(); page.wait_for_timeout(300)
    # un texto que no es enlace ni botón y que no queda debajo de la ventana
    pt = page.evaluate("""() => { const t = document.getElementById('vtip').getBoundingClientRect();
      for (const sel of ['#pHint', '.phead p', '#pStats', '.plot-head p', '.lede']) {
        const e = document.querySelector(sel); if (!e) continue; const r = e.getBoundingClientRect();
        const x = r.left + Math.min(r.width / 2, 60), y = r.top + r.height / 2;
        if (y > 4 && y < innerHeight - 4 && !(x >= t.left && x <= t.right && y >= t.top && y <= t.bottom)) return [x, y, sel]; }
      return null; }""")
    if pt is None:
        page.evaluate('window.scrollBy(0, 300)'); page.wait_for_timeout(400)   # al desplazarse también se cierra
        print('   sin punto libre: se prueba desplazando')
    else:
        print(f'   ventana en {[round(x) for x in vtip_state(page)["rect"]]}, toque fuera en {pt[2]} ({round(pt[0])}, {round(pt[1])})')
        page.touchscreen.tap(pt[0], pt[1]); page.wait_for_timeout(250)
    check(vtip_state(page)['hidden'], 'movil: tocar fuera cierra')
    check(page.evaluate('document.documentElement.scrollWidth <= document.documentElement.clientWidth'), 'movil: sin desbordamiento horizontal')
    ctx.close()
    b.close()

print('\nerrores de pagina:', sorted(set(errs)) or 'ninguno')
print('FALLOS:', fails or 'ninguno')
sys.exit(1 if fails else 0)
