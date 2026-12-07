"""v30: 3 líneas al abrir; ⌃ también con «Ver textos completos»; «Ver las N» / «Ver menos» sin mover la pantalla."""
from playwright.sync_api import sync_playwright
import sys; sys.path.insert(0, '.'); from fontpeek import ctx, wait, estudio
BASE = 'http://127.0.0.1:8765/index.html'
SH = '../shots28/'
fails, errs = [], []
def check(c, m):
    print(('OK   ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
STATE = """() => { const rows = [...document.querySelectorAll('#listBody .lv-row')];
  return { n: rows.length, trunc: rows.filter(r => r.classList.contains('trunc')).length, open: rows.filter(r => r.classList.contains('open')).length,
    arrows: rows.filter(r => { const e = r.querySelector('.lv-exp'); return !e.hidden && getComputedStyle(e).display !== 'none'; }).length,
    spacer: rows.filter(r => r.classList.contains('open') && getComputedStyle(r.querySelector('.lv-txt'), '::after').content !== 'none').length }; }"""
def menu(pg, item): pg.click('#lsMenuBtn'); pg.wait_for_timeout(150); pg.click('#' + item); pg.wait_for_timeout(300)
# la primera fila visible debajo del versículo fijo, su posición en pantalla y el scroll
ANCHOR = """(v) => { const g = document.querySelector('#listBody .ls-grp.lv[data-v="' + v + '"]'), hb = Math.max(0, g.querySelector('.lv-head').getBoundingClientRect().bottom);
  const rows = [...g.querySelectorAll('.lv-row')], i = rows.findIndex(li => li.getBoundingClientRect().bottom > hb + 8);
  return { i, key: rows[i].querySelector('a.lv-go').dataset.go, top: rows[i].getBoundingClientRect().top, y: scrollY, n: rows.length,
           btn: g.querySelector('.lv-more').getBoundingClientRect().top, label: g.querySelector('.lv-more').textContent }; }"""
TOP_OF = """([v, key]) => { const g = document.querySelector('#listBody .ls-grp.lv[data-v="' + v + '"]');
  const a = [...g.querySelectorAll('a.lv-go')].find(a => a.dataset.go === key); return a.closest('li').getBoundingClientRect().top; }"""
def near_button(pg, v, back=260):
    pg.evaluate(f"""(() => {{ const b = document.querySelector('#listBody .ls-grp.lv[data-v="{v}"] .lv-more'); b.scrollIntoView({{block: 'end'}}); scrollBy(0, 40 + document.getElementById('tabbar').offsetHeight); }})()""")   # (v77: encima de la barra de abajo)
    pg.wait_for_timeout(250)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    c = ctx(b, viewport={'width': 412, 'height': 860}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE); estudio(pg)
    pg.evaluate("localStorage.setItem('conexiones-biblia-textos', 'completos')")      # como en un teléfono que ya lo tenía elegido
    pg.goto(BASE + '#filipenses-4:6'); pg.reload(); wait(pg)
    s0 = pg.evaluate(STATE)
    check(s0['open'] == 0 and s0['trunc'] > 0 and pg.evaluate("document.querySelector('#lsFull span').textContent") == 'Ver textos completos'
          and pg.evaluate("localStorage.getItem('conexiones-biblia-textos')") is None, f'al abrir, los textos están en 3 líneas aunque antes se hubieran elegido completos {s0}')
    menu(pg, 'lsFull')
    s1 = pg.evaluate(STATE)
    check(s1['open'] == s1['trunc'] > 0 and s1['arrows'] == s1['trunc'] and s1['spacer'] == s1['open'], f'«Ver textos completos»: todas abiertas y cada una con su ⌃ {s1}')
    k = pg.evaluate("[...document.querySelectorAll('#listBody .lv-row')].findIndex(r => r.classList.contains('open'))")
    pg.locator('#listBody .lv-row').nth(k).locator('.lv-exp').tap(); pg.wait_for_timeout(200)
    s2 = pg.evaluate(STATE)
    one = pg.evaluate(f"document.querySelectorAll('#listBody .lv-row')[{k}].classList.contains('open')")
    check(not one and s2['open'] == s1['open'] - 1, 'con textos completos, el ⌃ contrae solo esa fila a 3 líneas')
    pg.locator('#listBody .lv-row').nth(k).locator('.lv-exp').tap(); pg.wait_for_timeout(200)
    check(pg.evaluate(f"document.querySelectorAll('#listBody .lv-row')[{k}].classList.contains('open')"), 'y el ⌄ la vuelve a abrir')
    pg.evaluate("document.querySelectorAll('#listBody .lv-row')[%d].scrollIntoView({block: 'center'})" % k); pg.wait_for_timeout(200)
    pg.screenshot(path=SH + 'v30_completos_flecha.png')
    pg.reload(); wait(pg)
    check(pg.evaluate(STATE)['open'] == 0, 'al volver a abrir la página, otra vez en 3 líneas')

    # «Ver las N» sin mover la pantalla (3 líneas, orden por votos)
    v = pg.evaluate("document.querySelector('#listBody .ls-grp.lv').dataset.v")
    pg.locator('#listBody .lv-row').nth(2).locator('.lv-exp').tap(); pg.wait_for_timeout(150)     # una fila abierta a mano
    near_button(pg, v)
    a0 = pg.evaluate(ANCHOR, v)
    pg.click(f'#listBody .ls-grp.lv[data-v="{v}"] .lv-more'); pg.wait_for_timeout(400)
    a1 = pg.evaluate(ANCHOR, v)
    t1 = pg.evaluate(TOP_OF, [v, a0['key']])
    check(a1['n'] > 20 and a1['label'] == 'Ver menos' and abs(t1 - a0['top']) < 1.5 and abs(a1['y'] - a0['y']) < 1.5,
          f"«Ver las N»: {a0['n']} → {a1['n']} filas y lo que leías no se movió ({round(a0['top'])} → {round(t1)}, scroll {round(a0['y'])} → {round(a1['y'])})")
    newtop = pg.evaluate(f"""document.querySelectorAll('#listBody .ls-grp.lv[data-v="{v}"] .lv-row')[20].getBoundingClientRect().top""")
    check(newtop >= a0['btn'] - 30, f'las filas nuevas aparecen donde estaba el botón, hacia abajo ({round(newtop)} vs {round(a0["btn"])})')
    check(pg.evaluate("document.querySelectorAll('#listBody .lv-row')[2].classList.contains('open')"), 'la fila que abriste a mano sigue abierta')
    filled = pg.evaluate(f"""[...document.querySelectorAll('#listBody .ls-grp.lv[data-v="{v}"] .lv-txt')].every(t => t.dataset.done && t.textContent.length > 5)""")
    check(filled, 'las filas nuevas ya tienen su texto')
    pg.screenshot(path=SH + 'v30_verlas.png')
    # «Ver menos»: el botón se queda bajo el dedo
    pg.evaluate(f"""document.querySelector('#listBody .ls-grp.lv[data-v="{v}"] .lv-more').scrollIntoView({{block: 'center'}})"""); pg.wait_for_timeout(250)
    b0 = pg.evaluate(f"""document.querySelector('#listBody .ls-grp.lv[data-v="{v}"] .lv-more').getBoundingClientRect().top""")
    pg.click(f'#listBody .ls-grp.lv[data-v="{v}"] .lv-more'); pg.wait_for_timeout(400)
    a2 = pg.evaluate(ANCHOR, v)
    check(a2['n'] == 20 and a2['label'].startswith('Ver las') and abs(a2['btn'] - b0) < 1.5, f"«Ver menos»: vuelve a 20 filas y el botón no se movió ({round(b0)} → {round(a2['btn'])})")
    # con textos completos
    menu(pg, 'lsFull')
    near_button(pg, v)
    a0 = pg.evaluate(ANCHOR, v)
    pg.click(f'#listBody .ls-grp.lv[data-v="{v}"] .lv-more'); pg.wait_for_timeout(400)
    t1 = pg.evaluate(TOP_OF, [v, a0['key']]); s3 = pg.evaluate(STATE)
    check(abs(t1 - a0['top']) < 1.5 and s3['open'] == s3['trunc'] and s3['arrows'] == s3['trunc'], f"textos completos + «Ver las N»: no se movió ({round(a0['top'])} → {round(t1)}) y las nuevas llegan abiertas con su ⌃ {s3}")
    menu(pg, 'lsFull')
    # orden bíblico: las nuevas se intercalan, y aun así lo que leías se queda quieto
    pg.goto(BASE + '#mateo-7:7'); wait(pg)
    pg.select_option('#lsort', 'orden'); pg.wait_for_timeout(500)
    v = pg.evaluate("document.querySelector('#listBody .ls-grp.lv').dataset.v")
    near_button(pg, v)
    a0 = pg.evaluate(ANCHOR, v)
    pg.click(f'#listBody .ls-grp.lv[data-v="{v}"] .lv-more'); pg.wait_for_timeout(400)
    t1 = pg.evaluate(TOP_OF, [v, a0['key']]); a1 = pg.evaluate(ANCHOR, v)
    check(a1['n'] > 20 and abs(t1 - a0['top']) < 1.5, f"orden bíblico: {a1['n']} filas y la fila que leías no se movió ({round(a0['top'])} → {round(t1)})")
    order = pg.evaluate(f"""[...document.querySelectorAll('#listBody .ls-grp.lv[data-v="{v}"] a.lv-go')].map(a => +a.dataset.v)""")
    check(order == sorted(order), 'y todas quedan en orden bíblico')
    sw = pg.evaluate('document.scrollingElement.scrollWidth')
    check(sw <= 412, f'sin desbordes ({sw})')
    c.close()
    c = ctx(b, viewport={'width': 1280, 'height': 860})
    pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE + '#filipenses-4:6'); wait(pg)
    v = pg.evaluate("document.querySelector('#listBody .ls-grp.lv').dataset.v")
    near_button(pg, v)
    a0 = pg.evaluate(ANCHOR, v)
    pg.click(f'#listBody .ls-grp.lv[data-v="{v}"] .lv-more'); pg.wait_for_timeout(400)
    t1 = pg.evaluate(TOP_OF, [v, a0['key']])
    check(abs(t1 - a0['top']) < 1.5, f'computadora: «Ver las N» no mueve la pantalla ({round(a0["top"])} → {round(t1)})')
    c.close()
    b.close()
print('errores de página:', errs or 'ninguno'); print('FALLAS:', len(fails))
