"""T-AMD1-2/-3/-4 rehearsed against a committed fixture — **not** the D-10 gate.

D-10 says no Explorer UI until T-AMD1-2/-3/-4 pass *against a bound store*: the canonical SQLite
state read through ``core/``. ``fixtures/a9-report.json`` is a file a person typed. It proves the
HTTP contract is executable and that the Explorer's three requirements — parity, coverage honesty,
stale projection — are carried by real responses today. It proves nothing about the canonical
store, and passing this module must never be reported as the gate.

What is rehearsed and what is not:

* T-AMD1-2 — the route half only: the same filter, ordering and count the fixture's rows imply.
  The terminal half needs ``core/``, so its test is skipped by name, not weakened.
* T-AMD1-3 — every read stamped ``partial``; a capped list reports its cap next to itself; an
  absent root is reported absent rather than as an empty directory.
* T-AMD1-4 — the envelope reports the projection as stale instead of serving it as current.

Run from the repository root::

    python3 -m unittest adapters.read_api.test_fixture_contract -v
"""

from __future__ import annotations

import json
import pathlib
import unittest
from urllib.parse import quote

from .fixture_store import FIXTURE_PATH, ReportFixtureStore
from .test_read_api import http_request, running_server


def fixture_report():
    with open(str(FIXTURE_PATH), "r", encoding="utf-8") as handle:
        return json.load(handle)


def fixture_paths():
    """The rows the fixture says exist, in the store's own order (sorted by path)."""
    entries = fixture_report()["databases"]["entries"]
    return sorted(str(entry.get("path", "")) for entry in entries if isinstance(entry, dict))


class FixtureParityRehearsalTests(unittest.TestCase):
    """T-AMD1-2, route half — filters, ordering and counts match the fixture's own rows."""

    def setUp(self):
        # One page, so an ordering assertion is about order and not about the fixture's page size.
        self.store = ReportFixtureStore(page_size=50)

    def test_query_returns_the_fixture_rows_in_path_order(self):
        expected = [path for path in fixture_paths() if "workbench" in path.lower()]
        with running_server(store=self.store) as (_, base):
            status, _, body = http_request(base, "GET", "/api/v1/files?q=workbench")
        self.assertEqual(status, 200)
        payload = json.loads(body)
        self.assertEqual([row["path"] for row in payload["data"]], expected)
        self.assertEqual(payload["page"]["count"], len(expected))

    def test_count_is_the_matching_total_not_the_page_length(self):
        all_paths = fixture_paths()
        with running_server(store=ReportFixtureStore(page_size=2)) as (_, base):
            first_status, _, first_body = http_request(base, "GET", "/api/v1/files")
            first = json.loads(first_body)
            cursor = first["page"]["cursor"]
            self.assertIsNotNone(cursor, "fixture page size must force a second page")
            second_status, _, second_body = http_request(
                base, "GET", "/api/v1/files?cursor=" + quote(str(cursor), safe="")
            )
            second = json.loads(second_body)
        self.assertEqual((first_status, second_status), (200, 200))
        self.assertEqual(first["page"]["count"], len(all_paths))
        self.assertEqual(second["page"]["count"], len(all_paths))
        self.assertEqual(len(first["data"]) + len(second["data"]), len(all_paths))
        self.assertEqual(
            [row["path"] for row in first["data"] + second["data"]], all_paths
        )

    def test_extension_filter_excludes_the_non_database_row(self):
        with running_server(store=self.store) as (_, base):
            status, _, body = http_request(base, "GET", "/api/v1/files?ext=.db")
        self.assertEqual(status, 200)
        payload = json.loads(body)
        self.assertEqual(payload["page"]["count"], 3)
        self.assertTrue(all(row["path"].endswith(".db") for row in payload["data"]))

    def test_a_row_with_an_error_is_reported_not_dropped(self):
        with running_server(store=self.store) as (_, base):
            status, _, body = http_request(base, "GET", "/api/v1/files?q=state.db-wal")
        self.assertEqual(status, 200)
        rows = json.loads(body)["data"]
        self.assertEqual(len(rows), 1)
        self.assertIn("error", rows[0])
        self.assertEqual(rows[0]["bytes"], 0)

    @unittest.skip(
        "T-AMD1-2 terminal parity needs the canonical store bound to core/: a fixture has no "
        "terminal search to compare against. Gate-only until D-10."
    )
    def test_terminal_search_and_api_return_identical_ids(self):
        raise AssertionError("unreachable: the fixture cannot answer for the terminal")


