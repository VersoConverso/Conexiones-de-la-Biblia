"""v11: una sola vista con el buscador arriba; capítulos, pasajes y varios pasajes contra los datos crudos; enlaces; memoria; filtros; celular."""
import os, re, ast, sys, struct, array
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8765/index.html'
OUT = '../shots25'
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



def new(b, **kw):
    ctx = b.new_context(**kw)
    ctx.route('**/fonts.g*apis.com/**', lambda r: r.abort())
    ctx.route('**/www.biblegateway.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html>BG</html>'))
    page = ctx.new_page(); page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    page.on('console', lambda m: errs.append('consola: ' + m.text[:200]) if m.type == 'error' and 'fonts.g' not in m.text and 'ERR_FAILED' not in m.text else None)
    return ctx, page
def wait_list(page):
    page.wait_for_selector('#listBody details.ls-grp', timeout=60000)
    page.wait_for_function("!document.getElementById('lsCopy').disabled", timeout=60000)
def ask(page, q):
    page.fill('#jump', q); page.press('#jump', 'Enter'); page.wait_for_timeout(350)
def nrefs(page): return page.evaluate("document.querySelectorAll('#listBody a.ls-ref').length")
def tot(tr): return sum(len(x) for x in tr.values())
def blk(name_from, v_from, name_to=None, v_to=None):
    a = V(name_from, v_from); z = V(name_to or name_from, v_to if v_to is not None else v_from); return (a, z)
