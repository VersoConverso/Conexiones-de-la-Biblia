"""v62: la hoja del versículo que se estudia no ofrece lo que ya está a la vista: «Ver sus conexiones» si están desplegadas,
y sus palabras originales si ya están abiertas («Griego»)."""
import sys, os
sys.path.insert(0, '.')
from fontpeek import ctx
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots62/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:400] if info != '' else ''))
    if not cond: fails.append(name)
ST = """() => { const d = document.getElementById('rdSheet'), vis = (q) => { const e = d.querySelector(q); return !!e && !e.hidden && getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().height > 0; };
  return { open: d.open, title: document.getElementById('rdsTitle').textContent, go: vis('#rdsStudy'), words: vis('#rdsWordsSec'), txt: vis('#rdsTxt') }; }"""
G = "#listBody .ls-grp[data-v='%d']"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    c = ctx(b, ver='bes', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    c.add_init_script("try { if (!sessionStorage.getItem('i')) { sessionStorage.setItem('i', 1); localStorage.setItem('conexiones-biblia-modo', 'estudio'); } } catch (e) {}")
    p = c.new_page(); watch(p)
    p.goto(base + '#juan-7'); p.wait_for_selector('#listBody .ls-grp .lv-vt', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(1500)
    v = p.evaluate("() => +document.querySelector('#listBody .ls-grp[data-v]').dataset.v")
    g = G % v
    def tap_verse():
        p.click(g + ' > .lv-head .lv-vt'); p.wait_for_timeout(450)
        return p.evaluate(ST)
    def close():
        p.click('#rdsClose'); p.wait_for_timeout(300)
    opened = p.evaluate("(q) => !document.querySelector(q).classList.contains('closed')", g)
    st = tap_verse()
    check('Juan 7: el versículo con sus conexiones desplegadas: su hoja no ofrece «Ver sus conexiones»', opened and st['open'] and st['title'] == 'Juan 7:1' and not st['go'] and st['words'] and st['txt'], [opened, st])
    p.screenshot(path=OUT + 'desplegado.png')
    close()
    p.click(g + ' > .lv-head .ls-tog'); p.wait_for_timeout(300)
    st = tap_verse()
    check('si se contraen sus conexiones, «Ver sus conexiones» vuelve a aparecer', p.evaluate("(q) => document.querySelector(q).classList.contains('closed')", g) and st['go'], st)
    close()
    p.click(g + ' > .lv-head .ls-tog'); p.wait_for_timeout(300)
    p.click(g + ' > .lv-head .og-btn'); p.wait_for_timeout(800)
    st = tap_verse()
    check('con sus palabras en griego abiertas en la página, la hoja no las repite', p.evaluate("(q) => !!document.querySelector(q + ' > .og')", g) and not st['words'] and not st['go'], st)
    p.screenshot(path=OUT + 'griego_abierto.png')
    close()
    p.click(g + ' > .lv-head .og-btn'); p.wait_for_timeout(400)
    st = tap_verse()
    check('al cerrar «Griego», la hoja vuelve a mostrarlas', st['words'], st)
    close()
    # una conexión (no es el versículo que se estudia): sigue con «Ver sus conexiones» y sus palabras
    p.click(g + ' a.lv-go'); p.wait_for_timeout(450)
    st = p.evaluate(ST)
    check('una conexión sigue con «Ver sus conexiones» y sus palabras', st['open'] and st['go'] and st['words'], st)
    close()
    # Juan 7:1 solo, contraído: tampoco (ya es ese estudio)
    p.fill('#jump', 'Juan 7:1'); p.click('#jumpGo'); p.wait_for_timeout(1500)
    p.click(g + ' > .lv-head .ls-tog'); p.wait_for_timeout(300)
    st = tap_verse()
    check('Juan 7:1 solo, aun contraído: sin «Ver sus conexiones» (ya es su estudio)', not st['go'] and st['words'], st)
    close()
    c.close()
    check('sin errores en la consola', not errs, errs[:3])
    b.close()
print('FALLAS:', len(fails), fails)
