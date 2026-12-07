"""v64: la hoja del versículo que se estudia no repite lo que ya se ve debajo: con su nota a la vista, solo «Editar la
nota»; con «En tu estudio» a la vista, sin la línea de en qué estudios está."""
import sys, os, json
sys.path.insert(0, '.')
from fontpeek import ctx
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots64/'
os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:400] if info != '' else ''))
    if not cond: fails.append(name)
G = "#listBody .ls-grp[data-v='%d']"
ST = """() => { const d = document.getElementById('rdSheet'), vis = (q) => { const e = d.querySelector(q); return !!e && !e.hidden && getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().height > 0; };
  return { open: d.open, mk: d.classList.contains('mk-only'), ta: vis('#rdsNote'), taVal: document.getElementById('rdsNote').value, nb: vis('#rdsNoteBtn'), nbTxt: document.querySelector('#rdsNoteBtn span').textContent,
    inSt: vis('#rdsIn'), txt: vis('#rdsTxt') }; }"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def watch(p):
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    c = ctx(b, ver='bes', viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    c.add_init_script("try { if (!sessionStorage.getItem('i')) { sessionStorage.setItem('i', 1); localStorage.setItem('conexiones-biblia-modo', 'estudio'); } } catch (e) {}")
    p = c.new_page(); watch(p)
    p.goto(base + '#juan-7'); p.wait_for_selector('#listBody .ls-grp .lv-vt', timeout=60000); p.wait_for_timeout(1200)
    v = p.evaluate("() => +document.querySelector('#listBody .ls-grp[data-v]').dataset.v")
    st = [{'id': 'est00002', 't': 2, 'ti': 'El título de un estudio 2', 'de': '', 'it': [{'v': v - 100, 'x': 0, 'n': ''}, {'v': v, 'x': 0, 'n': ''}]}]
    nt = {str(v): {'c': '', 'n': 'Otra nota de prueba de Juan 7:1', 't': 1}}
    p.evaluate("([s, n]) => { localStorage.setItem('conexiones-biblia-estudios', s); localStorage.setItem('conexiones-biblia-notas', n); }", [json.dumps(st), json.dumps(nt)])
    p.reload(); p.wait_for_selector('#listBody .ls-grp .lv-vt', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(1500)
    g = G % v
    def tap():
        p.click(g + ' > .lv-head .lv-vt'); p.wait_for_timeout(450); return p.evaluate(ST)
    def close():
        p.click('#rdsClose'); p.wait_for_timeout(300)
    s0 = tap()
    check('sin nota ni estudios a la vista: la hoja muestra la nota y «Está en tu estudio» (como antes)', s0['open'] and not s0['mk'] and s0['ta'] and s0['taVal'] == 'Otra nota de prueba de Juan 7:1' and s0['nb'] and s0['nbTxt'] == 'Editar la nota' and s0['inSt'], s0)   # v72: el botón se queda (la fila no cambia)
    close()
    p.click(g + ' .lv-nb'); p.wait_for_timeout(300)
    s1 = tap()
    check('con la nota a la vista: la hoja ya no la repite, solo «Editar la nota»', not s1['ta'] and s1['nb'] and s1['nbTxt'] == 'Editar la nota' and s1['inSt'] and s1['txt'], s1)
    p.screenshot(path=OUT + 'editar_nota.png')
    p.click('#rdsNoteBtn'); p.wait_for_timeout(300)
    s2 = p.evaluate(ST); foc = p.evaluate("() => document.activeElement && document.activeElement.id")
    check('«Editar la nota» la abre para cambiarla', s2['ta'] and s2['nb'] and foc == 'rdsNote' and s2['taVal'] == 'Otra nota de prueba de Juan 7:1', [s2, foc])
    p.keyboard.type(' (editada)'); p.wait_for_timeout(700)
    close()
    txt = p.evaluate("(q) => (document.querySelector(q + ' > .lv-ntp .lv-nt') || {}).textContent", g)
    check('…y la nota de abajo se actualiza', txt == 'Otra nota de prueba de Juan 7:1 (editada)', txt)
    p.click(g + ' .lv-sb'); p.wait_for_timeout(300)
    s3 = tap()
    check('con «En tu estudio» a la vista: la hoja no repite en qué estudios está', not s3['inSt'] and s3['nb'] and s3['nbTxt'] == 'Editar la nota', s3)
    p.screenshot(path=OUT + 'sin_repetir.png')
    close()
    # el «+» sigue mostrando la nota para escribir (es para eso)
    p.click(g + ' .lv-mk'); p.wait_for_timeout(400)
    s4 = p.evaluate(ST)
    check('el «+» sigue mostrando la nota lista para escribir', s4['mk'] and s4['ta'] and s4['nb'], s4)
    close()
    # ocultos los dos: todo vuelve
    p.click(g + ' .lv-ntp .lv-px'); p.wait_for_timeout(200); p.click(g + ' .lv-stp .lv-px'); p.wait_for_timeout(300)
    s5 = tap()
    check('al ocultar la nota y «En tu estudio», la hoja los vuelve a mostrar', s5['ta'] and s5['nb'] and s5['nbTxt'] == 'Editar la nota' and s5['inSt'], s5)
    close()
    # otro versículo sin nota: «Escribir una nota»
    p.click((G % (v + 2)) + ' > .lv-head .lv-vt'); p.wait_for_timeout(450)
    s6 = p.evaluate(ST)
    check('un versículo sin nota: «Escribir una nota»', s6['nb'] and s6['nbTxt'] == 'Escribir una nota' and not s6['ta'], s6)
    close()
    c.close()
    check('sin errores en la consola', not errs, errs[:3])
    b.close()
print('FALLAS:', len(fails), fails)
