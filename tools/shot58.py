"""v58: junto a «Griego», «+» (agregar) y botones aparte para ver ahí mismo los estudios y la nota; «Escuchar» con ícono
en pantallas angostas; «Eliminar estudio» a la izquierda y «Listo» a la derecha."""
import sys, os, json
sys.path.insert(0, '.')
from fontpeek import ctx
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots58/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:400] if info != '' else ''))
    if not cond: fails.append(name)
V16, V17, V18, V20 = 26136, 26137, 26138, 26140      # Juan 3:16, 17, 18, 20
STUDIES = [{'id': 'prueba1', 't': 2, 'ti': 'Prueba', 'de': '', 'it': [{'v': V16, 'x': 0, 'n': 'Esta es una nota para una cita'}, {'v': V17, 'x': 0, 'n': ''}]},
           {'id': 'serie01', 't': 1, 'ti': 'Serie', 'de': '', 'it': [{'v': V16 - 1, 'x': 2, 'n': ''}]}]
NOTES = {str(V16): {'c': 'amarillo', 'n': 'Mi nota de prueba', 't': 1}, str(V20): {'c': 'verde', 'n': '', 't': 1}}
INIT = "try { if (!sessionStorage.getItem('i')) { sessionStorage.setItem('i', 1); localStorage.setItem('conexiones-biblia-estudios', %s); localStorage.setItem('conexiones-biblia-notas', %s); localStorage.setItem('conexiones-biblia-modo', 'estudio'); } } catch (e) {}" % (json.dumps(json.dumps(STUDIES)), json.dumps(json.dumps(NOTES)))
G = "(v) => document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"]')"
ROW = """(v) => { const g = (%s)(v), h = g.querySelector(':scope > .lv-head'), vis = (q) => { const e = h.querySelector(q); return !!e && !e.hidden && getComputedStyle(e).display !== 'none'; };
  return { plus: vis('.lv-ic > .lv-mk'), st: vis('.lv-ic > .lv-sb'), nt: vis('.lv-ic > .lv-nb'), stx: h.querySelector('.lv-sb').getAttribute('aria-expanded'), ntx: h.querySelector('.lv-nb').getAttribute('aria-expanded'),
    ribbon: !!h.querySelector('.mk-rb'), noteInHead: !!h.querySelector('.lv-note'),
    after: [...g.children].slice([...g.children].indexOf(h) + 1).map((e) => e.className.split(' ')[0]).filter((c) => c !== 'ls-box'),
    note: (g.querySelector(':scope > .lv-ntp .lv-nt') || {}).textContent || null,
    sts: [...g.querySelectorAll(':scope > .lv-stp li')].map((li) => li.textContent) }; }""" % G
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    c = ctx(b, ver='bes', viewport={'width': 360, 'height': 740}, device_scale_factor=2, is_mobile=True, has_touch=True)
    c.add_init_script(INIT)
    p = c.new_page(); watch(p)
    p.goto(base + '#juan-3:16-20'); p.wait_for_selector('#listBody .ls-grp .lv-vt', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(1500)
    r = p.evaluate(ROW, V16)
    check('con nota y en estudios: «+», estudios y nota, sin listón; nada abierto y la nota ya no va dentro del encabezado',
          r['plus'] and r['st'] and r['nt'] and not r['ribbon'] and not r['noteInHead'] and r['after'] == [] and r['stx'] == 'false' and r['ntx'] == 'false', r)
    r17, r18, r20 = p.evaluate(ROW, V17), p.evaluate(ROW, V18), p.evaluate(ROW, V20)
    check('solo en un estudio: «+» y estudios', r17['plus'] and r17['st'] and not r17['nt'], r17)
    check('sin nada: solo «+»', r18['plus'] and not r18['st'] and not r18['nt'], r18)
    check('solo con color: solo «+» (el versículo ya se ve de color)', r20['plus'] and not r20['st'] and not r20['nt'], r20)
    p.evaluate("(v) => window.scrollTo(0, (%s)(v).getBoundingClientRect().top + scrollY - 120)" % G, V16); p.wait_for_timeout(300)
    p.screenshot(path=OUT + 'botones.png')
    hb = p.evaluate("(v) => { const h = (%s)(v).querySelector('.lv-h1'); const r = h.getBoundingClientRect(); return [Math.round(r.height), h.scrollWidth <= h.clientWidth + 1]; }" % G, V16)
    check('el renglón cabe a 360 px (sin desbordarse)', hb[1] and hb[0] < 40, hb)
    # la nota
    p.click('#listBody .ls-grp[data-v="%d"] .lv-nb' % V16); p.wait_for_timeout(300)
    r = p.evaluate(ROW, V16)
    check('el lápiz muestra la nota ahí mismo, debajo del versículo', r['after'] == ['lv-ntp', 'lv-clab'] and r['note'] == 'Mi nota de prueba' and r['ntx'] == 'true' and not p.evaluate("document.getElementById('rdSheet').open"), r)
    p.click('#listBody .ls-grp[data-v="%d"] .lv-ntp .lv-note' % V16); p.wait_for_timeout(400)
    st = p.evaluate("() => [document.getElementById('rdSheet').open, document.activeElement && document.activeElement.id, document.getElementById('rdsNote').value]")
    check('tocar la nota la abre para cambiarla', st == [True, 'rdsNote', 'Mi nota de prueba'], st)
    p.click('#rdsClose'); p.wait_for_timeout(300)
    # los estudios
    p.click('#listBody .ls-grp[data-v="%d"] .lv-sb' % V16); p.wait_for_timeout(300)
    r = p.evaluate(ROW, V16)
    check('el ícono de estudio muestra en cuáles está, con qué pasaje y su nota (después de tu nota)', r['after'] == ['lv-ntp', 'lv-stp', 'lv-clab'] and r['stx'] == 'true'
          and r['sts'] == ['PruebaPasaje 1 de 2Esta es una nota para una cita', 'SeriePasaje 1 de 1 · Juan 3:15-17'], r)
    p.click('#listBody .ls-grp[data-v="%d"] .og-btn' % V16); p.wait_for_timeout(600)
    r = p.evaluate(ROW, V16)
    check('con las palabras originales: primero la nota y los estudios, y después ellas (que son largas)', r['after'] == ['lv-ntp', 'lv-stp', 'og', 'lv-clab'], r)   # v63: el título de las conexiones
    p.evaluate("(v) => window.scrollTo(0, (%s)(v).getBoundingClientRect().top + scrollY - 60)" % G, V16); p.wait_for_timeout(300)
    p.screenshot(path=OUT + 'abiertos.png')
    p.click('#listBody .ls-grp[data-v="%d"] .og-btn' % V16); p.wait_for_timeout(300)
    p.click('#listBody .ls-grp[data-v="%d"] .lv-sti' % V16); p.wait_for_timeout(500)
    st = p.evaluate("() => [document.getElementById('stDlg').open, document.getElementById('stView').hidden, document.getElementById('stTitle') ? document.getElementById('stTitle').textContent : '']")
    check('tocar el título abre el estudio', st[0] and st[1] is False, st)
    # «Editar el estudio»: Eliminar a la izquierda, Listo a la derecha
    p.click('#stMenuBtn'); p.click('#stEdit'); p.wait_for_timeout(400)   # (v78: en ⋮)
    p.locator('#stDone').scroll_into_view_if_needed(); p.wait_for_timeout(200)
    bx = p.evaluate("() => [document.getElementById('stDel').getBoundingClientRect().left, document.getElementById('stDone').getBoundingClientRect().left, document.getElementById('stDel').getBoundingClientRect().top - document.getElementById('stDone').getBoundingClientRect().top]")
    check('«Editar el estudio»: «Eliminar estudio» a la izquierda y «Listo» a la derecha', bx[0] < bx[1] and abs(bx[2]) < 2, bx)
    p.screenshot(path=OUT + 'editar.png')
    p.click('#stDone'); p.wait_for_timeout(300); p.click('#stX'); p.wait_for_timeout(300)
    p.click('#listBody .ls-grp[data-v="%d"] .lv-stn' % V16); p.wait_for_timeout(500)
    st = p.evaluate("() => [document.getElementById('stDlg').open, document.getElementById('stEditBox').hidden, document.activeElement && document.activeElement.classList.contains('std-nin') ? document.activeElement.value : null]")
    check('tocar la nota del estudio la abre para cambiarla', st == [True, False, 'Esta es una nota para una cita'], st)
    p.keyboard.press('End'); p.keyboard.type(' (cambiada)'); p.wait_for_timeout(900)
    p.click('#stDone'); p.wait_for_timeout(300); p.click('#stX'); p.wait_for_timeout(500)
    r = p.evaluate(ROW, V16)
    check('…y al cerrar, se ve la nota cambiada', r['sts'][:1] == ['PruebaPasaje 1 de 2Esta es una nota para una cita (cambiada)'], r['sts'])
    p.click('#listBody .ls-grp[data-v="%d"] .lv-sb' % V16); p.wait_for_timeout(200)
    p.click('#listBody .ls-grp[data-v="%d"] .lv-nb' % V16); p.wait_for_timeout(200)
    r = p.evaluate(ROW, V16)
    check('tocarlos otra vez los oculta', r['after'] == [] and r['stx'] == 'false' and r['ntx'] == 'false', r)
    # una nota nueva desde la hoja: se ve sola
    p.click('#listBody .ls-grp[data-v="%d"] .lv-mk' % V18); p.wait_for_timeout(400)
    p.click('#rdsNoteBtn'); p.wait_for_timeout(200); p.keyboard.type('Nota nueva'); p.wait_for_timeout(700)
    p.click('#rdsClose'); p.wait_for_timeout(400)
    r = p.evaluate(ROW, V18)
    check('una nota nueva aparece sola debajo del versículo, con su lápiz', r['nt'] and r['ntx'] == 'true' and r['note'] == 'Nota nueva', r)
    p.click('#listBody .ls-grp[data-v="%d"] .lv-ntp .lv-note' % V18); p.wait_for_timeout(400)
    p.fill('#rdsNote', ''); p.wait_for_timeout(700); p.click('#rdsClose'); p.wait_for_timeout(400)
    r = p.evaluate(ROW, V18)
    check('al borrarla, se van el lápiz y la nota', not r['nt'] and r['after'] == [], r)
    # la hoja a 360 px: «Escuchar» con su ícono y los nombres completos
    p.click('#listBody .ls-grp[data-v="%d"] .lv-vt' % V16); p.wait_for_timeout(400)
    a = p.evaluate("""() => [...document.querySelectorAll('#rdSheet .rds-acts .rds-i')].filter((e) => !e.hidden).map((e) => { const s = e.querySelector('span'), g = e.querySelector('svg');
      return [e.id, g ? Math.round(g.getBoundingClientRect().width) : 0, s.scrollWidth <= s.clientWidth + 1, Math.round(s.getBoundingClientRect().height)]; })""")
    check('la hoja a 360 px: todos los botones con ícono (también «Escuchar» y «Proyectar») y su nombre completo', len(a) == 5 and all(x[1] >= 18 and x[2] for x in a) and any(x[0] == 'rdsListen' for x in a) and any(x[0] == 'rdsProj' for x in a), a)
    check('…sin partir palabras: los de una palabra, en un renglón', all(x[3] <= 18 for x in a if x[0] != 'rdsChap'), a)
    p.screenshot(path=OUT + 'hoja360.png')
    p.click('#rdsClose'); p.wait_for_timeout(300)
    c.close()

    # la copia fija del encabezado (un versículo largo): sus botones funcionan igual
    c = ctx(b, ver='bes', viewport={'width': 360, 'height': 600}, device_scale_factor=2, is_mobile=True, has_touch=True)
    c.add_init_script("try { if (!sessionStorage.getItem('i')) { sessionStorage.setItem('i', 1); localStorage.setItem('conexiones-biblia-notas', JSON.stringify({ '12844': { c: '', n: 'Nota del versículo largo', t: 1 } })); localStorage.setItem('conexiones-biblia-modo', 'estudio'); localStorage.setItem('conexiones-biblia-tamano', 'xl'); } } catch (e) {}")
    p = c.new_page(); watch(p)
    p.goto(base + '#ester-8:9'); p.wait_for_selector('#listBody .ls-grp .lv-vt', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(1500)
    v = p.evaluate("() => +document.querySelector('#listBody .ls-grp[data-v]').dataset.v")
    pin = p.evaluate("() => !!document.querySelector('#listBody .lv-pin')")
    if v != 12844:
        print('   (Ester 8:9 es', v, '; se ajusta la nota)')
        p.evaluate("(v) => { localStorage.setItem('conexiones-biblia-notas', JSON.stringify({ [v]: { c: '', n: 'Nota del versículo largo', t: 1 } })); }", v)
        p.reload(); p.wait_for_selector('#listBody .ls-grp .lv-vt', timeout=60000); p.wait_for_timeout(1500)
        pin = p.evaluate("() => !!document.querySelector('#listBody .lv-pin')")
    if pin:
        p.evaluate("() => window.scrollTo(0, document.querySelector('#listBody .ls-box').getBoundingClientRect().top + scrollY + 200)"); p.wait_for_timeout(500)
        on = p.evaluate("() => { const q = document.querySelector('#listBody .lv-pin'); return q.classList.contains('on') && !q.querySelector('.lv-nb').hidden; }")
        check('la copia fija trae el lápiz', on)
        p.click('#listBody .lv-pin.on .lv-nb'); p.wait_for_timeout(900)
        r = p.evaluate(ROW, v)
        top = p.evaluate("() => { const n = document.querySelector('#listBody .lv-ntp'), q = document.querySelector('#listBody .lv-pin'); return n ? [Math.round(n.getBoundingClientRect().top), Math.round(q.getBoundingClientRect().bottom), q.classList.contains('on')] : null; }")
        check('…y al tocarlo se abre la nota y la página la deja a la vista, justo debajo de la copia', r['ntx'] == 'true' and r['note'] == 'Nota del versículo largo' and top and top[0] >= top[1] - 1 and top[0] < 560, [r['ntx'], r['note'], top])
        p.screenshot(path=OUT + 'copia_fija.png')
    else:
        check('Ester 8:9 con letra muy grande tiene copia fija', False, 'sin .lv-pin')
    c.close()
    check('sin errores en la consola', not errs, errs[:3])
    b.close()
print('FALLAS:', len(fails), fails)
