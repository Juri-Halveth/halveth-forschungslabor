# HALVETH · Strukturrekonstruktion V5

**Welche Grundfunktion erklärt eine beobachtete Schaltung?** Die mathematische Frage hängt von der verfügbaren Information ab. V5 berechnet Abstände, Kosten und trennende Fragen zu ganzen Funktionsklassen. Die frühere Referenz wird erst nach der Suche abgeglichen. Der Prüfstand vom 12. Dezember 2026 umfasst drei verschiedene Serien.

| Serie | Was der Entdecker erhielt | Ergebnis |
|---|---|---|
| 12 V4-Wortschaltungen | CNF, geordnete Ausgänge | 468 Bezeichnungen, 359 Funktionsklassen über die Fälle summiert, 12 eindeutige nächste Referenzen |
| 8 V4-Produktbits | CNF, ein Ausgang | 88 exakte Abstände, 8 eindeutige nächste Referenzen |
| 24 zurückgehaltene Schaltungen | Nur gemischte CNF, auch Ausgänge versteckt | 24 exakte Funktionsnachweise, danach 559.104 Belegungen gegen die Generatoren geprüft |

Die 20 V4-Gewinner stimmen mit den bisherigen Referenzen überein. Die tatsächlich beobachteten Funktionen weichen in 19 dieser Fälle von ihnen ab. Bei `ripple-cancel` verschwindet die Differenz. Die separate Auswertung nutzt selbst gebaute Familien. Sie umfasst je acht Fälle mit Wortbreiten 4, 6 und 8 nach acht Entwicklungsfällen der Breite 3. Negative Kontrollen und historische Regressionen zählen separat.

**Ein zweites Resultat betrifft den Reißverschluss.** Vom konkreten 77/201-Plan zum 78/195-Plan sind bei Rang-eins-Schritten vorübergehend genau 79 Produkte nötig. Mit dieser Obergrenze beträgt die kürzeste Länge fünf. Alle neun kürzesten Wege sind mit ihren Änderungen gespeichert. Vier davon erreichen den kleinsten Höchststand von 208 Verweisen. [Beweis, SAT-Regressionen und Grenzen](Historie.md) · [Wissenschaftliche Einordnung](Literatur.md)

## 1 · Wie viel Arbeit lässt sich mathematisch vermeiden?

Im Booleschen Ring sei D = C ⊕ F. Schreibe S(H) für die Menge der nichtlinearen Monome, die in mindestens einem Ausgang der algebraischen Normalform von H vorkommen. Für ein einzelnes Monom sei c sein Koeffizientenvektor über alle Ausgänge, entsprechend f und d. Dann ist d = c ⊕ f. Beide Vektoren f und d verschwinden genau dann, wenn f und c verschwinden. Daher gilt in jeder Breite

    K(F,D) = |S(F) ∪ S(D)| = |S(C)| + |S(F) ∖ S(C)|.

Für die reine Produktzahl entfällt damit die Berechnung von D. Eine geforderte Obergrenze B erlaubt höchstens B − |S(C)| zusätzliche Monome. Ist dieser Wert negativ, kann die ganze Suche für dieses Ziel ausfallen. **Auch F = 0 und F = C erreichen das unbeschränkte Minimum.** K allein identifiziert die beabsichtigte Funktion also selbst bei fehlerfreien Daten im Allgemeinen nicht.

Zählt T alle Paare aus Monom und Ausgang, einschließlich Konstante und linearen Termen, gilt zusätzlich

    T(F) + T(D) = T(C) + 2 |Paare(F) ∖ Paare(C)|.

Bei einer Stelle mit c = 1 steht der Koeffizient genau einmal in F oder D. Bei c = 0 steht er entweder zweimal oder gar nicht darin. V5 kontrolliert beide Identitäten. Für die Abstände und die anderen Kostenmodelle konstruiert der Vergleich trotzdem jede Differenz. Der historische 290er-Pool hat eine andere Basis und eine andere Optimierungsaufgabe. Die dortige 77 ist mit den hier gezählten Monomen nicht direkt vergleichbar.

### Wie werden Milliarden von Monomen gezählt?

