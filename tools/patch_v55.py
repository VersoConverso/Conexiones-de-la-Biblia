r"""v55: el listón solo con nota o estudio.
- En Estudio, el «+» siempre; el listón aparece solo si el versículo tiene una nota o está en un estudio (con solo un
  color no, porque el versículo ya se ve de ese color). El listón es gris: dice que hay nota o estudio, no el color.
- En la hoja del versículo, «Está en tu estudio «…»»: tocar el nombre abre el estudio."""
import os
W = '..'
s = open(f'{W}/index.v54_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

rep('''    const inSt = stCovers(v), has = !!tag || inSt;     /* el listón: con color, con nota o en un estudio */''',
    '''    const inSt = stCovers(v), has = !!n || inSt;       /* el listón: con nota o en un estudio (con solo color, no) */''')
rep('''.lv-head[data-mk] .lv-mk .mk-rb, .lv-pin[data-mk] .lv-mk .mk-rb { fill: var(--mkc); stroke: var(--mkc); }
''', '')
# en qué estudios está, en la hoja
rep('''<span>Agregar a un estudio</span></button></div>''', '''<span>Agregar a un estudio</span></button></div>
    <p class="mk-in" id="rdsIn" hidden></p>''')
rep('''.mk-acts .mk-nb { margin-top: 0; }''', '''.mk-acts .mk-nb { margin-top: 0; }
.mk-in { margin: 10px 2px 0; color: var(--ink-2); font-size: 14px; line-height: 1.45; }
.mk-in button { padding: 0; border: 0; background: none; color: var(--ink); font: 600 14px/1.45 var(--font-body); text-decoration: underline; text-underline-offset: 2px; cursor: pointer; }''')
rep('''  ta.value = n; ta.hidden = !n.trim(); $('rdsNoteBtn').hidden = !!n.trim(); $('rdsNoteSt').textContent = '';
}''', '''  ta.value = n; ta.hidden = !n.trim(); $('rdsNoteBtn').hidden = !!n.trim(); $('rdsNoteSt').textContent = '';
  mkInSync(v);
}
function mkInSync(v) {                                  /* en qué estudios está el versículo: tocar uno lo abre */
  const p = $('rdsIn'), sts = v >= 0 ? stLoad().filter((x) => x.it.some((q) => v >= q.v && v <= q.v + q.x)) : [];
  p.textContent = '';
  if (!sts.length) { p.hidden = true; return; }
  p.append(sts.length === 1 ? 'Está en tu estudio ' : 'Está en tus estudios ');
  sts.forEach((x, i) => {
    if (i) p.append(i === sts.length - 1 ? ' y ' : ', ');
    const b = el('button', null, '«' + stTitle(x) + '»'); b.type = 'button'; b.dataset.id = x.id; p.append(b);
  });
  p.append('.');
  p.hidden = false;
}''')
rep('''  if ($('rdSheet').open) $('rdsNoteSt').textContent = msg; else toast(msg);   /* en la hoja, el aviso va en ella */''',
    '''  if ($('rdSheet').open) { $('rdsNoteSt').textContent = msg; mkInSync(mkCur); } else toast(msg);   /* en la hoja, el aviso va en ella */''')
rep('''  $('rdsNoteBtn').addEventListener('click', mkNoteEdit);''', '''  $('rdsNoteBtn').addEventListener('click', mkNoteEdit);
  $('rdsIn').addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('button[data-id]'); if (!b) return;
    const x = stGet(b.dataset.id); if (!x) return;
    rdSheetClose(); stOpen(x, false);
  });''')

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
