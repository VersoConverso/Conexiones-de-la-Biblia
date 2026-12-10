"""v111: pistas de un renglón y barra de 4 pestañas (Biblia, Lo mío, Memorizar, Perfil)."""
import sys
from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8811/'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
SEED = """() => { const P = (t) => __t.parsePassages(t).blocks[0];
  const L = [['Juan 3:16', 'Tema del amor', 'Nota uno'], ['Salmos 23:1', '', 'Nota dos'], ['Romanos 8:28', 'Otro título', '']];
  const it = L.map(([t, q, n]) => { const b = P(t); return [b.v0, b.v1 - b.v0, n, q]; });
  localStorage.setItem('conexiones-biblia-estudios', JSON.stringify([{ id: 'abcd1234', t: 1765000000000, ti: 'Estudio', de: 'Una descripción', it }])); }"""
INIT = "try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); localStorage.setItem('conexiones-biblia-pantalla-completa', '0'); } catch (e) {}"
HINT = "(() => { const b = document.querySelector('.hint-b'); return b ? b.textContent : ''; })()"
def setup(b, w, h, theme, seed=True):
    mob = w <= 640
    ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme, has_touch=mob, is_mobile=mob, device_scale_factor=2)
    ctx.add_init_script(INIT)
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
    pg.goto(BASE + 't.html', wait_until='domcontentloaded'); pg.wait_for_timeout(300)
    if seed: pg.evaluate(SEED); pg.reload(wait_until='domcontentloaded')
    pg.wait_for_timeout(2200)
    return ctx, pg, (ctx.new_cdp_session(pg) if mob else None)
def ev(pg, js): return pg.evaluate(js)
def hold(cdp, pg, x, y, ms=800):
    if cdp:
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]}); pg.wait_for_timeout(ms)
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    else:
        pg.mouse.move(x, y); pg.mouse.down(); pg.wait_for_timeout(ms); pg.mouse.up()
    pg.wait_for_timeout(400)
def swipe(cdp, pg, x0, y0, x1, y1, steps=8):
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x0, 'y': y0}]})
    for i in range(1, steps + 1):
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x0 + (x1 - x0) * i / steps, 'y': y0 + (y1 - y0) * i / steps}]})
        pg.wait_for_timeout(16)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
def ctr(pg, sel):
    bb = pg.locator(sel).first.bounding_box(); return bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2
def tabsel(pg):
    return 'dialog[open] .tabbar.in-dlg' if ev(pg, "!!document.querySelector('dialog[open] .tabbar.in-dlg') && innerWidth <= 640") else '#tabbar'
def tab(pg, k):
    pg.locator(f'{tabsel(pg)} .tab[data-tab="{k}"]').click(); pg.wait_for_timeout(700)
