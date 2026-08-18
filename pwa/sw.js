const CACHE_NAME = "mus-pwa-v29";
const ASSETS_TO_CACHE = [
  "./",
  "./index.html",
  "./styles.css",
  "./manifest.json",
  "./icon.svg",
  "./js/cards.js",
  "./js/evaluator.js",
  "./js/mus_data.js",
  "./js/discard.js",
  "./js/engine.js",
  "./js/app.js"
];

self.addEventListener("install", (event) => {
  self.skipWaiting();
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => {
      return cache.addAll(ASSETS_TO_CACHE);
    })
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) => {
      return Promise.all(
        keys.map((key) => {
          if (key !== CACHE_NAME) {
            return caches.delete(key);
          }
        })
      );
    })
  );
  self.clients.claim();
});

// Estrategia Offline Total con ignoreSearch y fallback
self.addEventListener("fetch", (event) => {
  if (event.request.method !== "GET") return;

  event.respondWith(
    fetch(event.request)
      .then((networkResponse) => {
        if (networkResponse && networkResponse.status === 200) {
          const resClone = networkResponse.clone();
          caches.open(CACHE_NAME).then((cache) => {
            cache.put(event.request, resClone);
          });
        }
        return networkResponse;
      })
      .catch(async () => {
        // 1. Buscar en caché ignorando parámetros de versión (?v=23)
        const cached = await caches.match(event.request, { ignoreSearch: true });
        if (cached) return cached;

        // 2. Si es navegación principal, servir index.html
        if (event.request.mode === "navigate") {
          const fallbackPage = await caches.match("./index.html");
          if (fallbackPage) return fallbackPage;
        }

        return caches.match("./");
      })
  );
});
