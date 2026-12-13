# Rang 3 im V5-Produktpool

Für die 25 über `STARTPLAENE.csv` und `basis/WEGE.json` gebundenen
77er-Pläne wurde im festen Pool über GF(2) kein gültiger Plan mit höchstens
76 aktiven Zeilen und Gesamtdifferenzrang 1 bis 3 gefunden. Der
rechnerische Ausschluss umfasst diesen endlichen Bereich. Die Frage
nach dem globalen Minimum bleibt offen.

## Lokale Prüfung

Die vorhandene Installation braucht Ubuntu unter WSL, Python mit aktivierten
Assertions, g++ mit C++17 und OpenMP sowie die gebundene Garden-Version
mit Benutzerdiensten. Auf dem geprüften Rechner standen die logischen CPUs
0, 2, 4 und 6 zur Verfügung. Garden begrenzt den Speicher auf 6144 MiB je
Abschnitt. Die zwei separat aufzubewahrenden Archive sind in
[HALVETH-RIGHTS.json](../../../../HALVETH-RIGHTS.json) mit SHA-256 bezeichnet.
Sie gehören nicht zu diesem Checkout. Ohne beide Eingaben lässt sich der
gesamte Nachweis aus diesem Repository allein nicht wiederholen.

```bash
halveth forschung version
halveth forschung rang3 status --json
halveth forschung rang3 start --messung 0
halveth forschung rang3 pruefen --json
```

Eine unbenutzte Messnummer fordert eine neue Rechnung an. Die gleiche
Nummer erlaubt die Wiederverwendung gebundener Belege. Ein unterbrochener
Abschnitt beginnt beim Fortsetzen in einem neuen Versuch. Die Befehle
`halveth forschung rang3 pause` und `halveth forschung rang3 weiter` betreffen
diese Warteschlange. Der direkte Aufruf aus diesem Verzeichnis lautet bei
entsprechend gesetzten Pfadvariablen unter Ubuntu

```bash
python3 -B pruefstand.py pruefen --garden "$GARDEN" --archive "$R3_ZIP" --v5 "$V5_ZIP"
```

Das Replay prüft die Zeugen, Gleichungen und gespeicherten Listen. Erst die
fünf gebundenen Abschnitte erlauben `EXCLUDED_FINITE`. `fresh.native_search`
bleibt beim Replay falsch. Der Gliederung nach prüft Garden zunächst die
Zeugen, dann die sechs priorisierten Aufgaben, alle Projektionen, alle
Ergänzungen und den Nahbereich. Die sechs Aufgaben sind Teil der
Ergänzungen und werden einmal gezählt. `HIT`, `LIMIT` und unvollständige
Ausgaben führen zu keiner Ausschlussentscheidung. Kandidaten brauchen eine
eigene Kontrolle an der Originalgleichung.

## Prüfgrenze

Die unabhängige Auswertung umfasst 19.424 verschiedene Pläne, 19.423
Elternkanten, 25 gebundene Starts und die Ableitung der 705 von 295.275
Maskenraumkombinationen ab 13 neuen Zeilen. Die vollständige native
Wiederholung liefert 4.935 Projektionsaufgaben mit 38.879 Trägern, 2.276
Ergänzungen sowie 1.911.956 dreidimensionale Richtungsräume im Nahbereich
bis zwölf neue Zeilen, je Start gezählt. Die Quellkerne beider nativer
Durchläufe sind dieselben. Es gibt keine unabhängige zweite Implementierung
der gesamten großen Suche.

Die Kosten 77/201 sind erreicht. Ein Weg von einem der 25 Starts zu höchstens
76 bräuchte mindestens vier Rang-eins-Schritte. Ob ein solches Ziel existiert,
ist offen. Die 69 zusätzlichen Gleichungen des beobachteten affinen Spanns
beschränken die Suche nicht.

`python3 -B test_pruefstand.py` benötigt keine Archive. Die weiteren
Kontrollen `klein.py` und `negativ.py` verwenden eine zuvor geprüfte,
entpackte Instanz. `negativ.py` erwartet zusätzlich das V5-Archiv.
Die Zuordnung der eigenen Beiträge steht in der
[Lizenzkarte](../../../../LICENSES.md).
