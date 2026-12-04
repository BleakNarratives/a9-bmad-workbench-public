---
type: initiative
title: Prototype Ecosystem
parent: none
sources:
  - _bmad-output/initiative-prototype-ecosystem/prd-local-codebase-workbench.md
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

- **prd —** `_bmad-output/initiative-prototype-ecosystem/prd-local-codebase-workbench.md`, requirements, FR-1–FR-12, NFR-1–NFR-11, and SM-1.
- **prd addendum —** `_bmad-output/initiative-prototype-ecosystem/prd-addendum.md`, “Newly locked product-owner decisions.”
- **architecture amendment —** `_bmad-output/initiative-prototype-ecosystem/architecture-amendment-01-explorer-surface.md`, AMD-1 “Workbench Explorer Surface” (`proposed` 2026-12-04), which supersedes AD-7 and the NFR-1 presentation clause.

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

### Memlog Entry #21 (2026-12-04 — Doc Set Reconciliation + AMD-1)
- **Drafted AMD-1 (proposed):** `architecture-amendment-01-explorer-surface.md` makes the browser a first-class read-only **Explorer** reading one versioned GET-only read API (AD-11), with explicit authenticated exposure beyond loopback (AD-12), a build-time-only presentation toolchain (AD-13), and a hard no-mutate/no-execute/no-content-leak rule (AD-14). It **supersedes AD-7** and AD-9's loopback clause, and the PRD NFR-1 presentation clause. AD-3–AD-6, AD-8 and FR-12 are reaffirmed. Not adopted: no frontend code is written until the owner signs off.
- **Reconciled the doc set:** removed the drifted `docs/` mirror (its spine still read `draft` / `[ASSUMPTION]`); repaired dead links that pointed at a non-existent `prd-local-codebase-workbench/` subdirectory and at three upstream briefs that were never committed; added the amendment register to the spine; created `README.md` as the canonical doc map and `_bmad-output/COMPONENT_INTAKE.md` as the slot register.
- (question) **Missing evidence:** `sprint-status.yaml` is referenced by `BMAD_FINISHER_CHECKLIST.md` as the source for “Sprints 1–3, 10/10 stories verified” but is not in the repository. The story-level record must be pushed from the A9 or the claim restated as unverified.
- (question) AMD-1 §9 open items: bearer token vs tailnet-only exposure; whether the Explorer shows sizes/hashes at all; minimum Python version still gates `read_api`.

