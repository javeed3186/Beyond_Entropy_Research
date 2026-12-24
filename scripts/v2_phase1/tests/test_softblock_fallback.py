"""Synthetic tests for the bounded soft-block archive fallback (Command 7, 2026-11-24).

No network: HTTP is stubbed. All tables are synthetic (SYN- data, example.org URLs) in a temporary directory.
Run: .venv-v2/Scripts/python.exe -I -B -m unittest discover -s scripts/v2_phase1/tests -v
"""
import csv
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1] / "v2_data"))
import collect_v2_phase1_20261124 as C  # noqa: E402
import archive_fallback_20261124 as A  # noqa: E402
import v2_ids  # noqa: E402
import v2_schema  # noqa: E402

T0 = "2027-01-01T00:00:00Z"
ARTICLE_HTML = ("<html><head><title>SYNTHETIC storm report</title></head><body><article>"
                + "".join(f"<p>SYNTHETIC paragraph {i} about the synthetic storm making landfall with strong winds "
                          f"and heavy rain across the invented coastal town.</p>" for i in range(12))
                + "</article></body></html>")
CASES = {  # name: (category, publisher robots_allowed, page body, paywall marker)
    "S1": ("SOFT_BLOCK_SCRIPT_WALL", "true", "JavaScript is disabled in your browser. Please enable JavaScript.", False),
    "S2": ("SOFT_BLOCK_NAVIGATION_ONLY", "true", "Home\nNews\nSport\nAbout\nContact", False),
    "S3": ("SOFT_BLOCK_SCRIPT_WALL", "false", "JavaScript is disabled in your browser.", False),        # robots
    "S4": ("SOFT_BLOCK_BOT_CHECK", "true", "Access denied. You don't have permission to view this page.", False),
    "S5": ("SOFT_BLOCK_BOT_CHECK", "true", "Sign up for our newsletter. This site is protected by reCAPTCHA.", False),
}


class FakeResp:
    def __init__(self, status, text="", payload=None, url=""):
        self.status_code, self.text, self._payload, self.url = status, text, payload, url
        self.content = text.encode("utf-8")

    def json(self):
        return self._payload


class SoftBlockTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="softblock_")
        root = Path(self.tmp.name)
        self.saved = {n: getattr(C, n) for n in ("REPO", "RAW", "PROC", "REP", "L1")}
        self.saved_a = (A.REPO, A.IA_GAP, A.RETRY_WAIT)
        C.REPO, C.RAW, C.PROC, C.REP = root, root / "raw", root / "proc", root / "rep"
        C.L1 = C.PROC / "tables"
        A.REPO, A.IA_GAP, A.RETRY_WAIT = root, 0, 0
        C.L1.mkdir(parents=True)
        C.REP.mkdir(parents=True)
        self.ids, arts, att, qc, snaps = {}, [], [], [], []
        names = list(CASES) + ["OUT"]  # OUT = outsider, not in the approved list
        for name in names:
            url = f"https://example.org/syn/{name.lower()}"
            aid = v2_ids.article_id(url)
            self.ids[name] = aid
            cat, robots, body, pay = CASES.get(name, ("", "true", "JavaScript is disabled.", False))
            arts.append(dict(article_id=aid, url_canonical=v2_ids.canonicalize_url(url), urls_seen=[url],
                             event_ids=["SYN-E1"], first_discovered_utc=T0, discovery_sources=["SYNTHETIC"],
                             pubdate_best_utc=T0, pubdate_basis="DISCOVERY",
                             canon_rules_version=v2_ids.URLCANON_RULES_VERSION))
            att.append(dict(attempt_id=f"RA-{aid}-PUB-1", article_id=aid, method="PUBLISHER", attempt_utc=T0,
                            url_requested=url, final_url=url, http_status=200, robots_allowed=robots == "true",
                            outcome="OK", n_words=len(body.split())))
            for i, st in enumerate(["DISCOVERED", "URL_CANONICAL", "FETCH_PENDING", "TEXT_OK", "AUTO_QC",
                                    "RELEVANCE_PENDING"], start=1):
                qc.append(dict(qc_row_id=f"QC-{aid}-{i:02d}", article_id=aid, state=st, flags=[], decided_by="RULE",
                               decided_utc=T0))
            snaps.append({"snapshot_id": f"TS-{aid}-PUB-1", "article_id": aid, "source_method": "PUBLISHER",
                          "headline": "SYN", "body": body, "n_words": len(body.split()), "paywall_marker": pay,
                          "content_cluster_id": v2_ids.content_cluster_id(body), "created_utc": T0})
        v2_schema.append_rows(str(C.L1 / "articles.csv"), "articles", arts)
        v2_schema.append_rows(str(C.L1 / "retrieval_attempts.csv"), "retrieval_attempts", att)
        v2_schema.append_rows(str(C.L1 / "qc_states.csv"), "qc_states", qc)
        (C.PROC / "text_snapshots.jsonl").write_text("".join(json.dumps(s) + "\n" for s in snaps), encoding="utf-8")
        self.list_path = root / "approved.csv"
        with self.list_path.open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["article_id", "event_id", "category", "source_method", "n_words", "outlet", "body_start"])
            for name, (cat, *_rest) in CASES.items():
                w.writerow([self.ids[name], "SYN-E1", cat, "PUBLISHER", 5, "example.org", "SYN"])
            w.writerow([self.ids["OUT"], "SYN-E1", "TEASER_CONTACT_FOR_FULL", "PUBLISHER", 5, "example.org", "SYN"])
        self.sha = hashlib.sha256(self.list_path.read_bytes()).hexdigest()
        self.calls = []

    def tearDown(self):
        for n, v in self.saved.items():
            setattr(C, n, v)
        A.REPO, A.IA_GAP, A.RETRY_WAIT = self.saved_a
        self.tmp.cleanup()

    def approved(self, n=5):
        return A.load_softblock_list(self.list_path, self.sha, n)

    def http(self, url, **kw):
        self.calls.append((url, kw.get("params", {}).get("url", "")))
        if url.endswith("/cdx/search/cdx"):
            return FakeResp(200, payload=[["timestamp", "original", "statuscode", "mimetype"],
                                          ["20270101120000", kw["params"]["url"], "200", "text/html"]])
        return FakeResp(200, text=ARTICLE_HTML, url=url)

    def state(self, name):
        cur = {}
        for r in C.read_csv(C.L1 / "qc_states.csv"):
            cur[r["article_id"]] = r
        return cur[self.ids[name]]

    # ------------------------------------------------------------------ approved list
    def test_list_must_match_hash_and_count(self):
        self.assertEqual(sorted(self.approved()), sorted(self.ids[n] for n in CASES))  # non-soft-block row ignored
        with self.assertRaises(SystemExit):
            A.load_softblock_list(self.list_path, "0" * 64, 5)
        with self.assertRaises(SystemExit):
            A.load_softblock_list(self.list_path, self.sha, 65)

    # ------------------------------------------------------------------ Stage B corrections
    def test_correction_batch_rejected_atomically_if_any_record_invalid(self):
        v2_schema.append_rows(str(C.L1 / "qc_states.csv"), "qc_states", [dict(
            qc_row_id=f"QC-{self.ids['S2']}-07", article_id=self.ids["S2"], state="INELIGIBLE",
            reason_code="NOT_AN_ARTICLE", flags=[], decided_by="RULE", decided_utc=T0)])
        before = (C.L1 / "qc_states.csv").read_bytes()
        with self.assertRaises(SystemExit):
            A.correct_softblock(apply=True, approved=self.approved())
        self.assertEqual((C.L1 / "qc_states.csv").read_bytes(), before)

    def test_correction_appends_superseding_rows_and_preserves_history(self):
        before = (C.L1 / "qc_states.csv").read_bytes()
        rows = A.correct_softblock(apply=True, approved=self.approved())
        self.assertEqual(len(rows), 5)
        after = (C.L1 / "qc_states.csv").read_bytes()
        self.assertTrue(after.startswith(before))  # append-only: original history intact
        s1 = self.state("S1")
        self.assertEqual((s1["state"], s1["supersedes_qc_row_id"]), ("RECOVERY_PENDING", f"QC-{self.ids['S1']}-06"))
        self.assertIn("previous state RELEVANCE_PENDING", s1["note"])
        self.assertEqual(self.state("OUT")["state"], "RELEVANCE_PENDING")  # outsider untouched
        self.assertTrue(v2_schema.validate_dir(str(C.L1))["valid"])

    def test_run_without_correction_makes_no_request(self):
        A.run_softblock(approved=self.approved(), http_get=self.http)
        self.assertEqual(self.calls, [])

    # ------------------------------------------------------------------ Stage C bounded fallback
    def test_only_approved_unrestricted_records_are_requested(self):
        A.correct_softblock(apply=True, approved=self.approved())
        pub_before = [r for r in C.read_csv(C.L1 / "retrieval_attempts.csv") if r["method"] == "PUBLISHER"]
        log = {e["article_id"]: e for e in A.run_softblock(approved=self.approved(), http_get=self.http)}
        requested = {u for _, u in self.calls if u}
        expect = {f"https://example.org/syn/{n}" for n in ("s1", "s2", "s5")}
        self.assertEqual(requested, expect)                      # S3 robots, S4 access denied: never requested
        self.assertNotIn(self.ids["OUT"], log)                    # outsider never processed
        self.assertEqual(log[self.ids["S3"]]["action"], "CLOSED_RESTRICTED")
        self.assertEqual(log[self.ids["S4"]]["action"], "CLOSED_RESTRICTED")
        self.assertEqual(log[self.ids["S5"]]["action"], "ATTEMPTED")  # reCAPTCHA footer alone is not a restriction
        self.assertEqual((self.state("S3")["state"], self.state("S3")["reason_code"]), ("TEXT_FAILED", "TEXT_FAILED_ROBOTS"))
        self.assertEqual(self.state("S4")["state"], "TEXT_FAILED")
        self.assertEqual(self.state("S1")["state"], "TEXT_OK")
        att = C.read_csv(C.L1 / "retrieval_attempts.csv")
        self.assertEqual([r for r in att if r["method"] == "PUBLISHER"], pub_before)  # publisher rows preserved
        wb = [r for r in att if r["method"] == "WAYBACK"]
        self.assertEqual(len(wb), 5)                             # separately recorded (3 attempted + 2 restricted)
        self.assertEqual({r["outcome"] for r in wb if r["article_id"] in (self.ids["S3"], self.ids["S4"])},
                         {"NOT_ATTEMPTED_RESTRICTED"})
        snap = [json.loads(l) for l in open(C.PROC / "text_snapshots.jsonl", encoding="utf-8")][-1]
        self.assertEqual((snap["source_method"], snap["capture_id"]), ("WAYBACK", "20270101120000"))
        self.assertTrue(v2_schema.validate_dir(str(C.L1))["valid"], v2_schema.validate_dir(str(C.L1))["errors"])

    def test_duplicate_archive_attempt_rejected(self):
        A.correct_softblock(apply=True, approved=self.approved())
        A.run_softblock(approved=self.approved(), http_get=self.http)
        n_rows = len(C.read_csv(C.L1 / "retrieval_attempts.csv"))
        self.calls.clear()
        log = A.run_softblock(approved=self.approved(), http_get=self.http)
        self.assertEqual(self.calls, [])
        self.assertEqual(len(C.read_csv(C.L1 / "retrieval_attempts.csv")), n_rows)
        self.assertTrue(all(e["action"] in ("REJECTED_DUPLICATE",) for e in log))
        with self.assertRaises(SystemExit):  # correction also refuses records that already have an archive attempt
            A.correct_softblock(apply=False, approved=self.approved())


if __name__ == "__main__":
    unittest.main()
