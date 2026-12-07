"""README para la v79: el texto por libros y las conexiones cuando hacen falta."""
p = './README.md'
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:80]
    s = s.replace(a, b)
rep("""La página se puede instalar en el teléfono o en la computadora, con su propio ícono. Después de abrirla una vez con internet, funciona sin conexión, con las dos versiones de la Biblia.""",
    """La página se puede instalar en el teléfono o en la computadora, con su propio ícono. Después de abrirla una vez con internet, funciona sin conexión, con las dos versiones de la Biblia.

Abre rápido aunque haya poca señal: al abrir baja solo el libro que se va a leer (o el del versículo de memoria que te compartieron) y el resto de la Biblia llega mientras se lee. Las conexiones (unos 3 MB) se bajan la primera vez que se usa Estudio o la hoja de un versículo, o en segundo plano después del texto. Con el ahorro de datos activado, cada cosa se baja solo al usarla.""")
rep("""| `data/refs.b64.txt` | Conexiones entre capítulos distintos |""",
    """| `data/refs.b64.txt` | Conexiones entre capítulos distintos (cuántos versículos tiene cada capítulo va también en la página, para abrir sin esperarlas) |""")
rep("""| `data/rv1909.txt` | Texto de la Reina-Valera 1909, una línea por versículo |
| `data/bes.txt` | Texto de la Biblia en Español Sencillo, una línea por versículo (se baja solo si se elige) |""",
    """| `data/bes/01.txt` … `66.txt` | Texto de la Biblia en Español Sencillo (la versión de la primera vez): un archivo por libro, una línea por versículo |
| `data/rv1909/01.txt` … `66.txt` | Texto de la Reina-Valera 1909, igual |
| `data/bes.txt`, `data/rv1909.txt` | Las mismas dos versiones, cada una en un solo archivo (para las copias anteriores de la página que quedaron guardadas en algún teléfono) |""")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
