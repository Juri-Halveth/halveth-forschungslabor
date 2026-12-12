# Gemeinsame Beweise rückwärts berechnen

Lokaler Stand vom 12. Dezember 2026 · Reißverschluss · V5

**Aus dem konkreten Plan 77/201 führt kein nichttrivialer Schritt von Rang eins oder zwei zu höchstens 77 Produkten.** Bei beliebig vielen Schritten von Rang eins mit einem zusätzlichen Produkt sind genau fünf Zustände erreichbar. Der andere bekannte Plan 78/195 bleibt dabei unerreichbar. Für einen solchen Weg unter 77 wäre zeitweise **mindestens K = 79** notwendig. Für den Wechsel von 77/201 zu 78/195 genügen genau 79 Produkte. Für einen Plan unter 77 bleibt das offen. Die globale Schranke **26 ≤ Kₘᵢₙ ≤ 77** bleibt bestehen.

## Was K und T messen

Zehn Ausgangspolynome in sieben Bits liefern je 29 quadratfreie Multiplikatoren bis Grad zwei. Die 290 Spalten von A enthalten die Produktkoeffizienten modulo zwei und xᵢ² = xᵢ. Der Rang von A ist 119. Die sieben Ziele in B sind unabhängig. Für **AC = B** enthält jede Zeile von C eine Maske ihrer beteiligten Ziele. K zählt nichtleere Zeilen, T alle gesetzten Bits. Beide Zahlen beschreiben den statischen Beweis in diesem festen Pool. Weder Laufzeit noch Schaltkreisgröße lassen sich daraus direkt ablesen.

| Plan | K | T |
|---|---:|---:|
| Ursprung | 113 | 395 |
| Ziele einzeln optimiert | 160 | 250 |
| Gemeinsame Optimierung | 100 | 350 |
| Erste Nullraumsuche | 85 | 260 |
| Vier vorgegebene Streichungen | 83 | 246 |
| Kleinstes bekanntes K | 77 | 201 |
| Weitere Variante | 78 | 195 |
| Kleinstes bekanntes T dieser Auswahl | 79 | 187 |

Die letzten drei Pläne sind in dieser Auswahl Pareto-optimal. Wer für ein zusätzliches Produkt λ Verweise ansetzt und λK + T minimiert, wählt bei λ < 7 den Plan 79/187 und bei λ > 7 den Plan 77/201. Bei λ = 7 kosten beide 740. 78/195 kostet dann 741 und gewinnt für keinen linearen Gewichtsfaktor. Bei festem Budget K ≤ 78 hat dieser Plan dagegen das kleinste T der Auswahl.

## Vorgeschriebene Träger und koordinierte Reparatur

Für eine vorgegebene neue Trägermenge S bleiben die alten Masken im Schnitt erhalten, bis die Reparatur sie ändert. R enthält die entfernten Zeilen. Die Routine `repair` löst für alle Ziele

    A_S D = A_R C_R            C'_S = C_S XOR D

auf derselben Basis. Ein Rest ungleich null für nur ein Ziel verwirft den Träger. Bei unabhängigen Spalten ist der Reparaturplan eindeutig. Ausgehend von 83/246 entstehen so die drei bekannten Pläne erneut. Ihre Träger sind hier vorgegeben, die Masken werden neu berechnet.

| Ziel | Entfernt | Neu | Rang der Maskenänderung |
|---|---:|---:|---:|
| 77/201 | 60 | 54 | 7 |
| 78/195 | 55 | 50 | 7 |
| 79/187 | 62 | 58 | 7 |

Aus jedem Zielträger wurde zusätzlich die erste aktive Position gestrichen. Alle drei verkleinerten Träger scheitern am Resttest. Ein anderer Austausch bleibt möglich. Dieselbe Reparatur gilt für mehrere Grund- und Differenzfunktionen, wenn sie als getrennte Ziele über einem gemeinsamen festen GF(2)-Wörterbuch dargestellt sind. Ein frei wählbares F bei allein beobachtetem C erfordert zusätzliche Modellannahmen. Die Rechnung bestimmt keine historische Absicht.