class FixtureCoverageHonestyTests(unittest.TestCase):
    """T-AMD1-3 — partial is stamped, caps sit next to their lists, absent is not empty."""

    def setUp(self):
        self.store = ReportFixtureStore()

    def test_every_read_is_stamped_partial(self):
        with running_server(store=self.store) as (_, base):
            for path in ("/api/v1/files", "/api/v1/roots", "/api/v1/meta"):
                status, _, body = http_request(base, "GET", path)
                with self.subTest(path=path):
                    self.assertEqual(status, 200)
                    snapshot = json.loads(body)["snapshot"]
                    self.assertEqual(snapshot["status"], "partial")
                    self.assertFalse(snapshot["is_latest_complete"])

    def test_a_capped_list_reports_its_cap_next_to_the_list(self):
        with running_server(store=self.store) as (_, base):
            status, _, body = http_request(base, "GET", "/api/v1/roots")
        self.assertEqual(status, 200)
        rows = {row["path"]: row for row in json.loads(body)["data"]}
        capped = rows["/mnt/sdcard"]
        self.assertTrue(capped["truncated"])
        self.assertEqual(capped["shown"], 40)
        self.assertEqual(capped["limit"], 40)
        self.assertGreater(capped["matches"], capped["shown"])

    def test_a_paged_list_says_how_much_it_did_not_return(self):
        with running_server(store=self.store) as (_, base):
            _, _, body = http_request(base, "GET", "/api/v1/files")
        page = json.loads(body)["page"]
        self.assertLess(page["returned"], page["count"])
        self.assertIsNotNone(page["cursor"])

    def test_an_absent_root_is_reported_absent_not_as_an_empty_directory(self):
        absent = "/storage/emulated/0/ChronoScouts"
        with running_server(store=self.store) as (_, base):
            _, _, roots_body = http_request(base, "GET", "/api/v1/roots")
            file_status, _, files_body = http_request(
                base, "GET", "/api/v1/files?root=" + quote(absent, safe="")
            )
        roots = {row["path"]: row for row in json.loads(roots_body)["data"]}
        self.assertFalse(roots[absent]["exists"])
        self.assertEqual(roots[absent]["coverage"], "absent")
        self.assertTrue(roots[absent]["note"])
        # The empty list is only honest because the root above says why it is empty.
        self.assertEqual(file_status, 200)
        payload = json.loads(files_body)
        self.assertEqual(payload["data"], [])
        self.assertEqual(payload["snapshot"]["status"], "partial")


class FixtureStaleProjectionTests(unittest.TestCase):
    """T-AMD1-4 — a projection that is not current is reported, never served as current."""

    def test_stale_projection_is_carried_in_the_envelope(self):
        with running_server(store=ReportFixtureStore(projection_state="stale")) as (_, base):
            status, _, body = http_request(base, "GET", "/api/v1/files")
        self.assertEqual(status, 200)
        projection = json.loads(body)["projection"]
        self.assertEqual(projection["jsonl"], "stale")
        self.assertTrue(projection["watermark"])

    def test_current_projection_is_reported_as_current_too(self):
        # Proves the envelope reports what the store says rather than a hardcoded badge.
        with running_server(store=ReportFixtureStore(projection_state="current")) as (_, base):
            _, _, body = http_request(base, "GET", "/api/v1/files")
        self.assertEqual(json.loads(body)["projection"]["jsonl"], "current")


class FixtureLabellingTests(unittest.TestCase):
    """The fixture must be identifiable as a fixture wherever the API describes itself."""

    def test_meta_names_the_store_as_the_fixture(self):
        with running_server(store=ReportFixtureStore()) as (_, base):
            status, _, body = http_request(base, "GET", "/api/v1/meta")
        self.assertEqual(status, 200)
        meta = json.loads(body)["data"]
        self.assertEqual(meta["store"], {"name": "fixture", "bound": True})
        self.assertEqual(meta["state_dir"], "/mnt/sdcard/workbench")

    def test_the_fixture_contains_only_obviously_fake_device_paths(self):
        report = fixture_report()
        sizes = pathlib.Path(str(FIXTURE_PATH)).stat().st_size
        self.assertLess(sizes, 64 * 1024, "fixture must stay small enough to read in one sitting")
        paths = [entry["path"] for entry in report["databases"]["entries"]]
        paths += [root["path"] for root in report["roots"]]
        for path in paths:
            with self.subTest(path=path):
                self.assertTrue(
                    path.startswith(("/mnt/", "/storage/", "/data/")),
                    "fixture paths must be device-shaped, never this machine's",
                )


if __name__ == "__main__":
    unittest.main()
