# Restinformation nach Trägerwechseln

## Gebundene Phase-8-Gegenprobe

Ein binäres \(n\times n\)-Muster \(X\) enthält pro Feld 0 (frei) oder 1 (abgeschattet). Der deklarierte Operator zählt 1-Bits in jeder Zeile, Spalte, Diagonale von **rechts oben nach links unten** (Index `row+column`) und schließlich in der anderen Diagonalrichtung (`row-column`). Die Reihenfolge ist wesentlich: Die Gesamtzahlen beider Diagonalrichtungen sind durch Spiegelung gleich, aber die benannten Feldpositionen mit einem hilfreichen Zusatzbit wechseln.

[`schatten_und_ketten.py`](schatten_und_ketten.py) enumeriert alle \(2^9=512\) beziehungsweise \(2^{16}=65.536\) Muster ohne Stichprobe und benutzt exakte ganze Zahlen. Die folgenden Werte wurden im bestehenden Forschungslabor unabhängig aus den im Gespräch genannten Zählungen nachgerechnet:

| Größe | Zeilen | + Spalten | + eine Diagonalrichtung | + zweite Diagonalrichtung |
| --- | ---: | ---: | ---: | ---: |
| 3×3 verschiedene Spuren | 64 | 328 | 504 | 512 |
| 3×3 eindeutige Originale | 8 | 230 | 496 | 512 |
| 4×4 verschiedene Spuren | 625 | 16.145 | 59.256 | 65.280 |

Bei 3×3 bestehen nach drei Richtungen acht zweideutige Klassen mit je zwei Mustern. Das zusätzlich **am Original** gelesene Feld oben Mitte trennt alle acht Paare; oben links trennt keines der acht Paare vollständig (504 verschiedene kombinierte Spuren). Bei 4×4 enthält eine Klasse nach drei Richtungen bis zu fünf Muster. Ein einzelnes binäres Zusatzfeld kann fünf Kandidaten nicht eindeutig unterscheiden; das beste feste Feld ergibt 62.096 statt 65.536 verschiedene kombinierte Spuren. Die Zahl verschiedener Spuren ist dabei keine Messung der physikalisch erhaltenen Information eines Materials.

Mit **vier** Richtungen bleiben bei 4×4 noch 256 Zweierklassen. Hier trennt ein passend gewähltes festes Feld alle Paare und erhöht die Zahl unterscheidbarer Muster auf 65.536. Ob ein Bit genügt, hängt also an den **vorher bereits gespeicherten Spuren**; weder die Rastergröße noch das Bit allein entscheidet das.

Die beiden im Gespräch gezeigten 3×3-Muster haben gleiche Zeilen-, Spalten- und `row+column`-Summen, aber verschiedene Summen in der anderen Diagonalrichtung und verschiedene Werte oben Mitte. Die Fallunterscheidung ist daher exakt **relativ zum deklarierten Projektionsoperator**.

## Welche Eigenschaft überlebt eine Kette?

Für einen deterministischen Übergang \(H:X\to Y\) ist eine Eigenschaft \(F:X\to Z\) aus \(Y\) genau dann bestimmbar, wenn sie auf jeder Faser von \(H\) konstant ist:

\[
H(x)=H(x')\ \Longrightarrow\ F(x)=F(x').
\]

Für die Kette \(X_0\xrightarrow{H_1}X_1\xrightarrow{H_2}\cdots\xrightarrow{H_n}X_n\) gilt dieselbe Bedingung für die Komposition \(H_n\circ\cdots\circ H_1\). Wenn zwei Ursprünge mit unterschiedlichem \(F\) schon bei \(X_k\) denselben Zustand besitzen, sind ihre Zustände nach **jeder** weiteren deterministischen Fortsetzung gleich. Weder zehn noch eine Million Folgeschritte können \(F\) dann allein aus dem Endzustand zurückholen. Umgekehrt kann eine Eigenschaft beliebig viele Schritte überleben, wenn jeder Übergang sie bewahrt. Im 3×3-Beispiel bleibt die Gesamtzahl abgeschatteter Felder bereits in den Zeilensummen erkennbar, obwohl das Original mehrdeutig ist.

Das erfolgreiche Zusatzbit ist ein **zusätzlicher Messzweig am Original**: \(X\to(H(X),b(X))\). Es ist kein späteres Auslesen eines bereits verlorenen Bits aus \(H(X)\). Diese Unterscheidung trennt zusätzliche Beobachtung von bloßer Umkodierung eines bestehenden Trägers.

## Phase 9: Mindestzahl, Ausfall und fehlerhafte Zusatzfelder

