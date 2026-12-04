#!/usr/bin/env node
/**
 * Assert a FolioLite PDF is still the artifact it is supposed to be.
 *
 * The print path used to be verified by hand: render, open the PDF, squint, write "verified" in a
 * decision. That is not a check — it is a memory. This reads the PDF the browser actually produced
 * and fails on the three things that have broken it before:
 *
 *   - page size    must be US Letter, 612 x 792 pt, with no margin box shrinking the sheet
 *   - page count   must match the expected number of sheets
 *   - dark bleed   a full-page fill of #0b0e14, so a white gutter or a dropped background is a
 *                  failure rather than a "looks fine to me"
 *
 * No dependencies. Chrome writes PDFs as Flate-compressed content streams; zlib is built in.
 *
 * Usage: node scripts/print-proof.mjs <file.pdf> [--pages N]
 * Exit:  0 pass, 1 assertion failed, 2 the PDF could not be read at all.
 */
import { readFileSync } from 'node:fs';
import { inflateSync } from 'node:zlib';

const LETTER = { w: 612, h: 792 };          // 8.5 x 11 in at 72 pt/in
const SHEET = { w: 816, h: 1056 };          // the authored sheet, in CSS px
const DARK = [0.0431, 0.0549, 0.0784];      // #0b0e14 as Chromium writes it
const COLOR_TOLERANCE = 0.012;

const args = process.argv.slice(2);
const path = args.find(a => !a.startsWith('--'));
const pagesFlag = args.indexOf('--pages');
const expectedPages = pagesFlag === -1 ? 1 : Number(args[pagesFlag + 1]);

if (!path || !Number.isInteger(expectedPages) || expectedPages < 1) {
  console.error('usage: node scripts/print-proof.mjs <file.pdf> [--pages N]');
  process.exit(2);
}

let raw;
try {
  raw = readFileSync(path);
} catch (err) {
  console.error(`print-proof: cannot read ${path}: ${err.message}`);
  process.exit(2);
}
const text = raw.toString('latin1');

// --- page structure -------------------------------------------------------------------------
// `/Type /Page` with a word boundary, so `/Type /Pages` is not counted as a page.
const pageCount = (text.match(/\/Type\s*\/Page(?![s])/g) || []).length;

const boxes = [...text.matchAll(/\/MediaBox\s*\[\s*([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s*\]/g)]
  .map(m => m.slice(1, 5).map(Number));

if (!pageCount || !boxes.length) {
  console.error('print-proof: no pages or no /MediaBox — this is not a page-description PDF.');
  process.exit(2);
}

const failures = [];
const near = (a, b, tol = 0.01) => Math.abs(a - b) <= tol;

for (const [i, box] of boxes.entries()) {
  const w = box[2] - box[0];
  const h = box[3] - box[1];
  if (!near(w, LETTER.w) || !near(h, LETTER.h)) {
    failures.push(`page ${i + 1}: MediaBox ${w} x ${h} pt, expected ${LETTER.w} x ${LETTER.h} (US Letter)`);
  }
}
if (pageCount !== expectedPages) {
  failures.push(`${pageCount} page${pageCount === 1 ? '' : 's'} in the PDF, expected ${expectedPages}`);
}

// --- dark bleed -----------------------------------------------------------------------------
// Content streams are Flate-compressed; walk every stream that inflates and collect filled
// rectangles with the colour in force when they were painted.
const streams = [...text.matchAll(/stream\r?\n([\s\S]*?)\r?\nendstream/g)].map(m => m[1]);
let content = '';
for (const stream of streams) {
  try {
    content += inflateSync(Buffer.from(stream, 'latin1')).toString('latin1') + '\n';
  } catch {
    // Images and other filters are not content streams; skipping them is correct.
  }
}

const fills = [];
{
  const tokens = content.split(/\s+/);
  let color = null;
  for (let i = 0; i < tokens.length; i++) {
    if (tokens[i] === 'rg') {
      color = [Number(tokens[i - 3]), Number(tokens[i - 2]), Number(tokens[i - 1])];
    } else if (tokens[i] === 're') {
      const rect = [Number(tokens[i - 4]), Number(tokens[i - 3]), Number(tokens[i - 2]), Number(tokens[i - 1])];
      // The rectangle is filled if `f` follows before the next path construction operator.
      let j = i + 1;
      while (j < tokens.length && !['f', 're', 'S', 'n'].includes(tokens[j])) j++;
      if (tokens[j] === 'f' && color && rect.every(Number.isFinite)) fills.push({ color, rect });
    }
  }
}

const isDark = c => near(c[0], DARK[0], COLOR_TOLERANCE) && near(c[1], DARK[1], COLOR_TOLERANCE)
  && near(c[2], DARK[2], COLOR_TOLERANCE);
const fullPage = r => r[2] * r[3] >= SHEET.w * SHEET.h * 0.999;

const darkPages = new Set();
for (const { color, rect } of fills) {
  if (isDark(color) && fullPage(rect) && near(rect[2], SHEET.w, 1) && near(rect[3], SHEET.h, 1)) {
    darkPages.add(`${rect[2]}x${rect[3]}`);
  }
}
if (!darkPages.size) {
  const biggest = fills.filter(f => isDark(f.color)).sort((a, b) => b.rect[2] * b.rect[3] - a.rect[2] * a.rect[3])[0];
  const raster = /\/Subtype\s*\/Image/.test(text);
  failures.push(
    'no full-page #0b0e14 fill: the dark bleed is missing or does not cover the sheet' +
    (biggest ? ` (largest dark fill was ${biggest.rect[2]} x ${biggest.rect[3]})` : '') +
    (raster ? ' — the background was rasterised as an image, so the colour cannot be proven' : '')
  );
} else if (darkPages.size > 1) {
  failures.push(`the dark fill is not one rect: ${[...darkPages].join(', ')}`);
}

// --- verdict --------------------------------------------------------------------------------
if (failures.length) {
  console.error('print-proof: FAIL');
  for (const f of failures) console.error(`  - ${f}`);
  process.exit(1);
}
console.log(
  `print-proof: ${LETTER.w} x ${LETTER.h} pt, ${pageCount} page${pageCount === 1 ? '' : 's'}, ` +
  `dark bleed ${SHEET.w} x ${SHEET.h} (#0b0e14)`
);
