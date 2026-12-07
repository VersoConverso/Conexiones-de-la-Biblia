#!/usr/bin/env python3
# v18: «Ordenar» con nombres más claros; sin «Fuentes y método» bajo el encabezado (queda el de abajo);
# Expandir todo, Contraer todo y Copiar lista como iconos (con nombre para lectores de pantalla y al pasar el cursor).
SRC = '../index.v17_published.html'
DST = '../build/index.html'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (n, count, old[:110]); s = s.replace(old, new)

SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
I_OPEN = SVG + '<path d="M7 9l5-5 5 5"/><path d="M7 15l5 5 5-5"/></svg>'          # flechas hacia afuera
I_CLOSE = SVG + '<path d="M7 4l5 5 5-5"/><path d="M7 20l5-5 5 5"/></svg>'         # flechas hacia adentro
I_COPY = SVG + '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1"/></svg>'
I_OK = SVG + '<path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'

# ---------------- CSS: botones de icono, cuadrados y juntos
rep(""".ls-acts { display: inline-grid; grid-auto-flow: column; grid-auto-columns: 1fr; gap: 6px; margin-top: 10px; }
.ls-acts .btn { height: 32px; padding: 0 12px; font-size: 13px; white-space: nowrap; }
@media (max-width: 640px) { .ls-acts { display: grid; width: 100%; gap: 4px; } .ls-acts .btn { padding: 0 4px; } }   /* los tres del mismo ancho, en un renglón */
@media (max-width: 340px) { .ls-acts { display: flex; flex-wrap: wrap; } }""",
""".ls-acts { display: flex; gap: 6px; margin-top: 10px; }
.ls-acts .btn.ico { display: grid; place-items: center; width: 40px; height: 34px; padding: 0; }
.ls-acts .btn.ico svg { width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.ls-acts .btn.ico:disabled { opacity: 0.45; cursor: default; }""")

# ---------------- HTML
rep("""    <p class="lede">Referencias cruzadas de toda la Biblia, con el texto de la Reina-Valera 1909. <button type="button" class="linkbtn" data-src>Fuentes y método</button></p>""",
    """    <p class="lede">Referencias cruzadas de toda la Biblia, con el texto de la Reina-Valera 1909.</p>""")
rep("""      <div class="field"><label for="lsort">Orden</label>
        <select id="lsort">
          <option value="votos" selected>Por votos</option>
          <option value="orden">Orden bíblico</option>
          <option value="relacion">Relación</option>
        </select>""", """      <div class="field"><label for="lsort">Ordenar</label>
        <select id="lsort">
          <option value="votos" selected>Más votadas primero</option>
          <option value="orden">De Génesis a Apocalipsis</option>
          <option value="relacion">Citas y paralelos primero</option>
        </select>""")
rep("""            <button class="btn" type="button" id="lsOpen">Expandir todo</button>
            <button class="btn" type="button" id="lsClose">Contraer todo</button>
            <button class="btn" type="button" id="lsCopy" disabled>Copiar lista</button>""",
    f"""            <button class="btn ico" type="button" id="lsOpen" aria-label="Expandir todo" title="Expandir todo">{I_OPEN}</button>
            <button class="btn ico" type="button" id="lsClose" aria-label="Contraer todo" title="Contraer todo">{I_CLOSE}</button>
            <button class="btn ico" type="button" id="lsCopy" aria-label="Copiar lista" disabled>{I_COPY}</button>""")

# ---------------- JS: al copiar, el icono cambia un momento a una palomita
rep("""async function onCopy() {""", f"""const ICON_COPY = '{I_COPY}', ICON_OK = '{I_OK}';
async function onCopy() {{""")
rep("""    btn.textContent = 'Copiado ✓'; sr.textContent = 'Lista copiada.';
    setTimeout(() => { btn.textContent = 'Copiar lista'; }, 2200);""",
    """    btn.innerHTML = ICON_OK; btn.setAttribute('aria-label', 'Lista copiada'); sr.textContent = 'Lista copiada.';
    setTimeout(() => { btn.innerHTML = ICON_COPY; btn.setAttribute('aria-label', 'Copiar lista'); }, 2200);""")
rep("""  b.title = ok ? 'Copia lo que ves (según los filtros y el libro elegidos), con el texto de cada pasaje.'""",
    """  b.title = ok ? 'Copiar lista: lo que ves (según los filtros), con el texto de cada pasaje'""")

for bad in ['>Por votos<', '>Orden bíblico<', 'Copiado ✓', '>Expandir todo<', 'class="lede">Referencias cruzadas de toda la Biblia, con el texto de la Reina-Valera 1909. <button']:
    assert bad not in s, bad
assert s.count('data-src') >= 2      # quedan el de abajo y «¿Qué significa?» (este se crea en el script)
open(DST, 'w', encoding='utf-8').write(s)
print('ok', len(s))
