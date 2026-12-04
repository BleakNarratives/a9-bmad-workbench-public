# GEMINI.md — the A9's operating contract

**Merge this into the existing `GEMINI.md` on the device; do not replace it.** The section below is
the read side of the workbench. It is tracked in git so `git status` stays clean on the A9 and so
this repo and the device read the same rules (`DECISIONS.md` D-16).

## Ground rules (non-negotiable)

1. **Never open SQLite writable.** Inspect through the URI, always:

   ```sh
   sqlite3 "file:$PWD/state.db?mode=ro" .schema
   ```

   A bare `sqlite3 state.db .schema` *creates* an empty `state.db` when the path is wrong. That is
   how a 0-byte phantom got into the record on 2026-12-04. Deployment also runs with
   `PRAGMA query_only = 1` as a second lock.
2. **Never let a typo become a file.** If a command can create state as a side effect of reading,
   it is the wrong command.
3. **Absent is not empty.** A permission denial, a missing mount and a directory with nothing in it
   are three different reports. Say which one happened.
4. **Metadata only.** No file contents, no `.env`, no keys, no token files. The read API's D-6 rule
   applies to your output too: size, mtime, a short digest, never bytes.
5. **Nothing runs in the background after you report.** No servers, no watchers. `0.0.0.0:5173`
   being "configured" is not "listening" — check, don't assume.
6. **Do not push to `a9-bmad-workbench-public`.** Docs are reviewed elsewhere; the device pulls.

## The report: one JSON, not scrollback

```sh
cd ~/a9-bmad-workbench-public
bash scripts/a9-audit-pass2.sh                 # full: writes ~/a9-report.json, prints it
bash scripts/a9-audit-pass2.sh --no-scan       # fast: git, databases, DDL, phantoms
bash scripts/a9-audit-pass2.sh --help
```

`stdout` is the JSON and nothing else. The human summary goes to `stderr`. So
`bash scripts/a9-audit-pass2.sh > paste.json` is exact, and pasting the terminal output is also
exact.

Databases are **discovered**, not assumed: every `*.db` / `*.sqlite` / `*.sqlite3` under
`~/a9-bmad-workbench-v1` and `/storage/ED7B-AD5A` (depth 8, cap 200). The DDL is found by searching
the workbench source for `CREATE TABLE` / `CREATE INDEX` — that is the answer to
`sqlite3 state.db .schema` returning nothing when no database has been created yet.

### Field guide

| Path | Meaning |
| --- | --- |
| `report.schema`, `report.generated_at` | Document version and timestamp. Paste the whole thing; do not hand-edit. |
| `report.limits` | The caps that were in force (depth, samples, DB count, digest size, row ceiling). |
| `coverage.status` | Always `partial` for this tool. It is a filtered metadata walk, never a full inventory. |
| `device.storage` | Total/free bytes per mount. `exists: false` means the mount is gone, not empty. |
| `workbench.git` | `branch`, `head`, `head_subject`, `remote`, `dirty_count`, `dirty` (the actual porcelain lines). |
| `workbench.core_files` | Flat `core/` listing — the layout fact behind D-11. `null` means `core/` is absent. |
| `workbench.ddl.hits` | `path`, `line`, `kind` (`CREATE TABLE` / `CREATE INDEX`), `text`. This is the schema source of truth. |
| `workbench.sprint_status` | `bytes` + `sha256_short` of `sprint-status.yaml`, so a transcription can be checked against the real file. |
| `databases.entries[].tables[]` | Per table: `name`, `columns`, `rows`. `rows` is `">100000"` when the ceiling was hit — that is a cap, not a count. |
| `databases.entries[].error` | `0 bytes: not a database`, `open failed: …`, or `read failed: …`. An unreadable DB is reported, never skipped silently. |
| `databases.entries[].sha256_short` | 12 hex of files up to 4 MiB; `null` above that, which means "not digested", not "zero". |
| `models.entries[].plausible_model` | `false` below 50 MB. A 135-byte `.gguf` is a placeholder, and reading it as a model is how the record got wrong once. |
| `phantoms` | 0-byte state DBs found. `removed: true` means it was deleted; a non-zero file is listed as `real file, kept` and left alone. |
| `roots[]` | `matches` is the real count; `samples` is capped at `--limit`, and `truncated` says so. `sizes` is `du -sk` per child. |
| `ports` | `source: null` with a note means `ss`/`netstat` are missing — *not* that nothing listens. |
| `not_covered` | Read it before claiming the report is complete. |

### What to paste back

The whole `a9-report.json`, unchanged. If it is too large, `--limit 30 --db-limit 40` and say which
flags were used. Never trim the `coverage`, `limits`, `truncated` or `phantoms` fields: they are what
makes a short answer honest.

## Instant probes when the report cannot run

```sh
# Where is the DDL? (this is the question that unblocked the schema)
grep -rn "CREATE TABLE" ~/a9-bmad-workbench-v1 --include='*.py' --include='*.sql' | head -40

# Does a database actually exist, and is it real?
find ~/a9-bmad-workbench-v1 -name '*.db' -exec ls -l {} \;

# Phantom cleanup, if one appears
cd ~/a9-bmad-workbench-v1 && [ ! -s state.db ] && rm -f state.db && echo removed

# Git state that must travel with any claim about the device
git -C ~/a9-bmad-workbench-v1 status --short
git -C ~/a9-bmad-workbench-v1 log --oneline -3
```

## Where things live

- `~/a9-bmad-workbench-v1/` — code, `state.db`, the JSONL projections, `sprint-status.yaml`. Canonical
  for code (D-8). It has its own remote; it is not this repository.
- `~/a9-bmad-workbench-public/` — this hub, pulled. Canonical for reviewed docs and for the read-API
  transfer crate under `adapters/read_api/`.
- `scripts/a9_report.py` — the reporter. `scripts/a9-audit-pass2.sh` is a shim onto it; copy **both**
  files if you move the tool.
