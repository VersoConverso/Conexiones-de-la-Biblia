"""v70: número del versículo en Estudio; la barra de arriba cambia en cuanto el texto queda debajo; menú ⋮ (nombres y orden);
Memorizar con ‹ y ›; la flecha para ir arriba a media pantalla."""
import sys, os, json, re
sys.path.insert(0, '.'); sys.path.insert(0, './rojo')
from fontpeek import ctx
import vref
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots70/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:400] if info != '' else ''))
    if not cond: fails.append(name)
R = vref.parse_usfm_ref
A1, A21, A22, A23, A24, A25, A26, A27 = (R('ACT 24:%d' % i) for i in (1, 21, 22, 23, 24, 25, 26, 27))
N1331, N1332, N141 = R('NUM 13:31'), R('NUM 13:32'), R('NUM 14:1')
GEN11, REV2221 = R('GEN 1:1'), R('REV 22:21')
TODAY = "Math.floor((Date.now() - new Date().getTimezoneOffset() * 60000) / 864e5)"
ST = "() => JSON.parse(localStorage.getItem('conexiones-biblia-memorizar') || '[]')"
BAR = "() => ' '.join(x) if False else (document.getElementById('rdRun').hidden ? null : document.getElementById('rdRun').textContent.replace(/\\s+/g, ' ').trim().split(' ←')[0])"
BAR = "() => document.getElementById('rdRun').hidden ? null : document.getElementById('rdRun').textContent.replace(/\\s+/g, ' ').trim().split(' ←')[0]"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    def seed(c, mode=None, items=None):
        js = []
        if mode: js.append("localStorage.setItem('conexiones-biblia-modo', '%s');" % mode)
        if items is not None: js.append("localStorage.setItem('conexiones-biblia-memorizar', %s);" % json.dumps(json.dumps(items)))
        c.add_init_script("try { if (!sessionStorage.getItem('seed')) { sessionStorage.setItem('seed', 1); %s } } catch (e) {}" % ' '.join(js))
    def wait_lv(p):
        p.wait_for_selector('#listBody .lv-head .lv-hr', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(700)

    # ---------- 1. el número de cada versículo ----------
    print('== El número del versículo')
    c = ctx(b, ver='bes', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True); seed(c, mode='estudio')
    p = c.new_page(); watch(p)
    p.goto(base + '#hechos-24'); wait_lv(p)
    hd = p.evaluate("""() => [...document.querySelectorAll('#listBody .ls-grp.lv')].slice(0, 4).map((g) => { const h = g.querySelector('.lv-hr'), sr = h.querySelector('.sr');
      return [+g.dataset.v, h.textContent, h.classList.contains('vn'), sr ? h.textContent.slice(sr.textContent.length) : h.textContent, Math.round(h.getBoundingClientRect().width), h.title]; })""")
    check('el primer versículo del capítulo lleva la cita completa', hd[0][1] == 'Hechos 24:1' and not hd[0][2], hd[0])
    check('los demás, solo su número (la cita completa queda para los lectores de pantalla y en el título)', all(h[2] and h[3] == str(i + 2) and h[1] == 'Hechos 24:%d' % (i + 2) and h[5] == 'Hechos 24:%d' % (i + 2) and h[4] < 40 for i, h in enumerate(hd[1:])), hd[1:])
    p.evaluate("(v) => { const e = document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"]'); scrollTo(0, scrollY + e.getBoundingClientRect().top - 60); }", A25); p.wait_for_timeout(500)
    p.screenshot(path=OUT + 'numeros.png')
    row = p.evaluate("(v) => { const h = document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"] .lv-h1'), q = (s) => { const e = h.querySelector(s); const r = e.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom)]; }; return [q('.lv-hr'), q('.og-btn'), q('.lv-mk'), q('.ls-tog')]; }", A25)
    check('el renglón cabe completo: número, «Griego», + y las conexiones', len(set(r[0] // 6 for r in row)) <= 2 and max(r[1] for r in row) - min(r[0] for r in row) < 40, row)
    tap = p.evaluate("(v) => { const e = document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"] .lv-hr'); const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }", A22)
    p.evaluate("(v) => document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"]').scrollIntoView({ block: 'center' })", A22); p.wait_for_timeout(300)
    p.tap('#listBody .ls-grp[data-v="%d"] .lv-hr' % A22); p.wait_for_timeout(500)
    check('tocar el número abre la hoja del versículo', p.evaluate("() => document.getElementById('rdSheet').open && document.getElementById('rdsTitle').textContent") == 'Hechos 24:22')
    p.click('#rdsClose'); p.wait_for_timeout(300)
    # varios pasajes y cambio de capítulo
    p.goto(base + '#isaias-53:4-6,hechos-5:14,juan-3:35-4:2'); wait_lv(p)
    hd = p.evaluate("() => [...document.querySelectorAll('#listBody .ls-grp.lv')].map((g) => [g.querySelector('.lv-hr').textContent, g.querySelector('.lv-hr').classList.contains('vn')])")
    full = [h[0] for h in hd if not h[1]]
    check('con varios pasajes: la cita completa al empezar cada uno y al cambiar de capítulo', full == ['Isaías 53:4', 'Hechos 5:14', 'Juan 3:35', 'Juan 4:1'] and len(hd) == 3 + 1 + 4, hd)
    c.close()

    # ---------- 2. la barra de arriba cambia en cuanto el texto del versículo queda debajo ----------
    print('== La barra de arriba')
    c = ctx(b, ver='bes', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True); seed(c, mode='estudio')
    p = c.new_page(); watch(p)
    p.goto(base + '#hechos-24'); wait_lv(p)
    p.tap('#lsMenuBtn'); p.wait_for_timeout(250)
    check('menú ⋮: «Ver solo los versículos» y «Ver todas las conexiones» (v71)', p.inner_text('#lsClose') == 'Ver solo los versículos' and p.evaluate("() => document.querySelector('#lsOpen span').textContent") == 'Ver todas las conexiones')
    p.tap('#lsClose'); p.wait_for_timeout(500)
    def put(v, sel, y):        # deja el final de sel (del versículo v) en y (desde arriba de la ventana)
        p.evaluate("([v, sel, y]) => { const e = document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"] ' + sel); scrollTo(0, scrollY + e.getBoundingClientRect().bottom - y); }", [v, sel, y]); p.wait_for_timeout(350)
    put(A24, '.lv-vt', 50 + 14)
    b1 = p.evaluate(BAR)
    put(A24, '.lv-vt', 50 - 2)
    b2 = p.evaluate(BAR); gap = p.evaluate("(v) => Math.round(document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"]').getBoundingClientRect().bottom)", A24)
    p.screenshot(path=OUT + 'barra_cambia.png')
    check('versículos sin conexiones abiertas: mientras se ve el final del texto, la barra dice ese versículo', b1 == 'Hechos 24:24', b1)
    check('…y en cuanto el texto queda debajo de la barra, ya dice el siguiente (aunque falte el margen de abajo)', b2 == 'Hechos 24:25' and gap > 50, [b2, gap])
    p.tap('#rdMenuBtn'); p.wait_for_timeout(250); p.tap('#lsOpen'); p.wait_for_timeout(500)
    put(A23, '.ls-box', 50 + 14)
    b3 = p.evaluate(BAR); st = p.evaluate("(v) => Math.round(document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"] .lv-head').getBoundingClientRect().top)", A23)
    put(A23, '.ls-box', 50 - 2)
    b4 = p.evaluate(BAR)
    check('con sus conexiones abiertas: sigue mientras se ve la última conexión (el versículo queda fijo arriba)', b3 == 'Hechos 24:23' and st <= 52, [b3, st])
    check('…y al pasar la última, el siguiente', b4 == 'Hechos 24:24', b4)
    # la flecha para ir arriba, a media pantalla
    p.evaluate("() => scrollTo(0, document.documentElement.scrollHeight)"); p.wait_for_timeout(400)
    for _ in range(6): p.mouse.wheel(0, -260); p.wait_for_timeout(60)
    p.wait_for_timeout(400)
    tt = p.evaluate("() => { const b = document.getElementById('toTop'), r = b.getBoundingClientRect(); return [b.classList.contains('on'), Math.round(r.top + r.height / 2), innerHeight, Math.round(innerWidth - r.right)]; }")
    check('la flecha para ir arriba aparece a media pantalla, a la derecha', tt[0] and abs(tt[1] - tt[2] / 2) <= 4 and 10 <= tt[3] <= 22, tt)
    p.screenshot(path=OUT + 'flecha.png')
    c.close()

    # ---------- 3. el orden del menú ⋮ ----------
    print('== El menú ⋮')
    for (mode, h, tag) in [('estudio', '#juan-3:16', 'estudio'), ('lectura', '#salmos-23', 'lectura')]:
        c = ctx(b, ver='rv', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True); seed(c, mode=mode)
        p = c.new_page(); watch(p)
        p.goto(base + h); p.wait_for_timeout(2500)
        p.tap('#lsMenuBtn'); p.wait_for_timeout(300)
        mm = p.evaluate("""() => [...document.getElementById('lsMenu').children].filter((e) => !e.hidden && e.offsetParent).map((e) => e.classList.contains('mn-sep') ? '—' : e.classList.contains('mn-lab') ? e.textContent.toUpperCase() : e.classList.contains('mn-sizes') ? 'A A A A' : (e.querySelector('span:last-of-type') || e).textContent.trim())""")
        print('    ', tag, mm)
        sec = [x for x in mm if (x.isupper() and x != 'A A A A') or x == '—']
        if mode == 'estudio':
            check('Estudio: Este pasaje, Vista, la versión y «Reportar un error» (v82: sin «Lo tuyo» ni el tamaño de letra)', sec == ['ESTE PASAJE', 'VISTA', '—', 'VERSIÓN', '—'] and mm[-1] == 'Reportar un error', mm)
        else:
            check('Lectura: Este pasaje, la versión y «Reportar un error» (sin Vista)', sec == ['ESTE PASAJE', '—', 'VERSIÓN', '—'] and 'Memorizar' in mm, mm)
        p.screenshot(path=OUT + f'menu_{tag}.png')
        c.close()

    # ---------- 4. Memorizar: otro versículo (v81: el título de la configuración, en lugar de ‹ y ›) ----------
    print('== Memorizar: otro versículo desde el título')
    c = ctx(b, ver='bes', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True); seed(c, mode='estudio')
    p = c.new_page(); watch(p)
    p.goto(base + '#hechos-24'); wait_lv(p)
    today = p.evaluate(TODAY)
    p.evaluate("(v) => document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"]').scrollIntoView({ block: 'center' })", A26); p.wait_for_timeout(300)
    p.tap('#listBody .ls-grp[data-v="%d"] .lv-vt' % A26); p.wait_for_timeout(500)
    p.tap('#rdsMz'); p.wait_for_timeout(700)
    M = "() => ({ t: document.getElementById('mzTitle').textContent, m: document.getElementById('mzMeta').textContent, step: document.querySelector('#mzSeg [aria-pressed=\"true\"]').dataset.p, nav: !!document.getElementById('mzPrev'),   /* (v82: #mzNext es el renglón de «Siguiente nivel») */ w: [...document.querySelectorAll('#mzTx .mz-w')].map((w) => w.textContent).slice(0, 3).join(' ') })"
    s0 = p.evaluate(M)
    check('Hechos 24:26, sin ‹ ni › (v81)', s0['t'] == 'Hechos 24:26' and not s0['nav'] and s0['m'] == 'Se agregó a «Mis versículos de memoria».', s0)
    hb = p.evaluate("() => { const r = (id) => document.getElementById(id).getBoundingClientRect(); const t = r('mzTitle'), x = r('mzX'); return [Math.round(t.right), Math.round(x.left), Math.round(t.top + t.height / 2), Math.round(x.top + x.height / 2), document.getElementById('mzTitle').tagName]; }")
    check('el título (un botón, con ⌄) y la ×, en el mismo renglón', hb[0] < hb[1] and abs(hb[2] - hb[3]) <= 6 and hb[4] == 'BUTTON', hb)
    p.screenshot(path=OUT + 'mz_nav.png')
    # elegir Hechos 24:25: el de ahora es nuevo (nunca practicado) → cambia ahí mismo
    p.tap('#mzTitle'); p.wait_for_timeout(500)
    p.tap('#pkBody .pk-grid .pk-n.cur'); p.wait_for_timeout(400)
    p.tap('#pkBody .pk-n[data-v="%d"]' % A25); p.wait_for_timeout(900)
    s1 = p.evaluate(M); L = [x['v'] for x in p.evaluate(ST)]
    check('elegir Hechos 24:25: el nuevo cambia ahí mismo (en la lista, 24:25 en lugar de 24:26)', s1['t'] == 'Hechos 24:25' and L == [A25], [s1, L])
    # con avance: «+» abre otro pasaje aparte, que no está en la lista
    st = p.evaluate(ST); st[0]['n'] = 1; st[0]['b'] = 1
    p.evaluate("(o) => localStorage.setItem('conexiones-biblia-memorizar', JSON.stringify(o))", st)
    p.reload(); wait_lv(p)                                  # (la página lee la lista al abrir)
    p.tap('#tabbar .tab[data-tab="mz"]'); p.wait_for_timeout(500)
    p.click('#mzUl .mzl-it:has(.stl-t:text-is("Hechos 24:25"))'); p.wait_for_timeout(800)
    p.tap('#mzMoreV'); p.wait_for_timeout(800)
    s2 = p.evaluate(M)
    check('con avance, + abre Hechos 24:25-26 aparte («No está en tus versículos de memoria»)', s2['t'] == 'Hechos 24:25-26' and s2['m'] == 'BES · No está en tus versículos de memoria. Agregar' and len(p.evaluate(ST)) == 1, s2)
    p.tap('#mzSeg [data-p="memoria"]'); p.wait_for_timeout(250)
    ws = p.evaluate("() => [...document.querySelectorAll('#mzTx .mz-w')].map((w) => w.textContent)")
    p.keyboard.type(''.join(w[0] for w in ws), delay=6); p.wait_for_timeout(300)
    r = p.evaluate("() => [document.getElementById('mzRt').textContent, document.getElementById('mzRn').textContent, !document.getElementById('mzAddR').hidden]")
    check('…al terminar (no está en la lista), lo dice y ofrece agregarlo', r[0] == '¡Perfecto! Lo dijiste completo.' and r[1].startswith('No está en tus versículos de memoria') and r[2] and len(p.evaluate(ST)) == 1, r)
    p.screenshot(path=OUT + 'mz_agregar.png')
    p.tap('#mzAddR'); p.wait_for_timeout(300)
    st = [x for x in p.evaluate(ST) if x['v'] == A25 and x['x'] == 1]
    r = p.evaluate("() => [document.getElementById('mzMeta').textContent, document.getElementById('mzRn').textContent, document.getElementById('mzAddR').hidden]")
    check('«Agregar a mis versículos»: lo agrega y cuenta lo que ya dijo (para mañana)', len(st) == 1 and st[0]['k'] == 'bes' and st[0]['b'] == 1 and st[0]['d'] == today + 1 and r[0] == 'Se agregó a «Mis versículos de memoria».' and r[1] == 'Próximo repaso: mañana.' and r[2], [st, r])
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    # «Agregar» de arriba, sin practicar
    p.click('#mzUl .mzl-it:has(.stl-t:text-is("Hechos 24:25"))'); p.wait_for_timeout(800)
    p.tap('#mzMoreV'); p.wait_for_timeout(600); p.tap('#mzMoreV'); p.wait_for_timeout(600)   # (24:25-26 ya está, con avance: el + siguiente abre 24:25-27 aparte)
    p.tap('#mzMeta .linkbtn'); p.wait_for_timeout(300)
    st = [x for x in p.evaluate(ST) if x['v'] == A25 and x['x'] == 2]
    check('«Agregar» de arriba: lo agrega nuevo', len(st) == 1 and st[0]['b'] == 0 and p.evaluate(M)['m'] == 'Se agregó a «Mis versículos de memoria».', st)
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    c.close()
    # las filas que junta la RV1909: elegir Números 13:33 desde el título da Números 13:32-33
    c = ctx(b, ver='rv', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    seed(c, mode='estudio', items=[{'v': N141, 'x': 0, 'k': 'rv', 't': 3, 'b': 0, 'd': 0, 'r': -1, 'f': -1, 'n': 0}])
    p = c.new_page(); watch(p)
    p.goto(base); p.wait_for_selector('#listBody .rd-v', timeout=60000); p.wait_for_timeout(400)
    p.tap('#tabbar .tab[data-tab="mz"]'); p.wait_for_timeout(500)
    p.click('#mzUl .mzl-it:has(.stl-t:text-is("Números 14:1"))'); p.wait_for_timeout(700)
    p.tap('#mzTitle'); p.wait_for_timeout(500)
    p.tap('#pkBody .pk-grid .pk-n[aria-label="Números 13"]'); p.wait_for_timeout(400)
    p.tap('#pkBody .pk-n[data-v="%d"]' % (N1332 + 1)); p.wait_for_timeout(900)
    s = p.evaluate(M); L = [[x['v'], x['x']] for x in p.evaluate(ST)]
    check('el título: Números 13:33 da Números 13:32-33 (la RV1909 los junta); el nuevo cambia ahí mismo', s['t'] == 'Números 13:32-33' and L == [[N1332, 1]], [s, L])
    c.close()

    check('sin errores en la consola', not errs, errs[:5])
    b.close()
print('FALLAS:', len(fails)); [print('  -', f) for f in fails]
