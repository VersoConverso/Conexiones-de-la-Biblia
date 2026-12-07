r"""v62: en la hoja del versículo que se estudia, no se ofrece lo que ya está a la vista en la página: «Ver sus conexiones»
no aparece si sus conexiones están desplegadas, y sus palabras originales no se repiten si ya están abiertas («Griego»)."""
import os
W = '..'
s = open(f'{W}/index.v61_build.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

rep('''  <section class="rds-sec" aria-labelledby="rdsWordsH">''', '''  <section class="rds-sec" id="rdsWordsSec" aria-labelledby="rdsWordsH">''')
rep('''  $('rdsStudy').hidden = ctx === 'head' && !rd.on && plain && bl[0].v0 === v && bl[0].v1 === e;   /* sus conexiones ya están abajo */''',
    '''  const hg = ctx === 'head' && !rd.on ? $('listBody').querySelector('.ls-grp[data-v="' + v + '"]') : null;   /* el versículo que se estudia, en la página */
  $('rdsStudy').hidden = ctx === 'head' && !rd.on && ((plain && bl[0].v0 === v && bl[0].v1 === e) || (!!hg && !hg.classList.contains('closed')));   /* sus conexiones ya están a la vista */
  $('rdsWordsSec').hidden = !!hg && !!hg.querySelector(':scope > .og');   /* sus palabras originales ya están abiertas en la página */''')

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
