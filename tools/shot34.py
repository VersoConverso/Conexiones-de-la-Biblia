"""v31: búsqueda de palabras en el mismo cuadro de búsqueda."""
from playwright.sync_api import sync_playwright
import sys, unicodedata; sys.path.insert(0, '.'); from fontpeek import ctx, wait, estudio
BASE = 'http://127.0.0.1:8765/index.html'
SH = '../shots28/'
fails, errs = [], []
def check(c, m):
    print(('OK   ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
def norm(s): return ''.join(ch for ch in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(ch))
def ask(pg, q): pg.fill('#jump', q); pg.press('#jump', 'Enter'); pg.wait_for_timeout(600)
RES = """() => ({ title: document.getElementById('lsTitle').textContent, sub: document.getElementById('lsSub').textContent,
  msg: document.getElementById('jumpMsg').textContent, hash: decodeURIComponent(location.hash),
  refs: [...document.querySelectorAll('#listBody .sr-row a.lv-go')].map(a => a.dataset.go),
  texts: [...document.querySelectorAll('#listBody .sr-row .lv-txt')].map(t => t.textContent),
  marks: [...document.querySelectorAll('#listBody .sr-row mark.hl')].map(m => m.textContent),
  menu: getComputedStyle(document.getElementById('lsMenuBtn')).display, arrows: !document.getElementById('chNav').hidden,
  note: (document.querySelector('#listBody .sr-note') || {}).textContent || '' })"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    c = ctx(b, viewport={'width': 412, 'height': 860}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE); estudio(pg)
    check('una palabra' in pg.get_attribute('#jump', 'placeholder'), f"el cuadro avisa que se puede buscar con palabras: «{pg.get_attribute('#jump', 'placeholder')}»")
    ask(pg, 'no os congojéis')
    r = pg.evaluate(RES)
    ok_words = all(all((' ' + w) in (' ' + ' '.join(__import__('re').findall('[a-z0-9]+', norm(t))) + ' ') for w in ['no', 'os', 'congojeis']) for t in r['texts'])
    check(r['title'] == '«no os congojéis»' and r['refs'][:3] == ['Mateo 6:25', 'Mateo 6:31', 'Mateo 6:34'] and ok_words and r['hash'] == '#buscar=no os congojéis',
          f"«no os congojéis»: {r['refs']} ({r['sub']})")
    vis = pg.evaluate("[...document.querySelectorAll('#lsMenu [role=menuitem]')].filter(b => !b.hidden).map(b => b.id)")
    check(r['menu'] != 'none' and vis == ['lsShare', 'lsRep'] and not r['arrows'], f'en la búsqueda de palabras el menú ⋮ trae «Compartir» y «Reportar un error» (v50; v82: sin «Lo tuyo») y no hay flechas ({vis})')
    check('congojéis' in r['marks'] and 'no' not in [m.lower() for m in r['marks']], f"resalta las palabras buscadas, no «no» ni «os» {sorted(set(r['marks']))}")
    ask(pg, 'no os congojeis')
    r2 = pg.evaluate(RES)
    check(r2['refs'] == r['refs'], 'sin acentos encuentra lo mismo')
    ask(pg, 'PORQUE DE TAL MANERA AMO DIOS AL MUNDO')
    r = pg.evaluate(RES)
    check(r['refs'][:1] == ['Juan 3:16'], f"la frase completa (en mayúsculas y sin acentos) lleva a Juan 3:16 {r['refs'][:3]}")
    ask(pg, 'Jehová es mi pastor')
    r = pg.evaluate(RES)
    check(r['refs'][:1] == ['Salmos 23:1'], f"«Jehová es mi pastor»: primero Salmos 23:1 {r['refs'][:3]}")
    pg.screenshot(path=SH + 'v31_buscar_m.png')
    # tocar un resultado abre el versículo; «Volver» regresa a la búsqueda en el mismo lugar
    pg.evaluate("window.scrollTo(0, 300)"); pg.wait_for_timeout(150)
    y0 = pg.evaluate('scrollY')
    pg.locator('#listBody .sr-row a.lv-go').first.click(); pg.wait_for_timeout(300); pg.click('#rdsStudy'); wait(pg)   # v56: su hoja → «Ver sus conexiones»
    check(pg.inner_text('#lsTitle') == 'Salmos 23:1' and pg.evaluate("document.querySelectorAll('#listBody .lv-row').length") > 0
          and pg.inner_text('#lsBack') == '← «Jehová es mi pastor»', f"tocar un resultado abre Salmos 23:1 con sus referencias ({pg.inner_text('#lsBack')})")
    pg.click('#lsBack'); pg.wait_for_timeout(900)
    r = pg.evaluate(RES)
    check(r['title'] == '«Jehová es mi pastor»' and r['refs'][:1] == ['Salmos 23:1'] and abs(pg.evaluate('scrollY') - y0) < 4 and pg.input_value('#jump') == 'Jehová es mi pastor',
          f"«Volver» regresa a la búsqueda en el mismo lugar ({y0} → {pg.evaluate('scrollY')})")
    # un nombre de libro sigue siendo cita; entre comillas se busca la palabra
    ask(pg, 'Judas')
    check(pg.inner_text('#lsTitle') == 'Judas' and pg.evaluate("location.hash") == '#judas', '«Judas» sigue abriendo la carta de Judas')
    ask(pg, 'Romanos')
    m = pg.inner_text('#jumpMsg')
    check('Falta el capítulo' in m and 'entre comillas' in m, f'«Romanos» pide el capítulo y explica las comillas: {m}')
    ask(pg, '"Judas"')
    r = pg.evaluate(RES)
    check(r['title'] == '«Judas»' and len(r['refs']) > 10 and all('judas' in norm(t) for t in r['texts']), f"entre comillas busca la palabra: {len(r['refs'])} versículos")
    # muchas, ninguna y casi todas
    ask(pg, 'dios')
    r = pg.evaluate(RES)
    check(len(r['refs']) == 50 and 'se ven los primeros 50' in r['sub'] and 'más' in r['note'], f"«dios»: {r['sub']} · {r['note']}")
    ask(pg, 'xyzzy')
    r = pg.evaluate(RES)
    check(not r['refs'] and 'Ningún versículo' in r['sub'] and 'Reina-Valera 1909' in r['note'], f"sin resultados: {r['sub']} · {r['note']}")
    ask(pg, 'amó Dios al mundo pecador')
    r = pg.evaluate(RES)
    check(r['refs'][:1] == ['Juan 3:16'] and 'algunas' in r['sub'], f"algunas de las palabras: {r['sub']} {r['refs'][:3]}")
    ask(pg, 'no temas porque yo estoy contigo')
    r = pg.evaluate(RES)
    check(not r['refs'] or all(x in r['refs'][:8] for x in ['Isaías 43:5', 'Jeremías 15:20']), f"frase recordada de otra versión: {r['refs'][:6]}")
    ask(pg, 'el señor es mi pastor')
    r = pg.evaluate(RES)
    check(r['refs'][:1] == ['Salmos 23:1'], f"«el señor es mi pastor» (la RV1909 dice «Jehová»): primero Salmos 23:1 {r['refs'][:3]}")
    ask(pg, 'no os preocupéis por vuestra vida')
    r = pg.evaluate(RES)
    check('No aparece en la Reina-Valera 1909: «preocupéis»' in pg.inner_text('#listBody') and 'Mateo 6:25' in r['refs'][:3], f"avisa la palabra que no está en la RV1909 y aun así halla Mateo 6:25 {r['refs'][:4]}")
    ask(pg, 'Jehová es mi pastor')
    tier = pg.evaluate("[...document.querySelectorAll('#listBody .sr-tier')].map(t => t.textContent)")
    r = pg.evaluate(RES)
    check(tier == ['Otros con algunas de las palabras'] and r['refs'][0] == 'Salmos 23:1' and len(r['refs']) > 5, f"con pocos resultados completos, abajo siguen otros parecidos ({len(r['refs'])})")
    ask(pg, 'pastoreses')
    r = pg.evaluate(RES)
    check(len(r['refs']) > 5 and 'parecidas' in r['sub'], f"una palabra con plural de más halla la normal: {r['sub']}")
    ask(pg, 'santo santo santo')
    r = pg.evaluate(RES)
    check(r['refs'][:2] == ['Isaías 6:3', 'Apocalipsis 4:8'] and 'más parecidos' in r['sub'], f"«santo santo santo»: {r['refs'][:2]} · {r['sub']}")
    ask(pg, 'paz')
    r = pg.evaluate(RES)
    check(all(__import__('re').search(r'(^|[^a-z])paz([^a-z]|$)', norm(t)) for t in r['texts']), 'las palabras cortas solo cuentan completas («paz» no halla «pazguato»)')
    ask(pg, 'amó Dios al mundo pecador')
    r = pg.evaluate(RES)
    # cambiar el orden o los filtros no la desarma
    pg.select_option('#lsort', 'orden'); pg.wait_for_timeout(400)
    r2 = pg.evaluate(RES)
    check(r2['refs'] == r['refs'] and r2['title'] == r['title'], 'cambiar «Ordenar» deja la búsqueda igual')
    pg.select_option('#lsort', 'votos'); pg.wait_for_timeout(300)
    # una cita normal sigue funcionando y vuelve el menú
    ask(pg, 'Juan 3:16'); wait(pg)
    check(pg.inner_text('#lsTitle') == 'Juan 3:16' and pg.evaluate("getComputedStyle(document.getElementById('lsMenuBtn')).display") != 'none', 'una cita normal sigue igual y vuelve el menú ⋮')
    # enlace directo a una búsqueda
    pg.goto(BASE + '#buscar=' + 'el%20se%C3%B1or%20es%20mi%20pastor'); pg.reload(); pg.wait_for_timeout(2500)
    r = pg.evaluate(RES)
    check(r['title'] == '«el señor es mi pastor»' and pg.input_value('#jump') == 'el señor es mi pastor', f"un enlace #buscar= abre la búsqueda: {r['title']} · {r['sub']}")
    sw = pg.evaluate('document.scrollingElement.scrollWidth')
    check(sw <= 412, f'sin desbordes ({sw})')
    # mantener pulsado copia el versículo
    ask(pg, 'Jehová es mi pastor')
    box = pg.locator('#listBody .sr-row a.lv-go').first.bounding_box()
    cdp = c.new_cdp_session(pg)
    x, y = box['x'] + box['width'] / 2, box['y'] + 20
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]}); pg.wait_for_timeout(650)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); pg.wait_for_timeout(300)
    toast = pg.evaluate("(document.querySelector('.toast') || {}).textContent || ''")
    check(toast.startswith('Copiado: Salmos 23:1') or 'copiar' in toast, f'mantener pulsado copia el versículo («{toast}»)')
    check(pg.inner_text('#lsTitle') == '«Jehová es mi pastor»', 'y no abre el versículo')
    # tiempo: con el procesador 4× más lento
    cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
    pg.goto(BASE); pg.reload(); estudio(pg)
    t = pg.evaluate("""async () => { const go = (q) => { document.getElementById('jump').value = q; document.getElementById('jumpGo').click(); };
      let t0 = performance.now(); go('no os congojéis'); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); const a = performance.now() - t0;
      t0 = performance.now(); go('dios'); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); const b = performance.now() - t0;
      return [Math.round(a), Math.round(b)]; }""")
    check(t[0] < 2000 and t[1] < 800, f'tiempo con el procesador 4× más lento: primera búsqueda {t[0]} ms, siguiente {t[1]} ms')
    cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
    c.close()
    c = ctx(b, viewport={'width': 1280, 'height': 860})
    pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE + '#buscar=no%20os%20congoj%C3%A9is'); pg.wait_for_timeout(2500)
    r = pg.evaluate(RES)
    check(r['refs'][:3] == ['Mateo 6:25', 'Mateo 6:31', 'Mateo 6:34'], 'computadora: el enlace de búsqueda funciona')
    pg.screenshot(path=SH + 'v31_buscar_d.png', clip={'x': 0, 'y': 0, 'width': 1280, 'height': 860})
    c.close()
    b.close()
print('errores de página:', errs or 'ninguno'); print('FALLAS:', len(fails))
