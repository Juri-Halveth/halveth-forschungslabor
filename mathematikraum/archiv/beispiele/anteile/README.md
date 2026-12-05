# Einen uint256-Betrag exakt nach Basispunkten aufteilen

`Anteile.split(total, bps)` liefert den abgerundeten Anteil und den verbleibenden Betrag. Zulässig sind alle `uint256`-Beträge und 0 bis 10.000 Basispunkte einschließlich beider Grenzen. Bei größeren Basispunktwerten löst die Funktion `InvalidBasisPoints(bps)` aus.

| Gesamtbetrag | Basispunkte | Anteil | Restbetrag |
|---:|---:|---:|---:|
| 0 | 10.000 | 0 | 0 |
| 1 | 9.999 | 0 | 1 |
| 12.345 | 2.500 | 3.086 | 9.259 |
| `uint256.max` | 0 | 0 | `uint256.max` |
| `uint256.max` | 10.000 | `uint256.max` | 0 |

Die nach unten gerundete Aufteilung weist jede verbleibende Einheit dem zweiten Ergebnis zu. Bei 12.345 und 2.500 Basispunkten ist der mathematisch exakte erste Anteil 3.086,25. Solidity-Ganzzahldivision schneidet Richtung null ab. Für die verwendeten nichtnegativen Operanden ist dies die Abrundung. [Solidity 0.8.28, Integer-Division](https://docs.soliditylang.org/en/v0.8.28/types.html#division)

## Herleitung für die vollständige Eingabedomäne

Seien `D = 10.000`, `M = 2²⁵⁶ − 1`, `0 ≤ T ≤ M` und `0 ≤ b ≤ D`. Euklidische Division liefert eindeutig `T = Dq + r` mit `0 ≤ r < D`. Damit gilt

```text
floor(Tb / D) = floor(qb + rb/D) = qb + floor(rb/D).
```

Diese Form steht direkt in [Anteile.sol](src/Anteile.sol). Für jeden Zwischenwert gelten die folgenden Schranken.

1. `q*b ≤ q*D ≤ T ≤ M`. Das Blockprodukt passt in `uint256`.
2. `r*b ≤ (D−1)*D = 99.990.000 ≤ M`. Das Produkt für den angebrochenen Block passt ebenfalls.
3. `floor(rb/D) ≤ r`. Somit ist `share ≤ qD+r = T`. Die Addition beider Produkteile liegt zwischen 0 und M.
4. `rest = T−share` liegt zwischen 0 und T. Ihre Summe ist exakt T. Für den Rundungsfehler in unbeschränkter Ganzzahlarithmetik gilt `0 ≤ Tb−D*share < D`.

Die Bibliothek verwendet die geprüfte Arithmetik von Solidity 0.8. Ein arithmetischer Überlauf würde einen Revert auslösen. [Solidity 0.8.28, geprüfte Arithmetik](https://docs.soliditylang.org/en/v0.8.28/control-structures.html#checked-or-unchecked-arithmetic)

## Rechnen und ausführen

Der Lauf benötigt Python, Forge und den lokal für Forge verfügbaren Compiler solc 0.8.28. Aus diesem Verzeichnis:

```powershell
python -X utf8 pruefen.py
python -X utf8 pruefen.py --alle-reste
```

Der erste Befehl erzeugt ein isoliertes temporäres Projekt mit dieser Bibliothek, den eigenen Tests und dem lokal aus Python erzeugten Vektortest. Forge kompiliert die Quellen und führt die beiden Testverträge in seiner lokalen Cancun-EVM mit `--offline` aus. Die Funktion ist `internal` und in beide Testverträge eingebunden. Der Beleg enthält den vom Compiler aufgezeichneten Keccak-Hash der Bibliothek, die SHA-256-Digests der Eingaben und die Digests beider ausgeführten Runtime-Bytecodes.

| Prüfung | Umfang | Geprüfte Eigenschaft |
|---|---:|---|
| Solidity-Fuzztest mit festem Seed | 1.024 gültige Aufrufe | Anteil, Summenerhaltung, Vergleich mit binärer Langdivision |
| Gerichtete Solidity-Fälle | 9 Beträge × 7 Basispunktwerte | Null, Rundungsgrenzen, obere Hälfte des Zahlenbereichs, Maximum |
| Direkt berechnete Python-Vektoren im zweiten EVM-Testvertrag | 10 Beträge × 7 Basispunktwerte | Exakte Kehrprobe mit unbegrenzt großem `T*b` als Referenz |
| Ungültige Basispunkte | 10.001, 65.535 und `uint256.max` | Revert mit vorgesehener Fehlerkennung und ursprünglichem Argument |

Das binäre Vergleichsverfahren liest die Bits von T vom höchstwertigen zum niedrigstwertigen. Für den schon gelesenen Präfix p erhält es `p*b = D*quotient + residue` mit `residue < D`. Das nächste Bit v ergibt `small = 2*residue + v*b`. Der neue Quotient ist `2*quotient + floor(small/D)`, der neue Divisionsrest `small mod D`. Der Akkumulator bleibt höchstens so groß wie der jeweils gelesene Präfix.

Mit `--alle-reste` prüft Python darüber hinaus alle **100.010.000** Paare aus `r = 0…9.999` und `b = 0…10.000`. Zu jedem Paar betrachtet es die Quotienten 0 und `floor((M−r)/D)`. Zwischen diesen Grenzen sind Blockprodukt, Anteil und Restbetrag affine Funktionen von q. Die mathematische Rundungsidentität hat denselben Rest `rb mod D` für jedes q. Die Endpunkte und die Ganzzahligkeit reichen deshalb für die ganze Domäne von 2²⁵⁶ Beträgen je Satz aus. Diese Domänenrechnung prüft die mathematische Formel. Die EVM-Läufe prüfen ihre gebundene Implementierung an den angegebenen Eingaben.

[Prüfprogramm](pruefen.py) · [Solidity-Tests](test/Anteile.t.sol) · [Ausgeführter Prüfbeleg](pruefbeleg.json)
