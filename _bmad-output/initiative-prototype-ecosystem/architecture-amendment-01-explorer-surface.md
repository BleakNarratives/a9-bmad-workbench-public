---
name: Workbench Explorer Surface
type: architecture-amendment
amendment: AMD-1
amends: _bmad-output/initiative-prototype-ecosystem/architecture-local-codebase-workbench.md
initiative: _bmad-output/initiative-prototype-ecosystem/initiative-prototype-ecosystem.md
prd: _bmad-output/initiative-prototype-ecosystem/prd-local-codebase-workbench.md
status: adopted
created: 2026-12-04
adopted: 2026-12-04
adoption_record: initiative-memlog.md #25 — owner accepted AMD-1 with the §10 answers as written
supersedes: [AD-7, AD-9/browser-exposure-clause, NFR-1/presentation-clause]
extends: [AD-1, AD-2]
reaffirms: [AD-3, AD-4, AD-5, AD-6, AD-8, AD-9/state-location-clause, FR-12]
binds: [R1, R3, R4, R5]
---

# AMD-1 — The Explorer Surface

**Adopted 2026-12-04** by the product owner, with the §10 answers accepted as written. AD-10–AD-14
are the binding text; AD-7 and the PRD NFR-1 presentation clause are superseded. Adoption is
recorded in `initiative-memlog.md` #25, in `ARCH_REVIEW_V1.md`, and at AD-7 in the spine.

## 1. Why this amendment exists

The adopted spine (`architecture-local-codebase-workbench.md`) makes the terminal the complete
primary interface and the browser a "secondary read-only view", bound to `127.0.0.1`, implemented
with `http.server`, and explicitly forbidden from pulling in a third-party package (AD-7, NFR-1).

That was the correct call for a 4 GB Android device proving a scan/provenance pipeline. It is the
wrong ceiling for the surface the product actually needs. The PRD's own findability metric (SM-7)
and its read-only browser requirement (FR-12) are judged on what a person can *see and navigate*,
and a stdlib HTML page cannot render coverage gaps, provenance timelines, conflict state and
snapshot diffs legibly at the scale `~` plus `/mnt/sdcard/r26` produce. Today the constraints are
load-bearing on the wrong layer: they protect a *presentation* choice while the real safety
property — read-only, evidence-grounded, local — lives in the core, the store and the write gate.

**AMD-1 does not weaken the safety spine.** It moves the presentation layer off the critical path
and replaces "browser is an afterthought" with a first-class Explorer that reads through one
versioned, read-only API over the same canonical SQLite state. Everything that makes the
workbench trustworthy — evidence-grounded inventory, partial-coverage accounting, write-gate
provenance, atomic state — is reaffirmed unchanged.

## 2. Supersession table

| Original | Disposition | Superseded / bound by |
| --- | --- | --- |
| **AD-7** — Terminal complete; browser read-only, secondary, local | **SUPERSEDED** (the "secondary" framing, the completeness split, and the loopback-only browser rule) | AD-10 (two first-class surfaces), AD-12 (exposure) |
| **AD-9**, clause "Bind browser serving to loopback only" | **SUPERSEDED** — loopback becomes the default, not the ceiling | AD-12 |
| **PRD NFR-1**, clause "The browser view must not require a third-party Python package." | **SUPERSEDED for the presentation layer only** — the *runtime* stays standard-library | AD-13 |
| **PRD FR-12** — no write, delete, move, agent-run or cleanup action in the browser view | **REAFFIRMED, not superseded** — strengthened by an explicit method allowlist | AD-14 |
| **AD-1** — Core ports own the boundary | **EXTENDED** — the Read API is the Explorer's only door; frontend imports nothing from core | AD-11 |
| **AD-2** — SQLite canonical, JSONL repairable projection | **EXTENDED** — the Read API is a projection *consumer*, never a second authority | AD-11 |
| **AD-3, AD-4, AD-5, AD-8** | **UNCHANGED** | — |
| **AD-6** — Codex via `valet`, advisory-only on Termux | **UNCHANGED** — the Explorer cannot run an agent | AD-14 |
| **AD-9**, state-location clause (state outside scanned roots) | **UNCHANGED** | — |

**Status: `adopted` 2026-12-04.** AD-7 and the NFR-1 presentation clause are no longer binding;
AD-10–AD-14 are. The three §9 questions are resolved by §10 as adopted, so they are no longer open.

