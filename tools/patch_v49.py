"""v49: siempre hay controles a la vista. La barra de arriba aparece en cuanto los botones del título (← → bocina ⋮)
empiezan a salir de la pantalla. Antes esperaba a que saliera todo el título, y con un título de dos renglones
(«1 Tesalonicenses 1» en un teléfono) había un tramo sin botones del título ni barra."""
W = '..'
s = open(f'{W}/index.v48_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

rep("""function rdHeadSeen() {
  const h = document.querySelector('#resCard .ls-head');
  rd.headSeen = !h || !h.offsetParent || h.getBoundingClientRect().bottom > RUNH;
}""", """function rdHeadSeen() {
  const h = document.querySelector('#resCard .ls-head');
  if (!h || !h.offsetParent) { rd.headSeen = true; return; }
  /* se ven el título y sus botones. La barra aparece en cuanto esos botones empiezan a salir por arriba (con un título de
     dos renglones salen bastante antes que el título): así siempre hay controles a la vista */
  const t = h.querySelector('.ls-tools');
  rd.headSeen = h.getBoundingClientRect().bottom > RUNH && !(t && t.offsetParent && t.getBoundingClientRect().top < -1);
}""")

open(f'{W}/build/index.html', 'w', encoding='utf-8').write(s)
print('ok')
