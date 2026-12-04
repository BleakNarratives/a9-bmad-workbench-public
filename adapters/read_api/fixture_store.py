"""A store bound to the committed ``fixtures/a9-report.json`` — a rehearsal, not the D-10 gate.

``store.py`` says the bound-store contract is what T-AMD1-2/-3/-4 need, and that none of them can
pass without real state. This module does not change that. It gives the same contract a small,
committed, deterministic input so the three claims can be exercised end to end through the real
HTTP routes today:

* T-AMD1-2 (parity) — the route applies the same filters and returns the same ordered ids and
  counts as the fixture's own rows. The terminal half of the claim lives in ``core/`` and is not
  rehearsed here; see the skipped test in ``test_fixture_contract.py``.
* T-AMD1-3 (coverage honesty) — every read carries ``snapshot.status: "partial"``; a capped list
  reports its cap next to itself (``count`` > ``returned``, plus a cursor); an absent root is
  reported as absent rather than as an empty directory.
* T-AMD1-4 (stale projection) — the envelope reports the projection as stale instead of serving it
  as current.

A fixture is a file someone typed. It is not the canonical store, it is not a bound ``core/``
schema, and it cannot satisfy the gate D-10 describes. What it can do is make the contract
executable and reviewable before the real store arrives, and fail loudly if the routes stop
carrying what the Explorer would need.

Python floor 3.11 (AMD-1 §10 Q3): no 3.12+ syntax or APIs.
"""

from __future__ import annotations

import json
import pathlib

FIXTURE_PATH = pathlib.Path(__file__).resolve().with_name("fixtures") / "a9-report.json"


class FixtureError(ValueError):
    """The fixture file is not the shape this store binds to."""


def load_report(path=None):
    """Read and shape-check the fixture. Raises :class:`FixtureError`, never a bare KeyError."""
    target = pathlib.Path(path) if path is not None else FIXTURE_PATH
    try:
        with open(str(target), "r", encoding="utf-8") as handle:
            report = json.load(handle)
    except OSError as exc:
        raise FixtureError("fixture could not be read: %s" % exc) from None
    except ValueError as exc:
        raise FixtureError("fixture is not JSON: %s" % exc) from None
    if not isinstance(report, dict):
        raise FixtureError("fixture is not an object")
    databases = report.get("databases")
    if not isinstance(databases, dict) or not isinstance(databases.get("entries"), list):
        raise FixtureError("fixture has no databases.entries list")
    if not isinstance(report.get("roots"), list):
        raise FixtureError("fixture has no roots list")
    return report


class ReportFixtureStore(object):
    """The store interface, answered from one committed device report.

    ``projection_state`` is a constructor argument on purpose: a stale projection is the case
    T-AMD1-4 names, and the test also builds a current one to prove the envelope reports whatever
    the store actually says instead of a hardcoded "stale".
    """

    name = "fixture"
    bound = True

    def __init__(self, report_path=None, projection_state="stale", page_size=2):
        self.report = load_report(report_path)
        self.path = pathlib.Path(report_path) if report_path is not None else FIXTURE_PATH
        if projection_state not in ("stale", "current"):
            raise FixtureError("projection_state must be 'stale' or 'current'")
        self.projection_state = projection_state
        self.page_size = int(page_size)
        workbench = self.report.get("workbench") or {}
        self.state_dir = workbench.get("root") or "/"
        self._entries = sorted(
            (entry for entry in self.report["databases"]["entries"] if isinstance(entry, dict)),
            key=lambda entry: str(entry.get("path", "")),
        )

    # --- provenance -------------------------------------------------------------------------
    def snapshot(self):
        generated = (self.report.get("report") or {}).get("generated_at")
        return {
            "id": "snap-fixture-1",
            "status": "partial",
            "is_latest_complete": False,
            "superseded_by": None,
            "taken_at": generated,
        }

    def projection(self):
        generated = (self.report.get("report") or {}).get("generated_at")
        return {"jsonl": self.projection_state, "watermark": generated}

    # --- inventory --------------------------------------------------------------------------
    def roots(self):
        rows = []
        for index, root in enumerate(self.report["roots"], 1):
            if not isinstance(root, dict):
                continue
            exists = bool(root.get("exists"))
            coverage = "absent" if not exists else ("partial" if root.get("truncated") else "complete")
            row = {
                "id": "root-%d" % index,
                "path": root.get("path"),
                "exists": exists,
                "coverage": coverage,
            }
            if exists:
                row.update(
                    {
                        "matches": root.get("matches"),
                        "shown": root.get("shown"),
                        "truncated": bool(root.get("truncated")),
                        "limit": root.get("limit"),
                    }
                )
            else:
                row["note"] = root.get("note")
            rows.append(row)
        return rows

    def snapshots(self):
        return [dict(self.snapshot())]

    def snapshot_detail(self, snapshot_id):
        if snapshot_id != "snap-fixture-1":
            return None
        detail = dict(self.snapshot())
        detail["coverage"] = (self.report.get("coverage") or {}).get("status")
        return detail

    def changes(self, snapshot_id):
        if snapshot_id != "snap-fixture-1":
            return None
        # A device report has no changeset. Empty here is "not in the fixture", and the partial
        # snapshot is what stops that from reading as "nothing changed".
        return []

    def files(self, root=None, q=None, ext=None, cursor=None):
        rows = []
        for index, entry in enumerate(self._entries, 1):
            path = str(entry.get("path", ""))
            row = {
                "id": "db-%d" % index,
                "path": path,
                "bytes": entry.get("bytes"),
                "mtime": entry.get("mtime"),
                "sha256_short": entry.get("sha256_short"),
                "ext": pathlib.PurePosixPath(path).suffix,
            }
            if entry.get("error"):
                row["error"] = entry["error"]
            rows.append(row)

        if root:
            rows = [row for row in rows if str(row["path"]).startswith(root)]
        if q:
            needle = q.lower()
            rows = [row for row in rows if needle in str(row["path"]).lower()]
        if ext:
            rows = [row for row in rows if row["ext"] == ext]

        count = len(rows)
        start = 0
        if cursor:
            prefix, _, value = str(cursor).partition(":")
            if prefix != "off" or not value.isdigit():
                raise FixtureError("unrecognised cursor %r" % (cursor,))
            start = min(int(value), count)
        page = rows[start:start + self.page_size]
        next_cursor = "off:%d" % (start + len(page)) if start + len(page) < count else None
        return page, count, next_cursor

    def file_detail(self, file_id):
        for index, entry in enumerate(self._entries, 1):
            if "db-%d" % index != file_id:
                continue
            detail = {
                "id": file_id,
                "path": entry.get("path"),
                "bytes": entry.get("bytes"),
                "mtime": entry.get("mtime"),
                "mode": entry.get("mode"),
                "owner": entry.get("owner"),
                "sha256_short": entry.get("sha256_short"),
                "tables": entry.get("tables") or [],
                "tables_total": entry.get("tables_total"),
            }
            if entry.get("error"):
                detail["error"] = entry["error"]
            return detail
        return None

    # --- lists a device report cannot speak to ----------------------------------------------
    def projects(self, root=None, q=None, cursor=None):
        return [], 0, None

    def project_detail(self, project_id):
        return None

    def events(self, session=None, outcome=None, cursor=None):
        return [], 0, None

    def conflicts(self):
        return []

    def benchmarks(self):
        return []
