import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    if s.count(a) != n: sys.exit('NO ENCONTRADO (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)
# el ⋮ actúa sobre todo el pasaje (compartir, copiar, proyectar): su rótulo es el título del pasaje, no el versículo de arriba
rep("""function mnCite() {                                    /* la cita a la que se refieren las acciones del ⋮ (en mayúsculas, por CSS) */
  const b = pas.blocks[0], cur = rdRunCur();
  if (rd.on || !cur || !cur.dataset || !cur.dataset.v) return b ? chapterName(verseChap[b.v0]) : 'Este pasaje';
  return refText(+cur.dataset.v, 0);
}""", """function mnCite() {                                    /* la cita a la que se refieren las acciones del ⋮ (todo el pasaje; en mayúsculas, por CSS) */
  const t = $('lsTitle').textContent.trim();
  return pas.blocks.length && t ? t : 'Este pasaje';
}""")
rep("/* v117: la franja solo en Lectura (en Estudio se pasa por el ⋮) */", "/* v117: la franja solo en Lectura (a Lectura: Biblia abajo o «Ver en el capítulo») */")
rep("En Estudio ya no aparece; para leer de corrido, usa el ⋮.'", "En Estudio ya no aparece: para leer de corrido, toca Biblia abajo.'")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
