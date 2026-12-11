"""v113: pellizcar cambia el tamaño de letra (Lectura y Estudio), sin cambiar de modo, sin acercar la página; deslizar sigue."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h113 import *
FS = "[document.documentElement.dataset.tam || 'm', localStorage.getItem('conexiones-biblia-tamano'), document.body.classList.contains('rd-on'), visualViewport.scale]"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for (w, h, theme) in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'dark')]:
        ctx, pg, cdp = setup(b, w, h, theme); n = f'{w} {theme}'; S = f'{w}_{theme}'; mob = w <= 640
        def go(q):
            ev(pg, "scrollTo(0, 0)"); pg.locator('#jump').click(); pg.locator('#jump').fill(q); pg.keyboard.press('Enter'); pg.wait_for_timeout(1800)
        go('Mateo 16')
        check(f'{n} Lectura, letra Normal', ev(pg, FS)[:3] == ['m', None, True], ev(pg, FS))
        if mob:
            cx, cy = w / 2, h / 2
            def pinch(d0, d1, steps=10):
                pts = lambda d: [{'x': cx - d / 2, 'y': cy, 'id': 0}, {'x': cx + d / 2, 'y': cy, 'id': 1}]
                cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': pts(d0)})
                for i in range(1, steps + 1):
                    cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': pts(d0 + (d1 - d0) * i / steps)}); pg.wait_for_timeout(20)
                cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); pg.wait_for_timeout(700)
            def anchor():
                return ev(pg, f"(() => {{ for (const dy of [0, -12, 12, -24, 24]) for (const x of [{cx}, innerWidth / 2, 40]) {{ const t = document.elementFromPoint(x, {cy} + dy); const a = t && t.closest('.rd-v[data-v], .ls-grp[data-v], .sr-row'); if (a) {{ const r = a.getBoundingClientRect(); return [a.dataset.v || '', Math.round(r.top), Math.round(r.bottom)]; }} }} return null; }})()")
            scroll(pg, 600)
            a0 = anchor(); fs0 = ev(pg, "getComputedStyle(document.querySelector('#listBody .rd-v')).fontSize")
            pinch(80, 150)
            st = ev(pg, FS); a1 = anchor(); fs1 = ev(pg, "getComputedStyle(document.querySelector('#listBody .rd-v')).fontSize")
            check(f'{n} separar: Grande, guardada, sigue en Lectura, sin acercar', st == ['l', 'l', True, 1], [st, fs0, fs1])
            check(f'{n} separar: el versículo entre los dedos sigue ahí', a0 and a1 and a0[0] == a1[0] and a1[1] <= cy + 12 and a1[2] >= cy - 12, [a0, a1])
            check(f'{n} toast', 'Grande' in ev(pg, "(document.querySelector('.toast, #toast') || {}).textContent || ''"), ev(pg, "(document.querySelector('.toast, #toast') || {}).textContent || ''"))
            pg.screenshot(path=f'{OUT}/v113p_lectura_grande_{S}.png')
            pinch(60, 240)              # sigue: Muy grande y ya no más
            st = ev(pg, FS); check(f'{n} separar mucho: Muy grande (tope)', st[0] == 'xl' and st[2], st)
            pg.screenshot(path=f'{OUT}/v113p_lectura_tope_{S}.png')
            cf = ev(pg, "document.querySelector('#cfgSize input:checked').value")
            check(f'{n} configuración marca Muy grande', cf == 'xl', cf)
            pinch(240, 60)              # varios pasos hacia abajo
            st = ev(pg, FS); check(f'{n} juntar mucho: más pequeña, sigue en Lectura', st[0] in ('m', 's') and st[2] and st[3] == 1, st)
            pinch(240, 40)
            st = ev(pg, FS); check(f'{n} juntar al tope: Pequeña', st[0] == 's' and st[1] == 's', st)
            pg.screenshot(path=f'{OUT}/v113p_lectura_pequena_{S}.png')
            # en Estudio también
            ev(pg, "document.getElementById('rdcMode').click()"); pg.wait_for_timeout(1800)
            pinch(80, 150)
            st = ev(pg, FS); check(f'{n} Estudio: separar = Normal, sigue en Estudio', st[0] == 'm' and not st[2] and st[3] == 1, st)
            pg.screenshot(path=f'{OUT}/v113p_estudio_{S}.png')
            ev(pg, "document.getElementById('rdcMode').click()"); pg.wait_for_timeout(1800)
            c0 = ev(pg, CHAP); swipe(cdp, pg, w * 0.8, h * 0.5, w * 0.15, h * 0.5); pg.wait_for_timeout(1500)
            check(f'{n} deslizar (un dedo) sigue cambiando de capítulo', ev(pg, CHAP) != c0, [c0, ev(pg, CHAP)])
            # se recuerda al volver a abrir
            pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2000)
            check(f'{n} al volver a abrir, la misma letra', ev(pg, FS)[0] == 'm', ev(pg, FS))
        else:
            check(f'{n} sin pantalla táctil: la configuración sigue igual', ev(pg, "document.querySelectorAll('#cfgSize input').length") == 4)
            pg.screenshot(path=f'{OUT}/v113p_lectura_{S}.png')
        ctx.close()
    b.close()
print('FALLAS:', errs)
