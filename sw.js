/* Conexiones de la Biblia: guarda la página y los datos para que abra sin conexión.
   La página se pide primero a la red (así siempre llega la versión más nueva) y, si no hay conexión
   o tarda más de 4 segundos, se usa la guardada. Los datos y los íconos se sirven de lo guardado
   y se actualizan en segundo plano. Se guardan las dos versiones de la Biblia (la BES es la de la primera vez),
   cada una en un archivo por libro. Si cambian los archivos de datos, sube VERSION. */
const VERSION = 'v4';
const CACHE = 'conexiones-' + VERSION;
const SHELL = ['index.html', 'manifest.webmanifest', 'icons/icon.svg', 'icons/icon-192.png', 'icons/icon-512.png',
  'icons/icon-maskable-512.png', 'icons/apple-touch-icon.png', 'icons/favicon-32.png'];
const LIBROS = Array.from({ length: 66 }, (_, i) => String(i + 1).padStart(2, '0') + '.txt');
const DATA = ['data/rojo.txt', ...LIBROS.map((f) => 'data/bes/' + f), 'data/refs.b64.txt', 'data/refs-cap.b64.txt', 'data/refs-clase.b64.txt',
  ...LIBROS.map((f) => 'data/rv1909/' + f)];
const FONTS = /^https:\/\/fonts\.(googleapis|gstatic)\.com$/;

/* con ahorro de datos o en redes 2G no se bajan los datos por adelantado (igual que la página) */
function ahorro() {
  const nc = self.navigator && self.navigator.connection;
  return !!(nc && (nc.saveData || /(^|-)2g$/.test(nc.effectiveType || '')));
}

self.addEventListener('install', (e) => {
  e.waitUntil((async () => {
    const c = await caches.open(CACHE);
    await c.addAll(SHELL);
    if (!ahorro()) {                                    /* solo los que faltan, de seis en seis; si alguno falla, se guarda al usarlo */
      const faltan = [];
      for (const u of DATA) if (!(await c.match(u))) faltan.push(u);
      let i = 0;
      const uno = async () => { while (i < faltan.length) { const u = faltan[i++]; try { await c.add(u); } catch (_) { /* después */ } } };
      await Promise.all(Array.from({ length: 6 }, uno));
    }
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', (e) => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k.startsWith('conexiones-') && k !== CACHE) await caches.delete(k);
    await self.clients.claim();
  })());
});

/* misma versión de un archivo: misma ETag o misma fecha de modificación */
function igual(a, b) {
  const va = a.headers.get('etag') || a.headers.get('last-modified');
  return !!va && va === (b.headers.get('etag') || b.headers.get('last-modified'));
}

async function pagina(e) {
  const c = await caches.open(CACHE);
  const red = fetch(e.request).then(async (res) => {
    if (res.ok) await c.put('index.html', res.clone());
    return res;
  });
  e.waitUntil(red.catch(() => {}));
  const hit = await c.match('index.html');
  if (!hit) return red;
  const guardada = new Response(hit.body, { status: hit.status, statusText: hit.statusText, headers: hit.headers });
  const espera = new Promise((ok) => setTimeout(() => ok(guardada), 4000));
  return Promise.race([red.then((res) => (res.ok ? res : guardada)).catch(() => guardada), espera]);
}

async function recurso(e) {
  const c = await caches.open(CACHE);
  const hit = await c.match(e.request);
  const red = fetch(e.request).then((res) => {
    const sirve = (res.ok && res.status === 200) || (res.type === 'opaque' && FONTS.test(new URL(e.request.url).origin));   /* la hoja de Google Fonts llega opaca */
    if (sirve && !(hit && igual(hit, res))) return c.put(e.request, res.clone()).then(() => res);
    return res;
  });
  if (hit) { e.waitUntil(red.catch(() => {})); return hit; }
  return red;
}

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin === self.location.origin) {
    if (req.mode === 'navigate') { if (/\/(index\.html)?$/.test(url.pathname)) e.respondWith(pagina(e)); return; }
    e.respondWith(recurso(e));
  } else if (FONTS.test(url.origin)) {
    e.respondWith(recurso(e));
  }
});
