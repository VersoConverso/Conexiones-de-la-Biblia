"""v22: lista con textos, versículo fijo, ir / volver, mantener pulsado = copiar, «Ver las N», grupos de libros,
vista compacta para pasajes largos, flechas por versículo. Comprueba contra los datos crudos."""
import os, re, ast, struct, array, time
from playwright.sync_api import sync_playwright

import sys as _s; _s.path.insert(0, '.'); from fontpeek import estudio
BASE = 'http://127.0.0.1:8765/index.html'
OUT = '../shots27'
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
_cap = open('../build/data/refs-cap.bin', 'rb').read()
QN = struct.unpack_from('<I', _cap, 8)[0]
def _rdq(code, size, o):
    a = array.array(code); a.frombytes(_cap[o:o + QN * size]); return a
qf, qt, qv, qr = _rdq('H', 2, 12), _rdq('H', 2, 12 + 2 * QN), _rdq('H', 2, 12 + 4 * QN), _rdq('B', 1, 12 + 6 * QN)
js = open('./page.js', encoding='utf-8').read()
BOOKS = ast.literal_eval(re.search(r"const BOOKS = (\[.*?\n\]);", js, re.S).group(1))
NAMES = [f'{b[0]} {k}' for b in BOOKS for k in range(1, b[4] + 1)]
CH_BOOK = [i for i, b in enumerate(BOOKS) for _ in range(b[4])]
START = [0]
for v in chapV: START.append(START[-1] + v)
TOTAL = START[-1]
VC = [0] * TOTAL
for c in range(NCH):
    for i in range(START[c], START[c + 1]): VC[i] = c
LINES = open('../build/data/rv1909.txt', encoding='utf-8').read().split('\n')


def V(chap_name, verse): return START[NAMES.index(chap_name)] + verse - 1
def book_of(v): return CH_BOOK[VC[v]]


def pas_truth(blocks, minv=3):
    """{versículo consultado: [(otro, rango_otro, votos, propio, rango_propio)]}"""
    mask = set()
    for a, z in blocks: mask.update(range(a, z + 1))
    out = {}
    for arrs in ((rf, rt, rv, rr, N), (qf, qt, qv, qr, QN)):
        F, T, VV, R, n = arrs
        for i in range(n):
            if VV[i] < minv: continue
            a, b0 = F[i], T[i]; e = min(TOTAL - 1, b0 + R[i])
            hits = [v for v in range(b0, e + 1) if v in mask]
            if a not in mask and not hits: continue
            if a in mask: out.setdefault(a, []).append((b0, R[i], VV[i], a, 0))
            if hits: out.setdefault(hits[0], []).append((a, 0, VV[i], b0, R[i]))
    return out


def tot(tr): return sum(len(x) for x in tr.values())
def fltlab(pg):   # lo que se ve en el botón: «Filtros» y, si hay, la burbuja con el número
    return pg.evaluate("(() => { const b = document.getElementById('fltBtn'), n = b.querySelector('.flt-n'); return (b.firstChild.textContent + (n ? ' ' + n.textContent : '')).trim(); })()")
def blk(name_from, v_from, name_to=None, v_to=None):
    a = V(name_from, v_from); z = V(name_to or name_from, v_to if v_to is not None else v_from); return (a, z)
def whole(chap_name): c = NAMES.index(chap_name); return (START[c], START[c + 1] - 1)
def first_text(v):
    s = v
    while s > 0 and not LINES[s] and v - s < 14: s -= 1
    return LINES[s]


def new(b, **kw):
    ctx = b.new_context(**kw)
    ctx.add_init_script("try { localStorage.setItem('conexiones-biblia-version', '99999'); } catch (e) {}")   # ya vio los consejos
    ctx.add_init_script("try { if (!localStorage.getItem('conexiones-biblia-traduccion')) localStorage.setItem('conexiones-biblia-traduccion', 'rv'); } catch (e) {}")   # como antes: la RV1909 (la primera vez, la página abre en la BES)
    ctx.add_init_script("try { if (!localStorage.getItem('conexiones-biblia-modo')) localStorage.setItem('conexiones-biblia-modo', 'estudio'); } catch (e) {}")   # como antes: los enlaces en Estudio (desde la v77, la app abre en Lectura)
    ctx.route('**/fonts.g*apis.com/**', lambda r: r.abort())
    ctx.route('**/www.biblegateway.com/**', lambda r: r.fulfill(status=200, content_type='text/html', body='<html>BG</html>'))
    page = ctx.new_page(); page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    page.on('console', lambda m: errs.append('consola: ' + m.text[:200]) if m.type == 'error' and 'fonts.g' not in m.text and 'ERR_FAILED' not in m.text else None)
    return ctx, page
def wait_list(page):
    page.wait_for_selector('#listBody .ls-grp', timeout=60000)
    page.wait_for_function("!document.getElementById('lsCopy').disabled && !document.querySelector('#listBody .lv-txt.wait')", timeout=60000)
    page.wait_for_timeout(150)
def ask(page, q):
    page.fill('#jump', q); page.press('#jump', 'Enter'); page.wait_for_timeout(350)
def chips(page): return page.evaluate("document.querySelectorAll('#listBody a.ls-ref').length")
def rows(page): return page.evaluate("document.querySelectorAll('#listBody a.lv-go').length")
def title(page): return page.inner_text('#lsTitle')
def view(page): return 'txt' if page.evaluate("!!document.querySelector('#listBody .ls-grp.lv')") else 'chips'
ROWS_JS = "[...document.querySelectorAll('#listBody a.lv-go')].map(a => [+a.dataset.v, +a.dataset.x, +a.querySelector('.lv-meta small').textContent.replace(/[^0-9]/g, ''), +a.dataset.mv, +a.dataset.mx])"
def menu_pick(page, item):
    page.click('#lsMenuBtn'); page.wait_for_timeout(120); page.click('#' + item); page.wait_for_timeout(400)