Aus dem Knoten mit Kofaktoren a und b entsteht die zerlegte ANF a ⊕ x(a ⊕ b). Ein Zero-suppressed Decision Diagram (ZDD) speichert die Monommengen. Der Zweig ohne x und der Zweig mit x sind disjunkt. Ihre Kardinalitäten addieren sich. Alle Ausgänge von F und D verwenden dieselbe Knotentabelle. V5 wandelt die Ergebnisse in die ursprünglichen ROBDDs zurück und vergleicht jeden Ausgang. Zusätzlich wurden für drei Eingänge alle 256 Funktionen und 65.536 geordneten Paare per Möbius-Transformation geprüft.

| Kostenmodell | Exakt gezählte Größen im festgelegten Verfahren |
|---|---|
| Flache ANF | Verschiedene nichtlineare Monome, alle Termverweise T, Grad und Bitänderungen |
| Geteilte Produkte | Ein AND je verschiedenem Suffix der Länge mindestens zwei bei aufsteigend sortierten Variablen, Aufbau vom Ende her. Ein Ausgang mit m Termen benötigt max(0,m−1) XORs ohne geteilte Summen. |
| Faktorisierung | Für jeden erreichbaren ZDD-Knoten a ⊕ xb höchstens ein AND und ein XOR. Bei b = 1 entfällt das AND, bei a = 0 das XOR. |
| Gemeinsames ROBDD | Vereinigung erreichbarer Nichtterminalknoten, Schnittmenge als Wiederverwendung, zwei Kanten je Knoten plus Wurzelverweise |
| Arithmetische Darstellung | Beim Produktbit ein Wortprodukt mit mehreren Abgriffen, ein Residuum und die separat ausgewiesenen XOR-, AND- und Vergleichsoperationen. Beim Addierer Übertragszustände und deren Übergänge. |

`forest_bytes` ist die Länge eines definierten Nutzdatenformats mit einem Byte pro Ebene, zwei 32-Bit-Kindindizes pro Knoten und vier Byte pro Wurzel. Die echte JSON-Beleggröße steht getrennt in den Messdaten. `wire_matches` zählt die Ausgänge von F, die als exakte Funktionen eines internen Gatters vorkommen. Es gibt keine Garantie für optimale Schaltkreise. Laufzeit und Speicher hängen auch von der Auswertungsreihenfolge und bereits gefüllten Zwischenspeichern ab.

## 2 · Der Fall ripple-two

360 Variable, 1.184 Klauseln, 64 Eingänge und 32 geordnete Ausgänge. Zwei einzelne Impulse liefern keine Zweierpotenz. Es bleiben für die fehlenden Gewichte 2 und 4 genau zwei Ergänzungen der Paarhypothese. Die beiden Additionen unterscheiden sich bei genau 2⁶³ Eingaben. Immer wenn die Bits 30 und 160 verschieden sind, ändert sich die Summe um zwei.

| Funktion | Gewichte von Pin 30, 160 | Abweichende Wörter | Gemeinsame ANF-Produkte | Gemeinsame ROBDD-Knoten |
|---|---|---:|---:|---:|
| A, Addition | 2, 4 | 66,40625 % | 20.031.995.611 | 5.745 |
| B, Addition | 4, 2 | 62,5 % | 18.052.284.115 | 5.671 |
| XOR bei B | 4, 2 | rund 99,993 % | 17.515.413.209 | 3.427 |
| Null | beliebig | über 99,999 % | 17.515.413.209 | 3.560 |

Bei B kosten F und D getrennt 18.589.155.030 nichtlineare Monome. Das Teilen spart **536.870.915 Produkte**. Für dieselbe Zerlegung genügen in der festgelegten Faktorisierung 3.823 ANDs und 2.433 XORs. Das ROBDD teilt 80 Knoten. Die Operationen und Speicherzellen sind unterschiedliche Maße.

