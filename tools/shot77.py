"""v77: arriba, el ícono con el nombre, la versión y «Aa»; el buscador con su lupa (mantenla presionada: más opciones);
el libro y el capítulo (buscar por libro, capítulo y versículo, como en otras apps) y Lectura o Estudio. Abajo, Biblia,
Notas y marcadores, Mis estudios y Memorizar. Al abrir sin un enlace: Lectura, en el último pasaje. Memorizar: con la cita
y sin distracciones; compartir con un enlace (también con el texto de otra versión); quitar de la lista pide confirmarlo."""
import sys, os, json, re
sys.path.insert(0, '.'); sys.path.insert(0, './rojo')
from fontpeek import ctx
from fontpeek import cfg_open, cfg_close, set_ver, set_size, set_wj, cur_ver, cur_size   # v84: la configuración (el engrane de abajo)
import vref
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots77/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:500] if info != '' else ''))
    if not cond: fails.append(name)
MOCK = re.search(r"MOCK = r'''(.*?)'''", open('./shot41.py', encoding='utf-8').read(), re.S).group(1)
R = vref.parse_usfm_ref
J316, E28 = R('JHN 3:16'), R('EPH 2:8')
LAB = "() => [document.getElementById('lsTitle').textContent, document.getElementById('lsTitle').disabled]"   # (v81: el título del pasaje, en lugar de «Libro ▾» y «Cap. ▾»)
CUR = "() => { const t = document.querySelector('#tabbar .tab[aria-current=\"page\"]'); return t && t.dataset.tab; }"
OPEN = "() => ['mkList', 'stList', 'mzList', 'pkDlg'].filter((id) => document.getElementById(id).open)"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
        return p
    def phone(w=360, h=780, modo=None, ver='bes', **kw):
        c = ctx(b, ver=ver, modo=modo, viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True, **kw)
        c.add_init_script(MOCK); return c
    def ready(p, sel='#listBody .rd-v'):
        p.wait_for_selector(sel, timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(700)

    # ---------- al abrir: Lectura, Juan 1 (la primera vez); arriba y abajo como la imagen ----------
    c = phone(); p = watch(c.new_page())
    p.goto(base); ready(p)
    st = p.evaluate("""() => ({ rd: document.body.classList.contains('rd-on'), title: document.getElementById('lsTitle').textContent,
      mode: document.querySelector('#modeSeg [aria-pressed="true"]').dataset.mode, sw: document.documentElement.scrollWidth })""")
    check('la primera vez abre en Lectura, en Juan 1', st['rd'] and st['title'] == 'Juan 1' and st['mode'] == 'lectura', st)
    check('…sin desplazamiento de lado (360 px)', st['sw'] == 360, st['sw'])
    check('el título del pasaje, «Juan 1», abre los libros', p.evaluate(LAB) == ['Juan 1', False], p.evaluate(LAB))
    hd = p.evaluate("""() => { const h = document.querySelector('.tb-head'), r = (e) => e.getBoundingClientRect();
      const ic = h.querySelector('.brand-ic'), t = h.querySelector('h1'), vb = null, sb = null;   /* v84: la versión y «Aa», en la configuración */
      const jb = document.querySelector('.jumpbox'), go = document.getElementById('jumpGo'), nav = [...document.querySelector('.tb-nav').children].map((e) => e.id);
      return { title: t.textContent, order: [r(ic).left < r(t).left, h.children.length === 1], sameRow: Math.abs(r(ic).top + r(ic).height / 2 - (r(t).top + r(t).height / 2)) < 3,
        ph: document.getElementById('jump').placeholder, lupaIn: jb.contains(go) && r(go).right <= r(jb).right && r(go).left > r(jb).left + r(jb).width / 2, nav,
        below: r(document.querySelector('.tb-nav')).top >= r(jb).bottom, card: r(document.getElementById('resCard')).top >= r(document.querySelector('.tb-nav')).bottom }; }""")
    check('el ícono junto al título, en un renglón (v84: sin la versión ni «Aa»)', hd['title'] == 'Conexiones de la Biblia' and all(hd['order']) and hd['sameRow'], hd)
    check('el buscador: «Busca un pasaje, una palabra o Strong», con la lupa dentro, a la derecha', hd['ph'] == 'Busca un pasaje, una palabra o Strong' and hd['lupaIn'], hd)
    check('debajo: Lectura | Estudio; luego el pasaje', hd['nav'] == ['modeSeg'] and hd['below'] and hd['card'], hd)
    ph = p.evaluate("""() => { const j = document.getElementById('jump'), cs = getComputedStyle(j), cv = document.createElement('canvas').getContext('2d');
      cv.font = getComputedStyle(j, '::placeholder').font || ('400 14.5px ' + cs.fontFamily); return [Math.round(cv.measureText(j.placeholder).width), j.clientWidth - parseFloat(cs.paddingLeft) - 46]; }""")
    check('…y su texto cabe completo en 360 px', ph[0] <= ph[1], ph)
    tb = p.evaluate("""() => { const t = document.getElementById('tabbar'), r = t.getBoundingClientRect();
      return { labels: [...t.querySelectorAll('.tab > span:not(.cfg-ic):not(.tab-sp)')].map((s) => s.textContent), bottom: Math.round(r.bottom), h: r.height,
        tabh: parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--tabh')), cur: t.querySelector('[aria-current="page"]').dataset.tab, ih: innerHeight }; }""")
    check('abajo, fija: Biblia, Notas y marcadores, Mis estudios y Memorizar (Biblia marcada)', tb['labels'] == ['Biblia', 'Notas y marcadores', 'Mis estudios', 'Memorizar'] and tb['bottom'] == tb['ih'] and tb['cur'] == 'biblia', tb)
    check('…y la página sabe su alto (con «Notas y marcadores» en dos líneas)', abs(tb['h'] - tb['tabh']) < 0.6, tb)
    p.screenshot(path=OUT + 'inicio.png')

    # ---------- buscar por libro, capítulo y versículo ----------
    p.tap('#lsTitle'); p.wait_for_timeout(500)
    st = p.evaluate("""() => { const d = document.getElementById('pkDlg'), c = d.querySelector('.pk-b.cur'), r = d.getBoundingClientRect();
      return { open: d.open, title: document.getElementById('pkTitle').textContent, cur: c && c.textContent, seen: c && c.getBoundingClientRect().top < innerHeight * 0.5 && c.getBoundingClientRect().top > 40,
        full: [r.width, r.height], grids: d.querySelectorAll('.pk-grid').length, n: d.querySelectorAll('.pk-b').length, secs: [...d.querySelectorAll('.pk-sec')].map((s) => s.textContent) }; }""")
    check('el título abre «Libros» a toda la pantalla, con los 66 y el de ahora (Juan) marcado, abierto y a la vista', st['open'] and st['title'] == 'Libros' and st['cur'] == 'Juan' and st['seen'] and st['full'] == [360, 780] and st['n'] == 66 and st['grids'] == 1, st)
    check('…por Antiguo y Nuevo Testamento', st['secs'] == ['Antiguo Testamento', 'Nuevo Testamento'], st['secs'])
    p.screenshot(path=OUT + 'libros.png')
    p.tap('.pk-b[data-b="48"]'); p.wait_for_timeout(300)
    st = p.evaluate("() => { const g = document.querySelector('.pk-grid'); return g && [g.previousElementSibling.textContent, [...g.querySelectorAll('.pk-n')].map((n) => n.textContent), g.previousElementSibling.getAttribute('aria-expanded')]; }")
    check('tocar Efesios muestra debajo sus 6 capítulos', st == ['Efesios', ['1', '2', '3', '4', '5', '6'], 'true'], st)
    p.screenshot(path=OUT + 'efesios.png')
    p.tap('.pk-b[data-b="48"]'); p.wait_for_timeout(200)
    check('…tocarlo otra vez los cierra', p.evaluate("() => document.querySelectorAll('.pk-grid').length") == 0)
    p.tap('.pk-b[data-b="49"]'); p.wait_for_timeout(200); p.tap('.pk-b[data-b="48"]'); p.wait_for_timeout(200)
    check('…y abrir otro cierra el que estaba abierto', p.evaluate("() => [...document.querySelectorAll('.pk-grid')].map((g) => g.previousElementSibling.textContent)") == ['Efesios'])
    p.tap('.pk-grid .pk-n >> nth=1'); p.wait_for_timeout(400); p.tap('#pkBody .pk-all'); p.wait_for_timeout(1800)   # (v82: después del capítulo, el versículo; «Todo el capítulo»)
    st = p.evaluate("() => [document.getElementById('pkDlg').open, document.getElementById('lsTitle').textContent, document.body.classList.contains('rd-on'), JSON.parse(localStorage.getItem('conexiones-biblia-recientes') || '[]')[0]]")
    check('tocar el 2 y «Todo el capítulo» abre Efesios 2 (en Lectura) y se guarda en las recientes', st == [False, 'Efesios 2', True, 'Efesios 2'], st)
    check('…y el título dice «Efesios 2»', p.evaluate(LAB) == ['Efesios 2', False], p.evaluate(LAB))
    p.tap('#lsTitle'); p.wait_for_timeout(500)
    st = p.evaluate("() => { const g = document.querySelector('.pk-grid'), c = g && g.querySelector('.pk-n.cur'); return [g && g.previousElementSibling.textContent, c && c.textContent, g && g.getBoundingClientRect().bottom <= innerHeight]; }")
    check('el título abre con Efesios abierto, el 2 marcado y a la vista', st == ['Efesios', '2', True], st)
    p.tap('#pkMenuBtn'); p.wait_for_timeout(300)
    st = p.evaluate("""() => { const m = document.getElementById('pkMenu'); return [!m.hidden, [...m.querySelectorAll('button, .pk-mh')].map((x) => x.textContent.replace(/[✓]/g, '').trim()),
      [...m.querySelectorAll('[aria-checked="true"]')].map((x) => x.textContent.replace('✓', '').trim())]; }""")
    check('⋮: Recientes; Orden del libro (Tradicional o Alfabético) (v82: sin «Selección de versículo»: siempre se elige)',
          st[0] and st[1] == ['Recientes', 'Orden del libroTradicional', 'Tradicional', 'Alfabético'] and st[2] == ['Tradicional'], st)
    p.screenshot(path=OUT + 'menu.png')
    p.tap('#pkMenu [data-pk="orden"][data-val="alfabetico"]'); p.wait_for_timeout(300)
    st = p.evaluate("() => { const n = [...document.querySelectorAll('.pk-b')].map((x) => x.textContent); return [n.slice(0, 4), n.slice(n.indexOf('Colosenses'), n.indexOf('Colosenses') + 4), document.querySelectorAll('.pk-sec').length, document.getElementById('pkMenu').hidden]; }")
    check('Alfabético: Abdías, Amós, Apocalipsis…; «1 Corintios» va con la C; sin los testamentos', st[0] == ['Abdías', 'Amós', 'Apocalipsis', 'Cantares'] and st[1] == ['Colosenses', '1 Corintios', '2 Corintios', '1 Crónicas'] and st[2] == 0 and st[3], st)
    check('…y se recuerda', p.evaluate("() => JSON.parse(localStorage.getItem('conexiones-biblia-libros'))") == {'orden': 'alfabetico'}, p.evaluate("() => localStorage.getItem('conexiones-biblia-libros')"))
    p.tap('#pkMenuBtn'); p.wait_for_timeout(200); p.tap('#pkMenu [data-pk="orden"][data-val="tradicional"]'); p.wait_for_timeout(200)
    check('…al cambiar el orden, el libro abierto sigue abierto', p.evaluate("() => [...document.querySelectorAll('.pk-grid')].map((g) => g.previousElementSibling.textContent)") == ['Efesios'])
    p.tap('.pk-grid .pk-n >> nth=1'); p.wait_for_timeout(400)
    st = p.evaluate("() => [document.getElementById('pkDlg').open, document.getElementById('pkTitle').textContent, document.querySelector('.pk-sub').textContent, [...document.querySelectorAll('.pk-n[data-v]')].map((n) => n.textContent)]")
    check('después del capítulo, el versículo: «Seleccionar versículo» y sus 22 versículos', st[0] and st[1] == 'Seleccionar versículo' and st[2] == 'Efesios 2' and st[3] == [str(i) for i in range(1, 23)], st)
    p.screenshot(path=OUT + 'versiculos.png')
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    st = p.evaluate("() => { const g = document.querySelector('.pk-grid'); return [document.getElementById('pkDlg').open, document.getElementById('pkTitle').textContent, g && g.previousElementSibling.textContent]; }")
    check('…Esc (o «atrás») vuelve a los libros, con Efesios abierto', st == [True, 'Libros', 'Efesios'], st)
    p.tap('.pk-grid .pk-n >> nth=1'); p.wait_for_timeout(300)
    p.tap('#pkBack'); p.wait_for_timeout(300)
    check('…y la flecha también', p.evaluate("() => [document.getElementById('pkDlg').open, document.getElementById('pkTitle').textContent]") == [True, 'Libros'])
    p.tap('.pk-grid .pk-n >> nth=1'); p.wait_for_timeout(300)
    p.tap('.pk-n[data-v="%d"]' % E28); p.wait_for_timeout(2200)
    st = p.evaluate("(v) => { const t = document.querySelector('.rd-v[data-v=\"' + v + '\"]'); return [document.getElementById('pkDlg').open, document.getElementById('lsTitle').textContent, document.getElementById('rdRunT').textContent, t && Math.round(t.getBoundingClientRect().top)]; }", E28)
    check('tocar el 8: Efesios 2 en Lectura, ya en el versículo 8', not st[0] and st[1] == 'Efesios 2' and 'Efesios 2:8' in st[2] and st[3] is not None and 40 < st[3] < 200, st)
    p.screenshot(path=OUT + 'ef2_8.png')
    p.wait_for_timeout(1200)
    p.evaluate("() => window.scrollTo(0, 0)"); p.wait_for_timeout(300)
    p.fill('#jump', 'gracia salvos'); p.tap('#jumpGo'); p.wait_for_timeout(2500)
    st = p.evaluate("() => [document.getElementById('lsTitle').textContent, JSON.parse(localStorage.getItem('conexiones-biblia-ultimo')).t, document.getElementById('lsTitle').disabled]")
    check('una búsqueda de palabras: el título no abre los libros, y no reemplaza el último pasaje', st[1] == 'Efesios 2' and st[2] is True, st)
    p.fill('#jump', ''); p.dispatch_event('#jumpGo', 'contextmenu'); p.wait_for_timeout(300)   # (con el título sin libros: «Búsquedas recientes» de la lupa)
    p.evaluate("() => [...document.querySelectorAll('#lpMenu button')].find((b) => b.textContent.trim() === 'Búsquedas recientes').click()"); p.wait_for_timeout(400)
    st = p.evaluate("() => [document.getElementById('pkTitle').textContent, [...document.querySelectorAll('.pk-rc')].map((x) => x.textContent)]")
    check('⋮ › Recientes: las búsquedas recientes', st[0] == 'Recientes' and st[1][:2] == ['«gracia salvos»', 'Efesios 2'], st)
    p.tap('.pk-rc >> nth=1'); p.wait_for_timeout(1800)
    check('…tocar una la abre', p.evaluate("() => [document.getElementById('pkDlg').open, document.getElementById('lsTitle').textContent]") == [False, 'Efesios 2'])

    # ---------- al volver a abrir la app: ahí mismo ----------
    p.evaluate("(v) => { const t = document.querySelector('.rd-v[data-v=\"' + v + '\"]'); window.scrollTo(0, t.getBoundingClientRect().top + scrollY - 90); }", E28 + 2); p.wait_for_timeout(1500)
    was = p.evaluate("() => document.getElementById('rdRunT').textContent.trim()")
    p.goto(base); ready(p); p.wait_for_timeout(600)
    st = p.evaluate("() => [document.body.classList.contains('rd-on'), document.getElementById('lsTitle').textContent, document.getElementById('rdRunT').textContent.trim(), scrollY > 300]")
    check('al volver a abrir sin enlace: Lectura, en Efesios 2, en el versículo donde iba', st[0] and st[1] == 'Efesios 2' and st[2] == was and 'Efesios 2:' in was and st[3], [was] + st)

    # ---------- abajo: las secciones ----------
    p.tap('#tabbar .tab[data-tab="mz"]'); p.wait_for_timeout(600)
    st = p.evaluate("""() => { const d = document.getElementById('mzList'), r = d.getBoundingClientRect(), bar = d.querySelector('.tabbar.in-dlg'), br = bar && bar.getBoundingClientRect();
      return { open: d.open, full: [r.width, r.height], bar: !!bar && br.bottom === innerHeight && getComputedStyle(bar).display !== 'none', cur: bar && bar.querySelector('[aria-current="page"]').dataset.tab, main: document.querySelector('#tabbar [aria-current="page"]').dataset.tab }; }""")
    check('Memorizar abre «Mis versículos de memoria» a toda la pantalla, con la barra abajo (Memorizar marcada)', st['open'] and st['full'] == [360, 780] and st['bar'] and st['cur'] == 'mz' and st['main'] == 'mz', st)
    p.screenshot(path=OUT + 'tab_mz.png')
    p.tap('#mzList .tab[data-tab="st"]'); p.wait_for_timeout(600)
    check('…desde ahí, «Mis estudios» cambia de ventana', p.evaluate(OPEN) == ['stList'] and p.evaluate("() => document.querySelector('#stList .tabbar [aria-current=\"page\"]').dataset.tab") == 'st', p.evaluate(OPEN))
    p.tap('#stList .tab[data-tab="mk"]'); p.wait_for_timeout(600)
    check('…«Notas y marcadores» también', p.evaluate(OPEN) == ['mkList'], p.evaluate(OPEN))
    y1 = p.evaluate('scrollY')
    p.tap('#mkList .tab[data-tab="biblia"]'); p.wait_for_timeout(700)
    check('…y «Biblia» regresa al pasaje donde iba (y la de abajo marca Biblia)', p.evaluate(OPEN) == [] and p.evaluate(CUR) == 'biblia' and abs(p.evaluate('scrollY') - y1) < 2, [p.evaluate(OPEN), p.evaluate(CUR), y1, p.evaluate('scrollY')])
    y0 = p.evaluate('scrollY'); p.tap('#tabbar .tab[data-tab="biblia"]'); p.wait_for_timeout(900)
    check('tocar «Biblia» estando en la Biblia sube al principio', y0 > 300 and p.evaluate('scrollY') == 0, [y0, p.evaluate('scrollY')])

    # ---------- la voz y los avisos, encima de la barra de abajo ----------
    p.evaluate('window.__tts && (window.__tts.ms = 5000)')                    # (que no termine antes de medir)
    p.tap('#lsListen'); p.wait_for_timeout(1200)
    st = p.evaluate("() => { const t = document.getElementById('tts').getBoundingClientRect(), b = document.getElementById('tabbar').getBoundingClientRect(); return [!document.getElementById('tts').hidden, Math.round(t.bottom), Math.round(b.top)]; }")
    check('al escuchar, la barra de la voz queda encima de la de abajo (sin taparla)', st[0] and abs(st[1] - st[2]) <= 1, st)
    p.screenshot(path=OUT + 'voz.png')
    p.evaluate("() => document.getElementById('ttsStop') && document.getElementById('ttsStop').click()"); p.wait_for_timeout(300)

    # ---------- el buscador flotante ----------
    p.evaluate("() => window.scrollBy(0, 600)"); p.wait_for_timeout(400)
    p.tap('#rdRunQ'); p.wait_for_timeout(500)
    st = p.evaluate("() => { const t = document.getElementById('toolbar'), r = t.getBoundingClientRect(); return [t.classList.contains('flot'), r.left >= 0 && r.right <= innerWidth, !!document.querySelector('#toolbar #modeSeg'), document.querySelector('.tb-space') && Math.round(document.querySelector('.tb-space').getBoundingClientRect().width)]; }")
    check('la lupa de la barra: el buscador flota completo (con el modo)', st[0] and st[1] and st[2] and st[3] == 360, st)
    p.screenshot(path=OUT + 'flotante.png')
    p.fill('#jump', ''); p.dispatch_event('#jumpGo', 'contextmenu'); p.wait_for_timeout(300)   # (v81: sin «Capítulo ▾»; desde ahí, «Buscar por libro y capítulo» de la lupa)
    p.evaluate("() => [...document.querySelectorAll('#lpMenu button')].find((b) => b.textContent.trim() === 'Buscar por libro y capítulo').click()"); p.wait_for_timeout(400)
    check('…«Buscar por libro y capítulo» desde ahí abre los libros y cierra el buscador', p.evaluate("() => [document.getElementById('pkDlg').open, document.getElementById('toolbar').classList.contains('flot')]") == [True, False])
    p.tap('.pk-b[data-b="42"]'); p.wait_for_timeout(200); p.tap('.pk-grid .pk-n >> nth=2'); p.wait_for_timeout(300)
    check('…y el primer toque ya cuenta (los versículos de Juan 3)', p.evaluate("() => [document.getElementById('pkTitle').textContent, document.querySelector('.pk-sub').textContent]") == ['Seleccionar versículo', 'Juan 3'])
    p.tap('.pk-n[data-v="%d"]' % J316); p.wait_for_timeout(1800)
    check('…Juan 3:16', 'Juan 3:16' in p.evaluate("() => document.getElementById('rdRunT').textContent"), p.evaluate("() => document.getElementById('rdRunT').textContent"))

    # ---------- mantener presionada la lupa ----------
    p.evaluate("() => window.scrollTo(0, 0)"); p.wait_for_timeout(300)
    p.fill('#jump', 'Juan 3:16'); p.wait_for_timeout(200)
    bx = p.locator('#jumpGo').bounding_box(); cdp = c.new_cdp_session(p)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': bx['x'] + bx['width'] / 2, 'y': bx['y'] + bx['height'] / 2}]})
    p.wait_for_timeout(750); cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); p.wait_for_timeout(400)
    st = p.evaluate("() => { const m = document.getElementById('lpMenu'); return [!m.hidden, [...m.querySelectorAll('button')].map((x) => x.textContent.trim()), document.getElementById('lsTitle').textContent]; }")
    check('mantener presionada la lupa con «Juan 3:16»: lo que se puede hacer con el pasaje (y no lo busca)',
          st[0] and st[1] == ['Leer', 'Estudiar sus conexiones', 'Escuchar', 'Memorizar', 'Proyectar', 'Agregar a un estudio', 'Copiar el texto', 'Compartir'] and st[2] == 'Juan 3', st)
    p.screenshot(path=OUT + 'lupa_pasaje.png')
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    for q, want in [('amor de Dios', ['Buscar «amor de Dios»', 'Buscarlo en la Reina-Valera 1909', 'Compartir la búsqueda']),
                    ('G26', ['Ver dónde aparece G26', 'Compartir el enlace']), ('', ['Buscar por libro y capítulo', 'Búsquedas recientes'])]:
        p.fill('#jump', q); p.wait_for_timeout(150)
        p.dispatch_event('#jumpGo', 'contextmenu'); p.wait_for_timeout(300)
        got = p.evaluate("() => { const m = document.getElementById('lpMenu'); return m.hidden ? null : [...m.querySelectorAll('button')].map((x) => x.textContent.trim()); }")
        check('…con «%s»: %s' % (q or '(nada)', ' · '.join(want)), got == want, got)
        p.keyboard.press('Escape'); p.wait_for_timeout(150)
    p.fill('#jump', ''); p.dispatch_event('#jumpGo', 'contextmenu'); p.wait_for_timeout(300)
    p.tap('#lpMenu button >> nth=0'); p.wait_for_timeout(500)
    check('…«Buscar por libro y capítulo» abre los libros', p.evaluate("() => [document.getElementById('pkDlg').open, document.getElementById('pkTitle').textContent]") == [True, 'Libros'])
    c.close()

    # ---------- 412 px y los nombres largos ----------
    for W, cases in [(360, [('salmos-119', 'Salmos 119'), ('deuteronomio-28', 'Deuteronomio 28'), ('juan-3', 'Juan 3')]),
                     (412, [('salmos-119', 'Salmos 119'), ('deuteronomio-28', 'Deuteronomio 28'), ('1-tesalonicenses-5', '1 Tesalonicenses 5')])]:
        c = phone(W); p = watch(c.new_page())
        got = []
        for h, want in cases:
            p.goto(base + '#' + h); ready(p); got.append(p.evaluate(LAB) + [p.evaluate("() => document.documentElement.scrollWidth <= innerWidth")])
        check('%d px: el título del pasaje completo, que abre los libros, sin desbordes (%s)' % (W, ', '.join(w for _, w in cases)), got == [[w, False, True] for _, w in cases], got)   # (v81: sin «Libro ▾» ni «Cap. ▾»)
        if W == 360: p.screenshot(path=OUT + 'nombres_360.png', clip={'x': 0, 'y': 0, 'width': 360, 'height': 220})
        c.close()

    # ---------- enlaces: el modo guardado; si no hay, Lectura ----------
    c = phone(); p = watch(c.new_page())
    p.goto(base + '#romanos-8'); ready(p)
    check('un enlace sin modo guardado abre en Lectura', p.evaluate("() => document.body.classList.contains('rd-on')"))
    c.close()
    c = phone(modo='estudio'); p = watch(c.new_page())
    p.goto(base + '#romanos-8'); ready(p, '#listBody .ls-grp')
    check('…con Estudio guardado, en Estudio', not p.evaluate("() => document.body.classList.contains('rd-on')"))
    p.goto(base); ready(p)
    check('…pero al abrir la app sin enlace, Lectura (y queda guardado)', p.evaluate("() => [document.body.classList.contains('rd-on'), localStorage.getItem('conexiones-biblia-modo')]") == [True, 'lectura'])
    c.close()

    # ---------- Memorizar: con la cita, sin distracciones; compartir; quitar pide confirmarlo ----------
    c = phone(390, 844, ver='rv', permissions=['clipboard-read', 'clipboard-write']); p = watch(c.new_page())
    p.goto(base + '#juan-3'); p.wait_for_selector('.rd-v[data-v="%d"] .rd-n' % J316, timeout=60000); p.wait_for_timeout(700)
    p.evaluate("(v) => document.querySelector('.rd-v[data-v=\"' + v + '\"]').scrollIntoView({ block: 'center' })", J316); p.wait_for_timeout(300)
    p.tap('.rd-v[data-v="%d"] .rd-n' % J316); p.wait_for_timeout(500); p.tap('#rdsMz'); p.wait_for_timeout(1000)
    st = p.evaluate("() => { const t = document.getElementById('mzToast'); return [document.getElementById('mzDlg').open, document.getElementById('mzDlg').classList.contains('mz-focus'), document.getElementById('mzCite').checked, !!t && !t.hidden, t && t.textContent]; }")
    check('Memorizar empieza sin distracciones (a toda la pantalla), con «…también la cita» ya elegida', st[:4] == [True, True, True, True], st)
    p.screenshot(path=OUT + 'mz_inicio.png')
    p.tap('#mzCfg'); p.wait_for_timeout(400)   # (v81: ⋮ › Configuración; v82: abajo, a la derecha)
    check('…la opción dice «Memorizar también la cita»', p.evaluate("() => document.querySelector('#mzCite + span').textContent") == 'Memorizar también la cita', p.evaluate("() => document.querySelector('#mzCite + span').textContent"))
    p.tap('#mzFull'); p.wait_for_timeout(400)   # (v82: «Compartir», abajo a la derecha en la práctica)
    p.tap('#mzShare'); p.wait_for_timeout(600)
    clip = p.evaluate("() => navigator.clipboard.readText()")
    m = re.search(r'(#memorizar=[A-Za-z0-9_\-]+)', clip)
    check('«Compartir»: la cita, el texto y el enlace para aprenderlo', clip.startswith('Juan 3:16 (RV1909)') and 'Apréndelo de memoria en Conexiones de la Biblia:' in clip and 'https://versoconverso.github.io/Conexiones-de-la-Biblia/#memorizar=' in clip and m, clip)
    link = m.group(1) if m else ''
    p.tap('#mzExit'); p.wait_for_timeout(300)
    p.tap('#tabbar .tab[data-tab="mz"]'); p.wait_for_timeout(600)
    p.tap('#mzUl li .mzl-x:not(.mzl-sh)'); p.wait_for_timeout(300)
    st = p.evaluate("() => [document.querySelectorAll('#mzUl li .mzl-it').length, (document.querySelector('.mzl-qt') || {}).textContent, [...document.querySelectorAll('.mzl-q .btn')].map((x) => x.textContent)]")
    check('tocar la × no lo quita: pregunta «¿Quitar Juan 3:16 de tu lista?» (Cancelar · Quitar)', st == [1, '¿Quitar Juan 3:16 de tu lista?', ['Cancelar', 'Quitar']], st)
    p.screenshot(path=OUT + 'mz_quitar.png')
    p.tap('.mzl-q .btn:not(.mzl-yes)'); p.wait_for_timeout(200)
    check('…Cancelar lo deja', p.evaluate("() => [document.querySelectorAll('#mzUl li .mzl-it').length, !!document.querySelector('.mzl-q')]") == [1, False])
    p.tap('#mzUl li .mzl-x:not(.mzl-sh)'); p.wait_for_timeout(200); p.tap('.mzl-yes'); p.wait_for_timeout(300)
    st = p.evaluate("() => [document.querySelectorAll('#mzUl li .mzl-it').length, document.getElementById('mzMsg').textContent]")
    check('…Quitar lo quita (con «Deshacer»)', st[0] == 0 and 'Deshacer' in st[1], st)
    c.close()
    # el enlace, en otro teléfono
    c = phone(390, 844, ver='rv'); p = watch(c.new_page())
    p.goto(base + link); p.wait_for_selector('#mzDlg[open]', timeout=60000); p.wait_for_timeout(900)
    st = p.evaluate("() => [document.getElementById('mzTitle').textContent, (document.getElementById('mzToast') || {}).textContent || document.getElementById('mzMeta').textContent, JSON.parse(localStorage.getItem('conexiones-biblia-memorizar') || '[]').length]")
    check('el enlace, en otro dispositivo: lo agrega a su lista y lo abre para memorizarlo', 'Juan 3:16' in st[0] and 'Te compartieron este pasaje' in st[1] and st[2] == 1, st)
    p.screenshot(path=OUT + 'mz_enlace.png')
    c.close()
    # con el texto de otra versión
    own = 'Porque de tal manera amó Dios al mundo, que ha dado a su Hijo unigénito (texto de prueba).'
    item = {'v': J316, 'x': 0, 'k': 'rv', 't': 1, 'b': 0, 'd': 0, 'r': -1, 'f': -1, 'n': 0, 'c': own, 'cv': 'RV1960'}
    c = phone(390, 844, ver='rv', permissions=['clipboard-read', 'clipboard-write'])
    c.add_init_script("try { if (!sessionStorage.getItem('seed')) { sessionStorage.setItem('seed', 1); localStorage.setItem('conexiones-biblia-memorizar', %s); } } catch (e) {}" % json.dumps(json.dumps([item])))
    p = watch(c.new_page()); p.goto(base); ready(p)
    p.tap('#tabbar .tab[data-tab="mz"]'); p.wait_for_timeout(600)
    p.tap('#mzUl li .mzl-sh'); p.wait_for_timeout(600)
    clip = p.evaluate("() => navigator.clipboard.readText()")
    m = re.search(r'(#memorizar=[A-Za-z0-9_\-]+)', clip)
    check('compartir desde la lista uno con el texto de otra versión: va ese texto (RV1960)', clip.startswith('Juan 3:16 (RV1960)') and own in clip and m, clip)
    c.close()
    c = phone(390, 844, ver='rv'); p = watch(c.new_page())
    p.goto(base + (m.group(1) if m else '')); p.wait_for_selector('#mzDlg[open]', timeout=60000); p.wait_for_timeout(900)
    st = p.evaluate("() => { const a = JSON.parse(localStorage.getItem('conexiones-biblia-memorizar') || '[]'); return [a.length && a[0].c, a.length && a[0].cv, document.getElementById('mzTx').textContent.replace(/\\s+/g, ' ')]; }")
    check('…y quien lo abre lo recibe con ese texto', st[0] == own and st[1] == 'RV1960' and 'unigénito' in st[2], st)
    c.close()

    # ---------- «Mis estudios»: compartir uno desde la lista ----------
    sty = [{'id': 'abcd1234', 't': 1796100000000, 'ti': 'La segunda venida', 'de': 'Para el grupo pequeño.', 'it': [{'v': 26669, 'x': 2, 'n': 'La promesa de Jesús'}, {'v': 26932, 'x': 2, 'n': ''}]},
           {'id': 'vacio001', 't': 1796100000001, 'ti': 'Sin pasajes', 'de': '', 'it': []}]
    c = phone(390, 844, permissions=['clipboard-read', 'clipboard-write'])
    c.add_init_script("try { if (!sessionStorage.getItem('seed')) { sessionStorage.setItem('seed', 1); localStorage.setItem('conexiones-biblia-estudios', %s); } } catch (e) {}" % json.dumps(json.dumps(sty)))
    p = watch(c.new_page()); p.goto(base); ready(p)
    p.tap('#tabbar .tab[data-tab="st"]'); p.wait_for_timeout(600)
    st = p.evaluate("() => [...document.querySelectorAll('#stUl > li')].map((li) => [li.querySelector('.stl-t').textContent, !!li.querySelector('.stl-sh')])")
    check('«Mis estudios»: cada estudio con pasajes tiene su botón de compartir', st == [['Sin pasajes', False], ['La segunda venida', True]], st)
    p.screenshot(path=OUT + 'st_lista.png')
    p.tap('#stUl .stl-sh'); p.wait_for_timeout(600)
    clip = p.evaluate("() => navigator.clipboard.readText()")
    m = re.search(r'(#estudio=[A-Za-z0-9_\-]+)', clip)
    check('…comparte el estudio con su enlace, sin abrirlo (el aviso, en la lista)', clip.startswith('La segunda venida') and 'Ábrelo en Conexiones de la Biblia:' in clip and m and 'Se copió el mensaje con el enlace' in p.inner_text('#stLSt') and not p.evaluate("() => document.getElementById('stDlg').open"), [clip[:200], p.inner_text('#stLSt')])
    c.close()
    c = phone(390, 844); p = watch(c.new_page())
    p.goto(base + (m.group(1) if m else '')); p.wait_for_selector('#stDlg[open]', timeout=60000); p.wait_for_timeout(800)
    st = p.evaluate("() => [document.getElementById('stDlg').open, JSON.parse(localStorage.getItem('conexiones-biblia-estudios') || '[]').map((x) => [x.ti, x.it.length, !!x.rec])]")
    check('…y quien abre el enlace lo recibe en «Mis estudios» (para seguir con él en su teléfono)', st == [True, [['La segunda venida', 2, True]]], st)
    c.close()

    # ---------- computadora ----------
    c = ctx(b, ver='bes', modo=None, viewport={'width': 1280, 'height': 860}); p = watch(c.new_page())
    p.goto(base); ready(p)
    st = p.evaluate("""() => { const t = document.getElementById('tabbar').getBoundingClientRect(); return { tab: [Math.round(t.left), Math.round(t.width)], sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }; }""")
    check('computadora: la barra de abajo centrada (560 px), sin desplazamiento de lado', st['tab'] == [360, 560] and st['sw'] == st['cw'], st)
    p.click('#tabbar .tab[data-tab="st"]'); p.wait_for_timeout(500)
    st = p.evaluate("() => { const d = document.getElementById('stList'), r = d.getBoundingClientRect(), bar = d.querySelector('.tabbar'); return [d.open, Math.round(r.width) < 800, getComputedStyle(bar).display, document.querySelector('#tabbar [aria-current=\"page\"]').dataset.tab]; }")
    check('…«Mis estudios» como ventana (no a toda la pantalla, sin la barra de dentro)', st == [True, True, 'none', 'st'], st)
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    p.click('#lsTitle'); p.wait_for_timeout(400)
    st = p.evaluate("() => { const r = document.getElementById('pkDlg').getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; }")
    check('…«Libros» como ventana de 560 px', st[0] == 560 and st[1] <= 860, st)
    p.screenshot(path=OUT + 'compu_libros.png')
    c.close()

    check('sin errores en la consola', not errs, errs[:5])
    b.close()
print('FALLAS:', len(fails)); [print('  -', f) for f in fails]
