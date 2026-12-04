# A9 audit — pass 2 (transcription)

**Command, on the A9 at 2026-12-04T07:21:34Z:**

```text
bash "$HOME/a9-audit-pass2.sh" \
  /storage/emulated/0/ChronoScouts \
  /storage/emulated/0/RECOVERY_ZONE \
  /storage/emulated/0/RootBase \
  /storage/ED7B-AD5A
```

**Coverage line, verbatim:**

```text
COVERAGE: PARTIAL — depth<=6, 19 name patterns, metadata only, no file contents.
```

**This is a transcription, not a digest.** The bytes arrived as a chat paste, and the paste is
abridged in two ways the script itself declares: each root printed *"showing first 200"* of its
matches, and two top-level-size blocks wrapped in the terminal so that a size and its path share a
line. Counts below are the script's, not re-derived. A digest belongs on the device file
(`~/a9_audit_pass2.txt`), which has not been received — unlike `sprint-status.yaml` (R-4), this
record has no hash behind it.

## Per-root result

| Root | Matches | Shown | Outcome |
| --- | --- | --- | --- |
| `/storage/emulated/0/ChronoScouts` | — | — | **SKIP: absent or unreadable.** The root does not exist. ChronoScouts is at `~/ChronoScouts` and at `/storage/ED7B-AD5A/r26/ChronoScouts/` — neither is a configured root today. |
| `/storage/emulated/0/RECOVERY_ZONE` | 3,577 | first 200 | Largest single pile. Mostly Workbench/Code-City lineage: `CCB`, `CCB_clean`, `Code-City-Claude`, `CodeCity-Bench`, `Code-City-RR`, `modules/ccb_workbench_v1`. |
| `/storage/emulated/0/RootBase` | 287 | first 200 | Confirms the flat `moto-a9-bmad-0001/core/` layout, `state.db`, and `bmad_handoff` + `.bak`. |
| `/storage/ED7B-AD5A` | 1,701 | first 200 | `r26` 15 GB and `root_2026` 36 GB dominate. |

## Top-level sizes (abridged)

`RECOVERY_ZONE`: `gemini_backup_20261127_023805` 677M · `tools` 468M · `go` 413M · `tmp` 314M ·
`Skin-Deep` 269M · `v1.38.2` 217M · `gemini-cli-termux` 158M · `Access-Dashboard` 144M · `nemo` 119M ·
`AI-DAW-Bleak` 81M · `projects` 67M · `lucrative_engines` 37M · `Shepherd` 32M · `termux-app-store` 31M ·
`maigret` 29M · `docs` 25M · `Zips` 25M.

`RootBase`: `v1.38.2` 217M · `Loosies` 38M · `archive` 23M · `SkinDeep` 23M · `docs` 20M ·
`spec-workflow-mcp-main` 5.6M · `projects` 4.8M · `media` 4.8M · `coach_bleak` 4.6M ·
`terminal_titans` 4.4M · `handoff` 1.7M · `src` 1.1M · `mrs_higgins_saas` 916K · `automation` 913K ·
`${ROOTBASE_LOGS}` 808K · **`moto-a9-bmad-0001` 457K**.

MicroSD (`/storage/ED7B-AD5A`): **`root_2026` 36G** · **`r26` 15G** · `rescue` 4.6G · `Music` 303M ·
`Download` 101M · `DCIM` 41M · `Pictures` 19M · `Movies` 11M · `Android` 2.3M · `damian_studio` 1.2M ·
`Documents` 384K · **`heretic2_stage` 128K**.

## State databases (selected)

Under `/storage/ED7B-AD5A/r26`, every one is `-rwxrwx--- root media_rw`:

| DB | Size | Note |
| --- | --- | --- |
| `ChronoScouts/scout_rag_store.db` | 32K | Epic 2 input (R-17) |
| `Kindred_Core/{boardroom_state,sessions,vertical_ai}.db` | 20K / 576K / 112K | 4 copies of this trio exist: `Kindred_Core`, `Kindred_r26/core`, `Official-Vertical-AI-Boardroom`, `…_backup` |
| `OutClaw/{case_matrix,arena/data/arena_log}.db` | 240K / 20K | duplicates `Swarmulacrum/core/security/*` |
| `Swarmulacrum/core/swarm/Swarmulacrum/scout_rag_store.db` | 36K | third `scout_rag_store` copy |
| `Sleeve/ledger.db` | 28K | |
| `Syntax-AI-CLI/{ingest.db, .nat/vault.db}` | 12K / 16K | also at `Syntax/Syntax-AI-CLI/` |

