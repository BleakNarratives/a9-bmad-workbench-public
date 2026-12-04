---
name: Local Codebase Workbench
type: architecture-spine
purpose: build-substrate
altitude: feature
paradigm: hexagonal architecture
scope: V1 local scan/index, terminal and browser consumers, Codex valet adapter, write gate, and benchmark
status: adopted
created: 2026-11-25
updated: 2026-12-04
binds: [R1, R2, R3, R4, R5, R6]
sources:
  - _bmad-output/initiative-prototype-ecosystem/initiative-prototype-ecosystem.md
  - _bmad-output/initiative-prototype-ecosystem/prd-local-codebase-workbench.md
  - _bmad-output/initiative-prototype-ecosystem/prd-addendum.md
  - _bmad-output/initiative-prototype-ecosystem/architecture-amendment-01-explorer-surface.md
---

# Architecture Spine — Local Codebase Workbench

## Design Paradigm

Hexagonal architecture. The core owns inventory, snapshot comparison, provenance, and write-gate rules. Adapters own filesystem traversal, SQLite, JSONL projection, terminal interaction, browser serving, benchmark measurement, and agent CLI protocols. Core modules do not import adapter modules.

## Invariants & Rules

### AD-1 — Core ports own the boundary

- **Binds:** R1–R6
- **Prevents:** CLI, browser, storage, or agent-specific behavior from bypassing product rules or creating incompatible implementations.
- **Rule:** Define use cases and ports in the core. Every adapter calls a core use case or implements a core-owned port; adapter-to-adapter imports are prohibited. The CLI is the complete primary surface; browser and agent adapters remain optional consumers.

```mermaid
flowchart LR
  subgraph Core
    UseCases[Use cases and domain rules] --> Ports[Core-owned ports]
  end
  FS[Filesystem adapter] --> Ports
  DB[SQLite adapter] --> Ports
  JSONL[JSONL projection adapter] --> Ports
  CLI[Terminal adapter] --> UseCases
  WEB[Read-only browser adapter] --> UseCases
  BENCH[Benchmark adapter] --> UseCases
  CODEX[Codex adapter] --> Gate[Write gate use case]
  Gate --> Ports
```

### AD-2 — SQLite is canonical; JSONL is a repairable projection [ADOPTED]

- **Binds:** R1, R2, R4, R5
- **Prevents:** A browser or CLI reading divergent inventory/event histories after an interrupted dual write.
- **Rule:** Store authoritative snapshots, file state, observations, and provenance events in one SQLite database. Generate JSONL deterministically from committed event rows into a temporary file and replace the prior projection atomically. Record the exported event watermark in SQLite. CLI/browser read authoritative state from SQLite; when JSONL is requested, rebuild if stale or visibly mark it stale if rebuilding fails. SQLite is the recovery source; JSONL is never a second write authority.

### AD-3 — State commits are atomic at each storage boundary [ADOPTED]

- **Binds:** R2, R5
- **Prevents:** Truncated configuration, ledger exports, or report files becoming the only visible state after interruption.
- **Rule:** For file-backed internal state, create a temporary file in the destination directory, write and flush it, call `os.fsync`, close it, then commit with `os.replace`; sync the directory where supported. SQLite state changes use transactions. A failure leaves the previous committed file or database state available. Do not claim a cross-store atomic transaction; SQLite remains canonical and repairs its projections.

### AD-4 — Scans produce evidence snapshots and never mutate roots [ADOPTED]

- **Binds:** R1, R6
- **Prevents:** Incomplete scans erasing known inventory or an indexing pass changing the code it observes.
- **Rule:** Resolve and persist every configured Root. Traverse without following symlinks; count hard-linked paths separately; normalize identity to root-relative paths; treat a rename as remove plus add; classify a Project at the nearest `.git` file/directory. Fingerprint regular files with SHA-256 and record size and mtime. Keep partial/interrupted scans separate from the current complete snapshot; comparisons use the latest complete snapshot and its prior complete predecessor, and only complete comparable coverage can mark files removed. Exclude the resolved workbench state directory and record it in the versioned profile; other initial exclusions are empty.

### AD-5 — Every supported mutation crosses the write gate [ADOPTED]

- **Binds:** R2, R5
- **Prevents:** Agent claims being treated as observed files, stale overwrites being silently attributed, or direct agent writes bypassing provenance.
- **Rule:** Persist an `applying` event in SQLite before a supported operation. Requests include unique request/wrapper/session IDs, operation, normalized absolute target, expected SHA-256 and mtime for existing files, and transient proposed content for create/replace; persist only its digest. Resolve existing symlinks before Root containment checks and reject escapes/unsupported operations. Immediately before mutation, compare both expected SHA-256 and mtime with the current target. If either differs, persist an out-of-band conflict event and deny the mutation. Retry requires an explicit re-read and operator override against the current identity, or abandon; never auto-merge. Create/replace uses a same-directory temporary file and `os.replace`; delete uses a logged unlink. Verify the resulting hash/absence, then link the verified observation and mark the event verified. A leftover `applying` event becomes `unknown` and blocks retry until inspection. If event persistence fails, deny the write.

