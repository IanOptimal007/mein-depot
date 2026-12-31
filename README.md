# Mein Tal

Eine ruhige Seite für Handy und MacBook. Sie läuft unter https://ianoptimal007.github.io/mein-depot/ und wird aus diesem Ordner gebaut, ohne weiteren Schritt.

## Inhalte (JSON, ohne Code änderbar)

| Datei | Wofür |
| --- | --- |
| `inhalt.json` | Nachrichten, Termine, Anlagen, Briefe, Tagebuch. Wird abends automatisch erneuert. |
| `drin.json` | Was in den Anlagen steckt (der Wald mit 100 Bäumen). `teile` ergibt zusammen 100. `zusammenhang` ist je Anlage „Was hängt womit zusammen?“: `text` steht offen da, `mehr` zum Aufklappen. Nichts wiederholen, was unter „Worauf achten?“ steht. |
| `beobachten.json` | Bereich „Zum Beobachten“ unter Anlagen. Neues Thema: Eintrag in `themen` ergänzen, mit `firmen` oder mit `abschnitte` (Titel, Text, `punkte`). `zahlen` ist der nächste Termin einer Firma und verschwindet nach dem Tag `bis`. Wird abends nicht angefasst. |
| `beobachtet` in `inhalt.json` | Neueste Nachricht je Thema zum Beobachten, zum Beispiel Gold. Die abendliche Aktualisierung ersetzt sie nur, wenn wirklich etwas passiert ist, höchstens eine am Tag. |
| `einschaetzungen` in `inhalt.json` | Je Thema zum Beobachten: `lage`, `fazit`, was dafür und dagegen spricht. Darunter steht fest „Sprich vor jedem Kauf mit Ian.“, sonst kein Hinweis (siehe „Hinweise“). Freitags und bei großen Ereignissen erneuert. |
| `wochenthemen` in `inhalt.json` | Thema der Woche: das wichtigste Ereignis, mit Einzelheiten und Erklärung. Erscheint ab seinem Sonntag auf der Startseite (bis sie es gelesen hat), unter Wissen und in der Glocke. |
| `briefe` in `inhalt.json` | Der Wochenrückblick ist der Brief mit dem Datum vom Sonntag. Er wird am Freitagabend geschrieben und liegt ab Sonntag im Briefkasten. |
| `rueckblick` in `inhalt.json` | „Was war in den letzten Wochen?“ bei jeder Anlage. Je Eintrag `datum`, `satz`, `fuer` (ids der Anlagen) und `quelle`, neueste zuerst. Die App zeigt je Anlage die fünf neuesten, nichts älter als 60 Tage. Abends kommt höchstens dazu, was in ein paar Wochen noch wichtig ist. |
| `jahre.json` | Börsenjahre seit 1970. Neues Jahr hinten anhängen. |
| `fakten.json` | Fakt des Tages, steht unter Wissen |
| `tage.json` | Besondere Tage und die Sätze des Schneemanns |
| `landschaften.json` | Jahreszeiten, Bilder, Farben, Tippflächen |

Vor jedem Veröffentlichen: `python3 werkzeug/pruefen.py <alte inhalt.json>`

## Tagesstatus

Ganz oben auf der Startseite steht, ob sich das Lesen heute lohnt. `heute.status` in `inhalt.json` hat drei Felder: `vom` (gleich wie `stand`), `stufe` und `ziel`. Die Überschriften der Stufen stehen fest in `app.js` (`STATUS`), `heute.text` steht darunter. Bei `wichtig` und `wissen` folgt die Nachricht als dunkle Karte. Karten und Einstufungen sind aus der Tal-App übernommen, die Anmerkungen auf den Karten sind hier kleiner als der Text. Sie steht dann nicht noch einmal in der Liste, und `heute.text` wiederholt sie nicht. Bei `ruhig` sagt `heute.text`, warum.

| `stufe` | Wann | `ziel` |
| --- | --- | --- |
| `ruhig` | Nichts Neues, das sie lesen muss. Der Normalfall. | `null` |
| `wissen` | Eine Nachricht lohnt sich, wenn sie Zeit hat. | id der Nachricht oder des Termins |
| `wichtig` | Eine neue Nachricht betrifft eine ihrer Anlagen stark (neues Gesetz, großer Auftrag oder Rückschlag, Chefwechsel, ungewöhnlich großer Kurssprung) oder ändert etwas an ihrem Plan. Weder künstlich selten noch aufbauschen. | id der Nachricht oder des Termins |

