"""v59: la hoja siempre muestra el texto del versículo; al pie, el nombre del autor abre un correo ya redactado."""
import sys, os, urllib.parse
sys.path.insert(0, '.')
from fontpeek import ctx
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots59/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:400] if info != '' else ''))
    if not cond: fails.append(name)
TXT = "() => { const b = document.getElementById('rdsTxt'); return [document.getElementById('rdSheet').open, document.getElementById('rdsTitle').textContent, !b.hidden && getComputedStyle(b).display !== 'none' ? b.textContent : '']; }"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    for modo in ('estudio', 'lectura'):
        c = ctx(b, ver='bes', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        c.add_init_script("try { if (!sessionStorage.getItem('m')) { sessionStorage.setItem('m', 1); localStorage.setItem('conexiones-biblia-modo', '%s'); } } catch (e) {}" % modo)
        p = c.new_page(); watch(p)
        p.goto(base + '#hechos-24:15'); p.wait_for_selector('#listBody .lv-vt, #listBody .rd-v', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(1500)
        if modo == 'estudio':
            p.click('#listBody .lv-head .lv-vt'); p.wait_for_timeout(500)
            st = p.evaluate(TXT)
            check('Estudio: el versículo que se estudia, con su texto en la hoja', st[0] and st[1] == 'Hechos 24:15' and st[2].startswith('Tengo esperanza en Dios'), st)
            p.screenshot(path=OUT + 'estudio.png')
            p.click('#rdsClose'); p.wait_for_timeout(300)
            p.click('#listBody .lv-head .lv-mk'); p.wait_for_timeout(400)
            st = p.evaluate(TXT)
            check('v61: el «+» abre la hoja corta, con el texto arriba de los colores', st[0] and st[2].startswith('Tengo esperanza en Dios') and p.evaluate("document.getElementById('rdSheet').classList.contains('mk-only')"), st)
            p.click('#rdsClose'); p.wait_for_timeout(300)
            p.click('#listBody a.lv-go'); p.wait_for_timeout(500)
            st = p.evaluate(TXT)
            check('una conexión, con su texto (como antes)', st[0] and st[1] != 'Hechos 24:15' and len(st[2]) > 20, st)
            p.click('#rdsClose'); p.wait_for_timeout(300)
        else:
            p.click('#listBody .rd-v[data-v] .rd-n >> nth=0'); p.wait_for_timeout(500)
            st = p.evaluate(TXT)
            check('Lectura: el versículo tocado, con su texto en la hoja', st[0] and st[1] == 'Hechos 24:15' and st[2].startswith('Tengo esperanza en Dios'), st)
            p.screenshot(path=OUT + 'lectura.png')
            p.click('#rdsClose'); p.wait_for_timeout(300)
        # al pie: el nombre del autor
        href = p.get_attribute('#authorMail', 'href')
        q = href.split('?', 1)[1] if '?' in href else ''
        subj = urllib.parse.unquote(q.split('&body=')[0].replace('subject=', '')) if q else ''
        body = urllib.parse.unquote(q.split('&body=')[1]) if '&body=' in q else ''
        check(f'[{modo}] al pie, «Ismael Pérez Valdez» abre un correo con asunto y un saludo ya escritos', href.startswith('mailto:isperval@gmail.com?subject=') and p.inner_text('footer.credit') == 'Hecho por Ismael Pérez Valdez'
              and p.inner_text('#authorMail') == 'Ismael Pérez Valdez' and subj == 'Comentario sobre Conexiones de la Biblia'
              and body == 'Hola, Ismael:\n\nTe escribo porque uso Conexiones de la Biblia y quiero compartirte lo siguiente:\n\n\n\nBendiciones,\n', [subj, body])
        if modo == 'estudio':
            p.locator('footer.credit').scroll_into_view_if_needed(); p.wait_for_timeout(200)
            bx = p.locator('#authorMail').bounding_box()
            check('el enlace se puede tocar con el dedo (más de 28 px de alto)', bx and bx['height'] >= 28, bx)
            p.screenshot(path=OUT + 'pie.png')
        c.close()
    check('sin errores en la consola', not errs, errs[:3])
    b.close()
print('FALLAS:', len(fails), fails)
