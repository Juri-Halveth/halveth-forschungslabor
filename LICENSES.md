# Lizenzen und Herkunft

Diese Auswahl übernimmt ihre jeweiligen ursprünglichen Dateilizenzen. Sie
verleiht keine Rechte an verlinkten Quellen oder an fremden Projekten.

## HALVETH ECHOLOT · echolot-0.1.0

Für diese Fassung gilt die gleiche Einzelzuordnung wie bei STROM für die im [ECHOLOT-Dateiregister](research/echolot/HALVETH-RIGHTS.json) ausdrücklich benannten Eigenanteile unter [HALVETH PIRL 2.0](LICENSE-HALVETH-PIRL-2.0.md). Messwerte, Methoden und fremde Beiträge sind ausgenommen.

## HALVETH STROM · strom-0.1.0

Für diese Version haben die Einzelzuordnungen im [STROM-Dateiregister](research/strom/HALVETH-RIGHTS.json) Vorrang vor den allgemeinen Regeln. Für jede dort mit Pfad, Git-Blob und SHA-256 bezeichnete Datei gilt [LicenseRef-HALVETH-PIRL-2.0](LICENSE-HALVETH-PIRL-2.0.md) ausschließlich für die eigens geschaffenen, geschützten und autorisierten Beiträge in der benannten Fassung. Zuschreibung an Juri (Projekt HALVETH), @Juri-Halveth. Codex unterstützte Implementierung, Prüfung und Darstellung.

Messwerte, Ideen, Verfahren und Namen sind ausgenommen. Rechte Dritter, gesetzliche Ausnahmen und frühere wirksame Freigaben bleiben erhalten. Die Zuordnung erfasst keine zukünftige Fassung und ändert die Rechte anderer Module nicht.

## Rang 3 im festen V5-Pool

Für die Fassung `r3-2026-12-13.1` im Verzeichnis
`mathematikraum/sat/struktur/rang3/` gelten diese Einzelzuordnungen vor den
allgemeinen Regeln für Mathematikraum, Code, Tests, JSON und Markdown.
[Nur die hier genannten neuen, schutzfähigen Eigenanteile](HALVETH-RIGHTS.json)
im Rahmen der eigenen Rechte stehen unter der
[HALVETH Public-Interest Research License 2.0](LICENSE-HALVETH-PIRL-2.0.md).
Sie sind **source-available unter HALVETH-PIRL**. Die Erlaubnis gilt für die
dort beschriebenen nichtkommerziellen Zwecke im öffentlichen Interesse.

| Datei | Neu zugeordneter Anteil | Kennung |
| --- | --- | --- |
| `abgleich.py` | Zweite Aufgabenbildung, Prüfung der Träger im ursprünglichen Koordinatensystem und Zuordnung der nativen Ein- und Ausgaben | `LicenseRef-HALVETH-PIRL-2.0` |
| `gegenprobe.py` | Eigenständige Prüfung von Wahrheitstafeln, ANF, Rängen, Circuit-Kanten, Startplänen und Maskenräumen | `LicenseRef-HALVETH-PIRL-2.0` |
| `klein.py` | Synthetische kleine Vollvergleiche und Kontrolle der Zuordnung von Ergänzungsaufgaben | `LicenseRef-HALVETH-PIRL-2.0` |
| `lauf.py` | Adapter für sechs Prioritätsaufgaben mit erhaltener ID und Protokollierung der nativen Aufrufe | `LicenseRef-HALVETH-PIRL-2.0` |
| `negativ.py` | Fehlereinspeisung in getrennten Testwerten und Prüfung des Ablehnungsgrundes | `LicenseRef-HALVETH-PIRL-2.0` |
| `pruefstand.py` | R3-spezifische Auftragsbindung, Manifestkontrolle, Abschnittsprüfung und Statusentscheidung | `LicenseRef-HALVETH-PIRL-2.0` |
| `test_pruefstand.py` | Lokale Tests der Bindung, fehlender und beschädigter Ergebnisse sowie unvollständiger Läufe | `LicenseRef-HALVETH-PIRL-2.0` |

### Dateibindung und Ausnahmen

`HALVETH-RIGHTS.json` ergänzt das Herkunftsregister. Im Schema
`halveth.rights.files.v1` benennen `repository` und `version` das Projekt und die
Fassung. Jeder Eintrag in `files` bindet relativen Pfad, Git-Blob und SHA-256
der unveränderten Dateibytes an `contribution`, `SPDX-License-Identifier`,
`prior` und `exceptions`. `origin` nennt die erste lokale Implementierung.
Öffentlich überprüfbar sind Pfad, Blob und SHA-256 auch ohne den lokalen
Zwischencommit. Nur die Mitgliedschaft mit identischen Bytes zählt.
Die Kennungen stehen im Register, damit die geprüften Quelldateien bytegleich
bleiben. Andere Fassungen brauchen eine eigene Zuordnung.

