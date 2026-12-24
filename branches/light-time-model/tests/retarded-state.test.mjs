// SPDX-License-Identifier: MIT
import test from 'node:test';
import assert from 'node:assert/strict';
import {retardedState} from '../retarded-state.mjs';

const c = 299792458;
const observe = (x, v, t = 10) => retardedState({
  observedSeconds: t, positionNowMeters: x, velocityMps: v
});
test('static and coincident sources', () => {
  assert.deepEqual(observe(2*c, 0), {emittedSeconds: 8, positionMeters: 2*c, delaySeconds: 2});
  assert.equal(observe(0, c/2).delaySeconds, 0);
});
test('the retarded state lies on both the source worldline and past light cone', () => {
  for (const x of [-3*c, 3*c]) {
    for (const v of [-c/2, c/2]) {
      const r = observe(x, v);
      assert.equal(r.positionMeters, x - v*r.delaySeconds);
      assert.equal(Math.abs(r.positionMeters), c*(10-r.emittedSeconds));
    }
  }
});
test('observing the emission event alone does not determine the current position', () => {
  assert.deepEqual(observe(2*c, 0), observe(3*c, c/2));
  assert.deepEqual(observe(2*c, 0), observe(c, -c/2));
  assert.equal(observe(-c, 0).delaySeconds, observe(c, 0).delaySeconds);
});
test('rejects invalid speed, malformed input, overflow and lost precision', () => {
  for (const v of [c, -c, Infinity, NaN, '0']) assert.throws(() => observe(c, v));
  assert.throws(() => retardedState({}));
  assert.throws(() => observe(Number.MAX_VALUE, -c/2), RangeError);
  assert.throws(() => observe(1, 0, 1e30), RangeError);
});