## 3. New invariants

### AD-10 — Two first-class surfaces, one inventory [ADOPTED]

- **Binds:** R3, R4
- **Supersedes:** AD-7
- **Prevents:** The Explorer becoming a decorative view that silently drops coverage, staleness or
  attribution state, and the terminal losing parity as the Explorer grows.
- **Rule:** The Explorer and the terminal are both complete *read* surfaces over the same inventory.
  The Explorer must reach parity with the read half of FR-10/FR-11: scan status, root coverage,
  project and file search, navigation, snapshot comparison, provenance history, conflicts, and
  out-of-band changes. Neither surface owns inventory. Mutation, operator override, gate
  re-read/override and agent invocation remain terminal-only in V1.1 (see AD-14).
  Every evidence label the core records — `complete | partial | unavailable | failed`, stale
  projection, `unknown` operations, unattributed changes — must be **rendered**, not omitted or
  collapsed behind a hover. An Explorer that cannot show a label must fail the parity test rather
  than display a cleaner-looking but dishonest inventory.

### AD-11 — The Explorer reads only through the Workbench Read API [ADOPTED]

- **Binds:** R1, R3, R4, R5
- **Extends:** AD-1, AD-2
- **Prevents:** A second inventory, a second schema, frontend-side SQL, or a read path that quietly
  becomes a write path.
- **Rule:** Add one adapter, `adapters/read_api/`. It exposes a versioned, read-only JSON contract
  over the same canonical SQLite state and current JSONL projection that the terminal reads. The
  Explorer receives **only** that contract: it never opens SQLite, never reads JSONL, never shells
  out, and imports nothing from `core/`. The API is read-only *by construction* — the verb
  allowlist is `GET`/`HEAD`/`OPTIONS`, any other method returns `405` with a JSON error envelope,
  and no route name may imply mutation. Every response carries the provenance envelope below, so a
  client can never present a stale or partial read as current. Ordering, pagination, count and
  empty-state semantics mirror AD-7's existing terminal rules (case-insensitive substring over
  basename and normalized path, normalized-path order, explicit "no matches"), because the two
  surfaces must agree byte-for-byte on what a search returns. The adapter is implemented with the
  Python standard library; it is not exempt from NFR-1.

```json
{
  "schema_version": "1",
  "generated_at": "2026-12-04T00:00:00Z",
  "snapshot": { "id": "…", "status": "complete|partial|unavailable|failed",
                "is_latest_complete": true, "superseded_by": null },
  "projection": { "jsonl": "current|stale|rebuilt", "watermark": 1234 },
  "page": { "count": 42, "returned": 20, "cursor": "opaque|null" },
  "data": []
}
```

**v1 routes (all `GET`, all read-only):**

| Route | Returns |
| --- | --- |
| `/api/v1/meta` | schema version, build digest, state dir, exposure mode, projection freshness |
| `/api/v1/roots` | configured roots with coverage status and skip counts |
| `/api/v1/snapshots` | snapshot list with completeness and selection state |
| `/api/v1/snapshots/{id}` | one snapshot: profile, exclusions, counts, errors |
| `/api/v1/snapshots/{id}/changes` | added / modified / removed / unchanged / not-comparable |
| `/api/v1/projects` | paged project list (`root`, `q`, `cursor`) |
| `/api/v1/projects/{id}` | path, immediate children, counts |
| `/api/v1/files` | paged file list (`root`, `q`, `ext`, `cursor`) |
| `/api/v1/files/{id}` | metadata, observation id, hash, mtime, provenance links |
| `/api/v1/events` | provenance events (`session`, `outcome`, `cursor`) |
| `/api/v1/conflicts` | open and resolved write-gate conflicts |
| `/api/v1/benchmarks` | recorded wall-time / peak-RSS reports |

Errors use a separate envelope (`{ "error": { "code", "message", "request_id" } }`) with no `data`
field, so a client cannot mistake an error for an empty inventory.

### AD-12 — Exposure is explicit and authenticated beyond loopback [ADOPTED]

- **Binds:** R4, R5
- **Supersedes:** AD-9's loopback-only browser clause
- **Prevents:** A convenience flag quietly publishing a map of the operator's entire filesystem to
  a café Wi-Fi network.