`/storage/emulated/0/RootBase/moto-a9-bmad-0001/state.db` — **56K**, `u0_a233 media_rw`, the second
copy of the canonical workbench state (R-15).

## Model blobs (all of them)

Under `/storage/ED7B-AD5A/r26/tools/llama_native/models/`: 17 files, every one a **`ggml-vocab-*`
tokenizer vocabulary** (613K–11M). The three files that look like models are placeholders:

| Path | Size |
| --- | --- |
| `r26/src/modmind/ModMind/codellama-7b-instruct.Q4_K_M.gguf` | **135 bytes** |
| `root_2026/ModMind/modmind/codellama-7b-instruct.Q4_K_M.gguf` | **135 bytes** |
| `root_2026/home/models/brain-v1.gguf` | **29 bytes** |

No usable local weights on this card. The abliterated GGUF the intake register holds as Q-1 is not
here either; `heretic2_stage` is 128K and empty of models.

## Git repos under `HOME` (selected from ~75)

| Path | Branch | Remote | Dirty |
| --- | --- | --- | --- |
| **`a9-bmad-workbench-v1`** | `main` | `BleakNarratives/a9-bmad-workbench-v1` | **1** |
| `a9-bmad-workbench-public` | `main` | `BleakNarratives/a9-bmad-workbench-public` | 0 |
| `ChronoScouts` | `main` | `BleakNarratives/ChronoScouts` | 4 |
| `Chronoscouts` | `master` | none | 0 |
| `a9-cartographer` | `main` | `BleakNarratives/a9-cartographer` | 0 |
| `CodeCity` | `main` | `BleakNarratives/code-city` | 2 |
| `Gospel-A9-Whorl-Staging` | `main` | none | **178** |
| `kindred_staging/swarmclaw_tool` | `main` | `swarmclawai/swarmclaw` | **999** |
| `core_framework` | `main` | `BleakNarratives/core_framework` | 38 |
| `PatternAtlas` | detached `HEAD` | none | 10 |

The rest are unrelated tooling (oh-my-zsh and its plugins, `hermes`, `janet`, `voicebox`,
`swarmclaw` ×3, `zeroclaw` ×3, Dropbox-Uploader, SIGIT, …). Branch `HEAD` with origin `?` means a
detached worktree with no remote — `PatternAtlas`, `RootBase_Unified`, `New-SaaS`, `CodeMentor-MVP`,
`Ship-Or-Skip`, `ProjectCentral`, `.hermes/workspace`.

## Listening ports

```text
State Recv-Q Send-Q Local Address:Port Peer Address:Port
```

Header only: **nothing was listening** when pass 2 ran.

## Not covered (verbatim)

```text
- File contents. This pass is metadata only, deliberately: no source, no keys, no .env.
- Paths deeper than the depth cap.
- Names outside the pattern list.
- Anything the OS refuses to list: shown as SKIP, never as "empty".
- /storage/emulated/0/Android/{data,obb,media} are pruned on purpose: app caches, not your work.
- Running processes and open file handles.
```

## What this pass changed in the record

1. **The `0.0.0.0:5173` exposure is configured, not live.** The port inventory is empty, so
   `~/.shortcuts/codecity-workbench.sh` is a sitting risk and a broken script, not a running
   listener. Entry #24's "running on the tablet today" was wrong.
2. **ChronoScouts was never missing.** `/storage/emulated/0/ChronoScouts` genuinely does not exist;
   the data is at `~/ChronoScouts` and on the microSD. R-17 closes.
3. **The transfer channel for code is `git`.** `a9-bmad-workbench-v1` is a clone of its own GitHub
   repo on `main` with one dirty file, so the read API lands there by commit, not by copying files
   over the top.
4. **Scan scale is 51 GB, not a few GB.** `r26` 15 GB plus `root_2026` 36 GB on a 4 GB device changes
   what AD-8's baseline means.
5. **No usable local model exists on the card** — vocabularies and 135-byte placeholders.
6. **The microSD may be unreadable in content.** Every state DB there is `root:media_rw 0770`:
   metadata listed, contents not read. If `/storage/ED7B-AD5A` becomes a scan root, expect
   permission-denied subtrees and `partial` coverage (AD-4), never a clean `complete`.
