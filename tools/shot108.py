"""v108: el aviso del repaso siguiente solo en el último nivel; en la lista, los repasados arriba (y su grupo)."""
import sys, unicodedata
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8802/t108.html'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
KEY = 'conexiones-biblia-memorizar'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
MOCK = """
window.__say = null;
window.SpeechRecognition = window.webkitSpeechRecognition = class { constructor() { window.__rec = this; }
  start() { setTimeout(() => { if (window.__say != null && this.onresult) this.onresult({ results: [Object.assign([{ transcript: window.__say }], { isFinal: true })] }); }, 60); }
  stop() { setTimeout(() => this.onend && this.onend(), 30); } abort() {} };
"""
def tab(pg, k): pg.locator(f'#tabbar .tab[data-tab="{k}"]').first.click(); pg.wait_for_timeout(600)
def store(pg): return pg.evaluate(f"JSON.parse(localStorage.getItem('{KEY}') || '[]')")
def setup(b, w, h, theme, mock):
    ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme)
    ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); } catch (e) {}")
    ctx.add_init_script(MOCK if mock else "delete window.webkitSpeechRecognition; delete window.SpeechRecognition;")
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
    pg.goto(URL, wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    return ctx, pg
def V(pg, c): return pg.evaluate("(c) => __t.parsePassages(c).blocks[0].v0", c)
def load(pg, arr):
    pg.evaluate(f"(a) => localStorage.setItem('{KEY}', JSON.stringify(a))", arr)
    pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2500); tab(pg, 'mz')