- Jeden Abend neu setzen, ohne zusätzliche Suche. Steht nur eine Kleinigkeit an, gilt die ruhigere Stufe. `pruefen.py` meldet einen Fehler, wenn der Status vom Vortag ist.
- Der Status sagt nur, ob sich das Lesen lohnt, nie, was sie mit dem Geld machen soll. `heute.text` erschreckt nicht.
- Steht am selben Tag ein Termin an, zeigt die App ihn von selbst, mindestens als `wissen`, bei `wichtig: true` als `wichtig`.
- Ist der Stand älter als ein Tag (sonntags zwei), zeigt die App keine Stufe, nur das Datum der Nachrichten.
- Hat sie die passende Nachricht oder den Termin auf diesem Gerät geöffnet, steht dort „Schon gelesen“. Der Eintrag in der Glocke zählt nicht als gelesen. Neue `id` oder neuer `titel`, bei Terminen auch ein neues `datum`: wieder ungelesen.
- Das Thema der Woche steht direkt darunter, bis sie es gelesen hat. Danach steht es nur noch unter „Wissen“, die nächste Ausgabe erscheint wieder auf der Startseite.
- `heute.titel` wird hier nicht mehr gezeigt, bleibt aber für die Kopie der App erhalten.

## Glocke

Die Glocke oben rechts (am MacBook unten links, früher eine Glühbirne, „Lampe“) zeigt die Mitteilungen: was sie sich ansehen soll, das Wichtigste zuerst (`mitteilungen` in `app.js`). Die Anlässe sind dieselben wie bei den Mitteilungen aufs Handy (`auswahl` in `werkzeug/melden.py`): Wichtiges aus dem Tagesstatus, ein wichtiger Termin heute, eine Erinnerung, ein geänderter Termin, der Brief. Dazu kommen das Thema der Woche und neue Nachrichten. Ein unruhiger Börsentag und eine neue Jahreszeit führen nur auf die Startseite und stehen deshalb nicht extra in der Glocke. Neuer Anlass in `auswahl`: hier ebenfalls ergänzen.

Golden scheint sie nur, wenn etwas Neues da ist. Sonst steht dort „Gerade nichts Neues“ mit den letzten drei Mitteilungen. Gemerkt wird das je Gerät. Neu ist eine Nachricht mit neuer `id` oder neuem `titel`. Beim Feuerwerk bleibt die Glocke ruhig, bei reduzierter Bewegung steht der Schein still.

## Seit dem letzten Besuch

Ganz oben auf der Startseite steht ein Satz, was seit dem letzten Öffnen dazugekommen ist, mit einem Knopf zu allem Neuen (`besuchssatz` in `app.js`). Grundlage sind die Mitteilungen der Glocke, beide zeigen immer dieselbe Liste. Ein neuer Besuch beginnt nach 30 Minuten Pause. Gemerkt wird das je Gerät (`depot-besuch`), beim allerersten Öffnen steht dort nichts.

- Kam nichts dazu, steht das dort. Wartet noch etwas Ungesehenes von früher, steht das dabei.
- Hat sie das Neue gesehen, verschwindet der Satz bis zum nächsten Besuch. Ob etwas gelesen ist, sagt nur der Tagesstatus.
- Steht das einzige Neue schon direkt darunter im Tagesstatus oder als Thema der Woche, ist der Satz nicht antippbar.
- Sind die Nachrichten älter als fünf Tage, steht dort nichts.

## Gut oder schlecht

Jede Nachricht in `nachrichten` hat `datum` (Tag des Ereignisses, bei einer neuen Entwicklung deren Tag) und `wirkung`, eine Liste. Je Eintrag: `lage`, `fuer` (ids aus `anlagen`) und `satz` (warum, höchstens 180 Zeichen). Beispiel: `{"lage": "schlecht", "fuer": ["a-nvidia"], "satz": "…"}`. Daraus macht die App „Betrifft …“, „Eher schlecht für Nvidia“ und die Gründe ganz oben auf der Seite.

