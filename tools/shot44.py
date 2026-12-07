"""v44: la barra de arriba en los dos modos (el versículo donde vas, su bocina desde ahí, su ⋮ con tamaño de letra y
versión), la voz deja arriba lo que lee, el espacio del final y los botones de capítulo en un renglón."""
import sys, re, json
sys.path.insert(0, '.')
from fontpeek import ctx
from fontpeek import cfg_open, cfg_close, set_ver, set_size, set_wj, cur_ver, cur_size   # v84: la configuración (el engrane de abajo)
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots44/'
import os; os.makedirs(OUT, exist_ok=True)
W = '..'
RV = open(f'{W}/build/data/rv1909.txt', encoding='utf-8').read().split('\n')
kjv = json.load(open(f'{W}/kjv/en_kjv.json', encoding='utf-8-sig'))
IDX, i = {}, 0
for b_, bk in enumerate(kjv):
    for ci, ch in enumerate(bk['chapters']):
        for vi in range(len(ch)): IDX[(b_, ci + 1, vi + 1)] = i; i += 1
MOCK = re.search(r"MOCK = r'''(.*?)'''", open(f'{W}/scripts/shot41.py', encoding='utf-8').read(), re.S).group(1)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:400] if info else ''))
    if not cond: fails.append(name)