[`redundanz.py`](redundanz.py) gruppiert erneut alle 65.536 binären 4×4-Muster nach den **intakt vorausgesetzten** Zeilen-, Spalten- und `row+column`-Summen. Die Verteilung der 59.256 Spuren nach Zahl möglicher Originale ist:

| Originale pro Spur | 1 | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Spuren | 54.272 | 4.016 | 672 | 264 | 32 |

Aus allen Kandidatenpaaren innerhalb derselben Spur entstehen 7.936 kollidierende Paare, aber nur **13 verschiedene Bit-Differenzmuster**. Für eine fest gewählte Menge \(S\) zusätzlich gespeicherter Rasterfelder sei \(d(S)\) die kleinste Zahl ausgewählter Felder, in denen sich irgendein solches Paar unterscheidet. Die vollständige Enumeration aller \(2^{16}\) Feldmengen liefert:

| Bedingung an \(d(S)\) | Bedeutung bei intakten Projektionssummen | Kleinste Feldzahl | Zahl optimaler Feldmengen |
| --- | --- | ---: | ---: |
| \(d\geq1\) | Exakte Rekonstruktion | 3 | 8 |
| \(d\geq2\) | Ein **bekanntes** fehlendes Zusatzfeld verkraftbar | 4 | 2 |
| \(d\geq3\) | Einen **unbekannt platzierten** falschen Zusatzbitwert korrigierbar | 7 | 24 |

Die im Gespräch markierten Felder mit nullbasierten Positionen \(\{2,6,7\}\) und \(\{2,6,7,12\}\) gehören zu den jeweiligen optimalen Mengen. Drei Bits sind auch informationstheoretisch nötig, weil eine Projektionsspur bis zu fünf Originale zulässt und \(2^2<5\). Die Vollsuche zeigt zusätzlich, dass **drei gewöhnliche feste Feldmessungen tatsächlich genügen**. Bei **vier** intakten Projektionsrichtungen sinken die kleinsten Feldzahlen für dieselben drei Ziele auf 1, 2 und 3; hierfür gibt es 8, 28 und 56 optimale Feldmengen.

### Ungesteuert erhaltene Feldspuren

Ein getrenntes, **deklariertes** Zufallsmodell lässt die drei Projektionsrichtungen immer intakt und jedes der 16 Zusatzfelder unabhängig mit Wahrscheinlichkeit \(p=1/10.000\) überleben. Unter dieser Annahme sind zwei Fragen verschieden:

- **Universelle Rekonstruktion:** Das überlebende Feldset muss *jedes* der 65.536 möglichen Originale trennen. Die exakte Teilmengenzählung ergibt eine Wahrscheinlichkeit von etwa \(8{,}04177005\times10^{-12}\). Überleben genau drei zufällig ausgewählte Felder, schaffen dies nur \(8/\binom{16}{3}=1/70\) der Sets. Bei genau vier sind es \(522/\binom{16}{4}=261/910\).
- **Ein zufällig gewähltes Original:** Bei zusätzlich **gleichverteilt angenommenen** Originalmustern beträgt die Wahrscheinlichkeit, dass das konkrete Original aus den überlebenden Daten eindeutig ist, etwa \(0{,}8282148278\). Schon ohne Zusatzfelder sind \(54.272/65.536=0{,}828125\) der Originale durch ihre Projektionsspur eindeutig. Dieser Durchschnitt ist keine Garantie für ein bestimmtes unbekanntes Original.

Die erste Wahrscheinlichkeit zählt erfolgreiche Feldmengen. Die zweite mittelt außerdem über mögliche Originale und wird mit einer endlichen Einschluss-Ausschluss-Rechnung über jede Mehrdeutigkeitsklasse bestimmt. Beide gelten nur für **16 unabhängige Zusatzspuren bei dauerhaft intakten Projektionssummen**, nicht für tausende reale physikalische Wechselwirkungen. Gemeinsame Ausfälle, fehlerhafte Summen, Messrauschen oder unbekannte Verteilungen verlangen andere Modelle. Ein einzelner Trägerausfall ist nur dann durch die Vier-Feld-Konstruktion abgedeckt, wenn die ausgefallene Position erkennbar ist; ein unerkannter falscher Bitwert benötigt die Sieben-Feld-Konstruktion.

Der endliche Rasterversuch ist ein mathematisches Modell für gespeicherte Schatten-Summen. Ein echter Trägerwechsel durch Reflexion, Absorption oder bleibende Materialveränderung braucht einen eigenen physikalischen Operator, Messfehler, Kalibrierung und Kontrollen. Bei rauschenden oder stochastischen Übergängen wird aus exakter Gleichheit eine andere, ausdrücklich zu definierende Frage nach unterscheidbaren Verteilungen und Fehlerraten.

