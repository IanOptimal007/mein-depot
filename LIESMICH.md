# Werkstatt für „Mein Tal“

Hier liegen die 3D-Quellen der App. Dieser Zweig (`werkstatt`) gehört nicht zur Seite. Die Seite liegt im Zweig `main`.
**Nichts Privates hineinschreiben, das Repository ist öffentlich.**

## Einrichten

Die Skripte erwarten feste Pfade:

```
git clone --single-branch -b werkstatt https://github.com/IanOptimal007/mein-depot /home/claude/blend
git clone --single-branch -b main https://github.com/IanOptimal007/mein-depot /home/claude/mein-depot
cd /home/claude/blend && python3 -m venv v && v/bin/pip install bpy numpy      # Blender als Python-Paket, zuletzt 5.3
pip install --break-system-packages opencv-python-headless numpy pillow OpenEXR playwright
cd berg && gcc -O3 -march=native -ffast-math ero.c -o ero -lm && gcc -O3 -march=native -ffast-math therm.c -o therm -lm && python3 hoehe.py
../v/bin/python berg.py 1.15 8 karte && cd .. && python3 karte.py             # Entfernung und Höhe der Berge
```

## Bilder rechnen (2 Kerne, kein Grafikchip)

| Schritt | Aufruf | Dauer |
| --- | --- | --- |
| Vordergrund einer Jahreszeit, breit | `v/bin/python tal_s.py 1.15 24 <stimmung> <fr/so/he>` → `saison/<sa>/<stimmung>.png`, Himmel und Berge durchsichtig | 12 bis 20 Min. je Bild |
| Berge | `cd berg && ../v/bin/python berg.py 1.15 32 <stimmung> <sa>` | 2 bis 3 Min. |
| Himmelsfarben | `himmel_<sa>.json`: je Stimmung oben, Mitte, unten, Sonne (RGB) und Lage der Sonne. Fehlt eine, gilt die aus `sky.py` | |
| Zusammensetzen | `python3 zusammen.py <sa> <Bilderordner> [stimmungen]` schreibt `weit/*.jpg` und die Handybilder (Ausschnitt ab 0,8 von 2,55 Breiten) | 10 Sek. |
| Himmelsmasken | `python3 masken.py <sa> <Bilderordner>` | |

Stimmungen: `morgen-ruhig mittag-ruhig abend-ruhig nacht-ruhig nacht-aus morgen-bewegt mittag-bewegt abend-bewegt nacht-bewegt`. `nacht-aus` ist die ruhige Nacht ohne Lichter und nur für die Begrüßung im Winter nötig.
Lange Läufe im Hintergrund starten und fertige Bilder überspringen, so wie in `lauf.sh`.

## Zusatzbilder zum Antippen

Muster ist der Winter in `main`: `bilder/winter/`.

- `dach/dach-<stimmung>.webp` (640 x 276): das Dach ohne Schnee. `tal_d.py` zeigt, wie das kleine Fenster gerechnet und mit weichem Rand ausgeschnitten wird. Für Frühling und Herbst: Dach ohne Blüten oder Laub.
- `leben/licht-…`, `kasten-…`, `brief-…`: Fensterlicht umgeschaltet, Briefkasten mit gehobener Fahne, Brief im Kasten. Szene in `tal_h.py`, Ausschneiden in `pack.py`.
- `vorn.webp`: Bäume und Zaun, hinter denen Tiere verschwinden. Tiere: `fuchs.py`.

## Was in der App dazukommt

- `landschaften.json`: `himmel`, `flaechen`, `dach`, `weit`, `himmelmaske`, `dorf`, `dorflichter` nach dem Muster von `winter` ergänzen, zuletzt `bereit: true`. **Ab dem Monat der Jahreszeit schaltet die App dann von selbst um.** Vorher sieht niemand etwas davon.
- `winter.js` (fallender Schnee, Rauch), `schneehaus.js` (Schnee zum Anfassen auf Dach und Kartenkante): für die neue Jahreszeit eine eigene Datei nach demselben Aufbau, zum Beispiel `herbst.js`, und in `app.js` je nach Jahreszeit starten.
- Sätze der Figuren und besondere Tage: `tage.json`. Neue Fakten: `fakten.json`.
- Danach `python3 werkzeug/stimme.py`, damit neue Texte eine Stimme bekommen.

