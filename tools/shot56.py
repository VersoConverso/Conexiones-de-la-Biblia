"""v56: tocar un versículo o una cita abre su hoja (Estudio y Lectura), menú ⋮ por secciones, notas que se editan al tocarlas."""
import sys, os, json
sys.path.insert(0, '.')
from fontpeek import ctx
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
ORIGIN = 'http://127.0.0.1:8765'
OUT = '../shots56/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:300] if info else ''))
    if not cond: fails.append(name)
NOSHARE = "try { delete Navigator.prototype.share; delete Navigator.prototype.canShare; } catch (e) {}"
SHEET = """() => { const d = document.getElementById('rdSheet'), vis = (id) => { const e = document.getElementById(id); return !e.hidden && getComputedStyle(e).display !== 'none'; };
  return { open: d.open, title: document.getElementById('rdsTitle').textContent, meta: vis('rdsMeta') ? document.getElementById('rdsMeta').textContent : '',
    txt: vis('rdsTxt') ? document.getElementById('rdsTxt').textContent : '', go: vis('rdsStudy'), chap: vis('rdsChap'), listen: vis('rdsListen'),
    copy: vis('rdsCopy'), share: vis('rdsShare'), refs: vis('rdsRefsSec'), back: vis('rdsBack'), colors: vis('rdsMk') }; }"""
