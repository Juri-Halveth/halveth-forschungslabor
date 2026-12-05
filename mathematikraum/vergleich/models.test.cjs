const test = require("node:test");
const assert = require("node:assert/strict");
const {prepare, run} = require("./models.js");

test("Alle Restklassen jedes unterstützten Moduls gegen die Teilbarkeitsbedingung", () => {
  for (let modulus = 2; modulus <= 256; modulus++) {
    const r = run("ring-identity-nine", {modulus});
    assert.equal(r.observations.checked, modulus);
    for (const row of r.observations.rows) {
      assert.equal(row.left === row.right, (8 * row.x) % modulus === 0);
    }
    assert.equal(r.outcome === "EQUAL_ON_DOMAIN", 8 % modulus === 0);
    assert.deepEqual(r.observations.firstDifference, r.observations.rows.find(row => row.left !== row.right) || null);
  }
});

test("Affine Regeln erlauben negative Koeffizienten und abweichende Konstanten", () => {
  const p = {modulus: 7, a: -1, b: -2, c: 6, d: 5};
  assert.equal(run("affine-pair", p).outcome, "EQUAL_ON_DOMAIN");
  assert.deepEqual(run("affine-pair", {...p, d: 0}).observations.firstDifference, {x: 0, left: 5, right: 0});
});

test("Collatz 27 unterscheidet Abstieg, Ziel, vollständige Bahn und Schrittbudget", () => {
  const compute = steps => run("collatz-prefix", {start: 27, steps});
  assert.equal(compute(95).observations.firstBelowStart, null);
  assert.deepEqual(compute(96).observations.firstBelowStart, {step: 96, value: "23"});
  assert.equal(compute(110).outcome, "BUDGET_EXHAUSTED");
  const reached = compute(111);
  assert.equal(reached.outcome, "REACHED_ONE");
  assert.equal(reached.observations.trajectory.length, 112);
  assert.equal(reached.observations.peak, "9232");
  assert.equal(reached.observations.trajectory.at(-1), "1");
  assert.equal(run("collatz-prefix", {start: 1, steps: 0}).outcome, "REACHED_ONE");
  assert.equal(compute(0).observations.stepsTaken, 0);
});

test("Nur vereinbarte Modelle und vollständige ganzzahlige Parameter", () => {
  for (const modulus of [0, 1, 257, 3.5, NaN, "8", undefined]) {
    assert.throws(() => run("ring-identity-nine", {modulus}));
  }
  assert.throws(() => prepare("ring-identity-nine", {modulus: 8, other: 1}));
  assert.throws(() => prepare("constructor", {}));
  assert.throws(() => prepare("collatz-prefix", {steps: 10, start: -1}));
});
