import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)
# desde el viernes de su semana ya puede quedar «Memorizado»
rep("""   hasta MZ_REP como mucho, «En repaso»); desde el domingo que sigue, con la secuencia de siempre. Lo que ya está
   «Memorizado» (elegido a mano) no entra. */""", """   hasta MZ_REP como mucho, «En repaso», de domingo a jueves; el viernes y el sábado, si ya iba «En repaso», dicho bien
   queda «Memorizado»); desde el domingo que sigue, con la secuencia de siempre. */""")
rep("""const mzWeek = (it, t = mzToday()) => it.t > 0 && it.b < MZ_SABE && t <= mzWkEnd(mzAddDay(it));""",
    """const mzWeek = (it, t = mzToday()) => it.t > 0 && t <= mzWkEnd(mzAddDay(it));""")
rep("""    it.b = Math.min(MZ_IV.length - 1, it.b + 1);
    if (wk && it.b > MZ_REP) it.b = Math.max(it.b - 1, MZ_REP);   /* en su semana, hasta «En repaso» */""",
"""    const b0 = it.b, fin = (((t + 4) % 7) + 7) % 7 >= 5;   /* fin: viernes o sábado */
    it.b = Math.min(MZ_IV.length - 1, b0 + 1);
    if (wk) it.b = fin && b0 >= MZ_REP ? Math.max(b0, MZ_SABE) : Math.min(it.b, Math.max(b0, fin ? MZ_SABE : MZ_REP));   /* en su semana: hasta «En repaso»; viernes y sábado, «Memorizado» */""")
rep("""' Esta semana se repasa cada día, hasta el sábado.'""", """' Esta semana se repasa cada día, hasta el sábado (desde el viernes ya puede quedar memorizado).'""")
rep("""lo que agregas a Memorizar se repasa cada día hasta el sábado de esa semana; desde el domingo siguiente sigue con los repasos cada vez más espaciados.""",
    """lo que agregas a Memorizar se repasa cada día hasta el sábado de esa semana (el viernes ya puede quedar «Memorizado»); desde el domingo siguiente sigue con los repasos cada vez más espaciados.""")
rep("""    return (it.b === MZ_SABE ? '¡Ya está memorizado! ' : '')""", """    return (it.b === MZ_SABE && b0 < MZ_SABE ? '¡Ya está memorizado! ' : '')""")
open(p, 'w', encoding='utf-8').write(s); print('OK')
