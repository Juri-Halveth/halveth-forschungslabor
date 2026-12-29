/**
 * Studio 404 | Sitzkontakt | Methodenstand 27.12.2026
 * Autor des Projekts: Juri. KI-unterstützte, eigenständige Gegenrechnung.
 * Ausführen: node branches/studio404-contact/probe.mjs
 * Optional: Pfad zu einem JSON-Array mit Weltkoordinaten als Argument.
 *
 * Berichteter Versuch bei t = 3 s: Bei Absenkung bzw. Anhebung der
 * Sitzplatte um 20 mm blieb der angezeigte Abstand bei rund null,
 * die Eindrücktiefe bei 21,595 mm. Diese Angaben stammen aus dem
 * Versuchsbericht. Die ursprüngliche Szene wurde hier nicht ausgeführt.
 *
 * Annahme der Gegenrechnung: horizontale Platte, überdeckter Prüfpunkt,
 * positive y-Achse nach oben. Der Punkt soll in den Kontaktfällen aufliegen.
 * Ein Abstand ist bei frei fliegendem Stoff zulässig. Keine Dynamikprüfung.
 * Der alte Grenzwert folgt dem berichteten lokalen Koordinatenmodell.
 * Bei realen Messdaten muss die Oberkante unabhängig aus der transformierten
 * Geometrie stammen. Die Kontrolle niemals aus dem Solverwert speisen.
 */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const toleranceMm = 0.01;
function check({clothYmm, topYmm, reportedGapMm}) {
  if (![clothYmm, topYmm, reportedGapMm].every(Number.isFinite))
    throw new TypeError('Drei endliche Messwerte in mm erforderlich');
  const gap = clothYmm - topYmm;
  const consistent = Math.abs(gap - reportedGapMm) <= toleranceMm;
  return {gap, consistent, contact: Math.abs(gap) <= toleranceMm};
}

// Rekonstruktion einer geklemmten Modellkoordinate, kein Browsermesswert.
const y = Math.fround(Math.fround(-.0475 / .13) + 3e-8) * 130;
const fixed = {clothYmm:y, reportedGapMm:y + 47.5};
for (const delta of [0, -20, 20, -7.25, 3.125]) {
  const topYmm = -47.5 + delta;
  const frozen = check({...fixed, topYmm});
  const moved = check({...fixed, topYmm, clothYmm:y + delta});
  assert.equal(frozen.consistent, delta === 0);
  assert.equal(frozen.contact, delta === 0);
  assert.ok(moved.consistent && moved.contact);
  console.log({delta, frozen, moved});
}
assert.throws(() => check({}), TypeError);
console.log('Modellkontrollen bestanden. Keine Freigabe der Sitzprobe.');
if (process.argv[2]) {
  const samples = JSON.parse(readFileSync(process.argv[2], 'utf8'));
  if (!Array.isArray(samples) || !samples.length) throw Error('Messreihe fehlt');
  for (const [i, sample] of samples.entries()) {
    const result = check(sample);
    console.log(i, result);
    if (!result.consistent || !result.contact) process.exitCode = 1;
  }
}
