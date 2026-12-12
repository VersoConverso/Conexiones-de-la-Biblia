# v119 parte 1: el selector de libro, capítulo y versículo funciona igual en todas partes
import sys
P = sys.argv[1]
s = open(P, encoding='utf-8').read()
def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n: sys.exit('NO (%d): %s' % (c, a[:90]))
    s = s.replace(a, b)

# CSS: sin cuadro vacío sobre los libros; lupa a la derecha del buscador de los libros; la lupa de Memorizar siempre se ve
R(""".pk-q svg { position: absolute; left: 26px; top: 50%; width: 20px; height: 20px; transform: translateY(-50%); fill: none; stroke: var(--ink-2); stroke-width: 2.1; stroke-linecap: round; pointer-events: none; }
.pk-q input { box-sizing: border-box; width: 100%; height: 44px; padding: 0 14px 0 44px;""",
""".pk-qgo { position: absolute; right: 16px; top: 50%; display: grid; place-items: center; width: 40px; height: 40px; padding: 0; border: 0; border-radius: 50%; background: transparent; color: var(--ink); transform: translateY(-50%); cursor: pointer; }
.pk-qgo svg { width: 21px; height: 21px; fill: none; stroke: currentColor; stroke-width: 2.1; stroke-linecap: round; }
@media (hover: hover) { .pk-qgo:hover { background: color-mix(in srgb, var(--ink) 8%, transparent); } }
.pk-qgo:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }
.pk-q input { box-sizing: border-box; width: 100%; height: 44px; padding: 0 52px 0 18px;""")
R("""@media (hover: hover) { .pk-gogo:hover { background: var(--grid); } }""",
"""@media (hover: hover) { .pk-gogo:hover { background: var(--grid); } }
.pk-gogo[hidden] { display: none; }   /* solo cuando hay un pasaje escrito */""")
R(""".bkbox > input:placeholder-shown ~ .bkgo { display: none; }   /* sin texto no hay nada que agregar: sin ✓ */""",
""".bkbox > input:placeholder-shown ~ .bkgo { display: none; }   /* sin texto no hay nada que agregar: sin ✓ */
.bkbox > input:placeholder-shown ~ .bkgo.bkmag { display: grid; }   /* la lupa de una búsqueda sí se ve siempre */""")

# el buscador de los libros: la lupa, botón a la derecha (como en Biblia)
R("""  const q = el('div', 'pk-q'), inp = el('input'), mag = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  mag.setAttribute('viewBox', '0 0 24 24'); mag.setAttribute('aria-hidden', 'true'); mag.innerHTML = '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5"/>';""",
"""  const q = el('div', 'pk-q'), inp = el('input'), mag = el('button', 'pk-qgo');
  mag.type = 'button'; mag.id = 'pkQGo'; mag.title = 'Buscar'; mag.setAttribute('aria-label', 'Buscar');
  mag.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5"/></svg>';""")
R("""  q.append(mag, inp);""", """  q.append(inp, mag);""")
R("""  inp.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter') return;
    e.preventDefault();
    if (!go.hidden) { pkGoText(go.dataset.t); return; }
    const vis = [...wrap.querySelectorAll('.pk-b:not([hidden])')];
    if (vis.length === 1) pkChapters(+vis[0].dataset.b);
  });""",
"""  const run = () => {                                   /* Intro o la lupa: el pasaje escrito o, si queda un solo libro, sus capítulos */
    if (!inp.value.trim()) { try { inp.focus(); } catch (_) { /* sin foco */ } return; }
    if (!go.hidden) { pkGoText(go.dataset.t); return; }
    const vis = [...wrap.querySelectorAll('.pk-b:not([hidden])')];
    if (vis.length === 1) pkChapters(+vis[0].dataset.b);
  };
  inp.addEventListener('keydown', (e) => { if (e.key !== 'Enter') return; e.preventDefault(); run(); });
  mag.addEventListener('click', run);""")

# recientes en todas las ventanas (también al elegir para un cuadro o para Memorizar)
R("""  $('pkRc').hidden = !!pk.pick;                           /* (al elegir para Memorizar no hay recientes) */""",
"""  $('pkRc').hidden = false;                               /* recientes siempre, junto al ⋮ */""")
R("""function pkRecent() {
  pk.view = 'recientes'; pkHeadSet('Recientes', 'Volver a los libros');
  const body = $('pkBody'), list = recentList();""",
"""const pkIsPas = (t) => { try { const p = parsePassages(t); return p.blocks.length > 0 && !p.error; } catch (_) { return false; } };
function pkRecent() {
  pk.view = 'recientes'; pkHeadSet('Recientes', 'Volver a los libros');
  const body = $('pkBody'), list = recentList().filter((t) => !pk.pick || (pk.pick.fill && pk.pick.words) || pkIsPas(t));   /* para un cuadro, solo citas (salvo donde también se buscan palabras) */""")