V = 26136   # Juan 3:16
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    def mk(modo='estudio', **kw):
        c = ctx(b, viewport={'width': 412, 'height': 820}, device_scale_factor=2, is_mobile=True, has_touch=True, **kw)
        c.add_init_script(NOSHARE)
        c.add_init_script("try { if (!sessionStorage.getItem('m')) { sessionStorage.setItem('m', 1); localStorage.setItem('conexiones-biblia-modo', '%s'); } } catch (e) {}" % modo)
        c.grant_permissions(['clipboard-read', 'clipboard-write'], origin=ORIGIN)
        return c
    def load(p, h, sel):
        p.goto(base + h); p.wait_for_selector(sel, timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(1200)
    def close(p): p.click('#rdsClose'); p.wait_for_timeout(300)

    # ================= Estudio =================
    c = mk(ver='bes'); p = c.new_page(); watch(p)
    load(p, '#juan-3:16', '#listBody .ls-grp .ls-vt')
    p.click('#listBody .lv-head .lv-vt'); p.wait_for_timeout(400)
    st = p.evaluate(SHEET)
    check('Estudio: tocar el versículo abre su hoja, con su texto (v59) y sin «Ver sus conexiones», que ya están abajo', st['open'] and st['title'] == 'Juan 3:16' and not st['go'] and st['txt'].startswith('Porque de tal manera amó Dios') and not st['refs']
          and st['chap'] and st['listen'] and st['copy'] and st['share'] and st['colors'], st)
    close(p)
    p.click('#listBody .lv-head .lv-hr'); p.wait_for_timeout(400)
    check('…y también su cita («Juan 3:16»)', p.evaluate(SHEET)['title'] == 'Juan 3:16')
    close(p)
    p.click('#listBody .lv-head .lv-mk'); p.wait_for_timeout(400)
    check('…y el «+» (la misma hoja)', p.evaluate(SHEET)['title'] == 'Juan 3:16' and p.evaluate(SHEET)['colors'])
    close(p)
    # una conexión
    p.click('#listBody a.lv-go'); p.wait_for_timeout(500)
    st = p.evaluate(SHEET)
    check('tocar una conexión abre su hoja: su texto, «Ver sus conexiones» y las acciones', st['title'] == 'Romanos 5:8' and st['meta'] == 'Conexión de Juan 3:16 · 178 votos' and st['txt'].startswith('Pero Dios muestra su amor')
          and st['go'] and st['chap'] and st['listen'] and st['refs'] and not st['back'] and p.inner_text('#lsTitle') == 'Juan 3:16', st)
    p.screenshot(path=OUT + 'conexion.png')
    p.click('#rdsCopy'); p.wait_for_timeout(300)
    clip = p.evaluate('navigator.clipboard.readText()')
    check('«Copiar»: la cita con su texto y la versión', clip.startswith('Romanos 5:8 — Pero Dios muestra su amor') and clip.endswith('(BES)') and p.inner_text('#rdsSt') == 'Se copió Romanos 5:8 con su texto.', [clip[:80], p.inner_text('#rdsSt')])
    p.click('#rdsShare'); p.wait_for_timeout(300)
    clip = p.evaluate('navigator.clipboard.readText()')
    check('«Compartir» (sin menú de compartir): el mensaje con el enlace', clip.startswith('Romanos 5:8 (BES)\nPero Dios') and clip.endswith('https://versoconverso.github.io/Conexiones-de-la-Biblia/#romanos-5:8/estudio'), clip[-90:])   # v84: el enlace dice el modo
    first = p.evaluate("() => document.querySelector('#rdsRefs a b').textContent")
    p.click('#rdsRefs a'); p.wait_for_timeout(500)
    st = p.evaluate(SHEET)
    check('tocar una de sus conexiones abre la suya en la misma hoja, con «‹»', st['title'] == first and st['back'] and st['meta'].startswith('Conexión de Romanos 5:8 · ') and st['go'] and not st['listen'], st)
    p.click('#rdsBack'); p.wait_for_timeout(400)
    st = p.evaluate(SHEET)
    check('«‹» regresa a la anterior', st['title'] == 'Romanos 5:8' and not st['back'] and st['meta'] == 'Conexión de Juan 3:16 · 178 votos', st)
    p.click('#rdsStudy'); p.wait_for_timeout(1000)
    check('«Ver sus conexiones» lleva a ella', not p.evaluate("document.getElementById('rdSheet').open") and p.inner_text('#lsTitle') == 'Romanos 5:8', p.inner_text('#lsTitle'))
    p.click('#lsBack'); p.wait_for_timeout(1000)
    check('…y «←» regresa', p.inner_text('#lsTitle') == 'Juan 3:16')
    # el color de una conexión de varios versículos: en todos
    p.click('#listBody a.lv-go[data-x="1"]'); p.wait_for_timeout(400)
    t1 = p.inner_text('#rdsTitle')
    p.click('#rdsMk [data-mk="verde"]'); p.wait_for_timeout(300)
    n = p.evaluate("() => JSON.parse(localStorage.getItem('conexiones-biblia-notas') || '{}')")
    vv = p.evaluate("() => +document.querySelector('#listBody a.lv-go[data-x=\"1\"]').dataset.v")
    check('el color de una cita de dos versículos (%s) se pone en los dos' % t1, n.get(str(vv), {}).get('c') == 'verde' and n.get(str(vv + 1), {}).get('c') == 'verde', n)
    p.click('#rdsMkNone'); p.wait_for_timeout(300); close(p)
    # mantener presionado sigue copiando (y no abre la hoja)
    p.locator('#listBody a.lv-go').nth(2).scroll_into_view_if_needed()
    bx = p.locator('#listBody a.lv-go').nth(2).bounding_box()
    cdp = c.new_cdp_session(p)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': bx['x'] + 30, 'y': bx['y'] + 20}]})
    p.wait_for_timeout(800)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); p.wait_for_timeout(500)
    check('mantener presionada una cita la copia (sin abrir la hoja)', not p.evaluate("document.getElementById('rdSheet').open") and p.inner_text('#toast').startswith('Copiado: '), p.inner_text('#toast'))
    # «Leer capítulo» desde una conexión
    p.click('#listBody a.lv-go'); p.wait_for_timeout(400)
    p.click('#rdsChap'); p.wait_for_timeout(1500)
    st = p.evaluate("""() => { const s = [...document.querySelectorAll('#listBody .rd-v[data-v]')].find(e => e.classList.contains('flash')); const r = s ? s.getBoundingClientRect() : null;
      return [document.body.classList.contains('rd-on'), document.getElementById('lsTitle').textContent, s ? s.dataset.v : null, r ? r.top > 0 && r.top < innerHeight : false]; }""")
    check('«Leer capítulo»: Lectura en Romanos 5, con el versículo a la vista y marcado', st[0] and st[1] == 'Romanos 5' and st[3], st)
    # el menú ⋮, por secciones
    p.click('#modeSeg [data-mode="estudio"]'); p.wait_for_timeout(500)
    p.fill('#jump', 'Juan 3'); p.click('#jumpGo'); p.wait_for_timeout(1500)
    MENU = "() => [...document.querySelectorAll('#lsMenu > *')].filter(e => !e.hidden && getComputedStyle(e).display !== 'none').map(e => e.id || e.dataset.tam || e.dataset.ver || (e.classList.contains('mn-sep') ? '—' : e.className === 'mn-lab' ? e.textContent : e.className))"
    p.click('#lsMenuBtn'); p.wait_for_timeout(300)
    mm = p.evaluate(MENU)
    check('menú ⋮ en un capítulo: por secciones, con solo «Contraer todo» y «Reportar un error» al final',
          mm[:10] == ['mnPas', 'lsShare', 'lsCopy', 'lsProj', 'lsStAdd', 'mnView', 'lsClose', 'lsView', 'lsFull', '—'] and mm[-1] == 'lsRep' and mm[-2] == '—', mm)   # v82: sin «Lo tuyo»
    p.screenshot(path=OUT + 'menu.png')
    p.click('#lsClose'); p.wait_for_timeout(300)
    p.click('#lsMenuBtn'); p.wait_for_timeout(300)
    mm = p.evaluate(MENU)
    check('todo contraído: solo «Expandir todo»', 'lsOpen' in mm and 'lsClose' not in mm, mm)
    p.click('#lsOpen'); p.wait_for_timeout(300)
    p.fill('#jump', '"amor de Dios"'); p.click('#jumpGo'); p.wait_for_timeout(1800)
    p.click('#lsMenuBtn'); p.wait_for_timeout(300)
    mm = p.evaluate(MENU)
    check('en una búsqueda: «Esta búsqueda» (Compartir), «Lo tuyo» y al final «Reportar un error»', mm[:2] == ['mnPas', 'lsShare'] and 'mnView' not in mm and mm[-1] == 'lsRep' and p.inner_text('#mnPas').upper() == 'ESTA BÚSQUEDA', mm)
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    p.click('#listBody .sr-row a.lv-go'); p.wait_for_timeout(500)
    st = p.evaluate(SHEET)
    check('un resultado de búsqueda: su hoja (sin «Conexión de…»)', st['open'] and st['go'] and st['txt'] and st['meta'] == '', st)
    close(p)
    # vista compacta: las fichas
    p.fill('#jump', 'Juan 3:16'); p.click('#jumpGo'); p.wait_for_timeout(1200)
    p.click('#lsMenuBtn'); p.wait_for_timeout(200); p.click('#lsView'); p.wait_for_timeout(800)
    p.click('#listBody a.cite'); p.wait_for_timeout(500)
    st = p.evaluate(SHEET)
    check('vista compacta: tocar una ficha abre su hoja', st['open'] and st['go'] and st['meta'].startswith('Conexión de Juan 3:16'), st)
    close(p)
    p.click('#lsMenuBtn'); p.wait_for_timeout(200); p.click('#lsView'); p.wait_for_timeout(600)
    c.close()

    # ================= Lectura =================
    c = mk('lectura', ver='bes'); p = c.new_page(); watch(p)
    load(p, '#juan-3', '#listBody .rd-v')
    r = p.evaluate("""() => { const s = [...document.querySelectorAll('#listBody .rd-v')].find(e => e.querySelector('.rd-n') && e.querySelector('.rd-n').textContent.trim() === '16');
      s.scrollIntoView({block: 'center'}); const rs = s.getClientRects(), q = rs[rs.length > 1 ? 1 : 0]; return [q.left + q.width / 2, q.top + q.height / 2]; }""")
    p.wait_for_timeout(200); p.mouse.click(r[0], r[1]); p.wait_for_timeout(500)
    st = p.evaluate(SHEET)
    check('Lectura: tocar el texto de un versículo (no solo su número) abre su hoja, con su texto (v59)', st['open'] and st['title'] == 'Juan 3:16' and st['go'] and not st['chap'] and st['listen'] and st['refs'] and st['txt'].startswith('Porque de tal manera amó Dios'), st)
    p.screenshot(path=OUT + 'lectura.png')
    first = p.evaluate("() => document.querySelector('#rdsRefs a b').textContent")
    p.click('#rdsRefs a'); p.wait_for_timeout(400)
    st = p.evaluate(SHEET)
    check('Lectura: una de sus conexiones se abre en la misma hoja, con su texto', st['title'] == first and st['back'] and st['txt'] and st['go'], st)
    p.click('#rdsBack'); p.wait_for_timeout(300)
    p.click('#rdsStudy'); p.wait_for_timeout(1200)
    check('Lectura: «Ver sus conexiones» pasa a Estudio en ese versículo', not p.evaluate("document.body.classList.contains('rd-on')") and p.inner_text('#lsTitle') == 'Juan 3:16')
    p.click('#modeSeg [data-mode="lectura"]'); p.wait_for_timeout(300)
    p.fill('#jump', 'Juan 3:16-18'); p.click('#jumpGo'); p.wait_for_timeout(1200)
    p.click('#listBody .rd-v .rd-n'); p.wait_for_timeout(400)
    check('Lectura de un pasaje (no del capítulo entero): «Leer capítulo» aparece', p.evaluate(SHEET)['chap'])
    p.click('#rdsChap'); p.wait_for_timeout(1500)
    check('…y lleva al capítulo entero', p.inner_text('#lsTitle') == 'Juan 3' and p.evaluate("!!document.querySelector('#listBody .rd-v.flash')"))
    c.close()

    # ================= notas: tocarlas para editarlas =================
    c = mk(ver='rv')
    c.add_init_script("""try { localStorage.setItem('conexiones-biblia-estudios', JSON.stringify([{ id: 'nota12345', t: 1, ti: 'Prueba', de: 'Una descripción', it: [{ v: 26136, x: 0, n: 'Primera nota' }, { v: 26137, x: 0, n: 'Segunda nota' }] }]));
      localStorage.setItem('conexiones-biblia-notas', JSON.stringify({ '26138': { c: '', n: 'Nota del versículo', t: 1 } })); } catch (e) {}""")
    p = c.new_page(); watch(p)
    p.goto(base); p.wait_for_selector('#listBody .rd-v', timeout=60000); p.wait_for_timeout(600)
    p.click('#tabbar .tab[data-tab="st"]'); p.wait_for_timeout(300); p.click('#stUl .stl-it'); p.wait_for_timeout(600)
    p.locator('#stOl .std-nt').nth(1).click(); p.wait_for_timeout(400)
    st = p.evaluate("() => [document.getElementById('stEditBox').hidden, document.activeElement && document.activeElement.classList.contains('std-nin') ? document.activeElement.value : null]")
    check('en un estudio, tocar una nota la abre para editarla', st == [False, 'Segunda nota'], st)
    p.click('#stDone'); p.wait_for_timeout(300)
    p.click('#stDe'); p.wait_for_timeout(400)
    check('…y la descripción también', p.evaluate("() => document.activeElement && document.activeElement.id") == 'stDeIn')
    p.click('#stX'); p.wait_for_timeout(200); p.keyboard.press('Escape'); p.wait_for_timeout(200)
    p.click('#tabbar .tab[data-tab="mk"]'); p.wait_for_timeout(400)
    p.click('#mkUl .mkl-nt'); p.wait_for_timeout(500)
    st = p.evaluate("() => [document.getElementById('mkList').open, document.getElementById('rdSheet').open, document.activeElement && document.activeElement.id, document.getElementById('rdsNote').value]")
    check('en «Mis notas y marcadores», tocar una nota la abre para editarla (sin salir de la lista)', st == [True, True, 'rdsNote', 'Nota del versículo'], st)
    p.keyboard.type(' editada'); p.wait_for_timeout(700); p.click('#rdsClose'); p.wait_for_timeout(400)
    check('…y la lista muestra la nota nueva', p.inner_text('#mkUl .mkl-nt') == 'Nota del versículo editada', p.inner_text('#mkUl .mkl-nt'))
    c.close()
    check('sin errores en la consola', not errs, errs[:3])
    b.close()
print('FALLAS:', len(fails), fails)
