---
title: Local Codebase Workbench PRD
status: final
created: 2026-11-25
updated: 2026-11-25
---

# PRD: Local Codebase Workbench

## 0. Document Purpose

This PRD defines V1 requirements for an internal, personal-build workbench that helps a solo developer inventory and navigate a large, scattered codebase on modest hardware. It builds on the product brief, its source archaeology addendum, and the prototype landscape research (**not vendored in this repository** — all three are confirmed present on the A9 under `~/_bmad-output/`; see [`README.md`](../../README.md) for device paths). User decisions made for this PRD supersede earlier assumptions in those drafts: terminal/CLI is primary; browser is secondary and read-only; scan baselines are `~` and `/mnt/sdcard/r26` on a 4 GB Android device; provenance includes read-only change detection plus a write gate for supported agent CLI wrappers.

This document specifies user-visible capabilities and measurable outcomes. The [PRD addendum](prd-addendum.md) records data format choices, implementation constraints, source notes, and unresolved engineering questions. It does not claim the existing prototypes already meet these requirements.

## 1. Vision

The Local Codebase Workbench gives a solo developer a reliable local map of projects and files spread across directories and removable storage. The developer can scan configured roots, search and navigate the resulting inventory from a lightweight terminal interface, and inspect the same records in a read-only browser view when useful.

The workbench also makes file history legible during multi-agent CLI work. It distinguishes files observed on disk from files merely mentioned by an agent, attributes writes that pass through supported wrappers, and flags changes that appear outside those wrappers during a later scan. Its first purpose is safe internal consolidation and a dependable end-to-end demo. Market scouting and Boardroom simulation remain later extensions.

## 2. Target User

### 2.1 Jobs To Be Done

- As a solo developer on Android Termux, a 4 GB tablet, or Chromebook, I need to find the authoritative project among scattered copies so I can continue work without guessing which version is current.
- I need to map and search a large multi-repository tree locally without installing a heavy stack or sending source listings to a cloud service.
- I need to know which files changed during supported agent CLI sessions and which changed outside them, so an agent’s proposed file does not become a phantom inventory entry or silently overwrite newer work.

### 2.2 Non-Users in V1

- Teams seeking a hosted, multi-tenant code intelligence product.
- Users who need live cross-device synchronization or remote collaboration.
- Users expecting a general-purpose market simulator, scout swarm, or autonomous coding agent.

### 2.3 Key User Journeys

- **UJ-1. Bleak maps the scattered workspace.** The developer opens the terminal workbench on the Android device, selects `~` and `/mnt/sdcard/r26`, starts a scan, and sees a status and duration for each root. They search for a project, inspect its path and files, and open its structure in the terminal map. If a root is unreadable or a subtree is skipped, the result says so instead of presenting a complete-looking inventory.
- **UJ-2. Bleak checks what changed after agent work.** The developer runs a supported agent CLI through its wrapper. The wrapper records each gated write and checks the target against its known baseline. Later, a read-only scan compares disk state with the previous complete snapshot: matching wrapper events are attributed to that session; unmatched changes are marked out-of-band; an agent’s unmaterialized claim is not shown as an existing file.

## 3. Glossary

- **Root** — A filesystem directory explicitly selected for scanning, such as `~` or `/mnt/sdcard/r26`.
- **Inventory Snapshot** — The persisted record of Roots and on-disk Project and File state from one completed or explicitly partial scan.
- **Project** — A Git worktree root (identified by a `.git` file or directory) represented as a navigable unit. Directories outside a detected worktree remain navigable as folders and are not inferred to be Projects. This grouping is not proof of canonical application identity.
- **File** — A filesystem object observed under a Root, represented by its normalized root-relative path and recorded metadata. A File exists in the inventory only after it is observed on disk.
- **Provenance Event** — A timestamped record of a scan, snapshot, or supported wrapper action that records its origin and outcome.
- **Supported Wrapper** — An explicitly configured adapter that starts an agent CLI and submits each mediated create, replace, or delete operation to the workbench’s write gate. Direct writes by the child process are outside the guarantee unless the selected integration can route them through the gate.
- **Write Gate** — The local boundary that accepts a structured operation request, persists its event before applying the operation, checks the target against its baseline, and verifies the resulting state.
- **Out-of-Band Change** — A File addition, modification, or removal observed by comparing scans without a matching successful Supported Wrapper event. It identifies missing attribution; it does not identify the responsible process.
- **Terminal Map** — The primary CLI/TUI navigation view of Projects, Files, and their recorded relationships.
- **Browser View** — A secondary, read-only view over the same local index used by the Terminal Map.

