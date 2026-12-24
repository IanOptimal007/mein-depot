# Mein Tal

Eine ruhige Seite für Handy und MacBook. Sie läuft unter https://ianoptimal007.github.io/mein-depot/ und wird aus diesem Ordner gebaut, ohne weiteren Schritt.

## Inhalte (JSON, ohne Code änderbar)

| Datei | Wofür |
| --- | --- |
| `inhalt.json` | Nachrichten, Termine, Anlagen, Briefe, Tagebuch. Wird abends automatisch erneuert. |
| `drin.json` | Was in den Anlagen steckt (der Wald mit 100 Bäumen). `teile` ergibt zusammen 100. |
| `beobachten.json` | Bereich „Zum Beobachten“ unter Anlagen. Neues Thema: Eintrag in `themen` ergänzen. `zahlen` ist der nächste Termin einer Firma und verschwindet nach dem Tag `bis`. Wird abends nicht angefasst. |
| `jahre.json` | Börsenjahre seit 1970. Neues Jahr hinten anhängen. |
| `fakten.json` | Fakt des Tages |
| `tage.json` | Besondere Tage und die Sätze des Schneemanns |
| `landschaften.json` | Jahreszeiten, Bilder, Farben, Tippflächen |

Vor jedem Veröffentlichen: `python3 werkzeug/pruefen.py <alte inhalt.json>`

## Stimme

`stimme/` enthält jeden Absatz als Tonaufnahme, gesprochen von einer Computerstimme (Supertonic 3). `python3 werkzeug/stimme.py` spricht neue Texte ein und räumt alte weg. `werkzeug/fest.json` enthält die festen Überschriften der Seite. Fehlt eine Aufnahme, liest das Gerät selbst vor.

## Aufbau

- `app.js`, `app.css`: Seiten und Gestaltung. Ab 960 Pixel Breite gilt die Klasse `breit` (MacBook).
- `extra.js`: Wald, Jahre, Tagebuch, Vorlesen
- `winter.js` Schneefall und Rauch, `schneehaus.js` Schnee zum Anfassen, `leben.js` Fensterlicht, Briefkasten, Fuchs, Sternschnuppe, `himmel.js` Polarlicht, Vögel, Schlitten, `feuerwerk.js` Silvester
- `bilder/winter`: Handybilder 1000 x 1450. Die 3D-Quellen liegen im Zweig `werkstatt`. `bilder/winter/weit`: Panorama, 2,55 Handybilder breit. Das Handybild liegt darin deckungsgleich ab 0,8 Breiten von links.

## Mitteilungen

`post.js` meldet ein Gerät an und gibt die Anmeldung verschlüsselt ab, `sw.js` zeigt die Mitteilung. `werkzeug/melden.py` sammelt die Anmeldungen ein und schickt morgens höchstens eine Mitteilung, wenn es sich lohnt. Die Regeln stehen in `auswahl`. Der Schlüssel zum Senden gehört nie in diesen Ordner.

## Vorschau

An die Adresse anhängen: `#bild-morgen-ruhig` (morgen, mittag, abend, nacht und ruhig, bewegt), `#tag-heiligabend`, `#tag-silvester`, `#willkommen`, `#fakt`, `#brief`

## Regeln

Keine Beträge, Stückzahlen, Kontodaten oder Nachnamen. Der Ordner und die Seite sind öffentlich.
