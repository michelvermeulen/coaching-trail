// Service worker : reçoit les notifications push et ouvre l'analyse au clic.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));

self.addEventListener('push', e => {
  let d = {};
  try { d = e.data ? e.data.json() : {}; } catch { d = { body: e.data && e.data.text() }; }
  const show = self.registration.showNotification(d.title || 'Coach trail', {
    body: d.body || '',
    icon: 'icons/icon-192.png',
    badge: 'icons/badge-96.png',
    tag: d.tag || 'analyse',
    renotify: true,
    data: { url: d.url || './#analyse' }
  });
  const badge = self.navigator.setAppBadge ? self.navigator.setAppBadge(1).catch(() => {}) : Promise.resolve();
  e.waitUntil(Promise.all([show, badge]));
});

self.addEventListener('notificationclick', e => {
  e.notification.close();
  const url = new URL(e.notification.data?.url || './#analyse', self.registration.scope).href;
  e.waitUntil((async () => {
    const list = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
    const c = list.find(w => w.url.startsWith(self.registration.scope));
    if (c) { await c.focus(); c.postMessage({ open: 'analyse' }); return; }
    await self.clients.openWindow(url);
  })());
});
