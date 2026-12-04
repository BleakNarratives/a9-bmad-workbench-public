---
title: Local Codebase Workbench V1.1 PO Backlog
status: ready
created: 2026-11-29T10:07:00Z
scope: post-v1-freeze
---
# Local Codebase Workbench V1.1 Backlog (PO Sliced)

Frozen V1 hexagonal core (`codebase_workbench/core/`, `ports/`, SQLite canonical store) remains untouched.

> **Status correction 2026-12-04.** `a9-bmad-workbench-v1/BUILD_STATE.md` (sha256 `da63c59a…`) lists
> chains 4, 5 and 6 — the Gemini CLI adapter, the ChronoScouts connector and the WhorlBus emitter — as
> `[x]`, each with a verification command recorded as passing. If that holds, **the stories below are
> implemented, not ready**, and this file's `status: ready` is stale. It is self-reported and the code is
> not in this repository, so nothing here is verified. Treat this backlog as the **specification** for
> Epics 1–3 and a **work queue** for nothing, until the adapters are read.

## Epic 1: Native Gemini CLI Adapter (`adapter-gemini-cli`)
- **Story 1.1:** Implement read-only workspace inspection bridge using `gemini -p` with `gemini-3.1-flash-lite` default and `~/.concierge/vault.json` key resolution.
- **Story 1.2:** Enforce write-gate parity with AD-6 so all file mutations route through explicit human confirmation or `advisory-only` diff proposals.

## Epic 2: ChronoScouts Ingestion & Decay Hooks (`adapter-chronoscouts`)
- **Story 2.1:** Add read-only SQLite connector polling `scout_rag_store.db` 72-hour temporal decay signals into Workbench project context cards.
- **Story 2.2:** Surface SEC EDGAR / CISA KEV / BGP anomaly correlations alongside local repo file manifests without mutating ChronoScouts tables.

## Epic 3: WhorlBus Deterministic Event Emission (`adapter-whorlbus`)
- **Story 3.1:** Emit deterministic JSONL lifecycle events (`workbench.scan.completed`, `workbench.advisory.proposed`) onto `WhorlBus`.
- **Story 3.2:** Map spatial depth metadata (`Over-standing`, `Under-standing`, `Inner-standing`) for Code City / Whorl Outerface consumption.
