"""Synthetic tests for screening-queue eligibility and blinding (added 2026-11-24). SYN- data only."""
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
import screening_workflow as wf  # noqa: E402

# article_id -> (final QC state, reason code, has text snapshot, source method)
CASES = {
    "SYN-A1": ("RELEVANCE_PENDING", "", True, "PUBLISHER"),
    "SYN-A2": ("RELEVANCE_PENDING", "", True, "WAYBACK"),
    "SYN-A3": ("INELIGIBLE", "LANG_NON_ENGLISH", True, "PUBLISHER"),
    "SYN-A4": ("TEXT_FAILED", "TEXT_FAILED_ROBOTS", False, ""),
    "SYN-A5": ("TEXT_PARTIAL", "TEXT_PARTIAL_TEASER", True, "PUBLISHER"),
    "SYN-A6": ("INELIGIBLE", "NOT_AN_ARTICLE", True, "PUBLISHER"),
    "SYN-A7": ("INELIGIBLE", "TYPE_PRESS_RELEASE", True, "PUBLISHER"),
    "SYN-A8": (None, "", False, ""),                      # discovered only, never processed
    "SYN-A9": ("RELEVANCE_PENDING", "", False, ""),      # eligible state but no body text
}
OUTLET, URL_PREFIX = "Synthetic Outlet Daily", "https://example.org/syn/"


