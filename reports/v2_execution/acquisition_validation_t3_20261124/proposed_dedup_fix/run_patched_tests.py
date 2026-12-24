"""Run the Phase 1A suite + new synthetic short-text cases against the PATCHED copy of v2_dedup (scratchpad only)."""
import importlib.util, io, json, os, sys, unittest
W, REPO = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(REPO, "scripts", "v2_data"))
import v2_ids  # noqa: F401  (patched module imports it)
spec = importlib.util.spec_from_file_location("v2_dedup", os.path.join(W, "v2_dedup.py"))
P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P); sys.modules["v2_dedup"] = P
spec_o = importlib.util.spec_from_file_location("v2_dedup_orig", os.path.join(W, "v2_dedup_orig.py"))
O = importlib.util.module_from_spec(spec_o); spec_o.loader.exec_module(O)
sys.path.insert(0, os.path.join(REPO, "scripts", "v2_data", "tests"))
import test_v2_data as T
assert T.D is P, "existing suite must run against the patched module"

FULL = T.BASE + " " + T.DIFFERENT  # synthetic long article
TEASER = T.BASE[:150]               # synthetic teaser = first 150 chars of the same story (short)
UNREL_SHORT = "Quarterly bond yields slipped as investors weighed central bank remarks on inflation."
SHARED_VOCAB_SHORT = "Synthetic two-line notice about a library opening hours change in an imaginary town square."
KW = dict(tau_low=0.25, tau_high=0.85, min_chars=200, exhaustive=True)

def naive_classify(j, *, tau_low, tau_high, same_event, identical, short, containment=None):
    if identical: return "EXACT_DUPLICATE"
    if j < tau_low: return "DISTINCT"            # the 'obvious' reorder
    if short: return "REVIEW_SHORT_TEXT"
    if not same_event: return "REVIEW_CROSS_EVENT"
    return "NEAR_DUPLICATE_PROPOSED" if j >= tau_high else "REVIEW_UNCERTAIN"

def classes(mod, items):
    return {(r["item_a"], r["item_b"]): r["pair_class"] for r in mod.find_near_duplicates(items, **KW)}

class NewShortTextCases(unittest.TestCase):
    def items(self, *specs): return [{"item_id": i, "event_ids": ["SYN-E1"], "body": b} for i, b in specs]
    def test_unrelated_short_vs_long_is_distinct(self):
        it = self.items(("SYN-A", UNREL_SHORT), ("SYN-B", FULL))
        self.assertEqual(classes(O, it).get(("SYN-A", "SYN-B")), "REVIEW_SHORT_TEXT")  # current behaviour
        self.assertNotIn(("SYN-A", "SYN-B"), classes(P, it))                           # patched: DISTINCT (omitted)
    def test_teaser_inside_full_article_still_reviewed(self):
        it = self.items(("SYN-A", TEASER), ("SYN-B", FULL))
        sa, sb = P.shingles(TEASER), P.shingles(FULL)
        self.assertLess(P.jaccard(sa, sb), 0.25)                      # low Jaccard, driven by length
        self.assertGreater(len(sa & sb) / min(len(sa), len(sb)), 0.9) # but contained
        self.assertEqual(classes(P, it)[("SYN-A", "SYN-B")], "REVIEW_SHORT_TEXT")
        self.assertEqual(naive_classify(P.jaccard(sa, sb), tau_low=.25, tau_high=.85, same_event=True,
                                        identical=False, short=True), "DISTINCT")  # naive reorder would miss it
    def test_short_near_copy_reviewed_and_identical_short_exact(self):
        s = "Synthetic short notice about the river level in the invented town."
        it = self.items(("SYN-A", s), ("SYN-B", s + " Updated."), ("SYN-C", s.upper()))
        c = classes(P, it)
        self.assertEqual(c[("SYN-A", "SYN-B")], "REVIEW_SHORT_TEXT")
        self.assertEqual(c[("SYN-A", "SYN-C")], "EXACT_DUPLICATE")
    def test_two_unrelated_short_texts_distinct(self):
        it = self.items(("SYN-A", UNREL_SHORT), ("SYN-B", "Synthetic note: the invented ferry timetable moves to winter hours."))
        self.assertIn(("SYN-A", "SYN-B"), classes(O, it)); self.assertNotIn(("SYN-A", "SYN-B"), classes(P, it))
    def test_shared_vocabulary_short_text_is_reviewed_conservatively(self):
        it = self.items(("SYN-A", SHARED_VOCAB_SHORT), ("SYN-B", FULL))  # containment 0.264 >= tau_low 0.25
        self.assertEqual(classes(P, it)[("SYN-A", "SYN-B")], "REVIEW_SHORT_TEXT")
    def test_classify_pair_backward_compatible(self):
        for j in (0.0, 0.5, 0.95):
            self.assertEqual(P.classify_pair(j, tau_low=.25, tau_high=.85, same_event=True, identical=False, short=True),
                             O.classify_pair(j, tau_low=.25, tau_high=.85, same_event=True, identical=False, short=True))
    def test_long_text_paths_unchanged(self):
        it = self.items(("SYN-A", T.BASE), ("SYN-B", T.NEAR), ("SYN-C", T.UNCERTAIN), ("SYN-D", T.DIFFERENT))
        self.assertEqual(classes(O, it), classes(P, it))

suite = unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromModule(T),
                            unittest.defaultTestLoader.loadTestsFromTestCase(NewShortTextCases)])
buf = io.StringIO(); r = unittest.TextTestRunner(stream=buf, verbosity=1).run(suite)
print(buf.getvalue().strip().splitlines()[-1], f"| run={r.testsRun} fail={len(r.failures)} err={len(r.errors)} skip={len(r.skipped)}")
for f in r.failures + r.errors: print(f[0], f[1][-400:])
# informational: T2 extracted sample (exploratory thresholds as in T2)
items = [{"item_id": x["article_id"], "event_ids": ["E"], "body": x["body"]} for x in
         map(json.loads, open(os.path.join(REPO, "reports/v2_execution/mediacloud_feasibility_20261124/EXTRACTED_TEXT_SAMPLE.jsonl"), encoding="utf-8"))]
ev = {}
for e in ("E009", "E006"):
    pass
import csv
for row in csv.DictReader(open(os.path.join(REPO, "reports/v2_execution/mediacloud_feasibility_20261124/EXTRACTION_SAMPLE_RESULTS.csv"), encoding="utf-8")):
    ev[row["article_id"]] = row["event_id"]
for it in items: it["event_ids"] = [ev[it["item_id"]]]
for name, mod in (("original", O), ("patched", P)):
    res = mod.find_near_duplicates(items, tau_low=0.30, tau_high=0.80, min_chars=500, exhaustive=True)
    print(name, len(res), "pairs:", sorted(x["pair_class"] for x in res))