Ansehen: Adresse mit `#bild-morgen-ruhig` usw. Eine andere Jahreszeit testen: in `landschaften.json` vorübergehend `monate` ändern.

## Dorf und Arbeiter (Winter, ab 31. Dezember 2026)

- `dorf.py`: Haeuser, Kirche, Laternen. `HAEUSER` ist gebaut, `PLAETZE` sind freie Stellen fuer spaeter. Ein neues Haus: Zeile von `PLAETZE` nach `HAEUSER` verschieben. `dorfblick()` in `tal_w.py` haelt den Blick vom Handy aufs Dorf offen.
- Die Jahreszeiten (`tal_s.py`) laden dieselbe Datei `dorf.py`, der Schnee faellt dort von selbst weg. Der Zaun links faellt weg, dort stehen Schuppen und Hackplatz.
- **Plan fuer alle Jahreszeiten und wo die Modelle liegen: `JAHRESPLAN.md`. Vor Fruehling, Sommer und Herbst zuerst lesen.**
- `mensch/bauen.py` macht aus MakeHuman-Daten (CC0, PyPI-Paket `anny`) die Datei `mensch/mensch.npz`. `arbeiter.py`: Figur, Stoffe, Werkzeug, Haltung. `tracht.py`: wer was traegt. `bewegung.py`: Schluesselbilder und Gehen. `laeufer.py`: Schlitten und Frau mit Laterne. `szene.py`: Hackplatz, Schuppen, Spuren im Schnee. `platz.py`: wo alle stehen und gehen. `studio.py`, `anprobe.py`: schnelle Probe ohne Tal.
- Rechnen: `bash rechnen.sh` (4 Kerne, etwa drei Stunden, fertige Bilder der Arbeiter werden uebersprungen), braucht vorher die Berge (`berg.py`) fuer alle Stimmungen. Nur ein Teil: `tal_w.py 1.15 16 mittag-ruhig hack 0,12,30`.
- Ausschnitte (`KASTEN` in `teile.py`): `dorf`, `hof` (breiter Streifen vorn, mit Briefkasten), `post` (Briefkasten mit Brief, aus `kasten.py`), `hack` und `bau` (feste Arbeiter), `zug` und `frau` (Laeufer, auf durchsichtigem Grund), `mzug` und `mfrau` (was vor den Laeufern steht).
- Einsetzen: `python3 packen.py /home/claude/mein-depot [stimmungen] [--nur-bild | --nur-arbeiter]` schreibt `bilder/winter/dorf` und `ausbau.arbeiter` in `landschaften.json`. `ablauf.json`: Dauer jedes Bildes.

## Plan je Jahreszeit

**Frühling (1. März bis 31. Mai)**
- Übergang bis 10. März: Schneereste, vom Schneemann bleiben Hut und Möhre. Danach sitzt dort ein Hase und spricht.
- Kirschbäume, Tulpen am Haus, gelbe und violette Blumen. Schmetterlinge, Enten mit Küken auf dem See, der Fuchs mit einem Jungen.
- Dach: Blütenblätter liegen dort. Antippen, dann wirbeln sie auf. Kartenkante: Blütenblätter und Tropfen, wegwischen.
- Fenster öffnen sich beim Antippen, der Vorhang weht. Knospen am Weg springen auf. Eine Meise wohnt am Briefkasten.
- Unruhige Börse: Regen. Am ruhigen Tag danach steht ein Regenbogen über dem Dorf.
- Ostern (28.03.2027): fünf versteckte Eier. Muttertag (09.05.2027): Blumenstrauß vor der Tür.

