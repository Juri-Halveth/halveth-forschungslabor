# Echo ohne bekanntes Original

## Die Frage

Eine spätere Beobachterin kennt nur veränderte Spuren eines Ereignisses. Die erste Aussendung wurde nie von ihr gemessen; die Quelle kann längst verschwunden sein. Kann sie erkennen, dass die Spuren eine gemeinsame Herkunft besitzen, und wie weit lässt sich das unbekannte Original rekonstruieren?

**Objekte:** Quelle \(s\), Beobachtungsoperatoren \(H_i\), gemessene Spuren \(y_i\). Im folgenden kleinen Modell gilt \(y_i=H_i s\). Die Operatoren sind **für das Experiment vorab bekannt**, die drei Quellwerte sind unbekannte ganze Zahlen. Dies ist ein synthetisches lineares Modell, keine Messung astronomischer Strahlung. „Original“ bedeutet hier der Zustand vor den drei deklarierten Operatoren, nicht der früheste Zustand eines Universums.

## Zwei Spuren, unendlich viele mögliche Quellen

Es seien \(s=(a,b,c)\) und

\[
y_1=a+b=5,\qquad y_2=b+c=8.
\]

Für **jedes** \(t\in\mathbb Z\) passt \(s_t=(5-t,t,8-t)\). Insbesondere liefern \((2,3,5)\) und \((3,2,6)\) dieselben zwei Beobachtungen. Die beiden Spuren legen die Quelle daher selbst bei exakten, rauschfreien Messwerten nicht eindeutig fest. Der verlorene Freiheitsgrad ist \((-1,1,-1)\): Seine Addition ändert keine der beiden Spuren. Das ist eine algebraische Aussage über den deklarierten Operator, keine Behauptung, dass jede reale Vergangenheit unendlich viele physikalisch mögliche Varianten besitzt.

Beschränkt man die drei Quellwerte zusätzlich auf nichtnegative ganze Zahlen, bleiben genau sechs Kandidaten \(t=0,1,2,3,4,5\). Diese Zahl hängt an der *zusätzlichen* Schranke; aus den ursprünglichen zwei Gleichungen allein folgt sie nicht.

## Welche dritte Beobachtung hilft?

Eine dritte Spur \(y_R=y_1+y_2=a+2b+c=13\) sieht neu aus, enthält aber keine neue Gleichung. Alle sechs beschränkten Kandidaten bleiben erhalten.

Eine anders gerichtete Messung \(y_3=a+c\) trennt sie: Für \(s_t\) ist \(y_3=13-2t\). Der synthetische Messwert \(y_3=7\) ergibt \(t=3\) und damit **genau einen** Quellkandidaten \((2,3,5)\) innerhalb des gebundenen Modells. Die drei Operatorzeilen haben dann vollen Rang. Als Gegenkontrolle würde der synthetische Wert \(y_3=8\) keinen ganzzahligen gemeinsamen Quellkandidaten zulassen. Er widerspräche mindestens einer Voraussetzung: ganzzahlige Quelle, bekannte Operatoren, exakte Messung oder gemeinsamer Ursprung.

Die Entscheidung wurde vor der Rechnung festgelegt: Ein Kandidat bleibt nur, wenn er *alle* gemessenen Gleichungen exakt erfüllt. Ein zusätzlicher Datenpunkt hilft nur, wenn sein Operator den bisherigen Nullraum tatsächlich unterscheidet. Drei Anzeigen desselben Sensors sind nicht automatisch drei unabhängige Informationskanäle.

## Der tiefere Haken: unbekannte Übertragung

Wenn auch die \(H_i\) unbekannt sind, kann die Quelle trotz vieler Spuren mehrdeutig bleiben. Schon bei einem skalaren Signal \(y_i=g_i s\) liefert jede von null verschiedene Skalierung \(\lambda\) dieselben Messwerte mit \(s'=\lambda s\) und \(g_i'=g_i/\lambda\). Erst eine unabhängig gebundene Kalibrierung kann diese Mehrdeutigkeit beseitigen. Bei Vektoren gilt entsprechend \(s'=A s\), \(H_i'=H_i A^{-1}\) für invertierbares \(A\).

