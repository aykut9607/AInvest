// Service worker of the installed web app (PWA). It only keeps the app shell (index.html) so that opening the app
// from the home screen without a connection shows the app and its own "cannot reach the server" message instead of
// the browser's offline page. Network first: a new deploy is picked up on the next launch. API calls and the
// hashed /assets files are never touched here (the browser's HTTP cache already handles the assets).
const CACHE = "ainvest-shell-v1";
const SHELL = "/index.html";

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.add(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) => Promise.all(keys.filter((key) => key !== CACHE).map((key) => caches.delete(key))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener("fetch", (event) => {
  // page navigations only (/, /panel, /profil ...): the single-page app answers all of them with index.html
  if (event.request.mode !== "navigate") return;
  // pages the server serves itself (the APK download page) are not the app shell
  if (new URL(event.request.url).pathname.startsWith("/indir")) return;
  event.respondWith(
    fetch(event.request)
      .then((response) => {
        if (response.ok) {
          const copy = response.clone();
          caches.open(CACHE).then((cache) => cache.put(SHELL, copy));
        }
        return response;
      })
      .catch(() => caches.match(SHELL).then((cached) => cached ?? Response.error())),
  );
});
