"""v35: contadores de «Relación», «Quitar filtros», capítulo completo, búsquedas recientes, consejos de versión nueva,
compartir por WhatsApp y avanzar en el historial."""
from playwright.sync_api import sync_playwright
import sys, urllib.parse; sys.path.insert(0, '.'); from fontpeek import ctx, wait, estudio
BASE = 'http://127.0.0.1:8765/index.html'
SH = '../shots28/'
fails, errs = [], []
def check(c, m):
    print(('OK   ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
def ask(pg, q, lista=True):
    pg.fill('#jump', q); pg.press('#jump', 'Enter')
    if lista: wait(pg)
    pg.wait_for_timeout(400)
title = lambda pg: pg.inner_text('#lsTitle')
def menu(pg, item):
    pg.click('#lsMenuBtn'); pg.wait_for_timeout(120); pg.click('#' + item); pg.wait_for_timeout(300)
def nrefs(pg): return pg.evaluate("document.querySelectorAll('#listBody a.lv-go, #listBody a.ls-ref').length")
CHIPS = "[...document.querySelectorAll('#kinds .chip')].map(b => [b.dataset.k, b.getAttribute('aria-pressed'), +b.querySelector('.n').textContent.replace(/,/g, '')])"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    c = ctx(b, viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, permissions=['clipboard-read', 'clipboard-write'])
    pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE); estudio(pg)
    check(pg.is_hidden('#news'), 'quien ya vio esta versión no ve los consejos')

    # 1) números de «Relación» con el libro elegido
    ask(pg, 'Daniel 7:25')
    pg.click('#fltBtn'); pg.wait_for_timeout(150)
    opt = [o for o in pg.evaluate("[...document.getElementById('lsBook').options].map(o => [o.value, o.text])") if 'mayores' in o[1].lower()][0]
    pg.select_option('#lsBook', opt[0]); pg.wait_for_timeout(400)
    ch = pg.evaluate(CHIPS); n = nrefs(pg)
    check(sum(x[2] for x in ch) == n and n > 0, f'con «Profetas mayores», los números de «Relación» suman lo que se ve ({[x[2] for x in ch]} → {n})')
    pg.locator('#kinds .chip[data-k="0"]').click(); pg.wait_for_timeout(400)       # sin temáticas
    ch2 = pg.evaluate(CHIPS); n2 = nrefs(pg)
    check([x[2] for x in ch2] == [x[2] for x in ch] and n2 == sum(x[2] for x in ch2 if x[0] != '0'), f'al ocultar una relación, los números no cambian y la lista coincide ({n2})')

    # 2) «Quitar filtros»
    pg.evaluate("() => { const r = document.getElementById('votes'); r.value = 4; r.dispatchEvent(new Event('input', {bubbles: true})); }"); pg.wait_for_timeout(400)
    sub = pg.inner_text('#lsSub')
    check('Quitar filtros' in sub and pg.is_visible('#fltReset') and pg.evaluate("document.querySelector('#fltBtn .flt-n').textContent") == '(3)', f'con filtros activos: «Quitar filtros» en el panel y en la descripción ({sub[-60:]!r})')
    pg.screenshot(path=SH + 'v35_filtros.png')
    pg.click('#fltReset'); pg.wait_for_timeout(400)
    st = pg.evaluate("[document.getElementById('votes').value, document.getElementById('lsBook').value, [...document.querySelectorAll('#kinds .chip')].every(b => b.getAttribute('aria-pressed') === 'true'), document.getElementById('fltBtn').textContent, document.getElementById('lsSub').textContent, document.getElementById('fltFoot').hidden, document.activeElement.id]")
    check(st[:4] == ['2', 'all', True, 'Filtros'] and 'Quitar filtros' not in st[4] and st[5] and st[6] == 'fltBtn', f'«Quitar filtros» deja votos, relación y libros como al abrir ({st[4][:50]}…)')
    pg.select_option('#lsBook', 'g:at'); pg.wait_for_timeout(300)
    pg.locator('#lsSub .linkbtn').click(); pg.wait_for_timeout(300)
    check(pg.input_value('#lsBook') == 'all' and 'Quitar filtros' not in pg.inner_text('#lsSub'), 'el enlace de la descripción también los quita')
    pg.click('#fltBtn'); pg.wait_for_timeout(150)

    # 3) capítulo completo
    ask(pg, 'Daniel 7:25')
    lab = pg.evaluate("document.querySelector('#lsChap span').textContent")
    check(lab == 'Ver Daniel 7 completo' and not pg.evaluate("document.getElementById('lsChap').hidden"), f'el menú ofrece «{lab}»')
    menu(pg, 'lsChap'); wait(pg); pg.wait_for_timeout(400)
    top = pg.evaluate("(() => { const g = document.querySelector('#listBody .ls-grp[data-v]'); const t = [...document.querySelectorAll('#listBody .ls-grp')].find(x => x.querySelector('.lv-hr') && x.querySelector('.lv-hr').textContent === 'Daniel 7:25'); return t ? Math.round(t.getBoundingClientRect().top) : null; })()")
    check(title(pg) == 'Daniel 7' and pg.inner_text('#lsBack') == '← Daniel 7:25' and top is not None and -2 <= top <= 60, f'abre Daniel 7 y se queda en el versículo 25 (a {top} px de arriba)')
    pg.screenshot(path=SH + 'v35_capitulo.png')
    check(pg.evaluate("document.getElementById('lsChap').hidden"), 'en el capítulo entero la opción no aparece')
    pg.click('#lsBack'); pg.wait_for_timeout(900)
    check(title(pg) == 'Daniel 7:25', '«←» regresa al versículo')
    ask(pg, 'Judas 1:3')
    check(pg.evaluate("document.querySelector('#lsChap span').textContent") == 'Ver Judas completo', 'en libros de un capítulo dice «Ver Judas completo»')
    ask(pg, 'Juan 3:16; Romanos 5:8')
    check(pg.evaluate("document.getElementById('lsChap').hidden"), 'con pasajes de varios capítulos no aparece')

    # 7) avanzar en el historial
    ask(pg, 'Daniel 7:25')
    first = pg.evaluate("document.querySelector('#listBody a.lv-go').dataset.go")
    pg.locator('#listBody a.lv-go').first.click(); pg.wait_for_timeout(300); pg.click('#rdsStudy'); wait(pg); pg.wait_for_timeout(400)   # v56
    pg.evaluate("window.scrollTo(0, 420)"); pg.wait_for_timeout(200); y0 = pg.evaluate('scrollY')
    check(title(pg) == first and pg.inner_text('#lsBack') == '← Daniel 7:25' and pg.is_hidden('#lsFwd'), f'tocar una referencia abre {first}; aún no hay «→»')
    pg.evaluate("document.getElementById('lsBack').click()"); pg.wait_for_timeout(900)   # sin mover la pantalla antes (como el gesto de atrás del teléfono)
    fw = pg.inner_text('#lsFwd') if pg.is_visible('#lsFwd') else ''
    check(title(pg) == 'Daniel 7:25' and fw == first + ' →', f'al volver aparece «{fw}»')
    pg.screenshot(path=SH + 'v35_historial.png', clip={'x': 0, 'y': 0, 'width': 390, 'height': 844})
    pg.evaluate("document.getElementById('lsFwd').click()"); pg.wait_for_timeout(900)
    y1 = pg.evaluate('scrollY')
    check(title(pg) == first and pg.inner_text('#lsBack') == '← Daniel 7:25' and pg.is_hidden('#lsFwd') and abs(y1 - y0) < 4, f'«→» regresa a {first} en el mismo lugar ({y0} → {y1})')
    pg.click('#lsBack'); pg.wait_for_timeout(900)
    pg.go_forward(); pg.wait_for_timeout(1000)
    check(title(pg) == first and pg.is_hidden('#lsFwd'), 'también con el botón «adelante» del navegador')
    pg.go_back(); pg.wait_for_timeout(1000)
    check(title(pg) == 'Daniel 7:25' and pg.is_visible('#lsFwd'), 'y con «atrás» del navegador vuelve a aparecer «→»')
    second = pg.evaluate("document.querySelectorAll('#listBody a.lv-go')[1].dataset.go")
    pg.locator('#listBody a.lv-go').nth(1).click(); pg.wait_for_timeout(300); pg.click('#rdsStudy'); wait(pg); pg.wait_for_timeout(400)   # v56
    check(title(pg) == second and pg.is_hidden('#lsFwd'), 'ir a otra referencia borra lo que había adelante')
    pg.click('#lsBack'); pg.wait_for_timeout(900)
    ask(pg, 'Juan 3:16')
    check(pg.is_hidden('#lsBack') and pg.is_hidden('#lsFwd'), 'una búsqueda nueva empieza sin atrás ni adelante')

    # 6) compartir con las apps del teléfono
    STUB = """(mode) => { window.__sh = window.__sh || [];
      const v = mode === 'none' ? undefined : mode === 'ok' ? async (d) => { window.__sh.push(d); } : async () => { throw new DOMException('x', mode); };
      Object.defineProperty(navigator, 'share', { configurable: true, value: v });
      Object.defineProperty(navigator, 'canShare', { configurable: true, value: mode === 'none' ? undefined : () => true }); }"""
    pg.evaluate(STUB, 'ok')
    ask(pg, 'Daniel 7:25'); lab = pg.evaluate("document.querySelector('#lsShare span').textContent"); menu(pg, 'lsShare')
    d = pg.evaluate('window.__sh[0] || {}'); msg = d.get('text', '')
    check(lab == 'Compartir' and d.get('title') == 'Daniel 7:25 · Conexiones de la Biblia' and msg.startswith('Daniel 7:25 (RV1909)\nY hablará palabras contra el Altísimo') and '*' not in msg
          and 'Apocalipsis 12:14' in msg.split('Conexiones: ')[1] and msg.rstrip().endswith('https://versoconverso.github.io/Conexiones-de-la-Biblia/#daniel-7:25/estudio'),   # v84: el enlace dice el modo
          'Compartir abre el menú del teléfono con el pasaje, su texto, las conexiones y el enlace (sin asteriscos)\n' + msg)
    ask(pg, 'no os congojéis', lista=False)
    vis = pg.evaluate("[...document.querySelectorAll('#lsMenu [role=menuitem]')].filter(b => !b.hidden).map(b => b.id)")
    menu(pg, 'lsShare')
    d = pg.evaluate('window.__sh[1] || {}'); msg = d.get('text', '')
    check(vis == ['lsShare', 'lsRep'] and d.get('title') == '«no os congojéis» · Conexiones de la Biblia' and msg.startswith('«no os congojéis» — 3 versículos en la Reina-Valera 1909:\nMateo 6:25 · Mateo 6:31 · Mateo 6:34') and '#buscar=no%20os%20congoj%C3%A9is' in msg,
          'Compartir desde la búsqueda de palabras\n' + msg)
    pg.evaluate(STUB, 'AbortError')
    ask(pg, 'Juan 3:16'); pg.evaluate("document.getElementById('toast').textContent = ''"); menu(pg, 'lsShare'); pg.wait_for_timeout(300)
    check(pg.evaluate("document.getElementById('toast').textContent") == '', 'si cierra el menú de compartir sin elegir, no pasa nada')
    pg.evaluate(STUB, 'NotAllowedError')
    ask(pg, 'Romanos 5:8'); menu(pg, 'lsShare'); pg.wait_for_timeout(300)
    t1 = pg.inner_text('#toast'); clip = pg.evaluate('navigator.clipboard.readText()')
    check('copiado' in t1 and clip.startswith('Romanos 5:8 (RV1909)'), f'si el navegador no deja compartir, copia el mensaje («{t1}»)')
    pg.evaluate(STUB, 'none')
    ask(pg, 'Salmos 23:1'); menu(pg, 'lsShare'); pg.wait_for_timeout(300)
    t1 = pg.inner_text('#toast'); clip = pg.evaluate('navigator.clipboard.readText()')
    check('copiado' in t1 and clip.startswith('Salmos 23:1 (RV1909)'), f'sin menú de compartir (computadora), copia el mensaje («{t1}»)')

    # 4) búsquedas recientes
    pg.click('#jumpClear'); pg.wait_for_timeout(300)
    rc = pg.evaluate("[...document.querySelectorAll('#recent .rc-go')].map(b => b.textContent)")
    check(pg.is_visible('#recent') and rc[:5] == ['Salmos 23:1', 'Romanos 5:8', 'Juan 3:16', '«no os congojéis»', 'Daniel 7:25'] and len(rc) <= 8, f'al vaciar el cuadro aparecen las recientes, la última primero: {rc}')
    pg.screenshot(path=SH + 'v35_recientes.png', clip={'x': 0, 'y': 0, 'width': 390, 'height': 600})
    pg.keyboard.type('Ro'); pg.wait_for_timeout(150)
    check(pg.is_hidden('#recent'), 'al escribir se ocultan')
    pg.fill('#jump', ''); pg.dispatch_event('#jump', 'input'); pg.wait_for_timeout(150)
    check(pg.is_visible('#recent'), 'al borrar lo escrito vuelven')
    pg.locator('#recent .rc-go', has_text='«no os congojéis»').click(); pg.wait_for_timeout(800)
    rc = pg.evaluate("JSON.parse(localStorage.getItem('conexiones-biblia-recientes'))")
    check(title(pg) == '«no os congojéis»' and pg.is_hidden('#recent') and rc[0] == '«no os congojéis»', 'tocar una reciente la repite y la sube al primer lugar')
    pg.click('#jumpClear'); pg.wait_for_timeout(200)
    pg.click('#recent .rc-x[data-t="Juan 3:16"]'); pg.wait_for_timeout(200)
    rc = pg.evaluate("[...document.querySelectorAll('#recent .rc-go')].map(b => b.textContent)")
    check('Juan 3:16' not in rc and pg.is_visible('#recent') and pg.evaluate('document.activeElement.id') == 'jump', f'la × quita una sola ({rc})')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    check(pg.is_hidden('#recent'), 'Escape las oculta')
    pg.goto(BASE); pg.reload(); estudio(pg)      # al abrir la app sin enlace (v77): el último pasaje; para ver las recientes, se borra
    pg.fill('#jump', ''); pg.dispatch_event('#jump', 'input'); pg.click('#jump'); pg.wait_for_timeout(200)
    check(pg.is_visible('#recent') and pg.evaluate("document.querySelectorAll('#recent .rc-go').length") == len(rc), 'se conservan al volver a abrir la página')
    pg.click('#recent .rc-head .linkbtn'); pg.wait_for_timeout(200)
    check(pg.is_hidden('#recent') and pg.evaluate("localStorage.getItem('conexiones-biblia-recientes')") == '[]', '«Borrar todas» las quita')
    sw = pg.evaluate('document.scrollingElement.scrollWidth')
    check(sw <= 390, f'sin desbordes ({sw})')
    c.close()

    # 5) consejos de la versión nueva
    c = ctx(b, seen=False, viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE); estudio(pg)
    nw = pg.evaluate("[document.getElementById('newsTitle').textContent, document.getElementById('newsDate').textContent, [...document.querySelectorAll('#newsTips li')].map(l => l.textContent)]")
    check(pg.is_visible('#news') and nw[0] == 'Versión nueva' and nw[1].startswith('Versión 84 · ') and len(nw[2]) == 3 and pg.evaluate("localStorage.getItem('conexiones-biblia-version')") == '84', f'la primera vez: «{nw[0]}», {nw[1]} {nw[2]}')   # v68: número de versión continuo
    pg.screenshot(path=SH + 'v35_consejos.png', clip={'x': 0, 'y': 0, 'width': 390, 'height': 844})
    pg.click('#newsOk'); pg.wait_for_timeout(150)
    check(pg.is_hidden('#news'), '«Entendido» la cierra')
    pg.reload(); pg.wait_for_timeout(2000)
    check(pg.is_hidden('#news'), 'la segunda vez ya no aparece')
    pg.evaluate("localStorage.setItem('conexiones-biblia-version', '2026-12-02.1')"); pg.reload(); pg.wait_for_timeout(2000)   # la 67 guardaba la fecha
    tip3 = pg.evaluate("document.querySelectorAll('#newsTips li')[2].textContent")
    check(pg.is_visible('#news') and 'Memorizar' in tip3 and 'grupos' in tip3, f'quien vio la versión anterior la ve otra vez: «{tip3}»')   # v84: el tercer consejo es el de los grupos de Memorizar
    pg.click('#newsX'); pg.wait_for_timeout(150)
    check(pg.is_hidden('#news'), 'la × también la cierra')
    pg.evaluate("localStorage.setItem('conexiones-biblia-version', '83')"); pg.reload(); pg.wait_for_timeout(2000)
    check(pg.is_visible('#news'), 'quien vio la 83 ve la 84')
    pg.click('#newsX'); pg.reload(); pg.wait_for_timeout(2000)
    check(pg.is_hidden('#news') and pg.evaluate("localStorage.getItem('conexiones-biblia-version')") == '84', 'y ya no otra vez')
    pg.evaluate("localStorage.setItem('conexiones-biblia-version', '85')"); pg.reload(); pg.wait_for_timeout(2000)
    check(pg.is_hidden('#news') and pg.evaluate("localStorage.getItem('conexiones-biblia-version')") == '85', 'una más nueva no la vuelve a mostrar ni se cambia')
    c.close()

    # menú con un nombre largo en pantalla angosta
    c = ctx(b, viewport={'width': 320, 'height': 700}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE + '#1-tesalonicenses-4:16'); wait(pg)
    pg.click('#lsMenuBtn'); pg.wait_for_timeout(150)
    r = pg.evaluate("(() => { const m = document.getElementById('lsMenu').getBoundingClientRect(); return [Math.round(m.left), Math.round(m.right), document.querySelector('#lsChap span').textContent]; })()")
    check(r[0] >= 0 and r[1] <= 320, f'320 px: el menú cabe en la pantalla ({r})')
    pg.screenshot(path=SH + 'v35_menu_320.png', clip={'x': 0, 'y': 0, 'width': 320, 'height': 560})
    c.close()
    b.close()
print('errores de página:', errs or 'ninguno'); print('FALLAS:', len(fails))