- `lage`: `gut`, `schlecht`, `gemischt` (viel auf beiden Seiten), `unklar` (noch offen) oder `klein` („Kaum spürbar für“).
- Jede Anlage einzeln beurteilen, die am stärksten betroffene zuerst, jede höchstens einmal. Dasselbe kann für Nvidia schlecht und für den MSCI World kaum spürbar sein. Der Satz stimmt für jede genannte Anlage. Nicht betroffene weglassen.
- Sie soll ohne Vorwissen sofort verstehen, ob die Nachricht gut für ihre Anlage ist. Den Weg ganz ausschreiben: weniger Chips nach China, Nvidia verkauft weniger, ihr gehört ein Stück von Nvidia.
- Die eigentliche Nachricht gehört in den `titel`, nicht erst in den Text.
- Beide Seiten nennen, wenn es sie gibt. Ein großer Auftrag mit hohen Rabatten von einem einzigen Kunden ist `gemischt`, nicht `gut`.
- Nie einen steigenden Kurs versprechen, nie zum Kaufen oder Verkaufen raten.

Bei `beobachtet` sind `wirkung`, `langfristig`, `kette` und `dran` freiwillig, sinnvoll zum Beispiel bei Zinsen. Fehlt ein Feld, entfällt in der App nur die Zeile.

## Ändert das langfristig etwas?

`langfristig` bei jeder Nachricht: `lage` (`ja`, `nein`, `offen`) und `satz` (der Grund, höchstens 180 Zeichen). Gesetze, lange Verträge und neue Produkte ändern eher etwas, einzelne Börsentage eher nichts. Trifft es nur einen Teil, sagt der Satz, wen („Für Chipfirmen“). Weiß man es nicht, gilt `offen`. Kein Rat, keine Vorhersage.

## Wer hängt noch dran?

`dran` bei jeder Nachricht: höchstens drei andere Firmen, die dieselbe Nachricht trifft, je `name` und `satz`, sonst `null`. Gemeint sind Rivalen, Zulieferer und Kunden, zum Beispiel AMD und TSMC bei Nvidia. Nur Belegtes, ohne zusätzliche Suche, nie als Tipp.

`name` und `imDepot` bei `anlagen` sind die Bezeichnungen aus ihrem Depot. Sie ändern sich nur, wenn Ian eine neue Anlage nennt.

## Was steht an?

Bei jeder Anlage stehen die Termine, die sie unter `betrifft` nennen. Dafür gelten genau die Namen aus `titel` bei `anlagen`, dazu „Alle deine ETFs“. Vier stehen offen da: zuerst alles mit `wichtig` in den nächsten 60 Tagen, dann Termine, die diese Anlage unter `betrifft` an erster Stelle nennen, dann die nächsten. Der Rest ist zum Aufklappen. Vergangenes verschwindet von selbst.

## So hängt es zusammen

`kette` bei jeder Nachricht, bei der es wirklich einen Zusammenhang bis zu ihren Anlagen gibt: 3 bis 5 Schritte aus `was` und `warum`. Sie zeigt den Weg von der Nachricht bis zu ihren Anlagen, zum Beispiel Chip-Gesetz, weniger Verkauf nach China, Nvidia-Aktie, ETFs, dort kommt nur ein Teil an.

- Je Schritt ein kurzer Grund, warum er aus dem vorigen folgt. Nur Belegtes, Unsicheres mit „könnte“.
- Ohne zusätzliche Suche. Gibt es keine echte Kette, `null`.
- Ändert sich die Lage der Nachricht, die Kette mit anpassen. Sie darf `wirkung` nicht widersprechen.

## Prozentzahlen

Bei jeder Kursbewegung steht, womit verglichen wird: „0,7 Prozent höher als am Vortag“. Gilt ein anderer Zeitraum, steht er dabei. Die Zahlen meinen immer den Markt, nie das eigene Plus oder Minus im Depot. Die Erklärung dazu steht fest in `app.js` (`soLiestDu`, `VERGLEICH`), `pruefen.py` meldet fehlende Vergleiche.

## Stimme