### AD-6 — Codex uses `valet` as launcher, not as the safety boundary [ADOPTED]

- **Binds:** R2
- **Prevents:** The credential-setting launcher being mistaken for a file-write gate, or Codex shell writes bypassing the provenance contract.
- **Rule:** Start V1 Codex through the user-selected `~/.local/bin/valet` entry point. Run Codex with a read-only filesystem sandbox and no approval path that can grant direct workspace writes. Expose one local stdio MCP write tool implemented by the workbench; it accepts the generic adapter request and routes all create/replace/delete operations through AD-5. Deny native file-change approvals and shell writes. If read-only sandbox enforcement or the required MCP tool cannot be verified on Termux, keep the adapter advisory-only and disable supported writes. Keep provider credentials out of subprocess environments where possible and never persist or log credential values. Normalize Codex-specific calls behind the generic adapter so Gemini CLI and other local CLIs can be added without changing core ports.

### AD-7 — Terminal is complete; browser is read-only and local [SUPERSEDED by AMD-1]

- **Binds:** R3, R4
- **Prevents:** A secondary view becoming a second inventory owner or adding a network-facing mutation route.
- **Rule:** The terminal adapter owns scan, status, search/history, navigation, comparison, and provenance interactions. Search is case-insensitive substring matching over basename/path, sorted by normalized path with count and pagination; empty results are explicit. Project view shows its path and immediate children; deeper navigation is path-based. Partial/stale state is labeled; output works without color or a wide display. The browser serves read-only queries over the same SQLite state and current JSONL projection, binds only to `127.0.0.1`, and exposes no mutation or agent-run endpoint. Loss of the browser does not reduce CLI capability.

> **SUPERSEDED 2026-12-04 by [AMD-1](architecture-amendment-01-explorer-surface.md), which is `adopted`.** AD-10 replaces the two-surface split; AD-12 replaces the loopback-only clause. The read-only, same-state and no-mutation rules above carry forward unchanged into AD-11 and AD-14, and the search/ordering and partial/stale-labelling rules above remain the parity contract AD-11 must match.

### AD-8 — Benchmark measures the same versioned workload [ADOPTED]

- **Binds:** R6
- **Prevents:** A scan-speed claim that omits memory, changes its workload between runs, or compares unlike cache/index states.
- **Rule:** Provide a standard-library benchmark command with one child process per Root. Measure wall time with `time.perf_counter_ns()` and peak RSS with `resource.getrusage(resource.RUSAGE_SELF).ru_maxrss`; normalize and record units for Android/Linux. Record the resolved Roots, profile version/exclusions, device/runtime, observed files, coverage/errors, and first-index versus repeat-scan mode. A “first” run is not claimed to flush the OS page cache. Do not set pass/fail time or RSS thresholds until the owner records baseline results.

### AD-9 — Local deployment owns local state and explicit platform limits [adopted; loopback clause superseded by AMD-1 AD-12]

- **Binds:** R1, R3–R6
- **Prevents:** State being placed on a removable scan target, a browser listener being exposed to the LAN, or platform limitations being hidden as success.
- **Rule:** Run as a local Termux/Chromebook Python process with no required hosted service. Keep the database, JSONL projection, config, and reports in one per-user workbench data directory, resolved from `XDG_DATA_HOME` or `~/.local/share/local-codebase-workbench`, outside removable scanned roots; if it lies under a configured Root, exclude and report it. Bind browser serving to loopback by default; exposure beyond loopback is governed by AMD-1 AD-12 (explicit `--expose`, `0600` token file, same-origin only). Core scans/search/navigation work offline; model-backed Codex sessions may require provider connectivity. Report Android storage permission and unavailable sandbox/resource measurement as explicit degraded states.

## Consistency Conventions

| Concern | Convention |
| --- | --- |
| Naming and identity | UUID event/request IDs; stable Root ID plus normalized root-relative path; project grouping does not imply canonical-copy identity. |
| Data and formats | SQLite is authoritative; JSONL uses one versioned event per line, stable field names, UTC timestamps, and deterministic ordering. State paths are configuration, not credentials. |
| Mutation and recovery | One write gate; fail closed; `applying → verified/failed/unknown`; conflicts are durable before denial; file state uses same-directory temp + `os.replace`; DB state uses transactions. |
| Error and coverage | Root status is complete/partial/unavailable/failed; unavailable subtrees never become removals; stale JSONL is regenerated or visibly marked stale. |
| Secrets and network | Never log environment values or source contents as event payloads. Core is offline; browser loopback; Codex model traffic is the only expected external dependency. |

