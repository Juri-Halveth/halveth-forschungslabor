# HALVETH ECHOLOT
### Zwei Tiefen. Drei gleiche Laufzeiten. Welche Frage hilft weiter?

Ein Impuls trifft nach 50, 80 und 100 Millisekunden bei drei Empfängern ein. Die Rechnung geht auf. Die Quelle könnte trotzdem **82,5 Meter tiefer** liegen.

![Vertikaler Schnitt durch zwei spiegelbildliche Quellen. Ein Echo an der Wasseroberfläche trennt die Laufzeiten.](echo.svg)

**Die Forschungsfrage** · Welche zusätzliche Beobachtung kann zwei bisher gleich plausible Entstehungsgeschichten unterscheiden? ECHOLOT vergleicht zwei Möglichkeiten im selben synthetischen Versuch. Die Zahlen sind bewusst konstruiert. Jede Quelle ist ein eigener Versuch.

## In einer Minute nachrechnen

Ab der Wurzel des Repositorys mit Rust ab 1.58, Bash, diff und mktemp. Keine Pakete, kein Netzwerk, kein Plugin.

```bash
bash research/echolot/run.bash
```

Der Lauf kompiliert [das Modell](src/main.rs), prüft sieben Eigenschaften und vergleicht drei frisch berechnete Tabellen mit den Referenzen. [Laufzeiten](evidence/zeiten.csv) · [Zuordnung](evidence/faelle.csv) · [Entscheidung](evidence/fragen.csv)

## 1 · Wie kommen identische Zahlen zustande?

A, B und C liegen auf einer Ebene in 86,25 m Tiefe. Die Quellen S1 und S2 liegen auf derselben Senkrechten, je 41,25 m von dieser Ebene entfernt. Jeder Punkt in der Ebene ist gleich weit von beiden Quellen entfernt. Auch tausend zusätzliche Empfänger **in dieser Ebene** könnten die beiden über direkte Laufzeiten allein nicht trennen.

## 2 · Warum reicht ein Rest von null nicht?

Für jede Paarung ziehen wir die erste Ankunftszeit von der zweiten ab. In Versuch S1 erreicht der direkte Impuls C nach 100 ms, die Reflexion nach 130 ms. Welche dieser zwei Spuren hat der Auswerter gewählt?

| Auswahl bei C | B − A | C − B | C − A | Summe der ersten beiden minus dritte |
|---|---:|---:|---:|---:|
| Zweimal direkt | 30 | 20 | 50 | **0 ms** |
| Nur im letzten Paar das Echo | 30 | 20 | 80 | **−30 ms** |
| Zweimal das Echo | 30 | 50 | 80 | **0 ms** |

Wenn alle Paare dieselben drei Zeitstempel verwenden, heben diese sich algebraisch auf. Ein Widerspruch wird erst möglich, wenn die Auswahl je Paar abweichen kann. Wer ausschließlich den Endwert speichert, verliert die Unterscheidung zwischen erster und letzter Zeile.

## 3 · Welche Beobachtung lohnt sich?

Für beide Versuche ist die Sendezeit beliebig verschiebbar. Deshalb vergleichen wir Zeitdifferenzen. Für jede fertige Differenz nehmen wir versuchsweise denselben maximalen Fehler ±ε an. Die Vorhersageintervalle sind getrennt, wenn der Abstand größer als 2ε ist.

| Beobachtung | S1 | S2 | ±1 ms | ±20 ms |
|---|---:|---:|:---:|:---:|
| B − A | 30 | 30 | nein | nein |
| C − A | 50 | 50 | nein | nein |
| Echo bei C minus Direktweg bei C | 30 | 71,901 | ja | **ja** |
| D − A | −23,333 | 11,124 | ja | nein |

Alle Werte in ms. D liegt außerhalb der Ebene. Bei ±20 ms überlappen seine beiden Intervalle, die für den Echoabstand bleiben um rund 1,9 ms getrennt. **Falls C beide Wege zuverlässig erkennt, genügt in diesem Vergleich seine vorhandene Aufnahme.** Kann C die Wege nicht zuordnen, ist diese Option offen. Eine Zeitdifferenz zwischen zwei Stationen setzt eine gemeinsame Zeitbasis oder korrigierte Uhren voraus.

## Modell und Grenzen

- Koordinaten in Metern, Tiefe positiv nach unten. S1 und S2 liegen bei (0, 0, 45) und (0, 0, 127,5). A liegt östlich, B nördlich, C westlich. Ihre horizontalen Radien sind √(r² − 41,25²) für r = 75, 120, 150 m. D liegt bei (0, −40, 45).
- Schallgeschwindigkeit konstant 1.500 m/s, ebene Oberfläche, ruhende Punkte, eine Spiegelreflexion. Der Test prüft die Spiegelstrecke auch als gebrochenen Weg über den Reflexionspunkt. Keine Signalstärken, Strömungen, Bodenechos oder realen Aufnahmen.
- Die Fehlerschranken sind Szenarien. Der Versuch unterscheidet zwei vorgegebene Kandidaten. Weitere mögliche Quellen, Messkosten und wirtschaftlicher Nutzen bleiben offen.
- Fachlicher Kontext zur Nutzung direkter und reflektierter Ankünfte bei der Ortung mit drei Hydrophonen [Remote Sensing 13, 1817 (2021)](https://doi.org/10.3390/rs13091817). Sämtliche hier gerechneten Zahlen stammen aus dem eigenen Modell.

**Herkunft** · Juri / HALVETH, mit Codex-Unterstützung. Eigenständige Rust-Fassung der lokalen Meer-Gegenprobe. [Dateirechte](HALVETH-RIGHTS.json) · [Lizenzübersicht](../../LICENSES.md)