Selbst wenn ein gemeinsamer Quellkandidat eindeutig ist, beweist die bloße Anpassung der Spuren an ihn **noch keine gemeinsame historische Herkunft**: getrennte Ereignisse oder ein gemeinsamer Instrumentfehler können dieselben Werte erzeugen. Eine Herkunftsprüfung braucht zusätzliche, vorhergesagte Beziehungen zwischen Spuren, etwa gebundene Laufzeiten, Geometrie, spektrale Merkmale, unabhängige Sensoren und Gegenkontrollen. Die früheste *beobachtete* Spur bleibt vom tatsächlichen ersten Ereignis getrennt.

## Wiederholung erkennen, ohne die erste Aussendung zu besitzen

Eine zweite, ebenfalls synthetische Probe betrachtet zwei aufgezeichnete Signalfolgen. Die Vergleichsfunktion bekommt nur die beiden Aufzeichnungen; die erzeugende Testfolge steht zur Nachprüfung im selben Skript. Sie entfernt führende und folgende Nullen, teilt durch den größten gemeinsamen Teiler der Amplituden und vergleicht die verbleibende Form. Zwei gleich geformte Folgen mit verschiedenen Verstärkungen werden so als **beobachtete Musterübereinstimmung** erkannt. Aus den ersten sichtbaren Ausschlägen ergibt sich eine *relative* Verschiebung von drei Abtastschritten. Eine andere Form wird als Gegenkontrolle abgewiesen.

Der Vergleich kennt weder die unaufgezeichnete Aussendung noch deren absoluten Zeitpunkt. Emission bei Abtastschritt 0 mit Laufzeiten 2 und 5 sowie Emission bei Schritt 1 mit Laufzeiten 1 und 4 erzeugen hier dieselben Aufzeichnungen. Ebenso kann eine zweite unabhängige Quelle dieselbe Form erzeugen. Musterübereinstimmung und relative Verzögerung machen die Hypothese eines gemeinsamen Ursprungs prüfbar; sie wählen diese Geschichte nicht allein aus. Die nächste sinnvolle Messung wäre eine **vorher festgelegte** Beziehung zwischen weiteren Spuren, die bei unabhängig erzeugten Signalen oder einem gemeinsamen Instrumentfehler anders ausfallen müsste.

## Beobachteter astronomischer Anschluss: Supernova Refsdal

