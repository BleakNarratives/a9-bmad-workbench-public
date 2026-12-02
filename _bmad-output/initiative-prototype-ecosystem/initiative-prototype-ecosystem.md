---
type: initiative
title: Prototype Ecosystem
parent: none
sources:
  - _bmad-output/initiative-prototype-ecosystem/prd-local-codebase-workbench/prd-local-codebase-workbench.md
companions: []
---

# Prototype Ecosystem

## Description

Unify the scattered prototype artifacts into a lightweight, trustworthy local workbench that maps, indexes, and navigates code across the operator’s repositories. The PRD is the source for the V1 behavior and the user-confirmed implementation constraints.

## Outcome

The solo developer can safely consolidate and navigate the local codebase on modest hardware, with the V1 workbench demonstrable end to end and its measured performance recorded.

## Requirements

- **R1 (prd FR-1–FR-5, NFR-4):** The operator can scan explicit roots, inspect coverage and observed project/file inventory, compare snapshots, and detect out-of-band changes; incomplete coverage never turns unseen files into removals.
- **R2 (prd FR-6–FR-9):** Supported agent writes are attributable and conflict-safe. V1 supports Codex through `~/.local/bin/valet`; a hash or mtime mismatch blocks the write, records the conflict, and requires explicit re-read plus override or abandon.
- **R3 (prd FR-10–FR-11):** The standard-library terminal/CLI surface provides the complete primary V1 workflow for scanning, status, search, navigation, history, and provenance inspection.
- **R4 (prd FR-12):** A secondary browser view reads the same SQLite/JSONL state and cannot mutate inventory, invoke agents, or clean files.
- **R5 (prd NFR-1–NFR-3, NFR-7–NFR-11):** Core operation remains standard-library, offline, local by default, snapshot-safe, and atomic for internal state. File-backed state uses temporary files and `os.replace`; SQLite state uses transactions.
- **R6 (prd NFR-4–NFR-6, SM-1):** A lightweight standard-library benchmark reports wall-clock scan time and peak RSS for `~` and `/mnt/sdcard/r26` on the 4 GB Android device. Numeric budgets are set only after the baseline is measured.

## Constraints

- Use Python standard library for the core; keep the CLI primary and browser secondary/read-only (prd NFR-1, FR-10–FR-12).
- Keep source scans read-only. Arbitrary processes remain outside the write-prevention guarantee; supported wrapper writes must pass through the gate (prd FR-5–FR-9).
- Defer market scouting, Boardroom simulation, cross-device sync, autonomous execution, and automatic cleanup from V1 (prd §§6–7).
- Do not claim a numeric speed or memory threshold before the target-device baseline (prd NFR-4–NFR-6).

## Done when

- The operator can scan both named roots and distinguish complete, partial, unavailable, and failed coverage.
- CLI search/navigation and provenance inspection work locally without third-party Python packages; the browser displays the same records read-only.
- Codex launched through the configured `valet` path produces logged writes; stale writes are blocked, logged, and require explicit resolution.
- File-backed state changes survive interruption as old-or-new committed state; SQLite updates are transactional.
- The benchmark report records wall time, peak RSS, errors/coverage, device/runtime details, and the versioned scan profile for both roots.

## Boundaries

- **Touch point:** `~/.local/bin/valet` — configured launch entry point for the first supported Codex wrapper; owner: workbench provenance integration.
- **Touch point:** Existing a9-Cartographer and CodeCity artifacts — source material and reusable candidates, not presumed to meet the requirements; owner: workbench inventory/UI integration.
- **Must not change:** source files during scanning, automatically choose canonical project copies, or mutate files from the browser view.
- **Tracer path:** local scan and inventory → terminal navigation and evidence history → gated Codex write → re-scan and out-of-band/conflict verification → benchmarked end-to-end demo.

## References

- **prd —** `_bmad-output/initiative-prototype-ecosystem/prd-local-codebase-workbench/prd-local-codebase-workbench.md`, requirements, FR-1–FR-12, NFR-1–NFR-11, and SM-1.
- **prd addendum —** `_bmad-output/initiative-prototype-ecosystem/prd-local-codebase-workbench/addendum.md`, “Newly locked product-owner decisions.”

## Notes

- Open question: Which additional local CLIs should use the generic adapter after the V1 Codex integration? Owner: Product owner; revisit when adding a second CLI (V1.1+).
- Open question: Which Python minimum version is available on Android Termux and the chosen Chromebook environment? Owner: Product owner; revisit before runtime compatibility is fixed.
- Open question: Are any user-content exclusions needed beyond the required self-state exclusion? Owner: Product owner; revisit before baseline capture.
- Open question: What numeric wall-time and peak-RSS budgets are acceptable after the baseline? Owner: Product owner; revisit immediately after the baseline report.
- Open question: Which repository is the canonical V1 home and which projects belong in the demo? Owner: Product owner; revisit before consolidation demo.
- Open question: Which browser implementation meets the read-only standard-library constraint? Owner: Architecture; revisit during implementation design.
- Decision: 2026-11-25 — Codex through `~/.local/bin/valet` is the first supported CLI; keep the adapter generic for Gemini CLI and other local CLIs in V1.1+.
- Decision: 2026-11-25 — Hash or mtime mismatch fails closed; the conflict is recorded and needs explicit re-read plus override or abandon. No silent overwrite or auto-merge.
- Decision: 2026-11-25 — Use same-directory temporary files plus `os.replace` for internal file-backed state and SQLite transactions for database state.
- Decision: 2026-11-25 — Measure wall-clock time and peak RSS with a standard-library benchmark across `~` and `/mnt/sdcard/r26`; set numeric limits after the 4 GB Android baseline.


### Memlog Entry #20 (2026-11-29T10:03:44Z — Tab A9 Closeout)
- **Adopted Architecture Spine:** `_bmad-output/initiative-prototype-ecosystem/architecture-local-codebase-workbench.md` promoted from `draft` to `adopted` (AD-1..AD-9).
- **Runtime Gates Verified:** AD-6 (valet wrapper detected; Android kernel lacks root namespace isolation -> Codex adapter gated advisory-only per AD-6); AD-7 loopback `127.0.0.1:45751` verified; AD-8 stdlib telemetry recorded.
- **PO Handoff Complete:** Sliced V1.1 backlog (`V1_1_BACKLOG.md`) covering Gemini CLI adapter, ChronoScouts hooks, and WhorlBus integration.
