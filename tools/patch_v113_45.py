"""v113, partes 4 y 5: pantalla Libros: buscador arriba, cuadrícula de abreviaturas con color por sección, Recientes como ícono de reloj
a la derecha del ⋮; los capítulos pasan a una pantalla propia."""
import sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: sys.exit(f'ERROR: se esperaban {n} y hay {c}: {old[:90]!r}')
    s = s.replace(old, new)

# ---- HTML: el reloj a la derecha del ⋮ ----
rep("""      <div class="menu-pop" id="pkMenu" role="menu" aria-label="Opciones de los libros" hidden></div>
    </div>
  </div>""",
    """      <div class="menu-pop" id="pkMenu" role="menu" aria-label="Opciones de los libros" hidden></div>
    </div>
    <button class="pk-ic" type="button" id="pkRc" aria-label="Recientes" title="Recientes"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4.5 12a7.5 7.5 0 1 0 2.2-5.3"/><path d="M4.5 4.5v3.2h3.2"/><path d="M12 8v4.2l2.8 1.8"/></svg></button>
  </div>""")

# ---- CSS ----
rep(""".pk-body { flex: 1 1 auto; padding: 6px 0 24px; }""",
    """.pk-ic[hidden] { display: none; }
.pk-body { flex: 1 1 auto; padding: 6px 0 24px; }
/* el buscador de arriba y la cuadrícula de libros (una abreviatura por libro, con el color de su sección) */
.pk-q { position: sticky; top: calc(64px + env(safe-area-inset-top, 0px)); z-index: 1; margin: 0; padding: 8px 12px 10px; background: var(--surface); }
.pk-q svg { position: absolute; left: 26px; top: 50%; width: 20px; height: 20px; transform: translateY(-50%); fill: none; stroke: var(--ink-2); stroke-width: 2.1; stroke-linecap: round; pointer-events: none; }
.pk-q input { box-sizing: border-box; width: 100%; height: 44px; padding: 0 14px 0 44px; border: 0; border-radius: 999px; background: var(--grid); color: var(--ink); font: 400 16px/1 var(--font-body); }
.pk-q input:focus { outline: 2px solid var(--focus); outline-offset: 0; }
.pk-gogo { display: block; width: calc(100% - 24px); margin: 0 12px 10px; padding: 12px 16px; border: 1px solid var(--axis); border-radius: 12px; background: var(--surface); color: var(--ink); font: 600 16px/1.3 var(--font-body); text-align: left; cursor: pointer; }
.pk-gogo:hover { background: var(--grid); }
.pk-bg { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 3px; padding: 0 12px 6px; }
.pk-bg .pk-b { --h: 60; width: auto; min-width: 0; height: 48px; padding: 0 2px; border-radius: 6px; background: color-mix(in srgb, hsl(var(--h) 75% 52%) 20%, var(--surface)); font: 500 15px/1 var(--font-body); text-align: center; white-space: nowrap; overflow: hidden; text-overflow: clip; }
.pk-bg .pk-b:hover { background: color-mix(in srgb, hsl(var(--h) 75% 52%) 34%, var(--surface)); }
.pk-bg .pk-b.cur { background: color-mix(in srgb, hsl(var(--h) 75% 52%) 20%, var(--surface)); font-weight: 800; box-shadow: inset 0 0 0 2px var(--ink); }
.pk-bg .pk-b[data-s="1"] { --h: 205; } .pk-bg .pk-b[data-s="2"] { --h: 22; } .pk-bg .pk-b[data-s="3"] { --h: 140; } .pk-bg .pk-b[data-s="4"] { --h: 350; }
.pk-bg .pk-b[hidden] { display: none; }
.pk-none { margin: 12px 20px; color: var(--ink-2); }
@media (max-width: 350px) { .pk-bg .pk-b { font-size: 13.5px; } }""")

