# Herramientas de «Conexiones de la Biblia»

Esta rama guarda los scripts que generan los datos de la app (`data/`) y las pruebas automáticas que se usan al publicar cada versión. No es la app: la app está en la rama `main`.

- `build_*.py`, `parse_*`: convierten los textos de la Biblia y de las conexiones a los archivos de `data/`.
- `patch_vNN.py`: aplican los cambios de cada versión sobre `index.html`; fallan si el texto que buscan no está exacto.
- `shotNN.py`: pruebas de cada versión con Playwright y Chrome. Antes de correrlas, sirve la carpeta de la app en un puerto local y cambia la dirección que usa cada prueba.
- `fontpeek.py`: funciones comunes de las pruebas (sesión de prueba y bloqueo de peticiones externas).

Requisitos: Python 3, Node.js (para revisar la sintaxis) y Playwright con Google Chrome.