- **Rule:** Default binding is `127.0.0.1`. Any non-loopback bind requires an explicit `--expose`
  flag **and** a bearer token read from a `0600` file resolved by path (never an inline value,
  never logged); the server refuses to start non-loopback without a token and refuses to start if
  the token file is group/world-readable. Non-loopback exposure is documented as requiring TLS
  termination by the operator (reverse proxy or tailnet); the server itself does not claim
  transport security. No wildcard CORS: same-origin only. Responses carry
  `Content-Security-Policy: default-src 'self'`, `X-Content-Type-Options: nosniff`,
  `Referrer-Policy: no-referrer`, and `Cache-Control: no-store` on anything derived from inventory.
  The exposure mode in force is reported by `/api/v1/meta` and rendered in the Explorer footer, so
  the operator can always see whether they are local or exposed.

### AD-13 — The presentation toolchain is build-time only [ADOPTED]

- **Binds:** R4, R5
- **Supersedes:** the NFR-1 presentation clause only
- **Prevents:** A "nice frontend" eroding the product's actual portability guarantee, or the
  stdlib-only runtime quietly acquiring a Node or pip dependency at runtime.
- **Rule:** The workbench **process** remains Python standard library and ships no third-party
  Python package (NFR-1 intact for everything except the view). The Explorer may be built with a
  pinned JavaScript/TypeScript toolchain and shipped as **pre-built static assets** committed to
  `explorer/dist/`, served by the stdlib read-API adapter as ordinary files. Constraints:
  reproducible build from a committed lockfile; **no runtime CDN, no remote fonts, no analytics, no
  telemetry** — the Explorer must render fully offline; fonts, icons and assets bundled; no source
  maps published in the served bundle. The bundle digest and toolchain version are recorded in
  `/api/v1/meta` and displayed in the Explorer footer, so what the operator is looking at is
  auditable. Framework choice is a recorded decision (AMD-1-D1), not an invariant: swapping
  React for anything else that ships static assets does not require a new amendment.

### AD-14 — The Explorer cannot mutate, execute, or leak [ADOPTED]

- **Binds:** R4, R5
- **Reaffirms:** FR-12, NFR-9, NFR-10
- **Prevents:** Feature creep turning a viewer into an agent console, and file contents escaping
  into a browser cache.
- **Rule:** No write, move, delete, cleanup, merge, agent-run, shell-run or gate-override route
  exists in the read API, and no Explorer control implies one. Operator actions that change state
  (conflict re-read/override, gate decisions, agent launch) stay in the terminal in V1.1; adding
  them to the Explorer requires a separate amendment with its own CSRF and authorization design.
  The API serves metadata only — paths, names, types, sizes, times, hashes, counts, event records —
  and **not file contents**. Content preview or diffing is deferred (see §6) and, if ever added,
  must be a distinct opt-in route with its own threat model. No secrets, environment values or
  credential material are ever placed in a response, a static asset or a log. Client rendering
  treats all API strings as untrusted text (no `innerHTML` on server data, no `eval`, no dynamic
  code from data).

## 4. What remains binding (unchanged, restated for reviewers)

- **AD-3** atomic internal state — the Explorer gains no write path, so nothing changes.
- **AD-4** scans are evidence snapshots and never mutate roots — the Explorer displays those
  snapshots; it cannot trigger a background scan that rewrites them.
- **AD-5** every supported mutation crosses the write gate — unchanged; the gate is not addressable
  from the browser.
- **AD-6** Codex via `valet`, advisory-only on Termux — unchanged; the Explorer cannot start it.
- **AD-8** the benchmark measures one versioned workload — unchanged; `/api/v1/benchmarks` only
  serves recorded reports.
- **AD-9** state location outside removable roots — unchanged; the read API reads that state.
- **FR-12** no mutation, agent-run or cleanup in the browser — reaffirmed and strengthened.

## 5. Structural seed addition

```text
codebase_workbench/
  adapters/
    read_api/            # NEW: stdlib read-only JSON contract + static asset serving
    browser/             # retained: minimal stdlib fallback page, superseded as the primary view
explorer/                # NEW: source + pinned toolchain for the Explorer
  dist/                  # committed pre-built assets served by read_api (no source maps)
  README.md              # build command, digest procedure, no-CDN rule
```

