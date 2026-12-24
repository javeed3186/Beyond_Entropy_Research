"""Tests for the ABS human-validation harness (SYNTHETIC data only; nothing is written inside the repository).

Run from the repository root:  python -I -B -m unittest discover -s scripts/phase4_abs/tests
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import validate_against_human as V  # noqa: E402

COLS = ["canonical_unit_id", "representative_record_id", "annotator_id", "annotation_round", "construct", "value",
        "insufficient_evidence_code", "rationale", "evidence_span", "quote_affected", "codebook_version",
        "annotation_date", "annotation_provenance", "ai_tools_used", "notes"]


def synth(tmp, n=40, prov="INDEPENDENT_HUMAN_BLIND", tools="NONE", rnd="SYNTH_RELIABILITY", annotators=("SA1", "SA2"),
          extra_unit=False):
    rng = np.random.default_rng(1)
    s = rng.integers(0, 5, n)
    d = (rng.random(n) < 0.3).astype(int)
    abs_t = pd.DataFrame({"input_group_id": [f"I_{i:03d}" for i in range(n)], "content_cluster_id": [f"C_{i:03d}" for i in range(n)],
                          "event_id": "SYNTH", "record_ids": [f"{1000 + i}" for i in range(n)], "S_oof": s, "F_oof": 2,
                          "D_oof": d * 2, "cos_headline_lead": 0.8 - 0.5 * d, "sbert_cos_headline_lead": 0.9 - 0.4 * d,
                          "headline_device_count": s // 2, "n_words": rng.integers(100, 900, n)})
    abs_t.to_csv(tmp / "abs.csv", index=False)
    rows = []
    for i in range(n + (1 if extra_unit else 0)):
        for a in annotators:
            for con, val in (("S_body", s[i % n]), ("D", d[i % n] * 2), ("S_head", s[i % n] // 2)):
                r = dict.fromkeys(COLS, "")
                r.update(canonical_unit_id=f"U_{i:03d}", representative_record_id=str(1000 + i), annotator_id=a,
                         annotation_round=rnd, construct=con, value=str(int(val)), codebook_version="draft-0.5",
                         annotation_provenance=prov, ai_tools_used=tools)
                rows.append(r)
    pd.DataFrame(rows, columns=COLS).to_csv(tmp / "long.csv", index=False)
    rel = {"provisional": False, "alpha": [
        {"construct": "S_body", "alpha": 0.85, "ci95_lo": 0.70}, {"construct": "D", "alpha": 0.82, "ci95_lo": 0.68},
        {"construct": "S_head", "alpha": 0.75, "ci95_lo": 0.60}]}
    (tmp / "rel.json").write_text(json.dumps(rel))
    return tmp


def args(tmp, out="out", **kw):
    a = ["--human-long", str(tmp / "long.csv"), "--reliability-json", str(tmp / "rel.json"), "--abs-table",
         str(tmp / "abs.csv"), "--out-dir", str(tmp / out), "--synthetic-test"]
    return a


class TestHarness(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.tmp = Path(self._td.name)

    def tearDown(self):
        self._td.cleanup()

    def test_end_to_end_synthetic(self):
        synth(self.tmp)
        self.assertEqual(V.main(args(self.tmp)), 0)
        s = json.loads((self.tmp / "out/VALIDATION_SUMMARY.json").read_text())
        self.assertTrue(s["synthetic"])
        self.assertTrue(s["construct_status"]["S_head"].startswith("NOT VALIDATABLE"))     # alpha 0.75 < 0.800
        res = {r["pair"]: r for r in s["results"]}
        self.assertAlmostEqual(res["P1"]["estimate"], 1.0, places=9)                       # S_oof == human S_body
        self.assertAlmostEqual(res["P2"]["estimate"], 1.0, places=9)                       # D_oof separates D>0
        self.assertAlmostEqual(res["S3"]["estimate"], 1.0, places=9)                       # lower cosine = misaligned
        self.assertNotIn("S1", res)                                                        # S_head pairs not run
        self.assertTrue(res["P1"]["ci_lower_above_null"])
        self.assertAlmostEqual(res["P1"]["human_human_mean_pairwise_rho"], 1.0, places=9)

    def test_refuses_pending_declaration(self):
        synth(self.tmp, prov="INDEPENDENT_HUMAN_BLIND_DECLARATION_PENDING")
        self.assertEqual(V.main(args(self.tmp)), 2)
        self.assertFalse((self.tmp / "out").exists())

    def test_refuses_ai_tools(self):
        synth(self.tmp, tools="USED")
        self.assertEqual(V.main(args(self.tmp)), 2)

    def test_refuses_calibration_round(self):
        synth(self.tmp, rnd="SYNTH_CALIBRATION_1")
        self.assertEqual(V.main(args(self.tmp)), 2)

    def test_refuses_synthetic_without_flag(self):
        synth(self.tmp)
        a = [x for x in args(self.tmp) if x != "--synthetic-test"]
        self.assertEqual(V.main(a), 2)

    def test_refuses_provisional_reliability_record(self):
        synth(self.tmp)
        rel = json.loads((self.tmp / "rel.json").read_text()); rel["provisional"] = True
        (self.tmp / "rel.json").write_text(json.dumps(rel))
        self.assertEqual(V.main(args(self.tmp)), 2)

    def test_refuses_single_annotator(self):
        synth(self.tmp, annotators=("SA1",))
        self.assertEqual(V.main(args(self.tmp)), 2)

    def test_refuses_unmapped_unit(self):
        synth(self.tmp, extra_unit=True)
        self.assertEqual(V.main(args(self.tmp)), 2)

    def test_refuses_existing_output(self):
        synth(self.tmp)
        (self.tmp / "out").mkdir()
        self.assertEqual(V.main(args(self.tmp)), 2)

    def test_real_abs_table_builds(self):
        """The real Phase 4 run yields one row per input group, unique record ids, out-of-fold predictions only."""
        t = V.build_abs_table()
        self.assertEqual(len(t), t.input_group_id.nunique())
        rids = [r for x in t.record_ids for r in str(x).split(";")]
        self.assertEqual(len(rids), len(set(rids)))
        self.assertGreaterEqual(t.S_oof.notna().sum(), 540)
        self.assertFalse(t.n_words.isna().any())


if __name__ == "__main__":
    unittest.main()
