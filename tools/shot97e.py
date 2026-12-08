"""v97 (e, lo de d adaptado a la línea de tiempo y la lista de versiones): confirmar en rojo, la cita sin guion, «Quitar de Memorizar», la versión y el estado del pasaje (con datos viejos)."""
import sys, json
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8792/t97.html'   # index.html con window.__t (mk_t97.py), para leer los datos
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'
KEY = 'conexiones-biblia-memorizar'
errs = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(extra) if extra else ''))
    if not ok: errs.append(name)
def tab(pg, k): pg.locator(f'#tabbar .tab[data-tab="{k}"]').first.click(); pg.wait_for_timeout(600)
def store(pg): return pg.evaluate(f"JSON.parse(localStorage.getItem('{KEY}') || '[]')")
def row(pg, lab): return pg.locator('#mzUl li', has=pg.locator('.stl-t', has_text=lab)).first
def edit(pg, lab):
    row(pg, lab).locator('.row-mb').click(); pg.locator('#rowMenu button', has_text='Editar').click(); pg.wait_for_timeout(900)
def close(pg):
    pg.click('#mzX'); pg.wait_for_timeout(400)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h, theme in [(390, 844, 'light'), (320, 568, 'dark'), (1280, 800, 'dark')]:
        ctx = b.new_context(viewport={'width': w, 'height': h}, color_scheme=theme)
        ctx.add_init_script("try { sessionStorage.setItem('conexiones-biblia-pedir-sesion', '1'); localStorage.setItem('conexiones-biblia-version', '999'); } catch (e) {}")
        ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
        pg.goto(URL, wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        n = f'{w}x{h} {theme}'
        V = pg.evaluate("(qs) => qs.map((q) => __t.parsePassages(q).blocks[0].v0)", ['Juan 3:16', 'Salmos 23:1', 'Romanos 8:28', 'Filipenses 4:13', 'Deuteronomio 12:25', 'Mateo 5:3'])
        T = pg.evaluate("__t.mzToday()")
        old = [   # como se guardaban antes (sin estado)
            {'v': V[0], 'x': 0, 'k': 'rv', 't': 1, 'b': 0, 'd': T, 'r': -1, 'f': -1, 'n': 0},                       # Nuevo
            {'v': V[1], 'x': 2, 'k': 'rv', 't': 2, 'b': 0, 'd': T, 'r': -1, 'f': T - 1, 'n': 0, 'g': 'Jóvenes', 'gt': 5, 'nt': 'Menores'},  # falló una vez: Aprendiendo
            {'v': V[2], 'x': 0, 'k': 'bes', 't': 3, 'b': 2, 'd': T + 2, 'r': T, 'f': -1, 'n': 2, 'u': 1700000000000},   # Aprendiendo
            {'v': V[3], 'x': 0, 'k': 'rv', 't': 4, 'b': 4, 'd': T - 1, 'r': T - 8, 'f': -1, 'n': 4},                  # En repaso (para hoy)
            {'v': V[4], 'x': 1, 'k': 'bes', 't': 5, 'b': 7, 'd': T + 50, 'r': T - 10, 'f': -1, 'n': 8, 'c': 'Texto mío', 'cv': 'RV1960'},  # Memorizado
            {'v': V[5], 'x': 0, 'k': 'rv', 't': 6, 'b': 0, 'd': T, 'r': -1, 'f': -1, 'n': 0},
            {'basura': 1}
        ]
        pg.evaluate(f"(a) => localStorage.setItem('{KEY}', JSON.stringify(a))", old)
        pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        tab(pg, 'mz'); pg.wait_for_timeout(600)
        L = pg.evaluate("__t.mzLoad().map((it) => ({ ...it }))")
        same = all(all(L[i][k] == old[i][k] for k in old[i]) for i in range(6))
        check(f'{n} datos viejos: se leen completos y sin cambios', len(L) == 6 and same and not any('pa' in x for x in L))
        stg = pg.evaluate("__t.mzLoad().map(__t.mzStage)")
        check(f'{n} datos viejos: estado por su avance', stg == ['nuevo', 'apr', 'apr', 'rep', 'mem', 'nuevo'], stg)
        pills = [row(pg, lab).locator('.mz-st').inner_text() for lab in ('Juan 3:16', 'Salmos 23:1', 'Romanos 8:28', 'Filipenses 4:13', 'Deuteronomio 12:25', 'Mateo 5:3')]
        check(f'{n} la fila muestra el estado', pills == ['Nuevo', 'Aprendiendo', 'Aprendiendo', 'En repaso', 'Memorizado', 'Nuevo'], pills)
        due0 = pg.evaluate("__t.mzLoad().filter((it) => __t.mzDue(it)).length")
        pg.screenshot(path=f'{OUT}/v97_estados_lista_{w}_{theme}.png')
        # el panel: Juan 3:16
        edit(pg, 'Juan 3:16')
        ct = pg.locator('#mzTx .mz-ct')
        check(f'{n} la cita, sin guion', ct.count() == 1 and '—' not in ct.inner_text() and ct.inner_text().strip().startswith('Juan'), ct.inner_text() if ct.count() else '')
        check(f'{n} versión: la RV1909 marcada', pg.input_value('#mzVerSel') == 'rv' and pg.locator('#mzVerSel option').count() == 2)
        check(f'{n} estado: Nuevo marcado', pg.get_attribute('#mzSts [data-s="nuevo"]', 'aria-checked') == 'true' and pg.is_visible('#mzStW') and pg.locator('#mzSts li').count() == 4 and pg.locator('#mzSts .mz-dot svg').count() == 4)
        dl = pg.locator('#mzDel')
        check(f'{n} «Quitar de Memorizar» con cesto', dl.inner_text().strip() == 'Quitar de Memorizar' and dl.locator('.tri').count() == 1)
        pg.locator('#mzStW').scroll_into_view_if_needed(); pg.wait_for_timeout(200)
        pg.screenshot(path=f'{OUT}/v97_estado_panel_{w}_{theme}.png')
        # En pausa (interruptor aparte)
        pg.check('#mzPause'); pg.wait_for_timeout(300)
        it = store(pg)[0]
        check(f'{n} En pausa: se guarda y sale de los de hoy', it.get('pa') == 1 and it['b'] == 0 and pg.evaluate("__t.mzLoad().filter((it) => __t.mzDue(it)).length") == due0 - 1)
        check(f'{n} En pausa: la línea de tiempo lo muestra y conserva la etapa', pg.locator('#mzSts.paused li.cur').count() == 1 and pg.get_attribute('#mzSts [data-s="nuevo"]', 'aria-checked') == 'true')
        pg.screenshot(path=f'{OUT}/v97_estado_pausa_{w}_{theme}.png')
        pg.uncheck('#mzPause'); pg.wait_for_timeout(300)
        check(f'{n} quitar la pausa: vuelve a tocar hoy', 'pa' not in store(pg)[0] and pg.evaluate("__t.mzLoad().filter((it) => __t.mzDue(it)).length") == due0)
        # Memorizado a mano
        pg.click('#mzSts [data-s="mem"]'); pg.wait_for_timeout(300)
        it = store(pg)[0]
        check(f'{n} Memorizado a mano: repaso espaciado', it['b'] == 6 and it['d'] == T + 30, (it['b'], it['d'] - T))
        check(f'{n} línea de tiempo: lo pasado marcado y lo actual resaltado', pg.locator('#mzSts li.done').count() == 3 and pg.locator('#mzSts li.cur').count() == 1)
        pg.check('#mzPause'); pg.wait_for_timeout(200); pg.click('#mzSts [data-s="rep"]'); pg.wait_for_timeout(200)
        it = store(pg)[0]
        check(f'{n} pausa + otra etapa: sigue en pausa y la etapa cambia', it.get('pa') == 1 and it['b'] == 5 and pg.get_attribute('#mzSts [data-s="rep"]', 'aria-checked') == 'true')
        pg.uncheck('#mzPause'); pg.wait_for_timeout(200); pg.click('#mzSts [data-s="mem"]'); pg.wait_for_timeout(200)
        pg.click('#mzSts [data-s="nuevo"]'); pg.wait_for_timeout(200)
        it = store(pg)[0]
        check(f'{n} Nuevo a mano: empieza de cero', it['b'] == 0 and it['n'] == 0 and it['d'] == T)
        # la versión
        tx0 = pg.inner_text('#mzTx')
        pg.select_option('#mzVerSel', 'bes'); pg.wait_for_timeout(1500)
        S = store(pg)
        check(f'{n} versión: cambia a la BES en el mismo lugar', S[0]['k'] == 'bes' and S[0]['v'] == V[0] and len(S) == 6 and pg.input_value('#mzVerSel') == 'bes')
        tx1 = pg.inner_text('#mzTx')
        check(f'{n} versión: el texto cambia al de la BES', tx1 != tx0 and 'Cargando' not in tx1 and 'Español Sencillo' in pg.inner_text('#mzMeta'), tx1[:60])
        pg.screenshot(path=f'{OUT}/v97_version_{w}_{theme}.png')
        close(pg)
        edit(pg, 'Salmos 23:1')
        pg.select_option('#mzVerSel', 'bes'); pg.wait_for_timeout(1500)
        S = store(pg)
        it = [x for x in S if x['v'] == V[1]][0]
        check(f'{n} versión: conserva grupo, nota y avance', it['k'] == 'bes' and it.get('g') == 'Jóvenes' and it.get('nt') == 'Menores' and it['f'] == T - 1)
        close(pg)
        # ya estaba en la otra versión
        pg.evaluate("(v) => { __t.mzAdd(v, 0, 'bes'); }", V[3]); pg.wait_for_timeout(200)
        pg.evaluate("__t.mzListRender()")
        edit(pg, 'Filipenses 4:13')
        k0 = pg.evaluate("__t.mz.it.k")
        pg.select_option('#mzVerSel', 'bes' if k0 == 'rv' else 'rv'); pg.wait_for_timeout(1200)
        check(f'{n} versión: si ya lo tenías, se abre ese', len([x for x in store(pg) if x['v'] == V[3]]) == 2 and 'Ya tenías' in pg.inner_text('#mzMeta'), pg.inner_text('#mzMeta'))
        close(pg)
        # una versión nueva (a futuro): se lee y aparece en la lista
        pg.evaluate("__t.VERS.xyz = { dir: 'data/bes/', name: 'Versión de prueba', short: 'VDP' }")
        pg.evaluate("localStorage.setItem('conexiones-biblia-memorizar', JSON.stringify([{ v: __t.mzLoad()[0].v, x: 0, k: 'xyz', t: 1, b: 0, d: 0, r: -1, f: -1, n: 0 }, ...JSON.parse(localStorage.getItem('conexiones-biblia-memorizar'))])); __t.reset();")
        check(f'{n} versión futura: un pasaje con otra versión se lee', pg.evaluate("__t.mzLoad()[0].k") == 'xyz')
        pg.evaluate("delete __t.VERS.xyz; localStorage.setItem('conexiones-biblia-memorizar', JSON.stringify(JSON.parse(localStorage.getItem('conexiones-biblia-memorizar')).filter((x) => x.k !== 'xyz'))); __t.reset(); __t.mzListRender()")
        # quitar de Memorizar, con pregunta en rojo
        edit(pg, 'Mateo 5:3')
        pg.locator('#mzDel').scroll_into_view_if_needed(); pg.click('#mzDel'); pg.wait_for_timeout(200)
        q = pg.locator('#mzDelQ')
        check(f'{n} Quitar: pregunta antes', q.is_visible() and 'Mateo 5:3' in q.inner_text() and not pg.is_visible('#mzDel'))
        bg = pg.evaluate("getComputedStyle(document.getElementById('mzDelOk')).backgroundColor")
        dg = pg.evaluate("(() => { const d = document.createElement('i'); d.style.color = 'var(--danger)'; document.body.append(d); const c = getComputedStyle(d).color; d.remove(); return c; })()")
        check(f'{n} Quitar: el botón de confirmar es rojo', bg == dg, (bg, dg))
        pg.wait_for_timeout(300)
        pg.screenshot(path=f'{OUT}/v97_quitar_{w}_{theme}.png')
        pg.click('#mzDelNo'); pg.wait_for_timeout(150)
        check(f'{n} Quitar: Cancelar no quita', pg.is_visible('#mzDel') and not q.is_visible() and any(x['v'] == V[5] for x in store(pg)))
        pg.click('#mzDel'); pg.click('#mzDelOk'); pg.wait_for_timeout(600)
        check(f'{n} Quitar: lo quita', not any(x['v'] == V[5] for x in store(pg)))
        if pg.evaluate("document.getElementById('mzDlg').open"): close(pg)
        # el ⋮ Borrar: confirmar en rojo
        pg.wait_for_timeout(300)
        row(pg, 'Romanos 8:28').locator('.row-mb').click(); pg.locator('#rowMenu button', has_text='Borrar').click(); pg.wait_for_timeout(200)
        bg = pg.evaluate("getComputedStyle(document.querySelector('.row-q .mzl-yes')).backgroundColor")
        check(f'{n} ⋮ Borrar: confirmar en rojo', bg == dg, bg)
        pg.screenshot(path=f'{OUT}/v97_borrar_rojo_{w}_{theme}.png')
        pg.locator('.row-q .btn', has_text='Cancelar').click()
        # sincronizar: la pausa viaja y lo que llega se respeta
        pg.evaluate("(() => { const it = __t.mzLoad()[0]; it.pa = 1; __t.mzStore(); })()")
        ent = pg.evaluate("[...__t.syEntries(__t.SY.find((d) => d.c === 'memorizar')).values()].map((j) => JSON.parse(j))")
        check(f'{n} sincronizar: la pausa va en lo que se sube', any(x.get('pa') == 1 for x in ent))
        pg.evaluate("__t.reset()")
        check(f'{n} al volver a leer, la pausa sigue', pg.evaluate("__t.mzStage(__t.mzLoad()[0])") == 'pausa')
        check(f'{n} compartir: el enlace no lleva el estado', pg.evaluate("(() => { const it = __t.mzLoad()[0], { pa, ...r } = it; return __t.mzHash(it) === __t.mzHash(r); })()"))
        ctx.close()
    b.close()
print('ERRORES:', errs if errs else 'ninguno')
