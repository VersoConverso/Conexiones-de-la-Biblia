"""v104: la proyección ya no lleva la versión junto a la cita; «Ver los pasajes» pasa al menú ⋮ del estudio."""
import sys, re
p = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:80]))
    s = s.replace(a, b)

# 1. proyección sin la versión
rep("el('span', 'pj-cite', two ? ref : ref + ' · ' + verShort())", "el('span', 'pj-cite', ref)")

# 2. «Ver los pasajes» al menú ⋮
m = re.search(r'      <div class="std-acts">\n        <button class="btn pri" type="button" id="stRead">(<svg.*?</svg>)<span>Ver los pasajes</span></button>\n      </div>\n', s)
if not m: sys.exit('NO ENCONTRADO: botón Ver los pasajes')
svg = m.group(1)
s = s.replace(m.group(0), '')
rep('        <button type="button" role="menuitem" id="stShare">',
    '        <button type="button" role="menuitem" id="stRead">' + svg + '<span>Ver los pasajes</span></button>\n        <button type="button" role="menuitem" id="stShare">')

# 3. versión y novedades
rep("version: 103, fecha: '9 de diciembre de 2026',", "version: 104, fecha: '9 de diciembre de 2026',")
i = s.index("  consejos: [\n    ['Cambiar una cita:'"); j = s.index("  ]\n};", i)
s = s[:i] + """  consejos: [
    ['Proyectar:', ' la cita ya no lleva la versión («Juan 14:6»); queda más limpia en la pantalla.'],
    ['Ver los pasajes:', ' pasó al menú ⋮ del estudio, y el botón de arriba se quitó.'],
    ['Cambiar una cita:', ' en «Editar el estudio», toca su nombre y escribe o elige la nueva en su mismo lugar; la nota se queda.']
""" + s[j:]
open(p, 'w', encoding='utf-8').write(s)
print('OK')

# 4. «Agregar:» (título nuevo): la línea de división y el número del título siguiente
s = open(p, encoding='utf-8').read()
rep('      <form class="std-add" id="stAddF" autocomplete="off">\n        <input id="stAddIn"',
    '      <form class="std-add" id="stAddF" autocomplete="off">\n        <span class="std-n" id="stAddN" aria-hidden="true"></span>\n        <input id="stAddIn"')
rep(".std-add input { flex: 1 1 auto; min-width: 0; }",
    ".std-add input { flex: 1 1 auto; min-width: 0; }\n#stAddF { align-items: center; margin-top: 0; padding-top: 12px; border-top: 1px solid var(--grid); }   /* como la línea entre títulos; el número es el del título nuevo */\n#stAddF .bkf, #stAddF > :not(.std-n) { flex: 1 1 auto; min-width: 0; }")
rep("  const G = stGroups(x.it);\n  if (stMore && (stMore.g",
    "  const G = stGroups(x.it); $('stAddN').textContent = String(G.length + 1);\n  if (stMore && (stMore.g")
open(p, 'w', encoding='utf-8').write(s)
print('OK2')

# 5. la ✓ no se ve con el cuadro vacío (como la ×)
s = open(p, encoding='utf-8').read()
rep(".bkgo svg { width: 21px;", ".bkbox > input:placeholder-shown ~ .bkgo { display: none; }   /* sin texto no hay nada que agregar: sin ✓ */\n.bkgo svg { width: 21px;")
open(p, 'w', encoding='utf-8').write(s)
print('OK3')
