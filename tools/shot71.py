"""v71: el buscador desde la barra de arriba; mantener presionada una flecha (menú para todos); la cita en Proyectar."""
import sys, os, json, re, time
sys.path.insert(0, '.'); sys.path.insert(0, './rojo')
from fontpeek import ctx
from fontpeek import cfg_open, cfg_close, set_ver, set_size, set_wj, cur_ver, cur_size   # v84: la configuración (el engrane de abajo)
import vref
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots71/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:400] if info != '' else ''))
    if not cond: fails.append(name)
R = vref.parse_usfm_ref
A255, A2510, A255b = R('ACT 25:5'), R('ACT 25:10'), R('ACT 25:6')
J316 = R('JHN 3:16')
Q = """() => { const tb = document.getElementById('toolbar'), r = tb.getBoundingClientRect(), sp = document.querySelector('.tb-space');
  return { flot: tb.classList.contains('flot'), top: Math.round(r.top), h: Math.round(r.height), w: Math.round(r.width), sp: sp ? Math.round(sp.getBoundingClientRect().height) : null,
    veil: !document.getElementById('qVeil').hidden, foc: document.activeElement && document.activeElement.id, sel: (() => { const j = document.getElementById('jump'); return j.value.slice(j.selectionStart, j.selectionEnd); })(), val: document.getElementById('jump').value,
    y: Math.round(scrollY), title: document.getElementById('lsTitle').textContent, sheet: document.getElementById('rdSheet').open, mode: document.body.classList.contains('rd-on') ? 'lectura' : 'estudio' }; }"""
LPM = "() => { const m = document.getElementById('lpMenu'); return m && !m.hidden ? [...m.querySelectorAll('button')].map((b) => b.textContent) : null; }"
# el menú: a la vista, completo y junto a la flecha que se presionó
LPPOS = """(s) => { const m = document.getElementById('lpMenu'), b = document.querySelector(s); if (!m || m.hidden) return null; const r = m.getBoundingClientRect(), q = b.getBoundingClientRect();
  return { pos: getComputedStyle(m).position, inView: r.top >= 0 && r.bottom <= innerHeight && r.left >= 0 && r.right <= innerWidth, near: Math.min(Math.abs(r.top - q.bottom), Math.abs(q.top - r.bottom)) <= 12, r: [r.left, r.top, r.right, r.bottom].map(Math.round), q: [q.left, q.top, q.right, q.bottom].map(Math.round) }; }"""
