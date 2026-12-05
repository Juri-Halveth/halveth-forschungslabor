# Mathematikraum für das Terminal

Der öffentliche Mathematikraum umfasst 107 Lehrkarten, 22 ausführbare Nachrechnungen, einen Fachatlas mit 63 Hauptgebieten und fünf formale Beweisbibliotheken. Python ab 3.11 und die Standardbibliothek genügen für den Raum und die Beweissuche.

## Einstieg

Das vollständige Repository als ZIP laden, in einen beschreibbaren Ordner entpacken und im Unterordner `archiv` starten. Unter Windows öffnet `START.cmd` das Lesepult. Im Terminal funktioniert derselbe Einstieg auf Windows, macOS und Linux.

```sh
python -X utf8 -B paket.py pruefen
python -X utf8 -B raum.py lernen
```

Auf Systemen mit dem Befehlsnamen `python3` diesen Namen verwenden. Im Lesepult beendet `zurueck` die Sitzung. Alle Befehle funktionieren auch einzeln mit `python raum.py BEFEHL`.

| Am Lesepult | Ergebnis |
|---|---|
| `atlas 03` | Mathematische Logik mit Quellen und Fachkarten |
| `zeige labor-bayes` | Bayes-Karte mit Voraussetzungen und Beweisbezug |
| `pruefe labor-fermat` | Explizite Zerlegung von 4.294.967.297 |
| `chronik kepler-packung` | Datierte Stationen von Vermutung bis Formalisierung |
| `gehen` | Vier Koordinaten für Zeit, Fach, Nutzung und mathematischen Status |
| `kohorte 81` | Status einer Erdős-Frage zu drei Stichtagen |
| `prioritaet 5 1 1` | Optimale erste Aktionen auf einer ausgeschriebenen Tabelle mit 16 Eingaben |
| `aussicht riemann` | Subjektive Szenariogewichte zum ausgewiesenen Stichtag |
| `neu` | Gespeicherte arXiv-Metadaten aus drei Fachabfragen |

`pruefe labor-collatz` untersucht eine endliche Menge von Startwerten. Die zugehörige allgemeine Vermutung ist im Archiv als offen geführt. `selbsttest` führt alle 22 Nachrechnungen aus. `python wissen_api.py Hamming --limit 1 --receipt` liefert eine maschinenlesbare Bindung von Abfrage, Katalog und erstem Treffer. Im Ordner `personal` können bei Benutzung eigene Notizen und Lernjournale entstehen.

## Die 72.445 Beweisvorkommen öffnen

Einmal im Ordner `archiv` ausführen. Die fünf Quellen sind bereits komprimiert enthalten. Der Aufbau prüft die Paketdateien, entpackt rund 68 MB und erstellt einen lokalen SQLite-Index von etwa 114 MB. Für den Aufbau mindestens 250 MB zusätzlich einplanen.

```sh
python -X utf8 -B paket.py einrichten
python -X utf8 -B raum.py bilanz
python -X utf8 -B raum.py beweis set syl
python -X utf8 -B raum.py pfad set syl ax-mp
python -X utf8 -B raum.py grundlagen set syl
python -X utf8 -B raum.py klassiker 93
```

Die Zähleinheit ist ein formal bewiesenes Label innerhalb eines bestimmten Buches. Der Index enthält Originaltext, Hypothesen und Quellenzeilen. Die erstmalige Einrichtung verwendet die mitgelieferten fünf datierten Prüfbelege. Für eine eigene erneute formale Prüfung stehen der gepinnte Prüfer und seine Negativkontrolle bereit.

```sh
python -X utf8 -B verify_books.py all
python -X utf8 -B proof_index.py build
python -X utf8 -B -m unittest discover
python -X utf8 -B raum.py klassiker --check
```

Eigene formale Prüfläufe und der Suchindex liegen in `lokaler-aufbau`. Die fünf Lieferbelege stehen in `evidence`. Ein [Auszug aus der früheren Gegenprüfung mit dem C-Prüfer](evidence/zweiter-pruefer-auszug.json) bindet dessen Quellstand, die Buchergebnisse und die beobachteten Kontrollausgänge. Ein eigener C-Durchlauf verwendet `python zweiter_pruefer.py PFAD_ZUM_PRUEFER`.

## Vertiefungen

- [Fachquellen, Bearbeitungen und Lizenzen](QUELLEN.md)
- [Dateigrößen und Prüfsummen](quellmanifest.json) und [fünf Quelldigests mit Commit-Pins](vendor/metamath.json)
- [Abfragebündel und Gewichtsregionen](ERSTE-FRAGE.md)
- [Erdős-Kohorte und Prognosemethode](KOHORTE.md)
- [Division mit Rest in Solidity](beispiele/anteile/README.md)