Der gemeinsame Pareto-Vergleich lässt die Klassen 11, 14, 28, 29 und 48 stehen. Je Darstellung gibt es zusätzlich eine eigene Front aus Abstand und Strukturgröße. Bei der Gewichtung q·d/2ⁿ + Größe/Maximalgröße wurde q in {1,4,16,64} variiert. B gewinnt hier in allen vier Darstellungen bei allen vier Gewichten. Für jedes nichtnegative q werden die gültigen Intervalle zusätzlich exakt durch Schnitt linearer Ungleichungen bestimmt. Die Darstellung verändert das Ergebnis.

* Beim ROBDD gewinnt für positive q unter etwa 0,720671 das XOR der Klasse 29, darüber die Addition B. Am Grenzwert liegen beide gleichauf.
* Bei den faktorisierten ANDs liegt der Wechsel von der affinen Klasse 14 zur Addition B schon bei rund 0,019078.
* Bei q·K + T ohne Abstand liegen Null und XOR bei B für die vier positiven Gewichte gleichauf. Das ist ein anderes Optimierungsziel. Auch die Normierung auf das Katalogmaximum hängt von der Katalogwahl ab.

### Welche Frage trennt am besten?

Alle übrigen Pins bleiben null. Bei Pin 30 allein erwartet A den Wert 2 und B den Wert 4. Die beobachtete Schaltung liefert 5. Bei Pin 160 erwartet A den Wert 4 und B den Wert 2. Beobachtet wurde 3.

**Für alle 51 Funktionsklassen zusammen** genügen die vier aktiven Pins 18, 211, 280 und 287, um die größte Antwortgruppe auf fünf zu begrenzen. Warum lässt sich die fünf nicht verbessern? In jedem der zwei Layouts ergeben X < Y, Y < X und X = Y genau eine Eins und zwei Nullen. Die sechs Vergleichsfunktionen sind hier verschieden. Mit der konstanten Null bleiben also bei jeder Eingabe mindestens fünf Klassen mit Antwort null. Diese fünf können später ausschließlich binär antworten. Daher braucht man im schlechtesten Fall mindestens 1 + ⌈log₂ 5⌉ = 4 Fragen. Der gespeicherte Baum erreicht vier.

In den elf Fällen mit nur einem Layout bleibt eine Dreiergruppe aus Vergleichsfunktionen und Null. Der Impuls X = 10, Y = 2 erreicht die optimale größte Gruppe drei. Die Bäume erreichen jeweils die untere Grenze von drei Fragen. Bei den elf binären Produktbitklassen pro Fall sind mindestens vier Fragen erforderlich, alle acht Bäume kommen mit vier aus. Die Bäume behandeln mathematisch gleichwertige Bezeichnungen als eine Klasse. Ein idealer Sollwert kann solche Bezeichnungen prinzipiell nicht unterscheiden.

**Voraussetzung ist eine unabhängige, fehlerfreie Sollauskunft aus dem jeweiligen Katalog.** Bei Verwendung der beobachteten Schaltung liefert `ripple-two` in der zweiten Frage 5 bei den erlaubten Antworten 2 und 4. Bei `ripple-shift` liefert sie 4.096 bei 4.097 oder 12.289. Ein Widerspruch verlangt eine offene Entscheidung. Auch ein zufällig passender Pfad würde keine historische Absicht belegen.

### Welche Änderungen stellen die Addition her?

Beim Fall `ripple-two` werden die Leitungen 99 und 344 vor der ersten Summenbildung betrachtet. Jede bleibt unverändert oder wird durch Pin 107 oder 356 ersetzt. Von neun Möglichkeiten stellen genau zwei die Addition B her. Beide brauchen zwei Ersetzungen und unterscheiden sich durch Vertauschung. Bei A gelingt keine der neun. Das gemeinsame Übertragsgatter 101 liegt im Eingangskegel von 31 Ausgängen. Der Eingriff ist eine funktionale Modellrechnung, keine Änderung der ursprünglichen Schaltung.

Für `ripple-carry` sind die beiden Auslöser die Konjunktionen der Pins (50, 222, 158) und (222, 158, 97). Jeder trifft bei 1/8 der Eingaben, beide bei 1/16. Bei gleichzeitigem Umklappen zweier verschiedener niedrigster Bits bleibt die Summe gleich. Das betrifft 1/32 aller Eingaben. Daher ändern sich 1/8 + 1/8 − 1/16 − 1/32 = **5/32** der Wörter. Das gemeinsame Gatter 322 erreicht 31 Ausgänge. Die möglichen Ersetzungen an 190 und 350 verwenden die Pins 241 und 333.

