/* Nur für test.html, läuft vor allem anderen. Eigener Speicher und keine Mitteilungen, damit die echte App nichts davon merkt */
for (const n of ['getItem', 'setItem', 'removeItem']) { const alt = Storage.prototype[n]; Storage.prototype[n] = function (k, ...r) { return alt.call(this, 'test-' + k, ...r); }; }
/* Ersatz für post.js: meldet nichts an, zählt nichts, rührt den Service Worker nicht an */
const Post = { start(neu) { neu(); }, ein: async () => 'nein', aus: async () => {}, frage: () => '', einstellung: () => '', istAn: () => false };
