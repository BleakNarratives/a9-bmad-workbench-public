"""Contract tests for AMD-1 §6 — the parts a skeleton can satisfy.

No-write (T-AMD1-1) and loopback-default (T-AMD1-5) plus exposure auth (T-AMD1-6) come first, as
the amendment's rollout orders them. T-AMD1-2/-3/-4 need a bound store and are not claimed here.

Run from the repository root::

    python3 -m unittest adapters.read_api.test_read_api -v
"""

from __future__ import annotations

import contextlib
import hashlib
import http.client
import json
import os
import shutil
import sqlite3
import tempfile
import threading
import unittest
from urllib.parse import urlsplit

from .config import Config, ConfigError, build_config
from .server import ROUTES, VERB_ALLOW, make_server
from .store import ReadOnlySqlite, UnboundStore

ROUTE_PATHS = (
    "/api/v1/meta",
    "/api/v1/roots",
    "/api/v1/snapshots",
    "/api/v1/snapshots/s1",
    "/api/v1/snapshots/s1/changes",
    "/api/v1/projects",
    "/api/v1/projects/p1",
    "/api/v1/files",
    "/api/v1/files/f1",
    "/api/v1/events",
    "/api/v1/conflicts",
    "/api/v1/benchmarks",
)

MUTATION_VERBS = ("POST", "PUT", "PATCH", "DELETE", "TRACE", "CONNECT")


def http_request(base, method, path, headers=None, body=None):
    """Raw ``http.client`` request so every verb can be exercised, including CONNECT/TRACE."""
    parts = urlsplit(base)
    connection = http.client.HTTPConnection(parts.hostname, parts.port, timeout=10)
    try:
        connection.request(method, path, body=body, headers=headers or {})
        response = connection.getresponse()
        payload = response.read()
        header_map = {}
        for key, value in response.getheaders():
            header_map[key.lower()] = value
        return response.status, header_map, payload
    finally:
        connection.close()


@contextlib.contextmanager
def running_server(config=None, store=None):
    server = make_server(config or build_config(["--port", "0"]), store)
    server.silent = True
    thread = threading.Thread(
        target=server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True
    )
    thread.start()
    try:
        host, port = server.server_address[:2]
        yield server, "http://%s:%d" % (host, port)
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


class LoopbackDefaultTests(unittest.TestCase):
    """T-AMD1-5 — default start listens on 127.0.0.1 only and says so."""

    def test_default_config_is_loopback_and_unauthenticated(self):
        config = build_config([])
        self.assertEqual(config.host, "127.0.0.1")
        self.assertEqual(config.exposure, "loopback")
        self.assertIsNone(config.token)

    def test_bound_address_is_loopback(self):
        with running_server() as (server, base):
            self.assertEqual(server.server_address[0], "127.0.0.1")
            status, _, body = http_request(base, "GET", "/api/v1/meta")
        self.assertEqual(status, 200)
        meta = json.loads(body)["data"]
        self.assertEqual(meta["exposure"], "loopback")
        self.assertTrue(meta["bind"].startswith("127.0.0.1:"), meta["bind"])

    def test_loopback_requires_no_authorization_header(self):
        with running_server() as (_, base):
            status, _, _ = http_request(base, "GET", "/api/v1/meta")
        self.assertEqual(status, 200)

    def test_bare_non_loopback_host_refuses_without_expose(self):
        with self.assertRaises(ConfigError):
            build_config(["--host", "0.0.0.0"])

    def test_token_file_without_expose_refuses(self):
        with self.assertRaises(ConfigError):
            build_config(["--token-file", "/nonexistent/token"])


