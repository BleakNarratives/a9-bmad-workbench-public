#!/usr/bin/env bash
# a9-audit-pass2.sh — second-pass inventory for the Samsung Tab A9 (Termux).
#
# Why this exists: pass 1 (~/bmad_v1_audit.txt) used `-maxdepth 4` plus a five-name filter, so it
# could not see anything deeper, anything outside those five names, or any per-directory sizes.
# It returned ZERO hits under /storage/emulated/0/ChronoScouts — a root V1.1 Epic 2 depends on.
#
# This pass is STILL PARTIAL: depth<=6, name-filtered, metadata only, no file contents.
# Treat an empty section as "not found by this filter", never as "does not exist".
#
# Usage:
#   bash a9-audit-pass2.sh
#   bash a9-audit-pass2.sh /storage/emulated/0/ChronoScouts /some/other/root
# Env overrides: A9_OUT, A9_DEPTH, A9_LIMIT, A9_ROOTS
# Output: ~/a9_audit_pass2.txt
set -uo pipefail

OUT="${A9_OUT:-$HOME/a9_audit_pass2.txt}"
DEPTH="${A9_DEPTH:-6}"
LIMIT="${A9_LIMIT:-200}"

if [ -n "${A9_ROOTS:-}" ]; then
  read -r -a ROOTS <<<"$A9_ROOTS"
else
  ROOTS=("$HOME" /storage/emulated/0 /storage/ED7B-AD5A)
fi
[ "$#" -gt 0 ] && ROOTS=("$@")

# Names pass 1 never looked for. Broad on purpose; the depth cap and LIMIT keep output bounded.
PATTERNS=( '*bmad*' '*workbench*' '*prototype-ecosystem*' '*codebase_workbench*'
  '*chronoscout*' '*scout_rag*' '*whorl*' '*code?city*' '*code_city*' '*valet*'
  '*write?gate*' '*manifest*' '*sprint-status*' 'BUILD_STATE.md' 'QRD.md'
  '*.db' '*.jsonl' '*.gguf' '*.safetensors' )

FIND_NAME=()
for p in "${PATTERNS[@]}"; do
  [ "${#FIND_NAME[@]}" -gt 0 ] && FIND_NAME+=(-o)
  FIND_NAME+=(-iname "$p")
done

# Directory caches are pruned, not hidden: the footer says so explicitly.
PRUNE=( -name .git -o -name node_modules -o -name __pycache__ -o -name .cache
        -o -path '*/Android/data' -o -path '*/Android/obb' -o -path '*/Android/media' )

exec > >(tee "$OUT") 2>&1

printf '=== A9 AUDIT PASS 2 — %s ===\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || date)"
printf 'COVERAGE: PARTIAL — depth<=%s, %s name patterns, metadata only, no file contents.\n' \
  "$DEPTH" "${#PATTERNS[@]}"
printf 'Roots:\n'; printf '  %s\n' "${ROOTS[@]}"

for root in "${ROOTS[@]}"; do
  printf '\n########## ROOT: %s ##########\n' "$root"
  if [ ! -d "$root" ]; then
    printf 'SKIP: absent or unreadable (reported, not hidden)\n'
    continue
  fi

  n=$(find "$root" -maxdepth "$DEPTH" \( "${PRUNE[@]}" \) -prune -o \
        \( "${FIND_NAME[@]}" \) -print 2>/dev/null | wc -l)
  printf 'matches: %s  (showing first %s)\n\n' "$n" "$LIMIT"

  find "$root" -maxdepth "$DEPTH" \( "${PRUNE[@]}" \) -prune -o \
       \( "${FIND_NAME[@]}" \) -print 2>/dev/null | sort | head -"$LIMIT"

  printf '\n-- top-level sizes --\n'
  du -sh "$root"/*/ 2>/dev/null | sort -h | tail -25

  printf '\n-- state databases --\n'
  find "$root" -maxdepth 7 -name '*.db' -print0 2>/dev/null \
    | xargs -0 -r ls -lh 2>/dev/null | head -30

  printf '\n-- model blobs --\n'
  find "$root" -maxdepth 7 \( -name '*.gguf' -o -name '*.safetensors' \) -print0 2>/dev/null \
    | xargs -0 -r ls -lh 2>/dev/null | head -20
done

printf '\n########## GIT REPOS (depth<=3 under HOME) ##########\n'
find "$HOME" -maxdepth 3 -type d -name .git 2>/dev/null | while IFS= read -r g; do
  d=$(dirname "$g")
  printf -- '--- %s\n' "$d"
  printf 'branch: %s\n' "$(git -C "$d" rev-parse --abbrev-ref HEAD 2>/dev/null || echo '?')"
  git -C "$d" remote -v 2>/dev/null | head -2
  printf 'dirty: %s file(s)\n' "$(git -C "$d" status --porcelain 2>/dev/null | wc -l)"
done

printf '\n########## LISTENING PORTS ##########\n'
ss -ltn 2>/dev/null || netstat -ltn 2>/dev/null || echo 'no ss/netstat available'

printf '\n########## NOT COVERED BY THIS PASS ##########\n'
cat <<'EOF'
- File contents. This pass is metadata only, deliberately: no source, no keys, no .env.
- Paths deeper than the depth cap.
- Names outside the pattern list.
- Anything the OS refuses to list: shown as SKIP, never as "empty".
- /storage/emulated/0/Android/{data,obb,media} are pruned on purpose: app caches, not your work.
- Running processes and open file handles.
EOF
printf '\nDone. Paste this file back unchanged so the coverage line travels with the results.\n'
