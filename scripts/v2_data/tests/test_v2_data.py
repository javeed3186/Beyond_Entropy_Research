"""Synthetic tests for the V2 Phase 1A data layer (2026-11-24).

Fixtures are invented text with SYN- identifiers and reserved example.* domains (RFC 2606). No research articles,
no benchmark items, no labels. Threshold values used here (TEST_TAU_*) exist only to exercise code paths; they are
NOT research thresholds and must not be cited as such.

Run:  .venv-v2/Scripts/python.exe -I -B -m unittest discover -s scripts/v2_data/tests -v
"""
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, PKG)

import v2_dedup as D  # noqa: E402
import v2_ids as I  # noqa: E402
import v2_lang as L  # noqa: E402
import v2_manifest as M  # noqa: E402
import v2_schema as S  # noqa: E402

TEST_TAU_LOW, TEST_TAU_HIGH, TEST_MIN_CHARS = 0.25, 0.85, 200  # code-path fixtures only

BASE = (
    "The synthetic river in the fictional town of Example Vale rose by two metres overnight, according to the "
    "made-up regional water office. Residents of the low streets were told to move vehicles to higher ground. "
    "A spokesperson for the invented council said that the temporary barrier along the north bank had held, and "
    "that pumping crews would work through the weekend. Schools in the district will open late on Monday while "
    "engineers inspect the two older bridges. The office expects the water level to fall slowly over three days."
)
NEAR = BASE.replace("through the weekend", "until Sunday evening")
UNCERTAIN = BASE[: len(BASE) // 2] + (
    " Separately, the fictional orchestra announced a new winter season of free concerts in the market hall, "
    "with tickets available from the library desk and a children's programme on Saturday mornings."
)
DIFFERENT = (
    "A completely unrelated synthetic report describes a chess tournament held in an imaginary mountain village, "
    "where twelve players competed over five rounds. The winner, a retired teacher in this invented story, said "
    "the decisive game turned on an endgame with rooks and pawns. Organisers plan to hold the event again next "
    "spring and hope to attract players from neighbouring valleys and several distant coastal cities."
)
FRENCH = (
    "La rivière fictive de la petite ville a monté de deux mètres pendant la nuit, selon le bureau régional de "
    "l'eau. Les habitants des rues basses ont été invités à déplacer leurs véhicules vers des terrains plus élevés."
)


def v1_cluster(text):  # V1 rule re-implemented inline as an independent check
    return "C_" + hashlib.sha256(re.sub(r"\s+", " ", str(text).lower()).strip().encode("utf-8")).hexdigest()[:16]


# =============================================================================================== IDs
class TestIds(unittest.TestCase):
    def test_equivalent_urls_share_canonical_form_and_id(self):
        variants = [
            "https://example.org/news/storm-update",
            "http://www.example.org/news/storm-update/",
            "https://EXAMPLE.org/news/storm-update#comments",
            "https://example.org:443/news/storm-update?utm_source=x&utm_medium=y",
            "https://example.org/news/storm-update?fbclid=abc",
        ]
        canon = {I.canonicalize_url(u) for u in variants}
        self.assertEqual(canon, {"https://example.org/news/storm-update"})
        self.assertEqual(len({I.article_id(u) for u in variants}), 1)

    def test_query_parameters_sorted_and_content_params_kept(self):
        a = I.canonicalize_url("https://example.org/a?b=2&a=1&utm_campaign=z")
        b = I.canonicalize_url("https://example.org/a?a=1&b=2")
        self.assertEqual(a, b)
        self.assertEqual(a, "https://example.org/a?a=1&b=2")
        self.assertNotEqual(I.article_id("https://example.org/a?id=1"), I.article_id("https://example.org/a?id=2"))

    def test_distinct_paths_give_distinct_ids(self):
        self.assertNotEqual(I.article_id("https://example.org/x"), I.article_id("https://example.org/y"))
        self.assertNotEqual(I.article_id("https://example.org/x"), I.article_id("https://example.net/x"))

    def test_ports_root_and_percent_encoding(self):
        self.assertEqual(I.canonicalize_url("http://example.org:80"), "https://example.org/")
        self.assertEqual(I.canonicalize_url("https://example.org:8080/a/"), "https://example.org:8080/a")
        self.assertEqual(I.canonicalize_url("https://example.org/caf%c3%a9"),
                         I.canonicalize_url("https://example.org/caf%C3%A9"))

    def test_invalid_urls_raise(self):
        for bad in ["", "   ", "ftp://example.org/a", "not a url", None, "https:///nohost"]:
            with self.assertRaises(ValueError, msg=repr(bad)):
                I.canonicalize_url(bad)

    def test_id_formats_and_determinism(self):
        aid = I.article_id("https://example.org/a")
        self.assertRegex(aid, r"^A[0-9a-f]{16}$")
        self.assertEqual(aid, I.article_id("https://example.org/a"))
        self.assertRegex(I.content_cluster_id("x"), r"^C_[0-9a-f]{16}$")
        self.assertRegex(I.input_group_id("t", "x"), r"^I_[0-9a-f]{16}$")

    def test_cluster_ids_match_v1_definition(self):
        for t in [BASE, "  Mixed   CASE\ttext \n", ""]:
            self.assertEqual(I.content_cluster_id(t), v1_cluster(t))
        self.assertEqual(I.content_cluster_id(BASE), I.content_cluster_id("  " + BASE.upper().replace(" ", "\n ")))
        expected = "I_" + hashlib.sha256(("headline" + "\n" + I.normalize(BASE)).encode()).hexdigest()[:16]
        self.assertEqual(I.input_group_id("  HEADLINE ", BASE), expected)
        self.assertNotEqual(I.input_group_id("Headline A", BASE), I.input_group_id("Headline B", BASE))

    def test_collision_detector(self):
        self.assertEqual(I.detect_id_collisions(["https://example.org/a", "http://www.example.org/a/",
                                                 "https://example.org/b"]), {})
        self.assertEqual(I.domain_of("http://www.Example.org/a"), "example.org")


