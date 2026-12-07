r"""v64: la hoja del versículo que se estudia no repite lo que ya se ve debajo de él: si se ve su nota, solo ofrece
«Editar la nota» (en vez de la nota completa), y si se ve «En tu estudio», no repite en qué estudios está."""
import os
W = '..'
s = open(f'{W}/index.v63_build.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

rep('''  ta.value = n; ta.hidden = !n.trim(); $('rdsNoteBtn').hidden = !!n.trim(); $('rdsNoteSt').textContent = '';''',
    '''  ta.value = n; ta.hidden = !n.trim(); $('rdsNoteBtn').hidden = !!n.trim(); $('rdsNoteSt').textContent = '';
  $('rdsNoteBtn').querySelector('span').textContent = 'Escribir una nota';''')
rep('''  $('rdsWordsSec').hidden = !!hg && !!hg.querySelector(':scope > .og');   /* sus palabras originales ya están abiertas en la página */''',
    '''  $('rdsWordsSec').hidden = !!hg && !!hg.querySelector(':scope > .og');   /* sus palabras originales ya están abiertas en la página */
  if (hg && !o.mk && !note) {                            /* lo que ya se ve debajo del versículo no se repite en la hoja: */
    if (hg.querySelector(':scope > .lv-ntp')) { $('rdsNote').hidden = true; const nb = $('rdsNoteBtn'); nb.hidden = false; nb.querySelector('span').textContent = 'Editar la nota'; }   /* su nota: solo «Editar la nota» */
    if (hg.querySelector(':scope > .lv-stp')) $('rdsIn').hidden = true;   /* ni en qué estudios está */
  }''')

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
