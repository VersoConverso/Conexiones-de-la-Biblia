"""v110 (b): pantalla completa solo en Memorizar y Proyectar; estudio: título, nota y descripción con pulsación larga."""
import sys
from playwright.sync_api import sync_playwright
BASE = 'http://127.0.0.1:8806/'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
SEED = """() => { const P = (t) => __t.parsePassages(t).blocks[0];
  const L = [['Juan 3:16', 'Tema del amor', 'Nota uno'], ['Salmos 23:1', '', 'Nota dos'], ['Romanos 8:28', 'Otro título', '']];
  const it = L.map(([t, q, n]) => { const b = P(t); return [b.v0, b.v1 - b.v0, n, q]; });
  localStorage.setItem('conexiones-biblia-estudios', JSON.stringify([{ id: 'abcd1234', t: 1765000000000, ti: 'Estudio', de: 'Una descripción', it }])); }"""
INIT = """try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); %s } catch (e) {}
window.__fsReq = 0; const _rf = Element.prototype.requestFullscreen;
Element.prototype.requestFullscreen = function (o) { window.__fsReq++; return _rf ? _rf.call(this, o) : Promise.resolve(); };"""
def setup(b, w, h, theme, fsoff=False):
    ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme, has_touch=True, is_mobile=w <= 640)
    ctx.add_init_script(INIT % ("localStorage.setItem('conexiones-biblia-pantalla-completa', '0');" if fsoff else "localStorage.removeItem('conexiones-biblia-pantalla-completa');"))
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
    pg.goto(BASE + 't.html', wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    return ctx, pg, ctx.new_cdp_session(pg)
def ev(pg, js): return pg.evaluate(js)
def tap(cdp, pg, x, y, hold=0):
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
    if hold: pg.wait_for_timeout(hold)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    pg.wait_for_timeout(500)
def center(pg, sel):
    bb = pg.locator(sel).first.bounding_box(); return bb['x'] + min(40, bb['width'] / 2), bb['y'] + bb['height'] / 2
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'dark')]:
        n = f'{w} {theme}'
        ctx, pg, cdp = setup(b, w, h, theme)
        # ---- pantalla completa ----
        tap(cdp, pg, w / 2, h / 2)
        pg.mouse.click(w / 2, h / 2); pg.wait_for_timeout(300)
        check(f'{n} al tocar la página: no pide pantalla completa', ev(pg, "__fsReq") == 0 and ev(pg, "__t.FS.want.size") == 0)
        pg.mouse.wheel(0, 1500); pg.wait_for_timeout(800); pg.mouse.wheel(0, 1500); pg.wait_for_timeout(800)
        check(f'{n} al bajar en la Biblia (barras escondidas): tampoco', ev(pg, "__fsReq") == 0 and ev(pg, "__t.FS.want.size") == 0, ev(pg, "document.body.classList.contains('bars-hid')"))
        pg.evaluate("window.scrollTo(0, 0)"); pg.wait_for_timeout(400)
        pg.evaluate("(() => { const b = __t.parsePassages('Amós 3:7').blocks[0]; const [it] = __t.mzAdd(b.v0, 0, 'rv'); __t.mzStore(); __t.mzOpen(it); })()"); pg.wait_for_timeout(600)
        pg.mouse.click(w / 2, h / 3); pg.wait_for_timeout(400)
        check(f'{n} Memorizar: la pide', ev(pg, "__t.FS.want.has('mz')") and ev(pg, "__fsReq") >= 1, ev(pg, "__fsReq"))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
        if ev(pg, "document.getElementById('mzDlg').open"): pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
        check(f'{n} al cerrar Memorizar: ya no la pide', ev(pg, "__t.FS.want.size") == 0 and not ev(pg, "document.getElementById('mzDlg').open"))
        if ev(pg, "!!document.fullscreenElement"): pg.evaluate("document.exitFullscreen()"); pg.wait_for_timeout(400)
        # ---- estudio ----
        pg.evaluate(SEED); pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        pg.evaluate("__t.stOpen(__t.stGet('abcd1234'), false)"); pg.wait_for_timeout(700)
        x, y = center(pg, '#stOl .std-th >> nth=1'); tap(cdp, pg, x, y)
        check(f'{n} estudio: un toque en el título no edita', not ev(pg, "__t.ed()"))
        x, y = center(pg, '#stOl .std-nt'); tap(cdp, pg, x, y)
        check(f'{n} estudio: un toque en la nota no edita', not ev(pg, "__t.ed()"))
        x, y = center(pg, '#stDe'); tap(cdp, pg, x, y)
        check(f'{n} estudio: un toque en la descripción no edita', not ev(pg, "__t.ed()"))
        pg.screenshot(path=f'{OUT}/v110_estudio_{w}_{theme}.png')
        x, y = center(pg, '#stOl .std-th >> nth=1'); tap(cdp, pg, x, y, 800)
        fq = ev(pg, "(() => { const a = document.activeElement; return __t.ed() && a && a.classList.contains('std-qin') ? a.value : null; })()")
        check(f'{n} pulsación larga en el título: edita ese título', fq == 'Otro título', fq)
        sel = ev(pg, "String(getSelection())")
        check(f'{n} sin texto seleccionado', sel == '', sel)
        pg.screenshot(path=f'{OUT}/v110_titulo_largo_{w}_{theme}.png')
        pg.evaluate("__t.stOpen(__t.stGet('abcd1234'), false)"); pg.wait_for_timeout(700)
        x, y = center(pg, '#stOl .std-nt >> nth=1'); tap(cdp, pg, x, y, 800)
        fn = ev(pg, "(() => { const a = document.activeElement; return __t.ed() && a && a.classList.contains('std-nin') ? a.value : null; })()")
        check(f'{n} pulsación larga en la nota: edita esa nota', fn == 'Nota dos', fn)
        pg.evaluate("__t.stOpen(__t.stGet('abcd1234'), false)"); pg.wait_for_timeout(700)
        x, y = center(pg, '#stDe'); tap(cdp, pg, x, y, 800)
        check(f'{n} pulsación larga en la descripción: la edita', ev(pg, "__t.ed() && document.activeElement && document.activeElement.id === 'stDeIn'"))
        if w > 640:
            pg.evaluate("__t.stOpen(__t.stGet('abcd1234'), false)"); pg.wait_for_timeout(700)
            x, y = center(pg, '#stOl .std-th >> nth=0'); pg.mouse.move(x, y); pg.mouse.down(); pg.wait_for_timeout(800); pg.mouse.up(); pg.wait_for_timeout(500)
            check(f'{n} con el ratón, mantener presionado también edita', ev(pg, "__t.ed() && document.activeElement.classList.contains('std-qin')"))
        # ---- Proyectar ----
        pg.evaluate("__t.stOpen(__t.stGet('abcd1234'), false)"); pg.wait_for_timeout(700)
        pg.click('#stMenuBtn'); pg.wait_for_timeout(300); pg.click('#stProj'); pg.wait_for_timeout(900)
        check(f'{n} Proyectar: pide pantalla completa', ev(pg, "document.getElementById('pj').open") and ev(pg, "__t.FS.want.has('pj')"))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(600)
        check(f'{n} al cerrar Proyectar: ya no la pide', not ev(pg, "document.getElementById('pj').open") and not ev(pg, "__t.FS.want.has('pj')"))
        ctx.close()
        # ---- interruptor apagado ----
        ctx, pg, cdp = setup(b, w, h, theme, fsoff=True)
        pg.evaluate("(() => { const b = __t.parsePassages('Amós 3:7').blocks[0]; const [it] = __t.mzAdd(b.v0, 0, 'rv'); __t.mzOpen(it); })()"); pg.wait_for_timeout(600)
        pg.mouse.click(w / 2, h / 3); pg.wait_for_timeout(400)
        check(f'{n} apagada en Mis ajustes: Memorizar no la pide', ev(pg, "__t.FS.want.size") == 0 and ev(pg, "__fsReq") == 0)
        lab = ev(pg, "document.querySelector('#cfgFsRow small').textContent")
        check(f'{n} el interruptor dice «Al memorizar y al proyectar»', lab == 'Al memorizar y al proyectar', lab)
        ctx.close()
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
