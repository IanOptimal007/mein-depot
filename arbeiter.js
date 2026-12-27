/* Zwei Arbeiter im Tal: Einer hackt Holz, einer zimmert an einer Holzwand. Nachts ist Feierabend.
   Die Bilder kommen aus dem Zweig werkstatt (arbeiter.py) und enthalten Schatten und Licht der Tageszeit schon.
   Arbeiter.start({canvas, ordner, stimmung, breit, plan, still}) / stop()
   plan kommt aus landschaften.json (ausbau.arbeiter): je Figur Lage im Bild, Raster und Dauer jedes Bildes in ms.
   Ein Ablauf ist: mehrmals "schlag" (Bilder von 0 bis schlag), dann "rest" (ab rest bis zum Ende). */
const Arbeiter = (() => {
  const R = Math.random; let o = {}, c, g, b, h, vor, an = false, letzte = 0, schluessel = '', leute = [], pause = 0;
  const lade = s => new Promise(ok => { const i = new Image(); i.onload = () => i.decode().then(() => ok(i), () => ok(i)); i.onerror = () => ok(null); i.src = s; });
  function hole() {                                              // Bilder zur Tageszeit laden, erst dann tauschen
    const k = `${o.ordner}/${o.stimmung}`; if (k === schluessel) return; schluessel = k; leute = []; leer();
    for (const [name, p] of Object.entries(o.plan || {})) if (p.stimmungen.includes(o.stimmung)) lade(`${o.ordner}/arbeiter/${name}-${o.stimmung}.webp`).then(i => {
      if (!i || schluessel !== k) return;
      leute.push({ p, i, n: 0, t: R() * 400, runden: 1 + R() * p.runden[1] | 0, da: o.still ? 1 : 0, art: 's' }); if (!an) male(0);
    });
  }
  function weiter(l, dt) {
    const p = l.p; l.t -= dt; let halt = 0;
    while (l.t <= 0 && halt++ < 8) {
      l.n++;
      if (l.art === 's' && l.n >= (l.runden > 0 ? p.schlag : p.bis)) { if (l.runden-- > 0) l.n = 0; else { l.art = 'r'; l.n = p.rest; } }
      else if (l.art === 'r' && l.n >= p.ms.length) { l.art = 's'; l.n = 0; l.runden = p.runden[0] + R() * (p.runden[1] - p.runden[0] + 1) | 0; }
      l.t += p.ms[l.n] * (l.n === 0 ? .6 + R() * .9 : 1);
    }
  }
  function leer() { if (g) g.clearRect(-vor * b, 0, c.clientWidth, h); }
  function male(dt) {
    leer();
    for (const l of leute) {
      if (dt) { weiter(l, dt); l.da = Math.min(1, l.da + dt / 700); }
      const [x, y, w, z] = l.p.lage, [sp, bw, bh] = l.p.raster; g.globalAlpha = l.da;
      g.drawImage(l.i, l.n % sp * bw, Math.floor(l.n / sp) * bh, bw, bh, x * b, y * h, w * b, z * h);
    }
    g.globalAlpha = 1;
  }
  function lauf(t) { if (!an) return; requestAnimationFrame(lauf); if (t - letzte < 15) return; const dt = letzte ? Math.min(t - letzte, 100) : 0; letzte = t; male(dt); }
  function mass() {
    const p = Math.min(devicePixelRatio || 1, o.breit ? 2 : 3), W = c.clientWidth; h = c.clientHeight; b = o.breit ? W / 2.55 : W; vor = o.breit ? .8 : 0;
    const w = Math.round(W * p), z = Math.round(h * p); if (c.width !== w || c.height !== z) { c.width = w; c.height = z; }
    g = c.getContext('2d'); g.setTransform(p, 0, 0, p, vor * b * p, 0); g.imageSmoothingQuality = 'high'; if (!an) male(0);
  }
  return {
    start(opt) { o = opt; c = opt.canvas; mass(); hole(); if (o.still) { an = false; leute.forEach(l => { l.n = 0; l.da = 1; }); male(0); } else if (!an) { an = true; letzte = 0; requestAnimationFrame(lauf); } },
    stop() { an = false; }, weg() { an = false; schluessel = ''; leute = []; if (c) leer(); }, mass: () => c && mass(),
    zeig(n) { an = false; leute.forEach(l => { l.n = Math.min(n, l.p.ms.length - 1); l.da = 1; }); male(0); }, da: () => leute.length
  };
})();
