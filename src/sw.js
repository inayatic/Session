// Offline cache: the app files are stored on first visit; afterwards pages open from
// the network when it is there (cache when offline); other files from the cache, refreshed in the background.
const CACHE = 'session-__VERSION__';
const SHELL = ['/', '/search/', '/manifest.webmanifest', '/icons/icon-192.png', '/icons/icon-512.png', '/icons/apple-touch-icon.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const ours = url.origin === location.origin;
  const fonts = /fonts\.(googleapis|gstatic)\.com$/.test(url.hostname);
  if (!ours && !fonts) return;
  e.respondWith(caches.open(CACHE).then(async c => {
    const hit = await c.match(req, { ignoreSearch: ours });
    const net = fetch(req).then(res => {
      if (res.ok || res.type === 'opaque') c.put(req, res.clone());
      return res;
    }).catch(() => hit || (req.mode === 'navigate' ? c.match('/') : Response.error()));
    // pages: network first, so an update shows on the next open; cache only when offline
    if (req.mode === 'navigate') return net;
    if (hit) { try { e.waitUntil(net); } catch {} return hit; }
    return net;
  }));
});
