"""v113, parte 2: la medalla de la barra de abajo, en cada botón que se refiere a Memorizar (en vez de la cabeza con engranaje)."""
import sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
BRAIN = ('<path d="M9.5 20.5v-2.8c-2.6-.7-4.5-3-4.5-5.8 0-3.5 2.9-6.4 6.5-6.4 3.4 0 6.2 2.6 6.4 5.9l1.6 2.6h-1.6v2.3c0 1.2-1 2.1-2.1 2.1h-1.3v2.1"/>'
         '<circle class="f" fill="currentColor" stroke="none" cx="11.4" cy="11.3" r="1.25"/>'
         '<path stroke-width="1.3" d="M13.8 11.3h1.2M13.1 13l.63.63M11.4 13.7v1.2M9.7 13l-.63.63M9 11.3H7.8M9.7 9.6l-.63-.63M11.4 8.9V7.7M13.1 9.6l.63-.63"/>')
MEDAL = ('<path d="M5 4a1.4 1.4 0 0 1 1.4-1.4h11.2A1.4 1.4 0 0 1 19 4v2.9l-5.9 4.6a1.8 1.8 0 0 1-2.2 0L5 6.9z"/><path d="M9.5 2.6v7M14.5 2.6v7"/>'
         '<path d="M12 11.7l1.53 3.29 3.6.43-2.66 2.47.7 3.56L12 19.69l-3.17 1.76.7-3.56-2.66-2.47 3.6-.43z"/>')
c = s.count(BRAIN)
if c != 3: sys.exit(f'ERROR: se esperaban 3 y hay {c}')
s = s.replace(BRAIN, MEDAL)
open(F, 'w', encoding='utf-8').write(s)
print('ok parte 2')
