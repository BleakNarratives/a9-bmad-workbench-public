# PRD Reconciliation — Local Codebase Workbench

Inputs checked: `prd-local-codebase-workbench.md` and `addendum.md` against `architecture-local-codebase-workbench.md` (2026-11-25). The principal product choices land: local standard-library core; read-only scans; SQLite/JSONL state; terminal-primary, loopback read-only browser; scan profile; benchmark-before-budgets; Codex/`valet`; event-first, fail-closed gated writes; and no automatic cleanup.

## Requirements or constraints not yet bound

- **Write-gate request contract is incomplete.** The addendum requires request ID, wrapper/session IDs, normalized absolute target, explicit create/replace/delete payload rules, existing-symlink resolution before Root containment, and rejection of out-of-root/unsupported requests. AD-5 names operations and baseline checks but does not bind those fields or the containment algorithm. In particular, it requires an expected mtime although the addendum's listed request fields provide only expected SHA-256.
- **Snapshot selection is underspecified.** FR-2/4 and NFR-7 require partial/interrupted scans not to replace the last complete snapshot, and comparisons to use the latest and prior *complete* snapshots. AD-4 prevents removals from an incomplete scan, but does not say which snapshot is current/selectable after a partial or interrupted run.
- **Terminal interaction contract is not carried.** The architecture makes the CLI primary and complete, but does not bind the PRD's case-insensitive basename/path substring search, normalized-path ordering, pagination/count, explicit empty state, immediate-child project view, path-based deeper navigation, stale/partial header, or no-colour/narrow-screen legibility. These can drift across terminal implementations.
- **Provenance-to-observation linkage is not explicit.** FR-3/9/11 require a file to exist only after scan observation or a successful write followed by disk verification, and change/history records to link observations and matching wrapper events. AD-5 verifies resulting disk state, but no invariant binds inventory/observation IDs and event/snapshot linkage.

## Contradictions / ambiguities

- The addendum is internally inconsistent: it repeatedly locks Codex through `valet` as the first supported CLI, then says “the first supported agent CLI remains an open product-owner choice.” AD-6 adopts the former. Treat Codex/`valet` as locked unless the product owner revises the addendum.
- The PRD requires stale comparison on both SHA-256 and mtime; the addendum request schema omits expected mtime. AD-5 follows the PRD but leaves the transport representation undefined. This must be reconciled before implementing the adapter.
- The addendum calls JSONL an event *projection*, while FR-12 says the browser reads the same SQLite index and JSONL event records. AD-2 makes SQLite canonical and JSONL repairable, which is compatible only if browser behavior with a stale/rebuilt projection is specified (the conventions say visibly marked stale, but not the query/consistency rule).

## Remaining assumptions / open items

- AD-2's SQLite-canonical/JSONL-projection choice is still marked `[ASSUMPTION]`; it needs product-owner adoption because the PRD describes a “user-selected SQLite/JSONL substrate.”
- Minimum Python version, Chromebook RSS support, numeric scan/RSS budgets, additional exclusions, canonical demo repository/projects, and Termux read-only-sandbox/MCP enforcement remain properly deferred.
- Define whether wrapper request content may be transiently passed to the gate but never stored in events; AD-6/consistency conventions prohibit logging source contents, while the addendum requires proposed content in create/replace requests.
