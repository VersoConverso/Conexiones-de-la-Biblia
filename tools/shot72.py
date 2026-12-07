"""v72: la hoja (nota, estudio y memorizar parejos); Memorizar (versículos seguidos, la cita, la voz, texto propio, copia);
mantener el lugar al ver u ocultar todas las conexiones o los textos (flecha presionada y menú ⋮)."""
import sys, os, json, re, time
sys.path.insert(0, '.'); sys.path.insert(0, './rojo')
from fontpeek import ctx
import vref
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots72/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:500] if info != '' else ''))
    if not cond: fails.append(name)
MOCK = re.search(r"MOCK = r'''(.*?)'''", open('./shot41.py', encoding='utf-8').read(), re.S).group(1)
R = vref.parse_usfm_ref
J315, J316, J317, J327, MAL46 = R('JHN 3:15'), R('JHN 3:16'), R('JHN 3:17'), R('JHN 3:27'), R('MAL 4:6')
RV = open('../build/data/rv1909.txt', encoding='utf-8').read().split('\n')
words = lambda t: re.findall(r'[^\W_]+', t)
ST = "() => JSON.parse(localStorage.getItem('conexiones-biblia-memorizar') || '[]')"
RV60 = 'Porque de tal manera amó Dios al mundo, que ha dado a su Hijo unigénito, para que todo aquel que en él cree, no se pierda, mas tenga vida eterna.'
TILES = """() => { const d = document.getElementById('rdSheet'), row = d.querySelector('.mk-acts'), acts = d.querySelector('.rds-acts'), mk = document.getElementById('rdsMk');
  const vis = (e) => !e.hidden && getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().width > 0;
  const ts = [...row.children].filter(vis), rr = row.getBoundingClientRect(), ar = acts && vis(acts) ? acts.getBoundingClientRect() : null, bs = [...mk.querySelectorAll('.mk-b')];
  const oneLineWords = (s) => { const t = s.firstChild; if (!t) return true; const txt = t.textContent; let i = 0; for (const w of txt.split(' ')) { const r = document.createRange(); r.setStart(t, i); r.setEnd(t, i + w.length); if (r.getClientRects().length > 1) return false; i += w.length + 1; } return true; };
  return { open: d.open, mk: d.classList.contains('mk-only'), n: ts.length, labels: ts.map((t) => t.querySelector('span').textContent),
    tops: ts.map((t) => Math.round(t.getBoundingClientRect().top)), ws: ts.map((t) => Math.round(t.getBoundingClientRect().width * 10) / 10),
    hs: ts.map((t) => Math.round(t.getBoundingClientRect().height)), icons: ts.map((t) => Math.round(t.querySelector('svg').getBoundingClientRect().top)),
    actIcons: acts && vis(acts) ? [...acts.children].filter(vis).map((t) => Math.round(t.querySelector('svg').getBoundingClientRect().top)) : [],
    left: Math.round(ts[0].getBoundingClientRect().left), right: Math.round(ts[ts.length - 1].getBoundingClientRect().right),
    aLeft: ar ? Math.round(ar.left) : null, aRight: ar ? Math.round(ar.right) : null, rowL: Math.round(rr.left), rowR: Math.round(rr.right),
    iconAbove: ts.every((t) => t.querySelector('svg').getBoundingClientRect().bottom <= t.querySelector('span').getBoundingClientRect().top + 1),
    centered: ts.every((t) => { const r = t.getBoundingClientRect(), c = r.left + r.width / 2, g = t.querySelector('svg').getBoundingClientRect(), s = t.querySelector('span'), q = s.getBoundingClientRect();
      return Math.abs(g.left + g.width / 2 - c) < 1.5 && Math.abs(q.left + q.width / 2 - c) < 2 && getComputedStyle(s).textAlign === 'center'; }),
    words: ts.every((t) => oneLineWords(t.querySelector('span'))),
    cLeft: Math.round(bs[0].getBoundingClientRect().left), cRight: Math.round(bs[bs.length - 1].getBoundingClientRect().right), cTops: [...new Set(bs.map((b) => Math.round(b.getBoundingClientRect().top)))].length,
    ta: vis(document.getElementById('rdsNote')), foc: document.activeElement && document.activeElement.id }; }"""