# =============================================================================================== language
class TestLang(unittest.TestCase):
    kw = dict(min_prob=0.90, min_chars=40)

    def test_english_ok(self):
        r = L.detect_language(BASE, **self.kw)
        self.assertEqual((r["lang_detected"], r["lang_qc_status"], r["lang_hold_reason"]), ("en", "LANG_OK", ""))
        self.assertEqual(r["lang_detector"], "langdetect")
        self.assertEqual(r["lang_detector_version"], "1.0.9")

    def test_non_target_is_hold_not_exclusion(self):
        r = L.detect_language(FRENCH, **self.kw)
        self.assertEqual(r["lang_detected"], "fr")
        self.assertEqual(r["lang_qc_status"], "HOLD_LANG_NON_TARGET")
        self.assertEqual(r["lang_hold_reason"], "LANG_NON_ENGLISH")
        self.assertNotIn("EXCLUDE", json.dumps(r))

    def test_short_and_undetectable_text_are_held(self):
        r = L.detect_language("Too short.", **self.kw)
        self.assertEqual((r["lang_qc_status"], r["lang_hold_reason"], r["lang_hold_detail"]),
                         ("HOLD_LANG_UNCERTAIN", "LANG_UNCERTAIN", "TOO_SHORT"))
        r = L.detect_language("1234567890 " * 8, **self.kw)
        self.assertEqual((r["lang_qc_status"], r["lang_hold_detail"]), ("HOLD_LANG_UNCERTAIN", "DETECTOR_ERROR"))

    def test_low_probability_is_held(self):
        r = L.detect_language(BASE, min_prob=1.0, min_chars=40)
        if r["lang_prob"] < 1.0:
            self.assertEqual((r["lang_qc_status"], r["lang_hold_detail"]), ("HOLD_LANG_UNCERTAIN", "LOW_PROBABILITY"))
        else:  # detector certain: still must not be excluded
            self.assertEqual(r["lang_qc_status"], "LANG_OK")

    def test_nothing_is_dropped(self):
        items = [("SYN-1", BASE), ("SYN-2", FRENCH), ("SYN-3", ""), ("SYN-4", None), ("SYN-5", "12345 " * 20)]
        out = L.detect_many(items, **self.kw)
        self.assertEqual([o["item_id"] for o in out], [i for i, _ in items])
        self.assertTrue(all(o["lang_qc_status"] for o in out))

    def test_thresholds_required_and_validated(self):
        with self.assertRaises(TypeError):
            L.detect_language(BASE)
        with self.assertRaises(ValueError):
            L.detect_language(BASE, min_prob=None, min_chars=10)
        with self.assertRaises(ValueError):
            L.detect_language(BASE, min_prob=1.5, min_chars=10)

    def test_deterministic(self):
        a = [L.detect_language(t, **self.kw) for t in (BASE, FRENCH, UNCERTAIN)]
        b = [L.detect_language(t, **self.kw) for t in (BASE, FRENCH, UNCERTAIN)]
        self.assertEqual(a, b)


# =============================================================================================== dedup
def _items(*specs):
    return [{"item_id": i, "event_ids": ev, "body": body} for i, ev, body in specs]


def _run(items, **kw):
    args = dict(tau_low=TEST_TAU_LOW, tau_high=TEST_TAU_HIGH, min_chars=TEST_MIN_CHARS)
    args.update(kw)
    return {(r["item_a"], r["item_b"]): r for r in D.find_near_duplicates(items, **args)}


