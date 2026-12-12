# SAT im Mathematikraum

Die beiden Quellenpakete HALVETH-SAT-COMPETITION-2026-v2 und HALVETH-CDCL-LIVE liefern die in originals.json verzeichneten Ausgangsdateien. Der kontinuierliche Arbeitsstand verwendet eine einzige Originaldatei FAKTOREN. factor_core lädt den Kern je Budget isoliert. Die vier weiteren Reißverschluss-Dateien gehören zum historischen Benchmark. Der unveränderte Wettbewerbslauf und seine Eingaben bleiben beim lokalen Betreiber.

## Kleine unabhängige Prüfungen

Im Verzeichnis dieser Datei mit Python ab 3.11 ausführen.

```bash
python3 -B test_sat.py -v
python3 -B -O test_sat.py
python3 -B live.py --selftest
python3 -B freeze.py /pfad/zu/neuem-auswertungssatz
python3 -B check_witness.py /pfad/0009.cnf /pfad/original-witness.json
```

Der letzte Aufruf prüft die durch SHA-256 gebundene Originaldatei. Zu jeder aufgeführten Gleichung müssen alle verbotenen Bitmuster als Klauseln vorhanden sein. Erst die Summe mit leerer linker Seite und rechter Seite eins beweist den Widerspruch. Das Programm ignoriert Zusammenfassungsfelder wie die Rangangabe.

## Nativer Versuch unter Linux

Vorausgesetzt sind gcc, make, Git, drat-trim und ein sauberer lokaler Checkout von Kissat rel-4.0.3 bei `77bc7ea68afe80751a67df8561357f193e160fb1`. Lizenz und Copyright bleiben im ursprünglichen Checkout. Der Patch legt eine eigene Kopie neben den Quellen an. Der Systemsolver bleibt erhalten.

```bash
python3 -B -c "from pathlib import Path as P; import native; native.patch(P('upstream'), P('patched'))"
python3 -B controls.py patched/build/kissat neue-kontrollen
```

Der normale und die beiden eingeschränkten Arme laufen auf derselben Binärdatei. Der aktive Hook exportiert die aktuelle Belegung und importiert geprüfte Gründe. Die Rückgabe gelernter CDCL-Klauseln an die Algebra fehlt. Bis 512 Variablen und 4096 Aufrufe sind zugelassen. 0009 hat 576 Variablen und bleibt von diesem Arm ausgeschlossen.

## Ausführung

Garden startet trial.py pro gebundenem Auftrag in einem eigenen Linux-Benutzerdienst. Die Eingaben bleiben lokal. CryptoMiniSat läuft mit einem Thread und Seed 0. Für FRAT sind frat-rs und lrat-check erforderlich. Ein erfolgreicher direkter XOR-Widerspruch ist ein eigenständiger Beleg zur Originalformel. Er wird getrennt von einer Prüfung der externen Suchspur ausgewiesen. Für die operative Konfiguration gilt GARDEN.md im Console-Repository.

Die 207 Altreihen werden aus den Klauselpolynomen, Faktoren und der Variablenabbildung rekonstruiert. Die Parametrisierung benutzt diese 207 Nebenbedingungen und behält jede Originalklausel über definierte Ausgänge bei. Die vollständige Strukturprüfung kann zusätzliche Gleichungen finden. Sie prüft deren jeweilige Klauselgruppen vor einer Entscheidung. SAT erfordert eine vollständige Belegung aller Originalvariablen.

Die Zeitmessung umfasst Parsing bis zur lokalen Ergebnisprüfung im Worker einschließlich der Phasenbelege. Der Start des Dienstes, der Interpreterimport und die abschließende Archivierung liegen außerhalb dieses Intervalls. memory.peak umfasst auch Dateicache. Die Spitzenwerte des Workers und seiner Kinder stehen getrennt im Ergebnis. Warmstart des Dateisystemcaches bleibt möglich. Die kleine Auswertung ist keine Wettbewerbswertung.
