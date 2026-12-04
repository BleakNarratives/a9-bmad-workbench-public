# Component Intake Register

The hub where material from the operator's Samsung Tab A9 (Termux) is pulled into this repository,
checked, and assigned a place. **Nothing here executes on intake.** A pasted block is data until it
is digested, slotted and reviewed.

Related: [hub README](../README.md) · [AMD-1 Explorer surface](initiative-prototype-ecosystem/architecture-amendment-01-explorer-surface.md) ·
[code_city_district.json](../heretic2/code_city_district.json) (quarantine precedent)

## Coverage of the audit so far (honest accounting)

Pass 1 (`~/bmad_v1_audit.txt`, 2026-12-04) used `-maxdepth 4` with a five-name filter. Under PRD
FR-2 it must be read as **partial**, never complete — and the roots the operator named are exactly
where the gaps are:

| Root | Pass-1 result | What the filter could not see |
| --- | --- | --- |
| `/storage/ED7B-AD5A/r26` | 16 shallow name-matches (`Kindred_r26`, `OutClaw`, `Whr-A9`, `Whr-A9-verification`, `Swarmulacrum/config`, `swarm_project`, `root_2026/…`) | everything below depth 4; no sizes; `WhorlBus` / `Swarmulacrum` internals |
| `/storage/emulated/0/RECOVERY_ZONE` | 20 matches (`CCB_clean`, `Artificial-Criminal`, `data-channel-visualizer`, `slop_blocker_gate`, `STUBS`, `swarm_project`) | per-directory sizes; how many CCB versions exist; `three/workbench_architecture.md` contents |
| `/storage/emulated/0/RootBase` | matches (`CodeCity-Bench`, `bmad_handoff` + `.bak`, `moto-a9-bmad-0001`, `modules/ccb_workbench_v1`) | `moto-a9-bmad-0001` code never digested; `.bak` drift unknown |
| `/storage/emulated/0/ChronoScouts` | **zero hits** | **the whole root** — and V1.1 Epic 2 depends on `scout_rag_store.db` |
| `/storage/emulated/0/Android/{data,obb}` | not scanned | app caches; now stated as a deliberate prune rather than left implicit |
| anything below depth 4 | not scanned | `codebase_workbench/`, `.shortcuts/`, nested repos |
| names outside the five | not scanned | ChronoScouts, WhorlBus, Code City, gate scripts, `*.db`, `*.gguf` |

Pass 2 fixes the filter and the depth cap, not the honesty: `scripts/a9-audit-pass2.sh` (depth 6,
19 patterns, state-DB / model-blob / listening-port / git-remote inventory, printers said out loud).
Run it with any extra roots as arguments — `bash scripts/a9-audit-pass2.sh /storage/emulated/0/ChronoScouts`
— and paste `~/a9_audit_pass2.txt` back unchanged, coverage header included.

## Slots

| Slot | Owns | Contract it must satisfy | Refuses |
| --- | --- | --- | --- |
| **S1 Scan** | read-only traversal, coverage accounting | AD-4: no-follow symlinks, SHA-256, nearest-`.git` project, partial ≠ complete | any write to a scanned root |
| **S2 Store** | SQLite canonical state, JSONL projection | AD-2/AD-3: SQLite canonical, deterministic projection, `os.replace`, transactions | a second write authority |
| **S3 Provenance / gate** | wrapper events, write gate, conflicts | AD-5/AD-6: event-first, hash+mtime check, `applying → verified/failed/unknown` | silent overwrite, auto-merge |
| **S4 Read API** | stdlib `GET`-only JSON contract + static serving | AMD-1 AD-11/AD-12/AD-14 | any non-`GET` route, file contents in responses |
| **S5 Explorer panels** | UI components over the S4 contract | AMD-1 AD-10/AD-13/AD-14: parity, no CDN, no mutation, honest labels | `innerHTML` on server data, external origins |
| **S6 Benchmark** | wall-time / peak-RSS reports | AD-8: one versioned workload, per-root child process | numeric gates before baseline |
| **S7 Code City / WhorlBus** | spatial mirrors, deterministic event emission | V1.1 Epic 3 stories 3.1/3.2 | mutating ChronoScouts tables |
| **S8 Content / assets** | fonts, icons, imagery, copy, model manifests | AD-13: bundled, offline, licensed | unlicensed assets, remote fonts |

A component that fits no slot is registered as `unslotted` with a one-line reason. Do not invent a
slot to make something fit.

## Intake protocol

