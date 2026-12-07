"""v51: notas y marcadores (colores y notas por versículo, «Mis notas y marcadores», copia de seguridad)."""
import sys, json
sys.path.insert(0, '.')
from fontpeek import ctx
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots51/'
import os; os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:300] if info else ''))
    if not cond: fails.append(name)
NOTAS = "() => JSON.parse(localStorage.getItem('conexiones-biblia-notas') || '{}')"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    c = ctx(b, ver='bes', viewport={'width': 412, 'height': 820}, device_scale_factor=2, is_mobile=True, has_touch=True, accept_downloads=True)
    def page(modo):
        p = c.new_page(); p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
        p.add_init_script("try { if (!sessionStorage.getItem('m')) { sessionStorage.setItem('m', 1); localStorage.setItem('conexiones-biblia-modo', '%s'); } } catch (e) {}" % modo)
        return p
    def load(p, h, sel):
        p.goto(base + h); p.wait_for_selector(sel, timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(1300)

    # ----- Lectura: la hoja del versículo -----
    p = page('lectura'); load(p, '#juan-3', '#listBody .rd-v')
    V = p.evaluate("() => +[...document.querySelectorAll('#listBody .rd-v')].find(e => e.querySelector('.rd-n') && e.querySelector('.rd-n').textContent.trim() === '16').dataset.v")
    p.click('#listBody .rd-v[data-v="%d"] .rd-n' % V); p.wait_for_timeout(400)
    st = p.evaluate("""() => { const d = document.getElementById('rdSheet'), r = document.getElementById('rdsMk');
        return [d.open, d.classList.contains('mk-only'), r.querySelectorAll('[data-mk]').length, document.getElementById('rdsMkNone').disabled,
                getComputedStyle(d.querySelector('.rds-acts')).display !== 'none', !document.getElementById('rdsNoteBtn').hidden]; }""")
    check('en Lectura, la hoja del versículo trae los 5 colores (y quitar) y «Escribir una nota»', st == [True, False, 6, True, True, True], st)
    p.screenshot(path=OUT + 'hoja_lectura.png')
    p.click('#rdsMk [data-mk="amarillo"]'); p.wait_for_timeout(250)
    st = p.evaluate("([v]) => { const s = document.querySelector('#listBody .rd-v[data-v=\"' + v + '\"]'); return [s.dataset.mk, getComputedStyle(s).backgroundColor, document.querySelector('#rdsMk [data-mk=\"amarillo\"]').getAttribute('aria-pressed'), document.getElementById('rdsMkNone').disabled]; }", [V])
    n = p.evaluate(NOTAS)
    check('al tocar amarillo: el versículo se tiñe, queda marcado y se guarda', st[0] == 'amarillo' and st[1] not in ('rgba(0, 0, 0, 0)', 'transparent') and st[2] == 'true' and st[3] is False and n.get(str(V), {}).get('c') == 'amarillo', [st, n])
    p.click('#rdsNoteBtn'); p.wait_for_timeout(200)
    check('«Escribir una nota» abre el cuadro, listo para escribir', p.evaluate("() => document.activeElement && document.activeElement.id === 'rdsNote'"))
    p.keyboard.type('Mi nota de prueba'); p.wait_for_timeout(900)
    n = p.evaluate(NOTAS)
    check('la nota se guarda sola', n.get(str(V), {}).get('n') == 'Mi nota de prueba' and p.inner_text('#rdsNoteSt') == 'Nota guardada ✓', n)
    p.click('#rdsClose'); p.wait_for_timeout(300)
    st = p.evaluate("([v]) => { const a = document.querySelector('#listBody .rd-v[data-v=\"' + v + '\"] .rd-nt'); return a ? [a.textContent, !!a.querySelector('svg'), a.getAttribute('aria-label')] : null; }", [V])
    check('en el texto queda el ícono de la nota después del versículo (v78: antes ✎)', st == ['', True, 'Tu nota en Juan 3:16'], st)
    p.screenshot(path=OUT + 'lectura_marcado.png')
    p.click('#listBody .rd-v[data-v="%d"] .rd-nt' % V); p.wait_for_timeout(400)
    st = p.evaluate("([v]) => [document.getElementById('rdSheet').open, (document.querySelector('.rd-ntp[data-v=\"' + v + '\"] .lv-nt') || {}).textContent]", [V])
    check('v67: al tocar ✎ se ve la nota debajo del versículo (sin la hoja)', st == [False, 'Mi nota de prueba'], st)
    p.click('#listBody .rd-ntp .rd-note'); p.wait_for_timeout(400)
    st = p.evaluate("() => [document.getElementById('rdSheet').open, document.getElementById('rdsNote').value, document.activeElement && document.activeElement.id]")
    check('al tocar la nota se abre la hoja con la nota, para editarla', st == [True, 'Mi nota de prueba', 'rdsNote'], st)
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    p.close()

    # ----- Estudio: el marcador junto a la cita -----
    p = page('estudio'); load(p, '#juan-3:16', '#listBody .ls-grp .ls-vt')
    H = "([v]) => document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"] > .lv-head')"
    st = p.evaluate("""([v]) => { const h = document.querySelector('#listBody .ls-grp[data-v="' + v + '"] > .lv-head'), nb = h.querySelector('.lv-nb');
        return [h.dataset.mk, !nb.hidden, getComputedStyle(h.querySelector('.lv-vt')).backgroundColor]; }""", [V])
    check('v58: en Estudio: el versículo teñido y el lápiz de su nota', st[0] == 'amarillo' and st[1] and st[2] not in ('rgba(0, 0, 0, 0)',), st)
    p.click('#listBody .ls-grp[data-v="%d"] .lv-nb' % V); p.wait_for_timeout(300)
    st = p.evaluate("([v]) => (document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"] > .lv-ntp .lv-nt') || {}).textContent || null", [V])
    check('…que muestra la nota debajo del versículo', st == 'Mi nota de prueba', st)
    p.screenshot(path=OUT + 'estudio_marcado.png')
    p.click('#listBody .ls-grp[data-v="%d"] .lv-mk' % V); p.wait_for_timeout(400)
    st = p.evaluate("""() => { const d = document.getElementById('rdSheet');
        return [d.open, d.classList.contains('mk-only'), getComputedStyle(d.querySelector('.rds-acts')).display, getComputedStyle(d.querySelector('.rds-sec')).display, document.getElementById('rdsTitle').textContent,
                document.querySelector('#rdsMk [data-mk="amarillo"]').getAttribute('aria-pressed'), document.getElementById('rdsNote').value]; }""")
    check('v60: el «+» abre solo lo tuyo (colores, nota y estudio), sin acciones ni conexiones', st == [True, True, 'none', 'none', 'Juan 3:16', 'true', 'Mi nota de prueba'], st)
    p.screenshot(path=OUT + 'hoja_estudio.png')
    p.click('#rdsMk [data-mk="verde"]'); p.wait_for_timeout(250)
    check('cambiar a verde', p.evaluate(H + ".dataset.mk", [V]) == 'verde')
    p.click('#rdsMkNone'); p.wait_for_timeout(250)
    st = p.evaluate("([v]) => [document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"] > .lv-head').dataset.mk, JSON.parse(localStorage.getItem('conexiones-biblia-notas'))[v]]", [V])
    check('quitar el color deja la nota', st[0] == 'nota' and st[1]['c'] == '' and st[1]['n'] == 'Mi nota de prueba', st)
    p.fill('#rdsNote', ''); p.wait_for_timeout(900)
    st = p.evaluate("([v]) => { const h = document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"] > .lv-head'); return [h.dataset.mk || '', !!h.parentElement.querySelector(':scope > .lv-ntp'), String(v) in JSON.parse(localStorage.getItem('conexiones-biblia-notas') || '{}'), document.getElementById('rdsNoteSt').textContent]; }", [V])
    check('sin color y sin nota, ya no queda nada guardado', st == ['', False, False, 'Nota borrada'], st)
    p.click('#rdsMk [data-mk="azul"]'); p.wait_for_timeout(200)
    p.fill('#rdsNote', 'Otra nota sobre el amor de Dios'); p.wait_for_timeout(900)
    p.keyboard.press('Escape'); p.wait_for_timeout(300)
    # un punto del color en las referencias: marcar una de sus conexiones y volver
    R = p.evaluate("() => { const a = document.querySelector('#listBody a.lv-go[data-v]'); return [+a.dataset.v, a.dataset.go]; }")
    p.click('#listBody a.lv-go[data-v="%d"]' % R[0]); p.wait_for_timeout(300); p.click('#rdsStudy'); p.wait_for_timeout(1200)   # v56
    p.click('#listBody .ls-grp[data-v="%d"] .lv-mk' % R[0]); p.wait_for_timeout(300)
    p.click('#rdsMk [data-mk="rosa"]'); p.wait_for_timeout(200); p.keyboard.press('Escape'); p.wait_for_timeout(200)
    p.click('#lsBack'); p.wait_for_timeout(1200)
    st = p.evaluate("""([v]) => { const a = document.querySelector('#listBody a.lv-go[data-v="' + v + '"]'); const af = getComputedStyle(a.querySelector('.lv-rv > span'), '::after');
        return [a.dataset.mk, af.backgroundColor, af.width]; }""", [R[0]])
    check('en las referencias, el versículo marcado lleva un punto de su color (' + R[1] + ')', st[0] == 'rosa' and st[1] == 'rgb(224, 69, 123)' and st[2] == '8px', st)

    # ----- Mis notas y marcadores -----
    p.click('#tabbar .tab[data-tab="mk"]'); p.wait_for_timeout(600)   # (v82: ya no en ⋮)
    L = "() => [...document.querySelectorAll('#mkUl .mkl-it')].map(a => [a.querySelector('b').textContent, a.dataset.mk || '', (a.querySelector('.mkl-nt') || {}).textContent || '', !!a.querySelector('.mkl-t')])"
    st = p.evaluate(L)
    check('«Mis notas y marcadores» (menú ⋮): los dos, en orden bíblico, con texto, color y nota', p.evaluate("() => document.getElementById('mkList').open") and len(st) == 2 and ['Juan 3:16', 'azul', 'Otra nota sobre el amor de Dios', True] in st and p.inner_text('#mkN') == '2 versículos', st)
    p.screenshot(path=OUT + 'mis_notas.png')
    p.click('#mkF [data-f="nota"]'); p.wait_for_timeout(200)
    check('filtro «Con nota»', [x[0] for x in p.evaluate(L)] == ['Juan 3:16'] and p.inner_text('#mkN') == '1 de 2 versículos', p.evaluate(L))
    p.click('#mkF [data-f="rosa"]'); p.wait_for_timeout(200)
    check('filtro por color', [x[1] for x in p.evaluate(L)] == ['rosa'])
    p.click('#mkF [data-f="todos"]'); p.fill('#mkQ', 'amor de dios'); p.wait_for_timeout(200)
    check('buscar en las notas (sin acentos ni mayúsculas)', [x[0] for x in p.evaluate(L)] == ['Juan 3:16'], p.evaluate(L))
    p.fill('#mkQ', ''); p.select_option('#mkSort', 'fecha'); p.wait_for_timeout(200)
    check('«Recientes»: primero el último que marcaste', p.evaluate(L)[0][1] == 'rosa', p.evaluate(L))
    check('v82: sin la copia de seguridad', not p.evaluate("() => !!document.getElementById('mkSave') || !!document.getElementById('mkFile')"))
    p.click('#mkUl .mkl-it[data-mk="azul"]'); p.wait_for_timeout(900)
    check('tocar uno cierra la lista y lleva a él', not p.evaluate("() => document.getElementById('mkList').open") and p.evaluate("() => location.hash") == '#juan-3:16')
    p.close()

    # ----- recuperar la copia en un «teléfono nuevo» -----
    c2 = ctx(b, ver='bes', viewport={'width': 412, 'height': 820}, device_scale_factor=2, is_mobile=True, has_touch=True)
    p = c2.new_page(); p.on('pageerror', lambda e: errs.append(str(e)))
    p.goto(base); p.wait_for_selector('#listBody .rd-v', timeout=60000); p.wait_for_timeout(800)
    check('al abrir, abajo está «Notas y marcadores»', p.locator('#tabbar .tab[data-tab="mk"]').is_visible())
    p.click('#tabbar .tab[data-tab="mk"]'); p.wait_for_timeout(400)
    check('…y abre la lista vacía, con la explicación', 'Todavía no tienes notas' in p.inner_text('#mkUl'))
    c2.close()
    # ----- «Las dos»: el color en las dos columnas, el ✎ en la primera; copiar el texto sin el ✎ -----
    c3 = ctx(b, ver='ambas', viewport={'width': 412, 'height': 820}, device_scale_factor=2, is_mobile=True, has_touch=True)
    c3.add_init_script("try { if (!sessionStorage.getItem('m')) { sessionStorage.setItem('m', 1); localStorage.setItem('conexiones-biblia-modo', 'lectura'); localStorage.setItem('conexiones-biblia-notas', JSON.stringify({ '%d': { c: 'verde', n: 'Nota de prueba', t: 1 } })); } } catch (e) {}" % V)
    c3.grant_permissions(['clipboard-read', 'clipboard-write'], origin='http://127.0.0.1:8765')
    p = c3.new_page(); p.on('pageerror', lambda e: errs.append(str(e)))
    load(p, '#juan-3:16-17', '#listBody .rd-v')
    st = p.evaluate("([v]) => [...document.querySelectorAll('#listBody .rd-v[data-v=\"' + v + '\"]')].map(s => [s.dataset.ver, s.dataset.mk, !!s.querySelector('.rd-nt')]).sort()", [V])
    check('«Las dos» en Lectura: el color en las dos columnas y el ✎ solo en la primera', st == [['bes', 'verde', False], ['rv', 'verde', True]], st)
    p.click('#lsMenuBtn'); p.wait_for_timeout(200); p.click('#lsCopy'); p.wait_for_timeout(400)
    clip = p.evaluate('navigator.clipboard.readText()')
    check('«Copiar el texto» no lleva el ✎', '✎' not in clip and clip.startswith('Juan 3:16-17') and len(clip) > 200, clip[:200])
    p.evaluate("() => localStorage.setItem('conexiones-biblia-modo', 'estudio')"); p.reload()
    p.wait_for_selector('#listBody .ls-grp .lv-vt2', timeout=60000); p.wait_for_timeout(1200)
    st = p.evaluate("([v]) => { const h = document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"] > .lv-head'); h.querySelector('.lv-nb').click(); const n = h.parentElement.querySelector(':scope > .lv-ntp'); return [h.lastElementChild.classList.contains('lv-vt2'), !!n && n.previousElementSibling === h, h.dataset.mk]; }", [V])
    check('v58: «Las dos» en Estudio: la nota se ve debajo de las dos versiones', st == [True, True, 'verde'], st)
    c3.close()
    # ----- la palabra del original resaltada en Lectura no borra el ✎ (Romanos 5:8 lleva ἀγάπη, G26) -----
    c4 = ctx(b, ver='bes', viewport={'width': 412, 'height': 820})
    c4.add_init_script("try { if (!sessionStorage.getItem('m')) { sessionStorage.setItem('m', 1); localStorage.setItem('conexiones-biblia-modo', 'lectura'); localStorage.setItem('conexiones-biblia-notas', JSON.stringify({ '%d': { c: 'rosa', n: 'Amor', t: 1 } })); } } catch (e) {}" % R[0])
    p = c4.new_page(); p.on('pageerror', lambda e: errs.append(str(e)))
    p.goto(base + '#palabra=G26'); p.wait_for_selector('#listBody .rd-v[data-v="%d"] mark.hl' % R[0], timeout=60000); p.wait_for_timeout(500)
    st = p.evaluate("([v]) => { const s = document.querySelector('#listBody .rd-v[data-v=\"' + v + '\"]'); return [s.dataset.mk, !!s.querySelector('.rd-nt'), !!s.querySelector('mark.hl')]; }", [R[0]])
    check('número Strong en Lectura: la palabra resaltada y el ✎ de la nota juntos', st == ['rosa', True, True], st)
    c4.close()
    # ----- dentro de otra página (un marco que no deja descargar): lo dice, en vez de decir que se guardó -----
    c5 = ctx(b, ver='bes', viewport={'width': 412, 'height': 820})
    c5.add_init_script("try { localStorage.setItem('conexiones-biblia-notas', JSON.stringify({ '%d': { c: 'azul', n: 'Nota', t: 1 } })); } catch (e) {}" % V)
    p = c5.new_page(); p.on('pageerror', lambda e: errs.append(str(e)))
    p.route('http://127.0.0.1:8765/marco.html', lambda rt: rt.fulfill(content_type='text/html', body='<!DOCTYPE html><iframe src="index.html" style="width:400px;height:800px;border:0"></iframe>'))
    p.goto('http://127.0.0.1:8765/marco.html')
    fr = p.frame_locator('iframe')
    fr.locator('#listBody .rd-v').first.wait_for(timeout=60000); p.wait_for_timeout(500)
    fr.locator('#tabbar .tab[data-tab="mk"]').click(); fr.locator('#mkUl .mkl-t').first.wait_for(timeout=60000)
    check('al abrir la lista antes de que llegue el texto, el texto aparece después', fr.locator('#mkUl .mkl-it b').first.inner_text() == 'Juan 3:16')
    c5.close()
    check('sin errores en la consola', not errs, errs[:3])
    b.close()
print('FALLAS:', len(fails), fails)