## Wie die Rang-zwei-Schranke entsteht

Die 77 aktiven Spalten sind unabhängig. Jede der 213 übrigen Spalten zerfällt in einen aktiven Anteil und einen Rest modulo dem aktiven Spann. Die Reste haben Rang 42. Ihre Projektion auf die 42 Pivotkoordinaten behält diesen Rang und ist damit injektiv auf dem Restraum. Eine außen gewählte Indexmenge lässt sich genau dann zu einer Nullraumrichtung ergänzen, wenn ihre Reste XOR-null ergeben. Der aktive Teil ist dann eindeutig.

Jede Änderung vom Rang zwei hat die Form **h aᵀ + g bᵀ** mit unabhängigen Nullraumrichtungen h, g und zwei verschiedenen, von null verschiedenen Zielmasken a, b. Die drei Richtungen h, g und h XOR g seien nach der Anzahl äußerer Positionen geordnet, mit Gewichten s ≤ t ≤ z. Bei Gleichstand entscheidet die äußere Bitmaske. Jede neu geöffnete Position kommt in genau zwei dieser drei Richtungen vor. Daher gilt

    s + t + z = 2u

für u neue Produkte. Es können nur Zeilen mit alten Masken a, b oder a XOR b verschwinden. Deren größte gemeinsame Häufigkeit ist elf. Für K' ≤ 77 gilt somit u ≤ 11 und s ≤ 7.

**Entscheidend ist die Lage der zu streichenden Zeilen.** Ist die kürzeste Richtung h bekannt, können innerhalb von h nur Masken a oder c = a XOR b verschwinden, außerhalb von h nur b = a XOR c. Mit Nᵢ(m) und Nₐ(m) als Häufigkeiten unter den bisher aktiven Zeilen innerhalb und außerhalb von h folgt

    U(h) = max über verschiedene a,c ≠ 0 von Nᵢ(a) + Nᵢ(c) + Nₐ(a XOR c)
    u ≤ U(h)       t ≤ U(h) − ⌈s/2⌉

Diese Schranke braucht den Partner g noch nicht. Ist die rechte Seite kleiner als s, scheidet h sofort aus.

| s | Richtungen | größtes U(h) | obere Grenze für t |
|---:|---:|---:|---:|
| 1 bis 3 | 0 | – | – |
| 4 | 2 | 7 | 5 |
| 5 | 15 | 10 | 7 |
| 6 | 295 | 10 | 7 |
| 7 | 3.287 | 11 | 7 |

Es genügen also für **beide** Basisrichtungen Gewichte bis sieben. Die dritte Richtung darf größer sein. Die feste Ordnung zählt jeden zweidimensionalen Raum einmal. Von 3.599 Richtungen bleiben 46 als kürzeste Kandidaten und nach dem Test von u noch 402 Räume. Im letzten Schritt werden die aktiven Zeilen nach `nur h`, `nur g` und `beide` getrennt. Nur in einem Raum reicht schon die Summe der drei jeweiligen Höchsthäufigkeiten zum Öffnen von u Produkten. Keine der 127 · 126 geordneten Maskenpaarungen dort kann tatsächlich genug schließen.

## Ein zusätzliches Produkt

Bei Rang eins kann nur eine einzige alte Maskenklasse verschwinden. Bei zulässigem Überschuss δ beträgt die Höchstzahl neuer Produkte daher δ plus die größte Klassenhäufigkeit. Für jeden erreichten Zustand mit K ≤ 78 liegt diese Schranke bei höchstens fünf. `rank_one_component` berechnet die Quotienten an jedem Zustand neu und prüft sämtliche relevanten Nullsummen bis zu dieser Grenze. Die Suche endet, sobald kein neuer Zustand mehr vorliegt. Eine Überschreitung der modellierten Grenze löst einen Fehler aus.

Vom Start 77/201 führen vier Kanten direkt zu 78/223, 78/229, 78/221 und 78/199. Zwischen diesen vier Zuständen gibt es nur die Kanten 223–229 und 223–221, bezeichnet durch T. Jeder Übergang gilt in beiden Richtungen. Die zweite Startlösung 78/195 hat keine Kante bei diesem Limit. Die Suche mit Zwischenverschlechterung deckt Rang eins ab. Der Rang-zwei-Ausschluss gilt für den ersten Schritt bei K ≤ 77.

