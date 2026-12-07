r"""v57: «Reportar un error» con el mensaje que pidió el autor: por WhatsApp con su formato (*negritas*, _cursivas_) y por
correo el mismo mensaje en texto simple. Trae dos preguntas, la sugerencia de la captura y los datos del reporte: pasaje o
búsqueda, modo, versión bíblica, tamaño de letra, versión de la aplicación, dispositivo, navegador y el enlace al pasaje."""
import os
W = '..'
s = open(f'{W}/index.v56_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

rep('''    <p>Se abrirá un mensaje para el autor con la página, el pasaje y tu dispositivo ya escritos. Solo agrega qué pasó y, si puedes, una captura de pantalla.</p>''',
    '''    <p>Se abrirá un mensaje para el autor con los datos del reporte ya escritos: el pasaje, la versión, tu dispositivo y el enlace. Solo cuenta qué pasó y, si puedes, adjunta una captura de pantalla.</p>''')

rep('''/* ---------- reportar un error ----------
   Abre un mensaje para el autor, por correo o por WhatsApp, con lo que hace falta para reproducir el error. */
const REP_MAIL = 'isperval@gmail.com', REP_WA = '526421043307';
function repText() {
  const tam = SIZES.find((x) => x[0] === (document.documentElement.dataset.tam || 'm'));
  return ['Conexiones de la Biblia: reporte de un error', '',
    'Página: ' + location.href,
    pas.text ? 'Pasaje o búsqueda: ' + (pas.label || pas.text) : 'Pasaje o búsqueda: ninguno',
    'Modo: ' + (rd.on ? 'Lectura' : 'Estudio') + ' · Versión: ' + (VER_BTN[verPref] || VER_BTN.rv)[0] + ' · Letra: ' + (tam ? tam[1].toLowerCase() : 'normal'),
    'Versión de la página: ' + NOVEDADES.id,
    'Dispositivo: ' + navigator.userAgent,
    '', 'Qué pasó:', ''].join('\\n');
}
function openReport() {
  const t = repText();
  $('repMail').href = 'mailto:' + REP_MAIL + '?subject=' + encodeURIComponent('Conexiones de la Biblia: error') + '&body=' + encodeURIComponent(t);
  $('repWa').href = 'https://wa.me/' + REP_WA + '?text=' + encodeURIComponent(t);''',
'''/* ---------- reportar un error ----------
   Abre un mensaje para el autor, por WhatsApp (con su formato: *negritas* y _cursivas_) o por correo (el mismo mensaje en
   texto simple): dos preguntas para contar el error y los datos que hacen falta para reproducirlo. */
const REP_MAIL = 'isperval@gmail.com', REP_WA = '526421043307', REP_LINE = '━━━━━━━━━━━━━━';
function repDevice() {
  const ua = navigator.userAgent || '';
  if (/Android/i.test(ua)) return 'Android';
  if (/iPhone|iPod/.test(ua)) return 'iPhone';
  if (/iPad/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1)) return 'iPad';   /* el iPad se presenta como Mac */
  if (/CrOS/.test(ua)) return 'ChromeOS';
  if (/Windows/.test(ua)) return 'Windows';
  if (/Macintosh|Mac OS X/.test(ua)) return 'Mac';
  if (/Linux/.test(ua)) return 'Linux';
  return 'Sin identificar';
}
/* el navegador y su versión; también si es la app instalada, si está dentro de otra app o dentro de otra página */
function repBrowser() {
  const ua = navigator.userAgent || '';
  const tests = [[/SamsungBrowser\\/(\\d+)/, 'Samsung Internet'], [/EdgA?\\/(\\d+)|EdgiOS\\/(\\d+)/, 'Edge'], [/OPR\\/(\\d+)|OPT\\/(\\d+)/, 'Opera'],
    [/FxiOS\\/(\\d+)|Firefox\\/(\\d+)/, 'Firefox'], [/CriOS\\/(\\d+)|Chrome\\/(\\d+)/, 'Chrome'], [/Version\\/(\\d+)[\\d.]*(?: Mobile\\/\\S+)? Safari\\//, 'Safari']];
  let name = 'Sin identificar';
  for (const [re, n] of tests) { const m = re.exec(ua); if (m) { name = n + ' ' + m.slice(1).find(Boolean); break; } }
  const where = [];
  let app = false, framed = false;
  try { app = matchMedia('(display-mode: standalone)').matches || navigator.standalone === true; } catch (_) { /* sin dato */ }
  try { framed = window.top !== window.self; } catch (_) { framed = true; }
  if (app) where.push('app instalada');
  else if (/; wv\\)|FBA[NV]|Instagram/.test(ua)) where.push('dentro de otra app');
  if (framed) where.push('dentro de otra página');
  return name + (where.length ? ' · ' + where.join(' · ') : '');
}
function repData() {
  const tam = SIZES.find((x) => x[0] === (document.documentElement.dataset.tam || 'm'));
  return [['Pasaje o búsqueda', pas.text ? pas.label || pas.text : 'Ninguno'],
    ['Modo', rd.on ? 'Lectura' : 'Estudio'],
    ['Versión bíblica', (VER_BTN[verPref] || VER_BTN.rv)[0]],
    ['Tamaño de letra', tam ? tam[1] : 'Normal'],
    ['Versión de la aplicación', NOVEDADES.id],
    ['Dispositivo', repDevice()],
    ['Navegador', repBrowser()],
    ['Enlace', SITE + curHash()]];
}
/* wa: con el formato de WhatsApp; sin él, el mismo mensaje para el correo */
function repText(wa) {
  const b = (t) => (wa ? '*' + t + '*' : t), i = (t) => (wa ? '_' + t + '_' : t);
  return [b('CONEXIONES DE LA BIBLIA'), i('Reporte de error'), '',
    b('¿Qué problema encontraste?'), 'Describe brevemente lo sucedido:', '', '',
    b('¿Qué esperabas que sucediera?'), i('Opcional:'), '', '',
    i('Si es posible, adjunta una captura de pantalla.'), '',
    REP_LINE, b('INFORMACIÓN DEL REPORTE'), i('Datos generados automáticamente'), '',
    ...repData().map(([k, v]) => '• ' + b(k + ':') + ' ' + v),
    REP_LINE, '',
    i('¡Gracias por ayudarnos a mejorar Conexiones de la Biblia!')].join('\\n');
}
function openReport() {
  $('repMail').href = 'mailto:' + REP_MAIL + '?subject=' + encodeURIComponent('Reporte de error · Conexiones de la Biblia') + '&body=' + encodeURIComponent(repText(false));
  $('repWa').href = 'https://wa.me/' + REP_WA + '?text=' + encodeURIComponent(repText(true));''')

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
