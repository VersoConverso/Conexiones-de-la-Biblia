"""v26: en el teléfono el texto expandido sigue por debajo de la cita; opción «Ver textos completos» en el menú ⋮."""
SRC, OUT = '../index.v25_published.html', '../build/index.html'
s = open(SRC, encoding='utf-8').read()

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new)

# ---------- CSS ----------
# en el teléfono la cita flota a la izquierda; contraído, el texto queda a su lado (igual que antes);
# expandido, el texto sigue por debajo de la cita y usa todo el ancho
rep("  .lv-go { grid-template-columns: calc(70px * var(--fsr)) minmax(0, 1fr); column-gap: 10px; }\n",
    "  .lv-go { display: flow-root; }   /* la cita flota a la izquierda: el texto expandido sigue por debajo de ella */\n"
    "  .lv-ref { float: left; width: calc(70px * var(--fsr)); margin-right: 10px; }\n"
    "  .lv-row.open .lv-ref { min-height: calc(43.5px * var(--fs) + 2px); margin-bottom: 4px; }   /* las 3 primeras líneas siguen junto a la cita, como al estar contraído */\n")
# contraída: espacio a la derecha para ⌄; expandida: el texto usa todo el ancho y solo la última línea deja lugar para ⌃
# (así las 3 primeras líneas miden lo mismo contraídas, sin el espacio, que expandidas, y la medición coincide)
rep(".lv-row.trunc .lv-go, .lv-row.open .lv-go { padding-right: 34px; }\n",
    ".lv-row.trunc:not(.open) .lv-go { padding-right: 34px; }\n"
    ".lv-row.open.trunc .lv-txt::after { content: ''; display: inline-block; width: 22px; }   /* lugar para ⌃ al final del texto */\n"
    "#listBody.full .lv-exp { display: none; }   /* con «Ver textos completos» no hacen falta los ⌃: todo el ancho es para el texto */\n"
    "#listBody.full .lv-txt::after { content: none; }\n")
# el resaltado no se asoma por debajo de la tercera línea (la letra es más alta que el interlineado)
rep(".lv-txt mark.hl { padding: 0 1px; border-radius: 3px; background: rgba(250, 190, 40, 0.30); color: inherit; }",
    ".lv-txt mark.hl { padding: 0 1px; border-radius: 3px; background: linear-gradient(rgba(250, 190, 40, 0.30), rgba(250, 190, 40, 0.30)) center / 100% calc(100% - 0.2em) no-repeat; color: inherit; }")
# un botón con hidden dentro del menú debe ocultarse (la regla del menú le pone display: flex)
rep(".menu-pop button:disabled { opacity: 0.45; cursor: default; }\n",
    ".menu-pop button:disabled { opacity: 0.45; cursor: default; }\n.menu-pop button[hidden] { display: none; }\n")

# ---------- HTML: nueva opción en el menú ⋮ ----------
rep('<span>Ver compacto</span></button>\n',
    '<span>Ver compacto</span></button>\n'
    '                  <button type="button" role="menuitem" id="lsFull" hidden><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"></svg><span>Ver textos completos</span></button>\n')

# ---------- JS ----------
rep("const ls = { sort: 'votos', book: 'all', cur: null, open: true, view: 'auto', showAll: new Set() };",
    "const ls = { sort: 'votos', book: 'all', cur: null, open: true, view: 'auto', showAll: new Set(), full: false };")

# cada fila recuerda si debe verse completa (data-want); la clase open solo se pone si el texto pasa de 3 líneas
rep("  const li = el('li', 'lv-row'), a = el('a', 'lv-go'), full = refText(it.ov, it.ox), bk = chapBook[it.oc];\n",
    "  const li = el('li', 'lv-row'), a = el('a', 'lv-go'), full = refText(it.ov, it.ox), bk = chapBook[it.oc];\n"
    "  li.dataset.want = ls.full ? '1' : '';                /* con «Ver textos completos» nace expandida */\n")