## Stack

| Name | Version |
| --- | --- |
| CPython + standard library | 3.14.10 observed locally; minimum target version remains open |
| SQLite via `sqlite3` | 3.54.1 linked locally; platform runtime owns the version |
| Codex CLI | 0.172.0 observed locally; launch through `~/.local/bin/valet`; pin/check supported adapter version during implementation |
| Browser serving | Python standard-library `http.server`; no third-party Python package |

## Structural Seed

```text
codebase_workbench/
  core/                 # models, scan/snapshot/provenance use cases, write gate
  ports/                # core-owned filesystem, store, CLI/browser query, and agent request protocols
  adapters/
    filesystem/         # read-only traversal and gated file operations
    sqlite/              # canonical schema and transactions
    jsonl/               # deterministic projection and recovery
    codex_valet/         # Codex launcher/protocol adapter and local MCP tool
    terminal/            # primary CLI/TUI
    browser/             # loopback read-only HTTP and static view
    benchmark/           # per-root subprocess measurement and report
  __main__.py            # standard-library CLI entry
```

```mermaid
flowchart TD
  Operator --> CLI[Terminal CLI]
  CLI --> Core[Core use cases]
  Core --> Scanner[Read-only scanner]
  Core --> Store[(SQLite canonical state)]
  Store --> Projection[JSONL temp + os.replace]
  Browser[Loopback read-only browser] --> Store
  Browser --> Projection
  Codex[Codex via valet, read-only sandbox] --> MCP[Local workbench MCP gate]
  MCP --> Gate[Hash + mtime check, event first]
  Gate --> Source[Same-directory source commit]
  Gate --> Store
  Benchmark[Stdlib benchmark] --> Core
```

## Capability → Architecture Map

| Capability / Area | Lives in | Governed by |
| --- | --- | --- |
| R1 inventory, coverage, comparison, out-of-band detection | `core/`, filesystem and SQLite adapters | Hexagonal paradigm, AD-2, AD-4, AD-9 |
| R2 Codex provenance and conflict-safe writes | `core/write_gate`, `adapters/codex_valet`, SQLite adapter | AD-3, AD-5, AD-6 |
| R3 terminal-first workbench | `adapters/terminal` | AD-1, AD-7 |
| R4 browser consumer | `adapters/browser`, SQLite and JSONL adapters | AD-2, AD-7 |
| R5 local, standard-library, atomic state | Core and state adapters | AD-1–AD-3, AD-9 |
| R6 Android benchmark | `adapters/benchmark` | AD-4, AD-8, AD-9 |

## Deferred

- Numeric wall-time and RSS limits wait for the measured baseline.
- Minimum Python version and Chromebook peak-RSS support are confirmed before cross-device compatibility is claimed.
- Additional scan exclusions are selected with the baseline profile; the workbench-state directory is always excluded.
- Codex sandbox enforcement on the Termux kernel is verified before enabling supported writes. Failure keeps Codex advisory-only.
- Cross-file atomic commit between SQLite and JSONL is not provided; SQLite is canonical and JSONL is rebuilt from its event table.
- A concurrent unwrapped writer can race after the gate's last hash/mtime check; arbitrary process prevention is out of scope. Later scans still flag observed changes as unattributed.
- Gemini CLI and other local CLI adapters are V1.1+; market scouting, Vertical AI Boardroom, live sync, semantic language-server indexing, and automatic cleanup remain outside V1.
- Canonical repository, demo project selection, and browser implementation details remain owned by planning/implementation, not this spine.


## V1 Adoption & Runtime Verification (2026-11-29T10:03:44Z)
- **Status:** Adopted on Samsung Tab A9 Termux.
- **AD-6:** valet wrapper detected; Android kernel lacks root namespace isolation -> Codex adapter gated advisory-only per AD-6.
- **AD-7:** Localhost-only binding verified (`127.0.0.1:45751`).

## Amendment Register

| Amendment | Title | Amends | Status | Date |
| --- | --- | --- | --- | --- |
| AMD-1 | [Workbench Explorer Surface](architecture-amendment-01-explorer-surface.md) | Supersedes AD-7 and AD-9's loopback clause; supersedes the PRD NFR-1 presentation clause for the view layer only; extends AD-1/AD-2 with AD-11; adds AD-10, AD-12, AD-13, AD-14. Reaffirms AD-3–AD-6, AD-8, AD-9 state-location clause and FR-12. | **adopted** 2026-12-04 — owner accepted with the §10 answers as written | 2026-12-04 |
