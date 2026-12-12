import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    if s.count(a) != n: sys.exit('NO ENCONTRADO (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)

# quitar los dos botones sueltos
a = s.index('      <div class="mz-row"><button class="btn" type="button" id="mzEdit">')
b = s.index('</div>', s.index('id="mzOrig"', a)) + len('</div>\n')
s = s[:a] + s[b:]
rep("  const o = $('mzOrig'); o.hidden = !it.c; o.textContent = 'Volver al texto de la ' + VERS[it.k].short;\n", "")
rep("  $('mzEdit').addEventListener('click', mzEdOpen);\n  $('mzOrig').addEventListener('click', mzOrigBack);\n", "")
rep("try { $('mzEdit').focus({ preventScroll: true }); }", "try { $('mzVerSel').focus({ preventScroll: true }); }")
rep("Puedes escribirlo con «Editar el texto del pasaje».", "Puedes escribirlo eligiendo «Texto propio» en Versión.")
rep("«Editar el texto del pasaje»: el suyo (por ejemplo, de otra versión), que se guarda con el versículo; «Volver al texto\n   de…» lo quita. */",
    "«Texto propio» (una opción de Versión): el suyo (por ejemplo, de otra versión), que se guarda con el versículo; elegir una\n   versión otra vez lo quita. */")
# el combo
rep("  sel.value = it.k;\n}",
    "  if (!sel.querySelector('option[value=\"' + MZ_OWN + '\"]')) { const o = el('option', '', 'Texto propio'); o.value = MZ_OWN; sel.append(o); }\n  sel.value = it.c ? MZ_OWN : it.k;\n}")
rep("function mzVerSync() {", "const MZ_OWN = '*propio';                               /* en el combo de Versión: el texto que escribió */\nfunction mzVerSync() {")
rep("function mzVerSet(k, from) {                            /* memorizarlo en otra versión (se queda con lo que lleva, su grupo y su nota) */\n  const it = mz.it; if (!it || it.k === k || !VERS[k]) return;",
    "function mzVerSet(k, from) {                            /* memorizarlo en otra versión (se queda con lo que lleva, su grupo y su nota); «Texto propio» abre el editor */\n"
    "  const it = mz.it; if (!it) return;\n"
    "  if (k === MZ_OWN) { if (!it.c) mzEdOpen(); return; }\n"
    "  if (!VERS[k]) return;\n"
    "  if (it.k === k) { if (it.c) mzOrigBack(); return; }")
rep("  it.k = k; if (mine) mzStore();\n  o.msg = 'Ahora se memoriza en la ' + VERS[k].name + '.' + (it.c ? ' Sigue con el texto que escribiste.' : '');",
    "  it.k = k; delete it.c; delete it.cv; if (mine) mzStore();\n  o.msg = 'Ahora se memoriza en la ' + VERS[k].name + '.';")
rep("function mzEdClose() { $('mzDlg').classList.remove('mz-editing'); $('mzEd').hidden = true; }",
    "function mzEdClose() { $('mzDlg').classList.remove('mz-editing'); $('mzEd').hidden = true; mzVerSync(); }   /* el combo vuelve a decir lo que de verdad se memoriza */")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
