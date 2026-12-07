"""v68: en Estudio, los íconos (+, estudios, nota) se quedan junto a la cita y, si no cabe, baja «Griego»;
«Proyectar»: un versículo a la vez, en pantalla completa y con letra grande, desde la hoja, el menú ⋮ o un estudio."""
import sys, os, json, time
sys.path.insert(0, '.'); sys.path.insert(0, './rojo')
from fontpeek import ctx
import vref
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots68/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:400] if info != '' else ''))
    if not cond: fails.append(name)
R = vref.parse_usfm_ref
A25, J316, J33, J37, R828, TS310 = R('ACT 24:25'), R('JHN 3:16'), R('JHN 3:3'), R('JHN 3:7'), R('ROM 8:28'), R('2TH 3:10')
NOW = int(time.time() * 1000)
def seed(c, notes=None, studies=None, mode=None, size=None):
    js = []
    if notes is not None: js.append("localStorage.setItem('conexiones-biblia-notas', %s);" % json.dumps(json.dumps(notes)))
    if studies is not None: js.append("localStorage.setItem('conexiones-biblia-estudios', %s);" % json.dumps(json.dumps(studies)))
    if mode: js.append("localStorage.setItem('conexiones-biblia-modo', '%s');" % mode)
    if size: js.append("localStorage.setItem('conexiones-biblia-tamano', '%s');" % size)
    c.add_init_script("try { if (!sessionStorage.getItem('seed')) { sessionStorage.setItem('seed', 1); %s } } catch (e) {}" % ' '.join(js))
ROW = """() => { const h = document.querySelector('#listBody .lv-head'), q = (s) => { const e = h.querySelector(s); if (!e || e.hidden) return null; const r = e.getBoundingClientRect(); return { t: Math.round(r.top), b: Math.round(r.bottom), l: Math.round(r.left), r: Math.round(r.right), m: Math.round(r.top + r.height / 2) }; };
  return { ref: q('.lv-hr'), og: q('.og-btn'), ic: q('.lv-ic'), mk: q('.lv-mk'), sb: q('.lv-sb'), nb: q('.lv-nb'), tog: q('.ls-tog'), w: innerWidth, sw: document.documentElement.scrollWidth, ref_t: h.querySelector('.lv-hr').textContent }; }"""
