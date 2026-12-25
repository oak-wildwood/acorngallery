// tools/build.py writes this to sw.js of every acorn that isn't an app. If the acorn used to
// be one, visitors' browsers still have its offline worker; they find this file on their next
// visit, and it deletes the offline copy and removes itself. What a visitor saved in the
// acorn (localStorage and the like) stays. For everyone else, nothing ever loads this file.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const key of await caches.keys()) if (key.startsWith('acorn-')) await caches.delete(key);
  await self.registration.unregister();
})()));