## Phase 10 – Alle 31 Träger können ausfallen

Die übergebene Rechnung wurde in [verlust.py](verlust.py) neu implementiert.
Die 65.536 Originale sind gleich wahrscheinlich. Vier Zeilen, vier Spalten,
sieben Diagonalen mit konstantem `row+column` und 16 Einzelfelder ergeben
31 separat gespeicherte Werte. Auch die beiden kurzen Eckdiagonalen zählen
als eigene Träger neben den gleichwertigen Einzelfeldern. Jeder Wert bleibt
unabhängig von Inhalt und anderen Trägern mit Wahrscheinlichkeit p = 1/10.000
korrekt und unter seiner bekannten Adresse verfügbar. Setze q = 1 − p.

| Ereignis | Wahrscheinlichkeit als Anteil |
| --- | ---: |
| Mindestens ein Wert bleibt, auch eine Null zählt | 0,0030953544918552 |
| Mindestens eine Abschattung ist sicher nachweisbar | 0,0020666574712594 |
| Das konkrete Original ist eindeutig | zwischen 4,91860895018 und 4,91860895023, jeweils mal 10⁻²⁰ |

Der erste Anteil ist 1 − q³¹. Hat ein Original m positive Messwerte, ist der
zweite Anteil für dieses Original 1 − qᵐ. Mittelung erfolgt über alle Originale
einschließlich des leeren Musters. Bei ausschließlich Nullen bleibt das leere
Muster möglich. Ein positiver Wert schließt es aus. Die dritte Frage verlangt
genau einen Kandidaten für die erhaltenen Werte des konkreten Originals.

### Wie die Schranke entsteht

Jede nicht erfasste Zelle lässt sich unbemerkt umschalten. Für jede Auswahl
von Linien müssen daher alle von ihnen ausgelassenen Zellen als Einzelwerte
vorliegen. Die übrigen Einzelwerte sind frei wählbar. Für jede so erhaltene
Auswahl bis Größe acht zählt das Programm eindeutige Originale.

| Erhaltene Werte | Vollständig abdeckende Auswahlen | Erfolgreiche Paare aus Auswahl und Original |
| ---: | ---: | ---: |
| 0–3 | 0 | 0 |
| 4 | 2 | 32 |
| 5 | 54 | 3.204 |
| 6 | 702 | 131.444 |
| 7 | 6.622 | 4.232.242 |
| 8 | 50.799 | 91.235.230 |

Beispielsweise genügen alle vier Zeilensummen für genau 16 Originale,
bei denen jede Zeile vollständig leer oder vollständig gefüllt ist.
Dasselbe gilt für Spalten. Je mehr als eine Lösung pro Messvektor vorliegt,
desto weniger eindeutig rekonstruierbare Originale gibt es.

Nach Abzug der bekannten Einzelwerte hat jede Linie mit r offenen Feldern
r+1 mögliche Summen. Diese bilden die Stellen eines gemischten Zahlensystems.
Zwei Bitmengen markieren erreichbare und mehrfach erreichbare Summenvektoren.
Bei jeder offenen Zelle bleibt für den Wert 0 der alte Index erhalten. Für
den Wert 1 wird er um die Summe der betroffenen Stellengewichte verschoben.
Überlappungen und bereits mehrdeutige Einträge ergeben die neue Mehrdeutigkeit.
Jeder eindeutige Index zählt für jede Belegung der bekannten Einzelwerte einmal.

Unabhängig davon liefert Einschluss-Ausschluss die Anzahl Cₖ aller abdeckenden
Auswahlen. Für jede Teilmenge T von Zellen mit m(T) sie berührenden Trägern
addiert man (−1)^|T| mal den Binomialkoeffizienten aus 31−m(T) und k.
Beide Zählungen der Abdeckung stimmen bis einschließlich acht überein.
Für die Untergrenze wird die letzte Tabellenspalte je Zeile mit
pᵏ q^(31−k) / 65.536 gewichtet und summiert. Für die Obergrenze kommt ab
k = 9 die gesamte Masse Cₖ pᵏ q^(31−k) hinzu. Die JSON-Ausgabe enthält
die exakten Bruchgrenzen. Die Übernahme gab ein weiteres Intervall mit
Restabschätzung ab acht vor, das die neuen Grenzen einschließt.

## Phase 11 – Nur die letzte Generation bleibt sichtbar

