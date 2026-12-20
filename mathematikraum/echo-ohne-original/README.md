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

## Ausführbare Gegenprobe

Aus dem Repository-Stamm: `python -B mathematikraum/echo-ohne-original/gegenprobe.py`. Das Skript berechnet die Kandidaten, die redundante und die trennende dritte Beobachtung, den Widerspruchsfall und den Formvergleich ohne Original als Eingabe mit ganzzahliger Arithmetik. Die unendliche Mehrdeutigkeit und der Rangschluss stehen als Beweis oben; die endliche Enumeration illustriert sie innerhalb der genannten Nichtnegativitätsgrenze.

**Nächster unterscheidender Schritt für reale Daten:** Vor einer Quellbehauptung die konkreten Sensoren, ihren Übertragungsweg, Zeitbasis, Rauschen und eine alternative gemeinsame Störquelle binden. Dann eine Beziehung vorhersagen, die gemeinsamer Ursprung und unabhängige Quellen unterschiedlich erwarten. Ein Treffer wäre eine neue Beobachtung innerhalb dieser Coverage, kein Zugriff auf eine unbeobachtete „erste“ Aussendung.
