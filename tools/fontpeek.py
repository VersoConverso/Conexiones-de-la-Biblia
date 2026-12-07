"""Capturas con las tipografías reales servidas desde archivos locales (Google Fonts no está disponible aquí)."""
import sys, re
from playwright.sync_api import sync_playwright
F = '../fonts/node_modules/'
LIT = F + '@fontsource-variable/literata/files/literata-latin-opsz-normal.woff2'
EBG = {w: F + f'@fontsource/eb-garamond/files/eb-garamond-latin-{w}-normal.woff2' for w in (400, 500, 600)}
HEB = F + '@fontsource/noto-serif-hebrew/files/noto-serif-hebrew-hebrew-{}-normal.woff2'
LITG = F + '@fontsource-variable/literata/files/literata-{}-opsz-normal.woff2'
def css_for(url):
    if 'Noto+Serif+Hebrew' in url:
        return ''.join(f"@font-face{{font-family:'Noto Serif Hebrew';font-style:normal;font-weight:{w};font-display:swap;src:url(https://fonts.gstatic.com/local/heb{w}.woff2) format('woff2');unicode-range:U+0590-05FF,U+200C-2010,U+20AA,U+25CC,U+FB1D-FB4F;}}" for w in (400, 600))
    if 'Literata' in url:
        return ("@font-face{font-family:'Literata';font-style:normal;font-weight:200 900;font-display:swap;src:url(https://fonts.gstatic.com/local/lit.woff2) format('woff2-variations');}"
                "@font-face{font-family:'Literata';font-style:normal;font-weight:200 900;font-display:swap;src:url(https://fonts.gstatic.com/local/litgreek.woff2) format('woff2-variations');unicode-range:U+0370-0377,U+037A-037F,U+0384-038A,U+038C,U+038E-03A1,U+03A3-03FF;}"
                "@font-face{font-family:'Literata';font-style:normal;font-weight:200 900;font-display:swap;src:url(https://fonts.gstatic.com/local/litgreekext.woff2) format('woff2-variations');unicode-range:U+1F00-1FFF;}")
    return ''.join(f"@font-face{{font-family:'EB Garamond';font-style:normal;font-weight:{w};font-display:swap;src:url(https://fonts.gstatic.com/local/ebg{w}.woff2) format('woff2');}}" for w in (500, 600))
def font_file(url):
    if url.endswith('litgreek.woff2'): return LITG.format('greek')
    if url.endswith('litgreekext.woff2'): return LITG.format('greek-ext')
    m = re.search(r'heb(\d+)\.woff2', url)
    if m: return HEB.format(m.group(1))
    if url.endswith('lit.woff2'): return LIT
    m = re.search(r'ebg(\d+)\.woff2', url); return EBG[int(m.group(1))]
CORS = {'Access-Control-Allow-Origin': '*'}
# Las pruebas de Memorizar de antes (v69 a v76): sin la cita marcada y, al abrir, en la ventana con todo (desde la v77 empieza
# sin distracciones, con la cita): como quien toca «Salir» al abrir. Las de la v77 (modo=None) lo prueban como la app.
OLD_MZ = r"""(() => {
  try { if (localStorage.getItem('conexiones-biblia-memorizar-cita') === null) localStorage.setItem('conexiones-biblia-memorizar-cita', '0'); } catch (e) {}
  const hook = () => {
    const d = document.getElementById('mzDlg'); if (!d) return;
    let was = d.open;
    new MutationObserver(() => {
      if (d.open && !was && d.classList.contains('mz-focus')) { const b = document.getElementById('mzFull'); if (b) b.click(); }
      was = d.open;
    }).observe(d, { attributes: true, attributeFilter: ['open', 'class'] });
  };
  const v80 = () => {   /* desde la v81, la ventana es la configuración (sin pasos) y la práctica es a pantalla completa con ⋮ y «Salir»:
                          las pruebas de antes ven la ventana de la v80 (con los pasos y los controles) y, a pantalla completa, el mismo botón al centro
                          (v82: los pasos ya no se ven y «Siguiente» va en su propio renglón: en la ventana, también se ven) */
    const st = document.createElement('style');
    st.textContent = `.mzd:not(.mz-focus):not(.mz-editing) #mzTop { display: flex !important; } #mzMenuBtn { display: none !important; }
      .mzd:not(.mz-focus):not(.mz-editing) .mz-seg { display: grid !important; } .mzd:not(.mz-focus):not(.mz-editing) .mz-mid > :is(#mzBack, #mzOn, #mzOk):not([hidden]) { display: flex !important; }
      .mzd:not(.mz-focus):not(.mz-editing) #mzTip { display: block !important; }
      .mzd:not(.mz-focus) .mz-ctl { grid-template-columns: repeat(3, minmax(0, 1fr)) !important; }
      .mzd:not(.mz-focus) :is(.mz-aud, .mz-fwd) { display: grid !important; }
      .mzd #mzFull { display: flex !important; flex-direction: column !important; gap: 3px !important; height: 56px !important; }
      .mzd #mzFull > span { font-size: clamp(9.5px, 16cqi, 13px) !important; letter-spacing: -0.02em !important; }
      .mzd #mzExit { display: none !important; }`;
    document.head.append(st);
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', () => { hook(); v80(); }); else { hook(); v80(); }
})();"""
# Desde la v82, al abrir sin sesión se pide iniciarla: todas las pruebas (también las que hacen su propio contexto) van como
# quien ya dijo «Ahora no» en esta visita; las que lo prueban piden el contexto con _pedir=True (ctx(..., pedir=True)).
from playwright.sync_api._generated import Browser as _Browser
_new_context = _Browser.new_context
def _new_context_sin_pedir(self, *a, _pedir=False, **kw):
    c = _new_context(self, *a, **kw)
    if not _pedir: c.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); } catch (e) {}")
    return c
