"""v43: los botones del final de la lectura (capítulo anterior y siguiente, «Leer todo el capítulo») se ven completos con
cualquier tamaño de letra. Antes tomaban el tamaño del texto de lectura (hasta 24 px con «Muy grande») y se recortaban con «…».
Ahora: letra de botón (15 px, que crece poco con «Aa»), nombres cortos dentro del mismo libro («← Capítulo 11», «Salmo 24 →»),
el nombre del libro solo al cambiar de libro, y si aun así no caben lado a lado, uno debajo del otro."""
W = '..'
s = open(f'{W}/index.v42_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:140])
    s = s.replace(old, new)

rep('''.rd-nav { margin: 1.6em 0 0.4em; padding-top: 1em; border-top: 1px solid var(--grid); font-family: var(--font-body); }
.rd-end { margin: 0 0 10px; font-size: 13px; color: var(--ink-2); text-align: center; }
.rd-nav-b { display: grid; grid-template-columns: repeat(auto-fit, minmax(0, 1fr)); gap: 8px; max-width: 520px; margin: 0 auto; }
.rd-nav-b .btn { height: 44px; padding: 0 10px; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }''',
'''/* letra de botón, no la del texto (con «Muy grande» llegaba a 24 px y se recortaba): crece poco con «Aa» (--fsr).
   Lado a lado si caben; si no, uno debajo del otro. Nunca «…»: un nombre largo pasa a otro renglón dentro del botón */
.rd-nav { margin: 24px 0 6px; padding-top: 16px; border-top: 1px solid var(--grid); font: 600 calc(15px * var(--fsr)) / 1.25 var(--font-body); }
.rd-end { margin: 0 0 10px; font-size: 13px; font-weight: 400; color: var(--ink-2); text-align: center; }
.rd-nav-b { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 9.5em), 1fr)); gap: 8px; max-width: 520px; margin: 0 auto; }
.rd-nav-b.long { grid-template-columns: repeat(auto-fit, minmax(min(100%, 12.5em), 1fr)); }   /* «1 Tesalonicenses 1 →»: en el teléfono, uno debajo del otro */
.rd-nav-b .btn { height: auto; min-height: 46px; padding: 8px 12px; font: inherit; white-space: normal; text-wrap: balance; overflow-wrap: break-word; }''')

rep('''function rdChapNav(c) {
  const nav = el('nav', 'rd-nav'), row = el('div', 'rd-nav-b');
  nav.setAttribute('aria-label', 'Capítulos');
  nav.append(el('p', 'rd-end', 'Fin de ' + chapterName(c)));
  if (c > 0) { const b = el('button', 'btn', '← ' + chapterName(c - 1)); b.type = 'button'; b.addEventListener('click', () => { goChapter(c - 1); scrollToResults(); }); row.append(b); }
  if (c < NCH - 1) { const b = el('button', 'btn rd-next', chapterName(c + 1) + ' →'); b.type = 'button'; b.addEventListener('click', () => { goChapter(c + 1); scrollToResults(); }); row.append(b); }
  nav.append(row);
  return nav;
}''', '''/* «Fin de Eclesiastés 12» y abajo «← Capítulo 11» y «Cantares 1 →»: en el mismo libro basta el número;
   al cambiar de libro va su nombre */
function rdChapNav(c) {
  const nav = el('nav', 'rd-nav'), row = el('div', 'rd-nav-b');
  nav.setAttribute('aria-label', 'Capítulos');
  nav.append(el('p', 'rd-end', 'Fin de ' + chapterName(c)));
  const go = (n, prev) => {
    const bk = BOOKS[chapBook[n]][0], same = chapBook[n] === chapBook[c];
    const name = !same ? chapterName(n) : (bk === 'Salmos' ? 'Salmo ' : 'Capítulo ') + chapNum[n];
    const b = el('button', prev ? 'btn' : 'btn rd-next'), ar = el('span', null, prev ? '←' : '→');
    b.type = 'button'; ar.setAttribute('aria-hidden', 'true');
    if (prev) b.append(ar, '\\u00a0' + name); else b.append(name + '\\u00a0', ar);
    if (same && bk !== 'Salmos') b.setAttribute('aria-label', name + ' de ' + bk);
    b.title = chapterName(n);
    b.addEventListener('click', () => { goChapter(n); scrollToResults(); });
    if (name.length > 12) row.classList.add('long');
    row.append(b);
  };
  if (c > 0) go(c - 1, true);
  if (c < NCH - 1) go(c + 1, false);
  nav.append(row);
  return nav;
}
const rdWholeWord = (c) => (BOOKS[chapBook[c]][0] === 'Salmos' ? 'el salmo' : BOOKS[chapBook[c]][4] === 1 ? 'el libro' : 'el capítulo');''')

rep('''      const nav = el('div', 'rd-nav'), row = el('div', 'rd-nav-b'), b = el('button', 'btn', 'Leer ' + chapterName(wc) + ' completo');''',
    '''      const nav = el('div', 'rd-nav'), row = el('div', 'rd-nav-b'), b = el('button', 'btn', 'Leer todo ' + rdWholeWord(wc));
      b.setAttribute('aria-label', 'Leer todo ' + rdWholeWord(wc) + ': ' + chapterName(wc)); b.title = chapterName(wc) + ' completo';''')

open(f'{W}/build/index.html', 'w', encoding='utf-8').write(s)
print('ok')