class TestDedup(unittest.TestCase):
    def test_similarity_ordering_of_fixtures(self):
        sb = D.shingles(BASE)
        j_near, j_unc, j_diff = (D.jaccard(sb, D.shingles(t)) for t in (NEAR, UNCERTAIN, DIFFERENT))
        self.assertGreaterEqual(j_near, TEST_TAU_HIGH)
        self.assertTrue(TEST_TAU_LOW <= j_unc < TEST_TAU_HIGH, j_unc)
        self.assertLess(j_diff, TEST_TAU_LOW)

    def test_exact_duplicate(self):
        res = _run(_items(("SYN-A", ["SYN-E1"], BASE), ("SYN-B", ["SYN-E1"], "  " + BASE.upper())), exhaustive=True)
        self.assertEqual(res[("SYN-A", "SYN-B")]["pair_class"], "EXACT_DUPLICATE")
        self.assertEqual(len(D.exact_groups(_items(("SYN-A", [], BASE), ("SYN-B", [], BASE.lower())))), 1)

    def test_obvious_near_duplicate_proposed(self):
        res = _run(_items(("SYN-A", ["SYN-E1"], BASE), ("SYN-B", ["SYN-E1"], NEAR)), exhaustive=True)
        r = res[("SYN-A", "SYN-B")]
        self.assertEqual(r["pair_class"], "NEAR_DUPLICATE_PROPOSED")
        self.assertTrue(r["above_threshold"])

    def test_clearly_different_not_reported(self):
        self.assertEqual(_run(_items(("SYN-A", ["SYN-E1"], BASE), ("SYN-B", ["SYN-E1"], DIFFERENT)),
                              exhaustive=True), {})

    def test_uncertain_goes_to_review(self):
        res = _run(_items(("SYN-A", ["SYN-E1"], BASE), ("SYN-B", ["SYN-E1"], UNCERTAIN)), exhaustive=True)
        self.assertEqual(res[("SYN-A", "SYN-B")]["pair_class"], "REVIEW_UNCERTAIN")
        self.assertFalse(res[("SYN-A", "SYN-B")]["above_threshold"])

    def test_cross_event_safeguard(self):
        res = _run(_items(("SYN-A", ["SYN-E1"], BASE), ("SYN-B", ["SYN-E2"], NEAR),
                          ("SYN-C", ["SYN-E2"], BASE)), exhaustive=True)
        self.assertEqual(res[("SYN-A", "SYN-B")]["pair_class"], "REVIEW_CROSS_EVENT")
        self.assertEqual(res[("SYN-A", "SYN-C")]["pair_class"], "EXACT_DUPLICATE")  # identical body only

    def test_short_text_goes_to_review(self):
        short = "Synthetic short notice about the river level in the invented town."
        res = _run(_items(("SYN-A", ["SYN-E1"], short), ("SYN-B", ["SYN-E1"], short + " Updated.")),
                   exhaustive=True)
        self.assertEqual(res[("SYN-A", "SYN-B")]["pair_class"], "REVIEW_SHORT_TEXT")

    def test_thresholds_required_and_validated(self):
        items = _items(("SYN-A", [], BASE), ("SYN-B", [], NEAR))
        with self.assertRaises(TypeError):
            D.find_near_duplicates(items)
        with self.assertRaises(ValueError):
            D.find_near_duplicates(items, tau_low=None, tau_high=0.9, min_chars=10)
        with self.assertRaises(ValueError):
            D.find_near_duplicates(items, tau_low=0.9, tau_high=0.5, min_chars=10)
        with self.assertRaises(ValueError):
            D.find_near_duplicates(items, tau_low=0.2, tau_high=0.9, min_chars=None)
        with self.assertRaises(ValueError):
            D.find_near_duplicates(items + items[:1], tau_low=0.2, tau_high=0.9, min_chars=10)

    def test_lsh_finds_obvious_pair_and_matches_exhaustive(self):
        items = _items(("SYN-A", ["SYN-E1"], BASE), ("SYN-B", ["SYN-E1"], NEAR),
                       ("SYN-C", ["SYN-E1"], DIFFERENT), ("SYN-D", ["SYN-E1"], BASE))
        lsh, exh = _run(items), _run(items, exhaustive=True)
        for key in [("SYN-A", "SYN-B"), ("SYN-A", "SYN-D"), ("SYN-B", "SYN-D")]:
            self.assertIn(key, lsh)
            self.assertEqual(lsh[key]["pair_class"], exh[key]["pair_class"])
            self.assertEqual(lsh[key]["similarity"], exh[key]["similarity"])

    def test_minhash_estimate_tracks_jaccard(self):
        a, b = D.shingles(BASE), D.shingles(UNCERTAIN)
        est = D.minhash_similarity(D.minhash(a), D.minhash(b))
        self.assertLess(abs(est - D.jaccard(a, b)), 0.15)
        self.assertEqual(D.minhash_similarity(D.minhash(a), D.minhash(a)), 1.0)
        with self.assertRaises(ValueError):
            D.lsh_candidates({"x": (1, 2)}, bands=2, rows=2)

    def test_deterministic_output(self):
        items = _items(("SYN-A", ["SYN-E1"], BASE), ("SYN-B", ["SYN-E1"], NEAR), ("SYN-C", ["SYN-E1"], UNCERTAIN))
        self.assertEqual(D.find_near_duplicates(items, tau_low=0.25, tau_high=0.85, min_chars=200),
                         D.find_near_duplicates(items, tau_low=0.25, tau_high=0.85, min_chars=200))

    def test_groups_formed_from_decisions_only(self):
        clusters = ["C_a", "C_b", "C_c", "C_d"]
        pairs = {"P1": ("C_a", "C_b"), "P2": ("C_b", "C_c"), "P3": ("C_c", "C_d")}
        g = D.syndication_groups(clusters, [], pairs)
        self.assertEqual(len(g), 4)  # proposals alone merge nothing
        dec = [
            {"dedup_decision_id": "DD1", "pair_id": "P1", "decision": "MERGE_SYNDICATION"},
            {"dedup_decision_id": "DD2", "pair_id": "P2", "decision": "MERGE_SYNDICATION"},
            {"dedup_decision_id": "DD3", "pair_id": "P3", "decision": "KEEP_SEPARATE"},
        ]
        g = D.syndication_groups(clusters, dec, pairs)
        sizes = sorted(len(x["cluster_ids"]) for x in g)
        self.assertEqual(sizes, [1, 3])  # transitive a-b-c; d kept separate
        big = [x for x in g if len(x["cluster_ids"]) == 3][0]
        self.assertEqual(big["formed_by_decision_ids"], ["DD1", "DD2"])
        self.assertRegex(big["group_id"], r"^G_[0-9a-f]{16}$")
        # superseding DD2 with KEEP_SEPARATE splits c back out
        dec2 = dec + [{"dedup_decision_id": "DD4", "pair_id": "P2", "decision": "KEEP_SEPARATE",
                       "supersedes_decision_id": "DD2"}]
        self.assertEqual(sorted(len(x["cluster_ids"]) for x in D.syndication_groups(clusters, dec2, pairs)),
                         [1, 1, 2])
        self.assertEqual(D.syndication_groups(clusters, dec, pairs), D.syndication_groups(clusters, dec, pairs))

    def test_group_builder_rejects_ambiguous_or_unknown(self):
        with self.assertRaises(ValueError):
            D.syndication_groups(["C_a", "C_b"], [
                {"dedup_decision_id": "DD1", "pair_id": "P1", "decision": "MERGE_SYNDICATION"},
                {"dedup_decision_id": "DD2", "pair_id": "P1", "decision": "KEEP_SEPARATE"}], {"P1": ("C_a", "C_b")})
        with self.assertRaises(ValueError):
            D.syndication_groups(["C_a"], [{"dedup_decision_id": "DD1", "pair_id": "PX",
                                            "decision": "MERGE_SYNDICATION"}], {})