`stimme/` enthält jeden Absatz als Tonaufnahme, gesprochen von einer Computerstimme (Supertonic 3). `python3 werkzeug/stimme.py` spricht neue Texte ein und räumt alte weg. `werkzeug/fest.json` enthält die festen Überschriften der Seite. Fehlt eine Aufnahme, liest das Gerät selbst vor.

## Aufbau

- `app.js`, `app.css`: Seiten und Gestaltung. Ab 960 Pixel Breite gilt die Klasse `breit` (MacBook).
- `extra.js`: Wald, Jahre, Tagebuch, Vorlesen
- `winter.js` Schneefall und Rauch, `schneehaus.js` Schnee zum Anfassen, `leben.js` Fensterlicht, Briefkasten, Fuchs, Sternschnuppe, `himmel.js` Polarlicht, Vögel, Schlitten, `feuerwerk.js` Silvester (siehe „Feuerwerk“)
- `bilder/winter`: Handybilder 1000 x 1450. Die 3D-Quellen liegen im Zweig `werkstatt`. `bilder/winter/weit`: Panorama, 2,55 Handybilder breit. Das Handybild liegt darin deckungsgleich ab 0,8 Breiten von links.

## Startanimation

Bei jedem Öffnen der Startseite: dunkel, dann gehen im Haus die Lichter an, danach kommt die Tageszeit (`Intro` in `app.js`, rund 4 Sekunden). Kein Text darauf. Antippen überspringt sie. Sie läuft nicht bei „Bewegung reduzieren“, beim Öffnen über Mitteilungen (`#heute` oder eine einzelne Seite) und wenn die App sich mit neuem Stand selbst neu lädt, außer nach mehr als vier Stunden Pause. Die Bedingung steht in `index.html`. Ansehen: `#willkommen`.

### Ausschnitt am Handy

Mit dem Dorf zeigt das Handy einen Ausschnitt, der 0,09 Handybreiten weiter links beginnt, sonst wäre der Schuppen angeschnitten. Die Bilder dazu liegen in `bilder/winter/dorf/handy`, der Wert steht in `ausbau.handy.schub` (`landschaften.json`). Leute, Rauch, Dach, Tippflächen, Feuerwerk und Startanimation rücken um denselben Wert mit (`schub` in den Skripten, `--schub` im CSS). Ändern sich die Winterbilder, `handyschnitt.py` im Zweig `werkstatt` laufen lassen. Zurück zum alten Ausschnitt: `handy` in `landschaften.json` herausnehmen.

## Hinter der Uhr am iPhone

Der Streifen hinter Uhr und Akku zeigt immer den Himmel der Tageszeit, auch beim Scrollen und während der Startanimation. iOS ab 26 beachtet `theme-color` nicht. Es nimmt die Farbe von einem festen, deckenden Element am oberen Rand (`.uhrband`) und liest sie nur beim Laden neu, oder wenn dort eins dazukommt oder verschwindet. Darum:

- `.uhrband` nie entfernen, durchsichtig machen oder dunkel überdecken. Seine Farbe steht schon vor dem ersten Bild fest (Skript in `index.html`).
- Die Farbe wechselt nur mit der Tageszeit (`Leiste` in `app.js`). Nach einer Pause mit neuer Tageszeit lädt die Seite neu.
- Mit einem neu angelegten App-Symbol reicht die Seite selbst bis unter die Uhr (`black-translucent`, `--uhr` in `app.css`). Alte Symbole laufen weiter wie bisher, dort ist `--uhr` 0. Neue Elemente am oberen Rand immer um `--uhr` nach unten setzen.

Der Stand davor ist 44a89c3, dort liegt auch die frühere Testseite. `test.html` leitet nur noch weiter.

## Mitteilungen

`post.js` meldet ein Gerät an und gibt die Anmeldung verschlüsselt ab, `sw.js` zeigt die Mitteilung. `werkzeug/melden.py` sammelt die Anmeldungen ein und schickt morgens höchstens eine Mitteilung, wenn es sich lohnt. Die Regeln stehen in `auswahl`.

