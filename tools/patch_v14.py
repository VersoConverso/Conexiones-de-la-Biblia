#!/usr/bin/env python3
# v14: empieza en Juan 3:16 (sin recordar la última consulta); Orden con «Relación»; botón «Filtros» que abre Relación, Testamentos y Libro.
SRC = '../index.v13_published.html'
DST = '../build/index.html'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (n, count, old[:110]); s = s.replace(old, new)
def cut(a, b, new=''):
    global s
    assert s.count(a) == 1, ('inicio', s.count(a), a[:90]); i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]

# ---------------- CSS
rep(".legend[hidden] { display: none; }\n", """.legend[hidden] { display: none; }
.flt { margin: 0 16px 6px; padding: 4px 0 8px; border-top: 1px solid var(--grid); border-bottom: 1px solid var(--grid); }
.flt[hidden] { display: none; }
.flt .legend { padding: 8px 0 2px; }
.flt .legend + .legend { padding-top: 6px; }
.flt-book { display: flex; flex-direction: row; align-items: center; gap: 8px; padding: 10px 0 4px; }
.flt-book label { color: var(--ink-2); font-size: 12.5px; }
#fltBtn[aria-expanded="true"] { background: var(--grid); }
""")

# ---------------- HTML: Orden con Relación; debajo, Filtros y Copiar; el panel de filtros empieza cerrado
cut('        <div class="legend" id="legend" role="group"', '        <div class="ls-ctl" role="group"', '')
cut('        <div class="ls-ctl" role="group" aria-label="Opciones de la lista">', '        <p class="ls-msg" id="lsMsg" role="status"></p>', """        <div class="ls-ctl" role="group" aria-label="Opciones de la lista">
          <fieldset class="field">
            <legend>Orden</legend>
            <div class="segbtns">
              <input type="radio" name="lsort" id="lsort-votos" value="votos" checked><label for="lsort-votos">Por votos</label>
              <input type="radio" name="lsort" id="lsort-orden" value="orden"><label for="lsort-orden">Orden bíblico</label>
              <input type="radio" name="lsort" id="lsort-rel" value="relacion"><label for="lsort-rel">Relación</label>
            </div>
          </fieldset>
          <div class="ls-actions">
            <button class="btn" type="button" id="fltBtn" aria-expanded="false" aria-controls="fltBox">Filtros</button>
            <button class="btn" type="button" id="lsCopy" disabled>Copiar lista</button>
          </div>
        </div>
        <div class="flt" id="fltBox" hidden>
          <div class="legend" id="kinds" role="group" aria-label="Relación entre los textos (toca una para mostrarla u ocultarla)" hidden></div>
          <div class="legend" id="legend" role="group" aria-label="Testamentos (toca uno para mostrarlo u ocultarlo)"></div>
          <div class="field flt-book"><label for="lsBook">Libro</label><select id="lsBook"></select></div>
        </div>
""")

# ---------------- JS: inicio en Juan 3:16, sin memoria de la última consulta
rep("const PAS_MAX = 300, PAS_KEY = 'conexiones-biblia:pasajes', PAS_DEFAULT = 'Isaías 53:4-6';", "const PAS_MAX = 300, PAS_DEFAULT = 'Juan 3:16';")
rep("  if (!o.noSave) { try { localStorage.setItem(PAS_KEY, pas.text); } catch (_) { /* sin almacenamiento */ } }\n", "")
rep("""  let saved = '';
  try { saved = localStorage.getItem(PAS_KEY) || ''; } catch (_) { /* sin almacenamiento */ }
  let pr = parsePassages(fromHash || saved || PAS_DEFAULT);""", """  let pr = parsePassages(fromHash || PAS_DEFAULT);""")
rep("/* el enlace manda (#juan-3, #juan-1:1-5,hechos-5:14 o los de antes); sin enlace, la última consulta o una de ejemplo */",
    "/* el enlace manda (#juan-3, #juan-1:1-5,hechos-5:14 o los de antes); sin enlace, Juan 3:16 */")

# ---------------- JS: orden por relación (cita, paralelo, eco verbal, temática; luego votos y orden bíblico)
rep("  const cmp = ls.sort === 'orden' ? (x, y) => x.ov - y.ov || y.votes - x.votes : (x, y) => y.votes - x.votes || x.ov - y.ov;",
    """  const cmp = ls.sort === 'orden' ? (x, y) => x.ov - y.ov || y.votes - x.votes
    : ls.sort === 'relacion' ? (x, y) => (y.k || 0) - (x.k || 0) || y.votes - x.votes || x.ov - y.ov
    : (x, y) => y.votes - x.votes || x.ov - y.ov;""")

# ---------------- JS: botón Filtros (abre y cierra; dice cuántos filtros hay activos)
rep("const setAllGroups = (open) => document.querySelectorAll('#listBody details.ls-grp').forEach((d) => { d.open = open; });\n", "")
rep("""  $('lsOpen').addEventListener('click', () => setAllGroups(true));
  $('lsClose').addEventListener('click', () => setAllGroups(false));
""", """  $('fltBtn').addEventListener('click', () => {
    const box = $('fltBox'), open = box.hidden;
    box.hidden = !open; $('fltBtn').setAttribute('aria-expanded', String(open));
  });
""")
rep("""function syncCopy() {""", """function syncFlt() {
  const n = (state.kinds.every(Boolean) || tipState !== 'ready' ? 0 : 1) + (state.types.every(Boolean) ? 0 : 1) + (ls.book >= 0 ? 1 : 0);
  $('fltBtn').textContent = n ? 'Filtros (' + n + ')' : 'Filtros';
  $('fltBtn').title = n ? (n === 1 ? 'Hay 1 filtro activo' : 'Hay ' + n + ' filtros activos') : 'Relación, testamentos y libro';
}
function syncCopy() {""")
rep("""  if (vstate === 'error') vprom = null;                 /* reintenta la descarga del texto al volver a dibujar */""",
    """  syncFlt();
  if (vstate === 'error') vprom = null;                 /* reintenta la descarga del texto al volver a dibujar */""")

# ejemplo más corto: cabe completo en el cuadro del celular (antes se cortaba)
rep('placeholder="Ej.: Juan 3 · Is 53:4-6 · Jn 1:1-5; Hch 5:14"', 'placeholder="Ej.: Juan 3 · Is 53:4-6; Hch 5:14"')

for bad in ['lsOpen', 'lsClose', 'setAllGroups', 'PAS_KEY', 'localStorage', 'Filtrar por libro', 'Isaías 53:4-6']:
    assert bad not in s, bad
open(DST, 'w', encoding='utf-8').write(s)
print('ok', len(s))
