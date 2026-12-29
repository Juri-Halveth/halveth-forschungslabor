# Studio 404 · Gegenprobe für den Sitzkontakt

Die ausführbare Probe vergleicht eine gemeldete Kontaktlücke mit dem Abstand aus unabhängig angegebenen Weltkoordinaten einer horizontalen Platte und eines Stoffpunkts.

Mit `node branches/studio404-contact/probe.mjs` laufen die enthaltenen Modellkontrollen. Ein optionaler Pfad nimmt ein JSON-Array mit clothYmm, topYmm und reportedGapMm an. Abweichender Abstand oder fehlender Kontakt erzeugen Exitcode 1. Alle Werte sind Millimeter.

Die ursprüngliche Szene wird dabei nicht ausgeführt. Die verschobene Platte wird als Gegenprobe zur eingefrorenen Modellkoordinate verwendet. Das Ergebnis ist keine Freigabe des Sitzversuchs und keine vollständige Kontaktdynamikprüfung.