Die Statistik zählt XOR-Masken, die Zahl zusammenhängender Einsbereiche und den ganzzahligen Unterschied der als vorzeichenlos interpretierten Ausgaben C − F mit zusätzlichem Bit. Neben ±1 und ±2 kommen durch Überlauf ±(2³²−1) und ±(2³²−2) vor. Jede von null verschiedene Maske der zwölf Gewinner besteht aus genau einem zusammenhängenden Bereich. Das ist ein gemessener Befund dieser Familie.

Die unabhängige Übertragsrechnung reproduziert bei Breite 32 das gesamte Maskenhistogramm. Sie zählt zuerst 65.536 niedrige Bytepaare und führt darüber beide Überträge und die Maske mit den Vielfachheiten 1, 2, 1 für Spaltensummen 0, 1, 2. Für die gleiche vorgegebene Störfamilie bleiben bei Breite 40, 64, 96 und 128 exakt 5/32. Bei 256 Eingangsbits genügen nach dem niedrigen Byte 98.628 Zustandsübergänge und maximal 516 gleichzeitige Zustände. Diese Fortsetzung nutzt die bekannte Struktur.

## 3 · Welche Alternativen wurden zugelassen?

Für Wortfälle hat jede Stelle zwei physische Bits, innerhalb jedes Paares zunächst aufsteigend sortiert. Der globale Austausch beider Wörter ist zugelassen. Bei höchstens vier Ausnahmen werden die fehlenden Gewichte vollständig ergänzt. Beliebige Einzelvertauschungen je Stelle für asymmetrische Operationen, alternative Wortgrenzen und alle möglichen Ausgangspermutationen gehören nicht zu diesem Vergleich. Die Ausgänge sind hier von niedrig nach hoch geordnet. Die separate Architekturserie prüft unbekannte Ausgänge.

Die 18 Vorschriften modulo 2ʷ sind Addition, XOR, OR, AND, Null, Subtraktion, −X, NOT X, NOT XOR, unsigned X < Y, X = Y, X um eine Stelle nach links, Rotation R von X um eine Stelle nach rechts, X bei ungeradem X sonst Y, X XOR Y XOR (X << 1) XOR 1, X XOR (Y AND R), (X AND Y) XOR R und Addition mit gekipptem niedrigstem Bit. Pro Layout entstehen 36 Bezeichnungen. Die Klassifikation vergleicht die vollständigen Ausgabewurzeln in derselben physischen Reihenfolge. Die höchstens 512 Probeplätze je Wortfall betreffen die Vorschläge für Fragen. Der Optimalitätsnachweis folgt jeweils aus einem passenden Zeugen und der unteren Schranke.

Bei Produktbits rekonstruiert und prüft V4 zuerst den Abgriff k und die Faktoren. Der reine Faktorentausch liefert dasselbe Produkt. Für die asymmetrischen Zusatzkandidaten wird die Reihenfolge mit der kleinsten Zahl zeilenweiser Ausnahmen gewählt, bei Gleichstand die lexikographisch erste. Enthalten sind die Bits k, k−1, k+1, NOT des Zielbits, Null, Eins, die beiden niedrigsten Faktorbits, deren XOR und AND sowie X < Y in dieser Orientierung. Andere Abgriffe und die umgekehrte Vergleichsrichtung bleiben außerhalb des Katalogs.

Die Intervallmethode hält pro X den Quotienten ⌊XY/2^(k−1)⌋ und den Vergleich konstant, trennt gerade und ungerade Y und korrigiert die Ausnahmen des Residuums einzeln. Für `case-064` entstehen 622.572 Intervalle und eine Ausnahme für 4.294.967.296 Eingaben. Die zweite Rechnung verwendet euklidische Ganzzahlsummen. Alle 88 Distanzen und 24 Randsummen stimmen. Beide teilen den V4-Abgriff. Für zwei Fälle wurden zusätzlich alle 131.072 Eingaben direkt simuliert. In der arithmetischen Darstellung stehen P, L und H für die drei Produktbits, E für das Residuum, A für das AND der niedrigen Bits und T für den Vergleich. Dieses Modell setzt ein vorhandenes Wortprodukt voraus und bevorzugt dazu passende Hypothesen.

