"""v109 (lote): estudio (contexto 1+1, Ver más de 3, tocar texto y título), ventana de Memorizar (nota centrada, 12 s / 30 s),
teléfono: Biblia de orilla a orilla y ventanas de estudio a pantalla completa (tablet y computadora, igual)."""
import sys
from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8804/'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
SEED = """() => { const P = (t) => __t.parsePassages(t).blocks[0];
  const L = [['Juan 3:16', 'Tema del amor', 'Nota uno'], ['Salmos 119:1-20', '', 'Nota dos'], ['Romanos 8:28', 'Otro título', '']];
  const it = L.map(([t, q, n]) => { const b = P(t); return [b.v0, b.v1 - b.v0, n, q]; });
  localStorage.setItem('conexiones-biblia-estudios', JSON.stringify([{ id: 'abcd1234', t: 1765000000000, ti: 'Estudio', de: '', it }])); }"""
def setup(b, w, h, theme):
    ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme)
    ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); localStorage.setItem('conexiones-biblia-pantalla-completa', '0'); } catch (e) {}")
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
    pg.goto(BASE + 't.html', wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    return ctx, pg
def ev(pg, js): return pg.evaluate(js)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (820, 1180, 'light'), (1280, 800, 'dark')]:
        n = f'{w} {theme}'; phone = w <= 640
        ctx, pg = setup(b, w, h, theme)
        # ---- 4. Biblia ----
        rc = ev(pg, "(() => { const r = document.getElementById('resCard'), cs = getComputedStyle(r), b = r.getBoundingClientRect(); return [b.left, innerWidth - b.right, cs.borderTopWidth]; })()")
        if phone: check(f'{n} Biblia: de orilla a orilla, sin recuadro', rc[0] == 0 and rc[1] == 0 and rc[2] == '0px', rc)
        else: check(f'{n} Biblia: con su recuadro, como antes', rc[0] > 0 and rc[2] == '1px', rc)
        pg.screenshot(path=f'{OUT}/v109_biblia_{w}_{theme}.png')
        # ---- 1. Estudio ----
        pg.evaluate(SEED); pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        pg.evaluate("__t.stOpen(__t.stGet('abcd1234'), false)"); pg.wait_for_timeout(700)
        r = ev(pg, "(() => { const b = document.getElementById('stDlg').getBoundingClientRect(); return [b.left, b.top, innerWidth - b.right, innerHeight - b.bottom]; })()")
        if phone: check(f'{n} el estudio ocupa la pantalla', all(abs(x) < 1 for x in r), r)
        else: check(f'{n} el estudio sigue como ventana', r[0] > 10, r)
        pg.screenshot(path=f'{OUT}/v109_estudio_{w}_{theme}.png')
        vc = pg.locator('#stOl .std-vc:not([hidden])').first
        check(f'{n} el pasaje largo tiene «Ver completo»', vc.count() == 1)
        tx = pg.locator('#stOl .std-c:has(.std-vc:not([hidden])) .std-tx').first
        tx.click(); pg.wait_for_timeout(300)
        check(f'{n} tocar el texto: se ve completo', ev(pg, "!!document.querySelector('#stOl .std-c.std-open')") and vc.text_content() == 'Ver menos')
        pg.locator('#stOl .std-c.std-open .std-tx').click(position={'x': 40, 'y': 10}); pg.wait_for_timeout(300)
        check(f'{n} tocarlo otra vez: ver menos', not ev(pg, "!!document.querySelector('#stOl .std-c.std-open')") and vc.text_content() == 'Ver completo')
        short = pg.locator('#stOl .std-c:has(.std-vc[hidden]) .std-tx').first; short.click(); pg.wait_for_timeout(300)
        check(f'{n} un texto corto no cambia al tocarlo', not ev(pg, "!!document.querySelector('#stOl .std-c.std-open')") and ev(pg, "document.getElementById('stDlg').open"))
        pg.locator('#stOl .std-th').nth(1).scroll_into_view_if_needed(); pg.wait_for_timeout(300); bb = pg.locator('#stOl .std-th').nth(1).bounding_box(); pg.mouse.move(bb['x'] + 30, bb['y'] + bb['height'] / 2); pg.mouse.down(); pg.wait_for_timeout(800); pg.mouse.up(); pg.wait_for_timeout(600)   # v110: pulsación larga
        fq = ev(pg, "(() => { const a = document.activeElement; return a && a.classList.contains('std-qin') ? a.value : null; })()")
        check(f'{n} tocar el título: editar, en ese título', fq == 'Otro título', fq)
        pg.screenshot(path=f'{OUT}/v109_titulo_editar_{w}_{theme}.png')
        # contexto
        pg.locator('#stEdOl .std-cx').first.click(); pg.wait_for_timeout(500)
        pg.locator('#stEdOl .std-ctxb').first.click(); pg.wait_for_timeout(500)
        rows = ev(pg, "[...document.querySelectorAll('#stEdOl .std-vr')].map((r) => r.className.includes('std-vi') ? 'in' : 'g')")
        check(f'{n} contexto: 1 antes y 1 después', rows == ['g', 'in', 'g'], rows)
        pg.screenshot(path=f'{OUT}/v109_contexto_{w}_{theme}.png')
        pg.locator('#stEdOl .std-vmore[data-d="a"]').first.click(); pg.wait_for_timeout(400)
        rows = ev(pg, "[...document.querySelectorAll('#stEdOl .std-vr')].length")
        check(f'{n} «Ver más» suma 3', rows == 6, rows)
        ctx.close()
        # ---- 2. Ventana de Memorizar ----
        ctx, pg = setup(b, w, h, theme)
        check(f'{n} tiempos 12 s y 30 s', ev(pg, "[__t.MZ_CALM_MS, __t.MZ_CALM_MS2]") == [12000, 30000])
        pg.evaluate("(() => { const b = __t.parsePassages('Juan 3:16').blocks[0]; const [it] = __t.mzAdd(b.v0, 0, 'rv'); it.nt = 'Escuela Sabática, Jóvenes y Adultos: versículo para memorizar esta semana'; __t.mzStore(); __t.mzOpen(it); })()")
        pg.wait_for_timeout(700)
        t = ev(pg, "(() => { const t = document.getElementById('mzToast'), x = document.getElementById('mzX'); if (!t || t.hidden) return null; const a = t.getBoundingClientRect(), c = x.getBoundingClientRect(); return [Math.round(a.left + a.right - innerWidth), a.right <= c.left + 1 || a.top >= c.bottom, Math.round(a.left), Math.round(innerWidth - a.right)]; })()")
        check(f'{n} la nota: centrada y sin tapar la x', t is not None and abs(t[0]) <= 2 and t[1], t)
        pg.screenshot(path=f'{OUT}/v109_nota_{w}_{theme}.png')
        pg.wait_for_timeout(5000)
        check(f'{n} a los 5 s los controles siguen', not ev(pg, "document.getElementById('mzDlg').classList.contains('mz-calm')"))
        ctx.close()
    # el tiempo, con el reloj de la página adelantado
    ctx, pg = setup(b, 390, 844, 'light')
    pg.evaluate("(() => { const b = __t.parsePassages('Juan 3:16').blocks[0]; const [it] = __t.mzAdd(b.v0, 0, 'rv'); __t.mzOpen(it); })()")
    pg.wait_for_timeout(11000)
    check('a los 11 s, todavía a la vista', not ev(pg, "document.getElementById('mzDlg').classList.contains('mz-calm')"))
    pg.wait_for_timeout(1800)
    check('a los 12 s, se esconden', ev(pg, "document.getElementById('mzDlg').classList.contains('mz-calm')"))
    pg.mouse.click(195, 420); pg.wait_for_timeout(400)
    check('tocar la pantalla: se muestran', not ev(pg, "document.getElementById('mzDlg').classList.contains('mz-calm')") and ev(pg, "__t.mz.manual"))
    pg.wait_for_timeout(13000)
    check('ya mostrados a mano: a los 13 s siguen', not ev(pg, "document.getElementById('mzDlg').classList.contains('mz-calm')"))
    pg.wait_for_timeout(18000)
    check('a los 30 s, se esconden otra vez', ev(pg, "document.getElementById('mzDlg').classList.contains('mz-calm')"))
    ctx.close()
    print('FALLAS: ' + (', '.join(errs) if errs else 'ninguna'))
