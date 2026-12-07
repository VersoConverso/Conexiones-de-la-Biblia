"""Vista «Pasajes» (consultas, resultados contra los datos crudos, enlace, memoria, copiar) y navegación ‹ › en la ventana."""
import os, re, ast, sys, struct, array
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8765/index.html'
OUT = '../shots13'
os.makedirs(OUT, exist_ok=True)
fails, errs = [], []


def check(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    if not cond:
        fails.append(msg)


# ---------- verdad independiente ----------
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
NAMES = [f'{b[0]} {k}' for b in BOOKS for k in range(1, b[4] + 1)]
START = [0]
for v in chapV: START.append(START[-1] + v)
TOTAL = START[-1]
VC = [0] * TOTAL
for c in range(NCH):
    for i in range(START[c], START[c + 1]): VC[i] = c
NT_CH = sum(b[4] for b in BOOKS[:39])
LINES = open('../build/data/rv1909.txt', encoding='utf-8').read().split('\n')


def V(chap_name, verse): return START[NAMES.index(chap_name)] + verse - 1
def type_of(a, b):
    ta = 0 if a < NT_CH else 1; tb = 0 if b < NT_CH else 1
    return 0 if ta != tb else (1 if ta == 0 else 2)
def first_text(v):
    s = v
    while s > 0 and not LINES[s] and v - s < 14: s -= 1
    return LINES[s]


PAS_SAME = [0]
def pas_truth(blocks, minv=3):
    mask = set()
    for a, z in blocks: mask.update(range(a, z + 1))
    out = {}
    for i in range(N):
        if rv[i] < minv: continue
        a, b0 = rf[i], rt[i]; e = min(TOTAL - 1, b0 + rr[i])
        hits = [v for v in range(b0, e + 1) if v in mask]
        if a not in mask and not hits: continue
        if a in mask: out.setdefault(a, []).append((b0, rr[i], rv[i], a, 0))
        if hits: out.setdefault(hits[0], []).append((a, 0, rv[i], b0, rr[i]))
    n_same = 0
    for i in range(QN):           # dentro de un mismo capítulo, misma regla
        if qv[i] < minv: continue
        a, b0 = qf[i], qt[i]; e = min(TOTAL - 1, b0 + qr[i])
        hits = [v for v in range(b0, e + 1) if v in mask]
        if a in mask: out.setdefault(a, []).append((b0, qr[i], qv[i], a, 0)); n_same += 1
        if hits: out.setdefault(hits[0], []).append((a, 0, qv[i], b0, qr[i])); n_same += 1
    PAS_SAME[0] = n_same
    return out


GROUPS = """() => [...document.querySelectorAll('#listBody details.ls-grp')].map(d => ({
  g: +d.querySelector('.ls-vt').dataset.v, vn: d.querySelector('.ls-vn').textContent, text: d.querySelector('.ls-vt').textContent,
  none: !!d.querySelector('.ls-none'), count: +d.querySelector('.ls-vc').firstChild.textContent.replace(/,/g, ''),
  refs: [...d.querySelectorAll('a.ls-ref')].map(a => [+a.dataset.v, +a.dataset.x, +a.querySelector('small').textContent.replace(/,/g, ''), +a.dataset.pv, +a.dataset.px, a.dataset.gv === undefined ? null : +a.dataset.gv]) }))"""
CARD = """() => { const t = document.getElementById('vtip'), r = t.getBoundingClientRect();
  const blk = (b) => b ? {title: b.querySelector('.vt').textContent, note: (b.querySelector('.vnote') || {}).textContent || '',
                          first: (() => { const p = b.querySelector('.vs'); if (!p) return ''; const s = p.querySelector('sup'); return p.textContent.slice(s ? s.textContent.length : 0); })()} : null;
  return {shown: !t.hidden, pos: (t.querySelector('.vpos') || {}).textContent || '', prev: (t.querySelector('.vnb[data-d="-1"]') || {}).disabled,
          next: (t.querySelector('.vnb[data-d="1"]') || {}).disabled, me: blk(t.querySelector('.vblk.me')), pair: blk(t.querySelector('.vblk.pair')),
          rect: [Math.round(r.left), Math.round(r.top)], clicks: window.__clicks || 0}; }"""
SPY = "window.__clicks = 0; window.addEventListener('click', (e) => { const a = e.target.closest && e.target.closest('a'); if (a && a.target === '_blank') window.__clicks++; }, true);"


def new(b, **kw):
    ctx = b.new_context(**kw)
    ctx.add_init_script(SPY)
    ctx.route('**/www.biblegateway.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html>BG</html>'))
    page = ctx.new_page(); page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    return ctx, page


