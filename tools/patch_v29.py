"""v29: la vista con textos es la inicial al abrir la página; después se respeta la que elijas en el menú ⋮.
   Las referencias de cada versículo quedan un poco a la derecha del versículo estudiado."""
SRC, OUT = '../index.v28_published.html', '../build/index.html'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:80]); s = s.replace(old, new)

# ---------- vista ----------
rep("const LIMIT = 20, PRESS_MS = 500;   /* 20 referencias por versículo antes de «Ver las N»; medio segundo = mantener pulsado */",
    "const LIMIT = 20, TXT_MAX = 6, PRESS_MS = 500;   /* 20 referencias por versículo antes de «Ver las N»; en la vista compacta, hasta 6 versículos se ven con textos; medio segundo = mantener pulsado */")
rep("const ls = { sort: 'votos', book: 'all', cur: null, open: true, view: 'txt', showAll: new Set(), full: false };",
    "const ls = { sort: 'votos', book: 'all', cur: null, open: true, view: null, mode: 'txt', showAll: new Set(), full: false };")
rep("   view: 'txt' (con textos, la predeterminada) o 'chips' (compacta);",
    "   mode: la vista de las búsquedas nuevas, 'txt' (con textos) al abrir la página o la última elegida en el menú ⋮;\n"
    "   view: la vista elegida para el resultado actual (la conservan las flechas y «Volver»), o null para seguir a mode;")
rep("if (!o.keepView) ls.view = 'txt'; }   /* cada búsqueda nueva empieza con textos */",
    "if (!o.keepView) ls.view = null; }   /* una búsqueda nueva sigue la vista elegida (mode) */")
rep("function effView() { return ls.view === 'chips' ? 'chips' : 'txt'; }",
    """/* con textos, salvo que se haya elegido la vista compacta; aun así, un versículo o un pasaje corto se ve con textos */
function effView() {
  if (ls.view) return ls.view;
  if (ls.mode !== 'chips') return 'txt';
  let nv = 0; for (const b of pas.blocks) nv += b.v1 - b.v0 + 1;
  return nv <= TXT_MAX ? 'txt' : 'chips';
}""")
rep("    ls.view = ls.cur.view === 'txt' ? 'chips' : 'txt';\n",
    "    ls.view = ls.mode = ls.cur.view === 'txt' ? 'chips' : 'txt';   /* se queda para las búsquedas siguientes */\n")

# ---------- sangría de las referencias ----------
rep(".lv-refs { max-width: 920px; margin: 0; padding: 0; list-style: none; }\n",
    ".lv-refs { max-width: 920px; margin: 0; padding: 0; list-style: none; }\n"
    ".ls-grp.lv > .ls-box { padding-left: 20px; }   /* las referencias, un poco a la derecha del versículo estudiado */\n")
rep("  .lv-more { margin-left: calc(70px * var(--fsr) + 10px); }\n",
    "  .lv-more { margin-left: calc(70px * var(--fsr) + 10px); }\n"
    "  .ls-grp.lv > .ls-box { padding-left: 14px; }\n")
open(OUT, 'w', encoding='utf-8').write(s)
print('ok', len(s.encode('utf-8')))