Eine gesonderte Untersuchung der Komponente des Plans 79/187 wurde beim Auftreten einer größeren Maskenklasse zurückgestellt. Die separate Rechnung zum Wechsel auf 78/195 deckt Gewicht sechs nur für die dort benötigten Nachbarschaften ab.

## Vom Plan 77/201 zum Plan 78/195

**Für diesen Wechsel genügen 79 Produkte, 78 reichen nicht. Bei 79 Produkten sind genau fünf Rang-eins-Schritte nötig.** Unter den neun kürzesten Wegen erreicht der beste vorübergehend nur 208 Verweise.

| Schritt | K | T |
|---:|---:|---:|
| 0 | 77 | 201 |
| 1 | 79 | 199 |
| 2 | 79 | 208 |
| 3 | 79 | 192 |
| 4 | 79 | 193 |
| 5 | 78 | 195 |

### Nachweis

Jeder Schritt in `reverse.bridge.certificates` in der Ergebnisdatei enthält eine Zielmaske und nullbasierte Produktindizes. Die XOR-Summe dieser Spalten von A ist null. Die Maske wird an genau diesen Stellen umgeschaltet. Alle sieben Gleichungen bleiben gültig. Der Beleg bindet Start und Ende an dieselben Masken wie `produktpool.json`.

Die vollständige Komponente bei K ≤ 78 hat fünf Zustände und enthält den Zielplan nicht. Der Rang der Differenzmatrix M zum Ziel beträgt vier, also sind mindestens vier Schritte erforderlich. Auf einem Weg aus genau vier Schritten muss jeder den Differenzrang um eins senken.

Schreibt man M = X Y in einer Rangfaktorisierung vom Rang r, muss jede solche Änderung ihre Spalte im Spaltenraum und ihre Zeile im Zeilenraum von M haben. Sonst wäre mindestens einer dieser Räume zu klein, um M aus der Restmatrix und einem äußeren Produkt zusammenzusetzen. Der Schritt hat daher die Form X u vᵀ Y. Die neue innere Matrix I + u vᵀ hat genau dann Rang r − 1, wenn vᵀu = 1. Das liefert (2ʳ − 1) · 2ʳ⁻¹ mögliche Schritte. Für vier aufeinanderfolgende Rangabnahmen sind es 120 · 28 · 6 · 1 = 20.160 Wege. Der günstigste Höchststand beträgt 81 Produkte.

### Vollständige Fünf-Schritt-Prüfung bei K ≤ 79

Zunächst werden alle 66 Nachbarn des Starts und 20 des Ziels bestimmt. Hier sind wegen der maximalen Maskenhäufigkeit und der bis 79 verfügbaren Plätze höchstens sechs neue Produkte pro Schritt möglich. Alle Nullsummen bis Gewicht sechs werden im Quotienten vollständig aufgezählt. Die ersten drei Indizes sind bei längeren Mengen strikt kleiner als der Rest.

Von den 1.320 Paaren dieser beiden Listen haben 1.269 Differenzrang über drei. Für 50 Paare mit Rang drei müssen die drei inneren Schritte den Rang jeweils senken. Für ein Paar mit Rang zwei werden alle Nachbarn beider Seiten kombiniert und in der Mitte auf Differenzrang eins geprüft. Auch an diesen beiden Positionen beträgt die Grenze für neue Produkte sechs. Alle neun gefundenen Wege sind verschieden. Vier haben Höchststand T = 208, zwei erreichen 211 und drei erreichen 215. Bei Gleichstand entscheiden Summe und Folge der T-Werte, zuletzt die Masken selbst.

Die Rechnung gilt für diese konkreten Pläne im historischen 290er-Pool. Sie schließt weder einen Weg unter 77 noch andere Verbesserungen mit mehr Schritten aus.

## Quellen und Nachprüfung

