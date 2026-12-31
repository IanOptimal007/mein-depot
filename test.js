/* Nur für test.html: Schleier hinter der Uhr und Umschalter */
{
  const w = document.documentElement, $ = id => document.getElementById(id);
  const alsApp = () => navigator.standalone === true || matchMedia('(display-mode: standalone),(display-mode: fullscreen)').matches;
  const oben = () => parseFloat(getComputedStyle($('schleier')).height) || 0;
  /* Manche iOS-Fassungen melden 0, obwohl die Seite bis unter die Uhr reicht. Dann gilt ein fester Wert */
  function hoehe() {
    w.style.removeProperty('--uhr');
    if (navigator.standalone === true && innerHeight > innerWidth && oben() < 1 && screen.height >= 812 && innerHeight >= screen.height - 1) w.style.setProperty('--uhr', '59px');
    messen();
  }
  /* Ganz oben steht das Bild frei, danach deckt der Himmel zu: Sonst läge die weiße Uhr auf weißem Grund */
  let wartet = false;
  function decke() {
    wartet = false; const d = $('detail'), s = !d.hidden && !w.classList.contains('voll') ? d.scrollTop : scrollY;
    w.style.setProperty('--deckt', Math.max(0, Math.min(1, (s - 8) / 60)).toFixed(3));
  }
  const bald = () => { if (!wartet) { wartet = true; requestAnimationFrame(decke); } };
  addEventListener('scroll', bald, { passive: true, capture: true }); addEventListener('hashchange', () => setTimeout(bald, 60));
  new MutationObserver(bald).observe($('detail'), { attributes: true, attributeFilter: ['hidden'] });
  function weg(n) {
    w.classList.toggle('weg2', n === 2); try { localStorage.setItem('weg', n); } catch {}
    document.querySelectorAll('#probe button').forEach(b => b.setAttribute('aria-pressed', +b.dataset.weg === n));
  }
  function messen() {
    $('werte').textContent = `App: ${alsApp() ? 'ja' : 'nein'} · Uhr ${oben()} · Fenster ${innerWidth} x ${innerHeight} · Bildschirm ${screen.width} x ${screen.height}`;
  }
  $('probe').innerHTML = `<summary>Test</summary><div><p>${alsApp() ? 'Ist oben hinter der Uhr noch ein Balken? Probier beide Wege, auch beim Scrollen.' : 'Tippe auf Teilen, dann „Zum Home-Bildschirm“. Öffne „Tal Test“ von dort.'}</p>${alsApp() ? '<button type="button" data-weg="1">Weg 1: Bild bis oben</button><button type="button" data-weg="2">Weg 2: Himmelsfarbe</button>' : ''}<small id="werte"></small></div>`;
  $('probe').addEventListener('click', e => { const b = e.target.closest('[data-weg]'); if (b) weg(+b.dataset.weg); });
  if (!alsApp()) $('probe').open = true;
  $('probe').addEventListener('toggle', messen);
  let n = 1; try { n = +localStorage.getItem('weg') || 1; } catch {} weg(n);
  for (const e of ['resize', 'pageshow', 'orientationchange']) addEventListener(e, () => setTimeout(hoehe, 100));
  document.addEventListener('visibilitychange', () => { if (!document.hidden) setTimeout(hoehe, 100); });
  hoehe(); decke();
}