1. **Paste or point.** Either a fenced block from the A9, or a `git` remote + commit SHA for a
   subtree. No history rewriting, no touching other chats' worktrees.
2. **Digest first.** Every artifact gets a SHA-256 of the exact bytes received. Binary or model
   blobs additionally run the quarantine checks below.
3. **Quarantine.** Binary/model payloads are held unopened in the register with
   `state: quarantined` until the checks pass: `gguf_magic_header`, `tensor_kv_bounds`,
   `jinja2_ssti_scan`, `sha256_manifest_verify` (the set already declared in
   `heretic2/code_city_district.json`).
4. **Slot + contract check.** Assign one slot; record which invariant it must satisfy and whether
   it currently does. "Inspired by" is not "compatible" — see `arch-reconcile-brownfield.md` for
   the precedent where four brownfield tools turned out not to meet the spine.
5. **Land it.** Files go under the path in the slot's structural seed. Land on the working branch;
   the operator reviews before anything reaches `main`.
6. **Record.** Fill a row below with origin, digest, license and state. Never leave a receipt
   without its digest.

### Paste format (cheapest round trip)

````text
### PASTE S4 read-api-skeleton
origin: /data/data/com.termux/files/home/codebase_workbench/adapters/read_api/server.py
sha256: <sha256sum output>
license: MIT | proprietary | UNKNOWN
notes: one line on what it is
```python
<contents>
```
````

If `license` is `UNKNOWN`, the artifact is registered but not reused.

## Binary / model quarantine

| ID | Artifact | Origin | Digest | Checks | State | Target archive |
| --- | --- | --- | --- | --- | --- | --- |
| Q-0 | `heretic2` district manifest (text, no blob) | in repo: `heretic2/code_city_district.json` | — | n/a (manifest) | `declared` | `cloud:heretic2` |
| Q-1 | abliterated GGUF weights | `/mnt/sdcard/heretic2_stage` | unknown | pending | `not received` | `cloud:heretic2` |

Known defect to fix before Q-1 intake: `heretic2/logs/nohup.out` shows `os.mkdir` on the literal
path `/mnt/sdcard/heretic2_stage/work_<author>__<repo>_<model>.gguf` — unsubstituted placeholders
used as a directory name. The staging script must interpolate before it can receive anything.

## Register

