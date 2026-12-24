"""Tests for the draft-0.5 annotation tools. SYNTHETIC DATA ONLY (SYNTH_ IDs). Run with run_tests.py.

Each test works in a fresh directory under tests/_runs/<session>/; nothing outside OUT is written.
Reference files are read from OUT/ro_copies (read-only byte copies of repository templates/scripts).
"""
from __future__ import annotations

import csv
import importlib.util
import io
import itertools
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TOOLS = ROOT / "tools"
# P2_REF_DIR: read-only reference copies (made by prepare_ref_dir.py); P2_TEST_RUNS_DIR: where test runs are written.
# Both must lie outside any git repository (checked by run_tests.py).
RO = Path(os.environ["P2_REF_DIR"]) if os.environ.get("P2_REF_DIR") else ROOT / "ro_copies"
RUNS = (Path(os.environ["P2_TEST_RUNS_DIR"]) if os.environ.get("P2_TEST_RUNS_DIR") else HERE / "_runs") \
    / os.environ.get("P2_TEST_SESSION", "default")
RUNS.mkdir(parents=True, exist_ok=True)
sys.dont_write_bytecode = True


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


C = load("p2common_draft05", TOOLS / "p2common_draft05.py")
AL = load("alpha_draft05", TOOLS / "alpha_draft05.py")
FX = load("synth_fixtures", HERE / "synth_fixtures.py")
REF = load("ref_alpha", RO / "phase2_v1_runC_krippendorff_alpha.py")

TEMPLATE = RO / "04_ANNOTATION_WORKBOOK_TEMPLATE_draft-0.5_BLANK.xlsx"
KEY_TPL = RO / "ITEM_KEY_TEMPLATE.csv"
LONG_TPL = RO / "ANNOTATION_DATA_TEMPLATE_draft-0.5.csv"
DIS_TPL = RO / "coordinator_templates_rev_1347" / "04_DISAGREEMENT_LOG_TEMPLATE.csv"   # revised 2026-11-22 13:47
ADJ_TPL = RO / "coordinator_templates_rev_1347" / "05_ADJUDICATION_LOG_TEMPLATE.csv"
OLD_DIS_TPL = RO / "04_DISAGREEMENT_LOG_TEMPLATE.csv"                                   # superseded (11:42)
BACKUP = RO / "phase2_safe_backup.py"


def tmp(prefix):
    return Path(tempfile.mkdtemp(prefix=prefix + "_", dir=RUNS))


def cli(tool, *args):
    p = subprocess.run([sys.executable, "-I", "-B", str(TOOLS / tool), *map(str, args)], capture_output=True,
                       text=True, encoding="utf-8")
    return p.returncode, p.stdout + p.stderr