rep("""/* ⌄ solo donde el texto no cabe en 3 líneas (se mide todo junto: un solo cálculo de diseño) */
function measureRows(root) {
  const rows = [...root.querySelectorAll('.lv-row')];
  for (const li of rows) if (!li.classList.contains('open')) li.classList.remove('trunc');
  const over = rows.map((li) => { const t = li.querySelector('.lv-txt'); return li.classList.contains('open') || t.scrollHeight > t.clientHeight + 2; });
  rows.forEach((li, k) => { if (!li.classList.contains('open')) li.classList.toggle('trunc', over[k]); li.querySelector('.lv-exp').hidden = !over[k]; });
}
""", """/* ⌄ solo donde el texto no cabe en 3 líneas (se mide todo junto: un solo cálculo de diseño).
   Cada fila se mide tal como está, sin cambiarla: contraída, si el texto se corta; expandida, si pasa de 3 líneas.
   Las 3 primeras líneas tienen el mismo ancho en los dos casos, así que la respuesta es la misma. */
function measureRows(root) {
  const rows = [...root.querySelectorAll('.lv-row')];
  for (const li of rows) li.classList.remove('trunc');
  const over = rows.map((li) => {
    const t = li.querySelector('.lv-txt');
    if (!li.classList.contains('open')) return t.scrollHeight > t.clientHeight + 2;
    return t.offsetHeight > parseFloat(getComputedStyle(t).lineHeight) * 3 + 2;
  });
  rows.forEach((li, k) => {
    const open = over[k] && li.dataset.want === '1';
    li.classList.toggle('trunc', over[k]); li.classList.toggle('open', open);
    li.querySelector('.lv-exp').hidden = !over[k]; setExp(li, open);
  });
}
function setExp(li, open) {
  const ex = li.querySelector('.lv-exp'), full = li.querySelector('a.lv-go').dataset.go;
  ex.setAttribute('aria-expanded', String(open));
  ex.setAttribute('aria-label', (open ? 'Ver menos texto de ' : 'Ver todo el texto de ') + full);
}
/* «Ver textos completos» (menú ⋮): todas las filas expandidas; cada dispositivo recuerda la elección */
const FULL_KEY = 'conexiones-biblia-textos';
function savedFull() { try { return localStorage.getItem(FULL_KEY) === 'completos'; } catch (_) { return false; } }
function setFull(on) {
  ls.full = on;
  try { localStorage.setItem(FULL_KEY, on ? 'completos' : 'tres-lineas'); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ }
  syncFullItem();
  const body = $('listBody');
  body.classList.toggle('full', on);
  for (const li of body.querySelectorAll('.lv-row')) li.dataset.want = on ? '1' : '';
  measureRows(body);
  sr.textContent = on ? 'Textos completos.' : 'Textos en 3 líneas.';
}
const FULL_ICONS = {
  on: '<path d="M4 6h16M4 11h16M4 16h9"/><path d="M15 15.5l2.5 2.5 2.5-2.5"/>',
  off: '<path d="M4 6h16M4 11h16M4 16h9"/><path d="M15 18l2.5-2.5 2.5 2.5"/>'
};
function syncFullItem() {
  const b = $('lsFull'), cur = ls.cur;
  b.hidden = !(cur && cur.view === 'txt');            /* solo en la vista con textos */
  b.querySelector('span').textContent = ls.full ? 'Ver textos en 3 líneas' : 'Ver textos completos';
  b.querySelector('svg').innerHTML = ls.full ? FULL_ICONS.off : FULL_ICONS.on;
}
""")

rep("""function toggleRow(li) {
  const open = !li.classList.contains('open'), ex = li.querySelector('.lv-exp'), full = li.querySelector('a.lv-go').dataset.go;
  li.classList.toggle('open', open);
  ex.setAttribute('aria-expanded', String(open));
  ex.setAttribute('aria-label', (open ? 'Ver menos texto de ' : 'Ver todo el texto de ') + full);
""", """function toggleRow(li) {
  const open = !li.classList.contains('open');
  li.dataset.want = open ? '1' : '';
  li.classList.toggle('open', open);
  setExp(li, open);
""")

rep("""  b.querySelector('svg').innerHTML = VIEW_ICONS[next];
}""", """  b.querySelector('svg').innerHTML = VIEW_ICONS[next];
  syncFullItem();
}""")

# menú ⋮: el teclado salta las opciones ocultas
rep("m.querySelector('button:not(:disabled)')", "m.querySelector('button:not(:disabled):not([hidden])')", 2)
rep("[...m.querySelectorAll('button:not(:disabled)')]", "[...m.querySelectorAll('button:not(:disabled):not([hidden])')]")

rep("""  $('lsCopy').addEventListener('click', onCopy);
""", """  $('lsCopy').addEventListener('click', onCopy);
  ls.full = savedFull(); $('listBody').classList.toggle('full', ls.full);
  $('lsFull').addEventListener('click', () => setFull(!ls.full));
""")

open(OUT, 'w', encoding='utf-8').write(s)
print('ok', len(s.encode('utf-8')))
