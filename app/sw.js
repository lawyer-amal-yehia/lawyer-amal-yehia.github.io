// Service worker لتطبيق «حقّك» — نطاقه /app/ فقط، ولا يلمس صفحات الموقع
const VERSION = 'haqqak-v5';
const CACHE = VERSION;
const CORE = [
  './',
  'index.html',
  'app.css?v=5',
  'app.js?v=5',
  'views-library.js?v=5',
  'views-tools.js?v=5',
  'data.js?v=5',
  'law.js?v=5',
  'manifest.webmanifest',
  'icons/icon-192.png',
  'icons/icon-512.png'
];
const EXTRA = [
  '../assets/fonts/fonts.css',
  '../assets/fonts/J7aRnpd8CGxBHpUrtLMA7w.woff2',
  '../assets/fonts/SLXVc1nY6HkvangtZmpQdkhzfH5lkSscQyyS4J0.woff2',
  '../assets/fonts/SLXVc1nY6HkvangtZmpQdkhzfH5lkSscRiyS.woff2',
  '../assets/fonts/SLXVc1nY6HkvangtZmpQdkhzfH5lkSscSCyS4J0.woff2'
];

let warming = false;
// يعيد بناء الكاش لو اتمسح (مثلاً عامل الخدمة بتاع الموقع الأساسي نضّف الكاشات)
async function warm(force) {
  if (warming) return;
  warming = true;
  try {
    const c = await caches.open(CACHE);
    const have = await c.keys();
    if (force || !have.length) {
      await c.addAll(CORE.map((u) => new Request(u, { cache: 'reload' }))).catch(() => {});
      await Promise.all(EXTRA.map((u) => c.add(u).catch(() => {})));
    }
  } catch (err) {} finally { warming = false; }
}

self.addEventListener('install', (e) => {
  e.waitUntil((async () => {
    await warm(true);
    self.skipWaiting();
  })());
});

self.addEventListener('activate', (e) => {
  e.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter((k) => k.startsWith('haqqak-') && k !== CACHE).map((k) => caches.delete(k)));
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // طلبات التنقل: شبكة أولًا، ولو مفيش إنترنت نرجّع الواجهة المحفوظة
  if (req.mode === 'navigate') {
    e.respondWith((async () => {
      try {
        const fresh = await fetch(req);
        const c = await caches.open(CACHE);
        c.put('index.html', fresh.clone());
        return fresh;
      } catch (err) {
        const c = await caches.open(CACHE);
        let hit = (await c.match('index.html')) || (await c.match('./'));
        if (!hit) { await warm(true); hit = (await c.match('index.html')) || (await c.match('./')); }
        return hit || Response.error();
      }
    })());
    return;
  }

  // الملفات: من الكاش فورًا مع تحديث في الخلفية
  e.respondWith((async () => {
    const c = await caches.open(CACHE);
    const hit = await c.match(req, { ignoreSearch: false });
    const net = fetch(req).then((res) => {
      if (res && res.ok) c.put(req, res.clone());
      return res;
    }).catch(() => null);
    const res = hit || (await net);
    if (res) return res;
    await warm(true);
    return (await c.match(req, { ignoreSearch: false })) || Response.error();
  })());
});