PJ = """() => { const d = document.getElementById('pj'), tx = document.getElementById('pjTx'), box = document.getElementById('pjBox');
  const w = tx.querySelector('.wj');
  return { open: d.open, n: document.getElementById('pjN').textContent, ref: (document.getElementById('pjRef') || {}).textContent || '', px: parseFloat(tx.style.fontSize) || 0,
    fits: tx.offsetHeight <= box.clientHeight && tx.scrollWidth <= box.clientWidth, txh: tx.offsetHeight, boxh: box.clientHeight, wj: tx.querySelectorAll('.wj').length,
    wjc: w ? getComputedStyle(w).color : null, claro: d.classList.contains('claro'), negro: d.classList.contains('negro'), ctl: d.classList.contains('ctl'),
    ti: tx.classList.contains('pj-ti'), lb: [...tx.querySelectorAll('.pj-lb')].map((x) => x.textContent), two: !!tx.querySelector('.pj-2'), txt: tx.textContent,
    sheet: document.getElementById('rdSheet').open, std: document.getElementById('stDlg').open, bg: getComputedStyle(d).backgroundColor,
    store: localStorage.getItem('conexiones-biblia-proyectar'), say: document.getElementById('pjSay').textContent,
    top: (() => { const e = document.elementFromPoint(innerWidth / 2, innerHeight / 2); return !!(e && e.closest && e.closest('#pj')); })(), fsel: document.fullscreenElement ? document.fullscreenElement.id || document.fullscreenElement.tagName : null }; }"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    def wait_lv(p):
        p.wait_for_selector('#listBody .lv-head .lv-hr', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(700)

    # ---------- 1. Estudio: los íconos junto a la cita ----------
    print('== Estudio: el renglón de la cita')
    st = [{'id': 'abcd1234', 't': NOW, 'ti': 'Fe y obras', 'de': '', 'it': [[A25, 0, ''], [TS310, 0, '']]}]
    nt = {str(A25): {'c': 'amarillo', 'n': 'Félix tuvo miedo.', 't': 1}, str(TS310): {'c': '', 'n': 'El que no trabaja…', 't': 1}}
    for (wd, size, ref, tag) in [(390, 'xl', 'hechos-24:25', 'xl_390'), (360, 'xl', 'hechos-24:25', 'xl_360'), (390, 'xl', '2-tesalonicenses-3:10', 'xl_390_larga'), (390, 'm', 'hechos-24:25', 'm_390'), (320, 'xl', '2-tesalonicenses-3:10', 'xl_320_larga')]:
        c = ctx(b, ver='bes', viewport={'width': wd, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True)
        seed(c, notes=nt, studies=st, mode='estudio', size=size)
        p = c.new_page(); watch(p)
        p.goto(base + '#' + ref); wait_lv(p)
        r = p.evaluate(ROW)
        same = lambda a, z: a and z and (abs(a['m'] - z['m']) <= 4 or abs(a['t'] - z['t']) <= 4)   # mismo renglón (o el primero, si la cita ocupa dos)
        icons = all(r[k] for k in ('mk', 'sb', 'nb'))
        check(f'{tag}: los tres íconos a la vista ({r["ref_t"]})', icons, r)
        check(f'{tag}: los íconos y el número, en el renglón de la cita', same(r['ref'], r['mk']) and same(r['ref'], r['nb']) and same(r['ref'], r['tog']), r)
        check(f'{tag}: los íconos después de la cita, sin encimarse', r['mk']['l'] >= r['ref']['r'] - 1 and r['nb']['r'] <= r['tog']['l'] + 1 and r['sw'] <= r['w'], r)
        og_down = r['og']['t'] >= r['ref']['b'] - 2
        if size == 'm' and wd >= 390:
            check(f'{tag}: con letra normal, «Griego» en el mismo renglón', same(r['ref'], r['og']) and r['og']['r'] <= r['mk']['l'] + 1, r)
        else:
            check(f'{tag}: «Griego» en el mismo renglón si cabe, si no, abajo, debajo de la cita', (same(r['ref'], r['og']) and r['og']['r'] <= r['mk']['l'] + 1) or (og_down and abs(r['og']['l'] - r['ref']['l']) <= 2), r)
        print('     «Griego» ' + ('abajo' if og_down else 'en el renglón'))
        p.screenshot(path=OUT + f'estudio_{tag}.png', clip={'x': 0, 'y': max(0, r['ref']['t'] - 24), 'width': wd, 'height': 220})
        c.close()

    # ---------- 2. Proyectar desde la hoja del versículo (Lectura, teléfono) ----------
    print('== Proyectar desde la hoja (Lectura)')
    c = ctx(b, ver='rv', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    seed(c, mode='lectura')
    p = c.new_page(); watch(p)
    p.goto(base + '#juan-3'); p.wait_for_selector('.rd-v[data-v="%d"] .rd-n' % J316, timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(800)
    p.evaluate("(v) => document.querySelector('.rd-v[data-v=\"' + v + '\"]').scrollIntoView({ block: 'center' })", J316); p.wait_for_timeout(300)
    p.tap('.rd-v[data-v="%d"] .rd-n' % J316); p.wait_for_timeout(600)
    acts = p.evaluate("() => [...document.querySelectorAll('#rdSheet .rds-acts .rds-i')].filter((x) => !x.hidden).map((x) => { const r = x.getBoundingClientRect(), s = x.querySelector('span'); return [s.textContent, Math.round(r.width), Math.round(r.height), s.scrollWidth <= s.clientWidth + 1]; })")
    check('la hoja tiene «Proyectar», y los botones caben', any(a[0] == 'Proyectar' for a in acts) and all(a[3] for a in acts), acts)
    p.screenshot(path=OUT + 'hoja_con_proyectar.png')
    p.tap('#rdsProj'); p.wait_for_timeout(900)
    s = p.evaluate(PJ)
    check('«Proyectar» cierra la hoja y abre la proyección en Juan 3:16 (16 de 36)', s['open'] and not s['sheet'] and s['n'] == '16 / 36' and s['ref'] == 'Juan 3:16 · RV1909', s)
    check('el versículo cabe completo, con letra grande', s['fits'] and s['px'] >= 26, [s['px'], s['txh'], s['boxh']])
    check('la proyección queda encima de todo (en pantalla completa va ella, no la página)', s['top'] and s['fsel'] in (None, 'pjIn'), [s['top'], s['fsel']])
    check('de fondo negro', s['bg'] == 'rgb(0, 0, 0)' and not s['claro'], s['bg'])
    check('lo anuncia a los lectores de pantalla', s['say'].startswith('Juan 3:16. Porque de tal manera'), s['say'][:80])
    p.screenshot(path=OUT + 'proy_juan316_tel.png')
    fsd = p.evaluate("() => [!!document.fullscreenElement, document.activeElement && document.activeElement.id]")
    print('     pantalla completa:', fsd)
    seq = [('ArrowRight', '17 / 36'), (' ', '18 / 36'), ('PageDown', '19 / 36'), ('Enter', '20 / 36'), ('ArrowLeft', '19 / 36'), ('PageUp', '18 / 36'), ('ArrowUp', '17 / 36'), ('ArrowDown', '18 / 36'), ('End', '36 / 36'), ('ArrowRight', '36 / 36'), ('Home', '1 / 36'), ('ArrowLeft', '1 / 36')]
    got = []
    for k, want in seq:
        p.keyboard.press(k); p.wait_for_timeout(120); got.append((k, p.evaluate(PJ)['n'], want))
    check('teclado: → espacio Av Pág Intro ↓ avanzan; ← Re Pág ↑ regresan; Inicio y Fin; no pasa de los extremos', all(g[1] == g[2] for g in got), got)
    p.keyboard.press('ArrowRight'); p.keyboard.press('ArrowRight'); p.wait_for_timeout(200)
    s = p.evaluate(PJ)
    check('Juan 3:3: las palabras de Jesús en rojo (claro sobre negro)', s['n'] == '3 / 36' and s['wj'] >= 1 and s['wjc'] == 'rgb(255, 154, 146)', [s['n'], s['wj'], s['wjc']])
    p.keyboard.press('c'); p.wait_for_timeout(200)
    s = p.evaluate(PJ)
    check('«C»: fondo claro, el rojo de siempre, y se recuerda', s['claro'] and s['bg'] == 'rgb(255, 255, 255)' and s['wjc'] == 'rgb(179, 38, 30)' and json.loads(s['store'] or '{}').get('claro') is True, [s['bg'], s['wjc'], s['store']])
    p.screenshot(path=OUT + 'proy_juan33_claro.png')
    p.keyboard.press('c'); p.wait_for_timeout(150)
    for _ in range(4): p.keyboard.press('ArrowRight')
    p.wait_for_timeout(200)
    s0 = p.evaluate(PJ)
    p.keyboard.press('+'); p.wait_for_timeout(200); s1 = p.evaluate(PJ)
    p.keyboard.press('-'); p.keyboard.press('-'); p.wait_for_timeout(200); s2 = p.evaluate(PJ)
    check('Juan 3:7: «+» agranda y «−» achica la letra (sin que deje de caber)', s0['n'] == '7 / 36' and s1['px'] > s0['px'] and s2['px'] < s0['px'] and s1['fits'] and s2['fits'], [s0['n'], s0['px'], s1['px'], s2['px']])
    check('…y se recuerda el tamaño', abs(json.loads(s2['store'])['z'] - 0.87) < 0.02, s2['store'])
    p.keyboard.press('+'); p.wait_for_timeout(150)
    check('…y vuelve al de antes', abs(json.loads(p.evaluate(PJ)['store'])['z'] - 1) < 0.001 and p.evaluate(PJ)['px'] == s0['px'], p.evaluate(PJ)['store'])
    p.keyboard.press('b'); p.wait_for_timeout(150)
    s = p.evaluate(PJ); vis = p.evaluate("() => getComputedStyle(document.getElementById('pjStage')).visibility")
    check('«B»: pantalla en negro', s['negro'] and vis == 'hidden', [s['negro'], vis])
    p.screenshot(path=OUT + 'proy_negro.png')
    p.touchscreen.tap(350, 400); p.wait_for_timeout(200)
    s = p.evaluate(PJ)
    check('tocar con la pantalla en negro solo la vuelve a mostrar (no cambia de versículo)', not s['negro'] and s['n'] == '7 / 36', [s['negro'], s['n']])
    # tocar los lados y en medio
    p.touchscreen.tap(360, 400); p.wait_for_timeout(200); n1 = p.evaluate(PJ)['n']
    p.touchscreen.tap(30, 400); p.wait_for_timeout(200); n2 = p.evaluate(PJ)['n']
    check('tocar a la derecha avanza, a la izquierda regresa', n1 == '8 / 36' and n2 == '7 / 36', [n1, n2])
    p.wait_for_timeout(3300)
    check('la barra se oculta sola', not p.evaluate(PJ)['ctl'])
    p.touchscreen.tap(195, 400); p.wait_for_timeout(300)
    bar = p.evaluate("() => { const r = document.getElementById('pjBar').getBoundingClientRect(); return [document.getElementById('pj').classList.contains('ctl'), getComputedStyle(document.getElementById('pjBar')).opacity, Math.round(r.left), Math.round(r.right), Math.round(r.bottom), innerWidth, innerHeight]; }")
    check('tocar en medio muestra la barra, completa dentro de la pantalla', bar[0] and bar[1] == '1' and bar[2] >= 0 and bar[3] <= bar[5] and bar[4] <= bar[6], bar)
    p.screenshot(path=OUT + 'proy_barra.png')
    p.tap('#pjNext'); p.wait_for_timeout(200)
    check('la barra: «Siguiente» avanza', p.evaluate(PJ)['n'] == '8 / 36')
    p.tap('#pjPrev'); p.wait_for_timeout(200)
    check('la barra: «Anterior» regresa', p.evaluate(PJ)['n'] == '7 / 36')
    p.keyboard.press('ArrowRight'); p.wait_for_timeout(150)
    check('después de tocar la barra, las teclas siguen funcionando', p.evaluate(PJ)['n'] == '8 / 36', p.evaluate("() => document.activeElement && document.activeElement.id"))
    # deslizar
    p.mouse.move(300, 420); p.mouse.down(); p.mouse.move(200, 425, steps=4); p.mouse.move(90, 430, steps=4); p.mouse.up(); p.wait_for_timeout(200)
    n3 = p.evaluate(PJ)['n']
    p.mouse.move(90, 420); p.mouse.down(); p.mouse.move(300, 425, steps=6); p.mouse.up(); p.wait_for_timeout(200)
    n4 = p.evaluate(PJ)['n']
    check('deslizar a la izquierda avanza, a la derecha regresa', n3 == '9 / 36' and n4 == '8 / 36', [n3, n4])
    p.keyboard.press('Escape'); p.wait_for_timeout(400)
    s = p.evaluate(PJ); fs = p.evaluate("() => !!document.fullscreenElement")
    check('Esc sale (y deja la pantalla completa)', not s['open'] and not fs, [s['open'], fs])
    check('la página sigue en su lugar (Juan 3, Lectura)', p.evaluate("() => location.hash") == '#juan-3' and p.evaluate("() => document.body.classList.contains('rd-on')"))
    # el teléfono acostado
    p.set_viewport_size({'width': 844, 'height': 390}); p.wait_for_timeout(300)
    p.tap('.rd-v[data-v="%d"] .rd-n' % J316) if p.evaluate("(v) => { const r = document.querySelector('.rd-v[data-v=\"' + v + '\"] .rd-n').getBoundingClientRect(); return r.top > 60 && r.bottom < innerHeight - 10; }", J316) else None
    if not p.evaluate("() => document.getElementById('rdSheet').open"):
        p.evaluate("(v) => document.querySelector('.rd-v[data-v=\"' + v + '\"]').scrollIntoView({ block: 'center' })", J316); p.wait_for_timeout(300)
        p.tap('.rd-v[data-v="%d"] .rd-n' % J316)
    p.wait_for_timeout(500)
    p.tap('#rdsProj'); p.wait_for_timeout(800)
    s = p.evaluate(PJ)
    check('acostado: Juan 3:16 cabe, con letra grande', s['open'] and s['n'] == '16 / 36' and s['fits'] and s['px'] >= 24, [s['n'], s['px'], s['txh'], s['boxh']])
    p.screenshot(path=OUT + 'proy_juan316_acostado.png')
    p.set_viewport_size({'width': 390, 'height': 844}); p.wait_for_timeout(400)
    s = p.evaluate(PJ)
    check('al girar el teléfono, la letra se vuelve a ajustar', s['fits'] and s['px'] >= 26, [s['px'], s['txh'], s['boxh']])
    p.click('#pjX', force=True); p.wait_for_timeout(300)
    check('la × sale', not p.evaluate(PJ)['open'])

    # ---------- 3. el menú ⋮ en Lectura: desde el versículo de arriba ----------
    print('== Menú ⋮ en Lectura')
    p.goto(base + '#romanos-8'); p.wait_for_selector('.rd-v[data-v="%d"]' % R828, timeout=60000); p.wait_for_timeout(800)
    p.evaluate("(v) => { const e = document.querySelector('.rd-v[data-v=\"' + v + '\"]'); scrollTo(0, scrollY + e.getBoundingClientRect().top - 140); }", R828); p.wait_for_timeout(500)
    cur = p.evaluate("() => { const b = document.getElementById('rdRun'); return b && !b.hidden ? b.textContent : null; }")
    vis = lambda q: p.evaluate("(q) => { const e = document.querySelector(q); if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.bottom > 0 && r.top < innerHeight; }", q)
    p.tap('#lsMenuBtn' if vis('#lsMenuBtn') else '#rdMenuBtn'); p.wait_for_timeout(300)
    check('el menú ⋮ tiene «Proyectar»', p.is_visible('#lsProj'))
    p.screenshot(path=OUT + 'menu_lectura.png')
    p.tap('#lsProj'); p.wait_for_timeout(800)
    s = p.evaluate(PJ)
    top = ' '.join((cur or '').split()).split(' ←')[0]
    check('…y empieza en el versículo que va arriba, el de la barra (' + top + ')', s['open'] and top.startswith('Romanos 8:2') and s['ref'] == top + ' · RV1909' and s['n'] == top.split(':')[1] + ' / 39', [s['n'], s['ref'], top])
    check('…con el menú ya cerrado, y la proyección encima', p.evaluate("() => document.getElementById('lsMenu').hidden") and s['top'], s['top'])
    p.keyboard.press('Escape'); p.wait_for_timeout(300)

    # búsqueda de palabras: sin «Proyectar»
    p.goto(base + '#buscar=gracia'); p.wait_for_selector('#listBody .sr-row, #listBody .rd-v', timeout=60000); p.wait_for_timeout(800)
    p.tap('#lsMenuBtn' if vis('#lsMenuBtn') else '#rdMenuBtn'); p.wait_for_timeout(300)
    check('en una búsqueda de palabras, el menú ⋮ no ofrece «Proyectar»', not p.is_visible('#lsProj') and not p.evaluate("() => document.getElementById('lsMenu').hidden"))
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    c.close()

    # ---------- 4. Estudio: el menú ⋮ con un versículo y con un pasaje ----------
    print('== Menú ⋮ en Estudio')
    c = ctx(b, ver='rv', viewport={'width': 412, 'height': 900}, device_scale_factor=2, is_mobile=True, has_touch=True)
    seed(c, mode='estudio')
    p = c.new_page(); watch(p)
    p.goto(base + '#juan-3:16'); wait_lv(p)
    p.tap('#lsMenuBtn'); p.wait_for_timeout(300); p.tap('#lsProj'); p.wait_for_timeout(800)
    s = p.evaluate(PJ)
    check('un solo versículo: su capítulo, desde ese versículo (16 de 36)', s['open'] and s['n'] == '16 / 36' and s['ref'] == 'Juan 3:16 · RV1909', [s['n'], s['ref']])
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    p.goto(base + '#romanos-8:28-39'); wait_lv(p)
    p.tap('#lsMenuBtn'); p.wait_for_timeout(300); p.tap('#lsProj'); p.wait_for_timeout(800)
    s = p.evaluate(PJ)
    check('un pasaje: solo sus versículos, desde el primero (1 de 12)', s['open'] and s['n'] == '1 / 12' and s['ref'] == 'Romanos 8:28 · RV1909', [s['n'], s['ref']])
    p.keyboard.press('End'); p.wait_for_timeout(150)
    check('…hasta el último (Romanos 8:39)', p.evaluate(PJ)['ref'] == 'Romanos 8:39 · RV1909', p.evaluate(PJ)['ref'])
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    # un capítulo en Estudio: desde el versículo que va arriba
    p.goto(base + '#juan-3'); wait_lv(p)
    p.evaluate("(v) => { const e = document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"]'); scrollTo(0, scrollY + e.getBoundingClientRect().top - 150); }", J316); p.wait_for_timeout(600)
    p.tap('#lsMenuBtn' if p.evaluate("() => { const r = document.getElementById('lsMenuBtn').getBoundingClientRect(); return r.width > 0 && r.top >= 0 && r.bottom < innerHeight; }") else '#rdMenuBtn'); p.wait_for_timeout(300); p.tap('#lsProj'); p.wait_for_timeout(800)
    s = p.evaluate(PJ)
    top = ' '.join((p.evaluate("() => document.getElementById('rdRun').textContent") or '').split()).split(' ←')[0]
    check('un capítulo en Estudio: desde el versículo que va arriba, el de la barra (' + top + ')', s['open'] and top.startswith('Juan 3:1') and s['ref'] == top + ' · RV1909' and s['n'] == top.split(':')[1] + ' / 36', [s['n'], s['ref'], top])
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    # salmo con título: sin el título
    p.goto(base + '#salmos-23:1'); wait_lv(p)
    p.tap('#lsMenuBtn'); p.wait_for_timeout(300); p.tap('#lsProj'); p.wait_for_timeout(800)
    s = p.evaluate(PJ)
    check('Salmos 23:1 sin el título del salmo («Salmo de David»)', s['n'] == '1 / 6' and s['txt'].startswith('Jehová es mi pastor') and 'Salmo de David' not in s['txt'], s['txt'][:80])
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    c.close()

    # ---------- 5. un estudio: su título y sus pasajes ----------
    print('== Proyectar un estudio')
    c = ctx(b, ver='rv', viewport={'width': 412, 'height': 900}, device_scale_factor=2, is_mobile=True, has_touch=True)
    seed(c, studies=[{'id': 'fe20261202', 't': NOW, 'ti': 'La fe que salva', 'de': 'Para el sábado.', 'it': [[J316, 0, 'El amor de Dios'], [R828, 2, '']]}])
    p = c.new_page(); watch(p)
    p.goto(base); p.wait_for_selector('#listBody .rd-v', timeout=60000); p.wait_for_timeout(500)
    p.click('#tabbar .tab[data-tab="st"]'); p.wait_for_timeout(300); p.click('#stUl .stl-it >> text=La fe que salva'); p.wait_for_timeout(600)
    p.click('#stMenuBtn'); p.wait_for_timeout(200)       # (v78: en ⋮)
    check('el estudio tiene «Proyectar»', p.is_visible('#stProj') and p.is_enabled('#stProj'))
    p.screenshot(path=OUT + 'estudio_botones.png')
    p.click('#stProj'); p.wait_for_timeout(900)
    s = p.evaluate(PJ)
    check('empieza con el título del estudio y cuántos pasajes tiene (1 de 5)', s['open'] and s['ti'] and s['n'] == '1 / 5' and s['txt'] == 'La fe que salva2 pasajes' and s['ref'] == '', s)
    check('…encima del estudio', s['top'] and s['fsel'] in (None, 'pjIn'), [s['top'], s['fsel']])
    p.screenshot(path=OUT + 'proy_estudio_titulo.png')
    p.keyboard.press('ArrowRight'); p.wait_for_timeout(150); s1 = p.evaluate(PJ)
    p.keyboard.press('ArrowRight'); p.wait_for_timeout(150); s2 = p.evaluate(PJ)
    p.keyboard.press('End'); p.wait_for_timeout(150); s3 = p.evaluate(PJ)
    check('luego sus pasajes, un versículo a la vez', [s1['ref'], s2['ref'], s3['ref']] == ['Juan 3:16 · RV1909', 'Romanos 8:28 · RV1909', 'Romanos 8:30 · RV1909'], [s1['ref'], s2['ref'], s3['ref']])
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    s = p.evaluate(PJ)
    check('Esc sale de la proyección y deja abierto el estudio', not s['open'] and s['std'], [s['open'], s['std']])
    c.close()

    # ---------- 6. una pantalla grande, «Las dos» ----------
    print('== Pantalla grande, «Las dos»')
    c = ctx(b, ver='ambas', viewport={'width': 1920, 'height': 1080}, device_scale_factor=1)
    seed(c, mode='estudio')
    p = c.new_page(); watch(p)
    p.goto(base + '#juan-3:16'); wait_lv(p)
    p.click('#lsMenuBtn'); p.wait_for_timeout(300); p.click('#lsProj'); p.wait_for_timeout(1000)
    s = p.evaluate(PJ)
    check('«Las dos»: la RV1909 y la BES, cada una con su nombre, y caben', s['open'] and s['lb'] == ['Reina-Valera 1909', 'Español Sencillo'] and s['two'] and s['fits'] and s['ref'] == 'Juan 3:16', [s['lb'], s['two'], s['fits'], s['ref'], s['px']])
    check('…y encima de todo', s['top'] and s['fsel'] in (None, 'pjIn'), [s['top'], s['fsel']])
    p.screenshot(path=OUT + 'proy_tv_ambas.png')
    p.mouse.move(900, 500); p.mouse.move(960, 540); p.wait_for_timeout(300)
    check('con el ratón: mover el ratón muestra la barra', p.evaluate(PJ)['ctl'])
    p.screenshot(path=OUT + 'proy_tv_barra.png')
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    # una sola versión, verso corto en pantalla grande: no se ve exagerado
    p.evaluate("() => localStorage.setItem('conexiones-biblia-traduccion', 'rv')"); p.goto(base + '#juan-11:35'); p.reload(); wait_lv(p)
    p.click('#lsMenuBtn'); p.wait_for_timeout(300); p.click('#lsProj'); p.wait_for_timeout(900)
    s = p.evaluate(PJ)
    check('un versículo corto (Juan 11:35) en pantalla grande: grande, pero no desmedido', s['ref'] == 'Juan 11:35 · RV1909' and 120 <= s['px'] <= 240, [s['ref'], s['px']])
    p.screenshot(path=OUT + 'proy_tv_corto.png')
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    c.close()

    check('sin errores en la consola', not errs, errs[:5])
    b.close()
print('FALLAS:', len(fails)); [print('  -', f) for f in fails]
