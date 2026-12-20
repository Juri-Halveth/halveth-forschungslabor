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

Aus dem Repository-Stamm: `python -B mathematikraum/restinformation/schatten_und_ketten.py` und `python -B mathematikraum/restinformation/redundanz.py`.
