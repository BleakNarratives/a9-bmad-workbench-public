#!/usr/bin/env bash
# One command for the three gates that keep FolioLite and the read API honest:
#   motion  — the spring module and the parity pin (scripts/test-motion.sh)
#   python  — the read-API contract plus the fixture rehearsal (unittest discover)
#   print   — the rendered PDF: Letter, page count, dark bleed (scripts/print-proof.sh)
#
# Exit codes: 0 all pass · 1 something failed · 2 something could not run.
# A gate that did not run is never reported as a pass: the print proof needs a local Chrome, and
# "the print gate isn't something I have to remember" only works if forgetting it shows up as not
# green rather than silently fine.
set -uo pipefail
cd "$(dirname "$0")/.."

names=(); codes=(); notes=()

stage() {
  local name="$1"; shift
  printf '\n=== %s ===\n' "$name"
  "$@"
  local status=$?
  names+=("$name"); codes+=("$status")
  case $status in
    0) notes+=("pass") ;;
    2) notes+=("NOT RUN") ;;
    *) notes+=("FAIL (exit $status)") ;;
  esac
}

stage motion ./scripts/test-motion.sh
stage python python3 -m unittest discover -s adapters/read_api -t .
stage print ./scripts/print-proof.sh

printf '\n=== summary ===\n'
overall=0
for i in "${!names[@]}"; do
  printf '  %-7s %s\n' "${names[$i]}" "${notes[$i]}"
  case ${codes[$i]} in
    0) ;;
    2) [ "$overall" -eq 0 ] && overall=2 ;;
    *) overall=1 ;;
  esac
done

printf '\n'
if [ "$overall" -eq 0 ]; then
  echo "check-all: all three gates pass"
  exit 0
fi
if [ "$overall" -eq 2 ]; then
  echo "check-all: incomplete — a gate did not run (see above); this is not a green run"
  exit 2
fi
echo "check-all: FAILED"
exit 1