def calm(pg): pg.evaluate("document.getElementById('mzDlg').classList.remove('mz-calm')")
def to_mem(pg):
    pg.locator('#mzUl .mzl-it').first.click(); pg.wait_for_timeout(1500)
    for _ in range(3): pg.evaluate("document.getElementById('mzOn').click()"); pg.wait_for_timeout(250)
    pg.wait_for_timeout(300)
    pg.keyboard.type(pg.evaluate("__t.mz.ws.map((w) => w.c).join('')")); pg.wait_for_timeout(500)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'dark')]:
        n = f'{w}x{h} {theme}'
        # 1. con «En voz alta»: «De memoria» ya no cierra
        ctx, pg = setup(b, w, h, theme, True)
        T = pg.evaluate("__t.mzToday()"); A = V(pg, 'Amós 3:7')
        load(pg, [{'v': A, 'x': 0, 'k': 'rv', 't': 1, 'b': 1, 'd': T, 'r': T - 2, 'f': -1, 'n': 1}])
        to_mem(pg)
        rt, rn = pg.inner_text('#mzRt'), pg.inner_text('#mzRn')
        check(f'{n} De memoria (penúltimo): sin el mensaje de cierre', 'Lo dijiste completo' not in rt and 'Próximo repaso' not in rn and 'Sin errores' in rt, (rt, rn))
        check(f'{n} De memoria: invita a «Siguiente nivel»', 'En voz alta' in rn and pg.is_visible('#mzOn') and not pg.is_visible('#mzOk'), rn)
        it = store(pg)[0]
        check(f'{n} De memoria: el repaso ya cuenta', it['r'] == T and it['b'] == 2, (it['r'], it['b']))
        calm(pg); pg.screenshot(path=f'{OUT}/v108_penultimo_{w}_{theme}.png')
        pg.evaluate("document.getElementById('mzOn').click()"); pg.wait_for_timeout(400)
        full = pg.evaluate("__t.mz.plain")
        pg.evaluate("(t) => { window.__say = t; }", full); pg.click('#mzMic'); pg.wait_for_timeout(400); pg.click('#mzMic'); pg.wait_for_timeout(500)
        pg.click('#mzVozOk'); pg.wait_for_timeout(500)
        rt, rn = pg.inner_text('#mzRt'), pg.inner_text('#mzRn')
        check(f'{n} En voz alta (último): el mensaje de cierre', 'Lo dijiste completo' in rt and rn.startswith('Próximo repaso') and 'Ya lo repasaste' not in rn, (rt, rn))
        it = store(pg)[0]
        check(f'{n} En voz alta: no cuenta dos veces', it['b'] == 2 and it['n'] == 2, (it['b'], it['n']))
        calm(pg); pg.screenshot(path=f'{OUT}/v108_ultimo_voz_{w}_{theme}.png')
        ctx.close()
        # 2. sin reconocimiento de voz: «De memoria» es el último y cierra
        ctx, pg = setup(b, w, h, theme, False)
        load(pg, [{'v': A, 'x': 0, 'k': 'rv', 't': 1, 'b': 1, 'd': T, 'r': T - 2, 'f': -1, 'n': 1}])
        to_mem(pg)
        rt, rn = pg.inner_text('#mzRt'), pg.inner_text('#mzRn')
        check(f'{n} sin voz: De memoria es el último y cierra', 'Lo dijiste completo' in rt and rn.startswith('Próximo repaso') and pg.is_visible('#mzOk'), (rt, rn))
        calm(pg); pg.screenshot(path=f'{OUT}/v108_ultimo_memoria_{w}_{theme}.png')
        # 3. la lista: los repasados arriba; en el grupo, arriba, y el grupo sube
        c = ['Mateo 8:13', 'Salmos 143:8', 'Daniel 12:2', 'Amós 3:7', 'Juan 3:16', 'Romanos 8:28', 'Filipenses 4:13', 'Isaías 41:10']
        v = {x: V(pg, x) for x in c}
        base = {'x': 0, 'k': 'rv', 'b': 0, 'd': T, 'r': -1, 'f': -1, 'n': 0}
        G1 = 'L11 semana'; G2 = 'Otro grupo'
        arr = [dict(base, v=v['Mateo 8:13'], t=100, g=G1, gt=100), dict(base, v=v['Salmos 143:8'], t=101, g=G1, gt=101),
               dict(base, v=v['Daniel 12:2'], t=102, g=G1, gt=102), dict(base, v=v['Amós 3:7'], t=103, g=G1, gt=103, b=1, r=T - 1, n=1, d=T),
               dict(base, v=v['Juan 3:16'], t=9e12, g=G2, gt=9e12),                      # grupo recién agregado, sin repasos
               dict(base, v=v['Romanos 8:28'], t=9.1e12),                                # suelto recién agregado, sin repasos
               dict(base, v=v['Filipenses 4:13'], t=50, b=1, r=T - 3, n=1, d=T + 1),     # suelto repasado antes
               dict(base, v=v['Isaías 41:10'], t=51, f=T, d=T)]                           # suelto, falló hoy: también es un intento
        load(pg, arr)
        order = pg.evaluate("[...document.querySelectorAll('#mzUl > li')].map((li) => li.classList.contains('mzg') ? 'G:' + li.dataset.g : (li.querySelector('.mzl-c, b, h3') || li).innerText.split('\\n')[0])")
        print(order)
        def idx(s): return next(i for i, o in enumerate(order) if s in o)
        check(f'{n} lista: el que falló hoy, arriba de todo', idx('Isaías 41:10') == 0, order)
        check(f'{n} lista: el grupo con repaso sube arriba de los demás', idx('G:' + G1) == 1 and idx('Filipenses') > idx('G:' + G1) and idx('Filipenses') < idx('G:' + G2) and idx('Filipenses') < idx('Romanos'), order)
        check(f'{n} lista: dentro del grupo, el repasado arriba y los demás en su orden', idx('Amós 3:7') == 2 and idx('Mateo') == 3 and idx('Salmos 143') == 4 and idx('Daniel') == 5, order)
        check(f'{n} lista: los que no tienen repaso, como antes (lo más nuevo arriba)', idx('Romanos') < idx('G:' + G2), order)
        pg.screenshot(path=f'{OUT}/v108_lista_{w}_{theme}.png')
        ctx.close()
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