R("""    else if (t.dataset.t != null) pkGo(t.dataset.t);
  });""",
"""    else if (t.dataset.t != null) { if (pk.pick) pkGoText(t.dataset.t); else pkGo(t.dataset.t); }
  });""")

# elegir el versículo (o el capítulo, o un reciente) ejecuta: se agrega, se cambia o se busca, no solo se escribe
R("""function pkFillUse(t) { const go = pk.pick.go; pkClose(); go(t); }""",
"""function pkFillUse(t) { const go = pk.pick.go; pkClose(); if (pkIsPas(t)) addRecent(t); go(t); }""")
R("""  if (pk.pick) { let v = -1; try { const p = parsePassages(text); if (p.blocks.length) v = p.blocks[0].v0; } catch (_) { v = -1; } if (v < 0) return; const go = pk.pick.go; pkClose(); go(v); return; }""",
"""  if (pk.pick) { let v = -1; try { const p = parsePassages(text); if (p.blocks.length) v = p.blocks[0].v0; } catch (_) { v = -1; } if (v < 0) return; const go = pk.pick.go; pkClose(); addRecent(refText(v, 0)); go(v); return; }""")
R("""  if (pk.pick) { const go = pk.pick.go; pkClose(); go(v); return; }   /* (o el que se va a memorizar) */""",
"""  if (pk.pick) { const go = pk.pick.go; pkClose(); addRecent(refText(v, 0)); go(v); return; }   /* (o el que se va a memorizar) */""")
R("""/* el libro abierto dentro de un cuadro donde se escribe una cita: o: { max (versículos), chap (se puede «Todo el capítulo») } */""",
"""/* el libro abierto dentro de un cuadro donde se escribe una cita: o: { max (versículos), chap (se puede «Todo el capítulo»),
   words (el cuadro también busca palabras), keep (solo escribir la cita, sin enviar: las filas de un grupo) }.
   Lo elegido se escribe y se envía el formulario del cuadro, como al tocar su ✓ o su lupa. */""")
R("""    pkOpen(v >= 0 ? 'cap' : null, { fill: true, v, max: (o && o.max) || 0, chap: !!(o && o.chap), go: (t) => {
      inp.value = t; inp.dispatchEvent(new Event('input', { bubbles: true }));
      if (matchMedia('(pointer: fine)').matches) { try { inp.focus(); inp.setSelectionRange(t.length, t.length); } catch (_) { /* sin foco */ } }
    } });""",
"""    pkOpen(v >= 0 ? 'cap' : null, { fill: true, v, max: (o && o.max) || 0, chap: !!(o && o.chap), words: !!(o && o.words), go: (t) => {
      inp.value = t; inp.dispatchEvent(new Event('input', { bubbles: true }));
      const f = inp.form, sb = box.querySelector('.bkgo');
      if (f && !(o && o.keep)) { try { if (sb) f.requestSubmit(sb); else f.requestSubmit(); } catch (_) { f.dispatchEvent(new Event('submit', { cancelable: true, bubbles: true })); } return; }
      if (matchMedia('(pointer: fine)').matches) { try { inp.focus(); inp.setSelectionRange(t.length, t.length); } catch (_) { /* sin foco */ } }
    } });""")

# Memorizar → Agregar pasajes: el cuadro busca palabras también; su lupa se ve siempre
R("""  bkField(pdIn, { max: MZ_MAXV });""", """  bkField(pdIn, { max: MZ_MAXV, words: true });""")
R("""    const go = el('button', 'bkgo'); go.type = 'submit'; go.title = 'Buscar'; go.setAttribute('aria-label', 'Buscar o agregar');""",
"""    const go = el('button', 'bkgo bkmag'); go.type = 'submit'; go.title = 'Buscar'; go.setAttribute('aria-label', 'Buscar o agregar');""")
# Grupo de pasajes: la fila solo se llena (se guarda todo junto con ✓)
R("""    const box = bkField(ci, { max: MZ_MAXV }); ci.classList.add('has-go'); box.append(del);""",
"""    const box = bkField(ci, { max: MZ_MAXV, keep: true }); ci.classList.add('has-go'); box.append(del);""")

open(P, 'w', encoding='utf-8').write(s)
print('ok parte 1')
