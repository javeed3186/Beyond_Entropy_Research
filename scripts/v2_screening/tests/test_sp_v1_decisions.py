"""Tests for the SP-v1 decision implementation (Command 9, 2026-11-25). Synthetic SYN- data only; no live data.

These tests check that the TOOL encodes the approved rules (allowed decision/code combinations, no length rule,
propagation safeguards, queue eligibility, blinding, audit history, bundle integrity). They cannot test human
relevance judgement itself.
Run: .venv/Scripts/python.exe -I -B -m unittest discover -s scripts/v2_screening/tests -v
"""
import csv
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPT_DIR))
sys.path.insert(0, str(SCRIPT_DIR / "protocol"))
sys.path.insert(0, str(SCRIPT_DIR.parent / "v2_data"))
import screening_workflow as wf  # noqa: E402
import build_sp_manifest as spm  # noqa: E402
import v2_schema  # noqa: E402

BUNDLE = SCRIPT_DIR / "protocol" / "SP-v1"
TEXT = {"screening_id": "SCR-SYN-1", "article_text": "SYNTHETIC officials confirmed the synthetic event happened."}


def ok(decision, code=""):
    wf._validate_submission(TEXT, decision, code, "")


class DecisionEncodingTests(unittest.TestCase):
    def test_short_article_has_no_length_rule(self):
        for body in ("SYNTHETIC blast reported.", "SYNTHETIC " * 3):
            wf._validate_submission({"article_text": body}, "RELEVANT", "", "")  # accepted, no minimum length

    def test_non_article_code_is_separate_from_relevance_codes(self):
        ok("NOT_RELEVANT", "NOT_AN_ARTICLE")
        self.assertEqual(wf.ARTICLE_STATUS_CODES, ("NOT_AN_ARTICLE",))
        self.assertNotIn("NOT_AN_ARTICLE", wf.RELEVANCE_CODES)

    def test_pre_event_code(self):
        ok("NOT_RELEVANT", "REL_PRE_EVENT")
        with self.assertRaises(ValueError):
            ok("RELEVANT", "REL_PRE_EVENT")
        self.assertIn("REL_PRE_EVENT", v2_schema.REASON_CODES)

    def test_consequence_is_relevant_without_code(self):
        ok("RELEVANT")
        with self.assertRaises(ValueError):
            ok("RELEVANT", "REL_OFF_EVENT")

    def test_incidental_and_multi_story_codes(self):
        ok("NOT_RELEVANT", "REL_PASSING_MENTION")
        ok("NOT_RELEVANT", "REL_MULTI_STORY")
        with self.assertRaises(ValueError):
            ok("NOT_RELEVANT")                       # a code is mandatory
        with self.assertRaises(ValueError):
            ok("NOT_RELEVANT", "TOO_SHORT")          # no invented codes
        with self.assertRaises(ValueError):
            ok("UNCERTAIN", "REL_OFF_EVENT")

    def test_worked_examples_all_accepted(self):
        ex = json.loads((BUNDLE / "07_WORKED_EXAMPLES.json").read_text(encoding="utf-8"))["examples"]
        self.assertGreaterEqual(len(ex), 10)
        for e in ex:
            ok(e["decision"], e["reason_code"])

    def test_reason_code_table_matches_implementation(self):
        with (BUNDLE / "03_REASON_CODES.csv").open(newline="", encoding="utf-8") as fh:
            codes = {r["code"] for r in csv.DictReader(fh)}
        self.assertEqual(codes, set(wf.REASON_CODES))
        self.assertTrue(codes <= set(v2_schema.REASON_CODES))

    def test_guide_served_to_screener_mentions_no_hidden_field(self):
        served = json.dumps([wf.CRITERIA_NOTICE, wf.RELEVANCE_GUIDE])
        for field in wf.FORBIDDEN_BLIND_FIELDS:
            self.assertNotIn(field, served)
        self.assertNotIn("paragraph", json.dumps(wf.RELEVANCE_GUIDE).lower().replace("opening paragraph", ""))


