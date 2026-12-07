"""v26: en el teléfono el texto expandido sigue por debajo de la cita; «Ver textos completos» en el menú ⋮."""
from playwright.sync_api import sync_playwright
import sys; sys.path.insert(0, '.')
from fontpeek import ctx, wait, estudio, set_size
BASE = 'http://127.0.0.1:8765/index.html'
SH = '../shots28/'
fails, errs = [], []
def check(c, m):
    print(('OK   ' if c else 'FAIL ') + m)
    if not c: fails.append(m)

# geometría de una fila: líneas del texto (por su posición vertical), cita y fila
GEO = """(li) => {
  const t = li.querySelector('.lv-txt'), ref = li.querySelector('.lv-ref').getBoundingClientRect(), row = li.getBoundingClientRect();
  const rg = document.createRange(); rg.selectNodeContents(t);
  const lines = new Map();
  const rs = [...rg.getClientRects()], hmax = Math.max(...rs.map(r => r.height));
  for (const r of rs) { if (r.width < 1 || r.height < hmax * 0.75) continue;   /* sin los números de versículo elevados */ const k = Math.round(r.top); const o = lines.get(k); if (o) { o.l = Math.min(o.l, r.left); o.r = Math.max(o.r, r.right); } else lines.set(k, { t: r.top, b: r.bottom, l: r.left, r: r.right }); }
  return { lines: [...lines.values()].sort((a, b) => a.t - b.t), ref: { l: ref.left, r: ref.right, b: ref.bottom }, row: { l: row.left, r: row.right }, txt: t.getBoundingClientRect().left };
}"""
ROW = "(go) => [...document.querySelectorAll('#listBody .lv-row')].find(r => r.querySelector('a.lv-go').dataset.go === go)"
STATE = """() => { const rows = [...document.querySelectorAll('#listBody .lv-row')];
  return { n: rows.length, trunc: rows.filter(r => r.classList.contains('trunc')).length,
    open: rows.filter(r => r.classList.contains('open')).length,
    openNoTrunc: rows.filter(r => r.classList.contains('open') && !r.classList.contains('trunc')).length,
    btnOk: rows.every(r => { const e = r.querySelector('.lv-exp'); return e.hidden === !r.classList.contains('trunc') && e.getAttribute('aria-expanded') === String(r.classList.contains('open')); }) }; }"""