## 4. Features

### 4.1 Root Scanning and Inventory

The operator configures the Roots to scan. The workbench records what it actually observed and makes incomplete coverage visible. A scan is read-only with respect to source files; writing the workbench’s own local index and logs is allowed.

#### FR-1: Configure Roots

The operator can provide one or more explicit Roots for a scan, including `~` and `/mnt/sdcard/r26` for the initial device baseline. The workbench displays the resolved path for each Root before or with scan results. Realizes UJ-1.

**Consequences (testable):**
- The scan record includes every configured Root and its resolved path.
- A Root is not silently omitted because it is absent, unreadable, or fails during traversal.

#### FR-2: Report Scan Coverage

The workbench reports each Root as complete, partial, unavailable, or failed, with counts of Projects and Files observed and any skipped or inaccessible locations. A partial scan cannot be presented as a complete Inventory Snapshot.

**Consequences (testable):**
- Results identify the root-level and subtree-level errors the scanner encountered.
- A failed or partial scan does not mark unseen Files as removed.

#### FR-3: Record Observed Project and File State

The workbench records each observed Project and File with its Root, normalized path, type or extension where available, size, modification time, and a stable identity/fingerprint supported by the selected scan method. It includes no inventory entry solely because an agent or user requested that a File be created.

**Consequences (testable):**
- Every listed File can be resolved to an observation from a scan or a successful Supported Wrapper event followed by disk verification.
- Repeated scans of an unchanged tree preserve stable identities.

#### FR-4: Compare Inventory Snapshots

The operator can compare the latest scan with the previous complete Inventory Snapshot. The workbench identifies Files as added, modified, removed, unchanged, or not comparable because of incomplete coverage. A change with no matching successful Supported Wrapper event is marked as an Out-of-Band Change.

**Consequences (testable):**
- The comparison does not classify an inaccessible subtree as removed.
- Each detected change links to the affected path and the snapshots used for comparison.
- Attribution is not inferred from timing alone.

#### FR-5: Keep Scanning Read-Only

The scan and visualization paths do not write, move, rename, or delete source Files and do not execute agent commands. Duplicate or similarity groups are review aids only.

**Consequences (testable):**
- A scan changes only the workbench’s own index, event log, and configuration outputs.
- No cleanup action is triggered by a scan result.

### 4.2 Provenance and Supported Agent Writes

The workbench separates what is observed on disk from what a Supported Wrapper reports. It cannot prevent arbitrary, unwrapped processes from changing files; those changes are detected and marked as unattributed on a later scan.

#### FR-6: Declare Supported Wrappers

The operator can identify which agent CLI entry points are Supported Wrappers. V1 supports Codex through the local `~/.local/bin/valet` launcher; the adapter interface stays generic so Gemini CLI and other local CLIs can be added in V1.1+. The workbench clearly indicates whether a session was launched through a supported or unsupported path.

**Consequences (testable):**
- Every Provenance Event from a wrapper identifies the wrapper, session, and configured operator/device identity where available.
- Unsupported processes are never labeled as supported sessions.

#### FR-7: Enforce Write-Gate Logging

Before a Supported Wrapper applies a File write, it must submit a Write Gate request and persist a Provenance Event for that attempt. A Supported Wrapper cannot silently bypass the gate for writes it mediates. If event persistence fails, the gate fails closed and the write is not applied.

