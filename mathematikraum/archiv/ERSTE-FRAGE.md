# Mit welchem Bit anfangen?

Vier Bits A, B, C und D beschreiben eine Eingabe. Wenn C und D beide eins sind, zählt B. In allen anderen Fällen zählt A. Jede der 16 Eingaben hat dasselbe Gewicht. Bei jedem Schritt kann man einen Wert ausgeben oder ein Bündel bisher unbekannter Bits lesen.

Ein Baum hat über alle Eingaben insgesamt E Fehler, Q gelesene Bits und R Abfragerunden. Das Beispiel bewertet ihn mit `4αE + βQ + γR` für nichtnegative Gewichte mit positiver Summe. Sofortiges Stoppen ergibt E = 8, Q = 0 und R = 0. Die vollständige Abfrage aller Bits ergibt E = 0, Q = 64 und R = 16.

Für ein erstes Bündel der Breite k entstehen bei n verbleibenden Eingaben nk zusätzliche Bitabfragen und n zusätzliche Runden. Jede mögliche Antwort bestimmt eine eigene Teiltabelle. Die Kosten der Teiltabellen lassen sich addieren. Die Rechnung behält je Teiltabelle alle Kostenkombinationen, bei denen keine andere in allen drei Größen mindestens gleich gut und in einer besser ist.

`python raum.py prioritaet 5 1 1` zeigt die optimalen ersten Aktionen bei diesen Prioritäten. `python raum.py prioritaet --json` liefert die rationalen Eckpunkte der Regionen im gesamten normierten Gewichts-Dreieck. Mit `python pruefe_erste_frage.py` lassen sich die Regionen mit einer getrennten Rechnung auf Partitionen aller Eingaben vergleichen. Die Gebietsfläche beschreibt Gewichtskombinationen.

[Zieltabelle](data/frageplan-tabelle.json) · [Berechnung](erste_frage.py) · [Kontrollrechnung](pruefe_erste_frage.py)
