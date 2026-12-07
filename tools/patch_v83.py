r"""v83: Memorizar, la práctica: la x de salir, sin el rojo (como los demás botones); y «Siguiente nivel»,
en verde, al centro de los botones de abajo (donde «Iniciar» en la configuración), con «Regresar» (←) a su izquierda
desde el segundo nivel y, en el último, «Listo» en su lugar. Ya no va en su propio renglón.
Uso: python3 patch_v83.py BASE.html SALIDA.html   (BASE: la v82 publicada)"""
import re, sys
base, out = sys.argv[1], sys.argv[2]
s = open(base, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:200])
    s = s.replace(old, new)

# ---- la x de salir: sin el rojo ----
rep(""".mz-xb { display: grid; place-items: center; width: 40px; height: 40px; padding: 0; border: 1px solid var(--danger); border-radius: 10px; background: var(--danger-bg); color: var(--danger); cursor: pointer; }   /* salir: rojo, con una x */""",
    """.mz-xb { display: grid; place-items: center; width: 40px; height: 40px; padding: 0; border: 1px solid var(--axis); border-radius: 10px; background: var(--surface); color: var(--ink); cursor: pointer; }   /* salir: una x, como los demás botones */""")
rep("""@media (hover: hover) { .mz-xb:hover { background: var(--danger); color: var(--surface); } }""",
    """@media (hover: hover) { .mz-xb:hover { background: var(--grid); } }""")

# ---- «Siguiente nivel» (y «Regresar» y «Listo»): al centro de los botones de abajo ----
m = re.search(r'\n      <div class="mz-next" id="mzNext">\n(        <button class="mz-t" type="button" id="mzBack".*?</button>)\n(        <button class="mz-t" type="button" id="mzOn".*?</button>)\n(        <button class="mz-t" type="button" id="mzOk".*?</button>)\n      </div>', s, re.S)
assert m
bk, on, ok = m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
on2 = on.replace('<button class="mz-t" type="button" id="mzOn"', '<button class="mz-t go" type="button" id="mzOn"')
ok2 = ok.replace('<button class="mz-t" type="button" id="mzOk"', '<button class="mz-t go" type="button" id="mzOk"')
assert on2 != on and ok2 != ok
s = s[:m.start()] + s[m.end():]
mm = re.search(r'(        <div class="mz-c mz-mid"><button class="mz-t go" type="button" id="mzFull".*?</button>)(</div>)', s)
assert mm
s = s[:mm.end(1)] + '\n          ' + bk + '\n          ' + on2 + '\n          ' + ok2 + '\n        ' + mm.group(2) + s[mm.end():]

rep("""/* abajo de la ventana, fijos (con el teclado abierto, justo arriba de él): lo de «Ocultar» y de «De memoria»; «Siguiente nivel», a
   lo ancho (desde el segundo nivel, con «Regresar» a su izquierda; en el último, «Listo»); y los controles en tres partes
   iguales: la bocina y su velocidad; al centro, nada («Iniciar», en la configuración); y compartir y la configuración. */""",
"""/* abajo de la ventana, fijos (con el teclado abierto, justo arriba de él): lo de «Ocultar» y de «De memoria», y los controles en
   tres partes: la bocina y su velocidad; al centro (un poco más ancho), «Siguiente nivel», en verde (desde el segundo nivel,
   con «Regresar» a su izquierda; en el último, «Listo»; en la configuración, «Iniciar»); y compartir y la configuración. */""")