MENU = "() => { const b = document.getElementById('lsFull'); return [!b.hidden && getComputedStyle(b).display !== 'none', b.querySelector('span').textContent]; }"

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])

    # ---------- teléfono: el texto expandido sigue por debajo de la cita ----------
    for tam in ('m', 'xl'):
        c = ctx(b, viewport={'width': 360, 'height': 780}, device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(BASE); estudio(pg)
        pg.evaluate(f"localStorage.setItem('conexiones-biblia-tamano', '{tam}')")
        pg.goto(BASE + '#1-juan-4:1'); pg.reload(); wait(pg)
        col = pg.evaluate("[...document.querySelectorAll('#listBody .lv-row')].map(li => Math.round(li.querySelector('.lv-txt').getBoundingClientRect().left - li.querySelector('a.lv-go').getBoundingClientRect().left))")
        exp = round((70 * (1.16 if tam == 'xl' else 1)) + 10)
        check(len(set(col)) == 1 and abs(col[0] - exp) <= 1, f'[{tam}] contraídas: el texto sigue en su columna, a {col[0]} px (esperado {exp})')
        gut = pg.evaluate("[...document.querySelectorAll('#listBody .lv-row.trunc')].every(li => li.getBoundingClientRect().right - li.querySelector('.lv-txt').getBoundingClientRect().right > 30)")
        check(gut, f'[{tam}] contraídas con ⌄: el texto deja lugar al botón')
        g0 = pg.evaluate(f"(() => {{ const li = ({ROW})('Apocalipsis 2:2'); return ({GEO})(li); }})()")
        pg.evaluate(f"({ROW})('Apocalipsis 2:2').querySelector('.lv-exp').click()"); pg.wait_for_timeout(200)
        g1 = pg.evaluate(f"(() => {{ const li = ({ROW})('Apocalipsis 2:2'); return ({GEO})(li); }})()")
        L = g1['lines']
        beside = [ln for ln in L if ln['t'] < g1['ref']['b']]
        under = [ln for ln in L if ln['t'] >= g1['ref']['b']]
        check(len(beside) == 3 and all(abs(ln['l'] - g0['txt']) < 1.5 for ln in beside), f'[{tam}] expandida: las 3 primeras líneas siguen junto a la cita ({len(beside)})')
        check(len(under) >= 1 and all(abs(ln['l'] - g1['ref']['l']) < 1.5 for ln in under), f'[{tam}] expandida: {len(under)} líneas siguen por debajo de la cita, desde el borde izquierdo')
        check(all(ln['r'] <= g1['row']['r'] - 1 for ln in L) and L[-1]['r'] <= g1['row']['r'] - 30, f'[{tam}] la última línea deja lugar a ⌃ ({round(g1["row"]["r"] - L[-1]["r"])} px)')
        n_old = len(g0['lines']); n_new = len(L)
        print(f'      Ap 2:2 [{tam}]: {n_new} líneas expandida (antes de este cambio ocupaba más; contraída tiene {n_old} líneas medidas)')
        pg.evaluate(f"({ROW})('Apocalipsis 2:2').scrollIntoView({{block: 'center'}})"); pg.wait_for_timeout(150)
        pg.screenshot(path=SH + f'v26_{tam}_open.png')
        # tocar el texto por debajo de la cita abre esa referencia
        pt = pg.evaluate(f"(() => {{ const li = ({ROW})('Apocalipsis 2:2'), g = ({GEO})(li), ln = g.lines[g.lines.length - 1]; return [g.ref.l + 20, (ln.t + ln.b) / 2]; }})()")
        pg.mouse.click(pt[0], pt[1]); pg.wait_for_timeout(400)
        check(pg.evaluate("document.getElementById('rdSheet').open") and pg.inner_text('#rdsTitle') == 'Apocalipsis 2:2', f'[{tam}] v56: tocar el texto bajo la cita abre la hoja de Apocalipsis 2:2')
        pg.click('#rdsStudy'); pg.wait_for_timeout(500)
        check('apocalipsis-2:2' in pg.url, f'[{tam}] …y «Ver sus conexiones» abre Apocalipsis 2:2 ({pg.url.split("#")[-1]})')
        # el resaltado de la 4.ª línea no se asoma en las filas contraídas
        pg.goto(BASE + '#mateo-5:3-8'); wait(pg)
        peek = pg.evaluate("""(() => { let n = 0;
          for (const t of document.querySelectorAll('#listBody .lv-row:not(.open) .lv-txt')) { const box = t.getBoundingClientRect(), lh = parseFloat(getComputedStyle(t).lineHeight);
            for (const m of t.querySelectorAll('mark')) for (const r of m.getClientRects()) { const top = r.top + parseFloat(getComputedStyle(m).fontSize) * 0.1; if (r.top > box.top + 2.5 * lh && top < box.bottom - 0.05) n++; } }
          return n; })()""")
        check(peek == 0, f'[{tam}] el resaltado de la cuarta línea no se asoma bajo la tercera ({peek})')
        c.close()

    # ---------- «Ver textos completos» ----------
    c = ctx(b, viewport={'width': 360, 'height': 780}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE + '#1-juan-4:1'); wait(pg)
    pg.click('#lsMenuBtn'); pg.wait_for_timeout(150)
    mi = pg.evaluate(MENU)
    check(mi == [True, 'Ver textos completos'], f'menú ⋮ con «Ver textos completos» {mi}')
    pg.screenshot(path=SH + 'v26_menu.png', clip={'x': 0, 'y': 0, 'width': 360, 'height': 560})
    s0 = pg.evaluate(STATE)
    pg.click('#lsFull'); pg.wait_for_timeout(300)
    s1 = pg.evaluate(STATE)
    check(not pg.is_visible('#lsMenu') and s1['trunc'] > 0 and s1['open'] == s1['trunc'] and s1['openNoTrunc'] == 0 and s1['btnOk'], f'todas las filas largas quedan expandidas {s1} (antes {s0})')
    check(pg.evaluate("localStorage.getItem('conexiones-biblia-textos')") is None and pg.evaluate(MENU)[1] == 'Ver textos en 3 líneas', 'la opción cambia a «Ver textos en 3 líneas» (desde v30 no se guarda para la próxima vez)')
    pg.evaluate("document.getElementById('lsTitle').scrollIntoView()"); pg.wait_for_timeout(150)
    pg.screenshot(path=SH + 'v26_full_m.png')
    pg.reload(); wait(pg)
    s2 = pg.evaluate(STATE)
    check(s2['open'] == 0 and s2['trunc'] > 0 and s2['btnOk'], f'al volver a abrir la página, otra vez en 3 líneas {s2}')
    pg.click('#lsMenuBtn'); pg.wait_for_timeout(150); pg.click('#lsFull'); pg.wait_for_timeout(300)
    s2 = pg.evaluate(STATE)
    # desde v30, con los textos completos cada fila larga tiene su ⌃ y el espacio para él en la última línea
    nb = pg.evaluate("[...document.querySelectorAll('#listBody .lv-exp')].filter(e => getComputedStyle(e).display !== 'none' && !e.hidden).length")
    aft = pg.evaluate("[...document.querySelectorAll('#listBody .lv-row.open .lv-txt')].filter(t => getComputedStyle(t, '::after').content !== 'none').length")
    check(s2['open'] == s2['trunc'] > 0 and nb == s2['trunc'] and aft == s2['open'], f'textos completos: cada fila larga con su ⌃ ({nb}, {aft}) {s2}')
    # «Ver las 29»: las filas nuevas también llegan completas
    pg.click('#listBody .lv-more'); pg.wait_for_timeout(500)
    s4 = pg.evaluate(STATE)
    check(s4['n'] > s2['n'] and s4['open'] == s4['trunc'] and s4['btnOk'], f'«Ver las N»: las filas nuevas llegan completas {s4}')
    # cambiar el tamaño de letra no las desarma
    set_size(pg, 'xl'); pg.wait_for_timeout(400)   # v84: en la configuración
    s5 = pg.evaluate(STATE)
    check(s5['open'] == s5['trunc'] > 0 and s5['btnOk'], f'con «Muy grande» siguen completas y el ⌃ está bien {s5}')
    sw = pg.evaluate('document.scrollingElement.scrollWidth')
    check(sw <= 360, f'sin desbordes a 360 px ({sw})')
    pg.evaluate("document.getElementById('lsTitle').scrollIntoView()"); pg.wait_for_timeout(150)
    pg.screenshot(path=SH + 'v26_full_xl.png')
    set_size(pg, 'm'); pg.wait_for_timeout(200)
    # vista compacta: la opción no aparece; el teclado la salta
    pg.goto(BASE + '#juan-3'); wait(pg)
    pg.click('#lsMenuBtn'); pg.wait_for_timeout(150); pg.click('#lsView'); wait(pg)     # vista compacta, desde el menú
    pg.focus('#lsMenuBtn'); pg.keyboard.press('Enter'); pg.wait_for_timeout(150)
    f0 = pg.evaluate('document.activeElement.id'); seq = [f0]
    for _ in range(14): pg.keyboard.press('ArrowDown'); seq.append(pg.evaluate("(document.activeElement.id || document.activeElement.dataset.ver || document.activeElement.dataset.tam || '')"))
    f1 = 'lsView' if 'lsView' in seq and 'lsFull' not in seq else '?'
    check(pg.evaluate(MENU)[0] is False and f0 == 'lsShare' and f1 == 'lsView', f'vista compacta: sin la opción y el teclado la salta ({seq})')
    pg.keyboard.press('Escape')
    pg.goto(BASE + '#1-juan-4:1'); wait(pg)
    pg.focus('#lsMenuBtn'); pg.keyboard.press('Enter'); pg.wait_for_timeout(150)
    for _ in range(14):
        if pg.evaluate('document.activeElement.id') == 'lsFull': break
        pg.keyboard.press('ArrowDown')
    f2 = pg.evaluate('document.activeElement.id')
    pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    s6 = pg.evaluate(STATE)
    check(f2 == 'lsFull' and s6['open'] == 0 and s6['trunc'] > 0 and s6['btnOk'] , f'con teclado: «Ver textos en 3 líneas» vuelve a contraerlas {s6}')
    c.close()

    # ---------- 320 px con «Muy grande» y textos completos ----------
    c = ctx(b, viewport={'width': 320, 'height': 700}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE); estudio(pg)
    pg.evaluate("localStorage.setItem('conexiones-biblia-tamano', 'xl')")
    pg.goto(BASE + '#mateo-24:30'); pg.reload(); wait(pg)
    pg.click('#lsMenuBtn'); pg.wait_for_timeout(150); pg.click('#lsFull'); pg.wait_for_timeout(300)
    s7 = pg.evaluate(STATE); sw = pg.evaluate('document.scrollingElement.scrollWidth')
    ov = pg.evaluate("[...document.querySelectorAll('#listBody a.lv-go, #listBody .lv-txt, #listBody .lv-ref')].filter(e => e.scrollWidth > e.clientWidth + 1).length")
    check(sw <= 320 and ov == 0 and s7['open'] == s7['trunc'] and s7['btnOk'], f'320 px «Muy grande» completos: sin desbordes ({sw}, {ov}) {s7}')
    pg.evaluate("document.getElementById('lsTitle').scrollIntoView()"); pg.wait_for_timeout(150)
    pg.screenshot(path=SH + 'v26_320_full_xl.png')
    c.close()

    # ---------- computadora: sin cambio de acomodo (el texto no pasa bajo la cita) ----------
    c = ctx(b, viewport={'width': 1280, 'height': 860})
    pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE + '#1-tesalonicenses-4:16'); wait(pg)
    go = pg.evaluate("document.querySelector('#listBody .lv-row.trunc a.lv-go').dataset.go")
    pg.evaluate(f"({ROW})('{go}').querySelector('.lv-exp').click()"); pg.wait_for_timeout(150)
    g = pg.evaluate(f"(() => {{ const li = ({ROW})('{go}'); return ({GEO})(li); }})()")
    check(len(g['lines']) > 3 and all(ln['l'] >= g['txt'] - 1.5 and ln['l'] > g['ref']['r'] for ln in g['lines']), f'computadora: {go} expandido sigue en su columna ({len(g["lines"])} líneas)')
    check(pg.evaluate("getComputedStyle(document.querySelector('#listBody .lv-ref')).float") == 'none', 'computadora: la cita no flota')
    pg.click('#lsMenuBtn'); pg.wait_for_timeout(100); pg.click('#lsFull'); pg.wait_for_timeout(300)
    s8 = pg.evaluate(STATE)
    check(s8['open'] == s8['trunc'] > 0 and s8['btnOk'], f'computadora: «Ver textos completos» {s8}')
    pg.screenshot(path=SH + 'v26_desk_full.png', clip={'x': 0, 'y': 0, 'width': 1280, 'height': 860})
    c.close()
    b.close()
print('errores de página:', errs or 'ninguno')
print('FALLAS:', len(fails))
