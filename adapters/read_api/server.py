"""AMD-1 AD-11 — the Workbench Read API (stdlib, GET-only).

One versioned, read-only JSON contract over the same canonical SQLite state and current JSONL
projection that the terminal reads. The Explorer's only door to inventory: it never opens SQLite,
never reads JSONL, never shells out and imports nothing from ``core/``.

Read-only by construction (AD-11, T-AMD1-1):

* the verb allowlist is ``GET`` / ``HEAD`` / ``OPTIONS``; every other method returns ``405`` with
  the error envelope and never reaches the store;
* no route name implies mutation, and no write, move, delete, cleanup, merge, agent-run, shell-run
  or gate-override route exists (AD-14);
* every ``200`` carries the provenance envelope, so a partial or stale read cannot be presented as
  current (AD-10);
* metadata only — no file contents, no environment values, no credentials (AD-14).

Exposure is resolved in :mod:`adapters.read_api.config` (AD-12, §10 Q1); the token is never logged,
never echoed by ``/api/v1/meta`` and never placed in a response body.

Static serving of the pre-built Explorer bundle (AD-13) is deliberately absent: there is no
``explorer/dist/`` yet, and a serving route with nothing to serve would be a lie in the route list.

Python floor 3.11 (§10 Q3): no 3.12+ syntax or APIs.
"""

from __future__ import annotations

import hashlib
import json
import pathlib
import platform
import re
import secrets
import sys
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from . import SCHEMA_VERSION
from .store import UnboundStore

VERBS = ("GET", "HEAD", "OPTIONS")
VERB_ALLOW = ", ".join(VERBS)

# Route table: name, pattern. ``{id}`` segments are captured for the detail routes.
ROUTES = (
    ("meta", r"^/api/v1/meta$"),
    ("roots", r"^/api/v1/roots$"),
    ("snapshots", r"^/api/v1/snapshots$"),
    ("changes", r"^/api/v1/snapshots/([^/]+)/changes$"),
    ("snapshot", r"^/api/v1/snapshots/([^/]+)$"),
    ("projects", r"^/api/v1/projects$"),
    ("project", r"^/api/v1/projects/([^/]+)$"),
    ("files", r"^/api/v1/files$"),
    ("file", r"^/api/v1/files/([^/]+)$"),
    ("events", r"^/api/v1/events$"),
    ("conflicts", r"^/api/v1/conflicts$"),
    ("benchmarks", r"^/api/v1/benchmarks$"),
)

_COMPILED_ROUTES = tuple((name, re.compile(pattern)) for name, pattern in ROUTES)


class ApiError(Exception):
    """An error that maps to an HTTP status plus the AD-11 error envelope."""

    def __init__(self, status, code, message):
        Exception.__init__(self, message)
        self.status = status
        self.code = code
        self.message = message


def match_route(path):
    """Return ``(name, captured_groups)`` for a request path, or ``None``."""
    for name, pattern in _COMPILED_ROUTES:
        match = pattern.match(path)
        if match is not None:
            return name, match.groups()
    return None


