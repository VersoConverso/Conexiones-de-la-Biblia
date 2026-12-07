"""v10: sin Mapa/Ranking; clases cita · paralelo · eco verbal · temática (contra los datos crudos), filtro, ventana con palabras resaltadas, copiar, «Fuentes y método»."""
import os, re, ast, struct, array, datetime
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8765/index.html'
OUT = '../shots15'
os.makedirs(OUT, exist_ok=True)
fails, errs, cons = [], [], []


def check(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    if not cond:
        fails.append(msg)


# ---------- verdad independiente (datos crudos) ----------
data = open('../build/data/refs.bin', 'rb').read()
N = struct.unpack_from('<I', data, 8)[0]; NCH = 1189
chapV = list(data[12:12 + NCH]); off = 12 + NCH; off += (4 - off % 4) % 4


def rd(code, size):
    global off
    a = array.array(code); a.frombytes(data[off:off + N * size]); off += N * size; return a


rf, rt, rv, rr = rd('H', 2), rd('H', 2), rd('H', 2), rd('B', 1)
_cap = open('../build/data/refs-cap.bin', 'rb').read()
QN = struct.unpack_from('<I', _cap, 8)[0]
def _rdq(code, size, o):
    a = array.array(code); a.frombytes(_cap[o:o + QN * size]); return a
qf, qt, qv, qr = _rdq('H', 2, 12), _rdq('H', 2, 12 + 2 * QN), _rdq('H', 2, 12 + 4 * QN), _rdq('B', 1, 12 + 6 * QN)
# clases (2 bits por conexión: primero refs, luego refs-cap)
_cl = open('../build/data/refs-clase.bin', 'rb').read()
E1, E2 = struct.unpack_from('<II', _cl, 8)
assert _cl[:4] == b'XCLS' and E1 == N and E2 == QN and len(_cl) == 16 + (E1 + E2 + 3) // 4
_k = lambda j: (_cl[16 + (j >> 2)] >> (2 * (j & 3))) & 3
tk = [_k(i) for i in range(N)]; qk = [_k(N + i) for i in range(QN)]
import json, unicodedata
ST = json.load(open('./kinds/clase_stats.json'))
COMMON = set(ST['common'])
def normw(w): return ''.join(ch for ch in unicodedata.normalize('NFD', w.lower()) if not ('\u0300' <= ch <= '\u036f'))
def stemw(w):
    if len(w) > 4 and w.endswith('s'): w = w[:-1]
    return w[:5]
def stems(t): return {stemw(normw(w)) for w in re.findall(r'[^\W_]+', t)} - COMMON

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


def chapter_items(c, minv=3):
    """(tipo, clase, votos) de cada elemento de la lista del capítulo c (la interna sale dos veces)"""
    out = []
    for i in range(N):
        if rv[i] < minv: continue
        a, b = VC[rf[i]], VC[rt[i]]
        if a != c and b != c: continue
        out.append((type_of(a, b), tk[i], rv[i]))
    for i in range(QN):
        if qv[i] < minv or VC[qf[i]] != c: continue
        for _ in (0, 1): out.append((type_of(c, c), qk[i], qv[i]))
    return out


def new(b, **kw):
    ctx = b.new_context(**kw)
    ctx.route('**/www.biblegateway.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html>BG</html>'))
    ctx.route('**/fonts.g*apis.com/**', lambda r: r.abort())
    page = ctx.new_page(); page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    page.on('console', lambda m: cons.append(m.text[:200]) if m.type == 'error' and 'ERR_FAILED' not in m.text and 'Failed to load resource' not in m.text else None)
    return ctx, page


def wait_list(page):
    page.wait_for_selector('#listBody details.ls-grp', timeout=60000)
    page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=30000)