## 4 · Ausführung und Beleggrenzen

Python ab 3.11 ohne Optimierungsflag. Im Ordner mit `v5.py` ausführen. Die beiden unveränderten Eingabearchive sind durch `plan.json` gebunden. Im lokalen Forschungspaket liegt der Code unter `struktur` und die Eingaben unter `inputs`. Die Repository-Änderung enthält keine privaten Forschungsarchive.

~~~bash
set -euo pipefail
V4=../inputs/HALVETH-Funktionsrekonstruktion-V4.zip
REF=../inputs/HALVETH-REFERENZ-VERGLEICH.zip
work=$(mktemp -d)
python3 -B v5.py "$V4" --references "$REF" --out "$work/run"
python3 -B v5.py "$V4" --references "$REF" --check "$work/run"
python3 -B tests/Gegenprobe.py "$work/run/result.json" > "$work/gegenprobe.json"
~~~

Die Gegenprobe importiert kein Projektmodul. Sie spielt die 359 Wort- und 88 Produktklassen mit Skalarformeln durch. Für 56 Klassen mit je 65.536 Eingaben berechnet sie zehn Größen aus Wahrheitstabellen und Mengen neu. Sie verwendet für C die gespeicherten Diagramme. Der Bezug zu den ursprünglichen CNFs wird im vollständigen Replay geprüft.

Der Beleg enthält alle Klassen, Unterschiede, Beispiele, Fragestrategien, Masken, Reparaturen, Architekturdaten und neun Wege. Zahlen außerhalb des sicheren JavaScript-Ganzzahlbereichs stehen als Dezimalstrings darin. Die ursprünglichen V4-Dokumente bleiben bytegleich. Die Zeiten stehen separat in `metrics.json`. Nur ein erneuter Vergleich der gesamten kanonischen Beweisdatei ist ein erfolgreicher Replay. Die einzelnen Zwischenstände dienen der Diagnose. Ein ungültiger Zwischenschritt mit unverändertem Endergebnis führte zu `INVALID_CERTIFICATE`.

Im bestehenden Linux-Garden bezeichnet G den lokalen Console-Ordner mit den gebundenen Garden-Modulen. Der Start wartet im Vordergrund. Für Status und Pause ein zweites Terminal verwenden.

~~~bash
python3 -B garden_v5.py start "$V4" --references "$REF" --garden "$G"
python3 -B garden_v5.py status --garden "$G"
python3 -B garden_v5.py pause --garden "$G"
python3 -B garden_v5.py weiter --garden "$G"
~~~

`--repeat 1` am Start wählt Messnummer 1. Jede bisher unbenutzte Nummer erzeugt einen neuen Lauf. Gleiche vollständige Aufträge werden wiederverwendet. `weiter` erhält den unterbrochenen Versuch und berechnet den unvollständigen Auftrag in einem neuen Versuch von vorn. Ein einzelner Garden-Auftrag erhält CPU-Index 2, einen Rechenthread, 2.048 MiB, 900 Sekunden inklusive Replay und keine Rechen-GPU. Der Controller begrenzt den Zyklus auf 7.200 Sekunden.

`PROVED` im Hauptbeleg bezeichnet die geprüften endlichen Invarianten. Eine einzelne Referenz mit positiver Distanz trägt `COUNTEREXAMPLE` und ein trennendes Beispiel. `UNIQUE_IN_CATALOG` und `AMBIGUOUS_IN_CATALOG` beziehen sich nur auf den Abstand verschiedener Funktionen. Bei erschöpftem Budget steht `RESOURCE_LIMIT`, bei ungesicherter Zuordnung `UNKNOWN`. Ein unabhängiger Sollgeber und ein allgemeines Verfahren für unbekannte CNF-Kodierungen bleiben offen.
