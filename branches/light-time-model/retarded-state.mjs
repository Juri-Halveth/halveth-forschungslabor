// SPDX-License-Identifier: MIT
// Flat 1D spacetime, stationary observer at x=0, inertial source.
// SI coordinates share one reference frame. No inference of distance from brightness.
import core from './core.cjs';

const C = 299792458;
export function retardedState(params) {
  const keys = ['observedSeconds', 'positionNowMeters', 'velocityMps'];
  if (!params || typeof params !== 'object' || Array.isArray(params)
      || Object.keys(params).length !== keys.length
      || !keys.every(key => Object.hasOwn(params, key) && Number.isFinite(params[key]))) {
    throw new TypeError('Expected observedSeconds, positionNowMeters, velocityMps as finite numbers');
  }
  const {observedSeconds: t, positionNowMeters: x, velocityMps: v} = params;
  if (Math.abs(v) >= C) throw new RangeError('Source speed must be below c');
  // Delay d solves c*d = |x - v*d|. For |v| < c the emission
  // position has the same sign as x, including the coincident case.
  const positionMeters = x / (1 + Math.sign(x) * v / C);
  if (!Number.isFinite(positionMeters)) throw new RangeError('Position overflow');
  const delaySeconds = core.vacuumTransit(Math.abs(positionMeters));
  const emittedSeconds = t - delaySeconds;
  if (!Number.isFinite(emittedSeconds) || (x !== 0 && emittedSeconds === t)) {
    throw new RangeError('Emission time not resolvable in this frame');
  }
  return Object.freeze({emittedSeconds, positionMeters, delaySeconds});
}
