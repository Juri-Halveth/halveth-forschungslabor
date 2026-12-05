# Fünf Anschlüsse an den Mathematikraum

NOVA, Garden und HALVETH AI können auf denselben Katalogbeleg verweisen. Die Abfrage „Hamming“ ergab in allen drei Läufen die Karte `labor-hamming` und denselben SHA-256-Wert für ihren Suchkontext. SYNC und LUCINETA lieferten zwei verschiedene Wahrheitstabellen an den Fragenplaner des Archivs. Die [fünf Messergebnisse](pruefstand.json) enthalten die Katalogbindung, Modellparameter und Zählungen.

[Vergleichsraum öffnen](../vergleich/index.html?a=labor-hamming&b=halveth-frageplan) · [Katalog-API](../archiv/wissen_api.py) · [Fragenplaner](../archiv/erste_frage.py)

| Anschluss | Ausgeführte Übergabe |
|---|---|
| NOVA | NOVA liest die exakten Bytes des kleinen Archivbelegs in einem temporären Arbeitsraum ein. Danach findet die NOVA-Suche den Beleg über die Kartenkennung wieder und verifiziert den Speicher. [Quellstand](https://github.com/Juri-Halveth/lucinet-seedspace/blob/64f26c10343f0a92405760abbbff2ded37c499c5/nova/src/halveth_nova/engine.py) |
| Garden | Ein temporärer Garden-Knoten startet die Archiv-CLI. Der Anschluss liest Start und Ende aus Gardens geprüftem Laufjournal und vergleicht den erfassten Beleg mit der direkten Archivantwort. [Quellstand](https://github.com/Juri-Halveth/console-only/blob/71a20a3e3816501aa28eeeb07ffec7c16bbb81e2/src/garden_live.py) |
| HALVETH AI | Die lokale Komponentensuche löst die öffentliche Kennung des Forschungslabors auf. Der Anschluss fragt anschließend dessen Archiv ab und gibt Kennung und Kartenbeleg gemeinsam aus. Für den Aufruf wird die lokale Installation des Komponentenkatalogs benötigt. Die Prüfung umfasst diesen CLI-Pfad. |
| Synch-Raum | `set_trace` berechnet für alle 16 Wörter der Länge vier, ob sie den Beispielautomaten auf einen einzigen Zustand zurücksetzen. Der Fragenplaner übernimmt diese 16 Zielwerte. [Quellstand](https://github.com/Juri-Halveth/sync-paarwege/blob/5dbe6d5642cf214ced4ad4d48501634724096f58/paarzeugen.py) |
| LUCINETA | `step3x3` berechnet für 16 Anfangsbelegungen den Wert einer Zielzelle nach zwei Schritten. Der gleiche Fragenplaner übernimmt diese Zielwerte. [Quellstand](https://github.com/Juri-Halveth/Juri-Halveth.github.io/blob/250148c1ff3518e89fb302557f586b5170201d4c/universum/lucineta/tminus-tplus.mjs) |

## Was ändern zwei Fragen?

Jede der 16 Belegungen hat dasselbe Gewicht. A bis D sind bei SYNC die vier Buchstabenpositionen, bei LUCINETA die Startzellen 0, 1, 3 und 4 eines zeilenweise nummerierten 3×3-Felds. Die fünf übrigen Startzellen sind tot. Der Zellautomat verwendet B3/S23 und einen dauerhaft toten Außenraum. Ziel ist der Zustand von Zelle 1 nach zwei Schritten.

Der Planer wählt die abgefragten Positionen im Voraus. Nach dem Lesen ist für jede beobachtete Antwort die häufigere Zielklasse optimal. Die Zahlen sind die verbleibenden Fehlentscheidungen über alle 16 Fälle. Eine direkte Aufteilung der 16 Zeilen prüft jeden der elf Planerwerte separat.

| Modell | Ohne Frage | Beste einzelne Position | Bestes Paar in einer Runde |
|---|---:|---:|---:|
| SYNC, Reset mit vier Buchstaben | 4 | 4 | 4 |
| LUCINETA, Zielzelle nach zwei Schritten | 5 | 5 | 3 |

Im Zellmodell spart jedes der sechs Fragepaare zwei Fehlentscheidungen. Beim betrachteten Automaten bleibt der Fehler für alle sechs Paare bei vier. Der Vergleich gilt für diese Eingabefamilien, das festgelegte Budget und die gleich gewichteten Zeilen.

## Lokal nachrechnen

Benötigt werden Python ab 3.11 und der jeweilige lokale Quellstand aus der Tabelle. Für den Zellversuch kommt Node.js hinzu. Die folgenden Beispiele laufen aus dem Verzeichnis `mathematikraum`. Der Pfad am Ende bezeichnet jeweils die eigene lokale Kopie. Bei HALVETH AI ist dies der Ordner, der `katalog.py` und den installierten `catalog.json` enthält.

```bash
python -B anbindungen/anschluss.py nova /pfad/zu/lucinet-seedspace
python -B anbindungen/anschluss.py garden /pfad/zu/console-only
python -B anbindungen/anschluss.py halveth-ai /pfad/zum/komponentenkatalog
python -B anbindungen/anschluss.py sync /pfad/zu/sync-paarwege
python -B anbindungen/anschluss.py lucineta /pfad/zu/Juri-Halveth.github.io
```

Für NOVA, Garden und HALVETH AI lässt sich der Suchtext mit `--frage "Collatz"` ändern. Jeder Aufruf schreibt sein Messergebnis als JSON auf die Standardausgabe. Die NOVA- und Garden-Läufe verwenden jeweils einen frischen temporären Arbeitsraum, der nach dem Lauf entfernt wird. Der Vergleichsraum und alle fünf Kommandos benötigen für ihre Berechnungen ausschließlich lokale Daten.
