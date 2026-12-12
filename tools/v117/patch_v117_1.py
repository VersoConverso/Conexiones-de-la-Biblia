import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    if s.count(a) != n: sys.exit('NO ENCONTRADO (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)

# número del versículo pegado al texto (se ve solo en un capítulo completo de Estudio)
rep("  const vt = el('p', 'ls-vt lv-vt'); vt.dataset.v = String(v);\n  head.append(h1, vt);",
    "  const vt = el('p', 'ls-vt lv-vt'); vt.dataset.v = String(v); vt.dataset.n = String(verseNo(v));\n  head.append(h1, vt);")
# la copia recortada fija también lleva el número
rep("const copy = (src, cls) => { const q = el('p', cls); if (src)",
    "const copy = (src, cls) => { const q = el('p', cls); if (src && src.dataset.n) q.dataset.n = src.dataset.n; if (src)")
# CSS
rep("body.st-mir .lv-head { padding-top: 8px; }",
    "body.st-mir .lv-head, body.st-multi .lv-head { padding-top: 8px; }\n"
    "body.st-multi .lv-h1 { display: none; }               /* un capítulo completo: sin renglón por versículo; el número va pegado al texto y los botones suben a la barra */\n"
    "body.st-multi .lv-vt[data-n]::before, body.st-multi .lv-pt[data-n]::before { content: attr(data-n); margin-right: 6px; font: 700 0.72em/1 var(--font-body); color: var(--ink-2); font-variant-numeric: lining-nums; vertical-align: 0.2em; }")
# rdMirSync
old_start = s.index("function rdMirSync() {")
old_end = s.index("function wireMir()")
new = r"""function rdMirSync() {
  const box = $('rdMir'); if (!box) return;
  const hs = rd.on ? [] : [...$('listBody').querySelectorAll('.ls-grp[data-v] > .lv-head')];
  const one = hs.length === 1, multi = hs.length > 1 && hs.every((h) => verseChap[+h.parentElement.dataset.v] === verseChap[+hs[0].parentElement.dataset.v]);
  document.body.classList.toggle('st-one', one);                        /* un solo versículo en Estudio: su cita ya está arriba, no se repite */
  document.body.classList.toggle('st-multi', multi);                    /* un capítulo: sin renglón por versículo, los botones del que va arriba suben a la barra */
  const cur = one || multi ? rdRunCur() : null, g = cur && cur.matches && cur.matches('.ls-grp[data-v]') ? cur : (one ? hs[0].parentElement : null);
  const h1 = g ? g.querySelector(':scope > .lv-head .lv-h1') : null;
  const on = !!h1 && !$('rdRun').hidden;                                /* con el buscador fijo a la vista; si no, quedan sus botones en su renglón */
  document.body.classList.toggle('st-mir', on);
  if (!on) { box.textContent = ''; box.dataset.k = ''; return; }
  const parts = [['og', '.og-btn'], ['mk', '.lv-mk'], ['sb', '.lv-sb'], ['nb', '.lv-nb'], ['tog', '.ls-tog']].map(([c, q]) => [c, h1.querySelector(q)]).filter(([, r]) => r && !r.hidden);
  const k = g.dataset.v + '#' + parts.map(([c, r]) => [c, r.getAttribute('aria-expanded'), r.textContent, r.getAttribute('aria-label')].join('~')).join('|');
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
"""
s = s[:old_start] + new + s[old_end:]
open(p, 'w', encoding='utf-8').write(s)
print('ok')
