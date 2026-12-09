import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
rep("toca **Agregar (N)**, abajo; los que ya están en tu lista salen marcados con «Ya está».",
    "toca **Agregar (N)**, abajo; los que ya están en tu lista salen marcados con «Ya está». Lo que agregas se ve en **Agregados (N)**, debajo del cuadro: cada pasaje con un cuadro para su **nota** (se guarda sola; arriba se ve «Guardado» un momento) y el **cesto** para quitarlo (con «Deshacer»). **Listo**, abajo, cierra la pantalla.")
rep("Cada cambio se ve en ese momento.", "Cada cambio se ve en ese momento y se guarda solo (arriba, junto a la ×, se ve «Guardado» un momento).")
rep("**Las ayudas.**", """**Guardar o cerrar.** La **×** de arriba a la derecha cierra. Donde lo que escribes se guarda al tocar un botón (**Grupo de pasajes**, **Editar el grupo** y **Editar el texto del pasaje**, en la ventana de Memorizar), en cuanto hay un cambio aparece a la izquierda de la × una **palomita** en azul, que guarda y cierra; si tocas la × (o Esc, o «atrás») con cambios sin guardar, pregunta «¿Descartar los cambios?» (**Seguir editando** o **Descartar**). Donde todo se guarda solo (Agregar pasaje(s), el panel de configuración del versículo, Editar el estudio, la hoja del versículo y Mis ajustes) no hace falta la palomita: al cambiar algo se ve «Guardado» un momento.

**Las ayudas.**""")
open(p, 'w', encoding='utf-8').write(s); print('ok')
