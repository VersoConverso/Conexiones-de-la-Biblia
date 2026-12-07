"""v54: «+» con listón, × centradas, ventanas que caben arriba del teclado, barra del estudio con un pasaje."""
import sys, os, json
sys.path.insert(0, '.')
from fontpeek import ctx, estudio
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots54/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:300] if info else ''))
    if not cond: fails.append(name)
CENTER = """(sel) => { const out = [];
  for (const b of document.querySelectorAll(sel)) { const s = b.querySelector('svg'); if (!s || !b.offsetParent) continue;
    const r = b.getBoundingClientRect(), q = s.getBoundingClientRect();
    out.push([b.id || b.className, +(((r.left + r.right) - (q.left + q.right)) / 2).toFixed(2), +(((r.top + r.bottom) - (q.top + q.bottom)) / 2).toFixed(2)]); }
  return out; }"""
def centered(rows): return rows and all(abs(dx) <= 0.6 and abs(dy) <= 0.6 for _, dx, dy in rows)
V = 26136   # Juan 3:16
MK = """([v]) => { const h = document.querySelector('#listBody .ls-grp[data-v="' + v + '"] > .lv-head'), b = h.querySelector('.lv-mk'), vis = (e) => !!e && !e.hidden && getComputedStyle(e).display !== 'none';
  return [vis(b.querySelector('.mk-pl')), vis(h.querySelector('.lv-sb')), vis(h.querySelector('.lv-nb')), b.getAttribute('aria-label')]; }"""   # v58: «+», estudios y nota
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    c = ctx(b, ver='bes', seen=False, viewport={'width': 412, 'height': 820}, device_scale_factor=2, is_mobile=True, has_touch=True)
    p = c.new_page(); watch(p)
    p.goto(base); p.wait_for_selector('#news:not([hidden])', timeout=60000); p.wait_for_timeout(500)
    check('la página le dice a Android que el teclado achique la pantalla', 'interactive-widget=resizes-content' in p.get_attribute('meta[name=viewport]', 'content'))
    check('la × de «Versión nueva», centrada', centered(p.evaluate(CENTER, '#newsX')), p.evaluate(CENTER, '#newsX'))
    p.click('#newsX'); p.wait_for_timeout(200); estudio(p)
    p.goto(base + '#juan-3:16'); p.wait_for_selector('#listBody .ls-grp .ls-vt', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(1000)

    # ----- el «+» y el listón -----
    st = p.evaluate(MK, [V])
    check('junto a «Griego» hay un «+» (sin estudios ni nota)', st[:3] == [True, False, False] and st[3] == 'Agregar color, nota o estudio a Juan 3:16', st)
    p.screenshot(path=OUT + 'mas.png', clip={'x': 0, 'y': 330, 'width': 412, 'height': 180})
    p.click('#listBody .ls-grp[data-v="%d"] .lv-mk' % V); p.wait_for_timeout(400)
    check('la × de la hoja del versículo, centrada', centered(p.evaluate(CENTER, '#rdsClose')), p.evaluate(CENTER, '#rdsClose'))
    p.screenshot(path=OUT + 'hoja.png')
    p.click('#rdsMk [data-mk="amarillo"]'); p.wait_for_timeout(250)
    st = p.evaluate(MK, [V])
    check('con solo color: solo «+» (el versículo ya se ve de ese color)', st[:3] == [True, False, False] and st[3].endswith('(marcado en amarillo)'), st)
    p.click('#rdsMkNone'); p.wait_for_timeout(250)
    check('sin color (ni nota ni estudio): otra vez solo «+»', p.evaluate(MK, [V])[:3] == [True, False, False], p.evaluate(MK, [V]))

    # ----- el teclado: la hoja cabe arriba de él -----
    p.click('#rdsNoteBtn'); p.wait_for_timeout(300)
    p.set_viewport_size({'width': 412, 'height': 470}); p.wait_for_timeout(600)          # Android: el teclado achica la pantalla
    r = p.evaluate("() => { const d = document.getElementById('rdSheet').getBoundingClientRect(), t = document.getElementById('rdsNote').getBoundingClientRect(); return [Math.round(d.top), Math.round(d.bottom), Math.round(t.top), Math.round(t.bottom), innerHeight, document.activeElement.id]; }")
    check('con el teclado abierto, la hoja y su nota quedan arriba de él', r[0] >= 0 and r[1] <= r[4] and r[2] >= r[0] and r[3] <= r[4] and r[5] == 'rdsNote', r)
    p.screenshot(path=OUT + 'hoja_teclado.png')
    p.keyboard.type('Una nota'); p.wait_for_timeout(700)
    st = p.evaluate(MK, [V])
    check('v58: con nota: «+» y el lápiz', st[:3] == [True, False, True], st)
    p.set_viewport_size({'width': 412, 'height': 820}); p.wait_for_timeout(400)
    p.click('#rdsMk [data-mk="verde"]'); p.wait_for_timeout(250)
    st = p.evaluate(MK, [V])
    check('con color y nota: el lápiz sigue', st[:3] == [True, False, True] and st[3].endswith('(marcado en verde)'), st)
    p.click('#rdsMkNone'); p.wait_for_timeout(250)
    p.fill('#rdsNote', ''); p.wait_for_timeout(700)
    check('al borrar la nota se va el lápiz', p.evaluate(MK, [V])[:3] == [True, False, False], p.evaluate(MK, [V]))

    # ----- en un estudio: el listón -----
    p.click('#rdsStAdd'); p.wait_for_timeout(400)                                        # sin estudios: uno nuevo con el versículo
    p.keyboard.type('Amor de Dios'); p.wait_for_timeout(600)
    check('las × y flechas del estudio, centradas', centered(p.evaluate(CENTER, '#stDlg .src-x, #stEdOl .std-ib')), p.evaluate(CENTER, '#stDlg .src-x, #stEdOl .std-ib'))
    p.click('#stX'); p.wait_for_timeout(500)
    st = p.evaluate(MK, [V])
    check('v58: en un estudio: «+» y el ícono de estudio', st[:3] == [True, True, False], st)
    p.click('#listBody .ls-grp[data-v="%d"] .lv-mk' % V); p.wait_for_timeout(400)
    check('la hoja dice en qué estudio está', p.is_visible('#rdsIn') and p.inner_text('#rdsIn') == 'Está en tu estudio «Amor de Dios».', p.inner_text('#rdsIn'))
    p.screenshot(path=OUT + 'hoja_en_estudio.png')
    p.click('#rdsIn button'); p.wait_for_timeout(400)
    check('…y tocar su nombre abre el estudio', not p.evaluate("document.getElementById('rdSheet').open") and p.evaluate("document.getElementById('stDlg').open") and p.inner_text('#stTitle') == 'Amor de Dios')
    p.click('#stX'); p.wait_for_timeout(300)

    # ----- el teclado: el formulario del estudio se desplaza completo -----
    p.click('#tabbar .tab[data-tab="st"]'); p.wait_for_timeout(300)
    check('la × de «Mis estudios», centrada', centered(p.evaluate(CENTER, '#stLX')), p.evaluate(CENTER, '#stLX'))
    p.click('#stUl .stl-it'); p.wait_for_timeout(400); p.click('#stMenuBtn'); p.click('#stEdit'); p.wait_for_timeout(300)
    p.fill('#stAddIn', 'Romanos 5:8; 1 Juan 4:9-10; Efesios 2:4-5'); p.press('#stAddIn', 'Enter'); p.wait_for_timeout(300)
    p.locator('#stEdOl .std-nin').nth(3).click(); p.wait_for_timeout(200)
    p.set_viewport_size({'width': 412, 'height': 460}); p.wait_for_timeout(700)
    r = p.evaluate("""() => { const d = document.getElementById('stDlg'), dr = d.getBoundingClientRect(), a = document.activeElement, ar = a.getBoundingClientRect();
      return [Math.round(dr.top), Math.round(dr.bottom), innerHeight, d.scrollHeight > d.clientHeight + 20, a.classList.contains('std-nin'), Math.round(ar.top), Math.round(ar.bottom)]; }""")
    check('con el teclado, el estudio cabe arriba de él y se puede desplazar', r[0] >= 0 and r[1] <= r[2] and r[3] and r[4], r)
    check('…y el cuadro donde escribes queda a la vista', r[5] >= r[0] and r[6] <= r[1], r)
    p.screenshot(path=OUT + 'estudio_teclado_abajo.png')
    p.evaluate("document.getElementById('stDlg').scrollTop = 0"); p.wait_for_timeout(200)
    r = p.evaluate("() => { const d = document.getElementById('stDlg').getBoundingClientRect(), t = document.getElementById('stTi').getBoundingClientRect(); return [Math.round(d.top), Math.round(t.top), Math.round(t.bottom), Math.round(d.bottom)]; }")
    check('…y desplazándolo hacia arriba se ve el título', r[1] >= r[0] and r[2] <= r[3], r)
    p.screenshot(path=OUT + 'estudio_teclado_arriba.png')
    p.set_viewport_size({'width': 412, 'height': 820}); p.wait_for_timeout(400)

    # ----- quitar el versículo del estudio: se va el listón -----
    p.click('#stEdOl .std-ib[data-a="rm"][data-k="0"]'); p.wait_for_timeout(200)
    p.click('#stX'); p.wait_for_timeout(300); p.keyboard.press('Escape'); p.wait_for_timeout(600)
    check('fuera del estudio: otra vez solo «+»', p.evaluate(MK, [V])[:2] == [True, False], p.evaluate(MK, [V]))

    # ----- la barra con un estudio de un solo pasaje: sin ‹ › -----
    p.evaluate("""() => { const a = JSON.parse(localStorage.getItem('conexiones-biblia-estudios')); a.push({ id: 'unpasaje1', t: 1, ti: 'Un pasaje', de: '', it: [{ v: 26136, x: 0, n: '' }] }); localStorage.setItem('conexiones-biblia-estudios', JSON.stringify(a)); }""")
    p.reload(); p.wait_for_selector('#listBody .ls-grp .ls-vt', timeout=60000); p.wait_for_timeout(800)
    p.click('#tabbar .tab[data-tab="st"]'); p.wait_for_timeout(300)
    p.click('#stUl .stl-it >> text=Un pasaje'); p.wait_for_timeout(400)
    p.click('#stOl .std-ref'); p.wait_for_timeout(900)
    st = p.evaluate("() => [document.getElementById('stBar').hidden, document.getElementById('stBarPos').textContent, document.getElementById('stBarPrev').hidden, document.getElementById('stBarNext').hidden]")
    check('estudio de un pasaje: la barra sin ‹ ›', st == [False, 'Pasaje 1 de 1', True, True], st)
    check('la × de la barra, centrada', centered(p.evaluate(CENTER, '#stBarX')), p.evaluate(CENTER, '#stBarX'))
    p.screenshot(path=OUT + 'barra_un_pasaje.png', clip={'x': 0, 'y': 520, 'width': 412, 'height': 140})
    c.close()
    check('sin errores en la consola', not errs, errs[:3])
    b.close()
print('FALLAS:', len(fails), fails)
