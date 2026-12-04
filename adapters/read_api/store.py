"""The read-only store seam — AD-1, AD-2, AD-11.

The read API never opens canonical state itself; it asks a store. Two pieces:

* :class:`UnboundStore` — the default, and the only implementation that exists. It reports
  ``snapshot.status: "unavailable"`` and has no inventory methods at all, because
  ``_require_bound()`` refuses every data route with ``503 store_unbound`` before one could be
  called. An API with no canonical schema mapped therefore cannot present an empty inventory as a
  real one (AD-10: render the evidence label, do not collapse it into a cleaner-looking answer).
* :class:`ReadOnlySqlite` — the connection a bound store will use, and the proof behind the
  no-write claim (T-AMD1-1): ``mode=ro`` plus ``PRAGMA query_only``, and no write method.

The bound-store contract is exactly what the route handlers call, and nothing wider — here rather
than in stubbed-out methods, so there is one description of it and no second, dead one::

    roots()                                          -> list
    snapshots()                                      -> list
    snapshot_detail(snapshot_id)                     -> dict | None
    changes(snapshot_id)                             -> list | None
    projects(root=None, q=None, cursor=None)         -> (rows, count, cursor)
    project_detail(project_id)                       -> dict | None
    files(root=None, q=None, ext=None, cursor=None)  -> (rows, count, cursor)
    file_detail(file_id)                             -> dict | None
    events(session=None, outcome=None, cursor=None)   -> (rows, count, cursor)
    conflicts()                                      -> list
    benchmarks()                                     -> list
    snapshot()                                       -> dict      # provenance envelope
    projection()                                     -> dict      # provenance envelope
    name: str                                        bound = True

Binding that to the workbench ``core/`` read use cases is the next step. It is also what
T-AMD1-2 (parity), -3 (coverage honesty) and -4 (stale projection) need: none of them can pass
without real state.

:class:`fixture_store.ReportFixtureStore` binds the same contract to the committed
``fixtures/a9-report.json`` so those three claims are executable before the canonical store
arrives. It is a rehearsal: passing against a file someone typed is not passing against ``core/``,
and D-10's gate is unchanged by it.

Python floor 3.11 (AMD-1 §10 Q3): no 3.12+ syntax or APIs.
"""

from __future__ import annotations

import os
import pathlib
import sqlite3

UNAVAILABLE_SNAPSHOT = {
    "id": None,
    "status": "unavailable",
    "is_latest_complete": False,
    "superseded_by": None,
}

UNAVAILABLE_PROJECTION = {"jsonl": "unavailable", "watermark": None}


def default_state_dir():
    """AD-9: the per-user workbench data directory, outside any scanned root."""
    base = os.environ.get("XDG_DATA_HOME")
    if base:
        return os.path.join(base, "local-codebase-workbench")
    return os.path.join(os.path.expanduser("~"), ".local", "share", "local-codebase-workbench")


def connect_read_only(path):
    """Open the canonical SQLite state read-only.

    ``mode=ro`` is the OS-level guarantee; ``PRAGMA query_only`` is the second lock, so even a
    connection string mistake cannot turn this into a writable handle.
    """
    if not os.path.isfile(path):
        raise FileNotFoundError("canonical state not found: %s" % path)
    uri = pathlib.Path(path).resolve().as_uri() + "?mode=ro"
    connection = sqlite3.connect(uri, uri=True)
    connection.execute("PRAGMA query_only = 1")
    return connection


class ReadOnlySqlite(object):
    """A read-only handle on the canonical SQLite state.

    There is no ``execute``, ``commit`` or write helper: the only statements this class can run
    are the two query helpers below, over a connection that SQLite itself opened read-only.
    """

    __slots__ = ("_connection", "path")

    def __init__(self, path):
        self.path = str(path)
        self._connection = connect_read_only(self.path)

    def one(self, sql, params=()):
        return self._connection.execute(sql, params).fetchone()

    def all(self, sql, params=()):
        return self._connection.execute(sql, params).fetchall()

    def close(self):
        self._connection.close()


class UnboundStore(object):
    """Default store: no canonical schema mapped yet. Declares nothing and claims nothing."""

    name = "unbound"
    bound = False

    def __init__(self, state_dir=None):
        self.state_dir = state_dir or default_state_dir()

    def snapshot(self):
        return dict(UNAVAILABLE_SNAPSHOT)

    def projection(self):
        return dict(UNAVAILABLE_PROJECTION)