def package_digest():
    """Digest of this adapter's own source, so ``/api/v1/meta`` can report what is running.

    Test modules are excluded: they are not part of the served build.
    """
    digest = hashlib.sha256()
    for path in sorted(pathlib.Path(__file__).resolve().parent.glob("*.py")):
        if path.name.startswith("test_"):
            continue
        digest.update(path.name.encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()[:12]


def _single(query, name):
    values = query.get(name)
    if not values:
        return None
    return values[0]


class ReadApiHandler(BaseHTTPRequestHandler):
    """Request handler. Every response goes through :meth:`_send_json` or :meth:`_send_error`."""

    protocol_version = "HTTP/1.1"

    def version_string(self):
        return "workbench-read-api/" + SCHEMA_VERSION

    # --- logging ---------------------------------------------------------------------------
    # AD-14: no request line, query string or header is ever logged, so a token pasted into a
    # query string cannot end up in a log file.
    def log_message(self, format, *args):
        return

    def log_request(self, code="-", size="-"):
        if getattr(self.server, "silent", False):
            return
        sys.stderr.write(
            "%s %s %s -> %s\n"
            % (self.address_string(), self.command, self._route_name, code)
        )

    # --- methods ---------------------------------------------------------------------------
    def do_GET(self):
        self._dispatch(body=True)

    def do_HEAD(self):
        self._dispatch(body=False)

    def do_OPTIONS(self):
        self._dispatch(body=False, preflight=True)

    def do_POST(self):
        self._refuse_verb()

    def do_PUT(self):
        self._refuse_verb()

    def do_PATCH(self):
        self._refuse_verb()

    def do_DELETE(self):
        self._refuse_verb()

    def do_TRACE(self):
        self._refuse_verb()

    def do_CONNECT(self):
        self._refuse_verb()

    # --- dispatch --------------------------------------------------------------------------
    def _dispatch(self, body, preflight=False):
        self._request_id = secrets.token_hex(8)
        self._route_name = "unrouted"
        self._query = ""
        try:
            parts = urlsplit(self.path)
            self._query = parts.query
            # Every pattern is anchored to /api/v1/, so a path outside it fails here too.
            matched = match_route(parts.path)
            if matched is None:
                raise ApiError(404, "not_found", "unknown route")
            self._route_name = matched[0]
            self._authorize()
            if preflight:
                self._send_options()
                return
            data, page = self._handle(matched[0], matched[1])
            self._send_json(200, self._envelope(data, page), body=body)
        except ApiError as exc:
            self._send_error(exc.status, exc.code, exc.message, body=body)
        except Exception as exc:  # an HTTP boundary must not leak a traceback to a client
            sys.stderr.write("read_api: internal error (%s)\n" % type(exc).__name__)
            self._send_error(500, "internal_error", "unexpected server error", body=body)

    def _refuse_verb(self):
        self._request_id = secrets.token_hex(8)
        method = re.sub(r"[^A-Za-z]", "", self.command or "")[:16] or "UNKNOWN"
        matched = match_route(urlsplit(self.path).path)
        self._route_name = matched[0] if matched else "unrouted"
        self._send_error(
            405,
            "method_not_allowed",
            "%s is not allowed; this API is GET/HEAD/OPTIONS only" % method,
        )

    def _authorize(self):
        token = self.server.config.token
        if token is None:
            return
        header = self.headers.get("Authorization", "")
        scheme, _, value = header.partition(" ")
        if scheme.lower() != "bearer" or not value:
            raise ApiError(401, "unauthorized", "bearer token required")
        if not secrets.compare_digest(value.encode("utf-8", "surrogateescape"), token):
            raise ApiError(401, "unauthorized", "bearer token rejected")

    # --- routes ----------------------------------------------------------------------------
    def _handle(self, name, groups):
        handler = getattr(self, "_route_" + name)
        return handler(*groups)

    def _require_bound(self):
        store = self.server.store
        if not getattr(store, "bound", False):
            raise ApiError(
                503,
                "store_unbound",
                "the canonical store is not bound yet; no inventory can be served honestly",
            )
        return store

    def _route_meta(self):
        store = self.server.store
        host, port = self.server.server_address[:2]
        data = {
            "schema_version": SCHEMA_VERSION,
            "build_digest": self.server.build_digest,
            "state_dir": store.state_dir,
            "exposure": self.server.config.exposure,
            "bind": "%s:%d" % (host, port),
            "python_version": platform.python_version(),
            "store": {"name": store.name, "bound": bool(getattr(store, "bound", False))},
            "methods": list(VERBS),
            "routes": [name for name, _ in ROUTES],
        }
        return data, {"count": 1, "returned": 1, "cursor": None}

    def _route_roots(self):
        return self._require_bound().roots(), None

    def _route_snapshots(self):
        return self._require_bound().snapshots(), None

    def _route_snapshot(self, snapshot_id):
        detail = self._require_bound().snapshot_detail(snapshot_id)
        if detail is None:
            raise ApiError(404, "not_found", "no such snapshot")
        return detail, None

    def _route_changes(self, snapshot_id):
        changes = self._require_bound().changes(snapshot_id)
        if changes is None:
            raise ApiError(404, "not_found", "no such snapshot")
        return changes, None

    def _route_projects(self):
        query = parse_qs(self._query)
        rows, count, cursor = self._require_bound().projects(
            root=_single(query, "root"),
            q=_single(query, "q"),
            cursor=_single(query, "cursor"),
        )
        return rows, {"count": count, "returned": len(rows), "cursor": cursor}

    def _route_project(self, project_id):
        detail = self._require_bound().project_detail(project_id)
        if detail is None:
            raise ApiError(404, "not_found", "no such project")
        return detail, None

    def _route_files(self):
        query = parse_qs(self._query)
        rows, count, cursor = self._require_bound().files(
            root=_single(query, "root"),
            q=_single(query, "q"),
            ext=_single(query, "ext"),
            cursor=_single(query, "cursor"),
        )
        return rows, {"count": count, "returned": len(rows), "cursor": cursor}

    def _route_file(self, file_id):
        detail = self._require_bound().file_detail(file_id)
        if detail is None:
            raise ApiError(404, "not_found", "no such file")
        return detail, None

    def _route_events(self):
        query = parse_qs(self._query)
        rows, count, cursor = self._require_bound().events(
            session=_single(query, "session"),
            outcome=_single(query, "outcome"),
            cursor=_single(query, "cursor"),
        )
        return rows, {"count": count, "returned": len(rows), "cursor": cursor}

    def _route_conflicts(self):
        return self._require_bound().conflicts(), None

    def _route_benchmarks(self):
        return self._require_bound().benchmarks(), None

    # --- envelopes and responses -----------------------------------------------------------
    def _envelope(self, data, page):
        store = self.server.store
        if page is None:
            count = len(data) if isinstance(data, list) else 1
            page = {"count": count, "returned": count, "cursor": None}
        return {
            "schema_version": SCHEMA_VERSION,
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "snapshot": store.snapshot(),
            "projection": store.projection(),
            "page": page,
            "data": data,
        }

    def _security_headers(self):
        self.send_header("Content-Security-Policy", "default-src 'self'")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Request-Id", self._request_id)

    def _send_options(self):
        self.send_response(204)
        self._security_headers()
        self.send_header("Allow", VERB_ALLOW)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _send_json(self, status, payload, body):
        raw = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self._security_headers()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        if body:
            self.wfile.write(raw)

    def _send_error(self, status, code, message, body=True):
        payload = {
            "error": {"code": code, "message": message, "request_id": self._request_id}
        }
        raw = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        # The request body is never drained: an error response closes the connection instead.
        self.close_connection = True
        self.send_response(status)
        self._security_headers()
        self.send_header("Connection", "close")
        if status == 401:
            self.send_header("WWW-Authenticate", 'Bearer realm="workbench-read-api"')
        if status == 405:
            self.send_header("Allow", VERB_ALLOW)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        if body:
            self.wfile.write(raw)


class ReadApiServer(ThreadingHTTPServer):
    """Threaded stdlib HTTP server carrying the resolved config, store and build digest."""

    daemon_threads = True
    allow_reuse_address = True
    silent = False

    def __init__(self, config, store):
        self.config = config
        self.store = store
        self.build_digest = package_digest()
        ThreadingHTTPServer.__init__(self, (config.host, config.port), ReadApiHandler)


def make_server(config, store=None):
    """Build (but do not start) a read API server."""
    return ReadApiServer(config, store if store is not None else UnboundStore())