# ---- JS: abreviaturas, secciones, pantalla de libros ----
old_start = s.index("function pkBooks(open, show) {")
old_end = s.index("function pkExpand(b) {")
old_end2 = s.index("function pkVerses(c) {")
new_books = r'''const PK_ABR = { 'Génesis': 'Gén', 'Éxodo': 'Éxo', 'Levítico': 'Lev', 'Números': 'Núm', 'Deuteronomio': 'Deut', 'Josué': 'Jos', 'Jueces': 'Jue', 'Rut': 'Rut', '1 Samuel': '1 Sam', '2 Samuel': '2 Sam', '1 Reyes': '1 Rey', '2 Reyes': '2 Rey', '1 Crónicas': '1 Crón', '2 Crónicas': '2 Crón', 'Esdras': 'Esd', 'Nehemías': 'Neh', 'Ester': 'Est', 'Job': 'Job', 'Salmos': 'Sal', 'Proverbios': 'Prov', 'Eclesiastés': 'Ecl', 'Cantares': 'Cant', 'Isaías': 'Isa', 'Jeremías': 'Jer', 'Lamentaciones': 'Lam', 'Ezequiel': 'Eze', 'Daniel': 'Dan', 'Oseas': 'Ose', 'Joel': 'Joel', 'Amós': 'Amós', 'Abdías': 'Abd', 'Jonás': 'Jon', 'Miqueas': 'Miq', 'Nahúm': 'Nah', 'Habacuc': 'Hab', 'Sofonías': 'Sof', 'Hageo': 'Hag', 'Zacarías': 'Zac', 'Malaquías': 'Mal', 'Mateo': 'Mat', 'Marcos': 'Mar', 'Lucas': 'Luc', 'Juan': 'Juan', 'Hechos': 'Hech', 'Romanos': 'Rom', '1 Corintios': '1 Cor', '2 Corintios': '2 Cor', 'Gálatas': 'Gál', 'Efesios': 'Efe', 'Filipenses': 'Fil', 'Colosenses': 'Col', '1 Tesalonicenses': '1 Ts', '2 Tesalonicenses': '2 Ts', '1 Timoteo': '1 Tim', '2 Timoteo': '2 Tim', 'Tito': 'Tit', 'Filemón': 'Film', 'Hebreos': 'Heb', 'Santiago': 'Sant', '1 Pedro': '1 Ped', '2 Pedro': '2 Ped', '1 Juan': '1 Jn', '2 Juan': '2 Jn', '3 Juan': '3 Jn', 'Judas': 'Jud', 'Apocalipsis': 'Apoc' };
const pkAbr = (b) => PK_ABR[BOOKS[b][0]] || BOOKS[b][1];
function pkSec(b) {                                     /* el color: 0–4 (ley, historia, poesía, profetas mayores, profetas menores; evangelios, Hechos, cartas de Pablo, cartas generales, Apocalipsis) */
  if (b < 39) return b < 5 ? 0 : b < 17 ? 1 : b < 22 || b === 24 ? 2 : b < 27 ? 3 : 4;
  return b < 43 ? 0 : b === 43 ? 1 : b < 57 ? 2 : b < 65 ? 3 : 4;
}
const pkNorm = (t) => t.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/\s+/g, ' ').trim();
function pkBooks(open, show) {                          /* los libros, en cuadrícula; open: pasar directo a los capítulos de ese libro */
  if (open >= 0) { pkChapters(open); return; }
  pk.view = 'libros'; pk.open = -1; pkHeadSet('Libros', 'Cerrar');
  const body = $('pkBody'), cfg = pkCfg(), v0 = pkCurV(), cur = v0 >= 0 ? chapBook[verseChap[v0]] : -1;
  const order = [...BOOKS.keys()];
  if (cfg.orden === 'alfabetico') order.sort((a, b) => pkKey(a).localeCompare(pkKey(b), 'es'));
  body.textContent = '';
  const q = el('div', 'pk-q'), inp = el('input'), mag = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  mag.setAttribute('viewBox', '0 0 24 24'); mag.setAttribute('aria-hidden', 'true'); mag.innerHTML = '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5"/>';
  inp.type = 'text'; inp.id = 'pkQ'; inp.placeholder = 'Introduce un pasaje'; inp.setAttribute('aria-label', 'Buscar un libro o escribir un pasaje (Juan 3:16)');
  inp.autocomplete = 'off'; inp.spellcheck = false; inp.setAttribute('enterkeyhint', 'go');
  q.append(mag, inp);
  const go = el('button', 'pk-gogo'); go.type = 'button'; go.hidden = true; go.id = 'pkGoGo';
  const none = el('p', 'pk-none', 'Ningún libro se llama así.'); none.hidden = true;
  const wrap = el('div'); wrap.id = 'pkBooksW';
  let grid = null, sec = -1;
  for (const b of order) {
    const part = b < 39 ? 0 : 1;
    if (!grid || (cfg.orden !== 'alfabetico' && part !== sec)) {
      sec = part;
      if (cfg.orden !== 'alfabetico') wrap.append(el('div', 'pk-sec', sec ? 'Nuevo Testamento' : 'Antiguo Testamento'));
      grid = el('div', 'pk-bg'); wrap.append(grid);
    }
    const bt = el('button', 'pk-b' + (b === cur ? ' cur' : ''), pkAbr(b));
    bt.type = 'button'; bt.dataset.b = String(b); bt.dataset.s = String(pkSec(b)); bt.title = BOOKS[b][0]; bt.setAttribute('aria-label', BOOKS[b][0]);
    bt.dataset.n = pkNorm(BOOKS[b][0]) + '|' + pkNorm(pkAbr(b));
    grid.append(bt);
  }
  body.append(q, go, none, wrap);
  const filter = () => {                                /* sin números: filtra los libros; con números: ofrece ir al pasaje */
    const t = inp.value.trim(), n = pkNorm(t);
    let txt = '';
    if (/\d/.test(n) && /[a-z]/.test(n) && !/^\d?\s?[a-z]+$/.test(n.replace(/^(\d)\s*/, '$1 '))) { try { const p = parsePassages(t); if (p.blocks.length && !p.error) txt = refText(p.blocks[0].v0, p.blocks[0].v1 - p.blocks[0].v0); } catch (_) { txt = ''; } }
    go.hidden = !txt; go.dataset.t = txt; go.textContent = txt ? 'Ir a ' + txt : '';
    let any = false;
    for (const bt of wrap.querySelectorAll('.pk-b')) {
      const show = !n || txt || bt.dataset.n.split('|').some((x) => x.startsWith(n) || x.split(' ').some((w) => w.length > 1 && w.startsWith(n)));
      bt.hidden = !show; if (show) any = true;
    }
    for (const h of wrap.querySelectorAll('.pk-sec')) h.hidden = !!(n && !txt);
    none.hidden = any || !!txt;
    wrap.hidden = !!txt;
  };
  inp.addEventListener('input', filter);
  inp.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter') return;
    e.preventDefault();
    if (!go.hidden) { pkGoText(go.dataset.t); return; }
    const vis = [...wrap.querySelectorAll('.pk-b:not([hidden])')];
    if (vis.length === 1) pkChapters(+vis[0].dataset.b);
  });
  go.addEventListener('click', () => pkGoText(go.dataset.t));
  const t = body.querySelector('.pk-b[data-b="' + show + '"]');
  requestAnimationFrame(() => { const d = $('pkDlg'); if (t && d.open) d.scrollTop = Math.max(0, t.offsetTop - $('pkBody').offsetTop - 130); else d.scrollTop = 0; });
}
function pkGoText(text) {                               /* un pasaje escrito en el buscador de los libros */
  if (pk.pick && pk.pick.fill) { pkFillUse(text); return; }
  if (pk.pick) { let v = -1; try { const p = parsePassages(text); if (p.blocks.length) v = p.blocks[0].v0; } catch (_) { v = -1; } if (v < 0) return; const go = pk.pick.go; pkClose(); go(v); return; }
  pkGo(text);
}
function pkChapters(b) {                                /* los capítulos del libro */
  pk.view = 'capitulos'; pk.open = b; pkHeadSet(BOOKS[b][0], 'Volver a los libros');
  const body = $('pkBody'), grid = el('div', 'pk-grid'), c0 = bookFirst[b], v0 = pkCurV(), curC = v0 >= 0 ? verseChap[v0] : -1;
  grid.setAttribute('role', 'group'); grid.setAttribute('aria-label', 'Capítulos de ' + BOOKS[b][0]);
  for (let i = 0; i < BOOKS[b][4]; i++) {
    const n = el('button', 'pk-n' + (c0 + i === curC ? ' cur' : ''), String(i + 1));
    n.type = 'button'; n.dataset.c = String(c0 + i); n.setAttribute('aria-label', chapterName(c0 + i));
    grid.append(n);
  }
  body.textContent = ''; body.append(el('h3', 'pk-sub', 'Capítulos'), grid);
  $('pkDlg').scrollTop = 0;
}
'''
s = s[:old_start] + new_books + s[old_end2:]