[fackel.py](fackel.py) untersucht ein ergänzendes Modell für ein einzelnes
Ursprungsbit. Jeder Träger hat zwei mögliche Nachfolger und verschwindet nach
der Übergabe. Jede Verbindung gelingt unabhängig mit Wahrscheinlichkeit s.
Fehlende Zweige erzeugen keine Nachkommen. Beobachtbar sind ausschließlich
Werte und Ausfälle der letzten Generation. Es gibt keine Rückfrage an Eltern.
Die folgenden Parameter sind gewählte Modellbeispiele.

Für reine Kopien genügt ein einziger erreichbarer Nachkomme. Mit R₀ = 1 gilt

\[
R_{n+1}=1-(1-sR_n)^2.
\]

Beide Zweige müssen scheitern, damit keine Spur bleibt. Die Folge fällt
monoton, weil die Abbildung auf [0,1] monoton wächst und R₁ ≤ R₀ gilt.
Sie bleibt über jedem Fixpunkt in [0,1] und konvergiert zum größten davon.
Dieser ist 0 für s ≤ 1/2 und (2s−1)/s² für s > 1/2. Mit dem kleinen p aus
Phase 10 wäre der Grenzwert also null. Bei s = 3/4 ist er 8/9.

**Vermischung.** Auf jeder erfolgreichen Verbindung übernimmt das Kind
das logische ODER aus Elternbit und einem unabhängigen, unbeobachteten
Fremdbit, das mit Wahrscheinlichkeit 1/4 gesetzt ist. Eine Null am Ende
erzwingt eine Null am Ursprung. Bei ausschließlich Einsen kann der Ursprung
in jeder endlichen positiven Tiefe auch null gewesen sein, weil schon die
ersten erfolgreichen Übergaben Fremdeinsen enthalten konnten. Bei vollständigem
Ausfall bleiben beide Ursprünge möglich. Entscheidend ist logische Eindeutigkeit,
auch wenn eine Alternative sehr unwahrscheinlich ist.

Bei Ursprungswert null gilt für den Fortbestand einer Null die gleiche
Rekursion mit s' = (3/4)(3/4) = 9/16. Die Grenzwerte für die eindeutige
Bestimmung sind 32/81 bei Ursprung null, 0 bei Ursprung eins und 16/81
bei Gleichverteilung. Bei reinen Kopien sind es für beide Werte 8/9.
Für Tiefe zwei prüft der Code alle 3⁶ Kantenbelegungen pro Ursprungsbit
und Variante. Für Tiefe eine Million schließt er die Rekursion durch
gerichtetes Runden ein und stoppt bei einem stabilen Intervall. Der Abstand
zum Grenzwert ist in beiden Beispielen kleiner als 10⁻²⁰. Diese Rechnung
beschreibt weder reale Ausfallraten noch physikalische Übertragungswege.

## Phasen 12 und 13 – Das Beziehungsbit

[beziehungsbit.py](beziehungsbit.py) verwendet zwei unabhängige Bäume aus Phase 11
mit s = 3/4 und Fremdeins-Wahrscheinlichkeit m = 1/4. Die Wurzeln A und B
sind unabhängig und fair. Gesucht ist X = A XOR B. Für jede Beobachtung
wird die größere der beiden gemeinsamen Wahrscheinlichkeiten für Beobachtung
und X gewertet. Ihre Summe ist die optimale Trefferquote bei gleichem Preis
beider Fehler. Eine fehlende Messung bleibt von einer gemessenen Null getrennt.

| Beobachtung | Generation 1 | Generation 2 |
|---|---:|---:|
| Vollständig oder Gruppen ohne Namen | 82,6912 % | 74,6960 % |
| Anzahlen der Nullen und Einsen zusammen über beide Gruppen | 78,6125 % | 69,2899 % |
| Nur Anzahl der Nullen | 76,6350 % | 67,8419 % |
| Gibt es irgendwo eine Null? | 66,3456 % | 62,3480 % |
| Nur Baum A oder keine Beobachtung | 50 % | 50 % |

Der Prüfer zählt 81 bzw. 6.561 Beobachtungspaare mit rationalen Gewichten.
Eine zweite Rechnung faltet die Verteilungen der Anzahlen auf Kindebene
und prüft beide Zählvarianten gegen die Enumeration.

### Was auch ohne Kenntnis von Verlustwahrscheinlichkeit und Tiefe gilt

