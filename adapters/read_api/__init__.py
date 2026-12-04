"""AMD-1 AD-11 — the Workbench Read API.

The Explorer's only door to inventory. Read-only by construction:

* verb allowlist ``GET`` / ``HEAD`` / ``OPTIONS``; anything else is ``405`` with the error
  envelope and never reaches the store;
* no route name implies mutation, and no write, move, delete, cleanup, merge, agent-run,
  shell-run or gate-override route exists (AD-14);
* every ``200`` carries the provenance envelope, so a partial or stale read can never be presented
  as current (AD-10);
* metadata only — paths, names, sizes, times, hashes, counts, event records. No file contents, no
  environment values, no credential material (AD-14).

Python standard library only (NFR-1). AMD-1 AD-13 permits a build-time toolchain for the *view*;
this runtime is not exempt.

Runtime floor: Python 3.11, tested on 3.14 (AMD-1 §10 Q3). No 3.12+ syntax or APIs.
"""

SCHEMA_VERSION = "1"

__all__ = ["SCHEMA_VERSION"]
