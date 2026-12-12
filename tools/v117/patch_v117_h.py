import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    if s.count(a) != n: sys.exit('NO ENCONTRADO (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)

# 3. franja: no en Estudio; en Lectura, letra de 20 px
rep("  document.body.classList.toggle('rdc-on', on);",
    "  on = on && rd.on;                                    /* v117: la franja solo en Lectura (en Estudio se pasa por el ⋮) */\n  document.body.classList.toggle('rdc-on', on);")
rep("  const res = !$('resCard').hidden, on = res && pkHas()",
    "  const res = !$('resCard').hidden; let on = res && pkHas()")
rep(".rdc-p[hidden] { display: none; }",
    ".rdc-p[hidden] { display: none; }\nbody.rd-on .rdc-t { font: 600 20px/1 var(--font-body); }   /* v117: en Lectura, letra más chica */")

# 4. perfil
rep("<span><b>Volver a ver las pistas</b></span>", "<span><b>Volver a ver las pistas de ayuda</b></span>")

# 5. menú + de Memorizar: tocar fuera solo lo cierra
rep("  pm.addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.stopPropagation(); pmShut(); mzTrig().focus(); } });",
    "  pm.addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.stopPropagation(); pmShut(); mzTrig().focus(); } });\n  MENUS.push(['mzPM', pmShut]);                          /* tocar fuera lo cierra (y ese toque no hace nada más) */")

# 6. rótulo del ⋮ con la cita
rep("function syncMenuItems() {",
    "function mnCite() {                                    /* la cita a la que se refieren las acciones del ⋮ (en mayúsculas, por CSS) */\n"
    "  const b = pas.blocks[0], cur = rdRunCur();\n"
    "  if (rd.on || !cur || !cur.dataset || !cur.dataset.v) return b ? chapterName(verseChap[b.v0]) : 'Este pasaje';\n"
    "  return refText(+cur.dataset.v, 0);\n"
    "}\nfunction syncMenuItems() {")
rep("  $('mnPas').textContent = words ? 'Esta búsqueda' : 'Este pasaje';",
    "  $('mnPas').textContent = words ? 'Esta búsqueda' : mnCite();")

# 7. versión 117
a = s.index("  version: 116, fecha")
b = s.index("  ]\n};", a)
new = """  version: 117, fecha: '12 de diciembre de 2026',         /* sube de uno en uno con cada versión publicada */
  consejos: [   /* solo lo nuevo de esta versión; como máximo 5 puntos (quita los de la anterior) */
    ['Estudio de un capítulo:', ' cada versículo ya no tiene su renglón de botones. El número va al principio del texto, y los botones del que va arriba suben a la barra.'],
    ['Texto propio en Versión:', ' en Memorizar, «Texto propio» es una opción de la lista de Versión; elegir una versión lo quita.'],
    ['Franja de abajo:', ' en Lectura, con letra más chica. En Estudio ya no aparece; para leer de corrido, usa el ⋮.'],
    ['Menús:', ' tocar fuera solo los cierra, también el + de Memorizar. El ⋮ dice la cita a la que se refiere (MATEO 16:1).'],
    ['Perfil:', ' el botón dice «Volver a ver las pistas de ayuda».'],
"""
s = s[:a] + new + s[b:]
open(p, 'w', encoding='utf-8').write(s)

# README
r = open('README.md', encoding='utf-8').read()
def rr(a, b):
    global r
    if r.count(a) != 1: sys.exit('README NO ENCONTRADO: ' + a[:60])
    r = r.replace(a, b)
rr("- el ícono junto al capítulo, en la franja de abajo: en Lectura, **tres puntos unidos** (pasa a Estudio); en Estudio, un **libro abierto** (pasa a Lectura);",
   "- el ícono junto al capítulo, en la franja de abajo (solo en Lectura): **tres puntos unidos** (pasa a Estudio); en Estudio, el **⋮** tiene **Leer capítulo** (pasa a Lectura);")
rr("**La franja de abajo** (alta, con letra grande y el libro y el capítulo en el centro): toca",
   "**La franja de abajo** (solo en Lectura; alta, con letra y el libro y el capítulo en el centro): toca")
rr("  - **Memorizar también la cita** (ya elegida)",
   "  - **Versión:** la última opción es **Texto propio**: al elegirla se abre el editor del texto (lo que escribas se guarda con el versículo). Elegir una versión otra vez lo quita.\n  - **Memorizar también la cita** (ya elegida)")
rr("  - **Versión:** una lista con todas las versiones que haya (hoy, Reina-Valera 1909 y Español Sencillo; cuando se agreguen más, aparecen solas). Al cambiarla,",
   "  - **Versión:** una lista con todas las versiones que haya (hoy, Reina-Valera 1909 y Español Sencillo; cuando se agreguen más, aparecen solas), y al final **Texto propio**. Al cambiarla,")
open('README.md', 'w', encoding='utf-8').write(r)
print('ok')
