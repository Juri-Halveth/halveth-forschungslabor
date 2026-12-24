# Messlücken und Lichtlaufzeit

Mit Python 3.11+ und der Node-Version des Forschungslabors ab Repository-Wurzel ausführen.

```sh
python mathematikraum/restinformation/beobachtungsluecke.py
python scripts/test_beobachtungsluecke.py
node --test branches/light-time-model/tests/retarded-state.test.mjs
```

Der erste Aufruf liefert Messwerte, synthetische Quellen, Modellversion, Annahmen,
Unsicherheit und den SHA-256-Wert des ausgeführten Python-Skripts als JSON.
Rationale Zahlen stehen als Zeichenketten darin. Die Tests laufen auch über
die bestehende Testauswahl in `npm test`.

## Welcher Wert wäre möglich?

[beobachtungsluecke.py](beobachtungsluecke.py) verwendet die klassische
Lipschitz-Fortsetzung. Ein Messpunkt (tᵢ, yᵢ, εᵢ) begrenzt den Wert zu t
auf yᵢ ± (εᵢ + V |t − tᵢ|). Die Funktion `bounds` schneidet diese Intervalle.
V begrenzt die absolute Änderungsrate und εᵢ den Messfehler. Beide sind
Modellannahmen. Ein leerer Schnitt führt zu einem Fehler. Für die Bedingung
x(t) ≥ Schwelle liefert `decision` wahr, falsch oder unentschieden.

`area` integriert die Breite R zwischen erster und letzter Messung mit Brüchen.
Nach Vorwärts- und Rückwärtsschnitt zählen im Zwischenraum nur noch die beiden
Nachbarn. Zum Trapez der Breiten addiert jede Hülle bei V > 0 die Dreiecksfläche
(V² h² − Δ²) / (4 V). h ist der Zeitabstand und Δ die Differenz der betreffenden
oberen bzw. unteren Grenzen. Für V = 0 bleibt der gemeinsame Schnitt konstant.
Die Einheit von R ist Signaleinheit mal Zeit. Das Intervall hat keine statistisch
kalibrierte Überdeckungswahrscheinlichkeit.

## Was kostet die nächste Messung?

Drei vorab deklarierte Wege auf neun Zeitpunkten haben gleiche Gewichte. Beide
Endpunkte sind bekannt. Für jede weitere Messung vergleicht `next_sample` die
erwartete Verringerung von R pro Kosten unter den bislang kompatiblen Wegen.
Die Hüllen selbst berücksichtigen alle zulässigen Lipschitz-Verläufe. Das
Verfahren plant jeweils einen Schritt. Der Test mit zwei zusätzlichen Messungen
vergleicht gleiche Kosten, gerundete gleichmäßige Abstände und den Mittelwert
aller 21 zufällig gleich wahrscheinlichen Paare ohne Zurücklegen.

Im eingebauten Beispiel beträgt R adaptiv 7, 7 und 10 gegenüber 7, 8 und 10
bei festen Zeiten 0, 3, 5 und 8. Nur ein Beispiel profitiert. Der verwendete
Prior enthält die Testsignale. Für fremde Messreihen ist damit kein Vorteil belegt.

### Gegenprobe außerhalb der drei bekannten Verläufe

Die zweite Fassung untersucht alle 1.107 Wege mit acht Schritten aus
{−1, 0, 1} von null nach null. Nach Ausschluss der drei Muster bleiben 1.104
Testfälle. Nur die beiden Endpunkte und jeweils schon erhobene Werte gehen in
die Planung ein. Die Vergleichsgruppe benutzt immer die Zeiten 0, 3, 5 und 8.
Ein kleineres R ist besser.

| Planung | Fälle | besser | gleich | schlechter | Summe R | Summe R bei festen Zeiten |
|---|---:|---:|---:|---:|---:|---:|
| Drei bekannte Muster, nur lösbare Fälle | 444 | 29 | 385 | 30 | 4.215 | 4.214 |
| Bei fehlendem Muster garantierte Verringerung wählen | 1.104 | 29 | 1.045 | 30 | 10.011 | 10.010 |
| Beide Messzeiten nach garantierter Verringerung wählen | 1.104 | 196 | 146 | 762 | 11.212 | 10.010 |