rep(""".mz-next { display: flex; gap: 6px; margin: 0 0 8px; }
.mz-next > [hidden] { display: none; }
.mz-next .mz-t { flex: 1 1 auto; flex-direction: row; gap: 8px; height: 50px; }
.mz-next .mz-t > span { font-size: 16px; letter-spacing: 0; }
.mz-next #mzBack { flex: 0 0 58px; }
.mzd.mz-focus .mz-ctl .mz-t { height: 48px; }""", """.mzd.mz-focus .mz-ctl .mz-t { height: 48px; }
.mzd.mz-focus .mz-ctl { grid-template-columns: minmax(0, 1fr) minmax(0, 1.4fr) minmax(0, 1fr); }
.mzd.mz-focus .mz-mid { display: flex; }
.mzd.mz-focus .mz-mid > .mz-t { flex: 1 1 auto; min-width: 0; }
.mzd.mz-focus .mz-mid > #mzBack { flex: 0 0 40px; }
.mzd.mz-focus .mz-mid > :is(#mzOn, #mzOk) { flex-direction: row; gap: 6px; padding: 0 4px; }
.mzd.mz-focus .mz-mid > :is(#mzOn, #mzOk) > span { overflow: visible; white-space: normal; text-align: center; font-size: 14px; line-height: 1.1; letter-spacing: 0; }
@container (max-width: 128px) { .mz-mid #mzOn > svg { display: none; } }   /* angosto: solo el nombre (en dos renglones, si hace falta) */
@container (max-width: 70px) { .mz-mid :is(#mzOn, #mzOk) > span { font-size: 12px; } .mz-mid #mzOk > svg { display: none; } }
@media (max-width: 340px) { .mzd.mz-focus .mz-mid > #mzBack { flex-basis: 34px; } }""")
rep(""".mzd:not(.mz-focus) :is(#mzTop, #mzTip, #mzNext, .mz-aud, .mz-fwd) { display: none; }""",
    """.mzd:not(.mz-focus) :is(#mzTop, #mzTip, .mz-aud, .mz-fwd, #mzBack, #mzOn, #mzOk) { display: none; }""")
rep(""".mz-ctl.mz-ic .mz-t > span { display: none; }""", """.mz-ctl.mz-ic .mz-t:not(#mzOn):not(#mzOk) > span { display: none; }   /* («Siguiente nivel» y «Listo» siempre con su nombre) */""")
rep("""  r.classList.toggle('mz-ic', [...r.querySelectorAll('.mz-t > span')].some((e) => e.getClientRects().length && e.scrollWidth > e.clientWidth + 0.5));""",
    """  r.classList.toggle('mz-ic', [...r.querySelectorAll('.mz-t:not(#mzOn):not(#mzOk) > span')].some((e) => e.getClientRects().length && e.scrollWidth > e.clientWidth + 0.5));""")
rep(""".mz-t.go { background: var(--go); border-color: var(--go); color: var(--go-ink); }      /* «Iniciar»: verde, con ▶ */""",
    """.mz-t.go { background: var(--go); border-color: var(--go); color: var(--go-ink); }      /* «Iniciar» (con ▶), «Siguiente nivel» y «Listo»: verdes */""")
rep("""derecha), el texto, y el consejo, «Siguiente nivel» y los botones (abajo), en toda la ventana""",
    """derecha), el texto, y el consejo y los botones, con «Siguiente nivel» al centro (abajo), en toda la ventana""")
rep("""configuración (la ventana con el versículo, cuántos versículos, la cita y el texto propio). La x (en rojo), «atrás» o Esc""",
    """configuración (la ventana con el versículo, cuántos versículos, la cita y el texto propio). La x, «atrás» o Esc""")
rep("""/* «Siguiente nivel», a lo ancho; desde el segundo, con «Regresar» (al anterior) a su izquierda; en el último, «Regresar» y «Listo» */""",
    """/* «Siguiente nivel», al centro de abajo; desde el segundo, con «Regresar» (al anterior) a su izquierda; en el último, «Regresar» y «Listo» */""")
assert 'mzNext' not in s and 'mz-next' not in s, 'queda mzNext'
# ---- la versión y sus consejos ----
import datetime
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
t = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-7)))   # la hora de Navojoa
FECHA = '%d de %s de %d' % (t.day, MESES[t.month - 1], t.year)
s, n = re.subn(r"  version: 82, fecha: '[^']*',", "  version: 83, fecha: '%s'," % FECHA, s)
assert n == 1
rep("""    ['Memorizar:', ' «Siguiente nivel» te lleva al nivel que sigue; abajo están compartir y la configuración, y arriba, la x para salir.'],""",
    """    ['Memorizar:', ' «Siguiente nivel», en verde, está al centro de los botones de abajo; a su derecha, compartir y la configuración, y arriba, la x para salir.'],""")
open(out, 'w', encoding='utf-8').write(s)
print('ok', out, len(s.encode('utf-8')))
