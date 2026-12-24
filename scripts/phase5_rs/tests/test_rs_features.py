"""Tests for the Phase 5 RS feature-only prototype. Crafted text only; nothing is written.
Run from the repository root:  python -I -B -m unittest discover -s scripts/phase5_rs/tests -v"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.dont_write_bytecode = True
import rs_features as RS

TXT = ('The mayor said the bridge will reopen. According to officials, 3 lanes were damaged. "We are working hard," '
       'Smith told reporters. However, the cause remains unclear because inspections are ongoing. Therefore, delays may continue.')


class TestStructure(unittest.TestCase):
    def test_counts(self):
        s = RS.structure(TXT)
        self.assertEqual(s["n_sentences"], 5)
        self.assertEqual(s["n_words"], len(RS.words(TXT)))
        self.assertAlmostEqual(s["mean_words_per_sentence"], s["n_words"] / 5)

    def test_single_sentence_without_terminal_punctuation(self):
        self.assertEqual(RS.structure("no punctuation here")["n_sentences"], 1)


class TestAttribution(unittest.TestCase):
    def test_terms_and_shares(self):
        a = RS.source_attribution(TXT); nw = len(RS.words(TXT))
        self.assertAlmostEqual(a["attribution_verbs_per_1k_words"], 1000 * 3 / nw)      # said, according to, told
        self.assertAlmostEqual(a["according_to_per_1k_words"], 1000 * 1 / nw)
        self.assertAlmostEqual(a["quoted_spans_per_1k_words"], 1000 * 1 / nw)
        self.assertAlmostEqual(a["attributed_sentence_share"], 3 / 5)
        self.assertAlmostEqual(a["named_attribution_sentence_share"], 1 / 5)            # only "Smith told" has a non-initial capital

    def test_word_boundaries(self):
        a = RS.source_attribution("The saidamine compound was tested. Unsaid words remain.")
        self.assertEqual(a["attribution_verbs_per_1k_words"], 0.0)

    def test_curly_quotes(self):
        self.assertGreater(RS.source_attribution("He spoke: “this is fine” today.")["quoted_spans_per_1k_words"], 0)


class TestClaimProxiesAndConnectives(unittest.TestCase):
    def test_claim_proxies(self):
        c = RS.claim_proxies(TXT)
        self.assertAlmostEqual(c["numeric_sentence_share"], 1 / 5)
        self.assertAlmostEqual(c["hedged_sentence_share"], 2 / 5)                      # unclear; may

    def test_connectives(self):
        c = RS.connectives(TXT); nw = len(RS.words(TXT))
        self.assertAlmostEqual(c["causal_connectives_per_1k_words"], 1000 / nw)          # because
        self.assertAlmostEqual(c["contrastive_connectives_per_1k_words"], 1000 / nw)     # however
        self.assertAlmostEqual(c["inferential_connectives_per_1k_words"], 1000 / nw)     # therefore

    def test_excluded_ambiguous_terms(self):
        c = RS.connectives("It has rained since Monday, so roads are wet.")
        self.assertEqual(sum(c.values()), 0.0)

    def test_multiword_across_whitespace(self):
        self.assertGreater(RS.connectives("Roads closed as a\nresult of floods.")["causal_connectives_per_1k_words"], 0)


class TestContract(unittest.TestCase):
    def test_all_features_and_determinism(self):
        f1, f2 = RS.rs_features(TXT), RS.rs_features(TXT)
        self.assertEqual(list(f1), RS.FEATURES); self.assertEqual(f1, f2)
        self.assertEqual(sum(len(v) for v in RS.GROUPS.values()), len(RS.FEATURES))

    def test_shares_bounded(self):
        f = RS.rs_features(TXT)
        for k in RS.FEATURES:
            if k.endswith("_share"):
                self.assertTrue(0 <= f[k] <= 1, k)
            self.assertGreaterEqual(f[k], 0)

    def test_invalid_inputs(self):
        for b in ("", "   ", None, 5):
            with self.assertRaises(RS.RSError):
                RS.rs_features(b)

    def test_no_aggregate(self):
        with self.assertRaises(RS.RSError):
            RS.aggregate({"x": 1})

    def test_spec_hash_matches_frozen_file(self):
        import hashlib
        root = Path(__file__).resolve().parents[3]
        spec = root / "reports/phase5/RS_CONSTRUCT_AND_FEATURE_SPECIFICATION.md"
        self.assertEqual(hashlib.sha256(spec.read_bytes()).hexdigest(), RS.SPEC_SHA256)


if __name__ == "__main__":
    unittest.main()
