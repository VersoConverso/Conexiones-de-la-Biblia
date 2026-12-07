"""Barra de opciones: ningún botón recortado en ningún ancho; «Lista» se puede tocar en el celular."""
import os, sys
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8765/index.html'
OUT = '../shots11'
os.makedirs(OUT, exist_ok=True)
fails, errs = [], []


def check(cond, msg):
    print(('OK   ' if cond else 'FAIL ') + msg)
    if not cond:
        fails.append(msg)


MEASURE = """() => [...document.querySelectorAll('.segbtns')].filter(sb => sb.offsetParent).flatMap(sb => {
  const r = sb.getBoundingClientRect();
  return [...sb.querySelectorAll('label')].map(l => { const q = l.getBoundingClientRect();
    return {t: l.textContent, ok: q.left >= r.left - 0.5 && q.right <= r.right + 0.5 && q.right <= document.documentElement.clientWidth + 0.5 && q.left >= -0.5,
            w: Math.round(q.width), vis: Math.round(Math.max(0, Math.min(q.right, r.right) - Math.max(q.left, r.left)))}; }); })"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, mobile in ((320, True), (360, True), (390, True), (412, True), (430, True), (600, True), (641, False), (700, False),
                      (768, False), (900, False), (1024, False), (1180, False), (1440, False)):
        for scale in ((1.0, 1.5) if mobile else (1.0,)):
            kw = dict(viewport={'width': w, 'height': 820})
            if mobile:
                kw.update(device_scale_factor=2, has_touch=True, is_mobile=True)
            ctx = b.new_context(**kw)
            page = ctx.new_page(); page.on('pageerror', lambda e: errs.append(str(e)[:300]))
            page.goto(BASE + ('#isaias-53/lista' if scale == 1.0 else '#pasajes/juan-1:1-5,hechos-5:14'))
            page.wait_for_selector('#listBody details.ls-grp', timeout=60000)
            if scale != 1.0:   # letra más grande del sistema (como el ajuste de tamaño de fuente del celular)
                page.add_style_tag(content=f'.segbtns label {{ font-size: {13 * scale:.1f}px !important; }}')
                page.wait_for_timeout(100)
            m = page.evaluate(MEASURE)
            bad = [f"{x['t']} {x['vis']}/{x['w']}px" for x in m if not x['ok']]
            names = ' '.join(x['t'] for x in m)
            tag = f'{w}px' + (f' letra {int(scale * 100)}%' if scale != 1.0 else '')
            check(not bad and all(w in names for w in ('Pasajes', 'Capítulo')) and 'Mapa' not in names and 'Ranking' not in names, f'{tag}: {len(m)} botones completos' + (f' -> recortados: {bad}' if bad else ''))
            check(not page.evaluate('document.documentElement.scrollWidth > document.documentElement.clientWidth'), f'{tag}: sin desbordamiento horizontal')
            if w in (360, 390) and scale == 1.0:
                page.locator('.toolbar').screenshot(path=f'{OUT}/toolbar_{w}.png')
            ctx.close()

    # tocar «Lista» en un celular de 360 px abre la lista; tocar «Diagrama» regresa
    ctx = b.new_context(viewport={'width': 360, 'height': 780}, device_scale_factor=2, has_touch=True, is_mobile=True, color_scheme='dark')
    page = ctx.new_page(); page.on('pageerror', lambda e: errs.append(str(e)[:300]))
    page.goto(BASE + '#juan-3')
    page.wait_for_selector('#listBody details.ls-grp', timeout=60000)
    check(page.is_visible('#listArea') and page.inner_text('#lsTitle') == 'Juan 3', '360px: #juan-3 abre «Capítulo»')
    page.locator('label[for="vw-pas"]').tap(); page.wait_for_timeout(500)
    check(page.is_checked('#vw-pas') and page.is_visible('#psForm'), '360px: tocar «Pasajes» abre la consulta de pasajes')
    page.locator('label[for="vw-lista"]').tap(); page.wait_for_timeout(500)
    check(page.is_visible('#listArea') and page.inner_text('#lsTitle') == 'Juan 3', '360px: tocar «Capítulo» regresa a Juan 3')
    page.locator('.toolbar').screenshot(path=f'{OUT}/toolbar_360_oscuro.png')
    page.locator('label[for="cm-fuerza"]').tap(); page.wait_for_timeout(300)
    check(page.is_checked('#cm-fuerza'), '360px: «Fuerza» se puede tocar')
    ctx.close()
    b.close()

print('\nerrores de página:', sorted(set(errs)) or 'ninguno')
print('FALLOS:', fails or 'ninguno')
sys.exit(1 if fails else 0)
