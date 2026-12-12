"""v116: Estudio en una fila, símbolo de idioma, franja del capítulo, sin gris al presionar, reloj a la izquierda del ⋮.
Uso: python3 patch_v116.py index.html  (reemplaza texto exacto y falla si no lo encuentra)."""
import re, sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()

def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        sys.exit(f'FALLA ({c} coincidencias, se esperaban {n}): {old[:90]!r}')
    s = s.replace(old, new)

# ---------- 1) sin gris al presionar: los :hover con fondo solo donde hay puntero que se posa ----------
a = s.index('<style'); b = s.index('</style>')
css = s[a:b]
out = []; moved = 0
RX = re.compile(r'^(?P<sel>[^@\s{}][^{}\n]*):?\s*\{(?P<body>[^{}\n]*)\}(?P<tail>[^\n]*)$')
for ln in css.split('\n'):
    m = RX.match(ln)
    if m and ':hover' in m.group('sel') and 'background' in m.group('body'):
        sels = [x.strip() for x in m.group('sel').split(',')]
        hov = [x for x in sels if ':hover' in x]; rest = [x for x in sels if ':hover' not in x]
        body = m.group('body').strip()
        piece = '@media (hover: hover) { ' + ', '.join(hov) + ' { ' + body + ' } }'
        if rest: piece = ', '.join(rest) + ' { ' + body + ' }  ' + piece
        out.append(piece + m.group('tail')); moved += 1
    else:
        out.append(ln)
css = '\n'.join(out)
s = s[:a] + css + s[b:]
print('reglas :hover movidas a (hover: hover):', moved)
rep('.lv-go.pressed, .ls-go.pressed, .lv-vt.pressed, a.cite.pressed { background: var(--grid); }',
    '.lv-go.pressed, .ls-go.pressed, .lv-vt.pressed, a.cite.pressed { background: none; }')

# ---------- 2) botón de idioma: símbolo, sin contorno ----------
rep('.og-btn { flex: none; height: 26px; padding: 0 10px; border: 1px solid var(--axis); border-radius: 13px; background: var(--surface); color: var(--ink-2); font: 600 calc(12px * var(--fsr))/1 var(--font-body); cursor: pointer; }',
    '.og-btn { flex: none; display: inline-flex; align-items: center; justify-content: center; min-width: 32px; height: 32px; padding: 0 6px; border: 0; border-radius: 16px; background: none; color: var(--ink-2); font: 600 21px/1 var(--font-body); cursor: pointer; -webkit-tap-highlight-color: transparent; }')
rep('.og-btn:hover { color: var(--ink); background: var(--grid); }', '.og-btn:hover { color: var(--ink); }')
rep('.og-btn[aria-expanded="true"] { border-color: var(--ink); background: var(--ink); color: var(--surface); }',
    '.og-btn[aria-expanded="true"] { background: var(--ink); color: var(--surface); }\n.og-ar { margin-left: 1px; font: 700 8.5px/1 var(--font-body); letter-spacing: 0.03em; align-self: flex-end; padding-bottom: 7px; }   /* «AR» pequeño, como las iniciales de un país */')
rep("const ob = el('button', 'og-btn', ogLang(v)); ob.type = 'button'; ob.dataset.v = String(v);",
    "const ob = el('button', 'og-btn'); ogSym(ob, v); ob.type = 'button'; ob.dataset.v = String(v);")
rep("const ogLangAttr = (v) =>",
    "function ogSym(b, v) {                                 /* el idioma como símbolo: Ω griego, א hebreo, א con «AR» arameo */\n  const l = ogLang(v); b.textContent = '';\n  b.append(l === 'Griego' ? 'Ω' : 'א'); if (l === 'Arameo') b.append(el('small', 'og-ar', 'AR'));\n  b.setAttribute('aria-label', l);\n}\nconst ogLangAttr = (v) =>")

