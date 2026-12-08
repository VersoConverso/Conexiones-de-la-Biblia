import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def cutline(start, new):
    global s
    L = s.split('\n'); i = [k for k, l in enumerate(L) if l.startswith(start)]; assert len(i) == 1, start
    L[i[0]] = new; s = '\n'.join(L)
cutline('  - **Versión:**', '  - **Versión:** una lista con todas las versiones que haya (hoy, Reina-Valera 1909 y Español Sencillo; cuando se agreguen más, aparecen solas). Al cambiarla, el pasaje sigue con su avance, su grupo y su nota (si ya lo tenías en la otra versión, se abre ese).')
cutline('  - **Estado**', '  - **Etapa** (si está en tu lista): una línea de tiempo vertical, con un ícono por etapa y lo que pasó marcado: **Nuevo** (estrella), **Aprendiendo** (▶, se repasa cada día o dos), **En repaso** (flechas, cada 4 a 15 días) y **Memorizado** (✓, cada 30 a 120 días). Avanza sola con los repasos y la puedes elegir a mano tocándola: **Nuevo** empieza de cero, y al subir o bajar el repaso se acomoda. Debajo, el interruptor **En pausa** (ícono de pausa) saca el pasaje de «Repasar los de hoy» sin perder lo que llevas ni su etapa. Al cambiar de etapa aparece **Deshacer**. En la lista, la etapa se ve como una etiqueta de color.')
old = '**Otra vez** empieza de nuevo.'
assert s.count(old) == 1
s = s.replace(old, old + '\n    - **Decirlo en voz alta** (en «De memoria», si el navegador tiene reconocimiento de voz: Chrome y Safari; no Firefox): toca el micrófono, di el pasaje y toca **Terminar y calificar**. Se compara con el texto (sin la cita, sin acentos ni signos, y con una letra de diferencia en las palabras largas) y se ve la **precisión** en porcentaje, con las palabras que fallaron en rosa; toca una en rosa si sí la dijiste y la entendió mal. **Calificar** cuenta el repaso igual que lo escrito (con hasta 1 palabra sin acertar por cada 20); **Otra vez** vuelve a empezar. El audio lo reconoce el servicio del navegador, así que necesita internet y permiso del micrófono.')
open(p, 'w', encoding='utf-8').write(s); print('ok')
