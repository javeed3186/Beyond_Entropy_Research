"""Tests for Phase 4 ABS v1. Synthetic / crafted inputs only; writes only to temporary directories.
Run from the repository root:  python -I -B -m unittest discover -s scripts/phase4_abs/tests -v"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.dont_write_bytecode = True
import numpy as np
import pandas as pd

import abs_common as A
import abs_components as K

BODY = "Officials said the river rose by two metres. Residents were moved to shelters. Roads remain closed."


def synth_units(n_clusters=30, per=2, events=("E1", "E2", "E3"), seed=1):
    """SYNTHETIC units: label-dependent vocabulary so a classifier can learn; clusters hold identical bodies."""
    rng = np.random.default_rng(seed); rows = []
    words = {0: "calm report routine statement", 1: "notable concern warning rising", 2: "shocking chaos horror disaster"}
    for c in range(n_clusters):
        lab = c % 3; ev = events[c % len(events)]
        for k in range(per):
            rows.append({"input_group_id": f"I{c}_{k}", "content_cluster_id": f"C{c}", "event_id": ev,
                         "representative_record_id": str(c * 10 + k), "label": lab,
                         "headline": f"SYNTH {words[lab]} {rng.integers(1000)}",
                         "body": f"SYNTH body {words[lab]} {words[lab]} cluster {c}. Second sentence here."})
    return pd.DataFrame(rows)


class TestFormatting(unittest.TestCase):
    def test_features(self):
        f = K.formatting_features("BREAKING: HUGE storm hits coast!!! Are you ready? 😱", BODY)
        self.assertEqual(f["headline_urgency_terms"], 1)
        self.assertEqual(f["headline_allcaps_words_4plus"], 2)            # BREAKING, HUGE
        self.assertEqual(f["headline_exclamations"], 3)
        self.assertEqual(f["headline_repeated_punct"], 1)
        self.assertEqual(f["headline_question"], 1)
        self.assertEqual(f["headline_emoji"], 1)
        self.assertEqual(f["headline_device_count"], 6)

    def test_neutral(self):
        f = K.formatting_features("Council approves budget for 2026", BODY)
        self.assertEqual(f["headline_device_count"], 0)
        self.assertEqual(f["headline_digits"], 1)
        self.assertTrue(0 <= f["headline_upper_letter_ratio"] <= 1)

    def test_urgency_word_boundaries(self):
        self.assertEqual(K.formatting_features("Delivery of livestock resumes", BODY)["headline_urgency_terms"], 0)

    def test_invalid_inputs(self):
        for h, b in [("", BODY), ("Headline", ""), ("   ", BODY), (None, BODY), ("H", 5)]:
            with self.assertRaises(A.ABSError):
                K.formatting_features(h, b)


class TestAlignment(unittest.TestCase):
    def setUp(self):
        self.al = K.LexicalAlignment().fit(["storm hits coast", "budget approved"], [BODY, "The council approved the budget."])

    def test_bounds_and_identity(self):
        s = self.al.score(["Residents moved to shelters"], ["Residents were moved to shelters. Other text follows."])
        self.assertTrue(0 <= s.cos_headline_lead[0] <= 1 and 0 <= s.cos_headline_body[0] <= 1)
        same = self.al.score(["council approved budget"], ["council approved budget"])
        self.assertAlmostEqual(same.cos_headline_body[0], 1.0, places=6)
        self.assertAlmostEqual(same.misalignment_proxy_lead[0], 0.0, places=6)

    def test_disjoint(self):
        s = self.al.score(["zebra quantum"], ["council approved budget"])
        self.assertEqual(s.cos_headline_body[0], 0.0)

    def test_lead(self):
        self.assertEqual(K.lead_text("A. B. C. D.", 3), "A. B. C.")
        self.assertEqual(K.lead_text("no punctuation at all"), "no punctuation at all")

    def test_invalid(self):
        with self.assertRaises(A.ABSError):
            self.al.score([""], [BODY])


class TestNoComposite(unittest.TestCase):
    def test_composite_refuses(self):
        with self.assertRaises(A.ABSError):
            K.composite({"S": 1, "F": 2})

    def test_score_article_missing_components(self):
        out = K.score_article("Storm hits coast", BODY, fitted={})
        self.assertEqual(out["S"]["status"], "UNAVAILABLE")
        self.assertIsNone(out["S"]["value"])
        self.assertEqual(out["D_alignment"]["status"], "UNAVAILABLE")
        self.assertNotIn("ABS", out); self.assertNotIn("total", out)

    def test_score_article_with_components(self):
        u = synth_units()
        fitted = {"S": K.TextClassifier().fit(u.headline, u.body, u.label),
                  "D_alignment": K.LexicalAlignment().fit(u.headline, u.body)}
        out = K.score_article("SYNTH shocking chaos", "SYNTH body shocking chaos horror.", fitted)
        self.assertIn(out["S"]["value"], [0, 1, 2]); self.assertEqual(out["F"]["status"], "UNAVAILABLE")


class TestSplitsAndLeakage(unittest.TestCase):
    def test_cluster_folds(self):
        u = synth_units()
        f1 = A.cluster_folds(u.content_cluster_id, k=5, seed=7); f2 = A.cluster_folds(u.content_cluster_id, k=5, seed=7)
        self.assertTrue((f1 == f2).all())                                    # deterministic
        self.assertEqual(set(f1), set(range(5)))
        self.assertTrue((pd.DataFrame({"c": u.content_cluster_id, "f": f1}).groupby("c").f.nunique() == 1).all())

    def test_leakage_detected(self):
        with self.assertRaises(A.ABSError):
            A.check_no_leakage(np.array(["C1", "C1", "C2"]), np.array([0, 1, 1]))

    def test_evaluate_supervised(self):
        u = synth_units(n_clusters=60)
        folds, oof, base, loeo = K.evaluate_supervised(u, k=5, seed=3, min_event_units=10)
        self.assertTrue((oof >= 0).all() and (base >= 0).all())
        self.assertEqual(len(loeo), 3)
        self.assertGreater(A.metrics(u.label, oof)["accuracy"], 0.9)        # learnable synthetic signal

    def test_loeo_refuses_cross_event_cluster(self):
        u = synth_units(n_clusters=60)
        u.loc[u.index[1], "event_id"] = "E2" if u.loc[u.index[0], "event_id"] != "E2" else "E3"   # cluster C0 in two events
        with self.assertRaises(A.ABSError):
            K.evaluate_supervised(u, k=5, seed=3, min_event_units=10)


class TestUnitsAndMetrics(unittest.TestCase):
    def test_build_units_conflicts_and_missing(self):
        df = pd.DataFrame({"record_id": ["1", "2", "3", "4", "5"], "event_id": ["E1"] * 5, "title": ["t"] * 5,
                           "article_text": ["a", "a", "b", "c", "c"], "input_group_id": ["G1", "G1", "G2", "G3", "G3"],
                           "content_cluster_id": ["C1", "C1", "C2", "C3", "C3"],
                           "final_S": [1, 1, np.nan, 0, 2], "final_F": [0] * 5, "final_D": [0] * 5})
        df["_rid"] = pd.to_numeric(df.record_id)
        u, x = A.build_units(df, "S")
        self.assertEqual(u.input_group_id.tolist(), ["G1"]); self.assertEqual(u.representative_record_id[0], "1")
        self.assertEqual(sorted(x.reason.str.split().str[0]), ["conflicting", "no"])

    def test_metrics(self):
        m = A.metrics([0, 1, 2, 2], [0, 1, 2, 2]); self.assertEqual(m["accuracy"], 1.0)
        self.assertAlmostEqual(m["quadratic_weighted_kappa"], 1.0)
        m = A.metrics([0, 0, 4], [1, 0, 2]); self.assertAlmostEqual(m["within_one_accuracy"], 2 / 3)
        self.assertEqual(sum(map(sum, m["confusion_matrix_rows_true_cols_pred"])), 3)

    def test_bootstrap_ci_deterministic(self):
        u = synth_units()
        a1 = A.cluster_bootstrap_ci(u.label, u.label, u.content_cluster_id, n_boot=50, seed=1)
        a2 = A.cluster_bootstrap_ci(u.label, u.label, u.content_cluster_id, n_boot=50, seed=1)
        self.assertEqual(a1, a2); self.assertEqual(a1["macro_f1_ci95"], [1.0, 1.0])


class TestClassifierAndIO(unittest.TestCase):
    def test_classifier_refusals_and_determinism(self):
        u = synth_units()
        with self.assertRaises(A.ABSError):
            K.TextClassifier().fit(u.headline, u.body, [1] * len(u))
        p1 = K.TextClassifier().fit(u.headline, u.body, u.label).predict(u.headline, u.body)
        p2 = K.TextClassifier().fit(u.headline, u.body, u.label).predict(u.headline, u.body)
        self.assertTrue((p1 == p2).all())
        with self.assertRaises(A.ABSError):
            K.TextClassifier().fit(u.headline, u.body, u.label).predict([""], ["x"])

    def test_dataset_hash_refusal_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "fake.csv"; p.write_text("record_id\n1\n", encoding="utf-8")
            with self.assertRaises(A.ABSError):
                A.load_records(data=p)
            o = A.mkdir_new(Path(d) / "o")
            with self.assertRaises(A.ABSError):
                A.mkdir_new(o)
            A.write_json(o / "x.json", {"a": 1})
            with self.assertRaises(FileExistsError):
                A.write_json(o / "x.json", {"a": 2})

    def test_cluster_definition_matches_reconcile_script(self):
        self.assertEqual(A.content_cluster_id("Some  TEXT\nhere"), A.content_cluster_id("some text here"))
        self.assertTrue(A.content_cluster_id("x").startswith("C_") and len(A.content_cluster_id("x")) == 18)


if __name__ == "__main__":
    unittest.main()
