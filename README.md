# HALVETH Forschungslabor

Im [Faltlabor](branches/fold-resolution-lab/) kannst du ein ideales Blatt falten. Bei jeder Faltung halbiert sich die Grundfläche des Stapels und die Zahl der Lagen verdoppelt sich. Weitere Browserexperimente und lokale Werkzeuge in JavaScript und Python zeigen, welche Regel sie verwenden und wie du das Ergebnis prüfen kannst.

[**HALVETH ECHOLOT · Zwei Tiefen, drei gleiche Laufzeiten**](research/echolot/) · Warum dieselbe Rechnung zweimal aufgeht und ein Echo die Quellen unterscheidet. Rust und Bash, lokal ausführbar.

[**HALVETH STROM · 14 Bestellungen zwischen Absturz und Antwort**](https://juri-halveth.github.io/halveth-forschungslabor/strom/) · [Rust, Bash und Messdaten](research/strom/) · Zweimal 9.600 Anfragen. Ein Raspberry Pi übernimmt den Bestelldienst.

[**Bitcoin · 17 Ergebnisse, ein Test fehlt**](https://juri-halveth.github.io/halveth-forschungslabor/bitcoin/) · [Code und Reproduktion](catalog/bitcoin/) – simulierte Berichtsfehler mit den Fallnamen aus zwei BIP-360-Dateien. DE / EN. Keine Wallet erforderlich.

[**Forschungslabor direkt öffnen**](https://juri-halveth.github.io/halveth-forschungslabor/) · [Wissen & Code](https://juri-halveth.github.io/halveth-forschungslabor/wissen/) · [Modulquellen](branches/)

Die Sammlung ist ein Forschungs- und Prototyping-Stand. Modelltests und lokale Gegenproben sind keine pauschalen externen Sicherheits- oder Naturwirkungsnachweise. [Person und Projektname](IDENTITY.md) sind getrennt zugeordnet.

![Forschungslabor: gekreuzte Projektions- und Prüfpfade](assets/netz-starship-hero.svg)

[Starship Lab als optionaler HALVETH-Überblick](https://juri-halveth.github.io/universum/)

## Mathematikraum

[Zwei Aussagen im Browser vergleichen](https://juri-halveth.github.io/halveth-forschungslabor/mathematikraum/vergleich/). Wähle eine Quellenkarte, ein formales Beweislabel oder einen eigenen Entwurf. Die Gegenprobe nennt den geprüften Bereich und lässt sich mit Quellen und Versionsstand als JSON herunterladen. [Offline-Archiv und Prüfer](mathematikraum/)

## Direkt anfangen

Voraussetzungen: **Node.js 24.22.1 oder 26.12.1 (jeweils mit neueren Patches derselben Hauptversion) und Python 3.11 oder neuer**. Keine zusätzlichen Pakete.

```sh
npm test
python branches/normenwerk-rule-universe/universe.py --demo
```

Das Optiklabor kann über einen lokalen HTTP-Server geöffnet werden:

```sh
python -m http.server 8847 --bind 127.0.0.1
```

Danach: `http://127.0.0.1:8847/branches/eye-optics-and-prediction/`.

## Was enthalten ist

### [Zwei lokale Verzeichnisbäume vergleichen](branches/system-essence-detector/README.md)

Vergleiche relative Dateipfade und Bytes zweier ausdrücklich gewählter Ordner. Das Ergebnis benennt beobachtete Unterschiede und offene Stellen.

### [GENESIS – Zustände und Ereignisse untersuchen](branches/genesis-state-lab/README.md)

Wähle einen von 100 Modellagenten, löse einen Impuls aus und vergleiche seinen Verlauf mit der Rekonstruktion.

### [LUCINET Script Lab – Unicode untersuchen](branches/lucinet-script-lab/README.md)

Vergleiche Codepunkte, Grapheme, Normalisierung und Schreibrichtung eines eingegebenen Texts.

### [LUCINET-Kern in Rust](branches/lucinet-core-rust/README.md)

Prüfe, wie eine Projektion ihren Quellzustand bindet und welche Zustandswechsel ein Modell erlaubt.

### [Netzbild-Kandidaten](branches/network-candidate/README.md)

Ein Helligkeitsregler verändert die Zahl der verbundenen Pixelgruppen. Zwei synthetische Raumfiguren teilen dieselbe Draufsicht und lassen sich in der Seitenansicht unterscheiden. [Modell öffnen](https://juri-halveth.github.io/halveth-forschungslabor/netzbild/).


### [Licht und Zeit – Zwei-Port-Bilanz und Lorentz-Koordinaten](branches/light-time-model/README.md)

Berechne die Ausgänge eines idealen Interferometers und vergleiche Raumzeitkoordinaten in zwei Inertialsystemen.

### [Prozentanteile exakt berechnen](branches/exact-percent-kernel/README.md)

Prozentwerte als endliche Dezimalzahlen addieren, ihre Summe prüfen und einen Restanteil ausgeben.

### [1001 Türen – Zahlen, Rollen und Zustandsräume](branches/1001-doors/)

Das Browserlabor erschließt alle Ganzzahlen von 0 bis 1000. Es zeigt ihre
gleichzeitigen Eigenschaften, prüft Darstellungswechsel und Rollenreisen und
führt ein endliches Modell mit 999 deklarierten Stimmen aus. Die Bereiche
256/512/1024 sind Koordinaten- und Bitansichten; sie sind keine autonom
laufenden Entitäten. [Direkt im Browser öffnen](https://juri-halveth.github.io/halveth-forschungslabor/branches/1001-doors/) ·
[Code, Quellen und lokale Startanleitung](branches/1001-doors/README.md).

### [Chronosphere – vier sichtbare Zeitkanäle](branches/temporal-clock/)

Eine kompakte Vektoruhr mit vier Zeitkanälen neben einer voll nutzbaren
Windows-Terminal-Shell. [Quellcode, Build und Grenzen](branches/temporal-clock/README.md).

### [Faltgrenze – Papier, Kompression und Prüftiefe](branches/fold-resolution-lab/)

Ein durchgehendes A4-Materialnetz mit sichtbarer Biegezone und vier Ansichten
zeigt die ersten kinematischen Faltschritte. Danach bleibt die Rechnung klar
als formale Extrapolation markiert. Ein getrennter Kompressionsvergleich und
eine Frage nach der Prüftiefe ergänzen die Szene.
[Direkt ausprobieren](https://juri-halveth.github.io/halveth-forschungslabor/faltgrenze/).

### [Security Research – Methoden, Quellen und nächste Gegenprobe](branches/security-research-hub/)

**[Den Forschungsraum öffnen](https://juri-halveth.github.io/halveth-forschungslabor/security/)**.
18 Prüfmethoden und 13 Werkzeugprofile verbinden PHP-Lebenszyklen, Web-Identität,
Protokollzustände und Geräte-/IPC-Fragen. Vier lokale Gegenproben, vier
veröffentlichte HackerOne-/Immunefi-Fallanalysen und ein regelbasierter
Prüfplan mit JSON-/Markdown-Export machen den nächsten Schritt konkret.
Private Fallakten und vertrauliche Reportmetadaten bleiben außerhalb dieses
öffentlichen Katalogs. [Methode und Datenvertrag](branches/security-research-hub/README.md).

### [Sicherheitsprüfungen ausführen](branches/security-workbench/)

Laufzeitstände mit dem datierten Patchkatalog vergleichen, Parser-Identitäten untersuchen und Berechtigungen gegenprüfen. Mit sechs Browser-Prüfplätzen, einem eigenen kurzlebigen HTTP-Labor für Burp und negativen Kontrollen. **[Direkt öffnen](https://juri-halveth.github.io/halveth-forschungslabor/sicherheitslabor/)**.

**[Wissen & Code – der GitHub-Tunnel](https://juri-halveth.github.io/halveth-forschungslabor/wissen/)**
verknüpft alle aktuellen Modul- und Forschungsordner mit konkreten Quellen,
Tests, Erklärungen und den veröffentlichten Ansichten. Dateibindungen und
Gegenbeispiele werden in CI erneut geprüft. [Methode für Mitwirkende](catalog/LEARNING_PIPELINE.md).
Für begrenztes, lesendes Wiederfinden über öffentliche Repositories hinweg gibt
es dort auch eine [NOVA-Anleitung](catalog/LEARNING_PIPELINE.md#weiterarbeiten-mit-nova).

### [ENDECK – Was sieht ein Quadrat?](branches/endeck-observer/)

Vier bewegte Punkte, eine flache und eine räumliche Ansicht: Projektion,
tatsächliches Zusammenfallen, 4 → 3 → 2 → 1 Orte und zwei mögliche Wege
zwischen denselben gespeicherten Bildern. [Direkt ausprobieren](https://juri-halveth.github.io/halveth-forschungslabor/endeck/).

### [HALVETH STROM · Wenn die Antwort noch fehlt](research/strom/)

Was wird aus einer bereits gespeicherten Bestellung, wenn der Prozess vor der Antwort stirbt? Verfolge den Wechsel vom PC auf den Pi anhand zweier Zeitreihen und prüfe jede Bestell-ID offline. [Zum Versuch](https://juri-halveth.github.io/halveth-forschungslabor/strom/)

### [Nachhall – Prozessende und erhaltene Ergebnisse](research/lifecycle-echo/)

Vier ausführbare eigene Python-Läufe und acht Ausgabevergleiche trennen
Prozessende, abgefangene Ausnahmen, Threadende und einen neuen Start.
[Lesbare Ergebnisse](https://juri-halveth.github.io/halveth-forschungslabor/lifecycle/)
mit minimierten Messdaten und Quellcode.

### [Encounter Systems – Kooperation, Kopien und veränderbare Grenzen](branches/encounter-systems/)

Ein ausführbares Browserlabor: Systeme berechnen gemeinsam ein Bild, übernehmen erlaubte Kopien und prüfen Lieferungen gegen ihre Freigabeversion. Mit Desktop-/Mobilansicht, Zeitspur, zwei Arbeitsaufträgen, zwölf reproduzierbaren Vergleichen und einem maschinenlesbaren Wissensregister.

![Encounter Systems Forschungslabor](branches/encounter-systems/preview.png)


### [Drei-Gabel – ein dritter Weg im Konflikt](branches/three-actor-fork/)

Interaktives Drei-Akteure-Modell: C tritt zwischen A und B ein; zwei Reaktionen erzeugen prüfbare Kandidaten statt eines vorweggenommenen Sieges.

**Für Programme und KI:** [Lerntunnel mit drei Codebeispielen](branches/three-actor-fork/LERN-TUNNEL.md) — aus einem Zweierstreit eine prüfbare dritte Option entwickeln.



### [Nächster-Schritt-Navigator – Security, Bau, Forschung und Einreichung](branches/next-action-navigator/)

Interaktive Wegkarte mit vollständigen Pflichtachsen, Gegenmodell, kleinster Prüfung und endlichem Arbeitsstand. [Diagramm ansehen](branches/next-action-navigator/diagram.mmd).

### [Projekt Ausgrabungsstätte – alte Quellen und neue Brücken](branches/documents-excavation/)

Begehbare Karte einer begrenzten lokalen Suche, zwei bytegleichen Textfamilien und eines neuen synthetischen Modells für fortwirkende Effekte über Zeit und Kontext. Private Originale bleiben lokal.

### [Focus Kernel – bestätigte Ziele und Vorschläge getrennt halten](branches/focus-kernel/)

Lokaler Zustandskern für bestätigte Ziele, Vorschläge und begrenzte Prüfergebnisse.

### [Referenzprüfer – Format, Zustand und Berechtigung prüfen](branches/document-issue-reference-verifier/)

Synthetischer Referenzprüfer mit Digest-, Schema-, Principal- und Lebenszyklusprüfung.

### [Metadatenprüfung – Freigabekandidaten nachvollziehbar einordnen](branches/bounded-knowledge-reuse-inventory/)

Offline-Prüfung deklarierter Metadaten. Ein positives Ergebnis ist ein Kandidat, keine Publikationsfreigabe.

### [Bildvergleich – Änderungen in gelieferten RGBA-Daten erkennen](branches/pixel-region-change-observer/)

Offline-Vergleich synthetischer Framearrays mit Region, Schwelle und ausgewiesener Beobachtungslücke.

### [Dialogprotokoll – Zustimmung und offene Antworten modellieren](branches/binary-inquiry-loop/)

Deterministisches Protokollmodell für eine gebundene Frage und zwei deklarierte Seiten.

### [Optiklabor – Lichtbrechung und Bewegungsvorhersage](branches/eye-optics-and-prediction/)

Geometrisches Lehrmodell mit Strahlen, Fokus und einem Gegenbeispiel bei plötzlicher Bewegungsumkehr.

### [Zustandsmodell – Stoffanteile und Übergänge berechnen](branches/banana-transition-field/)

Illustratives numerisches Modell mit erhaltener Stoffsumme. Keine validierte biologische Vorhersage.

### [Ereigniskern – Herkunft, Kandidaten und Zustandsänderungen](branches/fegefeuer-provenance-transducer/)

Mit der [Belegprüfung](branches/fegefeuer-provenance-transducer/#belegprüfung) kannst du lokale JSON-Daten nach Stichtag, Rolle und Herkunft auswerten. Das Beispiel zeigt, wie zwei Meldungen dieselbe Quelle verwenden und eine spätere Korrektur sichtbar bleibt.

In-Memory-Prototyp mit Ereignisidentität, Kandidatenaufnahme, HOLD und protokollierten Zustandsänderungen.

### [Regelmodell – Konflikte, Vorrang und offene Zustände](branches/normenwerk-rule-universe/)

Python-Regelmodell mit dreiwertiger Logik, explizitem Vorrang und Replay der mitgelieferten Modelle.

### [ASTER Quelllinse – Quelle, Darstellung und Zeitspur trennen](branches/aster-source-lens/)

Vier getrennte Quelladressen mit begrenztem Digestvergleich. Der aus dem privaten Forschungsarchiv ausgewählte Code ist hier öffentlich testbar; persönliche Erzählungen und Identitätsrecords wurden nicht übernommen.

### [Berichtsprüfung – Beobachtung und Sicherheitswirkung einordnen](branches/security-impact-learning/)

Lokale synthetische Prüfmodelle für Befundbehauptungen. Keine aktiven Angriffe oder fremden Zielsysteme.

## Forschungsdossiers

### [CODEC-001 – Darstellung, Gedächtnis und vermittelte Wirkung](research/codec-001/)

Quellengebundener Forschungsentwurf von Juri / HALVETH mit transparenter KI-Unterstützung. Fünf getrennte Prüfachsen, Vorarbeiten, Lizenzzuordnung und ein exakter Dateizeitanker. Der ausführbare Prüfer kontrolliert die Integrität dieser Veröffentlichung; ein neuer Codec oder ein Produkt-Sicherheitsbefund wird damit nicht behauptet.

## Technischer Umfang

Die Tests prüfen die implementierten Verträge und synthetischen Gegenbeispiele. Sie sind kein Nachweis einer realen Sicherheitslücke, klinischen Wirkung, externen Infrastruktur oder verliehenen Qualifikation. Ein Datenmodell bewertet die eingegebenen Daten; deren Außenwahrheit ist eine andere Frage.

Gemeinsame Hilfsfunktionen unter `scripts/` prüfen Plain-JSON, Quellenpakete und exakt gebundene Quellspans. Die Sammlung arbeitet lokal; eine Integration in andere Produkte braucht eigene Adapter und Tests.

## Herkunft

Projektleitung: **Juri / HALVETH**. Entwicklung mit KI-Unterstützung. `SOURCE_PROVENANCE.json` bindet die übernommenen Codebytes und ihre historische Commitfassung. Die bisherigen Lizenzbedingungen gelten weiter; siehe [Lizenzzuordnung](LICENSES.md). Frühere nichttechnische Arbeiten werden getrennt privat erhalten.

[Portfolio](https://juri-halveth.github.io/) · [Kontakt](mailto:info@halveth.de)
