import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)

# 1. la semana: lo agregado se repasa cada día hasta el sábado; desde el domingo siguiente, la secuencia de siempre
rep("""const mzDue = (it, t = mzToday()) => !it.pa && it.d <= t;   /* en pausa: no se repasa */""",
"""/* la semana (de domingo a sábado): lo que se agrega se repasa cada día hasta el sábado de esa semana (en ella la caja sube
   hasta MZ_REP como mucho, «En repaso»); desde el domingo que sigue, con la secuencia de siempre. Lo que ya está
   «Memorizado» (elegido a mano) no entra. */
const mzWkEnd = (d) => d + 6 - (((d + 4) % 7) + 7) % 7;   /* el sábado de la semana del día d (el 1 de enero de 1970 fue jueves) */
const mzAddDay = (it) => Math.floor((it.t - new Date().getTimezoneOffset() * 60000) / 864e5);   /* el día en que se agregó */
const mzWeek = (it, t = mzToday()) => it.t > 0 && it.b < MZ_SABE && t <= mzWkEnd(mzAddDay(it));   /* en su semana */
function mzDay(it, t = mzToday()) {                    /* el día del repaso siguiente (en su semana, hoy si no lo ha repasado hoy) */
  if (it.d <= t || !mzWeek(it, t)) return it.d;
  if (it.r !== t) return t;
  return t < mzWkEnd(mzAddDay(it)) ? Math.min(it.d, t + 1) : it.d;
}
const mzDue = (it, t = mzToday()) => !it.pa && mzDay(it, t) <= t;   /* en pausa: no se repasa */""")
rep("""  if (!mzDue(it, t)) return 'Próximo repaso: ' + mzWhen(it.d);""", """  if (!mzDue(it, t)) return 'Próximo repaso: ' + mzWhen(mzDay(it, t));""")
rep("""MZ_STH[s] + (it.pa ? '' : ' ' + (mzDue(it) ? 'Le toca hoy.' : 'Próximo repaso: ' + mzWhen(it.d) + '.'));""",
    """MZ_STH[s] + (it.pa ? '' : (mzWeek(it) ? ' Esta semana se repasa cada día, hasta el sábado.' : '') + ' ' + (mzDue(it) ? 'Le toca hoy.' : 'Próximo repaso: ' + mzWhen(mzDay(it)) + '.'));""")
rep("""  if (it.r === t) { mzStore(); return 'Ya lo repasaste hoy. Próximo repaso: ' + mzWhen(it.d) + '.'; }
  if (ok) {
    it.b = Math.min(MZ_IV.length - 1, it.b + 1); it.d = t + MZ_IV[it.b]; it.r = t; it.n++; mzStore();""",
"""  if (it.r === t) { mzStore(); return 'Ya lo repasaste hoy. Próximo repaso: ' + mzWhen(mzDay(it, t)) + '.'; }
  if (ok) {
    const wk = mzWeek(it, t);
    it.b = Math.min(MZ_IV.length - 1, it.b + 1);
    if (wk && it.b > MZ_REP) it.b = Math.max(it.b - 1, MZ_REP);   /* en su semana, hasta «En repaso» */
    it.d = wk && t < mzWkEnd(mzAddDay(it)) ? t + 1 : t + MZ_IV[it.b];   /* en su semana, mañana; el sábado, la secuencia */
    it.r = t; it.n++; mzStore();""")
rep("""q = mzLoad().filter((it) => mzDue(it, t)).sort((a, b) => a.d - b.d || a.v - b.v || a.x - b.x);""",
    """q = mzLoad().filter((it) => mzDue(it, t)).sort((a, b) => mzDay(a, t) - mzDay(b, t) || a.v - b.v || a.x - b.x);""")

# 2. novedades
rep("""    ['Proyectar:', ' si ya estás en pantalla completa,""", """    ['Repasos de la semana:', ' lo que agregas a Memorizar se repasa cada día hasta el sábado de esa semana; desde el domingo siguiente sigue con los repasos cada vez más espaciados.'],
    ['Proyectar:', ' si ya estás en pantalla completa,""")
open(p, 'w', encoding='utf-8').write(s); print('OK')
