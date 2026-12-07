"""v39: en la concordancia (número Strong) va resaltada la palabra española que traduce la original, en la RV1909 y la BES."""
import sys, re, json
sys.path.insert(0, '.')
from fontpeek import ctx
from fontpeek import cfg_open, cfg_close, set_ver, set_size, set_wj, cur_ver, cur_size   # v84: la configuración (el engrane de abajo)
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots40/'
D = '../build/data'
import os; os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:300] if info else ''))
    if not cond: fails.append(name)
TOK = re.compile(r'[^\W_]+')
TXT = {k: open(f'{D}/{f}.txt', encoding='utf-8').read().split('\n') for k, f in (('rv', 'rv1909'), ('bes', 'bes'))}
LEX = {t: json.load(open(f'{D}/orig/lex{t}.json', encoding='utf-8')) for t in 'HG'}
CONC = {t: open(f'{D}/orig/conc{t}.txt', encoding='utf-8').read().split('\n') for t in 'HG'}
def row_start(lines, v):
    while v > 0 and not lines[v] and True: v -= 1
    return v
def expected(strong, ver):
    """palabras resaltadas que deberían verse, por fila (según los archivos de datos y la misma cuenta de palabras)"""
    t = strong[0]; bi = [b[0] for b in LEX[t]['base']].index(strong)
    al = open(f'{D}/orig/al{t}-{ver}.txt', encoding='utf-8').read().split('\n')[bi].split(',')
    lines = TXT[ver]; acc = 0; out = {}
    for d, e in zip(CONC[t][bi].split(','), al):
        acc += int(d, 36)
        if not e: continue
        r = row_start(lines, acc); toks = TOK.findall(lines[r])
        out.setdefault(r, set()).update(toks[int(x, 36)] for x in e.split('.'))
    return out
def wait_rows(p, marks=True):
    p.wait_for_selector('#listBody .sr-list .sr-row', timeout=60000)
    if marks: p.wait_for_function("!!document.querySelector('#listBody .sr-list .lv-txt mark.hl')", timeout=60000)
    p.wait_for_timeout(400)
def dom_marks(p):
    return p.evaluate("""[...document.querySelectorAll('#listBody .sr-list .lv-txt[data-k]')].map(t =>
      [+t.dataset.k, [...t.querySelectorAll('mark.hl')].map(m => m.textContent)])""")
def compare(p, strong, ver, label):
    exp = expected(strong, ver); got = dom_marks(p)
    bad = []
    for k, ms in got:
        words = {w for m in ms for w in m.split()}
        if words != exp.get(k, set()): bad.append((k, sorted(words), sorted(exp.get(k, set()))))
    n = sum(1 for _, ms in got if ms)
    check(f'{label}: resaltado igual al de los datos ({n} de {len(got)} filas con resaltado)', not bad and n > 0, bad[:3])
    return got
