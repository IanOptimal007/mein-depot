/* Nur fuer Mitteilungen. Speichert nichts und faengt keine Aufrufe ab, damit die Seite immer aktuell bleibt. */
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('push', e => {
  let n = {}; try { n = e.data.json().notification || {}; } catch {}
  e.waitUntil(Promise.all([
    self.registration.showNotification(n.title || 'Mein Tal', { body: n.body || 'Schau mal vorbei.', lang: 'de', icon: 'icon-192.png', badge: 'icon-192.png', tag: 'mein-tal', data: n.navigate || './' }),
    self.navigator.setAppBadge ? self.navigator.setAppBadge(1).catch(() => {}) : 0
  ]));
});
self.addEventListener('notificationclick', e => {
  e.notification.close(); const u = new URL(e.notification.data || './', self.registration.scope).href;
  if (!u.startsWith(self.registration.scope)) return;
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(c => c[0] ? c[0].focus().then(f => (f || c[0]).postMessage({ ziel: new URL(u).hash })) : self.clients.openWindow(u)));
});
