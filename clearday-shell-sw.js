const VERSION = "8af59bc950396cbd";
const PREFIX = "clearday-pages-9c0e74cb4ad1-";
const CACHE = PREFIX + VERSION;
const OWN = ["/clearday-hk-demo/assets/AssetManifest.bin", "/clearday-hk-demo/assets/AssetManifest.bin.json", "/clearday-hk-demo/assets/FontManifest.json", "/clearday-hk-demo/assets/NOTICES", "/clearday-hk-demo/assets/assets/art/beach.png", "/clearday-hk-demo/assets/assets/art/beach.svg", "/clearday-hk-demo/assets/assets/art/cable.png", "/clearday-hk-demo/assets/assets/art/cable.svg", "/clearday-hk-demo/assets/assets/art/ferry.png", "/clearday-hk-demo/assets/assets/art/ferry.svg", "/clearday-hk-demo/assets/assets/art/food.png", "/clearday-hk-demo/assets/assets/art/food.svg", "/clearday-hk-demo/assets/assets/art/harbour.png", "/clearday-hk-demo/assets/assets/art/harbour.svg", "/clearday-hk-demo/assets/assets/art/hike.png", "/clearday-hk-demo/assets/assets/art/hike.svg", "/clearday-hk-demo/assets/assets/art/market.png", "/clearday-hk-demo/assets/assets/art/market.svg", "/clearday-hk-demo/assets/assets/art/museum.png", "/clearday-hk-demo/assets/assets/art/museum.svg", "/clearday-hk-demo/assets/assets/art/park.png", "/clearday-hk-demo/assets/assets/art/park.svg", "/clearday-hk-demo/assets/assets/art/plus.png", "/clearday-hk-demo/assets/assets/art/plus.svg", "/clearday-hk-demo/assets/assets/art/provenance.md", "/clearday-hk-demo/assets/assets/art/shop.png", "/clearday-hk-demo/assets/assets/art/shop.svg", "/clearday-hk-demo/assets/assets/art/temple.png", "/clearday-hk-demo/assets/assets/art/temple.svg", "/clearday-hk-demo/assets/assets/art/view.png", "/clearday-hk-demo/assets/assets/art/view.svg", "/clearday-hk-demo/assets/assets/brand.png", "/clearday-hk-demo/assets/assets/catalog.json", "/clearday-hk-demo/assets/assets/direct-transit.json", "/clearday-hk-demo/assets/assets/fonts/NotoSansCJKHK-Regular.otf", "/clearday-hk-demo/assets/assets/journeys.gz", "/clearday-hk-demo/assets/assets/offline/NOTICE.txt", "/clearday-hk-demo/assets/assets/offline/manifest.json", "/clearday-hk-demo/assets/assets/offline/road-centerlines.polyline.json.gz", "/clearday-hk-demo/assets/assets/phrases.json", "/clearday-hk-demo/assets/fonts/MaterialIcons-Regular.otf", "/clearday-hk-demo/assets/fonts/fallback/Roboto-Regular.ttf", "/clearday-hk-demo/assets/packages/flutter_map/lib/assets/flutter_map_logo.png", "/clearday-hk-demo/assets/packages/flutter_map/lib/assets/fonts/icons/AttributionLayerInfoIcons.ttf", "/clearday-hk-demo/assets/packages/material_ui/shaders/ink_sparkle.frag", "/clearday-hk-demo/assets/shaders/ink_sparkle.frag", "/clearday-hk-demo/assets/shaders/stretch_effect.frag", "/clearday-hk-demo/canvaskit/canvaskit.js", "/clearday-hk-demo/canvaskit/canvaskit.js.symbols", "/clearday-hk-demo/canvaskit/canvaskit.wasm", "/clearday-hk-demo/canvaskit/chromium/canvaskit.js", "/clearday-hk-demo/canvaskit/chromium/canvaskit.js.symbols", "/clearday-hk-demo/canvaskit/chromium/canvaskit.wasm", "/clearday-hk-demo/canvaskit/skwasm.js", "/clearday-hk-demo/canvaskit/skwasm.js.symbols", "/clearday-hk-demo/canvaskit/skwasm.wasm", "/clearday-hk-demo/canvaskit/skwasm_heavy.js", "/clearday-hk-demo/canvaskit/skwasm_heavy.js.symbols", "/clearday-hk-demo/canvaskit/skwasm_heavy.wasm", "/clearday-hk-demo/canvaskit/webparagraph/canvaskit.js", "/clearday-hk-demo/canvaskit/webparagraph/canvaskit.js.symbols", "/clearday-hk-demo/canvaskit/webparagraph/canvaskit.wasm", "/clearday-hk-demo/canvaskit/wimp.js", "/clearday-hk-demo/canvaskit/wimp.js.symbols", "/clearday-hk-demo/canvaskit/wimp.wasm", "/clearday-hk-demo/favicon.png", "/clearday-hk-demo/flutter.js", "/clearday-hk-demo/flutter.js.map", "/clearday-hk-demo/flutter_bootstrap.js", "/clearday-hk-demo/icons/Icon-192.png", "/clearday-hk-demo/icons/Icon-512.png", "/clearday-hk-demo/icons/Icon-maskable-192.png", "/clearday-hk-demo/icons/Icon-maskable-512.png", "/clearday-hk-demo/icons/clearday-original.png", "/clearday-hk-demo/index.html", "/clearday-hk-demo/main.dart.js", "/clearday-hk-demo/manifest.json", "/clearday-hk-demo/manus-routes.json", "/clearday-hk-demo/version.json", "/clearday-hk-demo/"];
self.addEventListener('install', event => event.waitUntil((async () => {
  const cache = await caches.open(CACHE);
  try {
    // Bypass the browser's HTTP cache when creating a new build snapshot.
    await cache.addAll(OWN.map(path => new Request(path, {cache: 'reload'})));
  } catch (error) {
    await caches.delete(CACHE);
    throw error;
  }
  await self.skipWaiting();
})()));
self.addEventListener('activate', event => event.waitUntil((async () => {
  for (const name of await caches.keys()) if (name.startsWith(PREFIX) && name !== CACHE) await caches.delete(name);
  await self.clients.claim();
})()));
self.addEventListener('fetch', event => {
  const {request} = event;
  const url = new URL(request.url);
  const key = request.mode === 'navigate' && url.pathname === new URL(self.registration.scope).pathname
      ? url.pathname + 'index.html' : url.pathname;
  if (request.method !== 'GET' || url.origin !== self.location.origin || !OWN.includes(key)) return;
  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    // The entry HTML and executable assets must come from one build.
    return await cache.match(key) || await fetch(request);
  })());
});