# click en un libro: sus capítulos
rep("if (t.classList.contains('pk-b')) pkExpand(+t.dataset.b);", "if (t.classList.contains('pk-b')) pkChapters(+t.dataset.b);\n    else if (t.id === 'pkGoGo') return;")
# volver
rep("""$('pkBack').addEventListener('click', () => { if (pk.view === 'libros') pkClose(); else pkBooks(pk.view === 'versiculos' ? chapBook[pk.c] : -1, -1); });""",
    """$('pkBack').addEventListener('click', pkUp);""")
rep("""    if (pk.view !== 'libros') { e.preventDefault(); pkBooks(pk.view === 'versiculos' ? chapBook[pk.c] : -1, -1); }""",
    """    if (pk.view !== 'libros') { e.preventDefault(); pkUp(); }""")
rep("function wirePk() {", """function pkUp() {                                        /* atrás: versículos → capítulos → libros → cerrar */
  if (pk.view === 'libros') pkClose();
  else if (pk.view === 'versiculos') pkChapters(chapBook[pk.c]);
  else pkBooks(-1, pk.view === 'capitulos' ? pk.open : -1);
}
function wirePk() {""")
# reloj
rep("""  $('pkMenuBtn').addEventListener('click', () => pkMenu($('pkMenu').hidden));""",
    """  $('pkMenuBtn').addEventListener('click', () => pkMenu($('pkMenu').hidden));
  $('pkRc').addEventListener('click', () => { pkMenu(false); pkRecent(); });""")
