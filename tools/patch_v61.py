r"""v61 (sin publicar todavía): la hoja corta (el «+» y las notas) muestra el texto del versículo arriba de los colores, y el
texto de la hoja se tiñe del color elegido para ver cómo queda (también en la hoja completa)."""
import os
W = '..'
s = open(f'{W}/index.v60_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

rep('''.rds.mk-only :is(#rdsMeta, #rdsTxt, #rdsStudy, .rds-acts, .rds-sec) { display: none; }   /* el «+»: solo colores, nota y estudio */''',
    '''.rds.mk-only :is(#rdsMeta, #rdsStudy, .rds-acts, .rds-sec) { display: none; }   /* el «+»: el texto, los colores, la nota y el estudio */
.rds-txt .rds-tx { transition: background-color 0.15s, box-shadow 0.15s; }
.rds-txt[data-mk] .rds-tx { background: var(--mkt); box-shadow: 0 0 0 4px var(--mkt); border-radius: 6px; }   /* el color elegido, como se verá en la página */''')
rep('''  for (const b of $('rdsMk').querySelectorAll('[data-mk]:not([data-mk=""])')) b.setAttribute('aria-pressed', String(b.dataset.mk === c));
  $('rdsMkNone').disabled = !c;''',
    '''  for (const b of $('rdsMk').querySelectorAll('[data-mk]:not([data-mk=""])')) b.setAttribute('aria-pressed', String(b.dataset.mk === c));
  $('rdsMkNone').disabled = !c;
  const tx = $('rdsTxt'); if (c) tx.dataset.mk = c; else delete tx.dataset.mk;   /* el texto de la hoja, teñido de ese color */''')

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
