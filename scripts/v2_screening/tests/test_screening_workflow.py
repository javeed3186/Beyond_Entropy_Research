import csv
import json
import sys
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen


SCRIPT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPT_DIR))
import screening_workflow as workflow


class ScreeningWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.tables = self.root / "tables"
        self.tables.mkdir()
        self.work = self.root / "screen"
        self.events = self.root / "event_list.csv"
        self._write_csv(self.events, ["event_id", "event_name", "category", "anchor_date", "keywords", "notes"], [
            {"event_id": "SYN-E101", "event_name": "Synthetic event A", "category": "Test",
             "anchor_date": "01-01-2027", "keywords": "synthetic", "notes": "SYNTHETIC ONLY"},
            {"event_id": "SYN-E102", "event_name": "Synthetic event B", "category": "Test",
             "anchor_date": "02-01-2027", "keywords": "synthetic", "notes": "SYNTHETIC ONLY"},
        ])
        self._write_csv(self.tables / "query_specs.csv",
                        ["query_spec_id", "event_id"], [
                            {"query_spec_id": "SYN-Q1", "event_id": "SYN-E101"},
                            {"query_spec_id": "SYN-Q2", "event_id": "SYN-E102"},
                        ])
        self._write_csv(self.tables / "discovery_requests.csv",
                        ["request_id", "query_spec_id"], [
                            {"request_id": "SYN-R1", "query_spec_id": "SYN-Q1"},
                            {"request_id": "SYN-R2", "query_spec_id": "SYN-Q1"},
                            {"request_id": "SYN-R3", "query_spec_id": "SYN-Q2"},
                        ])
        self._write_csv(self.tables / "discovery_hits.csv",
                        ["hit_id", "request_id", "article_id", "url_raw", "title_discovered",
                         "domain_discovered", "pubdate_discovered_utc", "lang_discovered"], [
                            {"hit_id": "SYN-H1", "request_id": "SYN-R1", "article_id": "SYN-A111",
                             "url_raw": "https://example.org/a", "title_discovered": "SYNTHETIC event report",
                             "domain_discovered": "Example News", "pubdate_discovered_utc": "2027-01-01T00:00:00Z",
                             "lang_discovered": "en"},
                            {"hit_id": "SYN-H2", "request_id": "SYN-R2", "article_id": "SYN-A111",
                             "url_raw": "https://example.org/a", "title_discovered": "SYNTHETIC event report",
                             "domain_discovered": "Example News", "pubdate_discovered_utc": "2027-01-01T00:00:00Z",
                             "lang_discovered": "en"},
                            {"hit_id": "SYN-H3", "request_id": "SYN-R3", "article_id": "SYN-A222",
                             "url_raw": "https://example.net/b", "title_discovered": "SYNTHETIC second report",
                             "domain_discovered": "Example Wire", "pubdate_discovered_utc": "2027-01-02T00:00:00Z",
                             "lang_discovered": "en"},
                        ])
        snapshot = {"article_id": "SYN-A111", "headline": "SYNTHETIC event report",
                    "body": "SYNTHETIC full article text for workflow testing.",
                    "created_utc": "2027-01-03T00:00:00Z"}
        (self.tables.parent / "text_snapshots.jsonl").write_text(
            json.dumps(snapshot) + "\n", encoding="utf-8")
        self.source_bytes = (self.tables / "discovery_hits.csv").read_bytes()
        self.candidates, self.events_data = workflow.build_candidates(self.tables, self.events)
        self.assertEqual(len(self.candidates), 2)
        self.work.mkdir()
        workflow.write_json_atomic(self.work / "screening_dataset.json", self.candidates)
        workflow.write_json_atomic(self.work / "events.json", self.events_data)

    def tearDown(self):
        self.temp.cleanup()

    @staticmethod
    def _write_csv(path, fields, rows):
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    def candidate(self, article_id):
        return next(row for row in self.candidates if row["original_article_id"] == article_id)

    def test_build_preserves_source_and_retains_discovery_hit_provenance(self):
        row = self.candidate("SYN-A111")
        self.assertEqual(row["discovery_hit_ids"], '["SYN-H1", "SYN-H2"]')
        self.assertIn("2 discovery hits", row["duplicate_information"])
        self.assertEqual(row["article_text"], "SYNTHETIC full article text for workflow testing.")
        self.assertEqual((self.tables / "discovery_hits.csv").read_bytes(), self.source_bytes)
        self.assertFalse(any("entropy" in key.lower() or "prediction" in key.lower()
                             for key in row.keys()))
        build_dir = self.root / "built-package"
        workflow._safe_write_dataset(build_dir, self.candidates, self.events_data, refresh=False)
        self.assertTrue((build_dir / "article_screening.xlsx").is_file())
        self.assertTrue((build_dir / "decision_template.csv").is_file())

    def test_missing_body_allows_uncertain_but_blocks_confident_decisions(self):
        row = self.candidate("SYN-A222")
        with self.assertRaisesRegex(ValueError, "requires retrieved article body"):
            workflow.append_decision(self.work, row, "RELEVANT", reviewer="reviewer")
        saved = workflow.append_decision(self.work, row, "UNCERTAIN", notes="SYNTHETIC text unavailable",
                                         reviewer="reviewer")
        self.assertEqual(saved["status"], "SAVED")
        self.assertEqual(workflow.current_decisions(self.work)[row["screening_id"]]["decision"], "UNCERTAIN")

    def test_not_relevant_requires_protocol_reason_code(self):
        row = self.candidate("SYN-A111")
        with self.assertRaisesRegex(ValueError, "requires an existing relevance reason code"):
            workflow.append_decision(self.work, row, "NOT_RELEVANT", reviewer="reviewer")
        with self.assertRaisesRegex(ValueError, "Invalid reason code"):
            workflow.append_decision(self.work, row, "NOT_RELEVANT", "MADE_UP", reviewer="reviewer")
        result = workflow.append_decision(self.work, row, "NOT_RELEVANT", "REL_OFF_EVENT",
                                          reviewer="reviewer")
        self.assertEqual(result["status"], "SAVED")

    def test_changes_are_append_only_and_capture_previous_values(self):
        row = self.candidate("SYN-A111")
        first = workflow.append_decision(self.work, row, "RELEVANT", reviewer="reviewer")
        second = workflow.append_decision(self.work, row, "UNCERTAIN", notes="SYNTHETIC changed",
                                          reviewer="reviewer")
        audit = workflow.read_jsonl(self.work / "decision_audit.jsonl")
        self.assertEqual(len(audit), 2)
        self.assertEqual(audit[1]["previous_decision"], "RELEVANT")
        self.assertEqual(audit[1]["previous_notes"], "")
        self.assertEqual(audit[1]["supersedes_audit_id"], first["current"]["audit_id"])
        self.assertNotEqual(audit[0]["audit_id"], second["current"]["audit_id"])
        self.assertEqual(workflow.current_decisions(self.work)[row["screening_id"]]["decision"], "UNCERTAIN")

    def test_invalid_import_is_atomic(self):
        row = self.candidate("SYN-A111")
        import_path = self.root / "bad.csv"
        self._write_csv(import_path,
                        ["screening_id", "relevance_decision", "reason_code", "notes", "reviewer"], [
                            {"screening_id": row["screening_id"], "relevance_decision": "NOT_RELEVANT",
                             "reason_code": "INVALID", "notes": "", "reviewer": ""},
                        ])
        with self.assertRaisesRegex(ValueError, "Import aborted"):
            workflow.import_decisions(self.work, import_path, "reviewer")
        self.assertFalse((self.work / "decision_audit.jsonl").exists())

    def test_progress_validation_and_export(self):
        first, second = self.candidates
        workflow.append_decision(self.work, first, "RELEVANT", reviewer="reviewer")
        workflow.append_decision(self.work, second, "UNCERTAIN", notes="SYNTHETIC pending",
                                 reviewer="reviewer")
        report = workflow.validate_workflow(self.work)
        self.assertTrue(report["valid"])
        self.assertEqual(report["unscreened_count"], 0)
        progress = {row["event_id"]: row for row in report["event_progress"]}
        self.assertTrue(progress["SYN-E101"]["complete"])
        self.assertTrue(progress["SYN-E102"]["complete"])
        out = self.root / "export"
        result = workflow.export_research_decisions(self.work, out)
        self.assertEqual(result["eligibility_rows"], 2)
        with (out / "eligibility_decisions.csv").open(newline="", encoding="utf-8-sig") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual({row["decision"] for row in rows}, {"INCLUDE", "HOLD"})
        self.assertFalse((self.tables / "eligibility_decisions.csv").exists())

    def test_validation_reports_duplicate_ids_and_unscreened_records(self):
        duplicated = [*self.candidates, dict(self.candidates[0])]
        workflow.write_json_atomic(self.work / "screening_dataset.json", duplicated)
        report = workflow.validate_workflow(self.work)
        self.assertFalse(report["valid"])
        self.assertTrue(any("duplicate screening_id" in error for error in report["errors"]))
        self.assertEqual(report["unscreened_count"], 3)
        self.assertEqual(len(report["unscreened_screening_ids_sample"]), 2)

    def test_local_server_serves_interface_and_saves_decision(self):
        handler = type("TestHandler", (workflow.ScreeningHandler,), {
            "work_dir": self.work, "reviewer": "test-reviewer",
        })
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_port}"
            page = urlopen(base + "/", timeout=5).read().decode("utf-8")
            self.assertIn('id="unscreenedOnly"', page)
            self.assertIn('id="headlineSearch"', page)
            row = self.candidate("SYN-A222")
            payload = json.dumps({"screening_id": row["screening_id"], "decision": "UNCERTAIN",
                                  "reason_code": "", "notes": "SYNTHETIC only",
                                  "reviewer": "test-reviewer"}).encode("utf-8")
            request = Request(base + "/api/decisions", data=payload,
                              headers={"Content-Type": "application/json"}, method="POST")
            result = json.loads(urlopen(request, timeout=5).read())
            self.assertEqual(result["status"], "SAVED")
            data = json.loads(urlopen(base + "/api/data", timeout=5).read())
            self.assertIn(row["screening_id"], data["decisions"])
            self.assertEqual(data["notice"], workflow.CRITERIA_NOTICE)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)


if __name__ == "__main__":
    unittest.main()
