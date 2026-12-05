# Was in einem Jahr aus 695 offenen Erdős-Problemen wurde

Am 5. Dezember 2025 führte die Community-Datenbank 695 eindeutige Problemnummern in einer ihrer sechs offenen Kategorien. Ein Jahr später trugen 52 das positive Etikett `proved`, 37 das negative Etikett `disproved` und 43 das Etikett `solved` für anders gelöste Fragen. Eine weitere Frage war als unabhängig von ZFC eingestuft. 562 standen weiter in einer offenen Kategorie. Die Messung betrifft die Klassifikation dieser Forschungsfragen durch die Datenbank. [Statusdefinitionen des Archivs](https://github.com/teorth/erdosproblems/blob/c1515ff370fa57e80c2122d72eeb4489f3529917/CONTRIBUTING.md#notes-on-template-fields)

| Ausgangsgruppe | Positiv bewiesen | Alle drei Lösungsarten | Inkl. ZFC-Unabhängigkeit | Positiv unter den drei Lösungsarten |
|---|---:|---:|---:|---:|
| Alle sechs offenen Kategorien | 52/695 · 7,48 % | 132/695 · 18,99 % | 133/695 · 19,14 % | 52/132 · 39,39 % |
| Zu Beginn genau `open` | 49/644 · 7,61 % | 125/644 · 19,41 % | 126/644 · 19,57 % | 49/125 · 39,20 % |

Die drei Lösungsarten sind disjunkt. `solved` umfasst etwa mehrteilige Fragen mit unterschiedlichen Antworten. Die offene Gruppe umfasst `open`, `verifiable`, `falsifiable`, `decidable`, `not provable` und `not disprovable` gemäß der Definition des Archivs. Es führt formalisierte Lösungen gesondert. Am Endstichtag stehen 44 Einträge auf `open (Lean)`. Sie zählen zum offenen informellen Status. Das ältere Feld `formalized` beschreibt die Formalisierung der Fragestellung. [Felddefinitionen und Beispiele](https://github.com/teorth/erdosproblems/blob/c1515ff370fa57e80c2122d72eeb4489f3529917/CONTRIBUTING.md#notes-on-template-fields)

## Das Profil für die 630 am 5. Dezember 2026 offenen Fragen

Für jede dieser 630 IDs ist eine maschinenlesbare Schätzung verfügbar. Der Zielzustand ist ihr informelles Etikett im selben Archiv am **5. Juni 2027 um 00:00 UTC**, sofern die ID am Stichtag vorhanden ist. Die Methode gibt allen derzeit offenen Fragen dieselbe Vergleichsverteilung. Es gibt hier einen zeitlichen Rücktest und wenig Beobachtungen in einzelnen Kategorien. Eine Abstufung nach Fach, Person oder Schwierigkeit wäre damit unzureichend begründet.

| Zielklasse | Beobachtete Übergänge im zuletzt verfügbaren Halbjahr | Referenz für Juni 2027 |
|---|---:|---:|
| Positiv bewiesen | 14/672 | 2,08 % |
| Widerlegt | 12/672 | 1,79 % |
| Anderweitig gelöst | 18/672 | 2,68 % |
| ZFC-unabhängig klassifiziert | 1/672 | 0,15 % |
| Weiter in einer der sechs offenen Kategorien | 627/672 | 93,30 % |

Im Rücktest wurden die Verhältnisse des ersten Halbjahrs unverändert auf die offenen IDs am Anfang des zweiten Halbjahrs angewandt. Die beiden Fenster umfassen 182 und 183 Tage. Für positive Beweise sank die Häufigkeit von 38/695 auf 14/672. Der binäre Brier-Wert beträgt 0,021545 gegenüber 0,020833 für die konstante Vorhersage Null. Für die fünf Klassen zusammen erreicht das Modell 0,133090 gegenüber 0,133929 für „immer weiter offen“. Der Mehrklassenwert ist die mittlere Summe der fünf quadrierten Abweichungen zur tatsächlich eingetragenen Klasse. Sein Wertebereich ist 0 bis 2. Kleinere Werte sind besser.

Die Rückprüfung wurde nach Kenntnis der drei Stände entworfen. Die Kohorten aufeinanderfolgender Halbjahre teilen viele IDs. Änderungen der redaktionellen Aufmerksamkeit, Klassifikationspraxis und Zusammensetzung können die Häufigkeiten verschieben. Im ersten Halbjahr fand sich kein Übergang aus der offenen Gruppe zum Status der ZFC-Unabhängigkeit, im zweiten genau einer. Eine aussagekräftige Einzelkalibrierung folgt aus diesen Daten weder für seltene Klassen noch für einzelne Fragen. Das Profil setzt die Aktualisierung derselben Datenbank voraus. Ein erstmalig fehlender Eintrag am zukünftigen Stichtag müsste als Ausfall ausgewiesen werden. Für Riemann, P gegen NP oder Fragen außerhalb des Archivs wurde kein solches Modell getestet.

## Ein konkreter Wechsel und eine endliche Nachrechnung

Erdős #81 fragt nach einer Zerlegung der Kanten eines chordalen Graphen auf n Knoten in höchstens n²/6 + Cn Cliquen, mit einer einheitlichen Konstante C. Chordal heißt, dass jeder Kreis der Länge mindestens vier eine zusätzliche Kante zwischen zwei nicht aufeinanderfolgenden Kreisknoten besitzt. Die Juni-Datei führt #81 als `open`. Im Dezember steht dort `proved` mit dem Archivdatum 15. Oktober 2026. Obinna Okechukwus Preprint erschien laut arXiv bereits am 15. September 2026 und gibt die stärkere Schranke n²/6 + n/6 + O(1) an. Die getrennten Datumsangaben machen die Verzögerung zwischen Veröffentlichung und eingetragenem Status sichtbar. [Historische Arbeit von Erdős, Ordman und Zalcstein](https://www.cambridge.org/core/journals/combinatorics-probability-and-computing/article/abs/clique-partitions-of-chordal-graphs/CEA1F929F2A88B5A4C7C8E23DFD0DD29) · [Juni-Zeile](https://github.com/teorth/erdosproblems/blob/fef221ab2dceced4e464bad2f76787ea7a2fc5b2/data/problems.yaml#L888) · [Preprint v1](https://arxiv.org/abs/2609.20871v1) · [Dezember-Zeile](https://github.com/teorth/erdosproblems/blob/c1515ff370fa57e80c2122d72eeb4489f3529917/data/problems.yaml#L1464)

`pruefe-81` durchläuft alle einfachen markierten Graphen mit 1 bis 6 Knoten. Der Code erkennt induzierte Kreise und entfernt bei der Optimierung jeweils die Kanten einer Clique, die eine fest gewählte Restkante enthält. Jede zulässige Zerlegung muss genau eine solche Clique enthalten. Damit lässt sich das Minimum über kleinere Restgraphen berechnen. Für die sechs Größen sind die Maxima der minimalen Cliquenzahl **0, 1, 2, 3, 5 und 7**. Bei sechs Knoten sind 18.154 der 32.768 Graphen chordal, 15 davon benötigen sieben Cliquen. Die Zahlen chordaler Graphen stimmen für alle sechs Größen mit OEIS A058862 überein. Das endliche Experiment liefert ein Extremalbeispiel. Die Aussage für beliebige Knotenzahlen stammt aus dem Preprint. [OEIS A058862](https://oeis.org/A058862) · [Preprint v1](https://arxiv.org/abs/2609.20871v1)

## Datenherkunft und Stichtage

| Stichtag um 00:00 UTC | YAML-Einträge | Eindeutige IDs | Original |
|---|---:|---:|---|
| 05.12.2025 | 1.109 | 1.108 | [Git-Snapshot](https://github.com/teorth/erdosproblems/blob/46d0eced53d973b170bafaf7640e6de651f28fff/data/problems.yaml) |
| 05.06.2026 | 1.217 | 1.217 | [Git-Snapshot](https://github.com/teorth/erdosproblems/blob/fef221ab2dceced4e464bad2f76787ea7a2fc5b2/data/problems.yaml) |
| 05.12.2026 | 1.221 | 1.221 | [Git-Snapshot](https://github.com/teorth/erdosproblems/blob/c1515ff370fa57e80c2122d72eeb4489f3529917/data/problems.yaml) |

Im ersten Stand steht #1035 zweimal mit gleichen Feldern. Der Import zählt diese ID einmal und prüft bei jeder weiteren Dublette alle Felder auf Gleichheit. Alle am Jahresanfang vorhandenen IDs bleiben am Jahresende auffindbar. Die 113 zusätzlichen IDs haben keinen Ausgangsstatus in der Jahreskohorte. Beispielsweise kommt #1219 im zweiten Halbjahr mit dem Status `proved (Lean)` hinzu. Bei #123 liegt das neu sichtbare Datumsfeld sogar vor dem Juni-Snapshot, der das Problem noch als offen führt. Ein Vergleich zweier Stände kann Zwischenzustände übersehen. [Doppelte Ausgangszeile](https://github.com/teorth/erdosproblems/blob/46d0eced53d973b170bafaf7640e6de651f28fff/data/problems.yaml#L11420) · [#123 im Juni](https://github.com/teorth/erdosproblems/blob/fef221ab2dceced4e464bad2f76787ea7a2fc5b2/data/problems.yaml#L1357) · [#123 im Dezember](https://github.com/teorth/erdosproblems/blob/c1515ff370fa57e80c2122d72eeb4489f3529917/data/problems.yaml#L2241)

Die Archiveinträge stammen von den **Erdős problems database contributors**. Die Datei `data/erdos-staende.json` ist unsere reduzierte und zusammengeführte Ableitung. Sie enthält nur Nummern, Etiketten, Statusdaten, Schlagworte, adressierbare Quellzeilen und Herkunftsmetadaten. Die unveränderte Apache-2.0-Lizenz liegt unter `vendor/erdos-LICENSE`. Das Archiv und erdosproblems.com werden getrennt gepflegt. Laut Archiv wurde die öffentliche Fortschrittsgrafik mit der Richtlinienänderung vom 6. Oktober 2026 eingefroren. Die zugrundeliegenden Daten werden weiter aktualisiert. [Urhebervermerk](https://github.com/teorth/erdosproblems/blob/c1515ff370fa57e80c2122d72eeb4489f3529917/CITATIONS.cff) · [Lizenz](https://github.com/teorth/erdosproblems/blob/c1515ff370fa57e80c2122d72eeb4489f3529917/LICENSE) · [Hinweise der Maintainer](https://github.com/teorth/erdosproblems/blob/c1515ff370fa57e80c2122d72eeb4489f3529917/README.md#progress)

## Lokal benutzen

Die Auswertung benötigt nur Python. Für den Neubau aus den Git-Originalen werden zusätzlich Git, PyYAML und ein lokales Bare-Archiv mit den drei angegebenen Commits benötigt. Der Builder lädt die YAML-Blobs direkt aus Git. Die abgeleitete Datei enthält SHA-256, Git-Blob-ID und Commit-Zeit für jeden Stand. Ein erneuter Bau aus demselben Bestand ergab byteidentische Daten und Lizenz.

```powershell
python -X utf8 kohorte.py
python -X utf8 kohorte.py 81
python -X utf8 kohorte.py pruefe-81
python -X utf8 kohorte.py schaetzung 3
python -X utf8 kohorte.py schaetzung --json
python -X utf8 kohorte.py faecher
python -X utf8 kohorte.py liste --fach "graph theory" --wechsel --status proved
python -X utf8 kohorte.py liste --fenster zweites --neu
python -X utf8 kohorte.py matrix --fenster erstes
python -X utf8 kohorte.py prognose
python -X utf8 kohorte.py bericht --json
python -X utf8 build_kohorte.py --repo erdosproblems.git
```
