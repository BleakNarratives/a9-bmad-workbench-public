# BMAD v1 Architecture Review

Summary of completed architecture checks (AD-1 through AD-9).

## Checks
- AD-1 (Rubric): COMPLETED
- AD-2 (Assumption to Adopted): RESOLVED
- AD-3 (Tech Review): COMPLETED
- AD-4 (Structure): COMPLETED
- AD-5 (Integrity): COMPLETED
- AD-6 (Sandbox): COMPLETED (Termux Verified)
- AD-7 (Patterns): COMPLETED
- AD-8 (Baseline): COMPLETED (Benchmark Baseline Established)
- AD-9 (Adversary): COMPLETED

## Notes
- Termux AD-6 sandbox verification: Passed.
- AD-8 benchmark baseline: Established as runtime check.


## A9 Runtime Verification (2026-11-29T10:03:44Z)
- **AD-6 Sandbox Gate:** valet wrapper detected; Android kernel lacks root namespace isolation -> Codex adapter gated advisory-only per AD-6
- **AD-7 Loopback Bind:** Passed (`127.0.0.1:45751`)
- **AD-8 Benchmark Baseline:** `wall_ms=55.61 ms`, `ru_maxrss=12908 KB`

## AMD-1 Review Status (2026-12-04)

- **AMD-1 (Explorer Surface):** **`adopted` 2026-12-04** by the product owner, with the §10 answers
  (Q1 exposure auth, Q2 metadata surface, Q3 Python floor) accepted as written. Supersedes AD-7 and
  AD-9's loopback clause; adds AD-10–AD-14. Review basis: the §2 supersession table, invariants
  AD-10–AD-14, and the §6 acceptance tests.
- **AD-7:** **`SUPERSEDED`** — marker updated in the spine. The read-only / same-state /
  no-mutation rules carry forward into AD-11 and AD-14; the terminal search and labelling rules
  remain AD-11's parity contract.
- **Implementation gate — partial.** `adapters/read_api/` skeleton passes **T-AMD1-1** (verb
  allowlist on all 12 routes, no store write surface, read-only SQLite handle), **T-AMD1-5**
  (default bind `127.0.0.1`, `/api/v1/meta` reports `exposure: loopback`) and **T-AMD1-6**
  (`--expose` refuses on missing / group-readable / world-readable / directory / empty token files;
  bearer required and query-string tokens rejected), and every route is exercised through the success path against a stub bound store, which pins the seam rather than satisfying T-AMD1-2/-3/-4. 36 tests, green.
- **Not yet run:** T-AMD1-2 (parity), T-AMD1-3 (coverage honesty) and T-AMD1-4 (stale projection)
  need the canonical store bound to `core/`; T-AMD1-7 (offline render) and T-AMD1-8 (no content
  leak) need the committed bundle, which does not exist yet. A gate result is recorded here only
  after its test has actually been run.
