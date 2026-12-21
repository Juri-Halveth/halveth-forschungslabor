# Spiegelungen, Fixpunkte und die Zahl Eins

## Gebundene Aussage

Die Grundmenge ist \(\mathbb Z\), die Menge aller ganzen Zahlen. Für ein festes \(c\in\mathbb Z\) sei \(T_c:\mathbb Z\to\mathbb Z\) durch \(T_c(n)=c-n\) definiert. Gleichheit meint dieselbe ganze Zahl. Dann ist \(T_c\) eine streng ordnungsumkehrende Involution, denn \(T_c(T_c(n))=n\). Ihre Fixpunktmenge ist

\[
\operatorname{Fix}(T_c)=
\begin{cases}
\{c/2\},&c\text{ gerade},\\
\varnothing,&c\text{ ungerade}.
\end{cases}
\]

**Beweis:** \(T_c(n)=n\) gilt genau dann, wenn \(c-n=n\), also \(2n=c\). In \(\mathbb Z\) hat diese Gleichung genau eine Lösung für gerades \(c\) und keine für ungerades \(c\). Für \(c=0\) ist der einzige Fixpunkt \(0\); die Kardinalität dieser Menge ist \(1\). Für \(c=1\) gibt es keinen ganzzahligen Fixpunkt. Die Eins bezeichnet hier eine *Anzahl* und wird nicht aus einem physikalischen Nichts erzeugt.

## Wie stark ist die Voraussetzung?

Jede streng ordnungsumkehrende Bijektion \(f:\mathbb Z\to\mathbb Z\) hat die Form \(f(n)=c-n\): Zwischen \(f(n+1)\) und \(f(n)\) kann wegen der Surjektivität und strengen Ordnung keine weitere ganze Zahl liegen. Daher ist \(f(n+1)=f(n)-1\), und mit \(c=f(0)\) folgt die Formel für alle positiven und negativen \(n\). Sie ist automatisch eine Involution. Innerhalb **dieser** Klasse entscheidet also die Parität des Spiegelzentrums über null oder genau einen Fixpunkt.

Für eine beliebige Involution auf einer unendlichen Menge gilt das nicht. Die Identität auf \(\mathbb Z\) fixiert alle Elemente. Eine Vertauschung \(T(2k)=2k+1\), \(T(2k+1)=2k\) fixiert keines. Die Involutionsbedingung allein erzwingt somit weder Existenz noch Eindeutigkeit. Der bekannte Paritätsbeweis für *endliche* Mengen ungerader Größe lässt sich nicht durch „unendlich ist ungerade“ ersetzen.

## Drei verschiedene Einsen

| Rechnung | Exakte Aussage | Voraussetzung und Grenze |
| --- | --- | --- |
| Wiederholte Quadratwurzel von \(\pi\) | \(\pi^{1/2^k}=\exp(\log(\pi)/2^k)\to1\) für \(k\to\infty\) | Für jedes endliche \(k\) größer als 1; dieselbe Konvergenz gilt für jede positive Startzahl. |
| Differenz unendlicher Mengen | \(A\setminus B=\{a\}\) hat Kardinalität 1 | Nur wenn \(B\subseteq A\) und exakt dieses eine Element fehlt; „\(\infty-\infty\)“ ist keine solche Rechnung. |
| Spiegelung der ganzen Zahlen | \(|\operatorname{Fix}(T_0)|=1\) | Ergebnis einer konkret definierten Abbildung; \(T_1\) liefert 0. |

Die drei Einsen sind Grenzwert, Mengenkardinalität und Fixpunktzahl. Eine Verbindung zwischen diesen Objekttypen wäre eine **zusätzliche Definition oder ein Satz**. Aus ihrer gleichen Zahlenschreibweise folgt keine gemeinsame Ursache.

## Endliche Gegenprobe

`python -B mathematikraum/fixpunkt-spiegelung/gegenprobe.py` prüft die beiden Abbildungen \(T_0,T_1\) auf \([-50,50]\cap\mathbb Z\), zeigt ihre beobachteten Fixpunkte und eine numerische Folge der \(\pi\)-Wurzeln. Sie illustriert die Sätze; der Beweis oben deckt alle ganzen Zahlen ab. Die Prüfung setzt weder Zero-Layer noch Nodes, Wallets oder ein Netz voraus.

**Offene Forschungsfrage:** Welche *zusätzliche*, unabhängig begründete Struktur eines konkreten unendlichen Systems legt eine ordnungsumkehrende Symmetrie mit ganzzahligem Zentrum fest? Erst nach Angabe von System, Zustandsgleichheit und Symmetrie könnte die Fixpunktzahl eine Aussage über dieses System tragen.
