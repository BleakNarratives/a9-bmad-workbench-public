#!/usr/bin/env python3
"""a9_report.py — one JSON document instead of pasted terminal scrollback.

Run on the A9 (Termux)::

    python3 a9_report.py                 # writes ~/a9-report.json and prints it
    bash a9-audit-pass2.sh               # same thing, under the name you already type
    bash a9-audit-pass2.sh --no-scan     # fast: git + databases + DDL only

The JSON goes to stdout and to ``--out`` (default ``~/a9-report.json``); the one-line human
summary goes to stderr, so redirecting stdout gives you exactly the document to paste.

Rules, each one learned from a real mistake:

* **SQLite is never opened writable.** ``file:...?mode=ro`` plus ``PRAGMA query_only``, and a
  path is opened only after ``os.path.isfile`` says it exists — so a typo cannot spawn an empty
  phantom database. A 0-byte ``state.db`` under the workbench is reported and removed, because a
  0-byte file cannot hold anything (``--no-clean`` disables this).
* **Row counts are bounded** (``LIMIT 100001``): a report is never worth a full table scan on a
  4 GB device.
* **Every list is sorted and capped, and the cap travels in the document**, so a truncated
  section can never be mistaken for a complete one (AD-10).
* **Metadata only.** No file contents, no keys, no `.env`, no file bytes beyond a short digest.
* **Databases are discovered, never assumed.** Any ``*.db`` / ``*.sqlite`` / ``*.sqlite3`` under
  the workbench root and the microSD root is found by walking, not by hardcoding ``./state.db``.

Python 3.7-compatible on purpose: Termux may be older than the workbench's 3.11 floor.
"""

from __future__ import annotations

import argparse
import datetime
import fnmatch
import hashlib
import json
import os
import pwd
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

SCHEMA = 2
TOOL = "a9-report"
DIGEST_MAX_BYTES = 4 * 1024 * 1024
ROW_COUNT_CEILING = 100001
TABLES_PER_DB = 40

# Names pass 1 never looked for. Lowercase, matched with fnmatch against the lowercased name.
PATTERNS = (
    "*bmad*", "*workbench*", "*prototype-ecosystem*", "*codebase_workbench*",
    "*chronoscout*", "*scout_rag*", "*whorl*", "*codecity*", "*code_city*", "*code?city*",
    "*valet*", "*write?gate*", "*manifest*", "*sprint-status*",
    "build_state.md", "qrd.md",
    "*.db", "*.sqlite", "*.sqlite3", "*.jsonl", "*.gguf", "*.safetensors",
)

PRUNE_NAMES = frozenset((".git", "node_modules", "__pycache__", ".cache", ".venv", "venv"))
PRUNE_SUFFIXES = ("/Android/data", "/Android/obb", "/Android/media")

DB_SUFFIXES = (".db", ".sqlite", ".sqlite3")
MODEL_SUFFIXES = (".gguf", ".safetensors")


# ---------------------------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------------------------
def iso(epoch):
    try:
        return datetime.datetime.fromtimestamp(epoch, datetime.timezone.utc).strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        )
    except (OverflowError, OSError, ValueError):
        return None


def sha256_short(path, size, length=12):
    """Digest of the first bytes only, and never of a large file.

    A DB on a phone is small; a 200 MB blob is not worth slowing the report down for. ``None``
    means "not digested", which is honest, not zero.
    """
    if size > DIGEST_MAX_BYTES:
        return None
    digest = hashlib.sha256()
    try:
        with open(path, "rb") as handle:
            for chunk in iter(lambda: handle.read(65536), b""):
                digest.update(chunk)
    except OSError:
        return None
    return digest.hexdigest()[:length]


def owner_of(uid):
    try:
        return pwd.getpwuid(uid).pw_name
    except (KeyError, OSError):
        return str(uid)


def run(cmd, timeout=30):
    """Run a command, return ``(returncode, stdout)``; never raise for a missing binary."""
    try:
        result = subprocess.run(
            cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=timeout
        )
    except (OSError, subprocess.SubprocessError, ValueError):
        return None, ""
    return result.returncode, result.stdout.decode("utf-8", "replace")


