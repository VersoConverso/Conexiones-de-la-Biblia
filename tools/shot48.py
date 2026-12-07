"""v48: la primera vez, la página abre en la Biblia en Español Sencillo (quien ya eligió una versión la conserva);
la barra de arriba aparece siempre pegada arriba (antes salía debajo del título y tapaba la cita del versículo)."""
import sys
sys.path.insert(0, '.')
from fontpeek import ctx
from fontpeek import cfg_open, cfg_close, set_ver, set_size, set_wj, cur_ver, cur_size   # v84: la configuración (el engrane de abajo)
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots48/'
import os; os.makedirs(OUT, exist_ok=True)
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:300] if info else ''))
    if not cond: fails.append(name)
BES91, RV91 = 'El día trece del duodécimo mes', 'Y en el mes duodécimo'
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    errs = []
    def newpage(ver=None, modo='estudio', w=412, h=780, tam='l'):
        c = ctx(b, ver=None, viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True)
        js = "try { localStorage.setItem('conexiones-biblia-modo', '%s'); localStorage.setItem('conexiones-biblia-tamano', '%s');" % (modo, tam)
        if ver: js += " localStorage.setItem('conexiones-biblia-traduccion', '%s');" % ver
        c.add_init_script(js + ' } catch (e) {}')
        p = c.new_page(); p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        return p
    def load(p, h, sel='#listBody .ls-grp .ls-vt'):
        p.goto(base + h); p.wait_for_selector(sel, timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(1500)
    VT = "() => { const v = document.querySelector('#listBody .ls-grp > .lv-head .lv-vt'); return v ? v.textContent : ''; }"
    STATE = """() => [(document.querySelector('#cfgVer input:checked') || {}).value || '', ({ rv: 'Reina-Valera 1909', bes: 'Español Sencillo', ambas: 'Las dos' })[(document.querySelector('#cfgVer input:checked') || {}).value] || '',
        [...document.querySelectorAll('#cfgVer input:checked'), ...document.querySelectorAll('#lsMenu [data-ver][aria-checked="true"]')].map(b => b.value || b.dataset.ver).join(','),
        localStorage.getItem('conexiones-biblia-traduccion')]"""   # v84: la versión, en la configuración (el engrane de abajo) y en ⋮

    # la primera vez: BES
    p = newpage(); load(p, '#ester-9')
    t, st = p.evaluate(VT), p.evaluate(STATE)
    check('la primera vez (sin versión elegida) el texto es la BES', t.startswith(BES91), t[:60])
    check('…y la configuración dice «Español Sencillo», marcada también en ⋮ (sin guardar nada todavía)', st == ['bes', 'Español Sencillo', 'bes,bes', None], st)
    p.screenshot(path=OUT + 'primera_vez.png')
    # al elegir la RV1909, se guarda y se queda al volver
    set_ver(p, 'rv'); p.wait_for_timeout(1400)
    check('al elegir la RV1909, cambia y se guarda', p.evaluate(VT).startswith(RV91) and p.evaluate(STATE)[3] == 'rv', p.evaluate(VT)[:40])
    p.reload(); p.wait_for_selector('#listBody .ls-grp .ls-vt', timeout=60000); p.wait_for_timeout(1500)
    check('…y al volver a abrir sigue en la RV1909', p.evaluate(VT).startswith(RV91) and p.evaluate(STATE)[0] == 'rv', p.evaluate(STATE))
    p.context.close()
    p = newpage('ambas'); load(p, '#ester-9')
    check('quien eligió «Las dos» la conserva', p.evaluate(STATE)[0] == 'ambas' and p.evaluate(VT).startswith('RV1909' + RV91), p.evaluate(STATE))   # con «Las dos», la etiqueta «RV1909» va antes del texto
    p.context.close()

    # la barra: siempre arriba, sin tapar la cita del versículo que se estudia
    BAR = """hb => { const h = document.querySelector('#resCard .ls-head'); window.scrollTo(0, h.getBoundingClientRect().bottom + scrollY - hb); }"""
    INFO = """() => { const h = document.querySelector('#resCard .ls-head'), bar = document.getElementById('rdRun'), lh = document.querySelector('#listBody .ls-grp > .lv-head');
        const hr = lh.querySelector('.lv-hr').getBoundingClientRect(), at = document.elementFromPoint(40, hr.top + hr.height / 2);
        return [bar.hidden ? null : Math.round(bar.getBoundingClientRect().top), Math.round(lh.getBoundingClientRect().top), !!(at && at.closest('.lv-head'))]; }"""
    p = newpage('bes'); load(p, '#ester-9')
    p.evaluate(BAR, 64); p.wait_for_timeout(400)      # (los botones del título justo a la vista: con 60, por fracciones de píxel, quedaban 1.3 px fuera)
    check('con el título a la vista, sin barra', p.evaluate(INFO)[0] is None, p.evaluate(INFO))
    for hb in (49, 30, 10, -20):
        p.evaluate(BAR, hb); p.wait_for_timeout(400)
        st = p.evaluate(INFO)
        check('al quedarle %d px al título: la barra arriba (0) y la cita «Ester 9:1» visible debajo' % max(hb, 0), st[0] == 0 and st[1] >= 50 and st[2], st)
        if hb == 30: p.screenshot(path=OUT + 'barra_arriba.png')
    p.context.close()
    p = newpage('bes', 'lectura'); load(p, '#ester-9', '#listBody .rd-v')
    for hb in (40, 5):
        p.evaluate(BAR, hb); p.wait_for_timeout(400)
        st = p.evaluate("() => { const bar = document.getElementById('rdRun'); return bar.hidden ? null : Math.round(bar.getBoundingClientRect().top); }")
        check('en Lectura también: la barra aparece arriba (%d px de título)' % hb, st == 0, st)
    p.context.close()
    check('sin errores en la consola', not errs, errs[:3])
    b.close()
print('FALLAS:', len(fails), fails)
