// Service worker لمكتب أمل يحيى — نسخة الكاش تُحدَّث عند كل بناء.
const VERSION = '20261219-id1';
const CACHE = 'amal-' + VERSION;
const OFFLINE = 'offline.html';
const CORE = [
  './',
  'index.html',
  'offline.html',
  'requests.html',
  'sections.html',
  'manifest.webmanifest',
  'assets/site.css',
  'assets/ebooks.css',
  'assets/site.js',
  'assets/templates-identity.css',
  'assets/templates-identity.js',
  'assets/app.js',
  'assets/ads.js',
  'assets/fonts/fonts.css',
  'assets/img/favicon.svg',
  'assets/img/icons/icon-192.png',
  'assets/img/icons/icon-512.png'
];
const PAGES = [
  "./",
  "about.html",
  "team.html",
  "services.html",
  "service-family.html",
  "service-divorce.html",
  "service-nafaqa.html",
  "service-custody.html",
  "service-inheritance.html",
  "service-criminal.html",
  "service-civil.html",
  "service-commercial.html",
  "service-companies.html",
  "service-labor.html",
  "service-contracts.html",
  "service-realestate.html",
  "service-administrative.html",
  "service-execution.html",
  "service-grievances.html",
  "drafting.html",
  "consultation.html",
  "library.html",
  "ebooks.html",
  "templates.html",
  "tpl-print.html",
  "tpl-editor.html",
  "products.html",
  "videos.html",
  "minute.html",
  "poster-khula.html",
  "power.html",
  "booking.html",
  "contact.html",
  "requests.html",
  "sections.html",
  "privacy.html",
  "terms.html",
  "offline.html",
  "login.html",
  "account.html",
  "admin.html"
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    (async () => {
      const cache = await caches.open(CACHE);
      const all = [...new Set([...CORE, ...PAGES])];
      await Promise.all(
        all.map((url) => cache.add(new Request(url, { cache: 'reload' })).catch(() => {}))
      );
      await self.skipWaiting();
    })()
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    (async () => {
      const keys = await caches.keys();
      await Promise.all(keys.filter((k) => k.startsWith('amal-') && k !== CACHE).map((k) => caches.delete(k)));
      await self.clients.claim();
    })()
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // الفيديو مش بيتخزن في الكاش: بيتحمّل من الشبكة مباشرة (range requests) عشان الكاش مايتقلش.
  if (url.pathname.startsWith('/assets/videos/') || req.destination === 'video' || req.headers.get('range')) {
    return;
  }

  if (req.mode === 'navigate') {
    event.respondWith(
      (async () => {
        try {
          const fresh = await fetch(req);
          const cache = await caches.open(CACHE);
          cache.put(req, fresh.clone());
          return fresh;
        } catch (e) {
          const cache = await caches.open(CACHE);
          const hit = (await cache.match(req)) || (await cache.match(url.pathname.replace(/^\//, ''))) || (await cache.match('index.html'));
          return hit || (await cache.match(OFFLINE)) || new Response('لا يوجد اتصال', { status: 503, headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
        }
      })()
    );
    return;
  }

  event.respondWith(
    (async () => {
      const cache = await caches.open(CACHE);
      // الروابط بتيجي بـ?v=... والكاش متخزن من غير الـquery، فالمطابقة بتتجاهل الـquery.
      const key = new URL(req.url);
      key.search = '';
      const hit = (await cache.match(key.href)) || (await cache.match(req, { ignoreSearch: true }));
      if (hit) {
        fetch(req)
          .then((fresh) => (fresh && fresh.ok ? cache.put(key.href, fresh.clone()) : null))
          .catch(() => {});
        return hit;
      }
      try {
        const fresh = await fetch(req);
        if (fresh && fresh.ok) cache.put(key.href, fresh.clone());
        return fresh;
      } catch (e) {
        // ملف مش موجود في الكاش والنت واقع: بنرجع رد فاضي بالنوع الصح،
        // ومبنرجعش صفحة offline.html مكان CSS أو صورة (ده اللي كان بيسيب الصفحة بدون تنسيق).
        return new Response('', { status: 504, statusText: 'Offline' });
      }
    })()
  );
});

self.addEventListener('message', (event) => {
  if (event.data === 'skip-waiting') self.skipWaiting();
});
