/* 스카이엉클 방제 일지 — 오프라인 셸
   화면(index.html)은 항상 새 것을 먼저 받고, 안 되면 저장해 둔 것을 쓴다.
   확인서 엑셀 양식·아이콘은 거의 안 바뀌므로 저장해 두고 바로 쓴다. */
const VER = 'spray-v1';
const SHELL = ['./', './index.html', './manifest.webmanifest', './assets/icon-192.png', './assets/icon-512.png'];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(VER).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== VER).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;   // 파이어베이스·CDN은 손대지 않는다

  const isPage = req.mode === 'navigate' || /\/$|index\.html$/.test(url.pathname);
  if (isPage) {
    e.respondWith(
      fetch(req).then(res => {
        const copy = res.clone();
        caches.open(VER).then(c => c.put(req, copy)).catch(() => {});
        return res;
      }).catch(() => caches.match(req).then(r => r || caches.match('./index.html')))
    );
    return;
  }

  e.respondWith(
    caches.match(req).then(hit => hit || fetch(req).then(res => {
      const copy = res.clone();
      caches.open(VER).then(c => c.put(req, copy)).catch(() => {});
      return res;
    }))
  );
});
