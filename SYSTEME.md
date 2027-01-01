# HALVETH und LUCINETA

**HALVETH** bündelt Forschung, Modelle und Prüfverfahren. **LUCINETA** macht Ergebnisse als Anwendungen zugänglich. Der technische Kern **LUCINET** organisiert die lokale Suche und die Wiederaufnahme einer Arbeit.

| Was möchtest du tun? | Einstieg | Woran lässt sich das Ergebnis prüfen? |
| --- | --- | --- |
| Drei Angaben vergleichen | [Gegenprobe öffnen](https://juri-halveth.github.io/arbeiten/#gegenprobe) | [Vergleichsregel](https://github.com/Juri-Halveth/Juri-Halveth.github.io/blob/main/gegenprobe.js) |
| Bei gleichem Start eine Regel ändern | [Bewegungen vergleichen](https://juri-halveth.github.io/halveth-field-difference-lab/) | [Modelltests](https://github.com/Juri-Halveth/halveth-field-difference-lab/blob/main/physics.test.mjs) |
| Einen Versuch nach einem Ausfall nachvollziehen | [Bestellungen und Neustarts](research/strom/) | Rust-Code, Bash und Messdaten im selben Verzeichnis |
| Frühere Quellen auf dem Rechner finden | [LUCINET einrichten](https://github.com/Juri-Halveth/lucinet-seedspace#in-einer-minute-anfangen) | [Anleitung mit Beispiel](catalog/LEARNING_PIPELINE.md#weiterarbeiten-mit-lucinet) |
| Eine Änderung nach einem Neustart weiterprüfen | [Projektsteuerung](https://github.com/Juri-Halveth/halveth-project0-keeper) | [Laufzeittest](https://github.com/Juri-Halveth/halveth-project0-keeper/blob/main/scripts/Test-TriadRuntime.ps1) |
| Ein Paket lokal freigeben | [ZERO · Freigabeprototyp](https://github.com/Juri-Halveth/halveth-zero-layer) | Ziel, Version, Paketinhalt und zwei Freigaben |

## Eine Frage, drei Meldungen

Sind drei Meldungen über denselben Messwert miteinander vereinbar? In der Gegenprobe bleibt der Auftrag gleich. Du veränderst jeweils eine Angabe.

| Eingaben | Ergebnis | Nächste Frage |
| --- | --- | --- |
| 12, 12, 15 | Widerspruch | Wie entstand die Abweichung? |
| 12, 12, fehlt | Offen | Gibt es eine dritte Messung? |
| 12, 12, 12 | Übereinstimmung | Gibt es drei unabhängige Quellen oder drei Kopien? |

Eine fehlende Angabe hebt einen bereits sichtbaren Widerspruch nicht auf. Zwei gleiche Werte überstimmen den dritten nicht. Die Gegenprobe ist eine Funktion. Sie setzt keine Absicht eines Beteiligten voraus.

## Begriffe für ZERO

| Begriff | Bedeutung |
| --- | --- |
| Auftrag | Die Frage und der festgelegte Umfang der Prüfung |
| Quelle | Der wiederauffindbare Ursprung einer Angabe einschließlich ihrer Version |
| Beobachtung | Der unter angegebenen Bedingungen erfasste Wert |
| Gegenprobe | Ein gezielter Vergleich, der konkurrierende Erklärungen unterscheiden kann |
| Entscheidung | Das Ergebnis nach einer angegebenen Regel und die verbleibenden offenen Punkte |

Diese Begriffe beschreiben Aufgaben im System. Sie vergeben keine Zugriffsrechte. Jedes Modul dokumentiert sein eigenes Datenformat und seine Prüfregeln. Der Freigabeprototyp prüft ein Softwarepaket. Ein Vergleich von Messwerten erteilt keine Freigabe.
