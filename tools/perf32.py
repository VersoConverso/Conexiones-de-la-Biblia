"""Cuánto tarda la vista con textos en pasajes grandes, con el procesador frenado 4× (como un teléfono)."""
from playwright.sync_api import sync_playwright
import sys; sys.path.insert(0, '.'); from fontpeek import ctx, wait
BASE = 'http://127.0.0.1:8765/index.html'
QS = sys.argv[1:] or ['Juan 3', 'Lucas 1', 'Salmos 119', 'Génesis 1-12']
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    c = ctx(b, viewport={'width': 412, 'height': 860}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = c.new_page(); pg.goto(BASE + '#juan-3:16'); wait(pg)
    cdp = c.new_cdp_session(pg); cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
    for q in QS:
        for view in ('chips', 'txt'):
            r = pg.evaluate("""async ([q, view]) => {
              const inp = document.getElementById('jump'); inp.value = q;
              const t0 = performance.now();
              document.getElementById('jumpGo').click();
              await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
              if (view === 'txt' && document.querySelector('#listBody .ls-grp:not(.lv)')) {   /* pasar a la vista con textos */
                document.getElementById('lsView').click();
                await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
              }
              const t1 = performance.now();
              return [document.querySelectorAll('#listBody .lv-row').length, document.querySelectorAll('#listBody .ls-go').length,
                      document.querySelectorAll('#listBody *').length, Math.round(t1 - t0)];
            }""", [q, view])
            print(f'{q:14s} {view:5s} filas {r[0]:5d} fichas {r[1]:5d} nodos {r[2]:6d}  {r[3]:5d} ms')
    b.close()
