# explorer/

Source for the Explorer surface described by AMD-1. Nothing here is served until `explorer/dist/`
exists (D-9), and no UI ships until T-AMD1-2/-3/-4 pass against a bound store (D-10). The read API
it will consume lives in `adapters/read_api/`.

## src/motion/spring.js

The one arrival curve for the whole surface: a damped spring at stiffness 220, damping 26, mass 1
(zeta = 0.877), sampled into a CSS `linear()` easing. The same spring the Meboard landing page
runs.

Two rules, and they are the reason this lives here rather than in the document tool:

- **Chrome only.** Inventory rows, coverage labels, counts, digests and conflict state never
  animate. AD-10 requires every evidence label to be rendered, and an element waiting out a delay
  or mid-stagger is not rendered at the moment it is being read.
- **Nothing runs on its own.** No loops, no idle drift, no pulse on a `stale` badge.

`node --test explorer/src/motion/spring.test.mjs` covers the curve (8 tests);
`scripts/test-motion.sh` runs that and the parity pin together. FolioLite carries an inlined copy of the same
math because it is a single file with no build step; this module is the canonical one.