def pruned(directory):
    if os.path.basename(directory) in PRUNE_NAMES:
        return True
    return any(directory.endswith(suffix) for suffix in PRUNE_SUFFIXES)


# ---------------------------------------------------------------------------------------------
# databases — discovered, then opened read-only
# ---------------------------------------------------------------------------------------------
def find_databases(roots, max_depth, cap):
    found = []
    truncated = False
    for root in roots:
        if not os.path.isdir(root):
            continue
        base_depth = root.rstrip(os.sep).count(os.sep)
        for dirpath, dirnames, filenames in os.walk(root):
            if dirpath.count(os.sep) - base_depth >= max_depth:
                dirnames[:] = []
            dirnames[:] = sorted(d for d in dirnames if not pruned(os.path.join(dirpath, d)))
            for name in sorted(filenames):
                if not name.lower().endswith(DB_SUFFIXES):
                    continue
                found.append(os.path.join(dirpath, name))
                if len(found) >= cap:
                    truncated = True
                    return sorted(found), truncated
    return sorted(found), truncated


def describe_database(path):
    info = {"path": path}
    try:
        stat = os.stat(path)
    except OSError as exc:
        info["error"] = "stat failed: %s" % exc.strerror
        return info

    info.update(
        {
            "bytes": stat.st_size,
            "mtime": iso(stat.st_mtime),
            "mode": oct(stat.st_mode & 0o777),
            "owner": owner_of(stat.st_uid),
            "sha256_short": sha256_short(path, stat.st_size),
        }
    )

    if stat.st_size == 0:
        info["error"] = "0 bytes: not a database (never created by this script)"
        return info

    # as_uri() percent-encodes spaces and friends; mode=ro refuses to create anything.
    uri = Path(os.path.abspath(path)).as_uri() + "?mode=ro"
    try:
        connection = sqlite3.connect(uri, uri=True, timeout=5)
    except sqlite3.Error as exc:
        info["error"] = "open failed: %s" % exc
        return info
    try:
        connection.execute("PRAGMA query_only = 1")
        names = [
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
                " AND name NOT LIKE 'sqlite_%' ORDER BY name"
            )
        ]
        tables = []
        for name in names[:TABLES_PER_DB]:
            quoted = '"%s"' % name.replace('"', '""')
            columns = [
                column[1] for column in connection.execute("PRAGMA table_info(%s)" % quoted)
            ]
            rows = connection.execute(
                "SELECT count(*) FROM (SELECT 1 FROM %s LIMIT %d)" % (quoted, ROW_COUNT_CEILING)
            ).fetchone()[0]
            tables.append(
                {
                    "name": name,
                    "columns": columns,
                    "rows": rows if rows < ROW_COUNT_CEILING else ">%d" % (ROW_COUNT_CEILING - 1),
                }
            )
        info["tables"] = tables
        info["tables_total"] = len(names)
    except sqlite3.Error as exc:
        info["error"] = "read failed: %s" % exc
    finally:
        connection.close()
    return info


def clean_phantoms(workbench, enabled):
    """Report and remove 0-byte state DBs in the workbench root.

    A 0-byte file cannot hold a schema, a row or a secret; it is only ever the shadow of a typo.
    """
    results = []
    candidates = (
        os.path.join(workbench, "state.db"),
        os.path.join(workbench, "core", "state.db"),
    )
    for path in candidates:
        if not os.path.isfile(path):
            continue
        try:
            size = os.path.getsize(path)
        except OSError as exc:
            results.append({"path": path, "removed": False, "error": exc.strerror})
            continue
        if size:
            results.append({"path": path, "removed": False, "bytes": size, "note": "real file, kept"})
            continue
        if not enabled:
            results.append({"path": path, "removed": False, "note": "0 bytes; --no-clean"})
            continue
        try:
            os.remove(path)
            results.append({"path": path, "removed": True, "note": "0-byte phantom"})
        except OSError as exc:
            results.append({"path": path, "removed": False, "error": exc.strerror})
    return results


