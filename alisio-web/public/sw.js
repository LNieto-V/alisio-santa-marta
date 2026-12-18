const CACHE_NAME = 'alisio-pwa-v1.2.0';
const SCOPE = self.registration.scope;
const toScope = (p) => new URL(p, SCOPE).toString();
const PRECACHE_URLS = [
  '',
  'en-vivo/',
  'laboratorio/',
  'control/',
  'metricas/',
  'campo-trl5/',
  'roadmap/',
  'manual/',
  'manifest.webmanifest',
  'logo-alisio.webp',
  'hero-santa-marta.webp',
  'icons/icon-192.png',
  'icons/icon-512.png',
].map(toScope);

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(PRECACHE_URLS)).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);

  // Datos SISAIRE en vivo: network-first con respaldo en caché
  if (url.hostname === 'www.datos.gov.co' || url.hostname === 'datos.gov.co') {
    event.respondWith(
      fetch(req)
        .then((res) => {
          const copy = res.clone();
          caches.open(CACHE_NAME).then((c) => c.put(req, copy));
          return res;
        })
        .catch(() => caches.match(req))
    );
    return;
  }

  // Rutas y estáticos locales: stale-while-revalidate
  if (url.origin === self.location.origin) {
    event.respondWith(
      caches.match(req).then((cached) => {
        const net = fetch(req)
          .then((res) => {
            if (res && res.status === 200) {
              const copy = res.clone();
              caches.open(CACHE_NAME).then((c) => c.put(req, copy));
            }
            return res;
          })
          .catch(() => cached);
        return cached || net;
      })
    );
  }
});
