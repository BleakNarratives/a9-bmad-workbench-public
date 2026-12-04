/**
 * Pins the spring constant in tools/foliolite/index.html to the canonical module.
 *
 * FolioLite is a single file with no build step, so it cannot import
 * explorer/src/motion/spring.js. It used to carry a copy of the solver, which is two
 * implementations of one curve and a test to keep them equal. It now carries the one string it
 * actually needs, and this test fails if that string stops being what the module computes.
 *
 * Comparing a constant to a computation is a stronger check than comparing two computations: there
 * is nothing here that can agree with itself.
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

import { springCurve } from '../../explorer/src/motion/spring.js';

const here = dirname(fileURLToPath(import.meta.url));
const html = readFileSync(join(here, 'index.html'), 'utf8');
const canonical = springCurve();

const literal = (() => {
  const match = html.match(/const SPRING = (\{[\s\S]*?\n\});/);
  if (!match) {
    throw new Error(
      'tools/foliolite/index.html no longer defines `const SPRING = {...}` — the parity pin has ' +
      'nothing to hold.'
    );
  }
  return new Function(`return (${match[1]})`)();
})();

test('the inlined spring is a constant, not a second solver', () => {
  assert.ok(!html.includes('function springCurve'), 'index.html has grown a second implementation');
  assert.ok(!html.includes('Math.sqrt(stiffness'), 'index.html is integrating the spring again');
  assert.match(html, /--spring-dur/, 'index.html no longer publishes --spring-dur');
  assert.match(html, /--spring/, 'index.html no longer publishes --spring');
});

test('the constant matches what the module computes', () => {
  assert.equal(
    literal.easing, canonical.easing,
    'the inlined easing has drifted from explorer/src/motion/spring.js'
  );
  assert.equal(
    literal.duration, canonical.duration,
    `the inlined duration is ${literal.duration}ms, the module says ${canonical.duration}ms`
  );
});

test('the constant is still the 220/26 curve and not a stale snapshot', () => {
  assert.match(literal.easing, /^linear\(0, /);
  assert.ok(literal.duration >= 500 && literal.duration <= 700, `${literal.duration}ms`);
  const stops = literal.easing.replace(/^linear\(|\)$/g, '').split(',').map(Number);
  assert.equal(stops.length, canonical.stops, 'stop count is a different sampling resolution');
  assert.ok(Math.max(...stops) > 1 && Math.max(...stops) < 1.02, 'overshoot no longer reads as a spring');
});