Die lokalen Archivmanifeste für Reißverschluss, Rang-zwei-Nachtrag, Rückwärts-83 und Schaltungsrekonstruktion-77 wurden mit 31, 4, 35 und 45 Einträgen erneut geprüft. Alle acht Vorläuferläufe von TEST über HYBRID, FUSION, XOR, MULTIPLIKATION, FAKTOREN und ZERTIFIKATE bis GEMEINSAM bestanden ihre Kontrollen. Abweichungen gegenüber den gespeicherten Werten betrafen Plattform, Python-Version und Laufzeitfelder einschließlich Beschleunigungsfaktoren. Die früheren Rangprüfungen für die beiden 85er- und die beiden 83er-Zustände wurden erneut ausgeführt. Bei gleichbleibendem K verbindet Rang eins jeweils nur die beiden Zustände, Rang zwei bietet keinen Ausgang. Die übertragenen Suchspuren bis 77, 78 und 79 wurden nachgerechnet. Die heuristische Suche selbst wurde dafür nicht wiederholt.

`produktpool.json` übernimmt aus Schaltungsrekonstruktion-77 die Polynome und Ziele aus `basis.json`, die drei dortigen Pläne, den gemeinsamen Plan aus `search.json`, die Zertifikate aus `cert83.json` und die Enden der Pfade `r96306-77`, `r96306-78` und `r96308-79`. Die zusätzlich berechneten Abhängigkeiten verwenden nullbasierte Indizes in der aufsteigenden Liste der 213 inaktiven Positionen. Jede Abhängigkeit wird einzeln geprüft.

**Untergrenze.** Der neue Lauf des unveränderten `bound10.cpp` aus Rückwärts-83 lieferte für `pool.txt` wieder 5.274.580.756 Schlüssel ohne Kollision. Der Zählbeleg stimmt bytegenau mit `bound10.json` überein. Alle Mengen bis Größe vier sowie Fünfermengen innerhalb eines Halbkreises von 145 aufeinanderfolgenden Positionen sind enthalten. Bei neun oder zehn gewählten Positionen gibt es eine Halbkreisaufteilung mit fünf auf einer Seite und höchstens fünf auf der anderen, weil die Trefferzahl beim Verschieben um höchstens eins schwankt. Damit ist keine nichtleere Summe von höchstens zehn Spalten im Zielraum möglich. Gleiche Reste hätten auch in der linearen Projektion gleiche Schlüssel.

Die sieben unabhängigen Zertifikatsspalten erzeugen somit einen Binärcode der Distanz mindestens elf. Das Griesmer-Argument ergibt mindestens 25 Stellen. Bei Länge 25 müsste die Distanz genau elf sein. Streichen des Trägers eines kürzesten Wortes verringert die Dimension um eins und lässt mindestens die aufgerundete halbe Distanz, da man das leichtere Wort auf diesem Träger zwischen x und x XOR v wählen kann. Der Rest hätte Länge 14, Dimension sechs und Distanz genau sechs nach derselben Schranke. Der nächste Rest mit Länge acht, Dimension fünf und Distanz mindestens drei bräuchte für 32 disjunkte Kugeln vom Radius eins 288 Plätze bei nur 256 möglichen Wörtern. Das schließt 25 aus.

**SAT.** Bei 0009 liefern 576 vollständig rekonstruierte Paritätsblöcke den Rang 572 und vier freie Abhängigkeitsrichtungen. Alle 15 nichtleeren Kombinationen ergeben sechs kürzeste direkte Widersprüche mit je 200 Gleichungen. Der vorhandene `check_witness.py` prüfte zusätzlich einen davon direkt gegen die Klauseln. Bei 0011 belegen die arithmetischen und booleschen Identitäten für beide Ausgänge dasselbe Produktbit 27 bei nullbasierter Zählung. Die verlangte Ungleichheit ist unmöglich. Die symbolischen Nachprüfungen einschließlich vier negativer Kontrollen liefen erneut, ohne die 2³² Eingaben aufzuzählen. Beide Aussagen sind von der Produktoptimierung getrennt.

## Reproduktion im Verzeichnis dieser Datei

