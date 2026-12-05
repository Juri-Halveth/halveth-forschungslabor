// Standalone scripts keep the experiment available from a local file.
(() => {
  "use strict";
  const VERSION = "1.0.0";
  const specs = {
    "ring-identity-nine": {
      title: "Identität und neunfacher Wert",
      rule: "Für x = 0,…,n−1 vergleiche x mod n mit 9x mod n.",
      question: "Stimmen beide Abbildungen auf jeder Restklasse überein?",
      scope: "Alle Restklassen des gewählten Moduls n, mit den angegebenen Rechenregeln.",
      inputs: [["modulus", "Modulus n", 2, 256, 16]]
    },
    "affine-pair": {
      title: "Zwei eigene affine Regeln",
      rule: "Für x = 0,…,n−1 vergleiche (ax+b) mod n mit (cx+d) mod n. Jeder Rest liegt zwischen 0 und n−1.",
      question: "Erzeugen die beiden Regeln bei jeder Eingabe denselben Rest?",
      scope: "Alle Restklassen des gewählten Moduls n, für dieses konkrete Paar affiner Regeln.",
      inputs: [["modulus", "Modulus n", 2, 256, 16], ["a", "Faktor a", -1000, 1000, 1],
        ["b", "Summand b", -1000, 1000, 0], ["c", "Faktor c", -1000, 1000, 9], ["d", "Summand d", -1000, 1000, 0]]
    },
    "collatz-prefix": {
      title: "Collatz-Bahn und erster Abstieg",
      rule: "Starte bei s. Halbiere gerade Werte, ersetze ungerade Werte durch 3x+1. Stoppe bei 1 oder nach k Schritten.",
      question: "Wann fällt die Bahn erstmals unter den Startwert? Erreicht sie innerhalb des Budgets die 1?",
      scope: "Eine positive Startzahl und höchstens k Schritte der gewöhnlichen Collatz-Regel. Eine allgemeine Aussage über alle Startzahlen bleibt offen.",
      inputs: [["start", "Startwert s", 1, 1000000, 27], ["steps", "Schrittbudget k", 0, 1000, 120]]
    }
  };
  function prepare(modelId, input) {
    if (!Object.hasOwn(specs, modelId)) throw Error("Unbekannte Gegenprobe.");
    const spec = specs[modelId];
    if (!input || typeof input !== "object" || Array.isArray(input) ||
        Object.keys(input).length !== spec.inputs.length) throw Error("Die Parameter passen nicht zur Gegenprobe.");
    const parameters = {};
    for (const [key, label, min, max] of spec.inputs) {
      const value = input[key];
      if (!Object.hasOwn(input, key) || !Number.isSafeInteger(value) || value < min || value > max) {
        throw Error(label + " muss eine ganze Zahl zwischen " + min + " und " + max + " sein.");
      }
      parameters[key] = value === 0 ? 0 : value;
    }
    return {modelId, modelVersion: VERSION, parameters, rule: spec.rule, question: spec.question, scope: spec.scope};
  }
  function compareMaps(p) {
    const {modulus, a, b, c, d} = p;
    const mod = x => ((x % modulus) + modulus) % modulus;
    const rows = [];
    for (let x = 0; x < modulus; x++) {
      rows.push({x, left: mod(a * x + b), right: mod(c * x + d)});
    }
    const different = rows.filter(row => row.left !== row.right);
    return {
      observations: {rows, checked: rows.length, equal: rows.length - different.length,
        different: different.length, firstDifference: different[0] || null},
      outcome: different.length ? "DISTINCT_ON_DOMAIN" : "EQUAL_ON_DOMAIN"
    };
  }
  function collatz({start, steps}) {
    const initial = BigInt(start);
    let value = initial;
    let peak = value;
    let firstBelowStart = null;
    const trajectory = [value.toString()];
    while (value !== 1n && trajectory.length <= steps) {
      value = value % 2n === 0n ? value / 2n : 3n * value + 1n;
      if (value > peak) peak = value;
      if (firstBelowStart === null && value < initial) {
        firstBelowStart = {step: trajectory.length, value: value.toString()};
      }
      trajectory.push(value.toString());
    }
    return {
      observations: {trajectory, stepsTaken: trajectory.length - 1, peak: peak.toString(), firstBelowStart},
      outcome: value === 1n ? "REACHED_ONE" : "BUDGET_EXHAUSTED"
    };
  }
  function run(modelId, input) {
    const {modelVersion, parameters, scope} = prepare(modelId, input);
    let computation;
    if (modelId === "collatz-prefix") computation = collatz(parameters);
    else if (modelId === "affine-pair") computation = compareMaps(parameters);
    else computation = compareMaps({modulus: parameters.modulus, a: 1, b: 0, c: 9, d: 0});
    return {modelId, modelVersion, parameters, ...computation, scope};
  }
  const api = {version: VERSION, specs, prepare, run};
  globalThis.MathCompareModels = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})();
