#!/usr/bin/env python3
# v16: Orden y «Filtros» pasan a la búsqueda; «Votos mínimos» dentro de Filtros; el buscador conserva el texto ya corregido
# (vacío al abrir) y trae una × para borrarlo; bajo el título: Expandir todo · Contraer todo · Copiar lista.
SRC = '../index.v15_published.html'
DST = '../build/index.html'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (n, count, old[:110]); s = s.replace(old, new)
def cut(a, b, new=''):
    global s
    assert s.count(a) == 1, ('inicio', s.count(a), a[:90]); i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]

# ---------------- CSS
rep("#jump { flex: 1 1 auto; width: auto; }", """.jumpbox { position: relative; display: flex; flex: 1 1 auto; min-width: 0; }
#jump { flex: 1 1 auto; width: 100%; padding-right: 36px; }
#jump:placeholder-shown { padding-right: 10px; }   /* vacío no hay ×: el ejemplo usa todo el ancho */
.jclear { position: absolute; top: 50%; right: 3px; transform: translateY(-50%); display: grid; place-items: center; width: 30px; height: 30px; padding: 0; border: 0; border-radius: 50%; background: transparent; color: var(--ink-2); font-size: 20px; line-height: 1; cursor: pointer; }
.jclear:hover { background: var(--grid); color: var(--ink); }
.jclear:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }
.jclear[hidden] { display: none; }
.toolbar #fltBtn { align-self: flex-end; height: 34px; }
.toolbar .flt { flex: 1 1 100%; margin: 0; padding: 4px 0 0; border-bottom: 0; }
.flt .slider { padding: 10px 0 2px; }
.ls-acts { display: inline-grid; grid-auto-flow: column; grid-auto-columns: 1fr; gap: 6px; margin-top: 10px; }
.ls-acts .btn { height: 32px; padding: 0 12px; font-size: 13px; white-space: nowrap; }
@media (max-width: 640px) { .ls-acts { display: grid; width: 100%; gap: 4px; } .ls-acts .btn { padding: 0 4px; } }   /* los tres del mismo ancho, en un renglón */
@media (max-width: 340px) { .ls-acts { display: flex; flex-wrap: wrap; } }""")
rep("  .field.grow, .slider { grid-column: 1 / -1; }", """  .field.grow, .slider { grid-column: 1 / -1; }
  .toolbar > * { grid-column: 1 / -1; }
  .toolbar #fltBtn { justify-self: start; }""")

# ---------------- HTML: búsqueda con ×, Orden, Filtros (con Votos mínimos dentro)
cut('      <div class="jumprow">', '      <div class="hint" id="jumpMsg" role="status"></div>', """      <div class="jumprow">
        <div class="jumpbox">
          <input id="jump" type="text" placeholder="Ej.: Juan 3 · Is 53:4-6; Hch 5:14" spellcheck="false" autocapitalize="off" enterkeyhint="search" aria-describedby="jumpMsg">
          <button class="jclear" type="button" id="jumpClear" aria-label="Borrar el texto del buscador" title="Borrar" hidden>×</button>
        </div>
        <button class="btn" type="submit" id="jumpGo">Ver</button>
      </div>
""")
cut('    <div class="field slider">', '  </form>', """    <fieldset class="field">
      <legend>Orden</legend>
      <div class="segbtns">
        <input type="radio" name="lsort" id="lsort-votos" value="votos" checked><label for="lsort-votos">Por votos</label>
        <input type="radio" name="lsort" id="lsort-orden" value="orden"><label for="lsort-orden">Orden bíblico</label>
        <input type="radio" name="lsort" id="lsort-rel" value="relacion"><label for="lsort-rel">Relación</label>
      </div>
    </fieldset>
    <button class="btn" type="button" id="fltBtn" aria-expanded="false" aria-controls="fltBox">Filtros</button>
    <div class="flt" id="fltBox" hidden>
      <div class="field slider">
        <label for="votes" title="Más votos, más respaldo de la comunidad de OpenBible.info.">Votos mínimos<output id="votesOut" for="votes"></output></label>
        <input id="votes" type="range" min="0" max="12" step="1" value="2">
      </div>
      <div class="legend" id="kinds" role="group" aria-label="Relación entre los textos (toca una para mostrarla u ocultarla)" hidden></div>
      <div class="legend" id="legend" role="group" aria-label="Testamentos (toca uno para mostrarlo u ocultarlo)"></div>
      <div class="field flt-book"><label for="lsBook">Libro</label><select id="lsBook"></select></div>
    </div>
""")
# tarjeta de resultados: bajo el título, Expandir todo · Contraer todo · Copiar lista
rep("""          <p id="lsSub"></p>
        </div>""", """          <p id="lsSub"></p>
          <div class="ls-acts" role="group" aria-label="Acciones de la lista">
            <button class="btn" type="button" id="lsOpen">Expandir todo</button>
            <button class="btn" type="button" id="lsClose">Contraer todo</button>
            <button class="btn" type="button" id="lsCopy" disabled>Copiar lista</button>
          </div>
        </div>""")
