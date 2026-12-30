// Praca bez internetu (zadanie W). Zasięg: tylko folder narzędzia.
// Z siecią zawsze świeża wersja (i zapis w pamięci), bez sieci – ostatnia zapisana.
const PAMIEC = 'ireal-transpose-5d60eec5';
const PLIKI = ['./', 'ikona-180.png'];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(PAMIEC).then((c) => c.addAll(PLIKI)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys()
    .then((k) => Promise.all(k.filter((n) => n.startsWith('ireal-transpose-') && n !== PAMIEC).map((n) => caches.delete(n))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  const klucz = req.mode === 'navigate' ? './' : req;
  e.respondWith((async () => {
    const c = await caches.open(PAMIEC);
    try {
      const r = await fetch(req);
      if (r.ok) c.put(klucz, r.clone());
      return r;
    } catch {
      return (await c.match(klucz, { ignoreSearch: true })) ?? Response.error();
    }
  })());
});