| ID | Artifact | Slot | Origin | Digest | License | State | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R-1 | `a9-cartographer` (cartographer.py, map-db.py, README) | S1, S2 (candidate) | on-device `a9-cartographer/` | unknown | unknown | `referenced, not received` | Brownfield: manifest-oriented, not a file-state snapshot engine (reconcile §1). Reuse traversal/reporting discipline only. |
| R-2 | `CodeCity` (`core/indexer.py`, `engine/dashboard.py`) | S2, S5 (precedent) | on-device `CodeCity/` | unknown | unknown | `referenced, not received` | Read-only diagnostics precedent; dual-write claim unproven (reconcile §5). Not a UI to copy. |
| R-3 | `~/.local/bin/valet` | S3 (launcher) | device home | unknown | n/a (local script) | `referenced, not received` | Exports provider keys into child env — credential-minimisation conflict documented in reconcile §7. |
| R-4 | `sprint-status.yaml` | — (evidence) | `~/a9-bmad-workbench-v1/sprint-status.yaml`; dup `~/sprint-status.yaml` | `706f1a022e0453b4f09c80a7040c81cc1541e59982aaae5d1264a320d268dcc4` | n/a | **`received, transcribed`** | **10/10 confirmed** (US-1.1–1.4, 2.1–2.3, 3.1–3.3 all Completed). Transcription at `evidence/sprint-status.yaml`; digest is of the device file. |
| R-5 | `architecture-amendment-01-explorer-surface.md` | S4, S5 (spec) | in repo | — | — | `drafted` | Proposed 2026-12-04; needs owner sign-off before any Explorer code. |
| R-6 | `core/workbench_app.py` | S1–S3 (impl) | `~/a9-bmad-workbench-v1/core/workbench_app.py` | unknown | unknown | `located, not received` | The actual implementation every AD describes. Nothing can be verified against it yet. |
| R-7 | `core/test_workbench.py` | S1–S3 (tests) | `~/a9-bmad-workbench-v1/core/test_workbench.py` | unknown | unknown | `located, not received` | Shows what is actually covered; determines whether T-AMD1-2 parity is testable. |
| R-8 | `BUILD_STATE.md` | — (evidence) | `~/a9-bmad-workbench-v1/BUILD_STATE.md` | unknown | n/a | `located, not received` | Cheapest true picture of build state. |
| R-9 | `V1_1_QUEUE.md` | — (evidence) | `~/V1_1_QUEUE.md`, `/storage/emulated/0/RootBase/V1_1_QUEUE.md` | unknown | n/a | `located, not received` | May diverge from `V1_1_BACKLOG.md`; reconcile before Epic 1. |
| R-10 | `workbench_concept.html` | **S5 (precedent)** | `~/CodeCity-Bench/docs/workbench_concept.html` (+ `CCB_clean`, `STUBS`, `Whr-A9/by_hash/8f1435c285ba_`) | unknown | unknown | `located, not received` | **An existing workbench UI concept.** Must be read before any Explorer panel design — it may already contain the layout intuition. |
| R-11 | `codecity-workbench.sh`, `.workbench-web.log` | **S4 (precedent)** | `~/.shortcuts/` | unknown | unknown | `located, not received` | A web launcher already exists on the device. Must establish what it serves before building a read API, or `read_api` duplicates it. |
| R-12 | `workbench.sh`, `workbench_v2.0.sh`, `workbench_v2.1.sh` | S1 (candidate) | `~/CodeCity-Bench/`, `/storage/emulated/0/RECOVERY_ZONE/CCB_clean/`, `~/swarm_project/` | unknown | unknown | `located, not received` | Three versions; the v2.1 is the latest. Do not assume linear history. |
| R-13 | `workbench_manifest.json` | S8 / S7 | `/storage/ED7B-AD5A/r26/Swarmulacrum/config/workbench_manifest.json` | unknown | unknown | `located, not received` | MicroSD-only. Possible WhorlBus/Code City linkage. |
| R-14 | `~/workbench.py`, `ccb_workbench_v1`, `modules/ccb_workbench_v1` | S2 (candidate) | Termux home | unknown | unknown | `located, not received` | Version unknown vs R-6; hash both before choosing. |
| R-15 | `moto-a9-bmad-0001/core/*` | S1–S3 (duplicate) | `/storage/emulated/0/RootBase/moto-a9-bmad-0001/core/` | unknown | unknown | `located, not received` | **Second copy of the implementation.** Fingerprint against R-6/R-7; do not merge blindly. |
| R-16 | `QRD.md` (≥17 copies across home, `/storage/emulated/0`, microSD) | — (context) | `~/QRD.md`, `~/QRD/QRD.md`, `~/a9-cartographer/QRD.md`, `…/r26/QRD/QRD.md`, … | unknown | n/a | `located, not received` | Quick-reference notes. Read the root one first; the rest are likely forks. |
| R-17 | **`/storage/emulated/0/ChronoScouts`** — incl. `scout_rag_store.db` | S7 (Epic 2 input) | `/storage/emulated/0/ChronoScouts` | unknown | unknown | **`unscanned`** | Entire root absent from pass 1. V1.1 Story 2.1 reads this DB read-only with a 72-hour decay; without it Epic 2 cannot be scoped. |
| R-18 | `/storage/emulated/0/RECOVERY_ZONE/CCB_clean/workbench_v2.1.sh` + `CCB/andworkbench.sh` | S1 (candidate) | RECOVERY_ZONE | unknown | unknown | `unscanned` | Possible later versions of R-12; pass 1 saw the paths, never the contents. |
| R-19 | `…/Artificial-Criminal/three/workbench_architecture.md` | S4 (precedent) | `/storage/emulated/0/RECOVERY_ZONE/Artificial-Criminal/three/` | unknown | unknown | `unscanned` | An architecture note for a workbench that pre-dates this spine. Compare before AD-11 is implemented. |
| R-20 | `…/r26/Swarmulacrum/config/workbench_manifest.json` | S8 / S7 | `/storage/ED7B-AD5A/r26/Swarmulacrum/config/` | unknown | unknown | `unscanned` | MicroSD; likely the WhorlBus / Code City linkage named in V1.1 Epic 3. |
| R-21 | `BUILD_STATE.md` | S1–S3 (evidence) | `~/a9-bmad-workbench-v1/BUILD_STATE.md` | `da63c59abb80135e0f6438eb179015777e65cdf47915b6b044c038f969bcf299` | n/a | **`received`** | 6 chains, **all `[x]`** — including V1.1 Epics 1–3 (`adapter_gemini.py`, `adapter_chronoscouts.py`, `adapter_whorlbus.py`). Self-reported, not verified here. **Conflicts with `V1_1_BACKLOG.md status: ready`.** |
| R-22 | `core/workbench_app.py` | S1–S3 (impl) | `~/a9-bmad-workbench-v1/core/workbench_app.py` | unknown | unknown | `partially received` | 366 lines; `class WorkbenchApp` (L185), `def main()` (L351). Shape only — **no read path confirmed**. Body still needed before AD-11. |
| R-23 | `CodeCity-Bench/docs/workbench_concept.html` | **S5 (design input)** | `~/CodeCity-Bench/docs/workbench_concept.html`; mirror `…/Whr-A9/by_hash/8f1435c285ba_` | `8f1435c285bac08e05c1f9083ce9eb5a0fdaf38598685927f9fcefc24790ef39` | unknown | `partially received` (first 120 lines) | 9,836 bytes. 3D grid-mesh viewport + 3-column glass overlay. Design tokens: `#01030d` bg, `#10b981` accent, `rgba(15,23,42,0.8)` panels, Inter. **This is the Explorer's starting aesthetic.** |
| R-24 | `~/.shortcuts/codecity-workbench.sh` | **S4 (precedent)** | `~/.shortcuts/` | unknown | unknown | **`received`** | Vite dev on `WEB_HOST=0.0.0.0:5173` + `python3 src/api/telemetry_server.py` on `127.0.0.1:8080` with `/api/health`. **Currently broken:** `.workbench-web.log` → `npm error Missing script: "dev"`. |