**Consequences (testable):**
- Each event records the wrapper/session, target path, operation, attempt time, decision, and outcome.
- The request identifies one supported operation, its target, the expected baseline identity, and the proposed change where applicable. It is rejected if the target is outside configured Roots or the operation is unsupported. (The addendum records the request fields and path rule for architecture.)
- The event distinguishes denied, failed, in-progress, verified, and interrupted/unknown outcomes. A verified write requires checking the resulting on-disk state; an interrupted operation is surfaced for inspection before retry.
- If the event cannot be persisted, the supported write is denied and the denial is visible to the operator.
- The gate does not report a successful write until the resulting File state is observed or verified.
- The workbench records denied, failed, and completed attempts distinctly.

#### FR-8: Guard Against Stale-File Overwrites

Before applying a supported write, the Write Gate compares the target's hash and modification time with the wrapper’s declared baseline. If either differs, the gate blocks the write, records an out-of-band conflict in the SQLite/JSONL ledger, and requires an explicit re-read and override before retry. It never silently overwrites the newer File and does not auto-merge.

**Consequences (testable):**
- A stale target produces a conflict event containing the target path and expected/current identities.
- The original File remains unchanged until the operator explicitly re-reads and overrides the conflict or abandons the write.
- A resolved write creates a new Provenance Event linked to the earlier conflict.

#### FR-9: Attribute Out-of-Band Changes

When a read-only scan finds a change that does not match a successful Supported Wrapper event, the workbench labels it Out-of-Band and does not guess its actor. The operator can inspect the prior and current observed state.

**Consequences (testable):**
- New, modified, and removed Files can be flagged independently.
- A File’s inventory presence is grounded in a scan observation, not a claimed write.
- Out-of-Band Change records do not claim who or what process caused them.

### 4.3 Primary Terminal and CLI Workbench

The terminal interface is the primary V1 surface and must remain usable in a Termux session with a small screen and keyboard. It provides the complete core workflow without requiring the browser view.

#### FR-10: Scan, Search, and Navigate from the Terminal

The operator can start a scan, review root status and summary counts, search Projects and Files by name or path, open a Project summary, and navigate to its Files from the terminal.

**Consequences (testable):**
- Results include enough path context to disambiguate same-named Projects or Files.
- Search is case-insensitive substring matching over basename and normalized path; results are ordered by normalized path and paged with a displayed count. Empty results return an explicit “no matches” state.
- Opening a Project shows its root path and immediate child directories/files; deeper navigation is path-based. Partial or stale snapshots are labeled in the result header.
- Search and navigation work from the local Inventory Snapshot when network access is unavailable.
- Output remains understandable without color or a wide display.

#### FR-11: Inspect History and Provenance

From the terminal, the operator can inspect scan comparisons, Provenance Events, write conflicts, and Out-of-Band Changes for a selected Project or File.

**Consequences (testable):**
- Each change record links to its observation and, when attributable, the matching wrapper event.
- The terminal distinguishes an unknown actor from a supported session.

### 4.4 Secondary Read-Only Browser View

The browser view offers a visual way to inspect the local inventory, while the terminal remains the primary and complete V1 interface. *(Surface scope amended by [AMD-1](architecture-amendment-01-explorer-surface.md); the read-only guarantee in FR-12 is unchanged and reaffirmed.)*

#### FR-12: Browse the Shared Local Index

The operator can open a browser view that reads the same SQLite index and JSONL event records as the terminal interface and can navigate from a Root to a Project and its Files. It does not create a separate inventory or require a second scan.

**Consequences (testable):**
- Equivalent scan state and provenance appear in both surfaces.
- The browser view exposes no write, delete, move, agent-run, or cleanup action.
- If the browser view is unavailable, all V1 scanning and navigation remain available from the terminal.

## 5. Cross-Cutting NFRs and Guardrails

### 5.1 Runtime and Platform

- **NFR-1 — Dependency policy:** The primary scan, index, search, Terminal Map, comparison, and write-gate functions run using Python’s standard library only. The browser view must not require a third-party Python package. **[OPEN: minimum Python version to confirm.]** *(Presentation clause amended 2026-12-04 by [AMD-1](architecture-amendment-01-explorer-surface.md): the Explorer view layer may use a build-time JavaScript toolchain, and the runtime process remains standard-library. The amendment is `proposed`; this clause binds until it is `adopted`.)*
- **NFR-2 — Target platforms:** The product must run on the user’s Android Termux device and the chosen Chromebook Python environment. Platform-specific behavior and unavailable filesystem features must be reported rather than silently treated as success.
- **NFR-3 — Offline behavior:** Core scanning, indexing, search, and terminal navigation work without network access. **[ASSUMPTION: all V1 state remains local and no telemetry or source paths are uploaded.]**

