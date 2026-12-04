# DECISIONS

The decisions in force, one paragraph each. **Immutable**: a decision is superseded by a higher
number, never edited into agreement with hindsight. If the code and an entry disagree, the entry is
wrong until the code changes or a new entry says otherwise.

This file replaces the memlog as the place a *new* decision is recorded. The memlogs in
`_bmad-output/initiative-prototype-ecosystem/` stay as the historical record of how the set was
reached; they stop being the place to add one.

**To add one:** append `D-N` — the decision in one sentence, then *Impl:* (file that enforces it)
and *Test:* (test that fails without it). If it changes an earlier entry, add "supersedes D-M". No
entry without a test or an explicit `Test: none — why`.

| # | Decision | Impl | Test |
| --- | --- | --- | --- |
| D-1 | The Explorer is a first-class read surface, and one versioned read API is its only door to inventory. It never opens SQLite, reads JSONL, shells out or imports `core/`. | `adapters/read_api/server.py` (`ROUTES`) | `BoundStoreContractTests.test_meta_reports_a_bound_store_and_all_twelve_routes` |
| D-2 | Read-only by construction: the verb allowlist is `GET`/`HEAD`/`OPTIONS`, no route name implies mutation, and no write/move/delete/merge/agent-run route exists. | `server.py` (`VERBS`, `_refuse_verb`), `store.py` | `VerbAllowlistTests` |
| D-3 | Honest emptiness: an unbound store answers `503 store_unbound` on every data route. It never returns `200` with `[]`, because an empty inventory and an unknown inventory are different claims. | `server.py` (`_require_bound`) | `NoWriteTests.test_data_routes_refuse_to_invent_an_empty_inventory` |
| D-4 | Loopback is the default and needs no authentication: the OS socket boundary is the boundary. | `config.py` (`build_config`) | `LoopbackDefaultTests` |
| D-5 | `--expose` is impossible without a `0600`, owner-owned, single-value token file; the token travels only in `Authorization: Bearer`, is compared with `secrets.compare_digest`, is never logged or echoed, and the server never terminates TLS. A tailnet or a TLS-terminating proxy is the only documented non-loopback path. | `config.py`, `server.py` (`_authorize`) | `ExposureAuthTests` |
| D-6 | Size and mtime are always present; `sha256_short` is 12 hex in lists and the full 64-char digest in detail; file contents are never served. | `store.py` contract | `StubBoundStore.files` / `.file_detail` |
| D-7 | Python floor is 3.11 with no 3.12+ syntax or APIs, tested on later interpreters. | all of `adapters/` | `ast.parse(..., feature_version=(3, 11))` |
| D-8 | The read API lives on the tablet at `~/a9-bmad-workbench-v1/adapters/read_api/`; it is authored here as a transfer crate and moves by `git`, never by copying over a working tree. | this repo → `a9-bmad-workbench-v1` | `git status --short` on the device |
| D-9 | No static-serving route until an `explorer/dist/` bundle exists. A route with nothing to serve is a lie in the route list. | `server.py` (absent, deliberately) | `VerbAllowlistTests.test_route_table_has_no_mutating_name` |
| D-10 | No Explorer UI until T-AMD1-2/-3/-4 pass against a bound store. A tested door onto a wall is not a product. | `ARCH_REVIEW_V1.md` gate | `BoundStoreContractTests` (stub only, not real state) |
| D-11 | The device layout is a flat `core/`; `adapters/` is a new sibling of it, not a package inside it. | `store.py`, deployment note | n/a — layout fact |
| D-12 | The bound-store contract is described once, in `store.py`'s docstring, and pinned by tests. It is not restated as stub methods that no route can reach. | `store.py` | `BoundStoreContractTests.test_all_eleven_inventory_methods_are_reached` |
| D-13 | `a9-report.json` is the evidence format for device state. Raw pasted scrollback is not accepted for a claim the report can answer. | `scripts/a9_report.py` | self-test on a synthetic device tree |
| D-14 | SQLite is only ever opened as `file:...?mode=ro` with `PRAGMA query_only`, after an existence check. A 0-byte database is deleted as a phantom, not interrogated — and reported when it is. | `scripts/a9_report.py` (`describe_database`, `clean_phantoms`) | self-test: DB digest unchanged, phantom removed |
| D-15 | Documents are a view of decisions and code. `DECISIONS.md` plus the tests is the source; epics, stories, memlogs and registers are generated or historical, and none of them is edited to record a new decision. | this file | n/a — process |
| D-16 | `GEMINI.md` is tracked on the device, so `git status` stays clean and the device agent reads the same rules the repo does. | `GEMINI.md` | `git status --short` |
| D-17 | FolioLite is a standalone document composer with no store, no network and no read-API dependency, so it does not wait on the store binding. Its credit lives in the app chrome and never prints onto a sheet: the operator's document is not a place for a signature. | `tools/foliolite/index.html` | browser pass 2026-12-04 (18 blocks, undo, resize, print rules, drawer) |
| D-18 | A FolioLite sheet is authored in sheet pixels (816 x 1056) and that is the only coordinate space. Fitting the viewport scales two wrapper elements, never the blocks, so a project saved on the Tab A9 opens byte-identical on a desktop. Print removes the transform and renders 1:1. | `tools/foliolite/index.html` (`fitToWidth`, `#frame`/`#stage`, `@media print`) | browser pass 2026-12-04 (800 px: 0 px overflow, 60 screen px = 67 sheet px at 0.893; PDF letter, 1 and 2 pages, 100% dark bleed) |
| D-19 | Arrival motion belongs to the Explorer surface, not to the document tool. One damped spring (stiffness 220, damping 26) for chrome, and chrome only: inventory rows, coverage labels, counts, digests and conflict state never animate, because AD-10 requires a label to be rendered and an element waiting out a stagger is not rendered. Nothing loops. FolioLite keeps a drawer and hint entrance and never animates a sheet — the sheet is the printed artifact. | `explorer/src/motion/spring.js` (canonical), `tools/foliolite/index.html` (inlined copy) | `explorer/src/motion/spring.test.mjs` |
| D-20 | FolioLite carries an inlined copy of `springCurve()` because it has no build step, and the copy is pinned to `explorer/src/motion/spring.js` by a test that fails on any disagreement in easing or duration. A duplicated constant with no check is a promise to drift. | `tools/foliolite/index.html`, `explorer/src/motion/spring.js` | `tools/foliolite/spring.parity.test.mjs` |
| D-21 | `a9-report.json` has no `districts` key, so FolioLite derives one district per row in the first list the report actually has — `districts[]`, else `databases.entries[]`, else `roots[]` — and stamps the list it used onto the sheet. The derivation is visible on the artifact rather than implied by the importer, and the projector format is unchanged: an imported sheet saves and reopens as an ordinary `.folio.json`. | `tools/foliolite/index.html` (`districtsFrom`, `buildReportSheet`) | browser pass 2026-12-04: 3 databases, 2 roots, 1 code-city district, 8-entry pagination, junk file leaves the document untouched |
| D-22 | Block input is pointer events, so a finger, a mouse and a stylus take one path and the fit-scale division is the only place screen pixels become sheet pixels. `touch-action: none` is scoped to blocks and their handle — a touch that starts on a block moves the block rather than panning the canvas — and the canvas keeps `auto`, so panning works anywhere else. A selected block is lifted above its neighbours in CSS only, never in the model, so its corner handle stays hittable and a project saved while selected still carries the block's real z-order. | `tools/foliolite/index.html` (`makeInteractive`, `.block.selected`) | browser pass 2026-12-04 with CDP touch emulation: drag 60/40 px = 67/45 sheet px, resize 36/27 = 40/30, stored z unchanged, mouse path unchanged |

## Open

- **D-?** Bind `store.py` to `core/`. Blocked on the DDL, which `a9-report.json` now finds by itself
  (`workbench.ddl.hits`). This closes D-3's `503` for real and unblocks D-10.
- **D-?** Whether the microSD is a scan root at all, given every DB on it is `root:media_rw 0770`.