Sei D(y) die Wahrscheinlichkeit von y unter Wurzel 0 abzüglich jener unter
Wurzel 1. Enthält y eine Null, ist D positiv für mögliche Beobachtungen.
Andernfalls ist D höchstens null. Bei gleichem Ausfallmuster liefert eine
Wurzel 1 immer ausschließlich Einsen auf allen erhaltenen Plätzen.
Die Differenz der gemeinsamen Massen für X = 0 und X = 1 ist
D(a)D(b)/4. Damit ist die Entscheidung X = 1 genau dann optimal zu wählen,
wenn genau eine Gruppe eine Null enthält. Bei Gleichstand sind beide erlaubt.
Die Regel benötigt weder die Gruppennamen noch s oder die Generation.
Sie erhält die Trefferquote, kann aber den Grad der Sicherheit verlieren.

Sei r die Wahrscheinlichkeit, dass ein Baum mit Wurzel 0 mindestens eine
Null zeigt. Die vier Wurzelpaare ergeben für die Gruppenregel die Trefferquote
1/2 + r²/2. Ohne Gruppen wähle X = 1, wenn irgendwo eine Null auftritt,
sonst X = 0. Das ergibt 1/2 + r²/4. Bei r → 32/81 folgen 7585/13122
und 7073/13122. Diese Zahlen setzen die konkreten Modellparameter voraus.

Bei reiner Nullenzahl können die optimalen Entscheidungen wechseln.
Für zwei Nullen in Generation 1 ergibt s = 1/2 die Wahl 0 und s = 3/4
die Wahl 1. Für drei Nullen bei s = 3/4 ergibt Generation 2 die Wahl 0
und Generation 3 die Wahl 1. Hier wird ausschließlich die Nullenzahl übergeben.
Für eine gemittelte Trefferquote bei unbekannten Parametern müsste man
festlegen, wie diese verteilt sind.

### Schranken für die ungeordneten Spuren

Beide Zählprozesse sind Markovprozesse. Die nächste Nullenzahl hängt nur
von der aktuellen Nullenzahl ab, das nächste Zahlenpaar nur vom aktuellen
Paar. Jede spätere Entscheidung ließe sich aus früheren Zählwerten durch
Simulation nachbilden. Die optimalen Quoten sinken daher monoton oder bleiben
gleich und besitzen Grenzwerte. Die Ja-Nein-Regel liefert beiden eine Untergrenze.

Für eine obere Schranke geben wir einem Hilfsbeobachter zusätzliche Daten.
Fixiere Tiefe d vor der letzten Generation n. Markiere jeden dort aktiven
Knoten, der mindestens einen erfolgreichen Weg ohne Fremdeins bis n hat.
Die Markierungen sind unabhängig mit Wahrscheinlichkeit r_(n−d) und unabhängig
vom Wert am Knoten. Der Hilfsbeobachter erhält die Anzahl markierter Nullen,
markierter Einsen und aktiver unmarkierter Knoten. Diese drei Zahlen genügen,
um die späteren ungeordneten Summen statistisch zu simulieren. Dazu zieht man
für jeden Knoten einen unabhängigen Teilbaum bedingt auf seinen Markierungsstatus
und addiert die Ergebnisse. Unmarkierte Knoten können nur Einsen oder Ausfälle
liefern, unabhängig von ihrem früheren Wert. Für die reine Nullenzahl genügt
deshalb sogar die Anzahl markierter Nullen.

Für festes d ist die optimale Quote des Hilfsbeobachters eine stetige Funktion
der Markierungswahrscheinlichkeit (endliche Summen und Maxima). Daher darf
im Grenzwert 32/81 eingesetzt werden. Der Code prüft d = 1 bis 3 für beide
Zahlen und d = 1 bis 4 für Nullen allein. Die engsten Schranken, nach außen
gerundet, ergeben 53,9018–56,1266 % bzw. 53,9018–55,3971 %. Die exakten
Grenzwerte sind offen. Die unbekannte Übertragungsregel und die unbekannte
Quellenzahl sind in diesen Versuchen nicht modelliert.

### Phase 13 – Engere Schranken bei bekannter Tiefe und Rate

[nullenzahl.py](nullenzahl.py) stammt aus der Nutzerübergabe, SHA-256
`ca9a4eed25a780b8d8e383cbc6cb66644c89c3fa26f7566171edea837c87fdca`.
Bei Beobachtung allein der Nullenzahl liegt die optimale langfristige
Trefferquote zwischen **54,5058 % und 54,5942 %** (nach außen gerundet).
Damit übertrifft sie die Anwesenheitsfrage mit 53,9018 %. Das Intervall
gilt für die Nullenzahl, nicht für die gemeinsame Zählung von Nullen und Einsen.

