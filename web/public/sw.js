// App-shell cache only. Models and API calls always go to the network (the models are large and versioned).
const CACHE = "ippt-shell-v1";
self.addEventListener("install", (e) => e.waitUntil(caches.open(CACHE).then((c) => c.addAll(["/", "/manifest.webmanifest", "/icon.svg"]))));
self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.pathname.startsWith("/api") || url.pathname.startsWith("/models")) return;
  e.respondWith(fetch(e.request).catch(() => caches.match(e.request)));
});