def _w(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


class EligibilityAndBlindingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.root, t = root, root / "tables"
        t.mkdir()
        self.events = root / "event_list.csv"
        _w(self.events, ["event_id", "event_name", "category", "anchor_date", "keywords", "notes"],
           [{"event_id": "SYN-E1", "event_name": "Synthetic event", "category": "Test", "anchor_date": "01-01-2027",
             "keywords": "synthetic", "notes": "SYNTHETIC ONLY"}])
        _w(t / "query_specs.csv", ["query_spec_id", "event_id"], [{"query_spec_id": "SYN-Q1", "event_id": "SYN-E1"}])
        _w(t / "discovery_requests.csv", ["request_id", "query_spec_id"], [{"request_id": "SYN-R1", "query_spec_id": "SYN-Q1"}])
        hits, arts, qc, snaps = [], [], [], []
        for i, (aid, (state, code, has_text, method)) in enumerate(CASES.items(), start=1):
            hits.append({"hit_id": f"SYN-H{i}", "request_id": "SYN-R1", "article_id": aid, "url_raw": URL_PREFIX + aid,
                         "title_discovered": f"SYNTHETIC headline {aid}", "domain_discovered": OUTLET,
                         "pubdate_discovered_utc": "2027-01-01T00:00:00Z", "lang_discovered": "en"})
            arts.append({"article_id": aid, "url_canonical": URL_PREFIX + aid, "urls_seen": json.dumps([URL_PREFIX + aid]),
                         "outlet_id": OUTLET, "event_ids": json.dumps(["SYN-E1"]),
                         "pubdate_best_utc": "2027-01-01T00:00:00Z"})
            if state:
                qc.append({"qc_row_id": f"QC-{aid}-01", "article_id": aid, "state": "DISCOVERED", "reason_code": "",
                           "flags": "[]"})
                qc.append({"qc_row_id": f"QC-{aid}-02", "article_id": aid, "state": state, "reason_code": code,
                           "flags": "[]"})
            if has_text:
                snaps.append({"article_id": aid, "headline": f"SYNTHETIC headline {aid}",
                              "body": f"SYNTHETIC body text for {aid}. " * 5, "source_method": method,
                              "capture_id": "20270101000000" if method == "WAYBACK" else "",
                              "created_utc": "2027-01-02T00:00:00Z"})
        _w(t / "discovery_hits.csv", list(hits[0]), hits)
        _w(t / "articles.csv", list(arts[0]), arts)
        _w(t / "qc_states.csv", ["qc_row_id", "article_id", "state", "reason_code", "flags"], qc)
        (root / "text_snapshots.jsonl").write_text("".join(json.dumps(s) + "\n" for s in snaps), encoding="utf-8")
        self.cands, ev = wf.build_candidates(t, self.events)
        self.work = root / "pkg"
        wf._safe_write_dataset(self.work, self.cands, ev, refresh=False)
        self.blind = wf.load_candidates(self.work)
        self.master = wf.load_master(self.work)

    def tearDown(self):
        self.tmp.cleanup()

    def _aid(self, row):
        return self.master[row["screening_id"]]["original_article_id"]

    # ---------------------------------------------------------------- eligibility
    def test_only_stage1_passing_records_with_text_are_queued(self):
        self.assertEqual(sorted(self._aid(r) for r in self.blind), ["SYN-A1", "SYN-A2"])

    def test_every_excluded_record_is_audited_with_a_reason(self):
        with (self.work / "screening_exclusion_audit.csv").open(encoding="utf-8-sig", newline="") as fh:
            ex = {r["original_article_id"]: r for r in csv.DictReader(fh)}
        self.assertEqual(sorted(ex), ["SYN-A3", "SYN-A4", "SYN-A5", "SYN-A6", "SYN-A7", "SYN-A8", "SYN-A9"])
        self.assertIn("LANG_NON_ENGLISH", ex["SYN-A3"]["eligibility_reason"])
        self.assertIn("TEXT_FAILED_ROBOTS", ex["SYN-A4"]["eligibility_reason"])
        self.assertIn("TEXT_PARTIAL_TEASER", ex["SYN-A5"]["eligibility_reason"])
        self.assertIn("NOT_AN_ARTICLE", ex["SYN-A6"]["eligibility_reason"])
        self.assertIn("TYPE_PRESS_RELEASE", ex["SYN-A7"]["eligibility_reason"])
        self.assertIn("not yet processed", ex["SYN-A8"]["eligibility_reason"])
        self.assertEqual(ex["SYN-A9"]["eligibility_reason"], "no article body text")
        man = json.loads((self.work / "screening_build_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(man["candidate_count"] + man["excluded_count"], len(CASES))
        self.assertEqual(man["registry_article_event_rows"], len(CASES))

    def test_master_keeps_identifiers_and_text_provenance(self):
        prov = {r["original_article_id"]: (r["news_outlet"], r["text_source_method"], r["text_capture_id"])
                for r in self.master.values()}
        self.assertEqual(prov["SYN-A1"], (OUTLET, "PUBLISHER", ""))
        self.assertEqual(prov["SYN-A2"], (OUTLET, "WAYBACK", "20270101000000"))

    # ---------------------------------------------------------------- blinding
    def test_screener_files_contain_only_blind_fields(self):
        self.assertTrue(all(set(r) == set(wf.BLIND_FIELDS) for r in self.blind))
        with (self.work / "screening_dataset.csv").open(encoding="utf-8-sig", newline="") as fh:
            self.assertEqual(tuple(next(csv.reader(fh))), wf.BLIND_FIELDS)
        with (self.work / "decision_template.csv").open(encoding="utf-8-sig", newline="") as fh:
            hdr = next(csv.reader(fh))
        self.assertFalse(set(hdr) & set(wf.FORBIDDEN_BLIND_FIELDS) | {"article_id"} & set(hdr))
        for name in ("screening_dataset.json", "screening_dataset.csv", "decision_template.csv"):
            text = (self.work / name).read_text(encoding="utf-8-sig")
            self.assertNotIn(OUTLET, text, name)
            self.assertNotIn("example.org", text, name)
            self.assertNotIn("2027-01-01T00:00:00Z", text, name)
            for banned in ("entropy", "prediction", "ABS", "RS_", "model"):
                self.assertNotIn(banned, text.split("article_text")[0] if name.endswith(".csv") else "", name)

    def test_workbook_is_blinded(self):
        from openpyxl import load_workbook
        wb = load_workbook(self.work / "article_screening.xlsx", read_only=True)
        try:
            values = " ".join(str(c) for ws in wb.worksheets for row in ws.iter_rows(values_only=True) for c in row if c)
            header = next(wb["Articles"].iter_rows(values_only=True))
        finally:
            wb.close()
        self.assertNotIn(OUTLET, values)
        self.assertNotIn("example.org", values)
        self.assertFalse(set(header) & set(wf.FORBIDDEN_BLIND_FIELDS))

    def test_server_never_exposes_hidden_fields(self):
        # even if an unblinded file were placed in the work dir, /api/data strips hidden fields
        wf.write_json_atomic(self.work / "screening_dataset.json", [*self.blind, dict(self.cands[0])])
        handler = type("H", (wf.ScreeningHandler,), {"work_dir": self.work, "reviewer": "syn"})
        srv = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        th = threading.Thread(target=srv.serve_forever, daemon=True)
        th.start()
        try:
            body = urlopen(f"http://127.0.0.1:{srv.server_port}/api/data", timeout=5).read().decode("utf-8")
            page = urlopen(f"http://127.0.0.1:{srv.server_port}/", timeout=5).read().decode("utf-8")
        finally:
            srv.shutdown()
            srv.server_close()
            th.join(timeout=5)
        data = json.loads(body)
        self.assertFalse({k for r in data["candidates"] for k in r} & set(wf.FORBIDDEN_BLIND_FIELDS))
        self.assertNotIn(OUTLET, body)
        self.assertNotIn("example.org", body)
        for gone in ("outletFilter", "retrievalFilter", "qualityFilter", "Original URL", "news_outlet"):
            self.assertNotIn(gone, page)

    # ---------------------------------------------------------------- decisions, audit, export, validation
    def test_decision_from_blinded_row_keeps_true_article_id_and_persists(self):
        row = self.blind[0]
        r1 = wf.append_decision(self.work, row, "RELEVANT", reviewer="syn")
        self.assertEqual(r1["current"]["article_id"], self._aid(row))
        again = wf.append_decision(self.work, row, "RELEVANT", reviewer="syn")
        self.assertEqual(again["status"], "UNCHANGED")  # identical resubmission is not a silent new row
        r2 = wf.append_decision(self.work, row, "NOT_RELEVANT", "REL_PASSING_MENTION", reviewer="syn")
        audit = wf.read_jsonl(self.work / "decision_audit.jsonl")
        self.assertEqual(len(audit), 2)
        self.assertEqual(audit[1]["supersedes_audit_id"], r1["current"]["audit_id"])
        self.assertEqual(audit[1]["previous_decision"], "RELEVANT")
        # persistence after reload (fresh read from disk)
        self.assertEqual(wf.current_decisions(self.work)[row["screening_id"]]["audit_id"], r2["current"]["audit_id"])
        out = wf.export_research_decisions(self.work, self.root / "export")
        self.assertEqual(out["eligibility_rows"], 1)
        with (self.root / "export" / "eligibility_decisions.csv").open(encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh))
        self.assertEqual((rows[0]["article_id"], rows[0]["decision"]), (self._aid(row), "EXCLUDE"))

    def test_validation_passes_package_and_catches_leaks(self):
        rep = wf.validate_workflow(self.work)
        self.assertTrue(rep["valid"], rep["errors"])
        self.assertEqual(rep["unscreened_count"], 2)
        # leak a hidden field
        leaked = [dict(self.blind[0], news_outlet=OUTLET), self.blind[1]]
        wf.write_json_atomic(self.work / "screening_dataset.json", leaked)
        rep = wf.validate_workflow(self.work)
        self.assertFalse(rep["valid"])
        self.assertTrue(any("exposes hidden field" in e for e in rep["errors"]))
        # smuggle an excluded record into the queue
        excluded = next(c for c in self.cands if c["original_article_id"] == "SYN-A3")
        wf.write_json_atomic(self.work / "screening_dataset.json",
                             [*self.blind, {f: excluded.get(f, "") for f in wf.BLIND_FIELDS}])
        rep = wf.validate_workflow(self.work)
        self.assertFalse(rep["valid"])
        self.assertTrue(any("not in screening_master" in e or "excluded record" in e for e in rep["errors"]))

    def test_import_rejects_excluded_records_atomically(self):
        excluded = next(c for c in self.cands if c["original_article_id"] == "SYN-A3")
        path = self.root / "import.csv"
        _w(path, ["screening_id", "relevance_decision", "reason_code", "notes", "reviewer"],
           [{"screening_id": self.blind[0]["screening_id"], "relevance_decision": "RELEVANT", "reason_code": "",
             "notes": "", "reviewer": "syn"},
            {"screening_id": excluded["screening_id"], "relevance_decision": "RELEVANT", "reason_code": "",
             "notes": "", "reviewer": "syn"}])
        with self.assertRaisesRegex(ValueError, "Import aborted"):
            wf.import_decisions(self.work, path, "syn")
        self.assertFalse((self.work / "decision_audit.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