### 5.2 Performance and Resource Use

- **NFR-4 — Baseline measurement:** Provide a lightweight Python standard-library benchmark command that measures wall-clock scan time and peak RSS memory for `~` and `/mnt/sdcard/r26` on the user’s 4 GB Android device. Each report records a versioned scan profile: resolved Root, exclusions (the workbench's resolved state directory is always excluded; other exclusions initially none), symlink policy (do not follow), path identity (normalized root-relative path; rename is remove plus add), hard links counted once per path, Project rule (nearest `.git` ancestor), SHA-256 content fingerprint for regular files, device/runtime details, and first-index versus repeat-scan status. Numeric time and memory gates remain unset until this baseline is captured.
- **NFR-5 — Baseline before budget:** Do not claim a scan-speed target until the baseline has been measured. After the baseline, the product owner sets an acceptable full-scan and repeat-scan budget for each Root. The PRD does not assert a performance result not yet measured.
- **NFR-6 — Resource ceiling:** The workbench must complete the selected baseline without exhausting the device’s available memory or destabilizing the foreground Termux session. [OPEN: numeric memory and duration budgets follow baseline results; see §9.5.]

### 5.3 Data Integrity, Privacy, and Safety

- **NFR-7 — Snapshot integrity:** Interrupted or partial scans remain labeled as such and do not replace the last complete Inventory Snapshot as if complete.
- **NFR-8 — Local data handling:** Source paths, File names, and Provenance Events remain on-device by default. V1 does not require a hosted service or external model.
- **NFR-9 — Safe defaults:** Scanning, browsing, and duplicate review never trigger source mutation or shell execution. The event worker that can execute shell commands and the dependency-heavy gateway found in existing Code City artifacts are not part of the trusted V1 workflow.
- **NFR-10 — Honest attribution:** A hash, timestamp, or event is evidence recorded by the workbench; it does not prove an unobserved actor or intent. Unsupported writes remain explicitly unattributed.
- **NFR-11 — Atomic internal state:** Internal file-backed state updates are staged to a temporary file in the destination directory and committed with `os.replace`; SQLite changes use transactions. A failed update leaves the previous committed state readable.

## 6. Non-Goals

- A hosted, team-shared, multi-tenant code intelligence service.
- Live cross-device synchronization or a global merged state across devices.
- An autonomous coding agent, shell-command runner, patch applier, or automatic cleanup tool.
- Automatic deletion, movement, merging, or renaming of duplicate projects or Files.
- Market scouting, market-response prediction, or Vertical AI Boardroom simulation in V1.
- Complete semantic understanding of every language or authoritative code-quality metrics from heuristic text counts.
- Prevention of writes by arbitrary programs that do not use a Supported Wrapper.

## 7. MVP Scope

### 7.1 In Scope

- Explicit multi-root local scan of `~` and `/mnt/sdcard/r26` for the Android benchmark, with root and subtree coverage status.
- Local inventory persistence and event history using the user-selected SQLite/JSONL substrate.
- A primary terminal/CLI workflow for scanning, status, search, project/file navigation, snapshot comparison, and provenance inspection.
- A secondary read-only browser consumer of the same index.
- Out-of-Band Change detection on subsequent read-only scans.
- A declared Supported Wrapper contract with pre-write event logging and stale-file conflict checks.
- A clean demo using selected canonical projects; duplicate findings lead to human review only.
- Scan speed and memory baseline measurement on the 4 GB Android device before setting budgets.

### 7.2 Out of Scope for MVP

- Cross-device event-stream merge and live synchronization. **Deferred:** it requires its own tested conflict, offline, and identity model.
- ChronoScouts and market data connectors. **Deferred to a later module:** they are not needed to prove the code inventory workflow.
- Boardroom or agent-based market simulation. **Deferred:** it is not required for V1 code navigation.
- Automatic agent execution, repair, or file generation. **Deferred:** existing Code City worker behavior is outside the trusted V1 boundary.
- Full language-server semantics, dependency graph completeness, or 3D rendering as a core requirement. **Deferred:** the first value is trustworthy local map/search/navigation.
- Automatic cleanup of archives or duplicate folders. **Non-goal:** all consolidation decisions remain human-controlled.

## 8. Success Metrics

**Primary**

- **SM-1 — Scan baseline captured:** A complete benchmark report exists for `~` and `/mnt/sdcard/r26` on the named 4 GB Android device, including wall-clock time, peak RSS, observed-file count, coverage/errors, cold/warm status, and the versioned scan profile. Validates FR-1–FR-4 and NFR-4–NFR-6. Numeric gates are set afterward.
- **SM-2 — Coverage is legible:** Every configured Root and any incomplete subtree has an explicit status in CLI output. No partial scan is labeled complete. Validates FR-1–FR-2 and NFR-7.
- **SM-3 — Inventory is evidence-grounded:** On controlled unchanged and changed trees, the inventory lists only Files observed on disk and correctly distinguishes added, modified, removed, unchanged, and unscanned state. Validates FR-3–FR-4 and FR-9.
- **SM-4 — Supported writes are attributable and conflict-safe:** In a supported wrapper session, a successful, denied, failed, and stale-baseline write each produces the matching Provenance Event; stale writes do not overwrite the changed target. Validates FR-6–FR-9.
- **SM-5 — Core works without third-party Python packages:** The operator completes a scan, search, navigation, and history inspection on the Android device without installing third-party Python packages. Validates FR-10–FR-11 and NFR-1–NFR-3.
- **SM-6 — Browser is a faithful read-only consumer:** The browser view shows the same selected Root/Project/File state as the CLI and cannot mutate it. Validates FR-12.
- **SM-7 — Findability is demonstrated:** For a small set of owner-selected projects in the demo corpus, the operator locates the correct observed Project and path using the CLI; record task completion and elapsed time without setting a universal threshold in advance. Validates FR-3 and FR-10.

**Counter-metrics (do not optimize)**

- **SM-C1 — Scan completeness over speed:** Do not reduce reported coverage/errors or silently skip Roots to improve elapsed time. Counterbalances SM-1.
- **SM-C2 — Provenance honesty over attribution rate:** Do not label an Out-of-Band Change as agent-attributed without a matching successful wrapper record. Counterbalances SM-4.
- **SM-C3 — Human control over cleanup count:** Do not treat the number of duplicates archived/deleted as a success measure. No automated cleanup is in V1.

## 9. Open Questions

1. Which local agent CLIs should the generic adapter support after the first Codex integration? The interface is reserved as a V1.1+ extension point. **Owner:** Product owner. **Revisit:** when adding a second CLI.
2. What minimum Python version is available on the user’s Android Termux and Chromebook environments? **Owner:** Product owner. **Revisit:** before runtime compatibility is fixed.
3. Are additional directory exclusions needed beyond the required workbench-state exclusion? **Owner:** Product owner. **Revisit:** before baseline capture; any exclusions must be recorded in the versioned profile and coverage report.
4. What elapsed-time and peak-RSS budgets are acceptable after the standard-library benchmark runs? **Owner:** Product owner. **Revisit:** immediately after SM-1 is recorded.
5. Which repository is the canonical V1 home, and which duplicate/similarity groups belong in the demo? **Owner:** Product owner. **Revisit:** before the consolidation demo; no files are deleted by this PRD.
6. Which browser-view implementation is light enough to remain a read-only consumer without adding a required Python dependency? **Owner:** Architecture. **Revisit:** during architecture.

## 10. Assumptions and Open-Items Index

- **[ASSUMPTION: §5.1 NFR-3]** V1 state remains local and no telemetry or source paths are uploaded.
- **[OPEN: §5.2 NFR-6]** Numeric memory and duration budgets are set after the baseline; owner and revisit condition are in §9.4.
