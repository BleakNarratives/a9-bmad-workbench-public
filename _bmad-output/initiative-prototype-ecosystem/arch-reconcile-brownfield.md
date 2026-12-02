# Brownfield Reality Reconciliation — Local Codebase Workbench

**Scope:** read-only inspection of the seven named local evidence files on 2026-11-25. This note does not alter the architecture spine.

## Verdict

The spine is appropriately a **new V1 target architecture**, not a description of the present brownfield implementation. It can reuse the local, stdlib-first, inventory/SQLite/JSONL ideas, but must not imply that existing tools already provide snapshot-level inventory, canonical SQLite, safe dual-write recovery, or a Codex write boundary.

## Evidence that supports the direction

| Brownfield evidence | Useful retained lesson | Spine alignment |
| --- | --- | --- |
| `a9-cartographer/cartographer.py` uses stdlib only, deterministic sorting, `os.walk(..., followlinks=False)`, per-root coverage, missing-root reporting, and a `.partial` file followed by `os.replace`. | Android/Termux-compatible local scanning is practical; coverage must be visible; same-directory replacement is a sensible commit primitive. | AD-3, AD-4, AD-8, AD-9 |
| `a9-cartographer/README.md` explicitly frames the tool as read-only and its duplicate detection as an aid rather than proof. | Preserve the “observed fact versus heuristic” distinction. | AD-4, provenance/error conventions |
| `a9-cartographer/map-db.py` has a stdlib SQLite store, import history, snapshots, an idempotent event ID, and event-stream ingestion. | SQLite and replay/idempotency are viable local building blocks. | AD-2 and AD-3, but only as inspiration |
| `CodeCity/core/indexer.py` is a small local SQLite ledger; `CodeCity/engine/dashboard.py` is a read-only terminal health/status reader. | Local ledger and read-only observability have precedent. | AD-2, AD-7, AD-9 |

## Material gaps and contradictions

### 1. Existing Cartographer is a project manifest, not the spine’s file-state snapshot engine

`cartographer.py` discovers *candidate project directories* using broad markers such as `README.md`, `Makefile`, or `package.json`, plus a content-tier heuristic. It skips the scan root as a project, prunes a large fixed set of directories (including `.git`, `node_modules`, `dist`, `build`, and `.cache`), caps per-project traversal at depth 12, and deduplicates candidate directories by `realpath`.

This cannot substantiate AD-4’s proposed whole-root, root-relative file inventory: it neither records every regular file as a state row nor records per-file SHA-256, per-file mtime, file absence/removal, scan completeness, hard-link treatment, or a versioned profile. Its `mtime` is the project directory mtime. Its content fingerprint is only paths, sizes, and the first 512 bytes of at most 40 files, truncated to 16 hex characters. The README accurately labels duplicate groups a similarity aid, not identity proof.

**Implication:** retain traversal/reporting discipline, but build a separate full file-state scanner. Explicitly choose initial exclusions; they cannot silently inherit Cartographer’s large prune list.

### 2. Project identity semantics differ

AD-4 says to classify a Project at the nearest `.git` file/directory. Actual Cartographer classifies directories from many markers or merely author-looking files; it treats `.git` as a marker but only sets `is_git` when `.git` is a directory. It preserves nested candidates and later annotates their nearest candidate ancestor. A linked worktree/submodule-style `.git` file therefore does not satisfy its actual `is_git` check.

**Implication:** state whether V1 includes worktree `.git` files; do not describe Cartographer’s model as nearest-git classification.

### 3. Atomic replacement exists, but the durability protocol does not

Cartographer writes `<out>.partial` then calls `os.replace`; it does not flush or `fsync` the file or directory. `map-db.py` appends JSONL events directly with `open(..., "a")`, with no atomic replacement, locking, or fsync.

**Implication:** AD-3 is a deliberate strengthening, not an existing capability. Add the declared flush/fsync and directory-sync behavior, and use unique temporary names rather than Cartographer’s fixed `.partial` name when concurrent execution is possible.

