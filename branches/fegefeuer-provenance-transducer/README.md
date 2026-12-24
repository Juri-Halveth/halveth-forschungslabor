# Ereigniskern – Herkunft, Kandidaten und Zustandsänderungen

In-Memory-Prototyp mit Ereignisidentität, Kandidatenaufnahme, HOLD und protokollierten Zustandsänderungen.

## Umsetzung

[Kerncode](fegefeuer_core.py) · [Projektübersicht](../../README.md)

Der genaue Umfang ergibt sich aus Implementierung und den mitgelieferten Gegenproben. Das ist ein lokaler Softwareprototyp bzw. ein deklariertes Modell, keine umfassende Produkt-, Berufs- oder Sicherheitszertifizierung.

## Prüfen

Vom Repository-Hauptordner aus: `npm test`. Der gemeinsame Testlauf benötigt Node.js 24 und Python 3.11 oder neuer; zusätzliche Pakete sind nicht erforderlich.

## Herkunft und Rechte

Ausgewählter HALVETH-Code; übernommene Quellbytes und ihr historischer Commit sind in `../../SOURCE_PROVENANCE.json` erfasst. Bestehende Lizenzen bleiben erhalten; siehe [Lizenzzuordnung](../../LICENSES.md).

## Belegprüfung

Ab dem Hauptordner in Git Bash mit Python 3.11 oder neuer ausführen.

```bash
modul=branches/fegefeuer-provenance-transducer
bash "$modul/evidence.sh" "$modul/example.json"
python -m unittest discover -s "$modul"
```

Der synthetische Fall zeigt zwei Rollen. Bei der Rolle team verweisen r0 und r1 auf dasselbe Register. r3 widerspricht ihnen später. Die separate Vergütung der Rolle reviewer bleibt in einer eigenen Gruppe. r4 wurde erst nach dem Stichtag verfügbar, r5 gehört zu M2. Beide IDs stehen mit Grund unter `excluded`.

### Eigene Daten

Kopiere [example.json](example.json) außerhalb des Repositories. Ersetze die Einträge durch manuell erfasste Beobachtungen. Jeder Fall hat einen Bereich `scope`, eine inklusive Zeitgrenze `cutoff` und eine Liste `records`. Zeitangaben benötigen eine Zeitzone. Maximal 512 Einträge und 65536 Bytes. Kennungen folgen dem ASCII-Format von `fegefeuer_core.identifier`.

- `id` bezeichnet einen eindeutigen Eintrag. `source` verweist auf einen Beleg im eigenen Quellenverzeichnis. `origin` bezeichnet den gemeinsamen Ursprung oder `UNKNOWN`.
- `claim` benennt die konkrete Aussage, `role` die betroffene Rolle. Verwende getrennte Aussagen für verschiedene Verpflichtungen und Zahlungsvorgänge.
- `event` datiert das Ereignis. `available` datiert die erstmalige Verfügbarkeit des Belegs. Liegt diese vor dem Ereignis, bricht die Auswertung ab.
- `verdict` ist die eigene Einstufung als `supports`, `disputes` oder `open`.

Die Ausgabe zeigt den Verlauf pro Aussage und Rolle. `latest_observations` enthält alle Bewertungen zum jüngsten Ereigniszeitpunkt. Bei Wechsel, Widerspruch, aktuell offener Bewertung oder unklarer Herkunft erscheint `needs_review`. Frühere Aussagen bleiben erhalten. Ein leeres Ergebnis bedeutet fehlende passende Beobachtungen. Das Werkzeug erkennt keine fehlenden Soll-Anforderungen, prüft keine externen Quellen und leitet aus unterschiedlichen Ursprungskennungen keine Unabhängigkeit ab.

### Gleiche Bytes, getrennte Beobachtungen

`occurrences.ledger(case, payloads, edges)` verwendet dieselbe Prüfung wie
`evidence.py`. Zu jeder ID gehört ein Bytewert. Eine Relation hat die Form
`(Kind, Bezug, Typ)`, etwa `("b","a","derived_from")`. Nur Ableitungen
müssen kreisfrei sein. Die Sicht enthält keine Nutzdaten außerhalb des
Stichtags. Der Speichervorteil zählt ausschließlich Nutzbytes im Modell.
Die Prüfung rekonstruiert alle sichtbaren Zeilen und vergleicht die Entscheidungen.
Zwei Quellen mit gleicher Versionsnummer können verschiedene Programme liefern.
Die Herkunft wird deklariert und bleibt getrennt vom Inhalt.