DLG = """() => { const d = document.getElementById('mzDlg'), tx = document.getElementById('mzTx'), ws = [...tx.querySelectorAll('.mz-w')], vis = (id) => { const e = document.getElementById(id); return !!e && !e.hidden && getComputedStyle(e).display !== 'none'; };
  return { open: d.open, title: document.getElementById('mzTitle').textContent, meta: document.getElementById('mzMeta').textContent,
    step: (document.querySelector('#mzSeg [aria-pressed="true"]') || {}).dataset?.p, words: ws.map((w) => w.textContent), n: ws.length,
    ct: [...tx.querySelectorAll('.mz-ct .mz-w')].map((w) => w.textContent), ctTxt: (tx.querySelector('.mz-ct') || {}).textContent || '',
    sups: [...tx.querySelectorAll('.mz-vn')].map((x) => x.textContent), opts: vis('mzOpts'), vn: document.getElementById('mzVn').textContent,
    fewer: !document.getElementById('mzFewer').disabled, more: !document.getElementById('mzMoreV').disabled, cite: document.getElementById('mzCite').checked,
    orig: vis('mzOrig') ? document.getElementById('mzOrig').textContent : null, ed: vis('mzEd'), txv: vis('mzTx'), seg: vis('mzSeg'),
    edTx: document.getElementById('mzEdTx').value, edV: document.getElementById('mzEdV').value, foc: document.activeElement && document.activeElement.id,
    res: !document.getElementById('mzRes').hidden, rt: document.getElementById('mzRt').textContent, list: document.getElementById('mzList').open }; }"""
LIST = """() => ({ open: document.getElementById('mzList').open,
  items: [...document.querySelectorAll('#mzUl .mzl-it')].map((b) => [b.querySelector('.stl-t').textContent, (b.querySelector('.mzl-tx') || {}).textContent || '', b.querySelector('.stl-m').textContent]),
  msg: document.getElementById('mzMsg').textContent, ph: document.getElementById('mzAddIn').placeholder })"""
