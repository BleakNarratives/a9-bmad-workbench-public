#!/usr/bin/env bash
# Both motion suites in one command: the module's own curve tests, and the pin that holds
# FolioLite's inlined copy to that module. They are one subject and belong in one run — the pin
# alone would pass against a curve nobody had tested, and the module tests alone cannot see the
# copy drifting.
set -uo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root" || exit 1

module=explorer/src/motion/spring.test.mjs
parity=tools/foliolite/spring.parity.test.mjs

if ! command -v node >/dev/null 2>&1; then
  echo "test-motion: node is not on PATH (the suites run under node --test)" >&2
  exit 1
fi

for file in "$module" "$parity"; do
  if [ ! -f "$file" ]; then
    echo "test-motion: missing test file $file" >&2
    exit 1
  fi
done

echo "test-motion: node $(node --version) in $root"
node --test "$module" "$parity"
status=$?

if [ "$status" -eq 0 ]; then
  echo "test-motion: pass"
else
  echo "test-motion: FAIL (exit $status) — a curve drifted, or the module's contract broke" >&2
fi
exit "$status"
