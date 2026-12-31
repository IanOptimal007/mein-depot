{
const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const still = matchMedia('(prefers-reduced-motion: reduce)');
/* Breites Fenster (MacBook): Landschaft über den ganzen Bildschirm, Inhalte als Karte rechts */
const breitMq = matchMedia('(min-width:960px) and (min-height:540px)');
const breit = () => breitMq.matches;
const klasseBreit = () => document.documentElement.classList.toggle('breit', breit());
klasseBreit();
const TABS = ['heute', 'termine', 'anlagen', 'wissen'];
const MONATE = ['Januar','Februar','März','April','Mai','Juni','Juli','August','September','Oktober','November','Dezember'];
const WOCHENTAGE = ['Sonntag','Montag','Dienstag','Mittwoch','Donnerstag','Freitag','Samstag'];
let D, L, F, B, Beob, tab = 'heute', offen = null, blatt = false, ausApp = false, vorschau = null, vorschauTag = null;
const merke = {};                       // Scrollposition je Bereich

/* ---------- Gemerktes: nur auf diesem Handy. Geht das nicht, gilt es bis zum Schließen ---------- */
const Speicher = {
  notiz: {}, dauerhaft: true,
  lies(k) { try { return JSON.parse(localStorage.getItem('depot-' + k)) ?? this.notiz[k]; } catch { this.dauerhaft = false; return this.notiz[k]; } },
  merke(k, w) { this.notiz[k] = w; try { localStorage.setItem('depot-' + k, JSON.stringify(w)); } catch { this.dauerhaft = false; } }
};

/* ---------- Datum ---------- */
const tag = s => { const [j, m, t] = s.split('-').map(Number); return new Date(j, m - 1, t); };
const heute = () => { const d = new Date(); return new Date(d.getFullYear(), d.getMonth(), d.getDate()); };
const abstand = s => Math.round((tag(s) - heute()) / 864e5);
const datum = s => { const d = tag(s); return `${d.getDate()}. ${MONATE[d.getMonth()]}`; };
const datumJahr = s => datum(s) + (tag(s).getFullYear() === new Date().getFullYear() ? '' : ' ' + tag(s).getFullYear()); // Jahr nur, wenn es nicht das heutige ist
const inTagen = s => { const n = abstand(s); return n <= 0 ? 'Heute' : n === 1 ? 'Morgen' : `In ${n} Tagen`; };
const naehe = s => Math.min(1, Math.max(.03, (30 - abstand(s)) / 30)).toFixed(3); // Linie: leer bei 30 Tagen, voll am Tag selbst
const kommende = () => D.termine.filter(t => abstand(t.datum) >= 0).sort((a, b) => tag(a.datum) - tag(b.datum) || !!b.wichtig - !!a.wichtig); // am selben Tag das Wichtige zuerst, zum Beispiel der eigene Kauf

/* ---------- Landschaft ---------- */
/* Echte Jahreszeit bestimmt Uhrzeiten und Schnee. Fehlen ihre Bilder noch, kommen sie vom Standard. */
function jahreszeit() {
  const m = new Date().getMonth() + 1;
  return Object.values(L.jahreszeiten).find(j => j.monate.includes(m)) || L.jahreszeiten[L.standard];
}
const bilder = j => ausgebaut(j.bereit ? j : L.jahreszeiten[L.standard]);
/* Ab dem Tag in ausbau.ab gelten die Bilder mit dem Dorf und den Arbeitern. Vorher ansehen: #bild-mittag-ruhig-dorf */
let vorschauDorf = false;
const ausgebaut = j => j.ausbau && (vorschauDorf || abstand(j.ausbau.ab) <= 0) ? { ...j, ...j.ausbau } : j;
function tageszeit(s, h = new Date().getHours()) {
  return h >= s.nacht || h < s.morgen ? 'nacht' : h >= s.abend ? 'abend' : h >= s.mittag ? 'mittag' : 'morgen';
}
const lageJetzt = () => vorschau?.[1] || (alt() ? 'ruhig' : D.tageslage);
const zeitJetzt = () => vorschau?.[0] || tageszeit(jahreszeit().stunden);

/* Besondere Tage aus tage.json. Der erste passende Eintrag gewinnt */
function imZeitraum(z) {
  if (!z?.von || !z.bis) return false;
  const d = new Date(), n = v => String(v).padStart(2, '0');
  const jetzt = `${n(d.getMonth() + 1)}-${n(d.getDate())} ${n(d.getHours())}:${n(d.getMinutes())}`;
  const von = z.von.length < 6 ? z.von + ' 00:00' : z.von, bis = z.bis.length < 6 ? z.bis + ' 23:59' : z.bis;
  return von <= bis ? jetzt >= von && jetzt <= bis : jetzt >= von || jetzt <= bis;
}
const besonders = () => vorschauTag ? B.tage.find(t => t.id === vorschauTag) : B.tage.find(imZeitraum);
const GRUSS = { morgen: 'Guten Morgen, Mama', mittag: 'Hallo, Mama', abend: 'Guten Abend, Mama', nacht: 'Gute Nacht, Mama' };
const alt = () => -abstand(D.stand) > 5; // Nach fünf Tagen ohne neue Nachrichten: neutrale Texte

let Himmelszeit = null;
let bild = '';                           // Pfad des aktuellen Bildes, auch für das Band der anderen Seiten
let Leute = null;
function landschaft() {
  const j = jahreszeit(), b = bilder(j);
  const zeit = zeitJetzt(), lage = lageJetzt(), fest = besonders();
  const weit = breit() && b.weit, wo = weit || b.handy?.ordner || b.ordner, schub = weit ? 0 : b.handy?.schub || 0, name = `${zeit}-${lage}`, pfad = `${wo}/${name}.jpg`, h = b.himmel[name];
  $('gruss').textContent = fest?.gruss || GRUSS[zeit];
  $('lage').textContent = fest?.ueberschrift ? fest.ueberschrift : alt() ? 'Schön, dass du da bist.' : D.heute.ueberschrift;
  Wetter.opt = { schnee: !!j.schnee, sturm: lage === 'bewegt', nacht: zeit === 'nacht', rauch: b.rauch, breit: !!weit, schub, dorf: b.dorf };
  Himmelszeit = { zeit, klar: lage !== 'bewegt', breit: !!weit, schub, schlitten: !!fest?.schlitten && (zeit === 'abend' || zeit === 'nacht') };
  $('luft').style.setProperty('--maske', b.himmelmaske ? `url("${new URL(wo + '/' + b.himmelmaske, document.baseURI)}")` : 'none');
  Wetter.feuer = !!(fest?.feuerwerk && b.feuer) && (zeit === 'abend' || zeit === 'nacht') ? weit ? `${b.feuer}/weit` : b.handy ? `${wo}/feuer` : b.feuer : '';
  document.documentElement.classList.toggle('feuerwerk', !!Wetter.feuer);
  if (Wetter.feuer) for (const [n, f] of [['fern', `${wo}/${b.himmelmaske}`], ['nah', `${Wetter.feuer}/vorn.webp`]]) $('feuer-' + n).style.setProperty('--' + n, `url("${new URL(f, document.baseURI)}")`);
  if ($('schluss')) $('schluss').textContent = schluss();
  Wetter.dach = !!(j.schnee && b.dach);
  document.documentElement.style.setProperty('--schub', schub * 100 + '%');   // Handybild zeigt etwas mehr von links, alles darauf rückt mit
  haus(b); leuchten();
  Leute = b.arbeiter ? { ordner: b.ordner, stimmung: name, plan: b.arbeiter, breit: !!weit, schub } : null;
  if (bild === pfad) return;
  bild = pfad;
  Leben.bild(b.ordner, name);
  SchneeHaus.bild(Wetter.dach ? `${b.dach}/dach-${name}.webp` : '');
  document.documentElement.style.setProperty('--himmel', h.farbe);
  Leiste.neu(pfad, h.farbe);
  if (!vorschau) Speicher.merke('himmel', { stunden: j.stunden, farben: Object.fromEntries(Object.keys(j.stunden).map(z => [z, b.himmel[`${z}-${lage}`].farbe])) });
  document.documentElement.style.setProperty('--quer', `url("${new URL(`${b.weit || b.ordner}/${name}.jpg`, document.baseURI)}")`);
  document.querySelectorAll('.band img').forEach(i => { i.src = pfad; });
  const scene = $('scene'), neu = document.createElement('div'), img = new Image();
  neu.style.setProperty('--h', h.schatten);
  neu.style.setProperty('--a', h.staerke);
  img.alt = '';
  neu.append(img);
  scene.append(neu);
  img.onload = () => requestAnimationFrame(() => requestAnimationFrame(() => {
    neu.classList.add('an');
    setTimeout(() => { while (scene.contains(neu) && scene.firstChild !== neu) scene.firstChild.remove(); }, 1300);
  }));
  img.onerror = () => { neu.remove(); if (bild === pfad) bild = ''; };
  img.src = pfad;
}
/* Die Leiste hinter der Uhr hat immer die Farbe dessen, was direkt darunter steht: Himmel, Bild oder weiße Seite */
const Leiste = {
  oben: document.querySelector('meta[name=theme-color]').content, reihe: null, jetzt: '',
  neu(pfad, farbe) {
    this.oben = farbe; this.reihe = null; const i = new Image();
    i.onload = () => {
      try {
        const c = document.createElement('canvas'), g = c.getContext('2d', { willReadFrequently: true }); c.width = 1; c.height = 145;
        g.imageSmoothingQuality = 'high'; g.drawImage(i, 0, 0, 1, 145); const d = g.getImageData(0, 0, 1, 145).data;
        if (!pfad.includes(bild) || breit()) return;
        this.reihe = [...Array(145).keys()].map(y => [d[y * 4], d[y * 4 + 1], d[y * 4 + 2]]);
      } catch {}
      this.setze();
    };
    i.src = pfad; this.setze();
  },
  farbe() {
    if (breit()) return this.oben;
    const auf = offen && !Voll.an ? $('detail').scrollTop : scrollY;
    if (!offen && tab === 'heute') return $('boden').getBoundingClientRect().top <= 6 ? '#ffffff' : this.zeile(Math.max(0, scrollY) * (still.matches ? 1 : .68) / Math.min(innerWidth, 480) * 100) || this.oben;
    const b = innerWidth > 480 ? 480 : innerWidth, y = Math.max(0, auf), z = this.zeile((b * .23 + y - Math.min(y, 230) * (still.matches ? 0 : .3)) / b * 100), q = y / 230;
    if (!z) return q > .5 ? '#ffffff' : this.oben;
    const st = [[0, 0], [.32, 0], [.5, .2], [.71, .6], [.88, .93], [.98, 1], [9, 1]]; let w = 1;
    for (let k = 1; k < st.length; k++) if (q <= st[k][0]) { const [a, u] = st[k - 1], [c, v] = st[k]; w = u + (v - u) * (q - a) / (c - a); break; }
    return '#' + z.match(/\w\w/g).map(x => Math.round(parseInt(x, 16) * (1 - w) + 255 * w).toString(16).padStart(2, '0')).join('');
  },
  zeile(y) { const z = this.reihe?.[Math.max(0, Math.min(144, Math.round(y)))]; return z ? '#' + z.map(x => x.toString(16).padStart(2, '0')).join('') : ''; },
  setze() {
    if (Intro.an) return; const f = this.farbe(); if (f === this.jetzt) return; this.jetzt = f;
    document.querySelector('meta[name=theme-color]').content = f; document.documentElement.style.backgroundColor = breit() ? '' : f; document.documentElement.style.setProperty('--leiste', f);
    this.melde();
  },
  /* iOS liest die Farbe nur neu, wenn oben ein festes Element dazukommt oder verschwindet. Eine geänderte Farbe allein merkt es nicht:
     Nachts geöffnet blieb der Streifen am Mittag fast schwarz. Darum wird das Band bei jeder neuen Farbe ausgetauscht, höchstens alle 200 ms */
  uhr: 0,
  melde() { if (!this.uhr && !breit()) this.uhr = setTimeout(() => { this.uhr = 0; this.tausche(); }, 200); },
  tausche() {
    const alt = $('uhrband'), neu = alt.cloneNode(), f = this.jetzt || this.oben; neu.style.backgroundColor = f;
    // Ganz oben und auf Weiß ist der Ton derselbe wie darunter: Dort zwei Bilder lang wirklich gemalt, das erkennt iOS am sichersten
    neu.classList.toggle('voll-da', !Intro.an && !blatt && (scrollY <= 2 || f === '#ffffff'));
    alt.replaceWith(neu); requestAnimationFrame(() => requestAnimationFrame(() => neu.classList.remove('voll-da')));
  }
};
const band = () => `<div class="band" aria-hidden="true"><img alt="" src="${esc(bild)}"></div>`;

/* Schnee und Rauch (winter.js) laufen nur, solange die Landschaft zu sehen ist */
const Wetter = {
  opt: null, uhr: 0, stand: '', feuer: '', dach: false,
  sichtbar() { if (breit()) return !!this.opt && !still.matches && !document.hidden; return this.opt && !still.matches && !document.hidden && tab === 'heute' && !offen && !blatt && scrollY < $('hero').offsetHeight - 34; },
  pruefe() {
    if (this.feuer && this.sichtbar() && !Intro.an) Feuerwerk.start({ licht: $('feuer-licht'), fern: $('feuer-fern'), nah: $('feuer-nah'), ordner: this.feuer, breit: this.opt.breit, schub: this.opt.schub,
      bereich: feuerBereich, text: () => ['gruss', 'lage'].map(i => { const r = document.createRange(); r.selectNodeContents($(i)); return r.getBoundingClientRect(); }) });
    else Feuerwerk.stop();
    if (this.sichtbar() && !Intro.an) Himmel.start({ canvas: $('luft'), ...Himmelszeit }); else Himmel.stop();
    if (!Leute) Arbeiter.weg(); else if (still.matches || (this.sichtbar() && !Intro.an)) Arbeiter.start({ canvas: $('arbeiter'), ...Leute, still: still.matches }); else Arbeiter.stop();
    if (still.matches) { Winter.leer(); schneeStop(true); stehbild(); return; }
    if (!this.sichtbar()) { Winter.stop(); schneeStop(!this.dach); return; }
    const neu = JSON.stringify(this.opt);
    if (this.uhr || (Winter.laeuft() && neu === this.stand)) return;
    // kurz warten, damit nach einem Stopp nie zwei Schleifen zugleich laufen
    this.uhr = setTimeout(() => { this.uhr = 0; if (this.sichtbar()) { this.stand = JSON.stringify(this.opt); Winter.start($('snow'), this.opt); schneeStart(); } }, 60);
  }
};

/* Sichtbarer Teil der Landschaft in Handybild-Breiten: Am MacBook verdeckt rechts die Karte einen Teil, dort soll keine Rakete verschwendet werden */
function feuerBereich() {
  if (!breit()) { const s = Wetter.opt.schub; return [-s, 1 - s]; }
  const r = $('tief').getBoundingClientRect(), k = ['boden', 'v-termine', 'v-anlagen', 'v-wissen'].map(i => $(i).getBoundingClientRect()).find(q => q.width);
  return [Math.max(-.8, -r.left / r.width), Math.min(1.75, ((k ? k.left : innerWidth) - r.left) / r.width)];
}

/* ---------- Das Haus lebt ---------- */
const schluss = () => 'Das war alles für heute. ' + (['abend', 'nacht'].includes(zeitJetzt()) ? 'Hab einen schönen Abend.' : 'Genieß deinen Tag.');
function haus(b) {
  const f = b.flaechen; $('haus').hidden = !f; if (!f) return;
  for (const [id, r] of [['h-haus', Wetter.dach && !still.matches && f.haus], ['h-schneemann', f.schneemann], ['h-post', briefe().length && f.briefkasten]]) {
    const s = $(id).style; $(id).hidden = !r; if (!r) continue;
    [s.left, s.top, s.width, s.height] = r.map(v => (v * 100).toFixed(2) + '%');
  }
  if (f.schneemann) $('blase').style.bottom = ((1 - f.schneemann[1]) * 100).toFixed(2) + '%';
}
/* Glocke: führt immer zu den Mitteilungen. Nur bei Neuem hat sie einen dezenten goldenen Schein, beim Feuerwerk bleibt sie ruhig */
function leuchten() {
  const neu = neues().length > 0;
  $('glocke').classList.toggle('neu', neu && !Wetter.feuer);
  $('glocke').setAttribute('aria-label', neu ? 'Neue Mitteilungen' : 'Mitteilungen');
  zeichneBesuch();
}

/* Schnee zum Anfassen (schneehaus.js) läuft immer zusammen mit Winter */
function schneeStart() {
  if (!Wetter.dach) { schneeStop(true); stehbild(); return; }
  steht = '';
  Leben.brief(istBriefUngelesen());
  Leben.start({ canvas: $('leben'), nacht: Wetter.opt.nacht, klar: !Wetter.opt.sturm, stimmung: `${zeitJetzt()}-${lageJetzt()}`, breit: Wetter.opt.breit, schub: Wetter.opt.schub, vorn: bilder(jahreszeit()).vorn });
  SchneeHaus.start({ dach: $('dach'), kante: $('kante'), sturm: Wetter.opt.sturm, nacht: Wetter.opt.nacht, rand: 32, tiefe: 34, ruettel: v => { $('scene').style.transform = v ? `translateX(${v.toFixed(2)}px)` : ''; } });
}
function schneeStop(leer) {
  if (!stehUhr) Leben.stop();
  SchneeHaus.stop(); $('scene').style.transform = '';
  if (leer) for (const c of [$('dach'), $('kante')]) c.getContext('2d').clearRect(0, 0, c.width, c.height);
}
/* Ohne Animation wird der Briefkasten nur einmal gezeichnet: Leben läuft einen Augenblick und hält an, lange bevor der Fuchs käme */
let steht = '', stehUhr = 0;
function stehbild() {
  const name = `${zeitJetzt()}-${lageJetzt()}`, post = istBriefUngelesen(), stand = name + post;
  if (stehUhr || steht === stand || document.hidden || tab !== 'heute') return;
  const laden = art => { const i = new Image(); i.src = `${bilder(jahreszeit()).ordner}/leben/${art}-${name}.webp`; return i.decode().catch(() => {}); };
  stehUhr = 1;
  Promise.all(['kasten', 'brief'].map(laden)).then(() => {
    Leben.brief(post); Leben.start({ canvas: $('leben'), nacht: false, klar: false, stimmung: name, breit: Wetter.opt.breit, schub: Wetter.opt.schub });
    stehUhr = setTimeout(() => { stehUhr = 0; Leben.stop(); steht = stand; Wetter.pruefe(); }, 250);
  });
}
$('h-haus').onclick = e => {
  const r = $('tief').getBoundingClientRect(), t = $('tief').getBoundingClientRect();
  if (!e.detail) { SchneeHaus.klopf(.6, .6); return; } // Tastatur
  if (Leben.fenster((e.clientX - r.left) / r.width - Wetter.opt.schub, (e.clientY - t.top) / t.height)) return;
  SchneeHaus.klopf((e.clientX - r.left) / r.width - Wetter.opt.schub, Math.min(.66, (e.clientY - t.top) / t.height));
};
/* Über die Kartenkante streichen. Nur zuhören, nie aufhalten: das Scrollen bleibt normal */
let strich = null;
function streiche(x, y, neu) {
  if (!SchneeHaus.laeuft()) return;
  const r = $('kante').getBoundingClientRect();
  if (y < r.top + 12 || y > r.top + 64) { strich = null; return; }
  const X = x - r.left, von = neu || strich === null ? X : strich, n = Math.max(1, Math.ceil(Math.abs(X - von) / 18));
  for (let i = 1; i <= n; i++) SchneeHaus.wisch(von + (X - von) * i / n);
  strich = X;
}
for (const [art, neu] of [['touchstart', true], ['touchmove', false]]) $('v-heute').addEventListener(art, e => streiche(e.touches[0].clientX, e.touches[0].clientY, neu), { passive: true });
$('v-heute').addEventListener('pointerdown', e => { if (e.pointerType === 'mouse') streiche(e.clientX, e.clientY, true); });
$('v-heute').addEventListener('pointermove', e => { if (e.pointerType === 'mouse' && e.buttons) streiche(e.clientX, e.clientY, false); });

let satz = -1, blaseUhr = 0;
$('h-schneemann').onclick = () => {
  const s = B.schneemann, b = $('blase');
  if (satz < 0) satz = Speicher.lies('schneemann') ?? -1;
  satz = (satz + 1) % s.length; Speicher.merke('schneemann', satz);
  b.textContent = s[satz]; b.classList.add('an');
  clearTimeout(blaseUhr); blaseUhr = setTimeout(() => b.classList.remove('an'), 4200);
};

/* ---------- Fakt des Tages ---------- */
/* Jeden Tag der wichtigste noch nicht gelesene. Bei "bewegt" einer, der bei fallenden Kursen hilft */
const tagKey = () => { const d = new Date(); return `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`; };
function faktHeute() {
  const sturm = lageJetzt() === 'bewegt', m = Speicher.lies('fakt'), alle = F.fakten;
  const da = m?.tag === tagKey() && alle.find(f => f.id === m.id);
  if (da && (m.gelesen || !sturm || da.sturm)) return { f: da, gelesen: !!m.gelesen };
  const passend = sturm ? alle.filter(f => f.sturm) : alle, g = Speicher.lies('fakten') || [];
  const f = !Speicher.dauerhaft ? passend[Math.abs(Math.round((heute() - tag('2026-12-24')) / 864e5)) % passend.length]
    : passend.find(x => !g.includes(x.id)) || passend.find(x => x.id === g.find(i => passend.some(y => y.id === i))) || passend[0];
  Speicher.merke('fakt', { tag: tagKey(), id: f.id });
  return { f, gelesen: false };
}
const quelle = q => /^https:\/\//.test(q?.url) ? `<div class="quellen">Quelle<a href="${esc(q.url)}" target="_blank" rel="noopener noreferrer">${esc(q.name)}</a></div>` : '';
/* ---------- Mitteilungen in der Glocke ---------- */
/* Neu ist, was sie auf diesem Gerät noch nicht gesehen hat. Ein neuer Titel zählt als neue Nachricht */
const kennung = n => `${n.id}|${n.titel}`;
const beobachtet = () => Array.isArray(D?.beobachtet) ? D.beobachtet : [];
/* Thema der Woche: steht ab seinem Sonntag in der App, das neueste zuerst */
const wochenthemen = () => (Array.isArray(D?.wochenthemen) ? D.wochenthemen : []).filter(w => abstand(w.datum) <= 0);
/* Was sie sich ansehen soll, das Wichtigste zuerst. Dieselben Anlässe wie auswahl() in werkzeug/melden.py, danach die übrigen Nachrichten.
   Jeder Eintrag: key (merkt sich "gesehen"), ziel (Adresse), art (kleine Zeile darüber), titel, zeile, knopf, datum */
function mitteilungen() {
  const woche = x => abstand(x.datum) <= 0 && -abstand(x.datum) < 7, st = frisch() ? D.heute.status : null, h = D.heute.hinweis, b = briefe()[0];
  const nachricht = (n, art = '') => ({ key: kennung(n), ziel: n.id, art, titel: n.titel, zeile: n.zeile, wirkung: n.wirkung, knopf: 'Ganze Nachricht lesen', datum: n.datum || D.stand });
  const termin = t => ({ key: `termin-${t.id}-${t.datum}`, ziel: t.id, art: abstand(t.datum) === 0 ? 'Heute' : `Termin am ${datum(t.datum)}`, titel: t.titel, zeile: abstand(t.datum) === 0 ? t.heute : t.zeile, knopf: 'Mehr zum Termin', datum: D.stand });
  const zumBeobachten = beobachtet().filter(woche).map(n => nachricht(n, 'Zum Beobachten')), news = [...D.nachrichten.map(n => nachricht(n)), ...zumBeobachten];
  const zuerst = stufe => st?.stufe === stufe ? [news.find(n => n.ziel === st.ziel), ...kommende().filter(t => t.id === st.ziel).map(termin)] : [];
  const l = [...zuerst('wichtig'), ...kommende().filter(t => t.wichtig && abstand(t.datum) === 0).map(termin),
    h && abstand(h.bis) >= 0 && abstand(h.bis) <= 2 && { key: `hinweis-${h.ziel}-${h.bis}`, ziel: h.ziel, art: 'Erinnerung', titel: h.text, zeile: '', knopf: 'Mehr dazu', datum: D.stand },
    ...(D.geaendert || []).filter(woche).map(g => ({ key: `anders-${g.ziel}-${g.datum}`, ziel: g.ziel, art: 'Termin geändert', titel: g.titel, zeile: `Vorher: ${g.vorher}. Jetzt: ${g.jetzt}.`, knopf: 'Mehr zum Termin', datum: g.datum })),
    b && woche(b) && { key: kennung(b), ziel: 'brief', art: b.von === 'Dein Tal' ? 'Wochenrückblick' : `Ein Brief von ${b.von}`, titel: b.titel, zeile: b.von === 'Dein Tal' ? 'Die Woche in ein paar Sätzen.' : '', knopf: 'Brief lesen', datum: b.datum },
    ...wochenthemen().slice(0, 1).filter(woche).map(w => nachricht(w, 'Thema der Woche')), ...zuerst('wissen'), ...zumBeobachten.slice(0, 1), ...news].filter(Boolean);
  return l.filter((x, i) => l.findIndex(y => y.ziel === x.ziel) === i);
}
const istGesehen = x => (Speicher.lies('gesehen') || []).includes(x.key) || (x.ziel === 'brief' && !istBriefUngelesen());
const neues = () => alt() ? [] : mitteilungen().filter(x => !istGesehen(x));
/* Beim ersten Mal ist nur das Neueste zum Beobachten neu, der Rest gilt als bekannt. Sonst wäre alles auf einmal neu */
function neuesStart() { if (!Speicher.lies('gesehen')) Speicher.merke('gesehen', [...beobachtet().slice(1), ...D.nachrichten].map(kennung)); }
function gesehen(liste) {
  const k = liste.filter(x => !istGesehen(x)).map(x => x.key);
  if (!k.length) return;
  Speicher.merke('gesehen', [...(Speicher.lies('gesehen') || []), ...k].slice(-60));
  leuchten();
}
/* ---------- Seit dem letzten Besuch ---------- */
/* Nur auf diesem Gerät gemerkt. Nach einer halben Stunde Pause beginnt ein neuer Besuch. basis: was sie beim letzten Besuch schon in der App hatte,
   kennt: was bis jetzt in der App war. Beim allerersten Mal gibt es keine basis, dann steht hier nichts */
const PAUSE = 18e5;
let basis = null, warWeg = true, geprueft = true; // geprueft: nach einer Pause erst etwas sagen, wenn klar ist, ob es neuere Nachrichten gibt
function besuch() {
  if (document.hidden && warWeg) return; // ein Fenster im Hintergrund ist kein Besuch
  warWeg = document.hidden;
  const m = Speicher.lies('besuch'), keys = mitteilungen().map(x => x.key);
  basis = m ? (Date.now() - m.zuletzt > PAUSE ? m.kennt : m.basis) : null;
  Speicher.merke('besuch', { zuletzt: Date.now(), basis, kennt: [...new Set([...(m?.kennt || []).filter(k => !keys.includes(k)), ...keys])].slice(-80) });
}
const istDazugekommen = x => !basis || !basis.includes(x.key);
const ZAHLEN = ['', 'eine', 'zwei', 'drei', 'vier', 'fünf', 'sechs', 'sieben', 'acht', 'neun', 'zehn', 'elf', 'zwölf'];
/* Ein Satz und ein Knopf zu allem Neuen, dieselbe Liste wie in der Glocke. Hat sie das Neue gesehen, verschwindet beides */
function besuchssatz() {
  if (!basis || !geprueft || alt()) return '';
  const offenes = neues(), dazu = offenes.filter(istDazugekommen), kamEtwas = mitteilungen().some(istDazugekommen);
  const viele = (l, neue = '') => `${ZAHLEN[l.length] || l.length} ${neue}${l.every(x => !x.art) ? 'Nachricht' : 'Mitteilung'}${l.length === 1 ? '' : 'en'}`.replace(/^./, c => c.toUpperCase());
  if (kamEtwas && !offenes.length) return '';
  const wann = kamEtwas && !dazu.length ? 'Noch nicht gesehen' : 'Seit deinem letzten Besuch';
  const was = dazu.length ? viele(dazu, 'neue ') : kamEtwas ? viele(offenes) : 'Nichts Neues.' + (offenes.length ? ` ${viele(offenes)} ${offenes.length === 1 ? 'wartet' : 'warten'} noch.` : '');
  // Steht das einzige Neue schon direkt darunter, braucht es keinen zweiten Weg dorthin
  const direkt = offenes.length === 1 && $('oben').querySelector(`a[href="#${CSS.escape(offenes[0].ziel)}"]`), text = `<span><small>${wann}</small><b>${was}</b></span>`;
  return offenes.length && !direkt ? `<a href="#neu">${text}<i><em>Alles ansehen</em></i></a>` : `<p>${text}</p>`;
}
function zeichneBesuch() { const b = $('besuch'); if (!b) return; const h = besuchssatz(); if (b.innerHTML !== h) b.innerHTML = h; b.hidden = !h; }
/* Gelesen ist etwas erst, wenn sie die ganze Seite geöffnet hat. Die Überschrift in der Glocke reicht nicht. Neuer Titel, bei Terminen auch ein neues Datum: wieder ungelesen */
const leseKey = n => `${kennung(n)}|${D.nachrichten.includes(n) ? '' : n.datum || ''}`; // bei Nachrichten zählt nur der Titel
const istGelesen = n => (Speicher.lies('gelesen') || []).includes(leseKey(n));
function gelesen(id) {
  const n = [...D.nachrichten, ...beobachtet(), ...wochenthemen(), ...D.termine].find(x => x.id === id);
  if (!n || istGelesen(n)) return;
  Speicher.merke('gelesen', [...(Speicher.lies('gelesen') || []), leseKey(n)].slice(-120));
  $('oben').innerHTML = oben(); $('news').innerHTML = newsListe(); zeichneBesuch();
}
/* Das Blatt der Glocke: Neues, sonst "Gerade nichts Neues" und die letzten Mitteilungen */
function neuBlatt(neu) {
  const knoepfe = '<button type="button" class="fertig zweit" id="bl-zu">Schließen</button>', art = t => t ? `<p class="art">${esc(t)}</p>` : '', zeile = x => x.zeile ? `<p>${esc(x.zeile)}</p>` : '';
  const liste = (l, wann) => `<div class="liste">${l.map(x => `<a class="karte" href="#${esc(x.ziel)}">${art([x.art, wann && !/^Termin am|^Heute/.test(x.art) && datumJahr(x.datum)].filter(Boolean).join(', '))}<h3>${esc(x.titel)}</h3>${zeile(x)}${wirkung(x)}</a>`).join('')}</div>`;
  if (neu.length === 1) { const x = neu[0]; return `<div class="tafel">${art(x.art || 'Neu für dich')}<h2 id="bl-titel" tabindex="-1">${esc(x.titel)}</h2>${zeile(x)}${wirkung(x, 'p')}${Extra.knopf}<a class="fertig" href="#${esc(x.ziel)}">${x.knopf}</a>${knoepfe}</div>`; }
  const dazu = neu.filter(istDazugekommen), vorher = neu.filter(x => !istDazugekommen(x)); // zuerst, was seit dem letzten Besuch dazukam
  if (neu.length) return `<div class="tafel"><h2 id="bl-titel" tabindex="-1">${dazu.length ? 'Das ist neu.' : 'Das hast du noch nicht gesehen.'}</h2>${dazu.length ? liste(dazu) : ''}${dazu.length && vorher.length ? '<p class="leise">Das hast du letztes Mal noch nicht angesehen.</p>' : ''}${vorher.length ? liste(vorher) : ''}${Extra.knopf}${knoepfe}</div>`;
  const letzte = mitteilungen().sort((a, b) => tag(b.datum) - tag(a.datum)).slice(0, 3);
  return `<div class="tafel"><h2 id="bl-titel" tabindex="-1">Gerade nichts Neues.</h2>${letzte.length ? `<p class="leise">Das waren die letzten Mitteilungen.</p>${liste(letzte, true)}` : ''}${knoepfe}</div>`;
}
/* Vom Blatt direkt zur Nachricht. Zurück führt dann auf die Startseite und nicht noch einmal auf das Blatt */
$('blatt').addEventListener('click', e => {
  const a = e.target.closest('a[href^="#"]'); if (!a) return;
  e.preventDefault(); history.replaceState(null, '', a.getAttribute('href')); weg();
});

/* Ein Blatt für alles: 'neu', 'fakt' oder 'brief'. Der Name ist auch die Adresse (#neu, #fakt, #brief) */
function oeffneBlatt(art) {
  if (blatt) return;
  const { f } = faktHeute(), b = $('blatt'), brief = art === 'brief' && briefe()[0], neu = art === 'neu' && neues(); blatt = art;
  b.getAnimations({ subtree: true }).forEach(a => a.cancel());
  b.innerHTML = neu ? neuBlatt(neu) : brief ? `<div class="tafel papier"><p class="art">${brief.von === 'Dein Tal' ? 'Ein Brief aus deinem Tal' : `Ein Brief von ${esc(brief.von)}`}</p><h2 id="bl-titel" tabindex="-1">${esc(brief.titel)}</h2>${briefText(brief)}${Extra.knopf}<button type="button" class="fertig" id="bl-zu">Schließen</button></div>`
    : `<div class="tafel"><p class="art">Fakt des Tages</p><h2 id="bl-titel" tabindex="-1">${esc(f.titel)}</h2><p>${esc(f.text)}</p>
    <div class="mit"><h3>Was du daraus mitnimmst</h3><p>${esc(f.mitnehmen)}</p></div>${quelle(f.quelle)}${Extra.knopf}<button type="button" class="fertig" id="bl-zu">Schließen</button></div>`;
  b.hidden = false; hintergrund(true); $('nav').inert = true;
  $('bl-zu').onclick = schliessen;
  if (!still.matches) {
    b.animate({ opacity: [0, 1] }, { duration: 260 });
    b.firstChild.animate({ transform: ['translateY(40px) scale(.96)', 'none'] }, { duration: 460, easing: 'cubic-bezier(.22,.8,.24,1)' });
  }
  $('bl-titel').focus({ preventScroll: true });
  if (neu) { gesehen(neu); Wetter.pruefe(); return; }
  if (brief) { briefGelesen(brief); leuchten(); Wetter.pruefe(); return; }
  Speicher.merke('fakt', { tag: tagKey(), id: f.id, gelesen: true });
  Speicher.merke('fakten', [...(Speicher.lies('fakten') || []).filter(i => i !== f.id), f.id]);
  zeichneFakten(); Wetter.pruefe();
}
function blattZu() {
  if (!blatt) return;
  const b = $('blatt'), von = { brief: 'h-post', fakt: 'faktkarte' }[blatt] || 'glocke'; blatt = false; Extra.stopp(); hintergrund(false); $('nav').inert = false;
  const ende = () => { if (!blatt) { b.hidden = true; b.innerHTML = ''; Leiste.melde(); } };
  if (still.matches) ende(); else b.animate({ opacity: [1, 0] }, { duration: 220, fill: 'forwards' }).onfinish = e => { ende(); e.target.cancel(); };
  $(von)?.focus({ preventScroll: true });
  Wetter.pruefe();
}
$('blatt').addEventListener('click', e => { if (e.target === $('blatt')) schliessen(); });
let alleFakten = false;
function zeichneFakten() {
  const { f } = faktHeute();
  $('faktheute').innerHTML = `<h2>Fakt des Tages</h2><a class="karte" id="faktkarte" href="#fakt"><h3>${esc(f.titel)}</h3><p>${esc(f.text)}</p></a>`;
  const g = (Speicher.lies('fakten') || []).map(i => F.fakten.find(f => f.id === i)).filter(Boolean).reverse();
  $('fakten').innerHTML = '<h2>Deine Fakten</h2>' + (g.length ? '' : '<p class="leise">Hier sammeln sich die Fakten, die du schon gelesen hast.</p>')
    + g.slice(0, alleFakten ? 99 : 5).map((f, i) => `<div class="begriff"><button type="button" id="k${i}" aria-expanded="false" aria-controls="m${i}">${esc(f.titel)}</button><div class="falte" id="m${i}"><div><p>${esc(f.text)}</p><p><b>Was du daraus mitnimmst:</b> ${esc(f.mitnehmen)}</p>${quelle(f.quelle)}</div></div></div>`).join('')
    + (g.length > 5 && !alleFakten ? '<button type="button" class="mehr" id="mehr">Alle zeigen</button>' : '');
  if ($('mehr')) $('mehr').onclick = () => { alleFakten = true; zeichneFakten(); };
}

/* ---------- Briefe ---------- */
/* Stehen in inhalt.json unter "briefe", der neueste zuerst. Fehlt das Feld, bleibt der Kasten leer */
const briefe = () => (Array.isArray(D?.briefe) ? D.briefe : []).filter(b => abstand(b.datum) <= 0); // der Sonntagsbrief ist schon freitags fertig
const istBriefUngelesen = () => !!briefe()[0] && !(Speicher.lies('briefe') || []).includes(briefe()[0].id);
const briefText = b => `<p class="leise" data-lies="${datum(b.datum)} ${tag(b.datum).getFullYear()}">${datumJahr(b.datum)}</p>${(b.absaetze || []).map(x => `<p>${esc(x)}</p>`).join('')}<p class="gez">${esc(b.gruss)}</p>`;
function briefGelesen(b) {
  Speicher.merke('briefe', [...(Speicher.lies('briefe') || []).filter(i => i !== b.id), b.id]);
  Leben.brief(istBriefUngelesen());
}
$('h-post').onclick = () => { ausApp = true; location.hash = 'brief'; };

/* ---------- Frag Ian ---------- */
let meldeUhr = 0;
function melde(t) { const m = $('meldung'); m.textContent = t; m.classList.add('an'); clearTimeout(meldeUhr); meldeUhr = setTimeout(() => m.classList.remove('an'), 5000); }
function kopiereAlt(t) {
  const f = document.createElement('textarea'); f.value = t; f.readOnly = true; f.style.cssText = 'position:fixed;top:0;left:0;opacity:0;font-size:16px';
  document.body.append(f); f.select(); f.setSelectionRange(0, t.length);
  let ok = false; try { ok = document.execCommand('copy'); } catch {} f.remove(); return ok;
}
document.addEventListener('click', async e => {
  const b = e.target.closest('.frag'); if (!b) return;
  const t = `Hey Ian, ich habe eine Frage zu: ${b.dataset.thema}.`;
  let ok = false;
  try { await navigator.clipboard.writeText(t); ok = true; } catch { ok = kopiereAlt(t); }
  melde(ok ? 'Kopiert. Schick sie mir einfach per WhatsApp.' : `Kopieren klappt hier nicht. Schreib mir einfach: „${t}“`);
});

/* ---------- Startanimation ---------- */
/* Bei jedem Öffnen: Das Dunkel zieht nach unten ab und im Haus gehen die Lichter an. Wann sie läuft, entscheidet index.html.
   Die Farbe hinter der Uhr bleibt dabei unberührt, sonst kann am iPhone ein dunkler Balken stehen bleiben.
   Alles passiert auf der echten Startseite: Das Nachtbild liegt deckungsgleich auf der Landschaft */
const Intro = {
  an: false, uhr: 0, lauf: null, hopp: false,          // hopp: angetippt, bevor alles geladen war
  // Lichter: Startzeit in Sekunden und Stellen im Nachtbild (x, y, Breite, Höhe in Prozent)
  lichter: [[1, [[37.2, 61.8, 5, 4]]], [1.4, [[37.8, 71, 7, 7]]], [1.8, [[53, 71.7, 12, 9]]], [2.2, [[70, 71.5, 14, 10]]],
    [2.5, [[26.8, 66.6], [28.4, 64], [30.3, 60.8], [32.3, 58], [34.3, 55.5]]], [2.7, [[35, 57.2], [36.8, 60.5], [38.6, 63], [40.2, 65.6], [41.5, 67.4]]],
    [2.9, [[42.6, 69.1], [45.5, 69.1], [48.8, 69], [52, 69], [55.2, 68.9], [59, 68.6]]], [3.05, [[62.5, 68.6], [66, 68.3], [70.5, 68.1], [75, 67.9], [79, 67.9], [83, 67.5]]],
    [3.2, [[24.8, 77, 10, 9]]], [3.35, null]],
  tempo: t => .3 + t * .4,                        // Sekunden nach dem Abziehen des Dunkels
  klasse: document.documentElement.classList,
  zeige() { this.an = true; this.klasse.remove('hoch', 'flott', 'los'); this.klasse.add('start'); scrollTo(0, 0); hintergrund(true); $('nav').inert = true; },
  async spiele() {
    if (still.matches) { this.fertig(); return; }
    clearTimeout(this.uhr); this.zeige(); Wetter.pruefe();
    if (this.hopp) { this.ende(true); return; }
    const lauf = this.lauf = {}, w = ausgebaut(L.jahreszeiten.winter), n = $('nachtbild'), g = $('nachtboden');
    const pano = !!(breit() && w.weit), wo = pano ? w.weit : w.handy?.ordner || w.ordner, schub = (w.handy?.schub || 0) * 100, hell = `${wo}/nacht-ruhig.jpg`, aus = `${wo}/${w.dunkel}`;
    const px = pano ? v => (v + 80) / 2.55 : v => v + schub, pb = pano ? v => v / 2.55 : v => v;
    n.innerHTML = g.innerHTML = '';
    const laden = s => new Promise((ok, nein) => { const i = new Image(); i.onload = () => i.decode().then(ok, ok); i.onerror = nein; i.src = s; });
    try { await Promise.race([Promise.all([hell, aus, bild].map(laden)), new Promise((_, nein) => setTimeout(nein, 4000))]); } catch { if (this.lauf === lauf) this.ende(true); return; }
    if (this.lauf !== lauf) return;
    const schicht = (ziel, src, t, stellen) => {
      const i = document.createElement('i'); i.style.backgroundImage = `url("${src}")`; i.style.setProperty('--b', `url("${new URL(src, document.baseURI)}")`); i.style.animationDelay = t + 's';
      if (stellen) { const m = stellen.map(([x, y, b = 3.2, h = 2.4]) => `radial-gradient(${pb(b)}% ${h}% at ${px(x)}% ${y}%,#000 45%,transparent)`).join(','); i.style.webkitMaskImage = m; i.style.maskImage = m; }
      ziel.append(i);
    };
    schicht(n, aus, 0); schicht(g, aus, 0);
    for (const [t, stellen] of [...w.dorflichter.filter(d => pano || d[1][0][0] > 0), ...this.lichter.map(l => w.lichterbaum && l[0] === 3.2 ? [3.2, [w.lichterbaum]] : l)]) { schicht(n, hell, this.tempo(t), stellen); if (!stellen) schicht(g, hell, this.tempo(t)); }
    // Alles liegt fertig gemalt unter der dunklen Decke, erst dann zieht sie ab: beide Bilder erscheinen im selben Moment
    await new Promise(ok => requestAnimationFrame(() => requestAnimationFrame(ok)));
    if (this.lauf !== lauf) return;
    this.klasse.add('los');
    this.uhr = setTimeout(() => this.ende(), 2250);
  },
  weiter() { if (D) this.ende(true); else this.hopp = true; },
  ende(flott) {                                   // Karte und Leiste fahren hoch, die Nacht blendet in die Tageszeit über
    if (!this.an || this.klasse.contains('hoch')) return;
    clearTimeout(this.uhr); this.lauf = null;
    if (flott) this.klasse.add('flott');
    this.klasse.add('hoch');
    this.uhr = setTimeout(() => this.fertig(), flott ? 1000 : 2050);
  },
  fertig() {
    this.klasse.remove('start', 'los', 'hoch', 'flott'); $('nachtbild').innerHTML = $('nachtboden').innerHTML = '';
    this.an = this.hopp = false; Leiste.jetzt = ''; Leiste.setze(); hintergrund(false); $('nav').inert = false;
    if (location.hash === '#willkommen') try { history.replaceState(null, '', '#heute'); } catch {}
    Wetter.pruefe();
  }
};
addEventListener('click', e => { if (Intro.an) { e.preventDefault(); e.stopPropagation(); Intro.weiter(); } }, true);
addEventListener('keydown', e => { if (Intro.an && ['Enter', ' ', 'Escape'].includes(e.key)) { e.preventDefault(); Intro.weiter(); } });

/* Tiefe beim Scrollen: Landschaft, Band und Text bewegen sich verschieden schnell */
let wartet = false;
const schiebe = (e, y) => { if (e) e.style.transform = y ? `translate3d(0,${y.toFixed(1)}px,0)` : ''; };
function tiefe() {
  wartet = false; Leiste.setze();
  if (breit()) { Wetter.pruefe(); return; }
  const s = still.matches ? 0 : Math.max(0, scrollY);
  if (offen) schiebe($('detail').querySelector('.band img'), still.matches ? 0 : Math.max(0, Math.min(Voll.an ? scrollY : $('detail').scrollTop, 230)) * .3);
  else if (tab === 'heute') {
    const q = Math.min(s, $('hero').offsetHeight);
    schiebe($('tief'), q * .32);
    schiebe($('sky'), q * .45);
    $('sky').style.opacity = q ? Math.max(0, 1 - q / 190) : '';
  } else schiebe($('v-' + tab).querySelector('.band img'), Math.min(s, 230) * .3);
  Wetter.pruefe();
}
const rollt = () => { if (!wartet) { wartet = true; requestAnimationFrame(tiefe); } };
addEventListener('scroll', rollt, { passive: true });
$('detail').addEventListener('scroll', rollt, { passive: true });

/* ---------- Bereiche ---------- */
/* Gut oder schlecht je Anlage: `wirkung` ist eine Liste aus lage, fuer (ids ihrer Anlagen) und satz, die am stärksten betroffene zuerst.
   Auf der Karte stehen nur die Einstufungen, auf der Seite auch die Gründe. Fehlt etwas, entfällt nur die Zeile */
const WIRKUNG = {
  gut: ['Eher gut', '<path d="M4 12.5l5 5L20 6.5"/>'],
  schlecht: ['Eher schlecht', '<path d="M12 5v14M5.5 12.5L12 19l6.5-6.5"/>'],
  gemischt: ['Gut und schlecht', '<path d="M4 8.5h15M15 4.5l4 4-4 4M20 15.5H5M9 11.5l-4 4 4 4"/>'],
  unklar: ['Noch unklar', '<path d="M8.5 9a3.5 3.5 0 1 1 5 3.2c-1 .5-1.5 1.2-1.5 2.3M12 18.6v.1"/>'],
  klein: ['Kaum spürbar', '<path d="M6 12h12"/>']
};
const reihe = l => l.length < 2 ? l.join('') : `${l.slice(0, -1).join(', ')} und ${l[l.length - 1]}`;
const anlagenNamen = ids => ids.map(i => D.anlagen.find(a => a.id === i)?.titel).filter(Boolean);
const wirkungen = n => (Array.isArray(n.wirkung) ? n.wirkung : []).filter(w => WIRKUNG[w?.lage] && Array.isArray(w.fuer) && anlagenNamen(w.fuer).length);
const wirkungZeichen = l => `<i aria-hidden="true"><svg viewBox="0 0 24 24">${WIRKUNG[l][1]}</svg></i>`;
/* Kurz wie in der Tal-App: ab vier Anlagen nur die ersten zwei. Alle stehen auf der Seite der Nachricht */
const kurz = m => m.length > 3 ? `${m.slice(0, 2).join(', ')} und ${m.length - 2} weitere` : reihe(m);
const jeLage = n => { const l = wirkungen(n); return [...new Set(l.map(w => w.lage))].map(g => [g, l.filter(w => w.lage === g)]); };
const wirkung = (n, art = 'span') => jeLage(n).map(([g, l]) => `<${art} class="wirkung w-${g}">${wirkungZeichen(g)}<span>${WIRKUNG[g][0]} für ${esc(kurz(anlagenNamen(l.flatMap(w => w.fuer))))}</span></${art}>`).join('');
const namenListe = m => `<ul class="namen">${m.map((a, i) => `<li data-lies="${esc(a)}">${i && i === m.length - 1 ? 'und ' : ''}${esc(a)}${i < m.length - 2 ? ',' : ''}</li>`).join(' ')}</ul>`;
const wirkungBox = n => wirkungen(n).length ? `<div class="block box deutung">${jeLage(n).map(([g, l]) => `<section class="w-${g}"><div class="wirkung">${wirkungZeichen(g)}<h2>${WIRKUNG[g][0]} für</h2></div>${l.map(w => `<div class="weshalb">${namenListe(anlagenNamen(w.fuer))}<p>${esc(w.satz)}</p></div>`).join('')}</section>`).join('')}</div>` : '';
const betrifft = (namen, art = 'span') => namen.length ? `<${art} class="trifft">Betrifft ${esc(kurz(namen))}</${art}>` : '';
const betroffen = (n, art) => betrifft(anlagenNamen(wirkungen(n).flatMap(w => w.fuer)), art);
/* Ändert die Nachricht auf Dauer etwas, oder bewegt sie vor allem kurz die Kurse? */
const DAUER = { ja: ['Ändert langfristig eher etwas', 'Eher ja.'], nein: ['Ändert langfristig eher nichts', 'Eher nein.'], offen: ['Langfristig noch offen', 'Das ist noch offen.'] };
const dauer = n => DAUER[n.langfristig?.lage] ? `<span class="wirkung dauer"><i aria-hidden="true"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/></svg></i><span>${DAUER[n.langfristig.lage][0]}</span></span>` : '';
const dauerBox = n => DAUER[n.langfristig?.lage] ? `<div class="block box"><h2>Ändert das langfristig etwas?</h2><p class="antwort">${DAUER[n.langfristig.lage][1]}</p><p>${esc(n.langfristig.satz)}</p></div>` : '';
const newsZeilen = (n, art) => betroffen(n, art) + wirkung(n) + dauer(n);
const newsKarte = n => `<a class="karte news" href="#${esc(n.id)}">${n.datum ? `<small>${datumJahr(n.datum)}</small>` : ''}<h3>${esc(n.titel)}</h3><p>${esc(n.zeile)}</p>${newsZeilen(n)}</a>`;
const karte = (e, extra = '') => `<a class="karte" href="#${esc(e.id)}"><div class="kopf"><h3>${esc(e.titel)}</h3>${extra}</div>${e.name ? `<p class="name">${esc(e.name)}</p>` : ''}<p>${esc(e.zeile)}</p></a>`;
/* Prozente meinen immer den Markt, nie ihr eigenes Ergebnis. Einmal ausführlich unter Anlagen, kurz bei jeder Anlage mit Prozentzahl */
const VERGLEICH = 'Das ist der Markt allgemein, nicht dein eigenes Plus oder Minus.';
const soLiestDu = `<div class="vergleich"><h2>So liest du die Zahlen</h2><p>Die Prozente zeigen, was sich am Markt seit dem Handelstag davor geändert hat. Gilt ein anderer Zeitraum, steht er dabei.</p><p><b>Das ist nicht dein eigenes Plus oder Minus.</b> Das siehst du in deinem Depot. Dort zählt der Preis, zu dem du gekauft hast.</p></div>`;
const marke = t => `<span class="marke">${t}</span>`;

/* Dein Weg: Stationen und Prozentwert stehen in inhalt.json. Ohne bestätigten Wert (null) erscheint keine Zahl */
function weg_(w) {
  if (!w) return '';
  const st = w.stationen.map(s => `<li class="${s.fertig ? 'erledigt' : ''}"><b>${esc(s.titel)}</b><span>${esc(s.zeile)}</span></li>`);
  st.splice(w.stationen.filter(s => s.fertig).length, 0, '<li class="jetzt"><b>Heute</b></li>');
  return `<section class="weg" aria-label="${esc(w.titel)}"><h2>${esc(w.titel)}</h2>${w.prozent == null ? '' : `<p class="anteil">Etwa ${esc(w.prozent)} Prozent des geplanten Geldes sind schon angelegt.</p>`}<p>${esc(w.zeile)}</p><ol>${st.join('')}</ol></section>`;
}

/* Zum Beobachten: Themen aus beobachten.json. Eigene Datei, damit die abendliche Aktualisierung sie nicht anfasst */
const themen = () => Array.isArray(Beob?.themen) ? Beob.themen : [];
const beobachten = () => themen().length ? `<section class="beobachten" aria-label="Zum Beobachten"><h2>Zum Beobachten</h2><div class="liste">${themen().map(t => karte(t)).join('')}</div></section>` : '';
/* Einschätzung je Thema aus inhalt.json, von der abendlichen Aktualisierung gepflegt. Darunter steht nur "Sprich vor jedem Kauf mit Ian.", der allgemeine Hinweis steht einmal unter Wissen */
const einschaetzung = id => (D.einschaetzungen || []).find(x => x.thema === id);
const einschaetzungBox = (e, hintergrund) => e ? `<div class="block box"><h2>Was heißt das für dich?</h2><span class="art">${esc(e.lage)}</span><p>${esc(e.fazit)}</p>${firmenListe([{ name: hintergrund ? 'Die gute Seite' : 'Das spricht dafür', was: e.dafuer }, { name: hintergrund ? 'Die schwierige Seite' : 'Das spricht dagegen', was: e.dagegen }, { name: 'Das könnte es ändern', was: e.wende }])}${hintergrund ? '' : '<p class="vorbehalt">Sprich vor jedem Kauf mit Ian.</p>'}<p class="klein">Stand: ${datumJahr(e.datum)}</p></div>` : '';
/* Ein Termin verschwindet von selbst, wenn sein Tag (bis) vorbei ist */
const firmenListe = l => `<ul class="beob">${l.map(f => `<li><b>${esc(f.name)}</b><span>${esc(f.was)}</span>${f.zahlen && abstand(f.bis) >= 0 ? `<span class="zahlen">${esc(f.zahlen)}</span>` : ''}</li>`).join('')}</ul>`;

/* Tagesstatus: sagt nur, ob sich das Lesen lohnt, nie, was sie mit dem Geld machen soll. Die Stufe steht in inhalt.json unter heute.status.
   Ein Termin am selben Tag hebt sie an. Ist der Stand zu alt, gibt es keine Stufe, nur das Datum der Nachrichten */
const STATUS = {
  ruhig: ['Ruhig', 'Heute musst du nichts lesen.', '<circle cx="12" cy="12" r="4.200"/><path d="M12 3.500v2M12 18.500v2M3.500 12h2M18.500 12h2M6 6l1.400 1.400M16.600 16.600L18 18M18 6l-1.400 1.400M7.400 16.600L6 18"/>'],
  wissen: ['Gut zu wissen', 'Gut zu wissen.', '<path d="M12 7.500C10.400 6 8 5.500 4 5.500v12c4 0 6.400.5 8 2 1.600-1.500 4-2 8-2v-12c-4 0-6.400.5-8 2zM12 7.500v12"/>'],
  wichtig: ['Wichtig', 'Heute wichtig.', '<path d="M6.500 20.500v-16M6.500 5.500c3.500-2 6.500 1.500 11 0v8c-4.500 1.500-7.500-2-11 0"/>']
};
const STUFEN = Object.keys(STATUS), HAKEN_RUND = '<path d="M7 12.500l3.500 3.500L17 8.500"/>', ZEICHEN_RUND = { wichtig: '<path d="M12 6.5v7M12 17.200v.1"/>', wissen: '<path d="M12 11v6.500M12 7v.1"/>' };
/* Samstags kommt nichts Neues, deshalb gilt der Freitag auch noch am Sonntag */
const frisch = () => { const n = -abstand(D.stand); return D.heute.status?.vom === D.stand && (n <= 1 || (n === 2 && heute().getDay() === 0)); };
function tagesstatus() {
  const s = frisch() && STATUS[D.heute.status.stufe] ? D.heute.status : null, h = D.heute.hinweis;
  const t = kommende().find(x => abstand(x.datum) === 0), n = s && [...D.nachrichten, ...beobachtet(), ...D.termine].find(x => x.id === s.ziel);
  const vomTermin = t && (t.wichtig ? 2 : 1), vonHeute = s ? STUFEN.indexOf(s.stufe) : -1, tGelesen = t && istGelesen(t), nGelesen = n && istGelesen(n);
  // Ein gelesener Termin macht Platz für eine ungelesene Nachricht. Ein wichtiger, zum Beispiel der eigene Kauf, bleibt den ganzen Tag vorn
  const termin = t && vomTermin >= vonHeute && !(tGelesen && !t.wichtig && n && !nGelesen && s.stufe !== 'ruhig');
  const fertig = termin ? tGelesen : nGelesen && s.stufe !== 'ruhig', mehr = h && abstand(h.bis) > 0 || (termin ? n && s.stufe !== 'ruhig' && !nGelesen : t && !tGelesen);
  const stufe = STUFEN[termin ? vomTermin : vonHeute], vom = `Die Nachrichten sind vom ${datum(D.stand)}.`;
  /* Gibt es etwas zu lesen, steht es als Karte da, dunkel wie in der Tal-App. Dieselbe Nachricht kommt dann unten in der Liste nicht noch einmal */
  const x = termin ? t : s && s.stufe !== 'ruhig' && n;
  const titel = fertig ? 'Das hast du schon gelesen.' : s || termin ? STATUS[stufe][1] : vom;
  const text = fertig ? (mehr ? 'Du kannst es hier jederzeit noch einmal ansehen.' : 'Mehr brauchst du heute nicht.') : termin ? (s ? D.heute.text : vom) : s ? D.heute.text : alt() ? 'Frag Ian, wenn du etwas Neues wissen möchtest.' : 'Neuere gibt es gerade nicht.';
  const wege = [];
  const dazu = (ziel, was) => { if (ziel !== x?.id && !wege.some(w => w[0] === ziel)) wege.push([ziel, was]); };
  if (n && s.stufe !== 'ruhig') dazu(n.id, n.titel);
  if (t) dazu(t.id, t.titel);
  if (h && abstand(h.bis) > 0) dazu(h.ziel, h.text);
  const istTermin = !!x?.betrifft, wohin = istTermin ? 'Mehr zum Termin' : fertig ? 'Noch einmal lesen' : 'Ganze Nachricht lesen';
  const ziel = x ? `<a class="karte dunkel ziel" href="#${esc(x.id)}"><h3>${esc(termin ? x.heute : x.titel)}</h3><p>${esc(x.zeile)}</p>${istTermin ? betrifft(x.betrifft.filter(b => !b.startsWith('Nicht')).map(b => b.replace(/^Alle/, 'alle')), 'p') : newsZeilen(x, 'p')}<span class="mehrlesen">${wohin}</span></a>` : '';
  statusZiel = x && !termin ? x.id : null;
  return `<section class="status ${x ? `frei ${fertig ? 'ruhig' : stufe}` : stufe || 'ohne'}" aria-label="So ist es heute">${x ? `<div class="stufe"><svg viewBox="0 0 24 24" aria-hidden="true">${fertig ? HAKEN_RUND : ZEICHEN_RUND[stufe]}</svg><h2>${esc(titel)}</h2></div>`
    : `${stufe ? `<p class="stufe"><i aria-hidden="true"><svg viewBox="0 0 24 24">${STATUS[stufe][2]}</svg></i>${STATUS[stufe][0]}</p>` : ''}<h2>${esc(titel)}</h2>`}${text ? `<p>${esc(text)}</p>` : ''}${ziel}${wege.map(w => `<a class="hinweis" href="#${esc(w[0])}"><span>${esc(w[1])}</span></a>`).join('')}</section>`;
}
let statusZiel = null; // Nachricht, die oben schon als Karte steht
const newsListe = () => D.nachrichten.filter(n => n.id !== statusZiel).map(newsKarte).join('');

/* Thema der Woche: steht auf der Startseite direkt unter dem Status, bis sie es gelesen hat. Danach nur noch unter Wissen. Fällt eine Ausgabe aus, längstens zwei Wochen */
function wochenweg() {
  const w = wochenthemen().find(x => -abstand(x.datum) < 14);
  return w && !istGelesen(w) ? `<a class="wochenweg" href="#${esc(w.id)}"><span><small>Thema der Woche</small><b>${esc(w.titel)}</b></span></a>` : '';
}
const oben = () => tagesstatus() + wochenweg();

function zeichne() {
  const k = kommende();
  $('heute-karte').innerHTML = `<div id="besuch" class="besuch" hidden></div><div id="oben">${oben()}</div>
    <div class="liste" id="news">${newsListe()}</div>
    ${Post.frage(Speicher.lies('bescheid'))}${Extra.tagebuch(D.tagebuch)}<p class="stand">Stand: ${esc(D.standText)}</p><p class="schluss" id="schluss">${schluss()}</p>`;
  zeichneBesuch();
  if ($('tb-mehr')) $('tb-mehr').onclick = () => { Extra.alleTage(); zeichne(); };
  $('gleich').innerHTML = k[0] ? `<a href="#${esc(k[0].id)}"><small>Als Nächstes</small><b>${datum(k[0].datum)}, ${inTagen(k[0].datum).replace(/^./, c => c.toLowerCase())}</b><span>${esc(k[0].titel)}</span></a>` : '';

  const gross = k[0], hinweis = t => t.unbestaetigt ? marke('Noch offen') : t.wichtig ? marke('Wichtig') : '';
  const neu = (D.geaendert || []).filter(g => -abstand(g.datum) <= 30).slice(0, 3);
  const anders = neu.length ? `<section class="anders" aria-label="Das hat sich geändert"><h2>Das hat sich geändert</h2>${neu.map(g => `<a class="karte" href="#${esc(g.ziel)}"><h3>${esc(g.titel)}</h3>
    <dl><div class="war"><dt>Vorher</dt><dd>${esc(g.vorher)}</dd></div><div><dt>Jetzt</dt><dd>${esc(g.jetzt)}</dd></div></dl><p>${esc(g.warum)}</p></a>`).join('')}</section>` : '';
  $('v-termine').innerHTML = `${band()}<h1>Was jetzt kommt.</h1><div class="liste">${gross ? `
    <a class="karte dunkel" href="#${esc(gross.id)}"><p class="gross">${datumJahr(gross.datum)}</p><div class="kopf"><h3>${esc(gross.titel)}</h3>${hinweis(gross)}</div><p>${esc(gross.zeile)}</p><p class="count">${inTagen(gross.datum)}</p><span class="naehe" aria-hidden="true" style="--n:${naehe(gross.datum)}"><i></i></span></a>
    ${anders}${k.filter(t => t !== gross).map(t => `<a class="karte" href="#${esc(t.id)}"><div class="kopf"><h3>${datumJahr(t.datum)}</h3>${hinweis(t)}</div><p>${esc(t.titel)}</p></a>`).join('')}`
    : '<p>Gerade steht nichts an.</p>'}</div><p class="stand">Stand: ${esc(D.standText)}</p>`;

  $('v-anlagen').innerHTML = `${band()}<h1>Deine Anlagen.</h1>${weg_(D.weg)}<section class="eigene" aria-label="Das gehört dir"><h2>Das gehört dir</h2><div class="liste">${D.anlagen.map(a => karte(a, a.vielLos && !alt() ? marke('Viel los') : '')).join('')}</div></section>${soLiestDu}${beobachten()}<p class="stand">Stand: ${esc(D.standText)}</p>`;

  const w = D.wissen;
  $('v-wissen').innerHTML = `${band()}<h1>Gut zu wissen.</h1><div class="liste">${karte(w.sturm).replace('karte', 'karte dunkel')}${karte(w.ausblick)}${Extra.jahreKarte() ? karte(Extra.jahreKarte()) : ''}</div>
    <section class="beobachten" id="faktheute" aria-label="Fakt des Tages"></section>
    ${wochenthemen().length ? `<section class="beobachten" aria-label="Thema der Woche"><h2>Thema der Woche</h2><div class="liste">${wochenthemen().slice(0, 4).map(t => karte(t)).join('')}</div></section>` : ''}
    <div class="begriffe"><h2>Begriffe</h2>${w.begriffe.map((b, i) => `<div class="begriff"><button type="button" id="b${i}" aria-expanded="false" aria-controls="f${i}">${esc(b.frage)}</button><div class="falte" id="f${i}"><p>${esc(b.antwort)}</p></div></div>`).join('')}</div>
    <div class="begriffe" id="fakten"></div>
    ${briefe().length ? `<div class="begriffe" id="briefe"><h2>Deine Briefe</h2>${briefe().map((b, i) => `<div class="begriff"><button type="button" id="p${i}" aria-expanded="false" aria-controls="q${i}">${esc(b.titel)}</button><div class="falte" id="q${i}"><div>${briefText(b)}</div></div></div>`).join('')}</div>` : ''}
    <div class="begriffe"><div class="mitbild"><img src="icon-192.png" alt="" width="64" height="64"><h2>${esc(w.handy.titel)}</h2></div>${w.handy.anleitungen.map((a, i) => `<div class="begriff"><button type="button" id="h${i}" aria-expanded="false" aria-controls="g${i}">${esc(a.frage)}</button><div class="falte" id="g${i}"><ol>${a.schritte.map(s => `<li>${esc(s)}</li>`).join('')}</ol></div></div>`).join('')}</div>
    ${Post.einstellung()}
    <p class="stand">Stand: ${esc(D.standText)}</p><p class="liebe">${esc(w.gruss)}</p>
    <p class="nennung hinweise">Die Nachrichten und Einschätzungen schreibt eine KI. Sie sind keine Kaufempfehlung, und es kann auch anders kommen.</p>
    <p class="nennung">Fuchs: PixelMannen (CC0), Animation: tomkranis (<a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener noreferrer">CC BY 4.0</a>), glTF: AsoboStudio und scurest, bearbeitet.</p>`;
  zeichneFakten();
}
$('v-wissen').addEventListener('click', e => {
  const b = e.target.closest('.begriff > button'); if (!b) return;
  b.setAttribute('aria-expanded', b.parentNode.classList.toggle('auf'));
  if (b.closest('#briefe')) { briefGelesen(briefe()[+b.id.slice(1)]); leuchten(); }
});

/* ---------- Mitteilungen ---------- */
async function postKlick(el) {
  const was = el.dataset.post, an = was === 'ein' || (was === 'schalter' && el.checked);
  if (was === 'nein') { Speicher.merke('bescheid', 'nein'); zeichne(); return; }
  el.disabled = true;
  try {
    if (!an) { await Post.aus(); melde('Mitteilungen sind aus.'); }
    else if (await Post.ein() === 'ja') { Speicher.merke('bescheid', 'ja'); melde('Alles klar, ich sage dir Bescheid.'); }
    else { Speicher.merke('bescheid', 'nein'); melde('In Ordnung, dann bleibt es still.'); }
  } catch (e) { console.error(e); melde('Das hat gerade nicht geklappt. Versuch es bitte später noch einmal.'); }
  zeichne();
}
document.addEventListener('click', e => { const b = e.target.closest('button[data-post]'); if (b) postKlick(b); });
document.addEventListener('change', e => { if (e.target.dataset?.post === 'schalter') postKlick(e.target); });

/* ---------- Einzelseiten ---------- */
const block = (t, x) => `<div class="block"><h2>${t}</h2><p>${esc(x)}</p></div>`;
const box = (t, x) => `<div class="block box"><h2>${t}</h2>${x}</div>`;
const p = x => `<p>${esc(x)}</p>`;
const quellen = q => q?.length ? `<div class="quellen">${q.length > 1 ? 'Quellen' : 'Quelle'}${q.map(x => /^https:\/\//.test(x.url) ? `<a href="${esc(x.url)}" target="_blank" rel="noopener noreferrer">${esc(x.name)}</a>` : '').join('')}</div>` : '';

/* Rückblick je Anlage aus inhalt.json: die fünf neuesten Einträge, nichts älter als 60 Tage. Gibt es keinen, fehlt der Kasten */
function rueckblick(id) {
  const l = (Array.isArray(D.rueckblick) ? D.rueckblick : []).filter(e => e.fuer.includes(id) && tag(D.stand) - tag(e.datum) < 61 * 864e5).sort((x, y) => tag(y.datum) - tag(x.datum)).slice(0, 5);
  return l.length ? box('Was war in den letzten Wochen?', `<ul class="rueck">${l.map(e => `<li><b data-lies="${datum(e.datum)} ${tag(e.datum).getFullYear()}">${datumJahr(e.datum)}</b><span>${esc(e.satz)}</span><a href="${esc(e.quelle.url)}" target="_blank" rel="noopener noreferrer">Quelle: ${esc(e.quelle.name)}</a></li>`).join('')}</ul>`) : '';
}
/* Was steht an? Die Termine nennen unter "betrifft" schon ihre Anlagen. Zuerst zählt, was in den nächsten 60 Tagen wichtig ist,
   dann, was die Anlage an erster Stelle nennt, dann das Nächste. Vier stehen offen da, der Rest zum Aufklappen */
const trifft = (t, a) => t.betrifft.includes(a.titel) || (t.betrifft.includes('Alle deine ETFs') && a.id !== 'a-nvidia');
const terminZeile = t => `<li><a href="#${esc(t.id)}"><p class="tag" data-lies="${datum(t.datum)} ${tag(t.datum).getFullYear()}${t.unbestaetigt ? ' (nicht bestätigt)' : ''}">${datumJahr(t.datum)}${t.unbestaetigt ? marke('Noch offen') : ''}</p><p class="was">${esc(t.titel)}</p><p>${esc(t.zeile)}</p></a></li>`;
function stehtAn(a) {
  const alle = kommende().filter(t => trifft(t, a)), rang = t => t.wichtig && abstand(t.datum) <= 60 ? 0 : t.betrifft[0] === a.titel ? 1 : 2;
  const oben = [...alle].sort((x, y) => rang(x) - rang(y)).slice(0, 4), liste = l => `<ul class="anstehend">${l.map(terminZeile).join('')}</ul>`;
  const rest = alle.filter(t => !oben.includes(t));
  return alle.length ? box('Was steht an?', liste(alle.filter(t => oben.includes(t))) + (rest.length ? `<details class="mehr-dazu"><summary>Weitere Termine</summary>${liste(rest)}</details>` : '')) : '';
}
/* Kettenreaktion bei wichtigen Nachrichten: von der Nachricht bis zu ihren Anlagen. Gibt es keine echte Kette, ist kette null */
const kette = l => Array.isArray(l) && l.length ? box('So hängt es zusammen', `<ol class="kette">${l.map(s => `<li><b>${esc(s.was)}</b><span>${esc(s.warum)}</span></li>`).join('')}</ol>`) : '';
/* Andere Firmen, die dieselbe Nachricht trifft. Sie gehören ihr nicht einzeln, deshalb nur ein Satz und keine Einstufung */
const haengtDran = n => Array.isArray(n.dran) && n.dran.length ? box('Wer hängt noch dran?', firmenListe(n.dran.map(d => ({ name: d.name, was: d.satz })))) : '';
const frag = x => `<button type="button" class="frag" data-thema="${esc(x)}">Frag Ian</button>`;

function seite(id) {
  const n = [...D.nachrichten, ...beobachtet()].find(x => x.id === id), t = D.termine.find(x => x.id === id), a = D.anlagen.find(x => x.id === id);
  const s = D.wissen.sturm, o = D.wissen.ausblick;
  const wt = (D.wochenthemen || []).find(x => x.id === id);
  if (wt) return ['wissen', wt.titel, `<p class="wann" data-lies="Thema der Woche">Thema der Woche, ${datumJahr(wt.datum)}</p>` + block('Was war los?', wt.passiert) + box('Warum ist das wichtig?', p(wt.warum)) + box('Was kann daraus werden?', p(wt.folgen))
    + box('Was heißt das für dich?', p(wt.fuerDich)) + (wt.begriffe?.length ? box('Kurz erklärt', firmenListe(wt.begriffe)) : '') + quellen(wt.quellen) + frag(wt.titel)];
  const zumThema = n?.thema && themen().find(x => x.id === n.thema);
  if (n) return [n.thema ? 'anlagen' : 'heute', n.titel, (n.thema ? `<p class="wann" data-lies="Zum Beobachten">Zum Beobachten, ${datumJahr(n.datum)}</p>` : n.datum ? `<p class="wann" data-lies="${datum(n.datum)} ${tag(n.datum).getFullYear()}">${datumJahr(n.datum)}</p>` : '') + wirkungBox(n) + dauerBox(n) + block('Was ist passiert?', n.passiert) + kette(n.kette)
    + box('Was heißt das für dich?', p(n.fuerDich)) + haengtDran(n)
    + box('Wie geht es weiter?', `<span class="art">Steht fest</span>${p(n.fest)}<span class="art">Einschätzung</span>${p(n.einschaetzung)}`)
    + (zumThema ? `<a class="hinweis" href="#${esc(zumThema.id)}"><span>Mehr über ${esc(zumThema.titel)}</span></a>` : '') + quellen(n.quellen) + frag(n.titel)];
  if (t) { const d = tag(t.datum); return ['termine', t.titel,
    `<p class="wann" data-lies="${esc(`${WOCHENTAGE[d.getDay()]}, ${datumJahr(t.datum)}${t.uhrzeit ? `, ${t.uhrzeit}` : ''}${t.unbestaetigt ? ' (nicht bestätigt)' : ''}`)}">${WOCHENTAGE[d.getDay()]}, ${datumJahr(t.datum)}${t.uhrzeit ? `, ${esc(t.uhrzeit)}` : ''}${t.unbestaetigt ? ' (nicht bestätigt)' : ''}${abstand(t.datum) >= 0 ? `<br>${inTagen(t.datum)}` : '<br>Schon vorbei'}</p>`
    + (g => g ? box('Das hat sich geändert', `<dl><div class="war"><dt>Vorher</dt><dd>${esc(g.vorher)}</dd></div><div><dt>Jetzt</dt><dd>${esc(g.jetzt)}</dd></div></dl>${p(g.warum)}`) : '')((D.geaendert || []).find(g => g.ziel === id && -abstand(g.datum) <= 90))
    + block('Worum geht es?', t.worum) + box('Gut wäre', p(t.gut)) + box('Weniger gut wäre', p(t.wenigerGut))
    + (t.tun ? box('Was du tun kannst', p(t.tun)) : '')
    + box('Das betrifft', `<div class="chips">${t.betrifft.map(b => `<span>${esc(b)}</span>`).join('')}</div>`) + quellen(t.quellen) + frag(t.titel)]; }
  if (a) return ['anlagen', a.titel, block('Wie ist die Lage?', a.zeile) + (/Prozent/.test(a.zeile) ? `<p class="vergleich kurz">${VERGLEICH}</p>` : '') + box('Was ist das?', p(a.was) + (a.imDepot ? `<div class="imdepot"><b>So heißt das in deinem Depot</b><span>${esc(a.imDepot)}</span></div>` : '')) + box('Worauf achten?', p(a.achten)) + stehtAn(a) + Extra.zusammenhang(a.id) + rueckblick(a.id) + Extra.wald(a.id) + quellen(a.quellen) + frag(a.titel)];
  const th = themen().find(x => x.id === id);
  const neueste = th && beobachtet().find(x => x.thema === th.id);
  const es_ = th && einschaetzung(th.id), alleQuellen = th && [...th.quellen, ...(es_?.quellen || [])].filter((q, i, l) => l.findIndex(x => x.url === q.url) === i);
  if (th) return ['anlagen', th.titel, `<div class="block">${p(th.einleitung)}</div><div class="block box">${p(th.hinweis)}</div>` + einschaetzungBox(es_, th.hintergrund)
    + (th.abschnitte || []).map(a => box(esc(a.titel), (a.text ? p(a.text) : '') + (a.punkte ? firmenListe(a.punkte) : ''))).join('')
    + (neueste ? box('Was war zuletzt los?', `<span class="art">${datumJahr(neueste.datum)}</span>${p(neueste.passiert)}<a class="hinweis" href="#${esc(neueste.id)}"><span>Ganze Nachricht lesen</span></a>`) : '')
    + (th.firmen?.length ? box('Diese Firmen', firmenListe(th.firmen)) : '')
    + (th.boerse?.length ? box('Vielleicht bald an der Börse', firmenListe(th.boerse)) : '') + `<p class="klein">Stand: ${esc(th.stand)}</p>` + quellen(alleQuellen) + frag(th.titel)];
  if (id === 'w-jahre') return Extra.jahreSeite();
  if (id === s.id) return ['wissen', s.titel, `<div class="block">${p(s.einleitung)}</div>`
    + box('Unsere Regeln', `<ul>${s.regeln.map(r => `<li><b>${esc(r.titel)}</b><span>${esc(r.text)}</span></li>`).join('')}</ul>`)
    + (s.fragen ? box('Drei Fragen, bevor du etwas tust', `<ol class="fragen">${s.fragen.map(f => `<li>${esc(f)}</li>`).join('')}</ol>`) : '') + `<div class="block">${p(s.schluss)}</div>`];
  if (id === o.id) { const li = l => `<ul>${l.map(x => `<li>${esc(x)}</li>`).join('')}</ul>`;
    return ['wissen', o.titel, `<div class="block">${p(o.einleitung)}</div>` + box('Was dafür spricht', li(o.dafuer)) + box('Was dagegen spricht', li(o.dagegen)) + box('Was heißt das für dich?', p(o.fuerDich)) + quellen(o.quellen)]; }
  return null;
}

/* Die Karte wächst zur ganzen Seite und schrumpft beim Schließen zurück */
function ausschnitt(id) {
  const k = document.querySelector(`#v-${tab} a[href="#${CSS.escape(id)}"]`), d = $('detail').getBoundingClientRect();
  if (!k) return 'inset(12% 6% 12% 6% round 26px)';
  const r = k.getBoundingClientRect(), g = v => Math.max(0, v).toFixed(1) + 'px';
  if (r.bottom < 0 || r.top > d.height) return 'inset(40% 6% 40% 6% round 26px)';
  return `inset(${g(r.top)} ${g(d.right - r.right)} ${g(d.bottom - r.bottom)} ${g(r.left - d.left)} round 26px)`;
}
/* Geöffnete Seiten scrollen am Handy als ganze Seite. Nur dann färbt das iPhone die Leiste hinter der Uhr mit */
history.scrollRestoration = 'manual';
const Voll = {
  an: false, start: 0, pos: null,
  ein(id) {
    if (this.an || breit() || !offen || (id && offen !== id)) return;
    const d = $('detail'), s = d.scrollTop; this.start = scrollY; this.an = true;
    document.documentElement.classList.add('voll'); scrollTo(0, s); tiefe();
  },
  aus() {
    if (!this.an) return; const s = this.pos ?? scrollY; this.an = false; this.pos = null;
    document.documentElement.classList.remove('voll'); $('detail').style.top = this.start + 'px'; $('detail').scrollTop = s; scrollTo(0, this.start);
  }
};
function hintergrund(aus) { for (const t of TABS) $('v-' + t).inert = aus; }
let anim = null;
function oeffne(id, inhalt) {
  const d = $('detail'), war = offen; offen = id;
  anim?.cancel(); anim = null; rollt();
  d.innerHTML = `${band()}<button type="button" class="zurueck" id="zurueck">${breit() ? 'Schließen' : 'Zurück'}</button><h1 id="d-titel" tabindex="-1">${esc(inhalt[1])}</h1>${Extra.knopf}${inhalt[2]}`;
  Extra.stopp(); Extra.regler();
  document.querySelectorAll('.karte.offen').forEach(k => k.classList.remove('offen')); document.querySelector(`#v-${tab} a.karte[href="#${CSS.escape(id)}"]`)?.classList.add('offen');
  d.style.top = breit() ? '' : scrollY + 'px'; d.hidden = false; d.scrollTop = 0; if (Voll.an) scrollTo(0, 0); if (!breit()) hintergrund(true);
  $('zurueck').onclick = schliessen;
  if (!still.matches && breit()) {
    if (!war) d.animate({ opacity: [0, 1], transform: ['translateX(40px) scale(.98)', 'none'] }, { duration: 460, easing: 'cubic-bezier(.22,.8,.24,1)' });
    for (const [i, e] of [...d.children].slice(1).entries()) e.animate({ opacity: [0, 1], transform: ['translateY(12px)', 'none'] }, { duration: 360, delay: 60 + Math.min(i, 5) * 35, easing: 'ease-out', fill: 'backwards' });
  } else if (!still.matches && !war) {
    d.animate({ clipPath: [ausschnitt(id), 'inset(0px 0px 0px 0px round 0px)'] }, { duration: 460, easing: 'cubic-bezier(.22,.8,.24,1)' }).onfinish = () => Voll.ein(id);
    for (const [i, e] of [...d.children].slice(1).entries()) e.animate({ opacity: [0, 1], transform: ['translateY(14px)', 'none'] }, { duration: 380, delay: 90 + Math.min(i, 5) * 35, easing: 'ease-out', fill: 'backwards' });
  }
  if (still.matches || war) Voll.ein(id);
  $('d-titel').focus({ preventScroll: true });
  Wetter.pruefe();
}
function zu() {
  if (!offen) return;
  Voll.aus();
  const d = $('detail'), id = offen; offen = null; rollt(); hintergrund(false); Extra.stopp(); document.querySelectorAll('.karte.offen').forEach(k => k.classList.remove('offen'));
  const ende = () => { if (!offen) { d.hidden = true; d.innerHTML = ''; } };
  document.querySelector(`#v-${tab} a[href="#${CSS.escape(id)}"]`)?.focus({ preventScroll: true });
  if (still.matches) ende();
  else {
    anim = breit() ? d.animate({ opacity: [1, 0], transform: ['none', 'translateX(30px) scale(.985)'] }, { duration: 240, easing: 'ease-in', fill: 'forwards' }) : d.animate({ clipPath: ['inset(0px 0px 0px 0px round 0px)', ausschnitt(id)], opacity: [1, 1, 0] }, { duration: 360, easing: 'cubic-bezier(.4,0,.2,1)', fill: 'forwards' });
    anim.onfinish = () => { ende(); anim?.cancel(); anim = null; };
  }
  Wetter.pruefe();
}
function schliessen() {
  const vorher = location.hash; if (Voll.an) Voll.pos = scrollY;
  if (breit()) { history.replaceState(null, '', '#' + tab); weg(); return; }
  if (!ausApp) { location.hash = tab; return; }
  history.back();
  setTimeout(() => { if (location.hash === vorher && (offen || blatt)) location.hash = tab; }, 250);
}

/* ---------- Wege durch die App ---------- */
function zeige(neu) {
  const i = TABS.indexOf(neu);
  $('pill').style.transform = `translateX(${i * 100}%)`;
  document.querySelectorAll('#nav a').forEach((a, n) => n === i ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  if (neu === tab && !$('v-' + neu).hidden) return;
  const richtung = i > TABS.indexOf(tab) ? 1 : -1;
  merke[tab] = Voll.an ? Voll.start : scrollY; tab = neu; rollt();
  for (const t of TABS) $('v-' + t).hidden = t !== neu && !(breit() && t === 'heute');
  document.documentElement.dataset.tab = neu;
  if (Voll.an) Voll.start = merke[neu] || 0; else scrollTo(0, merke[neu] || 0);
  if (!still.matches) (breit() && neu === 'heute' ? $('boden') : $('v-' + neu)).animate({ opacity: [0, 1], transform: [`translateX(${richtung * 22}px)`, 'none'] }, { duration: 360, easing: 'cubic-bezier(.22,.8,.24,1)' });
  if (!still.matches) [...$('v-' + neu).querySelectorAll('.karte')].slice(0, 8).forEach((k, n) => k.animate({ opacity: [0, 1], transform: ['translateY(12px)', 'none'] }, { duration: 420, delay: 60 + n * 45, easing: 'cubic-bezier(.22,.8,.24,1)', fill: 'backwards' }));
  tiefe();
}
function weg() {
  const h = location.hash.slice(1), v = h.match(/^bild-(morgen|mittag|abend|nacht)-(ruhig|bewegt)(-dorf)?$/);
  if (blatt !== h) blattZu();
  if (h === 'willkommen') { zu(); zeige('heute'); Intro.spiele(); return; }
  if (h === 'fakt') { zu(); zeige('wissen'); oeffneBlatt('fakt'); return; }
  if (h === 'neu') { zu(); zeige('heute'); oeffneBlatt('neu'); return; }
  if (h === 'brief' && briefe().length) { zu(); zeige('heute'); oeffneBlatt('brief'); return; }
  const fest = h.startsWith('tag-') && B.tage.find(t => 'tag-' + t.id === h);
  if (fest) { vorschauTag = fest.id; if (fest.feuerwerk) { vorschau = ['nacht', 'ruhig']; vorschauDorf = true; } zu(); zeige('heute'); landschaft(); Wetter.pruefe(); return; } // z. B. #tag-silvester
  if (v) { vorschau = [v[1], v[2]]; vorschauDorf = !!v[3]; zu(); zeige('heute'); landschaft(); Wetter.pruefe(); return; } // Vorschau aller Bilder, z. B. #bild-abend-bewegt
  const inhalt = seite(h);
  if (inhalt) {
    if (offen === h) return;
    if (!offen || inhalt[0] !== tab) zeige(inhalt[0]);
    oeffne(h, inhalt);
    gesehen(mitteilungen().filter(x => x.ziel === h)); gelesen(h);
  } else { zu(); zeige(TABS.includes(h) ? h : 'heute'); }
}
addEventListener('hashchange', weg);
document.addEventListener('click', e => {
  const a = e.target.closest('a[href^="#"]'); if (!a) return;
  if (a.closest('#nav')) {
    const ziel = a.hash.slice(1);
    if (ziel === tab && !offen) { e.preventDefault(); scrollTo({ top: 0, behavior: still.matches ? 'auto' : 'smooth' }); }
  } else ausApp = true;
});
addEventListener('keydown', e => { if (!e.metaKey && !e.ctrlKey && !e.altKey) document.documentElement.classList.add('tastatur'); if (e.key === 'Escape' && (offen || blatt)) schliessen(); });
addEventListener('pointerdown', () => document.documentElement.classList.remove('tastatur'), true);
document.addEventListener('touchstart', () => {}, { passive: true }); // lässt :active auf dem iPhone wirken

/* ---------- Start ---------- */
let gezeichnet = '';
function auffrischen() {
  if (!D) return;
  besuch(); landschaft();
  if (gezeichnet !== String(heute())) { gezeichnet = String(heute()); zeichne(); }
  Wetter.pruefe();
}
document.addEventListener('visibilitychange', auffrischen);
// Zurück in der App: Farbe hinter der Uhr immer neu melden, auch wenn sie gleich geblieben ist
for (const [o, e] of [[document, 'visibilitychange'], [window, 'pageshow']]) o.addEventListener(e, () => { if (D && !document.hidden) { Leiste.setze(); Leiste.melde(); } });
/* War die App lange im Hintergrund, lädt sie sich neu, sobald neue Nachrichten da sind. Nie, während sie gerade liest */
/* Nach mehr als vier Stunden Pause auch dann, wenn etwas offen ist: Sonst führt die Mitteilung am Morgen in die alten Nachrichten */
let geladen = Date.now(), verlassen = Date.now();
document.addEventListener('visibilitychange', () => {
  if (document.hidden) verlassen = Date.now();
  const lange = Date.now() - verlassen > 144e5;
  if (document.hidden || !D || Date.now() - geladen < 18e5) return;
  geladen = Date.now(); geprueft = false; zeichneBesuch();
  lade('inhalt.json').then(d => { geprueft = d.stand === D.stand; zeichneBesuch(); if (d.stand !== D.stand && (lange || (!offen && !blatt)) && !Intro.an && !document.hidden) { if (!lange) try { sessionStorage.setItem('ohne-start', '1'); } catch {} location.reload(); } }).catch(() => {});
});
still.addEventListener('change', () => { if (D) landschaft(); tiefe(); Wetter.pruefe(); });
addEventListener('resize', () => { if (Winter.laeuft()) Winter.mass(); if (SchneeHaus.laeuft()) SchneeHaus.mass(); if (Leben.laeuft()) Leben.mass(); Arbeiter.mass(); Feuerwerk.mass(); if (Himmel.laeuft()) Himmel.mass(); });
/* Fenster wird breit oder schmal: Bilder, Leinwände und Seiten neu ordnen */
breitMq.addEventListener('change', () => {
  Voll.aus(); klasseBreit(); $('detail').style.top = ''; if (!D) return; const o = offen;
  if (o) { offen = null; $('detail').hidden = true; $('detail').innerHTML = ''; hintergrund(false); }
  for (const t of TABS) $('v-' + t).hidden = t !== tab && !(breit() && t === 'heute');
  $('tief').style.transform = ''; Winter.stop(); schneeStop(true); Himmel.stop(); bild = ''; landschaft(); tiefe(); Wetter.pruefe();
  if (o) { const i = seite(o); if (i) oeffne(o, i); }
});
/* Maus bewegt die Landschaft ganz leicht, Pfeiltasten wechseln den Bereich */
let zx = 0, zy = 0, ax = 0, ay = 0, schwebt = false;
function schwebe() { if (!breit()) { schwebt = false; return; } ax += (zx - ax) * .06; ay += (zy - ay) * .06; $('tief').style.transform = `translate3d(${ax.toFixed(2)}px,${ay.toFixed(2)}px,0)`; schwebt = Math.abs(zx - ax) + Math.abs(zy - ay) > .05; if (schwebt) requestAnimationFrame(schwebe); }
addEventListener('pointermove', e => { if (!breit() || still.matches || e.pointerType !== 'mouse') return; zx = (.5 - e.clientX / innerWidth) * 16; zy = (.5 - e.clientY / innerHeight) * 9; if (!schwebt) { schwebt = true; requestAnimationFrame(schwebe); } });
addEventListener('keydown', e => { if (!breit() || blatt || Intro.an || e.metaKey || e.ctrlKey || e.altKey || e.target.matches?.('input')) return; const n = TABS.indexOf(tab) + ({ ArrowRight: 1, ArrowLeft: -1 }[e.key] || 0); if (n !== TABS.indexOf(tab) && TABS[n]) location.hash = TABS[n]; });
setInterval(auffrischen, 60000);

const lade = f => fetch(f, { cache: 'no-cache' }).then(r => { if (!r.ok) throw new Error(f); return r.json(); });
// Schon in index.html entschieden, damit vorher nichts aufblitzt
const auftakt = document.documentElement.classList.contains('start');
if (auftakt) Intro.zeige(); else $('zoom').classList.add('heran');
Promise.all([...['inhalt', 'landschaften', 'fakten', 'tage'].map(f => lade(f + '.json')), ...['drin', 'jahre', 'beobachten'].map(f => lade(f + '.json').catch(() => null))]).then(([d, l, f, b, drin, jahre, beob]) => {
  Extra.laden(drin, jahre); D = d; L = l; F = f; B = b; Beob = beob; neuesStart(); auffrischen(); weg(); Post.start(zeichne);
  if (auftakt && location.hash !== '#willkommen') Intro.spiele();
}).catch(e => {
  console.error(e); Intro.ende(true);
  $('heute-karte').innerHTML = '<div class="fehler"><h2>Gerade klappt es nicht.</h2><p>Bitte öffne die Seite gleich noch einmal.</p></div>';
});
}

/* Quer gehaltenes Handy: Bild bis ganz an den Rand, auch neben der Kamera */
{
  const q = matchMedia('(orientation:landscape) and (max-height:500px) and (pointer:coarse)'), v = document.querySelector('meta[name=viewport]');
  const um = () => { v.content = 'width=device-width, initial-scale=1' + (q.matches ? ', viewport-fit=cover' : ''); if (q.matches) Extra.stopp(); };
  q.addEventListener('change', um); um();
}
