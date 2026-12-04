/**
 * The Explorer's arrival motion — the one curve the whole surface uses.
 *
 * A damped harmonic oscillator at stiffness 220, damping 26, mass 1: zeta = 0.877, so it arrives
 * instead of bouncing. It is the same spring the Meboard landing page runs, which is the point —
 * the products are one hand, and this is the hand.
 *
 * Two rules matter more than the numbers.
 *
 *   1. Motion is chrome only. Inventory rows, coverage labels, counts, digests and conflict state
 *      never animate. AD-10 requires every evidence label to be *rendered*, and an element that is
 *      mid-transition, mid-stagger or waiting out a delay is not rendered — it is absent at the
 *      exact moment the operator is reading. Panels and sheets may arrive; facts appear.
 *   2. Nothing runs on its own. No loops, no idle drift, no breathing badge, no pulse on `stale`.
 *      A surface that moves while you read is a surface that is lying about being stable.
 *
 * This module is dependency-free ESM so it can be imported by the Vite/React bundle (AMD-1-D1)
 * without pulling the framework in, and exercised by `node --test` without a DOM.
 */

export const MOTION = Object.freeze({ stiffness: 220, damping: 26, mass: 1, beat: 100 });

/**
 * Solve the spring and sample it into a CSS `linear()` easing.
 * The returned easing overshoots by ~0.3%, which is the whole feel: it settles, it does not snap.
 */
export function springCurve({ stiffness = 220, damping = 26, mass = 1, samples = 48 } = {}) {
  const w0 = Math.sqrt(stiffness / mass);
  const zeta = damping / (2 * Math.sqrt(stiffness * mass));

  // Critically damped or over-damped: no overshoot to model, let the UA do it.
  if (!(zeta < 1)) return { easing: 'ease-out', duration: 420, zeta: 1, stops: 0, peak: 1 };

  const wd = w0 * Math.sqrt(1 - zeta * zeta);
  const at = (t) => 1 - Math.exp(-zeta * w0 * t) *
    (Math.cos(wd * t) + (zeta * w0 / wd) * Math.sin(wd * t));

  let settle = 0.4;
  for (let t = 0; t < 2; t += 0.005) if (Math.abs(1 - at(t)) > 0.0015) settle = t;

  const duration = Math.round((settle + 0.06) * 1000);
  const span = duration / 1000;
  const stops = [];
  for (let i = 0; i <= samples; i++) stops.push(+at((span * i) / samples).toFixed(4));
  stops[0] = 0;

  return {
    easing: `linear(${stops.join(', ')})`,
    duration,
    zeta: +zeta.toFixed(4),
    stops: stops.length,
    peak: Math.max(...stops)
  };
}

const CURVE = springCurve(MOTION);

/** CSS custom properties, so a plain stylesheet can use the same curve as the JS animations. */
export function springVars({ easing = CURVE.easing, duration = CURVE.duration } = {}) {
  return { '--explorer-spring': easing, '--explorer-spring-dur': `${duration}ms` };
}

const prefersReduced = () =>
  typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;

/**
 * Animate one chrome element into place. Returns the Animation, or null when motion is off.
 * `from` is a transform: use `translateY(-100%)` for a panel that drops, `translateX(-100%)` for a
 * drawer that slides. `fill: 'backwards'` and never `'both'` — an arrival must not leave a fill
 * holding its last frame, or the element keeps a transform it never asked for.
 */
export function arrive(el, { from = 'translateY(-100%)', to = 'none', delay = 0, duration, fill = 'backwards' } = {}) {
  if (!el || prefersReduced()) return null;
  if (el.getAnimations) el.getAnimations().forEach((a) => a.cancel());
  return el.animate(
    [{ opacity: 0, transform: from }, { opacity: 1, transform: to }],
    { duration: duration ?? CURVE.duration, easing: CURVE.easing, fill, delay }
  );
}

/** The second, quieter beat: a label behind the loud element, `beat` milliseconds later. */
export function arriveAfter(el, options = {}) {
  return arrive(el, { ...options, delay: (options.delay ?? 0) + MOTION.beat });
}

export default MOTION;