class ExposureAuthTests(unittest.TestCase):
    """T-AMD1-6 — ``--expose`` is impossible without a 0600 owner-only token file."""

    def setUp(self):
        self.directory = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.directory, True)

    def token_file(self, mode=0o600, text="unit-test-token\n"):
        path = os.path.join(self.directory, "token")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        os.chmod(path, mode)
        return path

    def test_expose_without_token_refuses(self):
        with self.assertRaises(ConfigError) as caught:
            build_config(["--expose"])
        self.assertIn("--token-file", str(caught.exception))

    def test_missing_token_file_refuses(self):
        with self.assertRaises(ConfigError):
            build_config(["--expose", "--token-file", os.path.join(self.directory, "absent")])

    def test_world_readable_token_file_refuses(self):
        with self.assertRaises(ConfigError):
            build_config(["--expose", "--token-file", self.token_file(mode=0o644)])

    def test_group_readable_token_file_refuses(self):
        with self.assertRaises(ConfigError):
            build_config(["--expose", "--token-file", self.token_file(mode=0o640)])

    def test_directory_as_token_file_refuses(self):
        with self.assertRaises(ConfigError):
            build_config(["--expose", "--token-file", self.directory])

    def test_empty_token_file_refuses(self):
        with self.assertRaises(ConfigError):
            build_config(["--expose", "--token-file", self.token_file(text="  \n")])

    def test_expose_with_loopback_bind_refuses(self):
        with self.assertRaises(ConfigError):
            build_config(
                ["--expose", "--host", "127.0.0.1", "--token-file", self.token_file()]
            )

    def test_expose_with_0600_token_resolves(self):
        config = build_config(["--expose", "--token-file", self.token_file()])
        self.assertEqual(config.exposure, "lan")
        self.assertEqual(config.host, "0.0.0.0")
        self.assertEqual(config.token, b"unit-test-token")
        self.assertNotIn("unit-test-token", repr(config))

    def test_tailnet_label_requires_expose(self):
        with self.assertRaises(ConfigError):
            build_config(["--exposure", "tailnet"])

    def _authenticated_config(self):
        # The socket stays on loopback; this exercises the auth gate itself, not a LAN bind.
        return Config(host="127.0.0.1", port=0, exposure="lan", token=b"unit-test-token")

    def test_missing_bearer_is_401(self):
        with running_server(self._authenticated_config()) as (_, base):
            status, headers, body = http_request(base, "GET", "/api/v1/meta")
        self.assertEqual(status, 401)
        self.assertEqual(headers.get("www-authenticate"), 'Bearer realm="workbench-read-api"')
        payload = json.loads(body)
        self.assertIn("error", payload)
        self.assertNotIn("data", payload)

    def test_wrong_bearer_is_401(self):
        with running_server(self._authenticated_config()) as (_, base):
            status, _, _ = http_request(
                base, "GET", "/api/v1/meta", {"Authorization": "Bearer not-the-token"}
            )
        self.assertEqual(status, 401)

    def test_query_string_token_is_not_accepted(self):
        with running_server(self._authenticated_config()) as (_, base):
            status, _, _ = http_request(base, "GET", "/api/v1/meta?token=unit-test-token")
        self.assertEqual(status, 401)

    def test_correct_bearer_is_accepted_and_never_echoed(self):
        with running_server(self._authenticated_config()) as (_, base):
            status, _, body = http_request(
                base, "GET", "/api/v1/meta", {"Authorization": "Bearer unit-test-token"}
            )
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["data"]["exposure"], "lan")
        self.assertNotIn("unit-test-token", body.decode("utf-8"))


class VerbAllowlistTests(unittest.TestCase):
    """T-AMD1-1 — every non-allowlisted verb is 405 on every route, with the error envelope."""

    def test_mutation_verbs_are_405_on_every_route(self):
        with running_server() as (_, base):
            for path in ROUTE_PATHS:
                for method in MUTATION_VERBS:
                    status, headers, body = http_request(base, method, path)
                    with self.subTest(path=path, method=method):
                        self.assertEqual(status, 405)
                        self.assertEqual(headers.get("allow"), VERB_ALLOW)
                        payload = json.loads(body)
                        self.assertEqual(payload["error"]["code"], "method_not_allowed")
                        self.assertNotIn("data", payload)
                        self.assertNotIn("snapshot", payload)
                        self.assertTrue(payload["error"]["request_id"])

    def test_mutation_verb_with_a_body_is_still_405(self):
        with running_server() as (_, base):
            status, _, body = http_request(
                base,
                "POST",
                "/api/v1/files",
                {"Content-Type": "application/json", "Content-Length": "13"},
                b'{"a": "write"}',
            )
        self.assertEqual(status, 405)
        self.assertEqual(json.loads(body)["error"]["code"], "method_not_allowed")

    def test_head_matches_get_without_a_body(self):
        with running_server() as (_, base):
            get_status, get_headers, get_body = http_request(base, "GET", "/api/v1/meta")
            head_status, head_headers, head_body = http_request(base, "HEAD", "/api/v1/meta")
        self.assertEqual(head_status, 200)
        self.assertEqual(head_body, b"")
        self.assertEqual(head_headers.get("content-length"), get_headers.get("content-length"))
        self.assertEqual(len(get_body), int(get_headers["content-length"]))

    def test_options_reports_the_allowlist(self):
        with running_server() as (_, base):
            status, headers, body = http_request(base, "OPTIONS", "/api/v1/meta")
        self.assertEqual(status, 204)
        self.assertEqual(headers.get("allow"), VERB_ALLOW)
        self.assertEqual(body, b"")

    def test_unknown_route_is_404_error_envelope(self):
        with running_server() as (_, base):
            status, _, body = http_request(base, "GET", "/api/v1/agent/run")
        self.assertEqual(status, 404)
        payload = json.loads(body)
        self.assertEqual(payload["error"]["code"], "not_found")
        self.assertNotIn("data", payload)

    def test_route_table_has_no_mutating_name(self):
        banned = (
            "write",
            "delete",
            "remove",
            "move",
            "rename",
            "cleanup",
            "merge",
            "apply",
            "override",
            "scan",
            "run",
            "exec",
            "agent",
        )
        for name, _ in ROUTES:
            for word in banned:
                self.assertNotIn(word, name)