## Priority paste queue

Ordered by how much each unblocks. Run the command on the A9, paste the output here; the register
gets its digest the moment the bytes arrive.

| # | Paste | Command | Unblocks |
| --- | --- | --- | --- |
| 1 | `sprint-status.yaml` | `sha256sum ~/a9-bmad-workbench-v1/sprint-status.yaml; wc -l ~/a9-bmad-workbench-v1/sprint-status.yaml; cat ~/a9-bmad-workbench-v1/sprint-status.yaml` | The only unverified V1 claim (10/10 stories, R-4) |
| 2 | `BUILD_STATE.md` | `sha256sum ~/a9-bmad-workbench-v1/BUILD_STATE.md; cat ~/a9-bmad-workbench-v1/BUILD_STATE.md` | Current build truth in one cheap paste (R-8) |
| 3 | `workbench_app.py` shape | `sha256sum ~/a9-bmad-workbench-v1/core/workbench_app.py; wc -l ~/a9-bmad-workbench-v1/core/workbench_app.py; grep -n '^def \|^class \|^# ---' ~/a9-bmad-workbench-v1/core/workbench_app.py` | Tells me whether it already has a read path (R-6) — no giant paste needed yet |
| 4 | `test_workbench.py` shape | `sha256sum ~/a9-bmad-workbench-v1/core/test_workbench.py; wc -l ~/a9-bmad-workbench-v1/core/test_workbench.py; grep -n 'def test_' ~/a9-bmad-workbench-v1/core/test_workbench.py` | Whether parity tests (T-AMD1-2) can reuse existing fixtures (R-7) |
| 5 | `workbench_concept.html` head | `sha256sum ~/CodeCity-Bench/docs/workbench_concept.html; wc -c ~/CodeCity-Bench/docs/workbench_concept.html; sed -n '1,120p' ~/CodeCity-Bench/docs/workbench_concept.html` | **Explorer panel design** — read this before designing S5 (R-10) |
| 6 | web launcher | `cat ~/.shortcuts/codecity-workbench.sh; echo ---; tail -40 ~/.shortcuts/.workbench-web.log` | What already serves a web view, and on what port (R-11) |
| 7 | the three briefs | `wc -l ~/_bmad-output/initiative-prototype-ecosystem/brief-prototype-ecosystem/*.md ~/_bmad-output/prototype-ecosystem/prototype-ecosystem-landscape.md` | Re-vendor so PRD §0 links resolve for real |

Sizes first, contents second: `wc -l` before `cat` on anything that might be long. Do not paste a
file containing keys, tokens or `.env` values — the register only records `rejected: suspected
credential`.

## Rules

- A registered artifact is not an approved artifact. `state` moves `received → checked → slotted →
  wired`, and only `wired` means the workbench depends on it.
- Nothing from this register may bypass AD-5. A pasted component that writes files directly is
  routed through the gate or refused.
- Duplicates are recorded, not deleted. Similarity is a review lead (PRD §4.1 FR-5), never proof
  of identity.
- No secrets in any paste. If a block contains what looks like a key, it is rejected and the
  register records only "rejected: suspected credential" — never the value.
