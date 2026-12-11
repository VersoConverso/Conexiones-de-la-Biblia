"""v113: cambiar entre Lectura y Estudio (parte 11)."""
import sys
from playwright.sync_api import sync_playwright
P = sys.argv[2] if len(sys.argv) > 2 else '8813'
BASE = f'http://127.0.0.1:{P}/'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
errs = []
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
        def go(q):
            ev(pg, "scrollTo(0, 0)"); pg.locator('#jump').click(); pg.locator('#jump').fill(q); pg.keyboard.press('Enter'); pg.wait_for_timeout(1800)
        go('Mateo 16')
        check(f'{n} Lectura: Mateo 16', ev(pg, CHAP) == 'Mateo 16' and ev(pg, "document.body.classList.contains('rd-on')"), ev(pg, CHAP))
        sb = ev(pg, "[...document.querySelectorAll('#listBody .rd-sub')].map((h) => [h.textContent, h.nextElementSibling && h.nextElementSibling.querySelector('.rd-v') ? +h.nextElementSibling.querySelector('.rd-v').dataset.v : -1])")
        check(f'{n} subtítulos en Mateo 16', [x[0] for x in sb] == ['Piden una señal', 'La levadura de los fariseos y saduceos', 'Pedro confiesa que Jesús es el Cristo', 'Jesús anuncia su pasión', 'Toma tu cruz'] and all(x[1] > 0 for x in sb), sb)
        check(f'{n} sin pestañas Lectura | Estudio', ev(pg, "!document.getElementById('modeSeg').offsetParent"))
        check(f'{n} Lectura: sin Ordenar ni Filtros', ev(pg, "!document.getElementById('lsort').offsetParent && !document.getElementById('fltBtn').offsetParent"))
        ic = ev(pg, "(() => { const m = document.getElementById('rdcMode'), t = document.getElementById('rdcT').getBoundingClientRect(), r = m.getBoundingClientRect(); return [m.dataset.m, m.getAttribute('aria-label'), Math.round(r.left - t.right), Math.round(r.width), !!m.querySelector('circle')]; })()")
        check(f'{n} franja: tres puntos junto a «Mateo 16»', ic[0] == 'e' and ic[4] and -8 <= ic[2] <= 8 and ic[3] == 36, ic)
        pg.screenshot(path=f'{OUT}/v113_lectura_{S}.png')
        # ---- el ícono: a Estudio y de regreso ----
        scroll(pg, 700)
        v0 = ev(pg, "(() => { const c = [...document.querySelectorAll('#listBody .rd-v[data-v]')].find((x) => x.getBoundingClientRect().bottom > 70); return c ? +c.dataset.v : -1; })()")
        ev(pg, "document.getElementById('rdcMode').click()"); pg.wait_for_timeout(1800)
        st = ev(pg, "(() => { const g = [...document.querySelectorAll('#listBody .ls-grp[data-v]')].find((x) => x.getBoundingClientRect().bottom > 70); return [document.body.classList.contains('rd-on'), g ? +g.dataset.v : -1, !document.getElementById('rdChap').hidden, document.getElementById('rdcMode').dataset.m, document.getElementById('rdcL').textContent]; })()")
        check(f'{n} ícono: Estudio en el mismo versículo', not st[0] and abs(st[1] - v0) <= 1 and st[2] and st[3] == 'l' and st[4] == 'Mateo 16', [v0, st])
        check(f'{n} Estudio: Ordenar y Filtros (con resultados)', ev(pg, "(scrollTo(0, 0), !!document.getElementById('lsort').offsetParent && !!document.getElementById('fltBtn').offsetParent)"))
        pg.wait_for_timeout(500)
        pg.screenshot(path=f'{OUT}/v113_estudio_{S}.png')
        cb = ev(pg, "(() => { const c = document.getElementById('rdChap').getBoundingClientRect(), t = document.getElementById('tabbar').getBoundingClientRect(); return [Math.round(c.bottom), Math.round(t.top)]; })()")
        check(f'{n} Estudio: franja encima de la barra', abs(cb[0] - cb[1]) <= 2, cb)
        if not mob: check(f'{n} Estudio: sin ‹ › en la franja', ev(pg, "getComputedStyle(document.getElementById('rdcPrev')).visibility === 'hidden'"))
        ev(pg, "document.getElementById('rdcMode').click()"); pg.wait_for_timeout(1500)
        check(f'{n} libro: de vuelta a Lectura', ev(pg, "document.body.classList.contains('rd-on') && document.getElementById('rdcMode').dataset.m === 'e'"))
        # ---- la hoja: «Conexiones» ----
        go('Mateo 16')
        ev(pg, "(() => { const sp = document.querySelector('#listBody .rd-v[data-v] .rd-n') || document.querySelector('#listBody .rd-v[data-v]'); })()")
        tv = ev(pg, "(() => { const a = [...document.querySelectorAll('#listBody .rd-v[data-v]')][17]; a.scrollIntoView({ block: 'center' }); return +a.dataset.v; })()")
        pg.wait_for_timeout(400)
        x, y = ev(pg, f"(() => {{ const r = document.querySelector('#listBody .rd-v[data-v=\"{tv}\"]').getClientRects()[0]; return [r.left + 20, r.top + r.height / 2]; }})()")
        pg.mouse.click(x, y); pg.wait_for_timeout(900)
        hs = ev(pg, "[document.getElementById('rdSheet').open, document.getElementById('rdsStudyT').textContent, document.getElementById('rdsStudy').hidden]")
        check(f'{n} hoja en Lectura: «Conexiones»', hs[0] and hs[1] == 'Conexiones' and not hs[2], hs)
        pg.screenshot(path=f'{OUT}/v113_hoja_lectura_{S}.png')
        pg.locator('#rdsStudy').click(); pg.wait_for_timeout(1800)
        st = ev(pg, f"(() => {{ const g = [...document.querySelectorAll('#listBody .ls-grp[data-v]')].filter((x) => +x.dataset.v <= {tv}).pop(); const r = g.getBoundingClientRect(); return [document.body.classList.contains('rd-on'), +g.dataset.v, g.classList.contains('closed'), Math.round(r.top), document.getElementById('lsTitle').textContent]; }})()")
        check(f'{n} Conexiones: Estudio de Mateo 16, en el versículo, abierto', not st[0] and st[1] == tv and not st[2] and 40 <= st[3] <= 140 and st[4].startswith('Mateo 16'), st)
        pg.screenshot(path=f'{OUT}/v113_conexiones_{S}.png')
        # ---- en Estudio: «Ver en el capítulo» ----
        tv2 = tv + 4
        ev(pg, f"document.querySelector('#listBody .ls-grp[data-v=\"{tv2}\"]').scrollIntoView({{ block: 'center' }})"); pg.wait_for_timeout(400)
        hit = ev(pg, f"(() => {{ const g = document.querySelector('#listBody .ls-grp[data-v=\"{tv2}\"]'); const a = g.querySelector('a.lv-go, a.ls-go, .lv-vt'); if (!a) return null; const r = a.getBoundingClientRect(); return [r.left + 10, r.top + r.height / 2, a.className]; }})()")
        if hit: pg.mouse.click(hit[0], hit[1]); pg.wait_for_timeout(900)
        hs = ev(pg, "[document.getElementById('rdSheet').open, document.getElementById('rdsStudyT').textContent, document.getElementById('rdsChap').hidden]")
        if not hs[0]:   # el renglón del versículo abre su hoja con su ⋯; si no, la abrimos como lo hace la página
            ev(pg, "1"); 
        check(f'{n} hoja en Estudio: «Ver en el capítulo» (sin «Leer capítulo»)', hs[0] and hs[1] == 'Ver en el capítulo' and hs[2], [hit, hs])
        if hs[0]:
            pg.screenshot(path=f'{OUT}/v113_hoja_estudio_{S}.png')
            pg.locator('#rdsStudy').click(); pg.wait_for_timeout(1800)
            st = ev(pg, f"(() => {{ const a = [...document.querySelectorAll('#listBody .rd-v[data-v]')].find((x) => +x.dataset.v <= {tv2} && {tv2} <= +x.dataset.e); const r = a.getClientRects()[0]; return [document.body.classList.contains('rd-on'), Math.round(r.top), document.getElementById('rdcL').textContent]; }})()")
            check(f'{n} Ver en el capítulo: Lectura en el versículo', st[0] and 40 <= st[1] <= 160 and st[2] == 'Mateo 16', st)
        closeall(pg)
        # ---- Biblia: en el mismo versículo ----
        if mob:
            ev(pg, "scrollTo(0, 0)"); pg.wait_for_timeout(300); scroll(pg, 900); scroll(pg, -60, 2)
            v0 = ev(pg, "(() => { const c = [...document.querySelectorAll('#listBody .rd-v[data-v]')].find((x) => x.getBoundingClientRect().bottom > 70); return c ? +c.dataset.v : -1; })()")
            pg.locator('#tabbar .tab[data-tab="biblia"]').click(); pg.wait_for_timeout(1800)
            st = ev(pg, "(() => { const g = [...document.querySelectorAll('#listBody .ls-grp[data-v]')].find((x) => x.getBoundingClientRect().bottom > 70); return [document.body.classList.contains('rd-on'), g ? +g.dataset.v : -1]; })()")
            check(f'{n} Biblia: Estudio en el mismo versículo', not st[0] and abs(st[1] - v0) <= 1, [v0, st])
            # (pellizcar: ahora es el tamaño de letra; ver shot113p.py)
        ctx.close()
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