def pick(p, ver):
    set_ver(p, ver); p.wait_for_timeout(1100)          # v84: la versión está en la configuración (el engrane de abajo)

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    c = ctx(b, viewport={'width': 412, 'height': 915}, device_scale_factor=2, is_mobile=True, has_touch=True)
    p = c.new_page()
    errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    reqs = []
    p.on('request', lambda r: reqs.append(r.url.split('/')[-1]) if '/data/orig/al' in r.url else None)

    # --- H160 en la RV1909 ---
    p.goto(base + '#palabra=H160'); wait_rows(p)
    check('se pide solo la alineación del hebreo en la RV1909', reqs == ['alH-rv.txt'], reqs)
    got = compare(p, 'H160', 'rv', 'H160 RV1909')
    row = dict(got).get(8048)
    check('2 Samuel 1:26: los dos «amor»', row == ['amor', 'amor'], row)
    note = p.inner_text('#listBody .sr-note')
    check('la nota explica el resaltado', 'Va resaltada la traducción de la RV1909' in note and 'automáticamente' in note, note)
    p.screenshot(path=OUT + 'h160_movil.png', clip={'x': 0, 'y': 0, 'width': 412, 'height': 915})
    bg = p.evaluate("getComputedStyle(document.querySelector('#listBody .lv-txt mark.hl')).backgroundImage")
    check('mismo estilo que el resaltado de la búsqueda', 'gradient' in bg, bg)

    # --- varias palabras seguidas: un solo resaltado ---
    t = 'H'; al = open(f'{D}/orig/alH-rv.txt', encoding='utf-8').read().split('\n'); found = None
    for bi, line in enumerate(al):
        for e in line.split(','):
            js = [int(x, 36) for x in e.split('.')] if e else []
            if len(js) == 2 and js[1] == js[0] + 1: found = LEX['H']['base'][bi][0]; break
        if found and LEX['H']['base'][bi][1] < 60: break
        found = None
    p.goto(base + '#palabra=' + found); wait_rows(p)
    compare(p, found, 'rv', found + ' RV1909')
    multi = p.evaluate("[...document.querySelectorAll('#listBody .lv-txt mark.hl')].map(m => m.textContent).filter(t => / /.test(t))")
    check(f'{found}: palabras seguidas en un solo resaltado', len(multi) > 0, multi[:5])

    # --- griego, «Ver más» y artículos ---
    p.goto(base + '#palabra=G26'); wait_rows(p)
    got = compare(p, 'G26', 'rv', 'G26 RV1909')
    ws = {w for _, ms in got for w in ms}
    check('G26: «amor» y «caridad»', {'amor', 'caridad'} <= {w.lower() for w in ws}, ws)
    p.goto(base + '#palabra=H3068'); wait_rows(p)
    n0 = p.evaluate("document.querySelectorAll('#listBody .sr-row').length")
    p.click('#listBody .wd-more'); p.wait_for_timeout(500)
    n1 = p.evaluate("document.querySelectorAll('#listBody .sr-row').length")
    late = p.evaluate("[...document.querySelectorAll('#listBody .sr-row')].slice(50).filter(r => r.querySelector('mark.hl')).length")
    check('«Ver más»: las filas nuevas también llevan resaltado', n1 == n0 + 50 and late >= 45, (n0, n1, late))
    compare(p, 'H3068', 'rv', 'H3068 RV1909 (100 filas)')
    p.goto(base + '#palabra=G3588'); wait_rows(p)
    compare(p, 'G3588', 'rv', 'G3588 (artículo) RV1909')

    # --- Español Sencillo y «Las dos» ---
    p.goto(base + '#palabra=H3068'); wait_rows(p)
    reqs.clear(); pick(p, 'bes'); wait_rows(p)
    p.wait_for_function("document.querySelector('#listBody .sr-note').textContent.includes('la BES')", timeout=20000)
    p.wait_for_function("[...document.querySelectorAll('#listBody .lv-txt mark.hl')].some(m => m.textContent === 'Señor')", timeout=30000)
    check('BES: se pide su alineación', reqs == ['alH-bes.txt'], reqs)
    got = compare(p, 'H3068', 'bes', 'H3068 BES')
    p.screenshot(path=OUT + 'h3068_bes.png', clip={'x': 0, 'y': 0, 'width': 412, 'height': 915})
    p.goto(base + '#palabra=G4102'); wait_rows(p)
    compare(p, 'G4102', 'bes', 'G4102 BES')
    pick(p, 'ambas'); wait_rows(p)
    p.wait_for_function("[...document.querySelectorAll('#listBody .lv-txt mark.hl')].length > 5 && document.querySelector('#listBody .sr-note').textContent.includes('la RV1909')", timeout=30000)
    compare(p, 'G4102', 'rv', 'G4102 «Las dos» (texto de la RV1909)')
    pick(p, 'rv'); wait_rows(p)
    check('sin errores en la consola', not errs, errs)

    # --- sin alineación (falla la descarga) o con datos de otra edición: la lista queda igual, sin resaltar ---
    c2 = ctx(b, viewport={'width': 412, 'height': 915}, device_scale_factor=2, is_mobile=True, has_touch=True)
    c2.route('**/data/orig/al*', lambda r: r.abort())
    p2 = c2.new_page(); e2 = []
    p2.on('pageerror', lambda e: e2.append(str(e)))
    p2.goto(base + '#palabra=H160'); wait_rows(p2, marks=False); p2.wait_for_timeout(1500)
    n = p2.evaluate("[document.querySelectorAll('#listBody .sr-row').length, document.querySelectorAll('#listBody mark.hl').length, document.getElementById('lsSub').textContent]")
    check('si falla la descarga: lista completa, sin resaltar y sin aviso de error', n[0] == 35 and n[1] == 0 and 'No se pudo' not in n[2] and not e2, n)
    c3 = ctx(b, viewport={'width': 412, 'height': 915}, device_scale_factor=2, is_mobile=True, has_touch=True)
    c3.route('**/data/orig/alH-rv.txt', lambda r: r.fulfill(status=200, content_type='text/plain', body='\n'.join(['1'] * 8513)))
    p3 = c3.new_page()
    p3.goto(base + '#palabra=H160'); wait_rows(p3, marks=False); p3.wait_for_timeout(1500)
    n = p3.evaluate("document.querySelectorAll('#listBody mark.hl').length")
    check('datos de otra edición: no se resalta nada', n == 0, n)

    # --- escritorio ---
    c4 = ctx(b, viewport={'width': 1280, 'height': 900})
    p4 = c4.new_page()
    p4.goto(base + '#palabra=G26'); wait_rows(p4)
    p4.screenshot(path=OUT + 'g26_escritorio.png')
    b.close()
print('FALLAS:', fails if fails else 'ninguna')