class PropagationTests(unittest.TestCase):
    def master(self):
        h1, h2 = "a" * 64, "b" * 64
        return [
            {"screening_id": "S1", "original_article_id": "SYN-1", "event_id": "E1", "headline": "Same Head",
             "text_body_norm_sha256": h1, "syndication_group": "G1"},
            {"screening_id": "S2", "original_article_id": "SYN-2", "event_id": "E1", "headline": "same  head",
             "text_body_norm_sha256": h1, "syndication_group": "G1"},   # exact copy -> propagate
            {"screening_id": "S3", "original_article_id": "SYN-3", "event_id": "E1", "headline": "Other head",
             "text_body_norm_sha256": h1, "syndication_group": "G1"},   # same body, other headline -> review
            {"screening_id": "S4", "original_article_id": "SYN-4", "event_id": "E2", "headline": "Same Head",
             "text_body_norm_sha256": h1, "syndication_group": "G1"},   # cross-event -> blocked
            {"screening_id": "S5", "original_article_id": "SYN-5", "event_id": "E1", "headline": "Same Head",
             "text_body_norm_sha256": h2, "syndication_group": "G1"},   # near-dup only -> never
        ]

    def test_exact_copy_propagates_with_provenance(self):
        out = wf.exact_duplicate_propagation(self.master(), {"S1": {"decision": "RELEVANT", "reason_code": "",
                                                                     "audit_id": "AUD-1"}})
        self.assertEqual([p["target_screening_id"] for p in out["propagations"]], ["S2"])
        p = out["propagations"][0]
        self.assertEqual((p["rule"], p["source_screening_id"], p["source_audit_id"], p["decided_by"]),
                         ("PROPAGATED-EXACT-v1", "S1", "AUD-1", "RULE"))

    def test_near_duplicate_never_propagates(self):
        out = wf.exact_duplicate_propagation(self.master(), {"S1": {"decision": "RELEVANT", "audit_id": "A"}})
        targets = {p["target_screening_id"] for p in out["propagations"]}
        self.assertNotIn("S5", targets)                     # same syndication group, different body
        self.assertNotIn("S3", targets)                     # identical body, different headline
        self.assertIn("S3", {x["target"] for x in out["headline_differs"]})

    def test_cross_event_exact_copy_blocked(self):
        out = wf.exact_duplicate_propagation(self.master(), {"S1": {"decision": "NOT_RELEVANT",
                                                                     "reason_code": "REL_OFF_EVENT", "audit_id": "A"}})
        self.assertNotIn("S4", {p["target_screening_id"] for p in out["propagations"]})
        self.assertIn("S4", {x["target"] for x in out["cross_event_blocked"]})

    def test_conflicting_sources_block_propagation(self):
        out = wf.exact_duplicate_propagation(self.master(), {
            "S1": {"decision": "RELEVANT", "audit_id": "A"},
            "S2": {"decision": "NOT_RELEVANT", "reason_code": "REL_OFF_EVENT", "audit_id": "B"}})
        self.assertEqual(out["propagations"], [])
        self.assertEqual(len(out["conflicts"]), 1)


