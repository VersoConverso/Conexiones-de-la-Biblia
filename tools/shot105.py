"""v105: ⌄ = solo el texto + «Contexto»; versículos de contexto con casilla; «Listo» guarda; la pantalla no se mueve al marcar."""
import sys
from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8798/'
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
def reopen(pg):
    pg.evaluate("__t.stOpen(__t.stGet('abcd1234'), false)"); pg.wait_for_timeout(500)
    pg.evaluate("document.getElementById('stEdit').click()"); pg.wait_for_timeout(500)
def focus(pg, k):
    pg.evaluate(f"document.querySelector('#stEdOl .std-ec[data-k=\"{k}\"]').scrollIntoView({{ block: 'start' }}); document.getElementById('stDlg').scrollTop -= 70"); pg.wait_for_timeout(250)
def ec(k): return f'#stEdOl .std-ec[data-k="{k}"]'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'dark')]:
        n = f'{w} {theme}'
        ctx, pg = setup(b, w, h, theme)
        pg.evaluate(SEED); pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        reopen(pg)
        # ---- 1. el ⌄: solo el texto y «Contexto» ----
        pg.locator('#stEdOl .std-cx[data-k="3"]').click(); pg.wait_for_timeout(500)
        r = ev(pg, "(() => { const x = document.querySelector('#stEdOl .std-ec[data-k=\"3\"] .std-ext'); if (!x) return null; const b = x.querySelector('.std-ctxb'); return { b: !!b, rows: x.querySelectorAll('.std-vr').length, ck: x.querySelectorAll('input').length, txt: x.textContent, svg: !!(b && b.querySelector('svg')), lab: b && b.textContent }; })()")
        check(f'{n} el ⌄ muestra solo el texto, con «Contexto»', r and r['b'] and r['rows'] == 0 and r['ck'] == 0 and r['svg'] and r['lab'] == 'Contexto' and 'Romanos' not in r['txt'], r)
        focus(pg, 3); pg.screenshot(path=f'{OUT}/v105_texto_{w}_{theme}.png')
        r = ev(pg, "(() => { const x = document.querySelector('#stEdOl .std-ec[data-k=\"3\"] .std-ext'), b = x.querySelector('.std-ctxb').getBoundingClientRect(), bx = x.getBoundingClientRect(); return { top: b.top - bx.top < 14, right: bx.right - b.right < 14 }; })()")
        check(f'{n} «Contexto» queda arriba a la derecha del texto', r['top'] and r['right'], r)
        # ---- 2. Contexto ----
        pg.locator(ec(3) + ' .std-ctxb').click(); pg.wait_for_timeout(400)
        r = ev(pg, "(() => { const x = document.querySelector('#stEdOl .std-ec[data-k=\"3\"] .std-ext'); return { rows: x.querySelectorAll('.std-vr').length, on: x.querySelectorAll('.std-vck:checked').length, gray: x.querySelectorAll('.std-vg').length, ok: x.querySelectorAll('.std-ctxok').length, more: x.querySelectorAll('.std-vmore').length }; })()")
        check(f'{n} «Contexto»: 3 antes, la cita y 3 después, con la cita marcada y «Listo»', r == {'rows': 7, 'on': 1, 'gray': 6, 'ok': 2, 'more': 2}, r)
        focus(pg, 3); pg.screenshot(path=f'{OUT}/v105_contexto_{w}_{theme}.png')
        col = ev(pg, "(() => { const x = document.querySelector('#stEdOl .std-ec[data-k=\"3\"] .std-ext'); const c = (e) => getComputedStyle(e).color; return [c(x.querySelector('.std-vg')), c(x.querySelector('.std-vi'))]; })()")
        check(f'{n} los de contexto con letra más clara que los de la cita', col[0] != col[1], col)
        # marcar sin mover la pantalla
        pg.evaluate("document.getElementById('stDlg').scrollTop += 40"); pg.wait_for_timeout(200)
        y0 = ev(pg, "[document.getElementById('stDlg').scrollTop, document.querySelector('#stEdOl .std-ec[data-k=\"3\"] .std-vi').getBoundingClientRect().top]")
        boxes = pg.locator(ec(3) + ' .std-vck')
        for i in (4, 5, 2):
            ev(pg, f"document.querySelectorAll('#stEdOl .std-ec[data-k=\"3\"] .std-vck')[{i}].click()"); pg.wait_for_timeout(150)
        y1 = ev(pg, "[document.getElementById('stDlg').scrollTop, document.querySelector('#stEdOl .std-ec[data-k=\"3\"] .std-vi').getBoundingClientRect().top]")
        check(f'{n} marcar versículos no mueve la pantalla', y0[0] == y1[0], (y0, y1))
        r = ev(pg, "document.querySelectorAll('#stEdOl .std-ec[data-k=\"3\"] .std-vi').length")
        check(f'{n} quedan 4 marcados (8:27-30)', r == 4, r)
        check(f'{n} marcar no cambia la cita hasta «Listo»', study(pg)[3][1] == 0)
        pg.screenshot(path=f'{OUT}/v105_marcados_{w}_{theme}.png')
        # ---- 3. Listo ----
        pg.locator(ec(3) + ' .std-ctxok').first.click(); pg.wait_for_timeout(400)
        st = study(pg); r = ev(pg, "(() => { const x = document.querySelector('#stEdOl .std-ec[data-k=\"3\"] .std-ext'); return { open: !!x, ctx: !!(x && x.querySelector('.std-ctxb')), ck: x ? x.querySelectorAll('input').length : -1 }; })()")
        check(f'{n} «Listo» guarda 8:27-30 y la nota se conserva', st[3][1] == 3 and st[3][2] == 'Nota cuatro' and len(st) == 5, st[3])
        check(f'{n} y vuelve a verse solo el texto elegido (⌄ abierto, sin casillas)', r['open'] and r['ctx'] and r['ck'] == 0, r)
        check(f'{n} el texto trae los 4 versículos', ev(pg, "document.querySelector('#stEdOl .std-ec[data-k=\"3\"] .std-ext').querySelectorAll('.std-vn').length") == 4)
        focus(pg, 3); pg.screenshot(path=f'{OUT}/v105_listo_{w}_{theme}.png')
        # ---- 4. huecos: se parte en citas del mismo título ----
        pg.locator(ec(3) + ' .std-ctxb').click(); pg.wait_for_timeout(300)
        # filas: 3 antes (24-26), 27,28,29,30, 3 después (31-33); se desmarca el 28
        pg.locator(ec(3) + ' .std-vck').nth(4).click(); pg.wait_for_timeout(150)
        pg.locator(ec(3) + ' .std-ctxok').last.click(); pg.wait_for_timeout(500)
        st = study(pg)
        check(f'{n} con un hueco, quedan 2 citas en el mismo título (8:27 y 8:29-30)', len(st) == 6 and st[3][1] == 0 and st[4][1] == 1 and st[4][4] == 1 and st[4][2] == '' and st[4][0] == st[3][0] + 2, st[3:5])
        check(f'{n} la nota y el título se quedan en la primera', st[3][2] == 'Nota cuatro' and st[4][3] == '')
        check(f'{n} avisa que quedaron 2 citas', 'Quedaron 2 citas' in ev(pg, "document.querySelector('#stEdOl .std-ec[data-k=\"3\"] .std-cmsg').textContent"))
        check(f'{n} las dos citas se ven abiertas, solo con su texto', ev(pg, "document.querySelectorAll('#stEdOl .std-ec[data-k=\"3\"] .std-ext, #stEdOl .std-ec[data-k=\"4\"] .std-ext').length") == 2)
        focus(pg, 3); pg.screenshot(path=f'{OUT}/v105_hueco_{w}_{theme}.png')
        # ---- 5. no se puede dejar sin versículos ----
        pg.locator(ec(4) + ' .std-ctxb').click(); pg.wait_for_timeout(300)
        pg.locator(ec(4) + ' .std-vck:checked').nth(0).click(); pg.wait_for_timeout(150)
        pg.locator(ec(4) + ' .std-vck:checked').nth(0).click(); pg.wait_for_timeout(150)
        check(f'{n} no deja desmarcar el último', ev(pg, "document.querySelectorAll('#stEdOl .std-ec[data-k=\"4\"] .std-vck:checked').length") == 1 and 'al menos' in ev(pg, "document.querySelector('#stEdOl .std-ec[data-k=\"4\"] .std-cmsg').textContent"))
        # ---- 6. el ⌄ con el contexto abierto: guarda lo marcado y cierra ----
        pg.locator(ec(4) + ' .std-vck').nth(0).click(); pg.wait_for_timeout(100)   # marca el de antes (8:28, ya con 8:29-30 → 28 y 30 con hueco?)
        sel = ev(pg, "[...document.querySelectorAll('#stEdOl .std-ec[data-k=\"4\"] .std-vck:checked')].length")
        pg.locator(f'#stEdOl .std-cx[data-k="4"]').click(); pg.wait_for_timeout(500)
        st = study(pg)
        check(f'{n} el ⌄ con el contexto abierto guarda lo marcado (26 y 30 → 2 citas más) y cierra', len(st) == 7 and st[4][1] == 0 and st[5][1] == 0 and not ev(pg, "!!document.querySelector('#stEdOl .std-ec[data-k=\"4\"] .std-ext')"), st[3:7])
        # ---- 7. cita larga, Ver más ----
        reopen(pg)
        pg.locator('#stEdOl .std-cx[data-k="2"]').click(); pg.wait_for_timeout(400)
        pg.locator(ec(2) + ' .std-ctxb').click(); pg.wait_for_timeout(400)
        r = ev(pg, "(() => { const x = document.querySelector('#stEdOl .std-ec[data-k=\"2\"] .std-ext'); return { vi: x.querySelectorAll('.std-vi').length, mid: !!x.querySelector('.std-vmid'), midTxt: (x.querySelector('.std-vmid') || {}).textContent, ck: x.querySelectorAll('.std-vck').length }; })()")
        check(f'{n} cita de 20: se ven 6 con casilla y un botón para el medio', r['vi'] == 6 and r['mid'] and r['ck'] == 12, r)
        focus(pg, 2); pg.screenshot(path=f'{OUT}/v105_larga_{w}_{theme}.png')
        pg.locator(ec(2) + ' .std-vmid').click(); pg.wait_for_timeout(300)
        check(f'{n} «Mostrar los del medio» enseña las 20', ev(pg, "document.querySelectorAll('#stEdOl .std-ec[data-k=\"2\"] .std-ext .std-vi').length") == 20)
        # Ver más hacia arriba (Salmos 119:1 no tiene antes → solo abajo); lo que se lee no se mueve
        ev(pg, "document.querySelector('#stEdOl .std-ec[data-k=\"2\"] .std-vmore[data-d=\"a\"]').scrollIntoView({ block: 'center' })"); pg.wait_for_timeout(300)
        y0 = ev(pg, "document.querySelector('#stEdOl .std-ec[data-k=\"2\"] .std-vck').getBoundingClientRect().top")
        ev(pg, "document.querySelector('#stEdOl .std-ec[data-k=\"2\"] .std-vmore[data-d=\"a\"]').click()"); pg.wait_for_timeout(300)
        y1 = ev(pg, "document.querySelector('#stEdOl .std-ec[data-k=\"2\"] .std-vck').getBoundingClientRect().top")
        check(f'{n} «Ver más» no mueve lo que se lee', abs(y0 - y1) < 1, (y0, y1))
        # quitar los últimos 10 y Listo
        ev(pg, "(() => { const l = [...document.querySelectorAll('#stEdOl .std-ec[data-k=\"2\"] .std-vi .std-vck')]; l.slice(10).forEach((c) => c.click()); return l.length; })()")
        pg.locator(ec(2) + ' .std-ctxok').first.click(); pg.wait_for_timeout(500)
        st = study(pg)
        check(f'{n} se acorta Salmos 119:1-20 a 1-10', st[2][1] == 9 and len(st) == 7, st[2])
        ctx.close()
    # ---- 8. Nuevo estudio ----
    ctx, pg = setup(b, 390, 844, 'light')
    pg.evaluate("localStorage.removeItem('conexiones-biblia-estudios')"); pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    pg.evaluate("document.getElementById('stLNew').click()"); pg.wait_for_timeout(700)
    check('Nuevo estudio abre en edición', ev(pg, "document.getElementById('stTitle').textContent") == 'Nuevo estudio')
    pg.fill('#stAddIn', 'Juan 3:16'); pg.keyboard.press('Enter'); pg.wait_for_timeout(500)
    check('Nuevo estudio: la cita se agregó', ev(pg, "document.querySelectorAll('#stEdOl .std-ec').length") == 1)
    pg.locator('#stEdOl .std-cx').first.click(); pg.wait_for_timeout(500)
    check('Nuevo estudio: el ⌄ trae «Contexto»', ev(pg, "!!document.querySelector('#stEdOl .std-ctxb')"))
    pg.locator('#stEdOl .std-ctxb').click(); pg.wait_for_timeout(300)
    pg.locator('#stEdOl .std-vck').nth(4).click(); pg.wait_for_timeout(100)
    pg.locator('#stEdOl .std-ctxok').first.click(); pg.wait_for_timeout(500)
    r = ev(pg, "(() => { const t = document.querySelector('#stEdOl .std-cn').textContent; return t; })()")
    check('Nuevo estudio: la cita queda ampliada', '3:16' in r and '17' in r, r)
    pg.screenshot(path=f'{OUT}/v105_nuevo_390_light.png')
    ctx.close()
    b.close()
print('\nFALLAS:', errs if errs else 'ninguna')
sys.exit(1 if errs else 0)
