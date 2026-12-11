"""v112: interfaz más limpia (barra de íconos, buscador que se recoge, Lectura con franja del capítulo y deslizar,
doble toque, Editar el estudio, Memorizar)."""
import sys
from playwright.sync_api import sync_playwright
P = sys.argv[2] if len(sys.argv) > 2 else '8813'
BASE = f'http://127.0.0.1:{P}/'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
errs = []
def skip(name, ok, extra=''):
    print('SKIP (v113, cambió: ver shot113b.py) ' + name)
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
SEED = """() => { const P = (t) => __t.parsePassages(t).blocks[0];
  const L = [['Juan 3:16', 'Tema del amor', 'Nota uno'], ['Salmos 23:1', '', 'Nota dos'], ['Romanos 8:28', 'Otro título', '']];
  const it = L.map(([t, q, n]) => { const b = P(t); return [b.v0, b.v1 - b.v0, n, q]; });
  localStorage.setItem('conexiones-biblia-estudios', JSON.stringify([{ id: 'abcd1234', t: 1765000000000, ti: 'El amor de Dios', de: '', it }]));
  for (const r of ['Juan 14:27', 'Salmos 143:8', 'Isaías 41:10']) { const b = P(r); __t.mzAdd(b.v0, b.v1 - b.v0, 'rv'); }
  __t.mzStore(); }"""
NOHINT = "localStorage.setItem('conexiones-biblia-pistas', JSON.stringify({ vtap: -1, dtap: -1, swipe: -1, bibtab: -1, vhold: -1, stedit: -1, stcit: -1, st: -1, mz: -1, mzswipe: -1 }));"
INIT = "try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); localStorage.setItem('conexiones-biblia-pantalla-completa', '0'); if (!localStorage.getItem('conexiones-biblia-pistas')) " + NOHINT + " } catch (e) {}"
def setup(b, w, h, theme):
    mob = w <= 640
    ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme, has_touch=mob, is_mobile=mob, device_scale_factor=2)
    ctx.add_init_script(INIT)
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
    pg.goto(BASE + 't.html', wait_until='domcontentloaded'); pg.wait_for_timeout(300)
    pg.evaluate(SEED); pg.reload(wait_until='domcontentloaded')
    pg.wait_for_timeout(2500)
    return ctx, pg, (ctx.new_cdp_session(pg) if mob else None)
def ev(pg, js): return pg.evaluate(js)
def rect(pg, sel): return ev(pg, "(() => { const e = document.querySelector('" + sel + "'); if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; })()")
def touch(cdp, pg, pts):
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': pts[0][0], 'y': pts[0][1]}]})
    for x, y in pts[1:]:
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y}]}); pg.wait_for_timeout(16)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
def swipe(cdp, pg, x0, y0, x1, y1, steps=10):
    touch(cdp, pg, [(x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps) for i in range(steps + 1)])
def hold(cdp, pg, x, y, ms=800):
    if cdp:
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]}); pg.wait_for_timeout(ms)
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    else:
        pg.mouse.move(x, y); pg.mouse.down(); pg.wait_for_timeout(ms); pg.mouse.up()
    pg.wait_for_timeout(400)
def ctr(pg, sel):
    bb = pg.locator(sel).first.bounding_box(); return bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2
def scroll(pg, dy, n=6):
    for _ in range(n): pg.mouse.wheel(0, dy / n); pg.wait_for_timeout(60)
    pg.wait_for_timeout(600)