# ---------- 3) Estudio en una fila: buscador + idioma + «+» + contador + ⋮ ----------
rep('            <span class="menu" id="rdMenuBox">', '            <span class="rd-mir" id="rdMir"></span>\n            <span class="menu" id="rdMenuBox">')
rep("  $('rdPrev').addEventListener('click', () => { $('prev').click(); scrollToResults(); });   /* el capítulo nuevo, desde su principio */\n  $('rdNext').addEventListener('click', () => { $('next').click(); scrollToResults(); });",
    """  wireMir();
  $('rdPrev').addEventListener('click', () => { $('prev').click(); rdNavScroll(); });   /* el capítulo nuevo, desde su principio */
  $('rdNext').addEventListener('click', () => { $('next').click(); rdNavScroll(); });""")
rep("function rdSwipeGo(d) {", """function rdNavScroll() {                               /* Estudio de un versículo: al versículo, con la fila del buscador a la vista; si no, al principio */
  const hs = rd.on ? [] : $('listBody').querySelectorAll('.ls-grp[data-v] > .lv-head');
  if (hs.length === 1) modeSeek(+hs[0].parentElement.dataset.v, false); else scrollToResults();
}
function rdSwipeGo(d) {""")
rep("function rdSwipeGo(d) {",
"""/* Estudio de un solo versículo: sus botones (idioma, «+», estudios, nota, contador) suben a la fila del buscador; los de abajo quedan ocultos y se pulsan desde aquí */
function rdMirSync() {
  const box = $('rdMir'); if (!box) return;
  const hs = rd.on ? [] : $('listBody').querySelectorAll('.lv-head'), h1 = hs.length === 1 ? hs[0].querySelector('.lv-h1') : null;
  document.body.classList.toggle('st-one', !!h1);                       /* un solo versículo en Estudio: su cita ya está arriba, no se repite */
  const on = !!h1 && !$('rdRun').hidden;                                /* con el buscador fijo a la vista; si no, quedan sus botones en su renglón */
  document.body.classList.toggle('st-mir', on);
  if (!on) { box.textContent = ''; box.dataset.k = ''; return; }
  const parts = [['og', '.og-btn'], ['mk', '.lv-mk'], ['sb', '.lv-sb'], ['nb', '.lv-nb'], ['tog', '.ls-tog']].map(([c, q]) => [c, h1.querySelector(q)]).filter(([, r]) => r && !r.hidden);
  const k = parts.map(([c, r]) => [c, r.getAttribute('aria-expanded'), r.textContent, r.getAttribute('aria-label')].join('~')).join('|');
  if (box.dataset.k === k) return;
  const fc = box.contains(document.activeElement) ? document.activeElement.dataset.c : '';
  box.dataset.k = k; box.textContent = '';
  for (const [c, r] of parts) {
    const b = el('button', 'rdm rdm-' + c + (c === 'tog' ? ' ls-vc' : '')); b.type = 'button'; b.dataset.c = c; b.innerHTML = r.innerHTML; b._real = r;
    for (const a of ['aria-label', 'title', 'aria-expanded', 'aria-controls']) if (r.hasAttribute(a)) b.setAttribute(a, r.getAttribute(a));
    box.append(b);
    if (fc === c) b.focus({ preventScroll: true });
  }
  rd.runKey = null; rdRunLabel();                      /* el cuadro quedó más angosto: «Mateo 16:1» o, si no cabe, «Mt 16:1» */
}
function wireMir() {
  const box = $('rdMir'); let t = 0;
  box.addEventListener('click', (e) => { const b = e.target.closest('.rdm'); if (b && b._real && b._real.isConnected) b._real.click(); });
  new MutationObserver(() => { cancelAnimationFrame(t); t = requestAnimationFrame(rdMirSync); })
    .observe($('listBody'), { childList: true, subtree: true, attributes: true, attributeFilter: ['aria-expanded', 'hidden'] });
  new MutationObserver(() => rdMirSync()).observe($('rdRun'), { attributes: true, attributeFilter: ['hidden'] });
}
function rdSwipeGo(d) {""")
rep("function rdChapSync() {\n  const s = $('rdChap'); if (!s) return;",
    "function rdChapSync() {\n  const s = $('rdChap'); if (!s) return;\n  rdMirSync();")
