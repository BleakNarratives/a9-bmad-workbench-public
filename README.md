# a9-bmad-workbench-public — documentation hub

This repository is the **documentation and decision hub** for the Local Codebase Workbench. It
contains no application code yet. The Python implementation described here lives on the operator's
Samsung Tab A9 (Termux) and is brought in through [component intake](_bmad-output/COMPONENT_INTAKE.md).

Status as of **2026-12-04**: architecture spine `adopted`; Explorer surface **proposed** (AMD-1); doc set reconciled; `docs/` mirror removed (it had drifted). A device audit of the A9 (`~/bmad_v1_audit.txt`) has been read: the implementation, the sprint record and the three upstream briefs all exist on-device. See [Repos on the device](#repos-on-the-device-consolidation-evidence).

## How to read this repo

Read in this order. Every document builds on the one above it.

| # | Document | Purpose | Status |
| --- | --- | --- | --- |
| 0 | [`_bmad-output/DO_THIS.md`](_bmad-output/DO_THIS.md) | Device/handoff checklist and immediate to-dos | live |
| 1 | [`initiative-prototype-ecosystem.md`](_bmad-output/initiative-prototype-ecosystem/initiative-prototype-ecosystem.md) | Outcome, R1–R6 requirements, boundaries, tracer path | adopted |
| 2 | [`prd-local-codebase-workbench.md`](_bmad-output/initiative-prototype-ecosystem/prd-local-codebase-workbench.md) | FR-1…FR-12, NFR-1…NFR-11, SM-1…SM-7 | final |
| 3 | [`prd-addendum.md`](_bmad-output/initiative-prototype-ecosystem/prd-addendum.md) | Locked owner decisions: scan profile, gate contract, CLI rules | final |
| 4 | [`architecture-local-codebase-workbench.md`](_bmad-output/initiative-prototype-ecosystem/architecture-local-codebase-workbench.md) | Spine: AD-1…AD-9 invariants, stack, structural seed | adopted |
| 5 | [`architecture-amendment-01-explorer-surface.md`](_bmad-output/initiative-prototype-ecosystem/architecture-amendment-01-explorer-surface.md) | **AMD-1**: first-class read-only Explorer; supersedes AD-7 and the NFR-1 presentation clause | **proposed** |
| 6 | [`arch-reconcile-ticket.md`](_bmad-output/initiative-prototype-ecosystem/arch-reconcile-ticket.md) · [`arch-reconcile-prd.md`](_bmad-output/initiative-prototype-ecosystem/arch-reconcile-prd.md) · [`arch-reconcile-brownfield.md`](_bmad-output/initiative-prototype-ecosystem/arch-reconcile-brownfield.md) | Gap analyses: ticket↔spine, PRD↔spine, spine↔actual local code | review record |
| 7 | [`ARCH_REVIEW_V1.md`](_bmad-output/initiative-prototype-ecosystem/ARCH_REVIEW_V1.md) | Architecture gate results AD-1…AD-9 | review record |
| 8 | [`V1_1_BACKLOG.md`](_bmad-output/initiative-prototype-ecosystem/V1_1_BACKLOG.md) | V1.1 epics and stories (3 epics, 6 stories) | ready |
| 9 | [`BMAD_FINISHER_CHECKLIST.md`](_bmad-output/initiative-prototype-ecosystem/BMAD_FINISHER_CHECKLIST.md) | V1 closeout checklist and runtime telemetry | closeout |
| 10 | [`initiative-memlog.md`](_bmad-output/initiative-prototype-ecosystem/initiative-memlog.md) · [`arch-memlog.md`](_bmad-output/initiative-prototype-ecosystem/arch-memlog.md) | Decision/requirement logs, newest entries at the end | log |
| — | [`_bmad-output/COMPONENT_INTAKE.md`](_bmad-output/COMPONENT_INTAKE.md) | **Slot register** for components pulled in from the A9 | live |

## Not vendored here (located on the A9, 2026-12-04 audit)

None of these are missing. They are **not mirrored into this repository**, and each has a confirmed
on-device path from `~/bmad_v1_audit.txt`. Until a file is actually received, any claim resting on
it stays unverified in-repo.

| Artifact | Device path | Status | Impact |
| --- | --- | --- | --- |
| `sprint-status.yaml` | `~/a9-bmad-workbench-v1/sprint-status.yaml` (duplicate at `~/sprint-status.yaml`) | **received, transcribed** → [`_bmad-output/evidence/sprint-status.yaml`](_bmad-output/evidence/sprint-status.yaml), sha256 `706f1a02…` | Resolved: 10/10 stories `Completed`. Digest is of the device file, not the transcription. |
| `brief-prototype-ecosystem/brief-prototype-ecosystem.md` | `~/_bmad-output/initiative-prototype-ecosystem/brief-prototype-ecosystem/` | **located**, contents not received | PRD §0 provenance. |
| `brief-prototype-ecosystem/addendum.md` | same directory on device (not listed separately in the audit) | **presumed**, unconfirmed | PRD §0 provenance. |
| `prototype-ecosystem/prototype-ecosystem-landscape.md` | `~/_bmad-output/prototype-ecosystem/prototype-ecosystem-landscape.md` | **located**, contents not received | PRD §0 provenance. |
| Implementation | `~/a9-bmad-workbench-v1/core/workbench_app.py` + `core/test_workbench.py` (1.1 MB tree) | **shape received** (366 lines, `WorkbenchApp`, `main()`); body not yet | Every AD describes this code. Nothing here is runnable. |
| `a9-cartographer/`, `CodeCity-Bench/` | `~/a9-cartographer/`, `~/CodeCity-Bench/` | **located** | Brownfield evidence for `arch-reconcile-brownfield.md`. |

The device's own layout is flatter than the paths this repo's documents assumed: on the A9 the
spine sits at `initiative-prototype-ecosystem/architecture-local-codebase-workbench/architecture-local-codebase-workbench.md`
(a real subdirectory, not a typo) and the PRD at `initiative-prototype-ecosystem/prd-local-codebase-workbench/prd-local-codebase-workbench.md`.
The links here point at the flattened copies in `_bmad-output/initiative-prototype-ecosystem/`.

## Repos on the device (consolidation evidence)

The audit found **six copies** of this document set on the A9, which is precisely the scattered-copy
problem the PRD exists to solve (open question §9.5: which repo is canonical).

**Caveat on this table.** Pass 1 was `-maxdepth 4` with a five-name filter. It never saw
`/storage/emulated/0/ChronoScouts` (zero hits — and V1.1 Epic 2 depends on it), anything below depth
4, or any directory size. Read it as partial coverage. See the coverage table in
[`COMPONENT_INTAKE.md`](_bmad-output/COMPONENT_INTAKE.md#coverage-of-the-audit-so-far-honest-accounting)
and pass 2: [`scripts/a9-audit-pass2.sh`](scripts/a9-audit-pass2.sh).

| Path | Contains | Proposed role |
| --- | --- | --- |
| `~/a9-bmad-workbench-v1` | code (`core/`), `sprint-status.yaml`, `BUILD_STATE.md`, docs | **canonical implementation home** — this is the one with everything |
| `~/a9-bmad-workbench-public` | docs only, still carries the stale `docs/` mirror | **this repo's device clone** — pull to sync |
| `~/bmad_handoff` | `DO_THIS.md` only | handoff note, fold in and retire |
| `/storage/emulated/0/RootBase/bmad_handoff` | docs + `.bak` copies | snapshot, read-only |
| `/storage/emulated/0/RootBase/moto-a9-bmad-0001` | `core/workbench_app.py`, `test_workbench.py` | second code copy — fingerprint it against v1 before trusting either |
| `~/_bmad-output` | full original tree incl. the `brief-prototype-ecosystem/` subdirs | **upstream source of the docs** — vendor from here |

Recommendation for PRD §9.5: `a9-bmad-workbench-v1` is canonical for code, this repo is canonical
for reviewed docs. `moto-a9-bmad-0001` must be compared by hash before anything is deleted — the
PRD forbids automatic cleanup, and two `workbench_app.py` files is exactly the case where a human
decides.

## Where components plug in

Everything pulled from the A9 — repos, scripts, panels, model manifests — registers in
[`_bmad-output/COMPONENT_INTAKE.md`](_bmad-output/COMPONENT_INTAKE.md) against one of eight slots
(S1 scan · S2 store · S3 provenance/gate · S4 read API · S5 Explorer panels · S6 benchmark · S7
Code City/WhorlBus mirror · S8 content/assets). Nothing executes on intake; digests first, then a
slot, then it is wired.

## Table of changes

- **2026-12-04** — AMD-1 drafted (Explorer surface, supersedes AD-7 + NFR-1 presentation clause); stale `docs/` mirror removed; dead internal links repaired; `sprint-status.yaml` gap recorded; component intake register created; this hub created.
- **2026-12-04 (evidence)** — `sprint-status.yaml` received and vendored to `_bmad-output/evidence/`; 10/10 stories confirmed Completed. `BUILD_STATE.md` received: V1.1 Epics 1–3 adapters self-reported done, so `V1_1_BACKLOG.md` now carries a status correction. `workbench_concept.html` captured as the Explorer's starting aesthetic. AMD-1 §10 records recommended answers to all three open questions.
- **2026-12-04 (pass 2)** — `scripts/a9-audit-pass2.sh` added: depth 6, 19 name patterns, state-DB / model-blob / port / git-remote inventory. Registers R-17…R-20 opened for ChronoScouts, `CCB_clean`, `workbench_architecture.md` and the Swarmulacrum manifest — all `unscanned`.
- **2026-12-04 (later)** — A9 audit read. Corrected the record: `sprint-status.yaml`, the three upstream briefs and the implementation all **exist on-device** — they were never missing, only unmirrored. Added the consolidation table above and the priority paste queue in the intake register.