class TestShortTextContainment(unittest.TestCase):
    """Short-text fix (approved 2026-11-24): containment decides DISTINCT vs REVIEW for short pairs."""
    FULL = BASE + " " + DIFFERENT
    UNREL = "Quarterly bond yields slipped as investors weighed central bank remarks on inflation."
    SHARED = "Synthetic two-line notice about a library opening hours change in an imaginary town square."

    def cls(self, *specs):
        return {(r["item_a"], r["item_b"]): r["pair_class"] for r in D.find_near_duplicates(
            _items(*specs), tau_low=TEST_TAU_LOW, tau_high=TEST_TAU_HIGH, min_chars=TEST_MIN_CHARS, exhaustive=True)}

    def test_unrelated_short_vs_long_is_distinct(self):
        self.assertEqual(self.cls(("SYN-A", ["SYN-E1"], self.UNREL), ("SYN-B", ["SYN-E1"], self.FULL)), {})

    def test_two_unrelated_short_texts_distinct(self):
        self.assertEqual(self.cls(("SYN-A", ["SYN-E1"], self.UNREL),
                                  ("SYN-B", ["SYN-E1"], "Synthetic note: the invented ferry timetable moves to winter hours.")), {})

    def test_teaser_inside_full_article_still_reviewed(self):
        teaser = BASE[:150]
        sa, sb = D.shingles(teaser), D.shingles(self.FULL)
        self.assertLess(D.jaccard(sa, sb), TEST_TAU_LOW)  # Jaccard alone would call it DISTINCT
        self.assertEqual(self.cls(("SYN-A", ["SYN-E1"], teaser), ("SYN-B", ["SYN-E1"], self.FULL))[("SYN-A", "SYN-B")],
                         "REVIEW_SHORT_TEXT")

    def test_shared_vocabulary_short_text_reviewed_conservatively(self):
        self.assertEqual(self.cls(("SYN-A", ["SYN-E1"], self.SHARED), ("SYN-B", ["SYN-E1"], self.FULL))[("SYN-A", "SYN-B")],
                         "REVIEW_SHORT_TEXT")

    def test_identical_short_texts_exact(self):
        s = "Synthetic short notice about the river level in the invented town."
        self.assertEqual(self.cls(("SYN-A", ["SYN-E1"], s), ("SYN-B", ["SYN-E1"], s.upper()))[("SYN-A", "SYN-B")],
                         "EXACT_DUPLICATE")

    def test_classify_pair_without_containment_keeps_old_behaviour(self):
        for j in (0.0, 0.5, 0.95):
            self.assertEqual(D.classify_pair(j, tau_low=0.25, tau_high=0.85, same_event=True, identical=False,
                                             short=True), "REVIEW_SHORT_TEXT")
        self.assertEqual(D.classify_pair(0.0, tau_low=0.25, tau_high=0.85, same_event=True, identical=False, short=True,
                                         containment=0.1), "DISTINCT")
        self.assertEqual(D.classify_pair(0.0, tau_low=0.25, tau_high=0.85, same_event=True, identical=False, short=True,
                                         containment=0.9), "REVIEW_SHORT_TEXT")

    def test_long_text_paths_unchanged(self):
        c = self.cls(("SYN-A", ["SYN-E1"], BASE), ("SYN-B", ["SYN-E1"], NEAR), ("SYN-C", ["SYN-E1"], UNCERTAIN),
                     ("SYN-D", ["SYN-E1"], DIFFERENT))
        self.assertEqual(c[("SYN-A", "SYN-B")], "NEAR_DUPLICATE_PROPOSED")
        self.assertEqual(c[("SYN-A", "SYN-C")], "REVIEW_UNCERTAIN")
        self.assertNotIn(("SYN-A", "SYN-D"), c)


# =============================================================================================== schema
T0 = "2027-01-10T00:00:00Z"
SHA = "0" * 64


def _fixture_tables():
    u1, u2 = "https://example.org/syn/flood-1", "https://example.net/syn/flood-1-copy"
    a1, a2 = I.article_id(u1), I.article_id(u2)
    return a1, a2, {
        "events": [dict(event_id="SYN-E001", name="Synthetic flood", category="Disaster", anchor_utc=T0,
                        window_start_utc=T0, window_end_utc="2027-01-17T00:00:00Z", collection_mode="PROSPECTIVE",
                        register_version="SYN-1", preregistered_sha256=SHA)],
        "query_specs": [dict(query_spec_id="SYN-Q1", event_id="SYN-E001", source="SYNTHETIC",
                             query_string="synthetic flood", params_json={"maxrecords": 250}, slicing="DAY",
                             spec_version="1", created_utc=T0)],
        "discovery_requests": [dict(request_id="SYN-R1", query_spec_id="SYN-Q1", slice_start_utc=T0,
                                    slice_end_utc="2027-01-11T00:00:00Z", request_utc=T0, http_status=200,
                                    n_returned=2, hit_cap=False, rate_limited=False, attempt_no=1,
                                    raw_path="L0_raw/syn/SYN-R1.json", raw_sha256=SHA)],
        "discovery_hits": [
            dict(hit_id="SYN-H1", request_id="SYN-R1", rank_in_response=1, url_raw=u1 + "?utm_source=x",
                 url_canonical=I.canonicalize_url(u1), article_id=a1),
            dict(hit_id="SYN-H2", request_id="SYN-R1", rank_in_response=2, url_raw=u2,
                 url_canonical=I.canonicalize_url(u2), article_id=a2)],
        "articles": [
            dict(article_id=a1, url_canonical=I.canonicalize_url(u1), urls_seen=[u1 + "?utm_source=x"],
                 event_ids=["SYN-E001"], first_discovered_utc=T0, discovery_sources=["SYNTHETIC"],
                 canon_rules_version=I.URLCANON_RULES_VERSION),
            dict(article_id=a2, url_canonical=I.canonicalize_url(u2), urls_seen=[u2], event_ids=["SYN-E001"],
                 first_discovered_utc=T0, discovery_sources=["SYNTHETIC"],
                 canon_rules_version=I.URLCANON_RULES_VERSION)],
    }


