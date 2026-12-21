# Ereigniskern – Herkunft, Kandidaten und Zustandsänderungen

In-Memory-Prototyp mit Ereignisidentität, Kandidatenaufnahme, HOLD und protokollierten Zustandsänderungen.

## Umsetzung

[Kerncode](fegefeuer_core.py) · [Projektübersicht](../../README.md)

Der genaue Umfang ergibt sich aus Implementierung und den mitgelieferten Gegenproben. Das ist ein lokaler Softwareprototyp bzw. ein deklariertes Modell, keine umfassende Produkt-, Berufs- oder Sicherheitszertifizierung.

## Prüfen

Vom Repository-Hauptordner aus: `npm test`. Der gemeinsame Testlauf benötigt Node.js 24 und Python 3.11 oder neuer; zusätzliche Pakete sind nicht erforderlich.

## Herkunft und Rechte

Ausgewählter HALVETH-Code; übernommene Quellbytes und ihr historischer Commit sind in `../../SOURCE_PROVENANCE.json` erfasst. Bestehende Lizenzen bleiben erhalten; siehe [Lizenzzuordnung](../../LICENSES.md).

## Spiegel 0.4 in Git Bash

Vom Hauptordner aus mit Python 3.11 oder neuer ausführen. Die Beispiele verwenden ausschließlich mitgelieferte Modelle.

~~~bash
p=branches/fegefeuer-provenance-transducer
bash "$p/spiegel.sh" vergleich --steps 27
bash "$p/spiegel.sh" vergleich --steps 31
bash "$p/spiegel.sh" B --steps 27 --save stand-27.json
bash "$p/spiegel.sh" B --steps 5 --resume stand-27.json --json
bash "$p/spiegel.sh" grant --at 5 --cutoff 7
~~~

A ist ein Stern mit 29 Nachbarn. In B führt eine weitere Kante von 29 zu Z. Ein Schritt liest bis zu 25 Einträge eines Knotens, ausgehend vor eingehend. Der Vergleich blendet nur den Modellhash aus. Dieser unterscheidet die Eingaben schon zu Beginn.

| Schritt | A gefunden / offen | B gefunden / offen |
|---|---|---|
| 27 | 30 / 4 | 30 / 4 |
| 30 | 30 / 1 | 30 / 1 |
| 31 | 30 / 0 | 31 / 1 |
| 32 | 30 / 0 | 31 / 0 |

Offen zählt wartende Arbeitsschritte im aktuellen Suchstand. Erst eine leere Warteschlange schließt die Suche im gefilterten Modell ab. Bei jedem ersten Besuch wird der Knoten eingereiht. Jede Seite verbraucht eine endliche Zahl von Einträgen oder beendet den Knoten. Am Ende kann es keine Kante zu einem ungesehenen Nachbarn eines besuchten Knotens geben. Das ergibt die schwache Zusammenhangskomponente innerhalb der zugelassenen Beziehungen.

Der Zeitfilter verwendet [since, until) und available ≤ cutoff. Im Förderbeispiel gilt v2 ab 5 und ist erst ab 7 bekannt. Herkunft ist eine deklarierte Angabe. Das Beispiel prüft weder eine tatsächliche Lieferung noch eine Zahlung.

Speichern legt eine neue Datei an. Beim Neustart wiederholt Spiegel die bisherigen Schritte und vergleicht den gesamten gespeicherten Zustand vor der Fortsetzung. Modell, Version, Zeitpunkt und Wissensstand müssen passen. Das kostet erneut Rechenzeit und authentisiert keine fremden Dateien. Nur eigene lokale Stände verwenden. --steps zählt zusätzliche Schritte.

### Reproduktion

~~~bash
python -m unittest discover -s "$p" -p 'test_*.py'
python "$p/Spiegel-0.2.py"
python "$p/reference.py"
(cd "$p" && python -c "from test_spiegel import bench; bench()")
~~~

Die lokal entwickelten Ergänzungen verwenden den ursprünglichen FEGEFEUER-Kern aus Revision 155fb0265b0812a6fda05de21b1b8faa0cc64fcb. Version 0.2 verwendet explore, 0.3 den ID-Prüfer und eigene Indizes, 0.4 ergänzt die Kommandozeile und Wiederaufnahme. Die historischen Dateien des Kerns bleiben unverändert. Die Tests vergleichen alle 1.024 einfach ungerichteten Fünfergraphen mit fester Orientierung und alle 4.096 schleifenfreien gerichteten Vierergraphen von jedem Startknoten aus mit einer Mengenreferenz. Die Laufzeitmessungen vergleichen verschiedene Leistungsumfänge einschließlich unterschiedlicher Protokollierung.
