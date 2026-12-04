/**
 * Pins the spring inlined in tools/foliolite/index.html to the canonical module.
 *
 * FolioLite is a single file with no build step, so it cannot import
 * explorer/src/motion/spring.js and carries a copy of that math instead. A copy is a promise to
 * drift, so this test extracts the inline function, runs it, and fails if it disagrees with the
 * module for any parameter set. Neither file is the source of truth on its own: the module is
 * canonical, and this is what stops the copy from lying about it.
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

import { springCurve as canonical } from '../../explorer/src/motion/spring.js';

const here = dirname(fileURLToPath(import.meta.url));
const HTML_PATH = join(here, 'index.html');
const html = readFileSync(HTML_PATH, 'utf8');

function extractFunction(source, name) {
  const start = source.indexOf(`function ${name}(`);
  if (start < 0) {
    throw new Error(
      `tools/foliolite/index.html no longer defines ${name}() — the inlined spring is gone, ` +
      'so the parity pin has nothing to hold.'
    );
  }
  // Skip the parameter list first: it carries its own braces (`{ stiffness = 220 } = {}`), and a
  // naive brace scan stops at the end of the destructuring instead of the end of the function.
  let i = source.indexOf('(', start);
  let paren = 0;
  for (; i < source.length; i++) {
    if (source[i] === '(') paren++;
    else if (source[i] === ')' && --paren === 0) break;
  }
  const open = source.indexOf('{', i);
  let depth = 0;
  for (let j = open; j < source.length; j++) {
    const c = source[j];
    if (c === '{') depth++;
    else if (c === '}' && --depth === 0) return source.slice(start, j + 1);
  }
  throw new Error(`unbalanced braces while reading ${name}() out of index.html`);
}

const inline = new Function(`return (${extractFunction(html, 'springCurve')})`)();

// The inlined copy is a fixture for the one spring FolioLite uses, not a general solver: it drops
// the module's critical-damping fallback because it is only ever called with 220/26. So parity is
// pinned across the under-damped region, which is the only region both implementations claim.
// The module's own tests still pin its overdamped fallback.
const CASES = [
  ['defaults', {}],
  ['beats', { stiffness: 400, damping: 34 }],
  ['hint', { stiffness: 120, damping: 20 }],
  ['few samples', { samples: 12 }]
];

test('the inlined spring is still installed and used', () => {
  assert.match(html, /const SPRING = springCurve\(\);/, 'index.html no longer calls springCurve()');
  assert.match(html, /--spring-dur/, 'index.html no longer publishes --spring-dur');
});

for (const [label, params] of CASES) {
  test(`inline spring matches the module: ${label}`, () => {
    const mine = inline(params);
    const theirs = canonical(params);
    assert.equal(
      mine.easing, theirs.easing,
      `easing drifted for ${label}: foliolite has ${mine.easing.slice(0, 80)}…, ` +
      `explorer/src/motion/spring.js has ${theirs.easing.slice(0, 80)}…`
    );
    assert.equal(
      mine.duration, theirs.duration,
      `duration drifted for ${label}: ${mine.duration}ms inline vs ${theirs.duration}ms canonical`
    );
  });
}

test('the inlined copy is not a stale snapshot of a different spring', () => {
  const { easing, duration } = inline({});
  assert.match(easing, /^linear\(0, /);
  assert.ok(duration >= 500 && duration <= 700, `${duration}ms does not look like 220/26`);
});