# ---------------------------------------------------------------------------------------------
# workbench source: where the schema actually comes from
# ---------------------------------------------------------------------------------------------
def find_ddl(workbench, cap):
    """Locate CREATE TABLE / CREATE INDEX in the workbench source.

    This is the answer to ``sqlite3 state.db .schema`` returning nothing: the DDL lives in code,
    so the code is searched rather than a database that may not exist yet.
    """
    hits = []
    truncated = False
    for dirpath, dirnames, filenames in os.walk(workbench):
        dirnames[:] = sorted(d for d in dirnames if not pruned(os.path.join(dirpath, d)))
        for name in sorted(filenames):
            if not name.endswith((".py", ".sql")):
                continue
            path = os.path.join(dirpath, name)
            try:
                if os.path.getsize(path) > 2 * 1024 * 1024:
                    continue
                with open(path, "r", encoding="utf-8", errors="replace") as handle:
                    lines = handle.read().splitlines()
            except OSError:
                continue
            for number, line in enumerate(lines, 1):
                upper = line.upper()
                keyword = None
                if "CREATE TABLE" in upper:
                    keyword = "CREATE TABLE"
                elif "CREATE INDEX" in upper:
                    keyword = "CREATE INDEX"
                if keyword is None:
                    continue
                hits.append(
                    {
                        "path": path,
                        "line": number,
                        "kind": keyword,
                        "text": line.strip()[:160],
                    }
                )
                if len(hits) >= cap:
                    return hits, True
    return hits, False


def git_state(repo):
    if not os.path.isdir(os.path.join(repo, ".git")):
        return {"is_repo": False}

    def value(*args):
        code, out = run(["git", "-C", repo] + list(args), timeout=20)
        return out.strip() if code == 0 and out.strip() else None

    status_code, status = run(["git", "-C", repo, "status", "--porcelain=v1"], timeout=30)
    lines = [line for line in status.splitlines() if line.strip()] if status_code == 0 else []
    return {
        "is_repo": True,
        "branch": value("rev-parse", "--abbrev-ref", "HEAD"),
        "head": value("rev-parse", "--short", "HEAD"),
        "head_subject": value("log", "-1", "--pretty=%s"),
        "remote": value("remote", "get-url", "origin"),
        "dirty_count": len(lines),
        "dirty": lines[:40],
        "status_available": status_code == 0,
    }


def workbench_section(root):
    section = {"root": root, "exists": os.path.isdir(root)}
    if not section["exists"]:
        section["note"] = "not found; run with --workbench PATH"
        return section

    section["git"] = git_state(root)
    try:
        entries = sorted(os.scandir(root), key=lambda e: e.name)
    except OSError as exc:
        section["note"] = "unreadable: %s" % exc.strerror
        return section

    section["root_files"] = [
        {"name": entry.name, "dir": entry.is_dir()} for entry in entries
    ]
    core = os.path.join(root, "core")
    if os.path.isdir(core):
        try:
            section["core_files"] = sorted(
                entry.name for entry in os.scandir(core) if entry.is_file()
            )
        except OSError as exc:
            section["core_files"] = None
            section["core_note"] = exc.strerror
    else:
        section["core_files"] = None

    ddl, truncated = find_ddl(root, cap=40)
    section["ddl"] = {"hits": ddl, "truncated": truncated, "limit": 40}

    sprint = os.path.join(root, "sprint-status.yaml")
    if os.path.isfile(sprint):
        size = os.path.getsize(sprint)
        section["sprint_status"] = {
            "path": sprint,
            "bytes": size,
            "sha256_short": sha256_short(sprint, size),
        }
    else:
        section["sprint_status"] = {"path": sprint, "exists": False}
    return section


# ---------------------------------------------------------------------------------------------
# roots — the broad, capped inventory
# ---------------------------------------------------------------------------------------------
def top_level_sizes(root, cap=30, timeout=60):
    """`du -sk` per immediate child. Sizes are the one thing Python does slowly on a phone."""
    if not os.path.isdir(root):
        return None
    children = []
    try:
        for entry in sorted(os.scandir(root), key=lambda e: e.name):
            if entry.name in PRUNE_NAMES:
                continue
            children.append(entry.path)
            if len(children) >= cap:
                break
    except OSError as exc:
        return {"error": exc.strerror, "children": []}

    rows = []
    for child in children:
        code, out = run(["du", "-sk", child], timeout=timeout)
        if code != 0 or not out.strip():
            rows.append({"name": os.path.basename(child), "kib": None, "error": "du failed"})
            continue
        field = out.split("\t")[0].split()[0]
        rows.append({"name": os.path.basename(child), "kib": int(field) if field.isdigit() else None})
    rows.sort(key=lambda row: (row["kib"] is None, -(row["kib"] or 0)))
    return {"children": rows, "capped_at": cap}


