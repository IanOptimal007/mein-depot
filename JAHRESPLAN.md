# Dorf und Arbeiter: Plan durch das Jahr

Zwei Dinge laufen unabhängig voneinander:

- **Jahreszeit:** wechselt fest mit dem Kalender. Sie bestimmt Landschaft, Kleidung, Arbeit und wie weit der Schuppen ist.
- **Stufe des Dorfs:** wächst nur, wenn Ian einen Kauf bestätigt (Ian, 28.12.2026). Es gibt dafür keine Termine. Beträge stehen nie in App, Code oder Plan.

Der Schuppen gehört zum Kalender: Rohbau im Winter, Dach im Frühling, Heu im Sommer, Brennholz im Herbst. Danach bleibt er der Lagerschuppen des Dorfs. Das Dorf dahinter gehört zu den Stufen.

## Durch das Jahr (Stufe 1)

| Jahreszeit | Schuppen | Arbeit am Platz | Unterwegs | Leute | Stand |
|---|---|---|---|---|---|
| Winter, ab 1. Januar 2027 | Rohbau, `schuppen()` in `szene.py` | Holz hacken (`hack`), Bretter annageln (`bau`) | Holzschlitten (`zug`), Frau mit Korb und Laterne (`frau`) | 4 | gerechnet und in der App, für alle ruhigen und unruhigen Tageszeiten |
| Frühling, ab 1. März | Wände zu, Dach halb gedeckt, `schuppen_jahr(..., 'dach')` | Dach decken (`dachdecker`), Zaun setzen (`zaunbauer`), Beete anlegen (`gaertnerin`) | Bretter tragen (`bretter`), Frau mit Korb (`korb`) | 5 | Modelle und Bewegung fertig, am 28.12.2026 nach Ians Rückmeldung verbessert |
| Sommer, ab 1. Juni | fertig, Heu darin, `'heu'` | Mähen mit der Sense (`maeher`), Heu rechen (`harkerin`) | Heukarre zum Schuppen (`heukarre`), Frau mit Korb (`korb`) | 4 bis 5 | Modelle und Bewegung fertig, am 28.12.2026 nach Ians Rückmeldung verbessert |
| Herbst, ab 1. September | voll Brennholz, `'holz'`, Kürbisse davor | Laub harken (`laubharker`), Holz hacken (`hackplatz(x,y,dreh,'erntehelfer',False)`) | Kürbiskarre (`kuerbiskarre`), Frau mit Korb (`korb`) | 4 bis 5 | Modelle und Bewegung fertig, am 28.12.2026 nach Ians Rückmeldung verbessert |
| Winter 2, ab 1. Dezember 2027 | wie Herbst, mit Schnee auf dem Dach | Holz hacken, Schnee schaufeln (Schaufel noch bauen) | Schlitten holt Holz aus dem Schuppen, Frau mit Laterne | 5 | nur geplant |

## Stufen des Dorfs (`baukasten.py`, vorbereitet, noch nichts davon in der App)

| Stufe | Neu dazu | Zusammen im Tal |
|---|---|---|
| 1, ab 1. Januar 2027 | Dorf von heute: Schuppen, 6 Dorfhäuser, Kirche | 6 Häuser, 4 Leute (Frühling 5) |
| 2 | 1 Haus, Holzstoß, 2 Leute | 7 Häuser, 6 Leute |
| 3 | 2 Häuser, Dorfplatz mit Brunnen und Bank, 3 Leute | 9 Häuser, 9 Leute |
| 4 | 3 Häuser, Marktstand, Karren, Holzlager, 4 Leute | 12 Häuser, 13 Leute |
| 5 | Markt mit drei Ständen, Dorfbaum mit Bank, 5 Leute | 12 Häuser, 18 Leute |