GRP = "() => { const gs = [...document.querySelectorAll('#listBody .ls-grp')]; return [gs.length, gs.filter((g) => g.classList.contains('closed')).length]; }"
ROWS = "() => { const rs = [...document.querySelectorAll('#listBody .lv-row')].filter((li) => !li.querySelector('.lv-exp').hidden); return [rs.length, rs.filter((li) => li.classList.contains('open')).length]; }"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    def seed(c, mode=None):
        c.add_init_script("try { if (!sessionStorage.getItem('seed')) { sessionStorage.setItem('seed', 1); localStorage.setItem('conexiones-biblia-modo', '%s'); } } catch (e) {}" % (mode or 'estudio'))
    def wait_lv(p):
        p.wait_for_selector('#listBody .lv-head .lv-hr', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(700)
    def to_v(p, v, off=220):
        p.evaluate("([v, o]) => { const e = document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"]'); scrollTo(0, scrollY + e.getBoundingClientRect().top - o); }", [v, off]); p.wait_for_timeout(400)
    def hold_touch(p, sel, ms=750):
        # a un tercio de la pantalla (no debajo de la flecha de «subir», que está a media altura) y comprobando que el dedo cae en él
        p.evaluate("(s) => { const e = document.querySelector(s); const b = e.getBoundingClientRect(); if (b.top < 90 || b.bottom > innerHeight * 0.42) scrollTo(0, scrollY + b.top - innerHeight * 0.3); }", sel)
        p.wait_for_timeout(350)
        r = p.evaluate("(s) => { const e = document.querySelector(s); const b = e.getBoundingClientRect(); const x = b.left + b.width / 2, y = b.top + b.height / 2; const h = document.elementFromPoint(x, y); return [x, y, !!(h && e.contains(h))]; }", sel)
        assert r[2], ('el dedo no cae en', sel, r)
        cdp = p.context.new_cdp_session(p)
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': r[0], 'y': r[1]}]})
        time.sleep(ms / 1000)
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        p.wait_for_timeout(350); cdp.detach()

    # ---------- 1. el buscador desde la barra de arriba ----------
    print('== El buscador desde la barra')
    c = ctx(b, ver='bes', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True); seed(c)
    p = c.new_page(); watch(p)
    p.goto(base + '#hechos-25'); wait_lv(p)
    to_v(p, A2510)
    s0 = p.evaluate(Q)
    q = p.evaluate("() => { const b = document.getElementById('rdRunQ'); const r = b.getBoundingClientRect(); return [!!b.offsetParent, b.querySelector('svg') !== null, document.getElementById('rdRunT').textContent, Math.round(r.width)]; }")
    check('la barra de arriba: la cita con su lupa (un botón)', q[0] and q[1] and q[2].startswith('Hechos 25:'), q)
    p.screenshot(path=OUT + 'barra_lupa.png')
    p.tap('#rdRunQ'); p.wait_for_timeout(400)
    s1 = p.evaluate(Q)
    check('tocar la cita abre el buscador ahí mismo (flotando arriba), sin mover la página', s1['flot'] and s1['top'] >= 0 and s1['top'] <= 20 and s1['veil'] and s1['y'] == s0['y'] and s1['sp'] == s0['h'], [s0, s1])
    check('…con el cursor en el cuadro (y lo escrito, seleccionado: escribir lo reemplaza)', s1['foc'] == 'jump' and s1['sel'] == s1['val'], s1)
    p.screenshot(path=OUT + 'buscador_flotante.png')
    # tocar fuera: se cierra y ese toque no hace nada más
    p.touchscreen.tap(195, 700); p.wait_for_timeout(500)
    s2 = p.evaluate(Q)
    check('tocar fuera lo cierra (y ese toque no abre nada)', not s2['flot'] and not s2['veil'] and s2['sp'] is None and not s2['sheet'] and s2['y'] == s0['y'], s2)
    # buscar otro pasaje
    p.tap('#rdRunQ'); p.wait_for_timeout(300)
    p.keyboard.type('Juan 3:16'); p.keyboard.press('Enter'); p.wait_for_timeout(1500)
    s3 = p.evaluate(Q)
    check('escribir otro pasaje y buscar: lo abre y el buscador vuelve a su lugar', s3['title'] == 'Juan 3:16' and not s3['flot'] and s3['sp'] is None, s3)
    p.evaluate("() => scrollTo(0, document.documentElement.scrollHeight)"); p.wait_for_timeout(500)
    p.tap('#rdRunQ'); p.wait_for_timeout(300)
    s3b = p.evaluate(Q)
    check('al volver a abrirlo, lo último que buscaste queda seleccionado', s3b['flot'] and s3b['val'] == 'Juan 3:16' and s3b['sel'] == 'Juan 3:16', s3b)
    p.screenshot(path=OUT + 'buscador_seleccionado.png')
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    p.tap('#listBody a.lv-go >> nth=0'); p.wait_for_timeout(700)          # la hoja de una conexión…
    p.tap('#rdsStudy'); p.wait_for_timeout(1500)                          # …«Ver sus conexiones» (agrega una entrada al historial)
    t1 = p.evaluate(Q)['title']
    p.evaluate("() => scrollTo(0, document.documentElement.scrollHeight)"); p.wait_for_timeout(500)
    p.tap('#rdRunQ'); p.wait_for_timeout(300)
    check('(abierto otra vez, en ' + t1 + ')', p.evaluate(Q)['flot'] and t1 != 'Juan 3:16', p.evaluate(Q))
    p.go_back(); p.wait_for_timeout(1500)
    s3c = p.evaluate(Q)
    check('con el buscador abierto, «atrás» del navegador regresa al pasaje anterior y lo cierra', s3c['title'] == 'Juan 3:16' and not s3c['flot'] and not s3c['veil'] and s3c['sp'] is None, s3c)
    # el modo desde el buscador flotante
    p.goto(base + '#hechos-25'); wait_lv(p); to_v(p, A2510)
    p.tap('#rdRunQ'); p.wait_for_timeout(300)
    p.tap('#modeSeg [data-mode="lectura"]'); p.wait_for_timeout(1200)
    s4 = p.evaluate(Q)
    check('cambiar a Lectura desde ahí: cambia y el buscador vuelve a su lugar', s4['mode'] == 'lectura' and not s4['flot'], s4)
    p.tap('#modeSeg [data-mode="estudio"]') if p.is_visible('#modeSeg') else None
    p.wait_for_timeout(800)
    # v84: el buscador flotante ya no lleva la versión (está en la configuración): solo el buscador, el modo y los filtros
    p.goto(base + '#hechos-25'); wait_lv(p); to_v(p, A2510)
    p.tap('#rdRunQ'); p.wait_for_timeout(300)
    s5 = p.evaluate(Q)
    hd = p.evaluate("() => [getComputedStyle(document.querySelector('.tb-head')).display, !!document.querySelector('#verBtn, #sizeBtn')]")
    check('el buscador flotante: sin el nombre de la app, la versión ni «Aa» (v84)', s5['flot'] and hd == ['none', False], [s5, hd])
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    check('Esc lo cierra', not p.evaluate(Q)['flot'])
    c.close()
    # con teclado: «/»
    c = ctx(b, ver='rv', viewport={'width': 1280, 'height': 820}); seed(c)
    p = c.new_page(); watch(p)
    p.goto(base + '#hechos-25'); wait_lv(p)
    p.keyboard.press('/'); p.wait_for_timeout(200)
    s = p.evaluate(Q)
    check('computadora: «/» arriba pone el cursor en el buscador (sin flotar)', s['foc'] == 'jump' and not s['flot'], s)
    p.keyboard.press('Escape'); p.evaluate("() => document.activeElement.blur()"); to_v(p, A2510)
    p.keyboard.press('/'); p.wait_for_timeout(300)
    s = p.evaluate(Q)
    check('…y en medio de la lista, lo trae flotando', s['foc'] == 'jump' and s['flot'], s)
    p.screenshot(path=OUT + 'compu_buscador.png')
    p.mouse.click(640, 700); p.wait_for_timeout(300)
    check('clic fuera lo cierra', not p.evaluate(Q)['flot'])
    c.close()

    # ---------- 2. mantener presionada una flecha ----------
    print('== Mantener presionada una flecha')
    c = ctx(b, ver='bes', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True); seed(c)
    p = c.new_page(); watch(p)
    p.goto(base + '#hechos-25'); wait_lv(p)
    to_v(p, A255)
    tog = '#listBody .ls-grp[data-v="%d"] .ls-tog' % A255
    g0 = p.evaluate(GRP); e0 = p.get_attribute(tog, 'aria-expanded')
    hold_touch(p, tog)
    m = p.evaluate(LPM)
    check('mantener presionada la flecha de un versículo (todas abiertas): solo «Ver solo los versículos»', m == ['Ver solo los versículos'] and p.get_attribute(tog, 'aria-expanded') == e0 and p.evaluate(GRP) == g0, [m, g0, e0])
    pos = p.evaluate(LPPOS, tog)
    check('…el menú aparece junto a la flecha, completo y a la vista', pos and pos['pos'] == 'fixed' and pos['inView'] and pos['near'], pos)
    p.screenshot(path=OUT + 'lp_versiculo.png')
    p.tap('#lpMenu button'); p.wait_for_timeout(500)
    g1 = p.evaluate(GRP)
    check('…y oculta las conexiones de todos', g1[1] == g1[0] and p.evaluate(LPM) is None, g1)
    hold_touch(p, tog)
    check('todas ocultas: solo «Ver todas las conexiones»', p.evaluate(LPM) == ['Ver todas las conexiones'])
    p.touchscreen.tap(195, 780); p.wait_for_timeout(400)
    check('tocar fuera cierra el menú (y no cambia nada)', p.evaluate(LPM) is None and p.evaluate(GRP) == g1)
    p.tap(tog); p.wait_for_timeout(400)
    check('un toque corto sigue abriendo o cerrando solo ese versículo', p.evaluate(GRP)[1] == g1[0] - 1)
    hold_touch(p, tog)
    check('con unas abiertas y otras no: las dos opciones', p.evaluate(LPM) == ['Ver todas las conexiones', 'Ver solo los versículos'], p.evaluate(LPM))
    p.tap('#lpMenu button >> nth=0'); p.wait_for_timeout(600)
    check('«Ver todas las conexiones» las abre todas', p.evaluate(GRP)[1] == 0)
    # la ⌄ de una conexión
    p.evaluate("() => { const li = [...document.querySelectorAll('#listBody .lv-row')].find((x) => !x.querySelector('.lv-exp').hidden && x.getBoundingClientRect().top > 0); li.querySelector('.lv-exp').id = 'exA'; }")
    r0 = p.evaluate(ROWS)
    hold_touch(p, '#exA')
    m = p.evaluate(LPM)
    check('mantener presionada la ⌄ de una conexión: «Ver textos completos» (y esa no cambia)', m == ['Ver textos completos'] and p.evaluate(ROWS) == r0, [m, r0])
    pos = p.evaluate(LPPOS, '#exA')
    check('…junto a esa flecha, completo y a la vista', pos and pos['pos'] == 'fixed' and pos['inView'] and pos['near'], pos)
    p.screenshot(path=OUT + 'lp_conexion.png')
    p.tap('#lpMenu button'); p.wait_for_timeout(600)
    r1 = p.evaluate(ROWS)
    check('…abre el texto completo de todas', r1[1] == r1[0] and r1[0] > 2, r1)
    hold_touch(p, '#exA')
    check('todas completas: solo «Ver textos en 3 líneas»', p.evaluate(LPM) == ['Ver textos en 3 líneas'], p.evaluate(LPM))
    p.tap('#lpMenu button'); p.wait_for_timeout(600)
    check('…y las vuelve a 3 líneas', p.evaluate(ROWS)[1] == 0, p.evaluate(ROWS))
    # el menú ⋮ con los mismos nombres
    p.evaluate("() => scrollTo(0, 0)"); p.wait_for_timeout(300)
    p.tap('#lsMenuBtn'); p.wait_for_timeout(300)
    labs = p.evaluate("() => [...document.querySelectorAll('#lsMenu #lsOpen span, #lsMenu #lsClose span')].map((s) => s.textContent)")
    check('el menú ⋮ usa los mismos nombres', labs == ['Ver solo los versículos', 'Ver todas las conexiones'], labs)
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    c.close()
    # computadora: clic derecho
    c = ctx(b, ver='rv', viewport={'width': 1280, 'height': 820}); seed(c)
    p = c.new_page(); watch(p)
    p.goto(base + '#hechos-25'); wait_lv(p)
    to_v(p, A255, 160)
    p.click('#listBody .ls-grp[data-v="%d"] .ls-tog' % A255, button='right'); p.wait_for_timeout(300)
    check('computadora: clic derecho en la flecha abre el mismo menú', p.evaluate(LPM) == ['Ver solo los versículos'])
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    check('Esc lo cierra', p.evaluate(LPM) is None)
    c.close()

    # ---------- 3. Proyectar: la cita debajo del versículo, en proporción ----------
    print('== Proyectar: la cita')
    PJ = """() => { const tx = document.getElementById('pjTx'), c = document.getElementById('pjRef'), box = document.getElementById('pjBox');
      if (!c) return { cite: null, ti: tx.classList.contains('pj-ti') };
      const cr = c.getBoundingClientRect(), tr = tx.getBoundingClientRect(), f = parseFloat(getComputedStyle(tx).fontSize), cf = parseFloat(getComputedStyle(c).fontSize);
      const rs = [...tx.childNodes].filter((n) => n !== c); const rg = document.createRange(); rg.setStartBefore(tx.firstChild); rg.setEndBefore(c); const lr = rg.getBoundingClientRect();
      return { cite: c.textContent, f, cf, ratio: Math.round(cf / f * 100) / 100, below: cr.top >= lr.bottom - 1, right: Math.abs(cr.right - tr.right) < 2 || Math.round(c.scrollWidth) <= Math.round(tr.width), fits: tx.offsetHeight <= box.clientHeight, align: getComputedStyle(c).textAlign }; }"""
    for (tag, kw, h) in [('tel', dict(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True), '#juan-3:16'),
                         ('tv', dict(viewport={'width': 1920, 'height': 1080}), '#juan-11:35')]:
        c = ctx(b, ver='rv', **kw); seed(c)
        p = c.new_page(); watch(p)
        p.goto(base + h); wait_lv(p)
        p.click('#lsMenuBtn'); p.wait_for_timeout(300); p.click('#lsProj'); p.wait_for_timeout(1000)
        s = p.evaluate(PJ)
        check(f'{tag}: la cita va debajo del versículo, a la derecha, en proporción a su letra (la mitad)', s['cite'] and s['below'] and s['align'] == 'right' and (abs(s['ratio'] - 0.5) < 0.03 or s['cf'] == 16) and s['fits'], s)
        p.screenshot(path=OUT + f'proy_{tag}.png')
        p.keyboard.press('Escape'); p.wait_for_timeout(300)
        c.close()

    check('sin errores en la consola', not errs, errs[:5])
    b.close()
print('FALLAS:', len(fails)); [print('  -', f) for f in fails]
