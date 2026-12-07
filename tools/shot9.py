import os, re, ast, sys, struct, array, random, time
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8765/index.html'
OUT = '../shots9'
os.makedirs(OUT, exist_ok=True)
fails, errs = [], []


def check(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    if not cond:
        fails.append(msg)


# ------------------------------------------------------------------ verdad independiente (refs.bin + rv1909.txt)
data = open('../build/data/refs.bin', 'rb').read()
N = struct.unpack_from('<I', data, 8)[0]; NCH = 1189
chapV = list(data[12:12 + NCH]); off = 12 + NCH; off += (4 - off % 4) % 4


def rd(code, size):
    global off
    a = array.array(code); a.frombytes(data[off:off + N * size]); off += N * size; return a


rf, rt, rv, rr = rd('H', 2), rd('H', 2), rd('H', 2), rd('B', 1)

# referencias dentro de un mismo capítulo (archivo aparte)
_cap = open('../build/data/refs-cap.bin', 'rb').read()
QN = struct.unpack_from('<I', _cap, 8)[0]
def _rdq(code, size, o):
    a = array.array(code); a.frombytes(_cap[o:o + QN * size]); return a
qf, qt, qv, qr = _rdq('H', 2, 12), _rdq('H', 2, 12 + 2 * QN), _rdq('H', 2, 12 + 4 * QN), _rdq('B', 1, 12 + 6 * QN)
js = open('./page.js', encoding='utf-8').read()
BOOKS = ast.literal_eval(re.search(r"const BOOKS = (\[.*?\n\]);", js, re.S).group(1))
NAMES, BOOK_OF = [], []
for bi, b in enumerate(BOOKS):
    for k in range(1, b[4] + 1):
        NAMES.append(f'{b[0]} {k}'); BOOK_OF.append(bi)
START = [0]
for v in chapV: START.append(START[-1] + v)
VC = [0] * START[-1]
for c in range(NCH):
    for i in range(START[c], START[c + 1]): VC[i] = c
NT_CH = sum(b[4] for b in BOOKS[:39])
LINES = open('../build/data/rv1909.txt', encoding='utf-8').read().split('\n')
STEPS = [1, 2, 3, 4, 5, 6, 8, 10, 15, 20, 30, 50, 100]


def type_of(a, b):
    ta = 0 if a < NT_CH else 1; tb = 0 if b < NT_CH else 1
    return 0 if ta != tb else (1 if ta == 0 else 2)


def truth(c, minv=3, types=(True, True, True), same=True):
    out = []
    if same:                      # dentro del capítulo: bajo sus dos versículos
        for i in range(QN):
            if qv[i] < minv or VC[qf[i]] != c or not types[type_of(c, c)]: continue
            out.append(dict(mv=qf[i], mx=0, ov=qt[i], ox=qr[i], votes=qv[i], same=True))
            out.append(dict(mv=qt[i], mx=qr[i], ov=qf[i], ox=0, votes=qv[i], same=True))
    for i in range(N):
        if rv[i] < minv: continue
        a, b = VC[rf[i]], VC[rt[i]]
        if a != c and b != c: continue
        if not types[type_of(a, b)]: continue
        mine = a == c
        out.append(dict(mv=rf[i] if mine else rt[i], mx=0 if mine else rr[i], ov=rt[i] if mine else rf[i], ox=rr[i] if mine else 0, votes=rv[i]))
    return out


def expected_first(v):
    s = v
    while s > 0 and not LINES[s] and v - s < 14: s -= 1
    return LINES[s]


CH = NAMES.index
GROUPS_JS = """() => [...document.querySelectorAll('#listBody details.ls-grp')].map(d => ({
  vn: d.querySelector('.ls-vn').textContent, v: d.querySelector('.ls-vt').dataset.v, open: d.open,
  count: d.querySelector('.ls-vc').firstChild.textContent, text: d.querySelector('.ls-vt').textContent,
  refs: [...d.querySelectorAll('.ls-refs li')].map(li => { const a = li.querySelector('a'); return {
    v: a.dataset.v, x: a.dataset.x, t: a.dataset.t, label: a.firstChild.textContent, votes: a.querySelector('small').textContent,
    own: (li.querySelector('.ls-own') || {}).textContent || '' }; })
}))"""


def ready(page, h=''):
    page.goto('about:blank')
    page.goto(BASE + h)
    page.wait_for_function("document.getElementById('plotTitle').textContent === 'Qué conexiones mostrar' && !!document.querySelector('#listBody .ls-grp, #listBody .ls-empty, #listBody p')", timeout=60000)
    page.wait_for_selector('#pTop li a.cite', timeout=15000)


def open_lista(page):
    page.click('label[for="vw-lista"]')
    page.wait_for_selector('#listBody details.ls-grp', timeout=10000)


def new_page(b, **kw):
    ctx = b.new_context(**kw)
    p = ctx.new_page()
    p.on('pageerror', lambda e: errs.append(str(e)[:300]))
    return ctx, p


def hover_read(page, loc):
    loc.hover()
    page.wait_for_selector('#vtip:not([hidden]) .vs', timeout=8000)
    page.wait_for_timeout(120)
    return page.evaluate("""() => { const t = document.getElementById('vtip'), r = t.getBoundingClientRect();
      const m = t.querySelector('.vblk.me') || t, p0 = m.querySelector('.vs'), sp = p0 ? p0.querySelector('sup') : null;
      return {title: m.querySelector('.vt').textContent, first: p0 ? p0.textContent.slice(sp ? sp.textContent.length : 0) : '', n: m.querySelectorAll('.vs').length,
              sup: (m.querySelector('.vs sup')||{}).textContent || '', rect: [r.left, r.top, r.right, r.bottom]}; }""")


with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])

    # ============ 1) Isaias 53, escritorio ============
    ctx, page = new_page(b, viewport={'width': 1440, 'height': 900}, permissions=['clipboard-read', 'clipboard-write'])
    ready(page, '#isaias-53')
    page.wait_for_timeout(2200)
    check(page.is_visible('#listArea') and page.is_checked('#vw-lista'), 'inicio: #isaias-53 abre «Capítulo»')
    open_lista(page)
    check(page.is_visible('#listArea') and not page.is_visible('#plotArea') and not page.is_visible('#tableArea'), 'pestaña Lista: solo se ve la lista')
    check(page.evaluate('location.hash') in ('#isaias-53', '#isaias-53/lista'), 'hash del capítulo -> ' + page.evaluate('location.hash'))
    check(page.inner_text('#lsTitle') == 'Isaías 53', 'titulo de la lista')
    sub = page.inner_text('#lsSub'); print('   sub:', sub)
    panel_refs = int(re.search(r'([\d,]+) referencias', page.inner_text('#pStats .sum')).group(1).replace(',', ''))
    tr = truth(CH('Isaías 53'), 3)
    T53 = len(tr); n_same = sum(1 for it in tr if it.get('same'))
    check(len(truth(CH('Isaías 53'), 3, same=False)) == panel_refs == 253 and n_same > 0 and T53 == 253 + n_same,
          f'panel: 253 entre capítulos; la lista suma {n_same} dentro del mismo capítulo (total {T53})')
    check(sub.startswith(f'{T53} referencias con 3 votos o más ({n_same} dentro del mismo capítulo)'), 'subtitulo con el total: ' + sub)

    G = page.evaluate(GROUPS_JS)
    exp_groups = {}
    for it in tr: exp_groups.setdefault(it['mv'], []).append(it)
    check(sorted(int(g['v']) for g in G) == sorted(exp_groups), f'versiculos con conexiones coinciden ({len(G)} grupos)')
    bad = 0
    for g in G:
        e = exp_groups[int(g['v'])]
        got = sorted((int(r['v']), int(r['x']), int(r['votes'])) for r in g['refs'])
        want = sorted((it['ov'], it['ox'], it['votes']) for it in e)
        if got != want or int(g['count']) != len(e) or g['vn'] != str(int(g['v']) - START[CH('Isaías 53')] + 1):
            bad += 1; print('   grupo distinto:', g['vn'], len(got), len(want))
    check(bad == 0, 'cada grupo tiene exactamente las referencias de los datos crudos')
    check(sum(len(g['refs']) for g in G) == T53, f'suma de chips = {T53}')
    # orden por votos
    ok = all(all((int(a['votes']), -int(a['v'])) >= (int(c2['votes']), -int(c2['v'])) for a, c2 in zip(g['refs'], g['refs'][1:])) for g in G)
    check(ok, 'orden por votos (desc., empate por orden bíblico)')
    # texto del versiculo propio
    badt = [g['vn'] for g in G if g['text'] != expected_first(int(g['v'])) and not g['text'].endswith(expected_first(int(g['v'])))]
    check(not badt, 'texto RV1909 del versículo propio en cada grupo ' + str(badt[:5]))
    # rangos propios
    n_own = sum(1 for it in tr if it['mx'] > 0)
    got_own = sum(1 for g in G for r in g['refs'] if r['own'])
    check(n_own == got_own, f'etiquetas de rango propio: {got_own} (esperadas {n_own})')
    if n_own:
        ex = next(r['own'] for g in G for r in g['refs'] if r['own']); print('   ejemplo de rango propio:', ex)
    check(page.is_visible('#lsNote') and '«1–12 ↔»' in page.inner_text('#lsNote'), 'nota explicativa del rango visible: ' + page.inner_text('#lsNote')[:60])
    own0 = page.evaluate("""() => { const o = document.querySelector('#listBody .ls-own'); return {vis: o.firstChild.textContent, aria: o.firstChild.getAttribute('aria-hidden'), sr: o.querySelector('.sr').textContent, title: o.title}; }""")
    print('   ls-own:', own0)
    check(own0['aria'] == 'true' and own0['sr'].startswith('Versículos ') and 'de este capítulo' in own0['sr'] and 'Isaías 53' in own0['title'], 'etiqueta de rango: visible oculta a lectores de pantalla + texto alternativo + title')
    page.screenshot(path=f'{OUT}/w_light.png')

    # orden biblico
    page.click('label[for="lsort-orden"]'); page.wait_for_timeout(250)
    G2 = page.evaluate(GROUPS_JS)
    ok = all(all((int(a['v']), -int(a['votes'])) <= (int(c2['v']), -int(c2['votes'])) for a, c2 in zip(g['refs'], g['refs'][1:])) for g in G2)
    check(ok and sum(len(g['refs']) for g in G2) == T53, 'orden bíblico (y no se pierde ninguna)')
    page.click('label[for="lsort-votos"]'); page.wait_for_timeout(250)

    # filtro por libro
    opts = page.evaluate("[...document.querySelectorAll('#lsBook option')].map(o => [o.value, o.textContent])")
    print('   libros en el filtro:', len(opts) - 1, '| primeros:', opts[:4])
    check(opts[0][1].startswith(f'Todos los libros ({T53})'), f'opcion «Todos los libros ({T53})»')
    mat = next(o for o in opts if o[1].startswith('Mateo'))
    page.select_option('#lsBook', mat[0]); page.wait_for_timeout(250)
    G3 = page.evaluate(GROUPS_JS)
    n_mat = sum(1 for it in tr if BOOK_OF[VC[it['ov']]] == int(mat[0]))
    check(sum(len(g['refs']) for g in G3) == n_mat and all(r['t'].startswith('Mateo') for g in G3 for r in g['refs']), f'filtro Mateo: {n_mat} chips, todos de Mateo')
    check(f'{n_mat} referencia' in page.inner_text('#lsSub') and 'en Mateo' in page.inner_text('#lsSub'), 'subtitulo con el filtro: ' + page.inner_text('#lsSub'))
    # nota de rango: visible solo si hay rangos entre lo que se ve
    by_book = {}
    for it in tr: by_book.setdefault(BOOK_OF[VC[it['ov']]], []).append(it)
    b_with = next(k for k, v in by_book.items() if any(i['mx'] > 0 for i in v))
    b_without = next((k for k, v in by_book.items() if not any(i['mx'] > 0 for i in v)), None)
    page.select_option('#lsBook', str(b_with)); page.wait_for_timeout(200)
    check(page.is_visible('#lsNote'), f'nota visible con libro que tiene rangos ({BOOKS[b_with][0]})')
    if b_without is not None:
        page.select_option('#lsBook', str(b_without)); page.wait_for_timeout(200)
        check(not page.is_visible('#lsNote') and page.evaluate("document.querySelectorAll('#listBody .ls-own').length") == 0, f'nota oculta con libro sin rangos ({BOOKS[b_without][0]})')
    else:
        print('   (todos los libros tienen algún rango; no se prueba la nota oculta)')
    page.select_option('#lsBook', '-1'); page.wait_for_timeout(250)

    # tooltips en la lista
    random.seed(7)
    chips = page.locator('#listBody a.ls-ref'); nchips = chips.count()
    idxs = [0, nchips - 1] + random.sample(range(nchips), 6)
    badtip = 0
    for i in idxs:
        a = chips.nth(i); a.scroll_into_view_if_needed(); page.mouse.move(5, 5); page.wait_for_timeout(260)
        lab = a.evaluate('e => e.dataset.t'); v = int(a.get_attribute('data-v'))
        r = hover_read(page, a)
        cr = a.evaluate('e => { const q = e.getBoundingClientRect(); return [q.left, q.top, q.right, q.bottom]; }')
        inside = r['rect'][0] >= 0 and r['rect'][2] <= 1440 and r['rect'][1] >= 0 and r['rect'][3] <= 900
        overl = not (r['rect'][2] <= cr[0] or cr[2] <= r['rect'][0] or r['rect'][3] <= cr[1] or cr[3] <= r['rect'][1])
        if r['title'] != lab or r['first'] != expected_first(v) or not inside or overl:
            badtip += 1; print('   tooltip mal:', lab, r['title'], inside, overl)
    check(badtip == 0, f'tooltips de {len(idxs)} chips: título, texto RV1909, dentro de pantalla y sin tapar el chip')
    page.screenshot(path=f'{OUT}/w_light_tip.png')
    page.mouse.move(5, 5); page.wait_for_timeout(300)

    # expandir / contraer
    page.click('#lsClose'); page.wait_for_timeout(200)
    check(page.evaluate("[...document.querySelectorAll('#listBody details')].every(d => !d.open)"), 'contraer todo')
    page.click('#lsOpen'); page.wait_for_timeout(200)
    check(page.evaluate("[...document.querySelectorAll('#listBody details')].every(d => d.open)"), 'expandir todo')

    # copiar
    check(not page.evaluate("document.getElementById('lsCopy').disabled"), 'botón copiar activo con el texto cargado')
    page.click('#lsCopy'); page.wait_for_timeout(400)
    clip = page.evaluate('navigator.clipboard.readText()')
    check(clip.startswith('Isaías 53 · referencias cruzadas con 3 votos o más\n'), 'portapapeles: encabezado')
    check(clip.count('\n  • ') == T53, f"portapapeles: {T53} referencias ({clip.count(chr(10) + '  • ')})")
    check('Isaías 53:5 — ' + expected_first(START[CH('Isaías 53')] + 4) in clip, 'portapapeles: texto del versículo 5')
    check(clip.count('; abarca Isaías 53:') == n_own and '  • (' not in clip, f"portapapeles: {clip.count('; abarca Isaías 53:')} rangos explicados «; abarca Isaías 53:…» (esperados {n_own})")
    print('   ejemplo:', next(l for l in clip.split('\n') if '; abarca' in l)[:150])
    check(clip.rstrip().endswith('Texto: Reina-Valera 1909 (dominio público). Conexiones: OpenBible.info (CC BY). Clasificación (cita, paralelo, eco verbal o temática): cálculo automático sobre la RV1909; ver «Fuentes y método».'), 'portapapeles: créditos al final')
    check('Copiado' in page.inner_text('#lsCopy'), 'el botón confirma «Copiado ✓»')
    print('   tamaño copiado:', len(clip), 'caracteres')
    print('   muestra:', clip[:420].replace('\n', ' ⏎ '))
    # copia respeta el filtro de libro
    page.select_option('#lsBook', mat[0]); page.wait_for_timeout(250)
    page.click('#lsCopy'); page.wait_for_timeout(400)
    clip2 = page.evaluate('navigator.clipboard.readText()')
    check('· solo Mateo' in clip2.split('\n')[0] and clip2.count('\n  • ') == n_mat and all(re.sub(r'^\s*• (\([^)]*\) )?', '', l).startswith('Mateo') for l in clip2.split('\n') if l.startswith('  • ')), f'copiar con filtro Mateo: {n_mat} líneas, todas de Mateo')
    page.select_option('#lsBook', '-1'); page.wait_for_timeout(250)

    # navegar de capitulo dentro de la lista
    page.click('#next'); page.wait_for_timeout(400)
    check(page.inner_text('#lsTitle') == 'Isaías 54' and page.evaluate('location.hash') in ('#isaias-54', '#isaias-54/lista'), 'siguiente capítulo dentro de la lista (título y hash)')
    tr54 = truth(CH('Isaías 54'), 3)
    check(page.evaluate("document.querySelectorAll('#listBody a.ls-ref').length") == len(tr54), f'Isaías 54: {len(tr54)} chips')
    page.click('#prev'); page.wait_for_timeout(300)

    # filtro de tipos (leyenda)
    page.click('#legend button.chip >> nth=0'); page.wait_for_timeout(300)   # oculta AT<->NT
    tr_t = truth(CH('Isaías 53'), 3, (False, True, True))
    check(page.evaluate("document.querySelectorAll('#listBody a.ls-ref').length") == len(tr_t), f'sin AT↔NT: {len(tr_t)} chips')
    page.click('#legend button.chip >> nth=0'); page.wait_for_timeout(300)

    # votos minimos
    page.evaluate("(()=>{const e=document.getElementById('votes'); e.value='5'; e.dispatchEvent(new Event('input',{bubbles:true}));})()"); page.wait_for_timeout(400)
    tr_v = truth(CH('Isaías 53'), STEPS[5])
    check(page.evaluate("document.querySelectorAll('#listBody a.ls-ref').length") == len(tr_v), f'votos mínimos {STEPS[5]}: {len(tr_v)} chips')
    page.evaluate("(()=>{const e=document.getElementById('votes'); e.value='2'; e.dispatchEvent(new Event('input',{bubbles:true}));})()"); page.wait_for_timeout(400)

    # tooltip del panel sigue funcionando
    r = hover_read(page, page.locator('#pTop li a.cite').nth(0))
    check(r['title'] == page.locator('#pTop li a.cite').nth(0).get_attribute('data-t') and r['first'] != '', 'tooltip del panel (Pasajes más respaldados) sigue funcionando')
    ctx.close()

    # ============ 2) enlace directo y casos extremos ============
    ctx, page = new_page(b, viewport={'width': 1440, 'height': 900})
    ready(page, '#juan-3/lista')
    page.wait_for_selector('#listBody details.ls-grp', timeout=10000)
    check(page.is_checked('#vw-lista') and page.inner_text('#lsTitle') == 'Juan 3' and page.is_visible('#listArea'), 'enlace directo #juan-3/lista abre la Lista')
    # atras/adelante con el hash
    page.evaluate("location.hash = '#juan-4'"); page.wait_for_timeout(500)
    check(page.is_visible('#listArea') and page.inner_text('#lsTitle') == 'Juan 4', 'cambiar el hash a #juan-4 abre «Capítulo» en Juan 4')
    page.evaluate("location.hash = '#juan-4/lista'"); page.wait_for_timeout(500)
    check(page.is_visible('#listArea') and page.inner_text('#lsTitle') == 'Juan 4', 'cambiar el hash a #juan-4/lista abre la Lista')
    ctx.close()

    ctx, page = new_page(b, viewport={'width': 1440, 'height': 900})
    ready(page, '#salmos-119')
    page.wait_for_timeout(1500)
    t = page.evaluate("(()=>{const t0=performance.now(); document.getElementById('vw-lista').click(); return performance.now()-t0;})()")
    n119 = len(truth(CH('Salmos 119'), 3))
    got = page.evaluate("document.querySelectorAll('#listBody a.ls-ref').length")
    check(got == n119, f'Salmos 119 (≥3 votos): {got} chips (esperados {n119}), dibujo en {t:.0f} ms')
    check(t < 800, f'Salmos 119 se dibuja rápido ({t:.0f} ms)')
    page.evaluate("(()=>{const e=document.getElementById('votes'); e.value='0'; e.dispatchEvent(new Event('input',{bubbles:true}));})()"); page.wait_for_timeout(1200)
    n119all = len(truth(CH('Salmos 119'), 1))
    got = page.evaluate("document.querySelectorAll('#listBody a.ls-ref').length")
    check(got == n119all, f'Salmos 119 (todo, ≥1 voto): {got} chips (esperados {n119all})')
    page.screenshot(path=f'{OUT}/w_salmo119.png')
    # copiar con muchisimos chips no revienta
    page.evaluate("(()=>{const e=document.getElementById('votes'); e.value='2'; e.dispatchEvent(new Event('input',{bubbles:true}));})()"); page.wait_for_timeout(500)
    ctx.close()

    ctx, page = new_page(b, viewport={'width': 1440, 'height': 900})
    ready(page, '#isaias-9/lista')
    page.wait_for_selector('#listBody details.ls-grp', timeout=10000)
    G = page.evaluate(GROUPS_JS)
    v6 = next(g for g in G if g['vn'] == '6')
    exp = len([it for it in truth(CH('Isaías 9'), 3) if it['mv'] == START[CH('Isaías 9')] + 5])
    check(int(v6['count']) == exp == len(v6['refs']), f"Isaías 9:6 tiene {v6['count']} conexiones (esperadas {exp})")
    ctx.close()

    # ============ 3) teclado ============
    ctx, page = new_page(b, viewport={'width': 1440, 'height': 900})
    ready(page, '#isaias-53/lista')
    page.wait_for_selector('#listBody details.ls-grp', timeout=10000); page.wait_for_timeout(2000)
    page.locator('#listBody details.ls-grp >> nth=0').locator('summary').focus()
    page.keyboard.press('Enter'); page.wait_for_timeout(150)
    check(not page.evaluate("document.querySelector('#listBody details.ls-grp').open"), 'Enter en el resumen contrae el grupo')
    page.keyboard.press('Enter'); page.wait_for_timeout(150)
    check(page.evaluate("document.querySelector('#listBody details.ls-grp').open"), 'Enter en el resumen lo expande otra vez')
    page.keyboard.press('Tab'); page.wait_for_timeout(300)
    check(page.evaluate("document.activeElement.classList.contains('ls-ref')"), 'Tab llega al primer chip')
    check(not page.evaluate("document.getElementById('vtip').hidden"), 'el foco con teclado muestra la ventana con el texto')
    check(page.evaluate("document.activeElement.getAttribute('aria-describedby')") == 'vtip', 'aria-describedby en el chip enfocado')
    page.keyboard.press('Escape'); page.wait_for_timeout(100)
    check(page.evaluate("document.getElementById('vtip').hidden"), 'Escape cierra la ventana')
    ctx.close()

    # ============ 4) copiar sin portapapeles (respaldo) ============
    ctx, page = new_page(b, viewport={'width': 1440, 'height': 900})
    page.add_init_script("Object.defineProperty(navigator, 'clipboard', {value: undefined}); document.execCommand = () => false;")
    ready(page, '#isaias-53/lista')
    page.wait_for_selector('#listBody details.ls-grp', timeout=10000); page.wait_for_timeout(2200)
    page.click('#lsCopy'); page.wait_for_timeout(500)
    check(page.is_visible('#lsFallback') and len(page.evaluate("document.getElementById('lsFallback').value")) > 1000, 'sin portapapeles: aparece el cuadro con el texto')
    check(page.evaluate("(()=>{const t=document.getElementById('lsFallback'); return t.selectionEnd - t.selectionStart === t.value.length;})()"), 'el texto queda seleccionado')
    check(page.evaluate("document.getElementById('lsFallback').scrollTop") == 0, 'el cuadro de respaldo abre mostrando el inicio')
    check('Ctrl+C' in page.inner_text('#lsMsg'), 'mensaje de ayuda: ' + page.inner_text('#lsMsg')[:70])
    page.screenshot(path=f'{OUT}/w_fallback.png')
    ctx.close()

    # ============ 5) error de carga del texto y reintento ============
    ctx, page = new_page(b, viewport={'width': 1440, 'height': 900})
    page.route('**/data/rv1909.txt', lambda r: r.fulfill(status=500, body='boom'))
    ready(page, '#isaias-53/lista')
    page.wait_for_selector('#listBody details.ls-grp', timeout=10000)
    page.wait_for_function("document.getElementById('lsMsg').textContent.includes('No se pudo cargar')", timeout=10000)
    check(page.evaluate("document.getElementById('lsCopy').disabled"), 'error: copiar desactivado')
    check(all(t == '' for t in page.evaluate("[...document.querySelectorAll('#listBody .ls-vt')].map(e => e.textContent)")), 'error: encabezados sin texto, pero la lista funciona')
    check(page.evaluate("document.querySelectorAll('#listBody a.ls-ref').length") == T53, f'error: los {T53} enlaces siguen ahí')
    page.unroute('**/data/rv1909.txt')
    page.click('#next'); page.wait_for_timeout(300); page.click('#prev')
    page.wait_for_function("document.querySelector('#listBody .ls-vt').textContent.length > 10", timeout=15000)
    check(not page.evaluate("document.getElementById('lsCopy').disabled") and page.inner_text('#lsMsg') == '', 'reintento: carga el texto y activa copiar')
    ctx.close()

    # ============ 6) oscuro ============
    ctx, page = new_page(b, viewport={'width': 1440, 'height': 900}, color_scheme='dark')
    ready(page, '#isaias-53/lista')
    page.wait_for_selector('#listBody details.ls-grp', timeout=10000); page.wait_for_timeout(2200)
    page.locator('#listBody a.ls-ref >> nth=3').scroll_into_view_if_needed()
    hover_read(page, page.locator('#listBody a.ls-ref >> nth=3'))
    page.screenshot(path=f'{OUT}/w_dark.png')
    # color por fuerza
    ctx.close()

    # ============ 7) estrecho (una columna) y movil ============
    ctx, page = new_page(b, viewport={'width': 900, 'height': 800})
    ready(page, '#isaias-53/lista')
    page.wait_for_selector('#listBody details.ls-grp', timeout=10000); page.wait_for_timeout(2200)
    a = page.locator('#listBody a.ls-ref >> nth=10'); a.scroll_into_view_if_needed(); page.wait_for_timeout(300)
    r = hover_read(page, a)
    check(r['rect'][0] >= 0 and r['rect'][2] <= 900 and r['rect'][1] >= 0 and r['rect'][3] <= 800, 'estrecho: ventana dentro de la pantalla')
    check(not page.evaluate('document.documentElement.scrollWidth > document.documentElement.clientWidth'), 'estrecho: sin desbordamiento horizontal')
    page.screenshot(path=f'{OUT}/n_900.png')
    ctx.close()

    ctx, page = new_page(b, viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
    ready(page, '#isaias-53/lista')
    page.wait_for_selector('#listBody details.ls-grp', timeout=10000); page.wait_for_timeout(2500)
    check('Toca' in page.inner_text('#lsHint'), 'móvil: pista táctil -> ' + page.inner_text('#lsHint'))
    page.locator('#listArea').scroll_into_view_if_needed(); page.wait_for_timeout(300)
    page.screenshot(path=f'{OUT}/m_top.png')
    a = page.locator('#listBody a.ls-ref >> nth=4'); a.scroll_into_view_if_needed(); page.wait_for_timeout(500)
    a.tap(); page.wait_for_selector('#vtip:not([hidden]) .vs', timeout=8000)
    rr_ = page.evaluate("(()=>{const r=document.getElementById('vtip').getBoundingClientRect(); return [r.left,r.top,r.right,r.bottom];})()")
    check(rr_[0] >= 0 and rr_[2] <= 390, f'móvil: ventana dentro del ancho {[round(x) for x in rr_]}')
    page.screenshot(path=f'{OUT}/m_tip.png')
    n_pages = len(ctx.pages)
    a.tap(); page.wait_for_timeout(300)
    check(page.evaluate("document.getElementById('vtip').hidden") and len(ctx.pages) == n_pages, 'móvil: segundo toque cierra, sin abrir pestañas')
    check(not page.evaluate('document.documentElement.scrollWidth > document.documentElement.clientWidth'), 'móvil: sin desbordamiento horizontal')
    page.locator('#lsTitle').scroll_into_view_if_needed(); page.wait_for_timeout(200)
    page.screenshot(path=f'{OUT}/m_head.png')
    ctx.close()
    b.close()

print('\nerrores de página:', sorted(set(errs)) or 'ninguno')
print('FALLOS:', fails or 'ninguno')
sys.exit(1 if fails else 0)