```mermaid
flowchart LR
  Store[(SQLite canonical state)] --> API[Read API, GET only]
  Projection[JSONL projection] --> API
  API -->|versioned JSON| Explorer[Explorer, prebuilt static bundle]
  API -->|static files| Explorer
  CLI[Terminal CLI] --> Store
  Gate[Write gate] --> Store
  Explorer -.->|no write route exists| Gate
```

## 6. Acceptance tests for AMD-1

These are contract tests for the future build. None are satisfied by a design document.

| ID | Test | Pass condition |
| --- | --- | --- |
| T-AMD1-1 | Verb allowlist | `POST/PUT/PATCH/DELETE` on every route returns `405`, JSON error envelope, no state change in SQLite |
| T-AMD1-2 | Parity | For a fixed snapshot, terminal search and `/api/v1/files?q=` return identical ordered ids and counts |
| T-AMD1-3 | Coverage honesty | A partial scan renders `partial` in the Explorer header and does not render unseen files as removed |
| T-AMD1-4 | Stale projection | Forced stale JSONL produces `projection.jsonl: "stale"` in the envelope and a visible badge |
| T-AMD1-5 | Loopback default | Default start listens on `127.0.0.1` only; `/api/v1/meta` reports `exposure: "loopback"` |
| T-AMD1-6 | Expose requires token | `--expose` without a `0600` token file refuses to start with a clear error; world-readable token file also refuses |
| T-AMD1-7 | Offline render | Explorer loads and functions with network disabled; no request leaves same-origin (verified in devtools + a grep of `dist/` for external origins) |
| T-AMD1-8 | No content leak | No response body contains file contents, environment values or credential material; response headers match AD-12 |

## 7. Rollout

1. **Done — doc-only draft.** No frontend code was written while the amendment was `proposed`.
2. **Done 2026-12-04 — owner sign-off.** Accepted with the §10 answers as written; the decision is
   recorded in `initiative-memlog.md` #25, `status` is flipped here, AD-7's marker is updated in the
   spine, and `ARCH_REVIEW_V1.md` is updated.
3. **In progress — read API first.** `adapters/read_api/` skeleton is written: T-AMD1-1, -5 and -6
   are green, T-AMD1-3 and -4 need the store bound to `core/`. Still no UI.
4. **One panel, then parity** — ship a single truthful panel (root coverage), then work through
   FR-10/FR-11 read parity with T-AMD1-2 green at each step.
5. **Bundle hardening** — T-AMD1-7, -8, digest footer, then the Explorer becomes the recommended
   read surface while the terminal stays authoritative for write-gate actions.

## 8. Deferred (explicitly not in this amendment)

- File-content preview, syntax highlighting of file bytes, and diff rendering (needs its own
  content-exposure threat model; AD-14 currently forbids content in responses).
- Any write-gate, agent-launch or override control in the Explorer.
- Live/multi-client updates and cross-device sync (still out of V1 per the PRD).
- Authentication beyond a bearer token; no accounts, no multi-user, no hosted deployment.
- Server-side rendering; the Explorer is a static bundle over a JSON read API.
- Replacing the terminal. The terminal stays complete and is the operator's fallback when the
  Explorer is unavailable.

## 9. Decisions and open questions

- **AMD-1-D1 (proposed):** React + TypeScript + Vite, pinned via a committed lockfile, built to
  `explorer/dist/`. Chosen for typed contract consumption and a maintainable component model under
  a solo-maintainer budget. Owner may override without amending this document.
- **AMD-1-D2 (proposed):** Exposure beyond loopback documented for tailnet or reverse-proxy TLS
  only; the workbench never terminates TLS itself.
- **Resolved (adopted 2026-12-04):** Is a bearer token sufficient, or does exposure require the
  tailnet to be the only supported path? **Answer:** §10 Q1 as written — a bearer token is required
  beyond loopback; the tailnet is the only *documented* non-loopback path. Implemented by AD-12 and
  T-AMD1-6.
- **Resolved (adopted 2026-12-04):** Does the Explorer need to show file *sizes and hashes* at all,
  or only names and provenance? **Answer:** §10 Q2 as written — size and mtime always,
  `sha256_short` (12 hex) in lists, the full digest in detail, never contents. Implemented by
  AD-11's list/detail split under AD-14.
- **Resolved (adopted 2026-12-04):** Minimum Python version (carried from PRD §9.2) still gates the
  read API's stdlib feature use. **Answer:** §10 Q3 as written — floor 3.11, tested on 3.14, no
  3.12+ syntax or APIs.
