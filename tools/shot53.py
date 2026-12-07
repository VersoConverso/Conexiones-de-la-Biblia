"""v53: estudios (crear, editar, recorrer con la barra, agregar desde el menú y la hoja, compartir con enlace, copia)."""
import sys, os, json, re
sys.path.insert(0, '.')
from fontpeek import ctx, estudio
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
ORIGIN = 'http://127.0.0.1:8765'
OUT = '../shots53/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:300] if info else ''))
    if not cond: fails.append(name)
NOSHARE = "try { delete Navigator.prototype.share; delete Navigator.prototype.canShare; } catch (e) {}"
STS = "() => JSON.parse(localStorage.getItem('conexiones-biblia-estudios') || '[]')"
OPEN = "(id) => document.getElementById(id).open"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    def mk(**kw):
        c = ctx(b, viewport={'width': 412, 'height': 820}, device_scale_factor=2, is_mobile=True, has_touch=True, accept_downloads=True, **kw)
        c.add_init_script(NOSHARE)
        c.grant_permissions(['clipboard-read', 'clipboard-write'], origin=ORIGIN)
        return c
    c = mk(ver='rv')
    p = c.new_page(); watch(p)
    p.goto(base); estudio(p); p.wait_for_timeout(500)
    check('al abrir, abajo está «Mis estudios»', p.locator('#tabbar .tab[data-tab="st"]').is_visible())
    p.screenshot(path=OUT + 'inicio.png')

    # ----- crear -----
    p.click('#tabbar .tab[data-tab="st"]'); p.wait_for_timeout(300)
    check('la lista vacía explica qué es un estudio', p.evaluate(OPEN, 'stList') and 'Todavía no tienes estudios' in p.inner_text('#stUl'))
    p.screenshot(path=OUT + 'lista_vacia.png')
    p.click('#stLNew'); p.wait_for_timeout(300)
    st = p.evaluate("() => [document.getElementById('stDlg').open, document.getElementById('stEditBox').hidden, document.getElementById('stTitle').textContent, document.activeElement && document.activeElement.id]")
    check('«Nuevo estudio» lo abre para escribir, con el título listo', st == [True, False, 'Nuevo estudio', 'stTi'], st)
    p.keyboard.type('La segunda venida'); p.fill('#stDeIn', 'Para el grupo pequeño del sábado.'); p.wait_for_timeout(700)
    s0 = p.evaluate(STS)
    check('se guarda solo, mientras escribes', len(s0) == 1 and s0[0]['ti'] == 'La segunda venida' and s0[0]['de'] == 'Para el grupo pequeño del sábado.', s0)
    p.fill('#stAddIn', 'Juan 14:1-3; Hechos 1:9-11'); p.press('#stAddIn', 'Enter'); p.wait_for_timeout(300)
    EDL = "() => [...document.querySelectorAll('#stEdOl .std-ei b')].map(b => b.textContent)"
    check('agregar dos pasajes a la vez', p.evaluate(EDL) == ['Juan 14:1-3', 'Hechos 1:9-11'] and p.inner_text('#stAddMsg') == 'Se agregó Juan 14:1-3; Hechos 1:9-11.', [p.evaluate(EDL), p.inner_text('#stAddMsg')])
    p.fill('#stAddIn', 'juan 14 1-3'); p.press('#stAddIn', 'Enter'); p.wait_for_timeout(200)
    check('no se repite un pasaje', p.inner_text('#stAddMsg') == 'Ya estaba en el estudio.' and len(p.evaluate(EDL)) == 2, p.inner_text('#stAddMsg'))
    p.fill('#stAddIn', 'Juan 50'); p.press('#stAddIn', 'Enter'); p.wait_for_timeout(200)
    check('un pasaje que no existe lo explica', 'no existe' in p.inner_text('#stAddMsg') and p.input_value('#stAddIn') == 'Juan 50', p.inner_text('#stAddMsg'))
    p.fill('#stAddIn', '1 Tes 4:16-17'); p.press('#stAddIn', 'Enter'); p.wait_for_timeout(300)
    p.locator('#stEdOl .std-nin').nth(0).fill('La promesa de Jesús'); p.locator('#stEdOl .std-nin').nth(2).fill('Cómo será su venida:\nvisible y con trompeta')
    p.wait_for_timeout(600)
    check('las notas de cada pasaje se guardan', [x['n'] for x in p.evaluate(STS)[0]['it']] == ['La promesa de Jesús', '', 'Cómo será su venida:\nvisible y con trompeta'], p.evaluate(STS)[0]['it'])
    p.click('#stEdOl .std-ib[data-a="dn"][data-k="0"]'); p.wait_for_timeout(200)
    check('bajar un pasaje', p.evaluate(EDL) == ['Hechos 1:9-11', 'Juan 14:1-3', '1 Tesalonicenses 4:16-17'] and p.locator('#stEdOl .std-nin').nth(1).input_value() == 'La promesa de Jesús', p.evaluate(EDL))
    p.click('#stEdOl .std-ib[data-a="up"][data-k="1"]'); p.wait_for_timeout(200)
    check('subirlo otra vez', p.evaluate(EDL)[0] == 'Juan 14:1-3', p.evaluate(EDL))
    p.click('#stEdOl .std-ib[data-a="rm"][data-k="1"]'); p.wait_for_timeout(200)
    check('quitar uno, con «Deshacer»', p.evaluate(EDL) == ['Juan 14:1-3', '1 Tesalonicenses 4:16-17'] and p.inner_text('#stAddMsg').startswith('Se quitó Hechos 1:9-11.') and p.is_visible('#stUndo'), p.inner_text('#stAddMsg'))
    p.click('#stUndo'); p.wait_for_timeout(200)
    check('«Deshacer» lo vuelve a poner en su lugar', p.evaluate(EDL) == ['Juan 14:1-3', 'Hechos 1:9-11', '1 Tesalonicenses 4:16-17'], p.evaluate(EDL))
    p.screenshot(path=OUT + 'editar.png')
    p.click('#stDone'); p.wait_for_timeout(500)
    VL = "() => [...document.querySelectorAll('#stOl .std-it')].map(li => [li.querySelector('b').textContent, !!li.querySelector('.std-tx') && li.querySelector('.std-tx').textContent.length > 20, (li.querySelector('.std-nt') || {}).textContent || ''])"
    st = [p.inner_text('#stTitle'), p.inner_text('#stMeta'), p.inner_text('#stDe'), p.evaluate(VL)]
    check('«Listo»: el estudio con sus pasajes, su texto y sus notas', st[0] == 'La segunda venida' and st[1].startswith('3 pasajes · ') and st[2] == 'Para el grupo pequeño del sábado.'
          and st[3] == [['Juan 14:1-3', True, 'La promesa de Jesús'], ['Hechos 1:9-11', True, ''], ['1 Tesalonicenses 4:16-17', True, 'Cómo será su venida:\nvisible y con trompeta']], st)
    p.screenshot(path=OUT + 'ver.png')

    # ----- recorrerlo con la barra -----
    p.click('#stOl .std-ref[data-k="1"]'); p.wait_for_timeout(1200)
    BAR = "() => [document.getElementById('stBar').hidden, document.getElementById('stBarName').textContent, document.getElementById('stBarPos').textContent, document.getElementById('stBarPrev').disabled, document.getElementById('stBarNext').disabled, document.getElementById('lsTitle').textContent]"
    st = p.evaluate(BAR)
    check('tocar un pasaje lo abre, con la barra del estudio: «2 de 3»', not p.evaluate(OPEN, 'stDlg') and not p.evaluate(OPEN, 'stList') and st[:5] == [False, 'La segunda venida', 'Pasaje 2 de 3', False, False] and st[5].startswith('Hechos 1:9-11'), st)
    p.screenshot(path=OUT + 'barra.png')
    p.click('#stBarNext'); p.wait_for_timeout(900)
    st = p.evaluate(BAR)
    check('› pasa al siguiente: «3 de 3»', st[2] == 'Pasaje 3 de 3' and st[4] is True and st[5].startswith('1 Tesalonicenses 4:16-17'), st)
    p.click('#stBarPrev'); p.wait_for_timeout(700); p.click('#stBarPrev'); p.wait_for_timeout(900)
    st = p.evaluate(BAR)
    check('‹ regresa: «1 de 3»', st[2] == 'Pasaje 1 de 3' and st[3] is True and st[5].startswith('Juan 14:1-3'), st)
    p.click('#listBody a.lv-go'); p.wait_for_timeout(300); p.click('#rdsStudy'); p.wait_for_timeout(1000)   # v56
    check('en una conexión (otro pasaje) la barra se va', p.evaluate(BAR)[0] is True)
    p.click('#lsBack'); p.wait_for_timeout(1200)
    check('al volver, regresa la barra', p.evaluate(BAR)[:3] == [False, 'La segunda venida', 'Pasaje 1 de 3'], p.evaluate(BAR))
    p.click('#stBarT'); p.wait_for_timeout(400)
    check('el nombre del estudio en la barra lo abre', p.evaluate(OPEN, 'stDlg') and p.inner_text('#stTitle') == 'La segunda venida')
    p.click('#stRead'); p.wait_for_timeout(1500)
    st = p.evaluate(BAR)
    check('«Ver los pasajes»: todos juntos, y la barra dice «3 pasajes»', st[0] is False and st[2] == 'Todos: 3 pasajes' and p.is_hidden('#stBarPrev') and st[5].startswith('Juan 14:1-3 · Hechos 1:9-11 · 1 Tesalonicenses 4:16-17'), st)
    p.click('#stBarX'); p.wait_for_timeout(200)
    check('× deja el estudio', p.evaluate(BAR)[0] is True)

    # ----- agregar desde el menú ⋮ -----
    p.fill('#jump', 'Romanos 8:28'); p.click('#jumpGo'); p.wait_for_timeout(1200)
    p.click('#lsMenuBtn'); p.wait_for_timeout(200)
    check('menú ⋮: «Agregar a un estudio» (v82: «Mis estudios», solo abajo)', p.is_visible('#lsStAdd') and not p.query_selector('#lsStList'))
    p.click('#lsStAdd'); p.wait_for_timeout(300)
    check('elige a qué estudio', p.evaluate(OPEN, 'stPick') and '¿A qué estudio quieres agregar Romanos 8:28?' in p.inner_text('#stPWhat') and p.inner_text('#stPUl .stl-t') == 'La segunda venida', p.inner_text('#stPWhat'))
    p.screenshot(path=OUT + 'elegir.png')
    p.click('#stPUl .stl-it'); p.wait_for_timeout(500)
    check('se agrega y lo avisa', not p.evaluate(OPEN, 'stPick') and p.inner_text('#toast') == 'Se agregó a «La segunda venida».' and len(p.evaluate(STS)[0]['it']) == 4, p.inner_text('#toast'))
    p.click('#lsMenuBtn'); p.wait_for_timeout(200); p.click('#lsStAdd'); p.wait_for_timeout(300)
    check('el estudio que ya lo tiene lo dice', 'ya lo tiene' in p.inner_text('#stPUl .stl-m'), p.inner_text('#stPUl .stl-m'))
    p.click('#stPUl .stl-it'); p.wait_for_timeout(400)
    check('…y no lo repite', p.inner_text('#toast') == 'Ya estaba en «La segunda venida».' and len(p.evaluate(STS)[0]['it']) == 4, p.inner_text('#toast'))
    p.fill('#jump', '"Jehová es mi pastor"'); p.click('#jumpGo'); p.wait_for_timeout(1500)
    p.click('#lsMenuBtn'); p.wait_for_timeout(200)
    check('en una búsqueda de palabras no hay «Agregar a un estudio»', p.is_hidden('#lsStAdd') and p.is_visible('#lsShare'))
    p.keyboard.press('Escape')

    # ----- agregar un versículo desde su hoja (Lectura), a un estudio nuevo -----
    p2 = c.new_page(); watch(p2)
    p2.add_init_script("try { if (!sessionStorage.getItem('m')) { sessionStorage.setItem('m', 1); localStorage.setItem('conexiones-biblia-modo', 'lectura'); } } catch (e) {}")
    p2.goto(base + '#hebreos-11'); p2.wait_for_selector('#listBody .rd-v', timeout=60000); p2.wait_for_timeout(800)
    V = p2.evaluate("() => +[...document.querySelectorAll('#listBody .rd-v')].find(e => e.querySelector('.rd-n') && e.querySelector('.rd-n').textContent.trim() === '6').dataset.v")
    p2.click('#listBody .rd-v[data-v="%d"] .rd-n' % V); p2.wait_for_timeout(400)
    p2.screenshot(path=OUT + 'hoja.png')
    p2.click('#rdsStAdd'); p2.wait_for_timeout(300)
    check('en la hoja del versículo, «Agregar a un estudio»', p2.evaluate(OPEN, 'stPick') and 'Hebreos 11:6' in p2.inner_text('#stPWhat'), p2.inner_text('#stPWhat'))
    p2.click('#stPNew'); p2.wait_for_timeout(400)
    st = p2.evaluate("() => [document.getElementById('rdSheet').open, document.getElementById('stDlg').open, document.getElementById('stEditBox').hidden, [...document.querySelectorAll('#stEdOl .std-ei b')].map(b => b.textContent)]")
    check('«Nuevo estudio» desde la hoja: uno nuevo, ya con el versículo', st == [False, True, False, ['Hebreos 11:6']], st)
    p2.keyboard.type('La fe'); p2.wait_for_timeout(600); p2.click('#stX'); p2.wait_for_timeout(300)
    check('cerrar lo deja guardado', [x['ti'] for x in p2.evaluate(STS)] == ['La fe', 'La segunda venida'], p2.evaluate(STS))
    p2.click('#listBody .rd-v[data-v="%d"] .rd-n' % (V + 1)); p2.wait_for_timeout(400)
    p2.click('#rdsStAdd'); p2.wait_for_timeout(300)
    p2.click('#stPUl .stl-it >> nth=0'); p2.wait_for_timeout(400)
    check('agregar otro versículo: el aviso va en la hoja (que sigue abierta)', p2.evaluate(OPEN, 'rdSheet') and p2.inner_text('#rdsNoteSt') == 'Se agregó a «La fe».' and len(p2.evaluate(STS)[0]['it']) == 2, p2.inner_text('#rdsNoteSt'))
    p2.keyboard.press('Escape'); p2.wait_for_timeout(200)
    p2.close()
    # un estudio nuevo que queda vacío no se guarda
    p.reload(); p.wait_for_selector('#listBody', timeout=60000); p.wait_for_timeout(800)
    p.click('#tabbar .tab[data-tab="st"]'); p.wait_for_timeout(300)
    p.click('#stLNew'); p.wait_for_timeout(300); p.click('#stX'); p.wait_for_timeout(300)
    check('un estudio nuevo que se deja vacío no se guarda', len(p.evaluate(STS)) == 2 and len(p.query_selector_all('#stUl .stl-it')) == 2, len(p.evaluate(STS)))
    p.screenshot(path=OUT + 'lista.png')

    # ----- compartir y copiar -----
    p.click('#stUl .stl-it >> text=La segunda venida'); p.wait_for_timeout(500)
    p.click('#stMenuBtn'); p.click('#stShare'); p.wait_for_timeout(400)   # (v78: en ⋮)
    clip = p.evaluate('navigator.clipboard.readText()')
    m = re.search(r'(https://versoconverso\.github\.io/Conexiones-de-la-Biblia/#estudio=[A-Za-z0-9_-]+)', clip)
    check('«Compartir»: el mensaje con los pasajes, las notas y el enlace', p.inner_text('#stSt').startswith('Se copió el mensaje con el enlace') and clip.startswith('La segunda venida\nPara el grupo pequeño del sábado.\n\n1. Juan 14:1-3 — La promesa de Jesús\n2. Hechos 1:9-11\n') and '4. Romanos 8:28' in clip and m, clip[:300])
    link = m.group(1) if m else ''
    p.click('#stMenuBtn'); p.click('#stCopy'); p.wait_for_timeout(400)
    clip2 = p.evaluate('navigator.clipboard.readText()')
    check('«Copiar el texto»: cada pasaje con su texto y su nota', '1. Juan 14:1-3 (RV1909)\n1 No se turbe vuestro corazón' in clip2 and 'Nota: La promesa de Jesús' in clip2 and clip2.rstrip().endswith(link.split('#')[1]) if link else False, clip2[:400])
    p.keyboard.press('Escape'); p.wait_for_timeout(200); p.keyboard.press('Escape'); p.wait_for_timeout(200)
    check('Esc cierra el estudio y luego la lista', not p.evaluate(OPEN, 'stDlg') and not p.evaluate(OPEN, 'stList'))

    # ----- quien recibe el enlace -----
    c2 = mk(ver='bes')
    q = c2.new_page(); watch(q)
    q.goto(link.replace('https://versoconverso.github.io/Conexiones-de-la-Biblia/', base))
    q.wait_for_function("() => document.getElementById('stDlg').open", timeout=60000); q.wait_for_timeout(1500)
    st = [q.inner_text('#stTitle'), q.inner_text('#stSt'), q.inner_text('#stMeta'), q.evaluate(VL)]
    check('el enlace abre el estudio y lo guarda en «Mis estudios»', st[0] == 'La segunda venida' and st[1] == 'Te compartieron este estudio y se guardó en «Mis estudios».' and st[2].startswith('Recibido por enlace · 4 pasajes')
          and [x[0] for x in st[3]] == ['Juan 14:1-3', 'Hechos 1:9-11', '1 Tesalonicenses 4:16-17', 'Romanos 8:28'] and st[3][2][2] == 'Cómo será su venida:\nvisible y con trompeta' and all(x[1] for x in st[3]), st)
    q.screenshot(path=OUT + 'recibido.png')
    rs = q.evaluate(STS)
    check('queda guardado como recibido', len(rs) == 1 and rs[0].get('rec') == 1, rs)
    q.reload(); q.wait_for_function("() => document.getElementById('stDlg').open", timeout=60000); q.wait_for_timeout(800)
    check('abrirlo otra vez no lo repite', len(q.evaluate(STS)) == 1 and q.inner_text('#stSt') == '')
    q.click('#stOl .std-ref[data-k="0"]'); q.wait_for_timeout(1200)
    check('quien lo recibe también lo recorre con la barra', q.evaluate(BAR)[:3] == [False, 'La segunda venida', 'Pasaje 1 de 4'], q.evaluate(BAR))
    q.go_back(); q.wait_for_timeout(1200)
    check('con «atrás» del navegador vuelve al estudio', q.evaluate(OPEN, 'stDlg') and q.inner_text('#stTitle') == 'La segunda venida')
    old = q.evaluate(STS)[0]['id']
    q.click('#stMenuBtn'); q.click('#stEdit'); q.wait_for_timeout(200); q.fill('#stTi', 'La segunda venida (mis notas)'); q.wait_for_timeout(700)
    rs = q.evaluate(STS)
    check('si lo cambias, pasa a ser tuyo (y el enlace de arriba se actualiza)', len(rs) == 1 and rs[0]['id'] != old and 'rec' not in rs[0] and rs[0]['id'] in q.evaluate("() => { const h = location.hash.slice(9).replace(/-/g, '+').replace(/_/g, '/'); return new TextDecoder().decode(Uint8Array.from(atob(h), c => c.charCodeAt(0))); }"), rs)
    q.click('#stX'); q.wait_for_timeout(300)
    check('al cerrarlo, el enlace se quita de la barra de direcciones', not q.evaluate('location.hash').startswith('#estudio='), q.evaluate('location.hash'))
    q.goto(base + '#estudio=abc'); q.wait_for_timeout(1500)
    check('un enlace dañado lo dice', q.inner_text('#toast') == 'No se pudo abrir el estudio: el enlace está incompleto.' and not q.evaluate(OPEN, 'stDlg'), q.inner_text('#toast'))
    c2.close()

    # ----- v82: sin copia de seguridad -----
    p.click('#tabbar .tab[data-tab="st"]'); p.wait_for_timeout(300)
    check('v82: «Mis estudios», sin la copia de seguridad', not p.query_selector('#stLSave') and 'Copia de seguridad' not in p.inner_text('#stList'))

    # ----- eliminar -----
    p.click('#stUl .stl-it >> text=La fe'); p.wait_for_timeout(400)
    p.click('#stMenuBtn'); p.click('#stEdit'); p.wait_for_timeout(200)
    p.click('#stDel'); p.wait_for_timeout(200)
    check('«Eliminar estudio» pregunta primero', p.inner_text('#stDel') == '¿Eliminarlo? Toca otra vez' and len(p.evaluate(STS)) == 2)
    p.click('#stDel'); p.wait_for_timeout(400)
    check('…y al tocarlo otra vez lo elimina', not p.evaluate(OPEN, 'stDlg') and [x['ti'] for x in p.evaluate(STS)] == ['La segunda venida'] and p.inner_text('#stLSt') == 'Se eliminó «La fe».', [p.evaluate(STS), p.inner_text('#stLSt')])
    p.keyboard.press('Escape')
    c.close()

    # ----- en la computadora y en oscuro, un vistazo -----
    c4 = ctx(b, ver='bes', viewport={'width': 1280, 'height': 860}, color_scheme='dark')
    c4.add_init_script("try { localStorage.setItem('conexiones-biblia-estudios', %s); } catch (e) {}" % json.dumps(json.dumps([{'id': 'abcd1234', 't': 1796100000000, 'ti': 'La segunda venida', 'de': 'Para el grupo pequeño.', 'it': [{'v': 26669, 'x': 2, 'n': 'La promesa de Jesús'}, {'v': 26932, 'x': 2, 'n': ''}]}])))
    d = c4.new_page(); watch(d)
    d.goto(base); estudio(d); d.wait_for_timeout(600)
    d.click('#tabbar .tab[data-tab="st"]'); d.wait_for_timeout(300); d.click('#stUl .stl-it'); d.wait_for_timeout(1500)
    d.screenshot(path=OUT + 'oscuro_compu.png')
    c4.close()
    check('sin errores en la consola', not errs, errs[:3])
    b.close()
print('FALLAS:', len(fails), fails)