class NoWriteTests(unittest.TestCase):
    """T-AMD1-1's second half — there is no write path to reach, and the state file is untouched."""

    def setUp(self):
        self.directory = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.directory, True)

    def test_store_exposes_no_write_surface(self):
        store = UnboundStore(state_dir=self.directory)
        for name in (
            "write",
            "execute",
            "insert",
            "update",
            "delete",
            "apply",
            "replace",
            "unlink",
            "commit",
        ):
            self.assertFalse(hasattr(store, name), "%s must not exist on the store" % name)
        for name in ("execute", "commit", "cursor"):
            self.assertFalse(hasattr(ReadOnlySqlite, name), "%s must not exist" % name)

    def test_read_only_connection_rejects_writes_and_leaves_the_file_identical(self):
        path = os.path.join(self.directory, "state.db")
        writer = sqlite3.connect(path)
        writer.execute("CREATE TABLE observation (id TEXT PRIMARY KEY)")
        writer.execute("INSERT INTO observation VALUES ('a')")
        writer.commit()
        writer.close()
        before = sha256_file(path)

        reader = ReadOnlySqlite(path)
        try:
            self.assertEqual(reader.one("SELECT count(*) FROM observation")[0], 1)
            with self.assertRaises(sqlite3.OperationalError):
                reader.one("INSERT INTO observation VALUES ('b')")
            with self.assertRaises(sqlite3.OperationalError):
                reader.all("DELETE FROM observation")
        finally:
            reader.close()
        self.assertEqual(sha256_file(path), before)

    def test_data_routes_refuse_to_invent_an_empty_inventory(self):
        with running_server() as (_, base):
            for path in ROUTE_PATHS:
                if path == "/api/v1/meta":
                    continue
                status, _, body = http_request(base, "GET", path)
                with self.subTest(path=path):
                    self.assertEqual(status, 503)
                    payload = json.loads(body)
                    self.assertEqual(payload["error"]["code"], "store_unbound")
                    self.assertNotIn("data", payload)


class EnvelopeAndHeaderTests(unittest.TestCase):
    """AD-11 provenance envelope and AD-12 response headers."""

    def test_meta_carries_the_full_provenance_envelope(self):
        with running_server() as (_, base):
            status, _, body = http_request(base, "GET", "/api/v1/meta")
        self.assertEqual(status, 200)
        payload = json.loads(body)
        for key in ("schema_version", "generated_at", "snapshot", "projection", "page", "data"):
            self.assertIn(key, payload)
        self.assertEqual(payload["schema_version"], "1")
        self.assertEqual(payload["snapshot"]["status"], "unavailable")
        self.assertEqual(payload["projection"]["jsonl"], "unavailable")
        self.assertEqual(payload["page"], {"count": 1, "returned": 1, "cursor": None})
        self.assertIn("python_version", payload["data"])
        self.assertEqual(payload["data"]["methods"], ["GET", "HEAD", "OPTIONS"])

    def test_security_headers_on_every_response(self):
        with running_server() as (_, base):
            for method, path in (("GET", "/api/v1/meta"), ("POST", "/api/v1/files")):
                status, headers, _ = http_request(base, method, path)
                with self.subTest(method=method):
                    self.assertIn(status, (200, 405))
                    self.assertEqual(headers.get("content-security-policy"), "default-src 'self'")
                    self.assertEqual(headers.get("x-content-type-options"), "nosniff")
                    self.assertEqual(headers.get("referrer-policy"), "no-referrer")
                    self.assertEqual(headers.get("cache-control"), "no-store")
                    self.assertTrue(headers.get("x-request-id"))

    def test_error_responses_are_json_with_no_data_field(self):
        with running_server() as (_, base):
            status, headers, body = http_request(base, "GET", "/api/v1/nope")
        self.assertEqual(status, 404)
        self.assertEqual(headers.get("content-type"), "application/json; charset=utf-8")
        self.assertNotIn("data", json.loads(body))


if __name__ == "__main__":
    unittest.main()