def compact(page):          # desde v28 cada búsqueda empieza con textos; la vista compacta se elige en el menú ⋮
    if view(page) == 'txt': menu_pick(page, 'lsView'); wait_list(page)


with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx, page = new(b, viewport={'width': 1440, 'height': 900}, permissions=['clipboard-read', 'clipboard-write'])
    # 1) arranque y un versículo: lista con textos
    page.goto(BASE); page.wait_for_selector('#listBody .rd-v', timeout=60000); page.wait_for_timeout(1500)
    check(page.is_visible('#toolbar') and page.is_visible('#resCard') and title(page) == 'Juan 1' and page.evaluate("document.body.classList.contains('rd-on')"), 'al abrir sin enlace (desde la v77): Juan 1, en Lectura')
    check(page.inner_text('#jumpMsg') == '' and page.evaluate("!document.querySelector('.lede') && !document.querySelector('header p')"), 'sin avisos al abrir y sin texto bajo el título')
    h1a = page.evaluate("parseFloat(getComputedStyle(document.querySelector('h1')).fontSize)")
    page.screenshot(path=OUT + '/escritorio_abrir.png')
    estudio(page)
    ask(page, 'Juan 3:16'); wait_list(page)
    h1b = page.evaluate("parseFloat(getComputedStyle(document.querySelector('h1')).fontSize)")
    check(h1b == h1a, f'tras buscar, el nombre de arriba no cambia (v77: junto al ícono) ({h1a:.0f} → {h1b:.0f} px)')
    check(page.is_visible('#resCard') and title(page) == 'Juan 3:16' and page.evaluate('location.hash') == '#juan-3:16', 'al buscar aparece la tarjeta de resultados')
    tr = pas_truth([blk('Juan 3', 16)]); n316 = tot(tr)
    check(view(page) == 'txt' and rows(page) == min(20, n316) and str(n316) in page.inner_text('#lsSub'), f'Juan 3:16 con textos: {rows(page)} filas de {n316}')
    got = page.evaluate(ROWS_JS)
    want = sorted(tr[V('Juan 3', 16)], key=lambda t: (-t[2], t[0]))
    check([tuple(r) for r in got] == [tuple(w) for w in want[:20]], 'las 20 filas son las 20 más votadas, en orden')
    check(page.inner_text('#listBody .lv-more') == f'Ver las {n316}', f"botón «{page.inner_text('#listBody .lv-more')}»")
    page.click('#listBody .lv-more'); page.wait_for_timeout(400)
    got = page.evaluate(ROWS_JS)
    check(sorted(tuple(r) for r in got) == sorted(tuple(w) for w in want) and page.inner_text('#listBody .lv-more') == 'Ver menos', f'«Ver las {n316}» muestra todas ({len(got)}) y cambia a «Ver menos»')
    page.click('#listBody .lv-more'); page.wait_for_timeout(400)
    check(rows(page) == 20, '«Ver menos» vuelve a 20')
    # texto de las filas contra la RV1909
    tx = page.evaluate("[...document.querySelectorAll('#listBody a.lv-go')].slice(0, 6).map(a => [+a.dataset.v, +a.dataset.x, a.querySelector('.lv-txt').textContent.trim()])")
    okt = all((x == 0 and t == first_text(v).strip()) or (x > 0 and first_text(v)[:25] in t) for v, x, t in tx)
    check(okt, 'el texto de cada fila es el de la RV1909')
    hv = page.evaluate("document.querySelector('#listBody .lv-vt').textContent")
    check(hv == first_text(V('Juan 3', 16)), 'el versículo estudiado arriba, con su texto')
    lab = page.evaluate("(() => { const a = document.querySelector('#listBody a.lv-go'); return [a.querySelector('.lv-rv b').textContent, a.querySelector('.lv-rv span').textContent, a.querySelector('.sr').textContent]; })()")
    check(lab == ['Ro', '5:8', 'Romanos 5:8. '], f'cita abreviada a la izquierda y completa para lectores de pantalla {lab}')
    marks = page.evaluate("[...document.querySelectorAll('#listBody .lv-txt mark.hl')].map(m => m.textContent.toLowerCase())")
    check(len(marks) > 5 and not ({'os', 'que', 'en', 'nosotros', 'vosotros', 'señor', 'dios'} & set(marks)), f'resalta palabras en común poco frecuentes ({len(marks)}; p. ej. {marks[:6]})')
    # ⌄ en las filas que no caben
    tr_ = page.evaluate("[...document.querySelectorAll('#listBody .lv-row')].map(li => [li.classList.contains('trunc'), !li.querySelector('.lv-exp').hidden, (t => t.scrollHeight > t.clientHeight + 2)(li.querySelector('.lv-txt'))])")
    check(all(a == b_ == c for a, b_, c in tr_) and any(a for a, _, _ in tr_), f'⌄ solo donde el texto no cabe en 3 líneas ({sum(a for a, _, _ in tr_)} de {len(tr_)})')
    k = next(i for i, x in enumerate(tr_) if x[0])
    h0 = page.evaluate(f"document.querySelectorAll('#listBody .lv-txt')[{k}].offsetHeight")
    page.locator('#listBody .lv-row').nth(k).locator('.lv-exp').click(); page.wait_for_timeout(200)
    h1_ = page.evaluate(f"document.querySelectorAll('#listBody .lv-txt')[{k}].offsetHeight")
    st = page.evaluate(f"[document.querySelectorAll('#listBody .lv-row')[{k}].classList.contains('open'), document.querySelectorAll('#listBody .lv-row')[{k}].querySelector('.lv-exp').getAttribute('aria-expanded'), document.getElementById('lsTitle').textContent]")
    check(h1_ > h0 and st == [True, 'true', 'Juan 3:16'], f'⌄ muestra todo el texto ({h0} → {h1_} px) sin cambiar de pasaje')
    page.locator('#listBody .lv-row').nth(k).locator('.lv-exp').click(); page.wait_for_timeout(200)
    check(page.evaluate(f"document.querySelectorAll('#listBody .lv-txt')[{k}].offsetHeight") == h0, '⌄ otra vez vuelve a 3 líneas')
    check(page.evaluate("(() => { const t = document.getElementById('toolbar'), f = document.getElementById('fltBox'), h = document.querySelector('.ls-head'); return ['jump', 'jumpClear', 'jumpGo', 'lsort', 'fltBtn', 'fltBox'].every(i => t.contains(document.getElementById(i))) && ['votes', 'kinds', 'lsBook'].every(i => f.contains(document.getElementById(i))) && !document.getElementById('legend') && ['lsOpen', 'lsClose', 'lsCopy', 'lsView'].every(i => h.contains(document.getElementById(i))); })()"), 'Filtros: votos, relación y libros (sin Testamentos); menú bajo el título')
    mi = page.evaluate("[...document.querySelectorAll('#lsMenu [role=menuitem]')].map(b => [b.id, b.textContent.trim(), !!b.querySelector('svg path, svg rect')])")
    check(mi[0][0] == 'lsChap' and mi[0][1].startswith('Ver ') and mi[1:] == [['lsShare', 'Compartir', True], ['lsCopy', 'Copiar lista', True], ['lsProj', 'Proyectar', True], ['lsStAdd', 'Agregar a un estudio', True], ['lsMz', 'Memorizar', True], ['lsClose', 'Ver solo los versículos', True], ['lsOpen', 'Ver todas las conexiones', True], ['lsView', 'Ver compacto', True], ['lsFull', 'Ver textos completos', True], ['lsRep', 'Reportar un error', True]], f'menú ⋮: capítulo completo, Compartir, Copiar, Proyectar, Agregar a un estudio, Contraer, Expandir, Ver compacto, textos completos, Mis notas y marcadores, y Reportar un error ({mi[0][1]})')
    check(page.evaluate("[!document.querySelector('.lede [data-src]'), !!document.querySelector('.srcnote [data-src]')]") == [True, True], '«Fuentes y método» solo abajo')
    check(not page.is_visible('#fltBox') and page.inner_text('label[for="lsBook"]') == 'Libros', 'los filtros empiezan cerrados; el filtro se llama «Libros»')
    check(page.evaluate("!document.querySelector('#panel, #psForm, #plotTitle, input[name=vw], #pTop, #selBook, #selCh, input[name=cm], #reset, #legend, details')"), 'ya no existen panel, Testamentos ni los bloques <details>')
    check(page.evaluate("[document.getElementById('lsort').tagName, [...document.getElementById('lsort').options].map(o => o.text), document.getElementById('lsort').value]") == ['SELECT', ['Más votados', 'Orden bíblico', 'Relación'], 'votos'], 'Ordenar: lista desplegable')
    check(page.inner_text('label[for="jump"]') == 'Pasajes a estudiar' and page.get_attribute('#jump', 'placeholder') == 'Busca un pasaje, una palabra o Strong' and page.get_attribute('#jumpGo', 'aria-label') == 'Ver', 'buscador: «Busca un pasaje, una palabra o Strong» y la lupa («Ver») (v77)')
    check(page.is_visible('#chNav') and page.get_attribute('#prev', 'aria-label') == 'Versículo anterior' and page.get_attribute('#next', 'aria-label') == 'Versículo siguiente', 'con un versículo, las flechas son de versículo')
    page.click('#next'); wait_list(page)
    check(title(page) == 'Juan 3:17' and page.evaluate('location.hash') == '#juan-3:17' and page.input_value('#jump') == 'Juan 3:17', 'flecha → abre Juan 3:17')
    page.click('#prev'); wait_list(page)
    check(title(page) == 'Juan 3:16', 'flecha ← vuelve a Juan 3:16')
    ask(page, 'Mateo 7:29'); wait_list(page); page.click('#next'); wait_list(page)
    check(title(page) == 'Mateo 8:1', 'flecha → al final del capítulo pasa a Mateo 8:1')
    page.screenshot(path=OUT + '/escritorio_versiculo.png')
    # 2) capítulo completo: empieza con textos; la vista compacta se elige en el menú
    ask(page, 'Juan 3'); wait_list(page)
    tr = pas_truth([whole('Juan 3')])
    check(view(page) == 'txt' and rows(page) > 0 and title(page) == 'Juan 3' and page.evaluate("document.querySelector('#lsView span').textContent") == 'Ver compacto', f'Juan 3 empieza con textos: {rows(page)} filas')
    compact(page)
    check(view(page) == 'chips' and chips(page) == tot(tr) and title(page) == 'Juan 3' and page.evaluate('location.hash') == '#juan-3', f'Juan 3 en vista compacta: {chips(page)} fichas (esperadas {tot(tr)})')
    check(page.input_value('#jump') == 'Juan 3' and page.is_visible('#jumpClear') and page.get_attribute('#next', 'aria-label') == 'Capítulo siguiente', 'buscador con el texto y flechas de capítulo')
    check(page.evaluate("[...document.querySelectorAll('#listBody .ls-ref')].every(a => getComputedStyle(a).borderLeftWidth === '1px')"), 'fichas sin la barra de color')
    page.click('#next'); wait_list(page)
    check(title(page) == 'Juan 4' and page.evaluate('location.hash') == '#juan-4', 'flecha → abre Juan 4')
    page.click('#prev'); page.click('#prev'); wait_list(page)
    check(title(page) == 'Juan 2', 'flecha ← dos veces: Juan 2')
    page.click('#jumpClear'); page.wait_for_timeout(150)
    check(page.input_value('#jump') == '' and title(page) == 'Juan 2' and page.evaluate("document.activeElement.id") == 'jump', 'la × borra el texto y deja el cursor en el cuadro')
    # 3) varios pasajes (6 versículos: con textos) y cambio de vista
    ask(page, 'Jn 1:1-5; Hch 5:14'); wait_list(page)
    tr = pas_truth([blk('Juan 1', 1, 'Juan 1', 5), blk('Hechos 5', 14)])
    heads = page.evaluate("[...document.querySelectorAll('#listBody .lv-hr')].map(x => x.textContent)")
    exp_rows = sum(min(20, len(x)) for x in tr.values())
    check(title(page) == 'Juan 1:1-5 · Hechos 5:14' and page.evaluate('location.hash') == '#juan-1:1-5,hechos-5:14' and not page.is_visible('#chNav'), 'varios pasajes: título, enlace y sin flechas')
    check(view(page) == 'txt' and heads == ['Juan 1:1', 'Juan 1:2', 'Juan 1:3', 'Juan 1:4', 'Juan 1:5', 'Hechos 5:14'] and rows(page) == exp_rows and str(tot(tr)) in page.inner_text('#lsSub'), f'6 versículos con textos: encabezados {heads}, {rows(page)} filas')
    menu_pick(page, 'lsView'); wait_list(page)
    check(view(page) == 'chips' and chips(page) == tot(tr) and page.evaluate("document.querySelectorAll('#listBody .ps-h').length") == 2, f'«Ver compacto»: {chips(page)} fichas y dos encabezados de pasaje')
    check(page.evaluate("document.querySelector('#lsView span').textContent") == 'Ver con textos', 'el menú ofrece ahora «Ver con textos»')
    menu_pick(page, 'lsView'); wait_list(page)
    check(view(page) == 'txt' and rows(page) == exp_rows, '«Ver con textos» regresa')
    # 4) errores
    ask(page, 'Juan 30')
    check('no existe' in page.inner_text('#jumpMsg') and title(page) == 'Juan 1:1-5 · Hechos 5:14', 'error «Juan 30»: avisa y la lista no cambia')
    ask(page, 'xyz 3'); check('No reconozco el libro' in page.inner_text('#jumpMsg') and page.input_value('#jump') == 'xyz 3', 'libro desconocido avisa')
    # 5) capítulos
    ask(page, 'Romanos 8'); wait_list(page); compact(page)
    tr = pas_truth([whole('Romanos 8')])
    check(title(page) == 'Romanos 8' and chips(page) == tot(tr), f'Romanos 8: {chips(page)} (esperadas {tot(tr)})')
    ask(page, 'Judas'); wait_list(page); compact(page)
    tr = pas_truth([whole('Judas 1')])
    check(title(page) == 'Judas' and chips(page) == tot(tr) and page.evaluate('location.hash') == '#judas', f'Judas completo ({chips(page)} de {tot(tr)})')
    # 6) filtros y orden (Isaías 53, compacta)
    ask(page, 'Isaías 53'); wait_list(page); compact(page)
    n_all = chips(page); tr53 = pas_truth([whole('Isaías 53')])
    check(n_all == tot(tr53), f'Isaías 53: {n_all} fichas')
    page.select_option('#lsort', 'relacion'); page.wait_for_timeout(500)
    seqs = page.evaluate("[...document.querySelectorAll('#listBody .ls-grp')].map(d => [...d.querySelectorAll('a.ls-ref')].map(a => [+a.dataset.k, +a.querySelector('small').textContent.replace(/,/g, '')]))")
    ok = all(all((x[0] > y[0]) or (x[0] == y[0] and x[1] >= y[1]) for x, y in zip(g, g[1:])) for g in seqs)
    check(ok and chips(page) == n_all, 'orden por relación: clase y luego votos')
    page.select_option('#lsort', 'votos'); page.wait_for_timeout(300)
    page.click('#fltBtn'); page.wait_for_timeout(200)
    check(page.is_visible('#fltBox') and page.is_visible('#kinds') and page.is_visible('#lsBook'), 'Filtros abre Relación y Libros')
    opts = page.evaluate("[...document.getElementById('lsBook').children].map(o => o.tagName === 'OPTGROUP' ? o.label : o.value)")
    check(opts == ['all', 'Testamentos', 'Secciones', 'Libros'], f'Libros: Toda la Biblia, Testamentos, Secciones y Libros {opts}')
    groups = {'g:at': (0, 38), 'g:nt': (39, 65), 'g:pent': (0, 4), 'g:poet': (17, 21), 'g:pmay': (22, 26), 'g:evan': (39, 42), 'g:pablo': (44, 56), 'g:gen': (57, 64)}
    allv = [t for x in tr53.values() for t in x]
    labels = page.evaluate("Object.fromEntries([...document.querySelectorAll('#lsBook option')].map(o => [o.value, o.textContent]))")
    good = True
    for key, (a_, z_) in groups.items():
        n = sum(1 for t in allv if a_ <= book_of(t[0]) <= z_)
        if n == 0:
            good = good and key not in labels; continue
        page.select_option('#lsBook', key); page.wait_for_timeout(250)
        got_n = chips(page)
        if got_n != n or f'({n})' not in labels.get(key, ''): good = False; print('   ', key, got_n, n, labels.get(key))
    check(good, 'cada sección filtra lo que debe y muestra su número')
    page.select_option('#lsBook', 'g:evan'); page.wait_for_timeout(300)
    check(fltlab(page) == 'Filtros (1)' and 'en los Evangelios' in page.inner_text('#lsSub'), f"sección activa: «{fltlab(page)}» y «{page.inner_text('#lsSub')}»")
    bopt = page.evaluate("document.querySelector('#lsBook optgroup[label=Libros] option').value")
    page.select_option('#lsBook', bopt); page.wait_for_timeout(300)
    bb = int(bopt[2:]); nb = sum(1 for t in allv if book_of(t[0]) == bb)
    check(chips(page) == nb and fltlab(page) == 'Filtros (1)', f'un libro ({BOOKS[bb][0]}): {chips(page)} de {nb}')
    page.select_option('#lsBook', 'g:poet'); page.wait_for_timeout(250)
    ask(page, 'Isaías 53:5'); wait_list(page)
    check(page.input_value('#lsBook') == 'g:poet' and 'en los libros poéticos' in page.inner_text('#lsSub'), 'la sección se conserva al buscar otro pasaje')
    page.select_option('#lsBook', page.evaluate("document.querySelector('#lsBook optgroup[label=Libros] option').value")); page.wait_for_timeout(250)
    ask(page, 'Isaías 53'); wait_list(page); compact(page)
    check(page.input_value('#lsBook') == 'all' and chips(page) == n_all, 'un libro suelto se quita al buscar otro pasaje')
    page.click('#kinds .chip[data-k="0"]'); page.wait_for_timeout(400)
    r = page.evaluate("[document.querySelectorAll('#listBody a.ls-ref').length, document.querySelectorAll('#listBody a.ls-ref .ls-k').length]")
    check(r[0] == r[1] and 0 < r[0] < n_all and fltlab(page) == 'Filtros (1)', f'sin «Temática»: {r} de {n_all}')
    page.click('#kinds .chip[data-k="0"]'); page.wait_for_timeout(400)
    check(chips(page) == n_all and fltlab(page) == 'Filtros', 'volver a mostrar «Temática»')
    page.evaluate("(()=>{const e=document.getElementById('votes'); e.value='7'; e.dispatchEvent(new Event('input',{bubbles:true}));})()"); page.wait_for_timeout(500)
    tr10 = pas_truth([whole('Isaías 53')], 10)
    check(chips(page) == tot(tr10) and '10 votos' in page.inner_text('#lsSub') and fltlab(page) == 'Filtros (1)', f'votos mínimos 10: {chips(page)} (esperadas {tot(tr10)})')
    page.evaluate("(()=>{const e=document.getElementById('votes'); e.value='2'; e.dispatchEvent(new Event('input',{bubbles:true}));})()"); page.wait_for_timeout(500)
    page.click('#kinds .linkbtn'); page.wait_for_timeout(400)
    check(page.evaluate("document.getElementById('fuentes').open"), '«¿Qué significa?» abre «Fuentes y método»')
    txt = page.inner_text('#fuentes')
    check('«↔ 1–12»' in txt and 'la lista con textos y la ventana de cada cita resaltan' in txt, 'el método explica la marca ↔ y el resaltado en la lista')
    page.keyboard.press('Escape'); page.wait_for_timeout(300)
    page.click('#fltBtn'); page.wait_for_timeout(150)
    # Expandir / Contraer todo
    opened = lambda: page.evaluate("[...document.querySelectorAll('#listBody .ls-grp')].map(d => !d.classList.contains('closed'))")
    menu_pick(page, 'lsClose')
    check(not any(opened()) and not page.is_visible('#lsMenu') and page.evaluate("[...document.querySelectorAll('#listBody .ls-tog')].every(t => t.getAttribute('aria-expanded') === 'false')"), 'Contraer todo cierra todos los versículos')
    page.select_option('#lsort', 'orden'); page.wait_for_timeout(400)
    check(not any(opened()), 'siguen cerrados al cambiar el orden')
    menu_pick(page, 'lsOpen')
    check(all(opened()), 'Expandir todo los vuelve a abrir')
    page.locator('#listBody .ls-tog').first.click(); page.wait_for_timeout(150)
    check(opened()[0] is False and all(opened()[1:]) and title(page) == 'Isaías 53', 'la flecha de un versículo lo contrae sin cambiar de pasaje')
    page.locator('#listBody .ls-tog').first.click(); page.wait_for_timeout(150)
    page.click('#lsMenuBtn'); page.wait_for_timeout(100); page.click('#lsTitle'); page.wait_for_timeout(150)
    check(not page.is_visible('#lsMenu'), 'clic fuera cierra el menú')
    page.focus('#lsMenuBtn'); page.keyboard.press('Enter'); page.wait_for_timeout(150)
    f1 = page.evaluate('document.activeElement.id'); page.keyboard.press('ArrowDown'); f2 = page.evaluate('document.activeElement.id')
    page.keyboard.press('ArrowUp'); page.keyboard.press('ArrowUp'); f3 = page.evaluate("(document.activeElement.id || document.activeElement.dataset.ver || document.activeElement.dataset.tam || '')")   # desde el primero, al último: «Las dos» (v44: tamaño y versión al final del menú)
    page.keyboard.press('Escape'); page.wait_for_timeout(100)
    check([f1, f2, f3] == ['lsShare', 'lsCopy', 'lsRep'] and not page.is_visible('#lsMenu') and page.evaluate('document.activeElement.id') == 'lsMenuBtn', f'teclado en el menú ({f1}, {f2}, {f3})')
    page.select_option('#lsort', 'votos'); page.wait_for_timeout(300)
    # 7) ventana de una ficha: «Ir a…» y «Volver»
    loc = page.locator('#listBody a.ls-ref').first; loc.scroll_into_view_if_needed(); loc.hover(); page.wait_for_timeout(700)
    r = page.evaluate("(() => { const t = document.getElementById('vtip'); return {shown: !t.hidden, coin: (t.querySelector('.vcoin') || {}).textContent || '', pos: (t.querySelector('.vpos') || {}).textContent || '', go: (t.querySelector('.vgo') || {}).textContent || ''}; })()")
    target = page.evaluate("document.querySelector('#listBody a.ls-ref').dataset.t")
    check(r['shown'] and r['coin'] and r['pos'].startswith('1 de ') and r['go'] == 'Ir a ' + target, f'ventana con clase, navegación y «Ir a {target}»')
    y0 = page.evaluate('scrollY')
    page.click('#vtip .vgo'); wait_list(page)
    check(title(page) == target and page.is_visible('#lsBack') and page.inner_text('#lsBack') == '← Isaías 53' and page.evaluate('history.state && history.state.cdb') == 1, f'«Ir a» abre {target} con «← Isaías 53»')
    page.click('#lsBack'); page.wait_for_timeout(300)
    check(title(page) == 'Isaías 53' and not page.is_visible('#lsBack') and abs(page.evaluate('scrollY') - y0) < 4 and view(page) == 'chips', f'«Volver» regresa a Isaías 53 en el mismo lugar ({y0} → {page.evaluate("scrollY")})')
    # 8) copiar lista
    page.mouse.move(5, 5); page.wait_for_timeout(300)
    menu_pick(page, 'lsCopy')
    check(page.inner_text('#lsMsg') == 'Lista copiada ✓', 'Copiar lista avisa')
    clip = page.evaluate('navigator.clipboard.readText()')
    check(clip.startswith('Isaías 53 · referencias cruzadas') and clip.count('\n  • ') == n_all, f'copiar: {clip.count(chr(10) + "  • ")} líneas (esperadas {n_all})')
    # 9) en la vista compacta, tocar un versículo lo abre con textos
    page.locator('#listBody a.ls-go').nth(3).click(); page.wait_for_timeout(300)   # v56: abre su hoja
    check(page.evaluate("document.getElementById('rdSheet').open") and page.inner_text('#rdsTitle') == 'Isaías 53:4', 'v56: tocar un versículo de la vista compacta abre su hoja')
    page.click('#rdsStudy'); wait_list(page)
    check(title(page) == 'Isaías 53:4' and view(page) == 'txt' and page.inner_text('#lsBack') == '← Isaías 53', 'clic en un versículo de la vista compacta lo abre con textos')
    # ir desde una fila, atrás y adelante del navegador
    first = page.evaluate("document.querySelector('#listBody a.lv-go').dataset.go")
    page.evaluate('window.scrollTo(0, 400)'); page.wait_for_timeout(150)
    kk = page.evaluate("[...document.querySelectorAll('#listBody a.lv-go')].findIndex(a => { const r = a.getBoundingClientRect(); return r.top > 200 && r.bottom < innerHeight - 20; })")
    first = page.evaluate(f"document.querySelectorAll('#listBody a.lv-go')[{kk}].dataset.go")
    bx = page.locator('#listBody a.lv-go').nth(kk).bounding_box()
    page.mouse.click(bx['x'] + 40, bx['y'] + 15); page.wait_for_timeout(300); page.click('#rdsStudy'); wait_list(page)   # v56: la hoja y «Ver sus conexiones»
    check(page.evaluate('scrollY') < 400 and title(page) == first and page.inner_text('#lsBack') == '← Isaías 53:4' and page.evaluate("document.getElementById('resCard').getBoundingClientRect().top") >= -1, f'clic en una fila abre {first} y sube a los resultados')
    page.go_back(); page.wait_for_timeout(400)
    check(title(page) == 'Isaías 53:4' and page.inner_text('#lsBack') == '← Isaías 53' and abs(page.evaluate('scrollY') - 400) < 4, 'atrás del navegador: Isaías 53:4, en el mismo lugar')
    page.go_forward(); page.wait_for_timeout(400)
    check(title(page) == first and page.inner_text('#lsBack') == '← Isaías 53:4', 'adelante del navegador: otra vez ' + first)
    page.go_back(); page.wait_for_timeout(300); page.go_back(); page.wait_for_timeout(400)
    check(title(page) == 'Isaías 53' and not page.is_visible('#lsBack'), 'atrás dos veces: Isaías 53')
    ask(page, 'Mateo 7:7'); wait_list(page)
    page.locator('#listBody a.lv-go').first.click(); page.wait_for_timeout(300); page.click('#rdsStudy'); wait_list(page)
    ask(page, 'Juan 1:1'); wait_list(page)
    check(not page.is_visible('#lsBack'), 'una búsqueda escrita empieza de nuevo (sin «Volver»)')
    # 10) mantener presionado con el ratón copia (y no navega)
    ask(page, 'Mateo 7:7'); wait_list(page)
    a = page.locator('#listBody a.lv-go').nth(2); a.scroll_into_view_if_needed(); bx = a.bounding_box()
    ref = page.evaluate("document.querySelectorAll('#listBody a.lv-go')[2].dataset.go")
    page.mouse.move(bx['x'] + 30, bx['y'] + 12); page.mouse.down(); page.wait_for_timeout(700); page.mouse.up(); page.wait_for_timeout(300)
    clip = page.evaluate('navigator.clipboard.readText()')
    check(title(page) == 'Mateo 7:7' and page.is_visible('#toast') and page.inner_text('#toast') == 'Copiado: ' + ref and clip.startswith(ref + ' — ') and clip.endswith('(RV1909)'), f'mantener presionado copia «{clip[:60]}…» sin navegar')
    page.wait_for_timeout(2300)
    check(not page.is_visible('#toast'), 'el aviso se va solo')
    page.select_option('#lsort', 'orden'); page.wait_for_timeout(400)
    tr = pas_truth([blk('Mateo 7', 7)]); allm = tr[V('Mateo 7', 7)]
    got = page.evaluate(ROWS_JS); top20 = sorted(allm, key=lambda t: (-t[2], t[0]))[:20]
    check(sorted(tuple(x) for x in got) == sorted(top20) and [x[0] for x in got] == sorted(x[0] for x in got), 'orden bíblico: las 20 más votadas, puestas en orden bíblico')
    page.select_option('#lsort', 'votos'); page.wait_for_timeout(300)
    page.screenshot(path=OUT + '/escritorio_mateo77.png')
    ctx.close()

    # 11) enlaces anteriores, cambio de enlace y memoria
    ctx, page = new(b, viewport={'width': 1200, 'height': 860})
    page.goto(BASE + '#pasajes/juan-1:1-5,hechos-5:14'); wait_list(page)
    check(title(page) == 'Juan 1:1-5 · Hechos 5:14' and page.evaluate('location.hash') == '#juan-1:1-5,hechos-5:14', 'enlace antiguo #pasajes/… funciona y se acorta')
    page.goto('about:blank'); page.goto(BASE + '#isaias-53/lista'); wait_list(page)
    check(title(page) == 'Isaías 53' and page.evaluate('location.hash') == '#isaias-53', 'enlace antiguo #isaias-53/lista abre Isaías 53')
    page.evaluate("location.hash = '#salmos-23'"); wait_list(page); page.wait_for_timeout(300)
    check(title(page) == 'Salmos 23' and page.input_value('#jump') == 'Salmos 23' and page.inner_text('#lsBack') == '← Isaías 53', 'cambiar el enlace a mano abre Salmos 23 (con «Volver»)')
    page.click('#lsBack'); page.wait_for_timeout(500)
    check(title(page) == 'Isaías 53', '«Volver» desde un enlace cambiado a mano')
    page.goto('about:blank'); page.goto(BASE); page.wait_for_selector('#listBody .rd-v', timeout=60000); page.wait_for_timeout(1000)
    check(title(page) == 'Isaías 53' and page.evaluate("document.body.classList.contains('rd-on')"), 'sin enlace, al volver a abrir (desde la v77): el último pasaje (Isaías 53), en Lectura')
    page.goto('about:blank'); page.goto(BASE + '#fuentes'); page.wait_for_timeout(1500)
    check(page.evaluate("document.getElementById('fuentes').open"), '#fuentes abre «Fuentes y método»')
    ctx.close()

    # búsqueda escrita al abrir: desde la v79 no espera a las conexiones (Lectura no las usa; Estudio dice «Cargando las conexiones…»)
    ctx, page = new(b, viewport={'width': 1200, 'height': 860})
    held = []
    ctx.route('**/data/refs.b64.txt', lambda r: held.append(r))
    page.goto(BASE, wait_until='domcontentloaded'); page.wait_for_selector('#jump')
    page.fill('#jump', 'rom 8:28'); page.press('#jump', 'Enter')
    page.wait_for_selector('#listBody .rd-v', timeout=60000)
    t1 = title(page)
    page.click('#modeSeg [data-mode="estudio"]'); page.wait_for_timeout(300)
    early = page.inner_text('#lsSub')
    for r in held: r.continue_()
    wait_list(page)
    check(t1 == 'Romanos 8:28' and early == 'Cargando las conexiones…' and title(page) == 'Romanos 8:28' and page.input_value('#jump') == 'Romanos 8:28', f'búsqueda al abrir: Lectura enseguida; Estudio espera a las conexiones («{t1}», «{early}»)')
    ctx.close()

    # 12) celular
    ctx, page = new(b, viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True, permissions=['clipboard-read', 'clipboard-write'])
    page.goto(BASE + '#mateo-7:7'); wait_list(page)
    sw = page.evaluate('document.scrollingElement.scrollWidth')
    check(sw <= 390, f'celular: sin desplazamiento horizontal ({sw}px)')
    jr = page.evaluate("(() => { const r = document.getElementById('jump').getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right), getComputedStyle(document.getElementById('jump')).fontSize]; })()")
    check(jr[1] - jr[0] > 250 and jr[2] == '16px', f'celular: buscador ancho y con letra de 16 px {jr}')
    top_rows = page.evaluate("document.querySelector('#listBody .lv-row').getBoundingClientRect().top")
    check(top_rows < 560, f'celular: la primera referencia empieza a {top_rows:.0f} px')
    page.screenshot(path=OUT + '/movil_mateo77.png')
    gl = page.evaluate("(() => { const a = document.querySelector('#listBody a.lv-go'), l = a.querySelector('.lv-ref').getBoundingClientRect(), t = a.querySelector('.lv-txt').getBoundingClientRect(); return [l.left, l.right, t.left, t.right]; })()")
    check(gl[1] <= gl[2] and gl[3] <= 390 and gl[2] - gl[0] < 90, f'celular: cita a la izquierda y texto a la derecha {[round(x) for x in gl]}')
    page.evaluate('window.scrollTo(0, 1500)'); page.wait_for_timeout(300)
    hd = page.evaluate("(() => { const h = document.querySelector('#listBody .lv-head').getBoundingClientRect(); return [h.top, h.bottom, getComputedStyle(document.querySelector('#listBody .lv-head')).position]; })()")
    check(abs(hd[0] - 50) < 1 and hd[2] == 'sticky', f'celular: el versículo se queda arriba al bajar, debajo de la barra {[round(hd[0]), round(hd[1]), hd[2]]}')
    page.screenshot(path=OUT + '/movil_fijo.png')
    # mantener pulsado (toque) copia
    cdp = ctx.new_cdp_session(page)
    a = page.locator('#listBody a.lv-go').nth(4); a.scroll_into_view_if_needed(); bx = a.bounding_box()
    ref = page.evaluate("document.querySelectorAll('#listBody a.lv-go')[4].dataset.go")
    x, y = bx['x'] + bx['width'] * 0.6, bx['y'] + 20
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
    page.wait_for_timeout(650)
    pressed = page.evaluate("document.querySelectorAll('#listBody a.lv-go')[4].classList.contains('pressed')")
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    page.wait_for_timeout(400)
    clip = page.evaluate('navigator.clipboard.readText()')
    check(pressed and title(page) == 'Mateo 7:7' and page.inner_text('#toast') == 'Copiado: ' + ref and clip.startswith(ref + ' — '), f'celular: mantener pulsado marca la fila y copia {ref} sin navegar')
    page.screenshot(path=OUT + '/movil_copiado.png')
    # tocar una fila lleva al pasaje
    a = page.locator('#listBody a.lv-go').nth(1); a.scroll_into_view_if_needed(); ref = page.evaluate("document.querySelectorAll('#listBody a.lv-go')[1].dataset.go")
    a.tap(); page.wait_for_timeout(400)
    check(page.evaluate("document.getElementById('rdSheet').open") and page.inner_text('#rdsTitle') == ref, f'v56: celular: tocar una fila abre su hoja ({ref})')
    page.tap('#rdsStudy'); wait_list(page)
    check(title(page) == ref and page.inner_text('#lsBack') == '← Mateo 7:7', f'celular: «Ver sus conexiones» abre {ref}')
    page.screenshot(path=OUT + '/movil_ir.png')
    page.tap('#lsBack'); page.wait_for_timeout(500)
    check(title(page) == 'Mateo 7:7', 'celular: «Volver»')
    # ⌄ con el dedo
    k = page.evaluate("[...document.querySelectorAll('#listBody .lv-row')].findIndex(li => li.classList.contains('trunc'))")
    ex = page.locator('#listBody .lv-row').nth(k).locator('.lv-exp'); ex.scroll_into_view_if_needed(); ex.tap(); page.wait_for_timeout(250)
    check(page.evaluate(f"document.querySelectorAll('#listBody .lv-row')[{k}].classList.contains('open')") and title(page) == 'Mateo 7:7', 'celular: tocar ⌄ expande el texto sin navegar')
    # capítulo: fichas, ventana y menú
    page.evaluate('window.scrollTo(0, 0)'); page.fill('#jump', 'Isaías 53'); page.press('#jump', 'Enter'); wait_list(page)
    page.tap('#lsMenuBtn'); page.wait_for_timeout(200); page.tap('#lsView'); wait_list(page)
    a = page.locator('#listBody a.ls-ref').nth(2); a.scroll_into_view_if_needed(); a.tap(); page.wait_for_timeout(500)
    check(page.evaluate("document.getElementById('rdSheet').open && document.getElementById('vtip').hidden") and page.inner_text('#rdsMeta').startswith('Conexión de Isaías 53:'), 'v56: celular: tocar una ficha abre su hoja (no la ventana)')
    page.screenshot(path=OUT + '/movil_ventana.png')
    page.tap('#rdsStudy'); wait_list(page)
    check(page.inner_text('#lsBack') == '← Isaías 53' and view(page) in ('txt', 'chips'), 'celular: «Ver sus conexiones» desde la hoja de una ficha')
    page.tap('#lsBack'); page.wait_for_timeout(500)
    page.evaluate('window.scrollTo(0, 0)'); page.wait_for_timeout(150)
    page.tap('#lsMenuBtn'); page.wait_for_timeout(250)
    mr = page.evaluate("(() => { const r = document.getElementById('lsMenu').getBoundingClientRect(); return [r.left, r.right]; })()")
    check(page.is_visible('#lsMenu') and mr[0] >= 0 and mr[1] <= 390, f'celular: el menú cabe en la pantalla {[round(x) for x in mr]}')
    page.screenshot(path=OUT + '/movil_menu.png')
    page.tap('#lsClose'); page.wait_for_timeout(250)
    check(not page.is_visible('#lsMenu') and page.evaluate("[...document.querySelectorAll('#listBody .ls-grp')].every(d => d.classList.contains('closed'))"), 'celular: Contraer todo')
    page.locator('#jump').scroll_into_view_if_needed(); page.fill('#jump', 'Isaías 53'); page.wait_for_timeout(100)
    pos = page.evaluate("(() => { const i = document.getElementById('jump').getBoundingClientRect(), x = document.getElementById('jumpClear').getBoundingClientRect(); return [i.left, i.right, i.top, i.bottom, x.left, x.right, x.top, x.bottom]; })()")
    check(pos[4] >= pos[0] and pos[5] <= pos[1] and pos[1] - pos[5] < 50, 'celular: la × está dentro del cuadro (a la izquierda de la lupa)')
    page.tap('#jumpClear'); page.wait_for_timeout(200)
    check(page.input_value('#jump') == '', 'celular: tocar la × borra el texto')
    ctx.close()
    ctx, page = new(b, viewport={'width': 412, 'height': 915}, device_scale_factor=2, has_touch=True, is_mobile=True, color_scheme='dark')
    page.goto(BASE + '#juan-3:16'); wait_list(page)
    page.screenshot(path=OUT + '/oscuro_movil.png')
    ctx.close()
    ctx, page = new(b, viewport={'width': 1440, 'height': 900}, color_scheme='dark')
    page.goto(BASE + '#juan-1:1-5,hechos-5:14'); wait_list(page)
    page.screenshot(path=OUT + '/oscuro.png')
    ctx.close()
    b.close()

print('\nerrores de página:', sorted(set(errs)) or 'ninguno')
print('FALLAS:', len(fails))
for f in fails: print('  -', f)
