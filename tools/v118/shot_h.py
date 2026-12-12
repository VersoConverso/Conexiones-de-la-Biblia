"""v113 parte Haiku: comprueba 1 (Pasajes), 8 (franja más alta, +2 pt, sans serif) y 9 (placeholder); capturas en 390, 320 y 1280."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h113 import *
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for (w, h, theme) in [(390, 844, 'light'), (320, 640, 'dark'), (1280, 800, 'dark')]:
        ctx, pg, cdp = setup(b, w, h, theme)
        tag = f'{w} {theme}'
        ph = ev(pg, "document.getElementById('jump').placeholder")
        check(f'{tag} placeholder', ph == 'Cita, palabra o Strong', ph)
        menu = ev(pg, "[...document.querySelectorAll('#mzPM [role=menuitem]')].map(e => e.textContent)")
        check(f'{tag} menú Memorizar', 'Pasajes' in menu and not any('(s)' in m for m in menu), menu)
        ttl = ev(pg, "document.getElementById('mzPDTitle').textContent")
        check(f'{tag} título Agregar pasajes', ttl == 'Agregar pasajes', ttl)
        ev(pg, "document.getElementById('rdChap').hidden = false")
        pg.wait_for_timeout(300)
        r = rect(pg, '#rdChap')
        hgt = r[3] - r[1] if r else None
        check(f'{tag} franja 64 px (v116)', hgt is not None and 63 <= hgt <= 65, hgt)
        fs = ev(pg, "(() => { const s = getComputedStyle(document.getElementById('rdcL')); return [s.fontSize, s.fontFamily]; })()")
        check(f'{tag} letra 20 px sans (v117)', fs[0] == '20px' and 'Literata' not in fs[1], fs)
        pg.wait_for_timeout(200)
        pg.screenshot(path=f'{OUT}/h_lectura_{w}_{theme}.png')
        ev(pg, "document.getElementById('rdChap').hidden = true")
        ev(pg, "document.getElementById('mzPM').hidden = false")
        pg.wait_for_timeout(200)
        pg.screenshot(path=f'{OUT}/h_menu_{w}_{theme}.png')
        ctx.close()
    b.close()
print('FALLAS:', errs)
