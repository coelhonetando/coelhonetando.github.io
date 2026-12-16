// Cache somente a página de aviso. Notícias e enquetes continuam atualizadas pela rede.
const OFFLINE_CACHE = 'coelhonetando-pwa-offline-v1';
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
  if (request.method !== 'GET' || request.mode !== 'navigate' ||
      url.origin !== self.location.origin || !isPublicPage(url.pathname)) return;
  event.respondWith(fetch(request).catch(async () =>
    await caches.open(OFFLINE_CACHE).then(cache => cache.match(OFFLINE_URL)) || Response.error()
  ));
});
