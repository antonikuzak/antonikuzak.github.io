// Service worker strony (10.12.2026): strona działa jak aplikacja i bez internetu.
// - strona i cwiczenia.json: najpierw sieć (zawsze aktualne), bez sieci – ostatnia zapisana wersja;
// - czcionki, okładki, ikony: z pamięci, w tle odświeżane;
// - pobrane PDF-y, podkłady i pliki iReala: zapisane przy pobraniu, potem dostępne bez internetu;
// - filmy .mp4 i inne strony (GoatCounter, Stripe, Instagram) – bez zmian, prosto z sieci.
const WERSJA = "v1";
const STRONA = `strona-${WERSJA}`, PLIKI = `pliki-${WERSJA}`;

self.addEventListener("install", e => {
  e.waitUntil(caches.open(STRONA).then(c => c.addAll(["./", "cwiczenia.json"])).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(caches.keys()
    .then(k => Promise.all(k.filter(n => n !== STRONA && n !== PLIKI).map(n => caches.delete(n))))
    .then(() => self.clients.claim()));
});

const najpierwSiec = async req => {
  const c = await caches.open(STRONA);
  try {
    const r = await fetch(req);
    if (r.ok) c.put(req, r.clone());
    return r;
  } catch (err) {
    return (await c.match(req, { ignoreSearch: true })) || (req.mode === "navigate" && await c.match("./")) || Response.error();
  }
};

const zPamieci = async req => {
  const c = await caches.open(PLIKI);
  const z = await c.match(req, { ignoreSearch: true });
  const siec = fetch(req).then(r => { if (r.ok && r.status === 200) c.put(req, r.clone()); return r; }).catch(() => null);
  return z || (await siec) || Response.error();
};

self.addEventListener("fetch", e => {
  const req = e.request, u = new URL(req.url);
  if (req.method !== "GET" || u.origin !== location.origin) return;
  if (/\.mp4$/i.test(u.pathname) || req.headers.has("range")) return;
  if (req.mode === "navigate" || u.pathname.endsWith("/cwiczenia.json")) return e.respondWith(najpierwSiec(req));
  if (/\.(woff2|jpe?g|png|webp|svg|pdf|m4a|mp3|html|webmanifest)$/i.test(u.pathname)) return e.respondWith(zPamieci(req));
});
