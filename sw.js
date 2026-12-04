// Offline support for the GitHub Pages version.
// The game files are cached on first visit. Online, the newest version is fetched
// (and the cache refreshed); offline or on a slow network, the cached copy is used.
const CACHE = 'blockisland-v1';
const CORE = ['./', './index.html', './blockisland.html', './manifest.webmanifest',
  './icon-192.png', './icon-512.png', './apple-touch-icon.png'];
const FONT_HOSTS = ['fonts.googleapis.com', 'fonts.gstatic.com'];
const NET_TIMEOUT = 4000;

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

// Network first, with a timeout so a weak connection does not leave the screen blank.
function networkFirst(req) {
  return caches.open(CACHE).then(cache => {
    const net = fetch(req).then(res => {
      if (res.ok) cache.put(req, res.clone());
      return res;
    });
    const timeout = new Promise(resolve => setTimeout(resolve, NET_TIMEOUT));
    const cached = () => cache.match(req, { ignoreSearch: true });
    return Promise.race([net, timeout])
      .then(res => res || cached().then(c => c || net))
      .catch(() => cached().then(c => c || Response.error()));
  });
}

// Fonts never change: use the cache when there is one, otherwise fetch and keep it.
function cacheFirst(req) {
  return caches.open(CACHE).then(cache => cache.match(req).then(hit => hit || fetch(req).then(res => {
    if (res.ok || res.type === 'opaque') cache.put(req, res.clone());
    return res;
  })));
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin === self.location.origin) e.respondWith(networkFirst(req));
  else if (FONT_HOSTS.includes(url.hostname)) e.respondWith(cacheFirst(req).catch(() => Response.error()));
});
