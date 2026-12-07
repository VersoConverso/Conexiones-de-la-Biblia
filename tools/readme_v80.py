"""README para la v80: tu cuenta (Google), lo guardado en todos tus dispositivos y los enlaces cortos."""
p = './README.md'
s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:80]
    s = s.replace(a, b)

rep("""Al tocar el cuadro vacío aparecen tus búsquedas recientes (las últimas 8, guardadas en el teléfono): tócalas""",
    """Al tocar el cuadro vacío aparecen tus búsquedas recientes (las últimas 8, guardadas en el teléfono y, con la sesión iniciada, en tu cuenta): tócalas""")
rep("""**Arriba**, el ícono y el nombre, con la versión y «Aa» a la derecha;""",
    """**Arriba**, el ícono y el nombre, con la versión, «Aa» y el botón de **Tu cuenta** a la derecha;""")
rep("""- Se guardan solo en el dispositivo. **Guardar copia** crea un archivo (`conexiones-copia-AAAA-MM-DD.json`, que lleva también los estudios y los versículos de memoria) para pasarlos a otro teléfono o por si se borran los datos del navegador;""",
    """- Se guardan en el dispositivo y, con la sesión iniciada, también en tu cuenta, para tenerlos en todos tus dispositivos (ver «Tu cuenta»). **Guardar copia** crea un archivo (`conexiones-copia-AAAA-MM-DD.json`, que lleva también los estudios y los versículos de memoria) para pasarlos a otro teléfono sin iniciar sesión o por si se borran los datos del navegador;""")
rep("""manda un mensaje con los pasajes, las notas y un enlace que lleva todo el estudio (`#estudio=…`).""",
    """manda un mensaje con los pasajes, las notas y un enlace que lleva todo el estudio (`#estudio=…`; con la sesión iniciada, uno corto: `#e=…`).""")
rep("""- Se guardan en el dispositivo, y la copia de seguridad («Guardar copia» y «Recuperar copia», en «Mis estudios» o en «Mis notas y marcadores») los guarda junto con las notas.""",
    """- Se guardan en el dispositivo (y en tu cuenta, con la sesión iniciada), y la copia de seguridad («Guardar copia» y «Recuperar copia», en «Mis estudios» o en «Mis notas y marcadores») los guarda junto con las notas.""")
rep("""manda la cita, el texto (el tuyo, si lo editaste con el de otra versión) y un enlace. Quien lo abre""",
    """manda la cita, el texto (el tuyo, si lo editaste con el de otra versión) y un enlace (con la sesión iniciada, uno corto: `#m=…`). Quien lo abre""")
rep("""- Se guardan en el dispositivo, y la copia de seguridad («Guardar copia» y «Recuperar copia») los guarda junto con las notas y los estudios (también el texto propio de cada uno).""",
    """- Se guardan en el dispositivo (y en tu cuenta, con la sesión iniciada, con sus repasos), y la copia de seguridad («Guardar copia» y «Recuperar copia») los guarda junto con las notas y los estudios (también el texto propio de cada uno).""")

rep("""### Reportar un error
""", """### Tu cuenta

Arriba, junto a «Aa», el botón de la cuenta (una persona; con la sesión iniciada, tu foto o tu inicial) abre **Tu cuenta**. Iniciar sesión es opcional: sin ella, todo se guarda solo en el dispositivo, como siempre.

- **Continuar con Google** inicia la sesión. Desde entonces, lo tuyo se guarda también en tu cuenta y llega a todos los dispositivos donde la inicies: tus notas y marcadores, tus estudios, tus versículos de memoria (con sus repasos), tus búsquedas recientes y los ajustes (la versión, las palabras de Dios en rojo, Lectura o Estudio, la velocidad de la voz, el orden de los libros y la selección de versículo, si Memorizar lleva la cita, y la letra y el fondo de Proyectar). El tamaño de letra y la voz son de cada dispositivo.
- Se sincroniza solo: al abrir la app, unos segundos después de guardar algo, al volver a ella y al salir; también con **Sincronizar ahora**. Si cambias lo mismo en dos dispositivos, queda lo más reciente (también al borrar). La primera vez, lo que ya tenías en el dispositivo se junta con lo de tu cuenta.
- Sin conexión todo sigue igual; lo pendiente se sube cuando vuelve. Mientras sincroniza, el botón lleva un punto; si algo falla, el punto cambia de color y «Tu cuenta» dice por qué.
- **Cerrar sesión** deja lo guardado en el dispositivo. Lo que se guarda en tu cuenta solo lo puedes ver tú.
- **Enlaces cortos:** con la sesión iniciada, al compartir un versículo de memoria o un estudio, el enlace es corto (`…/#m=AbC12xy`, `…/#e=…`) en lugar del largo que lleva todo su contenido. Lo abre cualquiera, sin cuenta (con conexión).
- La sesión se inicia en la dirección de la página (versoconverso.github.io); en otra copia de la página, «Tu cuenta» lleva a ella.

### Reportar un error
""")

rep("""## Fuentes y licencias
""", """## Tu cuenta: cómo funciona

Sin servidor propio ni las bibliotecas de Firebase: el botón es de Google Identity Services (con FedCM donde el navegador lo tiene), la sesión es de Firebase Authentication y los datos se guardan en Cloud Firestore, las dos por su API REST. Los valores de `FB` en `index.html` (la clave de la API, el proyecto y el ID de cliente web de Google) identifican el proyecto; no son secretos.

- `usuarios/{uid}/datos/{parte}`: lo de cada quien, en cinco partes (`notas`, `estudios`, `memorizar`, `recientes` y `ajustes`). Cada una guarda, por entrada, cuándo cambió y su contenido, o que se borró (lo borrado se recuerda medio año, para borrarlo también en los demás dispositivos). Al sincronizar se junta entrada por entrada y gana lo más reciente. Cada escritura va con la fecha del documento que se leyó: si otro dispositivo escribió antes, se vuelve a leer y a juntar.
- `enlaces/{id}`: los enlaces cortos (`#m=` o `#e=` y siete letras), con quién lo creó (`u`), su tipo (`t`: `m` o `e`) y lo mismo que va en el enlace largo después de `#memorizar=` o `#estudio=` (`d`).
- En Firebase: Authentication con Google activado y `versoconverso.github.io` en los dominios autorizados, y Firestore (ubicación `northamerica-south1`, México) con estas reglas; en Google Cloud, `https://versoconverso.github.io` en los orígenes autorizados de JavaScript del cliente web.

```
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    match /usuarios/{uid}/{doc=**} {
      allow read, write: if request.auth != null && request.auth.uid == uid;
    }
    match /enlaces/{id} {
      allow get: if true;
      allow create: if request.auth != null
        && request.resource.data.keys().hasOnly(['u', 't', 'd'])
        && request.resource.data.u == request.auth.uid
        && request.resource.data.t in ['m', 'e']
        && request.resource.data.d is string
        && request.resource.data.d.size() < 100000;
    }
  }
}
```

## Fuentes y licencias
""")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
