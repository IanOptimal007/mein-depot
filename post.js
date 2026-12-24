/* Mitteilungen: anmelden, abmelden, Anmeldung verschluesselt abgeben. Gesendet wird mit werkzeug/melden.py */
const Post = (() => {
  const VAPID = 'BHhPTCdvtyg0HCnvpQ1XuLcvYiurhAct3mkzgj_T-GwGpI2tmCeUCGuZI9e9KCab68ALidz5yqppyPrcqQSc7g8', BOX = 'BOUbTyil92886PycWol0ZkZqPEVCOqgFOWvVRWT4FKS2FxLrr6JI30RoHlly1xKxG6tdnS21REYHpcLqwhNc5tY', KANAELE = ['https://ntfy.adminforge.de', 'https://ntfy.hostux.net'].map(x => x + '/meintal-post-7c19e2f4b8a6');
  const b64 = b => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  const un = s => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0));
  const alsApp = () => navigator.standalone === true || matchMedia('(display-mode: standalone)').matches;
  const kann = () => 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window && !!crypto.subtle;
  const apfel = /iPhone|iPad|iPod/.test(navigator.userAgent);
  let an = false, fertig = false;
  const reg = () => navigator.serviceWorker.register('sw.js').then(() => navigator.serviceWorker.ready);
  async function abgeben(sub) {
    const e = new TextEncoder(), text = JSON.stringify(sub.toJSON()), id = [...new Uint8Array(await crypto.subtle.digest('SHA-256', e.encode(sub.endpoint)))].map(x => x.toString(16).padStart(2, '0')).join('');
    const da = await fetch('mitteilungen/geraete.json', { cache: 'no-cache' }).then(r => r.ok ? r.json() : []).catch(() => []);
    if (da.some(x => x.id === id)) return;
    const ich = await crypto.subtle.generateKey({ name: 'ECDH', namedCurve: 'P-256' }, false, ['deriveBits']), box = await crypto.subtle.importKey('raw', un(BOX), { name: 'ECDH', namedCurve: 'P-256' }, false, []);
    const roh = await crypto.subtle.importKey('raw', await crypto.subtle.deriveBits({ name: 'ECDH', public: box }, ich.privateKey, 256), 'HKDF', false, ['deriveKey']);
    const aes = await crypto.subtle.deriveKey({ name: 'HKDF', hash: 'SHA-256', salt: e.encode('mein-tal'), info: e.encode('geraet') }, roh, { name: 'AES-GCM', length: 256 }, false, ['encrypt']);
    const n = crypto.getRandomValues(new Uint8Array(12)), c = await crypto.subtle.encrypt({ name: 'AES-GCM', iv: n }, aes, e.encode(text));
    const post = JSON.stringify({ id, k: b64(await crypto.subtle.exportKey('raw', ich.publicKey)), n: b64(n), c: b64(c) });
    for (const kanal of KANAELE) try { if ((await fetch(kanal, { method: 'POST', body: post })).ok) return; } catch {}
    throw new Error('Anmeldung nicht abgegeben');
  }
  async function ein() {
    if (await Notification.requestPermission() !== 'granted') return 'nein';       // muss direkt nach dem Antippen kommen
    const r = await reg(), s = await r.pushManager.getSubscription() || await r.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: un(VAPID) });
    await abgeben(s); an = true; return 'ja';
  }
  async function aus() { const s = await (await reg()).pushManager.getSubscription(); await s?.unsubscribe(); an = false; }
  async function start(neu) {
    navigator.clearAppBadge?.().catch(() => {});
    if (kann() && Notification.permission === 'granted') try { const s = await (await reg()).pushManager.getSubscription(); an = !!s; if (s) await abgeben(s); } catch {}
    fertig = true; neu();
  }
  navigator.serviceWorker?.addEventListener('message', e => { if (/^#[\w-]+$/.test(e.data?.ziel || '')) location.hash = e.data.ziel; });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) navigator.clearAppBadge?.().catch(() => {}); });
  /* Frage auf der Startseite: nur in der gespeicherten App, nur bis sie geantwortet hat */
  const frage = weg => fertig && kann() && alsApp() && !an && Notification.permission === 'default' && !weg
    ? '<section class="bescheid" aria-label="Mitteilungen"><h3>Soll ich dir Bescheid sagen?</h3><p>Nur wenn etwas Wichtiges ist oder ein neuer Brief vor der Tür liegt. Höchstens einmal am Tag, morgens.</p><div><button type="button" data-post="ein" class="ja">Ja, gern</button><button type="button" data-post="nein">Nein, danke</button></div></section>' : '';
  const einstellung = () => {
    const kopf = '<div class="begriffe bescheid"><h2>Mitteilungen</h2>';
    if (kann() && (alsApp() || !apfel)) {
      if (Notification.permission === 'denied') return kopf + '<p>Mitteilungen sind in den Einstellungen deines Geräts ausgeschaltet. Dort kannst du sie bei „Mein Tal“ wieder erlauben.</p></div>';
      return kopf + `<label class="schalter"><span>Bescheid sagen, wenn etwas Wichtiges ist</span><input type="checkbox" role="switch" data-post="schalter" ${an ? 'checked' : ''}></label><p>Höchstens einmal am Tag, morgens.</p></div>`;
    }
    return apfel ? kopf + '<p>Speichere „Mein Tal“ zuerst auf dem Home-Bildschirm und öffne es dort. Dann kannst du hier Mitteilungen einschalten.</p></div>' : '';
  };
  return { start, ein, aus, frage, einstellung, istAn: () => an };
})();
