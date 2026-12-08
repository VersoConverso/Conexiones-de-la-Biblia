"""v96: la flecha para ir arriba baja a un tercio de la pantalla (contando desde abajo), en lugar de a media pantalla,
sin acercarse a menos de 12 px de la barra de abajo."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)

rep('.totop { position: fixed; right: calc(16px + env(safe-area-inset-right, 0px)); top: 50%; z-index: 65;',
    '.totop { position: fixed; right: calc(16px + env(safe-area-inset-right, 0px)); top: min(66.667%, calc(100% - var(--tabh) - 36px)); z-index: 65;')
rep('transition: opacity 0.18s, transform 0.18s; }   /* a media pantalla, a la derecha */',
    'transition: opacity 0.18s, transform 0.18s; }   /* a un tercio de la pantalla desde abajo, a la derecha; al menos 12 px arriba de la barra de abajo */')
rep("  version: 95, fecha: '8 de diciembre de 2026',", "  version: 96, fecha: '8 de diciembre de 2026',")
rep("""  consejos: [
    ['Buscar por libro y capítulo:', ' el libro abierto ahora está dentro del buscador, en el extremo izquierdo.'],
    ['Elegir la cita:', ' el mismo libro está dentro de los cuadros donde escribes una cita: al agregar a un estudio y en Memorizar. Toca un versículo (o el primero y el último de varios) y luego «Usar».'],
    ['Memorizar:', ' en Agregar pasaje(s), Grupo de pasajes y Editar el grupo, el libro está dentro de cada cuadro de la cita, en lugar del botón aparte.']
  ]""", """  consejos: [
    ['Ir arriba:', ' la flecha que aparece al subir en un texto largo ahora está más abajo, a un tercio de la pantalla, más a la mano del pulgar.'],
    ['Buscar por libro y capítulo:', ' el libro abierto está dentro del buscador, en el extremo izquierdo.'],
    ['Elegir la cita:', ' el mismo libro está dentro de los cuadros donde escribes una cita: al agregar a un estudio y en Memorizar. Toca un versículo (o el primero y el último de varios) y luego «Usar».']
  ]""")
open(out, 'w', encoding='utf-8').write(s)
print('ok')
