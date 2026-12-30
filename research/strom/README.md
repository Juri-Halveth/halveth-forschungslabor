# HALVETH STROM
### 14 Bestellungen zwischen Absturz und Antwort

[**Versuch ansehen · DE / EN**](https://juri-halveth.github.io/halveth-forschungslabor/strom/) · [Messdaten](evidence/) · [Rust](src/server.rs) · [Prüfung](run.bash) · [Dateirechte](HALVETH-RIGHTS.json)

**Was bekommt der Kunde zurück, wenn seine Bestellung schon gespeichert ist und genau vor der Antwort der Prozess stirbt?**

Im ersten Lauf hat der Client 3.995 Antworten. Der Raspberry Pi hat bereits 4.009 Aufträge. Wir beenden den primären Rust-Prozess mit SIGKILL. Das Gateway übergibt die offene Gruppe erneut. Der Pi erkennt die 14 Aufträge an ID und Inhalt, rekonstruiert die ursprünglichen Quittungen und arbeitet weiter.

| Beobachtung am 30.12.2026 UTC | [Abbruch nach Kopie](evidence/gap.txt) | [Zeitgesteuerter Abbruch](evidence/timer.txt) |
| --- | ---: | ---: |
| Gesendet und inhaltlich geprüft | 9.600 | 9.600 |
| PC-Antworten vor dem Wechsel | 3.995 | 3.881 |
| [PC-Journal](evidence/gap.pc) beim Ende des Prozesses | 4.009 | [3.895](evidence/timer.pc) |
| Vom Pi beim Wechsel eingelesene Zeilen | 4.009 | 3.881 |
| Wiederholungen bereits auf dem Pi gespeicherter IDs | 14 | 0 |
| Pi-Antworten | 5.605 | 5.719 |
| Wiederaufbau des Zustands auf dem Pi | 5,438 ms | 5,240 ms |
| Letzte PC-Antwort bis erste Pi-Antwort | 42,352 ms | 42,776 ms |
| Größte Pause zwischen zwei Antworten | 75,267 ms | 54,383 ms |
| Antwortzeit p99 | 48,749 ms | 51,673 ms |
| Pi-Antworten im Fenster [12 s, 22 s) | 3.994 | 4.005 |

**Zwei verschiedene Lücken.** Im ersten Lauf stehen die IDs 3.996 bis 4.009 schon auf beiden Geräten. Im Timer-Lauf sind die IDs 3.882 bis 3.895 beim Wechsel nur im PC-Journal zu sehen. Das laufende Gateway hält die Gruppe noch im Speicher und legt sie dem Pi als neue Arbeit vor. Ein Ausfall des Gateways in diesem Moment wäre ein anderer Test.

Beide Läufe enden mit demselben [Journal](evidence/journal) von 9.600 fortlaufenden IDs und demselben [Bestand](evidence/bestand) für 64 Artikel. Die Summe ist 51.192.000 **Testcent** je Lauf. Die Versuche verwenden dieselben Eingaben. Sie ergeben 19.200 geprüfte Antworten über zwei Läufe. Es gab keine realen Bestellungen, Zahlungen oder Versandaufträge.

## Offline prüfen und selbst ausführen

Linux mit Bash, GNU coreutils, diffutils und aktuellem Rust, getestet mit Rust 1.97.0. Alternativ Git Bash auf Windows x64 mit Rust MSVC, installiertem Ziel `x86_64-unknown-linux-musl` und der WSL-Distribution Ubuntu-24.04. Aus dem Repository heraus ausführen.

```bash
cd research/strom
bash run.bash verify
bash run.bash gap
bash run.bash timer
```

- **verify** prüft [SHA-256](SHA256SUMS), beide PC-Präfixe, alle IDs, Mengen, Preise, den Endbestand und die beiden Zeitreihen. Der [Rust-Prüfer](src/verify.rs) berechnet die Anteile und Zeitabstände aus den CSV-Zeilen. Die Anzahl eingelesener Einträge und deren Dauer stammen aus den Laufprotokollen. [Bash](check-orders.bash) berechnet die Buchungen getrennt. Drei Rust-Tests prüfen die Wiederholung der 14 Quittungen, abgelehnte Eingaben und erschöpften Bestand.
- **gap** und **timer** starten jeweils einen frischen lokalen Versuch mit zwei eigenen Prozessen auf demselben Rechner. Der Test beendet ausschließlich seinen selbst gestarteten Primärprozess. Er benutzt eine kurzlebige Loopback-Verbindung, schreibt in ein neues Verzeichnis `.strom.*` und vergleicht Journal und Bestand mit den Referenzen. Je Lauf etwa 24 Sekunden zuzüglich Übersetzung. Die Stapelgrößen, Zeitwerte und die Zahl der Wiederholungen können variieren.
- Die lokale Betriebsart braucht keine Zugangsdaten. Für einen eigenen zweiten Rechner kann die übersetzte Linux-Binärdatei mit `gap --transport /absoluter/pfad/zur/eigenen-bruecke.bash` bzw. `timer --transport …` in einem frischen Verzeichnis gestartet werden. Nur eigene vertrauenswürdige Skripte verwenden. Der Prozess auf der Gegenseite führt dieselbe Anwendung als `reserve` in einem leeren Verzeichnis aus. Die Brücke reicht stdin/stdout zeilengetreu durch und beendet sich mit dem Reserveprozess. Das Labor liefert keine Zugangskonfiguration aus.

## Messaufbau und Beleggrenzen

Ein Lastgenerator plant alle 2,5 ms einen synthetischen HTTP/1.1-POST auf einer persistenten lokalen Verbindung. Das Ziel sind 400 Anfragen/s für 24 s mit **einem** Client. Aus den Antworten prüft der Client die ID, den jeweiligen Artikelbestand und die laufende Summe. Das Gateway bündelt bis zu 64 Aufträge oder wartet ab dem ersten Auftrag bis zu rund 28 ms. Die beiden Rust-Prozesse schreiben ihre Journale mit `sync_data`. Vor der regulären Antwort wartet das Gateway auf die Sicherung der Gruppe beim Pi. Nach Verlust des primären Prozesses löst das Gateway die Übernahme aus.

Der erste Rechner (x86-64, Linux unter WSL) behielt Lastgenerator, Gateway und die Verbindung zum zweiten Gerät (Raspberry Pi, ARM64). Die Laborkopplung nutzte eine bereits eingerichtete SSH-Standardstromverbindung. SSH ist hier ein Transport des Versuchs. Es gab weder einen Stromausfall noch Datenübertragung über Stromleitungen oder die Übertragung eines laufenden Betriebssystems.

Die [erste](evidence/gap.csv) und [zweite Zeitreihe](evidence/timer.csv) enthalten Mikrosekunden relativ zum jeweiligen Start auf **derselben** monotonen PC-Uhr. Die Backend-Spalte folgt der Zuordnung des Gateways. Die Differenz benachbarter Empfangszeiten am Wechsel enthält auch Stapelbildung und Transport. Die Zeit für das Einlesen misst der Pi separat. Beim Timer beobachten zwei Threads das Verbindungsende und das Ende des Wartevorgangs auf den Kindprozess. Ihre Zeitmarken können sich in umgekehrter Reihenfolge zeigen. Die Rate am Ende der historischen Textprotokolle hängt von den Randzeitpunkten ab. Die Tabelle verwendet deshalb ein festes, zehn Sekunden langes Auswertungsfenster. Die CSVs enthalten Zeiten und Zuordnung, keine vollständigen HTTP-Antworttexte.

**Offen** bleiben der Ausfall des gesamten ersten Standorts, eine vom PC unabhängige Annahme der Anfragen, Netztrennung, die Rückkehr eines alten Schreibers und externe irreversible Wirkungen. Die nächste Gegenprobe braucht einen getrennten Client, einen unabhängigen Zugangsweg und eine durchsetzbare Regel für genau einen aktiven Schreiber. Die vorliegenden Läufe belegen keine Maximalleistung, universelle Einmalverarbeitung oder Produktionsreife.

## Wo die Frage begann

1. **Ein einzelner Auftrag.** [H-001](lab/H-001.txt) umfasst acht Positionen und 4.931 Testcent. Der kleine [Pulsversuch](lab/puls.rs) dokumentiert, was ein Beobachter bei [laufendem](lab/aktiv.fenster), [gestopptem](lab/aus.fenster) und [pausiertem](lab/pause.fenster) Sender sah. Im Beobachtungsfenster ergaben Pause und Ende beide denselben Stand nach Puls 2. Schweigen allein verrät die Ursache nicht.
2. **Getrennte Strombereiche.** Das [endliche Modell](lab/bilanz.rs) verteilt acht Einträge doppelt über vier Knoten in zwei Gruppen. Von 1.679.616 Anordnungen sind 44.730 gleichmäßig verteilt. Davon erhalten 4.900 alle Einträge beim Verlust einer beliebigen der beiden Gruppen. Diese Aussage gilt für die modellierte Platzierung.
3. **Laufende Anfragen.** Der Bestellversuch ergänzt die gesicherte Eingabe um den Antwortzustand. Genau dieser Unterschied lässt sich in beiden Läufen nachverfolgen. Verwandte Arbeit im Labor [Nachhall](../lifecycle-echo/).

## Herkunft und Fassung

Juri · Projekt HALVETH · STROM 0.1.0 · mit Codex-Unterstützung bei Implementierung, Prüfung und Darstellung. Die historischen Läufe verwendeten die private Messfassung von `server.rs`, SHA-256 `b5e265259d137ca0db7060238c0e794763f5db8ae90d890948d3b0e4d8712afc`. Der Export enthält die synthetischen Zeitreihen, die beiden primären Journalpräfixe und je eine bytegleiche Kopie der beiden Endjournale bzw. Bestandsdateien. Die Textprotokolle sind auf Messzeilen reduziert. Die Pulsprotokolle sind am Zeilenende bereinigt. Private Betriebsdaten und Originalarchive bleiben separat.

Die veröffentlichte Fassung startet lokal, verlangt für einen anderen Transport eine ausdrückliche Auswahl, prüft ungültige Aufträge und weist die Rate über ein festes Fenster aus. Die beiden neuen lokalen Tests bilden eine eigene Messstufe. Die historischen Pi-Werte werden dieser überarbeiteten Fassung nicht zugeschrieben.

[Dateigenaues Register](HALVETH-RIGHTS.json) · [Zuordnung](../../LICENSES.md) · [HALVETH Public-Interest Research License 2.0](../../LICENSE-HALVETH-PIRL-2.0.md).
