"""v48:
- La primera vez que se abre la página (sin versión elegida), se ve en la Biblia en Español Sencillo. Quien ya eligió
  una versión la conserva.
- La barra de arriba aparece siempre pegada arriba. Antes, cuando al título de la página le quedaban menos de 50 px
  por salir, aparecía debajo de él (a media pantalla) y tapaba la cita del versículo que se estudia."""
W = '..'
s = open(f'{W}/index.v47_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

# 1) la BES, la primera vez
rep("""function savedVer() {
  try { const v = localStorage.getItem(VER_KEY); return v === 'bes' || v === 'ambas' ? v : 'rv'; } catch (_) { return 'rv'; }
}""", """function savedVer() {                                 /* si todavía no se ha elegido una versión, la BES */
  try { const v = localStorage.getItem(VER_KEY); return v === 'rv' || v === 'ambas' ? v : 'bes'; } catch (_) { return 'bes'; }
}""")
rep('''aria-label="Versión: Reina-Valera 1909" title="Versión de la Biblia: Reina-Valera 1909"><span class="vb-l">RV1909</span><span class="vb-s">RV</span>''',
    '''aria-label="Versión: Español Sencillo" title="Versión de la Biblia: Español Sencillo"><span class="vb-l">BES</span><span class="vb-s">BES</span>''')
rep("""   Las dos tienen una línea por versículo con la numeración de la King James. vtext es el texto que se ve: el de la versión
   elegida en el botón de la versión;""", """   Las dos tienen una línea por versículo con la numeración de la King James. vtext es el texto que se ve: el de la versión
   elegida en el botón de la versión (la BES, si no se ha elegido);""")

# 2) la barra va antes del título: cuando aparece, ya está arriba (antes salía debajo del título y tapaba la cita)
a = s.index('        <div class="rd-run" id="rdRun" hidden>')
z = s.index('        <div class="ls-body" id="listBody"></div>')
bar = s[a:z]
assert bar.count('<div') == bar.count('</div>') == 1 and bar.rstrip().endswith('</div>'), bar[-80:]
s = s[:a] + s[z:]
rep('      <div id="listArea">\n', '      <div id="listArea">\n' + bar.replace('        <div class="rd-run" id="rdRun" hidden>',
    '        <!-- la barra va antes del título: así, cuando aparece, ya está arriba -->\n        <div class="rd-run" id="rdRun" hidden>', 1))

open(f'{W}/build/index.html', 'w', encoding='utf-8').write(s)
print('ok')