- **Open:** Does `explorer/dist/` being committed violate the repo's size discipline once assets
  grow past a few MB? **Owner:** architecture. **Revisit:** at first bundle over 5 MB.

## 10. Answers to the §9 questions (adopted 2026-12-04)

**Adopted as written by the product owner on 2026-12-04, together with this amendment.** They are
binding: Q1 is implemented by AD-12 and T-AMD1-6, Q2 by AD-11's list/detail split under AD-14's
content ban, Q3 by the `read_api` implementation floor. Changing any of them takes a new amendment,
not an edit to this section.

### Q1 — Exposure auth: what should `--expose` require?

**Recommendation: loopback needs no auth; anything else requires a bearer token, and the tailnet is
the only *documented* non-loopback path.** Concretely:

- `127.0.0.1` default: no auth at all. The OS socket boundary is the boundary; adding a token to the
  local case only trains the operator to paste it without thinking.
- `--expose` requires `--token-file <path>`: regular file, mode `0600`, owner-checked. Refuse to
  start if absent, if group/world-readable, or if `--expose` is given without it.
- Token compared with `secrets.compare_digest`; accepted **only** in an `Authorization: Bearer`
  header — never in a query string (query strings land in shell history, logs and `Referer`).
- The token is never logged, never echoed in `/api/v1/meta`, and never written to the JSONL
  projection. `/api/v1/meta` reports `exposure: loopback | lan | tailnet`, nothing more.
- Documented deployments: tailnet (preferred) or a reverse proxy that terminates TLS. The server
  never claims TLS and should say so in its own startup banner.

**Why not tailnet-only:** it would make the reverse-proxy path unsupportable on a device that may
not always run Tailscale, and "tailnet only" is an environmental assumption this code cannot check.
The token is checkable. **Why not token-only:** a token on a LAN IP still crosses an untrusted
network in cleartext. **What would change this:** if the operator decides the Explorer must never
leave the device, Q1 collapses to "loopback only, `--expose` not implemented" and AD-12 loses its
second paragraph — a strictly smaller surface, and the safest answer.

**Evidence from the device:** `~/.shortcuts/codecity-workbench.sh` already ships
`WEB_HOST="0.0.0.0"` on port 5173 with no authentication. That is precisely the failure mode Q1
exists to prevent, and it is running on the tablet today.

### Q2 — Does the Explorer show sizes and hashes?

**Recommendation: yes to both, with hashes truncated in lists and full in detail. No file contents,
unchanged.**

- Every file row: size, mtime, extension, path context, provenance state.
- List endpoints return `sha256_short` (first 12 hex). Detail (`/api/v1/files/{id}`) returns the full
  64-char digest. This keeps list payloads small without making a hash unquotable.
- Conflicts **must** render the expected and current digests side by side — AD-5 denies writes on
  hash mismatch, so an Explorer that hides hashes cannot explain a single conflict it displays.
- Contents stay out (AD-14). Hiding metadata would not add safety; it would only make the surface
  less able to prove what it claims.

**Why not names-and-provenance only:** provenance *is* hashes and timestamps. Stripping them leaves
a view that can say "something changed" but never *what* — which is the dishonesty AD-10 forbids.

### Q3 — Minimum Python version for the read API?

**Recommendation: floor `3.11`, tested on `3.14`, and no 3.12+ syntax or APIs.**

- 3.11 is what a Debian-based Chromebook (Crostini) ships; 3.14.10 is what the A9 runs today. That
  floor covers both ends of the operator's actual hardware with no conditional code.
- Permitted because present in 3.11: `sqlite3` read-only URI (`?mode=ro`), `os.replace`,
  `secrets.compare_digest`, `time.perf_counter_ns`, `resource.getrusage`,
  `datetime.now(timezone.utc)`, `http.server` with `ThreadingHTTPServer`.
- Forbidden: PEP 695 generics and `type` statements (3.12), `sqlite3.Connection.autocommit` (3.12),
  f-string nesting beyond 3.12 rules, and anything requiring `tomllib` writes.
- Record the interpreter version in `/api/v1/meta` so a version-skew bug is visible rather than
  mysterious.

**What would change this:** if the Chromebook is not Debian/Crostini, or if a 3.12-only stdlib
feature turns out to remove real code. Neither is known to be true today.
