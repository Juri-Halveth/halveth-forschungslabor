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

## Offline aus dem Repository-Stamm

```sh
python -B mathematikraum/restinformation/schatten_und_ketten.py
python -B mathematikraum/restinformation/redundanz.py
python -B mathematikraum/restinformation/verlust.py
python -B mathematikraum/restinformation/fackel.py
```
