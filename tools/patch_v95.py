"""v95: el libro abierto (libro, capítulo y versículo) va dentro del buscador, en el extremo izquierdo y sin contorno, y también dentro
de los demás cuadros donde se escribe una cita (agregar a un estudio, Memorizar: Agregar pasaje(s), Grupo de pasajes y
Editar el grupo). En esos, al elegir, la cita llena el cuadro; se puede elegir un versículo o varios seguidos.
El selector de listas de Memorizar (mzPk) se quita: ahora todos usan la misma lista de libros."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)

# ---------- 1. el buscador: el libro adentro, entre la × y la lupa ----------
rep('.toolbar .jumpbox #jump { height: 44px; padding: 0 82px 0 13px; border-radius: 12px; font-size: 16px; }\n'
    '.toolbar .jumpbox #jump:placeholder-shown { padding-right: 46px; }',
    '.toolbar .jumpbox #jump { height: 44px; padding: 0 82px 0 46px; border-radius: 12px; font-size: 16px; }   /* a la izquierda, el libro */\n'
    '.toolbar .jumpbox #jump:placeholder-shown { padding-right: 46px; }')
rep('.jbook { flex: none; display: grid; place-items: center; width: 44px; height: 44px; padding: 0; border: 1px solid var(--axis); border-radius: 12px; background: var(--surface); color: var(--ink); cursor: pointer; }\n'
    '.jbook svg { width: 22px; height: 22px; fill: none; stroke: currentColor; stroke-width: 1.9; stroke-linecap: round; stroke-linejoin: round; }\n'
    '.jbook:hover { background: var(--grid); }\n'
    '.jbook:focus-visible { outline: 2px solid var(--focus); outline-offset: 1px; }\n',
    '.jbook { position: absolute; top: 50%; left: 4px; transform: translateY(-50%); display: grid; place-items: center; width: 38px; height: 38px; padding: 0; border: 0; border-radius: 10px; background: transparent; color: var(--ink); cursor: pointer; }\n'
    '.jbook svg, .bkin svg { width: 22px; height: 22px; fill: none; stroke: currentColor; stroke-width: 1.9; stroke-linecap: round; stroke-linejoin: round; }\n'
    '.jbook:hover, .bkin:hover { background: var(--grid); }\n'
    '.jbook:focus-visible, .bkin:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }\n'
    '/* el mismo libro dentro de los demás cuadros donde se escribe una cita */\n'
    '.bkbox { position: relative; display: block; flex: 1 1 auto; min-width: 0; }\n'
    '.bkbox > input { width: 100%; }\n'
    '.std .bkbox > input, .bkbox > input { padding-left: 44px; }\n'
    '.bkin { position: absolute; top: 50%; left: 3px; transform: translateY(-50%); display: grid; place-items: center; width: 38px; height: 38px; padding: 0; border: 0; border-radius: 8px; background: transparent; color: var(--ink); cursor: pointer; }\n')
BOOK_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 6.5C10 5 7 4.6 3.5 5.2V19c3.5-.6 6.5-.2 8.5 1.3 2-1.5 5-1.9 8.5-1.3V5.2C17 4.6 14 5 12 6.5z"/><path d="M12 6.5v13.8"/><path d="M6 9.2h3M6 12.2h3M6 15.2h3"/><path d="M15 9.2h3M15 12.2h3M15 15.2h3"/></svg>'
JB = '          <button class="jbook" type="button" id="jumpBook" aria-label="Buscar por libro, capítulo y versículo" title="Buscar por libro, capítulo y versículo">' + BOOK_SVG + '</button>\n'
rep(JB + '          <div class="jumpbox">\n', '          <div class="jumpbox">\n  ' + JB)

# ---------- 2. la lista de libros, para llenar un cuadro: un versículo o varios seguidos ----------
rep(".pk-all:focus-visible { outline: 2px solid var(--focus); outline-offset: 1px; }\n",
    ".pk-all:focus-visible { outline: 2px solid var(--focus); outline-offset: 1px; }\n"
    "/* al elegir una cita para un cuadro: abajo, la cita elegida y «Usar» */\n"
    ".pk-foot { position: sticky; bottom: 0; display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-top: 6px; padding: 12px 16px calc(12px + env(safe-area-inset-bottom, 0px)); border-top: 1px solid var(--border); background: var(--surface); }\n"
    ".pk-fcur { min-width: 0; margin: 0; font: 700 17px/1.3 var(--font-body); }\n"
    ".pk-fcur.hint { color: var(--ink-2); font: 400 14px/1.35 var(--font-body); }\n"
    ".pk-use { flex: none; height: 42px; padding: 0 22px; border-radius: 10px; font-weight: 600; }\n"
    ".pk-use:disabled { opacity: 0.45; cursor: default; }\n")
rep("const pk = { view: 'libros', open: -1, c: -1, pick: null };",
    "const pk = { view: 'libros', open: -1, c: -1, pick: null, a: -1, z: -1 };   /* a-z: los versículos elegidos para un cuadro */\n"
    "const BOOK_SVG = '" + BOOK_SVG + "';")
rep("function pkOpen(view, pick) {                           /* pick: { v, go(v) }: elegir un versículo (Memorizar), en vez de abrirlo */",
    "function pkOpen(view, pick) {                           /* pick: { v, go(v) }: elegir un versículo (Memorizar), en vez de abrirlo;\n"
    "                                                           con fill: la cita para un cuadro, go(texto) (ver bkField) */")
rep("function pkVerses(c) {                                  /* los versículos del capítulo */\n",
    "function pkVerses(c) {                                  /* los versículos del capítulo */\n"
    "  if (pk.pick && pk.pick.fill) { pkFillVerses(c); return; }\n")
rep("function pkRecent() {",
    "function pkFillVerses(c) {                              /* para un cuadro: uno, o el primero y el último de varios; luego «Usar» */\n"
    "  pk.view = 'versiculos'; pk.c = c; pk.a = pk.z = -1; pkHeadSet('Seleccionar versículo', 'Volver a los libros');\n"
    "  const body = $('pkBody'), grid = el('div', 'pk-grid'), top = el('div', 'pk-subr');\n"
    "  grid.setAttribute('role', 'group'); grid.setAttribute('aria-label', 'Versículos de ' + chapterName(c));\n"
    "  for (let i = 0; i < chapVerses[c]; i++) {\n"
    "    const n = el('button', 'pk-n', String(i + 1)); n.type = 'button'; n.dataset.v = String(chapStart[c] + i);\n"
    "    n.setAttribute('aria-label', refText(chapStart[c] + i, 0)); n.setAttribute('aria-pressed', 'false'); grid.append(n);\n"
    "  }\n"
    "  top.append(el('h3', 'pk-sub', chapterName(c)));\n"
    "  if (pk.pick.chap) { const all = el('button', 'pk-all', 'Todo el capítulo'); all.type = 'button'; all.dataset.all = String(c); top.append(all); }\n"
    "  const foot = el('div', 'pk-foot'), cur = el('p', 'pk-fcur'), use = el('button', 'btn pri pk-use', 'Usar');\n"
    "  cur.id = 'pkFCur'; cur.setAttribute('aria-live', 'polite'); use.type = 'button'; use.id = 'pkUse';\n"
    "  foot.append(cur, use);\n"
    "  body.textContent = ''; body.append(top, grid, foot); pkFillPaint();\n"
    "  $('pkDlg').scrollTop = 0;\n"
    "}\n"
    "function pkFillTap(v) {                                 /* el primero; otro después, el último (hasta max); antes, empieza ahí */\n"
    "  const max = pk.pick.max || 0;\n"
    "  if (pk.a < 0 || v < pk.a || (max && v - pk.a >= max)) pk.a = pk.z = v;\n"
    "  else if (v === pk.a && pk.z === pk.a) pk.a = pk.z = -1;   /* tocar otra vez el único: se quita */\n"
    "  else pk.z = v;\n"
    "  pkFillPaint();\n"
    "}\n"
    "function pkFillPaint() {\n"
    "  for (const n of $('pkBody').querySelectorAll('.pk-n[data-v]')) { const on = pk.a >= 0 && +n.dataset.v >= pk.a && +n.dataset.v <= pk.z; n.classList.toggle('cur', on); n.setAttribute('aria-pressed', String(on)); }\n"
    "  const cur = $('pkFCur'), use = $('pkUse'), max = pk.pick.max || 0; if (!cur) return;\n"
    "  cur.classList.toggle('hint', pk.a < 0);\n"
    "  cur.textContent = pk.a >= 0 ? refText(pk.a, pk.z - pk.a) : 'Toca un versículo; para varios, toca también el último' + (max ? ' (hasta ' + max + ')' : '') + '.';\n"
    "  use.disabled = pk.a < 0;\n"
    "}\n"
    "function pkFillUse(t) { const go = pk.pick.go; pkClose(); go(t); }\n"
    "/* el libro abierto dentro de un cuadro donde se escribe una cita: o: { max (versículos), chap (se puede «Todo el capítulo») } */\n"
    "function bkField(inp, o) {\n"
    "  const box = el('span', 'bkbox'), b = el('button', 'bkin');\n"
    "  b.type = 'button'; b.title = 'Elegir libro, capítulo y versículo'; b.setAttribute('aria-label', b.title); b.innerHTML = BOOK_SVG;\n"
    "  if (inp.parentNode) inp.parentNode.insertBefore(box, inp);\n"
    "  box.append(b, inp);\n"
    "  b.addEventListener('click', () => {\n"
    "    let v = -1;                                         /* si ya tiene una cita, se abre en su libro */\n"
    "    try { const p = parsePassages(inp.value); if (p.blocks.length) v = p.blocks[0].v0; } catch (_) { v = -1; }\n"
    "    pkOpen(v >= 0 ? 'cap' : null, { fill: true, v, max: (o && o.max) || 0, chap: !!(o && o.chap), go: (t) => {\n"
    "      inp.value = t; inp.dispatchEvent(new Event('input', { bubbles: true }));\n"
    "      if (matchMedia('(pointer: fine)').matches) { try { inp.focus(); inp.setSelectionRange(t.length, t.length); } catch (_) { /* sin foco */ } }\n"
    "    } });\n"
    "  });\n"
    "  return box;\n"
    "}\n"
    "function pkRecent() {")
rep("function pkChapAll(c) { const b = chapBook[c]; pkGo(BOOKS[b][4] === 1 ? BOOKS[b][0] : chapterName(c)); }   /* «Todo el capítulo» */",
    "function pkChapAll(c) { const b = chapBook[c], t = BOOKS[b][4] === 1 ? BOOKS[b][0] : chapterName(c); if (pk.pick && pk.pick.fill) pkFillUse(t); else pkGo(t); }   /* «Todo el capítulo» */")
rep("  if (pk.pick) { const go = pk.pick.go; pkClose(); go(v); return; }   /* (o el que se va a memorizar) */",
    "  if (pk.pick && pk.pick.fill) { pkFillTap(v); return; }  /* (para un cuadro: se marca) */\n"
    "  if (pk.pick) { const go = pk.pick.go; pkClose(); go(v); return; }   /* (o el que se va a memorizar) */")
rep("    else if (t.dataset.t != null) pkGo(t.dataset.t);\n  });",
    "    else if (t.dataset.t != null) pkGo(t.dataset.t);\n"
    "    else if (t.id === 'pkUse' && pk.a >= 0) pkFillUse(refText(pk.a, pk.z - pk.a));\n  });")

# ---------- 3. los cuadros ----------
# agregar a un estudio
rep("  $('stAddF').addEventListener('submit', (e) => {", "  bkField($('stAddIn'), { chap: true });\n  $('stAddF').addEventListener('submit', (e) => {")
# Memorizar: Agregar pasaje(s): el libro en el cuadro (sin «O elígelo» ni el selector de listas)
rep('    <h3 class="std-h">O elígelo</h3>\n    <button class="btn mzpd-pk" type="button" id="mzPDPk">Elegir libro, capítulo y versículo</button>\n', '')
rep("  $('mzPDPk').addEventListener('click', () => mzPickOpen('Agregar', (t) => { pdAdd(t); }));\n", "  bkField(pdIn, { max: MZ_MAXV });\n")
i = s.index('<dialog class="src mzl mzpk std" id="mzPk"'); j = s.index('</dialog>\n', i) + len('</dialog>\n'); s = s[:i] + s[j:]
i = s.index("  /* el selector: libro, capítulo y versículo(s) */\n"); j = s.index("  const gd = $('mzGDlg')", i); s = s[:i] + s[j:]
for css in ('.mzpk select { width: 100%; height: 44px; margin: 2px 0 12px; font: 16px var(--font-body); }\n',
            '.mzpk label { display: block; font-weight: 600; }\n',
            '.mzpk-cur { margin: 4px 0 12px; font-weight: 600; }\n',
            '.mzpk label { margin: 12px 0 4px; color: var(--ink-2); font-size: 12.5px; font-weight: 600; }\n',
            '.mzpk .std-foot, .mzpk .mzg-btns { margin-top: 18px; padding-top: 12px; border-top: 1px solid var(--grid); }\n',
            '.mzpd-pk { margin-top: 10px; }\n',
            '.mzgd-pk { width: 36px; height: 36px; border: 0; border-radius: var(--radius); background: none; color: var(--ink-2); cursor: pointer; }\n',
            '.mzgd-pk svg { width: 20px; height: 20px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }\n'):
    rep(css, '')
i = s.index('.mzpk select { height: 44px;'); j = s.index('\n', i) + 1; s = s[:i] + s[j:]
rep('.std .mzpd-pk, .std .mzgd-more {', '.std .mzgd-more {')
# Grupo de pasajes y Editar el grupo: cada cita con el libro adentro (sin el botón aparte)
rep('.mzgd-row { display: grid; grid-template-columns: minmax(0, 1fr) 36px 36px;', '.mzgd-row { display: grid; grid-template-columns: minmax(0, 1fr) 36px;')
rep('.std .mzgd-row { grid-template-columns: minmax(0, 1fr) 38px 38px;', '.std .mzgd-row { grid-template-columns: minmax(0, 1fr) 38px;')
rep('.std .mzgd-pk, .std .mzgd-del { width: 38px;', '.std .mzgd-del { width: 38px;')
rep('.std .mzgd-pk:hover, .std .mzgd-del:hover {', '.std .mzgd-del:hover {')
rep("    const pk = document.createElement('button'); pk.type = 'button'; pk.className = 'mzgd-pk'; pk.title = 'Elegir libro, capítulo y versículo'; pk.setAttribute('aria-label', 'Elegir libro, capítulo y versículo');\n"
    "    pk.innerHTML = '<svg viewBox=\"0 0 24 24\" aria-hidden=\"true\" focusable=\"false\"><path d=\"M4 5.5A1.5 1.5 0 0 1 5.5 4H11v16H5.5A1.5 1.5 0 0 1 4 18.5z\"/><path d=\"M20 5.5A1.5 1.5 0 0 0 18.5 4H13v16h5.5a1.5 1.5 0 0 0 1.5-1.5z\"/></svg>';\n", '')
rep("    r.append(ci, pk, del, ni); return r;", "    r.append(bkField(ci, { max: MZ_MAXV }), del, ni); return r;")
rep("    const pkb = e.target.closest && e.target.closest('.mzgd-pk');\n"
    "    if (pkb) { const ci = pkb.closest('.mzgd-row').querySelector('.mzgd-c'); mzPickOpen('Usar', (t) => { ci.value = t; ci.focus(); }); return; }\n", '', 2)
assert 'mzPickOpen' not in s and 'mzgd-pk' not in s and 'mzPk' not in s and 'mzpk' not in s, 'quedan restos del selector de listas'
open(out, 'w', encoding='utf-8').write(s)
print('ok', len(s))
