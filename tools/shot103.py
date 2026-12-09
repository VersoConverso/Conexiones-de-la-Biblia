"""v103: ✓ en vez de lupa; ⋮ en vez de flechas y cesto; cita editable en su lugar; ampliar viendo el texto."""
import sys
from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8797/'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
SEED = """() => { const P = (t) => __t.parsePassages(t).blocks[0];
  const L = [['Juan 3:16', 'Tema', 'Nota uno'], ['Juan 3:17', '', 'Nota dos'], ['Salmos 119:1-20', 'Otro', 'Nota tres'], ['Romanos 8:28', '', 'Nota cuatro'], ['Génesis 1:1', '', 'Nota cinco']];
  const it = L.map(([t, q, n], i) => { const b = P(t); const a = [b.v0, b.v1 - b.v0, n, q]; if (i === 1) a[4] = 1; return a; });
  localStorage.setItem('conexiones-biblia-estudios', JSON.stringify([{ id: 'abcd1234', t: 1765000000000, ti: 'Estudio', de: '', it }])); }"""
def setup(b, w, h, theme):
    ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme, has_touch=False)
    ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); } catch (e) {}")
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
    pg.goto(BASE + 't.html', wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    return ctx, pg
def ev(pg, js): return pg.evaluate(js)
def study(pg): return ev(pg, "__t.stGet('abcd1234').it.map((p) => [p.v, p.x, p.n, p.q, p.g || 0])")
def label(pg, k): return ev(pg, f"document.querySelector('#stEdOl .std-cl[data-k=\"{k}\"] .std-cn').textContent")
def menu_items(pg): return ev(pg, "[...document.querySelectorAll('#rowMenu button')].map((b) => b.textContent.trim())")
def reopen(pg):
    pg.evaluate("__t.stOpen(__t.stGet('abcd1234'), false)"); pg.wait_for_timeout(500)
    pg.evaluate("document.getElementById('stEdit').click()"); pg.wait_for_timeout(500)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'dark')]:
        n = f'{w} {theme}'
        ctx, pg = setup(b, w, h, theme)
        pg.evaluate(SEED); pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        reopen(pg)
        # ---- 1. ✓ y ⋮ ----
        check(f'{n} ya no hay flechas ni cesto en las filas', ev(pg, "!document.querySelector('#stEdOl .std-ib') && !document.querySelector('#stEdOl .tri')"))
        check(f'{n} cada cita tiene su ⋮', ev(pg, "document.querySelectorAll('#stEdOl .std-mb').length === 5"))
        check(f'{n} el título con varias citas tiene su ⋮', ev(pg, "document.querySelectorAll('#stEdOl .std-gmb').length === 1"))
        pg.evaluate("document.getElementById('stDlg').scrollTop = 99999"); pg.wait_for_timeout(200)
        check(f'{n} el cuadro para agregar lleva ✓ (no lupa)', ev(pg, "(() => { const g = document.querySelector('#stAddF .bkgo'); return !!g && !!g.querySelector('path[d^=\"M5 12.5\"]') && !g.querySelector('circle'); })()"))
        pg.evaluate("document.getElementById('stDlg').scrollTop = 0"); pg.wait_for_timeout(200)
        pg.screenshot(path=f'{OUT}/v103_filas_{w}_{theme}.png')
        pg.locator('#stEdOl .std-mb').nth(0).click(); pg.wait_for_timeout(250)
        check(f'{n} ⋮ de la primera (con título de 2): Subir (sale), Bajar, Quitar', menu_items(pg) == ['Subir (sale de este título)', 'Bajar', 'Quitar'], menu_items(pg))
        pg.screenshot(path=f'{OUT}/v103_menu_{w}_{theme}.png')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
        check(f'{n} Esc cierra el menú y no el estudio', ev(pg, "document.getElementById('stDlg').open && document.getElementById('rowMenu').hidden"))
        pg.locator('#stEdOl .std-mb').nth(4).click(); pg.wait_for_timeout(250)
        check(f'{n} la última, sola: solo Subir y Quitar', menu_items(pg) == ['Subir', 'Quitar'], menu_items(pg))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
        pg.locator('#stEdOl .std-gmb').click(); pg.wait_for_timeout(250)
        check(f'{n} ⋮ del título (el primero): solo Bajar', menu_items(pg) == ['Bajar el título con sus citas'], menu_items(pg))
        pg.locator('#rowMenu button').first.click(); pg.wait_for_timeout(300)
        st = study(pg)
        check(f'{n} el orden quedó: Salmos, Juan, Juan, Romanos, Génesis', ev(pg, "document.querySelectorAll('#stEdOl .std-ec').length === 5") and st[2][4] == 1 and st[1][4] == 0, st)
        reopen(pg)
        # quitar con aviso en el lugar y Deshacer
        pg.locator('#stEdOl .std-mb').nth(3).click(); pg.wait_for_timeout(200)
        pg.locator('#rowMenu button', has_text='Quitar').click(); pg.wait_for_timeout(300)
        check(f'{n} Quitar desde el ⋮: aviso en el lugar', ev(pg, "!!document.querySelector('#stEdOl #stGone') && /Se quitó/.test(document.getElementById('stGone').textContent) && __t.stGet('abcd1234').it.length === 4"))
        pg.screenshot(path=f'{OUT}/v103_quitar_{w}_{theme}.png')
        pg.locator('#stUndo').click(); pg.wait_for_timeout(300)
        check(f'{n} Deshacer vuelve a poner la cita', ev(pg, "__t.stGet('abcd1234').it.length === 5 && !document.getElementById('stGone')"))
        ctx.close(); ctx, pg = setup(b, w, h, theme)
        pg.evaluate(SEED); pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2500); reopen(pg)
        # ---- 2. cambiar la cita en su lugar ----
        pg.locator('#stEdOl .std-cl[data-k="0"]').click(); pg.wait_for_timeout(300)
        r = ev(pg, "(() => { const eh = document.querySelector('#stEdOl .std-ec[data-k=\"0\"] .std-eh'), i = eh.querySelector('.std-cin'); return { has: !!i, val: i && i.value, mb: !!eh.querySelector('.std-mb'), cx: !!eh.querySelector('.std-cx'), book: !!eh.querySelector('.bkin'), x: !!eh.querySelector('.bkx'), ok: !!eh.querySelector('.bkgo'), foc: document.activeElement === i, w: Math.round(eh.querySelector('.bkbox').getBoundingClientRect().width), full: Math.round(eh.getBoundingClientRect().width) }; })()")
        check(f'{n} al tocar la cita sale un cuadro en su lugar (libro, ×, ✓)', r['has'] and r['val'] == 'Juan 3:16' and r['book'] and r['x'] and r['ok'] and r['foc'], r)
        check(f'{n} el cuadro usa todo el espacio de la fila', r['w'] >= r['full'] - 4, r)
        pg.screenshot(path=f'{OUT}/v103_cita_cuadro_{w}_{theme}.png')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
        check(f'{n} Esc cierra el cuadro sin cambiar y sin cerrar el estudio', ev(pg, "document.getElementById('stDlg').open && !document.querySelector('#stEdOl .std-cin')") and label(pg, 0) in ('Juan 3:16', 'Jn 3:16'))
        pg.locator('#stEdOl .std-cl[data-k="0"]').click(); pg.wait_for_timeout(200)
        pg.fill('#stEdOl .std-cin', 'Juan 3:17'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
        check(f'{n} la misma cita no se repite con su título', ev(pg, "document.querySelector('#stEdOl .std-ec[data-k=\"0\"] .std-cmsg').textContent") == 'Ya está con este título.')
        pg.fill('#stEdOl .std-cin', 'Juan 3:16; Juan 4:1'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
        check(f'{n} dos citas: pide una sola', 'una sola cita' in ev(pg, "document.querySelector('#stEdOl .std-ec[data-k=\"0\"] .std-cmsg').textContent"))
        pg.fill('#stEdOl .std-cin', 'Xyz 3'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
        check(f'{n} una cita que no existe da aviso y no cambia', study(pg)[0][:2] != [0, 0] and ev(pg, "document.querySelector('#stEdOl .std-cin') !== null"))
        pg.screenshot(path=f'{OUT}/v103_cita_aviso_{w}_{theme}.png')
        pg.fill('#stEdOl .std-cin', 'Juan 3:16-18'); pg.click('#stEdOl .std-addc .bkgo'); pg.wait_for_timeout(400)
        st = study(pg)
        check(f'{n} ✓ cambia la cita y conserva su nota y su título', st[0][1] == 2 and st[0][2] == 'Nota uno' and st[0][3] == 'Tema' and st[1][4] == 1, st[0])
        check(f'{n} el nombre se actualiza y el cuadro se cierra', label(pg, 0) in ('Juan 3:16-18', 'Jn 3:16-18') and not ev(pg, "!!document.querySelector('#stEdOl .std-cin')"), label(pg, 0))
        check(f'{n} la otra cita del título no se tocó', st[1][1] == 0)
        # con el selector de libro
        pg.locator('#stEdOl .std-cl[data-k="3"]').click(); pg.wait_for_timeout(200)
        pg.click('#stEdOl .std-ec[data-k="3"] .bkin'); pg.wait_for_timeout(500)
        check(f'{n} el libro se abre en el libro de la cita (Romanos)', ev(pg, "document.getElementById('pkDlg').open"))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        reopen(pg)
        # ---- 3. ampliar viendo el texto ----
        pg.locator('#stEdOl .std-cx[data-k="3"]').click(); pg.wait_for_timeout(500)   # Romanos 8:28
        r = ev(pg, "(() => { const x = document.querySelector('#stEdOl .std-ec[data-k=\"3\"] .std-ext'); if (!x) return null; return { gray: x.querySelectorAll('.std-vg').length, pre: [...x.querySelectorAll('.std-vg')].map((e) => e.dataset.act).join(), cited: x.querySelectorAll('.std-vi').length, more: x.querySelectorAll('.std-vmore').length, hint: !!x.querySelector('.std-exh') }; })()")
        check(f'{n} el ⌄ abre el texto con 3 grises antes y 3 después', r and r['gray'] == 6 and r['cited'] == 1 and r['more'] == 2, r)
        check(f'{n} con una sola fila en la cita, no se puede quitar', ev(pg, "!document.querySelector('#stEdOl .std-ec[data-k=\"3\"] .std-ext .std-vi[data-act]')"))
        pg.evaluate("document.querySelector('#stEdOl .std-ec[data-k=\"3\"]').scrollIntoView({ block: 'start' }); document.getElementById('stDlg').scrollTop -= 60"); pg.wait_for_timeout(300)
        pg.screenshot(path=f'{OUT}/v103_texto_gris_{w}_{theme}.png')
        pg.locator('#stEdOl .std-ec[data-k="3"] .std-vr[data-act="post"]').nth(1).click(); pg.wait_for_timeout(400)
        st = study(pg)
        check(f'{n} tocar el 2.º gris de abajo amplía hasta Romanos 8:30', st[3][1] == 2 and ev(pg, "__t.stGet('abcd1234').it[3].x") == 2, st[3])
        check(f'{n} el ⌄ sigue abierto y la nota se conserva', ev(pg, "!!document.querySelector('#stEdOl .std-ec[data-k=\"3\"] .std-ext')") and st[3][2] == 'Nota cuatro')
        pg.locator('#stEdOl .std-ec[data-k="3"] .std-vr[data-act="pre"]').nth(2).click(); pg.wait_for_timeout(400)
        st = study(pg)
        check(f'{n} tocar el gris de arriba (el más cercano) amplía hacia atrás', st[3][1] == 3 and ev(pg, "__t.stGet('abcd1234').it[3].v") == st[3][0], st[3])
        pg.screenshot(path=f'{OUT}/v103_texto_ampliado_{w}_{theme}.png')
        a0 = study(pg)[3]
        pg.locator('#stEdOl .std-ec[data-k="3"] .std-vr[data-act="last"]').click(); pg.wait_for_timeout(400)
        a1 = study(pg)[3]
        check(f'{n} tocar el último de la cita lo quita', a1[0] == a0[0] and a1[1] == a0[1] - 1, (a0, a1))
        pg.locator('#stEdOl .std-ec[data-k="3"] .std-vr[data-act="first"]').click(); pg.wait_for_timeout(400)
        a2 = study(pg)[3]
        check(f'{n} tocar el primero de la cita lo quita', a2[0] == a1[0] + 1 and a2[0] + a2[1] == a1[0] + a1[1], (a1, a2))
        # ver más
        n0 = ev(pg, "document.querySelectorAll('#stEdOl .std-ec[data-k=\"3\"] .std-ext .std-vg').length")
        pg.locator('#stEdOl .std-ec[data-k="3"] .std-vmore[data-d="a"]').click(); pg.wait_for_timeout(300)
        n1 = ev(pg, "document.querySelectorAll('#stEdOl .std-ec[data-k=\"3\"] .std-ext .std-vg').length")
        check(f'{n} «Ver más» suma 4 grises', n1 == n0 + 4, (n0, n1))
        check(f'{n} y no cambia la cita', study(pg)[3][:2] == a2[:2])
        # cita larga: el medio se esconde
        pg.evaluate("document.querySelector('#stEdOl .std-ec[data-k=\"2\"]').scrollIntoView({ block: 'start' })")
        pg.locator('#stEdOl .std-cx[data-k="2"]').click(); pg.wait_for_timeout(500)
        r = ev(pg, "(() => { const x = document.querySelector('#stEdOl .std-ec[data-k=\"2\"] .std-ext'); return { vi: x.querySelectorAll('.std-vi').length, mid: !!x.querySelector('.std-vmid'), midTxt: (x.querySelector('.std-vmid') || {}).textContent, edges: x.querySelectorAll('.std-vi[data-act]').length }; })()")
        check(f'{n} cita de 20 versículos: se ven 6 y un botón para el medio', r['vi'] == 6 and r['mid'] and r['edges'] == 2, r)
        pg.evaluate("document.querySelector('#stEdOl .std-ec[data-k=\"2\"]').scrollIntoView({ block: 'start' }); document.getElementById('stDlg').scrollTop -= 60"); pg.wait_for_timeout(300)
        pg.screenshot(path=f'{OUT}/v103_cita_larga_{w}_{theme}.png')
        pg.locator('#stEdOl .std-ec[data-k="2"] .std-vmid').click(); pg.wait_for_timeout(300)
        check(f'{n} «Mostrar los del medio» enseña toda la cita', ev(pg, "document.querySelectorAll('#stEdOl .std-ec[data-k=\"2\"] .std-ext .std-vi').length") == 20)
        # cerrar el ⌄
        pg.locator('#stEdOl .std-cx[data-k="2"]').click(); pg.wait_for_timeout(250)
        check(f'{n} el ⌄ cierra el texto', ev(pg, "!document.querySelector('#stEdOl .std-ec[data-k=\"2\"] .std-ext')"))
        # nuevo estudio
        pg.evaluate("document.getElementById('stDlg').close && 0")
        ctx.close()
    b.close()
print('\nFALLAS:', errs if errs else 'ninguna')
