#!/usr/bin/env python3
# v20: menú ⋮ junto a las flechas del título con «Contraer todo», «Expandir todo» y «Copiar lista» (texto e icono);
# se quita el renglón de iconos bajo el título.
import re
SRC = '../index.v19_published.html'
DST = '../build/index.html'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (n, count, old[:110]); s = s.replace(old, new)
def cut(a, b, new=''):
    global s
    assert s.count(a) == 1, ('inicio', s.count(a), a[:90]); i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]

SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
I_OPEN = SVG + '<path d="M7 9l5-5 5 5"/><path d="M7 15l5 5 5-5"/></svg>'
I_CLOSE = SVG + '<path d="M7 4l5 5 5-5"/><path d="M7 20l5-5 5 5"/></svg>'
I_COPY = SVG + '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1"/></svg>'
I_DOTS = SVG + '<circle cx="12" cy="5" r="1.9"/><circle cx="12" cy="12" r="1.9"/><circle cx="12" cy="19" r="1.9"/></svg>'

# ---------------- CSS
rep(""".ls-acts { display: flex; gap: 6px; margin-top: 10px; }
.ls-acts .btn.ico { display: grid; place-items: center; width: 40px; height: 34px; padding: 0; }
.ls-acts .btn.ico svg { width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.ls-acts .btn.ico:disabled { opacity: 0.45; cursor: default; }""",
""".ls-tools { display: flex; gap: 6px; flex: none; margin-top: 2px; }
.menu { position: relative; }
#lsMenuBtn { display: grid; place-items: center; width: 36px; padding: 0; }
#lsMenuBtn svg { width: 18px; height: 18px; fill: currentColor; }
#lsMenuBtn[aria-expanded="true"] { background: var(--grid); }
.menu-pop { position: absolute; top: calc(100% + 6px); right: 0; z-index: 30; display: flex; flex-direction: column; min-width: 200px; padding: 6px; border: 1px solid var(--border); border-radius: 10px; background: var(--surface); box-shadow: 0 10px 28px rgba(0, 0, 0, 0.18); }
.menu-pop[hidden] { display: none; }
.menu-pop button { display: flex; align-items: center; gap: 10px; width: 100%; height: 40px; padding: 0 12px 0 10px; border: 0; border-radius: 6px; background: transparent; color: var(--ink); font: inherit; font-size: 14px; text-align: left; white-space: nowrap; cursor: pointer; }
.menu-pop button:hover:not(:disabled), .menu-pop button:focus-visible { background: var(--grid); outline: none; }
.menu-pop button:disabled { opacity: 0.45; cursor: default; }
.menu-pop svg { flex: none; width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }""")
rep(".ls-top .pnav { flex: none; margin-top: 2px; }", ".ls-top .pnav { flex: none; }")

# ---------------- HTML: flechas y ⋮ juntos a la derecha del título; sin el renglón de iconos
rep("""            <div class="pnav" id="chNav" hidden>
              <button class="btn" type="button" id="prev" aria-label="Capítulo anterior">←</button>
              <button class="btn" type="button" id="next" aria-label="Capítulo siguiente">→</button>
            </div>
          </div>""", f"""            <div class="ls-tools">
              <div class="pnav" id="chNav" hidden>
                <button class="btn" type="button" id="prev" aria-label="Capítulo anterior">←</button>
                <button class="btn" type="button" id="next" aria-label="Capítulo siguiente">→</button>
              </div>
              <div class="menu">
                <button class="btn" type="button" id="lsMenuBtn" aria-haspopup="menu" aria-expanded="false" aria-controls="lsMenu" aria-label="Más opciones" title="Más opciones">{I_DOTS}</button>
                <div class="menu-pop" id="lsMenu" role="menu" aria-label="Opciones de la lista" hidden>
                  <button type="button" role="menuitem" id="lsClose">{I_CLOSE}<span>Contraer todo</span></button>
                  <button type="button" role="menuitem" id="lsOpen">{I_OPEN}<span>Expandir todo</span></button>
                  <button type="button" role="menuitem" id="lsCopy" disabled>{I_COPY}<span>Copiar lista</span></button>
                </div>
              </div>
            </div>
          </div>""")