def write_long(path, entries, rnd="SYNTH_CALIBRATION_1", version="draft-0.5",
               prov="INDEPENDENT_HUMAN_BLIND", ai="NONE"):
    """entries: iterable of (unit, annotator, construct, value or None[, quote]). Blank -> INSUFFICIENT_BODY."""
    with open(path, "x", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(C.LONG_COLUMNS)
        for e in entries:
            u, a, c, v = e[:4]
            q = e[4] if len(e) > 4 else ("NO" if c in C.QUOTE_CONSTRUCTS else "")
            w.writerow([u, "R" + u, a, rnd, c, "" if v is None else v, "INSUFFICIENT_BODY" if v is None else "",
                        "SYNTH rationale", "SYNTH span", q, version, "2026-11-22", prov, ai,
                        "SYNTHETIC TEST DATA - NOT REAL"])
    return path


def write_key(path, rnd, units, anns, strata=None):
    with open(path, "x", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(C.ITEM_KEY_COLUMNS)
        for a in anns:
            for u in units:
                w.writerow([rnd, a, "IT" + u[-6:], u, "R" + u, (strata or {}).get(u, "random"), 1])
    return path


def simulate(units, anns, cons, seed=1, noise=0.2, blank=0.0):
    rng = random.Random(seed)
    out = []
    for u in units:
        lat = {c: rng.choice(C.SCALES[c]) for c in cons}
        for a in anns:
            for c in cons:
                v = lat[c]
                if rng.random() < noise:
                    v = rng.choice(C.SCALES[c])
                if rng.random() < blank:
                    v = None
                out.append((u, a, c, v))
    return out


# ================================================================================ common
class TestCommon(unittest.TestCase):
    def test_parse_cell_value(self):
        P = C.parse_cell_value
        self.assertEqual(P(2, "S_head")[0], 2)
        self.assertEqual(P(2.0, "S_head")[:2], (2, None))
        self.assertIsNotNone(P(2.0, "S_head")[2])                   # normalisation note
        self.assertEqual(P(" 3 ", "S_body")[0], 3)
        self.assertEqual(P(None, "D")[:2], (None, None))
        self.assertEqual(P("", "D")[:2], (None, None))
        for bad, con in [(3, "S_head"), (5, "S_body"), (-1, "D"), (2, "F1"), (3, "F5"), (1.5, "S_body"),
                         ("nan", "D"), (float("nan"), "D"), ("two", "D"), (True, "F1"), ("1.0", "F2")]:
            self.assertIsNotNone(P(bad, con)[1], (bad, con))

    def test_parse_codes_d08(self):
        d, e = C.parse_codes("S_body=INSUFFICIENT_BODY; D=INSUFFICIENT_BODY")
        self.assertEqual(d, {"S_body": "INSUFFICIENT_BODY", "D": "INSUFFICIENT_BODY"})
        self.assertEqual(e, [])
        self.assertEqual(C.parse_codes("  F3 = OTHER ;")[0], {"F3": "OTHER"})
        for bad in ["INSUFFICIENT_BODY", "S=INSUFFICIENT_BODY", "D=insufficient_body", "D=X", "D=OTHER;D=OTHER",
                    "D=OTHER;;F1=OTHER", "D==OTHER", "s_body=OTHER"]:
            self.assertTrue(C.parse_codes(bad)[1], bad)

    def test_round_vocab(self):
        self.assertTrue(C.parse_round("RELIABILITY")["independent"])
        self.assertFalse(C.parse_round("TRAINING")["independent"])
        self.assertTrue(C.parse_round("SYNTH_CALIBRATION_3")["synthetic"])
        for bad in ["CALIBRATION_4", "CALIBRATION", "MAIN", "synth_RELIABILITY", ""]:
            with self.assertRaises(ValueError):
                C.parse_round(bad)

    def test_required_spans_part_a_8(self):
        req = {(c, v) for c in C.CONSTRUCTS for v in C.SCALES[c] if C.span_required(c, v)}
        self.assertEqual(req, {("D", 1), ("D", 2), ("S_body", 2), ("S_body", 3), ("S_body", 4), ("S_head", 2),
                               ("F2", 1), ("F3", 1), ("F4", 1)})
        self.assertTrue(C.rationale_required("F1", 1) and not C.rationale_required("F1", 0))
        self.assertTrue(all(C.rationale_required("F5", v) for v in (0, 1, 2)))

    def test_templates_match_constants(self):
        self.assertEqual(C.read_csv_header(LONG_TPL), C.LONG_COLUMNS)
        self.assertEqual(C.read_csv_header(KEY_TPL), C.ITEM_KEY_COLUMNS)
        import openpyxl
        self.assertEqual([c.value for c in openpyxl.load_workbook(TEMPLATE)["Items"][1]], C.WORKBOOK_COLUMNS)

    def test_exclusive_write(self):
        d = tmp("excl")
        C.write_text_exclusive(d / "a.txt", "x")
        with self.assertRaises(FileExistsError):
            C.write_text_exclusive(d / "a.txt", "y")
        self.assertEqual((d / "a.txt").read_text(), "x")


# ================================================================================ alpha
class TestAlpha(unittest.TestCase):
    def test_selftest_textbook(self):
        code, out = cli("alpha_draft05.py", "--selftest", "--reference-tool", RO / "phase2_v1_runC_krippendorff_alpha.py")
        self.assertEqual(code, 0, out)
        self.assertIn("SELF-TEST PASSED", out)

    def test_agrees_with_existing_tool_on_random_data(self):
        rng = random.Random(3)
        for trial in range(40):
            K = rng.choice([2, 3, 5])
            m = rng.choice([2, 3, 4])
            units = []
            for _ in range(rng.randint(5, 60)):
                base = rng.randrange(K)
                vals = [base if rng.random() < 0.6 else rng.randrange(K) for _ in range(m)]
                vals = [v for v in vals if rng.random() > 0.15]
                units.append(vals)
            for metric in ("nominal", "ordinal", "interval"):
                a = C.kalpha(units, list(range(K)), metric)
                r = REF.alpha({i: [float(x) for x in u] for i, u in enumerate(units) if u}, metric)
                if a != a:
                    self.assertTrue(r != r)
                else:
                    self.assertAlmostEqual(a, r, places=10, msg=(trial, metric))

    def test_bootstrap_matches_reference_distribution_roughly(self):
        units = [u for u in AL._cols_to_units(AL.K_C)]
        b = C.bootstrap_alpha(units, [1, 2, 3, 4, 5], "ordinal", 4000, 11)
        lo, hi, _ = REF.bootstrap_ci({i: u for i, u in enumerate(units) if len(u) >= 2}, "ordinal", 4000, 11)
        self.assertLess(abs(b["lo"] - lo), 0.06)
        self.assertLess(abs(b["hi"] - hi), 0.02)

    def good_file(self, d, **kw):
        units = [f"SYNTH_U{i:03d}" for i in range(12)]
        return write_long(d / "long.csv", simulate(units, ["SYNTH_A1", "SYNTH_A2"], C.CONSTRUCTS), **kw)

    def test_runs_on_good_file(self):
        d = tmp("al_good")
        code, out = cli("alpha_draft05.py", "--data", self.good_file(d), "--boot", 200, "--out-json", d / "r.json")
        self.assertEqual(code, 0, out)
        r = json.loads((d / "r.json").read_text(encoding="utf-8"))
        self.assertEqual([x["construct"] for x in r["results"]], C.CONSTRUCTS)
        self.assertEqual({x["construct"]: x["metric"] for x in r["results"]}, C.METRIC)
        code, out = cli("alpha_draft05.py", "--data", d / "long.csv", "--boot", 200, "--out-json", d / "r.json")
        self.assertEqual(code, 2)                                   # refuses to overwrite

    def refuse(self, rows_mut=None, name="long.csv", header=None, contains="REFUSING", extra=()):
        d = tmp("al_ref")
        p = self.good_file(d)
        text = p.read_text(encoding="utf-8").splitlines()
        if header is not None:
            text[0] = header
        if rows_mut:
            text = rows_mut(text)
        target = d / ("mut_" + name if name == "long.csv" else name)
        with open(target, "x", encoding="utf-8", newline="") as fh:
            fh.write("\n".join(text) + "\n")
        code, out = cli("alpha_draft05.py", "--data", target, "--boot", 50, *extra)
        self.assertEqual(code, 2, out)
        self.assertIn(contains, out)
        return out

    def _set(self, line_no, col, val):
        i = C.LONG_COLUMNS.index(col)

        def f(text):
            r = next(csv.reader([text[line_no]]))
            r[i] = val
            b = io.StringIO()
            csv.writer(b, lineterminator="").writerow(r)
            text[line_no] = b.getvalue()
            return text
        return f

    def test_refusals(self):
        self.refuse(self._set(1, "annotation_provenance", "AI_ASSISTED"), contains="not INDEPENDENT_HUMAN_BLIND")
        self.refuse(self._set(1, "construct", "S_Head"), contains="unknown construct")
        self.refuse(self._set(3, "value", "7"), contains="outside scale")
        self.refuse(self._set(3, "value", "1.5"), contains="not a canonical integer")
        self.refuse(self._set(3, "value", "2.0"), contains="not a canonical integer")
        self.refuse(self._set(3, "value", "nan"), contains="not a canonical integer")
        self.refuse(self._set(3, "value", "NA"), contains="not a canonical integer")
        self.refuse(self._set(2, "codebook_version", "draft-0.6"), contains="mixed codebook versions")
        self.refuse(self._set(2, "annotation_round", "SYNTH_CALIBRATION_2"), contains="mixed annotation rounds")
        self.refuse(self._set(2, "ai_tools_used", "ChatGPT"), contains="ai_tools_used")
        self.refuse(self._set(4, "quote_affected", "MAYBE"), contains="quote_affected")
        self.refuse(lambda t: t + [t[5]], contains="duplicate")
        self.refuse(header=",".join(C.LONG_COLUMNS[:-1]), contains="header")
        self.refuse(name="SYNTH_ADJUDICATED_labels.csv", contains="adjudicated")
        self.refuse(extra=("--constructs", "S_Head"), contains="unknown construct")

    def test_blank_code_consistency(self):
        def blank_no_code(t):
            t = self._set(1, "value", "")(t)
            return self._set(1, "insufficient_evidence_code", "")(t)
        self.refuse(blank_no_code, contains="blank value without")
        self.refuse(self._set(1, "insufficient_evidence_code", "OTHER"), contains="together with code")

    def test_training_round_refused(self):
        d = tmp("al_tr")
        p = write_long(d / "l.csv", simulate(["SYNTH_U1", "SYNTH_U2"], ["SYNTH_A1", "SYNTH_A2"], ["D"]),
                       rnd="SYNTH_TRAINING")
        code, out = cli("alpha_draft05.py", "--data", p, "--boot", 10)
        self.assertEqual(code, 2)
        self.assertIn("not an independent", out)

    def test_absent_construct_refused_and_blanks_missing(self):
        d = tmp("al_abs")
        ent = [("SYNTH_U1", "SYNTH_A1", "D", 1), ("SYNTH_U1", "SYNTH_A2", "D", 1), ("SYNTH_U2", "SYNTH_A1", "D", 0),
               ("SYNTH_U2", "SYNTH_A2", "D", 0), ("SYNTH_U3", "SYNTH_A1", "D", 2), ("SYNTH_U3", "SYNTH_A2", "D", None)]
        p = write_long(d / "l.csv", ent)
        code, out = cli("alpha_draft05.py", "--data", p, "--constructs", "F1", "--boot", 10)
        self.assertEqual(code, 2)
        rows, _ = AL.load_long(p)
        r = AL.analyse(rows, ["D"], 50, 1)[0]
        self.assertEqual(r["pairable_units"], 2)                     # blank is missing, U3 not pairable
        self.assertAlmostEqual(r["alpha"], 1.0)
        # scorability: U3 = (1, 0) disagreement; U1,U2 = (1,1)
        self.assertAlmostEqual(r["scorability_alpha_nominal"],
                               C.kalpha([[1, 1], [1, 1], [1, 0]], [0, 1], "nominal"))

    def test_rule_a2(self):
        self.assertEqual(C.rule_a2(0.80, 0.667), "PASS")
        self.assertEqual(C.rule_a2(0.7999, 0.70), "FAIL")
        self.assertEqual(C.rule_a2(0.85, 0.6669), "FAIL")
        self.assertTrue(C.rule_a2(float("nan"), 0.7).startswith("FAIL"))


# ================================================================================ builder
def build_args(fx, out, **over):
    a = {"--frame": fx[0], "--dataset": fx[1], "--template": TEMPLATE, "--item-key-template": KEY_TPL,
         "--set": "CALIBRATION", "--round": "SYNTH_CALIBRATION_1", "--annotators": "SYNTH_A1,SYNTH_A2,SYNTH_A3",
         "--seed": 4242, "--headline-branding": "strip", "--codebook-version": "draft-0.5", "--out-dir": out}
    a.update(over)
    args = []
    for k, v in a.items():
        if v is None:
            continue
        if v is True:
            args.append(k)
        elif isinstance(v, list):
            for x in v:
                args += [k, x]
        else:
            args += [k, v]
    return args


class TestBuilder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tmp("build")
        cls.fx = FX.make_frame_and_dataset(cls.d / "fx", 10)
        code, out = cli("build_packets_draft05.py", *build_args(cls.fx, cls.d / "b"))
        assert code == 0, out
        cls.out = cls.d / "b"
        cls.man = json.loads((cls.out / "COORDINATOR" / "BUILD_MANIFEST_SYNTH_CALIBRATION_1.json").read_text("utf-8"))

    def test_inputs_read_only(self):
        self.assertFalse(os.access(self.fx[0], os.W_OK))
        self.assertFalse(os.access(self.fx[1], os.W_OK))

    def test_outputs_and_key(self):
        import openpyxl
        _, key = C.read_csv_rows(self.out / "CONFIDENTIAL" / "ITEM_KEY_SYNTH_CALIBRATION_1.csv")
        self.assertEqual(C.read_csv_header(self.out / "CONFIDENTIAL" / "ITEM_KEY_SYNTH_CALIBRATION_1.csv"),
                         C.ITEM_KEY_COLUMNS)
        self.assertEqual(len(key), 30)
        orders = {}
        for w in self.man["workbooks"]:
            p = self.out / w["file"]
            self.assertEqual(C.sha256_file(p), w["sha256"])
            wb = openpyxl.load_workbook(p)
            self.assertEqual(wb.sheetnames, ["Instructions", "Items"])
            ws = wb["Items"]
            self.assertEqual([c.value for c in ws[1]], C.WORKBOOK_COLUMNS)
            ids = [ws.cell(r, 1).value for r in range(2, 12)]
            orders[w["annotator_id"]] = ids
            self.assertEqual(ids, [k["item_id"] for k in key if k["annotator_id"] == w["annotator_id"]])
            dvs = {str(dv.sqref): dv.formula1 for dv in ws.data_validations.dataValidation}
            self.assertEqual(dvs.get("D2:D500"), '"0,1,2"')
            self.assertEqual(dvs.get("G2:G500"), '"0,1,2,3,4"')
            self.assertEqual(dvs.get("F2:F500"), '"YES,NO"')
            self.assertEqual(len(dvs), 10)
            for row in ws.iter_rows(min_row=2, values_only=True):
                self.assertTrue(all(v is None for v in row[3:]))          # answer columns blank
            allcells = [v for s in wb for row in s.iter_rows(values_only=True) for v in row if isinstance(v, str)]
            self.assertFalse(any("SYNTH_U" in v or "synthnews.example" in v or "SYNTH_E" in v for v in allcells))
            self.assertFalse(any("| Synthnews" in v for v in allcells))   # branding stripped
        self.assertEqual(set(map(frozenset, [orders["SYNTH_A1"]])), set(map(frozenset, [orders["SYNTH_A2"]])))
        self.assertNotEqual(orders["SYNTH_A1"], orders["SYNTH_A2"])     # per-annotator order
        self.assertNotIn("ai_provisional_S", self.man["inputs"]["dataset"]["columns_read"])

    def test_reproducible_order_and_ids(self):
        d = tmp("build_rep")
        code, out = cli("build_packets_draft05.py", *build_args(self.fx, d / "b"))
        self.assertEqual(code, 0, out)
        k1 = (self.out / "CONFIDENTIAL" / "ITEM_KEY_SYNTH_CALIBRATION_1.csv").read_bytes()
        k2 = (d / "b" / "CONFIDENTIAL" / "ITEM_KEY_SYNTH_CALIBRATION_1.csv").read_bytes()
        self.assertEqual(k1, k2)

    def test_refusals(self):
        d = tmp("build_ref")
        cases = [
            ({"--out-dir": self.out}, "already exists"),
            ({"--round": "SYNTH_RELIABILITY"}, "belongs to set"),
            ({"--annotators": "SYNTH_A1,SYNTH_A1"}, "duplicate annotator"),
            ({"--annotators": "Jane Doe"}, "pseudonymous"),
            ({"--annotators": "A1,A2"}, "SYNTH_ annotator"),
            ({"--round": "CALIBRATION_1"}, "SYNTH_ annotator IDs are only allowed"),
        ]
        for i, (over, msg) in enumerate(cases):
            if "--out-dir" not in over:
                over = dict(over, **{"--out-dir": d / f"o{i}"})
            outdir = over.pop("--out-dir")
            code, out = cli("build_packets_draft05.py", *build_args(self.fx, outdir, **over))
            self.assertEqual(code, 2, out)
            self.assertIn(msg, out)
        # unit list problems
        ul = d / "units_bad.csv"
        ul.write_text("canonical_unit_id\nSYNTH_U000\nSYNTH_UX02\n", encoding="utf-8")       # UX02 is TRAINING
        code, out = cli("build_packets_draft05.py", *build_args(self.fx, d / "u1", **{"--units": ul}))
        self.assertIn("not in set", out)
        ul2 = d / "units_inel.csv"
        ul2.write_text("canonical_unit_id\nSYNTH_UX01\n", encoding="utf-8")
        code, out = cli("build_packets_draft05.py", *build_args(self.fx, d / "u2", **{"--units": ul2}))
        self.assertIn("not ELIGIBLE", out)
        ul3 = d / "units_dup.csv"
        ul3.write_text("SYNTH_U000\nSYNTH_U000\n", encoding="utf-8")
        code, out = cli("build_packets_draft05.py", *build_args(self.fx, d / "u3", **{"--units": ul3}))
        self.assertIn("duplicates", out)
        ul4 = d / "units_unknown.csv"
        ul4.write_text("SYNTH_U999\n", encoding="utf-8")
        code, out = cli("build_packets_draft05.py", *build_args(self.fx, d / "u4", **{"--units": ul4}))
        self.assertIn("not in the frame", out)
        ex = d / "pilot_units.txt"
        ex.write_text("SYNTH_U003\n", encoding="utf-8")
        code, out = cli("build_packets_draft05.py", *build_args(self.fx, d / "u5", **{"--exclude-units": [ex]}))
        self.assertIn("exclude-units", out)
        for i in range(1, 6):
            self.assertFalse((d / f"u{i}").exists())                       # refusal writes nothing

    def test_frame_level_refusals(self):
        d = tmp("build_ref2")
        fx = FX.make_frame_and_dataset(d / "fx_inel", 6, ineligible_in_set=True)
        code, out = cli("build_packets_draft05.py", *build_args(fx, d / "o1"))
        self.assertIn("not ELIGIBLE", out)
        fx2 = FX.make_frame_and_dataset(d / "fx_leak", 6, leak_unit_id=True)
        code, out = cli("build_packets_draft05.py", *build_args(fx2, d / "o2"))
        self.assertIn("identifying mention", out)
        code, out = cli("build_packets_draft05.py", *build_args(fx2, d / "o3", **{"--allow-source-text-mentions": True}))
        self.assertEqual(code, 0, out)
        rep = (d / "o3" / "CONFIDENTIAL" / "BUILD_REPORT_SYNTH_CALIBRATION_1.md").read_text("utf-8")
        self.assertIn("canonical_unit_id", rep)
        # representative record not among record_ids; formula-like headline
        rows = list(csv.reader(open(fx[0], encoding="utf-8")))
        rows = [r for r in rows if not r[0].startswith("SYNTH_UX")]
        rows[1][2] = "999999"
        f3 = d / "frame_badrep.csv"
        with open(f3, "x", encoding="utf-8", newline="") as fh:
            csv.writer(fh).writerows(rows)
        code, out = cli("build_packets_draft05.py", *build_args((f3, fx[1]), d / "o4"))
        self.assertIn("not among record_ids", out)

    def test_dry_run_writes_nothing(self):
        d = tmp("build_dry")
        code, out = cli("build_packets_draft05.py", *build_args(self.fx, d / "never", **{"--dry-run": True}))
        self.assertEqual(code, 0, out)
        self.assertIn("DRY RUN", out)
        self.assertFalse((d / "never").exists())
        self.assertNotIn("SYNTHETIC TEST ARTICLE", out)                 # no text printed

    def test_formula_like_text_is_stored_as_text(self):
        import openpyxl
        d = tmp("build_formula")
        fx = FX.make_frame_and_dataset(d / "fx", 3)
        rows = list(csv.reader(open(fx[1], encoding="utf-8")))
        rows[1][2] = "=HYPERLINK(\"http://x\",\"click\")"
        p = d / "SYNTH_dataset_formula.csv"
        with open(p, "x", encoding="utf-8", newline="") as fh:
            csv.writer(fh).writerows(rows)
        code, out = cli("build_packets_draft05.py", *build_args((fx[0], p), d / "o", **{"--annotators": "SYNTH_A1"}))
        self.assertEqual(code, 0, out)
        wb = openpyxl.load_workbook(next((d / "o" / "ANNOTATOR_PACKETS" / "SYNTH_A1").glob("*.xlsx")))
        cells = [c for row in wb["Items"].iter_rows(min_row=2) for c in row[:3]]
        self.assertTrue(all(c.data_type != "f" for c in cells))
        self.assertIn('=HYPERLINK("http://x","click")', [c.value for c in cells])

    def test_branding_rule(self):
        BP = load("build_packets_draft05", TOOLS / "build_packets_draft05.py")
        self.assertEqual(BP.strip_branding("Floods hit city | Synthnews", "synthnews.example"), "Floods hit city")
        self.assertEqual(BP.strip_branding("Floods hit city | Delhi News", "synthnews.example"),
                         "Floods hit city | Delhi News")
        self.assertEqual(BP.strip_branding("Floods - The Synth News", "www.thesynthnews.com"), "Floods")


# ================================================================================ intake + convert
class PacketCase(unittest.TestCase):
    ROUND = "SYNTH_CALIBRATION_1"
    SET = "CALIBRATION"

    @classmethod
    def setUpClass(cls):
        cls.d = tmp("pk_" + cls.ROUND)
        cls.fx = FX.make_frame_and_dataset(cls.d / "fx", 8, sets=(cls.SET,))
        code, out = cli("build_packets_draft05.py", *build_args(cls.fx, cls.d / "b", **{
            "--round": cls.ROUND, "--set": cls.SET, "--annotators": "SYNTH_A1,SYNTH_A2"}))
        assert code == 0, out
        cls.b = cls.d / "b"
        cls.man = cls.b / "COORDINATOR" / f"BUILD_MANIFEST_{cls.ROUND}.json"
        cls.key = cls.b / "CONFIDENTIAL" / f"ITEM_KEY_{cls.ROUND}.csv"
        cls.n = 0

    def issued(self, ann="SYNTH_A1"):
        return next((self.b / "ANNOTATOR_PACKETS" / ann).glob("*.xlsx"))

    def returned(self, ann="SYNTH_A1", **kw):
        type(self).n += 1
        p = self.d / f"ret_{ann}_{self.n}.xlsx"
        FX.fill_workbook(self.issued(ann), p, ann, **kw)
        return p

    def intake(self, ret, ann="SYNTH_A1", decl=("YES", "YES", "NONE"), extra=()):
        type(self).n += 1
        o = self.d / f"intake_{self.n}"
        code, out = cli("intake_draft05.py", "--returned", ret, "--issued", self.issued(ann), "--manifest", self.man,
                        "--item-key", self.key, "--annotator-id", ann, "--round", self.ROUND,
                        "--declaration-signed", decl[0], "--declaration-all-answered", decl[1],
                        "--declaration-ai-tools", decl[2], "--received-date", "2026-11-22", "--out-dir", o, *extra)
        rep = json.loads((o / "INTAKE_REPORT.json").read_text("utf-8")) if (o / "INTAKE_REPORT.json").exists() else None
        return code, out, rep, o

    def convert(self, ret, intake_dir, name=None):
        type(self).n += 1
        o = self.d / (name or f"long_{self.n}.csv")
        code, out = cli("convert_to_long_draft05.py", "--returned", ret, "--intake-report", intake_dir / "INTAKE_REPORT.json",
                        "--item-key", self.key, "--long-template", LONG_TPL, "--codebook-version", "draft-0.5",
                        "--annotation-date", "2026-11-22", "--out", o, "--sidecar-out", str(o) + ".side.csv")
        return code, out, o


class TestIntake(PacketCase):
    def test_accept_and_unchanged(self):
        ret = self.returned()
        h = C.sha256_file(ret)
        bak = self.d / "archive"
        code, out, rep, _ = self.intake(ret, extra=("--archive-copy-to", bak, "--safe-backup-module", BACKUP))
        self.assertEqual(code, 0, out)
        self.assertIn(rep["status"], ("ACCEPTED", "ACCEPTED_WITH_NOTES"))
        self.assertEqual(C.sha256_file(ret), h)
        self.assertEqual(rep["returned"]["sha256"], h)
        self.assertEqual(rep["archive_copy"]["sha256"], h)

    def test_structure_errors(self):
        import openpyxl
        for mutate, msg in [
            (lambda wb: wb["Items"].move_range("A2:Y2", rows=20), "below the last item row"),
            (lambda wb: setattr(wb["Items"].cell(1, 7), "value", "S_BODY"), "header changed"),
            (lambda wb: wb.create_sheet("Extra"), "sheets"),
            (lambda wb: setattr(wb["Items"].cell(3, 2), "value", "edited headline"), "headline differs"),
            (lambda wb: setattr(wb["Items"].cell(2, 26), "value", "extra"), "right of the last column"),
            (lambda wb: setattr(wb["Instructions"].cell(9, 2), "value", "SYNTH_A2"), "Instructions sheet changed"),
        ]:
            ret = self.returned()
            wb = openpyxl.load_workbook(ret)
            mutate(wb)
            p = self.d / f"mut_{self.n}_{msg[:5].replace(' ', '_')}.xlsx"
            wb.save(p)
            code, out, rep, _ = self.intake(p)
            self.assertEqual(rep["status"], "RETURNED_FOR_CORRECTION", (msg, rep["checks"]))
            self.assertTrue(any(msg in e for e in rep["checks"]["structure_errors"]), (msg, rep["checks"]))

    def test_swapped_rows(self):
        import openpyxl
        ret = self.returned()
        wb = openpyxl.load_workbook(ret)
        ws = wb["Items"]
        r2 = [c.value for c in ws[2]]
        r3 = [c.value for c in ws[3]]
        for i, v in enumerate(r3):
            ws.cell(2, i + 1).value = v
        for i, v in enumerate(r2):
            ws.cell(3, i + 1).value = v
        p = self.d / "swapped.xlsx"
        wb.save(p)
        _, _, rep, _ = self.intake(p)
        self.assertEqual(rep["status"], "RETURNED_FOR_CORRECTION")

    def test_wrong_annotator_issued(self):
        ret = self.returned("SYNTH_A2")
        _, _, rep, _ = self.intake(ret, ann="SYNTH_A1")
        self.assertEqual(rep["status"], "RETURNED_FOR_CORRECTION")

    def test_value_errors(self):
        col = C.WORKBOOK_COLUMNS
        for ov, msg in [
            ({(2, "S_head"): 3}, "outside scale"),
            ({(2, "F1"): 0.5}, "non-integer"),
            ({(2, "S_body"): "high"}, "not an integer"),
            ({(2, "D"): None}, "no insufficient-evidence code"),
            ({(2, "insufficient_evidence_codes"): "D=INSUFFICIENT_BODY", (2, "D"): 1}, "has value 1 and code"),
            ({(2, "insufficient_evidence_codes"): "D:INSUFFICIENT_BODY"}, "not construct=CODE"),
            ({(2, "insufficient_evidence_codes"): "Dx=OTHER"}, "unknown construct"),
            ({(2, "S_head_quote_affected"): None, (2, "S_head"): 1}, "missing for scored S_head"),
            ({(2, "S_body_quote_affected"): "Y", (2, "S_body"): 1}, "not YES/NO"),
            ({(2, "minutes"): None}, "minutes missing"),
            ({(2, "minutes"): "five"}, "minutes missing"),
            ({(2, "D"): "=1+1"}, "formula"),
        ]:
            ret = self.returned(blank_rate=0.0, overrides=ov)
            _, _, rep, _ = self.intake(ret)
            self.assertEqual(rep["status"], "NOT_ACCEPTED", (msg, rep["checks"]))
            self.assertTrue(any(msg in e for e in rep["checks"]["value_errors"]), (msg, rep["checks"]["value_errors"]))

    def test_declaration(self):
        ret = self.returned()
        for decl in [("NO", "YES", "NONE"), ("YES", "NO", "NONE"), ("YES", "YES", "USED")]:
            _, _, rep, _ = self.intake(ret, decl=decl)
            self.assertEqual(rep["status"], "NOT_ACCEPTED")

    def test_missing_spans_are_calibration_errors(self):
        ov = {(2, "D"): 2, (2, "D_evidence"): None, (2, "S_head"): 2, (2, "S_head_evidence"): None,
              (2, "S_head_quote_affected"): "NO", (2, "insufficient_evidence_codes"): None,
              (2, "F1_rationale"): None, (2, "F1"): 1, (2, "F4"): 1, (2, "F4_evidence"): "not in the text at all"}
        ret = self.returned(blank_rate=0.0, overrides=ov)
        _, _, rep, _ = self.intake(ret)
        self.assertEqual(rep["status"], "ACCEPTED_WITH_NOTES", rep["checks"])
        miss = {(e["construct"], e["value"]) for e in rep["checks"]["missing_required_spans_calibration_errors"]}
        self.assertIn(("D", 2), miss)
        self.assertIn(("S_head", 2), miss)
        self.assertTrue(any(e["construct"] == "F1" for e in rep["checks"]["missing_required_rationales"]))
        self.assertTrue(any(e["construct"] == "F4" for e in rep["checks"]["non_exact_spans"]))

    def test_text_numbers_normalised(self):
        ret = self.returned(blank_rate=0.0, overrides={(2, "S_body"): "3", (2, "S_body_evidence"): None})
        _, _, rep, _ = self.intake(ret)
        self.assertEqual(rep["status"], "ACCEPTED_WITH_NOTES")


class TestConvert(PacketCase):
    def test_convert_columns_and_mapping(self):
        ov = {(2, "D"): None, (2, "S_body"): None, (2, "insufficient_evidence_codes"): "S_body=UNREADABLE; D=OTHER",
              (2, "notes"): "SYNTH explain OTHER", (2, "F1_rationale"): "F1 why", (2, "F5_rationale"): "F5 why",
              (2, "rationale"): "S_head: head why; D: item why"}
        ret = self.returned(blank_rate=0.0, overrides=ov)
        _, _, rep, idir = self.intake(ret)
        self.assertIn(rep["status"], ("ACCEPTED", "ACCEPTED_WITH_NOTES"), rep["checks"])
        code, out, p = self.convert(ret, idir)
        self.assertEqual(code, 0, out)
        hdr, rows = C.read_csv_rows(p)
        self.assertEqual(hdr, C.read_csv_header(LONG_TPL))
        self.assertEqual(len(rows), 8 * 8)
        self.assertTrue(all(r["annotation_provenance"] == "INDEPENDENT_HUMAN_BLIND" for r in rows))
        self.assertTrue(all(r["ai_tools_used"] == "NONE" and r["codebook_version"] == "draft-0.5" for r in rows))
        import openpyxl
        iid = openpyxl.load_workbook(ret)["Items"].cell(2, 1).value
        _, key = C.read_csv_rows(self.key)
        unit = [k["canonical_unit_id"] for k in key if k["item_id"] == iid][0]
        mine = {r["construct"]: r for r in rows if r["canonical_unit_id"] == unit}
        self.assertEqual((mine["D"]["value"], mine["D"]["insufficient_evidence_code"]), ("", "OTHER"))
        self.assertEqual((mine["S_body"]["value"], mine["S_body"]["insufficient_evidence_code"]), ("", "UNREADABLE"))
        self.assertEqual(mine["F1"]["rationale"], "F1 why")
        self.assertEqual(mine["F5"]["rationale"], "F5 why")
        self.assertEqual(mine["D"]["rationale"], "item why")              # C01: the construct's own labelled sentence
        self.assertEqual(mine["S_head"]["rationale"], "head why")
        self.assertEqual(mine["F2"]["rationale"], "")                     # no label -> blank, never copied
        self.assertEqual(mine["S_body"]["quote_affected"], "")            # C04: blank S -> no quote flag
        self.assertEqual(mine["F1"]["evidence_span"], "")
        self.assertEqual(mine["D"]["quote_affected"], "")
        self.assertIn(mine["S_head"]["quote_affected"], ("YES", "NO"))
        code, out = cli("alpha_draft05.py", "--data", p, "--boot", 20)
        self.assertEqual(code, 0, out)                                   # valid alpha input (single annotator)
        side = C.read_csv_rows(str(p) + ".side.csv")[1]
        self.assertEqual(len(side), 8)
        self.assertTrue(all(float(s["minutes"]) > 0 for s in side))
        self.assertIn("S_head: head why; D: item why", {s["rationale_field_full"] for s in side})

    def test_refusals(self):
        ret = self.returned(overrides={(2, "S_head"): 5})
        _, _, rep, idir = self.intake(ret)
        code, out, _ = self.convert(ret, idir)
        self.assertEqual(code, 2)
        self.assertIn("only", out)
        ret = self.returned()
        _, _, rep, idir = self.intake(ret)
        tampered = self.d / f"tampered_{self.n}.xlsx"
        shutil.copyfile(ret, tampered)
        with open(tampered, "ab") as fh:
            fh.write(b"\0")
        code, out, _ = self.convert(tampered, idir)
        self.assertIn("SHA-256 differs", out)
        code, out, _ = self.convert(ret, idir, name="SYNTH_ADJUDICATED_x.csv")
        self.assertIn("adjudicated", out)
        code, out, p = self.convert(ret, idir)
        self.assertEqual(code, 0)
        code, out = cli("convert_to_long_draft05.py", "--returned", ret, "--intake-report", idir / "INTAKE_REPORT.json",
                        "--item-key", self.key, "--long-template", LONG_TPL, "--codebook-version", "draft-0.6",
                        "--annotation-date", "2026-11-22", "--out", self.d / "v06.csv")
        self.assertIn("codebook version", out)
        code, out = cli("convert_to_long_draft05.py", "--returned", ret, "--intake-report", idir / "INTAKE_REPORT.json",
                        "--item-key", self.key, "--long-template", LONG_TPL, "--codebook-version", "draft-0.5",
                        "--annotation-date", "2026-11-22", "--out", p)
        self.assertIn("exists", out)


class TestConvertTraining(PacketCase):
    ROUND = "SYNTH_TRAINING"
    SET = "TRAINING"

    def test_training_provenance(self):
        ret = self.returned()
        _, _, rep, idir = self.intake(ret)
        code, out, p = self.convert(ret, idir)
        self.assertEqual(code, 0, out)
        rows = C.read_csv_rows(p)[1]
        self.assertTrue(all(r["annotation_provenance"] == "HUMAN_TRAINING_NOT_INDEPENDENT" for r in rows))
        code, out = cli("alpha_draft05.py", "--data", p, "--boot", 10)
        self.assertEqual(code, 2)                                        # alpha refuses training data


class TestPendingDeclaration(PacketCase):
    """Researcher decision 2026-11-23: provisional analysis of CALIBRATION rounds before declarations are verified."""

    def pending_intake(self, ret, ann="SYNTH_A1"):
        type(self).n += 1
        o = self.d / f"intake_pend_{self.n}"
        code, out = cli("intake_draft05.py", "--returned", ret, "--issued", self.issued(ann), "--manifest", self.man,
                        "--item-key", self.key, "--annotator-id", ann, "--round", self.ROUND, "--declaration-pending",
                        "--received-date", "2026-11-22", "--out-dir", o)
        rep = json.loads((o / "INTAKE_REPORT.json").read_text("utf-8")) if (o / "INTAKE_REPORT.json").exists() else None
        return code, out, rep, o

    def test_pending_route_end_to_end(self):
        outs = []
        for ann in ("SYNTH_A1", "SYNTH_A2"):
            ret = self.returned(ann)
            code, out, rep, idir = self.pending_intake(ret, ann)
            self.assertEqual(code, 0, out)
            self.assertEqual(rep["status"], "ACCEPTED_PENDING_DECLARATION")
            self.assertFalse(rep["self_declaration_confirmed"]); self.assertEqual(rep["ai_tools_used"], "UNDECLARED")
            type(self).n += 1
            o = self.d / f"long_pend_{ann}_{self.n}.csv"
            code, out = cli("convert_to_long_draft05.py", "--returned", ret, "--intake-report", idir / "INTAKE_REPORT.json",
                            "--item-key", self.key, "--long-template", LONG_TPL, "--codebook-version", "draft-0.5",
                            "--annotation-date", "2026-11-22", "--out", o)
            self.assertEqual(code, 0, out)
            rows = C.read_csv_rows(o)[1]
            self.assertTrue(all(r["annotation_provenance"] == "INDEPENDENT_HUMAN_BLIND_DECLARATION_PENDING"
                                and r["ai_tools_used"] == "UNDECLARED" for r in rows))
            outs.append(o)
        code, out = cli("alpha_draft05.py", "--data", *outs, "--boot", 20)
        self.assertEqual(code, 2)                                         # refused without the explicit flag
        code, out = cli("alpha_draft05.py", "--data", *outs, "--boot", 20, "--allow-declaration-pending")
        self.assertEqual(code, 0, out)
        self.assertIn("PROVISIONAL", out)

    def test_pending_refused_outside_calibration(self):
        code, out = cli("intake_draft05.py", "--returned", self.issued(), "--issued", self.issued(), "--manifest", self.man,
                        "--item-key", self.key, "--annotator-id", "SYNTH_A1", "--round", "SYNTH_RELIABILITY",
                        "--declaration-pending", "--received-date", "2026-11-22", "--out-dir", self.d / "pend_rel")
        self.assertEqual(code, 2); self.assertIn("CALIBRATION rounds only", out)
        self.assertFalse((self.d / "pend_rel").exists())
        code, out = cli("intake_draft05.py", "--returned", self.issued(), "--issued", self.issued(), "--manifest", self.man,
                        "--item-key", self.key, "--annotator-id", "SYNTH_A1", "--round", self.ROUND, "--declaration-pending",
                        "--declaration-signed", "YES", "--received-date", "2026-11-22", "--out-dir", self.d / "pend_mix")
        self.assertNotEqual(code, 0)

    def test_alpha_refuses_pending_reliability(self):
        d = tmp("pend_rel_alpha")
        p = write_long(d / "rel.csv", [("SYNTH_U001", a, "D", v) for a, v in (("SYNTH_A1", 1), ("SYNTH_A2", 0))]
                       + [("SYNTH_U002", a, "D", v) for a, v in (("SYNTH_A1", 0), ("SYNTH_A2", 0))],
                       rnd="SYNTH_RELIABILITY", prov="INDEPENDENT_HUMAN_BLIND_DECLARATION_PENDING", ai="UNDECLARED")
        code, out = cli("alpha_draft05.py", "--data", p, "--boot", 10, "--allow-declaration-pending")
        self.assertEqual(code, 2); self.assertIn("CALIBRATION rounds only", out)


# ================================================================================ round analysis
class TestRoundAnalysis(unittest.TestCase):
    def setup_data(self, entries, units, anns, rnd="SYNTH_CALIBRATION_1", strata=None):
        d = tmp("ra")
        p = write_long(d / "long.csv", entries, rnd=rnd)
        k = write_key(d / "key.csv", rnd, units, anns, strata)
        return d, p, k

    def ra(self, d, p, k, *extra, stratum="all", n1=2):
        code, out = cli("round_analysis_draft05.py", "--data", p, "--item-key", k, "--stratum", stratum,
                        "--disagreement-template", DIS_TPL, "--one-point-sample-n", n1, "--sample-seed", 5,
                        "--boot", 200, "--out-dir", d / "out", *extra)
        return code, out

    def test_three_annotators_outputs(self):
        units = [f"SYNTH_U{i:03d}" for i in range(20)]
        anns = ["SYNTH_A1", "SYNTH_A2", "SYNTH_A3"]
        ent = simulate(units, anns, C.CONSTRUCTS, seed=8, noise=0.25, blank=0.03)
        d, p, k = self.setup_data(ent, units, anns)
        code, out = self.ra(d, p, k)
        self.assertEqual(code, 0, out)
        conf = C.read_csv_rows(d / "out" / "confusion_pairwise.csv")[1]
        self.assertEqual({(r["annotator_a"], r["annotator_b"]) for r in conf}, set(itertools.combinations(anns, 2)))
        for con in C.CONSTRUCTS:                                         # each pair's table sums to shared units
            for x, y in itertools.combinations(anns, 2):
                self.assertEqual(sum(int(r["n_units"]) for r in conf if r["construct"] == con
                                     and r["annotator_a"] == x and r["annotator_b"] == y), 20)
        log = C.read_csv_rows(d / "out" / "DISAGREEMENT_LOG.csv")
        self.assertEqual(log[0][:13], C.read_csv_header(DIS_TPL))
        # every >=2 point and blank-vs-score disagreement is listed
        RA = load("round_analysis_draft05", TOOLS / "round_analysis_draft05.py")
        rows, _ = AL.load_long(p)
        dt = RA.disagreement_table(rows, C.CONSTRUCTS)
        tcol = "disagreement_type (>=2 points / blank-vs-score / 1-point sampled)"
        for con in C.CONSTRUCTS:
            binary = len(C.SCALES[con]) == 2                              # C11: binary F1-F4 all listed
            must = {u for u, v in dt[con].items() if ">=2 points" in v["types"] or "blank-vs-score" in v["types"]
                    or (binary and v["types"] == ["1-point"])}
            listed = {r["item_id"] for r in log[1] if r["construct"] == con and "sampled" not in r[tcol]}
            self.assertEqual(listed, {"IT" + u[-6:] for u in must}, con)
            one = [r for r in log[1] if r["construct"] == con and r[tcol] == "1-point sampled"]
            pop = sum(1 for v in dt[con].values() if v["types"] == ["1-point"])
            self.assertEqual(len(one), 0 if binary else min(2, pop))
            self.assertEqual(len({r["item_id"] for r in log[1] if r["construct"] == con}),
                             len([r for r in log[1] if r["construct"] == con]))      # no duplicate records
        pc = C.read_csv_rows(d / "out" / "per_category_agreement.csv")[1]
        self.assertEqual(len(pc), sum(len(C.SCALES[c]) for c in C.CONSTRUCTS))
        ms = C.read_csv_rows(d / "out" / "missing_required_by_annotator.csv")[1]
        self.assertEqual(len(ms), 3 * 8)
        self.assertFalse((d / "out" / "F_DROP_RULE.csv").exists())

    def test_sample_deterministic(self):
        units = [f"SYNTH_U{i:03d}" for i in range(30)]
        anns = ["SYNTH_A1", "SYNTH_A2"]
        ent = simulate(units, anns, ["S_body"], seed=2, noise=0.5)
        d1, p1, k1 = self.setup_data(ent, units, anns)
        d2, p2, k2 = self.setup_data(ent, units, anns)
        self.ra(d1, p1, k1)
        self.ra(d2, p2, k2)
        a = (d1 / "out" / "DISAGREEMENT_LOG.csv").read_bytes()
        b = (d2 / "out" / "DISAGREEMENT_LOG.csv").read_bytes()
        self.assertEqual(a, b)

    def test_f_drop_rule(self):
        units = [f"SYNTH_U{i:03d}" for i in range(10)]
        anns = ["SYNTH_A1", "SYNTH_A2"]
        ent = []
        for i, u in enumerate(units):
            for a in anns:
                ent.append((u, a, "F1", i % 2))                          # perfect -> retained
                ent.append((u, a, "F2", (i % 2) if a == "SYNTH_A1" else (i // 2) % 2))   # poor
                ent.append((u, a, "F3", 0))                              # no variation -> nan -> failed
                ent.append((u, a, "F4", i % 2))                          # perfect
                ent.append((u, a, "F5", i % 3))                          # perfect
                ent.append((u, a, "S_head", i % 3, "NO"))
                ent.append((u, a, "S_body", i % 5, "NO"))
        d, p, k = self.setup_data(ent, units, anns)
        code, out = self.ra(d, p, k, "--final-calibration")
        self.assertEqual(code, 0, out)
        f = {r["item"]: r for r in C.read_csv_rows(d / "out" / "F_DROP_RULE.csv")[1]}
        self.assertEqual(f["F1"]["outcome"], "RETAINED")
        self.assertTrue(f["F2"]["outcome"].startswith("FAILED"))
        self.assertEqual(f["F3"]["outcome"], "FAILED (alpha not estimable)")
        self.assertEqual(f["F4"]["outcome"], "RETAINED")
        self.assertEqual(f["F (construct)"]["outcome"], "DROPPED ENTIRELY")   # only F4 of F2-F4 retained
        js = json.loads((d / "out" / "ROUND_ANALYSIS.json").read_text("utf-8"))
        self.assertEqual(js["f_drop_rule"]["retained"], [])

    def quote_case(self, n_yes):
        """S_head: 6 disagreement units (0 vs 2) among 12; n_yes of them flagged quote_affected YES."""
        units = [f"SYNTH_U{i:03d}" for i in range(12)]
        anns = ["SYNTH_A1", "SYNTH_A2"]
        ent = []
        for i, u in enumerate(units):
            dis = i < 6
            for a in anns:
                v = (0 if a == "SYNTH_A1" else 2) if dis else i % 3
                q = "YES" if (dis and i < n_yes and a == "SYNTH_A2") else "NO"
                ent.append((u, a, "S_head", v, q))
                ent.append((u, a, "S_body", i % 5, "NO"))
        d, p, k = self.setup_data(ent, units, anns)
        code, out = self.ra(d, p, k, "--final-calibration")
        self.assertEqual(code, 0, out)
        return {r["construct"]: r for r in C.read_csv_rows(d / "out" / "QUOTATION_FALLBACK.csv")[1]}

    def test_quotation_fallback_boundary(self):
        q = self.quote_case(2)                                         # 2/6 = exactly one third -> fallback
        self.assertLess(float(q["S_head"]["alpha"]), 0.667)
        self.assertEqual((q["S_head"]["disagreement_units"], q["S_head"]["with_quote_affected_YES"]), ("6", "2"))
        self.assertEqual(q["S_head"]["outcome"], "FALLBACK TO OUTLET VOICE ONLY")
        self.assertTrue(q["S_body"]["outcome"].startswith("NO FALLBACK (alpha"))
        self.assertTrue(q["ROUND LEVEL (Part B §5.3)"]["outcome"].startswith("QUOTATION RULE FALLS BACK"))   # C09 (c)
        q = self.quote_case(1)                                         # 1/6 < 1/3
        self.assertEqual(q["S_head"]["outcome"], "NO FALLBACK (share < 1/3)")
        self.assertTrue(q["ROUND LEVEL (Part B §5.3)"]["outcome"].startswith("NO FALLBACK"))

    def test_quotation_fallback_unestimable_alpha(self):                    # C09 (b)
        units = [f"SYNTH_U{i:03d}" for i in range(8)]
        anns = ["SYNTH_A1", "SYNTH_A2"]
        ent = [(u, a, "S_head", 1, "YES") for u in units for a in anns] + \
              [(u, a, "S_body", i % 5, "NO") for i, u in enumerate(units) for a in anns]
        d, p, k = self.setup_data(ent, units, anns)
        code, out = self.ra(d, p, k, "--final-calibration")
        self.assertEqual(code, 0, out)
        q = {r["construct"]: r for r in C.read_csv_rows(d / "out" / "QUOTATION_FALLBACK.csv")[1]}
        self.assertTrue(q["S_head"]["outcome"].startswith("NO FALLBACK (alpha not estimable, treated as failing"))

    def test_unit_subsets(self):
        units = [f"SYNTH_U{i:03d}" for i in range(12)]
        anns = ["SYNTH_A1", "SYNTH_A2"]
        ent = simulate(units, anns, ["S_body", "D"], seed=3, noise=0.4)
        d, p, k = self.setup_data(ent, units, anns)
        sub = d / "subset.csv"; sub.write_text("canonical_unit_id\n" + "\n".join(units[:5]) + "\n", encoding="utf-8")
        code, out = self.ra(d, p, k, "--units-file", sub)
        self.assertEqual(code, 0, out)
        js = json.loads((d / "out" / "ROUND_ANALYSIS.json").read_text("utf-8"))
        self.assertTrue(js["subset"].startswith("only units in subset.csv"))
        self.assertEqual({r["units_with_rows"] for r in js["alpha"]}, {5})
        code, out = cli("round_analysis_draft05.py", "--data", p, "--item-key", k, "--stratum", "all",
                        "--disagreement-template", DIS_TPL, "--one-point-sample-n", 2, "--sample-seed", 5, "--boot", 50,
                        "--exclude-units-file", sub, "--out-dir", d / "out2")
        self.assertEqual(code, 0, out)
        js = json.loads((d / "out2" / "ROUND_ANALYSIS.json").read_text("utf-8"))
        self.assertEqual({r["units_with_rows"] for r in js["alpha"]}, {7})
        bad = d / "bad.csv"; bad.write_text("canonical_unit_id\nNOT_A_UNIT\n", encoding="utf-8")
        code, out = cli("round_analysis_draft05.py", "--data", p, "--item-key", k, "--stratum", "all",
                        "--disagreement-template", DIS_TPL, "--one-point-sample-n", 2, "--sample-seed", 5, "--boot", 50,
                        "--units-file", bad, "--out-dir", d / "out3")
        self.assertEqual(code, 2); self.assertIn("not in this round's item key", out)

    def test_refusals(self):
        units = ["SYNTH_U001", "SYNTH_U002"]
        ent = simulate(units, ["SYNTH_A1", "SYNTH_A2"], ["D"])
        d, p, k = self.setup_data(ent, ["SYNTH_U001"], ["SYNTH_A1", "SYNTH_A2"])
        code, out = self.ra(d, p, k)
        self.assertIn("not in the item key", out)
        d, p, k = self.setup_data(ent, units, ["SYNTH_A1", "SYNTH_A2"], rnd="SYNTH_RELIABILITY")
        code, out = self.ra(d, p, k, "--final-calibration")
        self.assertIn("CALIBRATION round only", out)
        d, p, k = self.setup_data(ent, units, ["SYNTH_A1", "SYNTH_A2"])
        code, out = cli("round_analysis_draft05.py", "--data", p, "--item-key", k, "--stratum", "all",
                        "--disagreement-template", DIS_TPL, "--sample-seed", 5, "--out-dir", d / "o")
        self.assertNotEqual(code, 0)                                    # sample size must be stated
        code, out = cli("round_analysis_draft05.py", "--data", p, "--item-key", k, "--stratum", "all",
                        "--disagreement-template", OLD_DIS_TPL, "--one-point-sample-n", 1, "--sample-seed", 5,
                        "--out-dir", d / "o_old")
        self.assertIn("template header differs", out)                   # superseded template refused

    def test_stratum_filter_and_reliability_warning(self):
        units = [f"SYNTH_U{i:03d}" for i in range(10)]
        anns = ["SYNTH_A1", "SYNTH_A2"]
        strata = {u: ("enriched" if i < 3 else "random") for i, u in enumerate(units)}
        d, p, k = self.setup_data(simulate(units, anns, ["D"]), units, anns, rnd="SYNTH_RELIABILITY", strata=strata)
        code, out = self.ra(d, p, k, stratum="random")
        self.assertEqual(code, 0, out)
        js = json.loads((d / "out" / "ROUND_ANALYSIS.json").read_text("utf-8"))
        self.assertEqual(js["alpha"][0]["units_with_rows"], 7)
        self.assertEqual(js["warnings"], [])
        d2, p2, k2 = self.setup_data(simulate(units, anns, ["D"]), units, anns, rnd="SYNTH_RELIABILITY", strata=strata)
        code, out = self.ra(d2, p2, k2, stratum="all")
        self.assertIn("WARNING", out)


# ================================================================================ adjudication + N
class TestAdjudication(unittest.TestCase):
    def setUp(self):
        self.d = tmp("adj")
        (self.d / "orig").mkdir()
        (self.d / "adj").mkdir()
        self.units = [f"SYNTH_U{i:03d}" for i in range(6)]
        ent = []
        for i, u in enumerate(self.units):
            ent.append((u, "SYNTH_A1", "D", 2 if i < 3 else 0))
            ent.append((u, "SYNTH_A2", "D", 1 if i == 0 else (2 if i < 3 else 0)))
        self.orig = write_long(self.d / "orig" / "long.csv", ent, rnd="SYNTH_RELIABILITY")
        self.key = write_key(self.d / "key.csv", "SYNTH_RELIABILITY", self.units, ["SYNTH_A1", "SYNTH_A2"])

    def decisions(self, rows, name="dec.csv"):
        p = self.d / name
        with open(p, "x", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["item_id", "construct", "adjudicated_value", "insufficient_evidence_code", "adjudication_method",
                        "adjudicator_id", "adjudicator_blind_to_item", "rationale", "evidence_span", "date"])
            w.writerows(rows)
        return p

    def store(self, dec, out):
        return cli("adjudication_store_draft05.py", "--decisions", dec, "--originals", self.orig, "--item-key",
                   self.key, "--adjudication-template", ADJ_TPL, "--out", out)

    def good(self, name="dec.csv"):
        return self.decisions([["IT" + self.units[0][-6:], "D", "2", "", "third annotator", "SYNTH_A3", "YES",
                                "SYNTH reason", "SYNTH span", "2026-11-22"]], name)

    def test_store_and_alpha_refuses(self):
        out = self.d / "adj" / "SYNTH_ADJUDICATED_D.csv"
        code, o = self.store(self.good(), out)
        self.assertEqual(code, 0, o)
        hdr, rows = C.read_csv_rows(out)
        self.assertEqual(hdr[:13], C.read_csv_header(ADJ_TPL))
        self.assertEqual((rows[0]["canonical_unit_id"], rows[0]["representative_record_id"], rows[0]["round"]),
                         (self.units[0], "R" + self.units[0], "SYNTH_RELIABILITY"))
        self.assertEqual(rows[0]["annotation_provenance"], "ADJUDICATED_NOT_FOR_RELIABILITY")
        self.assertIn("SYNTH_A1=2; SYNTH_A2=1", rows[0]["original_scores_by_annotator (unchanged)"])
        code, o = cli("alpha_draft05.py", "--data", out, "--boot", 10)
        self.assertEqual(code, 2)
        self.assertIn("adjudicated", o)
        renamed = self.d / "adj_renamed.csv"
        shutil.copyfile(out, renamed)
        code, o = cli("alpha_draft05.py", "--data", renamed, "--boot", 10)
        self.assertEqual(code, 2)
        self.assertIn("header", o)
        # even with the long header forced on, the provenance guard refuses
        lines = renamed.read_text("utf-8").splitlines()
        forged = self.d / "forged.csv"
        with open(forged, "x", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(C.LONG_COLUMNS)
            for r in rows:
                w.writerow([r["canonical_unit_id"], "", "ADJ", r["round"], r["construct"], r["adjudicated_value"], "",
                            "", "", "", r["codebook_version"], r["date"], r["annotation_provenance"], "NONE", ""])
        code, o = cli("alpha_draft05.py", "--data", forged, "--boot", 10)
        self.assertIn("not INDEPENDENT_HUMAN_BLIND", o)

    def test_refusals(self):
        dec = self.good()
        for out, msg in [(self.d / "orig" / "SYNTH_ADJUDICATED.csv", "directory of the original"),
                         (self.d / "adj" / "labels.csv", "must contain 'ADJUDICATED'")]:
            code, o = self.store(dec, out)
            self.assertEqual(code, 2)
            self.assertIn(msg, o)
        alpha_dir = self.d / "alpha_input_dir"
        alpha_dir.mkdir()
        write_long(alpha_dir / "other_long.csv", [("SYNTH_U000", "SYNTH_A1", "D", 1)], rnd="SYNTH_RELIABILITY")
        code, o = self.store(dec, alpha_dir / "SYNTH_ADJUDICATED.csv")
        self.assertIn("holds alpha input", o)
        base = ["IT" + self.units[0][-6:], "D", "2", "", "third annotator", "SYNTH_A3", "YES", "r", "s", "2026-11-22"]
        for i, (field, val, msg) in enumerate([
                (5, "SYNTH_A1", "not a third annotator"), (2, "3", "outside scale"), (4, "majority vote", "not in"),
                (6, "NO", "blind"), (1, "S_head", "no original"), (0, "IT_NOPE", "not in item key"),
                (9, "22/11/2026", "date"), (3, "OTHER", "together")]):
            r = list(base)
            r[field] = val
            code, o = self.store(self.decisions([r], f"bad{i}.csv"), self.d / "adj" / f"SYNTH_ADJUDICATED_{i}.csv")
            self.assertEqual(code, 2, (msg, o))
            self.assertIn(msg, o)
        code, o = self.store(self.decisions([base, base], "dup.csv"), self.d / "adj" / "SYNTH_ADJUDICATED_dup.csv")
        self.assertIn("duplicate", o)
        out = self.d / "adj" / "SYNTH_ADJUDICATED_ok.csv"
        self.assertEqual(self.store(dec, out)[0], 0)
        self.assertEqual(self.store(dec, out)[0], 2)                     # no overwrite

    def test_evaluate_collapse(self):
        out = self.d / "adj" / "SYNTH_ADJUDICATED_D.csv"
        self.store(self.good(), out)
        res = []
        for N in (3, 4):
            o = self.d / f"col{N}"
            code, txt = cli("sample_size_and_N_draft05.py", "evaluate-collapse", "--originals", self.orig, "--adjudicated",
                            out, "--item-key", self.key, "--stratum", "all", "--N", N, "--N-status", "provisional",
                            "--out-dir", o)
            self.assertEqual(code, 0, txt)
            res.append(json.loads((o / "D_COLLAPSE_DECISION.json").read_text("utf-8")))
        self.assertEqual(res[0]["units_final_D_eq_2"], 3)                # U0 adjudicated 2, U1, U2 unanimous 2
        self.assertFalse(res[0]["collapse"])                             # 3 < 3 is false
        self.assertTrue(res[1]["collapse"])                              # 3 < 4
        self.assertEqual(res[0]["N_status"], "PROVISIONAL - NOT EMPIRICALLY JUSTIFIED")

    def test_evaluate_collapse_refuses_unresolved(self):
        empty_adj = self.d / "adj" / "SYNTH_ADJUDICATED_other.csv"
        dec = self.decisions([["IT" + self.units[1][-6:], "D", "2", "", "researcher blind to item", "SYNTH_R", "YES",
                               "r", "s", "2026-11-22"]], "dec2.csv")
        self.assertEqual(self.store(dec, empty_adj)[0], 0)
        code, txt = cli("sample_size_and_N_draft05.py", "evaluate-collapse", "--originals", self.orig, "--adjudicated",
                        empty_adj, "--item-key", self.key, "--stratum", "all", "--N", 20, "--N-status", "provisional",
                        "--out-dir", self.d / "colx")
        self.assertEqual(code, 2)
        self.assertIn("unresolved", txt)


class TestSampleSize(unittest.TestCase):
    def test_projection_formula_and_refusal(self):
        d = tmp("ss")
        units = [f"SYNTH_U{i:03d}" for i in range(30)]
        p = write_long(d / "cal.csv", simulate(units, ["SYNTH_A1", "SYNTH_A2", "SYNTH_A3"], ["S_head", "S_body", "D"],
                                               seed=4, noise=0.08))
        code, out = cli("sample_size_and_N_draft05.py", "project", "--data", p, "--grid", "30,60", "--outer", 40,
                        "--inner-boot", 200, "--boot", 1000, "--out-dir", d / "o")
        self.assertEqual(code, 0, out)
        js = json.loads((d / "o" / "SAMPLE_SIZE_PROJECTION.json").read_text("utf-8"))
        import math
        for con, v in js["constructs"].items():
            if v["alpha"] >= 0.8 and v["ci95_lo"] < 0.667:
                self.assertEqual(v["n_proj"], math.ceil(v["n_cal_units"] * ((v["alpha"] - v["ci95_lo"]) /
                                                                            (v["alpha"] - 0.667)) ** 2))
            elif v["alpha"] < 0.8:
                self.assertIsNone(v["n_proj"])
            for c in v["bootstrap_confirmation"]:
                self.assertTrue(0 <= c["assurance"] <= 1)
            self.assertIsNone(v["n_selected_at_target"])                 # no target given -> none selected
        p2 = write_long(d / "rel.csv", simulate(units, ["SYNTH_A1", "SYNTH_A2"], ["D"]), rnd="SYNTH_RELIABILITY")
        code, out = cli("sample_size_and_N_draft05.py", "project", "--data", p2, "--out-dir", d / "o2")
        self.assertIn("CALIBRATION", out)

    def test_assurance_monotone_in_n(self):
        SS = load("sample_size_and_N_draft05", TOOLS / "sample_size_and_N_draft05.py")
        # high-agreement calibration data (alpha clearly > 0.8): assurance rises towards 1 with n
        hi = [[v, v] for v in [i % 3 for i in range(38)]] + [[0, 1], [1, 2]]
        a_hi = C.kalpha(hi, [0, 1, 2], "ordinal")
        self.assertGreater(a_hi, 0.9)
        s_small = SS.assurance(hi, [0, 1, 2], "ordinal", 10, 150, 300, 1)["assurance"]
        s_big = SS.assurance(hi, [0, 1, 2], "ordinal", 150, 150, 300, 1)["assurance"]
        self.assertGreater(s_big, s_small)
        self.assertGreater(s_big, 0.9)
        # alpha clearly < 0.8: a larger n cannot rescue rule A2; assurance goes to ~0
        lo = [[v, v] for v in [i % 3 for i in range(24)]] + [[0, 2], [2, 0], [1, 0], [0, 1], [2, 1], [1, 2]] * 2
        self.assertLess(C.kalpha(lo, [0, 1, 2], "ordinal"), 0.75)
        self.assertLess(SS.assurance(lo, [0, 1, 2], "ordinal", 300, 150, 300, 1)["assurance"], 0.05)

    def test_n_status(self):
        d = tmp("ns")
        code, out = cli("sample_size_and_N_draft05.py", "n-status", "--out-dir", d / "o")
        self.assertEqual(code, 0, out)
        js = json.loads((d / "o" / "D_COLLAPSE_N_STATUS.json").read_text("utf-8"))
        self.assertEqual(js["N"], 20)
        self.assertFalse(js["power_simulation_run"])
        self.assertEqual(js["N_status"], "PROVISIONAL - NOT EMPIRICALLY JUSTIFIED")
        self.assertGreaterEqual(len(js["missing_parameters"]), 5)
        units = [f"SYNTH_U{i:03d}" for i in range(20)]
        p = write_long(d / "cal.csv", simulate(units, ["SYNTH_A1", "SYNTH_A2"], ["D"], seed=9))
        code, out = cli("sample_size_and_N_draft05.py", "n-status", "--data", p, "--main-n", "100", "--N-candidates",
                        "5,20", "--boot", 500, "--out-dir", d / "o2")
        self.assertEqual(code, 0, out)
        js = json.loads((d / "o2" / "D_COLLAPSE_N_STATUS.json").read_text("utf-8"))
        g = {x["N"]: x["P_count_D2_below_N"] for x in js["descriptive_projection"]["grid"]}
        self.assertLessEqual(g[5], g[20])
        self.assertEqual(js["N"], 20)


# ================================================================================ researcher decisions 2026-11-22
class TestDecisions20261122(PacketCase):
    """C01 labelled rationale, C03 correction of flagged cells only, C04 quote flag for blank S, D2 .xlsx only,
    D3 saving-program metadata (descriptive only), round notes in the builder."""

    def test_c01_parser(self):
        segs, pr = C.parse_labelled_rationale("D: drops hedge; S_body: alarm words; s_head: caps")
        self.assertEqual(segs, {"D": "drops hedge", "S_body": "alarm words", "S_head": "caps"})
        self.assertTrue(any("normalised" in p for p in pr))
        segs, pr = C.parse_labelled_rationale("plain sentence with no label")
        self.assertEqual(segs, {})
        self.assertTrue(any("no construct labels" in p for p in pr))
        segs, pr = C.parse_labelled_rationale("intro; D: one; D: two; F2:")
        self.assertEqual(segs, {"D": "one"})
        self.assertTrue(any("more than once" in p for p in pr) and any("no text" in p for p in pr)
                        and any("unlabelled text" in p for p in pr))
        segs, _ = C.parse_labelled_rationale("Plan D: was adopted; D: headline overstates")   # 'D:' mid-sentence ignored
        self.assertEqual(segs, {"D": "headline overstates"})
        self.assertEqual(C.parse_labelled_rationale(""), ({}, []))

    def test_c01_intake_missing_label_counts_as_missing_rationale(self):
        base = {(2, "D"): 2, (2, "D_evidence"): None, (2, "insufficient_evidence_codes"): None,
                (2, "S_head"): 0, (2, "S_body"): 0, (2, "F2"): 0, (2, "F3"): 0, (2, "F4"): 0}
        ret = self.returned(blank_rate=0.0, overrides={**base, (2, "rationale"): "S_body: not the D reason"})
        _, _, rep, _ = self.intake(ret)
        self.assertEqual(rep["status"], "ACCEPTED_WITH_NOTES", rep["checks"])
        self.assertTrue(any(e["construct"] == "D" and "label 'D:'" in e["field"]
                            for e in rep["checks"]["missing_required_rationales"]), rep["checks"])
        ret = self.returned(blank_rate=0.0, overrides={**base, (2, "rationale"): "D: headline drops the hedge"})
        _, _, rep, _ = self.intake(ret)
        self.assertFalse(any(e["construct"] == "D" for e in rep["checks"]["missing_required_rationales"]))
        ret = self.returned(blank_rate=0.0, overrides={**base, (2, "rationale"): "headline drops the hedge"})
        _, _, rep, _ = self.intake(ret)
        self.assertTrue(any(e["construct"] == "D" for e in rep["checks"]["missing_required_rationales"]))
        self.assertTrue(any("no construct labels" in x for x in rep["checks"]["notes"]))

    def test_c04_quote_flag_for_blank_s_is_ignored_with_note(self):
        ov = {(2, "S_body"): None, (2, "insufficient_evidence_codes"): "S_body=INSUFFICIENT_BODY",
              (2, "S_body_quote_affected"): "YES"}
        ret = self.returned(blank_rate=0.0, overrides=ov)
        _, _, rep, idir = self.intake(ret)
        self.assertNotEqual(rep["status"], "NOT_ACCEPTED", rep["checks"])
        self.assertTrue(any("C04" in x for x in rep["checks"]["notes"]))
        code, out, p = self.convert(ret, idir)
        self.assertEqual(code, 0, out)
        import openpyxl
        iid = openpyxl.load_workbook(ret)["Items"].cell(2, 1).value
        unit = [k["canonical_unit_id"] for k in C.read_csv_rows(self.key)[1] if k["item_id"] == iid][0]
        row = [r for r in C.read_csv_rows(p)[1] if r["canonical_unit_id"] == unit and r["construct"] == "S_body"][0]
        self.assertEqual(row["quote_affected"], "")

    def _not_accepted(self):
        ret = self.returned(blank_rate=0.0, overrides={(2, "S_head"): 3})
        _, _, rep, idir = self.intake(ret)
        self.assertEqual(rep["status"], "NOT_ACCEPTED")
        import openpyxl
        iid = openpyxl.load_workbook(ret)["Items"].cell(2, 1).value
        self.assertIn({"item_id": iid, "column": "S_head"}, rep["flagged_cells"])
        return ret, idir

    def _corrected(self, src, changes):
        import openpyxl
        wb = openpyxl.load_workbook(src)
        ws = wb["Items"]
        col = {h: i + 1 for i, h in enumerate(C.WORKBOOK_COLUMNS)}
        for (r, h), v in changes.items():
            ws.cell(r, col[h]).value = v
        type(self).n += 1
        p = self.d / f"corrected_{self.n}.xlsx"
        wb.save(p)
        return p

    def test_c03_correction_of_flagged_cells_only(self):
        orig, idir = self._not_accepted()
        h_orig = C.sha256_file(orig)
        fixed = self._corrected(orig, {(2, "S_head"): 1, (2, "S_head_evidence"): None})
        sup = ("--supersedes-intake", idir / "INTAKE_REPORT.json", "--superseded-returned", orig)
        _, out, rep, _ = self.intake(fixed, extra=sup)
        self.assertIn(rep["status"], ("NOT_ACCEPTED",), "S_head_evidence was not flagged, so this must fail")
        self.assertTrue(any("S_head_evidence changed" in e for e in rep["checks"]["value_errors"]))
        fixed2 = self._corrected(orig, {(2, "S_head"): 1})
        _, out, rep, _ = self.intake(fixed2, extra=sup)
        self.assertIn(rep["status"], ("ACCEPTED", "ACCEPTED_WITH_NOTES"), rep["checks"])
        self.assertEqual(len(rep["resubmission"]["flagged_cells_changed"]), 1)
        self.assertEqual(rep["resubmission"]["unflagged_cells_changed"], [])
        self.assertEqual(C.sha256_file(orig), h_orig)                     # original preserved unchanged
        fixed3 = self._corrected(orig, {(2, "S_head"): 1, (3, "notes"): "SYNTH changed an unflagged cell"})
        _, _, rep, _ = self.intake(fixed3, extra=sup)
        self.assertEqual(rep["status"], "NOT_ACCEPTED")

    def test_c03_refusals(self):
        orig, idir = self._not_accepted()
        fixed = self._corrected(orig, {(2, "S_head"): 1})
        tampered = self._corrected(orig, {(4, "notes"): "tampered original"})
        code, out, rep, o = self.intake(fixed, extra=("--supersedes-intake", idir / "INTAKE_REPORT.json",
                                                     "--superseded-returned", tampered))
        self.assertEqual(code, 2, out)
        self.assertIn("not byte-identical", out)
        self.assertFalse(o.exists())
        code, out, _, _ = self.intake(fixed, extra=("--supersedes-intake", idir / "INTAKE_REPORT.json"))
        self.assertEqual(code, 2)
        self.assertIn("--superseded-returned", out)
        good = self.returned()
        _, _, rep_ok, idir_ok = self.intake(good)
        code, out, _, _ = self.intake(fixed, extra=("--supersedes-intake", idir_ok / "INTAKE_REPORT.json",
                                                   "--superseded-returned", good))
        self.assertEqual(code, 2)
        self.assertIn("only a NOT_ACCEPTED", out)
        code, out, _, _ = self.intake(orig, extra=("--supersedes-intake", idir / "INTAKE_REPORT.json",
                                                  "--superseded-returned", orig))
        self.assertEqual(code, 2)
        self.assertIn("byte-identical to the superseded", out)

    def test_d2_only_xlsx(self):
        good = self.returned()
        for suffix in (".ods", ".xls", ".csv"):
            type(self).n += 1
            p = self.d / f"wrong_{self.n}{suffix}"
            shutil.copyfile(good, p)
            code, out, rep, o = self.intake(p)
            self.assertEqual(code, 2, out)
            self.assertIn("not .xlsx", out)
            self.assertFalse(o.exists())
        import zipfile
        fake = self.d / "fake_ods_named.xlsx"                             # an ODS-like zip with an .xlsx name
        with zipfile.ZipFile(fake, "x") as z:
            z.writestr("mimetype", "application/vnd.oasis.opendocument.spreadsheet")
            z.writestr("content.xml", "<office:document-content/>")
        code, out, rep, o = self.intake(fake)
        self.assertEqual(code, 2, out)
        self.assertIn("no xl/workbook.xml", out)
        self.assertFalse(o.exists())
        junk = self.d / "junk.xlsx"
        junk.write_bytes(b"not a zip")
        code, out, _, o = self.intake(junk)
        self.assertEqual(code, 2, out)
        self.assertFalse(o.exists())

    def test_d3_metadata_recorded_and_status_independent(self):
        import openpyxl
        a = self.returned()
        wb = openpyxl.load_workbook(a)
        wb.properties.creator = "Somebody Else"
        wb.properties.lastModifiedBy = "Another Name"
        b = self.d / "meta_changed.xlsx"
        wb.save(b)
        _, _, ra, _ = self.intake(a)
        _, _, rb, _ = self.intake(b)
        for r in (ra, rb):
            m = r["save_metadata"]
            self.assertIn("descriptive provenance evidence only", m["note"])
            self.assertTrue(m["file_mtime_utc"])
        self.assertEqual(sorted(rb["save_metadata"]["person_name_fields_present"]), ["creator", "lastModifiedBy"])
        for o in (self.d,):                                                 # person names never copied into reports
            for f in o.rglob("INTAKE_REPORT.*"):
                txt = f.read_text("utf-8")
                self.assertNotIn("Somebody Else", txt)
                self.assertNotIn("Another Name", txt)
        self.assertTrue(rb["save_metadata"]["application"])
        self.assertEqual(ra["status"], rb["status"])                       # metadata never decides the status
        self.assertEqual(ra["counts"], rb["counts"])

    def test_round_notes(self):
        d = tmp("notes")
        notes = d / "notes.txt"
        notes.write_text("Some articles name their own outlet; ignore who published it.\n\nSave as .xlsx only.\n",
                         encoding="utf-8")
        code, out = cli("build_packets_draft05.py", *build_args(self.fx, d / "b", **{
            "--round": self.ROUND, "--set": self.SET, "--annotators": "SYNTH_A1", "--round-notes": notes}))
        self.assertEqual(code, 0, out)
        import openpyxl
        wb = openpyxl.load_workbook(next((d / "b" / "ANNOTATOR_PACKETS" / "SYNTH_A1").glob("*.xlsx")))
        rows = [[c.value for c in r] for r in wb["Instructions"].iter_rows()]
        self.assertEqual([r[1] for r in rows if r[0] == "Round note"],
                         ["Some articles name their own outlet; ignore who published it.", "Save as .xlsx only."])
        man = json.loads((d / "b" / "COORDINATOR" / f"BUILD_MANIFEST_{self.ROUND}.json").read_text("utf-8"))
        self.assertEqual(man["inputs"]["round_notes"]["lines"], 2)
        bad = d / "bad.txt"
        bad.write_text("=HYPERLINK(\"x\")\n", encoding="utf-8")
        code, out = cli("build_packets_draft05.py", *build_args(self.fx, d / "b2", **{
            "--round": self.ROUND, "--set": self.SET, "--annotators": "SYNTH_A1", "--round-notes": bad}))
        self.assertEqual(code, 2, out)
        self.assertFalse((d / "b2").exists())


if __name__ == "__main__":
    unittest.main()
