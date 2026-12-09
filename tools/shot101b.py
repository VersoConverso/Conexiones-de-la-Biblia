"""v101 (estudios): varias citas con un mismo título, cada una con su nota."""
import sys, json
from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8795/'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
KEY = 'conexiones-biblia-estudios'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
SEED = """() => { const P = (t) => __t.parsePassages(t).blocks[0]; const it = [['Juan 4:8', 'Lo que importa', 'Nota 1'], ['1 Corintios 2:9', 'Promesa', 'Para los que lo aman.'], ['Romanos 6:23', '', 'Nota 3']].map(([t, q, n]) => { const b = P(t); return q ? [b.v0, b.v1 - b.v0, n, q] : [b.v0, b.v1 - b.v0, n]; });
  localStorage.setItem('conexiones-biblia-estudios', JSON.stringify([{ id: 'abcd1234', t: 1765000000000, ti: 'Pecado es amar', de: 'Clase del sábado', it }])); }"""
OLDHASH = "(x) => '#estudio=' + __t.stHash.toString().length && null"
def setup(b, w, h, theme, url='t.html'):
    ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme)
    ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); } catch (e) {}")
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
    pg.goto(BASE + url, wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    return ctx, pg
def items(pg): return pg.evaluate("__t.stGet('abcd1234').it.map((p) => [p.v, p.x, p.q, p.n, p.g || 0])")
def labs(pg): return pg.evaluate("[...document.querySelectorAll('#stEdOl .std-cn')].map((e) => e.closest('.std-cit').getAttribute('aria-label').replace('Ver el texto de ', ''))")
def stored(pg): return pg.evaluate(f"JSON.parse(localStorage.getItem('{KEY}'))[0].it")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    first = True
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'dark')]:
        n = f'{w} {theme}'
        ctx, pg = setup(b, w, h, theme)
        pg.evaluate(SEED); pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        it0 = items(pg)
        if first:
            # ---- lo de antes, igual ----
            check('estudio guardado antes: 3 citas, cada una con su título', len(it0) == 3 and all(x[4] == 0 for x in it0) and it0[0][2] == 'Lo que importa')
            old = pg.evaluate("""() => { const x = __t.stGet('abcd1234'); const B = (str) => { const u = new TextEncoder().encode(str); let b = ''; for (let i = 0; i < u.length; i++) b += String.fromCharCode(u[i]); return btoa(b).replace(/\\+/g, '-').replace(/\\//g, '_').replace(/=+$/, ''); };
              return '#estudio=' + B(JSON.stringify({ v: 1, id: x.id, t: x.t, ti: x.ti, de: x.de || undefined, it: x.it.map((p) => (p.q ? [p.v, p.x, p.n || '', p.q] : p.n ? [p.v, p.x, p.n] : [p.v, p.x])) })) === __t.stHash(x); }""")
            check('sin títulos con varias citas, el enlace es idéntico al de antes', old)
            check('el enlace de antes se abre igual', pg.evaluate("(() => { const x = __t.stGet('abcd1234'), y = __t.stDecode(__t.stHash(x).slice(9)); return JSON.stringify(y.it) === JSON.stringify(x.it); })()"))
        pg.evaluate("__t.stOpen(__t.stGet('abcd1234'), false)"); pg.wait_for_timeout(1200)
        check(f'{n} ver: el título arriba de la cita', pg.evaluate("(() => { const li = document.querySelector('#stOl > li'); return li.firstElementChild.classList.contains('std-th') && !!li.querySelector('.std-th > .std-q') && li.querySelectorAll('.std-c').length === 1; })()"))
        pg.screenshot(path=f'{OUT}/v101_estudio_antes_{w}_{theme}.png')
        pg.evaluate("document.getElementById('stEdit').click()"); pg.wait_for_timeout(600)
        # ---- «Otra cita con este título» en el primero ----
        en = pg.evaluate("[...document.querySelectorAll('#stEdOl .std-n')].map((e) => e.textContent + (e.closest('.std-qh') ? 't' : 'c')).join()")
        check(f'{n} editar: el número junto a cada título, no en las citas', en == '1t,2t,3t', en)
        pg.locator('#stEdOl .std-more').first.click(); pg.wait_for_timeout(300)
        check(f'{n} el cuadro de otra cita se abre con el libro dentro', pg.evaluate("(() => { const i = document.activeElement; return i.classList.contains('std-gin') && !!i.closest('.bkbox').querySelector('.bkin'); })()"))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        check(f'{n} Esc cierra solo el cuadro, no el estudio', pg.evaluate("document.getElementById('stDlg').open && !document.querySelector('#stEdOl .std-gin')"))
        pg.locator('#stEdOl .std-more').first.click(); pg.wait_for_timeout(300)
        pg.keyboard.type('Romanos 3:23; 1 Juan 4:20'); pg.wait_for_timeout(200)
        pg.evaluate("(() => { const d = document.getElementById('stDlg'), li = document.querySelector('#stEdOl > li'); li.scrollIntoView({ block: 'start' }); d.scrollTop -= 70; })()"); pg.wait_for_timeout(300)
        pg.screenshot(path=f'{OUT}/v101_otra_cita_{w}_{theme}.png')
        pg.fill('#stEdOl .std-gin', '')
        pg.keyboard.type('Juan 4:8'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
        check(f'{n} la misma cita no se repite con el mismo título', pg.evaluate("document.querySelector('#stEdOl .std-gmsg').textContent") == 'Ya está con este título.')
        pg.fill('#stEdOl .std-gin', 'Romanos 3:23; 1 Juan 4:20'); pg.keyboard.press('Enter'); pg.wait_for_timeout(500)
        it1 = items(pg)
        check(f'{n} se agregaron dos citas al primer título', len(it1) == 5 and it1[1][4] == 1 and it1[2][4] == 1 and it1[1][2] == '' and it1[0][2] == 'Lo que importa', it1)
        check(f'{n} el cursor queda en la nota de la nueva cita', pg.evaluate("document.activeElement.classList.contains('std-nin') && document.activeElement.dataset.k === '1'"))
        pg.keyboard.type('Todos pecaron.'); pg.wait_for_timeout(900)
        check(f'{n} la nota de la nueva cita se guarda', stored(pg)[1][2] if isinstance(stored(pg)[1], list) else stored(pg)[1]['n'] == 'Todos pecaron.')
        check(f'{n} en el dispositivo queda g: 1', stored(pg)[1].get('g') == 1, stored(pg)[1])
        pg.evaluate("document.activeElement.blur()")
        pg.evaluate("(() => { const d = document.getElementById('stDlg'), li = document.querySelector('#stEdOl > li'); li.scrollIntoView({ block: 'start' }); d.scrollTop -= 70; })()"); pg.wait_for_timeout(900)
        pg.screenshot(path=f'{OUT}/v101_editar_grupo_{w}_{theme}.png')
        # ---- mover dentro del título ----
        pg.locator('#stEdOl .std-ib[data-a="up"][data-k="1"]').click(); pg.wait_for_timeout(300)
        it2 = items(pg)
        check(f'{n} subir dentro del título: el título se queda arriba', it2[0][:2] == it1[1][:2] and it2[0][2] == 'Lo que importa' and it2[1][4] == 1 and it2[1][2] == '', it2)
        # ---- desde la orilla, queda aparte (con Deshacer) ----
        pg.locator('#stEdOl .std-ib[data-a="up"][data-k="0"]').click(); pg.wait_for_timeout(300)
        it3 = items(pg)
        check(f'{n} subir la primera: queda aparte, sin título', it3[0][:2] == it2[0][:2] and it3[0][4] == 0 and it3[0][2] == '' and it3[1][2] == 'Lo que importa' and it3[1][4] == 0, it3)
        check(f'{n} aviso con Deshacer', 'quedó aparte' in pg.evaluate("document.getElementById('stAddMsg').textContent") and pg.locator('#stUndo').count() == 1)
        pg.locator('#stUndo').click(); pg.wait_for_timeout(300)
        check(f'{n} Deshacer: vuelve a su título', items(pg) == it2, items(pg))
        # ---- bajar el título con sus citas ----
        G = pg.evaluate("__t.stGroups(__t.stGet('abcd1234').it)")
        pg.locator('#stEdOl .std-ib[data-a="gdn"][data-k="0"]').click(); pg.wait_for_timeout(300)
        it4 = items(pg)
        check(f'{n} bajar el título con sus citas', it4[0][:3] == it2[3][:3] and it4[1][2] == 'Lo que importa' and [x[4] for x in it4] == [0, 0, 1, 1, 0], it4)
        check(f'{n} con una sola cita: solo sus flechas; con varias, también las del título', pg.evaluate("[...document.querySelectorAll('#stEdOl > li')].map((li) => li.querySelectorAll('.std-qh .std-ib').length).join()") == '0,2,0')
        # ---- quitar la primera de un título: la siguiente se queda con el título; Deshacer ----
        pg.evaluate("document.getElementById('stDeIn').focus()")
        pg.locator('#stEdOl .std-ib[data-a="rm"][data-k="1"]').click(); pg.wait_for_timeout(300)
        it5 = items(pg)
        check(f'{n} quitar la primera de un título: la siguiente lo toma', len(it5) == 4 and it5[1][2] == 'Lo que importa' and it5[1][4] == 0 and it5[2][4] == 1, it5)
        pg.locator('#stEdOl .std-nin[data-k="2"]').fill('Nota escrita después'); pg.wait_for_timeout(200)
        pg.locator('#stUndo').click(); pg.wait_for_timeout(300)
        it6 = items(pg)
        check(f'{n} Deshacer: vuelve, y la nota escrita después se queda', [x[:3] + [x[4]] for x in it6] == [x[:3] + [x[4]] for x in it4] and it6[3][3] == 'Nota escrita después', it6)
        # ---- texto de la cita dentro del título ----
        pg.locator('#stEdOl .std-cit[data-k="2"]').click(); pg.wait_for_timeout(800)
        check(f'{n} el texto de una cita del título se abre debajo de ella', pg.evaluate("!!document.querySelector('#stEdOl .std-ec[data-k=\"2\"] > .std-ptx') || document.getElementById('stTx').open"))
        if pg.evaluate("document.getElementById('stTx').open"): pg.evaluate("document.getElementById('stTxX').click()")
        pg.evaluate("document.getElementById('stDone').click()"); pg.wait_for_timeout(800)
        # ---- ver ----
        v = pg.evaluate("[...document.querySelectorAll('#stOl > li')].map((li) => [li.querySelector(':scope > .std-th > .std-q') ? li.querySelector(':scope > .std-th > .std-q').textContent : '', li.querySelectorAll('.std-c').length])")
        check(f'{n} ver: el título una vez, arriba de sus 3 citas', v == [['Promesa', 1], ['Lo que importa', 3], ['', 1]], v)
        nums = pg.evaluate("[...document.querySelectorAll('#stOl .std-n:not(.std-n0)')].map((e) => e.textContent + (e.closest('.std-th') ? 't' : 'c')).join()")
        check(f'{n} ver: el número en cada título (sin título, en su cita)', nums == '1t,2t,3c', nums)
        pg.evaluate("document.getElementById('stDlg').scrollTop = 0"); pg.evaluate("document.querySelectorAll('#stOl > li')[1].scrollIntoView()"); pg.wait_for_timeout(300)
        pg.screenshot(path=f'{OUT}/v101_ver_grupo_{w}_{theme}.png')
        if first:
            first = False
            txt = pg.evaluate("__t.stShareText(__t.stGet('abcd1234'), 'L')")
            print(txt)
            check('compartir: el título con su número, y sus citas debajo', '2. Lo que importa:\n   Romanos 3:23' in txt and '\n3. Romanos 6:23' in txt and '\n1. 1 Corintios 2:9 · Promesa' in txt)
            # nota tocada en ver: edita esa nota
            pg.locator('#stOl .std-nt[data-k="3"]').click(); pg.wait_for_timeout(400)
            check('tocar la nota de una cita del título la edita', pg.evaluate("document.activeElement.classList.contains('std-nin') && document.activeElement.dataset.k === '3'"))
            pg.evaluate("document.getElementById('stDone').click()"); pg.wait_for_timeout(400)
            # la barra del estudio
            pg.locator('#stOl .std-ref[data-k="2"]').click(); pg.wait_for_timeout(1500)
            check('al abrir una cita del título: «Título 2 de 3, cita 2 de 3»', pg.evaluate("document.getElementById('stBarPos').textContent") == 'Título 2 de 3, cita 2 de 3', pg.evaluate("document.getElementById('stBarPos').textContent"))
            # el enlace nuevo, de ida y vuelta
            hsh = pg.evaluate("__t.stHash(__t.stGet('abcd1234'))")
            check('enlace nuevo: ida y vuelta igual', pg.evaluate("(h) => JSON.stringify(__t.stDecode(h.slice(9)).it) === JSON.stringify(__t.stGet('abcd1234').it)", hsh))
            # una versión anterior de la página abre el enlace nuevo: cada cita aparte
            c2, p2 = setup(b, 390, 844, 'light', 't_old.html')
            o = p2.evaluate("(h) => { const x = __t.stDecode(h.slice(9)); return x ? x.it.map((p) => [p.q, p.n]) : null; }", hsh)
            check('versión anterior: abre el enlace nuevo, con las 5 citas aparte', o is not None and len(o) == 5, o)
            c2.close()
            # y al abrir el enlace aquí, como recibido
            pg.evaluate(f"localStorage.removeItem('{KEY}')"); pg.evaluate("__t.reset()")
            pg.goto(BASE + 't.html' + hsh, wait_until='domcontentloaded'); pg.wait_for_timeout(3000)
            v2 = pg.evaluate("[...document.querySelectorAll('#stOl > li')].map((li) => li.querySelectorAll('.std-c').length)")
            check('abrir el enlace nuevo: los títulos con sus citas', v2 == [1, 3, 1], v2)
            # estudios guardados con g pero sin cita antes (dañado): se arregla
            ok = pg.evaluate("(() => { const x = __t.stClean({ id: 'zzzz1111', t: 1, ti: 'a', de: '', it: [[100, 0, 'n', '', 1], [101, 0, '', '', 1], [101, 0, '', '', 1]] }); return JSON.stringify(x.it.map((p) => p.g || 0)); })()")
            check('limpiar: la primera nunca va con un título de arriba, y no se repite en el mismo título', ok == '[0,1]', ok)
        ctx.close()
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