def _w(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


class QueueBlindingHistoryTests(unittest.TestCase):
    CASES = {  # article -> (current state, reason)
        "SYN-OK": ("RELEVANCE_PENDING", ""),
        "SYN-UNREAD": ("TEXT_FAILED", "UNREADABLE"),
        "SYN-MISMATCH": ("TEXT_FAILED", "BODY_MISMATCH"),
        "SYN-TEASER": ("TEXT_PARTIAL", "TEXT_PARTIAL_TEASER"),
        "SYN-NONART": ("INELIGIBLE", "NOT_AN_ARTICLE"),
    }

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        t = root / "tables"
        t.mkdir()
        ev = root / "event_list.csv"
        _w(ev, ["event_id", "event_name", "anchor_date", "keywords", "notes"],
           [{"event_id": "SYN-E1", "event_name": "Synthetic event", "anchor_date": "01-01-2027",
             "keywords": "synthetic", "notes": "SYNTHETIC"}])
        _w(t / "query_specs.csv", ["query_spec_id", "event_id"], [{"query_spec_id": "Q", "event_id": "SYN-E1"}])
        _w(t / "discovery_requests.csv", ["request_id", "query_spec_id"], [{"request_id": "R", "query_spec_id": "Q"}])
        hits, arts, qc, snaps = [], [], [], []
        for i, (aid, (state, code)) in enumerate(self.CASES.items()):
            url = f"https://example.org/{aid}"
            hits.append({"hit_id": f"H{i}", "request_id": "R", "article_id": aid, "url_raw": url,
                         "title_discovered": "SYN", "domain_discovered": "Synthetic Outlet"})
            arts.append({"article_id": aid, "url_canonical": url, "outlet_id": "Synthetic Outlet",
                         "event_ids": json.dumps(["SYN-E1"]), "pubdate_best_utc": "2027-01-01T00:00:00Z"})
            qc += [{"qc_row_id": f"{aid}-1", "article_id": aid, "state": "DISCOVERED", "reason_code": "", "flags": "[]"},
                   {"qc_row_id": f"{aid}-2", "article_id": aid, "state": "RELEVANCE_PENDING", "reason_code": "",
                    "flags": "[]"}]
            if state != "RELEVANCE_PENDING":   # a later superseding correction (as in Command 9)
                qc.append({"qc_row_id": f"{aid}-3", "article_id": aid, "state": state, "reason_code": code,
                           "flags": "[]"})
            snaps.append({"article_id": aid, "headline": "SYN", "body": f"SYNTHETIC text {aid}. " * 4,
                          "source_method": "WAYBACK", "created_utc": "2027-01-02T00:00:00Z"})
        _w(t / "discovery_hits.csv", list(hits[0]), hits)
        _w(t / "articles.csv", list(arts[0]), arts)
        _w(t / "qc_states.csv", ["qc_row_id", "article_id", "state", "reason_code", "flags"], qc)
        (root / "text_snapshots.jsonl").write_text("".join(json.dumps(s) + "\n" for s in snaps), encoding="utf-8")
        cands, events = wf.build_candidates(t, ev)
        self.work = root / "pkg"
        wf._safe_write_dataset(self.work, cands, events, refresh=False)

    def tearDown(self):
        self.tmp.cleanup()

    def test_excluded_and_unreadable_records_never_queued(self):
        queued = {wf.load_master(self.work)[r["screening_id"]]["original_article_id"]
                  for r in wf.load_candidates(self.work)}
        self.assertEqual(queued, {"SYN-OK"})
        self.assertTrue(wf.validate_workflow(self.work)["valid"])

    def test_queue_remains_blinded(self):
        for row in wf.load_candidates(self.work):
            self.assertEqual(set(row), set(wf.BLIND_FIELDS))
            self.assertNotIn("example.org", json.dumps(row))
            self.assertNotIn("Synthetic Outlet", json.dumps(row))

    def test_decision_history_preserved(self):
        cand = wf.load_candidates(self.work)[0]
        first = wf.append_decision(self.work, cand, "UNCERTAIN", "", "link unclear", "researcher")["current"]
        second = wf.append_decision(self.work, cand, "NOT_RELEVANT", "REL_PRE_EVENT", "preview", "researcher")["current"]
        log = wf.read_jsonl(self.work / "decision_audit.jsonl")
        self.assertEqual([r["decision"] for r in log], ["UNCERTAIN", "NOT_RELEVANT"])
        self.assertEqual(second["supersedes_audit_id"], first["audit_id"])
        self.assertEqual(second["previous_decision"], "UNCERTAIN")
        self.assertTrue(wf.validate_workflow(self.work)["valid"])


class BundleIntegrityTests(unittest.TestCase):
    def test_manifest_matches_bundle(self):
        m = json.loads((BUNDLE / "MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(m["version"], "SP-v1")
        self.assertEqual(m["status"], "DRAFT_NOT_FROZEN")       # Command 9 must not freeze
        self.assertEqual(spm.verify(), [])
        self.assertEqual({c["file"] for c in m["components"]}, {f for f, _ in spm.COMPONENTS})

    def test_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "SP-v1"
            shutil.copytree(BUNDLE, copy)
            with (copy / "02_EVENT_SCOPE_CARDS.md").open("a", encoding="utf-8") as fh:
                fh.write("\nedited\n")
            self.assertEqual(spm.verify(copy), ["02_EVENT_SCOPE_CARDS.md: hash mismatch"])

    def test_tool_reports_draft_version(self):
        self.assertEqual(wf.PROTOCOL_VERSION, "SP-v1-DRAFT")


if __name__ == "__main__":
    unittest.main()