Steht der Tagesstatus der letzten Aktualisierung auf `wichtig`, geht das vor: „Neues bei Nvidia“ (aus dem ersten Eintrag von `wirkung`), darunter `titel` und `zeile` der Nachricht aus `heute.status.ziel` und „Schau mal rein.“ Alle Titel sagen schlicht, worum es geht, ohne Umschreibungen. Tippen öffnet sie direkt. Jede Nachricht wird nur einmal gemeldet, erst ein neuer `titel` zählt wieder als neu. Bei `wissen` und `ruhig` kommt deshalb nichts. Prüfen ohne zu senden: `python3 werkzeug/melden.py morgen --probe`.

Der Schlüssel zum Senden gehört nie in diesen Ordner.

## Hinweise

Dass eine KI die Texte schreibt, dass sie keine Kaufempfehlung sind und dass es anders kommen kann, steht genau einmal: klein ganz unten bei „Wissen“ (`app.js`). Nirgends sonst wiederholen, auch nicht in `inhalt.json` oder `beobachten.json`, `pruefen.py` meldet das als Fehler. Die Texte selbst bleiben vorsichtig und raten nie zum Kaufen oder Verkaufen.

## Schrift

`schrift/` enthält Inter (SIL Open Font License, `schrift/OFL.txt`). Die Seite lädt nichts mehr von Google.

## Vorschau

An die Adresse anhängen: `#bild-morgen-ruhig` (morgen, mittag, abend, nacht und ruhig, bewegt), `#tag-heiligabend`, `#tag-silvester`, `#willkommen`, `#neu`, `#fakt`, `#brief`

## Dorf und Arbeiter

Ab dem Tag in `ausbau.ab` (`landschaften.json`, Winter: 31. Dezember 2026, von Ian so gewünscht, damit das Dorf beim Feuerwerk da ist) zeigt die App die Bilder aus `bilder/winter/dorf`: neue Kirche, schönere Häuser, freie Plätze für später, dazu vier Leute (`arbeiter.js`): Einer hackt Holz, einer nagelt Bretter an den Schuppen, der neben dem Haus entsteht. Ab und zu zieht jemand einen Holzschlitten vorbei, und hinten geht eine Frau mit Korb ins Dorf. Ab 20 Uhr ist Feierabend, dann brennen dort nur Laternen, und die Frau geht mit ihrer Laterne heim. Bewegung, Atem und Späne zeichnet `arbeiter.js`, der Plan (`ausbau.arbeiter`) kommt aus `packen.py` im Zweig `werkstatt`. Mit „Bewegung reduzieren“ stehen alle still. `ausbau.vorn` und `ausbau.lichterbaum` gelten nur für das neue Bild. Die erste, einfachere Fassung mit zwei Arbeitern liegt im Verlauf (Stand c585c44). Vorher ansehen: `#bild-mittag-ruhig-dorf`. Die alten Winterbilder braucht nach dem Stichtag niemand mehr außer `dach/`, `vorn.webp` und dem Übergang bis dahin.

## Feuerwerk

Läuft an Tagen mit `feuerwerk: true` (`tage.json`), abends und nachts, nur mit den Dorfbildern (`ausbau.feuer` in `landschaften.json`). Drei Leinwände in `index.html`: `feuer-fern` liegt hinter den Bergen, `feuer-nah` hinter Bäumen, Dorf und Haus, `feuer-licht` ist der Widerschein. `feuer/licht.jpg` enthält acht in 3D gerechnete Graubilder (oben Tal, unten Berge, je vier Lichter von links nach rechts). `feuerwerk.js` färbt sie passend zu Ort und Farbe jeder Explosion ein. Sie kommen aus `feuerlicht.py` und `feuerpacken.py` im Zweig `werkstatt` und müssen neu gerechnet werden, wenn sich Dorf oder Berge ändern.

- Neun Sorten stehen in `SORTEN`, was wann kommt und wie lange dazwischen Ruhe ist, in `regie`. In der ersten Stunde des Jahres sind die Pausen kürzer.
- Hinter der Überschrift ist es zarter, damit sie lesbar bleibt. Kommt ein Gerät nicht nach, sinken Auflösung und Zahl der Funken von selbst.
- Bei „Bewegung reduzieren“ gibt es kein Feuerwerk. Ansehen: `#tag-silvester`.

## Regeln

Keine Beträge, Stückzahlen, Kontodaten oder Nachnamen. Der Ordner und die Seite sind öffentlich.
