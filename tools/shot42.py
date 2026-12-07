"""v42: modo Lectura. Pasajes de corrido (prosa en párrafos, poesía en renglones, título de los salmos aparte), búsquedas y
números Strong en el orden de la Biblia, la barra de arriba, la hoja de un versículo, la voz de corrido y copiar el texto."""
import sys, re, json
sys.path.insert(0, '.')
from fontpeek import ctx
from fontpeek import cfg_open, cfg_close, set_ver, set_size, set_wj, cur_ver, cur_size   # v84: la configuración (el engrane de abajo)
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots42/'
import os; os.makedirs(OUT, exist_ok=True)
W = '..'
RV = open(f'{W}/build/data/rv1909.txt', encoding='utf-8').read().split('\n')
BE = open(f'{W}/build/data/bes.txt', encoding='utf-8').read().split('\n')
kjv = json.load(open(f'{W}/kjv/en_kjv.json', encoding='utf-8-sig'))
IDX, REV, i = {}, [], 0
for b_, bk in enumerate(kjv):
    for ci, ch in enumerate(bk['chapters']):
        for vi in range(len(ch)): IDX[(b_, ci + 1, vi + 1)] = i; REV.append((b_, ci + 1, vi + 1)); i += 1
SRC = open(f'{W}/build/index.html', encoding='utf-8').read()
BOOKS = re.findall(r"\['([^']+)','([^']+)','[^']+',\d,(\d+)\]", SRC)
MOCK = re.search(r"MOCK = r'''(.*?)'''", open(f'{W}/scripts/shot41.py', encoding='utf-8').read(), re.S).group(1)
LECT = "try { localStorage.setItem('conexiones-biblia-modo', 'lectura'); } catch (e) {}"
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:400] if info else ''))
    if not cond: fails.append(name)
def chapter(b, c):                                       # índices KJV de un capítulo
    n = len(kjv[b]['chapters'][c - 1]); return [IDX[(b, c, v)] for v in range(1, n + 1)]
def rows(ix, T=RV):                                      # filas con texto (la RV1909 junta algunos versículos)
    return [k for k in ix if T[k]]
SPANS = "[...document.querySelectorAll('#listBody .rd-v')].map(s => [+s.dataset.v, +s.dataset.e, s.dataset.ver, (s.querySelector('.rd-n, .rd-cn') || {}).textContent, [...s.childNodes].filter(x => !(x.matches && x.matches('.rd-n, .rd-cn'))).map(x => x.textContent).join('')])"
log = lambda p: p.evaluate('window.__tts.log')
def rwait(p, title=None):
    if title: p.wait_for_function('t => document.getElementById("lsTitle").textContent === t', arg=title, timeout=60000)
    p.wait_for_selector('#listBody .rd-v', timeout=60000)
    p.evaluate('document.fonts.ready'); p.wait_for_timeout(500)
