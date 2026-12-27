# Dorf und Arbeiter: Plan durch das Jahr

Geschichte: Neben dem Haus entsteht ein Schuppen. Jede Jahreszeit geht es ein Stück weiter. Es kommen nur wenige Leute dazu, die große Steigerung (Dorf wächst mit dem Ziel) bleibt für später.

| Jahreszeit | Schuppen | Arbeit am Platz | Unterwegs | Leute | Stand |
|---|---|---|---|---|---|
| Winter, ab 1. Januar 2027 | Rohbau, `schuppen()` in `szene.py` | Holz hacken (`hack`), Bretter annageln (`bau`) | Holzschlitten (`zug`), Frau mit Korb und Laterne (`frau`) | 4 | gerechnet und in der App |
| Frühling, ab 1. März | Wände zu, Dach halb gedeckt, `schuppen_jahr(..., 'dach')` | Dach decken (`dachdecker`), Zaun setzen (`zaunbauer`), Beete anlegen (`gaertnerin`) | Bretter tragen (`bretter`) | 4 | Modelle und Bewegung fertig |
| Sommer, ab 1. Juni | fertig, Heu darin, `'heu'` | Mähen mit der Sense (`maeher`), Heu rechen (`harkerin`) | Heukarre zum Schuppen (`heukarre`), Frau mit Korb | 4 bis 5 | Modelle und Bewegung fertig |
| Herbst, ab 1. September | voll Brennholz, `'holz'`, Kürbisse davor | Laub harken (`laubharker`), Holz hacken (Bewegung `hack` aus dem Winter, Kleidung `erntehelfer`) | Kürbiskarre (`kuerbiskarre`), Frau mit Korb | 4 bis 5 | Modelle fertig, Holzhacker im Herbstkleid noch nicht geprobt |
| Winter 2, ab 1. Dezember 2027 | wie Herbst, mit Schnee auf dem Dach | Holz hacken, Schnee schaufeln (Schaufel noch bauen) | Schlitten holt Holz aus dem Schuppen, Frau mit Laterne | 5 | nur geplant |

Regeln: Alle haben genug Abstand zu Haus, Tür, Briefkasten und Karten. Abends und nachts Feierabend, nur die Frau geht mit ihrer Laterne heim. Bei Regen oder Gewitter im Frühling und Sommer nur Läufer, niemand auf der Leiter. Nichts Persönliches in die Modelle.

## Wo alles liegt (Zweig `werkstatt`)

- `mensch/mensch.npz` Körper, `arbeiter.py` Figur und Werkzeug, `tracht.py` Kleidung aller elf Rollen, `bewegung.py` Winterbewegungen und Gehen
- `laeufer.py` Schlitten und Frau, `jahr.py` alles für Frühling, Sommer, Herbst: Schuppen, Heu, Laub, Kürbisse, Karre, Geräte, Bewegungen und `ROLLEN`
- Ansehen: `anprobe.py` (Kleidung), `jahrprobe.py fr|so|he szene Ziel.png 1400` (ganze Szene), `jahrprobe.py so maeher 0,8,15 Ziel` (eine Bewegung)

## So geht es für eine neue Jahreszeit

1. `schuppen_jahr(SX,SY,SD,...)` statt `schuppen()` in `tal_s.py` setzen, an derselben Stelle wie im Winter.
2. Rollen aus `ROLLEN` in `platz.py` anbinden. `f(k)`, `f.n`, `f.ms` für Leute am Platz, `f(t)` für Läufer. Ausschnitte in `teile.py` ergänzen.
3. Rechnen und `packen.py` wie im Winter. `arbeiter.js` kann alles schon, neue Namen in `REIHE` und `MASS` eintragen. Atem nur, wenn es kalt ist.
4. Auf Handy und MacBook ansehen, mit `ausbau.ab` zum ersten Tag der Jahreszeit freischalten.

## Vorschlag für die Tal-App (eigene App, eigener Auftrag, hier nichts daran ändern)

| Wann | Was |
|---|---|
| sobald der Winter hier geprüft ist, sichtbar ab 1. Januar 2027 | `arbeiter.js` und der Ordner `bilder/winter/dorf/arbeiter`. Die Bilder der Arbeiter passen nur zum mitgelieferten Hofbild (Licht, Schatten, Blickwinkel). Also Bild und Arbeiter zusammen übernehmen, oder mit `tal_w.py` für den Blick der Tal-App neu rechnen |
| Ende Februar 2027 | Frühling: Dach decken, Zaun, Beete, zum 1. März |
| Ende Mai 2027 | Sommer: Heu, zum 1. Juni |
| Ende August 2027 | Herbst: Laub, Kürbisse, Brennholz, zum 1. September |
| Ende November 2027 | Winter 2: fertiger Schuppen im Schnee |
| erst wenn Ian es sagt | Ziel eingeben, etwa fünf Stufen, mehr Häuser und Leute, Errungenschaften |

Jeweils erst hier fertigstellen und prüfen, dann übernehmen. So wird nur einmal gerechnet.
