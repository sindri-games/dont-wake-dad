// Keeps what the game is made of on the phone, for a train without a signal,
// and so that nothing has to be fetched twice.
const KEPT = "dont-wake-dad";

// A name that says which version it is of never means anything else.
const lasts = (url) => /\/assets\/[0-9a-f]{16}\/|\?v=/.test(url);

addEventListener("install", () => skipWaiting());
addEventListener("activate", (event) => event.waitUntil(clients.claim()));

// The page says what it has needed. That is kept, itself last, and only then
// is anything from before thrown away: it always is one whole game.
addEventListener("message", (event) => event.waitUntil((async () => {
  const kept = await caches.open(KEPT), needed = event.data;
  for (const url of needed) {
    if (!lasts(url) || !(await kept.match(url))) await kept.add(new Request(url, { cache: lasts(url) ? "force-cache" : "default" }));
  }
  for (const { url } of await kept.keys()) if (!needed.includes(url)) await kept.delete(url);
})()));

addEventListener("fetch", (event) => {
  const { request } = event;
  if (request.method !== "GET" || !request.url.startsWith(registration.scope)) return;
  event.respondWith((async () => {
    const here = await caches.match(request.url);
    if (here && lasts(request.url)) return here;
    try {
      return await fetch(request);
    } catch (error) {
      if (here) return here;
      throw error;
    }
  })());
});
