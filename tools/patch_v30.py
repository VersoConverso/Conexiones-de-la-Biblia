"""v30: los textos empiezan en 3 líneas al abrir la página; con «Ver textos completos» cada fila larga muestra su ⌃;
   «Ver las N» / «Ver menos» agregan o quitan filas sin mover lo que estabas leyendo."""
SRC, OUT = '../index.v29_published.html', '../build/index.html'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:80]); s = s.replace(old, new)

# ---------- ⌃ también con «Ver textos completos» ----------
rep("#listBody.full .lv-exp { display: none; }   /* con «Ver textos completos» no hacen falta los ⌃: todo el ancho es para el texto */\n", "")
rep("#listBody.full .lv-txt::after { content: none; }\n", "")

# ---------- textos completos: ya no se recuerdan entre visitas ----------
rep("""/* «Ver textos completos» (menú ⋮): todas las filas expandidas; cada dispositivo recuerda la elección */
const FULL_KEY = 'conexiones-biblia-textos';
function savedFull() { try { return localStorage.getItem(FULL_KEY) === 'completos'; } catch (_) { return false; } }
function setFull(on) {
  ls.full = on;
  try { localStorage.setItem(FULL_KEY, on ? 'completos' : 'tres-lineas'); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ }
  syncFullItem();
  const body = $('listBody');
  body.classList.toggle('full', on);
  for (const li of body.querySelectorAll('.lv-row')) li.dataset.want = on ? '1' : '';""",
"""/* «Ver textos completos» (menú ⋮): todas las filas expandidas, cada una con su ⌃ para contraerla.
   Al abrir la página se empieza con 3 líneas; la elección vale mientras la página esté abierta. */
function setFull(on) {
  ls.full = on;
  syncFullItem();
  const body = $('listBody');
  for (const li of body.querySelectorAll('.lv-row')) li.dataset.want = on ? '1' : '';""")
rep("  ls.full = savedFull(); $('listBody').classList.toggle('full', ls.full);\n",
    "  try { localStorage.removeItem('conexiones-biblia-textos'); } catch (_) { /* sin memoria */ }   /* la elección de textos completos ya no se guarda */\n")

# ---------- «Ver las N» sin mover la pantalla ----------
rep("""function toggleShowAll(v) {
  const cur = ls.cur; if (!cur) return;
  const on = !ls.showAll.has(v);
  if (on) ls.showAll.add(v); else ls.showAll.delete(v);
  const old = $('listBody').querySelector('.ls-grp.lv[data-v="' + v + '"]');
  if (!old) return;
  const neu = txtGroup(v, cur.groups.get(v) || []);
  old.replaceWith(neu);
  if (vstate === 'ready') { fillOwn(neu.querySelector('.ls-vt')); fillRows(neu); }
  const mb = neu.querySelector('.lv-more');
  if (mb) {
    if (!on) { const r = mb.getBoundingClientRect(); if (r.bottom < 0 || r.top > window.innerHeight) mb.scrollIntoView({ block: 'center' }); }
    mb.focus({ preventScroll: true });
  }
}""", """/* «Ver las N» / «Ver menos»: se agregan o se quitan solo las filas que cambian (las demás se quedan como estaban,
   abiertas o cerradas) y la pantalla no se mueve: al abrir, lo que estabas leyendo se queda en su lugar y las filas
   nuevas aparecen hacia abajo; al cerrar, el botón se queda bajo el dedo. */
const rowKey = (a) => a.dataset.v + ':' + a.dataset.x + ':' + a.dataset.mv + ':' + a.dataset.mx;
function toggleShowAll(v) {
  const cur = ls.cur; if (!cur) return;
  const g = $('listBody').querySelector('.ls-grp.lv[data-v="' + v + '"]');
  const ul = g && g.querySelector('ul.lv-refs'), mb = g && g.querySelector('.lv-more');
  if (!ul || !mb) return;
  const on = !ls.showAll.has(v), arr = cur.groups.get(v) || [];
  if (on) ls.showAll.add(v); else ls.showAll.delete(v);
  const rows = [...ul.children];
  let anchor = mb;
  if (on) {                                             /* la primera fila que se ve debajo del versículo fijo */
    const hb = Math.max(0, g.querySelector('.lv-head').getBoundingClientRect().bottom);
    anchor = rows.find((li) => li.getBoundingClientRect().bottom > hb + 8) || mb;
  }
  const y0 = anchor.getBoundingClientRect().top;
  const have = new Map(rows.map((li) => [rowKey(li.querySelector('a.lv-go')), li]));
  const frag = document.createDocumentFragment();
  for (const it of shownItems(arr, v)) frag.append(have.get(it.ov + ':' + it.ox + ':' + it.mv + ':' + it.mx) || rowFor(it));
  ul.textContent = ''; ul.append(frag);
  mb.textContent = on ? 'Ver menos' : 'Ver las ' + fmt(arr.length);
  mb.setAttribute('aria-expanded', String(on));
  if (vstate === 'ready') fillRows(g);
  measureRows(ul);                                      /* ya, para acomodar la pantalla con las alturas finales */
  const dy = anchor.getBoundingClientRect().top - y0;
  if (Math.abs(dy) > 0.5) window.scrollBy(0, dy);
  mb.focus({ preventScroll: true });
}""")
open(OUT, 'w', encoding='utf-8').write(s)
print('ok', len(s.encode('utf-8')))