CHAP = "document.getElementById('rdcL').textContent"
def closeall(pg):
    ev(pg, "for (const d of [...document.querySelectorAll('dialog[open]')].reverse()) d.close()"); pg.wait_for_timeout(300)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'dark')]:
        n = f'{w} {theme}'; mob = w <= 640; S = f'{w}_{theme}'
        ctx, pg, cdp = setup(b, w, h, theme)
        # ---- abajo: solo íconos ----
        tb = ev(pg, "[...document.querySelectorAll('#tabbar .tab')].map((t) => [t.dataset.tab, t.getAttribute('aria-label'), [...t.childNodes].filter((c) => c.nodeType === 3 || (c.tagName === 'SPAN' && !c.classList.contains('cfg-ic'))).map((c) => c.textContent.trim()).join(''), Math.round((t.querySelector(':scope > svg') || t.querySelector('.cfg-ic > svg')).getBoundingClientRect().width), Math.round(t.getBoundingClientRect().width)])")
        check(f'{n} barra: 4 pestañas con nombre para lectores', all((x[1] or '').startswith(y) for x, y in zip(tb, ['Biblia', 'Lo mío', 'Memorizar', 'Perfil'])), tb)
        check(f'{n} barra: sin textos', all(x[2] == '' for x in tb), tb)
        check(f'{n} barra: íconos de 28 px', all(x[3] == 28 for x in tb), tb)
        check(f'{n} barra: las 4 del mismo ancho', max(x[4] for x in tb) - min(x[4] for x in tb) <= 1, tb)
        check(f'{n} Memorizar: la medalla', ev(pg, "!!document.querySelector('#tabbar .tab[data-tab=\"mz\"] svg path[d^=\"M5 4a1.4\"]')"))
        # ---- arriba: solo el buscador ----
        check(f'{n} sin ícono ni nombre arriba', ev(pg, "!document.querySelector('.brand, .tb-head')"))
        jb = ev(pg, "(() => { const j = document.getElementById('jump'), s = getComputedStyle(j); return [s.borderTopWidth, s.backgroundColor !== getComputedStyle(document.body).backgroundColor, !!document.getElementById('jumpBook').offsetParent, Math.round(j.getBoundingClientRect().top)]; })()")
        check(f'{n} buscador: relleno, sin borde, con libro, capítulo y versículo', jb[0] == '0px' and jb[1] and jb[2] and jb[3] < 30, jb)
        # ---- Lectura ----
        check(f'{n} Lectura: sin el título del capítulo arriba', ev(pg, "!document.querySelector('#resCard .ls-top').offsetParent"))
        r = rect(pg, '#tbMenuBtn')
        jr = rect(pg, '.toolbar .jumpbox')
        check(f'{n} ⋮ arriba a la derecha, junto al buscador', r and jr and r[0] >= jr[2] and r[1] < 40 and (not mob or r[2] >= w - 24), [r, jr])
        ch, tbr = rect(pg, '#rdChap'), rect(pg, '#tabbar')
        check(f'{n} el capítulo, encima de la barra de abajo', ev(pg, CHAP) == 'Juan 1' and ch and abs(ch[3] - tbr[1]) <= 2, [ev(pg, CHAP), ch, tbr])
        nav = ev(pg, "getComputedStyle(document.getElementById('rdcNext')).visibility")
        check(f'{n} ‹ › en la franja: ' + ('escondidos (se desliza)' if mob else 'con ratón, sí'), nav == ('hidden' if mob else 'visible'), nav)
        pg.screenshot(path=f'{OUT}/v112_lectura_{S}.png')
        # menú ⋮ de arriba
        pg.locator('#tbMenuBtn').click(); pg.wait_for_timeout(300)
        mr = rect(pg, '#lsMenu')
        check(f'{n} ⋮ abre el menú, dentro de la pantalla', mr and mr[2] <= w and mr[0] >= 0 and ev(pg, "document.getElementById('tbMenuBtn').getAttribute('aria-expanded')") == 'true', mr)
        mb = ev(pg, "(() => { const m = document.getElementById('lsMenu').getBoundingClientRect(), c = document.getElementById('rdChap').getBoundingClientRect(); return [Math.round(m.bottom), Math.round(c.top)]; })()")
        check(f'{n} el menú no queda debajo de la franja', mb[0] <= mb[1] + 1, mb)
        check(f'{n} «Escuchar» en el menú (si hay voz)', ev(pg, "document.getElementById('lsListenMi').hidden === document.getElementById('lsListen').hidden"))
        pg.screenshot(path=f'{OUT}/v112_menu_{S}.png')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
        # bajar: el buscador se recoge en una lupa y la barra de abajo se esconde; la franja baja hasta la orilla
        scroll(pg, 900)
        st = ev(pg, "(() => { const q = document.getElementById('rdRunQ'), r = q.getBoundingClientRect(), c = getComputedStyle(q).clipPath; return [document.body.classList.contains('bars-hid'), !document.getElementById('rdRun').hidden, c, Math.round(r.right)]; })()")
        skip(f'{n} al bajar: barra escondida y solo la lupa', st[0] and st[1] and 'calc' in st[2] or ('inset' in st[2] and st[2] != 'inset(0px round 999px)'), st)
        pg.wait_for_timeout(400)
        ch = rect(pg, '#rdChap')
        check(f'{n} al bajar: la franja del capítulo llega a la orilla', ch and abs(ch[3] - h) <= 2, ch)
        pg.screenshot(path=f'{OUT}/v112_bajando_{S}.png')
        x, y = ctr(pg, '#rdRunQ'); lb = rect(pg, '#rdRunQ')
        pg.mouse.click(lb[2] - 20, (lb[1] + lb[3]) / 2); pg.wait_for_timeout(400)
        skip(f'{n} tocar la lupa abre el buscador', ev(pg, "document.getElementById('toolbar').classList.contains('flot')"))
        pg.screenshot(path=f'{OUT}/v112_lupa_buscar_{S}.png')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        scroll(pg, -120, 3)
        st = ev(pg, "[document.body.classList.contains('bars-hid'), getComputedStyle(document.getElementById('rdRunQ')).clipPath, !document.getElementById('rdRun').hidden]")
        skip(f'{n} al subir: vuelven la barra y el buscador completo', not st[0] and st[2] and 'calc' not in st[1], st)
        pg.wait_for_timeout(300)
        pg.screenshot(path=f'{OUT}/v112_subiendo_{S}.png')
        ev(pg, "scrollTo(0, 0)"); pg.wait_for_timeout(500)
        # otro capítulo
        if mob:
            y0 = h * 0.45
            swipe(cdp, pg, w * 0.8, y0, w * 0.8 - 50, y0); pg.wait_for_timeout(700)
            check(f'{n} deslizar corto: no cambia', ev(pg, CHAP) == 'Juan 1', ev(pg, CHAP))
            swipe(cdp, pg, w * 0.8, y0, w * 0.2, y0 + w * 0.45); pg.wait_for_timeout(700)
            check(f'{n} deslizar en diagonal: no cambia', ev(pg, CHAP) == 'Juan 1', ev(pg, CHAP))
            swipe(cdp, pg, w * 0.85, y0, w * 0.15, y0 + 10); pg.wait_for_timeout(1200)
            check(f'{n} deslizar a la izquierda: el siguiente', ev(pg, CHAP) == 'Juan 2', ev(pg, CHAP))
            swipe(cdp, pg, w * 0.15, y0, w * 0.85, y0 - 10); pg.wait_for_timeout(1200)
            check(f'{n} deslizar a la derecha: el anterior', ev(pg, CHAP) == 'Juan 1', ev(pg, CHAP))
            swipe(cdp, pg, 8, y0, w * 0.8, y0); pg.wait_for_timeout(900)
            check(f'{n} desde la orilla: no cambia', ev(pg, CHAP) == 'Juan 1', ev(pg, CHAP))
        else:
            pg.locator('#rdcNext').click(); pg.wait_for_timeout(1200)
            check(f'{n} › : el siguiente', ev(pg, CHAP) == 'Juan 2', ev(pg, CHAP))
            pg.locator('#rdcPrev').click(); pg.wait_for_timeout(1200)
            check(f'{n} ‹ : el anterior', ev(pg, CHAP) == 'Juan 1', ev(pg, CHAP))
        ev(pg, "scrollTo(0, 0)"); pg.wait_for_timeout(500)
        # doble toque: marcador
        V = "#listBody .rd-v[data-v]"
        vv = ev(pg, "+document.querySelectorAll('" + V + "')[3].dataset.v")
        x, y = ev(pg, "(() => { const r = document.querySelectorAll('" + V + "')[3].getClientRects()[0]; return [r.left + Math.min(40, r.width / 2), r.top + r.height / 2]; })()")
        def dtap():
            if mob: pg.touchscreen.tap(x, y); pg.wait_for_timeout(120); pg.touchscreen.tap(x, y)
            else: pg.mouse.dblclick(x, y)
        MK = "(JSON.parse(localStorage.getItem('conexiones-biblia-marcadores') || '{}')[" + str(vv) + "] || {}).c || ''"
        dtap(); pg.wait_for_timeout(250)
        pg.screenshot(path=f'{OUT}/v112_doble_toque_{S}.png')
        pg.wait_for_timeout(500)
        mk = ev(pg, "(() => { const m = __t.mkLoad ? __t.mkLoad() : null; return m && m[" + str(vv) + "] ? m[" + str(vv) + "].c : ''; })()")
        check(f'{n} doble toque: marcado en amarillo, sin abrir la hoja', mk == 'amarillo' and not ev(pg, "document.getElementById('rdSheet').open"), [mk])
        check(f'{n} el versículo se ve marcado', ev(pg, "document.querySelectorAll('" + V + "')[3].dataset.mk") == 'amarillo')
        pg.wait_for_timeout(2500)
        dtap(); pg.wait_for_timeout(700)
        mk = ev(pg, "(() => { const m = __t.mkLoad(); return m[" + str(vv) + "] ? m[" + str(vv) + "].c : ''; })()")
        check(f'{n} otra vez: se quita', mk == '' and not ev(pg, "document.getElementById('rdSheet').open"), mk)
        pg.wait_for_timeout(500)
        if mob: pg.touchscreen.tap(x, y)
        else: pg.mouse.click(x, y)
        pg.wait_for_timeout(150); early = ev(pg, "document.getElementById('rdSheet').open")
        pg.wait_for_timeout(500)
        check(f'{n} un toque: la hoja (un momento después)', ev(pg, "document.getElementById('rdSheet').open"), early)
        closeall(pg)
        # ---- Biblia: otro toque cambia entre Lectura y Estudio ----
        def tab(k):
            sel = 'dialog[open] .tabbar.in-dlg' if mob and ev(pg, "!!document.querySelector('dialog[open] .tabbar.in-dlg')") else '#tabbar'
            pg.locator(f'{sel} .tab[data-tab="{k}"]').click(); pg.wait_for_timeout(700)
        tab('biblia')
        check(f'{n} Biblia (ya en Lectura): pasa a Estudio', ev(pg, "!document.body.classList.contains('rd-on')"))
        check(f'{n} Estudio: con la franja del capítulo (v113)', ev(pg, "!document.getElementById('rdChap').hidden"))
        pg.wait_for_timeout(1500)
        pg.screenshot(path=f'{OUT}/v112_estudio_{S}.png')
        scroll(pg, 900)
        pg.screenshot(path=f'{OUT}/v112_estudio_bajando_{S}.png')
        st = ev(pg, "[document.body.classList.contains('bars-hid'), getComputedStyle(document.getElementById('rdRunQ')).clipPath]")
        skip(f'{n} Estudio al bajar: también solo la lupa', st[0] and 'calc' in st[1], st)
        ev(pg, "scrollTo(0, 0)"); pg.wait_for_timeout(400)
        tab('mz')
        check(f'{n} Memorizar abierto', ev(pg, "document.getElementById('mzList').open"))
        if mob: tab('biblia')
        else: pg.locator('#mzLX').click(); pg.wait_for_timeout(500)
        check(f'{n} Biblia desde Memorizar: vuelve a Estudio (donde estaba)', ev(pg, "!document.querySelector('dialog[open]') && !document.body.classList.contains('rd-on')"))
        tab('biblia')
        check(f'{n} y otro toque: Lectura', ev(pg, "document.body.classList.contains('rd-on')"))
        pg.wait_for_timeout(2500)
        # ---- Editar el estudio ----
        ev(pg, "__t.stOpen(__t.stGet('abcd1234'), true)"); pg.wait_for_timeout(800)
        vis = ev(pg, "[...document.querySelectorAll('#stEditBox .std-lb, #stEditBox > h3')].filter((e) => e.offsetParent).length")
        check(f'{n} Editar el estudio: sin etiquetas', vis == 0, vis)
        bd = ev(pg, "[...document.querySelectorAll('#stTi, #stDeIn, #stEditBox .std-qin, #stEditBox .std-nin, #stAddIn')].map((e) => getComputedStyle(e).borderTopWidth)")
        check(f'{n} cuadros sin borde', all(x == '0px' for x in bd), bd)
        check(f'{n} Eliminar: solo el cesto', ev(pg, "(() => { const b = document.getElementById('stDel'); return !!b.querySelector('svg') && !b.textContent.trim(); })()"))
        pg.screenshot(path=f'{OUT}/v112_editar_estudio_{S}.png')
        pg.locator('#stEdOl .std-cl').first.click(); pg.wait_for_timeout(700)
        check(f'{n} tocar la cita: su texto abajo', ev(pg, "!!document.querySelector('#stEdOl .std-ec[data-k=\"0\"] .std-ptx') && document.querySelector('#stEdOl .std-cl').getAttribute('aria-expanded') === 'true'"))
        check(f'{n} y no se vuelve cuadro', ev(pg, "!document.querySelector('#stEdOl .std-cin')"))
        pg.screenshot(path=f'{OUT}/v112_cita_texto_{S}.png')
        x, y = ctr(pg, '#stEdOl .std-cl')
        hold(cdp, pg, x, y)
        cc = ev(pg, "(() => { const i = document.querySelector('#stEdOl .std-cin'); return [!!i, document.activeElement === i, !!(i && i.closest('form').querySelector('.bkin')), document.activeElement && document.activeElement.className]; })()")
        check(f'{n} mantener presionada la cita: el buscador de cita (con libro, capítulo y versículo)', cc[0] and cc[1] and cc[2], cc)
        pg.screenshot(path=f'{OUT}/v112_cita_cambiar_{S}.png')
        pg.locator('#stEdOl .std-cin').fill('Juan 3:17'); pg.keyboard.press('Enter'); pg.wait_for_timeout(600)
        check(f'{n} la cita cambia', ev(pg, "__t.stGet('abcd1234').it[0].v") == ev(pg, "__t.parsePassages('Juan 3:17').blocks[0].v0"))
        closeall(pg)
        # ---- Memorizar ----
        tab('mz'); pg.wait_for_timeout(300)
        check(f'{n} Memorizar: el título', ev(pg, "document.getElementById('mzLTitle').textContent") == 'Memorizar')
        dots = ev(pg, "[...document.querySelectorAll('#mzUl .mz-dot')].map((d) => d.className)")
        check(f'{n} un punto de color por versículo, sin etiqueta', len(dots) == 3 and not ev(pg, "document.querySelector('#mzUl .mz-st')"), dots)
        g = ev(pg, "(() => { const b = document.getElementById('mzGo'), r = b.getBoundingClientRect(); return [b.textContent.trim(), Math.round(r.right), Math.round(r.bottom)]; })()")
        check(f'{n} «Repasar 3»', g[0] == 'Repasar 3', g)
        if mob:
            tt = rect(pg, 'dialog[open] .tabbar.in-dlg')
            check(f'{n} «Repasar» flotante abajo a la derecha, sobre la barra', g[1] >= w - 20 and tt and tt[1] - 30 <= g[2] <= tt[1] - 8, [g, tt])
        pg.screenshot(path=f'{OUT}/v112_memorizar_{S}.png')
        if mob:
            r = rect(pg, '#mzUl li.mzl-sw')
            swipe(cdp, pg, r[2] - 80, r[1] + 30, r[2] - 200, r[1] + 32); pg.wait_for_timeout(400)
            check(f'{n} deslizar a la izquierda: el cesto rojo', ev(pg, "document.querySelector('#mzUl li.mzl-sw').classList.contains('sw-open')"))
            pg.screenshot(path=f'{OUT}/v112_memorizar_deslizar_{S}.png')
            lab = ev(pg, "document.querySelector('#mzUl li.mzl-sw .stl-t').textContent")
            d = rect(pg, '#mzUl li.mzl-sw .mzl-del')
            pg.mouse.click((d[0] + d[2]) / 2, (d[1] + d[3]) / 2); pg.wait_for_timeout(500)
            check(f'{n} tocar el cesto: se quita, con «Deshacer»', ev(pg, "document.querySelectorAll('#mzUl li.mzl-sw').length") == 2 and 'Deshacer' in ev(pg, "document.getElementById('mzMsg').textContent"), lab)
            pg.locator('#mzMsg .linkbtn').click(); pg.wait_for_timeout(400)
            check(f'{n} Deshacer lo regresa', ev(pg, "document.querySelectorAll('#mzUl li.mzl-sw').length") == 3)
            r = rect(pg, '#mzUl li.mzl-sw')
            swipe(cdp, pg, r[2] - 80, r[1] + 30, r[2] - 120, r[1] + 30); pg.wait_for_timeout(400)
            swipe(cdp, pg, r[2] - 150, r[1] + 30, r[2] - 60, r[1] + 30); pg.wait_for_timeout(400)
            check(f'{n} deslizar de regreso: se cierra', not ev(pg, "document.querySelector('#mzUl li.sw-open')"))
        pg.locator('#mzUl .mzl-it').first.click(); pg.wait_for_timeout(800)
        check(f'{n} tocar uno: se practica', ev(pg, "document.getElementById('mzDlg').open"))
        closeall(pg)
        ctx.close()
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
