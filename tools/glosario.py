"""Imágenes con los nombres de las partes de la página (para hablar de ellas con los mismos nombres)."""
import sys, os, re, json, textwrap
sys.path.insert(0, '.'); sys.path.insert(0, './rojo')
from fontpeek import ctx
import vref
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../glosario/'
os.makedirs(OUT, exist_ok=True)
F = '/usr/share/fonts/truetype/dejavu/'
fB = lambda n: ImageFont.truetype(F + 'DejaVuSans-Bold.ttf', n)
fR = lambda n: ImageFont.truetype(F + 'DejaVuSans.ttf', n)
RED = (214, 48, 49)
MOCK = re.search(r"MOCK = r'''(.*?)'''", open('./shot41.py', encoding='utf-8').read(), re.S).group(1)
A25 = vref.parse_usfm_ref('ACT 24:25')
RECT = """(sels) => sels.map((ss) => { let r = null; for (const s of ss.split('|')) { const e = document.querySelector(s); if (!e) continue; const b = e.getBoundingClientRect(); if (!b.width) continue;
  r = r ? { l: Math.min(r.l, b.left), t: Math.min(r.t, b.top), r: Math.max(r.r, b.right), b: Math.max(r.b, b.bottom) } : { l: b.left, t: b.top, r: b.right, b: b.bottom }; } return r; })"""