### Memlog Entry #22 (2026-12-04 — A9 Audit Ingested)
- **Correction:** `~/bmad_v1_audit.txt` confirms the artifacts this repo logged as missing are **not missing** — only unmirrored. `sprint-status.yaml` is at `~/a9-bmad-workbench-v1/sprint-status.yaml` (dup at `~/sprint-status.yaml`); the implementation is `~/a9-bmad-workbench-v1/core/workbench_app.py` + `test_workbench.py` (1.1 MB tree); the upstream briefs are under `~/_bmad-output/`. The README's "Known missing artifacts" table was replaced with a located-on-device table carrying real paths.
- **Cause of the original error:** the device layout is flatter than the docs assumed — the spine and PRD sit in real subdirectories (`architecture-local-codebase-workbench/`, `prd-local-codebase-workbench/`) that this repo had flattened. The links were not typos; they were correct relative to a tree we never had.
- **Consolidation evidence (PRD §9.5 open question):** six copies of the doc set exist on the A9 — `a9-bmad-workbench-v1` (code + sprint record + BUILD_STATE), `a9-bmad-workbench-public` (this repo's clone, still carrying the dead `docs/` mirror), `bmad_handoff`, `/storage/emulated/0/RootBase/bmad_handoff`, `/storage/emulated/0/RootBase/moto-a9-bmad-0001` (a second code copy), and `~/_bmad-output` (the upstream source tree). Recommended: `a9-bmad-workbench-v1` canonical for code, this repo canonical for reviewed docs, and `moto-a9-bmad-0001` hash-compared before anyone deletes anything — no automatic cleanup.
- **New components registered (R-6…R-16):** `workbench_concept.html` (an existing UI concept, must be read before Explorer panel design), `~/.shortcuts/codecity-workbench.sh` + `.workbench-web.log` (a web launcher already exists; establish what it serves before `read_api` duplicates it), three versions of `workbench.sh`, `workbench_manifest.json` (microSD, possible WhorlBus linkage), `V1_1_QUEUE.md`, and ~17 `QRD.md` files.
- **(evidence)** `~/.local/share/local-codebase-workbench` exists on the device — AD-9's per-user state directory is implemented, not just specified.
- **Next:** priority paste queue added to `COMPONENT_INTAKE.md`; item 5 (`workbench_concept.html`) and item 6 (the web launcher) are prerequisites for Explorer design, not just intake.

### Memlog Entry #23 (2026-12-04 — Audit Coverage Gap)
- **(question) Pass 1 was not a scan, it was a sample.** `~/bmad_v1_audit.txt` used `-maxdepth 4` and a five-name filter. The operator flagged what that implies: `/storage/ED7B-AD5A/r26`, `/storage/emulated/0/RECOVERY_ZONE` and `/storage/emulated/0/RootBase` only appeared as shallow name-matches, and `/storage/emulated/0/ChronoScouts` returned **zero hits** despite V1.1 Epic 2 depending on `scout_rag_store.db`.
- **(change)** Added `scripts/a9-audit-pass2.sh`: depth 6, 19 name patterns (ChronoScouts, WhorlBus, Code City, write-gate, `*.db`, `*.gguf`, `*.safetensors`), per-root match counts with truncation stated, top-level sizes, state-database and model-blob listings, git remotes/branches/dirty counts, listening ports, and an explicit "NOT COVERED BY THIS PASS" footer. Missing roots print `SKIP: absent or unreadable (reported, not hidden)`.
- **(direction)** Applied the product's own rule to the audit: FR-2 says a partial scan must never be presented as complete, so the audit now carries its coverage header in the output file itself rather than only in conversation. Same discipline as AD-4, one layer up.
- **(change)** Registers R-17…R-20 opened (`unscanned`): ChronoScouts root, `CCB_clean`/`CCB` workbench scripts, `Artificial-Criminal/three/workbench_architecture.md`, and `r26/Swarmulacrum/config/workbench_manifest.json`.

### Memlog Entry #24 (2026-12-04 — Evidence Ingested, §10 Answers Recorded)
- **(evidence) The 10/10 claim is now verified.** `sprint-status.yaml` sha256 `706f1a02…`, 53 lines: US-1.1–1.4 (scanner/SQLite), US-2.1–2.3 (write gate), US-3.1–3.3 (CLI, loopback browser, benchmark) — all `Completed`. Transcribed to `_bmad-output/evidence/sprint-status.yaml`; the digest is of the device file, not the transcription. Note `status: "In Progress"` and `current_sprint: 1` are stale against the story rows.
- **(change) V1.1 is not "ready".** `BUILD_STATE.md` (sha256 `da63c59a…`) marks chains 4–6 `[x]`: `core/adapter_gemini.py`, `core/adapter_chronoscouts.py`, `core/adapter_whorlbus.py`, each with a recorded verification command. `V1_1_BACKLOG.md` now carries a status correction: Epics 1–3 are **specification**, not a queue, until the adapters are read. Unverified — self-reported checkboxes are not evidence.
- **(evidence)** `core/workbench_app.py` is 366 lines: `class WorkbenchApp` (L185), `def main()` (L351). Shape only; **the body is still needed** to know whether a read path already exists before AD-11 builds one.
- **(direction) The Explorer has an aesthetic now.** `CodeCity-Bench/docs/workbench_concept.html` (sha256 `8f1435c2…`, 9,836 bytes, mirrored on microSD at `Whr-A9/by_hash/`) is a 3D grid-mesh viewport under a 3-column glass overlay: `#01030d` background, `#10b981` emerald accent, `rgba(15,23,42,0.8)` panels, Inter. Registered as R-23 and the starting point for S5 panels — no need to invent a visual language.
- **(risk) A pre-existing exposure violation is running on the device.** `~/.shortcuts/codecity-workbench.sh` starts Vite with `WEB_HOST="0.0.0.0"` on port 5173 with no authentication, while the Python telemetry API correctly stays on `127.0.0.1:8080` with `/api/health`. That is the exact failure mode AMD-1 AD-12 is written to prevent, and it is live today. It is also currently broken: `.workbench-web.log` shows `npm error Missing script: "dev"`.
- **(decision, recommended)** AMD-1 §10 records recommended answers: Q1 loopback unauth + bearer token (0600, `Authorization` header, `compare_digest`) for `--expose`, tailnet as the documented non-loopback path; Q2 sizes always, `sha256_short` in lists and full digest in detail, no contents; Q3 Python floor 3.11, tested 3.14, no 3.12+ syntax. Awaiting owner adoption — the amendment stays `proposed` until then.
