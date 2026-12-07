"""v27: ícono y página instalable como app (manifest + service worker para usarla sin conexión)."""
SRC, OUT = '../index.v26_published.html', '../build/index.html'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:80]); s = s.replace(old, new)

rep('<meta name="author" content="Ismael Pérez Valdez">\n',
    '<meta name="author" content="Ismael Pérez Valdez">\n'
    '<meta name="description" content="Referencias cruzadas de toda la Biblia con el texto de la Reina-Valera 1909.">\n'
    '<meta name="theme-color" content="#f9f9f9" media="(prefers-color-scheme: light)">\n'
    '<meta name="theme-color" content="#0b0b0b" media="(prefers-color-scheme: dark)">\n'
    '<link rel="manifest" href="manifest.webmanifest">\n'
    '<link rel="icon" href="icons/icon.svg" type="image/svg+xml">\n'
    '<link rel="icon" href="icons/favicon-32.png" sizes="32x32" type="image/png">\n'
    '<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">\n'
    '<meta name="apple-mobile-web-app-title" content="Conexiones">\n')
rep("""init();
})();
</script>""", """/* Instalable como app: sw.js guarda la página y los datos para abrirla sin conexión. Se registra unos segundos
   después de cargar, cuando los datos ya están en la caché del navegador, para no bajarlos dos veces. */
function registerOffline() {
  if (!('serviceWorker' in navigator) || !window.isSecureContext) return;
  try { navigator.serviceWorker.register('sw.js').catch(() => {}); } catch (_) { /* sin permiso (dentro de un marco, por ejemplo): la página funciona igual */ }
}
window.addEventListener('load', () => setTimeout(registerOffline, 4000));
init();
})();
</script>""")
open(OUT, 'w', encoding='utf-8').write(s)
print('ok', len(s.encode('utf-8')))
