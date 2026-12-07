"""v28: cada búsqueda nueva empieza en «Ver con textos», también con capítulos completos; «Ver compacto» queda en el menú ⋮."""
SRC, OUT = '../index.v27_published.html', '../build/index.html'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:80]); s = s.replace(old, new)

rep("const LIMIT = 20, TXT_MAX = 6, PRESS_MS = 500;   /* 20 referencias por versículo antes de «Ver las N»; textos si se consultan hasta 6 versículos; medio segundo = mantener pulsado */",
    "const LIMIT = 20, PRESS_MS = 500;   /* 20 referencias por versículo antes de «Ver las N»; medio segundo = mantener pulsado */")
rep("const ls = { sort: 'votos', book: 'all', cur: null, open: true, view: 'auto', showAll: new Set(), full: false };",
    "const ls = { sort: 'votos', book: 'all', cur: null, open: true, view: 'txt', showAll: new Set(), full: false };")
rep("   view: 'auto', 'txt' (con textos) o 'chips' (compacta);", "   view: 'txt' (con textos, la predeterminada) o 'chips' (compacta);")
rep("if (!o.keepView) ls.view = 'auto'; }", "if (!o.keepView) ls.view = 'txt'; }   /* cada búsqueda nueva empieza con textos */")
rep("""function effView() {
  if (ls.view !== 'auto') return ls.view;
  let nv = 0; for (const b of pas.blocks) nv += b.v1 - b.v0 + 1;
  return nv <= TXT_MAX ? 'txt' : 'chips';
}""", """function effView() { return ls.view === 'chips' ? 'chips' : 'txt'; }""")
assert "TXT_MAX" not in s and "'auto'" not in s
open(OUT, 'w', encoding='utf-8').write(s)
print('ok', len(s.encode('utf-8')))
