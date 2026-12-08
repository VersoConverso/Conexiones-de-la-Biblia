"""v97 (f): si no se puede guardar, el aviso se ve (antes se mandaba a la voz por un nombre repetido)."""
from playwright.sync_api import sync_playwright
errs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844})
    ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); } catch (e) {}")
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:8792/t97.html', wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
    pg.locator('#tabbar .tab[data-tab="mz"]').first.click(); pg.wait_for_timeout(500)
    pg.evaluate("() => { window.__spoke = 0; const s0 = speechSynthesis.speak.bind(speechSynthesis); speechSynthesis.speak = (u) => { window.__spoke++; }; const set0 = Storage.prototype.setItem; Storage.prototype.setItem = function (k, v) { if (k === 'conexiones-biblia-memorizar') throw new Error('lleno'); return set0.call(this, k, v); }; __t.mzStore(); }")
    pg.wait_for_timeout(300)
    t = pg.inner_text('#mzMsg'); sp = pg.evaluate('window.__spoke')
    ok = 'No se pudo guardar' in t and sp == 0
    print(('PASS' if ok else 'FAIL') + ' sin espacio: el aviso se ve y no se lee en voz alta', t, sp)
    if not ok: errs.append('aviso')
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