cut('          <div class="ls-acts" role="group" aria-label="Acciones de la lista">', '        </div>\n        <p class="ls-msg" id="lsMsg" role="status"></p>')

# ---------------- JS
# copiar: se cierra el menú y el aviso sale bajo el título
cut("const ICON_COPY = ", "async function onCopy() {", "let copyTimer = 0;\n")
rep("""    btn.innerHTML = ICON_OK; btn.setAttribute('aria-label', 'Lista copiada'); sr.textContent = 'Lista copiada.';
    setTimeout(() => { btn.innerHTML = ICON_COPY; btn.setAttribute('aria-label', 'Copiar lista'); }, 2200);""",
    """    const m = $('lsMsg'); m.textContent = 'Lista copiada ✓'; sr.textContent = 'Lista copiada.';
    clearTimeout(copyTimer); copyTimer = setTimeout(() => { if (m.textContent === 'Lista copiada ✓') m.textContent = ''; }, 2500);""")
rep("""  const t = listAsText(), btn = $('lsCopy'), fb = $('lsFallback');""", """  const t = listAsText(), fb = $('lsFallback');""")
# menú ⋮: abre y cierra; cada opción hace lo suyo y lo cierra; Esc, flechas, clic fuera
rep("""  $('lsOpen').addEventListener('click', () => setAllGroups(true));
  $('lsClose').addEventListener('click', () => setAllGroups(false));
  $('lsCopy').addEventListener('click', onCopy);""", """  $('lsOpen').addEventListener('click', () => setAllGroups(true));
  $('lsClose').addEventListener('click', () => setAllGroups(false));
  $('lsCopy').addEventListener('click', onCopy);
  wireMenu();""")
rep("""function wireLista() {""", """/* menú ⋮ del título */
function setMenu(open, focusFirst) {
  const m = $('lsMenu'), b = $('lsMenuBtn');
  m.hidden = !open; b.setAttribute('aria-expanded', String(open));
  if (open) { hideVtip(); if (focusFirst) { const f = m.querySelector('button:not(:disabled)'); if (f) f.focus(); } }
}
function wireMenu() {
  const m = $('lsMenu'), b = $('lsMenuBtn');
  b.addEventListener('click', (e) => setMenu(m.hidden, e.detail === 0));          /* con teclado (detail 0) entra a la primera opción */
  m.addEventListener('click', (e) => { const it = e.target.closest('button'); if (it && !it.disabled) setMenu(false); });
  document.addEventListener('click', (e) => { if (!m.hidden && !(e.target.closest && e.target.closest('.menu'))) setMenu(false); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !m.hidden) setMenu(false); });
  b.addEventListener('keydown', (e) => { if (e.key === 'ArrowDown' && !m.hidden) { e.preventDefault(); const f = m.querySelector('button:not(:disabled)'); if (f) f.focus(); } });
  m.addEventListener('keydown', (e) => {
    const items = [...m.querySelectorAll('button:not(:disabled)')], i = items.indexOf(document.activeElement);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); const n = items.length; if (!n) return;
      const d = e.key === 'ArrowDown' ? 1 : -1; items[i < 0 ? (d > 0 ? 0 : n - 1) : (i + d + n) % n].focus();
    }
    else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); setMenu(false); b.focus(); }
    else if (e.key === 'Tab') setMenu(false);
  });
}
function wireLista() {""")
rep("""function renderLista() {
  if (!ready) return;
  hideVtip();""", """function renderLista() {
  if (!ready) return;
  hideVtip(); setMenu(false);""")

for bad in ['ls-acts', 'ICON_COPY', 'ICON_OK', "btn.innerHTML"]:
    assert bad not in s, bad
open(DST, 'w', encoding='utf-8').write(s)
print('ok', len(s))