### 4. Map DB is import-oriented and does not make SQLite canonical over JSONL

`map-db.py import` deletes and replaces the `projects` table from a JSON manifest, then records a `runs` row. JSONL is a separate common-tongue stream: events are appended directly by `emit_event`, and `ingest` later reads every `*.jsonl` stream file into SQLite idempotently by `event_id`. It has no event watermark, deterministic SQLite-to-JSONL export, stale-projection detection, or recovery rebuild. `cmd_sql` also passes arbitrary SQL to SQLite despite its help text calling it a raw read query, so it is not a read-only query boundary.

**Implication:** AD-2 reverses the present flow and needs a fresh schema/exporter, not a wrapper around `map-db.py`. Keep raw SQL outside a restricted consumer surface.

### 5. CodeCity’s documented dual-write claim is not established by the inspected code

`CodeCity/docs/architecture.md` says events are simultaneously appended to `logs/events.log` and committed to SQLite. The inspected `core/indexer.py` only initializes/inserts SQLite rows. The inspected `engine/dashboard.py` only counts SQLite and JSONL independently; it neither correlates event IDs nor detects/repairs divergence. No transaction spans the two stores.

**Implication:** do not cite CodeCity as proof of reliable dual-write. It supports the spine’s decision to reject cross-store atomicity and make SQLite canonical with a repairable projection.

### 6. There is no current write gate or agent adapter

None of the inspected Cartographer or CodeCity files performs expected hash-plus-mtime validation, persists `applying/verified/failed/unknown` state, or mediates file create/replace/delete. Cartographer’s stated contract is read-only. CodeCity’s `processed` flag is queue status, not mutation provenance. Its SQLite event rows have auto-increment IDs, no request UUID, and no target-state verification.

**Implication:** AD-5 is wholly greenfield. Keep the adapter request protocol generic, but do not claim a compatible layer already exists.

### 7. `valet` currently distributes credentials into the child environment

The named `~/.local/bin/valet` is a Bash launcher. It reads `~/.concierge/vault.json` using `jq`, exports `OPENROUTER_API_KEY`, `OPENAI_API_KEY`, `MISTRAL_API_KEY`, `ANTHROPIC_API_KEY`, `GROQ_API_KEY`, `GEMINI_API_KEY`, and `GOOGLE_GENERATIVE_AI_API_KEY`, then `exec`s its argument vector. Several variables fall back to the OpenRouter key.

This conflicts with any interpretation that launching through valet keeps provider credentials out of the Codex subprocess environment. It also does not configure Codex’s filesystem sandbox, approvals, MCP server, or write restrictions; it is only an environment-setting exec wrapper.

**Implication:** AD-6 correctly says valet is not the safety boundary, but it is a launcher compatibility constraint. Meeting its credential-minimization rule requires an explicitly approved scoped wrapper or valet change; never log the inherited environment. Sandbox/MCP enforcement remains an implementation-time verification gate.

### 8. Browser/dashboard status is less capable than the proposed browser adapter

The inspected CodeCity dashboard is a terminal-printing script. It reads three local files, reports counts and recent SQLite events, and has no HTTP server, loopback binding, query API, or current-projection freshness signal.

**Implication:** it is precedent for read-only diagnostics, not evidence that R4’s browser surface exists. The browser adapter remains greenfield and needs tests/configuration for no-mutation and loopback-only behavior.

## Implementation guardrails derived from reality

1. Preserve Cartographer’s visible missing-root/coverage reporting, but add explicit partial/unavailable accounting before removals are marked.
2. Keep the proposed SQLite-first event model; do not adopt CodeCity’s claimed dual-write or Map DB’s append-then-ingest flow as a reliability mechanism.
3. Maintain Cartographer’s conservative duplicate language. A V1 SHA-256 evidence record supports content facts, but repository/project sameness remains a separate decision.
4. Treat direct filesystem writes, local MCP availability, Codex sandbox behavior on Termux, and `valet` credential exposure as acceptance criteria to test—not premises already satisfied by brownfield tools.