LPM = "() => { const m = document.getElementById('lpMenu'); return m && !m.hidden ? [...m.querySelectorAll('button')].map((b) => b.textContent) : null; }"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    def seed(c, mode=None, items=None, extra=''):
        js = []
        if mode: js.append("localStorage.setItem('conexiones-biblia-modo', '%s');" % mode)
        if items is not None: js.append("localStorage.setItem('conexiones-biblia-memorizar', %s);" % json.dumps(json.dumps(items)))
        c.add_init_script("try { if (!sessionStorage.getItem('seed')) { sessionStorage.setItem('seed', 1); %s %s } } catch (e) {}" % (' '.join(js), extra))
    def phone(ver='rv', w=390, h=844):
        return ctx(b, ver=ver, viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True)
    def rd_sheet(p, v):
        p.evaluate("(v) => document.querySelector('.rd-v[data-v=\"' + v + '\"]').scrollIntoView({ block: 'center' })", v); p.wait_for_timeout(300)
        p.tap('.rd-v[data-v="%d"] .rd-n' % v); p.wait_for_timeout(500)
    def hold(p, sel, ms=750):                           # mantener presionado donde está (sin desplazar), y que el dedo caiga en él
        r = p.evaluate("(s) => { const e = document.querySelector(s); const b = e.getBoundingClientRect(); const x = b.left + b.width / 2, y = b.top + b.height / 2; const h = document.elementFromPoint(x, y); return [x, y, !!(h && e.contains(h))]; }", sel)
        assert r[2], ('el dedo no cae en', sel, r)
        cdp = p.context.new_cdp_session(p)
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': r[0], 'y': r[1]}]})
        time.sleep(ms / 1000)
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        p.wait_for_timeout(350); cdp.detach()
    def lp_choose(p, label):
        p.evaluate("(t) => [...document.querySelectorAll('#lpMenu button')].find((b) => b.textContent === t).click()", label); p.wait_for_timeout(700)

    # ---------- 1. la hoja: la nota, el estudio y memorizar, parejos ----------
    print('== La hoja del versículo')
    for (w, tag) in [(390, 'tel'), (360, 'tel360')]:
        c = phone(w=w); seed(c, mode='lectura')
        p = c.new_page(); watch(p)
        p.goto(base + '#juan-3'); p.wait_for_selector('.rd-v[data-v="%d"] .rd-n' % J316, timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(700)
        rd_sheet(p, J316)
        t = p.evaluate(TILES)
        check(f'{tag}: tres botones en una fila: «Escribir una nota», «Agregar a un estudio», «Memorizar»', t['n'] == 3 and t['labels'] == ['Escribir una nota', 'Agregar a un estudio', 'Memorizar'] and len(set(t['tops'])) == 1, t)
        check(f'{tag}: parejos a lo ancho (iguales, de orilla a orilla como los de arriba)', max(t['ws']) - min(t['ws']) < 1 and abs(t['left'] - t['aLeft']) <= 1 and abs(t['right'] - t['aRight']) <= 1 and len(set(t['hs'])) == 1, t)
        check(f'{tag}: cada uno con el icono arriba y el texto abajo, todo centrado (sin cortar palabras)', t['iconAbove'] and t['centered'] and t['words'], t)
        check(f'{tag}: los iconos a la misma altura (en las dos filas)', len(set(t['icons'])) == 1 and len(set(t['actIcons'])) == 1, [t['icons'], t['actIcons']])
        check(f'{tag}: los colores también de orilla a orilla, en un renglón', abs(t['cLeft'] - t['aLeft']) <= 1 and abs(t['cRight'] - t['aRight']) <= 1 and t['cTops'] == 1, t)
        p.screenshot(path=OUT + f'hoja_{tag}.png')
        if w == 390:
            p.tap('#rdsNoteBtn'); p.wait_for_timeout(300)
            t = p.evaluate(TILES)
            check('«Escribir una nota» abre el cuadro y la fila no cambia', t['ta'] and t['foc'] == 'rdsNote' and t['n'] == 3, t)
            p.keyboard.type('Nota de prueba'); p.wait_for_timeout(800)
            check('…al guardarse, el botón dice «Editar la nota»', p.evaluate(TILES)['labels'][0] == 'Editar la nota')
            p.keyboard.press('Escape'); p.wait_for_timeout(400)
            rd_sheet(p, J316)
            t = p.evaluate(TILES)
            check('con nota: «Editar la nota» y la nota a la vista; siguen los tres', t['n'] == 3 and t['labels'][0] == 'Editar la nota' and t['ta'], t)
            p.tap('#rdsNoteBtn'); p.wait_for_timeout(300)
            check('«Editar la nota» pone el cursor en la nota', p.evaluate(TILES)['foc'] == 'rdsNote')
            p.screenshot(path=OUT + 'hoja_con_nota.png')
        c.close()
    # el «+» de Estudio (solo colores, nota y estudio): los tres también
    c = phone(); seed(c, mode='estudio')
    p = c.new_page(); watch(p)
    p.goto(base + '#juan-3:16'); p.wait_for_selector('#listBody .lv-head .lv-hr', timeout=60000); p.wait_for_timeout(600)
    p.tap('#listBody .ls-grp[data-v="%d"] > .lv-head .lv-mk' % J316); p.wait_for_timeout(500)
    t = p.evaluate(TILES)
    check('el «+» del versículo: también los tres, parejos', t['mk'] and t['n'] == 3 and max(t['ws']) - min(t['ws']) < 1 and abs(t['right'] - t['rowR']) <= 1 and abs(t['left'] - t['rowL']) <= 1, t)
    p.screenshot(path=OUT + 'hoja_mas.png')
    c.close()
    c = ctx(b, ver='rv', viewport={'width': 1280, 'height': 860}); seed(c, mode='lectura')
    p = c.new_page(); watch(p)
    p.goto(base + '#juan-3'); p.wait_for_selector('.rd-v[data-v="%d"] .rd-n' % J316, timeout=60000); p.wait_for_timeout(700)
    p.click('.rd-v[data-v="%d"] .rd-n' % J316); p.wait_for_timeout(500)
    t = p.evaluate(TILES)
    check('computadora: la hoja más ancha, los tres parejos igual', t['n'] == 3 and max(t['ws']) - min(t['ws']) < 1 and abs(t['left'] - t['aLeft']) <= 1 and abs(t['right'] - t['aRight']) <= 1 and t['centered'], t)
    p.screenshot(path=OUT + 'hoja_compu.png')
    c.close()

    # ---------- 2. Memorizar ----------
    print('== Memorizar: versículos seguidos, la cita, la voz y el texto')
    c = phone(); c.add_init_script(MOCK); seed(c, mode='lectura')
    p = c.new_page(); watch(p)
    p.goto(base + '#juan-3'); p.wait_for_selector('.rd-v[data-v="%d"] .rd-n' % J316, timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(700)
    rd_sheet(p, J316); p.tap('#rdsMz'); p.wait_for_timeout(800)
    s = p.evaluate(DLG)
    check('al leerlo: «1 versículo» (− no, + sí), la cita sin marcar y «Editar el texto del pasaje»', s['open'] and s['step'] == 'leer' and s['opts'] and s['vn'] == '1 versículo' and not s['fewer'] and s['more'] and not s['cite'] and s['orig'] is None, s)
    p.screenshot(path=OUT + 'mz_opciones.png')
    p.tap('#mzMoreV'); p.wait_for_timeout(500)
    s = p.evaluate(DLG); st = p.evaluate(ST)
    check('+: Juan 3:16-17, con los números de cada versículo', s['title'] == 'Juan 3:16-17' and s['vn'] == '2 versículos' and s['sups'] == ['16', '17'] and s['fewer'] and s['step'] == 'leer', s)
    check('…y como era nuevo, cambia en la lista ahí mismo (no queda otro)', len(st) == 1 and st[0]['v'] == J316 and st[0]['x'] == 1, st)
    p.tap('#mzFewer'); p.wait_for_timeout(400)
    s = p.evaluate(DLG); st = p.evaluate(ST)
    check('−: otra vez Juan 3:16', s['title'] == 'Juan 3:16' and s['vn'] == '1 versículo' and len(st) == 1 and st[0]['x'] == 0, [s['title'], st])
    for _ in range(14):
        if not p.evaluate(DLG)['more']: break
        p.tap('#mzMoreV'); p.wait_for_timeout(150)
    s = p.evaluate(DLG)
    check('hasta 12 versículos (luego + ya no)', s['title'] == 'Juan 3:16-27' and s['vn'] == '12 versículos' and not s['more'], s)
    for _ in range(14):
        if not p.evaluate(DLG)['fewer']: break
        p.tap('#mzFewer'); p.wait_for_timeout(150)
    check('…y de vuelta a uno', p.evaluate(DLG)['title'] == 'Juan 3:16')
    # la cita al final
    p.tap('#mzCite'); p.wait_for_timeout(400)
    s = p.evaluate(DLG); exp = words(RV[J316])
    check('«Memorizar también la cita»: va al final y cuenta como palabras', s['cite'] and s['ct'] == ['Juan', '3', '16'] and s['ctTxt'] == '— Juan 3:16' and s['words'] == exp + ['Juan', '3', '16'], [s['ct'], s['ctTxt'], s['n'], len(exp)])
    check('…y se recuerda (vale para todos)', p.evaluate("localStorage.getItem('conexiones-biblia-memorizar-cita')") == '1')
    p.screenshot(path=OUT + 'mz_cita.png')
    p.tap('#mzSeg [data-p="ocultar"]'); p.wait_for_timeout(300)
    p.tap('#mzMore'); p.tap('#mzMore'); p.tap('#mzMore'); p.wait_for_timeout(300)
    check('al ocultar todo, la cita también se oculta', p.evaluate("() => [...document.querySelectorAll('#mzTx .mz-ct .mz-w')].every((w) => w.classList.contains('h'))"))
    p.tap('#mzSeg [data-p="memoria"]'); p.wait_for_timeout(400)
    ini = p.evaluate("() => [...document.querySelectorAll('#mzTx .mz-w .mz-a')].map((a) => a.textContent).join('')")
    p.keyboard.type(ini, delay=8); p.wait_for_timeout(500)
    s = p.evaluate(DLG)
    check('de memoria: con la cita al final («J», «3», «1»), perfecto', ini.endswith('J31') and s['res'] and s['rt'].startswith('¡Perfecto!'), [ini[-5:], s['rt']])
    p.tap('#mzSeg [data-p="leer"]'); p.wait_for_timeout(300)
    # la voz: la cita al final (v75: ya no al principio)
    p.evaluate("() => { window.__tts.log = []; }")
    p.tap('#mzListen'); p.wait_for_timeout(1500)
    log = p.evaluate('window.__tts.log.map((x) => x.text)')
    check('«Escuchar» dice la cita solo al final (v75)', len(log) >= 2 and log[0] != 'Juan 3, versículo 16.' and log[-1] == 'Juan 3, versículo 16.' and ' '.join(log[:-1]).startswith('Porque de tal manera'), log)
    p.tap('#mzCite'); p.wait_for_timeout(300)
    check('quitar la marca: sin la cita', p.evaluate(DLG)['ct'] == [] and p.evaluate("localStorage.getItem('conexiones-biblia-memorizar-cita')") == '0')
    # otro texto (otra versión)
    p.tap('#mzEdit'); p.wait_for_timeout(400)
    s = p.evaluate(DLG)
    check('«Editar el texto del pasaje»: el cuadro con el texto de ahora (y lo demás se oculta)', s['ed'] and not s['txv'] and not s['seg'] and s['edTx'] == RV[J316].strip() and s['foc'] == 'mzEdTx', {k: s[k] for k in ('ed', 'txv', 'seg', 'opts', 'foc', 'edTx')})
    p.screenshot(path=OUT + 'mz_editar.png')
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    s = p.evaluate(DLG)
    check('Esc cierra el cuadro, no la ventana', s['open'] and not s['ed'] and s['txv'], s)
    p.tap('#mzEdit'); p.wait_for_timeout(300)
    p.fill('#mzEdTx', RV60); p.fill('#mzEdV', 'RV1960'); p.tap('#mzEdOk'); p.wait_for_timeout(500)
    s = p.evaluate(DLG); st = p.evaluate(ST)
    check('«Guardar»: se practica con su texto', not s['ed'] and s['words'] == words(RV60) and s['meta'] == 'Se guardó tu texto.' and s['orig'] == 'Volver al texto de la RV1909', s)
    check('…guardado con el versículo (y de qué versión)', len(st) == 1 and st[0].get('c') == RV60 and st[0].get('cv') == 'RV1960', st)
    p.keyboard.press('Escape'); p.wait_for_timeout(300); rd_sheet(p, J316); p.tap('#rdsMz'); p.wait_for_timeout(700)   # (v81: sin ‹ ›; se abre otra vez)
    check('al volver a abrirlo, arriba dice la versión: «RV1960 · …»', p.evaluate(DLG)['meta'].startswith('RV1960 · ') and p.evaluate(DLG)['words'] == words(RV60), p.evaluate(DLG)['meta'])
    p.screenshot(path=OUT + 'mz_rv1960.png')
    p.evaluate("() => { window.__tts.log = []; }"); p.tap('#mzListen'); p.wait_for_timeout(1500)
    log = p.evaluate('window.__tts.log.map((x) => x.text)')
    check('«Escuchar» lee su texto', ' '.join(log[:-1]).startswith('Porque de tal manera amó Dios al mundo, que ha dado'), log)
    p.tap('#mzX'); p.wait_for_timeout(300)
    p.evaluate("() => document.querySelector('#tabbar .tab[data-tab=\"mz\"]').click()"); p.wait_for_timeout(500)
    L = p.evaluate(LIST)
    check('en la lista: su texto y «RV1960»', L['open'] and L['items'] and L['items'][0][1].startswith('Porque de tal manera amó Dios al mundo, que ha dado') and L['items'][0][2].startswith('RV1960 · '), L)
    check('la lista sugiere un pasaje («Salmos 23:1-3»)', L['ph'] == 'Agregar: Salmos 23:1-3', L['ph'])
    p.screenshot(path=OUT + 'mz_lista.png')
    p.keyboard.press('Escape'); p.wait_for_timeout(300)   # (v82: sin copia de seguridad)
    # «Volver al texto de la RV1909»
    p.evaluate("() => document.querySelector('#tabbar .tab[data-tab=\"mz\"]').click()"); p.wait_for_timeout(400)
    p.tap('#mzUl .mzl-it'); p.wait_for_timeout(700)
    p.tap('#mzSeg [data-p="leer"]'); p.wait_for_timeout(300)
    p.tap('#mzOrig'); p.wait_for_timeout(400)
    s = p.evaluate(DLG); st = p.evaluate(ST)
    check('«Volver al texto de la RV1909»: el de la versión otra vez', s['words'] == exp and s['orig'] is None and 'c' not in st[0] and s['meta'] == 'Se usa otra vez el texto de la RV1909.', [s['meta'], st])
    # uno que ya tiene avance: + abre el otro pasaje, sin tocar este
    p.evaluate("""() => { const L = JSON.parse(localStorage.getItem('conexiones-biblia-memorizar')); L[0].n = 3; L[0].b = 3; localStorage.setItem('conexiones-biblia-memorizar', JSON.stringify(L)); }""")
    p.reload(); p.wait_for_selector('.rd-v[data-v="%d"] .rd-n' % J316, timeout=60000); p.wait_for_timeout(700)
    rd_sheet(p, J316); p.tap('#rdsMz'); p.wait_for_timeout(700)
    p.tap('#mzSeg [data-p="leer"]'); p.wait_for_timeout(300)
    p.tap('#mzMoreV'); p.wait_for_timeout(500)
    s = p.evaluate(DLG); st = p.evaluate(ST)
    check('con avance: + abre Juan 3:16-17 aparte («Agregar») y Juan 3:16 sigue igual', s['title'] == 'Juan 3:16-17' and 'No está en tus versículos de memoria' in s['meta'] and len(st) == 1 and st[0]['x'] == 0 and st[0]['n'] == 3, [s['title'], s['meta'], st])
    # uno que no está en la lista (v81: elegido en el título, desde otro que tampoco está): «Editar el texto del pasaje» lo agrega
    p.tap('#mzTitle'); p.wait_for_timeout(500); p.tap('#pkBody .pk-grid .pk-n.cur'); p.wait_for_timeout(400)
    p.tap('#pkBody .pk-n[data-v="%d"]' % J315); p.wait_for_timeout(900)
    s = p.evaluate(DLG)
    p.tap('#mzSeg [data-p="leer"]'); p.wait_for_timeout(300)
    p.tap('#mzEdit'); p.wait_for_timeout(300); p.fill('#mzEdTx', 'Para que todo aquel que en él cree, no se pierda, mas tenga vida eterna.'); p.fill('#mzEdV', 'RV1960'); p.tap('#mzEdOk'); p.wait_for_timeout(500)
    s2 = p.evaluate(DLG); st = p.evaluate(ST)
    check('uno que no estaba en la lista: al guardar su texto, se agrega', s['title'] == 'Juan 3:15' and s2['meta'] == 'Se guardó tu texto y se agregó a «Mis versículos de memoria».' and any(x['v'] == J315 and x.get('cv') == 'RV1960' for x in st), [s['title'], s2['meta'], st])
    c.close()
    # fin de un libro: + no pasa al siguiente
    c = phone(); seed(c, mode='lectura', items=[{'v': MAL46, 'x': 0, 'k': 'rv', 't': 1, 'b': 0, 'd': 0, 'r': -1, 'f': -1, 'n': 0}])
    p = c.new_page(); watch(p)
    p.goto(base); p.wait_for_selector('#listBody .rd-v', timeout=60000); p.wait_for_timeout(400)
    p.tap('#tabbar .tab[data-tab="mz"]'); p.wait_for_timeout(400); p.tap('#mzUl .mzl-it'); p.wait_for_timeout(700)
    s = p.evaluate(DLG)
    check('Malaquías 4:6 (fin del libro): + no pasa a Mateo', s['title'] == 'Malaquías 4:6' and not s['more'] and not s['fewer'], s)
    c.close()

    # ---------- 3. mantener el lugar ----------
    print('== Mantener el lugar')
    c = phone(ver='bes'); seed(c, mode='estudio')
    p = c.new_page(); watch(p)
    p.goto(base + '#juan-3'); p.wait_for_selector('#listBody .lv-head .lv-hr', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(900)
    G = "(v) => document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"]')"
    gtop = lambda v: p.evaluate("(v) => Math.round(document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"]').getBoundingClientRect().top)", v)
    to = lambda v, y: (p.evaluate("([v, y]) => { const e = document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"]'); scrollTo(0, scrollY + e.getBoundingClientRect().top - y); }", [v, y]), p.wait_for_timeout(500))
    # a) un versículo a media pantalla
    v10 = R('JHN 3:10')
    to(v10, 330); y0 = gtop(v10)
    tog = '#listBody .ls-grp[data-v="%d"] > .lv-head .ls-tog' % v10
    hold(p, tog); m = p.evaluate(LPM)
    lp_choose(p, 'Ver solo los versículos'); y1 = gtop(v10)
    check('flecha de un versículo a media pantalla → «Ver solo los versículos»: se queda donde estaba', m and 'Ver solo los versículos' in m and abs(y1 - y0) <= 2 and p.evaluate("() => [...document.querySelectorAll('#listBody .ls-grp')].every((g) => g.classList.contains('closed'))"), [m, y0, y1])
    p.screenshot(path=OUT + 'lugar_solo.png')
    hold(p, tog); lp_choose(p, 'Ver todas las conexiones'); y2 = gtop(v10)
    check('…«Ver todas las conexiones»: también', abs(y2 - y0) <= 2 and p.evaluate("() => [...document.querySelectorAll('#listBody .ls-grp')].every((g) => !g.classList.contains('closed'))"), [y0, y2])
    p.screenshot(path=OUT + 'lugar_todas.png')
    # b) en medio de las conexiones de un versículo (su encabezado fijo arriba)
    vt = p.evaluate("""() => { const gs = [...document.querySelectorAll('#listBody .ls-grp')]; let best = null; for (const g of gs) if (!best || g.offsetHeight > best.offsetHeight) best = g; return +best.dataset.v; }""")
    to(vt, -350)
    st0 = p.evaluate("(v) => { const g = document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"]'); const r = g.getBoundingClientRect(); const pin = g.querySelector(':scope > .lv-pin.on'); return [Math.round(r.top), Math.round(r.bottom), !!pin]; }", vt)
    sel = '#listBody .ls-grp[data-v="%d"] > %s .ls-tog' % (vt, '.lv-pin.on' if st0[2] else '.lv-head')
    hold(p, sel); lp_choose(p, 'Ver solo los versículos'); y1 = gtop(vt)
    check('en medio de sus conexiones → «Ver solo los versículos»: ese versículo queda arriba, bajo la barra', st0[0] < 0 and st0[1] > 600 and abs(y1 - 50) <= 2, [vt, st0, y1])
    hold(p, '#listBody .ls-grp[data-v="%d"] > .lv-head .ls-tog' % vt); lp_choose(p, 'Ver todas las conexiones'); y2 = gtop(vt)
    check('…y «Ver todas las conexiones»: ahí sigue', abs(y2 - 50) <= 2, y2)
    # c) la ⌄ de una conexión
    p.evaluate("""() => { const li = [...document.querySelectorAll('#listBody .lv-row')].find((x) => !x.querySelector('.lv-exp').hidden && x.getBoundingClientRect().top > 330 && x.getBoundingClientRect().bottom < 620); if (li) li.querySelector('.lv-exp').id = 'exK'; }""")
    if not p.evaluate("() => !!document.getElementById('exK')"):
        p.evaluate("() => { const li = [...document.querySelectorAll('#listBody .lv-row')].find((x) => !x.querySelector('.lv-exp').hidden && x.getBoundingClientRect().top > 700); scrollTo(0, scrollY + li.getBoundingClientRect().top - 380); li.querySelector('.lv-exp').id = 'exK'; }"); p.wait_for_timeout(500)
    rt = lambda: p.evaluate("() => Math.round(document.getElementById('exK').closest('.lv-row').getBoundingClientRect().top)")
    r0 = rt(); hold(p, '#exK'); lp_choose(p, 'Ver textos completos'); r1 = rt()
    full = p.evaluate("() => { const rs = [...document.querySelectorAll('#listBody .lv-row')].filter((li) => !li.querySelector('.lv-exp').hidden); return rs.length > 2 && rs.every((li) => li.classList.contains('open')); }")
    check('⌄ de una conexión → «Ver textos completos»: esa conexión no se mueve', full and abs(r1 - r0) <= 2, [r0, r1, full])
    p.screenshot(path=OUT + 'lugar_textos.png')
    p.evaluate("""() => { document.getElementById('exK').removeAttribute('id'); const li = [...document.querySelectorAll('#listBody .lv-row')].find((x) => !x.querySelector('.lv-exp').hidden && x.querySelector('.lv-exp').getBoundingClientRect().top > 300 && x.querySelector('.lv-exp').getBoundingClientRect().bottom < 760 && x.getBoundingClientRect().top > 120); if (li) li.querySelector('.lv-exp').id = 'exK'; }""")
    if p.evaluate("() => !!document.getElementById('exK')"):
        r0 = rt(); hold(p, '#exK'); lp_choose(p, 'Ver textos en 3 líneas'); r1 = rt()
        check('…«Ver textos en 3 líneas»: tampoco', abs(r1 - r0) <= 2, [r0, r1])
    else:
        check('(una conexión abierta con su ⌄ a la vista)', False)
    # d) desde el menú ⋮ de la barra
    to(vt, -350)
    fr = p.evaluate("""(v) => { const g = document.querySelector('#listBody .ls-grp[data-v="' + v + '"]'), hd = g.querySelector(':scope > .lv-head'), pin = g.querySelector(':scope > .lv-pin');
      const cov = 50 + (hd && !hd.classList.contains('nostick') ? hd.offsetHeight : pin ? pin.offsetHeight : 0);
      const li = [...g.querySelectorAll('.lv-row')].find((r) => r.getBoundingClientRect().bottom > cov + 4); li.id = 'frK'; return Math.round(li.getBoundingClientRect().top); }""", vt)
    p.tap('#rdMenuBtn'); p.wait_for_timeout(300); p.tap('#lsFull'); p.wait_for_timeout(700)
    f1 = p.evaluate("() => Math.round(document.getElementById('frK').getBoundingClientRect().top)")
    check('menú ⋮ → «Ver textos completos»: lo que se veía arriba no se mueve', abs(f1 - fr) <= 2 and p.evaluate("() => document.querySelector('#lsFull span').textContent") == 'Ver textos en 3 líneas', [fr, f1])
    p.tap('#rdMenuBtn'); p.wait_for_timeout(300); p.tap('#lsClose'); p.wait_for_timeout(700)
    check('menú ⋮ → «Ver solo los versículos»: ese versículo queda arriba, bajo la barra', abs(gtop(vt) - 50) <= 2, gtop(vt))
    p.tap('#rdMenuBtn'); p.wait_for_timeout(300); p.tap('#lsOpen'); p.wait_for_timeout(700)
    check('menú ⋮ → «Ver todas las conexiones»: ahí sigue', abs(gtop(vt) - 50) <= 2, gtop(vt))
    p.screenshot(path=OUT + 'lugar_menu.png')
    c.close()

    check('sin errores en la consola', not errs, errs[:5])
    b.close()
print('FALLAS:', len(fails)); [print('  -', f) for f in fails]