def whole(chap_name): c = NAMES.index(chap_name); return (START[c], START[c + 1] - 1)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx, page = new(b, viewport={'width': 1440, 'height': 900}, permissions=['clipboard-read', 'clipboard-write'])
    # 1) arranque sin enlace ni memoria
    page.goto(BASE); page.wait_for_function("document.getElementById('lsort') && !document.getElementById('toolbar').hidden", timeout=60000); page.wait_for_timeout(2500)
    check(page.is_visible('#toolbar') and not page.is_visible('#resCard') and page.input_value('#jump') == '' and not page.is_visible('#jumpClear'), 'al abrir solo se ve la búsqueda (sin resultados) y el cuadro vacío')
    check(page.inner_text('#jumpMsg') == '', 'sin avisos al abrir')
    page.screenshot(path=OUT + '/escritorio_abrir.png')
    ask(page, 'Juan 3:16'); wait_list(page)
    check(page.is_visible('#resCard') and page.inner_text('#lsTitle') == 'Juan 3:16' and page.evaluate('location.hash') == '#juan-3:16', 'al buscar aparece la tarjeta de resultados')
    tr = pas_truth([blk('Juan 3', 16)])
    check(nrefs(page) == tot(tr), f'Juan 3:16: {nrefs(page)} referencias (esperadas {tot(tr)})')
    check(page.evaluate("(() => { const t = document.getElementById('toolbar'), f = document.getElementById('fltBox'), h = document.querySelector('.ls-head'); return ['jump', 'jumpClear', 'jumpGo', 'lsort', 'fltBtn', 'fltBox'].every(i => t.contains(document.getElementById(i))) && ['votes', 'kinds', 'legend', 'lsBook'].every(i => f.contains(document.getElementById(i))) && ['lsOpen', 'lsClose', 'lsCopy'].every(i => h.contains(document.getElementById(i))) && !document.querySelector('.ls-ctl'); })()"), 'Orden y Filtros en la búsqueda; Votos mínimos dentro de Filtros; Expandir, Contraer y Copiar bajo el título')
    check(page.evaluate("[!!document.querySelector('.ls-top #lsMenuBtn'), document.getElementById('lsMenu').hidden, !document.querySelector('.ls-acts'), [...document.querySelectorAll('#lsMenu [role=menuitem]')].map(b => [b.id, b.textContent.trim(), !!b.querySelector('svg')])]") == [True, True, True, [['lsClose', 'Contraer todo', True], ['lsOpen', 'Expandir todo', True], ['lsCopy', 'Copiar lista', True]]], 'menú ⋮ junto a las flechas: Contraer todo, Expandir todo y Copiar lista, con icono; sin el renglón de iconos')
    check(page.evaluate("[!document.querySelector('.lede [data-src]'), !!document.querySelector('.srcnote [data-src]')]") == [True, True], '«Fuentes y método» solo abajo')
    check(not page.is_visible('#fltBox') and page.get_attribute('#fltBtn', 'aria-expanded') == 'false', 'los filtros empiezan cerrados')
    check(page.evaluate("document.querySelectorAll('#listBody .ps-h').length") == 0, 'un solo pasaje: sin encabezado repetido')
    check(page.evaluate("!document.querySelector('#panel, #psForm, #plotTitle, input[name=vw], #pTop, #selBook, #selCh, input[name=cm], #reset')"), 'ya no existen panel, selector de vista, Libro, Capítulo, Color ni Restablecer')
    check(page.evaluate("[document.getElementById('lsort').tagName, [...document.getElementById('lsort').options].map(o => o.text), document.getElementById('lsort').value]") == ['SELECT', ['Más votados primero', 'Orden bíblico', 'Por tipo de relación'], 'votos'], 'Ordenar: lista desplegable con los nombres nuevos')
    check(page.inner_text('label[for="lsort"]') == 'Ordenar', 'la etiqueta dice «Ordenar»')
    check(page.inner_text('label[for="jump"]') == 'Pasajes a estudiar' and page.get_attribute('#jump', 'placeholder') == 'Ej.: Juan 3 · Is 53:4-6; Hch 5:14' and page.inner_text('#jumpGo') == 'Ver', 'buscador: «Pasajes a estudiar», ejemplo y botón «Ver»')
    lede = page.inner_text('.lede'); check(len(lede) < 110, f'presentación corta ({len(lede)} caracteres)')
    check(page.is_visible('#chNav'), 'flechas de capítulo visibles (todo en Juan 3)')
    page.screenshot(path=OUT + '/escritorio_inicio.png')
    # 2) capítulo completo y flechas
    ask(page, 'Juan 3'); wait_list(page)
    check(page.input_value('#jump') == 'Juan 3' and page.is_visible('#jumpClear'), 'después de buscar, el buscador conserva el texto y muestra la ×')
    ask(page, 'jn 3'); wait_list(page)
    check(page.input_value('#jump') == 'Juan 3', 'el texto buscado queda corregido («jn 3» → «Juan 3»)')
    page.click('#jumpClear'); page.wait_for_timeout(150)
    check(page.input_value('#jump') == '' and not page.is_visible('#jumpClear') and page.evaluate("document.activeElement.id") == 'jump' and page.inner_text('#lsTitle') == 'Juan 3', 'la × borra el texto, deja el cursor en el cuadro y no cambia la lista')
    tr = pas_truth([whole('Juan 3')])
    check(page.inner_text('#lsTitle') == 'Juan 3' and page.evaluate('location.hash') == '#juan-3', 'Juan 3: título y enlace')
    check(nrefs(page) == tot(tr), f'Juan 3 completo: {nrefs(page)} referencias (esperadas {tot(tr)})')
    page.click('#next'); wait_list(page)
    check(page.inner_text('#lsTitle') == 'Juan 4' and page.evaluate('location.hash') == '#juan-4' and page.input_value('#jump') == 'Juan 4', 'flecha → abre Juan 4 y el buscador lo muestra')
    page.click('#prev'); page.click('#prev'); wait_list(page)
    check(page.inner_text('#lsTitle') == 'Juan 2', 'flecha ← dos veces: Juan 2')
    # 3) varios pasajes
    ask(page, 'Jn 1:1-5; Hch 5:14'); wait_list(page)
    tr = pas_truth([blk('Juan 1', 1, 'Juan 1', 5), blk('Hechos 5', 14)])
    check(page.inner_text('#lsTitle') == 'Juan 1:1-5 · Hechos 5:14' and page.evaluate('location.hash') == '#juan-1:1-5,hechos-5:14', 'varios pasajes: título y enlace')
    check(nrefs(page) == tot(tr), f'Juan 1:1-5 y Hechos 5:14: {nrefs(page)} referencias (esperadas {tot(tr)})')
    check(page.evaluate("document.querySelectorAll('#listBody .ps-h').length") == 2 and not page.is_visible('#chNav'), 'dos encabezados de pasaje y sin flechas de capítulo')
    # 4) errores
    ask(page, 'Juan 30')
    check('no existe' in page.inner_text('#jumpMsg') and page.evaluate("document.getElementById('jumpMsg').classList.contains('err')") and page.inner_text('#lsTitle') == 'Juan 1:1-5 · Hechos 5:14', f"error «Juan 30»: «{page.inner_text('#jumpMsg')}» y la lista no cambia")
    page.fill('#jump', 'Juan'); page.wait_for_timeout(100)
    check(page.inner_text('#jumpMsg') == '', 'al escribir se borra el aviso')
    ask(page, 'xyz 3'); check('No reconozco el libro' in page.inner_text('#jumpMsg') and page.input_value('#jump') == 'xyz 3', 'libro desconocido avisa y deja el texto para corregirlo')
    ask(page, 'Rom 8:28, 38-39 y Fil 4:13'); wait_list(page)
    check(page.inner_text('#lsTitle') == 'Romanos 8:28 · Romanos 8:38-39 · Filipenses 4:13', f"abreviaturas y continuación: {page.inner_text('#lsTitle')}")
    # 5) capítulos escritos
    ask(page, 'Romanos 8'); wait_list(page)
    tr = pas_truth([whole('Romanos 8')])
    check(page.inner_text('#lsTitle') == 'Romanos 8' and nrefs(page) == tot(tr), f'Romanos 8: {nrefs(page)} (esperadas {tot(tr)})')
    ask(page, 'Judas'); wait_list(page)
    tr = pas_truth([whole('Judas 1')])
    check(page.inner_text('#lsTitle') == 'Judas' and nrefs(page) == tot(tr) and page.evaluate('location.hash') == '#judas', f'libro de un solo capítulo: Judas completo ({nrefs(page)} de {tot(tr)})')
    # 6) filtros, «¿Qué significa?» y Restablecer
    ask(page, 'Isaías 53'); wait_list(page)
    n_all = nrefs(page)
    # orden por relación: cita, paralelo, eco verbal, temática; dentro de cada clase, por votos
    page.select_option('#lsort', 'relacion'); page.wait_for_timeout(500)
    seqs = page.evaluate("[...document.querySelectorAll('#listBody details.ls-grp')].map(d => [...d.querySelectorAll('a.ls-ref')].map(a => [+a.dataset.k, +a.querySelector('small').textContent.replace(/,/g, '')]))")
    ok = all(all((x[0] > y[0]) or (x[0] == y[0] and x[1] >= y[1]) for x, y in zip(g, g[1:])) for g in seqs)
    first = [g[0][0] for g in seqs if g]
    check(ok and nrefs(page) == n_all and 3 in first, f'orden «Relación»: citas primero y luego por votos en cada versículo (primeras clases {first[:6]})')
    page.select_option('#lsort', 'votos'); page.wait_for_timeout(400)
    page.click('#fltBtn'); page.wait_for_timeout(200)
    check(page.is_visible('#fltBox') and page.is_visible('#kinds') and page.is_visible('#legend') and page.is_visible('#lsBook'), 'Filtros abre Relación, Testamentos y Libro')
    page.click('#kinds .chip[data-k="0"]'); page.wait_for_timeout(400)
    check(page.inner_text('#fltBtn') == 'Filtros (1)', f"el botón avisa del filtro activo: «{page.inner_text('#fltBtn')}»")
    r = page.evaluate("[document.querySelectorAll('#listBody a.ls-ref').length, document.querySelectorAll('#listBody a.ls-ref .ls-k').length]")
    check(r[0] == r[1] and 0 < r[0] < n_all and 'solo citas, paralelos y ecos verbales' in page.inner_text('#lsSub'), f'sin «Temática»: {r} de {n_all}')
    page.click('#kinds .chip[data-k="0"]'); page.wait_for_timeout(400)
    check(nrefs(page) == n_all and page.inner_text('#fltBtn') == 'Filtros', 'volver a mostrar «Temática» recupera todas y el botón vuelve a «Filtros»')
    page.select_option('#lsBook', label=page.evaluate("document.getElementById('lsBook').options[1].text")); page.wait_for_timeout(400)
    check(page.inner_text('#fltBtn') == 'Filtros (1)' and nrefs(page) < n_all, 'elegir un libro cuenta como filtro activo')
    page.select_option('#lsBook', '-1'); page.wait_for_timeout(400)
    page.click('#fltBtn'); page.wait_for_timeout(200)
    check(not page.is_visible('#fltBox'), 'Filtros se vuelve a cerrar')
    page.evaluate("(()=>{const e=document.getElementById('votes'); e.value='7'; e.dispatchEvent(new Event('input',{bubbles:true}));})()"); page.wait_for_timeout(500)   # STEPS[7] = 10
    tr10 = pas_truth([whole('Isaías 53')], 10)
    check(nrefs(page) == tot(tr10) and '10 votos' in page.inner_text('#lsSub') and page.inner_text('#fltBtn') == 'Filtros (1)', f'votos mínimos 10: {nrefs(page)} (esperadas {tot(tr10)}) y cuenta como filtro')
    page.evaluate("(()=>{const e=document.getElementById('votes'); e.value='2'; e.dispatchEvent(new Event('input',{bubbles:true}));})()"); page.wait_for_timeout(500)
    check(nrefs(page) == n_all, 'votos mínimos de vuelta en 3')
    page.click('#fltBtn'); page.wait_for_timeout(200)   # «¿Qué significa?» está dentro de Filtros
    page.click('#kinds .linkbtn'); page.wait_for_timeout(400)
    check(page.evaluate("document.getElementById('fuentes').open"), '«¿Qué significa?» abre «Fuentes y método»')
    txt = page.inner_text('#fuentes')
    check('En el panel' not in txt and 'del pasaje estudiado' in txt, 'el método ya no menciona el panel')
    page.keyboard.press('Escape'); page.wait_for_timeout(300)
    # Expandir / Contraer todo
    opened = lambda: page.evaluate("[...document.querySelectorAll('#listBody details.ls-grp')].map(d => d.open)")
    page.click('#lsMenuBtn'); page.wait_for_timeout(150)
    check(page.is_visible('#lsMenu') and page.get_attribute('#lsMenuBtn', 'aria-expanded') == 'true', '⋮ abre el menú')
    page.click('#lsClose'); page.wait_for_timeout(200)
    check(not any(opened()) and not page.is_visible('#lsMenu'), 'Contraer todo cierra todos los versículos y el menú')
    page.select_option('#lsort', 'orden'); page.wait_for_timeout(400)
    check(not any(opened()), 'siguen cerrados al cambiar el orden')
    page.click('#lsMenuBtn'); page.click('#lsOpen'); page.wait_for_timeout(200)
    check(all(opened()) and not page.is_visible('#lsMenu'), 'Expandir todo los vuelve a abrir')
    page.click('#lsMenuBtn'); page.wait_for_timeout(100); page.click('#lsTitle'); page.wait_for_timeout(150)
    check(not page.is_visible('#lsMenu'), 'clic fuera cierra el menú')
    page.focus('#lsMenuBtn'); page.keyboard.press('Enter'); page.wait_for_timeout(150)
    f1 = page.evaluate('document.activeElement.id'); page.keyboard.press('ArrowDown'); f2 = page.evaluate('document.activeElement.id')
    page.keyboard.press('ArrowUp'); page.keyboard.press('ArrowUp'); f3 = page.evaluate('document.activeElement.id')
    page.keyboard.press('Escape'); page.wait_for_timeout(100)
    check([f1, f2, f3] == ['lsClose', 'lsOpen', 'lsCopy'] and not page.is_visible('#lsMenu') and page.evaluate('document.activeElement.id') == 'lsMenuBtn', f'teclado: Enter entra al menú, flechas recorren ({f1}, {f2}, {f3}) y Esc lo cierra')
    page.select_option('#lsort', 'votos'); page.wait_for_timeout(300)
    # 7) ventana de una cita
    loc = page.locator('#listBody a.ls-ref').first; loc.scroll_into_view_if_needed(); loc.hover(); page.wait_for_timeout(700)
    r = page.evaluate("(() => { const t = document.getElementById('vtip'); return {shown: !t.hidden, coin: (t.querySelector('.vcoin') || {}).textContent || '', pos: (t.querySelector('.vpos') || {}).textContent || ''}; })()")
    check(r['shown'] and r['coin'] and r['pos'].startswith('1 de '), f'ventana con clase y navegación: {r}')
    page.mouse.move(5, 5); page.wait_for_timeout(400)
    # 8) copiar
    page.click('#lsMenuBtn'); page.click('#lsCopy'); page.wait_for_timeout(400)
    check(page.inner_text('#lsMsg') == 'Lista copiada ✓' and not page.is_visible('#lsMenu'), 'al copiar se cierra el menú y avisa «Lista copiada ✓»')
    clip = page.evaluate('navigator.clipboard.readText()')
    check(clip.startswith('Isaías 53 · referencias cruzadas') and clip.count('\n  • ') == n_all, f'copiar: {clip.count(chr(10) + "  • ")} líneas (esperadas {n_all})')
    ctx.close()

    # 9) enlaces anteriores, cambio de enlace y memoria
    ctx, page = new(b, viewport={'width': 1200, 'height': 860})
    page.goto(BASE + '#pasajes/juan-1:1-5,hechos-5:14'); wait_list(page)
    check(page.inner_text('#lsTitle') == 'Juan 1:1-5 · Hechos 5:14' and page.evaluate('location.hash') == '#juan-1:1-5,hechos-5:14', 'enlace antiguo #pasajes/… funciona y se acorta')
    page.goto('about:blank'); page.goto(BASE + '#isaias-53/lista'); wait_list(page)
    check(page.inner_text('#lsTitle') == 'Isaías 53' and page.evaluate('location.hash') == '#isaias-53', 'enlace antiguo #isaias-53/lista abre Isaías 53')
    page.evaluate("location.hash = '#salmos-23'"); wait_list(page); page.wait_for_timeout(300)
    check(page.inner_text('#lsTitle') == 'Salmos 23' and page.input_value('#jump') == 'Salmos 23', 'cambiar el enlace a mano abre Salmos 23')
    page.goto('about:blank'); page.goto(BASE); page.wait_for_timeout(3000)
    check(not page.is_visible('#resCard') and page.input_value('#jump') == '', 'sin enlace, al volver a abrir solo se ve la búsqueda')
    page.goto('about:blank'); page.goto(BASE + '#fuentes'); page.wait_for_timeout(1500)
    check(page.evaluate("document.getElementById('fuentes').open"), '#fuentes abre «Fuentes y método»')
    ctx.close()

    # búsqueda escrita mientras cargan los datos: se hace sola al terminar
    import time
    ctx, page = new(b, viewport={'width': 1200, 'height': 860})
    held = []
    ctx.route('**/data/refs.b64.txt', lambda r: held.append(r))      # retiene la descarga hasta que se escribe la búsqueda
    page.goto(BASE, wait_until='domcontentloaded'); page.wait_for_selector('#jump')
    page.fill('#jump', 'rom 8:28'); page.press('#jump', 'Enter'); page.wait_for_timeout(300)
    early = page.inner_text('#jumpMsg')
    for r in held: r.continue_()
    wait_list(page)
    check(early == 'Cargando las referencias…' and page.inner_text('#lsTitle') == 'Romanos 8:28' and page.input_value('#jump') == 'Romanos 8:28', f'búsqueda antes de que carguen los datos: avisa («{early}») y la hace al terminar')
    ctx.close()

    # 10) celular
    ctx, page = new(b, viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
    page.goto(BASE + '#isaias-53'); wait_list(page)
    sw = page.evaluate('document.scrollingElement.scrollWidth')
    check(sw <= 390, f'celular: sin desplazamiento horizontal ({sw}px)')
    jr = page.evaluate("(() => { const r = document.getElementById('jump').getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right), getComputedStyle(document.getElementById('jump')).fontSize]; })()")
    check(jr[1] - jr[0] > 250 and jr[2] == '16px', f'celular: buscador ancho y con letra de 16 px {jr}')
    fits = page.evaluate("(() => { const i = document.getElementById('jump'); const c = document.createElement('canvas').getContext('2d'); const cs = getComputedStyle(i); c.font = cs.fontSize + ' ' + cs.fontFamily; return c.measureText(i.placeholder).width <= i.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight); })()")
    check(fits, 'celular: el ejemplo del buscador cabe completo')
    page.screenshot(path=OUT + '/movil_arriba.png')
    gap = page.evaluate("document.querySelector('#listBody details.ls-grp').getBoundingClientRect().top - document.getElementById('lsTitle').getBoundingClientRect().top")
    check(gap < 230, f'celular: la lista empieza {gap:.0f} px debajo del título')
    page.evaluate("document.getElementById('lsTitle').scrollIntoView()"); page.wait_for_timeout(300)
    page.screenshot(path=OUT + '/movil_lista.png')
    a = page.locator('#listBody a.ls-ref').nth(2); a.scroll_into_view_if_needed(); a.tap(); page.wait_for_timeout(500)
    check(page.evaluate("!document.getElementById('vtip').hidden"), 'celular: tocar una cita abre su ventana')
    page.screenshot(path=OUT + '/movil_ventana.png')
    page.evaluate('window.scrollTo(0, 0)'); page.wait_for_timeout(200)
    page.tap('#lsMenuBtn'); page.wait_for_timeout(250)
    mr = page.evaluate("(() => { const r = document.getElementById('lsMenu').getBoundingClientRect(); return [r.left, r.right]; })()")
    check(page.is_visible('#lsMenu') and mr[0] >= 0 and mr[1] <= 390, f'celular: el menú cabe en la pantalla {[round(x) for x in mr]}')
    page.locator('#lsMenu').scroll_into_view_if_needed()
    page.screenshot(path=OUT + '/movil_menu.png')
    page.tap('#lsClose'); page.wait_for_timeout(250)
    check(not page.is_visible('#lsMenu') and page.evaluate("[...document.querySelectorAll('#listBody details.ls-grp')].every(d => !d.open)"), 'celular: Contraer todo desde el menú')
    page.locator('#jump').scroll_into_view_if_needed(); page.fill('#jump', 'Isaías 53'); page.wait_for_timeout(100)
    pos = page.evaluate("(() => { const i = document.getElementById('jump').getBoundingClientRect(), x = document.getElementById('jumpClear').getBoundingClientRect(); return [i.left, i.right, i.top, i.bottom, x.left, x.right, x.top, x.bottom]; })()")
    inside = pos[4] >= pos[0] and pos[5] <= pos[1] and pos[6] >= pos[2] - 1 and pos[7] <= pos[3] + 1 and pos[1] - pos[5] < 10
    check(inside, f'celular: la × está dentro del cuadro, a la derecha {[round(v) for v in pos]}')
    page.screenshot(path=OUT + '/movil_buscador.png', clip={'x': 0, 'y': max(0, pos[2] - 70), 'width': 390, 'height': 360})
    page.tap('#jumpClear'); page.wait_for_timeout(200)
    check(page.input_value('#jump') == '', 'celular: tocar la × borra el texto')
    ctx.close()
    ctx, page = new(b, viewport={'width': 1440, 'height': 900}, color_scheme='dark')
    page.goto(BASE + '#juan-1:1-5,hechos-5:14'); wait_list(page)
    page.screenshot(path=OUT + '/oscuro.png')
    ctx.close()
    b.close()

print('\nerrores de página:', sorted(set(errs)) or 'ninguno')
print('FALLAS:', len(fails))
for f in fails: print('  -', f)
