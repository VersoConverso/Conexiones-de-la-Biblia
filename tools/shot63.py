"""v63: con la nota o «En tu estudio» a la vista, un título marca dónde empiezan las conexiones (desplegadas); cada una
tiene una × para ocultarla, y sin ninguna de las dos el título se va."""
import sys, os, json
sys.path.insert(0, '.')
from fontpeek import ctx
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots63/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:400] if info != '' else ''))
    if not cond: fails.append(name)
G = "#listBody .ls-grp[data-v='%d']"
ROW = """(v) => { const g = document.querySelector('#listBody .ls-grp[data-v="' + v + '"]'), h = g.querySelector(':scope > .lv-head'), cl = g.querySelector(':scope > .lv-clab');
  return { after: [...g.children].slice([...g.children].indexOf(h) + 1).map((e) => e.className.split(' ')[0]),
    lab: cl ? cl.textContent : null, labVis: !!cl && getComputedStyle(cl).display !== 'none' && cl.getBoundingClientRect().height > 0,
    ntx: h.querySelector('.lv-nb').getAttribute('aria-expanded'), stx: h.querySelector('.lv-sb').getAttribute('aria-expanded'), closed: g.classList.contains('closed'),
    xs: [...g.querySelectorAll(':scope > .lv-ntp .lv-px, :scope > .lv-stp .lv-px')].map((x) => x.getAttribute('aria-label')) }; }"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    c = ctx(b, ver='bes', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    c.add_init_script("try { if (!sessionStorage.getItem('i')) { sessionStorage.setItem('i', 1); localStorage.setItem('conexiones-biblia-modo', 'estudio'); } } catch (e) {}")
    p = c.new_page(); watch(p)
    p.goto(base + '#juan-7'); p.wait_for_selector('#listBody .ls-grp .lv-vt', timeout=60000); p.wait_for_timeout(1200)
    v = p.evaluate("() => +document.querySelector('#listBody .ls-grp[data-v]').dataset.v")
    st = [{'id': 'est00002', 't': 2, 'ti': 'El título de un estudio 2', 'de': '', 'it': [{'v': v - 200, 'x': 0, 'n': ''}, {'v': v - 100, 'x': 0, 'n': ''}, {'v': v, 'x': 0, 'n': ''}, {'v': v + 50, 'x': 0, 'n': ''}]}]
    nt = {str(v): {'c': '', 'n': 'Otra nota de prueba de Juan 7:1', 't': 1}, str(v + 1): {'c': 'verde', 'n': 'Nota de Juan 7:2', 't': 1}}
    p.evaluate("([s, n]) => { localStorage.setItem('conexiones-biblia-estudios', s); localStorage.setItem('conexiones-biblia-notas', n); }", [json.dumps(st), json.dumps(nt)])
    p.reload(); p.wait_for_selector('#listBody .ls-grp .lv-vt', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(1500)
    g = G % v
    r = p.evaluate(ROW, v)
    check('sin nota ni estudios a la vista: no hay título de conexiones', r['after'] == ['ls-box'] and r['lab'] is None, r)
    p.click(g + ' .lv-nb'); p.wait_for_timeout(300)
    r = p.evaluate(ROW, v)
    check('con la nota a la vista: «Conexiones de Juan 7:1» justo antes de sus conexiones, y la nota con su ×', r['after'] == ['lv-ntp', 'lv-clab', 'ls-box'] and r['lab'] == 'Conexiones de Juan 7:1' and r['labVis'] and r['xs'] == ['Ocultar la nota'], r)
    p.click(g + ' .lv-sb'); p.wait_for_timeout(300)
    r = p.evaluate(ROW, v)
    check('con la nota y «En tu estudio»: un solo título, después de los dos, y cada uno con su ×', r['after'] == ['lv-ntp', 'lv-stp', 'lv-clab', 'ls-box'] and r['xs'] == ['Ocultar la nota', 'Ocultar en qué estudios está'], r)
    p.evaluate("(q) => window.scrollTo(0, document.querySelector(q).getBoundingClientRect().top + scrollY - 70)", g); p.wait_for_timeout(300)
    p.screenshot(path=OUT + 'titulo.png')
    # la × está a la derecha
    pos = p.evaluate("""(q) => { const g = document.querySelector(q), x1 = g.querySelector('.lv-ntp .lv-px').getBoundingClientRect(), nb = g.querySelector('.lv-ntp .lv-nbox').getBoundingClientRect(),
      x2 = g.querySelector('.lv-stp .lv-px').getBoundingClientRect(), st = g.querySelector('.lv-stp').getBoundingClientRect();
      return [Math.round(nb.right - x1.right), Math.round(st.right - x2.right), x1.width >= 28, x2.height >= 28]; }""", g)
    check('las × quedan a la derecha (de la nota y de «En tu estudio»), alineadas, y se pueden tocar', 0 <= pos[0] <= 6 and pos[0] == pos[1] and pos[2] and pos[3], pos)
    # contraer: el título se oculta con las conexiones
    p.click(g + ' > .lv-head .ls-tog'); p.wait_for_timeout(300)
    r = p.evaluate(ROW, v)
    check('con las conexiones contraídas, el título no se ve', r['closed'] and not r['labVis'], r)
    p.click(g + ' > .lv-head .ls-tog'); p.wait_for_timeout(300)
    check('…y al desplegarlas, vuelve', p.evaluate(ROW, v)['labVis'])
    # la × de la nota
    p.click(g + ' .lv-ntp .lv-px'); p.wait_for_timeout(300)
    r = p.evaluate(ROW, v)
    foc = p.evaluate("() => document.activeElement && document.activeElement.classList.contains('lv-nb')")
    check('la × de la nota la oculta (como el lápiz), y el título sigue por «En tu estudio»', r['after'] == ['lv-stp', 'lv-clab', 'ls-box'] and r['ntx'] == 'false' and foc, [r, foc])
    # la × de «En tu estudio»: ya ninguna, sin título
    p.click(g + ' .lv-stp .lv-px'); p.wait_for_timeout(300)
    r = p.evaluate(ROW, v)
    check('la × de «En tu estudio» lo oculta; sin las dos, ya no hay título', r['after'] == ['ls-box'] and r['stx'] == 'false' and r['lab'] is None, r)
    # con «Griego» solo: sin título (solo con nota o estudios)
    p.click(g + ' > .lv-head .og-btn'); p.wait_for_timeout(700)
    r = p.evaluate(ROW, v)
    check('con solo «Griego» abierto, no hay título', r['after'] == ['og', 'ls-box'], r)
    p.click(g + ' .lv-nb'); p.wait_for_timeout(300)
    r = p.evaluate(ROW, v)
    check('nota y «Griego»: la nota, las palabras y el título justo antes de las conexiones', r['after'] == ['lv-ntp', 'og', 'lv-clab', 'ls-box'], r)
    # cada versículo, el suyo
    p.click((G % (v + 1)) + ' .lv-nb'); p.wait_for_timeout(300)
    r2 = p.evaluate(ROW, v + 1)
    check('Juan 7:2 tiene su propio título', r2['lab'] == 'Conexiones de Juan 7:2' and r2['after'][-2:] == ['lv-clab', 'ls-box'], r2)
    c.close()
    check('sin errores en la consola', not errs, errs[:3])
    b.close()
print('FALLAS:', len(fails), fails)
