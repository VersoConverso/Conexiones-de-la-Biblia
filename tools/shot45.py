"""v45/v47: en Estudio, el versículo que se estudia se queda fijo desde que llega a la barra, aunque sea largo.
Hasta el 55 % de la pantalla, completo; si es más alto, una copia recortada puesta encima de él (no se nota el cambio)."""
import sys, re
sys.path.insert(0, '.')
from fontpeek import ctx
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots45/'
import os; os.makedirs(OUT, exist_ok=True)
MOCK = re.search(r"MOCK = r'''(.*?)'''", open('./shot41.py', encoding='utf-8').read(), re.S).group(1)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:400] if info else ''))
    if not cond: fails.append(name)
# el versículo por su cita (la del encabezado de verdad, no la de su copia)
GRP = "(r => [...document.querySelectorAll('#listBody .ls-grp')].find(g => { const h = g.querySelector(':scope > .lv-head .lv-hr'); return h && h.textContent === r; }))"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def newpage(w=412, h=640, tam='xl', ver='bes'):     # pantalla visible baja, como dentro de la app con la letra del sistema grande
        c = ctx(b, viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True)
        c.add_init_script(MOCK)
        c.add_init_script("try { localStorage.setItem('conexiones-biblia-modo', 'estudio'); localStorage.setItem('conexiones-biblia-tamano', '%s'); localStorage.setItem('conexiones-biblia-traduccion', '%s'); } catch (e) {}" % (tam, ver))
        p = c.new_page(); p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        return p
    def put(p, r, y):                                   # deja el versículo r (su encabezado) en la altura y, como si se hubiera bajado
        p.evaluate("([r, y]) => { const g = %s(r); window.scrollTo(0, g.getBoundingClientRect().top + scrollY + parseFloat(getComputedStyle(g).paddingTop) - y); }" % GRP, [r, y])
        p.wait_for_timeout(450)
    def load(p, h):
        p.goto(base + h); p.wait_for_selector('#listBody .ls-grp .ls-vt', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(1200)

    p = newpage(); load(p, '#ester-9')
    st = p.evaluate("r => { const g = %s(r), h = g.querySelector(':scope > .lv-head'); return [h.offsetHeight, Math.round((innerHeight - 50) * 0.55), h.classList.contains('nostick'), !!g.querySelector(':scope > .lv-pin')]; }" % GRP, 'Ester 9:1')
    check('Ester 9:1 (letra «Muy grande», 412×640): su encabezado cabe en el 55 % y se queda fijo completo', st[0] <= st[1] and st[2:] == [False, False], st)
    for y in (30, -60, -150):
        put(p, 'Ester 9:1', y)
        top = p.evaluate("r => Math.round(%s(r).querySelector(':scope > .lv-head').getBoundingClientRect().top)" % GRP, 'Ester 9:1')
        check('…al bajar (%d px), fijo debajo de la barra desde que llega a ella' % (50 - y), top == 50, top)
    p.context.close()

    p = newpage(); load(p, '#ester-8')
    st = p.evaluate("""r => { const g = %s(r), h = g.querySelector(':scope > .lv-head'), pin = g.querySelector(':scope > .lv-pin');
        return [h.classList.contains('nostick'), !!pin && pin.nextElementSibling === h, pin ? pin.offsetHeight : 0, Math.round((innerHeight - 50) * 0.55), h.offsetHeight]; }""" % GRP, 'Ester 8:9')
    check('Ester 8:9 (el versículo más largo): no cabe fijo completo; tiene su copia recortada, justo antes del encabezado', st[0] and st[1] and 0 < st[2] <= st[3] + 2 and st[2] < st[4], st)
    put(p, 'Ester 8:9', 52)
    check('mientras no llega a la barra, la copia no se ve', p.evaluate("r => !%s(r).querySelector(':scope > .lv-pin').classList.contains('on')" % GRP, 'Ester 8:9'))
    put(p, 'Ester 8:9', 30)                             # el encabezado empieza a pasar debajo de la barra
    st = p.evaluate("""r => { const g = %s(r), h = g.querySelector(':scope > .lv-head'), pin = g.querySelector(':scope > .lv-pin'), pt = pin.querySelector('.lv-pt'), vt = h.querySelector('.lv-vt');
        const lh = parseFloat(getComputedStyle(pt).lineHeight), a = pt.getBoundingClientRect(), c = vt.getBoundingClientRect();
        return [pin.classList.contains('on'), Math.round(pin.getBoundingClientRect().top), pin.querySelector('.lv-hr').textContent, pt.textContent === vt.textContent,
                Math.round(pt.clientHeight / lh), pt.scrollHeight > pt.clientHeight + 2, getComputedStyle(pin).visibility,
                Math.round(a.left - c.left), Math.round(a.width - c.width), Math.round((a.top - pin.getBoundingClientRect().top) - (c.top - h.getBoundingClientRect().top)),
                getComputedStyle(pt).fontSize === getComputedStyle(vt).fontSize]; }""" % GRP, 'Ester 8:9')
    check('apenas llega a la barra, se queda fija la copia: «Ester 8:9», el mismo texto recortado, con la misma letra y en el mismo lugar',
          st[0] and st[1] == 50 and st[2] == 'Ester 8:9' and st[3] and st[4] >= 3 and st[5] and st[6] == 'visible' and st[7] == 0 and st[8] == 0 and abs(st[9]) <= 1 and st[10], st)
    p.screenshot(path=OUT + 'fija_al_llegar.png')
    put(p, 'Ester 8:9', -500)
    st = p.evaluate("r => { const pin = %s(r).querySelector(':scope > .lv-pin'); return [pin.classList.contains('on'), Math.round(pin.getBoundingClientRect().top), document.getElementById('rdRunT').textContent]; }" % GRP, 'Ester 8:9')
    check('sigue fija mientras bajan sus referencias', st == [True, 50, 'Ester 8:9'], st)
    p.screenshot(path=OUT + 'fija_referencias.png')
    put(p, 'Ester 8:10', 200)                           # el 8:10 viene subiendo: la copia sale empujada por él, sin taparlo
    st = p.evaluate("([r, s]) => { const pin = %s(r).querySelector(':scope > .lv-pin'), h1 = %s(s).querySelector(':scope > .lv-head'); return [Math.round(pin.getBoundingClientRect().top), Math.round(pin.getBoundingClientRect().bottom), Math.round(h1.getBoundingClientRect().top)]; }" % (GRP, GRP), ['Ester 8:9', 'Ester 8:10'])
    check('cuando llega el 8:10, la copia sube con su versículo y no lo tapa', st[0] < 50 and st[1] <= st[2] + 1, st)
    put(p, 'Ester 8:10', -40)
    st = p.evaluate("""([r, s]) => { const p0 = %s(r).querySelector(':scope > .lv-pin'), g1 = %s(s), h1 = g1.querySelector(':scope > .lv-head'), p1 = g1.querySelector(':scope > .lv-pin');
        const top = p1 && p1.classList.contains('on') ? p1.getBoundingClientRect().top : h1.getBoundingClientRect().top;
        return [p0.classList.contains('on'), Math.round(top), document.getElementById('rdRunT').textContent]; }""" % (GRP, GRP), ['Ester 8:9', 'Ester 8:10'])
    check('al llegar Ester 8:10, la copia se va y el 8:10 queda fijo', st == [False, 50, 'Ester 8:10'], st)
    # tocar el texto de la copia: sube a ver el versículo completo
    put(p, 'Ester 8:9', -300)
    p.click('#listBody .lv-pin.on .lv-pt'); p.wait_for_timeout(900)
    st = p.evaluate("r => { const g = %s(r); return [Math.round(g.getBoundingClientRect().top + parseFloat(getComputedStyle(g).paddingTop)), g.querySelector(':scope > .lv-pin').classList.contains('on')]; }" % GRP, 'Ester 8:9')
    check('al tocar su texto, sube a ver el versículo completo (sin la copia encima)', 48 <= st[0] <= 52 and st[1] is False, st)
    # la voz: la bocina de la barra lee desde 8:9; su primera conexión queda justo debajo de la copia, y la copia se marca al leer el versículo
    p.evaluate('window.__tts.hold = true; window.__tts.log.length = 0')
    put(p, 'Ester 8:9', 30)
    p.click('#rdListen'); p.wait_for_timeout(900)
    st = p.evaluate("r => { const g = %s(r); return [g.querySelector(':scope > .lv-head').classList.contains('tts-cur'), Math.round(g.getBoundingClientRect().top + parseFloat(getComputedStyle(g).paddingTop))]; }" % GRP, 'Ester 8:9')
    check('la bocina de la barra empieza por Ester 8:9, completo debajo de la barra', st[0] and 48 <= st[1] <= 52, st)
    p.evaluate("r => window.scrollBy(0, 200)", None); p.wait_for_timeout(500)
    st = p.evaluate("r => { const pin = %s(r).querySelector(':scope > .lv-pin'); return [pin.classList.contains('on'), pin.classList.contains('tts-cur')]; }" % GRP, 'Ester 8:9')
    check('…y si se baja mientras lo lee, la copia fija también se ve marcada', st == [True, True], st)
    p.click('#ttsNext'); p.wait_for_timeout(900)
    st = p.evaluate("""r => { const a = document.querySelector('a.lv-go.tts-cur'); if (!a) return null; const g = a.closest('.ls-grp'), pin = g.querySelector(':scope > .lv-pin');
        return [g === %s(r), pin.classList.contains('on'), Math.round(a.getBoundingClientRect().top), Math.round(pin.getBoundingClientRect().bottom), pin.classList.contains('tts-cur')]; }""" % GRP, 'Ester 8:9')
    check('la voz deja la conexión que lee justo debajo de la copia (que ya no va marcada)', st and st[0] and st[1] and st[3] - 2 <= st[2] <= st[3] + 10 and not st[4], st)
    p.click('#ttsStop'); p.wait_for_timeout(300)
    # la flecha de la copia contrae sus referencias, como la del encabezado
    put(p, 'Ester 8:9', -300)
    p.click('#listBody .lv-pin.on .ls-tog'); p.wait_for_timeout(600)
    st = p.evaluate("r => { const g = %s(r); return [g.classList.contains('closed'), g.querySelector(':scope > .lv-head .ls-tog').getAttribute('aria-expanded'), Math.round(g.getBoundingClientRect().top + parseFloat(getComputedStyle(g).paddingTop))]; }" % GRP, 'Ester 8:9')
    check('su flecha contrae las referencias del versículo, como la del encabezado, y se ve el versículo', st[:2] == [True, 'false'] and 48 <= st[2] <= 52, st)
    p.click('#listBody .ls-grp.closed > .lv-head .ls-tog'); p.wait_for_timeout(500)
    # «Griego»/«Hebreo» de la copia: abre sus palabras y sube a verlas
    put(p, 'Ester 8:9', -300)
    p.click('#listBody .lv-pin.on .og-btn'); p.wait_for_timeout(1200)
    st = p.evaluate("r => { const g = %s(r), og = g.querySelector(':scope > .og'), pin = g.querySelector(':scope > .lv-pin'); return [!!og, g.querySelector(':scope > .lv-head .og-btn').getAttribute('aria-expanded'), og ? Math.round(og.getBoundingClientRect().top) : null, pin && pin.classList.contains('on') ? Math.round(pin.getBoundingClientRect().bottom) : null, innerHeight]; }" % GRP, 'Ester 8:9')
    check('v58: su botón «Hebreo» abre las palabras del versículo y las deja a la vista, justo debajo de la copia', st[0] and st[1] == 'true' and st[3] is not None and st[3] - 1 <= st[2] <= st[3] + 12 and st[2] < st[4] - 100, st)
    p.context.close()

    # «Las dos»: la copia lleva las dos versiones
    p = newpage(360, 740, 'xl', 'ambas'); load(p, '#ester-9')
    put(p, 'Ester 9:1', -200)
    st = p.evaluate("""r => { const g = %s(r), pin = g.querySelector(':scope > .lv-pin'), pts = pin ? pin.querySelectorAll('.lv-pt') : [];
        return [pin ? pin.classList.contains('on') : null, pts.length, pts.length ? [...pts].map(q => q.querySelector('.vt-lb').textContent).join('+') : '', pin ? pin.offsetHeight : 0, Math.round((innerHeight - 50) * 0.55)]; }""" % GRP, 'Ester 9:1')
    check('con «Las dos», la copia fija lleva RV1909 y BES, recortadas', st[0] and st[1] == 2 and st[2] == 'RV1909+BES' and st[3] <= st[4] + 4, st)
    p.screenshot(path=OUT + 'las_dos.png')
    p.context.close()

    p = newpage(412, 915, 'm', 'rv'); load(p, '#ester-9')
    st = p.evaluate("r => { const g = %s(r); return g.querySelector(':scope > .lv-head').classList.contains('nostick') || !!g.querySelector(':scope > .lv-pin'); }" % GRP, 'Ester 9:1')
    check('con letra normal, Ester 9:1 se queda fijo completo, como siempre', not st)
    check('sin errores en la consola', not errs, errs[:3])
    b.close()
print('FALLAS:', len(fails), fails)
