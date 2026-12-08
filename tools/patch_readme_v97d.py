import sys
src = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else src   # (sin out: en su lugar, como los anteriores)
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)
rep('la cita va al final del texto («— Juan 3:16»)', 'la cita va al final del texto, a la derecha y sin guion («Juan 3:16»)')
rep("""  - **Grupo** y **Nota:**""", """  - **Versión:** Reina-Valera 1909 o Español Sencillo. Al cambiarla, el pasaje sigue con su avance, su grupo y su nota (si ya lo tenías en la otra versión, se abre ese).
  - **Estado** (si está en tu lista): **Nuevo**, **Aprendiendo**, **En repaso**, **Memorizado** o **En pausa**, con una línea que explica cada uno. Cambia solo con los repasos (Nuevo hasta que lo practicas; Aprendiendo mientras se repasa cada día o dos; En repaso cuando ya va cada 4 a 15 días; Memorizado desde el mes, y se repasa muy espaciado: al mes, a los 2 meses y a los 4), y también se elige a mano: **Nuevo** empieza de cero, **En pausa** lo saca de «Repasar los de hoy» sin perder lo que llevas, y al elegir otro se retoma. Al cambiarlo aparece **Deshacer**. El estado también se ve en la lista, como una etiqueta de color.
  - **Grupo** y **Nota:**""")
rep('Desde el mes lleva «De memoria ✓».', 'Desde el mes queda como «Memorizado».')
rep("""Si el versículo no estaba en tu lista, al ponerle grupo o nota se agrega.""",
    """Si el versículo no estaba en tu lista, al ponerle grupo o nota se agrega.
  - **Quitar de Memorizar** (con el cesto, en rojo, al final): pregunta antes de quitarlo.
- **Confirmar borrar:** en todas las preguntas antes de borrar, eliminar o quitar, el botón que lo hace va en rojo.""")
open(out, 'w', encoding='utf-8').write(s)
print('ok')
