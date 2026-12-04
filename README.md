# a9-bmad-workbench-public — documentation hub

This repository is the **documentation and decision hub** for the Local Codebase Workbench. The
Python implementation described here lives on the operator's Samsung Tab A9 (Termux) and is brought
in through [component intake](_bmad-output/COMPONENT_INTAKE.md). The one exception is a **transfer
crate**: [`adapters/read_api/`](adapters/read_api/), the stdlib `GET`-only read API that AMD-1 AD-11
requires. Its canonical home is `~/a9-bmad-workbench-v1/adapters/read_api/` on the A9; it is
authored and tested here because its first contract tests need no device state, and it moves by
copying the directory.

Status as of **2026-12-04**: architecture spine `adopted`; **AMD-1 `adopted`** with its §10 answers
taken as written (loopback unauthenticated / `--expose` needs a `0600` bearer token; sizes and
hashes but never contents; Python floor 3.11); read API green on T-AMD1-1/-5/-6 and on all twelve
routes through the success path against a bound-store stub, still no UI; doc set reconciled; `docs/`
mirror removed (it had drifted). A device audit of the A9
(`~/bmad_v1_audit.txt`) has been read: the implementation, the sprint record and the three upstream
briefs all exist on-device. See [Repos on the device](#repos-on-the-device-consolidation-evidence).

## How to read this repo

Read in this order. Every document builds on the one above it.

| # | Document | Purpose | Status |
| --- | --- | --- | --- |
| 0 | [`_bmad-output/DO_THIS.md`](_bmad-output/DO_THIS.md) | Device/handoff checklist and immediate to-dos | live |
| 1 | [`initiative-prototype-ecosystem.md`](_bmad-output/initiative-prototype-ecosystem/initiative-prototype-ecosystem.md) | Outcome, R1–R6 requirements, boundaries, tracer path | adopted |
| 2 | [`prd-local-codebase-workbench.md`](_bmad-output/initiative-prototype-ecosystem/prd-local-codebase-workbench.md) | FR-1…FR-12, NFR-1…NFR-11, SM-1…SM-7 | final |
| 3 | [`prd-addendum.md`](_bmad-output/initiative-prototype-ecosystem/prd-addendum.md) | Locked owner decisions: scan profile, gate contract, CLI rules | final |
| 4 | [`architecture-local-codebase-workbench.md`](_bmad-output/initiative-prototype-ecosystem/architecture-local-codebase-workbench.md) | Spine: AD-1…AD-9 invariants, stack, structural seed | adopted |
| 5 | [`architecture-amendment-01-explorer-surface.md`](_bmad-output/initiative-prototype-ecosystem/architecture-amendment-01-explorer-surface.md) | **AMD-1**: first-class read-only Explorer; supersedes AD-7 and the NFR-1 presentation clause | **adopted** 2026-12-04 |
| 6 | [`arch-reconcile-ticket.md`](_bmad-output/initiative-prototype-ecosystem/arch-reconcile-ticket.md) · [`arch-reconcile-prd.md`](_bmad-output/initiative-prototype-ecosystem/arch-reconcile-prd.md) · [`arch-reconcile-brownfield.md`](_bmad-output/initiative-prototype-ecosystem/arch-reconcile-brownfield.md) | Gap analyses: ticket↔spine, PRD↔spine, spine↔actual local code | review record |
| 7 | [`ARCH_REVIEW_V1.md`](_bmad-output/initiative-prototype-ecosystem/ARCH_REVIEW_V1.md) | Architecture gate results AD-1…AD-9 | review record |
| 8 | [`V1_1_BACKLOG.md`](_bmad-output/initiative-prototype-ecosystem/V1_1_BACKLOG.md) | V1.1 epics and stories (3 epics, 6 stories) | ready |
| 9 | [`BMAD_FINISHER_CHECKLIST.md`](_bmad-output/initiative-prototype-ecosystem/BMAD_FINISHER_CHECKLIST.md) | V1 closeout checklist and runtime telemetry | closeout |
| 10 | [`initiative-memlog.md`](_bmad-output/initiative-prototype-ecosystem/initiative-memlog.md) · [`arch-memlog.md`](_bmad-output/initiative-prototype-ecosystem/arch-memlog.md) | Decision/requirement logs, newest entries at the end | log |
| 11 | [`DECISIONS.md`](DECISIONS.md) | **The decision log**: numbered, immutable, one paragraph each, naming the file and test that implement it. New decisions go here, not in a memlog. | live |
| — | [`_bmad-output/COMPONENT_INTAKE.md`](_bmad-output/COMPONENT_INTAKE.md) | **Slot register** for components pulled in from the A9 | live |

## The read API crate

| File | Role |
| --- | --- |
| [`adapters/read_api/config.py`](adapters/read_api/config.py) | Exposure rules from AMD-1 §10 Q1: loopback default; `--expose` requires a `0600` owner-only token file; the token is compared with `secrets.compare_digest` and accepted only in `Authorization: Bearer`. |
| [`adapters/read_api/store.py`](adapters/read_api/store.py) | Read-only store seam. `UnboundStore` reports `snapshot.status: "unavailable"` so nothing can be invented; `ReadOnlySqlite` opens `mode=ro` + `PRAGMA query_only` and exposes no write method. |
| [`adapters/read_api/server.py`](adapters/read_api/server.py) | AD-11's twelve routes, the provenance envelope, the `GET`/`HEAD`/`OPTIONS` allowlist, `405` + error envelope for everything else, AD-12 headers. |
| [`adapters/read_api/__main__.py`](adapters/read_api/__main__.py) | `python3 -m adapters.read_api [--port N] [--expose --token-file PATH]`. |
| [`adapters/read_api/test_read_api.py`](adapters/read_api/test_read_api.py) | 36 `unittest` contract tests, including all twelve routes through the success path: `python3 -m unittest adapters.read_api.test_read_api -v`. |
| [`adapters/read_api/test_fixture_contract.py`](adapters/read_api/test_fixture_contract.py) | 13 tests that rehearse T-AMD1-2 (route half), T-AMD1-3 and T-AMD1-4 through the real HTTP envelope against [`fixtures/a9-report.json`](adapters/read_api/fixtures/a9-report.json). **Not the D-10 gate** — see the fixture README. |

Green: **T-AMD1-1** (verb allowlist, no store write surface, read-only SQLite handle), **T-AMD1-5**
(default bind `127.0.0.1`, `exposure: loopback` in meta), **T-AMD1-6** (`--expose` refuses without a
`0600` token; bearer required; query-string tokens rejected). All twelve routes are also exercised
through the success path against `StubBoundStore`, which pins the contract in `store.py`'s docstring
— but a stub is not evidence: T-AMD1-2/-3/-4 still need the store bound to `core/`, and T-AMD1-7/-8
need a bundle that does not exist yet.

What *is* runnable today is a rehearsal: `adapters/read_api/fixtures/a9-report.json` is a committed
device report, and `test_fixture_contract.py` runs 13 tests against it through the same routes —
ordering and counts, caps reported beside the lists they capped, an absent root reported absent,
and a stale projection carried in the envelope rather than served as current. T-AMD1-2's terminal
half is skipped by name because a fixture has no terminal search to compare against. **A fixture is
a file someone typed; it is not the gate.** Passing these tests does not satisfy D-10, and the
`/api/v1/meta` response says `store: fixture` so a screenshot cannot be mistaken for one.

## The device report (`a9-report.json`)

`bash scripts/a9-audit-pass2.sh` writes `~/a9-report.json` and prints the identical document on
stdout, so a paste is exact. It replaces terminal scrollback as the evidence format for device
state: sorted, capped, and with every cap recorded next to the list it capped. It **discovers**
`*.db` / `*.sqlite` / `*.sqlite3` under `~/a9-bmad-workbench-v1` and `/storage/ED7B-AD5A` instead of
assuming `./state.db`, opens each through `file:...?mode=ro` plus `PRAGMA query_only`, and finds the
DDL by searching the workbench source for `CREATE TABLE` — which answers `sqlite3 state.db .schema`
returning nothing when no database exists yet. A 0-byte `state.db` is reported and removed rather
than interrogated. Field guide and device rules: [`GEMINI.md`](GEMINI.md).

## Tools

| Path | Role |
| --- | --- |
| [`tools/foliolite/index.html`](tools/foliolite/index.html) | **FolioLite** — a single-file visual document composer for assembling the brief's sheets: free-positioned blocks, a tagged `.folio.json` project (`"format": "folio/1"`, tagless files read as v1), a debounced IndexedDB draft offered back after a reload, a text-only `.md` export that names the pictures it leaves behind, and print-to-PDF. Loads an `a9-report.json` as one district section per database (or scanned root), each with a render-sized hole, without touching the project format. No framework, no build step, no network, no store, so `D-9`/`D-10` do not gate it (`D-17`). Narrow screens get the inspector as a drawer; the credit stays on screen and never prints onto a sheet. |

**Checks.** `scripts/test-motion.sh` runs both motion suites in one command — `explorer/src/motion/spring.test.mjs` and the parity pin at `tools/foliolite/spring.parity.test.mjs` — and exits non-zero if FolioLite's inlined constant drifts from the module. `./scripts/print-proof.sh` renders the sheet with a local Chrome, reads the PDF it produced and fails on anything but US Letter, the expected page count and a full-page `#0b0e14` bleed; with no Chrome on the machine it exits 2 and says it did not run, rather than passing. `./scripts/check-all.sh` runs all three gates — motion, the Python suite and the print proof — in one command and reports `NOT RUN` with exit 2 if a gate could not run, so a skipped print check never reads as green.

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

**Caveat on this table.** Pass 1 was `-maxdepth 4` with a five-name filter, so it could not see below
depth 4, any directory size, or `/storage/emulated/0/ChronoScouts` — which turns out not to exist at
all; ChronoScouts is at `~/ChronoScouts` and on the microSD. Pass 2 followed: depth 6, 19 patterns,
per-root counts, transcribed at
[`_bmad-output/evidence/a9-audit-pass2.md`](_bmad-output/evidence/a9-audit-pass2.md) — 3,577 matches in
`RECOVERY_ZONE`, 287 in `RootBase`, 1,701 on the microSD. `r26` (15 GB) plus `root_2026` (36 GB) make
that 51 GB of scan target rather than the few GB this table implied. Both passes remain metadata-only,
and pass 2 read no file contents. See the coverage table in
[`COMPONENT_INTAKE.md`](_bmad-output/COMPONENT_INTAKE.md#coverage-of-the-audits-honest-accounting).

| Path | Contains | Proposed role |
| --- | --- | --- |
| `~/a9-bmad-workbench-v1` | code (flat `core/`: `workbench_app.py`, `test_workbench.py`, `write_gate.py`), `state.db`, `event_log.jsonl`, `files_projection.jsonl`, `sprint-status.yaml`, `BUILD_STATE.md`, docs. **Git repo, `main`, remote `BleakNarratives/a9-bmad-workbench-v1`, 1 dirty file** | **canonical implementation home** — this is the one with everything, and the transfer channel is `git`, not copying files over the top |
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
- **2026-12-04 (adopted)** — AMD-1 adopted with the §10 answers as written; AD-7 marked `superseded`, the Amendment Register and `ARCH_REVIEW_V1.md` updated, adoption recorded in `initiative-memlog.md` #25 and `arch-memlog.md`. Added the `adapters/read_api/` skeleton (30 passing tests, after pruning four unreachable surfaces before transfer). Pass 2 also settled the layout question: the device uses a flat `core/`, so the read API is a new sibling adapter, not a package inside core.
- **2026-12-04 (pass 2 complete)** — audit transcribed to `_bmad-output/evidence/a9-audit-pass2.md`: 3,577 / 287 / 1,701 matches, 51 GB on the microSD. Three record corrections — the `0.0.0.0:5173` launcher is *configured but not running* (empty port inventory), ChronoScouts was always at `~/ChronoScouts` and on the microSD rather than the root that was scanned, and the microSD's “model blobs” are tokenizer vocabs plus 135-byte placeholders. Also recorded: `a9-bmad-workbench-v1` has its own GitHub remote, so code lands there by commit (R-25), and every microSD state DB is `root:media_rw 0770` with unverified content access (R-28). Register extended to R-29.
- **2026-12-04 (contract + report)** — All twelve read-API routes now run through the success path in tests via `StubBoundStore`, pinning the contract `store.py` documents (36 tests). `scripts/a9_report.py` replaces the raw-text audit with one `a9-report.json`: discovered databases, read-only URIs, DDL found in source, bounded row counts, reported phantoms. Added `DECISIONS.md` as the thin immutable decision log and `GEMINI.md` as the device-side contract.
- **2026-12-04 (FolioLite)** — `tools/foliolite/index.html` added, reviewed in a real browser and repaired: text blocks could not be clicked into without dragging, image resize handles were clipped out of existence, print was not letter-accurate and emitted a trailing blank page, inverting the page left text invisible, there was no undo, and the `.md` export dropped every image. Also: `− Last Page` can no longer touch page 1 and asks before discarding a page that still holds blocks; the inspector is a drawer below 1100 px so the Tab A9 in portrait keeps its canvas. Recorded as `D-17`.
