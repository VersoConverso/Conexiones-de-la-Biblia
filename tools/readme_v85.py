"""README para la v85: pulsación larga (compartir y Biblia), el engrane con texto, el grupo en su hoja y la barra de abajo."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:90])
    s = s.replace(old, new)
rep("**Biblia** (si ya estás en ella, sube al principio)", "**Biblia** (si ya estás en ella, sube al principio; con una pulsación larga cambia entre Estudio y Lectura)")
rep("el **engrane** de la configuración (ver «Configuración»)", "el **engrane**, que dice «Tus ajustes» y abre la configuración (ver «Configuración»)")
rep("Al leer, esta barra y la de arriba se esconden al bajar y vuelven al subir", "Al leer, esta barra se esconde al bajar y vuelve al subir (la de arriba se queda)")
rep("**Nuevo grupo** pide su nombre y sus pasajes, cada uno con su nota (`Juan 3:16 = Menores; Salmos 23:1-3 = Jóvenes; Isaías 41:10 = Adultos`, o uno por renglón).",
    "**Nuevo grupo** abre su propia hoja: el nombre del grupo y, por cada pasaje, un cuadro para la cita (por ejemplo, `Juan 3:16`) y otro para su nota (por ejemplo, `Jóvenes`); **Agregar otro pasaje** suma más.")
rep("- **Compartir un grupo** manda",
    "- **Pulsación larga en un botón de compartir** (en la lista, en un estudio, en un versículo o en la lectura): copia solo el enlace, sin texto.\n- **Compartir un grupo** manda")
open(out, 'w', encoding='utf-8').write(s)
print('ok', len(s))