# deslizar también en Estudio (ya no hay ← → arriba)
rep("    if (!rd.on || e.touches.length !== 1 || $('chNav').hidden) return;", "    if (e.touches.length !== 1 || $('chNav').hidden) return;")
rep("body:not(.rd-on) .rdc-nav { visibility: hidden; }     /* en Estudio, las flechas están arriba */\n", "")
rep("{ const mi = $('lsListenMi'); mi.hidden = !rd.on || $('lsListen').hidden;", "{ const mi = $('lsListenMi'); mi.hidden = $('lsListen').hidden;")
rep("body.rd-on .rd-run-b > .btn { display: none; }", "body.rd-on .rd-run-b > .btn, .rd-run-b > #rdPrev, .rd-run-b > #rdNext, .rd-run-b > #rdListen { display: none; }")

# ---------- 4) franja del capítulo: más alta, letra grande, centrada; libro y capítulo por separado ----------
rep('<button class="rdc-t" type="button" id="rdcT" aria-haspopup="dialog" title="Elegir otro libro, capítulo o versículo"><span id="rdcL"></span><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M7 10l5 5 5-5"/></svg></button>',
    '<span class="rdc-t" id="rdcT"><button class="rdc-p" type="button" id="rdcB" aria-haspopup="dialog" title="Elegir otro libro"><span id="rdcL"></span></button><button class="rdc-p" type="button" id="rdcN" aria-haspopup="dialog" title="Elegir otro capítulo o versículo"><span id="rdcC"></span><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M7 10l5 5 5-5"/></svg></button></span>')
rep("  if ($('rdcL').textContent !== t) { $('rdcL').textContent = t; $('rdcT').setAttribute('aria-label', t + ': elegir otro libro, capítulo o versículo'); }",
    """  const mm = /^(.*\\S)\\s+(\\d+)$/.exec(t), bk = mm ? mm[1] : t, nn = mm ? mm[2] : '';
  if ($('rdcL').textContent !== bk || $('rdcC').textContent !== nn) {
    $('rdcL').textContent = bk; $('rdcC').textContent = nn; $('rdcN').hidden = !nn;
    $('rdcB').setAttribute('aria-label', bk + ': elegir otro libro'); $('rdcN').setAttribute('aria-label', t + ': elegir otro capítulo o versículo');
  }""")
rep("  $('rdcT').addEventListener('click', () => { if (pkHas()) pkOpen('cap'); });",
    "  $('rdcB').addEventListener('click', () => { if (pkHas()) pkOpen('libros'); });\n  $('rdcN').addEventListener('click', () => { if (pkHas()) pkOpen('cap'); });")
rep("height: calc(52px + env(safe-area-inset-bottom, 0px)); padding: 0 8px env(safe-area-inset-bottom, 0px); background: var(--surface); border-top: 1px solid var(--grid);",
    "height: calc(64px + env(safe-area-inset-bottom, 0px)); padding: 0 8px env(safe-area-inset-bottom, 0px); background: var(--surface); border-top: 1px solid var(--grid);")

# ---------- 5) reloj de recientes a la izquierda del ⋮ ----------
m = re.search(r'    <button class="pk-ic" type="button" id="pkRc".*?</button>\n', s, re.S)
if not m: sys.exit('FALLA: pkRc')
rc = m.group(0); s = s.replace(rc, '')
rep('    <div class="menu pk-mbox">', rc + '    <div class="menu pk-mbox">')


# ---------- 6) columna de referencias angosta: cita en un renglón, votos en barra, clase en punto ----------
rep("  meta.append(el('small', null, it.votes === 1 ? '1 voto' : fmt(it.votes) + ' votos'));",
    "  { const vt = it.votes === 1 ? '1 voto' : fmt(it.votes) + ' votos', vb = el('span', 'lv-vb'); vb.style.width = (4 + Math.min(it.votes, 12) * 3.5) + 'px'; vb.title = vt; vb.setAttribute('aria-hidden', 'true'); meta.append(vb, el('small', null, vt)); }")
