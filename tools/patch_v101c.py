"""v101 (sin subir número): en un estudio, el número va en cada título (con sus citas), no en cada pasaje."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)

# ---------- ver ----------
rep("""  for (const [k0, k1] of stGroups(x.it)) {               /* cada título, arriba de sus citas (cada una con su texto y su nota) */
    const li = el('li', 'std-it' + (k1 - k0 > 1 ? ' std-grp' : '')), q = (x.it[k0].q || '').trim();
    if (q) li.append(el('p', 'std-q', q));
    for (let k = k0; k < k1; k++) {
      const p = x.it[k], c = el('div', 'std-c'), a = el('a', 'std-ref'), lab = stLabel(p.v, p.x);
      a.href = hashFor(p.v, p.x); a.dataset.k = String(k);
      a.setAttribute('aria-label', 'Pasaje ' + (k + 1) + ': ' + lab);
      a.append(el('span', 'std-n', String(k + 1)), stLabEl(lab));""",
"""  stGroups(x.it).forEach(([k0, k1], gi) => {            /* cada título con su número, arriba de sus citas (cada una con su texto y su nota) */
    const li = el('li', 'std-it' + (k1 - k0 > 1 ? ' std-grp' : '')), q = (x.it[k0].q || '').trim();
    if (q) { const th = el('div', 'std-th'); th.append(el('span', 'std-n', String(gi + 1)), el('p', 'std-q', q)); li.append(th); }
    for (let k = k0; k < k1; k++) {
      const p = x.it[k], c = el('div', 'std-c'), a = el('a', 'std-ref'), lab = stLabel(p.v, p.x), num = !q && k === k0;   /* sin título: el número, en su primera cita */
      a.href = hashFor(p.v, p.x); a.dataset.k = String(k);
      a.setAttribute('aria-label', (num || (q && k === k0) ? (gi + 1) + ': ' : '') + lab);
      a.append(el('span', 'std-n' + (num ? '' : ' std-n0'), num ? String(gi + 1) : ''), stLabEl(lab));""")
rep("""      if (p.n.trim()) { const nt = el('p', 'std-nt', p.n.trim()); nt.dataset.k = String(k); nt.title = 'Toca para editarla'; c.append(nt); }
      li.append(c);
    }
    ol.append(li);
  }
}""",
"""      if (p.n.trim()) { const nt = el('p', 'std-nt', p.n.trim()); nt.dataset.k = String(k); nt.title = 'Toca para editarla'; c.append(nt); }
      li.append(c);
    }
    ol.append(li);
  });
}""")
# ---------- editar: el número junto al título; las citas sin número ----------
rep("""    qh.append(qi);
    if (many) for (const [a, sym, name, off] of [['gup',""",
"""    qh.append(el('span', 'std-n', String(gi + 1)), qi);
    if (many) for (const [a, sym, name, off] of [['gup',""")
rep("""      h.append(el('span', 'std-n', String(k + 1)), cit);
      /* sola, la cita""", """      h.append(cit);
      /* sola, la cita""")
# ---------- compartir y copiar: el número en el título ----------
rep("""  for (const [k0, k1] of stGroups(x.it)) {
    const q = (x.it[k0].q || '').trim(), many = k1 - k0 > 1;
    if (many && q) out.push(q + ':');
    for (let k = k0; k < k1; k++) { const p = x.it[k]; out.push((many ? '   ' : '') + (k + 1) + '. ' + stLabel(p.v, p.x) + (!many && q ? ' · ' + q : '') + (p.n.trim() ? ' — ' + p.n.trim() : '')); }
  }""",
"""  stGroups(x.it).forEach(([k0, k1], gi) => {
    const q = (x.it[k0].q || '').trim(), many = k1 - k0 > 1;
    if (many && q) out.push((gi + 1) + '. ' + q + ':');
    for (let k = k0; k < k1; k++) {
      const p = x.it[k], pre = k === k0 && !(many && q) ? (gi + 1) + '. ' : '   ';
      out.push(pre + stLabel(p.v, p.x) + (!many && q ? ' · ' + q : '') + (p.n.trim() ? ' — ' + p.n.trim() : ''));
    }
  });""")
rep("""  for (const [k0, k1] of stGroups(x.it)) {
    const q = (x.it[k0].q || '').trim(), many = k1 - k0 > 1;
    if (many && q) out.push('', q.toUpperCase());
    for (let k = k0; k < k1; k++) {
      const p = x.it[k];
      out.push('', (k + 1) + '. ' + stLabel(p.v, p.x) + ' (' + verShort() + ')' + (!many && q ? ' · ' + q : ''));""",
"""  stGroups(x.it).forEach(([k0, k1], gi) => {
    const q = (x.it[k0].q || '').trim(), many = k1 - k0 > 1;
    if (many && q) out.push('', (gi + 1) + '. ' + q.toUpperCase());
    for (let k = k0; k < k1; k++) {
      const p = x.it[k];
      out.push('', (k === k0 && !(many && q) ? (gi + 1) + '. ' : '') + stLabel(p.v, p.x) + ' (' + verShort() + ')' + (!many && q ? ' · ' + q : ''));""")
rep("""      if (p.n.trim()) out.push('Nota: ' + p.n.trim());
    }
  }""", """      if (p.n.trim()) out.push('Nota: ' + p.n.trim());
    }
  });""")
# ---------- la barra: con títulos de varias citas, cuenta por títulos ----------
rep("""  $('stBarPos').textContent = k >= 0 ? 'Pasaje ' + (k + 1) + ' de ' + n : 'Todos: ' + plural(n, 'pasaje', 'pasajes');""",
"""  const G = stGroups(x.it), gi = k >= 0 ? G.findIndex(([a, z]) => k >= a && k < z) : -1;
  $('stBarPos').textContent = k < 0 ? 'Todos: ' + plural(n, 'pasaje', 'pasajes')
    : G.length === n ? 'Pasaje ' + (k + 1) + ' de ' + n                       /* cada pasaje con su título: como antes */
    : 'Título ' + (gi + 1) + ' de ' + G.length + (G[gi][1] - G[gi][0] > 1 ? ', cita ' + (k - G[gi][0] + 1) + ' de ' + (G[gi][1] - G[gi][0]) : '');""")
# ---------- estilos ----------
rep(""".std-c + .std-c { margin-top: 14px; }""",
""".std-c + .std-c { margin-top: 14px; }
.std-th { display: flex; align-items: center; gap: 10px; margin: 0 0 8px; }   /* el número y el título */
.src-body .std-th .std-q { flex: 1 1 auto; min-width: 0; margin: 0; }
.std-n.std-n0 { visibility: hidden; }                    /* sin número: la cita queda alineada con las demás */
.std-qh .std-n { margin-right: 2px; }""")
open(out, 'w', encoding='utf-8').write(s); print('ok')
