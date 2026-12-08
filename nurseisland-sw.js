/* 護理師考 學習島 Service Worker
   - 只管 nurseisland* 這幾個檔案(scope 限縮),不會影響同一個 repo 的其他工具
   - 題庫頁:網路優先,4 秒沒回應或離線時改用快取 → 有網路永遠拿最新版,沒網路也能開
   - 字型:快取優先
   - 頁面內建的「自動偵測新版」用 cache:'no-store' 發的請求,直接走網路,不經快取
   更新題庫時不需要改這個檔;只有改了 SW 本身的邏輯才要把 VERSION +1 */
const VERSION = 'v1';  // 題庫或頁面更新時不用改；網路優先會自動拿最新版
const CACHE = 'nurseisland-' + VERSION;
const FONT_CACHE = 'nurseisland-fonts';
const PAGE = new URL('./nurseisland.html', self.location).href;
const PRECACHE = [
  './nurseisland.html',
  './nurseisland.webmanifest',
  './nurseisland-bank.json',
  './nurseisland-icon-180.png',
  './nurseisland-icon-192.png',
  './nurseisland-icon-512.png',
  './nurseisland-icon-maskable-512.png'
];

self.addEventListener('install', e => {
  e.waitUntil(
    caches.open(CACHE)
      .then(c => c.addAll(PRECACHE.map(u => new Request(u, { cache: 'reload' }))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys
        .filter(k => k.startsWith('nurseisland-') && k !== CACHE && k !== FONT_CACHE)
        .map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

function networkFirst(req, cacheKey) {
  return caches.open(CACHE).then(cache => {
    const net = fetch(req).then(res => {
      if (res && res.ok) cache.put(cacheKey, res.clone());
      return res;
    });
    const timeout = new Promise(resolve => setTimeout(resolve, 4000));
    const fallback = () => cache.match(cacheKey, { ignoreSearch: true })
      .then(hit => hit || net);
    return Promise.race([net, timeout.then(fallback)])
      .then(res => res || fallback())
      .catch(fallback);
  });
}

function cacheFirst(req) {
  return caches.open(FONT_CACHE).then(cache =>
    cache.match(req).then(hit => hit || fetch(req).then(res => {
      if (res && (res.ok || res.type === 'opaque')) cache.put(req, res.clone());
      return res;
    }))
  );
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;          // HEAD(更新檢查)直接走網路
  if (req.cache === 'no-store') return;      // 自動更新檢查直接走網路
  const url = new URL(req.url);

  if (url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com') {
    e.respondWith(cacheFirst(req));
    return;
  }
  if (url.origin !== self.location.origin) return;

  if (req.mode === 'navigate' || url.href.split('?')[0].split('#')[0] === PAGE) {
    e.respondWith(networkFirst(req, PAGE));
    return;
  }
  if (/\/nurseisland[^/]*$/.test(url.pathname)) {
    const key = url.origin + url.pathname;
    e.respondWith(networkFirst(req, key));
  }
});