rep("""  let rc = null;                                        /* (al elegir para Memorizar: solo el orden de los libros) */
  if (!pk.pick) {
    rc = el('button'); rc.type = 'button'; rc.setAttribute('role', 'menuitem'); rc.dataset.pk = 'rc';
    rc.innerHTML = ic('<path d="M4.5 12a7.5 7.5 0 1 0 2.2-5.3"/><path d="M4.5 4.5v3.2h3.2"/><path d="M12 8v4.2l2.8 1.8"/>'); rc.append(el('span', null, 'Recientes'));
    m.append(rc, el('div', 'pk-sep'));
  }
""", "")
rep("const f = m.querySelector('[aria-checked=\"true\"]') || rc;", "const f = m.querySelector('[aria-checked=\"true\"]');")
rep("    if (k === 'rc') { pkRecent(); return; }\n", "")
rep("    if (pk.view === 'libros') pkBooks(pk.open, -1);", "    if (pk.view === 'libros') pkBooks(-1, -1);")
# abrir
rep("""  if (view === 'recientes') pkRecent(); else pkBooks(view === 'cap' && c >= 0 ? chapBook[c] : -1, c >= 0 ? chapBook[c] : -1);""",
    """  $('pkRc').hidden = !!pk.pick;                           /* (al elegir para Memorizar no hay recientes) */
  if (view === 'recientes') pkRecent(); else pkBooks(view === 'cap' && c >= 0 ? chapBook[c] : -1, c >= 0 ? chapBook[c] : -1);""")
open(F, 'w', encoding='utf-8').write(s)
print('ok partes 4 y 5')
