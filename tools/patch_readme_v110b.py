import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)
rep("**Pantalla completa** (encendida si no la apagas; de cada dispositivo): desde que abres la página, con tu primer toque o tecla pasa a pantalla completa y oculta también la barra del teléfono (la hora y la batería). El navegador no deja hacerlo sin ese primer toque; instalada como app ya abre así. Si sales tú (con «atrás», el gesto del sistema o Esc), no se vuelve a pedir hasta que abras otra vez la página.",
    "**Pantalla completa** (encendida si no la apagas; de cada dispositivo): solo al memorizar y al proyectar, la página pasa a pantalla completa y oculta también la barra del teléfono (la hora y la batería); al leer, la página se queda como siempre. Apagada, tampoco ahí. Si sales tú (con «atrás», el gesto del sistema o Esc), no se vuelve a pedir hasta la siguiente vez.")
rep(" Mientras están escondidas, la página pasa a pantalla completa y se oculta también la barra del teléfono (la hora y la batería), donde el navegador lo permite (si el navegador pide un toque, al primer toque); al volver las barras, sale. Si sales tú (con «atrás», el gesto del sistema o Esc), no se vuelve a pedir hasta la siguiente vez que se escondan.", "")
rep("- Ocupa toda la ventana, sin pedir la pantalla completa del navegador (que siempre muestra un aviso para salir); en la computadora, quien la quiera la pone con el botón o con **F**. Si ya estabas en pantalla completa, la usa tal cual: no la pide otra vez y, al salir de la proyección, sigues en pantalla completa (el botón o **F** la quitan).",
    "- Pasa a pantalla completa (si no la apagaste en Mis ajustes) y sale al cerrar; en la computadora, el botón o **F** la ponen o la quitan. Si ya estabas en pantalla completa, la usa tal cual: no la pide otra vez y, al salir de la proyección, sigues en pantalla completa.")
rep("(toca la nota o la descripción para cambiarla; toca un título y se abre Editar, con el cursor en ese título)",
    "(mantén presionada la nota o la descripción para cambiarla; mantén presionado un título y se abre Editar, con el cursor en ese título; un toque solo no lo abre)")
open(p, 'w', encoding='utf-8').write(s); print('OK')