Die Untergrenze nutzt eine explizite randomisierte Entscheidungsregel für
Tiefen ab 1380. Für große positive Anzahlen wechselt sie zunehmend zum Tipp
„gleich“. Die Obergrenze betrachtet die bis zum Ende fortbestehenden
Nulllinien an einem Schnitt bei Tiefe 40. Abrundung und Abschneiden oberhalb
von 600 Linien unterschätzen die Überlappung der beiden Verteilungen.
Der Code prüft die Schranken mit Brüchen und gerichteter Rundung.
Die endlichen Trefferquoten und die oberen Schranken der Schnitte 1 bis 4
wurden mit den Zählverteilungen aus beziehungsbit.py verglichen.

## Phase 14 – Welche Regel gilt?

[beobachter.py](beobachter.py) prüft zwei vorgegebene Regeln. Jede erfolgreiche
Kante verknüpft das Elternbit mit einem unabhängigen Fremdbit per ODER oder UND.
Die Erfolgswahrscheinlichkeit bleibt 3/4. Die frühere Beobachtung nach einer
Generation ist A = (0,1), B = (1,1). Gesucht ist das XOR der beiden fairen,
unabhängigen Wurzelbits. Bei ODER erzwingt die Null eine Null an Wurzel A.
Bei B haben zwei Einsen die relativen Wahrscheinlichkeiten p² und 1 unter
Wurzel null und eins, wobei p die Fremdeinsrate bezeichnet. Bei UND erzwingt
jede gemessene Eins eine Eins an ihrer Wurzel.

| Regel | p = 1/4 | p = 3/4 |
|---|---:|---:|
| ODER, Wahrscheinlichkeit für XOR = 1 | 16/17 | 16/25 |
| UND, Wahrscheinlichkeit für XOR = 1 | 0 | 0 |

Die Übergabe veränderte Regel und Rate gleichzeitig. Der Vergleich innerhalb
jeder Spalte isoliert den Regelwechsel. Für das aktive Experiment gelten
die zwei ursprünglichen Kandidaten ODER mit p = 1/4 und UND mit p = 3/4.
Pro Runde setzt der Beobachter einmal 0 und einmal 1, jeweils mit zwei
unabhängigen Kindversuchen. Eine beobachtete Änderung von 0 auf 1 schließt
UND aus, die umgekehrte Änderung schließt ODER aus. Ohne Änderung bleiben
beide Kandidaten möglich. Bei beiden Änderungsrichtungen scheitert die
Annahme einer festen Regel. Ausfälle zählen separat.

Pro Runde können genau zwei Versuche die tatsächlich geltende Regel enthüllen,
jeweils mit Wahrscheinlichkeit 3/16. Die Wahrscheinlichkeit einer eindeutigen
Bestimmung nach t Runden ist 1 − (13/16)^(2t). Nach acht Runden sind es
96,3928 %. Das ist eine exakte Modellrechnung für 32 Kindversuche.

**Rückschluss auf früher.** Vor der historischen Beobachtung setzen wir beide
Modelle gleich wahrscheinlich und unabhängig von den Wurzelbits an. Danach
stehen ihre Gewichte im Verhältnis 17 zu 9. Also gilt P(XOR = 1) = 8/13.
Ein neuer Versuch mit Eingabe 0 und zwei beobachteten Nullen multipliziert
das relative Gewicht von ODER mit (3/4)². Die Wahrscheinlichkeit sinkt auf
16/33. Der beste Tipp wechselt damit von 1 auf 0, obwohl beide Regeln
noch möglich sind. Wird die frühere Regel unabhängig von der heutigen
gezogen, bleibt die Wahrscheinlichkeit selbst bei eindeutigem Nachweis
von UND heute bei 8/13. Die zeitliche Verbindung ist eine Modellannahme.
Eine beliebige unbekannte Regelfamilie und die Zahl der Quellen bleiben offen.

## Phase 15 – Unbekannter binärer Kanal

Eigene Umsetzung der übergebenen Formel. Zwei unabhängige faire Wurzeln,
geordnete Historie A=01, B=11. Wir betrachten vollständige Beobachtungen
(keine Ausfälle oder unabhängige, wertneutrale Ausfälle). Die bedingten
Einswahrscheinlichkeiten a und b gelten bei Eingabe 0 und 1 unverändert
für Vergangenheit und Kalibrierung. Bei bedingt unabhängigen Ausgaben
haben 01 und 11 die Likelihoods f(p)=p(1-p) und g(p)=p². Für die gemeinsamen
Massen von Historie und jeweiliger XOR-Klasse gilt

    4 (M_gleich − M_verschieden) = (f(a)−f(b))(g(a)−g(b))
                                = (a−b)²(a+b)(1−a−b).