def wrap(draw, text, font, width):
    words, lines, cur = text.split(' '), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=font) <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def annotate(png, rects, items, title, name, dpr=2, crop=None):
    im = Image.open(png).convert('RGB')
    if crop: im = im.crop((0, 0, im.width, min(im.height, crop * dpr)))
    W = im.width
    d = ImageDraw.Draw(im)
    for i, (r, it) in enumerate(zip(rects, items), 1):
        if not r: print('   sin', it[0]); continue
        pad = it[2] if len(it) > 2 else 3
        x0, y0, x1, y1 = (r['l'] - pad) * dpr, (r['t'] - pad) * dpr, (r['r'] + pad) * dpr, (r['b'] + pad) * dpr
        x0, x1 = max(3, x0), min(W - 3, x1)
        d.rounded_rectangle((x0, y0, x1, y1), radius=12, outline=RED, width=5)
        cx, cy = min(max(x0, 26), W - 26), max(y0, 26)                       # el número, en la esquina de arriba a la izquierda
        if len(it) > 3 and it[3] == 'right': cx = min(max(x1, 26), W - 26)
        d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=RED, outline=(255, 255, 255), width=3)
        t = str(i); fw = d.textlength(t, font=fB(26))
        d.text((cx - fw / 2, cy - 15), t, font=fB(26), fill=(255, 255, 255))
    # la leyenda
    tmp = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    tw, rows = W - 2 * 36, []
    for i, it in enumerate(items, 1):
        nm, ds = it[0], it[1]
        rows.append((i, wrap(tmp, nm, fB(29), tw - 70), wrap(tmp, ds, fR(26), tw - 70)))
    h = 36 + 50 + sum(len(a) * 36 + len(b) * 33 + 22 for _, a, b in rows) + 24
    leg = Image.new('RGB', (W, h), (250, 250, 250))
    g = ImageDraw.Draw(leg)
    g.line((0, 0, W, 0), fill=(200, 200, 200), width=2)
    g.text((36, 30), title, font=fB(34), fill=(25, 25, 25))
    y = 36 + 56
    for i, a, b in rows:
        g.ellipse((36, y + 2, 36 + 40, y + 42), fill=RED)
        t = str(i); fw = g.textlength(t, font=fB(24)); g.text((56 - fw / 2, y + 8), t, font=fB(24), fill=(255, 255, 255))
        yy = y
        for ln in a: g.text((36 + 62, yy), ln, font=fB(29), fill=(25, 25, 25)); yy += 36
        for ln in b: g.text((36 + 62, yy), ln, font=fR(26), fill=(90, 90, 90)); yy += 33
        y = yy + 22
    out = Image.new('RGB', (W, im.height + h), (255, 255, 255))
    out.paste(im, (0, 0)); out.paste(leg, (0, im.height))
    out.save(OUT + name, optimize=True)
    print('  ', name, out.size)

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    def page(h=844, mode='estudio', items=None, mock=False, seen=True):
        c = ctx(b, seen=seen, ver='bes', viewport={'width': 390, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True)
        js = "localStorage.setItem('conexiones-biblia-modo', '%s');" % mode
        if items is not None: js += "localStorage.setItem('conexiones-biblia-memorizar', %s);" % json.dumps(json.dumps(items))
        c.add_init_script("try { if (!sessionStorage.getItem('g')) { sessionStorage.setItem('g', 1); %s } } catch (e) {}" % js)
        if mock: c.add_init_script(MOCK)
        return c, c.new_page()

    # 1. la página (Estudio), arriba
    c, p = page()
    p.goto(base + '#hechos-24:25'); p.wait_for_selector('#listBody .lv-head .lv-hr', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(900)
    its = [('Título de la página', 'Conexiones de la Biblia.'),
           ('Buscador', '«Pasajes a estudiar»: escribe una cita o unas palabras y toca «Ver».'),
           ('Modo', 'Estudio (cada versículo con sus conexiones) o Lectura (de corrido).'),
           ('Botón de la versión', 'RV1909, BES o Las dos.'),
           ('Botón «Aa»', 'Tamaño de letra y palabras de Dios en rojo.'),
           ('Ordenar y Filtros', 'Solo en Estudio: el orden de las conexiones y cuáles se ven.'),
           ('Encabezado del pasaje', 'Lo que buscaste («Hechos 24:25») y cuántas conexiones tiene.'),
           ('Botones del pasaje', '← → versículo o capítulo anterior y siguiente, la bocina (escuchar) y el menú ⋮.', 3, 'right'),
           ('Renglón del versículo', 'La cita (o solo el número), «Griego» o «Hebreo», el + y, a la derecha, cuántas conexiones tiene (tócalo para mostrarlas u ocultarlas).'),
           ('Texto del versículo', 'Tócalo para abrir su hoja.'),
           ('Conexión', 'Otro pasaje relacionado: su cita, sus votos y su texto. Tócala para abrir su hoja.')]
    sels = ['h1', '#jump|#jumpGo', '#modeSeg', '#verBtn', '#sizeBtn', '#lsort|#fltBtn', '#lsTitle|#lsSub', '#chNav|#lsListen|#lsMenuBtn',
            '#listBody .ls-grp .lv-h1', '#listBody .ls-grp .lv-vt', '#listBody .lv-refs > li:first-child']
    rects = p.evaluate(RECT, sels)
    p.screenshot(path='/tmp/g1.png')
    annotate('/tmp/g1.png', rects, its, '1. La página (en Estudio)', '1-pagina.png')
    c.close()

    # 2. al bajar: la barra de arriba, el encabezado fijo, la flecha y la barra de la voz
    c, p = page(mock=True)
    p.goto(base + '#hechos-24'); p.wait_for_selector('#listBody .lv-head .lv-hr', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(900)
    p.evaluate("(v) => { const e = document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"]'); scrollTo(0, scrollY + e.getBoundingClientRect().top - 50 + 260); }", A25); p.wait_for_timeout(500)
    p.evaluate("() => scrollBy(0, 400)"); p.wait_for_timeout(200)
    for _ in range(3): p.mouse.wheel(0, -140); p.wait_for_timeout(80)
    p.wait_for_timeout(250)
    p.tap('#rdListen'); p.wait_for_timeout(500)
    p.evaluate("() => window.__tts && (window.__tts.hold = true)")
    its = [('Barra de arriba', 'Aparece al bajar: la cita del versículo que vas leyendo (cambia en cuanto su texto queda debajo de ella), ← →, la bocina y el menú ⋮.'),
           ('Encabezado fijo del versículo', 'El número y el texto del versículo se quedan arriba mientras pasan sus conexiones.'),
           ('Conexiones del versículo', 'Pasan por debajo del encabezado fijo.'),
           ('Flecha para ir arriba', 'Aparece unos segundos al subir (en textos largos) y lleva al principio.', 3, 'right'),
           ('Barra de la voz', 'Abajo, mientras escuchas: lo que se lee, anterior, pausa, siguiente, la velocidad y la voz.')]
    sels = ['#rdRun', '#listBody .ls-grp.lv .lv-head', '#listBody .ls-grp.lv .ls-box', '#toTop', '#tts']
    rects = p.evaluate("""(sels) => { const out = []; const bar = 50;
      const g = [...document.querySelectorAll('#listBody .ls-grp.lv')].find((x) => { const r = x.getBoundingClientRect(); return r.top < bar + 5 && r.bottom > bar + 120; });
      const R = (e) => { if (!e) return null; const b = e.getBoundingClientRect(); return b.width ? { l: b.left, t: b.top, r: b.right, b: b.bottom } : null; };
      out.push(R(document.getElementById('rdRun')));
      const h = g && g.querySelector('.lv-head'); out.push(R(h));
      const bx = g && g.querySelector('.ls-box'); const r = R(bx); if (r && h) { r.t = Math.max(r.t, h.getBoundingClientRect().bottom + 2); r.b = Math.min(r.b, innerHeight - 90); } out.push(r);
      out.push(R(document.getElementById('toTop'))); out.push(R(document.getElementById('tts'))); return out; }""", sels)
    p.screenshot(path='/tmp/g2.png')
    annotate('/tmp/g2.png', rects, its, '2. Al bajar por la página', '2-al-bajar.png')
    c.close()

    # 3. la hoja del versículo (de una conexión: con «Ver sus conexiones» y sus conexiones más votadas)
    c, p = page(h=1000)
    p.goto(base + '#hechos-24:25'); p.wait_for_selector('#listBody .lv-head .lv-hr', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(900)
    p.tap('#listBody .lv-refs > li:first-child .lv-go'); p.wait_for_timeout(800)
    its = [('Encabezado de la hoja', 'La cita y × para cerrar. Deslízalo hacia abajo para cerrarla.'),
           ('Texto', 'El versículo completo (en una conexión, también de qué versículo es conexión y sus votos).'),
           ('«Ver sus conexiones»', 'Lo estudia con sus referencias (no aparece si ya están a la vista).'),
           ('Botones de acción', 'Leer capítulo, Escuchar, Copiar, Compartir y Proyectar.'),
           ('Colores', 'El marcador: tócalo otra vez (o ⊘) para quitarlo.'),
           ('Lo tuyo del versículo', 'Escribir una nota, Agregar a un estudio y Memorizar.'),
           ('Conexiones más votadas', 'Las tres primeras; «Ver las …» abre todas.')]
    sels = ['#rdSheet .rds-top', '#rdsMeta|#rdsTxt', '#rdsStudy', '#rdSheet .rds-acts', '#rdsMk', '#rdSheet .mk-acts', '#rdsRefsSec']
    rects = p.evaluate(RECT, sels)
    p.screenshot(path='/tmp/g3.png')
    annotate('/tmp/g3.png', rects, its, '3. La hoja del versículo', '3-hoja.png')
    c.close()
    # 4. la ventana de Memorizar
    c, p = page()
    p.goto(base + '#hechos-24'); p.wait_for_selector('#listBody .lv-head .lv-hr', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(900)
    p.evaluate("(v) => document.querySelector('#listBody .ls-grp[data-v=\"' + v + '\"]').scrollIntoView({ block: 'center' })", A25); p.wait_for_timeout(300)
    p.tap('#listBody .ls-grp[data-v="%d"] .lv-vt' % A25); p.wait_for_timeout(700)
    p.tap('#rdsMz'); p.wait_for_timeout(800)
    its = [('Título', 'La cita que practicas.'),
           ('‹ ›', 'El versículo anterior y el siguiente, sin cerrar la ventana.', 3, 'right'),
           ('Cerrar', 'También con Esc o tocando fuera.', 3, 'right'),
           ('Aviso', 'La versión y cuándo toca el repaso (o «Agregar», si no está en tu lista).'),
           ('Pasos', 'Leer, Ocultar, Iniciales y De memoria.'),
           ('Indicación', 'Qué hacer en este paso.'),
           ('Texto para practicar', 'Según el paso: completo, con rayas, solo las iniciales o todo oculto.'),
           ('Botones del paso', 'Aquí: Escuchar y pasar al paso siguiente.')]
    sels = ['#mzTitle', '#mzDlg .mz-nav', '#mzX', '#mzMeta', '#mzSeg', '#mzTip', '#mzTx', '#mzLeer']
    rects = p.evaluate(RECT, sels)
    p.screenshot(path='/tmp/g4.png')
    annotate('/tmp/g4.png', rects, its, '4. La ventana de Memorizar', '4-memorizar.png')
    c.close()

    # 5. el menú ⋮ (con el orden nuevo)
    c, p = page(h=1240)
    p.goto(base + '#hechos-24'); p.wait_for_selector('#listBody .lv-head .lv-hr', timeout=60000); p.evaluate('document.fonts.ready'); p.wait_for_timeout(900)
    p.evaluate("() => { const b = document.getElementById('lsMenuBtn'); scrollTo(0, scrollY + b.getBoundingClientRect().top - 20); }"); p.wait_for_timeout(300)
    p.tap('#lsMenuBtn'); p.wait_for_timeout(400)
    rects = p.evaluate("""() => { const m = document.getElementById('lsMenu'), kids = [...m.children].filter((e) => !e.hidden && e.offsetParent);
      const R = (a, z) => { const x = a.getBoundingClientRect(), y = z.getBoundingClientRect(); return { l: x.left + 2, t: x.top, r: x.right - 2, b: y.bottom }; };
      const idx = (id) => kids.indexOf(document.getElementById(id));
      const seps = kids.map((e, i) => e.classList.contains('mn-sep') ? i : -1).filter((i) => i >= 0);
      const a = idx('mnPas'), bb = idx('mnMine'), cc = idx('mnView'), s1 = seps[0], s2 = seps[1], s3 = seps[2];
      return [R(kids[a], kids[bb - 1]), R(kids[bb], kids[cc - 1]), R(kids[cc], kids[s1 - 1]), R(kids[s1 + 1], kids[s2 + 1]), R(kids[s3 + 1], kids[s3 + 1])]; }""")
    its = [('Este pasaje', 'Lo que se hace con lo que estás viendo: ver o leer el capítulo completo, compartir, copiar, proyectar, agregar a un estudio y memorizar.'),
           ('Lo tuyo', 'Mis notas y marcadores, Mis estudios y Mis versículos de memoria (con cuántos tocan hoy).'),
           ('Vista', 'Solo en Estudio: Mostrar u ocultar conexiones, Ver compacto y Ver textos completos.'),
           ('Texto', 'Tamaño de letra, versión y palabras de Dios en rojo (lo mismo que «Aa» y el botón de la versión).'),
           ('Reportar un error', 'Al final, porque se usa poco.')]
    p.screenshot(path='/tmp/g5.png')
    annotate('/tmp/g5.png', rects, its, '5. El menú ⋮ (tres puntos)', '5-menu.png')
    c.close()

    # 6. la página de inicio (sin pasaje)
    c, p = page(items=[{'v': A25, 'x': 0, 'k': 'bes', 't': 1, 'b': 0, 'd': 0, 'r': -1, 'f': -1, 'n': 0}], seen=False)
    p.goto(base); p.wait_for_function("() => !document.getElementById('mzHome').hidden", timeout=60000); p.wait_for_timeout(600)
    p.evaluate("() => { localStorage.setItem('conexiones-biblia-ultimo', JSON.stringify({ q: 'Hechos 24', v: 0 })); }")
    its = [('Tarjetas de inicio', 'Al abrir la página sin un pasaje: Continuar donde te quedaste, Mis notas y marcadores, Mis estudios y Mis versículos de memoria.'),
           ('Versión nueva', 'Aparece una vez con cada versión: su número y tres consejos.')]
    sels = ['#resume|#mkHome|#stHome|#mzHome', '#news']
    rects = p.evaluate(RECT, sels)
    p.screenshot(path='/tmp/g6.png')
    annotate('/tmp/g6.png', rects, its, '6. La página de inicio', '6-inicio.png')
    c.close()
    b.close()
