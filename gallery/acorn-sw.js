// The offline worker of an acorn that is an app ("pwa": true in its acorn.json).
// tools/build.py writes it to that acorn's sw.js and fills in the two values below.
// It keeps a copy of the acorn's own files, and of its Google Fonts, on the visitor's
// device. Online, the network always wins, so a deploy shows up on the next open.
// It never sees or sends what a visitor enters.
const VERSION = {{VERSION}};  // changes with any file, so every deploy that changes the acorn refreshes the copy
const FILES = {{FILES}};
const CACHE = 'acorn-app-' + VERSION, FONTS = 'acorn-fonts';
const FONT_HOSTS = ['fonts.googleapis.com', 'fonts.gstatic.com'];
const PATIENCE_MS = 4000;  // on a connection this slow, show the copy instead

self.addEventListener('install', e => e.waitUntil((async () => {
  const cache = await caches.open(CACHE);
  await cache.addAll(FILES.map(f => new Request(f, {cache: 'reload'})));
  await self.skipWaiting();
})()));

self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const key of await caches.keys()) if (key !== CACHE && key !== FONTS) await caches.delete(key);
  await self.clients.claim();
})()));

async function networkFirst(request, saved) {
  const network = fetch(request);
  network.catch(() => {});  // handled below; this keeps a late failure out of the console
  if (!saved) return network;
  const slow = new Promise(done => setTimeout(done, PATIENCE_MS, saved));
  return Promise.race([network, slow]).catch(() => saved);
}

async function font(request) {
  const cache = await caches.open(FONTS), saved = await cache.match(request.url);
  if (saved) return saved;
  const res = await fetch(request.url, {mode: 'cors', credentials: 'omit', referrerPolicy: 'no-referrer'});
  if (res.ok) await cache.put(request.url, res.clone());
  return res;
}

self.addEventListener('fetch', e => {
  const {request} = e, url = new URL(request.url);
  if (request.method !== 'GET') return;
  if (FONT_HOSTS.includes(url.hostname)) { e.respondWith(font(request)); return; }
  if (url.origin !== location.origin) return;
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    // The acorn is one page, so opening any of its addresses offline shows that page.
    const saved = await cache.match(request.mode === 'navigate' ? './' : request, {ignoreSearch: true});
    return networkFirst(request, saved);
  })());
});
