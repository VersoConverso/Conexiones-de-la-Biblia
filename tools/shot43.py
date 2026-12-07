"""v43: los botones del final de la lectura se ven completos con cualquier tamaño de letra y en pantallas angostas
(sin «…», sin salirse, a lo más dos renglones por botón y nunca un número solo en un renglón)."""
import sys, re
sys.path.insert(0, '.')
from fontpeek import ctx
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots43/'
import os; os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:300] if info else ''))
    if not cond: fails.append(name)
GEO = """() => [...document.querySelectorAll('.rd-nav .btn')].map(b => { const r = b.getBoundingClientRect(), cs = getComputedStyle(b);
  const lines = Math.round((b.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom)) / parseFloat(cs.lineHeight));
  const rg = document.createRange(); rg.selectNodeContents(b); const rects = [...rg.getClientRects()].filter(x => x.width > 0);
  const tops = [...new Set(rects.map(x => Math.round(x.top)))];
  const lt = []; for (const t of rects.map(x => x.top).sort((a, c) => a - c)) if (!lt.length || t - lt[lt.length - 1] > 3) lt.push(t);
  return { t: b.textContent, w: Math.round(r.width), left: Math.round(r.left), right: Math.round(r.right), lines: lt.length, fit: b.scrollWidth <= b.clientWidth + 1 && rects.every(x => x.right <= r.right + 0.5 && x.left >= r.left - 0.5),
    fs: parseFloat(cs.fontSize), ell: cs.textOverflow }; })"""
CASES = [('#eclesiastes-12', ['← Capítulo 11', 'Cantares 1 →']), ('#1-tesalonicenses-2', ['← Capítulo 1', 'Capítulo 3 →']),
         ('#colosenses-4', ['← Capítulo 3', '1 Tesalonicenses 1 →']), ('#josue-1', ['← Deuteronomio 34', 'Capítulo 2 →']),
         ('#salmos-23', ['← Salmo 22', 'Salmo 24 →']), ('#genesis-1', ['Capítulo 2 →']), ('#apocalipsis-22', ['← Capítulo 21']),
         ('#abdias', ['← Amós 9', 'Jonás 1 →']), ('#1-tesalonicenses-2:1', ['Leer todo el capítulo']), ('#salmos-23:1', ['Leer todo el salmo']),
         ('#judas-3', ['Leer todo el libro'])]
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    for w in (320, 360, 412):
        for tam in ('s', 'm', 'l', 'xl'):
            c = ctx(b, viewport={'width': w, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True)
            c.add_init_script("try { localStorage.setItem('conexiones-biblia-modo', 'lectura'); localStorage.setItem('conexiones-biblia-tamano', '%s'); } catch (e) {}" % tam)
            p = c.new_page(); p.on('pageerror', lambda e: errs.append(str(e)))
            bad = []
            for h, exp in CASES:
                p.goto(base + h); p.wait_for_selector('#listBody .rd-nav .btn', timeout=60000); p.wait_for_timeout(250)
                g = p.evaluate(GEO)
                txt = [x['t'] for x in g]
                if len(txt) != len(exp): bad.append((h, 'botones', txt)); continue   # v44: el texto depende de lo que quepa (lo revisa shot44)
                for x in g:
                    if not x['fit'] or x['lines'] > 2: bad.append((h, x))   # v44: «…» queda solo como respaldo; el texto cabe
                    if x['lines'] > 1: bad.append((h, 'en dos renglones', x))
                if len(g) == 2 and g[0]['left'] != g[1]['left'] and abs(g[0]['w'] - g[1]['w']) > 2: bad.append((h, 'anchos distintos', g))
                if w == 412 and tam == 'xl' and h in ('#eclesiastes-12', '#1-tesalonicenses-2:1', '#colosenses-4'):
                    p.evaluate("document.querySelector('.rd-nav').scrollIntoView({block: 'center'})"); p.wait_for_timeout(150)
                    p.screenshot(path=OUT + f'{h[1:].replace(":", "_")}_{w}_{tam}.png')
            fs = p.evaluate("parseFloat(getComputedStyle(document.querySelector('.rd-nav .btn')).fontSize)")
            check(f'{w} px, letra «{tam}»: botones completos ({fs:.1f} px)', not bad, bad[:3])
            c.close()
    check('sin errores', not errs, errs[:3])
    b.close()
print('FALLAS:', len(fails), fails)
