import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    if s.count(a) != 1: sys.exit('NO ENCONTRADO o repetido (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)
rep("- **Apariencia:** **Sistema** (claro u oscuro, según el teléfono o la computadora), **Claro** u **Oscuro**.",
    "- **Apariencia:** **Sistema** (claro u oscuro, según el teléfono o la computadora), **Claro** u **Oscuro**; **Mantener los mensajes de ayuda** y **Pantalla completa**.\n\n**Pantalla completa** (encendida si no la apagas; de cada dispositivo): desde que abres la página, con tu primer toque o tecla pasa a pantalla completa y oculta también la barra del teléfono (la hora y la batería). El navegador no deja hacerlo sin ese primer toque; instalada como app ya abre así. Si sales tú (con «atrás», el gesto del sistema o Esc), no se vuelve a pedir hasta que abras otra vez la página. En el iPhone y dentro de otra página no se puede, y el interruptor no aparece.")
rep("- Ocupa toda la ventana, sin pedir la pantalla completa del navegador (que siempre muestra un aviso para salir); en la computadora, quien la quiera la pone con el botón o con **F**.",
    "- Ocupa toda la ventana, sin pedir la pantalla completa del navegador (que siempre muestra un aviso para salir); en la computadora, quien la quiera la pone con el botón o con **F**. Si ya estabas en pantalla completa, la usa tal cual: no la pide otra vez y, al salir de la proyección, sigues en pantalla completa (el botón o **F** la quitan).")
open(p, 'w', encoding='utf-8').write(s); print('OK')