`external_inputs` bindet getrennt aufbewahrte Archive. Weder diese Archive
noch ihre Mitglieder, erzeugte Binärdateien, fremde Werkzeuge, Modellgewichte
oder vorbestehende Garden- und V5-Anteile sind hiermit neu lizenziert. Ältere
wirksame Freigaben und fremde Hinweise bleiben erhalten. Mathematische
Verfahren, Ideen, Fakten, Personen und externe Systeme sind ausgenommen.

Juri / HALVETH hat Aufgabe, Suchgrenzen, Prioritäten und Prüfkriterien
vorgegeben. Codex wirkte an Implementierung und Prüfungen mit. Die Zuordnung
unterstellt keinen Schutz jeder erzeugten Zeile. `tdm` wiederholt den
Vorbehalt nur im rechtlich möglichen Umfang der gelisteten Anteile.
Gesetzliche Ausnahmen, wirksame frühere Rechte und Plattformbedingungen
bleiben unberührt. Für die eigenen beschreibenden Metadaten gilt CC0,
für neue Erläuterungen CC BY 4.0. Das ändert die Zuordnungen der genannten
Werke und die Bedingungen des unveränderten Lizenztextes nicht.

## Bisherige Zuordnungen

| Dateien | Bedingungen |
| --- | --- |
| Mathematikraum einschließlich Webexport | Die [bestandteilspezifischen Quellen- und Lizenzangaben](https://github.com/Juri-Halveth/halveth-forschungslabor/blob/main/mathematikraum/archiv/QUELLEN.md) haben Vorrang. Das gilt auch für Auszüge und abgeleitete Ansichten der MSC2020-Klassifikation (CC BY-NC-SA 4.0), des Erdős-Datensatzes (Apache-2.0) und der Metamath-Bücher (CC0). |
| `exact-percent.mjs` und zugehörige Tests unter `branches/exact-percent-kernel/` | [Apache-2.0](branches/exact-percent-kernel/LICENSE-APACHE-2.0.txt) |
| Bytevergleich und Tests in `branches/system-essence-detector/` | [Apache-2.0](branches/system-essence-detector/LICENSE-APACHE-2.0.txt) |
| Übriger Quellcode, Tests, HTML und CSS unter `branches/` und `scripts/` | [MIT](LICENSE) |
| JSON-Daten, Modelle, Fixtures und Katalogmetadaten | [CC0 1.0](LICENSE-DATA.md) |
| `branches/1001-doors/http-status-codes-source.csv` | [IANA/IETF CC0 1.0](https://www.iana.org/help/licensing-terms); die Fassung und ihr Digest stehen in `branches/1001-doors/SOURCE_RECEIPT.json` |
| Neu geschriebene Datenwerte der öffentlichen Arrays in `branches/security-research-hub/catalog.mjs` | [CC0 1.0](LICENSE-DATA.md); Modulcode MIT; verlinkte Werke behalten ihre Rechte |
| Neu geschriebene Erläuterungen und Markdown-Dateien | [CC BY 4.0](LICENSE-CONTENT.md) |
| Drei eigene Browserabbildungen unter `branches/genesis-state-lab/evidence/` | [CC BY 4.0](LICENSE-CONTENT.md), [ursprüngliche Zuordnung](branches/genesis-state-lab/evidence/README.md) |
| Eigene Vektoruhr-Vorschau `branches/temporal-clock/preview.png` | [CC BY 4.0](LICENSE-CONTENT.md) |
| Mermaid-Diagramm `branches/three-actor-fork/diagram.mmd` | [CC BY 4.0](LICENSE-CONTENT.md) |
| Mermaid-Diagramm `branches/next-action-navigator/diagram.mmd` | [CC BY 4.0](LICENSE-CONTENT.md) |
| Repository-Konfiguration und CI | [MIT](LICENSE) |
| Historische Rust-Quellen unter `branches/lucinet-core-rust/` | [MIT mit ursprünglichem Copyright-Hinweis](branches/lucinet-core-rust/LICENSE) |
| Historische Rust-Quellen unter `branches/lucinet-script-lab/` | [MIT mit ursprünglichem Copyright-Hinweis](branches/lucinet-script-lab/LICENSE) |
| Lizenztexte | Ihre jeweils genannten Kopierbedingungen |

Quellfassung der übernommenen Implementierungen:
`open-research-branches@251fd2e72e7c521d939314d401bed03037fd6695`.
Die zusätzlich ausgewählte `ASTER`-Quelldatei stammt bytegleich aus
`open-research-branches@45dcd97649fa3f5428d63f29a7b1a3598ae5399b`;
ihre neuen synthetischen Tests und ihre neue Erläuterung wurden hier verfasst.
Die früheren speziellen Lizenzregeln für andere Berichte betreffen keine der
hier ausgewählten Dateien. Das Originalregister bleibt im privaten Quellarchiv.
`SOURCE_PROVENANCE.json` bezeichnet exakte Übernahmen und Bearbeitungen einzeln.
Frühere wirksame Freigaben bleiben erhalten; [Rechteklarstellung](RIGHTS-RESERVATION.md).

Projektleitung und Zusammenstellung: Juri / HALVETH. Entwicklung mit
KI-Unterstützung. Fremde Beiträge behalten ihre Attribution und Bedingungen.
