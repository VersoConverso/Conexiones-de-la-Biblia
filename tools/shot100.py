"""v100: «En voz alta» es la última etapa, aparte de «De memoria» (con un reconocimiento de voz simulado); también la v97 de la voz."""
import sys
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8794/t100.html'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
KEY = 'conexiones-biblia-memorizar'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
MOCK = """
window.__say = null; window.__err = null;
window.SpeechRecognition = window.webkitSpeechRecognition = class { constructor() { window.__rec = this; }
  start() { window.__started = (window.__started || 0) + 1; setTimeout(() => { if (window.__say != null && this.onresult) this.onresult({ results: [Object.assign([{ transcript: window.__say }], { isFinal: true })] }); if (window.__err && this.onerror) this.onerror({ error: window.__err }); if (window.__autoend) setTimeout(() => this.onend && this.onend(), 80); }, 60); }
  stop() { setTimeout(() => this.onend && this.onend(), 30); } abort() { this.aborted = 1; } };
"""
def tab(pg, k): pg.locator(f'#tabbar .tab[data-tab="{k}"]').first.click(); pg.wait_for_timeout(600)
def store(pg): return pg.evaluate(f"JSON.parse(localStorage.getItem('{KEY}') || '[]')")
def setup(b, w, h, theme, mock=True):
    ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme)
    ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); } catch (e) {}")
    ctx.add_init_script(MOCK if mock else "delete window.webkitSpeechRecognition; delete window.SpeechRecognition;")
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
    pg.goto(URL, wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    return ctx, pg
def fresh(pg, b=3, n=2, d_off=-1, k=4):
    T = pg.evaluate("__t.mzToday()"); V = pg.evaluate("__t.parsePassages('Salmos 23:1').blocks[0].v0")
    pg.evaluate(f"(a) => localStorage.setItem('{KEY}', JSON.stringify(a))", [{'v': V, 'x': 1, 'k': 'rv', 't': 1, 'b': b, 'd': T + d_off, 'r': T - 5, 'f': -1, 'n': n}])
    pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2500); tab(pg, 'mz')
    pg.locator('#mzUl .mzl-it').first.click(); pg.wait_for_timeout(1500)
    goto_mem(pg, k)
    return T
def goto_mem(pg, k=4):
    for _ in range(k): pg.evaluate("document.getElementById('mzOn').click()"); pg.wait_for_timeout(250)
    pg.wait_for_timeout(300)
def say(pg, text, err=None):
    pg.evaluate("([t, e]) => { window.__say = t; window.__err = e; }", [text, err])
    pg.click('#mzMic'); pg.wait_for_timeout(400)
