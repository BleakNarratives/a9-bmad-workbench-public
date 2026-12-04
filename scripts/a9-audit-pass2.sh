#!/usr/bin/env bash
# a9-audit-pass2.sh — entry point for the A9 report. Kept because this is the name you type.
#
# The logic lives in a9_report.py next to this file: one JSON document, not terminal scrollback.
# Copy BOTH files to the device (or paste a9_report.py's contents and save it beside this one).
#
#   bash a9-audit-pass2.sh                 # writes ~/a9-report.json and prints it
#   bash a9-audit-pass2.sh --no-scan       # fast: workbench git, databases, DDL, phantoms
#   bash a9-audit-pass2.sh --db-limit 50   # fewer databases described
#   bash a9-audit-pass2.sh --help
#
# stdout is the JSON and nothing else, so `bash a9-audit-pass2.sh > a9-report.json` is exact.
set -euo pipefail

here=$(cd -- "$(dirname -- "$0")" && pwd)
exec python3 "$here/a9_report.py" "$@"