def cur(pg):
    return ev(pg, "(() => { const t = document.querySelector('" + tabsel(pg) + " .tab[aria-current=\"page\"]'); return t ? t.dataset.tab : ''; })()")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'dark')]:
        n = f'{w} {theme}'; mob = w <= 640
        ctx, pg, cdp = setup(b, w, h, theme)
        # ---- la barra ----
        labs = ev(pg, "[...document.querySelectorAll('#tabbar .tab')].map((t) => [t.dataset.tab, t.querySelector(':scope > span:not(.cfg-ic)').textContent, Math.round(t.querySelector(':scope > span:not(.cfg-ic)').getBoundingClientRect().height)])")
        check(f'{n} 4 pestañas: Biblia, Lo mío, Memorizar, Perfil', [l[1] for l in labs] == ['Biblia', 'Lo mío', 'Memorizar', 'Perfil'], labs)
        check(f'{n} cada nombre en un renglón', all(l[2] < 20 for l in labs), labs)
        wd = ev(pg, "[...document.querySelectorAll('#tabbar .tab')].map((t) => Math.round(t.getBoundingClientRect().width))")
        check(f'{n} las 4 del mismo ancho', max(wd) - min(wd) <= 1, wd)
        check(f'{n} sin recuadros de ayuda', ev(pg, "document.querySelectorAll('.tip, [data-tip]').length") == 0)
        # ---- pista en la Biblia (Lectura: tocar un versículo) ----
        pg.wait_for_timeout(1500)
        t = ev(pg, HINT)
        check(f'{n} pista del versículo (Lectura)', 'Toca un versículo' in t, t)
        if t:
            hb = ev(pg, "(() => { const r = document.querySelector('.hint-b').getBoundingClientRect(); return [r.left, r.right, r.height]; })()")
            check(f'{n} la pista cabe y es de un renglón', hb[0] >= 7 and hb[1] <= w - 7 and hb[2] < 40, hb)
        pg.screenshot(path=f'{OUT}/v111_pista_versiculo_{w}_{theme}.png')
        pg.wait_for_timeout(6300)
        check(f'{n} la pista se va sola', ev(pg, HINT) == '')
        pg.locator('#listBody .rd-v[data-v]').nth(2).click(); pg.wait_for_timeout(600)
        check(f'{n} tocar un versículo: ya no sale', ev(pg, "__t.hintsGet().vtap") == -1, ev(pg, "__t.hintsGet()"))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
        ev(pg, "for (const d of document.querySelectorAll('dialog[open]')) d.close()")
        # Estudio: mantener presionado copia
        ev(pg, "localStorage.setItem('conexiones-biblia-pistas', JSON.stringify({ vtap: -1, bibtab: -1 }))")
        pg.locator('#modeSeg button[data-mode="estudio"]').click(); pg.wait_for_timeout(600)
        ev(pg, "document.querySelectorAll('.hint-b').forEach((e) => e.remove()); __t.hint.el = null"); pg.wait_for_timeout(3000)
        t = ev(pg, HINT); check(f'{n} pista del versículo (Estudio)', 'para copiarlo' in t, t)
        pg.screenshot(path=f'{OUT}/v111_pista_copiar_{w}_{theme}.png')
        a = ev(pg, """(() => { for (const a of document.querySelectorAll('#listBody a.lv-go, #listBody a.ls-go, #listBody .lv-vt')) { const r = a.getClientRects()[0]; if (r && r.top > 120 && r.bottom < innerHeight - 80) return [r.left + 10, r.top + r.height / 2]; } return null; })()""")
        if a:
            hold(cdp, pg, a[0], a[1])
            check(f'{n} mantener presionado: ya no sale', ev(pg, "__t.hintsGet().vhold") == -1, ev(pg, "__t.hintsGet()"))
        pg.locator('#modeSeg button[data-mode="lectura"]').click(); pg.wait_for_timeout(600)
        ev(pg, "document.querySelectorAll('.hint-b').forEach((e) => e.remove()); __t.hint.el = null")
        # ---- Lo mío ----
        tab(pg, 'mio')
        check(f'{n} Lo mío abre Estudios', ev(pg, "document.getElementById('stList').open && !document.getElementById('mkList').open"))
        check(f'{n} Lo mío marcada abajo', cur(pg) == 'mio', cur(pg))
        pg.wait_for_timeout(400)
        t = ev(pg, HINT); check(f'{n} pista de estudios', 'Reúne pasajes' in t, t)
        ov = ev(pg, "(() => { const b = document.querySelector('.hint-b'), g = document.querySelector('#stList .lm-seg'); return b && g ? [b.getBoundingClientRect().top, g.getBoundingClientRect().bottom] : null; })()")
        check(f'{n} la pista no tapa Estudios y Notas', ov and ov[0] >= ov[1], ov)
        pg.screenshot(path=f'{OUT}/v111_lo_mio_estudios_{w}_{theme}.png')
        pg.locator('#stList .lm-seg [data-lm="mk"]').click(); pg.wait_for_timeout(700)
        check(f'{n} Notas: abre notas y cierra estudios', ev(pg, "document.getElementById('mkList').open && !document.getElementById('stList').open"))
        check(f'{n} en Notas, Lo mío sigue marcada', cur(pg) == 'mio', cur(pg))
        check(f'{n} Notas subrayada', ev(pg, "document.querySelector('#mkList .lm-seg [data-lm=\"mk\"]').getAttribute('aria-selected')") == 'true')
        pg.screenshot(path=f'{OUT}/v111_lo_mio_notas_{w}_{theme}.png')
        if mob: tab(pg, 'biblia')
        else: pg.locator('#mkX').click(); pg.wait_for_timeout(500)
        check(f'{n} Biblia cierra', ev(pg, "!document.querySelector('dialog[open]')"))
        tab(pg, 'mio')
        check(f'{n} Lo mío recuerda Notas', ev(pg, "document.getElementById('mkList').open"))
        pg.locator('#mkList .lm-seg [data-lm="st"]').click(); pg.wait_for_timeout(700)
        check(f'{n} y vuelve a Estudios', ev(pg, "document.getElementById('stList').open && !document.getElementById('mkList').open"))
        # ---- estudio: pista de pulsación larga ----
        pg.locator('#stUl .stl-it').first.click(); pg.wait_for_timeout(1300)
        t = ev(pg, HINT); check(f'{n} pista: mantener presionado para editar', 'para editar' in t, t)
        pg.screenshot(path=f'{OUT}/v111_pista_estudio_{w}_{theme}.png')
        x, y = ctr(pg, '#stOl .std-th')
        hold(cdp, pg, x, y)
        check(f'{n} editar con pulsación larga: la pista ya no sale', ev(pg, "__t.ed() && __t.hintsGet().stedit === -1"), ev(pg, "__t.hintsGet()"))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        ev(pg, "for (const d of document.querySelectorAll('dialog[open]')) d.close()"); pg.wait_for_timeout(300)
        # ---- Memorizar ----
        ev(pg, "(() => { const b = __t.parsePassages('Amós 3:7').blocks[0]; __t.mzAdd(b.v0, 0, 'rv'); __t.mzStore(); })()")
        tab(pg, 'mz'); pg.wait_for_timeout(300)
        check(f'{n} Memorizar marcada', cur(pg) == 'mz', cur(pg))
        t = ev(pg, HINT); check(f'{n} pista de Memorizar', 'practicarlo' in t, t)
        pg.screenshot(path=f'{OUT}/v111_pista_memorizar_{w}_{theme}.png')
        pg.locator('#mzList .mzl-it').first.click(); pg.wait_for_timeout(900)
        check(f'{n} al practicar, la pista ya no sale', ev(pg, "__t.hintsGet().mz") == -1)
        if mob:
            ev(pg, "__t.mzCalm(true)"); pg.wait_for_timeout(800)
            t = ev(pg, HINT); check(f'{n} escondidos: pista de deslizar', 'Desliza' in t, t)
            pg.screenshot(path=f'{OUT}/v111_pista_deslizar_{w}_{theme}.png')
            swipe(cdp, pg, w / 2, h - 4, w / 2, h - 160); pg.wait_for_timeout(500)
            check(f'{n} deslizar: aparecen y la pista ya no sale', not ev(pg, "document.getElementById('mzDlg').classList.contains('mz-calm')") and ev(pg, "__t.hintsGet().mzswipe") == -1)
        else:
            ev(pg, "__t.mzCalm(true)"); pg.wait_for_timeout(800)
            check(f'{n} con ratón, sin pista de deslizar', ev(pg, HINT) == '')
        ev(pg, "for (const d of [...document.querySelectorAll('dialog[open]')].reverse()) d.close()"); pg.wait_for_timeout(400)
        # ---- Perfil ----
        tab(pg, 'cfg')
        check(f'{n} Perfil abre los ajustes con su nombre', ev(pg, "document.getElementById('acctDlg').open && document.getElementById('acTitle').textContent") == 'Perfil')
        check(f'{n} Perfil marcada', cur(pg) == 'cfg', cur(pg))
        pg.locator('#cfgHints').scroll_into_view_if_needed()
        pg.screenshot(path=f'{OUT}/v111_perfil_{w}_{theme}.png')
        ev(pg, "(() => { for (const b of document.querySelectorAll('.tab-cfg .tab-ac')) { b.hidden = false; b.classList.add('in'); b.querySelector('.ac-ini').textContent = 'I'; } })()"); pg.wait_for_timeout(200)
        pg.screenshot(path=f'{OUT}/v111_perfil_con_sesion_{w}_{theme}.png')
        y = ev(pg, "(() => { const t = document.querySelector('" + tabsel(pg) + "'); return [...t.querySelectorAll('.tab')].map((b) => Math.round(b.querySelector(':scope > span:not(.cfg-ic)').getBoundingClientRect().top)); })()")
        check(f'{n} los 4 nombres a la misma altura', max(y) - min(y) <= 1, y)
        ov = ev(pg, "(() => { const t = document.querySelector('" + tabsel(pg) + " .tab-cfg'); return [t.querySelector('.tab-ac').getBoundingClientRect().bottom, t.querySelector(':scope > span:not(.cfg-ic)').getBoundingClientRect().top]; })()")
        check(f'{n} la foto no toca el nombre', ov[0] + 2.5 <= ov[1] + 1, ov)
        pg.locator('#cfgHints').click(); pg.wait_for_timeout(400)
        check(f'{n} Volver a ver las pistas: se olvidan', ev(pg, "localStorage.getItem('conexiones-biblia-pistas') === null && __t.hint.seen.size === 0"))
        ev(pg, "for (const d of document.querySelectorAll('dialog[open]')) d.close()"); pg.wait_for_timeout(300)
        # ---- tres veces como máximo ----
        ev(pg, "localStorage.setItem('conexiones-biblia-pistas', JSON.stringify({ st: 3 }))")
        tab(pg, 'mio'); pg.wait_for_timeout(300)
        check(f'{n} después de 3 veces ya no sale', ev(pg, HINT) == '')
        ev(pg, "for (const d of document.querySelectorAll('dialog[open]')) d.close()"); pg.wait_for_timeout(300)
        # ---- modo: pista de Biblia ----
        pg.evaluate("window.scrollTo(0, 0)"); pg.wait_for_timeout(300)
        ev(pg, "__t.hint.seen.clear(); localStorage.removeItem('conexiones-biblia-pistas'); document.querySelectorAll('.hint-b').forEach((e) => e.remove()); __t.hint.el = null")
        pg.locator('#modeSeg button[aria-pressed="false"]').first.click(); pg.wait_for_timeout(1300)
        t = ev(pg, HINT); check(f'{n} cambiar de modo: pista de Biblia', 'Biblia' in t, t)
        pg.screenshot(path=f'{OUT}/v111_pista_modo_{w}_{theme}.png')
        x, y = ctr(pg, '#tabbar .tab[data-tab="biblia"]'); hold(cdp, pg, x, y)
        check(f'{n} mantener presionado Biblia: ya no sale', ev(pg, "__t.hintsGet().bibtab") == -1, ev(pg, "__t.hintsGet()"))
        ctx.close()
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