def wait_list(page):
    page.wait_for_selector('#listBody details.ls-grp', timeout=60000)
    page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=30000)


def ask(page, q):
    page.fill('#psIn', q); page.press('#psIn', 'Enter'); page.wait_for_timeout(300)


with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])

    # ============ 1) arranque sin enlace ============
    ctx, page = new(b, viewport={'width': 1440, 'height': 900}, permissions=['clipboard-read', 'clipboard-write'])
    page.goto(BASE); wait_list(page)
    order = page.evaluate("[...document.querySelectorAll('.toolbar .segbtns label[for^=vw]')].map(l => l.textContent)")
    check(order == ['Pasajes', 'Capítulo'], f'orden de «Vista»: {order}')
    check(page.is_checked('#vw-pas') and page.is_visible('#psForm') and page.is_visible('#listArea') and not page.is_visible('#plotArea'), 'abre en «Pasajes»')
    check(page.inner_text('#lsTitle') == 'Isaías 53:4-6' and page.input_value('#psIn') == 'Isaías 53:4-6', 'consulta de ejemplo: Isaías 53:4-6')
    check(page.evaluate('location.hash') == '', 'sin enlace, la dirección queda limpia')
    check([page.is_visible(s) for s in ('#jump', '#selBook', '#selCh')] == [False] * 3, 'en «Pasajes» se ocultan «Ir a un pasaje», Libro y Capítulo')
    page.click('label[for="vw-lista"]'); page.wait_for_timeout(400)
    check([page.is_visible(s) for s in ('#jump', '#selBook', '#selCh')] == [True] * 3 and not page.is_visible('#psForm'), 'en «Lista» vuelven a verse')
    check(page.inner_text('#lsTitle') == 'Isaías 53', 'la Lista muestra el capítulo del primer pasaje (Isaías 53)')
    page.click('label[for="vw-pas"]'); page.wait_for_timeout(400)

    # ============ 2) consultas ============
    CASES = [
        ('Juan1:1', 'Juan 1:1', ''), ('Juan 1:1-5', 'Juan 1:1-5', ''),
        ('Juan 1:1-5, Hechos 5:14 y Ap. 21:10', 'Juan 1:1-5 · Hechos 5:14 · Apocalipsis 21:10', ''),
        ('jn 3:16-18, 36', 'Juan 3:16-18 · Juan 3:36', ''), ('Mt 5:3-12; 6:9-13', 'Mateo 5:3-12 · Mateo 6:9-13', ''),
        ('1 Co 13', '1 Corintios 13', ''), ('1Jn 1:9 e Is 53:5', '1 Juan 1:9 · Isaías 53:5', ''), ('Judas 24-25', 'Judas 1:24-25', ''),
        ('Sal 23', 'Salmos 23', ''), ('Gn 1:1-2:3', 'Génesis 1:1-2:3', ''), ('Cantar de los Cantares 2:1', 'Cantares 2:1', ''),
        ('II Corintios 5:17', '2 Corintios 5:17', ''), ('S. Juan 3:16', 'Juan 3:16', ''), ('Rut 1:16-17 y 4:13', 'Rut 1:16-17 · Rut 4:13', ''),
        ('Abdías', 'Abdías', ''), ('Fil 4:13', 'Filipenses 4:13', ''), ('Flp 4:13', 'Filipenses 4:13', ''), ('Mc 10:45', 'Marcos 10:45', ''),
        ('Juan 1:50-60', 'Juan 1:50-51', 'Juan 1 tiene 51 versículos; se tomó hasta el 51.'),
        ('Génesis 1-12', 'Génesis 1:1-12:1', 'La consulta es muy larga: se analizan los primeros 300 versículos.'),
    ]
    bad = []
    for q, want, msg in CASES:
        ask(page, q)
        got, gm = page.inner_text('#lsTitle'), page.inner_text('#psMsg')
        if got != want or gm != msg: bad.append(f'{q!r} -> {got!r} / {gm!r}')
    check(not bad, f'{len(CASES)} consultas se interpretan bien' + (': ' + '; '.join(bad) if bad else ''))
    ask(page, 'Juan 3:16'); before = page.inner_text('#lsTitle')
    ERRS = [('Juan 1:60', '«Juan 1:60» no existe: Juan 1 tiene 51 versículos.'), ('xyz 3:16', 'No reconozco el libro en «xyz 3:16».'),
            ('Juan 22', '«Juan 22» no existe: Juan tiene 21 capítulos.'), ('Juan', 'Falta el capítulo en «Juan» (por ejemplo, «Juan 1»).'), ('3:16', 'Falta el libro en «3:16».')]
    bad = []
    for q, msg in ERRS:
        ask(page, q)
        if page.inner_text('#psMsg') != '⚠ ' + msg and page.inner_text('#psMsg') != msg: bad.append(f'{q!r} -> {page.inner_text("#psMsg")!r}')
        if page.inner_text('#lsTitle') != before or page.input_value('#psIn') != q: bad.append(f'{q!r}: cambió el resultado o se borró lo escrito')
    check(not bad, 'errores claros, sin borrar el resultado anterior ni lo escrito' + (': ' + '; '.join(bad) if bad else ''))

    # ============ 3) resultados contra los datos crudos ============
    ask(page, 'Juan 1:1-5, Hechos 5:14 y Ap 21:10'); wait_list(page)
    blocks = [(V('Juan 1', 1), V('Juan 1', 5)), (V('Hechos 5', 14), V('Hechos 5', 14)), (V('Apocalipsis 21', 10), V('Apocalipsis 21', 10))]
    truth = pas_truth(blocks)
    G = page.evaluate(GROUPS)
    want_g = [v for a, z in blocks for v in range(a, z + 1)]
    check([g['g'] for g in G] == want_g, f'un grupo por versículo consultado, en orden ({len(G)})')
    badg = []
    for g in G:
        got = sorted(tuple(r[:5]) for r in g['refs']); want = sorted(truth.get(g['g'], []))
        if got != want or g['count'] != len(want) or g['none'] != (not want): badg.append(g['g'])
        if g['text'] != first_text(g['g']) and not g['text'].endswith(first_text(g['g'])): badg.append(('texto', g['g']))
        for r in g['refs']:
            if r[4] > 0 and r[3] != g['g'] and r[5] != g['g']: badg.append(('gv', g['g'], r))
    check(not badg, 'cada versículo: exactamente sus conexiones (ambos lados y rangos) y su texto RV1909' + (f' -> {badg[:4]}' if badg else ''))
    total = sum(len(v) for v in truth.values())
    sub = page.inner_text('#lsSub')
    nnone = sum(1 for v in want_g if v not in truth)
    ns = PAS_SAME[0]
    check(sub.startswith(f'{total} referencias con 3 votos o más' + (f' ({ns} dentro del mismo capítulo)' if ns else '') + ' · 7 versículos')
          and (f'({nnone} sin conexiones)' in sub) == (nnone > 0), f'resumen ({ns} dentro del mismo capítulo): {sub}')
    heads = page.evaluate("[...document.querySelectorAll('#listBody .ps-h')].map(h => h.firstChild.textContent)")
    check(heads == ['Juan 1:1-5', 'Hechos 5:14', 'Apocalipsis 21:10'], f'encabezados de bloque: {heads}')
    check(page.evaluate('location.hash') == '#pasajes/juan-1:1-5,hechos-5:14,apocalipsis-21:10', 'enlace: ' + page.evaluate('location.hash'))
    check(page.inner_text('#pTitle') == 'Juan 1' if page.query_selector('#pTitle') else True, 'el panel sigue al primer pasaje')
    # votos mínimos y filtro de libro
    page.evaluate("(()=>{const e=document.getElementById('votes'); e.value='5'; e.dispatchEvent(new Event('input',{bubbles:true}));})()"); page.wait_for_timeout(500)
    t6 = pas_truth(blocks, 6)
    check(page.evaluate("document.querySelectorAll('#listBody a.ls-ref').length") == sum(len(v) for v in t6.values()), 'votos mínimos 6: cuadra con los datos')
    page.evaluate("(()=>{const e=document.getElementById('votes'); e.value='2'; e.dispatchEvent(new Event('input',{bubbles:true}));})()"); page.wait_for_timeout(500)
    # copiar
    page.click('#lsCopy'); page.wait_for_timeout(400)
    clip = page.evaluate('navigator.clipboard.readText()')
    check(clip.startswith('Juan 1:1-5; Hechos 5:14; Apocalipsis 21:10 · referencias cruzadas con 3 votos o más\n'), 'copiar: encabezado con la consulta')
    check(clip.count('\n  • ') == total and clip.count('(sin conexiones con estos filtros)') == nnone
          and all(f'{x} — ' in clip for x in ('Juan 1:1', 'Juan 1:5', 'Hechos 5:14', 'Apocalipsis 21:10')), f'copiar: {total} conexiones, los 7 versículos con su texto')
    page.screenshot(path=f'{OUT}/w_resultado.png')

    # ============ 4) conexión que abarca un rango: se compara con el versículo consultado ============
    ask(page, 'Isaías 53:5'); wait_list(page)
    a = page.locator('#listBody a.ls-ref[data-t="Lucas 18:31"]').first
    a.scroll_into_view_if_needed(); a.hover(); page.wait_for_selector('#vtip:not([hidden]) .vs'); page.wait_for_timeout(150)
    cd = page.evaluate(CARD)
    check(cd['pair']['title'] == 'Isaías 53:5' and cd['pair']['note'] == 'La conexión abarca Isaías 53:1-12.' and cd['pair']['first'] == first_text(V('Isaías 53', 5))
          and cd['me']['title'] == 'Lucas 18:31', f"rango: arriba Isaías 53:5 con aviso «{cd['pair']['note']}», abajo Lucas 18:31")
    page.screenshot(path=f'{OUT}/w_rango.png')
    page.mouse.move(3, 3); page.wait_for_timeout(300)

    # ============ 5) navegación ‹ › en «Pasajes» ============
    ask(page, 'Juan 1:1-5, Hechos 5:14 y Ap 21:10'); wait_list(page)
    chips = page.locator('#listBody a.ls-ref'); n = chips.count()
    labels = chips.evaluate_all('as => as.map(a => a.dataset.t)')
    gvs = chips.evaluate_all("as => as.map(a => +a.closest('details').querySelector('.ls-vt').dataset.v)")
    chips.nth(0).scroll_into_view_if_needed(); chips.nth(0).hover(); page.wait_for_selector('#vtip:not([hidden]) .vnav'); page.wait_for_timeout(150)
    c0 = page.evaluate(CARD)
    check(c0['pos'] == f'1 de {n}' and c0['prev'] is True and c0['next'] is False, f"ventana: «{c0['pos']}», ‹ desactivado")
    page.locator('#vtip').hover(); page.wait_for_timeout(100)
    page.click('#vtip .vnb[data-d="1"]'); page.wait_for_timeout(250)
    c1 = page.evaluate(CARD)
    check(c1['pos'] == f'2 de {n}' and c1['me']['title'] == labels[1] and c1['rect'] == c0['rect'], f"› pasa a {labels[1]} y la ventana no se mueve")
    # cruzar al siguiente versículo
    k = next(i for i in range(n) if gvs[i] != gvs[0])
    for _ in range(k - 1): page.click('#vtip .vnb[data-d="1"]'); page.wait_for_timeout(40)
    page.wait_for_timeout(200)
    ck = page.evaluate(CARD)
    exp_pair = 'Juan 1:' + str(gvs[k] - V('Juan 1', 1) + 1)
    check(ck['pos'] == f'{k + 1} de {n}' and ck['me']['title'] == labels[k] and ck['pair']['title'] == exp_pair and ck['pair']['first'] == first_text(gvs[k]),
          f'al cruzar al versículo siguiente, arriba cambia a {exp_pair}')
    page.keyboard.press('ArrowRight'); page.wait_for_timeout(200)
    check(page.evaluate(CARD)['pos'] == f'{k + 2} de {n}', 'flecha → del teclado avanza')
    page.keyboard.press('ArrowLeft'); page.keyboard.press('ArrowLeft'); page.wait_for_timeout(200)
    check(page.evaluate(CARD)['pos'] == f'{k} de {n}', 'flecha ← retrocede')
    hl = page.evaluate("[...document.querySelectorAll('#listBody a.ls-ref[aria-describedby]')].map(a => a.dataset.t)")
    check(hl == [labels[k - 1]], f'solo la cita actual queda resaltada {hl}')
    for _ in range(n): page.keyboard.press('ArrowRight')
    page.wait_for_timeout(250)
    cz = page.evaluate(CARD)
    check(cz['pos'] == f'{n} de {n}' and cz['next'] is True and cz['me']['title'] == labels[-1], 'al final, › se desactiva')
    page.keyboard.press('Escape'); page.wait_for_timeout(150)
    check(not page.evaluate(CARD)['shown'], 'Escape cierra')
    # ✕
    chips.nth(2).scroll_into_view_if_needed(); page.mouse.move(3, 3); page.wait_for_timeout(250); chips.nth(2).hover()
    page.wait_for_selector('#vtip:not([hidden]) .vx'); page.locator('#vtip').hover(); page.click('#vtip .vx'); page.wait_for_timeout(200)
    check(not page.evaluate(CARD)['shown'], '✕ cierra')
    # grupos contraídos no cuentan
    page.locator('#listBody details.ls-grp').nth(0).locator('summary').click(); page.wait_for_timeout(200)
    n0 = sum(1 for g in gvs if g == gvs[0])
    c = page.locator('#listBody a.ls-ref').nth(n0); c.scroll_into_view_if_needed(); page.mouse.move(3, 3); page.wait_for_timeout(250); c.hover()
    page.wait_for_selector('#vtip:not([hidden]) .vnav'); page.wait_for_timeout(120)
    check(page.evaluate(CARD)['pos'] == f'1 de {n - n0}', f'con el versículo 1 contraído, la cuenta salta sus citas ({n - n0})')
    page.locator('#listBody details.ls-grp').nth(0).locator('summary').click(); page.mouse.move(3, 3); page.wait_for_timeout(250)
    # teclado: el foco acompaña a la ventana
    page.locator('#psIn').focus(); page.keyboard.press('Tab'); page.keyboard.press('Tab')
    for _ in range(12):
        if page.evaluate("document.activeElement.classList.contains('ls-ref')"): break
        page.keyboard.press('Tab')
    first = page.evaluate("document.activeElement.dataset.t")
    page.wait_for_timeout(200)
    page.keyboard.press('ArrowRight'); page.wait_for_timeout(400)
    st = page.evaluate("({t: document.activeElement.dataset.t, shown: !document.getElementById('vtip').hidden, pos: document.querySelector('#vtip .vpos').textContent})")
    i0 = labels.index(first)
    check(st['t'] == labels[i0 + 1] and st['shown'] and st['pos'] == f'{i0 + 2} de {n}', f'teclado: → mueve el foco a {labels[i0 + 1]} y la ventana sigue abierta')
    ctx.close()

    # ============ 6) memoria y enlace ============
    ctx, page = new(b, viewport={'width': 1440, 'height': 900})
    page.goto(BASE); wait_list(page)
    ask(page, 'Rom 8:28, 38-39'); wait_list(page)
    check(page.inner_text('#lsTitle') == 'Romanos 8:28 · Romanos 8:38-39', 'consulta con continuación de versículos')
    page.goto('about:blank'); page.goto(BASE); wait_list(page)
    check(page.inner_text('#lsTitle') == 'Romanos 8:28 · Romanos 8:38-39' and page.input_value('#psIn') == 'Romanos 8:28; Romanos 8:38-39', 'al volver sin enlace, recuerda la última consulta')
    page.goto('about:blank'); page.goto(BASE + '#pasajes/juan-1:1-5,hechos-5:14,apocalipsis-21:10'); wait_list(page)
    check(page.inner_text('#lsTitle') == 'Juan 1:1-5 · Hechos 5:14 · Apocalipsis 21:10', 'el enlace #pasajes/… abre esa consulta')
    page.evaluate("location.hash = '#pasajes/1-corintios-13:4-7,judas'"); page.wait_for_timeout(600)
    check(page.inner_text('#lsTitle') == '1 Corintios 13:4-7 · Judas', 'cambiar el enlace cambia la consulta (libros con número y de un capítulo)')
    page.evaluate("location.hash = '#isaias-53/lista'"); page.wait_for_timeout(600)
    check(page.is_checked('#vw-lista') and page.inner_text('#lsTitle') == 'Isaías 53' and not page.is_visible('#psForm'), 'enlace de capítulo abre la Lista')
    # «Ir a un pasaje» con versículos lleva a «Pasajes»; con un capítulo, solo lo elige
    page.fill('#jump', 'Dn 7'); page.press('#jump', 'Enter'); page.wait_for_timeout(500)
    check(page.is_checked('#vw-lista') and page.inner_text('#lsTitle') == 'Daniel 7', '«Ir a un pasaje» con un capítulo: lo elige y sigue en Lista')
    page.fill('#jump', 'Hch 2:38, 41'); page.press('#jump', 'Enter'); page.wait_for_timeout(600)
    check(page.is_checked('#vw-pas') and page.inner_text('#lsTitle') == 'Hechos 2:38 · Hechos 2:41', '«Ir a un pasaje» con versículos: pasa a «Pasajes»')
    # Restablecer
    page.evaluate("(()=>{const e=document.getElementById('votes'); e.value='6'; e.dispatchEvent(new Event('input',{bubbles:true}));})()"); page.wait_for_timeout(400)
    page.click('#reset'); page.wait_for_timeout(500)
    check(page.input_value('#votes') == '2' and page.is_checked('#vw-pas') and page.inner_text('#lsTitle') == 'Hechos 2:38 · Hechos 2:41', 'Restablecer: filtros por omisión y conserva la consulta')
    # navegación en Lista y en el panel
    page.click('label[for="vw-lista"]'); page.wait_for_timeout(500)
    page.evaluate("location.hash = '#isaias-53/lista'"); page.wait_for_timeout(600); wait_list(page)
    ch = page.locator('#listBody a.ls-ref'); nl = ch.count()
    ch.nth(0).scroll_into_view_if_needed(); ch.nth(0).hover(); page.wait_for_selector('#vtip:not([hidden]) .vnav'); page.wait_for_timeout(120)
    page.locator('#vtip').hover(); page.click('#vtip .vnb[data-d="1"]'); page.wait_for_timeout(200)
    cl = page.evaluate(CARD)
    check(cl['pos'] == f'2 de {nl}' and cl['me']['title'] == ch.nth(1).get_attribute('data-t'), f'Lista: › funciona ({cl["pos"]})')
    page.mouse.move(3, 3); page.wait_for_timeout(300)
    own = page.locator('#pTop li a.cite[data-mine="1"]')
    own.nth(0).scroll_into_view_if_needed(); own.nth(0).hover(); page.wait_for_selector('#vtip:not([hidden]) .vnav'); page.wait_for_timeout(120)
    page.locator('#vtip').hover(); page.click('#vtip .vnb[data-d="1"]'); page.wait_for_timeout(200)
    cp = page.evaluate(CARD)
    check(cp['pos'] == '2 de 10' and cp['me']['title'] == own.nth(1).get_attribute('data-t'), f'panel: › pasa a la siguiente fila ({cp["pos"]}, {cp["me"]["title"]})')
    ctx.close()

    # ============ 7) celular ============
    ctx, page = new(b, viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
    popups = []
    ctx.on('page', lambda pp: popups.append(pp))
    page.goto(BASE + '#pasajes/juan-1:1-5,hechos-5:14,apocalipsis-21:10'); wait_list(page)
    page.screenshot(path=f'{OUT}/m_inicio.png')
    chips = page.locator('#listBody a.ls-ref'); n = chips.count()
    chips.nth(1).scroll_into_view_if_needed(); page.wait_for_timeout(400)
    chips.nth(1).tap(); page.wait_for_selector('#vtip:not([hidden]) .vnav'); page.wait_for_timeout(200)
    m0 = page.evaluate(CARD)
    page.screenshot(path=f'{OUT}/m_ventana.png')
    page.locator('#vtip .vnb[data-d="1"]').tap(); page.wait_for_timeout(300)
    m1 = page.evaluate(CARD)
    check(m0['pos'] == f'2 de {n}' and m1['pos'] == f'3 de {n}' and m1['rect'] == m0['rect'], f"celular: › avanza ({m1['pos']}) sin mover la ventana")
    for _ in range(3): page.locator('#vtip .vnb[data-d="1"]').tap(); page.wait_for_timeout(120)
    check(page.evaluate(CARD)['pos'] == f'6 de {n}' and len(popups) == 0 and page.evaluate(CARD)['clicks'] == 0, 'celular: varios toques en ›, sin abrir enlaces')
    page.screenshot(path=f'{OUT}/m_ventana2.png')
    page.locator('#vtip .vx').tap(); page.wait_for_timeout(250)
    check(not page.evaluate(CARD)['shown'], 'celular: ✕ cierra')
    check(not page.evaluate('document.documentElement.scrollWidth > document.documentElement.clientWidth'), 'celular: sin desbordamiento horizontal')
    page.locator('#psForm').scroll_into_view_if_needed(); page.wait_for_timeout(200)
    page.screenshot(path=f'{OUT}/m_form.png')
    ctx.close()
    b.close()

print('\nerrores de página:', sorted(set(errs)) or 'ninguno')
print('FALLOS:', fails or 'ninguno')
sys.exit(1 if fails else 0)