Der erste Aufruf benötigt nur Python. Die anschließende optionale C++17-Prüfung erzeugt die vollständige Liste neu. Sie prüft Gewichte eins bis drei direkt und teilt größere sortierte Mengen eindeutig nach den ersten drei Elementen. Bei gleicher Tabellenadresse werden die vollständigen 42-Bit-Werte verglichen. Beide Prüfungen liefen lokal erfolgreich. Eine um eine Zeile verkürzte Liste wurde zurückgewiesen.

~~~bash
set -euo pipefail
python3 -B rueckwaerts.py
tmp=$(mktemp -d)
g++ -std=c++17 -O3 rangzwei.cpp -o "$tmp/rangzwei"
python3 -B rueckwaerts.py --quotient | "$tmp/rangzwei" | python3 -B rueckwaerts.py --check-directions
~~~

Die Python-Prüfung allein verwendet die fest gebundene Liste für Rang zwei. Die Rang-eins-Komponenten werden ohne diese Liste aufgezählt. Beim positiven Kontrollfall mit zwei Zielen findet die Rechnung genau einen nicht erhöhenden Schritt von Rang zwei und senkt K von acht auf sechs. Ein zusätzlicher lokaler Vergleich mit 425.984 vollständig ausgewerteten Maskenplänen in 48 kleinen Fällen ergab dieselben Anzahlen zulässiger Änderungen beider Ränge.

## Gesicherter 79er-Nachtrag

Der [Prüfer](nachtrag79/pruefen.py) verbindet das fest gebundene V5-Archiv und den unveränderten Nachtrag mit dem Produktpool dieses Mathematikraums. Benötigt werden Python ab 3.11, g++ mit C++17 und für die ganze Prüfkette Linux mit Bash. Die privaten ZIP-Dateien liegen außerhalb des Repositories.

~~~bash
python3 -B nachtrag79/pruefen.py "$V5" "$NACHTRAG" --full
python3 -B nachtrag79/test_nachtrag.py "$V5" "$NACHTRAG"
python3 -B nachtrag79/pruefkette.py "$ARCHIVORDNER" "$NACHTRAG" --voll
~~~

Die schnelle Prüfung verwendet die gespeicherten Suchbäume. Sie prüft jede Maske, alle sieben Gleichungen, die Elternkanten, die Zielverbindungen und die neun V5-Wege. Der historische C++-Prüfer wiederholt dabei die 160 kleinen Gegenproben und die Suche nach direkten Schritten bis 76. Mit `--full` berechnet er auch beide begrenzten Suchbäume neu. Die gesamte Prüfkette mit `--voll` schließt die historische Untergrenzenrechnung ein. Der Archivordner enthält die ursprünglichen HALVETH-ZIPs für V5, Reissverschluss-2026-12-12, Rueckwaerts-83-2026-12-12 und Schaltungsrekonstruktion-77.

Die Vereinigung umfasst **2.083** Pläne. Davon haben 7 genau 77 Produkte, 106 haben 78 und 1.970 haben 79. Der Zielplan 78/195 selbst liegt außerhalb dieser gespeicherten Menge. Die Pläne 79/193, 79/198, 79/215 und 79/223 sind direkte Rang-eins-Nachbarn des Ziels. Drei davon kommen als vorletzter Zustand in den neun kürzesten Wegen vor. Sämtliche Zwischenzustände dieser Wege sind enthalten. Bei keiner der 2.083 Belegungen liefert ein einzelner Rang-eins-Schritt höchstens 76 Produkte.

Es bleibt bei **26 ≤ K_min ≤ 77**. Die ehemals berichteten 3.035 Zustände sind nicht durch diesen Datensatz belegt. Für die nächste Forschungsphase bleibt die Frage offen, ob die gemeinsame Nullraumstruktur die ganze erreichbare 79er-Komponente charakterisiert und ob sich darin ein Plan mit höchstens 76 Produkten finden oder ausschließen lässt. Ein neuer Nachweis muss die Abdeckung der gesamten Komponente begründen. Die bisherigen Wege und Gegenproben bleiben seine Vergleichsfälle.
