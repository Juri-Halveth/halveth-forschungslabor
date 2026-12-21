# Mathematikraum

[Echo ohne bekanntes Original](echo-ohne-original/README.md) prüft an einem exakten Gegenmodell, welche zusätzlichen Beobachtungen eine unbekannte Quelle eingrenzen und wann weitere Spuren dieselbe Information nur wiederholen.

[Restinformation nach Trägerwechseln](restinformation/README.md) zählt alle binären 3×3- und 4×4-Schattenmuster, bindet das entscheidende Zusatzbit an seine Messposition und prüft, welche Eigenschaften deterministische Zustandsketten bewahren können. Die [Zeitspuren](restinformation/README.md#phase-19--zeitspuren-ohne-gemeinsame-uhr) vergleichen verrauschte Signale bei unterschiedlichen Taktraten.

[Spiegelungen und Fixpunkte auf den ganzen Zahlen](fixpunkt-spiegelung/README.md) untersucht, wann ein unendliches System genau einen unveränderten Zustand besitzt. Beweis und endliche Gegenprobe sind getrennt.

[Strukturrekonstruktion V5](sat/struktur/README.md) verbindet den exakten Referenzvergleich mit geteilten Beweisen, trennenden Fragen und der Rückwärtsrechnung für sieben Zielgleichungen.

[Zwei Aussagen vergleichen](https://juri-halveth.github.io/halveth-forschungslabor/mathematikraum/vergleich/) · [Archiv im Terminal öffnen](archiv/README.md) · [Anschlüsse und lokale Prüfergebnisse](anbindungen/README.md) · [Quellen und Rechte](archiv/QUELLEN.md)

Die Werkbank öffnet zwei Lehrkarten, Beweislabel oder eigene Hypothesen nebeneinander. Jede Seite zeigt die Aussage, ihre Einordnung und die verfügbaren Quellen. Bei einem Beweislabel wie `set/syl` lassen sich die formalen Voraussetzungen und die ursprünglichen Beweiszeilen öffnen.

**Erster Versuch.** Sind die Regeln „nimm die Zahl“ und „multipliziere sie mit neun“ beim Rechnen mit Resten gleich? Wähle die Modulo-Gegenprobe und den Modul 8. Alle acht Eingaben liefern paarweise dieselbe Ausgabe. Stelle anschließend auf 16 um. Bei der Eingabe 1 erscheinen erstmals verschiedene Ausgaben, nämlich 1 und 9. Der JSON-Download enthält die Eingaben, beide Karten und die beobachteten Werte. Die Gleichheit bei Modul 8 folgt auch direkt daraus, dass die Differenz immer das Achtfache der Eingabe ist.

Die Werkbank rechnet affine Regeln auf endlichen Restklassen und begrenzte Collatz-Bahnen aus. Eigene Freitexte lassen sich dokumentieren. Eine Zuordnung einer Karte zu einer Rechenregel wird als eigene Modellannahme geführt. Ein allgemeiner Beweis für zwei frei formulierte Aussagen erfordert eine passende Formalisierung. Bei den 72.445 Metamath-Einträgen bezeichnet ein Vorkommen genau ein bewiesenes Label in einem der fünf angegebenen Bücher.

## Aus einem frischen Checkout

Im Stamm des Forschungslabors mit Python ab 3.11 ausführen. Die mitgelieferten Quelldateien reichen für den Offline-Aufbau.

```sh
python -X utf8 -B mathematikraum/archiv/paket.py einrichten
python -X utf8 -B mathematikraum/archiv/verify_books.py all
python -X utf8 -B mathematikraum/build_web.py
python -X utf8 -B mathematikraum/test_web.py
node --test mathematikraum/vergleich/models.test.cjs
```

Anschließend lässt sich `mathematikraum/vergleich/index.html` lokal öffnen. Das [Dateimanifest](archiv/quellmanifest.json) bindet die Archivdateien. Beim GitHub-Pages-Bau entsteht zusätzlich `release.json` mit dem Quellcommit und den Prüfsummen der ausgelieferten Dateien. Die Browserfassung lädt Beweise nach Buch und Label. Eigene Fragen und Rechenversuche werden im Browser bearbeitet. Der Download speichert den gewählten Beleg auf dem Gerät.
