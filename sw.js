// Capas públicas e aviso offline. Páginas, enquetes e sessões continuam pela rede.
const OFFLINE_CACHE = 'coelhonetando-pwa-offline-v1';
const COVER_CACHE = 'coelhonetando-capas-v1';
const COVER_MAX_AGE = 24 * 60 * 60 * 1000;
const COVER_LIMIT = 80;
const COVER_PATH = /^\/noticias\/capas\/[A-Za-z0-9_-]{1,64}\.jpg$/;
const OFFLINE_URL = '/sem-conexao/';
const isPublicPage = path => path === '/' || path === '/instalar/' ||
  path === '/noticias/' || path.startsWith('/noticias/');
self.addEventListener('install', event => {
  event.waitUntil(caches.open(OFFLINE_CACHE).then(cache => cache.add(OFFLINE_URL)));
});
self.addEventListener('activate', event => {
  event.waitUntil(Promise.all([
    self.clients.claim(),
    caches.keys().then(keys => Promise.all(keys.filter(key =>
      key.startsWith('coelhonetando-pwa-offline-') && key !== OFFLINE_CACHE
    ).map(key => caches.delete(key))))
  ]));
});
self.addEventListener('fetch', event => {
  const request = event.request;
  const url = new URL(request.url);
  if (request.method === 'GET' && request.destination === 'image' &&
      request.cache !== 'no-store' && !request.headers.has('range') &&
      url.origin === self.location.origin && !url.search && COVER_PATH.test(url.pathname) &&
      !url.pathname.endsWith('-integral.jpg')) {
    event.respondWith(getPublicCover(request));
    return;
  }
  if (request.method !== 'GET' || request.mode !== 'navigate' ||
      url.origin !== self.location.origin || !isPublicPage(url.pathname)) return;
  event.respondWith(fetch(request).catch(async () =>
    await caches.open(OFFLINE_CACHE).then(cache => cache.match(OFFLINE_URL)) || Response.error()
  ));
});

async function getPublicCover(request) {
  const cache = await caches.open(COVER_CACHE).catch(() => null);
  const saved = await cache?.match(request).catch(() => null);
  const age = Date.now() - Date.parse(saved?.headers.get('date') || '');
  if (saved && request.cache !== 'reload' && request.cache !== 'no-cache' &&
      age >= 0 && age < COVER_MAX_AGE) return saved;
  let response;
  try {
    response = await fetch(request);
  } catch (error) {
    if (saved) return saved;
    throw error;
  }
  if (cache && response.ok && response.status === 200 && !response.redirected &&
      /^image\/jpeg\b/i.test(response.headers.get('content-type') || '') &&
      !/\b(?:private|no-store)\b/i.test(response.headers.get('cache-control') || '')) {
    try {
      await cache.put(request, response.clone());
      const keys = await cache.keys();
      await Promise.all(keys.slice(0, Math.max(0, keys.length - COVER_LIMIT)).map(key => cache.delete(key)));
    } catch (_) { /* Não interromper a imagem se faltar espaço no aparelho. */ }
  } else if (cache && (response.status === 404 || response.status === 410)) {
    await cache.delete(request).catch(() => {});
  }
  return response;
}