- Jede Stufe behält alles und legt mehr dazu als die davor. Feste Plätze für Häuser, Dinge und Leute stehen in `baukasten.py`, dazu je Platz eine Rolle für jede der vier Jahreszeiten.
- Vorn auf der Wiese steht kein Haus, sonst verdeckt es das Dorf. Neue Häuser stehen in den Lücken und am Hang, vorn liegt der Dorfplatz.
- Vorschlag für den Ablauf: Ian bestätigt einen Kauf. Dann wird die nächste Stufe für die laufende Jahreszeit gerechnet, geprüft und freigeschaltet. Ob jeder Kauf eine Stufe ist, entscheidet Ian.
- Am Handy sieht man links nur einen schmalen Streifen des Dorfs, vor allem die Häuser aus Stufe 2 und 3. Der Dorfplatz ist nur auf dem MacBook ganz zu sehen. Vor Stufe 3 überlegen, ob das Handybild etwas weiter nach links rückt.
- Prüfen: `python3 baukasten.py` (Abstände, Wege). Ansehen: `STUFE=5 BLICK="(-.62,.50,.30,.86)" v/bin/python tal_w.py .9 8 mittag-ruhig hof` schreibt nach `teile/stufen/`. Im Frühling: `STUFE=4 v/bin/python tal_s.py .35 6 mittag-ruhig fr`, überschreibt `saison/fr/`, vorher sichern. Beides am 28.12.2026 angesehen, Häuser und Dorfplatz stimmen.
- Noch zu tun, wenn eine Stufe kommt: Leute als eigene Bilderfolgen rechnen (`platz.py`, `teile.py`, `packen.py`), nicht mehr als etwa 8 gleichzeitig in Bewegung, damit alte Handys mitkommen. Laternen am Dorfplatz. Der Dorfbaum ist überall eine Tanne.

Regeln: Alle haben genug Abstand zu Haus, Tür, Briefkasten und Karten. Abends und nachts Feierabend, nur die Frau geht mit ihrer Laterne heim. Bei Regen oder Gewitter im Frühling und Sommer nur Läufer, niemand auf der Leiter. Nichts Persönliches in die Modelle.

## Wo alles liegt (Zweig `werkstatt`)

- `mensch/mensch.npz` Körper, `arbeiter.py` Figur und Werkzeug, `tracht.py` Kleidung aller 14 Rollen, `bewegung.py` Winterbewegungen und Gehen
- `laeufer.py` Schlitten und Frau, `jahr.py` alles für Frühling, Sommer, Herbst: Schuppen, Heu, Laub, Kürbisse, Karre, Geräte, Bewegungen und `ROLLEN`
- `koerperpruefung.py` und `haltungen.py`: suchen Haltungen, bei denen kein Arm und kein Stiel durch den Körper geht, Ergebnis in `haltungen.json`. Nach jeder Änderung an einer Bewegung `v/bin/python haltungen.py <name>` laufen lassen, am Ende steht je Bewegung, was noch berührt
- Rundum ansehen: `jahrprobe.py fr gaertnerin 0,6,17 /tmp/g "-35,55,150"` zeigt jede Haltung aus drei Winkeln
- Schuppen steht auf einer Natursteinmauer (`mauer`), Beete (`beet`), Heu (`streu`, `schwaden`) und Laub laufen unregelmäßig aus. Nie Rechtecke streuen
- Ansehen: `anprobe.py` (Kleidung), `jahrprobe.py fr|so|he szene Ziel.png 1400` (ganze Szene), `jahrprobe.py so maeher 0,8,15 Ziel` (eine Bewegung)

## So geht es für eine neue Jahreszeit

1. `schuppen_jahr(SX,SY,SD,...)` statt `schuppen()` in `tal_s.py` setzen, an derselben Stelle wie im Winter.
   Vorher den Teich wie in `tal_w.py` nach links versetzen (`PX,PY,PRX,PRY`) und den blühenden Baum links vom Haus versetzen, er steht dort, wo der Schuppen hinkommt.
2. Rollen aus `ROLLEN` in `platz.py` anbinden. `f(k)`, `f.n`, `f.ms` für Leute am Platz, `f(t)` für Läufer. Ausschnitte in `teile.py` ergänzen.
3. Rechnen und `packen.py` wie im Winter. `arbeiter.js` kann alles schon, neue Namen in `REIHE` und `MASS` eintragen. Atem nur, wenn es kalt ist.
4. Auf Handy und MacBook ansehen, mit `ausbau.ab` zum ersten Tag der Jahreszeit freischalten.

## Vorschlag für die Tal-App (eigene App, eigener Auftrag, hier nichts daran ändern)

| Wann | Was |
|---|---|
| ab 28.12.2026, sichtbar ab 1. Januar 2027 | Winter: `arbeiter.js`, `bilder/winter/dorf` und der Eintrag `ausbau` in `landschaften.json`. Bild und Arbeiter immer zusammen übernehmen, sie passen nur zueinander |
| Ende Februar, Mai, August, November 2027 | die nächste Jahreszeit, zum Monatsersten |
| nach einem bestätigten Kauf | die nächste Stufe, ohne festes Datum |

Jeweils erst hier fertigstellen und prüfen, dann übernehmen. So wird nur einmal gerechnet.