def _qc(rid, art, state, reason="", sup="", note="", by="RULE", role="", flags=()):
    return dict(qc_row_id=rid, article_id=art, state=state, reason_code=reason, flags=list(flags), decided_by=by,
                reviewer_role=role, decided_utc=T0, supersedes_qc_row_id=sup, note=note)


PATH_TO_HOLD = ["DISCOVERED", "URL_CANONICAL", "FETCH_PENDING", "TEXT_OK", "AUTO_QC", "RELEVANCE_PENDING"]


class TestSchema(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="v2syn_")
        self.d = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def write_all(self, tables):
        for t, rows in tables.items():
            S.append_rows(os.path.join(self.d, f"{t}.csv"), t, rows)

    def test_valid_fixture_passes(self):
        a1, a2, tables = _fixture_tables()
        rows = [_qc(f"SYN-QC{i}", a1, s) for i, s in enumerate(PATH_TO_HOLD)]
        rows.append(_qc("SYN-QC9", a1, "HOLD", reason="LANG_UNCERTAIN"))
        rows.append(_qc("SYN-QC10", a1, "ELIGIBLE", by="HUMAN", role="R1"))
        rows.append(_qc("SYN-QC20", a2, "DISCOVERED", flags=["OPINION"]))
        tables["qc_states"] = rows
        lang = L.detect_language(BASE, min_prob=0.9, min_chars=40)
        tables["lang_qc"] = [dict(lang_qc_id="SYN-L1", article_id=a1, created_utc=T0, **lang)]
        self.write_all(tables)
        rep = S.validate_dir(self.d)
        self.assertTrue(rep["valid"], rep["errors"])
        self.assertEqual(rep["derived_current_qc_state"], {a1: "ELIGIBLE", a2: "DISCOVERED"})
        self.assertEqual(rep["warnings"], [])

    def test_append_only_writer(self):
        p = os.path.join(self.d, "events.csv")
        _, _, t = _fixture_tables()
        S.append_rows(p, "events", t["events"])
        size = os.path.getsize(p)
        with open(p, "rb") as f:
            before = f.read()
        bad = dict(t["events"][0], event_id="SYN-E002", anchor_utc="2027-01-10")
        good = dict(t["events"][0], event_id="SYN-E003")
        with self.assertRaises(ValueError):
            S.append_rows(p, "events", [good, bad])  # all-or-nothing
        self.assertEqual(os.path.getsize(p), size)
        S.append_rows(p, "events", [good])
        with open(p, "rb") as f:
            self.assertTrue(f.read().startswith(before))
        with self.assertRaises(ValueError):
            S.append_rows(p, "events", [dict(good, unknown_col="x")])
        with open(os.path.join(self.d, "articles.csv"), "w", encoding="utf-8") as f:
            f.write("wrong,header\n")
        with self.assertRaises(ValueError):
            S.append_rows(os.path.join(self.d, "articles.csv"), "articles", _fixture_tables()[2]["articles"])

    def _write_raw(self, table, rows):
        with open(os.path.join(self.d, f"{table}.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=S.header(table), lineterminator="\n")
            w.writeheader()
            w.writerows([{k: S.to_csv_value(r.get(k)) for k in S.header(table)} for r in rows])

    def _errors_for(self, tables):
        for t, rows in tables.items():
            self._write_raw(t, rows)
        return S.validate_dir(self.d)["errors"]

    def test_detects_type_enum_pk_fk_and_id_errors(self):
        a1, a2, t = _fixture_tables()
        t["events"].append(dict(t["events"][0]))  # duplicate PK
        t["query_specs"][0]["source"] = "TWITTER"
        t["discovery_requests"][0]["request_utc"] = "10/01/2027"
        t["discovery_requests"][0]["raw_sha256"] = "XYZ"
        t["discovery_hits"][0]["request_id"] = "SYN-R404"
        t["articles"][1]["article_id"] = "A0000000000000000"
        errs = "\n".join(self._errors_for(t))
        for needle in ["duplicate primary key", "'TWITTER' not in enum", "not ISO-8601", "sha256",
                       "FK request_id='SYN-R404'", "article_id does not match", "FK article_id="]:
            self.assertIn(needle, errs)

    def test_noncanonical_url_flagged_and_header_mismatch(self):
        a1, a2, t = _fixture_tables()
        t["articles"][0]["url_canonical"] = "http://www.example.org/syn/flood-1/"
        self.assertIn("not in canonical form", "\n".join(self._errors_for({"articles": t["articles"]})))
        with open(os.path.join(self.d, "events.csv"), "w", encoding="utf-8") as f:
            f.write("event_id,name\nSYN-E1,x\n")
        self.assertIn("header mismatch", "\n".join(S.validate_dir(self.d)["errors"]))

    def test_qc_state_machine(self):
        a1, a2, t = _fixture_tables()
        rows = [
            _qc("Q1", a1, "DISCOVERED"), _qc("Q2", a1, "TEXT_OK"),                     # skipped states
            _qc("Q3", a2, "URL_CANONICAL"),                                           # wrong first state
        ]
        errs = "\n".join(self._errors_for({"articles": t["articles"], "qc_states": rows}))
        self.assertIn("illegal transition DISCOVERED->TEXT_OK", errs)
        self.assertIn("must be DISCOVERED", errs)
        rows = [_qc(f"Q{i}", a1, s) for i, s in enumerate(PATH_TO_HOLD)]
        rows += [_qc("QH", a1, "HOLD"), _qc("QI", a1, "INELIGIBLE", by="HUMAN")]
        errs = "\n".join(self._errors_for({"articles": t["articles"], "qc_states": rows}))
        self.assertIn("state HOLD requires a reason_code", errs)
        self.assertIn("state INELIGIBLE requires a reason_code", errs)
        self.assertIn("HUMAN decision without reviewer_role", errs)
        rows = [_qc("Q0", a1, "DISCOVERED", flags=["NOT_A_FLAG"]), _qc("Q1", a1, "URL_CANONICAL", reason="BOGUS")]
        errs = "\n".join(self._errors_for({"articles": t["articles"], "qc_states": rows}))
        self.assertIn("unknown flag", errs)
        self.assertIn("'BOGUS' not in enum", errs)

    def test_qc_supersession(self):
        a1, _, t = _fixture_tables()
        base = [_qc(f"Q{i}", a1, s) for i, s in enumerate(PATH_TO_HOLD)]
        ok = base + [_qc("QX", a1, "INELIGIBLE", reason="REL_OFF_EVENT"),
                     _qc("QY", a1, "ELIGIBLE", sup="QX", note="SYN reviewer correction", by="HUMAN", role="R1")]
        self.assertEqual(self._errors_for({"articles": t["articles"], "qc_states": ok}), [])
        self.assertEqual(S.validate_dir(self.d)["derived_current_qc_state"][a1], "ELIGIBLE")
        bad = base + [_qc("QX", a1, "INELIGIBLE", reason="REL_OFF_EVENT"),
                      _qc("QY", a1, "ELIGIBLE", sup="QX"),                    # no note
                      _qc("QZ", a1, "DEDUP_ASSIGNED", sup="Q1", note="n")]     # not the current row
        errs = "\n".join(self._errors_for({"articles": t["articles"], "qc_states": bad}))
        self.assertIn("needs a note", errs)
        self.assertIn("may only supersede the article's current row", errs)
        # QC protocol §16 (aligned 2026-11-24): any state may be superseded with a reason (note) ...
        corr = base + [_qc("QW", a1, "RECOVERY_PENDING", sup="Q5", note="correction: soft block detected")]
        self.assertEqual(self._errors_for({"articles": t["articles"], "qc_states": corr}), [])
        # ... but an ordinary (non-superseding) illegal jump is still rejected
        jump = base + [_qc("QW", a1, "FRAME_ELIGIBLE")]
        self.assertIn("illegal transition RELEVANCE_PENDING->FRAME_ELIGIBLE",
                      "\n".join(self._errors_for({"articles": t["articles"], "qc_states": jump})))

    def test_dedup_decision_rules(self):
        cand = [dict(pair_id="P1", item_a="C_a", item_b="C_b", method="m", params="p", similarity=0.5,
                     minhash_estimate=0.5, above_threshold=False, pair_class="REVIEW_UNCERTAIN"),
                dict(pair_id="P2", item_a="C_c", item_b="C_d", method="m", params="p", similarity=1.0,
                     minhash_estimate=1.0, above_threshold=True, pair_class="EXACT_DUPLICATE")]
        dec = [dict(dedup_decision_id="DD1", pair_id="P1", decision="MERGE_SYNDICATION", basis="RULE",
                    decided_utc=T0),
               dict(dedup_decision_id="DD2", pair_id="P2", decision="MERGE_SYNDICATION", basis="RULE",
                    decided_utc=T0),
               dict(dedup_decision_id="DD3", pair_id="P2", decision="KEEP_SEPARATE", basis="HUMAN",
                    decided_utc=T0),
               dict(dedup_decision_id="DD4", pair_id="P9", decision="KEEP_SEPARATE", basis="HUMAN",
                    reviewer_role="R1", decided_utc=T0, supersedes_decision_id="DD99")]
        errs = "\n".join(self._errors_for({"near_dup_candidates": cand, "dedup_decisions": dec}))
        for needle in ["RULE merge on a REVIEW_UNCERTAIN pair needs HUMAN basis", "pair P2 has 2 current decisions",
                       "HUMAN decision without reviewer_role", "supersedes unknown/later decision",
                       "FK pair_id='P9'"]:
            self.assertIn(needle, errs)
        ok = [dec[1], dict(dec[2], reviewer_role="R1", supersedes_decision_id="DD2")]
        self.assertEqual(self._errors_for({"near_dup_candidates": cand, "dedup_decisions": ok}), [])

    def test_missing_fk_target_is_warning_and_values(self):
        _, _, t = _fixture_tables()
        self._write_raw("discovery_hits", t["discovery_hits"])
        rep = S.validate_dir(self.d)
        self.assertTrue(rep["valid"])
        self.assertEqual(len(rep["warnings"]), 2)
        col = {"name": "x", "type": "bool", "required": True, "enum": None}
        self.assertIsNotNone(S.check_value(col, "True"))
        self.assertIsNone(S.check_value(dict(col, type="list"), '["a"]'))
        self.assertIsNotNone(S.check_value(dict(col, type="list"), '[1]'))
        self.assertIsNotNone(S.check_value(dict(col, type="int"), "1.5"))
        self.assertIsNotNone(S.check_value(dict(col, type="json"), "{bad"))
        self.assertIsNotNone(S.check_value(dict(col, type="utc"), "2027-13-40T00:00:00Z"))

    def test_cli_exit_codes(self):
        _, _, t = _fixture_tables()
        self.write_all(t)
        py, script = sys.executable, os.path.join(PKG, "v2_schema.py")
        ok = subprocess.run([py, "-I", "-B", script, "validate", self.d], capture_output=True, text=True)
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertTrue(json.loads(ok.stdout)["valid"])
        self._write_raw("events", [dict(t["events"][0], collection_mode="LIVE")])
        bad = subprocess.run([py, "-I", "-B", script, "validate", self.d], capture_output=True, text=True)
        self.assertEqual(bad.returncode, 1)
        self.assertEqual(subprocess.run([py, "-I", "-B", script], capture_output=True).returncode, 2)


# =============================================================================================== manifest
class TestManifest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="v2syn_")
        self.root = self.tmp.name
        os.makedirs(os.path.join(self.root, "L1_registry"))
        self.f1 = os.path.join(self.root, "L1_registry", "events.csv")
        self.f2 = os.path.join(self.root, "L1_registry", "snap.jsonl")
        with open(self.f1, "w", newline="", encoding="utf-8") as f:
            f.write("event_id,name\nSYN-E1,Synthetic\nSYN-E2,Synthetic two\n")
        with open(self.f2, "w", encoding="utf-8") as f:
            f.write('{"id": "SYN-S1"}\n{"id": "SYN-S2"}\n\n')
        self.mdir = os.path.join(self.root, "manifests")

    def tearDown(self):
        self.tmp.cleanup()

    def build(self, tag="v1"):
        return M.build_manifest(self.root, [self.f2, self.f1], layer="L1", tag=tag, schema_version="SYN",
                                code_git_hash="synthetic")

    def test_build_freeze_verify(self):
        m = self.build()
        self.assertEqual([e["path"] for e in m["files"]], ["L1_registry/events.csv", "L1_registry/snap.jsonl"])
        self.assertEqual([e["rows"] for e in m["files"]], [2, 2])
        p = M.freeze(m, self.mdir)
        self.assertTrue(M.verify_manifest(M.load_manifest(p), self.root)["ok"])
        with self.assertRaises(FileExistsError):
            M.freeze(m, self.mdir)  # a tag can never be overwritten
        M.freeze(self.build("v2"), self.mdir)
        with open(os.path.join(self.mdir, "FREEZES.csv"), newline="", encoding="utf-8") as f:
            self.assertEqual([r["tag"] for r in csv.DictReader(f)], ["v1", "v2"])

    def test_verify_detects_change_missing_and_tampering(self):
        m = self.build()
        m2 = self.build()
        m2["files"][0]["rows"] = 99  # edit a frozen manifest without re-hashing it
        self.assertIn("manifest edited", M.verify_manifest(m2, self.root)["problems"][0])
        with open(self.f1, "a", encoding="utf-8") as f:
            f.write("SYN-E3,x\n")
        os.remove(self.f2)
        probs = M.verify_manifest(m, self.root)["problems"]
        self.assertIn("changed: L1_registry/events.csv", probs)
        self.assertIn("missing: L1_registry/snap.jsonl", probs)

    def test_append_only_check(self):
        m = self.build()
        with open(self.f1, "a", encoding="utf-8") as f:
            f.write("SYN-E3,appended\n")
        self.assertTrue(M.check_append_only(m, self.root)["ok"])
        with open(self.f1, "w", newline="", encoding="utf-8") as f:
            f.write("event_id,name\nSYN-E1,EDITED!!!\nSYN-E2,Synthetic two\nSYN-E3,appended\n")
        self.assertIn("rewritten (prefix changed): L1_registry/events.csv",
                      M.check_append_only(m, self.root)["problems"])
        with open(self.f1, "w", encoding="utf-8") as f:
            f.write("x")
        self.assertIn("truncated: L1_registry/events.csv", M.check_append_only(m, self.root)["problems"])
        os.remove(self.f2)
        self.assertIn("deleted: L1_registry/snap.jsonl", M.check_append_only(m, self.root)["problems"])

    def test_reproducibility(self):
        a, b = self.build(), self.build()
        self.assertTrue(M.compare_manifests(a, b)["identical"])
        with open(self.f2, "a", encoding="utf-8") as f:
            f.write('{"id": "SYN-S3"}\n')
        c = self.build()
        cmp = M.compare_manifests(a, c)
        self.assertFalse(cmp["identical"])
        self.assertEqual(cmp["different"], ["L1_registry/snap.jsonl"])

    def test_outside_root_rejected_and_cli(self):
        outside = tempfile.NamedTemporaryFile(delete=False, suffix=".csv")
        outside.close()
        try:
            with self.assertRaises(ValueError):
                M.build_manifest(os.path.join(self.root, "L1_registry"), [outside.name], layer="L1",
                                 tag="x", schema_version="SYN")
        finally:
            os.remove(outside.name)
        p = M.freeze(self.build(), self.mdir)
        script = os.path.join(PKG, "v2_manifest.py")
        self.assertEqual(subprocess.run([sys.executable, "-I", "-B", script, "verify", p, self.root],
                                        capture_output=True).returncode, 0)
        self.assertEqual(subprocess.run([sys.executable, "-I", "-B", script, "append-only", p, self.root],
                                        capture_output=True).returncode, 0)
        os.remove(self.f1)
        self.assertEqual(subprocess.run([sys.executable, "-I", "-B", script, "verify", p, self.root],
                                        capture_output=True).returncode, 1)
        self.assertEqual(subprocess.run([sys.executable, "-I", "-B", script], capture_output=True).returncode, 2)


# =============================================================================================== end to end
class TestEndToEnd(unittest.TestCase):
    def test_synthetic_pipeline(self):
        with tempfile.TemporaryDirectory(prefix="v2syn_") as d:
            a1, a2, t = _fixture_tables()
            bodies = {a1: BASE, a2: NEAR}
            t["lang_qc"] = [dict(lang_qc_id=f"SYN-L{i}", article_id=a, created_utc=T0,
                                 **L.detect_language(bodies[a], min_prob=0.9, min_chars=40))
                            for i, a in enumerate((a1, a2))]
            items = [{"item_id": I.content_cluster_id(bodies[a]), "event_ids": ["SYN-E001"], "body": bodies[a]}
                     for a in (a1, a2)]
            cands = D.find_near_duplicates(items, tau_low=TEST_TAU_LOW, tau_high=TEST_TAU_HIGH,
                                           min_chars=TEST_MIN_CHARS)
            self.assertEqual([c["pair_class"] for c in cands], ["NEAR_DUPLICATE_PROPOSED"])
            t["near_dup_candidates"] = cands
            t["dedup_decisions"] = [dict(dedup_decision_id="SYN-DD1", pair_id=cands[0]["pair_id"],
                                         decision="MERGE_SYNDICATION", basis="HUMAN", reviewer_role="R1",
                                         evidence="synthetic", decided_utc=T0)]
            groups = D.syndication_groups([i["item_id"] for i in items], t["dedup_decisions"],
                                          {c["pair_id"]: (c["item_a"], c["item_b"]) for c in cands})
            self.assertEqual(len(groups), 1)
            t["syndication_groups"] = groups
            for name, rows in t.items():
                S.append_rows(os.path.join(d, f"{name}.csv"), name, rows)
            rep = S.validate_dir(d)
            self.assertTrue(rep["valid"], rep["errors"])
            files = [os.path.join(d, f"{n}.csv") for n in t]
            m = M.build_manifest(d, files, layer="L3", tag="syn", schema_version=S.SCHEMA_VERSION)
            p = M.freeze(m, os.path.join(d, "manifests"))
            self.assertTrue(M.verify_manifest(M.load_manifest(p), d)["ok"])
            self.assertEqual(sum(e["rows"] for e in m["files"]), sum(len(r) for r in t.values()))


class TestProtocolSupersession(unittest.TestCase):
    """QC protocol §16 supersession (researcher decision, Command 7, 2026-11-24). Synthetic data only."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="v2syn_")
        self.d = self.tmp.name
        self.a1, _, t = _fixture_tables()
        self.arts = t["articles"]
        self.base = [_qc(f"Q{i}", self.a1, s) for i, s in enumerate(PATH_TO_HOLD)]  # ends RELEVANCE_PENDING (Q5)

    def tearDown(self):
        self.tmp.cleanup()

    def _validate(self, qc_rows):
        for name, rows in (("articles", self.arts), ("qc_states", qc_rows)):
            with open(os.path.join(self.d, f"{name}.csv"), "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=S.header(name), lineterminator="\n")
                w.writeheader()
                w.writerows([{k: S.to_csv_value(r.get(k)) for k in S.header(name)} for r in rows])
        return S.validate_dir(self.d)

    def test_valid_correction_with_reason_and_history_preserved(self):
        rows = self.base + [_qc("QC1", self.a1, "RECOVERY_PENDING", sup="Q5", note="correction: soft block",
                                by="HUMAN", role="R1")]
        rep = self._validate(rows)
        self.assertTrue(rep["valid"], rep["errors"])
        self.assertEqual(rep["derived_current_qc_state"][self.a1], "RECOVERY_PENDING")
        with open(os.path.join(self.d, "qc_states.csv"), encoding="utf-8") as f:
            ids = [r["qc_row_id"] for r in csv.DictReader(f)]
        self.assertIn("Q5", ids)  # superseded row kept as history (append-only)

    def test_correction_without_reason_rejected(self):
        rows = self.base + [_qc("QC1", self.a1, "RECOVERY_PENDING", sup="Q5")]
        self.assertIn("needs a note", "\n".join(self._validate(rows)["errors"]))

    def test_invalid_state_rejected(self):
        rows = self.base + [_qc("QC1", self.a1, "NOT_A_STATE", sup="Q5", note="x")]
        self.assertIn("not in enum", "\n".join(self._validate(rows)["errors"]))

    def test_only_current_row_may_be_superseded(self):
        rows = self.base + [_qc("QC1", self.a1, "RECOVERY_PENDING", sup="Q2", note="x")]
        self.assertIn("may only supersede the article's current row", "\n".join(self._validate(rows)["errors"]))

    def test_forward_transitions_validated_after_correction(self):
        corr = self.base + [_qc("QC1", self.a1, "RECOVERY_PENDING", sup="Q5", note="x")]
        ok = corr + [_qc("QC2", self.a1, "TEXT_OK"), _qc("QC3", self.a1, "AUTO_QC")]
        self.assertTrue(self._validate(ok)["valid"])
        bad = corr + [_qc("QC2", self.a1, "FRAME_ELIGIBLE")]
        self.assertIn("illegal transition RECOVERY_PENDING->FRAME_ELIGIBLE", "\n".join(self._validate(bad)["errors"]))

    def test_state_requiring_reason_still_needs_reason_code(self):
        rows = self.base + [_qc("QC1", self.a1, "TEXT_FAILED", sup="Q5", note="x")]
        self.assertIn("requires a reason_code", "\n".join(self._validate(rows)["errors"]))


if __name__ == "__main__":
    unittest.main()
