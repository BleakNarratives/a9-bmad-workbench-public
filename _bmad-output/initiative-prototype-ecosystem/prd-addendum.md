# PRD Addendum: Technical Decisions and Source Notes

## User-confirmed V1 decisions

- Record and flag out-of-band file changes during read-only scans.
- Enforce write-gate logging for supported agent CLI wrappers.
- Primary interface is a lightweight terminal/CLI view. A browser view is a secondary, read-only consumer of the same local SQLite/JSONL index.
- Measure scan speed over `~` and `/mnt/sdcard/r26` on a 4 GB Android device.
- First supported agent CLI is Codex launched through `~/.local/bin/valet`; keep the adapter interface generic for Gemini CLI and other local CLIs in V1.1+.
- Fail closed on either hash or modification-time mismatch. Log the out-of-band conflict in the SQLite/JSONL ledger and require explicit re-read/override before retry; do not silently overwrite.
- Use temporary-file plus `os.replace` commits for internal file-backed state updates; use SQLite transactions for database state.
- Provide a lightweight standard-library benchmark command for wall-clock scan time and peak RSS across the two roots on the 4 GB Android device. Set numeric gates only after that run.

## Implementation constraints to preserve

- Use a Python standard-library core; no third-party package is required for the primary workflow.
- Scans and browsing do not modify source repositories. The browser view does not issue writes.
- Duplicate/similarity findings are review leads; no automatic deletion, movement, or overwrite.
- Provenance for supported wrappers records a write-gate event. Changes by processes outside the supported wrappers are detected on a subsequent scan and remain unattributed.
- Measure current scan duration and peak memory before setting a time budget. The PRD should not invent a speed target before that baseline exists.

## Source evidence

- Product brief: not vendored here; on the A9 at `~/_bmad-output/initiative-prototype-ecosystem/brief-prototype-ecosystem/brief-prototype-ecosystem.md` (confirmed by the 2026-12-04 audit).
- Brief source archaeology: not vendored here; expected alongside the product brief at `~/_bmad-output/initiative-prototype-ecosystem/brief-prototype-ecosystem/addendum.md` (path not independently confirmed).
- Landscape and competitor research: not vendored here; on the A9 at `~/_bmad-output/prototype-ecosystem/prototype-ecosystem-landscape.md`.
- Initiative: `initiative-prototype-ecosystem.md` (this directory).
- Architecture amendment AMD-1: `architecture-amendment-01-explorer-surface.md` (`proposed` 2026-12-04).

## Current V1 PRD decisions and assumptions

- **Confirmed by user:** read-only scans record and flag out-of-band file changes; supported agent CLI wrappers enforce write-gate logging.
- **Confirmed by user:** CLI/terminal is the primary V1 surface; browser is secondary, read-only, and consumes the same local SQLite/JSONL state.
- **Confirmed by user:** measure the scan baseline on `~` and `/mnt/sdcard/r26` using the 4 GB Android device. No numeric performance target is invented before the baseline.
- **No benchmark was run while writing this PRD.** The metrics section defines what to record; measured values and acceptable budgets remain future work.

## Newly locked product-owner decisions

- The `valet` integration is the first supported Codex entry point; wrapper capabilities must be explicit, and direct child-process writes that cannot be mediated remain outside the provenance guarantee.
- Hash or mtime mismatch blocks a write. Persist the conflict before returning the denial; the operator must re-read the current target and explicitly override or abandon. There is no silent overwrite or auto-merge.
- For file-backed state, write a same-directory temporary file, flush/close it, then commit with `os.replace`. SQLite state changes use a transaction rather than replacing an open database file. Atomicity across the SQLite database and JSONL event ledger is not claimed unless an architecture protocol supplies it.
- Benchmark command measures wall time and peak RSS, with per-root results and the versioned scan profile. Numeric speed/RSS gates are set after the run; no baseline values are asserted in this PRD.

## Contract details to preserve in architecture

- **Scan profile:** Exclude the resolved workbench state directory to prevent self-indexing; other exclusions initially none. Do not follow symlinks. Normalize each observed path relative to its Root; a rename is represented as a removal plus an addition. Count hard-linked paths separately. Treat a directory containing `.git` (file or directory) as a Project root; other directories remain browsable folders. Fingerprint regular-file contents with SHA-256. Store the profile version and exact exclusions with each benchmark and snapshot.
- **Write-gate request:** Each request carries a unique request ID, wrapper/session IDs, create/replace/delete operation, normalized absolute target, expected baseline SHA-256 and mtime (omitted for create), and proposed content for create/replace. Resolve existing symlinks before Root containment checks; reject unsupported operations and out-of-root targets. Content is transient request data and is never stored in the event; the event may store its digest.
- **Write-gate event lifecycle:** Persist `applying` before a mutation. Record `denied` for policy or stale-baseline rejection, `failed` for a known failed operation, `verified` only after the resulting SHA-256 or deletion is confirmed, and `unknown` when recovery finds an `applying` operation without a terminal event. Unknown operations require inspection before retry. Persistence failure blocks the operation. For conflicts, the operator may abandon or explicitly retry against a refreshed baseline; there is no automatic merge.
- **CLI search/navigation:** Match case-insensitive substrings over basename and normalized path; sort by normalized path and page results with a displayed count. Empty results say “no matches.” Project summaries show the root path and immediate children; deeper navigation uses paths. Label partial or stale snapshots in output.
- **State location:** Keep `state.db`, its JSONL projection, config, and benchmark reports in one per-user workbench data directory outside removable scanned roots; resolve it before scanning and add it to the profile’s explicit self-state exclusions.
- These are V1 product rules that make scan comparisons and wrapper behavior consistent. Codex through `~/.local/bin/valet` is the first supported CLI; direct writes by an agent process are outside the wrapper guarantee unless that integration can route them through the gate.

## Alternatives checked for this PRD

A focused official-source scan on 2026-11-25 found adjacent tools rather than a complete substitute for the requested low-dependency workbench:

- Sourcegraph Cody documentation describes a persistent local keyword index for workspace folders. The reviewed docs did not establish a standard-library TUI or Android/Termux support: https://sourcegraph.com/docs/cody/core-concepts/local-indexing.
- ast-grep is an MIT-licensed CLI for structural search, linting, and rewriting, not a persistent codebase inventory: https://github.com/ast-grep/ast-grep.
- Universal Ctags is GPL-2.0 and generates tags for code navigation; it is not a unified inventory/provenance workbench: https://github.com/universal-ctags/ctags.

These sources do not establish comparative resource use, speed, Android compatibility, or user demand. V1 should not claim superiority on those dimensions before the target-device benchmark and task comparison.