def scan_root(root, depth, limit):
    section = {"path": root, "exists": os.path.isdir(root)}
    if not section["exists"]:
        section["note"] = "absent or unreadable (reported, never shown as empty)"
        return section

    total = 0
    samples = []
    base_depth = root.rstrip(os.sep).count(os.sep)
    for dirpath, dirnames, filenames in os.walk(root):
        if dirpath.count(os.sep) - base_depth >= depth:
            dirnames[:] = []
        dirnames[:] = sorted(d for d in dirnames if not pruned(os.path.join(dirpath, d)))
        for name in dirnames + sorted(filenames):
            lowered = name.lower()
            if not any(fnmatch.fnmatch(lowered, pattern) for pattern in PATTERNS):
                continue
            total += 1
            if len(samples) < limit:
                samples.append(os.path.join(dirpath, name))

    section.update(
        {
            "matches": total,
            "shown": len(samples),
            "truncated": total > len(samples),
            "limit": limit,
            "samples": samples,
        }
    )
    return section


def find_models(roots, cap=40):
    found = []
    for root in roots:
        if not os.path.isdir(root):
            continue
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = sorted(d for d in dirnames if not pruned(os.path.join(dirpath, d)))
            for name in sorted(filenames):
                if not name.lower().endswith(MODEL_SUFFIXES):
                    continue
                path = os.path.join(dirpath, name)
                try:
                    stat = os.stat(path)
                except OSError:
                    continue
                found.append(
                    {
                        "path": path,
                        "bytes": stat.st_size,
                        # 50 MB keeps a 135-byte GGUF stub from reading as a usable model.
                        "plausible_model": stat.st_size >= 50 * 1024 * 1024,
                        "mtime": iso(stat.st_mtime),
                    }
                )
                if len(found) >= cap:
                    return sorted(found, key=lambda row: -row["bytes"]), True
    return sorted(found, key=lambda row: -row["bytes"]), False


def listening_ports():
    for command in (["ss", "-ltn"], ["netstat", "-ltn"]):
        code, out = run(command, timeout=10)
        if code == 0:
            rows = [line.strip() for line in out.splitlines()[1:] if line.strip()]
            return {"source": command[0], "count": len(rows), "rows": rows[:50]}
    return {
        "source": None,
        "count": 0,
        "rows": [],
        "note": "no ss/netstat available; configured-but-not-running is indistinguishable here",
    }


def storage():
    rows = []
    for path in ("/storage/emulated/0", os.environ.get("SDCARD_MOUNT", "/storage/emulated/0"), os.path.expanduser("~")):
        if not os.path.isdir(path):
            rows.append({"path": path, "exists": False})
            continue
        try:
            usage = shutil.disk_usage(path)
        except OSError as exc:
            rows.append({"path": path, "exists": True, "error": exc.strerror})
            continue
        rows.append(
            {
                "path": path,
                "exists": True,
                "total_bytes": usage.total,
                "free_bytes": usage.free,
            }
        )
    return rows


