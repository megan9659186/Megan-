/* 麻醉專師甄審 備考室：離線快取（範圍只限 anesthesia-study*，不影響同一個 repo 的其他工具）
   改版時把 VERSION 加 1，手機就會抓到新版 */
const VERSION = 'anes-study-v11';
const CORE = ['anesthesia-study.html', 'anesthesia-study.webmanifest', 'anesthesia-study-icon-192.png', 'anesthesia-study-icon-512.png', 'anesthesia-study-icon-180.png'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('anes-study-') && k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET') return;
  const font = /fonts\.(googleapis|gstatic)\.com$/.test(u.hostname);
  const mine = u.origin === location.origin && /\/anesthesia-study[^/]*$/.test(u.pathname);
  if (!font && !mine) return;
  if (mine && (e.request.mode === 'navigate' || u.pathname.endsWith('.html'))) {
    /* 頁面：先抓網路的新版，沒網路才用快取 */
    e.respondWith(fetch(e.request).then(r => { const c = r.clone(); caches.open(VERSION).then(x => x.put(e.request, c)); return r; })
      .catch(() => caches.match(e.request, { ignoreSearch: true }).then(r => r || caches.match('anesthesia-study.html'))));
    return;
  }
  /* 圖示、字型：先用快取，背景更新 */
  e.respondWith(caches.match(e.request).then(hit => {
    const net = fetch(e.request).then(r => { if (r.ok || r.type === 'opaque') { const c = r.clone(); caches.open(VERSION).then(x => x.put(e.request, c)); } return r; }).catch(() => hit);
    return hit || net;
  }));
});
