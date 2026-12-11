"""v113 README: pellizcar cambia el tamaño de letra."""
import sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
def rep(old, new):
    global s
    c = s.count(old)
    if c != 1: sys.exit(f'ERROR: se esperaba 1 y hay {c}: {old[:70]!r}')
    s = s.replace(old, new)
rep("""- **pellizcar** el texto: juntar los dedos pasa a Estudio y separarlos, a Lectura, en el versículo que queda entre los dedos (por eso, en el texto, dos dedos ya no acercan la página: el tamaño de la letra está en la configuración);
""", "")
rep("""El versículo parpadea un momento para ubicarlo.
""", """El versículo parpadea un momento para ubicarlo.

**Pellizcar** el texto (en Lectura y en Estudio) cambia el **tamaño de letra**: separar los dedos la agranda y juntarlos la achica, un tamaño a la vez entre los cuatro de la configuración (si sigues el gesto, da otro paso). Se guarda ahí mismo, y el versículo que queda entre los dedos no se mueve. Por eso, en el texto, dos dedos ya no acercan la página.
""")
rep("""- **Texto:** el **tamaño de letra** (pequeña, normal, grande o muy grande),""",
    """- **Texto:** el **tamaño de letra** (pequeña, normal, grande o muy grande; también pellizcando el texto de la Biblia),""")
open(F, 'w', encoding='utf-8').write(s)
print('ok README pellizco')