cut('        <div class="ls-ctl" role="group" aria-label="Opciones de la lista">', '        <p class="ls-msg" id="lsMsg" role="status"></p>')

# ---------------- JS
rep("const ls = { sort: 'votos', book: -1, cur: null };", "const ls = { sort: 'votos', book: -1, cur: null, open: true };   /* open: «Expandir/Contraer todo» se conserva al reordenar o filtrar */")
rep("""  if (!r.errors.length) $('jump').value = '';           /* listo para la siguiente; si hubo un error, queda el texto para corregirlo */
  ls.book = -1;""", """  if (!r.errors.length) $('jump').value = pas.text;     /* el texto buscado, ya corregido; si hubo un error, queda el original */
  syncClear();
  ls.book = -1; ls.open = true;""")
rep("    const n = arr ? arr.length : 0, d = el('details', 'ls-grp'); d.open = true;", "    const n = arr ? arr.length : 0, d = el('details', 'ls-grp'); d.open = ls.open;")
rep("""  const n = (state.kinds.every(Boolean) || tipState !== 'ready' ? 0 : 1) + (state.types.every(Boolean) ? 0 : 1) + (ls.book >= 0 ? 1 : 0);""",
    """  const n = (state.kinds.every(Boolean) || tipState !== 'ready' ? 0 : 1) + (state.types.every(Boolean) ? 0 : 1) + (ls.book >= 0 ? 1 : 0) + (state.minIdx !== DEFAULTS.minIdx ? 1 : 0);""")
rep("""  $('fltBtn').title = n ? (n === 1 ? 'Hay 1 filtro activo' : 'Hay ' + n + ' filtros activos') : 'Relación, testamentos y libro';
}""", """  $('fltBtn').title = n ? (n === 1 ? 'Hay 1 filtro activo' : 'Hay ' + n + ' filtros activos') : 'Votos mínimos, relación, testamentos y libro';
}
/* la × del buscador solo aparece cuando hay texto */
function syncClear() { $('jumpClear').hidden = !$('jump').value; }
const setAllGroups = (open) => { ls.open = open; document.querySelectorAll('#listBody details.ls-grp').forEach((d) => { d.open = open; }); };""")
rep("""  $('lsCopy').addEventListener('click', onCopy);
  $('listBody').addEventListener('toggle', hideVtip, true);""", """  $('lsOpen').addEventListener('click', () => setAllGroups(true));
  $('lsClose').addEventListener('click', () => setAllGroups(false));
  $('lsCopy').addEventListener('click', onCopy);
  $('listBody').addEventListener('toggle', hideVtip, true);""")
rep("""  $('jump').addEventListener('input', () => { $('jumpMsg').textContent = ''; $('jumpMsg').classList.remove('err'); });""",
    """  $('jump').addEventListener('input', () => { $('jumpMsg').textContent = ''; $('jumpMsg').classList.remove('err'); syncClear(); });
  $('jumpClear').addEventListener('click', () => {
    $('jump').value = ''; syncClear(); $('jumpMsg').textContent = ''; $('jumpMsg').classList.remove('err'); $('jump').focus();
  });""")
open(DST, 'w', encoding='utf-8').write(s)
print('ok', len(s))
