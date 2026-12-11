"""v113, parte 10: las búsquedas recientes se ven completas y se desplazan (también con el teclado abierto y en el buscador flotante)."""
import sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: sys.exit(f'ERROR: se esperaban {n} y hay {c}: {old[:90]!r}')
    s = s.replace(old, new)

# 1) la lista sale del cuadro y va en el campo (así el buscador flotante, que recorta, no la corta)
rep("""            <button class="jgo" type="submit" id="jumpGo" aria-label="Ver" title="Ver (mantenla presionada: más opciones)"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5"/></svg></button>
            <div class="recent" id="recent" role="group" aria-label="Búsquedas recientes" hidden></div>
          </div>""",
    """            <button class="jgo" type="submit" id="jumpGo" aria-label="Ver" title="Ver (mantenla presionada: más opciones)"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5"/></svg></button>
          </div>""")
rep("""        <div class="hint" id="jumpMsg" role="status"></div>""",
    """        <div class="recent" id="recent" role="group" aria-label="Búsquedas recientes" hidden></div>
        <div class="hint" id="jumpMsg" role="status"></div>""")
rep(""".recent { position: absolute; top: calc(100% + 6px); left: 0; right: 0; z-index: 40; padding: 4px 6px 6px; border: 1px solid var(--border); border-radius: 10px; background: var(--surface); box-shadow: 0 10px 28px rgba(0, 0, 0, 0.18); }""",
    """.toolbar .field.grow { position: relative; }
.recent { position: absolute; top: 50px; left: 0; right: 0; z-index: 40; box-sizing: border-box; max-height: var(--rcmax, 60vh); overflow-y: auto; overscroll-behavior: contain; -webkit-overflow-scrolling: touch; padding: 0 6px 6px; border: 1px solid var(--border); border-radius: 10px; background: var(--surface); box-shadow: 0 10px 28px rgba(0, 0, 0, 0.18); }
.toolbar.flot .recent { position: static; margin: 8px 0 0; box-shadow: none; }""")
rep(""".rc-head { display: flex;""", """.rc-head { position: sticky; top: 0; z-index: 1; background: var(--surface); display: flex;""")
rep(".rc-head { position: sticky; top: 0; z-index: 1; background: var(--surface); display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 4px 6px 4px 8px;",
    ".rc-head { position: sticky; top: 0; z-index: 1; background: var(--surface); display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 8px 6px 4px 8px;")

# 2) alto: hasta el borde de lo que se ve (con el teclado abierto, hasta donde empieza el teclado)
rep("""function showRecent(on) {
  const box = $('recent'), want = !!on && ready && !$('jump').value && recentList().length > 0;
  if (want) renderRecent();
  box.hidden = !want;
}""",
    """function recentFit() {                                   /* que quepa en lo que se ve: con el teclado abierto, sobre el teclado */
  const box = $('recent');
  if (box.hidden) return;
  const vv = window.visualViewport, bottom = vv ? vv.offsetTop + vv.height : innerHeight;
  box.style.setProperty('--rcmax', Math.max(110, Math.floor(bottom - box.getBoundingClientRect().top - 10)) + 'px');
}
function showRecent(on) {
  const box = $('recent'), want = !!on && ready && !$('jump').value && recentList().length > 0;
  if (want) renderRecent();
  box.hidden = !want;
  if (want) { recentFit(); requestAnimationFrame(recentFit); }
}""")
rep("""  jump.addEventListener('focus', () => showRecent(true));""",
    """  if (window.visualViewport) { window.visualViewport.addEventListener('resize', recentFit); window.visualViewport.addEventListener('scroll', recentFit); }
  window.addEventListener('resize', recentFit);
  jump.addEventListener('focus', () => showRecent(true));""")
rep("""!(t.closest && t.closest('.jumpbox'))) showRecent(false);""", """!(t.closest && t.closest('.jumpbox, #recent'))) showRecent(false);""")
open(F, 'w', encoding='utf-8').write(s)
print('ok parte 10')
