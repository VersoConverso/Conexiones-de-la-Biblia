import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)
# 1. el mensaje de cierre, solo en el último nivel
rep("mz.it = it; mz.queue = o.queue || []; mz.lv = 1; mz.ws = []; mz.last = null; mz.done = false;",
    "mz.it = it; mz.queue = o.queue || []; mz.lv = 1; mz.ws = []; mz.last = null; mz.done = false; mz.pend = null;")
rep("""  return 'Practícalo otra vez: sigue en tus repasos de hoy.';
}
""", """  return 'Practícalo otra vez: sigue en tus repasos de hoy.';
}
/* el repaso cuenta en cada nivel que se califica, pero el aviso de cierre (el repaso siguiente) solo sale en el último;
   antes, cómo seguir (mz.pend guarda el aviso para el último, que si no diría «Ya lo repasaste hoy») */
const mzFin = () => MZ_STEPS.indexOf(mz.p) === MZ_STEPS.length - 1;
function mzNextHint(ok) {
  const nx = '«' + MZ_NAME[MZ_STEPS[MZ_STEPS.indexOf(mz.p) + 1]][0] + '»';
  return ok ? 'Sigue con el siguiente nivel: ' + nx + '.' : 'Toca «Otra vez» o sigue con ' + nx + '.';
}
function mzRnText(it, ok) {
  const r = mzApply(it, ok), again = /^Ya lo repasaste hoy/.test(r);
  if (!mzFin()) { if (ok && !again) mz.pend = r; return mzNextHint(ok); }
  return again && mz.pend ? mz.pend : r;
}
""")
rep("""  else $('mzRt').textContent = !bad ? '¡Perfecto! Lo dijiste completo.' : ok ? '¡Muy bien! ' + mzBad() + of : 'Sigue practicando: ' + mzBad() + of;
  $('mzRn').textContent = mine ? mzApply(it, ok) : 'No está en tus versículos de memoria: agrégalo para repasarlo en los días que siguen.';""",
"""  else $('mzRt').textContent = !bad ? (mzFin() ? '¡Perfecto! Lo dijiste completo.' : '¡Perfecto! Sin errores.') : ok ? '¡Muy bien! ' + mzBad() + of : 'Sigue practicando: ' + mzBad() + of;
  $('mzRn').textContent = mine ? mzRnText(it, ok) : mzFin() ? 'No está en tus versículos de memoria: agrégalo para repasarlo en los días que siguen.' : mzNextHint(ok);""")
rep("if (mz.done && mzMemo() && mz.last != null) { $('mzRn').textContent = mzApply(got, mz.last); $('mzAddR').hidden = true; }",
    "if (mz.done && mzMemo() && mz.last != null) { $('mzRn').textContent = mzRnText(got, mz.last); $('mzAddR').hidden = true; }")
# 2. en la lista, los que ya tienen algún repaso, arriba (y su grupo, arriba de los demás)
rep("""function mzListRender() {""", """/* cuándo se repasó por última vez (0: nunca se calificó): el día del último intento (bien o mal) y, dentro del día, la hora */
function mzPr(it) {
  if (!(it.r >= 0 || it.f >= 0 || it.n > 0)) return 0;
  const d = Math.max(mzDayMs(it.r), mzDayMs(it.f));
  return Math.max(d, Math.min(it.u || 0, d + 864e5 - 1)) || 1;
}
function mzListRender() {""")
rep("""  const shut = mzShutGet(), rows = [];   /* los grupos y los que no tienen grupo, juntos: lo último que se repasó, agregó o cambió, arriba */
  for (const G of mzGroups(L)) rows.push({ a: G.a, G, n: G.g });
  for (const it of L) if (!it.g) rows.push({ a: mzAct(it), it, n: mzLabel(it) });
  rows.sort((p, q) => q.a - p.a ||""", """  const shut = mzShutGet(), rows = [];   /* los grupos y los que no tienen grupo, juntos: primero los que ya tienen algún repaso (el más
                                           reciente arriba; un grupo, por el suyo); después, lo último que se agregó o cambió */
  for (const G of mzGroups(L)) rows.push({ p: Math.max(0, ...G.items.map(mzPr)), a: G.a, G, n: G.g });
  for (const it of L) if (!it.g) rows.push({ p: mzPr(it), a: mzAct(it), it, n: mzLabel(it) });
  rows.sort((p, q) => q.p - p.p || q.a - p.a ||""")
rep("""    if (!sh) for (const it of G.items) { const li""", """    if (!sh) for (const it of G.items.slice().sort((a, b) => mzPr(b) - mzPr(a))) { const li""")  # dentro del grupo, igual; los demás, en su orden
# novedades
rep("version: 107, fecha: '10 de diciembre de 2026',", "version: 108, fecha: '10 de diciembre de 2026',")
rep("""  consejos: [
    ['Ver completo:',""", """  consejos: [
    ['Repasados, arriba:', ' en «Mis versículos de memoria», los que ya repasaste van arriba, el más reciente primero; en un grupo, arriba dentro del grupo, y ese grupo sube arriba de los demás.'],
    ['Al final, el repaso:', ' al practicar, el aviso de cuándo es el repaso siguiente sale al terminar el último nivel; en los anteriores, «Siguiente nivel» te lleva al que sigue.'],
    ['Ver completo:',""")
rep("""    ['Eliminar estudio:', ' el botón de confirmar («¿Eliminarlo? Toca otra vez») ahora es rojo con letra clara, como los demás botones de borrar, y no aparece en un estudio nuevo mientras no tenga título ni pasajes.'],
    ['Contexto de una cita:', ' en «Nuevo estudio» y «Editar el estudio», toca la ⌄ de la cita para ver su texto y, arriba a la derecha, «Contexto»: salen versículos de antes y de después, más claros, cada uno con su casilla. Marca los que quieras y toca «Listo»: la cita los incluye y vuelve a verse solo su texto.'],
""", "")
open(p, 'w', encoding='utf-8').write(s); print('OK')