Zuerst M_gleich + M_verschieden > 0 prüfen. Sonst ist die Historie unmöglich.
Bei a=b oder a+b=1 herrscht dann Gleichstand. Sonst gewinnt gleich für
a+b<1 und verschieden für a+b>1. Das ist eine Regel für bekannte Parameter.
Endliche Schätzungen nahe der Grenze geben keine sichere Entscheidung.
Exakte Enumeration aller vier Wurzelpaare je Rasterpunkt (Schritt 1/100)
ergibt 5000 gleich, 5000 verschieden, 197 Gleichstände, 4 unmöglich.

## Phase 16 – Was übersehen Einzelmessungen?

Zwei stationäre Modelle haben a=1/4, b=1/2. Für Eingabe 0 bleiben beide
Ausgaben unabhängig. Für Eingabe 1 zieht Modell I zweimal unabhängig,
Modell II kopiert innerhalb jedes Paares denselben fairen Zufallswert.
Verschiedene Paare sind bedingt auf die Eingaben unabhängig. Eine einzelne
Ausgabe je frischem Paar hat in beiden Modellen dieselbe Verteilung, auch
bei adaptiver Eingabewahl. Für 01,11 ergibt sich trotzdem P(XOR=1 | Historie)
von 16/35 in I und 8/9 in II. Bei vollständigen Paarverteilungen bleibt
die Differenzformel mit f und g als gemessenen Wahrscheinlichkeiten für
01 und 11 je Eingabe gültig, solange die Gruppen unabhängig bleiben.

Ein vorab festgelegter Testblock besteht aus acht vollständigen Paaren
bei Eingabe 1. Alarm genau dann, wenn alle Paare intern übereinstimmen
und drei bis fünf davon 11 sind. Von 4^8 geordneten Folgen erfüllen
56+70+56=182 die Regel. Bei 16 unabhängigen identisch verteilten Bits mit
unbekanntem Einsanteil p und q=p(1-p) ist die Alarmwahrscheinlichkeit

    56 q^6 (p^4 + (1-p)^4) + 70 q^8 = 56 q^6 − 224 q^7 + 182 q^8.

Die Ableitung nach q ist q^5 (336 − 1568 q + 1456 q²). Die Klammer fällt
auf [0,1/4] bis 35. Somit liegt das Maximum bei p=1/2, mit 182/65536.
In II sind 256 Folgen gleich wahrscheinlich, davon lösen 182 Alarm aus.
Die Aufzählung prüft die Formel auf 101 p-Werten. Ein Alarm ist Evidenz
gegen die angenommene unabhängige identische Verteilung. Seine Ursache
bleibt offen. Kein Alarm beweist Unabhängigkeit. Die Fehlalarmgrenze gilt
für einen Block, nicht für wiederholtes Testen bis zum ersten Treffer.
Alle Werte sind Modellrechnungen, keine Sensormessungen.

## Phase 17 – Drei Empfangskanäle

Übernommenes urspruenge.py, SHA-256
ffed84c1f18b8f628a337407dff66068124874bb5f1d53fba682dd4102328804.
Für acht identische, fehlerfreie Runden beträgt das Likelihood-Verhältnis
000 zu 012 bei unabhängigen fairen Quellen und Runden 2^16. Alle fünf
Partitionen bleiben möglich. Ein idealer Eingriff an A trennt drei Modelle
eindeutig, 011 und 012 teilen sich das vierte Muster. Jedes Paar verschiedener
Eingriffsorte trennt alle fünf. Drei gemeinsam gesteuerte Sender bleiben passiv
von einer Quelle mit drei Kopien ununterscheidbar. Dokumentierte Wurzeln im
Beleggraphen garantieren keine statistische Unabhängigkeit.

## Phase 18 – Ohne Herkunftsvermerke

Eigene Modellwahl in spuren.py. Drei synchronisierte, vollständig beobachtete
Kanäle. Feste Partition, unabhängige faire Quellen je Runde, pro Kanal und
Runde unabhängiger Bitfehler mit bekannter Wahrscheinlichkeit 1/10.
Vier Klassen je Runde (alle gleich oder A, B, C abweichend) reichen wegen
Komplementsymmetrie. Beispielsweise hat 000 die Klassenwahrscheinlichkeiten
(730,90,90,90)/1000 und 001 hat (410,90,90,410)/1000.

Das beste Modell muss mindestens die 80-fache Likelihood des zweitbesten
haben, sonst bleibt die Entscheidung offen. Unter dem wahren Modell hat
jeder der vier konkurrierenden Likelihood-Quotienten gegen die Wahrheit
Erwartungswert eins. Markov und die Vereinigungsabschätzung begrenzen
die Wahrscheinlichkeit einer falschen Festlegung auf 4/80 pro vorab
festem Block. Das ist keine bedingte Fehlerquote unter den Entscheidungen.
Alle Häufigkeitsvektoren werden mit Multinomialgewichten exakt summiert,
zusätzlich werden für drei Runden alle 512 Rohfolgen gegengeprüft.