_Browser.new_context = _new_context_sin_pedir
def ctx(b, seen=True, ver='rv', modo='estudio', pedir=False, **kw):
    kw.setdefault('service_workers', 'block')      # las pruebas de siempre, sin el service worker de la app
    c = b.new_context(_pedir=pedir, **kw)
    if modo:   # las pruebas de siempre abren los enlaces en Estudio (desde la v77, la app abre en Lectura); modo=None: como la app
        c.add_init_script("try { if (!localStorage.getItem('conexiones-biblia-modo')) localStorage.setItem('conexiones-biblia-modo', '%s'); } catch (e) {}" % modo)
        c.add_init_script(OLD_MZ)
    if seen:   # como quien ya vio los consejos de la versión nueva (para que la tarjeta no mueva lo demás)
        c.add_init_script("try { localStorage.setItem('conexiones-biblia-version', '99999'); } catch (e) {}")
    if ver:    # como quien ya eligió esa versión: las pruebas de siempre se hicieron con la RV1909 (la primera vez, la página abre en la BES)
        c.add_init_script("try { if (!localStorage.getItem('conexiones-biblia-traduccion')) localStorage.setItem('conexiones-biblia-traduccion', '%s'); } catch (e) {}" % ver)
    c.route('**/fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', headers=CORS, body=css_for(r.request.url)))
    # v84: la configuración (el engrane) carga el botón de Google; aquí no hay internet: un archivo vacío (sin errores en la consola).
    # Las pruebas de la cuenta ponen el suyo después (el último que se pone es el que vale).
    c.route('https://accounts.google.com/gsi/client', lambda r: r.fulfill(status=200, content_type='application/javascript', body='/* sin Google */'))
    c.route('**/fonts.gstatic.com/local/**', lambda r: r.fulfill(status=200, content_type='font/woff2', headers=CORS, path=font_file(r.request.url)))
    return c
def estudio(p, timeout=60000):
    """Desde la v77 la app abre (sin enlace) en Lectura, en el último pasaje (la primera vez, Juan 1). Las pruebas de
    antes abrían la página vacía en Estudio y luego buscaban: esto espera a que abra y pasa a Estudio (y queda guardado)."""
    p.wait_for_selector('#listBody .rd-v', timeout=timeout)
    p.evaluate("() => { const b = document.querySelector('#modeSeg [data-mode=\"estudio\"]'); if (b.getAttribute('aria-pressed') !== 'true') b.click(); }")
    p.wait_for_selector('#listBody .ls-grp', timeout=timeout); p.wait_for_timeout(300)
def wait(p):
    p.wait_for_selector('#listBody .ls-grp', timeout=60000)
    p.wait_for_function("!document.querySelector('#listBody .lv-txt.wait') && !document.getElementById('lsCopy').disabled", timeout=60000)
    p.evaluate('document.fonts.ready'); p.wait_for_timeout(800)
if __name__ == '__main__':
    tag, base = sys.argv[1], sys.argv[2]
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        c = ctx(b, viewport={'width': 412, 'height': 915}, device_scale_factor=2, is_mobile=True, has_touch=True)
        p = c.new_page()
        p.goto(base + '#mateo-7:7'); wait(p)
        print(tag, p.evaluate("[document.fonts.check('16px Literata'), document.fonts.check('16px \"EB Garamond\"'), getComputedStyle(document.querySelector('.lv-txt')).fontFamily, [...document.querySelectorAll('.lv-row')].filter(r => r.classList.contains('trunc')).length, document.querySelector('h1').getBoundingClientRect().height]"))
        p.screenshot(path=f'../shots28/font_{tag}_m.png')
        p.goto(base + '#juan-3'); wait(p)
        p.screenshot(path=f'../shots28/font_{tag}_cap.png')
        c.close(); b.close()
# Desde la v84, la versión, el tamaño de letra, las palabras en rojo, el tema y la cuenta están en la configuración (el engrane,
# a la derecha de la barra de abajo): las pruebas de antes los cambian ahí (con un clic del programa: la barra puede estar escondida).
CFG_TAB = "document.querySelector('#tabbar .tab[data-tab=\"cfg\"]')"
def cfg_open(p):
    if not p.evaluate("document.getElementById('acctDlg').open"):
        p.evaluate("() => %s.click()" % CFG_TAB)
    p.wait_for_selector('#acctDlg[open]', timeout=10000); p.wait_for_timeout(150)
def cfg_close(p):
    if p.evaluate("document.getElementById('acctDlg').open"): p.evaluate("() => document.getElementById('acX').click()")
    p.wait_for_timeout(150)
def set_ver(p, ver, close=True):
    cfg_open(p); p.click('#cfgVer label:has(input[value="%s"])' % ver); p.wait_for_timeout(150)
    if close: cfg_close(p)
def set_size(p, tam, close=True):
    cfg_open(p); p.click('#cfgSize label:has(input[value="%s"])' % tam); p.wait_for_timeout(150)
    if close: cfg_close(p)
def set_wj(p, on, close=True):
    cfg_open(p)
    if p.evaluate("document.getElementById('cfgWj').checked") != bool(on): p.click('#cfgWj')
    p.wait_for_timeout(150)
    if close: cfg_close(p)
def cur_ver(p):    # la versión marcada en la configuración
    return p.evaluate("(document.querySelector('#cfgVer input:checked') || {}).value || ''")
def cur_size(p):
    return p.evaluate("(document.querySelector('#cfgSize input:checked') || {}).value || ''")
