"""v21: capítulo y versículo separados por espacio en el buscador."""
from playwright.sync_api import sync_playwright
import sys; sys.path.insert(0, '.'); from fontpeek import estudio
BASE = 'http://127.0.0.1:8765/index.html'
fails = []
def check(c, m):
    print(('OK   ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
CASES = [
    ('Juan 3 16', 'Juan 3:16'), ('jn 3 16', 'Juan 3:16'), ('Juan 3 16-18', 'Juan 3:16-18'), ('Juan 3 16 - 18', 'Juan 3:16-18'),
    ('1 Juan 4 8', '1 Juan 4:8'), ('1 jn 4 7-8', '1 Juan 4:7-8'), ('Gn 1 1-3', 'Génesis 1:1-3'), ('Salmos 23 1', 'Salmos 23:1'),
    ('Juan 3 16, 18', 'Juan 3:16 · Juan 3:18'), ('Juan 3 16; Romanos 5 8', 'Juan 3:16 · Romanos 5:8'), ('Judas 1 3', 'Judas 1:3'),
    ('Juan 3', 'Juan 3'), ('Juan 3:16', 'Juan 3:16'), ('Juan 3-4', 'Juan 3-4'), ('Juan 3 - 4', 'Juan 3-4'), ('Mt 5:3-12; 6:9-13', 'Mateo 5:3-12 · Mateo 6:9-13'),
]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 1200, 'height': 860}); ctx.route('**/fonts.g*apis.com/**', lambda r: r.abort())
    ctx.add_init_script("try { if (!localStorage.getItem('conexiones-biblia-traduccion')) localStorage.setItem('conexiones-biblia-traduccion', 'rv'); } catch (e) {}")   # como antes: la RV1909 (la primera vez, la página abre en la BES)
    ctx.add_init_script("try { if (!localStorage.getItem('conexiones-biblia-modo')) localStorage.setItem('conexiones-biblia-modo', 'estudio'); } catch (e) {}")   # como antes: los enlaces en Estudio (desde la v77, la app abre en Lectura)
    page = ctx.new_page(); errs = []; page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto(BASE); estudio(page)
    for q, want in CASES:
        page.fill('#jump', q); page.press('#jump', 'Enter'); page.wait_for_timeout(350)
        got = page.inner_text('#lsTitle') if page.is_visible('#resCard') else '(sin resultados)'
        check(got == want and page.inner_text('#jumpMsg') == '', f'«{q}» → «{got}»' + (f" aviso: {page.inner_text('#jumpMsg')}" if page.inner_text('#jumpMsg') else ''))
    page.fill('#jump', 'Juan 30 1'); page.press('#jump', 'Enter'); page.wait_for_timeout(300)
    check('no existe' in page.inner_text('#jumpMsg'), f"«Juan 30 1» avisa: {page.inner_text('#jumpMsg')}")
    check(not errs, f'sin errores de página {errs}')
    b.close()
print('FALLAS:', len(fails))
