import test from 'node:test';
import assert from 'node:assert/strict';
import { MOTION, springCurve, springVars, arrive, arriveAfter } from './spring.js';

const curve = springCurve();

test('the curve starts at rest and ends at rest', () => {
  const nums = curve.easing.replace(/^linear\(|\)$/g, '').split(',').map(Number);
  assert.equal(nums[0], 0);
  assert.ok(Math.abs(nums[nums.length - 1] - 1) < 0.002, `last stop ${nums[nums.length - 1]}`);
});

test('it is near-critically damped, not bouncy', () => {
  // zeta 0.877: just under critical. Overshoot must exist but be negligible, or it reads as a bounce.
  assert.ok(curve.zeta > 0.8 && curve.zeta < 1, `zeta ${curve.zeta}`);
  assert.ok(curve.peak > 1, 'no overshoot at all means an ease, not a spring');
  assert.ok(curve.peak < 1.02, `overshoot ${curve.peak} is a bounce`);
});

test('it settles in roughly half a second', () => {
  assert.ok(curve.duration >= 500 && curve.duration <= 700, `${curve.duration}ms`);
});

test('the easing is a sampled linear() the browser can consume', () => {
  assert.match(curve.easing, /^linear\(0, /);
  assert.equal(curve.stops, 49);
  const body = curve.easing.replace(/^linear\(|\)$/g, '');
  assert.ok(body.split(',').every((v) => Number.isFinite(Number(v.trim()))));
});

test('a stiffer spring arrives sooner than a soft one', () => {
  const stiff = springCurve({ stiffness: 400, damping: 34 });
  const soft = springCurve({ stiffness: 120, damping: 20 });
  assert.ok(stiff.duration < soft.duration, `${stiff.duration} vs ${soft.duration}`);
});

test('an overdamped spring falls back instead of inventing an overshoot', () => {
  const heavy = springCurve({ stiffness: 100, damping: 60 });
  assert.equal(heavy.easing, 'ease-out');
  assert.equal(heavy.peak, 1);
});

test('custom properties carry the same curve to a stylesheet', () => {
  const vars = springVars();
  assert.equal(vars['--explorer-spring'], curve.easing);
  assert.equal(vars['--explorer-spring-dur'], `${curve.duration}ms`);
});

test('the motion contract keeps its two beats', () => {
  assert.equal(MOTION.beat, 100);
  assert.equal(MOTION.stiffness, 220);
  assert.equal(MOTION.damping, 26);
});

test('arrival helpers are inert without a DOM or an element', () => {
  // The module must be importable and callable under node, never throwing on a missing element.
  assert.equal(arrive(null), null);
  assert.equal(arriveAfter(undefined), null);
});