**Sommer (1. Juni bis 31. August)**
- Sonnenblumen, Mohn, Margeriten, kaum Schnee am Berg. Schwalben, Libellen, Heißluftballon, Boot am Steg, Lichterketten im Dorf.
- Dach: Die Katze wacht beim Antippen auf und streckt sich. Kartenkante: Pusteblumen, beim Wischen fliegen die Schirmchen.
- Gartenzwerg mit Gießkanne spricht. Nachts Glühwürmchen, die dem Finger ausweichen. 11. bis 13. August mehr Sternschnuppen.
- Unruhige Börse: fernes, sanftes Gewitter.
- Ihr Geburtstag (Datum steht im Auftrag): Girlande, Kuchen auf der Bank, Ballons.

**Herbst (1. September bis 30. November)**
- Orange und rote Bäume, Laub auf Wiese und Dach, Pilze am Zaun, Kürbisse. Kraniche im Keil, Eichhörnchen, Morgennebel bis zehn Uhr.
- Blätter fallen in drei Tiefen und schaukeln. Sie bleiben auf der Kartenkante liegen, beim Wischen fliegen sie im Bogen weg, neue kommen nach. Auf dem Dach rutschen sie beim Antippen ab und wirbeln über den Zaun.
- Laubhaufen am Weg, darin schläft ein Igel. Die Vogelscheuche spricht. Kürbisse lassen sich an- und ausmachen.
- Unruhige Börse: Sturm, das Laub fliegt quer.
- 31. Oktober leuchtende Kürbisse, 11. November Laternen im Dorf.

**Winter, zweite Runde (1. Dezember bis Ende Februar)**
- Ab Mitte November Reif am Morgen, am 1. Dezember der erste Schnee. Adventskerzen im Fenster (1. Advent 28.11.2027). Vom 1. bis 24. Dezember geht im Dorf jeden Tag ein Fenster mehr an.

**Qualität:** Keine flachen oder comichaften Dinge. Alles wie im Winter: weiches Licht, Tiefe, weiche Bewegung. Jedes Bild ansehen, bevor es online geht. Bei reduzierter Bewegung steht alles still.

## Schornstein (seit 28.12.2026)

`schornstein.py` baut ihn aus einzelnen Natursteinen, `tal_w.py` und `tal_s.py` lesen es. Im Frühling, Sommer und Herbst liegt von selbst kein Schnee darauf (im Frühling angesehen). Nur diese Stelle neu rechnen: `v/bin/python tal_w.py 1.15 16 <stimmungen> kamin`, danach `python3 kamin.py /home/claude/mein-depot`. `packen.py` setzt ihn bei neuen Dorfbildern mit ein. Rauch: `rauch` in `landschaften.json`, die Öffnung liegt bei 0,6085 und 0,481. Der Rauch beginnt etwas darunter (0,487), weil er erst beim Aufsteigen sichtbar wird.

## Ausschnitt am Handy

`handyschnitt.py` schneidet die Handybilder (`bilder/winter/dorf/handy`) 0,09 Handybreiten weiter links aus den weiten Bildern, damit der Schuppen ganz zu sehen ist. Nach jeder Änderung an Winterbildern, Himmelsmaske oder Feuerwerkslicht laufen lassen, als letzten Schritt.
## Feuerwerk (seit 29.12.2026)

`feuerlicht.py` rechnet, wie Raketen Tal und Berge beleuchten, `feuerpacken.py` macht daraus `bilder/winter/dorf/feuer/` (`licht.jpg`, `vorn.webp`, breit unter `weit/`). Neu rechnen, wenn sich Dorf, Baeume oder Berge aendern. Vorher muss `berg/h.npy` da sein (`hoehe.py`).

```
mkdir -p feuer; v/bin/python feuerlicht.py tal .575 20 & v/bin/python feuerlicht.py berge .575 12; wait     # etwa 3 Minuten mit 4 Kernen
python3 feuerpacken.py /home/claude/mein-depot
```
