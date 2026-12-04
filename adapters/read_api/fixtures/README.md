# Fixtures — a rehearsal, not the gate

`a9-report.json` is a hand-written device report in the shape `scripts/a9_report.py` emits
(schema 2). It exists so T-AMD1-2/-3/-4 have something to run against today.

**This is not the D-10 gate.** D-10 says no Explorer UI until T-AMD1-2/-3/-4 pass *against a bound
store* — the canonical SQLite state read through `core/`. A fixture is a file someone typed; it
proves the HTTP contract is executable and reviewable, and it proves nothing about the real store,
the real schema or the real projection.

What the fixture is chosen to contain, and why:

| Property | Where | Rehearses |
| --- | --- | --- |
| A partial scan | `coverage.status: "partial"` | T-AMD1-3's header claim, at the API boundary |
| A capped list | `databases.truncated: true, limit: 3`; `roots[1].truncated: true, shown: 40` | "a cap reported next to the list it capped" |
| An absent root | `roots[2].exists: false` with a `note` | "absent, never empty" |
| An entry with an error | `databases.entries[3]`: a 0-byte `state.db-wal` carrying `error` | honest per-row failure text, not a dropped row |
| A stale projection | chosen by the store, not the file | T-AMD1-4 |

`fixture_store.py` binds the `store.py` interface to this file. Paths are deliberately fake
(`/mnt/sdcard/...`) so nothing here can be mistaken for a scan of a real device.

The lists the report cannot speak to — projects, events, conflicts, benchmarks, changes — are
served as empty by the fixture and stamped with `snapshot.status: "partial"`. Empty there means
"not in this fixture", never "none on the device". The real store must not use that excuse.
