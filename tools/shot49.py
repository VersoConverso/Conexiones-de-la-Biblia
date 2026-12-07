"""v49: al bajar, siempre hay controles a la vista: los botones del título o la barra de arriba (nunca un tramo sin ninguno),
y cuando aparece la barra tapa por completo los botones del título (no se ven dos juegos)."""
import sys
sys.path.insert(0, '.')
from fontpeek import ctx
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots49/'
import os; os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:300] if info else ''))
    if not cond: fails.append(name)
SWEEP = """async () => {
    const h = document.querySelector('#resCard .ls-head'), t = h.querySelector('.ls-tools'), bar = document.getElementById('rdRun');
    const y0 = h.getBoundingClientRect().top + scrollY, sin = [], dos = [];
    let first = null;
    for (let d = -60; d <= h.offsetHeight + 120; d += 1) {
      window.scrollTo(0, Math.max(0, y0 + d)); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      const tb = t.getBoundingClientRect(), shown = !bar.hidden && Math.round(bar.getBoundingClientRect().top) === 0;
      if (!(tb.top >= -1) && !shown) sin.push(d);                 /* ni los botones del título completos ni la barra */
      if (shown && tb.bottom > 50.5) dos.push(d);                  /* barra y botones del título a la vez */
      if (shown && first === null) first = [d, Math.round(tb.top), Math.round(h.getBoundingClientRect().bottom)];
    }
    return [document.getElementById('lsTitle').textContent, sin, dos, first];
}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    cases = [('lectura', '#1-tesalonicenses-1', '#listBody .rd-v', 412, 780, 'l'), ('estudio', '#1-tesalonicenses-1', '#listBody .ls-grp .ls-vt', 412, 780, 'l'),
             ('lectura', '#1-tesalonicenses-1', '#listBody .rd-v', 320, 640, 'xl'), ('estudio', '#ester-9', '#listBody .ls-grp .ls-vt', 412, 780, 'm'),
             ('lectura', '#juan-3', '#listBody .rd-v', 1200, 860, 'm'), ('estudio', '#juan-3', '#listBody .ls-grp .ls-vt', 1200, 860, 'm')]
    for modo, h, sel, w, hh, tam in cases:
        c = ctx(b, ver='bes', viewport={'width': w, 'height': hh}, device_scale_factor=2, is_mobile=w < 700, has_touch=w < 700)
        c.add_init_script("try { localStorage.setItem('conexiones-biblia-modo', '%s'); localStorage.setItem('conexiones-biblia-tamano', '%s'); } catch (e) {}" % (modo, tam))
        p = c.new_page(); p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        p.goto(base + h); p.wait_for_selector(sel, timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(1200)
        title, sin, dos, first = p.evaluate(SWEEP)
        tag = '%s, %s, %d px, letra %s' % (title, modo, w, tam)
        check(tag + ': siempre hay controles a la vista (botones del título o barra)', not sin, sin[:6])
        check(tag + ': cuando sale la barra, tapa los botones del título', not dos, dos[:6])
        print('     la barra aparece en', first)
        if modo == 'lectura' and w == 412:
            hd = p.evaluate("() => { const h = document.querySelector('#resCard .ls-head'); return h.getBoundingClientRect().top + scrollY; }")
            t0 = p.evaluate("() => document.querySelector('#resCard .ls-head .ls-tools').getBoundingClientRect().top - document.querySelector('#resCard .ls-head').getBoundingClientRect().top")
            p.evaluate("y => window.scrollTo(0, y)", hd + t0 + 3); p.wait_for_timeout(400)
            p.screenshot(path=OUT + 'barra_al_salir_los_botones.png')
        c.close()
    check('sin errores en la consola', not errs, errs[:3])
    b.close()
print('FALLAS:', len(fails), fails)
