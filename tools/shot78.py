"""v78: Proyectar sin la pantalla completa del navegador (solo si se pide, en la computadora). Memorizar siempre desde
«Leer»; en «De memoria» los controles no se esconden solos. Griego/Hebreo (y los estudios y la nota del versículo): la página
va a ellos. Un estudio: Compartir, Proyectar, Copiar el texto y Editar en ⋮. Los mismos íconos para lo mismo."""
import sys, os, json, re
sys.path.insert(0, '.'); sys.path.insert(0, './rojo')
from fontpeek import ctx
import vref
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots78/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:500] if info != '' else ''))
    if not cond: fails.append(name)
R = vref.parse_usfm_ref
J316, J146, H412, L2343 = R('JHN 3:16'), R('JHN 14:6'), R('HEB 4:12'), R('LUK 23:43')
STEP = "() => { const b = [...document.querySelectorAll('#mzSeg [data-p]')].find((x) => x.getAttribute('aria-pressed') === 'true'); return b && b.dataset.p; }"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
        return p
    def phone(w=390, h=844, ver='rv', seed=None, **kw):
        c = ctx(b, ver=ver, modo=None, viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True, **kw)
        if seed:
            c.add_init_script("try { if (!sessionStorage.getItem('seed')) { sessionStorage.setItem('seed', 1); const o = %s; for (const k in o) localStorage.setItem(k, typeof o[k] === 'string' ? o[k] : JSON.stringify(o[k])); } } catch (e) {}" % json.dumps(seed))
        return c
    def ready(p, sel='#listBody .rd-v'):
        p.wait_for_selector(sel, timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(700)

    sty = [{'id': 'abcd1234', 't': 1796100000000, 'ti': 'La segunda venida', 'de': '', 'it': [{'v': J146, 'x': 0, 'n': 'El camino'}, {'v': J316, 'x': 0, 'n': ''}]}]
    mzs = [{'v': H412, 'x': 0, 'k': 'rv', 't': 1, 'b': 1, 'd': 0, 'r': 1, 'f': -1, 'n': 2}, {'v': J316, 'x': 0, 'k': 'rv', 't': 2, 'b': 1, 'd': 0, 'r': 1, 'f': -1, 'n': 1}]
    notas = {str(J316): {'c': 'verde', 'n': 'Mi nota de prueba', 't': 1}}
    c = phone(seed={'conexiones-biblia-estudios': sty, 'conexiones-biblia-memorizar': mzs, 'conexiones-biblia-notas': notas})
    p = watch(c.new_page())
    p.goto(base + '#juan-3'); ready(p)

    # ---------- los íconos: el mismo para lo mismo ----------
    p.tap('.rd-v[data-v="%d"] .rd-n' % J146 if False else '.rd-v[data-v="%d"] .rd-n' % J316); p.wait_for_timeout(700)
    ic = p.evaluate("""() => { const q = (s) => { const e = document.querySelector(s); return e ? e.innerHTML.replace(/\\s+/g, ' ') : null; };
      return { tabMz: q('#tabbar .tab[data-tab="mz"] svg'), lsMz: q('#lsMz svg'), lsMzList: q('#lsMzList svg'), rdsMz: q('#rdsMz svg'),
        tabSt: q('#tabbar .tab[data-tab="st"] svg'), lsStList: q('#lsStList svg'), stBarT: q('#stBarT svg'),
        lsStAdd: q('#lsStAdd svg'), rdsStAdd: q('#rdsStAdd svg'), rdsNote: q('#rdsNoteBtn svg'),
        tabBib: q('#tabbar .tab[data-tab="biblia"] svg'), lsChap: q('#lsChap svg'), rdsChap: q('#rdsChap svg'), stRead: q('#stRead svg'),
        rdNt: q('.rd-v .rd-nt svg'), glyph: document.body.innerText.includes('✎'),
        mzGo: q('#mzGo svg') }; }""")
    check('Memorizar: el mismo ícono (la cabeza con un resplandor) abajo, en ⋮ y en la hoja del versículo', ic['tabMz'] and ic['tabMz'] == ic['lsMz'] == ic['rdsMz'] and ic['lsMzList'] is None and 'circle' in ic['tabMz'] and 'M13.8 11.3h1.2' in ic['tabMz'], ic['tabMz'])
    check('Mis estudios: la misma carpeta abajo y en la barra del estudio (v82: ya no en ⋮)', ic['tabSt'] and ic['tabSt'] == ic['stBarT'] and ic['lsStList'] is None, [ic['tabSt'][:60], ic['stBarT'][:60]])
    check('Agregar a un estudio: la carpeta con +, en ⋮ y en la hoja', ic['lsStAdd'] and ic['lsStAdd'] == ic['rdsStAdd'] and 'M18 14.5v6M15 17.5h6' in ic['lsStAdd'], ic['lsStAdd'])
    check('Leer: el mismo libro abierto abajo («Biblia»), en ⋮, en la hoja y en el estudio', ic['tabBib'] and ic['tabBib'] == ic['lsChap'] == ic['rdsChap'] == ic['stRead'], [ic['tabBib'][:50], ic['lsChap'][:50]])
    check('la nota: una hoja con renglones, en la hoja del versículo y junto al versículo en Lectura (ya sin «✎»)', ic['rdsNote'] and ic['rdsNote'] == ic['rdNt'] and 'M13.5 19.5V14H19' in ic['rdNt'] and not ic['glyph'], [ic['rdsNote'], ic['rdNt'], ic['glyph']])
    check('«Repasar los de hoy» conserva las flechas en círculo (es repasar, no memorizar algo nuevo)', 'M19.5 12a7.5 7.5 0 0 1-12.8 5.3' in (ic['mzGo'] or ''), ic['mzGo'])
    p.screenshot(path=OUT + 'hoja_iconos.png')
    p.evaluate("() => document.getElementById('rdsClose').click()"); p.wait_for_timeout(300)
    p.fill('#jump', 'Juan 3:16'); p.dispatch_event('#jumpGo', 'contextmenu'); p.wait_for_timeout(300)
    qm = p.evaluate("() => Object.fromEntries([...document.querySelectorAll('#lpMenu button')].map((x) => [x.textContent.trim(), x.querySelector('svg').innerHTML.replace(/\\s+/g, ' ')]))")
    check('…y en el menú de la lupa: Memorizar, Agregar a un estudio y Leer, iguales', qm.get('Memorizar') == ic['tabMz'] and qm.get('Agregar a un estudio') == ic['lsStAdd'] and qm.get('Leer') == ic['tabBib'], list(qm))
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    p.fill('#jump', 'Juan 3:16'); p.press('#jump', 'Enter'); p.wait_for_timeout(900)   # (para que haya búsquedas recientes; Intro busca aunque el menú se acabe de cerrar)
    p.fill('#jump', ''); p.dispatch_event('#jumpGo', 'contextmenu'); p.wait_for_timeout(300)
    qm2 = p.evaluate("() => Object.fromEntries([...document.querySelectorAll('#lpMenu button')].map((x) => [x.textContent.trim(), x.querySelector('svg').innerHTML.replace(/\\s+/g, ' ')]))")
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    p.evaluate("() => window.scrollTo(0, 0)"); p.wait_for_timeout(200)
    p.tap('#lsTitle'); p.wait_for_timeout(300); p.tap('#pkMenuBtn'); p.wait_for_timeout(200)   # (v81: el título del pasaje abre los libros)
    rc = p.evaluate("() => document.querySelector('#pkMenu [data-pk=\"rc\"] svg').innerHTML.replace(/\\s+/g, ' ')")
    check('Recientes: el mismo reloj con su flecha, en la lupa y en los libros', qm2.get('Búsquedas recientes') == rc, [list(qm2), qm2.get('Búsquedas recientes'), rc])
    p.keyboard.press('Escape'); p.wait_for_timeout(150); p.keyboard.press('Escape'); p.wait_for_timeout(300)

    # ---------- un estudio: «Ver los pasajes» a la vista; lo demás, en ⋮ ----------
    p.tap('#tabbar .tab[data-tab="st"]'); p.wait_for_timeout(500)
    p.tap('#stUl .stl-it'); p.wait_for_timeout(700)
    st = p.evaluate("""() => ({ acts: [...document.querySelectorAll('#stDlg .std-acts button')].map((x) => [x.textContent.trim(), x.classList.contains('pri')]),
      head: [...document.querySelectorAll('#stDlg .src-head > *')].map((x) => x.id || x.className), menu: document.getElementById('stMenu').hidden })""")
    check('al abrir un estudio, a la vista solo «Ver los pasajes» (y arriba, ⋮ junto a ×)', st['acts'] == [['Ver los pasajes', True]] and st['head'] == ['stTitle', 'menu std-mbox', 'stX'] and st['menu'], st)
    p.screenshot(path=OUT + 'estudio.png')
    p.tap('#stMenuBtn'); p.wait_for_timeout(300)
    st = p.evaluate("() => [document.getElementById('stMenu').hidden, [...document.querySelectorAll('#stMenu button')].map((x) => x.textContent.trim()), document.getElementById('stMenuBtn').getAttribute('aria-expanded')]")
    check('⋮: Compartir, Proyectar, Copiar el texto y Editar', st == [False, ['Compartir', 'Proyectar', 'Copiar el texto', 'Editar'], 'true'], st)
    p.screenshot(path=OUT + 'estudio_menu.png')
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    check('…Esc cierra solo el menú (el estudio sigue abierto)', p.evaluate("() => [document.getElementById('stMenu').hidden, document.getElementById('stDlg').open]") == [True, True])
    p.tap('#stMenuBtn'); p.wait_for_timeout(200); p.tap('#stTitle'); p.wait_for_timeout(300)
    check('…tocar fuera lo cierra', p.evaluate("() => [document.getElementById('stMenu').hidden, document.getElementById('stDlg').open]") == [True, True])
    p.tap('#stMenuBtn'); p.wait_for_timeout(200); p.tap('#stMenu #stEdit'); p.wait_for_timeout(400)
    check('«Editar» (en ⋮): a editar; el ⋮ se esconde mientras', p.evaluate("() => [!document.getElementById('stEditBox').hidden, document.getElementById('stMenuBtn').hidden, document.getElementById('stMenu').hidden]") == [True, True, True])
    p.tap('#stDone'); p.wait_for_timeout(400)
    check('…con «Listo», vuelve el ⋮', p.evaluate("() => [document.getElementById('stEditBox').hidden, document.getElementById('stMenuBtn').hidden]") == [True, False])

    # ---------- Proyectar: sin la pantalla completa del navegador ----------
    p.tap('#stMenuBtn'); p.wait_for_timeout(200); p.tap('#stMenu #stProj'); p.wait_for_timeout(1200)
    st = p.evaluate("() => ({ pj: document.getElementById('pj').open, fs: document.fullscreenElement, btn: !document.getElementById('pjFs').hidden, w: Math.round(document.getElementById('pj').getBoundingClientRect().width), h: Math.round(document.getElementById('pj').getBoundingClientRect().height) })")
    check('Proyectar (desde ⋮ del estudio): ocupa la ventana, sin pedir la pantalla completa del navegador (sin su aviso), y en el teléfono sin ese botón', st['pj'] and st['fs'] is None and not st['btn'] and st['w'] == 390 and st['h'] == 844, st)
    p.screenshot(path=OUT + 'proyectar.png')
    p.keyboard.press('Escape'); p.wait_for_timeout(400)
    p.evaluate("() => { for (const d of document.querySelectorAll('dialog[open]')) d.close(); }"); p.wait_for_timeout(300)

    # ---------- Memorizar: siempre desde «Leer» ----------
    p.tap('#tabbar .tab[data-tab="mz"]'); p.wait_for_timeout(500)
    p.tap('#mzUl li:first-child .mzl-it'); p.wait_for_timeout(1200)
    check('un pasaje que ya se practicó (Hebreos 4:12) abre en «Leer»', p.evaluate(STEP) == 'leer' and p.evaluate("() => document.getElementById('mzDlg').classList.contains('mz-focus')"), p.evaluate(STEP))
    p.evaluate("() => document.getElementById('mzX').click()"); p.wait_for_timeout(400)   # (queda la lista)
    p.tap('#mzGo'); p.wait_for_timeout(1200)
    check('«Repasar los de hoy»: el primero, en «Leer»', p.evaluate(STEP) == 'leer', p.evaluate(STEP))
    # De memoria con el teclado abierto (la ventana más baja): los controles no se esconden; la palabra que sigue, a la vista
    p.evaluate("() => document.querySelector('#mzSeg [data-p=\"memoria\"]').click()"); p.wait_for_timeout(500)
    p.set_viewport_size({'width': 390, 'height': 470}); p.wait_for_timeout(4500)
    st = p.evaluate("() => ({ calm: document.getElementById('mzDlg').classList.contains('mz-calm'), op: getComputedStyle(document.getElementById('mzFoot')).opacity, foc: document.activeElement && document.activeElement.id })")
    check('De memoria, con el teclado abierto: a los 4 segundos los controles se esconden (v81), y se sigue escribiendo', st['calm'] and st['op'] == '0' and st['foc'] == 'mzIn', st)
    ini = p.evaluate("() => [...document.querySelectorAll('#mzTx .mz-w .mz-a')].map((a) => a.textContent).join('')")
    p.keyboard.type(ini[:24], delay=15); p.wait_for_timeout(600)
    st = p.evaluate("() => { const w = document.querySelector('#mzTx .mz-w.cur'), f = document.getElementById('mzFoot').getBoundingClientRect(), r = w && w.getBoundingClientRect(); return [r && Math.round(r.bottom), Math.round(f.top), r && Math.round(r.top), document.getElementById('mzDlg').classList.contains('mz-calm')]; }")
    check('…al escribir, la palabra que sigue queda arriba de los controles, aunque estén escondidos (al mostrarlos, nada se encima)', st[0] is not None and st[0] <= st[1] and st[2] >= 0, st)
    p.screenshot(path=OUT + 'memoria_teclado.png')
    p.set_viewport_size({'width': 390, 'height': 844}); p.wait_for_timeout(400)
    p.evaluate("() => { for (const d of document.querySelectorAll('dialog[open]')) d.close(); }"); p.wait_for_timeout(300)
    p.evaluate("() => document.querySelector('#mzSeg [data-p=\"leer\"]').click()")
    c.close()

    # ---------- Griego/Hebreo desde el encabezado fijo: la página va a las palabras ----------
    c = phone(seed={'conexiones-biblia-modo': 'estudio', 'conexiones-biblia-notas': {str(L2343): {'n': 'Hoy', 't': 1}}})
    p = watch(c.new_page())
    p.goto(base + '#lucas-23:43'); ready(p, '#listBody .lv-head .og-btn')
    p.tap('.ls-grp > .lv-head .og-btn'); p.wait_for_timeout(900)
    st = p.evaluate("() => [Math.round(scrollY), !!document.querySelector('.ls-grp > .og')]")
    check('con el versículo arriba, a la vista: «Griego» abre las palabras ahí mismo, sin mover la página', st[1] and st[0] < 5, st)
    p.tap('.ls-grp > .lv-head .og-btn'); p.wait_for_timeout(400)
    p.evaluate("() => window.scrollBy(0, 1400)"); p.wait_for_timeout(600)
    y0 = p.evaluate("() => Math.round(scrollY)")
    p.tap('.ls-grp > .lv-head .og-btn'); p.wait_for_timeout(1500)
    st = p.evaluate("() => { const o = document.querySelector('.ls-grp > .og'), h = document.querySelector('.ls-grp > .lv-head'); return [o && Math.round(o.getBoundingClientRect().top), Math.round(h.getBoundingClientRect().bottom), Math.round(scrollY), o && o.querySelectorAll('.og-w').length]; }")
    check('leyendo más abajo (el versículo fijo arriba), «Griego» lleva la página a sus palabras, justo debajo del versículo', st[0] is not None and abs(st[0] - st[1]) <= 2 and st[2] < y0 - 300 and st[3] > 5, [y0] + st)
    p.screenshot(path=OUT + 'griego.png')
    p.tap('.ls-grp > .lv-head .og-btn'); p.wait_for_timeout(400)
    p.evaluate("() => window.scrollBy(0, 1400)"); p.wait_for_timeout(600)
    y0 = p.evaluate("() => Math.round(scrollY)")
    p.tap('.ls-grp > .lv-head .lv-nb'); p.wait_for_timeout(1200)
    st = p.evaluate("() => { const o = document.querySelector('.ls-grp > .lv-ntp'), h = document.querySelector('.ls-grp > .lv-head'); return [o && Math.round(o.getBoundingClientRect().top), Math.round(h.getBoundingClientRect().bottom), Math.round(scrollY), o && o.textContent.trim()]; }")
    check('…lo mismo con la nota del versículo', st[0] is not None and abs(st[0] - st[1]) <= 2 and st[2] < y0 - 300 and 'Hoy' in (st[3] or ''), [y0] + st)
    c.close()

    # ---------- computadora: el botón de pantalla completa, solo si se pide ----------
    c = ctx(b, ver='rv', modo=None, viewport={'width': 1280, 'height': 860}); p = watch(c.new_page())
    p.goto(base + '#juan-3'); ready(p)
    p.click('#lsMenuBtn'); p.wait_for_timeout(200); p.click('#lsProj'); p.wait_for_timeout(1200)
    st = p.evaluate("() => ({ pj: document.getElementById('pj').open, fs: document.fullscreenElement, btn: !document.getElementById('pjFs').hidden })")
    check('computadora: Proyectar tampoco pide la pantalla completa al abrir; el botón queda para quien la quiera', st['pj'] and st['fs'] is None and st['btn'], st)
    c.close()

    check('sin errores en la consola', not errs, errs[:5])
    b.close()
print('FALLAS:', len(fails)); [print('  -', f) for f in fails]
