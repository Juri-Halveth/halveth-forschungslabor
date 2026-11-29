import test from 'node:test';
import assert from 'node:assert/strict';
import { applyImpulse, canonical, checksum, createGraph, createInitialState, macroProjection } from './model.js';
import { evaluateMacroPrediction, predictMacro, predictionControlAudit } from './prediction-audit.js';

test('the prediction is fixed before three distinct synthetic observation outcomes', () => {
  const before = createInitialState(1);
  const original = canonical(before);
  const audit = predictionControlAudit(before, 'A000');
  assert.equal(audit.pending.status, 'UNKNOWN_NO_OBSERVATION');
  assert.equal(audit.matching.status, 'MATCH_IN_MODEL_CONTROL');
  assert.equal(audit.differing.status, 'MISMATCH_IN_MODEL_CONTROL');
  assert.equal(audit.pending.predictionFingerprint, audit.matching.predictionFingerprint);
  assert.equal(audit.matching.predictionFingerprint, audit.differing.predictionFingerprint);
  assert.equal(audit.candidateUnchanged, true);
  assert.equal(canonical(before), original);
  assert.equal(audit.claimCeiling, 'SYNTHETIC_MODEL_CONTROL_ONLY');
});

test('the evaluation rejects a changed prediction and an invalid observation', () => {
  const prediction = predictMacro(createInitialState(1), 'A000');
  assert.throws(() => evaluateMacroPrediction({ ...prediction, expected: { ...prediction.expected, totalSignal: -1 } }), /mismatch/);
  assert.throws(() => evaluateMacroPrediction(prediction, { schema: 'unknown', agents: [] }), /Expected one Genesis state/);
  assert.throws(() => predictMacro(createInitialState(1), 'A999'), /outside the model/);
});

test('a self-rehashed copy cannot replace the original prediction', () => {
  const before = createInitialState(1);
  const original = predictMacro(before, 'A000');
  const observedState = structuredClone(applyImpulse(before, createGraph(), 'A000', 1).state);
  observedState.agents[0].signal -= 1;
  const adjusted = { ...original, expected: macroProjection(observedState) };
  const { fingerprint: ignored, ...fields } = adjusted;
  adjusted.fingerprint = checksum(fields);

  assert.equal(evaluateMacroPrediction(original, observedState).status, 'MISMATCH_IN_MODEL_CONTROL');
  assert.equal(canonical(adjusted.expected), canonical(macroProjection(observedState)));
  assert.notEqual(adjusted.fingerprint, original.fingerprint);
  assert.throws(() => evaluateMacroPrediction(adjusted, observedState), /original prediction/);
  assert.throws(() => evaluateMacroPrediction(adjusted, observedState, original), /original prediction/);
});

test('a candidate with conflicting property and descriptor views cannot change the evaluated prediction', () => {
  const before = createInitialState(1);
  const original = predictMacro(before, 'A000');
  const observedState = structuredClone(applyImpulse(before, createGraph(), 'A000', 1).state);
  observedState.agents[0].signal -= 1;
  const changedExpected = macroProjection(observedState);
  const { fingerprint: ignored, ...fields } = original;
  const changedFingerprint = checksum({ ...fields, expected: changedExpected });
  const conflicting = new Proxy({ ...original }, {
    get(target, key, receiver) {
      if (key === 'expected') return changedExpected;
      if (key === 'fingerprint') return changedFingerprint;
      return Reflect.get(target, key, receiver);
    }
  });

  assert.equal(evaluateMacroPrediction(original, observedState).status, 'MISMATCH_IN_MODEL_CONTROL');
  assert.equal(evaluateMacroPrediction(conflicting, observedState, original).status, 'MISMATCH_IN_MODEL_CONTROL');

  const getterCandidate = { ...original };
  Object.defineProperty(getterCandidate, 'expected', { enumerable: true, get: () => changedExpected });
  assert.throws(() => evaluateMacroPrediction(getterCandidate, observedState, original), /accessors are unsupported/);
});

test('serialized predictions need the separately retained original', () => {
  const original = predictMacro(createInitialState(1), 'A000');
  const imported = JSON.parse(canonical(original));
  assert.throws(() => evaluateMacroPrediction(imported), /original prediction/);
  assert.equal(evaluateMacroPrediction(imported, null, original).status, 'UNKNOWN_NO_OBSERVATION');
});
