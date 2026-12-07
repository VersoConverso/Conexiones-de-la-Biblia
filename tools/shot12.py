"""Ventana de comparación: arriba el versículo del capítulo, abajo el pasaje conectado (Lista y panel)."""
import os, re, ast, sys, struct, array, random, time
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8765/index.html'
OUT = '../shots12'
os.makedirs(OUT, exist_ok=True)
fails, errs = [], []


def check(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    if not cond:
        fails.append(msg)


# ---------- verdad independiente ----------
data = open('../build/data/refs.bin', 'rb').read()
NCH = 1189
chapV = list(data[12:12 + NCH])
js = open('./page.js', encoding='utf-8').read()
BOOKS = ast.literal_eval(re.search(r"const BOOKS = (\[.*?\n\]);", js, re.S).group(1))
NAMES = [f'{b[0]} {k}' for b in BOOKS for k in range(1, b[4] + 1)]
START = [0]
for v in chapV: START.append(START[-1] + v)
TOTAL = START[-1]
VC = [0] * TOTAL
for c in range(NCH):
    for i in range(START[c], START[c + 1]): VC[i] = c
LINES = open('../build/data/rv1909.txt', encoding='utf-8').read().split('\n')


def first_text(v):
    s = v
    while s > 0 and not LINES[s] and v - s < 14: s -= 1
    return LINES[s]


def label(v, x):
    c = VC[v]; s = f'{NAMES[c]}:{v - START[c] + 1}'
    if x > 0:
        e = min(TOTAL - 1, v + x); c2 = VC[e]
        s += '-' + (str(e - START[c2] + 1) if c2 == c else f'{NAMES[c2].split()[-1]}:{e - START[c2] + 1}')
    return s


def rows_in(v, x):
    """filas de la RV1909 que abarca el rango (como las cuenta la página)"""
    e = min(TOTAL - 1, v + x); s = v
    while s > 0 and not LINES[s] and v - s < 14: s -= 1
    return sum(1 for i in range(s, e + 1) if LINES[i])


CARD = """() => { const t = document.getElementById('vtip'), r = t.getBoundingClientRect();
  const blk = (b) => { if (!b) return null; const vs = [...b.querySelectorAll('.vs')], p0 = vs[0], sp = p0 ? p0.querySelector('sup') : null;
    return {title: b.querySelector('.vt').textContent, first: p0 ? p0.textContent.slice(sp ? sp.textContent.length : 0) : '', n: vs.length,
            more: (b.querySelector('.vmsg') || {}).textContent || ''}; };
  return {shown: !t.hidden, order: [...t.querySelectorAll('.vblk')].map(b => b.classList.contains('me') ? 'me' : 'pair'),
          me: blk(t.querySelector('.vblk.me')), pair: blk(t.querySelector('.vblk.pair')), sep: t.querySelectorAll('.vsep').length,
          msgs: [...t.querySelectorAll(':scope > .vmsg')].map(m => m.textContent), link: (t.querySelector('.vsrc a') || {}).href || '',
          rect: [r.left, r.top, r.right, r.bottom], vw: document.documentElement.clientWidth, vh: innerHeight}; }"""


def overlaps(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def read_on(page, a, tap=False):
    a.scroll_into_view_if_needed(); page.mouse.move(3, 3); page.wait_for_timeout(280)
    if tap: a.tap()
    else: a.hover()
    page.wait_for_selector('#vtip:not([hidden]) .vs', timeout=8000); page.wait_for_timeout(120)
    card = page.evaluate(CARD)
    cr = a.evaluate('e => { const q = e.getBoundingClientRect(); return [q.left, q.top, q.right, q.bottom]; }')
    return card, cr


def verify(card, cr, a_attrs, own_first, tag):
    v, x, pv, px, t = (int(a_attrs['v']), int(a_attrs['x']), int(a_attrs['pv']), int(a_attrs['px']), a_attrs['t'])
    me, pair = card['me'], card['pair']
    problems = []
    want_order = ['pair', 'me'] if own_first == 'pair' else ['me', 'pair']
    if card['order'] != want_order: problems.append(f"orden {card['order']}")
    if card['sep'] != 1: problems.append('separador')
    if me['title'] != t or me['first'] != first_text(v): problems.append(f"cita: {me['title']}")
    if pair['title'] != label(pv, px) or pair['first'] != first_text(pv): problems.append(f"pareja: {pair['title']} (esperado {label(pv, px)})")
    own = pair if own_first == 'pair' else me
    own_x = px if own_first == 'pair' else x
    own_v = pv if own_first == 'pair' else v
    if own_x > 0:
        total = rows_in(own_v, own_x)
        if own['n'] > 3 or (total > own['n'] and 'más' not in own['more']): problems.append(f"rango propio: {own['n']} filas de {total}, aviso «{own['more']}»")
    r = card['rect']
    if not (r[0] >= 0 and r[2] <= card['vw'] + 0.5 and r[1] >= 0 and r[3] <= card['vh'] + 0.5): problems.append(f'fuera de pantalla {r}')
    if overlaps(r, cr): problems.append('tapa la cita')
    if problems: print(f'   {tag} {t}: ' + '; '.join(problems))
    return not problems


def attrs(a):
    return a.evaluate("e => ({v: e.dataset.v, x: e.dataset.x, pv: e.dataset.pv, px: e.dataset.px, t: e.dataset.t, mine: e.dataset.mine || '', href: e.href})")


with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])

    # ============ 1) Lista, escritorio ============
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    page.goto(BASE + '#isaias-53/lista')
    page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=60000)
    chips = page.locator('#listBody a.ls-ref'); n = chips.count()
    all_attrs = chips.evaluate_all("as => as.map(e => ({px: +e.dataset.px}))")
    ranged = [i for i, q in enumerate(all_attrs) if q['px'] > 0]
    single = [i for i, q in enumerate(all_attrs) if q['px'] == 0]
    random.seed(11)
    sample = sorted(set([0, n - 1] + random.sample(ranged, 7) + random.sample(single, 7)))
    ok_n = 0
    for i in sample:
        a = chips.nth(i); at = attrs(a)
        card, cr = read_on(page, a)
        good = verify(card, cr, at, 'pair', 'lista')
        if card['link'] != at['href']: good = False; print('   enlace distinto', at['t'], card['link'])
        ok_n += good
    check(ok_n == len(sample), f'Lista: {ok_n}/{len(sample)} ventanas con el versículo del capítulo arriba y la cita abajo, textos exactos ({len([i for i in sample if i in ranged])} con rango propio)')
    # ejemplo con rango largo del capítulo (1-12)
    a = page.locator('#listBody a.ls-ref[data-t="Lucas 18:31"]').first; at = attrs(a)
    card, cr = read_on(page, a)
    print(f"   rango largo: «{card['pair']['title']}» muestra {card['pair']['n']} filas + «{card['pair']['more']}»")
    check(card['pair']['title'] == 'Isaías 53:1-12' and card['pair']['n'] <= 3 and 'más' in card['pair']['more'], 'rango largo del capítulo: solo el inicio y aviso de cuántos versículos más')
    page.screenshot(path=f'{OUT}/w_lista_rango.png')
    page.mouse.move(3, 3); page.wait_for_timeout(300)

    # ============ 2) panel «Pasajes más respaldados» ============
    rows = page.locator('#pTop li'); nr = rows.count(); ok_own = ok_other = 0
    for r_i in range(nr):
        own_a = rows.nth(r_i).locator('a.cite').nth(0); oth_a = rows.nth(r_i).locator('a.cite').nth(1)
        ao, ah = attrs(own_a), attrs(oth_a)
        card, cr = read_on(page, own_a)
        ok_own += verify(card, cr, ao, 'me', 'panel(capítulo)') and ao['mine'] == '1'
        card, cr = read_on(page, oth_a)
        ok_other += verify(card, cr, ah, 'pair', 'panel(conectado)') and ah['mine'] == ''
    check(ok_own == nr, f'panel: cita del capítulo -> {ok_own}/{nr} ventanas con ella arriba y su pareja abajo')
    check(ok_other == nr, f'panel: cita conectada -> {ok_other}/{nr} ventanas con el versículo del capítulo arriba')
    page.screenshot(path=f'{OUT}/w_panel.png')
    ctx.close()

    # ============ 3) celular ============
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
    page = ctx.new_page(); page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    page.goto(BASE + '#isaias-53/lista')
    page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=60000)
    ok_m = 0; labs = ['Isaías 51:9', 'Lucas 24:26', 'Hechos 8:32', 'Mateo 8:17', 'Juan 19:38-42']
    for lab in labs:
        a = page.locator(f'#listBody a.ls-ref[data-t="{lab}"]').first; at = attrs(a)
        card, cr = read_on(page, a, tap=True)
        ok_m += verify(card, cr, at, 'pair', 'móvil')
        page.screenshot(path=f'{OUT}/m_{lab.replace(" ", "_").replace(":", "-")}.png')
        a.tap(); page.wait_for_timeout(300)
    check(ok_m == len(labs), f'celular: {ok_m}/{len(labs)} ventanas completas, dentro de la pantalla y sin tapar la cita')
    ctx.close()

    # ============ 4) mientras carga el texto ============
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}); page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    held = []
    page.route('**/data/rv1909.txt', lambda r: held.append(r))      # la descarga queda retenida hasta soltarla
    page.goto(BASE + '#isaias-53/lista')
    page.wait_for_selector('#listBody details.ls-grp', timeout=60000)
    a = page.locator('#listBody a.ls-ref').nth(3); a.hover()
    page.wait_for_selector('#vtip:not([hidden])', timeout=5000); page.wait_for_timeout(150)
    card = page.evaluate(CARD)
    check(len(held) == 1 and card['order'] == ['pair', 'me'] and card['msgs'] == ['Cargando el texto…'] and card['me']['n'] == 0 and card['pair']['n'] == 0,
          f"cargando: los dos títulos y un solo «Cargando el texto…» -> {card['order']} {card['msgs']} (descargas retenidas: {len(held)})")
    page.screenshot(path=f'{OUT}/w_cargando.png')
    for r in held: r.continue_()
    page.wait_for_selector('#vtip .vblk.pair .vs', timeout=20000); page.wait_for_timeout(150)
    card = page.evaluate(CARD)
    check(card['me']['n'] > 0 and card['pair']['n'] > 0 and not card['msgs'], 'cargando: al terminar aparecen los dos textos')
    ctx.close()

    # ============ 5) oscuro (captura) ============
    ctx = b.new_context(viewport={'width': 1440, 'height': 900}, color_scheme='dark'); page = ctx.new_page()
    page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    page.goto(BASE + '#isaias-53/lista')
    page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=60000)
    a = page.locator('#listBody a.ls-ref[data-t="Hechos 8:32"]').first
    read_on(page, a)
    page.screenshot(path=f'{OUT}/w_oscuro.png')
    ctx.close()
    b.close()

print('\nerrores de página:', sorted(set(errs)) or 'ninguno')
print('FALLOS:', fails or 'ninguno')
sys.exit(1 if fails else 0)
