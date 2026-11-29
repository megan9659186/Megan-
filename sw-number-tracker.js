// number-tracker.html（號碼班追蹤）專用 Service Worker
// 作用範圍只限 ./number-tracker.html，不會影響同一個 repo 裡其他人的班表或刷題 App。
// 策略：
//  - 班表頁面：網路優先。有網路就抓 GitHub 最新版（你上傳新版後，下次打開就更新）；
//    沒網路或訊號太差（超過 4 秒）就用上次存下來的版本，開刀房、地下室也打得開。
//  - 字型、圖示、Excel 讀取元件（xlsx）：快取優先，存一次之後離線也有。
// 只會清掉自己（number-tracker-）的舊快取，不碰其他 App 的快取。
// 這支檔案平常不用改；只有改了快取策略才需要把 VERSION 往上加。

const VERSION = 'v1';
const CACHE = 'number-tracker-' + VERSION;
const PAGE = new URL('./number-tracker.html', self.registration.scope).href;
const ASSETS = [
  './number-tracker-icon.png',
  './number-tracker.webmanifest',
  './number-tracker-icon-192.png',
  './number-tracker-icon-512.png'
];

self.addEventListener('install', function (e) {
  self.skipWaiting();
  e.waitUntil((async function () {
    const cache = await caches.open(CACHE);
    try {
      const res = await fetch(PAGE, { cache: 'no-cache' });
      if (res.ok) await cache.put(PAGE, res);
    } catch (err) {}
    // 圖示抓不到也不影響安裝
    await Promise.all(ASSETS.map(function (u) {
      return cache.add(new URL(u, PAGE).href).catch(function () {});
    }));
  })());
});

self.addEventListener('activate', function (e) {
  e.waitUntil((async function () {
    const keys = await caches.keys();
    await Promise.all(keys
      .filter(function (k) { return k.indexOf('number-tracker-') === 0 && k !== CACHE; })
      .map(function (k) { return caches.delete(k); }));
    await self.clients.claim();
  })());
});

function isPage(req) {
  if (req.mode === 'navigate') return true;
  const u = new URL(req.url);
  return u.origin === self.location.origin && /\/number-tracker\.html$/.test(u.pathname);
}

async function pageNetworkFirst(req) {
  const cache = await caches.open(CACHE);
  const net = fetch(PAGE, { cache: 'no-cache' }).then(function (res) {
    if (res.ok) cache.put(PAGE, res.clone());
    return res;
  });
  const cached = await cache.match(PAGE);
  if (!cached) {
    try { return await net; } catch (err) { return Response.error(); }
  }
  // 有舊版可用：最多等網路 4 秒，太慢就先用舊版（新版會在背景存好，下次打開生效）
  const timeout = new Promise(function (resolve) { setTimeout(function () { resolve(null); }, 4000); });
  try {
    const res = await Promise.race([net, timeout]);
    if (res && res.ok) return res;
  } catch (err) {}
  net.catch(function () {});
  return cached;
}

async function assetCacheFirst(req) {
  const cache = await caches.open(CACHE);
  const hit = await cache.match(req);
  if (hit) return hit;
  try {
    const res = await fetch(req);
    if (res.ok || res.type === 'opaque') cache.put(req, res.clone());
    return res;
  } catch (err) {
    return Response.error();
  }
}

self.addEventListener('fetch', function (e) {
  const req = e.request;
  if (req.method !== 'GET') return;
  const u = new URL(req.url);
  if (isPage(req)) { e.respondWith(pageNetworkFirst(req)); return; }
  const isFont = u.hostname === 'fonts.googleapis.com' || u.hostname === 'fonts.gstatic.com' || u.hostname === 'cdnjs.cloudflare.com';
  const isOwnAsset = u.origin === self.location.origin && /\.(png|webmanifest)$/.test(u.pathname);
  if (isFont || isOwnAsset) e.respondWith(assetCacheFirst(req));
});