def stop(pg): pg.click('#mzMic'); pg.wait_for_timeout(500)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'dark')]:
        ctx, pg = setup(b, w, h, theme); n = f'{w}x{h} {theme}'
        # 0. «De memoria»: solo las iniciales; luego, aparte, «En voz alta»
        T = fresh(pg, k=3)
        check(f'{n} De memoria: solo escribir, sin micrófono', pg.evaluate("__t.mz.p") == 'memoria' and pg.is_visible('#mzIn') and pg.is_visible('#mzHint') and not pg.is_visible('#mzMic'))
        check(f'{n} De memoria: «Siguiente nivel», sin «Listo»', pg.is_visible('#mzOn') and not pg.is_visible('#mzOk') and 'Decirlo en voz alta' in pg.get_attribute('#mzOn', 'title'))
        pg.evaluate("document.getElementById('mzDlg').classList.remove('mz-calm')")
        pg.screenshot(path=f'{OUT}/v100_de_memoria_{w}_{theme}.png')
        ini = pg.evaluate("__t.mz.ws.map((w) => w.c).join('')")
        pg.keyboard.type(ini); pg.wait_for_timeout(500)
        check(f'{n} De memoria: al terminar, el resultado', pg.is_visible('#mzRes') and '¡Perfecto!' in pg.inner_text('#mzRt'))
        pg.evaluate("document.getElementById('mzOn').click()"); pg.wait_for_timeout(400)
        check(f'{n} En voz alta: etapa aparte, solo el micrófono', pg.evaluate("__t.mz.p") == 'voz' and pg.is_visible('#mzMic') and not pg.is_visible('#mzIn') and not pg.is_visible('#mzHint') and not pg.is_visible('#mzRes'))
        check(f'{n} En voz alta: el texto oculto otra vez', pg.locator('#mzTx .mz-w.v').count() == 0 and pg.locator('#mzTx.p-memoria.p-voz').count() == 1)
        check(f'{n} En voz alta: es la última («Regresar» y «Listo»)', pg.is_visible('#mzOk') and pg.is_visible('#mzBack') and not pg.is_visible('#mzOn'))
        check(f'{n} En voz alta: no se abre el teclado', pg.evaluate("document.activeElement.id") != 'mzIn')
        pg.evaluate("document.getElementById('mzDlg').classList.remove('mz-calm')")
        pg.screenshot(path=f'{OUT}/v100_en_voz_alta_{w}_{theme}.png')
        T = fresh(pg)
        check(f'{n} voz: el micrófono se ofrece en «En voz alta»', pg.is_visible('#mzMic') and 'Decirlo en voz alta' in pg.inner_text('#mzMic'))
        full = pg.evaluate("__t.mz.plain"); words = full.split()
        # 1. completo, sin acentos ni mayúsculas ni signos
        import unicodedata
        flat = ''.join(c for c in unicodedata.normalize('NFD', full.lower()) if not unicodedata.combining(c))
        say(pg, flat)
        check(f'{n} voz: escuchando', pg.locator('#mzMic.on').count() == 1 and 'Terminar' in pg.inner_text('#mzMic') and flat[:20] in pg.inner_text('#mzVozT').lower().replace('á', 'a'))
        pg.screenshot(path=f'{OUT}/v100_voz_escuchando_{w}_{theme}.png')
        stop(pg)
        check(f'{n} voz: 100 %', 'Precisión: 100 %' in pg.inner_text('#mzVozT') and pg.locator('#mzTx .mz-w.mal').count() == 0 and pg.is_visible('#mzVozOk'), pg.inner_text('#mzVozT'))
        pg.screenshot(path=f'{OUT}/v100_voz_100_{w}_{theme}.png')
        pg.click('#mzVozOk'); pg.wait_for_timeout(500)
        it = store(pg)[0]
        check(f'{n} voz: calificar cuenta el repaso', 'Precisión: 100 %' in pg.inner_text('#mzRt') and it['b'] == 4 and it['r'] == T and it['n'] == 3, (it['b'], it['n'], pg.inner_text('#mzRt')))
        # 2. le faltan palabras
        T = fresh(pg)
        k = len(words) // 4
        part = ' '.join(words[:k] + words[k + 3:])
        say(pg, part); stop(pg)
        txt = pg.inner_text('#mzVozT'); bad0 = pg.locator('#mzTx .mz-w.mal').count()
        check(f'{n} voz: faltan 3 palabras, se marcan', bad0 == 3 and 'Precisión:' in txt and '3 palabras sin acertar' in txt, (bad0, txt))
        check(f'{n} voz: al calificar, el micrófono se esconde', not pg.is_visible('#mzMic'))
        pg.screenshot(path=f'{OUT}/v100_voz_fallas_{w}_{theme}.png')
        pg.locator('#mzTx .mz-w.mal').first.click(); pg.wait_for_timeout(200)
        check(f'{n} voz: tocar una en rosa la da por dicha', pg.locator('#mzTx .mz-w.mal').count() == bad0 - 1 and '2 palabras sin acertar' in pg.inner_text('#mzVozT'), pg.inner_text('#mzVozT'))
        pg.click('#mzVozAg'); pg.wait_for_timeout(400)
        check(f'{n} voz: Otra vez deja todo como al empezar', pg.locator('#mzTx .mz-w.mal, #mzTx .mz-w.ok').count() == 0 and not pg.is_visible('#mzIn') and pg.is_visible('#mzMic'))
        # 3. muy mal: no cuenta como acierto
        say(pg, ' '.join(words[:3])); stop(pg)
        pg.click('#mzVozOk'); pg.wait_for_timeout(500)
        it = store(pg)[0]
        check(f'{n} voz: con poca precisión baja y queda para hoy', it['b'] == 1 and it['d'] == T and 'Sigue practicando' in pg.inner_text('#mzRt'), (it['b'], it['d'] - T, pg.inner_text('#mzRt')))
        # 4. palabras de más no restan
        T = fresh(pg)
        say(pg, 'a ver eh ' + full + ' amén gracias'); stop(pg)
        check(f'{n} voz: palabras de más no restan, se avisan', 'Precisión: 100 %' in pg.inner_text('#mzVozT') and 'de más' in pg.inner_text('#mzVozT'), pg.inner_text('#mzVozT'))
        # 5. la cita no cuenta
        pg.click('#mzVozAg'); pg.wait_for_timeout(300)
        check(f'{n} voz: la cita (Salmos 23) no entra en lo calificado', pg.evaluate("__t.mz.ws.filter((w) => w.e.closest('.mz-ct')).length") > 0 and pg.evaluate("__t.mzScore('').n") == len(words))
        # 6. sin escuchar nada / sin permiso
        say(pg, ''); stop(pg)
        check(f'{n} voz: sin nada, lo dice y deja intentar otra vez', 'No se escuchó nada' in pg.inner_text('#mzVozT') and pg.is_visible('#mzMic') and not pg.is_visible('#mzVozOk'))
        say(pg, None, 'not-allowed'); stop(pg)
        check(f'{n} voz: sin permiso, lo dice', 'permiso' in pg.inner_text('#mzVozT'), pg.inner_text('#mzVozT'))
        say(pg, None, 'network'); stop(pg)
        check(f'{n} voz: sin internet, lo dice', 'conexión' in pg.inner_text('#mzVozT'), pg.inner_text('#mzVozT'))
        # 6b. el navegador corta por un silencio: sigue escuchando y junta lo dicho
        pg.click('#mzVozAg') if pg.is_visible('#mzVozAg') else None; pg.wait_for_timeout(200)
        half = len(words) // 2
        pg.evaluate("() => { window.__started = 0; window.__autoend = true; }")
        say(pg, ' '.join(words[:half])); pg.wait_for_timeout(300)
        pg.evaluate("(t) => { window.__say = t; window.__autoend = false; }", ' '.join(words[half:])); pg.wait_for_timeout(400)
        check(f'{n} voz: tras un silencio sigue escuchando', pg.evaluate("window.__started") >= 2 and pg.locator('#mzMic.on').count() == 1, pg.evaluate("window.__started"))
        stop(pg)
        check(f'{n} voz: junta lo dicho antes y después del silencio', 'Precisión: 100 %' in pg.inner_text('#mzVozT'), pg.inner_text('#mzVozT'))
        pg.click('#mzVozAg'); pg.wait_for_timeout(300)
        # 6c. Android: cada resultado final repite lo anterior
        pg.evaluate("() => { window.__say = null; window.__err = null; }"); pg.click('#mzMic'); pg.wait_for_timeout(200)
        pg.evaluate("(ws) => { const R = []; let acc = ''; for (const w of ws) { acc = (acc + ' ' + w).trim(); R.push(Object.assign([{ transcript: acc }], { isFinal: true })); } window.__rec.onresult({ results: R }); }", words)
        stop(pg)
        check(f'{n} voz: lo repetido de Android no cuenta como de más', 'Precisión: 100 %' in pg.inner_text('#mzVozT') and 'de más' not in pg.inner_text('#mzVozT'), pg.inner_text('#mzVozT'))
        # 6d. mientras escucha, los controles no se desvanecen
        pg.click('#mzVozAg'); pg.wait_for_timeout(200); say(pg, full); pg.wait_for_timeout(3600)
        check(f'{n} voz: mientras escucha, no se desvanece', not pg.evaluate("document.getElementById('mzDlg').classList.contains('mz-calm')"))
        stop(pg); pg.click('#mzVozAg'); pg.wait_for_timeout(200)
        # 7. al cambiar de paso se apaga el micrófono
        say(pg, full)
        pg.evaluate("document.getElementById('mzBack').click()"); pg.wait_for_timeout(300)
        check(f'{n} voz: al cambiar de paso, se apaga', pg.evaluate("window.__rec.aborted === 1") and pg.evaluate("__t.mz.voz == null"))
        # 8. de regreso en «De memoria», se escribe
        check(f'{n} voz: de regreso en De memoria, se escribe', pg.evaluate("__t.mz.p") == 'memoria' and pg.is_visible('#mzIn') and pg.evaluate("document.activeElement.id") == 'mzIn' and not pg.is_visible('#mzMic'))
        # 9. «Repasar los de hoy»: «Listo» (al final, en voz alta) pasa al siguiente
        V2 = pg.evaluate("__t.parsePassages('Juan 3:16').blocks[0].v0"); L = store(pg)
        L.append({'v': V2, 'x': 0, 'k': 'rv', 't': 2, 'b': 0, 'd': T, 'r': -1, 'f': -1, 'n': 0})
        pg.evaluate(f"(a) => localStorage.setItem('{KEY}', JSON.stringify(a))", L)
        pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2500); tab(pg, 'mz')
        pg.click('#mzGo'); pg.wait_for_timeout(1500); t1 = pg.inner_text('#mzTitle'); goto_mem(pg)
        check(f'{n} repasar los de hoy: al final, «Listo»', pg.evaluate("__t.mz.p") == 'voz' and pg.evaluate("!document.getElementById('mzOk').hidden"))
        pg.evaluate("document.getElementById('mzOk').click()"); pg.wait_for_timeout(1500)
        t2 = pg.inner_text('#mzTitle')
        check(f'{n} repasar los de hoy: «Listo» abre el siguiente, en «Leer»', t2 and t2 != t1 and pg.evaluate("__t.mz.p") == 'leer', (t1, t2))
        goto_mem(pg)
        pg.evaluate("document.getElementById('mzOk').click()"); pg.wait_for_timeout(600)
        check(f'{n} repasar los de hoy: el último, «Listo» cierra', not pg.evaluate("document.getElementById('mzDlg').open"))
        ctx.close()
    # sin reconocimiento de voz
    ctx, pg = setup(b, 390, 844, 'light', mock=False)
    fresh(pg, k=3)
    check('sin reconocimiento de voz: no se ofrece', not pg.is_visible('#mzMic') and pg.is_visible('#mzIn'))
    check('sin reconocimiento de voz: De memoria es la última («Listo»)', pg.evaluate("!document.getElementById('mzOk').hidden && document.getElementById('mzOn').hidden && __t.mz.p === 'memoria'"))
    pg.evaluate("document.getElementById('mzOn').click()"); pg.wait_for_timeout(300)
    check('sin reconocimiento de voz: no hay etapa de voz', pg.evaluate("__t.mz.p") == 'memoria')
    ctx.close(); b.close()
print('ERRORES:', errs if errs else 'ninguno')
