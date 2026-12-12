"""v114: la hoja del versículo (colores, fila de íconos, Conexiones, griego)."""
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
    for w, h, theme in [(390, 844, 'light'), (390, 844, 'dark'), (320, 568, 'dark'), (1280, 800, 'dark')]:
        n = f'{w} {theme}'; S = f'{w}_{theme}'
        ctx, pg, cdp = setup(b, w, h, theme)
        ev(pg, "scrollTo(0, 0)"); (pg.click('#rdRunQ') if (not pg.is_visible('#jump') and pg.is_visible('#rdRunQ')) else pg.locator('#jump').click()); pg.locator('#jump').fill('Mateo 16'); pg.keyboard.press('Enter'); pg.wait_for_timeout(1800)
        tv = ev(pg, "(() => { const a = [...document.querySelectorAll('#listBody .rd-v[data-v]')][17]; a.scrollIntoView({ block: 'center' }); return +a.dataset.v; })()")
        pg.wait_for_timeout(400)
        x, y = ev(pg, f"(() => {{ const r = document.querySelector('#listBody .rd-v[data-v=\"{tv}\"]').getClientRects()[0]; return [r.left + 20, r.top + r.height / 2]; }})()")
        pg.mouse.click(x, y); pg.wait_for_timeout(1500)
        check(f'{n} hoja abierta', ev(pg, "document.getElementById('rdSheet').open"))
        ids = ev(pg, "['rdsNoteBtn','rdsStAdd','rdsMz','rdsShare','rdsMoreBtn'].map((i) => { const r = document.getElementById(i).getBoundingClientRect(); return [i, Math.round(r.left), Math.round(r.top), Math.round(r.width)]; })")
        check(f'{n} una fila de 5 íconos', len({i[2] for i in ids}) == 1 and [i[0] for i in ids] == sorted([i[0] for i in ids], key=lambda k: [q[1] for q in ids if q[0] == k][0]), ids)
        lab = ev(pg, "['rdsNoteBtn','rdsStAdd','rdsMz','rdsShare','rdsMoreBtn'].map((i) => document.getElementById(i).textContent.trim())")
        check(f'{n} rótulos', lab == ['Nota', 'Estudio', 'Memorizar', 'Compartir', 'Más'], lab)
        bd = ev(pg, "getComputedStyle(document.getElementById('rdsMz')).borderTopWidth")
        check(f'{n} sin recuadro', bd == '0px', bd)
        ctop = ev(pg, "(() => [document.getElementById('rdsMk').getBoundingClientRect().top, document.getElementById('rdsTxt').getBoundingClientRect().bottom, document.getElementById('rdsNoteBtn').getBoundingClientRect().top])()")
        check(f'{n} colores bajo el texto y sobre los íconos', ctop[1] <= ctop[0] < ctop[2], ctop)
        check(f'{n} sin ⊘', ev(pg, "!document.getElementById('rdsMkNone')"))
        st = ev(pg, "(() => { const r = document.getElementById('rdsStudy'); const c = getComputedStyle(r), h = getComputedStyle(document.getElementById('rdsWordsH')); return [r.textContent.trim(), c.textTransform, c.fontSize, c.fontWeight, c.letterSpacing, c.color, h.textTransform, h.fontSize, h.fontWeight, h.letterSpacing, h.color]; })()")
        check(f'{n} «Conexiones N» en mayúsculas, 12 px', st[1] == 'uppercase' and st[2] == '12px' and st[3] == '600' and st[6] == 'uppercase' and st[7] == '12px' and st[8] == '600' and st[4] == st[9] == '0.36px', st)
        check(f'{n} cantidad de conexiones', ev(pg, "/^\\d+$/.test(document.getElementById('rdsStudyN').textContent)"), ev(pg, "document.getElementById('rdsStudyN').textContent"))
        check(f'{n} sin «Conexiones más votadas»', ev(pg, "getComputedStyle(document.querySelector('#rdsRefsSec .rds-lab')).display === 'none' || document.getElementById('rdsRefsSec').classList.contains('no-lab')"))
        pg.wait_for_timeout(2500)
        wl = ev(pg, "(() => { const w = document.getElementById('rdsWords'); const ps = [...w.querySelectorAll('.rds-w')]; return [ps.length, new Set(ps.map((e) => Math.round(e.getBoundingClientRect().top))).size, w.scrollWidth > w.clientWidth]; })()")
        check(f'{n} griego en una línea', wl[0] > 3 and wl[1] == 1, wl)
        check(f'{n} griego se desliza', wl[2] or w >= 1280, wl)
        check(f'{n} Más cerrado', ev(pg, "document.getElementById('rdsMoreBox').hidden"))
        pg.locator('#rdsMoreBtn').click(); pg.wait_for_timeout(300)
        mi = ev(pg, "[...document.querySelectorAll('#rdsMoreBox .rds-mi')].filter((e) => !e.hidden).map((e) => e.textContent.trim())")
        check(f'{n} Más abre Copiar y Proyectar', not ev(pg, "document.getElementById('rdsMoreBox').hidden") and 'Copiar' in mi and 'Proyectar' in mi, mi)
        sh = ev(pg, "document.querySelector('#rdSheet').scrollHeight")
        pg.screenshot(path=f'{OUT}/v114_hoja_mas_{S}.png')
        pg.locator('#rdsCopy').click(); pg.wait_for_timeout(500)
        check(f'{n} Copiar avisa', 'copi' in ev(pg, "document.getElementById('rdsSt').textContent").lower() or 'No se pudo' in ev(pg, "document.getElementById('rdsSt').textContent"), ev(pg, "document.getElementById('rdsSt').textContent"))
        pg.locator('#rdsMoreBtn').click(); pg.wait_for_timeout(200)
        check(f'{n} Más se cierra', ev(pg, "document.getElementById('rdsMoreBox').hidden"))
        # colores: tocar uno marca; el mismo, lo quita
        pg.locator('#rdsMk [data-mk=verde]').click(); pg.wait_for_timeout(300)
        check(f'{n} color verde', ev(pg, "document.querySelector('#rdsMk [data-mk=verde]').getAttribute('aria-pressed')") == 'true')
        pg.screenshot(path=f'{OUT}/v114_hoja_{S}.png')
        pg.locator('#rdsMk [data-mk=verde]').click(); pg.wait_for_timeout(300)
        check(f'{n} otra vez lo quita', ev(pg, "document.querySelector('#rdsMk [data-mk=verde]').getAttribute('aria-pressed')") == 'false')
        # nota
        pg.locator('#rdsNoteBtn').click(); pg.wait_for_timeout(300)
        check(f'{n} Nota abre el cuadro', not ev(pg, "document.getElementById('rdsNote').hidden"))
        pg.screenshot(path=f'{OUT}/v114_hoja_nota_{S}.png')
        # Conexiones -> Estudio
        pg.locator('#rdsStudy').click(); pg.wait_for_timeout(1800)
        st = ev(pg, "[document.body.classList.contains('rd-on'), document.getElementById('lsTitle').textContent]")
        check(f'{n} Conexiones abre el Estudio', not st[0] and st[1].startswith('Mateo 16'), st)
        # Estudio: hoja con «Ver en el capítulo»
        closeall(pg)
        hv = ev(pg, "+document.querySelector('#listBody .ls-grp[data-v]').dataset.v")
        ev(pg, f"__t.rdSheetOpen({hv}, {hv}, null, false, {{ ctx: 'row' }})"); pg.wait_for_timeout(1200)
        t2 = ev(pg, "[document.getElementById('rdsStudyT').textContent, document.getElementById('rdsStudyN').textContent, getComputedStyle(document.querySelector('#rdsRefsSec .rds-lab')).display]")
        check(f'{n} Estudio: «Ver en el capítulo» sin cantidad, con su título', t2[0] == 'Ver en el capítulo' and t2[1] == '' and t2[2] != 'none', t2)
        pg.screenshot(path=f'{OUT}/v114_hoja_estudio_{S}.png')
        al = ev(pg, "(() => { const c = (e) => { const r = e.getBoundingClientRect(); return Math.round(r.left + r.width / 2); }; return [[...document.querySelectorAll('#rdsMk .mk-b')].map(c), ['rdsNoteBtn','rdsStAdd','rdsMz','rdsShare','rdsMoreBtn'].map((i) => c(document.getElementById(i)))]; })()")
        check(f'{n} cada color sobre su ícono', all(abs(a - b) <= 2 for a, b in zip(*al)), al)
        hh = ev(pg, "Math.round(document.getElementById('rdsStudy').getBoundingClientRect().height)")
        check(f'{n} renglón de al menos 40 px', hh >= 40, hh)
        hv = ev(pg, "(() => { const g = document.querySelector('#listBody .ls-grp[data-v]'); return g ? +g.dataset.v : 0; })()")
        if hv:
            ev(pg, f"__t.mkSheetOpen({hv}, false, true)"); pg.wait_for_timeout(800)
            vis = ev(pg, "['rdsNoteBtn','rdsStAdd','rdsMz','rdsShare','rdsMoreBtn','rdsStudy'].filter((i) => document.getElementById(i).offsetParent)")
            check(f'{n} «+»: solo Nota, Estudio y Memorizar', vis == ['rdsNoteBtn', 'rdsStAdd', 'rdsMz'], vis)
            pg.screenshot(path=f'{OUT}/v114_hoja_mas_corta_{S}.png')
            closeall(pg)
            ev(pg, f"__t.rdSheetOpen({hv}, {hv}, null, false, {{ ctx: 'row' }})"); pg.wait_for_timeout(800)
        pg.locator('#rdsStudy').click(); pg.wait_for_timeout(1800)
        check(f'{n} «Ver en el capítulo» abre la Lectura', ev(pg, "document.body.classList.contains('rd-on')"))
        closeall(pg)
        print('errs', errs); ctx.close()
    b.close()
print('FALLAS:', errs)