# ---------------------------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------------------------
def build(args):
    home = os.path.expanduser("~")
    workbench = os.path.abspath(os.path.expanduser(args.workbench))
    sd = os.path.abspath(args.sd)
    roots = [os.path.abspath(os.path.expanduser(root)) for root in (args.root or [home, sd])]

    # Phantoms are cleared before anything lists the tree, so the report can never name a file
    # it has just deleted.
    phantoms = clean_phantoms(workbench, enabled=not args.no_clean)

    db_roots = [workbench, sd]
    databases, db_truncated = find_databases(db_roots, max_depth=args.db_depth, cap=args.db_limit)
    models, models_truncated = find_models(roots)

    report = {
        "report": {
            "schema": SCHEMA,
            "tool": TOOL,
            "generated_at": iso(datetime.datetime.now(datetime.timezone.utc).timestamp()),
            "argv": sys.argv[1:],
            "limits": {
                "scan_depth": args.depth,
                "samples_per_root": args.limit,
                "databases": args.db_limit,
                "db_depth": args.db_depth,
                "digest_max_bytes": DIGEST_MAX_BYTES,
                "row_count_ceiling": ROW_COUNT_CEILING,
            },
        },
        "coverage": {
            "status": "partial",
            "why": "name-filtered metadata walk; no file contents, no paths deeper than scan_depth",
            "patterns": list(PATTERNS),
            "pruned": sorted(PRUNE_NAMES) + list(PRUNE_SUFFIXES),
            "notes": [
                "An absent path is reported as absent, never as empty.",
                "A cap that was hit is reported next to the list it capped.",
                "Python source is read only for CREATE TABLE / CREATE INDEX lines.",
            ],
        },
        "device": {
            "hostname": os.uname().nodename if hasattr(os, "uname") else None,
            "python": sys.version.split()[0],
            "storage": storage(),
        },
        "workbench": workbench_section(workbench),
        "databases": {
            "roots": db_roots,
            "found": len(databases),
            "truncated": db_truncated,
            "limit": args.db_limit,
            "entries": [describe_database(path) for path in databases],
        },
        "models": {"found": len(models), "truncated": models_truncated, "entries": models},
        "phantoms": phantoms,
        "roots": (
            []
            if args.no_scan
            else [
                dict(scan_root(root, args.depth, args.limit), sizes=top_level_sizes(root))
                for root in roots
            ]
        ),
        "ports": listening_ports(),
        "not_covered": [
            "File contents beyond a <=4 MiB digest. No source, no keys, no .env, ever.",
            "Paths deeper than scan_depth, and names outside the pattern list.",
            "Android/{data,obb,media} are pruned: app caches, not your work.",
            "Running processes, open file handles, and anything behind a permission denial.",
        ],
    }
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="a9-report",
        description="Emit one a9-report.json describing device state; paste the JSON, not scrollback.",
    )
    parser.add_argument("--out", default=os.path.join("~", "a9-report.json"), help="output path")
    parser.add_argument(
        "--workbench", default="~/a9-bmad-workbench-v1", help="workbench clone on this device"
    )
    parser.add_argument("--sd", default=os.environ.get("SDCARD_MOUNT", "/storage/emulated/0"), help="microSD mount to search for DBs (or set SDCARD_MOUNT)")
    parser.add_argument(
        "--root",
        action="append",
        default=None,
        help="scan root; repeatable (default: $HOME and --sd)",
    )
    parser.add_argument("--depth", type=int, default=6, help="scan depth (default 6)")
    parser.add_argument("--limit", type=int, default=120, help="sample paths per root (default 120)")
    parser.add_argument("--db-depth", type=int, default=8, help="database search depth (default 8)")
    parser.add_argument("--db-limit", type=int, default=200, help="databases to describe (default 200)")
    parser.add_argument("--no-scan", action="store_true", help="skip the broad pattern walk and sizes")
    parser.add_argument("--no-clean", action="store_true", help="never remove a 0-byte state.db")
    args = parser.parse_args(argv)

    report = build(args)
    text = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    destination = os.path.abspath(os.path.expanduser(args.out))
    try:
        with open(destination, "w", encoding="utf-8") as handle:
            handle.write(text)
    except OSError as exc:
        sys.stderr.write("a9-report: cannot write %s (%s); printing only\n" % (destination, exc.strerror))
        destination = None

    raw = text.encode("utf-8")
    summary = "a9-report: %d databases, %d models, %d phantoms removed" % (
        report["databases"]["found"],
        report["models"]["found"],
        sum(1 for row in report["phantoms"] if row.get("removed")),
    )
    if destination:
        summary += " -> %s (%d bytes, sha256_short=%s)" % (
            destination,
            len(raw),
            hashlib.sha256(raw).hexdigest()[:12],
        )
    sys.stderr.write(summary + "\n")
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
