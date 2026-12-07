"""v81: el título del pasaje elige otro (sin «Libro ▾» ni «Cap. ▾»); Lectura sin «versión · N versículos»; «Cerrar sesión»
en rojo; Memorizar: la práctica a pantalla completa (⋮ con Configuración y Compartir, el consejo abajo, «Salir» con una x
que la cierra, todo se esconde, también en «De memoria») y la configuración (el título cambia el versículo, sin ‹ ›, sin
pasos ni consejo, solo «Iniciar» abajo)."""
import sys, os, json
sys.path.insert(0, '.'); sys.path.insert(0, './rojo')
from fontpeek import ctx
import vref
from playwright.sync_api import sync_playwright
base = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765/index.html'
OUT = '../shots81/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:500] if info != '' else ''))
    if not cond: fails.append(name)
R = vref.parse_usfm_ref
J316, H412, H413, R58, SAL231 = R('JHN 3:16'), R('HEB 4:12'), R('HEB 4:13'), R('ROM 5:8'), R('PSA 23:1')
STEP = "() => { const b = [...document.querySelectorAll('#mzSeg [data-p]')].find((x) => x.getAttribute('aria-pressed') === 'true'); return b && b.dataset.p; }"
BOX = "(s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return r.width || r.height ? [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)] : null; }"
VIS = "(s) => { const e = document.querySelector(s); return !!e && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden'; }"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
        return p
    def phone(w=390, h=844, ver='rv', seed=None, **kw):
        c = ctx(b, ver=ver, modo=None, viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True, **kw)
        if seed:
            c.add_init_script("try { if (!sessionStorage.getItem('seed')) { sessionStorage.setItem('seed', 1); const o = %s; for (const k in o) localStorage.setItem(k, typeof o[k] === 'string' ? o[k] : JSON.stringify(o[k])); } } catch (e) {}" % json.dumps(seed))
        return c
    def ready(p, sel='#listBody .rd-v'):
        p.wait_for_selector(sel, timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(700)
    vis = lambda p, s: p.evaluate(VIS, s)
    box = lambda p, s: p.evaluate(BOX, s)

    # ---------------- el título del pasaje y Lectura ----------------
    c = phone()
    p = watch(c.new_page())
    p.goto(base + '#hechos-17'); ready(p)
    check('sin «Libro ▾» ni «Cap. ▾»', p.evaluate("() => !document.getElementById('pkBook') && !document.getElementById('pkChap')"))
    sub = p.evaluate("() => { const s = document.getElementById('lsSub'); return [s.textContent, s.getClientRects().length]; }")
    check('Lectura: nada debajo del título (ni la versión ni cuántos versículos)', sub == ['', 0], sub)
    t = p.evaluate("() => { const t = document.getElementById('lsTitle'); return [t.tagName, t.textContent, t.disabled, t.getAttribute('aria-haspopup'), t.parentElement.tagName]; }")
    check('el título es un botón (dentro del encabezado), con ⌄, que abre la lista', t == ['BUTTON', 'Hechos 17', False, 'dialog', 'H3'], t)
    ch = p.evaluate("() => { const s = getComputedStyle(document.getElementById('lsTitle'), '::after'); return [s.content, s.display]; }")
    check('…con su ⌄ al final', ch[1] == 'inline-block' and ch[0] in ('""', "''"), ch)
    seg = box(p, '#modeSeg'); nav = box(p, '.tb-nav')
    check('«Lectura | Estudio» a lo ancho', seg and nav and seg[2] - seg[0] >= 340, [seg, nav])
    p.screenshot(path=OUT + 'f1_lectura.png')
    p.tap('#lsTitle'); p.wait_for_timeout(700)
    pk = p.evaluate("() => ({ open: document.getElementById('pkDlg').open, book: (document.querySelector('#pkBody .pk-b[aria-expanded=\"true\"]') || {}).textContent, cur: (document.querySelector('#pkBody .pk-grid .pk-n.cur') || {}).textContent })")
    check('tocar el título abre los libros, con el suyo abierto y su capítulo marcado', pk == {'open': True, 'book': 'Hechos', 'cur': '17'}, pk)
    p.tap('#pkBody .pk-grid .pk-n[aria-label="Hechos 18"]'); p.wait_for_timeout(500); p.tap('#pkBody .pk-all'); p.wait_for_timeout(1500)   # (v82: después del capítulo, el versículo)
    check('…y un capítulo lo abre (en Lectura)', p.evaluate("() => document.getElementById('lsTitle').textContent") == 'Hechos 18' and not p.evaluate("() => document.getElementById('pkDlg').open"))
    p.evaluate("() => document.querySelector('#modeSeg [data-mode=\"estudio\"]').click()"); p.wait_for_selector('#listBody .ls-grp', timeout=60000); p.wait_for_timeout(800)
    st = p.evaluate("() => [document.getElementById('lsTitle').disabled, document.getElementById('lsSub').textContent]")
    check('en Estudio el título también abre la lista, y queda su línea de referencias', st[0] is False and 'referencias' in st[1], st)
    p.tap('#lsTitle'); p.wait_for_timeout(700)
    check('…(Estudio) se abre la lista', p.evaluate("() => document.getElementById('pkDlg').open"))
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    p.evaluate("() => { const j = document.getElementById('jump'); j.value = 'amor'; j.form.requestSubmit(); }"); p.wait_for_timeout(2500)
    dz = p.evaluate("() => [document.getElementById('lsTitle').disabled, getComputedStyle(document.getElementById('lsTitle'), '::after').content]")
    check('en una búsqueda de palabras el título no abre nada (y no lleva ⌄)', dz[0] is True and dz[1] in ('none', 'normal'), dz)
    c.close()

    # ---------------- 320 px ----------------
    c = phone(320, 640)
    p = watch(c.new_page())
    p.goto(base + '#salmos-119'); ready(p)
    ov = p.evaluate("() => document.documentElement.scrollWidth")
    check('320 px: sin desbordes', ov <= 320, ov)
    p.screenshot(path=OUT + 'f2_lectura_320.png')
    p.goto(base + '#hebreos-4:12'); ready(p)
    p.evaluate("() => document.getElementById('lsMz').click()"); p.wait_for_timeout(1800)
    xb = box(p, '#mzExit')
    check('320 px: la x de salir, dentro (v82: sin los pasos ni ⋮)', xb and xb[2] <= 320 - 10 and not vis(p, '#mzSeg'), xb)
    p.screenshot(path=OUT + 'f3_practica_320.png')
    c.close()

    # ---------------- Memorizar: la práctica ----------------
    c = phone()
    p = watch(c.new_page())
    p.goto(base + '#hebreos-4:12'); ready(p)
    p.evaluate("() => document.getElementById('lsMz').click()"); p.wait_for_timeout(1800)
    d = p.evaluate("() => document.getElementById('mzDlg').className")
    check('al abrir para memorizar: la práctica, a pantalla completa', 'mz-focus' in d, d)
    st = p.evaluate("() => ({ tip: document.getElementById('mzTip').parentElement.id, tipBefore: !!(document.getElementById('mzTip').compareDocumentPosition(document.getElementById('mzCtl')) & 4) })")
    check('el consejo, abajo, arriba de los botones', st == {'tip': 'mzFoot', 'tipBefore': True}, st)
    tb = box(p, '#mzTip'); cb = box(p, '#mzCtl')
    check('…se ve justo arriba de ellos (v83: «Siguiente nivel» va con ellos)', tb and cb and tb[3] <= cb[1] and cb[1] - tb[3] < 40 and vis(p, '#mzTip'), [tb, cb])
    ex = p.evaluate("() => { const x = document.getElementById('mzExit'); const s = getComputedStyle(x); return [x.getClientRects().length > 0, !!x.closest('#mzTop'), s.color, document.getElementById('mzFull').getClientRects().length]; }")
    check('«Salir» (una x; v82: arriba; v83: sin rojo); «Iniciar» no se ve', ex[0] and ex[1] and ex[2] == 'rgb(25, 25, 25)' and ex[3] == 0, ex)
    check('…su icono es una x', p.evaluate("() => document.querySelector('#mzExit svg path').getAttribute('d')") == 'M6.5 6.5l11 11M17.5 6.5l-11 11')
    tx = box(p, '#mzTx'); ft = box(p, '#mzFoot')
    check('el pasaje no queda tapado por lo de abajo', tx and ft and tx[3] <= ft[1] + 1, [tx, ft])
    p.screenshot(path=OUT + 'g1_practica.png')
    p.wait_for_timeout(3600)
    check('a los 3 segundos se esconden la x, el consejo y los botones', p.evaluate("() => document.getElementById('mzDlg').classList.contains('mz-calm')") and p.evaluate("() => getComputedStyle(document.getElementById('mzTop')).opacity") == '0')
    p.tap('#mzTx'); p.wait_for_timeout(400)
    check('tocar la pantalla los trae', not p.evaluate("() => document.getElementById('mzDlg').classList.contains('mz-calm')"))
    check('v82: compartir y la configuración, abajo (sin ⋮)', vis(p, '#mzShare') and vis(p, '#mzCfg') and not p.query_selector('#mzMenuBtn'))
    # De memoria: también se esconden
    for _ in range(3): p.tap('#mzOn'); p.wait_for_timeout(250)          # (v82: sin los pasos; con «Siguiente nivel»)
    p.wait_for_timeout(400)
    p.keyboard.type('pqldd'); p.wait_for_timeout(3700)
    mm = p.evaluate("() => [document.getElementById('mzDlg').classList.contains('mz-calm'), document.activeElement && document.activeElement.id, document.querySelectorAll('#mzTx .mz-w.v').length]")
    check('«De memoria»: también se esconden, y se sigue escribiendo', mm[0] and mm[1] == 'mzIn' and mm[2] == 5, mm)
    p.keyboard.type('evyeyma'); p.wait_for_timeout(300)
    check('…escribir no los trae', p.evaluate("() => document.getElementById('mzDlg').classList.contains('mz-calm')") and p.evaluate("() => document.querySelectorAll('#mzTx .mz-w.v').length") == 12)
    p.screenshot(path=OUT + 'g3_memoria_calm.png')
    # la configuración
    p.tap('#mzTx'); p.wait_for_timeout(400)
    p.tap('#mzCfg'); p.wait_for_timeout(900)
    cf = p.evaluate("() => ({ focus: document.getElementById('mzDlg').classList.contains('mz-focus'), step: [...document.querySelectorAll('#mzSeg [data-p]')].find((x) => x.getAttribute('aria-pressed') === 'true').dataset.p, nav: !!document.getElementById('mzPrev') })")
    check('Configuración (v82: abajo): la ventana (sin pantalla completa), con el texto completo («Leer»), sin ‹ ›', cf == {'focus': False, 'step': 'leer', 'nav': False}, cf)
    hid = {s: vis(p, s) for s in ('#mzTop', '#mzSeg', '#mzTip', '#mzListen', '#mzRate', '#mzOn', '#mzBack', '#mzOk', '#mzExit', '#mzShare', '#mzCfg')}
    check('…sin los pasos, el consejo, compartir, la bocina, la velocidad ni «Siguiente»', not any(hid.values()), hid)
    sh = vis(p, '#mzFewer') and vis(p, '#mzMoreV') and vis(p, '#mzCite') and vis(p, '#mzEdit') and vis(p, '#mzTitle')
    check('…con el título, cuántos versículos, la cita y el texto propio', sh)
    ini = p.evaluate("() => { const b = document.getElementById('mzFull'); const s = getComputedStyle(b); return [b.getClientRects().length > 0, b.textContent.trim(), s.backgroundColor, s.color, b.querySelector('svg path').getAttribute('class')]; }")
    check('…y abajo solo «Iniciar»: verde, con ▶', ini[0] and ini[1] == 'Iniciar' and ini[2] == 'rgb(26, 127, 55)' and ini[3] == 'rgb(255, 255, 255)' and ini[4] == 'f', ini)
    fb = box(p, '#mzFull'); ctl = box(p, '#mzCtl')
    check('…a todo lo ancho', fb and ctl and fb[2] - fb[0] >= ctl[2] - ctl[0] - 2, [fb, ctl])
    ob = box(p, '#mzEdit'); fo = box(p, '#mzFoot')
    check('…sus opciones se ven sin desplazar (la letra, poco más grande)', ob and fo and ob[3] <= fo[1], [ob, fo])
    p.screenshot(path=OUT + 'g4_configuracion.png')
    p.tap('#mzFull'); p.wait_for_timeout(700)
    check('«Iniciar»: otra vez la práctica, en «Leer»', p.evaluate("() => document.getElementById('mzDlg').classList.contains('mz-focus')") and p.evaluate(STEP) == 'leer')
    p.tap('#mzExit'); p.wait_for_timeout(500)
    check('la x («Salir») cierra la práctica', not p.evaluate("() => document.getElementById('mzDlg').open"))
    p.evaluate("() => document.getElementById('lsMz').click()"); p.wait_for_timeout(1500)
    p.keyboard.press('Escape'); p.wait_for_timeout(400)
    check('Esc (o «atrás») en la práctica también la cierra', not p.evaluate("() => document.getElementById('mzDlg').open"))
    c.close()

    # ---------------- el título de la configuración: otro versículo ----------------
    mzs = [{'v': H412, 'x': 0, 'k': 'rv', 't': 1, 'b': 0, 'd': 0, 'r': -1, 'f': -1, 'n': 0},          # nuevo: cambia ahí mismo
           {'v': J316, 'x': 0, 'k': 'rv', 't': 2, 'b': 2, 'd': 0, 'r': 1, 'f': -1, 'n': 3}]          # con avance: se queda
    c = phone(seed={'conexiones-biblia-memorizar': mzs})
    p = watch(c.new_page())
    p.goto(base + '#juan-1'); ready(p)
    p.evaluate("() => document.querySelector('.tab[data-tab=\"mz\"]').click()"); p.wait_for_timeout(800)
    p.evaluate("() => [...document.querySelectorAll('#mzUl .mzl-it')].find((b) => b.querySelector('.stl-t').textContent === 'Hebreos 4:12').click()"); p.wait_for_timeout(1500)
    p.evaluate("() => document.getElementById('mzCfg').click()"); p.wait_for_timeout(700)
    p.tap('#mzTitle'); p.wait_for_timeout(700)
    pk = p.evaluate("() => ({ open: document.getElementById('pkDlg').open, book: (document.querySelector('#pkBody .pk-b[aria-expanded=\"true\"]') || {}).textContent, cur: (document.querySelector('#pkBody .pk-grid .pk-n.cur') || {}).textContent })")
    check('configuración: el título abre los libros, con el del versículo abierto', pk == {'open': True, 'book': 'Hebreos', 'cur': '4'}, pk)
    p.tap('#pkMenuBtn'); p.wait_for_timeout(300)
    it = p.evaluate("() => [...document.querySelectorAll('#pkMenu button')].map((b) => b.textContent.replace('✓', '').trim())")
    check('…su ⋮: solo el orden de los libros (sin «Recientes» ni «Selección de versículo»)', it == ['Tradicional', 'Alfabético'], it)
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    p.tap('#pkBody .pk-grid .pk-n[aria-label="Hebreos 4"]'); p.wait_for_timeout(600)
    vv = p.evaluate("() => [document.getElementById('pkTitle').textContent, document.querySelectorAll('#pkBody .pk-n[data-v]').length, (document.querySelector('#pkBody .pk-n.cur') || {}).textContent]")
    check('…un capítulo muestra sus versículos (aunque «Selección de versículo» esté apagada), con el de ahora marcado', vv == ['Seleccionar versículo', 16, '12'], vv)
    p.tap('#pkBody .pk-n[data-v="%d"]' % H413); p.wait_for_timeout(1500)
    L = p.evaluate("() => JSON.parse(localStorage.getItem('conexiones-biblia-memorizar')).map((o) => o.v)")
    tt = p.evaluate("() => [document.getElementById('mzTitle').textContent, document.getElementById('pkDlg').open, document.getElementById('mzDlg').classList.contains('mz-focus')]")
    check('…elegir uno: el nuevo (nunca practicado) cambia ahí mismo; la ventana sigue en la configuración', tt == ['Hebreos 4:13', False, False] and sorted(L) == sorted([H413, J316]), [tt, L])
    # el que lleva avance: se queda, y el otro se agrega
    p.evaluate("() => document.getElementById('mzX').click()"); p.wait_for_timeout(400)
    p.evaluate("() => [...document.querySelectorAll('#mzUl .mzl-it')].find((b) => b.querySelector('.stl-t').textContent === 'Juan 3:16').click()"); p.wait_for_timeout(1500)
    p.evaluate("() => document.getElementById('mzCfg').click()"); p.wait_for_timeout(600)
    p.tap('#mzTitle'); p.wait_for_timeout(600)
    p.evaluate("() => { const b = [...document.querySelectorAll('#pkBody .pk-b')].find((x) => x.textContent === 'Romanos'); b.click(); }"); p.wait_for_timeout(400)
    p.tap('#pkBody .pk-grid .pk-n[aria-label="Romanos 5"]'); p.wait_for_timeout(500)
    p.tap('#pkBody .pk-n[data-v="%d"]' % R58); p.wait_for_timeout(1500)
    L = p.evaluate("() => JSON.parse(localStorage.getItem('conexiones-biblia-memorizar')).map((o) => [o.v, o.n])")
    meta = p.evaluate("() => document.getElementById('mzMeta').textContent")
    check('con avance: se queda en la lista (con su avance) y el otro se agrega', sorted(L) == sorted([[H413, 0], [J316, 3], [R58, 0]]) and 'sigue en la lista' in meta, [L, meta])
    p.screenshot(path=OUT + 'g5_cambiado.png')
    c.close()

    # ---------------- la cuenta: «Cerrar sesión» en rojo ----------------
    for scheme, want in (('light', 'rgb(179, 38, 30)'), ('dark', 'rgb(255, 138, 128)')):
        c = phone(color_scheme=scheme)
        p = watch(c.new_page())
        p.goto(base + '#juan-1'); ready(p)
        bb = p.evaluate("() => { const b = document.getElementById('acBye'); const s = getComputedStyle(b); return [b.textContent.trim(), s.color, s.borderTopColor, !!b.querySelector('svg')]; }")
        check('«Cerrar sesión» (%s): rojo, con su icono' % scheme, bb[0] == 'Cerrar sesión' and bb[1] == want and bb[2] == want and bb[3], bb)
        gv = p.evaluate("() => ['--go', '--danger', '--danger-bg'].map((k) => getComputedStyle(document.documentElement).getPropertyValue(k).trim())")
        check('…los colores nuevos existen (%s)' % scheme, all(gv), gv)
        nt = p.evaluate("() => getComputedStyle(document.querySelector('.ac .ac-note')).color")
        check('…las notas de la cuenta, en gris (%s)' % scheme, nt in ('rgb(102, 102, 102)', 'rgb(156, 156, 156)'), nt)
        c.close()

    # ---------------- los consejos de la versión nueva ----------------
    c = ctx(b, seen=False, ver='rv', modo=None, viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    p = watch(c.new_page())
    p.evaluate("() => 0")
    p.goto(base + '#juan-1'); p.wait_for_timeout(2500)
    nw = p.evaluate("() => { const n = document.getElementById('news'); return n && !n.hidden ? n.textContent : ''; }")
    check('los consejos de la versión nueva (v84)', 'Versión 84' in nw and 'Configuración:' in nw and 'Al leer:' in nw and 'Memorizar:' in nw, nw[:300])
    c.close()

    print('errores de la página:', errs[:5])
    check('sin errores en la consola', not errs, errs[:5])
    b.close()
print('FALLAS:', len(fails), fails)