In 660 Fällen scheiterte die nächste Auswahl ohne Ersatzregel. Beide
vollständigen Strategien umschlossen an jedem Gitterpunkt den wahren Wert.
Die festen Zeiten gewinnen hier im Mittel. Die Auswahl der Wege ist keine
Stichprobe aus einer beobachteten Population.

Bei fehlerfreien Messungen und V > 0 bleibt nach Einsetzen eines neuen
Messwerts y zwischen den Werten a und b eine Fläche der Form
C − ((y − a)² + (b − y)²)/(2V). Ihr Maximum liegt bei (a + b)/2,
beschnitten auf das zulässige Intervall. Bei V = 0 ist die Fläche null.
`guaranteed_sample` maximiert die so gesicherte Flächenabnahme pro Kosteneinheit
für genau einen Schritt. Das garantiert keine optimale Folge von Messungen.
`next_sample` behält seine Fehlermeldung bei fehlendem Muster.

## Kontrollierte Dreikörperbahn

Drei gleiche Massen rotieren um den Schwerpunkt, im Abstand von jeweils 120°.
Die Startwinkel sind 0, 2π/3 und 4π/3, der Einheitskreis wird gegen den
Uhrzeigersinn mit Winkelgeschwindigkeit 1 durchlaufen. Jede Startgeschwindigkeit
ist (−sin θ, cos θ). Mit Gm = √3 und Seitenlänge √3 ist die Nettobeschleunigung
−r. Dies liefert einen analytischen Kontrollfall ohne Integrationsfehler.
Für x₁(t) = cos(t) gilt |dx₁/dt| ≤ 1. Die Referenzwerte sind auf zwölf
Nachkommastellen gerundet, die angenommene Toleranz beträgt 10⁻¹¹.
Die vier Messabstände 1, 1/2, 1/4 und 1/8 erzeugen unterschiedliche
ausgelassene Punkte. Berichtet werden Intervallbreite, Überdeckung und
mittlerer absoluter Fehler der linearen Interpolation an diesen Punkten.
Die symmetrische Bahn testet keine chaotischen Anfangsbedingungen.

## Was lässt sich aus einem Lichtsignal schließen?

[retarded-state.mjs](../../branches/light-time-model/retarded-state.mjs)
ergänzt den bestehenden Lichtzeitkern. Für eine Quelle mit konstanter
Geschwindigkeit v und aktueller Position x in einer Dimension sieht der
ruhende Beobachter am Ursprung ein Signal aus der Zeit t − d.
Die Verzögerung löst c d = |x − v d| mit |v| < c. Eingaben sind SI-Größen
im selben Inertialsystem. Beispiel für Mehrdeutigkeit bei Empfang nach zehn
Sekunden: Eine ruhende Quelle bei zwei Lichtsekunden und eine mit 0,5 c
fortfliegende Quelle bei jetzt drei Lichtsekunden hatten beide zum Sendezeitpunkt
acht Sekunden dieselbe Position. Die Empfangszeit allein bestimmt ihren
heutigen Zustand nicht. Das Modell ignoriert Beschleunigung und Raumzeitkrümmung.

## Endlicher Kern als Gegenmodell

[Rechenbeispiel](kernmodell.py) zur Hypothese aus dem HALVETH-Bericht,
Seiten 3–4. Wir setzen G = c = M = 1, keine Rotation und eine statische,
kugelsymmetrische Metrik mit g_tt = −f, g_rr = 1/f und Flächenradius r
voraus. Das Massenprofil m(r) = r³/(r³ + a³) ergibt für a > 0 eine
zentrale Modelldichte 3/(4πa³). Zusätzlich nehmen wir f = 1 − 2m(r)/r an.
Der Modellparameter a beschreibt eine Länge, keinen Drehimpuls.

Extremieren von b² = r²/f ergibt r f′ = 2f, damit (r³ + a³)² = 3r⁵.
Für 0 ≤ a ≤ 0,5 liegt die äußere Lösung zwischen 2,5 und 3,5.
Dort wächst (r³ + a³)²/r⁵ streng monoton, da r³ > 5a³.
Bei a = 0 ergibt sich der Schwarzschild-Grenzfall von Kerr mit
b = 3√3. Die Abweichung im Modell entsteht durch die Änderung des
**Außenfeldes**. Bliebe es exakt gleich, wäre die Differenz dieses
beobachtbaren Grenzwerts null. Keine Messdaten, keine rotierende
Lösung und kein Nachweis eines realen Kerns oder eines Bounce.