with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])

    # ============ 1) Capítulo: sin Mapa ni Ranking, etiquetas contra los datos crudos ============
    ctx, page = new(b, viewport={'width': 1440, 'height': 900}, permissions=['clipboard-read', 'clipboard-write'])
    page.goto(BASE + '#isaias-53'); wait_list(page)
    labels = page.evaluate("[...document.querySelectorAll('.toolbar .segbtns label[for^=vw]')].map(l => l.textContent)")
    check(labels == ['Pasajes', 'Capítulo'], f'«Vista» solo tiene {labels}')
    check(page.is_checked('#vw-lista'), '#isaias-53 abre «Capítulo»')
    check(page.evaluate("document.querySelectorAll('canvas').length") == 0 and page.evaluate("!document.getElementById('plot')"), 'ya no hay diagrama ni tabla en la página')
    check(page.evaluate('location.hash') == '#isaias-53', f"el enlace queda como #isaias-53 ({page.evaluate('location.hash')})")
    c53 = NAMES.index('Isaías 53')
    items = chapter_items(c53)
    tags = page.evaluate("[document.querySelectorAll('#listBody .ls-k').length, document.querySelectorAll('#listBody .ls-k.k3').length, document.querySelectorAll('#listBody .ls-k.k2').length, document.querySelectorAll('#listBody a.ls-ref').length]")
    exp = [sum(1 for t in items if t[1]), sum(1 for t in items if t[1] == 3), sum(1 for t in items if t[1] == 2), len(items)]
    check(tags == exp, f'Isaías 53: [etiquetas, citas, paralelos, referencias] = {tags}, esperado {exp}')
    chips = page.eval_on_selector_all('#legend .chip .n', 'els => els.map(e => +e.textContent.replace(/,/g, ""))')
    expc = [sum(1 for t in items if t[0] == k) for k in range(3)]
    check(chips == expc, f'contadores de testamentos: {chips}, esperado {expc}')
    kchips = page.eval_on_selector_all('#kinds .chip', 'els => els.map(e => [e.dataset.k, +e.querySelector(".n").textContent.replace(/,/g, "")])')
    expk = [[str(k), sum(1 for t in items if t[1] == k)] for k in (3, 2, 1, 0)]
    check(kchips == expk, f'contadores de relación: {kchips}, esperado {expk}')
    check(page.is_visible('#lsTagNote') and page.is_visible('#kinds'), 'se ven la explicación de etiquetas y el filtro de relación')
    for h in ('#isaias-53/lista', '#isaias-53/diagrama', '#isaias-53/tabla'):
        page.goto('about:blank'); page.goto(BASE + h); wait_list(page)
        check(page.is_checked('#vw-lista') and page.inner_text('#lsTitle') == 'Isaías 53', f'{h} abre «Capítulo» en Isaías 53')

    # ---- filtro de relación entre los textos
    page.goto(BASE + '#isaias-53'); wait_list(page)
    cnt = lambda: page.evaluate("[document.querySelectorAll('#listBody a.ls-ref').length, document.querySelectorAll('#listBody a.ls-ref .ls-k').length, document.querySelectorAll('#listBody a.ls-ref .ls-k.k1').length]")
    page.click('#kinds .chip[data-k="0"]'); page.wait_for_timeout(500)
    r = cnt(); check(r[0] == exp[0] and r[1] == r[0], f'sin «Temática»: {r} (esperado {exp[0]} todas con etiqueta)')
    check('solo citas, paralelos y ecos verbales' in page.inner_text('#lsSub'), f"el resumen avisa del filtro: «{page.inner_text('#lsSub')}»")
    page.click('#kinds .chip[data-k="1"]'); page.wait_for_timeout(500)
    r = cnt(); check(r[0] == exp[1] + exp[2] and r[2] == 0, f'solo citas y paralelos: {r} (esperado {exp[1] + exp[2]})')
    page.click('#kinds .chip[data-k="3"]'); page.click('#kinds .chip[data-k="2"]'); page.wait_for_timeout(500)
    check(page.evaluate("[...document.querySelectorAll('#kinds .chip')].map(b => b.getAttribute('aria-pressed'))") == ['false', 'true', 'false', 'false'], 'no se pueden ocultar todas: queda una encendida')
    page.click('#reset'); page.wait_for_timeout(800); page.goto(BASE + '#isaias-53'); wait_list(page)
    check(page.evaluate("document.querySelectorAll('#listBody a.ls-ref').length") == exp[3] and page.evaluate("[...document.querySelectorAll('#kinds .chip')].every(b => b.getAttribute('aria-pressed') === 'true')"), '«Restablecer» vuelve a mostrar todo')

    # ============ 2) Pasajes: ventana con la frase compartida ============
    page.click('label[for="vw-pas"]'); page.wait_for_timeout(300)
    def ask(q):
        page.fill('#psIn', q); page.press('#psIn', 'Enter'); page.wait_for_timeout(500)
        page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=30000)
    def open_cite(prefix):
        idx = page.evaluate("(pre) => [...document.querySelectorAll('#listBody a.cite')].findIndex(a => a.textContent.startsWith(pre))", prefix)
        check(idx >= 0, f'hay una cita «{prefix}…» en la lista')
        loc = page.locator('#listBody a.cite').nth(idx); loc.scroll_into_view_if_needed(); loc.hover(); page.wait_for_timeout(700)
        return page.evaluate("""(() => { const t = document.getElementById('vtip'); const c = t.querySelector('.vcoin');
            const blk = [...t.querySelectorAll('.vblk')].map(d => [...d.querySelectorAll('p.vs')].map(p => { const c = p.cloneNode(true); const s = c.querySelector('sup'); if (s) s.remove(); return c.textContent; }).join(' '));
            return {shown: !t.hidden, coin: c ? c.textContent : null, k: c && c.querySelector('b') ? c.querySelector('b').textContent : null,
                    marks: [...t.querySelectorAll('mark.hl')].map(m => m.textContent), blk}; })()""")
    def marks_ok(r):
        if len(r['blk']) != 2: return False
        sh = stems(r['blk'][0]) & stems(r['blk'][1])
        exp_marks = sorted(w for t in r['blk'] for w in re.findall(r'[^\W_]+', t) if stemw(normw(w)) in sh)
        return sorted(r['marks']) == exp_marks
    ask('Isaías 53:7'); r = open_cite('Hechos 8:32')
    check(r['shown'] and r['k'] == 'Cita' and len(r['marks']) >= 6 and marks_ok(r), f"Is 53:7 ↔ Hch 8:32 es cita con palabras resaltadas: {r['k']} {r['marks']}")
    page.screenshot(path=OUT + '/tip_cita.png')
    ask('Salmos 22:1'); r = open_cite('Mateo 27:46')
    check(r['shown'] and r['k'] == 'Eco verbal' and marks_ok(r), f"Sal 22:1 ↔ Mt 27:46: {r['k']} {r['marks']}")
    ask('Génesis 2:24'); r = open_cite('Mateo 19:5')
    check(r['shown'] and r['k'] == 'Cita' and marks_ok(r), f"Gn 2:24 ↔ Mt 19:5: {r['k']} {r['marks']}")
    ask('Génesis 1:1'); r = open_cite('Juan 1:1')
    check(r['shown'] and r['k'] == 'Temática' and r['coin'].startswith('Temática · no comparten palabras suficientes') and marks_ok(r), f"Gn 1:1 ↔ Jn 1:1: {r['k']} {r['marks']}")
    ask('Salmos 14:1'); r = open_cite('Salmos 53:1')
    check(r['shown'] and r['k'] == 'Paralelo' and marks_ok(r) and len(r['marks']) >= 8, f"Sal 14:1 ↔ Sal 53:1: {r['k']} {r['marks']}")
    # copiar la lista con la clase
    ask('Isaías 53:7')
    page.click('#lsCopy'); page.wait_for_timeout(400)
    clip = page.evaluate('navigator.clipboard.readText()')
    check('Hechos 8:32' in clip and re.search(r'Hechos 8:32[^\n]*; cita\)', clip) and 'Clasificación (cita, paralelo, eco verbal o temática)' in clip, 'la lista copiada incluye la clase de cada conexión')
    # ============ 3) «Fuentes y método» ============
    page.goto(BASE + '#isaias-53'); wait_list(page)
    page.click('.lede [data-src]'); page.wait_for_timeout(400)
    dlg = page.evaluate("(() => { const d = document.getElementById('fuentes'); const r = d.getBoundingClientRect(); return {open: d.open, h2: d.querySelector('h2').textContent, text: d.textContent, rect: [r.width, r.height], cite: document.getElementById('srcCite').textContent}; })()")
    check(dlg['open'] and dlg['h2'] == 'Fuentes y método', 'el enlace del encabezado abre «Fuentes y método»')
    f = lambda x: f'{x:,}'
    for needle in ('343,609', '288,507', '12,054', '40,023', f(ST['cross'][3]) + ' conexiones', f(ST['cross'][2]), f(ST['same'][2]), f(ST['cross'][1]), f(ST['same'][1]), f(ST['cross'][0]), f(ST['same'][0]), str(ST['known']['citas']['porClase'][3]) + ' quedaron como «Cita»', 'Mateo 4:7', 'OpenBible.info', 'Treasury of Scripture Knowledge', 'Loci citati vel allegati'):
        check(needle in dlg['text'], f'«Fuentes y método» incluye {needle}')
    hoy = datetime.date.today()
    meses = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
    check(f'Consultado el {hoy.day} de {meses[hoy.month - 1]} de {hoy.year}' in dlg['cite'], f"la cita lleva la fecha de hoy: {dlg['cite'][-45:]}")
    page.screenshot(path=OUT + '/fuentes_escritorio.png')
    page.click('#srcCopy'); page.wait_for_timeout(300)
    check(page.evaluate('navigator.clipboard.readText()').startswith('Pérez Valdez, I. Conexiones de la Biblia'), 'Copiar cita copia la cita')
    page.keyboard.press('Escape'); page.wait_for_timeout(200)
    check(not page.evaluate("document.getElementById('fuentes').open"), 'Esc cierra el cuadro')
    page.click('.srcnote [data-src]'); page.wait_for_timeout(200)
    page.click('#srcX'); page.wait_for_timeout(200)
    check(not page.evaluate("document.getElementById('fuentes').open"), '× cierra el cuadro')
    page.click('.srcnote [data-src]'); page.wait_for_timeout(200)
    page.mouse.click(5, 450); page.wait_for_timeout(200)
    check(not page.evaluate("document.getElementById('fuentes').open"), 'clic en el fondo cierra el cuadro')
    page.click('#listBody a.cite >> nth=0', modifiers=[]) if False else None
    ctx.close()

    # enlace directo
    ctx, page = new(b, viewport={'width': 1440, 'height': 900})
    page.goto(BASE + '#fuentes'); page.wait_for_function("document.getElementById('fuentes').open", timeout=60000)
    check(True, '#fuentes abre el cuadro al cargar')
    page.keyboard.press('Escape'); page.wait_for_timeout(300)
    check(page.evaluate('location.hash') != '#fuentes', f"al cerrar, el enlace vuelve a la vista ({page.evaluate('location.hash')})")
    ctx.close()

    # ============ 4) celular ============
    ctx, page = new(b, viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
    page.goto(BASE + '#isaias-53'); wait_list(page)
    ow = page.evaluate('[document.documentElement.scrollWidth, innerWidth]')
    check(ow[0] <= ow[1], f'celular: sin desplazamiento horizontal {ow}')
    vb = page.evaluate("[...document.querySelectorAll('.toolbar .segbtns label[for^=vw]')].map(l => { const r = l.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right)]; })")
    check(all(0 <= a and z <= 390 for a, z in vb), f'celular: los botones de «Vista» caben {vb}')
    page.screenshot(path=OUT + '/movil_capitulo.png')
    page.click('label[for="vw-pas"]'); page.wait_for_timeout(500)
    page.fill('#psIn', 'Salmos 22:1'); page.press('#psIn', 'Enter'); page.wait_for_timeout(600)
    page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=30000)
    idx = page.evaluate("[...document.querySelectorAll('#listBody a.cite')].findIndex(a => a.textContent.startsWith('Mateo 27:46'))")
    page.locator('#listBody a.cite').nth(idx).scroll_into_view_if_needed(); page.locator('#listBody a.cite').nth(idx).tap(); page.wait_for_timeout(600)
    r = page.evaluate("(() => { const t = document.getElementById('vtip'); const c = t.querySelector('.vcoin'); const r = t.getBoundingClientRect(); return {shown: !t.hidden, coin: c ? c.textContent : null, inView: r.left >= 0 && r.right <= innerWidth, top: r.top, bottom: r.bottom, h: innerHeight}; })()")
    check(r['shown'] and r['coin'] and r['coin'].startswith('Eco verbal') and r['inView'], f'celular: al tocar sale la ventana con la clase {r}')
    kb = page.evaluate("[...document.querySelectorAll('#kinds .chip, #legend .chip')].map(l => { const r = l.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right)]; })")
    check(kb and all(0 <= a and z <= 390 for a, z in kb), f'celular: los filtros caben {kb}')
    page.screenshot(path=OUT + '/movil_ventana.png')
    page.tap('#vtip .vx'); page.wait_for_timeout(200)
    page.tap('.lede [data-src]'); page.wait_for_timeout(500)
    d = page.evaluate("(() => { const d = document.getElementById('fuentes'), r = d.getBoundingClientRect(); return {open: d.open, left: r.left, right: r.right, top: r.top, bottom: r.bottom, sw: d.scrollWidth, cw: d.clientWidth, sh: d.scrollHeight, ch: d.clientHeight}; })()")
    check(d['open'] and d['left'] >= 0 and d['right'] <= 390 and d['sw'] <= d['cw'] + 1, f'celular: «Fuentes y método» cabe en la pantalla {d}')
    page.screenshot(path=OUT + '/movil_fuentes.png')
    page.evaluate("document.querySelector('#fuentes').scrollTop = 99999"); page.wait_for_timeout(300)
    page.screenshot(path=OUT + '/movil_fuentes_final.png')
    ctx.close()

    # ============ 5) sin el archivo de etiquetas ============
    ctx, page = new(b, viewport={'width': 1000, 'height': 800})
    ctx.route('**/refs-clase.b64.txt', lambda r: r.abort())
    page.goto(BASE + '#isaias-53'); wait_list(page)
    check(page.evaluate("document.querySelectorAll('#listBody .ls-k').length") == 0 and not page.is_visible('#kinds') and not page.is_visible('#lsTagNote'), 'sin el archivo de clases: no hay etiquetas ni filtro')
    check('etiquetas de cita, paralelo y eco' in page.inner_text('#lsMsg'), f"y lo avisa: «{page.inner_text('#lsMsg')}»")
    ctx.close()

    # ============ 6) modo oscuro, escritorio ============
    ctx, page = new(b, viewport={'width': 1440, 'height': 900}, color_scheme='dark')
    page.goto(BASE + '#pasajes/isaias-53:7'); wait_list(page)
    page.screenshot(path=OUT + '/oscuro_pasajes.png')
    ctx.close(); b.close()

print('\nerrores de página:', errs, '\nerrores de consola:', cons)
print('FALLAS:', len(fails)); [print(' -', f) for f in fails]
raise SystemExit(1 if (fails or errs or cons) else 0)