rep("  const ex = t.closest('.lv-exp'); if (ex) { toggleRow(ex.closest('.lv-row')); return; }",
    "  const ex = t.closest('.lv-exp'); if (ex) { toggleRow(ex.closest('.lv-row')); return; }")
rep("  const go = t.closest('a.lv-go, a.ls-go');\n  if (go) {",
    "  const kk = t.closest('.lv-meta .ls-k'); if (kk) { e.preventDefault(); toast(kk.title); return; }   /* el punto de «paralelo» o «eco»: dice qué es */\n  const go = t.closest('a.lv-go, a.ls-go');\n  if (go) {")

# ---------- CSS nuevo ----------
NEW = """
/* v116: Estudio en una fila, símbolo de idioma, franja del capítulo */
html { -webkit-tap-highlight-color: transparent; }
.rd-run-t { font-family: var(--font-body); font-weight: 600; }   /* la cita del buscador, en sans serif */
.rd-mir { display: none; }
body.st-mir .rd-mir { display: flex; align-items: center; gap: 2px; }
body:not(.rd-on) .rd-run-q { flex: 1 1 auto; min-width: 0; }
body.st-one .lv-hr { display: none; }
body.st-mir .lv-h1 { display: none; }
body.st-one #chNav, body.st-one #lsListen { display: none; }   /* tampoco en el título: se desliza, y la bocina está en el ⋮ */
body.st-mir .lv-head { padding-top: 8px; }
.rdm { flex: none; display: inline-grid; place-items: center; min-width: 36px; height: 36px; padding: 0 4px; border: 0; border-radius: 18px; background: none; color: var(--ink-2); font: 600 21px/1 var(--font-body); cursor: pointer; -webkit-tap-highlight-color: transparent; }
.rdm svg { width: 20px; height: 20px; fill: none; stroke: currentColor; stroke-width: 1.9; stroke-linejoin: round; stroke-linecap: round; }
.rdm-og { display: inline-flex; align-items: center; justify-content: center; }
.rdm-og[aria-expanded="true"] { background: var(--ink); color: var(--surface); }
.rdm.ls-vc { display: inline-flex; align-items: center; gap: 4px; padding: 0 6px; font-size: 15px; }
.rdm-tog[aria-expanded="true"] .ls-chev { transform: rotate(45deg); }
.rdm:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }
.rd-chap .rdc-nav, .rd-chap .rdc-mode { position: absolute; top: calc((64px - 40px) / 2); width: 40px; height: 40px; margin: 0; }
.rd-chap #rdcPrev { left: 8px; }
.rd-chap #rdcNext { right: 8px; }
.rd-chap .rdc-mode { right: 52px; }
@media (pointer: coarse) { .rd-chap .rdc-mode { right: 12px; } }
.rdc-t { display: inline-flex; align-items: center; height: 48px; padding: 0; border: 0; background: none; color: var(--ink); font: 600 24px/1 var(--font-body); }
.rdc-p { display: inline-flex; align-items: center; gap: 4px; min-width: 0; height: 48px; padding: 0 7px; border: 0; border-radius: 999px; background: none; color: inherit; font: inherit; cursor: pointer; -webkit-tap-highlight-color: transparent; }
.rdc-p[hidden] { display: none; }
.rdc-p:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }
.lv-go { grid-template-columns: calc(62px * var(--fsr)) minmax(0, 1fr); column-gap: 10px; }
.lv-rv { flex-direction: row; flex-wrap: wrap; align-items: baseline; gap: 0 4px; }
.lv-meta { margin-top: 5px; gap: 6px; }
.lv-meta small { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }   /* los votos: la barrita los muestra; el número queda para los lectores de pantalla */
.lv-vb { flex: none; display: inline-block; height: 4px; border-radius: 2px; background: var(--ink-2); opacity: 0.55; }
.lv-meta .ls-k { flex: none; width: 10px; height: 10px; min-width: 0; padding: 0; border-width: 1.5px; font-size: 0; line-height: 0; overflow: hidden; }
.rdc-t svg { width: 20px; height: 20px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; opacity: 0.55; }
"""
rep('</style>', NEW + '</style>')
open(p, 'w', encoding='utf-8').write(s)
print('ok')
