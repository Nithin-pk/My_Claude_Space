// Runs in the background on the visitor's device. It saves the whole guide, so the app opens
// at once and works without internet. A new version of the app has a new version number here,
// which makes the browser save everything again and delete the old copy.
const { version, home, fallback, pages, files, names } = {{ settings|tojson }};
const CACHE = `gym-form-guide-${version}`;
const ON_YOUR_COMPUTER = ["localhost", "127.0.0.1"].includes(location.hostname);

self.addEventListener("install", (event) => {
  event.waitUntil(saveEverything().then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(deleteOldCopies().then(() => self.clients.claim()));
});

async function saveEverything() {
  const cache = await caches.open(CACHE);
  const waiting = [home, fallback, ...files, ...Object.values(pages)];
  // A few at a time, so a small server isn't flooded.
  while (waiting.length) {
    const batch = waiting.splice(0, 6).map((url) => new Request(url, { cache: "reload" }));
    await cache.addAll(batch);
  }
}

async function deleteOldCopies() {
  const old = (await caches.keys()).filter((name) => name.startsWith("gym-form-guide-") && name !== CACHE);
  await Promise.all(old.map((name) => caches.delete(name)));
}

// The same clean-up as normalize() in exercises.py.
function normalize(text) {
  return text.toLowerCase().replace(/['’]/g, "").replace(/[^a-z0-9]+/g, " ").trim();
}

// The saved address for a request, or null if it isn't part of the saved guide.
function savedAddress(url) {
  if (files.includes(url.pathname)) return url.pathname;
  if (url.pathname !== home) return null;
  const search = (url.searchParams.get("exercise") ?? "").trim();
  if (!search) return home;
  const id = Object.hasOwn(names, normalize(search)) ? names[normalize(search)] : null;
  return id && (pages[`${id}/${url.searchParams.get("workout")}`] ?? pages[id]);
}

async function respond(request, address) {
  const cache = await caches.open(CACHE);
  const saved = address && (await cache.match(address));
  // While developing, show the latest files and use the saved copy only when the server is off.
  if (saved && !ON_YOUR_COMPUTER) return saved;
  try {
    return await fetch(request);
  } catch (error) {
    if (saved) return saved;
    if (request.mode === "navigate") return cache.match(fallback);
    throw error;
  }
}

self.addEventListener("fetch", (event) => {
  const url = new URL(event.request.url);
  if (event.request.method !== "GET" || url.origin !== location.origin) return;
  const address = savedAddress(url);
  if (address || event.request.mode === "navigate") event.respondWith(respond(event.request, address));
});