def until_end(p, timeout=60000): p.wait_for_function("document.getElementById('tts').hidden && window.__tts.log.length > 0", timeout=timeout)

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    allerrs = []
    def newpage(w=412, h=915, lect=True, ver=None, **kw):
        c = ctx(b, viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=w < 700, has_touch=w < 700, **kw)
        c.add_init_script(MOCK)
        if lect: c.add_init_script(LECT)
        if ver: c.add_init_script("try { localStorage.setItem('conexiones-biblia-traduccion', '%s'); } catch (e) {}" % ver)
        p = c.new_page()
        p.on('pageerror', lambda e: allerrs.append(str(e)))
        p.on('console', lambda m: allerrs.append(m.text) if m.type == 'error' else None)
        return p

    # --- 1) cambiar de modo, y que se recuerde ---
    print('1) Estudio y Lectura')
    p = newpage(lect=False)
    p.goto(base + '#juan-3:16'); p.wait_for_selector('#listBody .ls-grp', timeout=60000); p.wait_for_timeout(600)
    st = p.evaluate("[document.querySelector('#modeSeg [data-mode=estudio]').getAttribute('aria-pressed'), document.getElementById('jumpLab').textContent, getComputedStyle(document.querySelector('.ord-row')).display]")
    check('por omisión, Estudio (como siempre)', st == ['true', 'Pasajes a estudiar', 'flex'], st)
    nstudy = int(re.match(r'(\d+) referencias?', p.inner_text('#lsSub')).group(1))
    p.click('#modeSeg [data-mode=lectura]'); rwait(p)
    st = p.evaluate("[document.querySelector('#modeSeg [data-mode=lectura]').getAttribute('aria-pressed'), document.getElementById('jumpLab').textContent, getComputedStyle(document.querySelector('.ord-row')).display, document.querySelectorAll('#listBody .ls-grp').length, localStorage.getItem('conexiones-biblia-modo'), document.getElementById('lsTitle').textContent]")
    check('Lectura: el mismo pasaje de corrido, sin «Ordenar por» ni «Filtros», y se guarda', st == ['true', 'Pasajes a leer', 'none', 0, 'lectura', 'Juan 3:16'], st)
    p.screenshot(path=OUT + '1_lectura.png')
    p.reload(); rwait(p)
    check('al volver a abrir, sigue en Lectura', p.evaluate("document.querySelector('#modeSeg [data-mode=lectura]').getAttribute('aria-pressed')") == 'true')
    p.click('#modeSeg [data-mode=estudio]'); p.wait_for_selector('#listBody .ls-grp', timeout=30000)
    check('Estudio otra vez: las conexiones de siempre', p.evaluate("localStorage.getItem('conexiones-biblia-modo')") == 'estudio' and p.inner_text('#lsSub').startswith(str(nstudy)))
    p.click('#modeSeg [data-mode=lectura]'); rwait(p)

    # --- 2) un capítulo de corrido ---
    print('2) pasajes')
    p.goto(base + '#juan-3'); rwait(p, 'Juan 3')
    sp = p.evaluate(SPANS); ix = rows(chapter(42, 3))
    check(f'Juan 3: los {len(ix)} versículos, en orden y con el texto de la RV1909', [s[0] for s in sp] == ix and [s[4] for s in sp] == [RV[k] for k in ix], [(s[0], s[4][:30]) for s in sp[:2]])
    check('el capítulo empieza con su número grande; los demás versículos, con el suyo pequeño', sp[0][3] == '3' and p.evaluate("document.querySelectorAll('#listBody .rd-cn').length") == 1 and [s[3] for s in sp[1:3]] == ['2', '3'], [s[3] for s in sp[:3]])
    check('en párrafos, sin una cita en cada versículo', p.evaluate("document.querySelectorAll('#listBody .rd-p').length") == 1 and p.evaluate("document.querySelectorAll('#listBody .rd-h, #listBody .lv-ref').length") == 0)
    check('debajo: «Fin de Juan 3» y los capítulos de al lado', p.evaluate("[...document.querySelectorAll('.rd-nav .btn')].map(b => b.textContent)") == ['←\u00a0Juan 2', 'Juan 4\u00a0→'] and 'Fin de Juan 3' in p.inner_text('.rd-nav'))
    # el número no queda solo al final de un renglón
    lone = p.evaluate("""[...document.querySelectorAll('#listBody .rd-n')].filter(n => { const t = n.nextSibling; if (!t) return false;
        const r = document.createRange(); r.setStart(t, 0); r.setEnd(t, 1); const a = n.getBoundingClientRect(), c = r.getBoundingClientRect(); return c.top > a.bottom; }).length""")
    check('ningún número queda separado de su versículo', lone == 0, lone)
    p.click('.rd-nav .rd-next'); rwait(p, 'Juan 4')
    check('«Juan 4 →» lleva al capítulo siguiente, desde su principio', abs(p.evaluate("document.getElementById('resCard').getBoundingClientRect().top")) < 20, p.evaluate("document.getElementById('resCard').getBoundingClientRect().top"))

    p.goto(base + '#salmos-23'); rwait(p, 'Salmos 23')
    ps = p.evaluate("[[...document.querySelectorAll('#listBody .rd-q')].length, [...document.querySelectorAll('#listBody .rd-tit')].map(t => t.textContent), document.querySelectorAll('#listBody .rd-cn').length, document.querySelector('#listBody .rd-q').textContent]")
    check('Salmo 23: en renglones, con el título aparte', ps[0] == 6 and ps[1] == ['Salmo de David.'] and ps[2] == 0 and ps[3].startswith('1Jehová es mi pastor'), ps)
    p.screenshot(path=OUT + '2_salmo23.png')

    # la RV1909 junta algunos versículos: el número dice «4-5»
    k0 = next(k for k in range(1, len(RV)) if not RV[k] and RV[k - 1])
    bj, cj, vj = REV[k0]
    p.fill('#jump', f'{BOOKS[bj][0]} {cj}'); p.click('#jumpGo'); rwait(p, f'{BOOKS[bj][0]} {cj}')
    sp = p.evaluate(SPANS)
    jo = [s for s in sp if s[1] > s[0]]
    check(f'versículos que la RV1909 junta ({BOOKS[bj][0]} {cj}:{vj - 1}-{vj}): un solo número «{vj - 1}-{vj}»', any(s[3] == f'{vj - 1}-{vj}' for s in jo), [s[:4] for s in jo][:3])

    p.goto(base + '#salmos-3:8-4:2'); rwait(p, 'Salmos 3:8-4:2')
    sub = p.evaluate("[...document.querySelectorAll('#listBody .rd-ch')].map(h => h.textContent)")
    check('poesía que pasa a otro salmo: «Salmo 4» como subtítulo', sub == ['Salmo 3', 'Salmo 4'] or sub == ['Salmo 4'], sub)
    p.goto(base + '#juan-3:35-4:2'); rwait(p, 'Juan 3:35-4:2')
    cn = p.evaluate("[...document.querySelectorAll('#listBody .rd-cn')].map(c => c.textContent)")
    check('prosa que pasa a otro capítulo: su número grande', cn == ['4'], cn)

    p.goto(base + '#juan-3:16,romanos-8:28-39,salmos-1'); rwait(p, 'Juan 3:16 · Romanos 8:28-39 · Salmos 1')
    hs = p.evaluate("[...document.querySelectorAll('#listBody .rd-h')].map(h => h.textContent)")
    check('varios pasajes: cada uno con su título', hs == ['Juan 3:16', 'Romanos 8:28-39', 'Salmos 1'], hs)
    # la barra de arriba dice qué pasaje se está leyendo
    p.evaluate("window.scrollTo(0, document.querySelectorAll('.rd-blk')[1].getBoundingClientRect().top + scrollY + 200)"); p.wait_for_timeout(400)
    run = p.evaluate("[document.getElementById('rdRun').hidden, document.getElementById('rdRunT').textContent]")
    check('al bajar aparece la barra de arriba con el versículo que se lee', run[0] is False and re.match(r'^Romanos 8:(2[89]|3\d)$', run[1]), run)
    p.evaluate('window.scrollTo(0, 0)'); p.wait_for_timeout(400)
    check('arriba, con el título a la vista, la barra no está', p.evaluate("document.getElementById('rdRun').hidden"))

    p.goto(base + '#juan-3:16'); rwait(p, 'Juan 3:16')
    check('un versículo: «Leer todo el capítulo»', p.evaluate("[...document.querySelectorAll('.rd-nav .btn')].map(b => b.textContent)") == ['Leer todo el capítulo'])
    p.click('#next'); rwait(p, 'Juan 3:17')
    check('→ con un versículo: el siguiente', p.inner_text('#lsTitle') == 'Juan 3:17')
    p.click('.rd-nav .btn'); rwait(p, 'Juan 3'); p.wait_for_timeout(300)
    y = p.evaluate("document.querySelector('.rd-v[data-v=\"%d\"]').getBoundingClientRect().top" % IDX[(42, 3, 17)])
    check('«Leer todo el capítulo» se queda en el versículo de donde se vino, marcado', 0 < y < 300 and p.evaluate("document.querySelector('.rd-v[data-v=\"%d\"]').classList.contains('flash')" % IDX[(42, 3, 17)]), y)
    p.evaluate('window.scrollTo(0, 1500)'); p.wait_for_timeout(400)
    rr = p.evaluate("[document.getElementById('rdRun').hidden, document.getElementById('rdRunT').textContent, document.getElementById('rdNext').hidden]")
    check('barra de arriba en un capítulo: «Juan 3:…» y sus flechas', rr[0] is False and re.match(r'^Juan 3:\d+$', rr[1]) and rr[2] is False, rr)
    p.screenshot(path=OUT + '2_barra.png')
    p.click('#rdNext'); rwait(p, 'Juan 4')
    check('su → lleva a Juan 4, desde arriba', abs(p.evaluate("document.getElementById('resCard').getBoundingClientRect().top")) < 20)

    # --- 3) la hoja de un versículo ---
    print('3) hoja de un versículo')
    p.goto(base + '#juan-3'); rwait(p, 'Juan 3')
    v16 = IDX[(42, 3, 16)]
    p.click(f'.rd-v[data-v="{v16}"] .rd-n'); p.wait_for_selector('.rds-w', timeout=30000); p.wait_for_timeout(400)
    sh = p.evaluate("""[document.getElementById('rdSheet').open, document.getElementById('rdsTitle').textContent,
        [...document.querySelectorAll('#rdsRefs .rds-rh span')].map(s => parseInt(s.textContent)), document.getElementById('rdsAll').textContent,
        document.getElementById('rdsWordsH').textContent, document.querySelectorAll('.rds-w').length, document.getElementById('rdsWordsAll').textContent,
        [...document.querySelectorAll('#rdsRefs .rds-rt')].every(t => t.textContent.length > 10)]""")
    check('tocar el 16 abre su hoja: las 3 conexiones más votadas, de mayor a menor', sh[0] and sh[1] == 'Juan 3:16' and len(sh[2]) == 3 and sh[2] == sorted(sh[2], reverse=True) and sh[7], sh)
    check(f'«Ver las {nstudy}», como en Estudio', sh[3] == f'Ver las {nstudy}', sh[3])
    check('palabras en griego (hasta 8) y «Las 26 palabras»', sh[4] == 'Griego' and 0 < sh[5] <= 8 and sh[6] == 'Las 26 palabras', sh[4:7])
    p.screenshot(path=OUT + '3_hoja.png')
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    check('Esc la cierra', not p.evaluate("document.getElementById('rdSheet').open"))
    p.click(f'.rd-v[data-v="{v16}"] .rd-n'); p.wait_for_selector('.rds-w', timeout=30000)
    p.mouse.click(200, 60); p.wait_for_timeout(200)
    check('tocar afuera la cierra', not p.evaluate("document.getElementById('rdSheet').open"))
    p.click(f'.rd-v[data-v="{v16}"] .rd-n'); p.wait_for_selector('.rds-w', timeout=30000)
    w0 = p.evaluate("document.querySelector('.rds-w .rds-wo').textContent")
    p.click('.rds-w >> nth=0'); p.wait_for_timeout(400)
    check('una palabra abre su ficha (la de Estudio)', p.evaluate("document.getElementById('wd').open && !document.getElementById('rdSheet').open") and p.inner_text('#wdWord').startswith(w0), (w0, p.inner_text('#wdWord')))
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    p.click(f'.rd-v[data-v="{v16}"] .rd-n'); p.wait_for_selector('#rdsRefs a', timeout=30000)
    r0 = p.evaluate("document.querySelector('#rdsRefs b').textContent")
    p.click('#rdsRefs a >> nth=0'); p.wait_for_timeout(400)   # v56: se abre en la misma hoja, con su texto
    check(f'v56: una conexión se abre en la misma hoja, con su texto y «‹» ({r0})', p.inner_text('#rdsTitle') == r0 and p.evaluate("document.getElementById('rdSheet').open") and p.is_visible('#rdsTxt') and p.is_visible('#rdsBack'))
    p.click('#rdsChap'); rwait(p, r0.split(':')[0])
    check(f'«Leer capítulo»: su capítulo en Lectura ({r0.split(":")[0]})', p.inner_text('#lsTitle') == r0.split(':')[0] and not p.evaluate("document.getElementById('rdSheet').open"))
    p.goto(base + '#juan-3'); rwait(p, 'Juan 3')
    p.click(f'.rd-v[data-v="{v16}"] .rd-n'); p.wait_for_selector('.rds-w', timeout=30000)
    p.click('#rdsWordsAll'); p.wait_for_selector('#listBody .ls-grp', timeout=30000); p.wait_for_timeout(800)
    check('«Las 26 palabras»: Estudio de Juan 3:16 con las palabras abiertas', p.inner_text('#lsTitle') == 'Juan 3:16' and p.evaluate("!!document.querySelector('#listBody .og')") and p.evaluate("localStorage.getItem('conexiones-biblia-modo')") == 'estudio')
    p.click('#modeSeg [data-mode=lectura]'); rwait(p)
    p.goto(base + '#genesis-1'); rwait(p, 'Génesis 1')
    p.click('.rd-cn'); p.wait_for_selector('.rds-w', timeout=30000); p.wait_for_timeout(500)
    hb = p.evaluate("[document.getElementById('rdsTitle').textContent, document.getElementById('rdsWordsH').textContent, document.querySelector('.rds-wo').lang, document.getElementById('rdsWords').dir, getComputedStyle(document.querySelector('.rds-wo')).fontFamily]")
    check('Génesis 1:1 (el número grande también abre la hoja): hebreo, de derecha a izquierda', hb[0] == 'Génesis 1:1' and hb[1] == 'Hebreo' and hb[2] == 'he' and hb[3] == 'rtl' and 'Hebrew' in hb[4], hb)
    p.screenshot(path=OUT + '3_hebreo.png')
    p.click('#rdsStudy'); p.wait_for_selector('#listBody .ls-grp', timeout=30000)
    check('«Ver en Estudio»: el versículo en Estudio', p.inner_text('#lsTitle') == 'Génesis 1:1' and p.evaluate("document.querySelector('#modeSeg [data-mode=estudio]').getAttribute('aria-pressed')") == 'true')
    p.click('#modeSeg [data-mode=lectura]'); rwait(p)

    # --- 4) búsquedas y números Strong ---
    print('4) búsquedas y Strong')
    p2 = newpage(lect=False); p2.goto(base + '#buscar=amor%20de%20Dios'); p2.wait_for_selector('#listBody .sr-row', timeout=60000); p2.wait_for_timeout(500)
    sub_e = p2.inner_text('#lsSub'); refs_e = p2.evaluate("[...document.querySelectorAll('#listBody .sr-row a.lv-go')].map(a => +a.dataset.v)")
    p2.context.close()
    p.goto(base + '#buscar=amor%20de%20Dios'); p.wait_for_function("document.getElementById('lsSub').textContent.includes('versículo')", timeout=60000); p.wait_for_timeout(500)
    vs = p.evaluate("[...document.querySelectorAll('#listBody .rd-v')].map(s => +s.dataset.v)")
    check('búsqueda: los mismos versículos que en Estudio, en el orden de la Biblia', sorted(set(vs)) == sorted(set(refs_e)) and vs == sorted(vs) and p.inner_text('#lsSub') == sub_e, (len(vs), len(refs_e), sub_e))
    check('con las palabras resaltadas', p.evaluate("document.querySelectorAll('#listBody .rd-v mark').length") >= len(vs))
    p.goto(base + '#buscar=bienaventurados%20los'); p.wait_for_function("document.getElementById('lsSub').textContent.includes('versículo')", timeout=60000); p.wait_for_timeout(400)
    hs = p.evaluate("[...document.querySelectorAll('#listBody .rd-h')].map(h => h.textContent)")
    check('los versículos seguidos van juntos (Mateo 5:3-…)', any(re.match(r'Mateo 5:3-(9|10|11)$', h) for h in hs), hs[:8])
    p.screenshot(path=OUT + '4_buscar.png')
    p.goto(base + '#palabra=G26'); rwait(p); p.wait_for_function("document.querySelectorAll('#listBody mark.hl').length > 20", timeout=30000)
    n1 = p.evaluate("document.querySelectorAll('#listBody .rd-blk').length")
    more = p.inner_text('.wd-more'); p.click('.wd-more'); p.wait_for_timeout(500)
    n2 = p.evaluate("document.querySelectorAll('#listBody .rd-blk').length")
    vs = p.evaluate("[...document.querySelectorAll('#listBody .rd-v')].map(s => +s.dataset.v)")
    check(f'Strong G26: pasajes en orden, la palabra resaltada y «{more}»', n1 == 40 and n2 > n1 and vs == sorted(vs) and p.evaluate("document.querySelectorAll('#listBody .rd-v mark.hl').length") > n2 * 0.8, (n1, n2, more))

    # --- 5) la voz, de corrido ---
    print('5) escuchar')
    p.goto(base + '#juan-3:14-18'); rwait(p, 'Juan 3:14-18')
    p.evaluate('window.__tts.ms = 5; window.__tts.log.length = 0'); p.click('#lsListen'); until_end(p)
    t = [e['text'] for e in log(p)]; ix = rows([IDX[(42, 3, v)] for v in range(14, 19)])
    check('Juan 3:14-18: la cita una vez y luego el texto, sin citas en medio', t == ['Juan 3, versículos 14 al 18.'] + [RV[k] for k in ix], t[:3])
    p.goto(base + '#juan-3'); rwait(p, 'Juan 3')
    p.evaluate('window.__tts.log.length = 0; window.__tts.hold = true'); p.click('#lsListen'); p.wait_for_timeout(300)
    check('un capítulo: «Juan, capítulo 3.» y marca lo que lee', log(p)[0]['text'] == 'Juan, capítulo 3.' and p.evaluate("!!document.querySelector('.rd-v.tts-cur')"), log(p)[0])
    p.screenshot(path=OUT + '5_leyendo.png')
    p.click('#modeSeg [data-mode=estudio]'); p.wait_for_timeout(400)
    check('cambiar de modo detiene la voz', p.is_hidden('#tts') and p.evaluate('window.speechSynthesis._cur') is None)
    p.click('#modeSeg [data-mode=lectura]'); rwait(p)
    p.evaluate('window.__tts.log.length = 0; window.__tts.hold = false; window.__tts.ms = 60')
    p.click(f'.rd-v[data-v="{v16}"] .rd-n'); p.wait_for_selector('#rdsListen', timeout=30000)
    p.click('#rdsListen'); p.wait_for_function('window.__tts.log.length >= 3', timeout=20000); p.evaluate("document.getElementById('ttsStop').click()")
    p.evaluate('window.__tts.ms = 5')
    t = [e['text'] for e in log(p)]
    check('«Escuchar desde aquí»: dice la cita del 16 y sigue de corrido con el 17', t[:3] == ['Juan 3, versículo 16.', RV[v16], RV[v16 + 1]], t[:3])
    p.goto(base + '#salmos-3:8-4:2'); rwait(p, 'Salmos 3:8-4:2')
    p.evaluate('window.__tts.log.length = 0'); p.click('#lsListen'); until_end(p)
    t = [e['text'] for e in log(p)]
    check('al pasar a otro salmo avisa «Salmo 4.»', t[0] == 'Salmo 3, versículo 8, al capítulo 4, versículo 2.' and 'Salmo 4.' in t and t.count('Salmo 4.') == 1, t[:4])
    p.goto(base + '#juan-3:16,romanos-8:28'); rwait(p, 'Juan 3:16 · Romanos 8:28')
    p.evaluate('window.__tts.log.length = 0'); p.click('#lsListen'); until_end(p)
    t = [e['text'] for e in log(p)]
    check('varios pasajes: la cita de cada uno', t == ['Juan 3, versículo 16.', RV[v16], 'Romanos 8, versículo 28.', RV[IDX[(44, 8, 28)]]], t)

    # --- 6) copiar el texto, y el menú ⋮ ---
    print('6) copiar y menú')
    p.goto(base + '#juan-3:16-18'); rwait(p, 'Juan 3:16-18')
    p.context.grant_permissions(['clipboard-read', 'clipboard-write'], origin='http://127.0.0.1:8765')
    p.click('#lsMenuBtn'); p.wait_for_timeout(200)
    mi = p.evaluate("['lsClose', 'lsOpen', 'lsView', 'lsFull', 'lsCopy', 'lsChap', 'lsShare'].map(id => [id, document.getElementById(id).hidden, document.getElementById(id).textContent.trim()])")
    check('menú ⋮ en Lectura: sin contraer, expandir ni vistas; «Copiar el texto» y «Leer Juan 3 completo»',
          [m[1] for m in mi[:4]] == [True] * 4 and mi[4][1:] == [False, 'Copiar el texto'] and mi[5][1:] == [False, 'Leer Juan 3 completo'] and not mi[6][1], mi)
    p.screenshot(path=OUT + '6_menu.png')
    p.click('#lsCopy'); p.wait_for_timeout(400)
    clip = p.evaluate('navigator.clipboard.readText()')
    exp = 'Juan 3:16-18 (RV1909)\n\n' + ' '.join(f'{v} {RV[IDX[(42, 3, v)]]}' for v in (16, 17, 18))
    check('copia el texto de corrido, con la cita y los números', clip == exp, clip[:160])

    # --- 7) «Las dos» versiones ---
    print('7) las dos versiones')
    pd = newpage(1280, 900, ver='ambas'); pd.goto(base + '#salmos-23'); rwait(pd, 'Salmos 23')
    cols = pd.evaluate("[...document.querySelectorAll('.rd-col')].map(c => [c.dataset.ver, Math.round(c.getBoundingClientRect().left), c.querySelector('.rd-lab').textContent])")
    check('computadora: Reina-Valera y Español Sencillo lado a lado, con el título de cada una', [c[0] for c in cols] == ['rv', 'bes'] and cols[1][1] > cols[0][1] + 300 and pd.inner_text('#lsSub') == '', cols)   # (v81: en Lectura, nada debajo del título; cada columna lleva su versión)
    bes1 = pd.evaluate("document.querySelector('.rd-col[data-ver=bes] .rd-q').textContent")
    check('la BES también con su título aparte', bes1 == '1' + BE[IDX[(18, 23, 1)]][len('Salmo de David. '):], bes1[:60])
    pd.screenshot(path=OUT + '7_dos.png')
    pd.goto(base + '#juan-3:16'); rwait(pd, 'Juan 3:16')
    pd.evaluate('window.__tts.ms = 5; window.__tts.log.length = 0'); pd.click('#lsListen'); until_end(pd)
    t = [e['text'] for e in log(pd)]
    check('la voz: Reina-Valera y luego Español Sencillo', t == ['Juan 3, versículo 16. Reina-Valera.', RV[v16], 'Español Sencillo.', BE[v16]], t)
    pm = newpage(412, 915); pm.goto(base + '#juan-3'); rwait(pm, 'Juan 3')
    pm.evaluate('window.scrollTo(0, 1400)'); pm.wait_for_timeout(300); y0 = pm.evaluate('scrollY')
    set_ver(pm, 'ambas'); pm.wait_for_function("document.querySelectorAll('.rd-col').length === 2", timeout=30000); pm.wait_for_timeout(400)
    check('cambiar a «Las dos» no pierde el lugar', abs(pm.evaluate('scrollY') - y0) < 4 and pm.evaluate("getComputedStyle(document.querySelector('.rd-cols')).gridTemplateColumns.split(' ').length") == 1, (y0, pm.evaluate('scrollY')))

    # --- 8) pantallas angostas y tema oscuro ---
    print('8) pantallas')
    pn = newpage(360, 780); pn.goto(base + '#juan-3:16'); rwait(pn, 'Juan 3:16')
    ov = pn.evaluate("[document.documentElement.scrollWidth, [...document.querySelectorAll('.tb-nav, .tb-nav *')].every(e => e.getBoundingClientRect().right <= 360)]")
    check('360 px: el selector de modo cabe', ov == [360, True], ov)
    pn.screenshot(path=OUT + '8_360.png')
    pn.click('.rd-v .rd-n'); pn.wait_for_selector('.rds-w', timeout=30000); pn.wait_for_timeout(300)
    ov = pn.evaluate("[...document.querySelectorAll('#rdSheet .btn, #rdSheet .rds-w')].every(e => e.getBoundingClientRect().right <= 360 && e.scrollWidth <= e.clientWidth + 1)")
    check('360 px: la hoja cabe', ov)
    pn.screenshot(path=OUT + '8_360_hoja.png')
    po = newpage(412, 915, color_scheme='dark'); po.goto(base + '#salmos-23'); rwait(po, 'Salmos 23')
    po.screenshot(path=OUT + '8_oscuro.png')
    po.click('.rd-v .rd-n'); po.wait_for_selector('.rds-w', timeout=30000); po.wait_for_timeout(300)
    po.screenshot(path=OUT + '8_oscuro_hoja.png')

    check('sin errores en la consola', not allerrs, allerrs[:5])
    b.close()
print('FALLAS:', len(fails), fails)
