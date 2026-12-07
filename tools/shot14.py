"""v9: sin Mapa/Ranking, etiquetas de coincidencia textual (contra los datos crudos), filtro, ventana, copiar, «Fuentes y método»."""
import os, re, ast, struct, array, datetime
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8765/index.html'
OUT = '../shots14'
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
# etiquetas
_tp = open('../build/data/refs-tipo.bin', 'rb').read()
E1, E2 = struct.unpack_from('<II', _tp, 8)
assert len(_tp) == 16 + 6 * (E1 + E2)
tk = [0] * N; qk = [0] * QN
o = 16
for arr in (tk, qk):
    e = E1 if arr is tk else E2
    idx = struct.unpack_from('<%dI' % e, _tp, o); o += 4 * e
    val = struct.unpack_from('<%dH' % e, _tp, o); o += 2 * e
    for p_, k_ in zip(idx, val): arr[p_] = k_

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
        out.append((type_of(a, b), tk[i] & 3, rv[i]))
    for i in range(QN):
        if qv[i] < minv or VC[qf[i]] != c: continue
        for _ in (0, 1): out.append((type_of(c, c), qk[i] & 3, qv[i]))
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
    tags = page.evaluate("[document.querySelectorAll('#listBody .ls-k').length, document.querySelectorAll('#listBody .ls-k.k2').length, document.querySelectorAll('#listBody a.ls-ref').length]")
    exp = [sum(1 for t in items if t[1]), sum(1 for t in items if t[1] == 2), len(items)]
    check(tags == exp, f'Isaías 53: [etiquetas, paralelos, referencias] = {tags}, esperado {exp}')
    chips = page.eval_on_selector_all('#legend .chip .n', 'els => els.map(e => +e.textContent.replace(/,/g, ""))')
    expc = [sum(1 for t in items if t[0] == k) for k in range(3)]
    check(chips == expc, f'contadores de tipo: {chips}, esperado {expc}')
    sub = page.inner_text('#lsSub')
    check(f"{exp[0]} con coincidencia textual" in sub, f'resumen menciona las coincidencias: «{sub}»')
    check(page.is_visible('#lsTagNote') and page.is_visible('#ovBox'), 'se ven la explicación de etiquetas y el filtro')
    for h in ('#isaias-53/lista', '#isaias-53/diagrama', '#isaias-53/tabla'):
        page.goto('about:blank'); page.goto(BASE + h); wait_list(page)
        check(page.is_checked('#vw-lista') and page.inner_text('#lsTitle') == 'Isaías 53', f'{h} abre «Capítulo» en Isaías 53')

    # ---- filtro de coincidencia textual
    page.goto(BASE + '#isaias-53'); wait_list(page)
    page.click('label[for="lov-2"]'); page.wait_for_timeout(500)
    n_all = page.evaluate("document.querySelectorAll('#listBody a.ls-ref').length"); n_k2 = page.evaluate("document.querySelectorAll('#listBody a.ls-ref .ls-k.k2').length")
    check(n_all == exp[1] and n_k2 == n_all, f'«Solo paralelos»: {n_all} referencias, todas con etiqueta paralelo (esperado {exp[1]})')
    check('solo textos paralelos' in page.inner_text('#lsSub'), 'el resumen avisa del filtro')
    page.click('label[for="lov-1"]'); page.wait_for_timeout(500)
    n_all = page.evaluate("document.querySelectorAll('#listBody a.ls-ref').length"); n_k = page.evaluate("document.querySelectorAll('#listBody a.ls-ref .ls-k').length")
    check(n_all == exp[0] and n_k == n_all, f'«Con coincidencia»: {n_all} referencias, todas etiquetadas (esperado {exp[0]})')
    page.click('label[for="lov-0"]'); page.wait_for_timeout(500)
    check(page.evaluate("document.querySelectorAll('#listBody a.ls-ref').length") == exp[2], '«Todas» vuelve a mostrar todo')

    # ============ 2) Pasajes: ventana con la frase compartida ============
    page.click('label[for="vw-pas"]'); page.wait_for_timeout(300)
    def ask(q):
        page.fill('#psIn', q); page.press('#psIn', 'Enter'); page.wait_for_timeout(500)
        page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=30000)
    def open_cite(prefix):
        idx = page.evaluate("(pre) => [...document.querySelectorAll('#listBody a.cite')].findIndex(a => a.textContent.startsWith(pre))", prefix)
        check(idx >= 0, f'hay una cita «{prefix}…» en la lista')
        loc = page.locator('#listBody a.cite').nth(idx); loc.scroll_into_view_if_needed(); loc.hover(); page.wait_for_timeout(700)
        return page.evaluate("(() => { const t = document.getElementById('vtip'); const c = t.querySelector('.vcoin'); return {shown: !t.hidden, coin: c ? c.textContent : null, k2: c && c.querySelector('b') ? c.querySelector('b').textContent : null}; })()")
    ask('Isaías 53:7'); r = open_cite('Hechos 8:32')
    check(r['shown'] and r['k2'] == 'Frase compartida' and '«no abrió su boca»' in r['coin'], f'Is 53:7 ↔ Hch 8:32: {r}')
    page.screenshot(path=OUT + '/tip_frase.png')
    ask('Salmos 22:1'); r = open_cite('Mateo 27:46')
    check(r['shown'] and r['k2'] == 'Texto paralelo' and 'Dios mío Dios mío por qué me has' in r['coin'], f'Sal 22:1 ↔ Mt 27:46: {r}')
    ask('Génesis 2:24'); r = open_cite('Mateo 19:5')
    check(r['shown'] and r['coin'] and r['coin'].startswith('Sin coincidencia textual notable'), f'Gn 2:24 ↔ Mt 19:5 sin etiqueta: {r}')
    # copiar la lista con la frase
    ask('Salmos 22:1')
    page.click('#lsCopy'); page.wait_for_timeout(400)
    clip = page.evaluate('navigator.clipboard.readText()')
    check('texto paralelo: «Dios mío Dios mío por qué me has»' in clip and 'Coincidencia textual: cálculo propio' in clip, 'la lista copiada incluye etiqueta y frase')
    # ============ 3) «Fuentes y método» ============
    page.goto(BASE + '#isaias-53'); wait_list(page)
    page.click('.lede [data-src]'); page.wait_for_timeout(400)
    dlg = page.evaluate("(() => { const d = document.getElementById('fuentes'); const r = d.getBoundingClientRect(); return {open: d.open, h2: d.querySelector('h2').textContent, text: d.textContent, rect: [r.width, r.height], cite: document.getElementById('srcCite').textContent}; })()")
    check(dlg['open'] and dlg['h2'] == 'Fuentes y método', 'el enlace del encabezado abre «Fuentes y método»')
    for needle in ('343,609', '288,507', '12,054', '40,023', '3,169', '9,506', '275,832', '813', '1,594', '9,647', '31,085', 'OpenBible.info', 'Treasury of Scripture Knowledge', 'Loci citati vel allegati'):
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
    check(r['shown'] and r['coin'] and 'Texto paralelo' in r['coin'] and r['inView'], f'celular: al tocar sale la ventana con la etiqueta {r}')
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
    ctx.route('**/refs-tipo.b64.txt', lambda r: r.abort())
    page.goto(BASE + '#isaias-53'); wait_list(page)
    check(page.evaluate("document.querySelectorAll('#listBody .ls-k').length") == 0 and not page.is_visible('#ovBox') and not page.is_visible('#lsTagNote'), 'sin el archivo de etiquetas: no hay etiquetas ni filtro')
    check('etiquetas de coincidencia textual' in page.inner_text('#lsMsg'), f"y lo avisa: «{page.inner_text('#lsMsg')}»")
    ctx.close()

    # ============ 6) modo oscuro, escritorio ============
    ctx, page = new(b, viewport={'width': 1440, 'height': 900}, color_scheme='dark')
    page.goto(BASE + '#pasajes/isaias-53:7'); wait_list(page)
    page.screenshot(path=OUT + '/oscuro_pasajes.png')
    ctx.close(); b.close()

print('\nerrores de página:', errs, '\nerrores de consola:', cons)
print('FALLAS:', len(fails)); [print(' -', f) for f in fails]
raise SystemExit(1 if (fails or errs or cons) else 0)
