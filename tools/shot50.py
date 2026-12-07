"""v50: «Continuar donde te quedaste» (desde la v77, al abrir la app), temporizador de la voz y «Reportar un error»."""
import sys, re, json, urllib.parse
sys.path.insert(0, '.')
from fontpeek import ctx
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots50/'
import os; os.makedirs(OUT, exist_ok=True)
MOCK = re.search(r"MOCK = r'''(.*?)'''", open('./shot41.py', encoding='utf-8').read(), re.S).group(1)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:300] if info else ''))
    if not cond: fails.append(name)
GRP = "(r => [...document.querySelectorAll('#listBody .ls-grp')].find(g => { const h = g.querySelector(':scope > .lv-head .lv-hr'); return h && h.textContent === r; }))"
LAST = "() => JSON.parse(localStorage.getItem('conexiones-biblia-ultimo') || 'null')"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def newctx(modo='estudio', ver='bes', tam='m', w=412, h=780, mock=False):
        c = ctx(b, ver=ver, viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True)
        if mock: c.add_init_script(MOCK)
        c.add_init_script("try { if (!sessionStorage.getItem('x')) { sessionStorage.setItem('x', 1); localStorage.setItem('conexiones-biblia-modo', '%s'); localStorage.setItem('conexiones-biblia-tamano', '%s'); } } catch (e) {}" % (modo, tam))
        return c
    def page(c):
        p = c.new_page(); p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
        return p
    def load(p, h='', sel='#listBody .ls-grp .ls-vt'):
        p.goto(base + h);
        if sel: p.wait_for_selector(sel, timeout=60000)
        else: p.wait_for_function("() => !document.querySelector('#jump').disabled", timeout=60000)
        p.evaluate('document.fonts.ready'); p.wait_for_timeout(1500)

    # ----- continuar donde te quedaste (Estudio) -----
    c = newctx(); p = page(c); load(p, '#ester-9')
    p.evaluate("([r]) => { const g = %s(r); window.scrollTo(0, g.getBoundingClientRect().top + scrollY + parseFloat(getComputedStyle(g).paddingTop) - 50); }" % GRP, ['Ester 9:12'])
    p.wait_for_timeout(1300)
    x = p.evaluate(LAST)
    check('al bajar en Ester 9 (Estudio), se guarda el pasaje y el versículo donde vas', x and x['t'] == 'Ester 9' and x['l'] == 'Ester 9:12' and x['v'] >= 0, x)
    p.close()
    p = page(c); load(p, '', '#listBody .rd-v'); p.wait_for_timeout(800)
    st = p.evaluate("() => [document.body.classList.contains('rd-on'), location.hash, document.getElementById('rdRunT').textContent]")
    check('al abrir la app sin un enlace (desde la v77): en Lectura, en Ester 9, con el 9:12 arriba', st == [True, '#ester-9', 'Ester 9:12'], st)
    p.screenshot(path=OUT + 'continuar.png')
    p.close()
    p = page(c); load(p, '#juan-3')                    # (cada pestaña nueva vuelve a guardar «Estudio»: así se preparó esta prueba)
    check('si se abre con un enlace, abre ese pasaje (en el modo guardado)', p.evaluate("() => document.getElementById('lsTitle').textContent") == 'Juan 3')
    p.close(); c.close()

    # ----- continuar (Lectura) -----
    c = newctx('lectura'); p = page(c); load(p, '#juan-3', '#listBody .rd-v')
    p.evaluate("""() => { const s = [...document.querySelectorAll('#listBody .rd-v')].find(e => e.querySelector('.rd-n') && e.querySelector('.rd-n').textContent.trim() === '16');
        const r = s.getClientRects()[0], lh = parseFloat(getComputedStyle(s).lineHeight) || r.height; window.scrollTo(0, r.top - Math.max(0, (lh - r.height) / 2) + scrollY - 50); }""")
    p.wait_for_timeout(1300)
    x = p.evaluate(LAST)
    check('en Lectura se guarda «Juan 3:16»', x and x['t'] == 'Juan 3' and x['l'] == 'Juan 3:16', x)
    p.close(); p = page(c); load(p, '', '#listBody .rd-v'); p.wait_for_timeout(800)
    st = p.evaluate("() => [location.hash, document.getElementById('rdRunT').textContent]")
    check('…y al abrir otra vez, la barra dice «Juan 3:16»', st == ['#juan-3', 'Juan 3:16'], st)
    p.close(); c.close()

    # ----- una búsqueda por palabras no es un pasaje -----
    c = newctx(ver='rv'); p = page(c); load(p, '#buscar=' + urllib.parse.quote('no os congojéis'), '#listBody .sr-row')
    p.wait_for_timeout(900)
    x = p.evaluate(LAST)
    check('en una búsqueda no se guarda nada (al abrir se vuelve al último pasaje)', x is None, x)
    p.close(); p = page(c); load(p, '', '#listBody .rd-v'); p.wait_for_timeout(500)
    check('…y la primera vez, Juan 1', p.evaluate("() => document.getElementById('lsTitle').textContent") == 'Juan 1')
    p.close(); c.close()

    # ----- temporizador de la voz -----
    c = newctx(mock=True); p = page(c); p.clock.install(); load(p, '#ester-9')
    p.evaluate('window.__tts.ms = 300')
    p.click('#lsListen'); p.wait_for_timeout(500)
    p.click('#ttsRate'); p.wait_for_timeout(300)
    st = p.evaluate("""() => { const m = document.getElementById('ttsRates'), row = m.querySelector('.tm-row'), bs = [...row.querySelectorAll('button')];
        return [!m.hidden, bs.map(b => b.textContent).join(','), Math.min(...bs.map(b => Math.round(b.getBoundingClientRect().width))), row.getBoundingClientRect().right <= m.getBoundingClientRect().right + 0.5,
                m.querySelectorAll('[data-rate]').length, document.activeElement && document.activeElement.dataset.rate]; }""")
    check('en el botón de la velocidad: las 5 velocidades y «Detener en (minutos)»: No, 15, 30, 45, 60', st[0] and st[1] == 'No,15,30,45,60' and st[2] >= 36 and st[3] and st[4] == 5 and st[5] == '1', st)
    p.screenshot(path=OUT + 'temporizador_menu.png')
    p.click('#ttsRates [data-min="15"]'); p.wait_for_timeout(400)
    st = p.evaluate("() => [document.getElementById('ttsState').textContent, document.getElementById('ttsRate').classList.contains('tm-on'), document.getElementById('toast').textContent, document.getElementById('ttsRates').hidden]")
    check('al elegir 15: «Leyendo · 15 min», una marca en el botón y el aviso', st[0] == 'Leyendo · 15 min' and st[1] and 'se detendrá en 15 minutos' in st[2] and st[3], st)
    n0 = p.evaluate('window.__tts.log.length')
    p.clock.fast_forward('15:30'); p.wait_for_timeout(1200)
    st = p.evaluate("() => [document.getElementById('tts').hidden, document.getElementById('toast').textContent, window.__tts.log.length]")
    p.wait_for_timeout(1200)
    n2 = p.evaluate('window.__tts.log.length')
    check('al cumplirse, termina el versículo y se detiene, con aviso', st[0] and 'temporizador' in st[1] and n2 == st[2], [st, n0, n2])
    # en pausa: se detiene ahí mismo
    p.click('#lsListen'); p.wait_for_timeout(500)
    p.click('#ttsRate'); p.wait_for_timeout(200); p.click('#ttsRates [data-min="30"]'); p.wait_for_timeout(200)
    p.click('#ttsPlay'); p.wait_for_timeout(300)
    st0 = p.evaluate("() => document.getElementById('ttsState').textContent")
    p.clock.fast_forward('31:00'); p.wait_for_timeout(800)
    st = p.evaluate("() => [document.getElementById('tts').hidden, document.getElementById('toast').textContent]")
    check('en pausa, al cumplirse se detiene ahí mismo', st0 == 'En pausa · 30 min' and st[0] and 'temporizador' in st[1], [st0, st])
    # «No» lo quita; al detener, se olvida
    p.click('#lsListen'); p.wait_for_timeout(400)
    p.click('#ttsRate'); p.wait_for_timeout(200); p.click('#ttsRates [data-min="45"]'); p.wait_for_timeout(200)
    p.click('#ttsRate'); p.wait_for_timeout(200)
    chk = p.evaluate("() => document.querySelector('#ttsRates [data-min=\"45\"]').getAttribute('aria-checked')")
    p.click('#ttsRates [data-min="0"]'); p.wait_for_timeout(200)
    st = p.evaluate("() => [document.getElementById('ttsState').textContent, document.getElementById('ttsRate').classList.contains('tm-on')]")
    check('«No» quita el temporizador (y el menú marca el elegido)', chk == 'true' and st == ['Leyendo', False], [chk, st])
    p.click('#ttsStop'); p.wait_for_timeout(200)
    p.close(); c.close()

    # ----- reportar un error -----
    c = newctx(); p = page(c); load(p, '#ester-9')
    p.click('.srcnote [data-rep]'); p.wait_for_timeout(300)
    st = p.evaluate("() => [document.getElementById('repDlg').open, document.getElementById('repMail').getAttribute('href'), document.getElementById('repWa').getAttribute('href')]")
    mail, wa = st[1], st[2]
    body = urllib.parse.unquote(mail.split('&body=')[1]) if '&body=' in mail else ''
    watext = urllib.parse.unquote(wa.split('?text=')[1]) if '?text=' in wa else ''
    check('abajo, «Reportar un error» abre la ventana', st[0])
    check('…el correo va a isperval@gmail.com con asunto y los datos (v57: el mensaje del autor)', mail.startswith('mailto:isperval@gmail.com?subject=') and '• Pasaje o búsqueda: Ester 9' in body and '• Modo: Estudio' in body and '• Versión bíblica: BES' in body
          and '• Tamaño de letra: Normal' in body and '• Dispositivo: ' in body and '• Enlace: https://versoconverso.github.io/Conexiones-de-la-Biblia/#ester-9' in body and body.endswith('¡Gracias por ayudarnos a mejorar Conexiones de la Biblia!'), body[:400])
    check('…el WhatsApp va al +52 642 104 3307 con el mismo mensaje, con su formato', wa.startswith('https://wa.me/526421043307?text=') and watext.startswith('*CONEXIONES DE LA BIBLIA*') and watext.replace('*', '').replace('_', '') == body, watext[:120])
    p.screenshot(path=OUT + 'reportar.png')
    p.click('#repX'); p.wait_for_timeout(200)
    check('…y «×» la cierra', not p.evaluate("() => document.getElementById('repDlg').open"))
    p.click('#lsMenuBtn'); p.wait_for_timeout(200)
    p.click('#lsRep'); p.wait_for_timeout(300)
    st = p.evaluate("() => [document.getElementById('repDlg').open, document.getElementById('lsMenu').hidden]")
    check('en el menú ⋮ también está «Reportar un error»', st == [True, True], st)
    p.keyboard.press('Escape'); p.wait_for_timeout(200)
    p.close(); c.close()
    check('sin errores en la consola', not errs, errs[:3])
    b.close()
print('FALLAS:', len(fails), fails)