64 Runden, Prozent aller Blöcke je wahrer Partition, gerundet

| Modell | richtig | offen | falsch |
|---|---:|---:|---:|
| 000 | 98,613675 | 1,378020 | 0,008305 |
| 001, 010, 011 jeweils | 96,578863 | 3,398964 | 0,022173 |
| 012 | 95,163771 | 4,802472 | 0,033757 |

Separate Gegenprobe für perfekte Übereinstimmung. Das erste Modell ordnet
auch drei konstante Nullfolgen der Länge acht 000 zu. Unter unabhängigen,
zeitlich je Kanal identisch und unabhängig verteilten Bits mit beliebigen
festen Einsraten sind bei gegebener Einszahl k alle Anordnungen gleich
wahrscheinlich. Bei gleichen Zählwerten ist die Chance der vollständigen
Übereinstimmung 1/binom(n,k)^2, also 1/4900 bei vier Einsen in acht Runden
und 1 bei null Einsen. Keine Korrektur des Klassifikators, separater Test.
Keine Aussage über reale Senderzahlen, serielle Abhängigkeit, fehlende
Zeitzuordnung oder nachträglich ausgesuchte Fenster. Rein synthetisch.

## Phase 19 – Zeitspuren ohne gemeinsame Uhr

Übernommenes zeitspuren.py, SHA-256
708fa7b4d2a76c010c6f9a62c120174392d55aa64355c3ea6fd4ffa7ef968d2e.
Offline ab Python 3.10, ohne Optimierung. Das Programm vergleicht je zwei
synthetische Aufzeichnungen mit ganzzahligen Zeitstempeln. Es prüft sieben
positive Taktverhältnisse und alle Versätze mit mindestens acht exakten
Treffpunkten. Die Suchmenge steht vor dem Bitvergleich anhand der Zeiten fest.
Unter unabhängigen fairen Bits über Kanäle und Zeit sowie wertunabhängigen
Ausfällen hat die Fehlerzahl bei m gemeinsamen Zeiten die Verteilung
Bin(m, 1/2). Die Bonferroni-Korrektur gilt je Block über alle Paarvergleiche
und Ausrichtungen. Sie garantiert weder die richtige Ausrichtung noch die
Herkunft. Die vier Blöcke sind getrennte Versuche.

| Block | Tests insgesamt | Treffer AB / AC / BC |
|---|---:|---|
| 16 Bits, gleiche Taktrate | 159 | 1 / 1 / 1 |
| 96 Bits, Lücken und Bitfehler | 8732 | 1 / 1 / 1 |
| Unabhängige Kontrollfolge C | 8732 | 1 / 0 / 0 |
| 64 alternierende Bits | 3957 | 203 / 203 / 203 |

Im ersten Block sind die Versätze +4, +7 und +3. Im zweiten ergeben sich
B = 2A + 4 (16 Fehler bei 80 Treffpunkten), C = 3A + 7 (17 bei 82)
und C = 3B/2 + 1 (15 bei 82). Einsetzen der ersten Gleichung in die dritte
liefert die zweite. Die periodische Folge liegt außerhalb des Nullmodells.
Die 203 Treffer sind keine 203 unabhängigen Herkunftsnachweise.

Gegenbeispiel bei gleichem Takt und konstanter Laufzeit. Der beobachtete
Versatz ist die Summe aus Uhrenversatz und Laufzeit. Die Aufteilungen
4 + 0, 1 + 3 und 0 + 4 erzeugen identische Zeitstempel. Eine Entfernung
lässt sich daraus allein auch bei bekannter Geschwindigkeit nicht bestimmen.

## Offline aus dem Repository-Stamm

```sh
python -B mathematikraum/restinformation/schatten_und_ketten.py
python -B mathematikraum/restinformation/redundanz.py
python -B mathematikraum/restinformation/verlust.py
python -B mathematikraum/restinformation/fackel.py
python -B mathematikraum/restinformation/beziehungsbit.py
python -B mathematikraum/restinformation/nullenzahl.py
python -B mathematikraum/restinformation/beobachter.py
python -B mathematikraum/restinformation/kanalpaare.py
python -B mathematikraum/restinformation/urspruenge.py
python -B mathematikraum/restinformation/spuren.py
python -B mathematikraum/restinformation/zeitspuren.py
```
