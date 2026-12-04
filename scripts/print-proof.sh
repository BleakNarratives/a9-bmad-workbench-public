#!/usr/bin/env bash
# Render FolioLite headlessly and assert the PDF: US Letter, expected page count, dark bleed.
#
# This needs a real browser to lay the page out — no Node-only shim can prove what Chromium will
# print. If no Chrome/Chromium is present the check exits 2 and says so; it never passes by default.
#
#   ./scripts/print-proof.sh                 # one sheet, dark artifact
#   ./scripts/print-proof.sh --pages 2       # a two-page document
#   CHROME=/path/to/chrome ./scripts/print-proof.sh
set -uo pipefail
cd "$(dirname "$0")/.."

CHROME="${CHROME:-}"
if [ -z "$CHROME" ]; then
  for candidate in chromium chromium-browser google-chrome google-chrome-stable chrome; do
    if command -v "$candidate" >/dev/null 2>&1; then CHROME="$(command -v "$candidate")"; break; fi
  done
fi
if [ -z "$CHROME" ]; then
  echo "print-proof: no Chrome/Chromium found — set CHROME=/path/to/chrome." >&2
  echo "print-proof: not run (a print check without a print engine would be a lie)." >&2
  exit 2
fi

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

# `?dark=1` is the tool's own dark state; 300 dpi keeps the text path vector, which is what the
# assertion reads.
"$CHROME" --headless=new --disable-gpu --no-sandbox --hide-scrollbars \
  --no-pdf-header-footer --print-to-pdf="$tmp/sheet.pdf" --virtual-time-budget=5000 \
  "file://$PWD/tools/foliolite/index.html?dark=1" >"$tmp/chrome.log" 2>&1
status=$?
if [ $status -ne 0 ] || [ ! -s "$tmp/sheet.pdf" ]; then
  echo "print-proof: Chrome did not produce a PDF (exit $status)." >&2
  tail -n 5 "$tmp/chrome.log" >&2
  exit 2
fi

node scripts/print-proof.mjs "$tmp/sheet.pdf" "$@"