log = lambda p: [e['text'] for e in p.evaluate('window.__tts.log')]
TOP = "(s => { const r = document.querySelector(s).getClientRects()[0]; return Math.round(r.top); })"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def newpage(mode='lectura', w=412, h=915, tam=None):
        c = ctx(b, viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=w < 700, has_touch=w < 700)
        c.add_init_script(MOCK)
        js = "try { localStorage.setItem('conexiones-biblia-modo', '%s');" % mode + (" localStorage.setItem('conexiones-biblia-tamano', '%s');" % tam if tam else '')
        c.add_init_script(js + " } catch (e) {}")
        p = c.new_page(); p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        return p
    def ready(p, sel='#listBody .rd-v', title=None):
        if title: p.wait_for_function('t => document.getElementById("lsTitle").textContent === t', arg=title, timeout=60000)
        p.wait_for_selector(sel, timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(600)
    def to_top(p, v):                                    # deja ese versículo arriba, debajo de la barra
        p.evaluate("v => { const s = document.querySelector('.rd-v[data-v=\"' + v + '\"]'); window.scrollTo(0, s.getClientRects()[0].top + scrollY - 56); }", v)
        p.wait_for_timeout(400)

    print('1) la barra de Lectura dice el versículo de arriba')
    p = newpage(); p.goto(base + '#ester-9'); ready(p, title='Ester 9')
    check('arriba, con el título a la vista, no hay barra', p.is_hidden('#rdRun'))
    to_top(p, IDX[(16, 9, 2)])
    check('al bajar: «Ester 9:2»', p.evaluate("[document.getElementById('rdRun').hidden, document.getElementById('rdRunT').textContent]") == [False, 'Ester 9:2'], p.inner_text('#rdRunT'))
    to_top(p, IDX[(16, 9, 12)])
    check('y cambia al seguir bajando: «Ester 9:12»', p.inner_text('#rdRunT') == 'Ester 9:12', p.inner_text('#rdRunT'))
    p.goto(base + '#juan-3'); ready(p, title='Juan 3')
    v13 = IDX[(42, 3, 13)]
    p.evaluate("v => { const s = document.querySelector('.rd-v[data-v=\"' + v + '\"]'), rs = s.getClientRects(); window.scrollTo(0, rs[0].top + scrollY - 52); }", v13); p.wait_for_timeout(400)
    check('si del versículo anterior solo queda el final del renglón, dice el que sigue (Juan 3:13)', p.inner_text('#rdRunT') == 'Juan 3:13', p.inner_text('#rdRunT'))
    pn = newpage(w=360); pn.goto(base + '#1-tesalonicenses-2'); ready(pn, title='1 Tesalonicenses 2')
    to_top(pn, IDX[(51, 2, 13)])
    t = pn.evaluate("[document.getElementById('rdRunT').textContent, document.getElementById('rdRunT').title, document.getElementById('rdRunT').scrollWidth <= document.getElementById('rdRunT').clientWidth]")
    check('360 px: si no cabe, el libro abreviado («1 Tes 2:13»), y completo al tocarlo', t == ['1 Tes 2:13', '1 Tesalonicenses 2:13', True], t)
    pn.screenshot(path=OUT + '1_barra_360.png'); pn.context.close()

    print('2) la bocina de la barra')
    p.evaluate('window.__tts.log.length = 0; window.__tts.hold = true')
    v16 = IDX[(42, 3, 16)]
    to_top(p, v16)
    check('la barra dice «Juan 3:16»', p.inner_text('#rdRunT') == 'Juan 3:16')
    p.click('#rdListen'); p.wait_for_timeout(500)
    check('su bocina empieza ahí, con la cita: «Juan 3, versículo 16.»', log(p)[:1] == ['Juan 3, versículo 16.'] and p.evaluate("document.querySelector('.rd-v.tts-cur').dataset.v") == str(v16), log(p)[:2])
    check('…y lo marca arriba, debajo de la barra', 49 <= p.evaluate(TOP, '.rd-v.tts-cur') <= 58, p.evaluate(TOP, '.rd-v.tts-cur'))
    check('mientras lee, la bocina de la barra está oprimida', p.get_attribute('#rdListen', 'aria-pressed') == 'true')
    p.click('#rdListen'); p.wait_for_timeout(300)
    check('otra vez, con lo que lee a la vista: se detiene', p.is_hidden('#tts'))
    p.screenshot(path=OUT + '2_bocina.png')

    print('3) la voz deja arriba lo que lee')
    p.goto(base + '#juan-3'); ready(p, title='Juan 3')
    p.evaluate('window.__tts.log.length = 0; window.__tts.hold = true'); p.click('#lsListen'); p.wait_for_timeout(800)
    check('el primer versículo, arriba (sin el título)', 49 <= p.evaluate(TOP, '.rd-v.tts-cur') <= 62 and not p.is_hidden('#rdRun'), p.evaluate(TOP, '.rd-v.tts-cur'))
    for k in range(11): p.click('#ttsNext'); p.wait_for_timeout(60)
    p.wait_for_timeout(1200)
    st = p.evaluate("(() => { const s = document.querySelector('.rd-v.tts-cur'), r = s.getClientRects()[0]; return [s.dataset.v, Math.round(r.top), document.getElementById('rdRunT').textContent]; })()")
    check('Juan 3:12: aunque estaba a la vista, sube hasta arriba', st[0] == str(IDX[(42, 3, 12)]) and 49 <= st[1] <= 58 and st[2] == 'Juan 3:12', st)
    p.click('#ttsStop')
    p.goto(base + '#genesis-50:20,salmos-30:5,salmos-126:5-6,salmos-27:13-14,isaias-54:13'); ready(p)
    p.evaluate('window.__tts.log.length = 0; window.__tts.hold = true'); p.click('#lsListen'); p.wait_for_timeout(600)
    for k in range(3): p.click('#ttsNext'); p.wait_for_timeout(900)
    st = p.evaluate("(() => { const s = document.querySelector('.rd-v.tts-cur'), c = s.closest('.rd-col').getBoundingClientRect(), h = s.closest('.rd-blk').querySelector('.rd-h').getBoundingClientRect(); return [document.getElementById('ttsRef').textContent, Math.round(c.top), Math.round(h.bottom), Math.round(s.getClientRects()[0].top)]; })()")
    check('Salmos 126:6 (cabe el pasaje): el principio del pasaje arriba, su título bajo la barra y el 6 marcado', st[0] == 'Sal 126:6' and 46 <= st[1] <= 56 and st[2] <= 50 and st[3] > st[1] + 20, st)
    p.screenshot(path=OUT + '3_salmo126.png')
    for k in range(3): p.click('#ttsNext'); p.wait_for_timeout(900)
    st = p.evaluate("(() => { const s = document.querySelector('.rd-v.tts-cur'); return [document.getElementById('ttsRef').textContent, Math.round(s.getClientRects()[0].top), document.getElementById('rdRunT').textContent]; })()")
    check('el último (Isaías 54:13) también sube hasta arriba', st[0] == 'Is 54:13' and 49 <= st[1] <= 58 and st[2] == 'Isaías 54:13', st)
    p.click('#ttsStop')

    print('4) el espacio del final')
    for h, ttl in (('#isaias-54:13', 'Isaías 54:13'), ('#proverbios-1', 'Proverbios 1'), ('#juan-3:16,romanos-8:28', 'Juan 3:16 · Romanos 8:28')):
        p.goto(base + h); ready(p, title=ttl)
        p.evaluate('window.scrollTo(0, document.documentElement.scrollHeight)'); p.wait_for_timeout(500)
        top = p.evaluate("(() => { const s = [...document.querySelectorAll('#listBody .rd-v')].pop(); return Math.round(s.getClientRects()[0].top); })()")
        check(f'{ttl}: hasta abajo, el último versículo queda arriba', 48 <= top <= 58, top)
    p.screenshot(path=OUT + '4_final.png')

    print('5) el menú ⋮ desde la barra: tamaño de letra y versión')
    p.goto(base + '#juan-3'); ready(p, title='Juan 3'); to_top(p, v16)
    p.click('#rdMenuBtn'); p.wait_for_timeout(200)
    mm = p.evaluate("""[document.getElementById('lsMenu').parentElement.id, document.getElementById('rdMenuBtn').getAttribute('aria-expanded'),
        document.querySelectorAll('#lsMenu [data-tam]').length, [...document.querySelectorAll('#lsMenu [data-ver]')].map(b => b.textContent),
        Math.round(document.getElementById('lsMenu').getBoundingClientRect().top)]""")
    check('se abre debajo de la barra, con las 3 versiones (v82: el tamaño de letra, solo en «Aa»)', mm[:4] == ['rdMenuBox', 'true', 0, ['✓Reina-Valera 1909', '✓Español Sencillo', '✓Las dos']] and 40 < mm[4] < 70, mm)
    p.screenshot(path=OUT + '5_menu.png')
    p.keyboard.press('Escape'); p.wait_for_timeout(150)
    check('Esc lo cierra', p.is_hidden('#lsMenu'))
    p.click('#rdMenuBtn'); p.click('#lsMenu [data-ver="bes"]'); p.wait_for_timeout(900)
    check('«Español Sencillo»: cambia la versión (v84: también en la configuración)', cur_ver(p) == 'bes' and p.evaluate("document.querySelector('#lsMenu [data-ver=bes]').getAttribute('aria-checked')") == 'true' and p.evaluate("localStorage.getItem('conexiones-biblia-traduccion')") == 'bes', cur_ver(p))   # (v81: Lectura ya no lo dice debajo del título)
    p.evaluate('window.scrollTo(0, 0)'); p.wait_for_timeout(300)
    p.click('#lsMenuBtn'); p.wait_for_timeout(200)
    check('desde el título, el mismo menú bajo su ⋮', p.evaluate("document.getElementById('lsMenu').parentElement.contains(document.getElementById('lsMenuBtn'))") and p.get_attribute('#lsMenuBtn', 'aria-expanded') == 'true' and p.get_attribute('#rdMenuBtn', 'aria-expanded') == 'false')
    p.keyboard.press('Escape')
    p.click('#lsMenuBtn'); p.click('#lsMenu [data-ver="rv"]'); p.wait_for_timeout(500)

    print('6) Estudio: la barra, el encabezado del versículo debajo, la voz arriba')
    ps = newpage('estudio'); ps.goto(base + '#juan-3'); ready(ps, '#listBody .ls-grp', 'Juan 3')
    ps.evaluate("window.scrollTo(0, document.querySelectorAll('.ls-grp')[2].getBoundingClientRect().top + scrollY + 300)"); ps.wait_for_timeout(500)
    st = ps.evaluate("""(() => { const g = document.querySelectorAll('.ls-grp')[2], h = g.querySelector('.lv-head').getBoundingClientRect();
        return [document.getElementById('rdRun').hidden, document.getElementById('rdRunT').textContent, Math.round(h.top), g.querySelector('.lv-hr').textContent]; })()""")
    check('al bajar, la barra con el versículo que se estudia, y su encabezado justo debajo', st[0] is False and st[1] == st[3] == 'Juan 3:3' and st[2] == 50, st)
    ps.screenshot(path=OUT + '6_estudio.png')
    ps.evaluate('window.__tts.log.length = 0; window.__tts.hold = true'); ps.click('#rdListen'); ps.wait_for_timeout(700)
    check('su bocina lee desde ese versículo', log(ps)[:1] and log(ps)[0].startswith('Juan 3, versículo 3.') and ps.evaluate("!!document.querySelector('.lv-head.tts-cur')"), log(ps)[:1])
    gt = ps.evaluate("(() => { const g = document.querySelectorAll('.ls-grp')[2]; return Math.round(g.getBoundingClientRect().top + parseFloat(getComputedStyle(g).paddingTop)); })()")
    check('…con su encabezado arriba, debajo de la barra', 48 <= gt <= 52, gt)
    seen = []
    for k in range(14):                                   # mientras quepa desde el versículo, el versículo arriba; después, la conexión arriba
        ps.click('#ttsNext'); ps.wait_for_timeout(700)
        st = ps.evaluate("""(() => { const a = document.querySelector('a.lv-go.tts-cur'); if (!a) return null; const g = a.closest('.ls-grp'), h = g.querySelector('.lv-head').getBoundingClientRect(), r = a.getBoundingClientRect();
            return [Math.round(r.top), Math.round(h.bottom), Math.round(g.getBoundingClientRect().top + parseFloat(getComputedStyle(g).paddingTop)), Math.round(r.bottom), innerHeight - document.getElementById('tts').offsetHeight]; })()""")
        if not st: break
        seen.append(st)
        if st[2] < 40: break                              # el versículo ya subió: la conexión quedó arriba
    ok1 = all(48 <= x[2] <= 52 and x[3] <= x[4] for x in seen[:-1])
    check('mientras la conexión cabe con su versículo, el versículo se queda arriba', ok1 and len(seen) > 1, seen[:3])
    check('la que ya no cabe sube hasta arriba, debajo del encabezado', seen and seen[-1][1] - 2 <= seen[-1][0] <= seen[-1][1] + 10, seen[-1:])
    ps.click('#ttsStop'); ps.wait_for_timeout(400)
    ps.evaluate('window.scrollTo(0, document.documentElement.scrollHeight)'); ps.wait_for_timeout(500)
    st = ps.evaluate("""(() => { const a = [...document.querySelectorAll('#listBody a.lv-go')].pop(), g = a.closest('.ls-grp'), h = g.querySelector('.lv-head').getBoundingClientRect();
        return [Math.round(a.getBoundingClientRect().top), Math.round(h.bottom)]; })()""")
    check('hasta abajo: la última conexión sube hasta debajo del encabezado', st[1] - 2 <= st[0] <= st[1] + 10, st)
    ps.evaluate("window.scrollTo(0, document.querySelectorAll('.ls-grp')[4].getBoundingClientRect().top + scrollY + 200)"); ps.wait_for_timeout(400)
    ps.evaluate("document.querySelectorAll('.ls-grp')[4].querySelector('.ls-tog').click()"); ps.wait_for_timeout(400)
    top = ps.evaluate("Math.round(document.querySelectorAll('.ls-grp')[4].getBoundingClientRect().top)")
    check('al contraer un versículo que quedó arriba, no se esconde bajo la barra', 46 <= top <= 54, top)
    ps.context.close()

    print('7) botones de capítulo: un renglón, el nombre más largo que quepa')
    bad = []
    for w in (320, 360, 412):
        for tam in ('s', 'm', 'l', 'xl'):
            pc = newpage(w=w, tam=tam)
            for h in ('#eclesiastes-12', '#1-tesalonicenses-2', '#colosenses-4', '#josue-1', '#proverbios-1', '#genesis-1', '#apocalipsis-22', '#abdias', '#2-tesalonicenses-3', '#1-tesalonicenses-2:1'):
                pc.goto(base + h); pc.wait_for_selector('#listBody .rd-nav .btn', timeout=60000); pc.wait_for_timeout(150)
                g = pc.evaluate("""[...document.querySelectorAll('.rd-nav .btn')].map(b => { const sp = b.querySelector('.rd-nl'), cur = sp ? sp.textContent : b.textContent, vs = b._v || [cur];
                    const k = vs.indexOf(cur); let longerFits = false;
                    if (sp && k > 0) { sp.textContent = vs[k - 1]; longerFits = b.scrollWidth <= b.clientWidth + 0.5; sp.textContent = cur; }
                    return { t: b.textContent, top: Math.round(b.getBoundingClientRect().top), fit: b.scrollWidth <= b.clientWidth + 0.5, k, longerFits }; })""")
                if len({x['top'] for x in g}) > 1 or not all(x['fit'] and x['k'] >= 0 and not x['longerFits'] for x in g): bad.append((w, tam, h, g))
            pc.context.close()
    check('320, 360 y 412 px con los 4 tamaños: un renglón, completos y con el nombre más largo que cabe', not bad, bad[:2])

    check('sin errores en la consola', not errs, errs[:4])
    b.close()
print('FALLAS:', len(fails), fails)