Ein realer Fall für *mehrere Lichtwege eines vergangenen Ereignisses* ist die gravitativ gelinste Supernova Refsdal. Vier Bilder wurden 2014 beobachtet. Modelle der Gravitationslinse sagten ein weiteres Bild voraus; Hubble beobachtete es am 11. Dezember 2015. Eine nach dem Modell mögliche frühere Erscheinung um 1998 wurde **nicht** mit einem Teleskop beobachtet. Hier wurden also aus späteren Bildern und einem gebundenen Linsenmodell Vorhersagen über weitere Ankünfte abgeleitet und an einer neuen Beobachtung geprüft. Quellen: [NASA/Hubble, 16. Dezember 2015](https://science.nasa.gov/missions/hubble/hubble-captures-first-ever-predicted-exploding-star/), [ESA/Hubble, Erscheinungsfolge](https://esahubble.org/videos/heic1525a/).

Das ist kein mehrfaches Explodieren: Verschiedene Wege liefern verzögerte Bilder derselben Explosion. Der 1998er Pfad ist ein **Modellergebnis ohne damalige Beobachtung**; der 2015er Pfad besitzt eine beobachtete Ankunft. Die Geometrie und die unabhängigen Beobachtungen liefern hier zusätzliche Information, die unser kleines Zahlenmodell bewusst nicht enthält. Die Quellen wurden am 20. Dezember 2026 für diesen Vergleich gelesen; ihre Angaben sind keine von uns neu ausgewertete Rohphotometrie.

| Erklärung | Vor der neuen Aufnahme unterscheidende Erwartung | Danach gebundener Stand |
| --- | --- | --- |
| Gemeinsame Explosion, mehrere Linsenwege | Ein weiteres Bild an einer aus dem Linsenmodell berechneten Position und in einem vorhergesagten Zeitfenster. | Die vorhergesagte Wiedererscheinung wurde 2015 beobachtet. |
| Unabhängige ähnliche Explosionen | Die ersten Bilder allein legen ohne zusätzliche Annahmen keinen weiteren Ort und Zeitpunkt fest. | Diese Erklärung erhält aus der beobachteten Vorhersage keine gleichartige Unterstützung. |

Das ist die entscheidende Methode für die größere Frage: Nicht rückwirkend ein Muster „Echo“ nennen, sondern aus der gemeinsamen-Herkunft-Hypothese **vor der nächsten Beobachtung** etwas ableiten, das eine Alternative nicht in gleicher Weise erwartet.

## Phase 2: vier Beobachter und eine zurückgehaltene Spur

Das vom Nutzer gelieferte, unverändert übernommene [`vier_beobachter.py`](vier_beobachter.py) hat den SHA-256 `19c24b54859ac1443c3f21aebeee34f6b3c9738459e163c21924402fc18c5987`. Im darin **deklarierten** Direktwegmodell stehen A bei 0 und B bei 7; die Ankünfte sind 2 und 5. Für einen Ursprung \(0<x<7\), Geschwindigkeit 1 und synchronisierte Uhren gilt \(2=e+x\), \(5=e+7-x\). Addieren und subtrahieren liefert \(x=2\), \(e=0\). Die zurückgehaltenen Sensoren C bei 3 und D bei 5 müssen dann zu den Zeiten 1 und 3 empfangen; beide synthetischen Testspuren passen. Die zusätzliche D-Spur widerlegt eine **zeitgleiche** lokale Kopie bei C und D, während vier passend getaktete getrennte Quellen weiterhin dieselben Aufzeichnungen erzeugen können.

Ein gemeinsamer Uhrenversatz \(b\) lässt die Ortsrechnung unverändert und verschiebt die rekonstruierte Emission auf \(e+b\). Darum ist \(e=0\) ein Ergebnis **relativ zur angenommenen gemeinsamen Uhr**, kein aus den Spuren allein gewonnener absoluter Zeitpunkt.

Für Refsdal sind die Zahlen 361 und 376 Tage als Vergleich publizierter Ergebnisse nachvollziehbar: Das Modell **Gri-g** gab \(361^{+19}_{-27}\) Tage für SX relativ zu S1 an, bei der genannten Referenz \(H_0=70\); eine spätere Auswertung gibt \(376.0^{+5.6}_{-5.5}\) Tage an. Die Differenz der Zentralwerte beträgt 15 Tage oder \(15/376\approx3{,}99\%\) der späteren Messung. Der spätere Zentralwert liegt innerhalb des genannten Vorhersageintervalls; die Prozentzahl allein ist keine Gütebewertung. Quellen: [Vorhersagetabelle](https://iopscience.iop.org/article/10.3847/2041-8213/aaa95f/pdf), [spätere Lichtkurvenauswertung](https://iopscience.iop.org/article/10.3847/1538-4357/ac4ccb). Die Rohphotometrie wurde hier nicht neu ausgewertet.

## Phase 3: Was ohne gemeinsame Uhr erhalten bleibt

Für wiederholte Ereignisse \(j\) an Sensor \(i\) sei die angezeigte Zeit

\[
r_{ij}=a_i(e_j+\tau_i)+b_i.
\]

Hier ist \(e_j\) die gemeinsame Emissionszeit, \(\tau_i\) eine für die Ereignisse **konstante** Laufzeit entlang des jeweiligen Weges, \(a_i>0\) eine konstante lokale Taktrate und \(b_i\) ein unbekannter Uhrenoffset. Diese Voraussetzungen sind Teil des Modells und müssen bei realen Sensoren gesondert geprüft werden.

- Bei zwei Ereignissen verschwindet \(b_i\) und \(\tau_i\) in der Differenz: \(r_{i2}-r_{i1}=a_i(e_2-e_1)\). Mit bekannten gleichen Taktraten überlebt das Intervall auch ohne gemeinsame absolute Uhr.
- Sind zusätzlich die \(a_i\) unbekannt, braucht es drei Ereignisse. Dann ist innerhalb jedes Sensors \((r_{i2}-r_{i1})/(r_{i3}-r_{i2})=(e_2-e_1)/(e_3-e_2)\), sofern der Nenner nicht null ist. Dieser Quotient überlebt Offset, konstante Laufzeit und konstante Taktrate.
- Die Ortskoordinate der Quelle fällt aus diesen Differenzen heraus. Mit beliebigen getrennten Uhrenoffsets passen im Vier-Sensor-Modell sogar verschiedene Quellorte zu denselben angezeigten Zeiten. Ändert sich ein Weg zwischen Ereignissen oder driftet eine Uhr nichtlinear, ist die Invariante **nicht mehr allgemein garantiert**; einzelne Änderungen können sie weiterhin exakt erhalten.

[`uhren_und_wege.py`](uhren_und_wege.py) zeigt exakt zwei verschiedene Quellorte mit identischen Zwei-Ereignis-Aufzeichnungen, den bei vier verschiedenen Taktraten gleichen Quotienten \(2/3\) und eine gezielte Wegänderung, die ihn an Sensor D bricht. Auch dieser Quotient ist eine **Konsistenzrelation**: Getrennte passend koordinierte Quellen können ihn nachbilden. Er identifiziert keine historische Person, Singularität oder ursprüngliche Aussendung.

Die Nutzer-Gegenprobe zur Phase 4 zeigt außerdem eine passende Wegänderung: Zusatzlaufzeiten \((0,2,5)\) machen aus den Emissionszeiten \((0,4,10)\) die Zeiten \((0,6,15)\); beide haben den Quotienten \(2/3\). Für drei Zeitpunkte bleibt er genau dann erhalten, wenn die beiden zusätzlichen Laufzeitdifferenzen im selben Verhältnis wie die ursprünglichen Zeitdifferenzen stehen (einschließlich beider Differenzen null). Die lokale Gegenprobe prüft nun sowohl eine sichtbare als auch eine solche unsichtbare Wegänderung. Ein passender Quotient beweist daher keinen konstanten Weg.

## Phase 4: ausschließlich Echos, kein Direktweg

Das vom Nutzer gelieferte [`echo_ohne_direktweg.py`](echo_ohne_direktweg.py) wurde bytegenau übernommen; SHA-256 `6e6ee87fd7037d3e81796555b38da60e52104f124fa204867d3c5c1322f92d6e`. Es modelliert eine 1D-Strecke mit Spiegeln bei 0 und \(L\), durchlässigem Empfänger bei 0 und einer Quelle \(0<x<L\). Bei vollständig beobachteter Echo-Folge sind die ersten drei reflektierten Wege \(2L-x,2L+x,4L-x\). Mit lokaler Anzeige \(T_j=a(e+d_j/v)+b\) und konstantem \(a,v>0\) gilt

\[
\frac{T_2-T_1}{T_3-T_1}=\frac{2ax/v}{2aL/v}=\frac{x}{L}.
\]

Bei **bekanntem** \(L=7\) und den Echos \((47,59,89)\) folgt \(x/L=2/7\), also \(x=2\). Der vierte Zeitstempel wird vor seiner Freigabe als \(T_4=T_2+(T_3-T_1)=101\) berechnet und stimmt mit dem synthetischen Testwert überein. Das Skript durchläuft 7.452 Parametertupel mit exakten Brüchen und prüft jeweils beide Startphasen.

Fehlt das erste Echo, wechseln die alternierenden Abstände \(2x\) und \(2(L-x)\) ihre Rolle. Für die beobachtete Folge \((59,89,101,131)\) passen bei \(L=7\) zwei Konstruktionen: \(x=2\) ab dem zweiten Echo und \(x=5\) ab dem ersten, mit unterschiedlicher Emissionszeit. Das gilt auch bei beliebig langer **lückenloser** Fortsetzung. Ein Phasenbit trennt die beiden Kandidaten, sofern genau diese zwei Startphasen möglich sind; bei \(x=L/2\) fallen sie zusammen. Unbekannte weitere Ausfälle, andere Pfade oder andere Raumtopologien benötigen einen eigenen Beobachtungsvertrag und können mehr als zwei Kandidaten erzeugen.

### Wenn sogar die Raumlänge unbekannt ist

Die Echos identifizieren unter denselben Modellannahmen \(x/L=2/7\) und \(2La/v=T_3-T_1=42\), **nicht** \(L\), \(x\), \(a\) oder \(v\) einzeln. Für jedes \(c>0\) liefern \((L,x,a/v)\) und \((cL,cx,a/(cv))\) dieselben Zeitstempel aller Reflexionen. [`unbekannte_raumlaenge.py`](unbekannte_raumlaenge.py) rechnet dies exakt mit \((L,x,a/v)=(7,2,3),(14,4,3/2),(21,6,1)\) nach und vergleicht 30 aufeinanderfolgende Echos. Eine unabhängig kalibrierte Größe \(a/v\) würde \(L=(T_3-T_1)/(2a/v)\) und danach \(x\) bestimmbar machen. Die absolute Position der beiden Spiegel bleibt ohne eine äußere Koordinatenreferenz eine Wahl des Ursprungs.

Das sind Aussagen über das deklarierte Zwei-Spiegel-Modell. Ein reales Echoexperiment benötigt zusätzlich geprüfte Pfadzuordnung, Reflexionseigenschaften, Zeitauflösung und mögliche ausgelassene Ankünfte. Die exakten Simulationen belegen keine neue physikalische Wirkung oder wissenschaftliche Priorität.

## Phase 5: bekannte Spiegelverschiebung als Maßstab

Das vom Nutzer gelieferte [`spiegelversatz.py`](spiegelversatz.py) wurde bytegenau übernommen; SHA-256 `129fda037f875d18920a18ca9565ab0cb4c5243929734fab570ec53ce79dcf17`. Die Quelle und der linke Spiegel bleiben fest. Der rechte Spiegel wandert zwischen zwei getrennten Impulsen um die **bekannte, positive** Länge \(\Delta L\); das Verhältnis \(k=a/v\) aus Uhrentakt und Ausbreitungsgeschwindigkeit bleibt gleich. Je Lauf werden drei **aufeinanderfolgende** Echos beobachtet, wobei die Startphase unbekannt sein darf. Die Zeitnullpunkte der zwei Läufe dürfen sich unterscheiden.

Die ungeordneten Paare der benachbarten Echoabstände sind dann \(\{2kx,2k(L-x)\}\) und \(\{2kx,2k(L+\Delta L-x)\}\). Ihr einziger gemeinsamer **Wert** ist \(g=2kx\), auch wenn in einem Lauf zwei Abstände zufällig gleich sind. Die Perioden \(P_A=T^A_3-T^A_1=2kL\) und \(P_B=T^B_3-T^B_1=2k(L+\Delta L)\) liefern

\[
k=\frac{P_B-P_A}{2\Delta L},\qquad L=\frac{P_A}{2k},\qquad x=\frac{g}{2k}.
\]

Für \((47,59,89)\) und \((61,97,109)\) sind \(P_A=42\), \(P_B=48\), \(g=12\), \(\Delta L=1\). Damit folgen \(k=3,L=7,x=2\). Das Originalskript prüft 21.120 exakte Parametertupel, einschließlich beider Startphasen, und zwei Negativkontrollen. Sein Gegenmodell \(L=7/13,x=5/13\) erzeugt dieselben sechs Zeiten, wenn \(k\) zwischen den Läufen wechseln darf. **Die Konstanz von \(k\) ist folglich entscheidend.** Der rekonstruierte Ort bezieht sich auf den festgehaltenen linken Spiegel; ein absoluter äußerer Koordinatenursprung wird nicht gewonnen.

## Anschlussprobe: Beobachterbewegung bei unbekannten Spiegelpositionen

[`beobachterbewegung.py`](beobachterbewegung.py) prüft eine **enger gebundene** Variante: Die zwei Spiegel bleiben fest, die Quelle bleibt bei \(x\), und der Beobachter wandert um die bekannte, gerichtete Strecke \(\delta\) von \(p\) nach \(p+\delta\). Der linke Spiegel definiert nur den Koordinatenursprung 0; seine absolute Außenposition und \(L\) sind vorab unbekannt. Für beide Läufe gilt dasselbe \(k=a/v>0\), aber jeder hat einen eigenen unbekannten Zeitnullpunkt. Es gibt keinen aufgezeichneten Direktweg.

Diese Probe verlangt **erkannte und über beide Läufe zugeordnete Echo-Familien**. Ihre Weglängen sind \(d_\mathrm{left}=x+p\), \(d_\mathrm{right}=2L-x-p\), \(d_+=2L+x-p\), \(d_-=2L-x+p\) und \(d_\mathrm{left,next}=2L+x+p\). Aus Zeitdifferenzen definieren wir \(O=T_\mathrm{right}-T_\mathrm{left}\), \(E=T_+-T_-\) und \(P=T_\mathrm{left,next}-T_\mathrm{left}\). Dann gilt bei Position \(p\)

\[
O=2k(L-x-p),\qquad E=2k(x-p),\qquad P=2kL.
\]

Nach der Bewegung sind \(O'=O-2k\delta\) und \(E'=E-2k\delta\). Damit ist \(k=(O-O')/(2\delta)\) bestimmbar; \(E-E'=2k\delta\) ist eine unabhängige Modellkontrolle. Weiter folgen \(L=P/(2k)\), \(x+p=L-O/(2k)\) und \(x-p=E/(2k)\), also sowohl \(x\) als auch \(p\) **relativ zum linken Spiegel**. Die Skriptprobe rekonstruiert für \(\delta=1/2\) exakt \((L,x,p,k)=(7,2,1,3)\), läuft über 3.672 weitere exakte Parameterfälle und verwirft eine manipulierte Pfadzeit.

Die Zuordnung der Echo-Familien ist hier eine **zusätzliche Beobachtungsannahme**, kein Ergebnis allein aus unbeschrifteten Zeitstempeln. Wird nur die Größe, aber nicht die Richtung der Bewegung bekannt, bleibt außerdem eine Spiegelvertauschung als mögliche Koordinatensymmetrie. Andere Raumtopologien, bewegte Quellen, verändertes \(k\), Pfadverlust und überlappende Impulse sind mit dieser Probe nicht entschieden. Für eine reale Messung wäre die Pfadzuordnung deshalb der nächste eigenständig zu belegende Schritt.

## Phase 6: vier unbeschriftete Echos an drei Positionen

Das vom Nutzer gelieferte [`echo_ohne_pfadnamen.py`](echo_ohne_pfadnamen.py) wurde bytegenau übernommen; SHA-256 `1a9f8209cf8b524561f6ec99976aea741566fb85b06eb262f2cf38a2a3cc8cbe`. Es prüft drei unterschiedliche Datenverträge. `selected` entfernt die Namen von **fünf gezielt ausgewählten Pfaden**; diese Auswahl bleibt zusätzliche Struktur. Die Modi `4` und `5` verwenden dagegen die ersten vier beziehungsweise fünf **tatsächlich eintreffenden** Reflexionen nach dem fehlenden Direktweg, einschließlich zeitgleicher Mehrfachheiten. Für 3.672 exakte Parameterkombinationen ergaben zwei Positionen: `selected` 3.672 eindeutige Fälle; erste vier und erste fünf Reflexionen jeweils 3.456 eindeutige und 216 zweideutige Fälle. Die fünfte Reflexion beseitigt die 216 Fälle nicht.

Ein explizites Paar für die zwei letzten Modi ist \((L,x,p,k)=(8,4,3,1)\) und \((8/3,4/3,1,3)\) bei derselben gerichteten Bewegung \(\delta=1/2\). Nach je frei wählbarem Zeitnullpunkt passen die ersten fünf Zeiten an beiden Positionen zusammen. Bei einer **dritten** Position nach \(\delta/2\) unterscheiden sich die relativierten ersten vier Zeiten: \((0,3/2,8,19/2)\) gegenüber \((0,1/2,8,17/2)\).

Der allgemeine Dreipunktbeweis nutzt nur die sortierten ersten vier Reflexionen \(a_h\leq b_h<c_h\leq d_h\) an jeder Position \(p+h\). Innerhalb des 1D-Zwei-Spiegel-Modells sind die ersten zwei die einfachen Reflexionen und die nächsten zwei die doppelten. Setze \(P=c_h+d_h-a_h-b_h=2kL\), \(U(h)=b_h-a_h=|u-2kh|\) mit \(u=2k(L-x-p)\) sowie \(V(h)=d_h-c_h=|v-2kh|\) mit \(v=2k(x-p)\). Bei den gerichteten Positionen \(h=0,\delta/2,\delta\) gilt

\[
U(0)^2-2U(\delta/2)^2+U(\delta)^2=2k^2\delta^2.
\]

Da \(k>0\), ist \(k\) eindeutig. Die **Vorzeichen** von \(u\) und \(v\) folgen aus ihren quadrierten Endwerten, zum Beispiel \(u=[U(0)^2-U(\delta)^2+4k^2\delta^2]/(4k\delta)\). Anschließend sind \(L=P/(2k)\), \(x=(P-u+v)/(4k)\) und \(p=(P-u-v)/(4k)\) eindeutig relativ zum linken Spiegel. Die eigenständige [`drei_positionen.py`](drei_positionen.py) rechnet diese Formeln mit einer anderen Vorwärtssimulation für alle 3.672 Parametertupel nach. Beide Skripte wurden unter Windows und WSL ausgeführt. Dies ist ein Satz über **vollständige, exakt aufgelöste** erste vier Echos, konstantes \(k\), ortsfeste Quelle und Spiegel sowie bekannte gerichtete Verschiebung; er beweist keine Rekonstruktion bei beliebiger Pfadfolge.

### Erste Grenze mit Messfehlern

[`unscharfe_echos.py`](unscharfe_echos.py) behandelt einen eng begrenzten nächsten Schritt. Hat **jeder** Zeitstempel einen bekannten Fehlerbetrag von höchstens \(\varepsilon\), dann liegt ein beobachteter Abstand \(U_h\) gegenüber dem wahren Abstand höchstens \(2\varepsilon\) daneben, sofern die Sortierung zertifiziert ist. Durch Einsetzen der unteren und oberen Abstandsgrenzen in die zweite Differenz erhält man ein **Intervall für \(k^2\)**. Für den synthetischen Fall \((8,4,3,1)\) und \(\varepsilon=1/100\) liefert die konkrete Störprobe konservativ \([1599/4000,27211/20000]\); der wahre Wert \(k^2=1\) liegt darin. Das ist keine eindeutige Parameterschätzung und kein statistisches Konfidenzintervall: Die Fehlerschranke ist angenommen, nicht aus Sensordaten gelernt.

Ein fehlendes Echo oder eine zusammengefallene Mehrfachheit verletzt den Vier-Echo-Vertrag und wird von den exakten Prüfern abgelehnt. Ein Detektor, der zeitgleiche Reflexionen zu einem einzigen Ereignis verschmilzt, müsste die Vielfachheit anders belegen; beliebiger Ausfall und unbekannte Echozuordnung sind weiterhin offen. Eine nächste belastbare praktische Probe benötigt daher Sensorauflösung, Fehler- und Verlustmodell sowie eine vorab definierte Regel für mehrdeutige Kandidaten.

## Ausführbare Gegenprobe

Aus dem Repository-Stamm ausführen: `python -B mathematikraum/echo-ohne-original/gegenprobe.py`, `python -B mathematikraum/echo-ohne-original/vier_beobachter.py`, `python -B mathematikraum/echo-ohne-original/uhren_und_wege.py`, `python -B mathematikraum/echo-ohne-original/echo_ohne_direktweg.py`, `python -B mathematikraum/echo-ohne-original/unbekannte_raumlaenge.py`, `python -B mathematikraum/echo-ohne-original/spiegelversatz.py`, `python -B mathematikraum/echo-ohne-original/beobachterbewegung.py`, `python -B mathematikraum/echo-ohne-original/echo_ohne_pfadnamen.py`, `python -B mathematikraum/echo-ohne-original/drei_positionen.py` und `python -B mathematikraum/echo-ohne-original/unscharfe_echos.py`. Alle zehn Skripte rechnen offline. Die Mehrdeutigkeiten und Invarianten folgen aus den Gleichungen; die endlichen Skripte illustrieren und prüfen die deklarierten Fälle.

**Nächster unterscheidender Schritt für reale Daten:** Vor einer Quellbehauptung die konkreten Sensoren, ihren Übertragungsweg, Zeitbasis, Rauschen und eine alternative gemeinsame Störquelle binden. Dann eine Beziehung vorhersagen, die gemeinsamer Ursprung und unabhängige Quellen unterschiedlich erwarten. Ein Treffer wäre eine neue Beobachtung innerhalb dieser Coverage, kein Zugriff auf eine unbeobachtete „erste“ Aussendung.
